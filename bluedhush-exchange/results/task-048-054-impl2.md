# 任务 048-054-IMPL2 — Purify 实施轮第 2 轮：4 条 CLOSED SVGA hook 接线 + 编包 -56

- task_id: 048 · task_revision: 054-IMPL2 · 类型：实施（接线 + 编译 + 产包；未做真机测试、未写运行时观测任务、未碰授权门禁）
- 执行锚点：执行时仓库 commit `53fa2b016a`（054-IMPL2 任务书推送，2026-12-05T08:10:42Z = 16:10:42 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 成品包：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名），暂存沙盒 `/tmp/impl2_out/`，**未推 `builds/`**（等 GPT 事后审查通过）

---

## 0. 基线与漂移

| 基线项 | 复核 | 结果 |
|---|---|---|
| 源码快照 `proj-054-IMPL1.tar.gz` | `sha256sum` | `bb0fdaf1f3b1498a199a45dc371fc85698f1f2fa90f185fe83e97c9f81aba4d3` — **一致（DIRECT）** |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc4…a36d839` — **一致（DIRECT）** |
| 109/108、SVGA 4 CLOSED、IMPL1 7 条 | 沿用已核验值 | 无漂移 |
| 基线状态确认 | grep 沙盒快照解包 | 含 IMPL1 的 7 条 replacement（`HushRepl_` 出现 14 次）、`HushPurifyInstallOne()`、`Tweak.x:45` 为有效 `HushInstallPurify();`、`control -55` |
| key 常量 | `HushKeys.h` | `HushKeyPurifyChatEmoji`（:121，`purify_chat_emoji`）、`HushKeyPurifySVGAd`（:135，`purify_svg_ad`）；默认值均 0（`HushDefaults.inc:120/128`） |
| 工具链 | 实测 | Theos `/root/theos` + iPhoneOS16.5.sdk；`make -j1 package DEBUG=0` |

---

## 1. 4 条逐条接线记录

**通用**：入口日志为每条 replacement 第一条语句；#97 门控 `HushKeyPurifySVGAd`，#119–#121 门控 `HushKeyPurifyChatEmoji`；orig 指针 static（初值 NULL）；OFF 前有 `if (!orig_…)` 守卫（#97 返回 nil，#119–121 `return;`）。

| # | 类/方法 | types 复核（ro / entry） | C 签名 | ON 行为（证据地址） | OFF 行为（orig 槽 / 证据地址） | orig 指针 | 安装结果 |
|---|---|---|---|---|---|---|---|
| 97 | BDMineSVGAFloatView `initWithFrame:` | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`（ro 0x108756cb8 / entry 0x108756930）✔ | `static id (id, SEL, CGRect)` | 抑制日志后 `return nil`（原版 0x13c79c → 0x13c7a4 释放 self → 0x13c7a8 ret）；不调 orig | `orig_(self,_cmd,frame)`（槽 0x298fd0；原版 0x13c760 ldr → 0x13c780 blr） | `static id (*…)(id,SEL,CGRect);` | 静态预期 OK／运行时未观测 |
| 119 | BDSVGAAnimationView `playWithResource:bundle:completion:` | `v40@0:8@16@24@?32`（ro 0x1083b4190 / entry 0x1083b3d20）✔ | `static void (id, SEL, id, id, id)` | key 开且链命中 → 日志 + `return;`，不播放不调 orig（原版 0x14d658–680） | `orig_(self,_cmd,resource,bundle,completion)`（槽 0x299530；0x14d638 ldr → 0x14d654 blr） | `static void (*…)(id,SEL,id,id,id);` | 静态预期 OK／运行时未观测 |
| 120 | BDSVGAAnimationView `playWithURLString:completion:` | `v32@0:8@16@?24`（ro 0x1083b4190 / entry 0x1083b3d38）✔ | `static void (id, SEL, id, id)` | 同上（原版 0x14d734–750） | `orig_(self,_cmd,urlString,completion)`（槽 0x299538；0x14d718 ldr → 0x14d730 blr） | `static void (*…)(id,SEL,id,id);` | 静态预期 OK／运行时未观测 |
| 121 | BDSVGAAnimationView `startAnimation` | `v16@0:8`（ro 0x1083b4190 / entry 0x1083b3dc8）✔ | `static void (id, SEL)` | key 开且链命中：`NSSelectorFromString(@"stopAnimation")` → `respondsToSelector:` 守卫 → 响应则 `objc_msgSend` 调 stopAnimation 后 return（原版 0x14d51c→0x14d550）；**不响应回落 orig**（0x14d568→0x14d574） | `orig_(self,_cmd)`（槽 0x299528；0x14d578 ldr → 0x14d590 br x2） | `static void (*…)(id,SEL);` | 静态预期 OK／运行时未观测 |

