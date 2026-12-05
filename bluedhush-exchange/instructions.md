# 任务 048-054-IMPL2 — Purify 实施轮第 2 轮：4 条 CLOSED SVGA hook 接线 + 编包 -56

- task_id: 048 · task_revision: 054-IMPL2 · 类型：实施（接线 + 编译 + 产包；不做真机测试、不写运行时观测任务、不碰授权门禁）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**（无独立执行记录时不写自记结束时间；自记时间须标注「执行者自记，未独立核验」）
- 结果文件：`results/task-048-054-impl2.md`（执行完立即推 GitHub 并报内容 SHA-256）
- 成品包：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名，不带版本号；**等 GPT 事后审查通过后再推 `builds/`**，本轮先留沙盒工作目录并在结果文件中报 SHA-256 与大小）
- 依据：054-SVGA 结果（`26f87130…`）+ 054-IMPL1 结果（`eebd41cc…`）+ 终极方案 §4 路线 + hook 纪律技能
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-054-IMPL2，Purify 实施轮第 2 轮；(2) 结果文件 `results/task-048-054-impl2.md`，边界为实施（接线 + 编包），不做真机测试；(3) 三条铁规则——先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

---

## 0. 基线与漂移

| 基线项 | 复核方式 | 结果 |
|---|---|---|
| 源码快照 `project-sync/proj-054-IMPL1.tar.gz` | `sha256sum` | `bb0fdaf1f3b1498a199a45dc371fc85698f1f2fa90f185fe83e97c9f81aba4d3` — 与 054-IMPL1 一致（DIRECT），无漂移方可开工；不一致则停并报告 |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — 一致（DIRECT） |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json` | 109 行 / 108 唯一 key，重复键仅 `switch_regret_auto` — 无漂移 |
| SVGA 统计 | 沿用已核验值 | CLOSED 4 / PARTIAL 0 / UNKNOWN 0；候选资格 4 条（#97、#119、#120、#121）；054-SVGA 阶段性通过（2026-12-05 15:58，GPT 会话 16） |
| IMPL1 统计 | 沿用已核验值 | 7 条 CLOSED splash hook 已接线，-55 已编包；054-IMPL1 阶段性通过（2026-12-05 15:09，GPT 会话 16） |
| 工程路径 | 实测 | 沙盒工作拷贝 `/tmp/r2work/BluedHush`；原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；若路径有变，记录实际路径 |
| 工具链 | 实测 | Theos `/root/theos` + iPhoneOS16.5.sdk；`make -j1 package DEBUG=0`（沙盒约 2G 内存，只用 -j1；release 加 DEBUG=0） |

**本轮出发点（已核对的对应关系，执行前复核）**：

1. **基线快照是 IMPL1 产物，不是本地旧拷贝。** 沙盒快照 `proj-054-IMPL1.tar.gz`（`bb0fdaf1…`）已含 IMPL1 的 7 条接线、`HushPurifyInstallOne()` 辅助、`Tweak.x` 已取消注释的 `HushInstallPurify();`、安装器 v2 四实数计数。本地 `~/workspace/bluedhush-work/project` 仍是 IMPL1 之前的状态（`HushInstallPurify` 只计数、`Tweak.x:45` 仍被注释），**不得用作本轮基线**；开工前先核快照 SHA，再 grep 沙盒拷贝确认 7 条 `HushRepl_…` 存在且 `Tweak.x` 中 `HushInstallPurify();` 为有效代码行。
2. **`Modules/HushPurify.m` 的 `kHushPurifyHooks` 表第三字段当前值与 SVGA 安装器表的 replacement 地址逐条一致**（#97 0x13c6a4、#119 0x14d594、#120 0x14d684、#121 0x14d4b0）——**该字段是原版 dylib 内 replacement 函数地址，不是 orig IMP**。orig 槽地址见 §2 各条（0x298fd0/0x299530/0x299538/0x299528，SVGA §0 安装器登记表）；orig IMP 由 `MSHookMessageEx` 在安装时经 `origOut` 回填，**不得把表第三字段当作 orig 使用**。
3. **key 名纠正（SVGA §2 + GPT 15:58 裁决成立）**：054 设计表把 #119–121 归到 `purify_svg_ad` 属登记线索错配。原版实际行为：#97 直读 `purify_svg_ad`（槽 0x239330）；#119–121 直读 `purify_chat_emoji`（槽 0x239370）。**接线归属按原版实际消费关系**：#97 用 `HushKeyPurifySVGAd`（`HushKeys.h:135`，默认值 0，`HushDefaults.inc:120`）；#119–121 用 `HushKeyPurifyChatEmoji`（`HushKeys.h:121`，默认值 0，`HushDefaults.inc:128`）。GPT 15:58 边界：**不得仅凭本轮 hook 证据改动设置行、UI 分类或默认值归属**——本轮只接线，不改行表、不改默认值、不改 UI。
4. **-55 真机测试状态**：无崩溃；净化全开、开屏广告没有，但抑制效果早于 -55 的 7 条接线且未做 OFF 对照，**运行时验证仍为未闭合**。Arue 2026-12-05 15:33 定：**净化批量完善，不再一个一个测**（手工成本太高）。本轮是静态接线 + 编包，**不做真机测试**；批量测试留待后续里程碑。

---

## 1. 本轮 hook 清单与证据状态

**接线范围（仅 4 条，全部 CLOSED，全部有三要素 + types）：**

| # | 宿主类 | 方法 | replacement | types（宿主 class_ro，DIRECT） | orig 槽（安装器登记） | 门控 key | 证据来源 |
|---|---|---|---|---|---|---|---|
| 97 | BDMineSVGAFloatView | `initWithFrame:` | 0x13c6a4 | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`（ro 0x108756cb8，entry 0x108756930） | 0x298fd0（inst 0x134eb4） | `purify_svg_ad` | SVGA §1.4 |
| 119 | BDSVGAAnimationView | `playWithResource:bundle:completion:` | 0x14d594 | `v40@0:8@16@24@?32`（ro 0x1083b4190，entry 0x1083b3d20） | 0x299530（inst 0x14c060） | `purify_chat_emoji` | SVGA §1.1 |
| 120 | BDSVGAAnimationView | `playWithURLString:completion:` | 0x14d684 | `v32@0:8@16@?24`（ro 0x1083b4190，entry 0x1083b3d38） | 0x299538（inst 0x14c080） | `purify_chat_emoji` | SVGA §1.2 |
| 121 | BDSVGAAnimationView | `startAnimation` | 0x14d4b0 | `v16@0:8`（ro 0x1083b4190，entry 0x1083b3dc8） | 0x299528（inst 0x14c040） | `purify_chat_emoji` | SVGA §1.3 |

**不在本轮范围内（一律不接线、不顺带分析、不升级分级）：**15 条未接线 splash（#1 PARTIAL、#15–#21 PARTIAL、`finished:` YES 静态推断、#22 PARTIAL types UNKNOWN、#3/#8/#9/#10/#12/#14 UNKNOWN）；11 条 origImp=0 未解阻；E-C14 未闭合；purify_master 三选一保持 UNKNOWN。**其余 249 条 Purify 表项不碰**（接线后待实现保持计数状态）。

**先核 types 再写替换（铁规则）**：写每条 replacement 之前，先在沙盒宿主 `Blued` 的 class_ro 中复核 §2 给出的 types 字符串（ro 地址 + entry 地址逐项对）；复核不一致则该条停住不写、不猜、不拿同类或相邻 hook 的 types 顶替，并在结果文件中如实记录。**绝不使用默认 `void (id, SEL, id)` 模板**（2026-12-01 签名根因）。

---

## 2. 4 条逐条接线规范

**通用写法（4 条全同，缺一不可）：**

1. **入口日志首行**：replacement 函数的第一条语句必须是入口日志，写在任何 gate、检查、函数调用之前，格式 `[HushLogger log:@"[Purify] 入口 <类名> <方法名>"];`（例如 `[HushLogger log:@"[Purify] 入口 BDSVGAAnimationView playWithResource:bundle:completion:"];`）。无入口日志的 hook 视为未安装。
2. **门控读取**：入口日志之后读开关，#97 用 `BOOL enabled = [[HushConfig shared] isEnabled:HushKeyPurifySVGAd];`，#119–121 用 `BOOL enabled = [[HushConfig shared] isEnabled:HushKeyPurifyChatEmoji];`。**默认值 0 的安全含义**：开关关时 4 条全部走 OFF 路径原样调 orig，与未装 hook 行为一致；接线本身不改变默认行为。
3. **orig 调用**：OFF 路径经 `HushPatch hookClass:selector:replacement:original:` 安装时回填的 orig 函数指针调用（静态声明见各条），参数原样传入，不得改写、不得重排。orig 函数指针按 `HushAntiRecall.m` 既有命名法声明，例如 `static id (*orig_BDMineSVGAFloatView_initWithFrame_)(id, SEL, CGRect);`（`:` 换 `_`，无参数名）。
4. **同一方法只装一套钩子**：写代码前先在全工程 grep 每条的类 + selector，确认无其他模块已安装；有则停住报告，不得叠加第二套。
5. **block 参数一律按 `id` 声明**：只透传给 orig，**不得调用、不得解析 block 签名、不得猜 block 内部结构**。
6. **开工前先核 HushPatch 接口契约**：写任何一条 replacement 之前，先在当前工程中核对 `HushPatch.h` / `HushPatch.m` 的实际声明与实现（IMPL1 已核对，沙盒拷贝须复核）：`hookClass:selector:replacement:original:` 的 replacement 形参为 `IMP`（C 函数指针须显式转 `(IMP)` 传入），original 形参为 `IMP *`（须传 orig 指针变量的地址，即 `(IMP *)&orig_...`）；成功路径先 `*origOut = orig` 再调 `MSHookMessageEx` 回填；`SKIP_CLASS` / `SKIP_METHOD` 返回 NO 且**不回填**（文件作用域 static 指针初始为 NULL，SKIP 项的 orig 指针必须保持 NULL、**不得调用**）；`OK(已装载)`（去重集合已含该键）直接返回 YES、**同样不回填**——因此只有首次安装返回 OK 时 orig 指针才有效，OFF 路径只在安装成功时走。调用形式逐条写为 `[HushPatch hookClass:@"<类名>" selector:@selector(<方法>) replacement:(IMP)HushRepl_... original:(IMP *)&orig_...]`，4 条的类名、selector、orig 指针地址逐条与 §2 对照。
7. **orig 未回填守卫**：每条 replacement 的 OFF 路径在调 orig 之前须有 `if (!orig_...)` 守卫（未回填时只写日志并返回安全默认值，不得调用 NULL 指针）。#97 的安全默认返回值为 `nil`；#119/#120/#121 为 void，直接 `return;`。