- **响应链 helper**：`HushPurifySVGAChainHasChatViewController(id self)`，定义在 `Modules/HushPurify.m`（**一份定义**，#119/#120/#121 **三处调用**，grep 3/3）。行为复刻原版 0x14e884（204 B）：`[self nextResponder]` 起逐级走 → `object_getClass` + `class_getName` + `strncmp` 比对 `"BDMessageViewController"`(23) / `"PrivateChatViewController"`(25) → 命中 YES，走完链 NO。**链未命中一律走 OFF 调 orig**（代码 `if (enabled && helper)` 才拦截）。
- **#121 未写成直接 `[self stopAnimation]`**：用 `NSSelectorFromString` + `respondsToSelector:` + `objc_msgSend` 转型直调；不响应时回落 orig。
- **#97 ARC 释放核查（Q5）**：反汇编编译产物 `Modules/HushPurify.m.o` 的 `_HushRepl_BDMineSVGAFloatView_initWithFrame_`，ON 路 `mov x20,#0` → `mov x0,x19`(self) → `bl`，其重定位为 **`ARM64_RELOC_BRANCH26 _objc_release`**（offset 0xf04）→ **self 已在返回 nil 前释放**，ARC 未留悬空 +1。
- **安装结果说明**：不做真机，无法观测运行时返回码；已逐条核对宿主 `Blued` 中 4 个类+selector 均存在，**静态预期均 OK**；实际以真机日志为准（未观测）。

---

## 2. 源码 diff 摘要

与 `proj-054-IMPL1.tar.gz` 解包逐文件比对（排除 `.theos`/`packages`/`.git`），改动仅 2 个文件：

| 文件 | 改动 |
|---|---|
| `Modules/HushPurify.m` | ① 新增 `#import <objc/message.h>` / `<objc/runtime.h>` / `<string.h>`；② 新增 4 个 orig 指针 + 4 个 replacement（各入口日志首行）；③ 新增响应链 helper `HushPurifySVGAChainHasChatViewController`（含 `NSObject (HushPurifyNextResponder)` 私有声明）；④ 安装器**只扩展**：新增 4 条 `HushPurifyInstallOne` 调用（共 11 条），`implKeys` 增 4 项，注释「其余 249 条」，日志沿用四实数；⑤ 4 条表项行尾加 orig slot/inst 注释；其余 256 行未动。 |
| `control` | `Version: 5.19.4-55` → `5.19.4-56`（仅版本号；为出 -56 包所必需，语义未变）。 |

- `Tweak.x` **本轮零改动**（已核实第 45 行 `HushInstallPurify();` 为有效代码，不在块注释内）。
- **零改动确认**：`Modules/HushAntiRecall.m`、`HushAntiRecallSnapshot.m/.h`、`HushLicense.*`、`HushSettingsRows.inc`、`HushDefaults.inc`、`HushPatch.*` 均零改动（diff 未列出）。
- **新快照**：`project-sync/proj-054-IMPL2.tar.gz`，SHA-256 `0f0a0f7804e4f5dd94e766f119b801a86aa44969844fb2bd2ddf41da24ad7ad0`（41 文件，随本结果推送）。

---

## 3. 编译结果（-56）

构建命令：`export THEOS=/root/theos && make -j1 package DEBUG=0`。

**全部尝试（如实记录）**：

| 尝试 | 状态 | 结果 |
|---|---|---|
| A | 4 条 replacement + helper + 安装器扩展（未加 `nextResponder` 声明） | **编译失败**：`Modules/HushPurify.m:27:26: error: no known instance method for selector 'nextResponder'` 与 :35:32 同错（2 errors）。原因：helper 内对 `id` 直接发 `nextResponder`，无编译期声明。 |
| B（最终） | 加 `@interface NSObject (HushPurifyNextResponder) - (id)nextResponder; @end`（一处修法，未改其它） | **成功**：`Linking → Stripping → Signing`，产出 `com.hush.bluedhush_5.19.4-56-1_iphoneos-arm64.deb` |