### 2.1 #97 `BDMineSVGAFloatView initWithFrame:`（SVGA §1.4）

- **签名**：`static id HushRepl_BDMineSVGAFloatView_initWithFrame_(id self, SEL _cmd, CGRect frame);`；orig 指针 `static id (*orig_BDMineSVGAFloatView_initWithFrame_)(id, SEL, CGRect);`；types `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`。
- **证据链**：读 key 0x13c6fc `ldr x2,[#0x239330]` → `-isEnabled:` 0x13c704/708 → 返回 `x22` → `cbz w22` 0x13c718 → ON 0x13c71c / OFF 0x13c75c。
- **ON**（key 开）：抑制日志（例如 `[HushLogger log:@"[Purify] 已拦截 initWithFrame:"];`）后 `return nil;`（0x13c79c `mov x20,#0` → 0x13c7a4 释放 self → 0x13c7a8 `mov x0,x20` → `ret`），**不调 orig**。注意：原版 ON 路中的 HushLogger `isEnabledForLevel:`（w2=#4，0x13c71c–0x13c73c）是**日志级别闸门**，在 key 分支之后、只决定走 `logLevel:format:` 还是 `noteFiltered:`，**不是消费分支**，不得把它当作 gate 条件复刻——重建版 ON 路只写一条抑制日志后返回 nil。
- **OFF**（key 关）：`return orig_BDMineSVGAFloatView_initWithFrame_(self, _cmd, frame);`（0x13c760 `ldr x21,[x8,#0xfd0]` → 0x13c768 保留 self → 0x13c770–77c 还原 d0–d3 四个 double → 0x13c780 `blr x21` → 返回 orig 的初始化对象）。
- **内存语义（必核）**：`initWithFrame:` 属初始化方法，ON 路返回 nil 时须释放 receiver（原版 0x13c7a4 显式释放 self）。ARC 下 init 方法族按 consumed 语义处理 self 的释放；结果文件须在 §1 核查编译后该 replacement 的 ON 路径是否释放了 self（反汇编 .o 或最终 dylib 对照），若编译器未插入释放，须显式处理，不得留悬空 +1。**不得按 play 类方法类推返回值形态。**

### 2.2 #119 `BDSVGAAnimationView playWithResource:bundle:completion:`（SVGA §1.1）

- **签名**：`static void HushRepl_BDSVGAAnimationView_playWithResource_bundle_completion_(id self, SEL _cmd, id resource, id bundle, id completion);`；orig 指针 `static void (*orig_BDSVGAAnimationView_playWithResource_bundle_completion_)(id, SEL, id, id, id);`；types `v40@0:8@16@24@?32`。
- **证据链**：读 key 0x14d600 `ldr x2,[#0x239370]` → `-isEnabled:` 0x14d608/60c → 返回 `w0` → `cbz w0` 0x14d610 → enabled 时调 helper 0x14e884（0x14d618）→ 返回 `x25` → `tbz w25,#0` 0x14d628。
- **响应链 helper（本轮新增，必须实现）**：在 `HushPurify.m` 内写一个静态 helper `static BOOL HushPurifySVGAChainHasChatViewController(id self);`，复刻原版 helper 0x14e884（区间 0x14e884–0x14e950，204 B）的行为：从 `[self nextResponder]` 开始逐级走响应链，对每一级用 `object_getClass` + `class_getName` + `strncmp` 比对 `CFSTR "BDMessageViewController"`（23 字符）与 `CFSTR "PrivateChatViewController"`（25 字符），命中返回 YES，走完链返回 NO。**不得改用 `NSStringFromClass` / `contains` / `isKindOfClass` 等近似判定，不得检查 self 自身（原版从 nextResponder 开始），不得把 helper 写成无条件返回 YES/NO。** #119 与 #120 共享这一个 helper（原版共用 0x14e884），#121 也调它；只写一份，不得复制三份。
- **ON**（key 开且链命中）：抑制日志后 `return;`（0x14d658–0x14d680 释放参数后收尾），不播放动画，**不调 orig**。参数按 `id` 声明（ARC 默认 `__strong`），ON 路直接 return，不手动释放、不手动 retain；结果文件须核查编译产物，确认 ON 路径上参数确有释放（与原版释放尾巴对应）。
- **OFF**（key 关，或链未命中）：`orig_BDSVGAAnimationView_playWithResource_bundle_completion_(self, _cmd, resource, bundle, completion);`（0x14d638 `ldr x8,[x8,#0x530]` → x0=x23(self)、x1=x22(_cmd)、x2=x19(resource)、x3=x20(bundle)、x4=x21(completion) 原样还原 @0x14d640–654 → 0x14d654 `blr x8`）。**链未命中也走 OFF 路径调 orig**——不得把「key 开」单独当作拦截条件。

### 2.3 #120 `BDSVGAAnimationView playWithURLString:completion:`（SVGA §1.2）

- 与 #119 同构，仅方法、地址、槽位不同。签名 `static void HushRepl_BDSVGAAnimationView_playWithURLString_completion_(id self, SEL _cmd, id urlString, id completion);`；orig 指针同名法；types `v32@0:8@16@?24`。
- **证据链**：读 key 0x14d6e0 `ldr x2,[#0x239370]` → `-isEnabled:` 0x14d6e8/6ec → `cbz w0` 0x14d6f0 → enabled 时调 helper 0x14e884（0x14d6f8）→ 返回 `x24` → `tbz w24,#0` 0x14d708。
- **helper 共享**：调 §2.2 的同一个 `HushPurifySVGAChainHasChatViewController`，**不得另写一份**；#119 与 #120 各自独立读 key、独立判定，仅共享 helper。
- **ON**（key 开且链命中）：抑制日志后 `return;`（0x14d734–0x14d750 释放参数后收尾），不播放，**不调 orig**。**OFF**（key 关或链未命中）：`orig_...(self, _cmd, urlString, completion);`（0x14d718 `ldr x8,[x8,#0x538]` → x0=x22、x1=x21、x2=x19、x3=x20 原样 → 0x14d730 `blr x8`）。

### 2.4 #121 `BDSVGAAnimationView startAnimation`（SVGA §1.3）