- 修法 1 轮即通过（未超两轮）；**未改证据/未改 types 凑编译**；A 的失败与 B 的成功均如实记录，**不把最终成功写成首次成功**。

**交付三件套（沙盒 `/tmp/impl2_out/`，未推 builds/）**：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 113,342 B | `3b35a56cd6781b12a11444644b1b739f13ed9ecd25df018c708d2f2366dd1097` |
| `BluedHush.dylib` | 474,000 B | `fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9` |
| `BluedHush.plist` | 305 B | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |


---

## 4. 静态核查表

1. **入口日志首行**：脚本校验 11 个 replacement（7+4）首条语句均为 `[HushLogger log:@"[Purify] 入口 …"]`，**11/11**。
2. **无新增外部 hookClass**：本轮只在 `Modules/HushPurify.m` 新增 4 处 `hookClass:`（总 11 处）；其他模块无新增；4 条类+selector 在其他模块 grep 0 命中（无重复安装）。
3. **helper 唯一性**：`HushPurifySVGAChainHasChatViewController` **定义 1 处、调用 3 处**（#119/#120/#121）。
4. **符号**：`llvm-nm` 目标文件含 **11 个** `_HushRepl_*` 本地符号 + `T _HushInstallPurify`；最终 dylib 中 11 条入口日志串（UTF-16LE）逐一命中 **11/11**（含 IMPL1 的 7 条）。
5. **diff 核查**：仅 `Modules/HushPurify.m` 与 `control`；`Tweak.x` 零改动；AntiRecall 三文件 / HushLicense / HushSettingsRows / HushDefaults 零改动。
6. **安装器结构**：11 条 `HushPurifyInstallOne`（replacement `(IMP)HushRepl_…`、original `(IMP *)&orig_…`）；其余 249 条仅 `pending++`，无 NULL 传 `HushPatch`；`installed` 只在 `!pre && ok` 递增（`OK(已装载)` 归 already、SKIP 归 skipped，运行时应报四实数）。

---

## 5. 未闭合项清单

1. **15 条未接线 splash**（#1、#15–#21、#22、#3/#8/#9/#10/#12/#14）保持原分级。
2. 11 条 origImp=0 未解阻；E-C14 未闭合；purify_master 三选一保持 UNKNOWN。
3. 全部条目「静态判定，未运行时核验」；4 条安装运行时结果未观测（未做真机）。
4. 成品包未推 `builds/`（待 GPT 事后审查通过）。

---

## 6. 验收六问逐条回答

1. **4 条入口日志 4/4（合计 11/11）？** 是（§4.1）。
2. **签名/orig 槽/key 链逐条对应？** 是（§1 表；#97 `HushKeyPurifySVGAd`，#119–121 `HushKeyPurifyChatEmoji`，未写成 purify_svg_ad）。
3. **helper 一份三条共用、判定与原版一致、链未命中走 OFF？** 是（§1 helper 段 + §4.3；代码条件 `enabled && helper`）。
4. **#121 stopAnimation 按原版序列？** 是（NSSelectorFromString → respondsToSelector: 守卫 → 响应调用 / 不响应回落 orig，未写成直接调用）。
5. **#97 ON 返回 nil 前 self 已释放？OFF 原样调 orig？返回值形态未按 play 类类推？** 是（§1 #97：reloc `_objc_release` @0xf04；OFF `orig_(self,_cmd,frame)`；记为 init 语义）。
6. **最终构建成功？尝试全记录？修法 ≤2 轮？-56 三件套齐全？安装器只增 4 条（249 pending、无 NULL）？installed 只计首次 OK？replacement/original 逐条对应、SKIP 不计 installed 且不调未回填 orig？** 是（§3 两次尝试 A 失败 B 成功、修法 1 轮；§4.6；SKIP 路径在 `MSHookMessageEx` 前 return NO、不写 origOut，replacement 有 `if (!orig)` 守卫）。