- **签名**：`static void HushRepl_BDSVGAAnimationView_startAnimation(id self, SEL _cmd);`；orig 指针 `static void (*orig_BDSVGAAnimationView_startAnimation)(id, SEL);`；types `v16@0:8`。
- **证据链**：读 key 0x14d4f0 `ldr x2,[#0x239370]` → `-isEnabled:` 0x14d4f8/4fc → `cbz w0` 0x14d500 → enabled 时调 helper 0x14e884（0x14d508）→ 返回 `x22` → `cbz w22` 0x14d518。
- **ON**（key 开且链命中）：按原版序列执行——`NSSelectorFromString(@"stopAnimation")`（0x14d51c–524）→ `respondsToSelector:` 守卫（0x14d538–540）→ 响应则调 `stopAnimation` 后返回（0x14d548–550 `objc_msgSend`，随后释放 self、收尾）；**不响应则回落到 orig**（0x14d568 `mov x21,x19` → 0x14d56c → 0x14d574 orig 路）。**不得直接写 `[self stopAnimation]`**（原版刻意用运行时解析 + 守卫，不得简化）；调用形式用 `objc_msgSend` 直调或 `performSelector:`（须处理 ARC 警告并记录所用形式）。
- **OFF**（key 关或链未命中）：`orig_BDSVGAAnimationView_startAnimation(self, _cmd);`（0x14d574 `ldr x2,[x8,#0x528]` → x0=x19(self)、x1=x20(_cmd) 原样 → 0x14d590 `br x2` 尾调 orig）。

---

## 3. 安装器改造（只改两处）

### 3.1 `Modules/HushPurify.m`：复用 IMPL1 的安装器，4 条新增 + 249 条继续计数

- 在 §2 的 4 个 replacement 函数 + 4 个 orig 指针静态声明之外，新增 §2.2 的响应链 helper `HushPurifySVGAChainHasChatViewController`（一份，三条共用）。
- 扩展 IMPL1 已建的 `HushPurifyInstallOne()` 辅助：新增 4 条的 `HushPatch hookClass:selector:replacement:original:` 调用（replacement 传 §2 的函数指针，original 传对应 orig 指针地址）；其余 249 条保持现有计数逻辑（pending++），**不得向 `HushPatch` 传 NULL replacement**。**不得重写安装器**，只扩展分发。
- 4 条表项行尾加注释标 orig 槽，例如 `{ "BDMineSVGAFloatView", "initWithFrame:", 0x13c6a4 }, // orig slot 0x298fd0, inst 0x134eb4`。**不重排、不改值、不动其余 256 行。**表头注释已由 IMPL1 纠正为「第三字段为原版 dylib 内 replacement 函数地址，orig 由安装时回填」；开工先核实，若已纠正则不动，若漂移则按此纠正。
- 安装汇总日志沿用 IMPL1 的四实数（installed / pending / skipped / already）：installed **只在 `HushPatch` 首次安装返回 OK 时递增**（`OK(已装载)` 归 already、SKIP 归 skipped）；接线后预期 installed 11（7 条 splash + 4 条 SVGA）、pending 249。**若 4 条中有 SKIP，结果必须报告实际成功数，不得汇总成「已装 4 条」或「已装 11 条」**（代码里用变量累加，不得写死数字）。
- 安装失败处理：`HushPatch` 已在内部记 `SKIP_CLASS` / `SKIP_METHOD` 并继续下一条；4 条中任一条 SKIP 不得中断其余 3 条，不得为 SKIP 的条目改写 types 或换 selector 重试；结果文件中逐条记录安装结果（OK / SKIP_CLASS / SKIP_METHOD / OK(已装载)）。

### 3.2 `Tweak.x`：只核实，不改动

- IMPL1 已把 `// HushInstallPurify();  // 临时禁用，二分定位` 改为有效代码 `HushInstallPurify();`（第 45 行）。本轮**不改 `Tweak.x`**，只核实：grep 确认最终源码中的 `HushInstallPurify();` 是有效代码行（不在 `/* ... */` 块注释内）；若核实发现仍被注释，取消注释该一行（与 IMPL1 同改法）并在结果文件中如实记录。**不改动其他模块的注释行、不调整 %ctor 内调用顺序、不碰 `kHushHostBundleID` 与授权自检逻辑。**

---

## 4. 编译与产包（-56）

1. 构建命令：`export THEOS=/root/theos && make -j1 package DEBUG=0`（-j1 是硬性要求；沙盒约 2G 内存，并行编译会 OOM）。构建编号 **-56**（上一包是 -55；-56 未被占用）。
2. 编译失败处理：**不许改证据去凑编译**——types 不符、签名冲突、重复 hook 等问题先停住，在结果文件中如实记录错误原文与已定位原因；同一修法最多两轮，两轮无进展换思路并记录（hook 纪律规则 4、8）。
3. 产包：构建成功后取 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名，不带版本号），记录三者大小与 SHA-256；包暂存沙盒工作目录 `/tmp/impl2_out/`，**等 GPT 事后审查通过后再推 `builds/`**（成品包不适用「执行完立即推」规则）。`builds/` 只留最新一份。
4. 静态核查（编译通过后必做，写入结果文件 §4）：
   - `grep` 核查：4 个新 replacement 函数首行均为入口日志；全工程除 `HushPurify.m` 外无新增 `hookClass` 调用；4 条类 + selector 在其他模块中无重复安装；响应链 helper 只有一份（`HushPurifySVGAChainHasChatViewController` 一处定义，三处调用）。
   - `nm`/`llvm-objdump` 核查：产出 dylib 含 4 个新 replacement 符号；`HushInstallPurify` 符号存在；最终 dylib 中 4 条新入口日志字符串（UTF-16LE）逐一命中（与 IMPL1 的 7 条合计 11 条）。
   - `git diff --stat`（或等价 diff）核查：改动文件只有 `Modules/HushPurify.m` 与 `control`（`Tweak.x` 本轮无改动，见 §3.2；加新快照 tarball 除外）；`Modules/HushAntiRecall.m`、`HushAntiRecallSnapshot.m`、`HushAntiRecallSnapshot.h` 零改动；`HushLicense.*`、`HushSettingsRows.inc`、`HushDefaults.inc` 零改动。
5. 快照：把修改后的工程重新打包为 `project-sync/proj-054-IMPL2.tar.gz`，随结果文件一并推上 GitHub；结果文件中记录新旧快照 SHA-256。

---

## 5. 交付物与验收

**结果文件 `results/task-048-054-impl2.md` 必须包含：**

- §0 基线复核（快照 SHA、行表 SHA、执行时仓库 commit、工具链实测路径；结束时间未核实或标注自记）。
- §1 4 条逐条接线记录：每条写明 types 复核结果（ro/entry 地址是否对上）、C 签名、ON/OFF 实现对照的证据地址、orig 指针声明、安装结果（OK / SKIP_*）；另单列响应链 helper 的实现与核查（定义位置、调用点三处、判定方式）。
- §2 源码 diff 摘要：逐条列文件、行号范围、改动内容（replacement 函数、orig 指针、helper、安装器调用、表项注释、control 版本）；附新快照 SHA-256。
- §3 编译结果：完整构建命令、成功/失败、产物三件套的大小与 SHA-256、构建日志关键行（失败时贴错误原文）。
- §4 静态核查表：§4 第 4 项的三项 grep/nm/diff 核查逐项给结果。
- §5 未闭合项清单：15 条未接线 splash（#1、#15–#21、#22、#3/#8/#9/#10/#12/#14）保持原分级；11 条 origImp=0 未解阻；E-C14 未闭合；purify_master 三选一保持 UNKNOWN；全部条目「静态判定，未运行时核验」。
- §6 HANDOFF §1 记录（见 §6，逐字填入实际 SHA/commit 后由 Minis 或父侧补记）。

**决定性验证问题（本轮验收只认这六问，缺一不可）：**

1. 4 个 replacement 是否首行均为入口日志？（grep，4/4；与 IMPL1 的 7 条合计 11/11）
2. 4 条 C 签名、orig 槽、门控 key 链是否与 §2 逐条对应？（逐条列签名 + types + orig 槽 + key 常量：#97 用 `HushKeyPurifySVGAd`，#119–121 用 `HushKeyPurifyChatEmoji`；不得把 #119–121 写成 `purify_svg_ad`。）
3. 响应链 helper 是否只有一份且三条共用？判定是否与原版一致：从 `[self nextResponder]` 开始逐级走、`object_getClass` + `class_getName` + `strncmp` 比对 `BDMessageViewController`（23 字符）/`PrivateChatViewController`（25 字符）、命中返 YES、走完链返 NO？链未命中是否走 OFF 路径调 orig（不得把「key 开」单独当作拦截条件）？
4. #121 的 `stopAnimation` 是否按原版序列执行（`NSSelectorFromString` → `respondsToSelector:` 守卫 → 响应则调、**不响应回落 orig**）？是否未写成直接 `[self stopAnimation]`？
5. #97 的 `initWithFrame:` ON 路返回 nil 时 self 是否已释放（反汇编核查）？OFF 路是否原样调 orig 并返回其对象？返回值形态是否未按 play 类方法类推？
6. 最终构建是否成功；是否完整记录全部构建尝试与错误；修法是否遵守最多两轮限制；-56 三件套大小及 SHA-256 是否齐全？**不得把修复后的成功描述为首次构建成功。**安装器是否只新增 4 条（249 条仍为计数 pending，无 NULL 传给 `HushPatch`）？installed 是否只计首次 OK（SKIP/已装载分列，实际成功数如实报）？4 条 `HushPatch` 调用的 replacement/original 参数是否逐条对应；成功安装时 orig 指针回填路径是否确认；SKIP 项是否未被计入 installed，且不会调用未回填的 orig？

---

## 6. HANDOFF §1 正式记录（逐字措辞，SHA/commit 以实际推送回填）

> 实施（2026-12-05，依据本轮结果 `results/task-048-054-impl2.md`，内容 SHA-256 与结果引入 commit **以 HANDOFF §1 补记与本轮提交报告为准**——本文件不能自引用自身内容哈希，故此处不写自身 SHA）：054-IMPL2 已接线 4 条 CLOSED SVGA hook（#97 `BDMineSVGAFloatView initWithFrame:` ON 返回 nil / OFF 返回 orig 对象，门控 `purify_svg_ad`；#119 `playWithResource:bundle:completion:` 与 #120 `playWithURLString:completion:` ON（key 开且响应链命中）不播放 / OFF 调 orig，门控 `purify_chat_emoji`，共享响应链 helper `HushPurifySVGAChainHasChatViewController`；#121 `startAnimation` ON（key 开且链命中）调 `stopAnimation`（带 `respondsToSelector:` 守卫，不响应回落 orig）/ OFF 调 orig，门控 `purify_chat_emoji`），门控 key 默认值均为 0，OFF 原样透传；安装器 `HushInstallPurify` 已恢复 4 条新增安装（若有 SKIP，按实际成功数写，不得写 4 条或 11 条）、249 条继续计数，`Tweak.x` 已核实有效（本轮无改动）；编包 -56（`make -j1 package DEBUG=0`），三件套 SHA 见本轮结果 §3，待 GPT 事后审查通过后再推 `builds/`。未接线 15 条 splash（#1、#15–#21、#22、#3/#8/#9/#10/#12/#14）保持原分级；11 条 origImp=0 未解阻；E-C14 未闭合。真机测试按 Arue 批量测试方向留待后续里程碑，不在本轮做。

---

## 7. GPT 审查裁决填空区（REV1 时由父侧填入，不由执行者填写）

GPT 审查（2026-12-05 16:09，会话 16）：**「方案可执行」，首轮通过，无需修改**。六问逐项全过：① 范围恰当（仅 4 条 CLOSED，15 条 splash、11 条 origImp=0、E-C14、purify_master、-47、HushLicense/授权门禁/049、行表/UI/默认值归属、其余 249 条均排除；基线以 proj-054-IMPL1.tar.gz bb0fdaf1… 为准）；② 四条 types/replacement/orig 槽/安装地址/门控 key 逐条对应，key 纠正必须维持（#97 用 purify_svg_ad，#119–121 用 purify_chat_emoji）；③ helper 一份三条共用，从 nextResponder 开始，object_getClass + class_getName + strncmp，链未命中走 OFF；④ #121 按 NSSelectorFromString → respondsToSelector: 守卫 → 响应则调、不响应回落 orig，禁直接 [self stopAnimation]；⑤ #97 ON 返回 nil 的 ARC 释放须以编译产物反汇编核查，不得只凭源码推断；orig 未回填守卫与安全默认值合理；⑥ 安装器只扩展 HushPurifyInstallOne（4 条新增、249 条计数、installed 只计首次 OK、SKIP 不阻断其余），-56 流程完整（-j1、DEBUG=0、尝试全记录、三件套 SHA、静态核查、快照、事后审查通过前不推 builds/）。边界：本裁决仅批准接线/编译/静态核查/产包，不代表 -56 已编译成功、四条已安装成功、运行时已验证；执行结果须另行事后审查。

---

## 8. revision

task_id: 048 · task_revision: 054-IMPL2
