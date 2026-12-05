# 任务 048-054-IMPL1 — Purify 实施轮第 1 轮：7 条 CLOSED splash hook 接线 + 编包 -55

- task_id: 048 · task_revision: 054-IMPL1 · 类型：实施（接线 + 编译 + 产包；未做真机测试、未写运行时观测任务、未碰授权门禁）
- 执行锚点：执行时仓库 commit `274fe62414`（054-IMPL1 REV1 任务书推送，2026-12-05T06:47:22Z = 14:47:22 +08:00）；结果引入 commit 时间见提交报告；**结束时间未核实**
- 成品包：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名），本轮**暂存沙盒 `/tmp/impl1_out/`，未推 `builds/`**（等 GPT 事后审查通过后再推）

---

## 0. 基线与漂移

| 基线项 | 复核 | 结果 |
|---|---|---|
| 源码快照 `proj-R2-FIX1.tar.gz` | `sha256sum` | `b41d9751…240988` — **一致（DIRECT）**，与 P0–P3-CORRECTION 同源，无漂移 |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc4…a36d839` — **一致（DIRECT）** |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json` | 109 行 / 108 唯一 key，重复键仅 `switch_regret_auto`（未改动 master） |
| P3 统计 | 沿用 | CLOSED 7 / PARTIAL 9 / UNKNOWN 6（合计 22）；候选 1+6；054-P3 阶段性通过（14:20，GPT 会话 16） |
| 工具链 | 实测 | Theos `/root/theos` + iPhoneOS16.5.sdk；`make -j1 package DEBUG=0` |
| 工程/二进制路径 | 实测 | 工程 `/tmp/r2work/BluedHush`；原版 `/tmp/imgc048/OriginalHush.dylib`；宿主 `/tmp/imgc048/Blued`——未变 |

开工前已核对：`kHushPurifyHooks` 第三字段与 P3 安装器表 replacement 列逐条一致（#2 0x1364e4、#4 0x13749c、#5 0x1375c0、#6 0x1376a4、#7 0x137788、#11 0x137a18、#13 0x137bec），该字段是 replacement 地址、非 orig IMP；orig 槽 0x298d18/d38/d40/d48/d50/d70/d88 由安装器登记（P3 §0）。

---

## 1. 7 条逐条接线记录

**通用**：入口日志为每个 replacement 的第一条语句（7/7，脚本校验见 §4）；门控 `[[HushConfig shared] isEnabled:HushKeyPurifySplashAd]`（key `purify_splash_ad`，默认 0）；orig 指针文件作用域 static（初值 NULL）；OFF 路径带 `if (!orig) …` 守卫，未回填时不调用。

| # | 类 / 方法 | types 复核（ro / entry） | C 签名 | ON 行为（证据地址） | OFF 行为（orig 槽 / 证据地址） | orig 指针声明 | 安装结果 |
|---|---|---|---|---|---|---|---|
| 2 | AppDelegateModel `isNeedShowSplashAd` | `B16@0:8`（ro 0x107f51ef0 / entry 0x108cfd990）✔ | `static BOOL (id, SEL)` | 返回 NO（0x136544 mov w0,#0 → 0x136554 ret） | `orig_AppDelegateModel_isNeedShowSplashAd(self,_cmd)`（槽 0x298d18；0x13655c ldr → 0x136574 br x2） | `static BOOL (*…)(id, SEL);` | 静态预期 **OK**（类+selector 均存在）／运行时未观测 |
| 4 | BDADXBaseSplashAdManager `assembleSplashContainerView:needRemoveHandler:` | `@32@0:8@16@?24`（ro 0x1081d5898 / entry 0x1081d5618）✔ | `static id (id, SEL, id, id)` | 返回 nil（0x137594 mov x21,#0 → 0x1375bc autoreleaseReturnValue） | `orig_…(self,_cmd,container,needRemoveHandler)`（槽 0x298d38；0x137558 ldr → 0x137560–56c 四参数 → 0x137570 blr） | `static id (*…)(id,SEL,id,id);` | 静态预期 **OK**／运行时未观测 |
| 5 | BDGDTSplashAdManager `showGDTSplash` | `v16@0:8`（ro 0x10812f278 / entry 0x10812ef78）✔ | `static void (id, SEL)` | 写抑制日志后 return（0x137620–0x137664，尾 `b _objc_msgSend`） | `orig_…(self,_cmd)`（槽 0x298d40；0x137668 ldr → 0x137684 br x2） | `static void (*…)(id,SEL);` | 静态预期 **OK**／运行时未观测 |
| 6 | BDKSSplashAdManager `showKSSplash` | `v16@0:8`（ro 0x10829bfe0 / entry 0x10829bd78）✔ | `static void (id, SEL)` | 写抑制日志后 return（0x137704–0x137748） | `orig_…(self,_cmd)`（槽 0x298d48；0x13774c ldr → 0x137768 br x2） | `static void (*…)(id, SEL);` | 静态预期 **OK**／运行时未观测 |
| 7 | BDPangleSplashAdManager `showPangleSplash` | `v16@0:8`（ro 0x10827ac38 / entry 0x10827aa28）✔ | `static void (id, SEL)` | 写抑制日志后 return（0x1377e8–0x13782c） | `orig_…(self,_cmd)`（槽 0x298d50；0x137830 ldr → 0x13784c br x2） | `static void (*…)(id, SEL);` | 静态预期 **OK**／运行时未观测 |
| 11 | BDADX_Blued_Splash_Image_ViewController `presentBluedSplashImageViewController` | `v16@0:8`（ro 0x10803a408 / entry 0x108039750）✔ | `static void (id, SEL)` | 写抑制日志后 return、不 present（0x137ad0–0x137b10，无 finished: 回调） | `orig_…(self,_cmd)`（槽 0x298d70；0x137b18 ldr → 0x137b34 br x2） | `static void (*…)(id, SEL);` | 静态预期 **OK**／运行时未观测 |
| 13 | BDSplashImageAdViewController `presentInViewController:` | `v24@0:8@16`（ro 0x1081855b0 / entry 0x108184ac0）✔ | `static void (id, SEL, id)` | 写抑制日志后 return、不 present（0x137cb4–0x137ce8，无 finished: 回调） | `orig_…(self,_cmd,viewController)`（槽 0x298d88；0x137cf0 ldr → 0x137d00 blr） | `static void (*…)(id,SEL,id);` | 静态预期 **OK**／运行时未观测 |

- **安装结果说明**：本轮不做真机测试，无法观测运行时 `OK/SKIP_CLASS/SKIP_METHOD/OK(已装载)`。已对宿主 `Blued` 的 ObjC 元数据逐条核对：7 个 类+selector 全部存在（`class_getInstanceMethod` 静态可判定为存在），因此**静态预期均为 OK**；实际返回码以真机日志为准（未观测）。安装器已按「installed 只计首次 OK、OK(已装载) 单列 already、SKIP 计 skipped」实现，日志会输出 `待实现 / 已装 / 跳过 / 已装载` 四个实数。
- types 复核方法：从宿主 `Blued` 的 class_ro + __objc_methlist 逐条读 types 字符串（ro/entry 地址见上表）；7/7 与任务书 §1 给出的 types 完全一致。#2 的 entry 0x108cfd990、types `B16@0:8` 本轮实测。

---

## 2. 源码 diff 摘要

与基线 `proj-R2-FIX1.tar.gz` 解包逐文件比对（`diff -rq`，排除 `.theos`/`packages`/`.git`），**改动仅 3 个文件**：

| 文件 | 改动 |
|---|---|
| `Modules/HushPurify.m` | ① 新增 `#import "HushKeys.h"`；② 新增 7 条 replacement 函数（各以入口日志开头）+ 7 个 orig 指针；③ 重写 `HushInstallPurify()`（新增 `HushPurifyInstallOne()` 辅助，7 条接线 + 其余 253 条继续计 pending + 四实数日志）；④ 表头注释纠正（第三字段=replacement 地址，orig 由 MSHookMessageEx 回填）；⑤ 7 条表项行尾加 `// orig slot …, inst …` 注释；其余 253 行未动。 |
| `Tweak.x` | 仅 `// HushInstallPurify();  // 临时禁用，二分定位` → `HushInstallPurify();`（第 45 行；已核实全文件无块注释，最终源码该行为有效代码）。其他模块注释行、%ctor 顺序、kHushHostBundleID、授权自检均未动。 |
| `control` | `Version: 5.19.4-54` → `5.19.4-55`（仅版本号；为出 -55 包所必需，额外第三文件，特此如实报备，语义未变）。 |

**零改动确认**：`Modules/HushAntiRecall.m`、`HushAntiRecallSnapshot.m`、`HushAntiRecallSnapshot.h` 零改动；`HushLicense.*`、`HushSettingsRows.inc`、`HushDefaults.inc`、`HushPatch.*` 零改动（diff 未列出）。

**新快照**：`project-sync/proj-054-IMPL1.tar.gz`，41 个文件，SHA-256 `bb0fdaf1f3b1498a199a45dc371fc85698f1f2fa90f185fe83e97c9f81aba4d3`（随本结果一并推送）。

---

## 3. 编译结果（-55）

构建命令：`export THEOS=/root/theos && make -j1 package DEBUG=0`（-j1，release `DEBUG=0`）。

**全部构建尝试（如实记录）**：

| 尝试 | 源码状态 | 结果 | 产物 |
|---|---|---|---|
| A（首次） | 接线 + 安装器 v1；`control` 仍为 `5.19.4-54` | **编译/链接/打包成功**（无 error，仅 HushPatch.h 既有 nullability 警告） | `…5.19.4-54-2…deb` 112,300 B —— 但构建编号仍是 -54，**不合 -55 要求**，不采用 |
| B | 把 `control` 改为 `5.19.4-55`；安装器 v1 | **成功** | `…5.19.4-55-1…deb` —— 因安装器计数语义需按 §3.1 区分 `OK/OK(已装载)`（v1 无法区分，可能把已装载计入 installed），改用 v2 |
| C（最终交付） | 安装器 v2（`HushPurifyInstallOne`：installed 只计首次 OK、already 单列、skipped 单列） | **成功**（无 error） | `…5.19.4-55-2…deb` 112,376 B —— **本轮交付** |

- 说明：A→B 是版本号修正，B→C 是安装器计数语义按任务书 §3.1 补正；**均非编译失败**，两处修改都不涉及 hook 证据或 types，未「改证据凑编译」。仅 C 为交付包。编译仅有 `HushPatch.h` 既有 nullability 警告（与本次改动无关），`BluedHush_CFLAGS` 已 `-Wno-error`。

**交付三件套（沙盒 `/tmp/impl1_out/`，覆盖式命名，未推 builds/）**：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 112,376 B | `713717356b4b9211ca60a89c16649211731ef74327f0909dde1f5955bc2000e2` |
| `BluedHush.dylib` | 473,760 B | `054db295f9e2f4e594e26d4a08a682b8e7ff7aa11152ac8c07e0a72e25fc92ad` |
| `BluedHush.plist` | 305 B | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |

---

## 4. 静态核查表

1. **入口日志首行（7/7）**：脚本逐函数取 `{` 后首条语句，7 个 replacement 首条均为 `[HushLogger log:@"[Purify] 入口 …"]`（7/7 通过）。
2. **无新增外部 hookClass**：`grep -rn 'hookClass:@'` 全工程，除 `Modules/HushPurify.m`（本轮 7 条）与既有 `Modules/HushAntiRecall.m`（既有模块，非本轮新增，diff 零改动）外无其他；本轮**只在 HushPurify.m 新增 7 处**。
3. **无重复安装**：全工程 grep 7 个类+selector，`Modules/HushPurify.m` 之外 0 命中 → 无其他模块已装同一条。
4. **符号核查**（`llvm-nm`，`nm` 不识别 Theos 的 bitcode 目标文件）：
   - `Modules/HushPurify.m.*.o`：7 个本地符号 `t _HushRepl_…`（AppDelegateModel / BDADXBaseSplashAdManager / BDGDTSplashAdManager / BDKSSplashAdManager / BDPangleSplashAdManager / BDADX_Blued_Splash_Image_ViewController / BDSplashImageAdViewController）+ 全局 `T _HushInstallPurify`。
   - 最终剥离后的 `BluedHush.dylib`：全局 `_HushInstallPurify` 仍在；`static` 局部符号被 Theos 默认 strip 去除（属正常），7 条 replacement 代码仍在——以 7 条入口日志字符串（UTF-16LE，各 1 处，合计 7）在最终 dylib 中逐一命中为证。
5. **diff 核查**：仅 `Modules/HushPurify.m`、`Tweak.x`、`control` 三文件改动（见 §2）；AntiRecall 三文件、HushLicense.*、HushSettingsRows.inc、HushDefaults.inc 零改动。
6. **安装器结构核查**：7 条 `HushPatch` 调用 replacement 均为 `(IMP)HushRepl_…`、original 均为 `(IMP *)&orig_…`；其余 253 条仅 `pending++`，无 NULL 传 `HushPatch`；`installed` 由 `HushPurifyInstallOne` 仅在 `!pre && ok` 时递增，`OK(已装载)` 计 `already`、SKIP 计 `skipped`。

---

## 5. 未闭合项清单

1. **15 条未接线**，#1、#15–#21、#22、#3/#8/#9/#10/#12/#14 保持原分级（PARTIAL/UNKNOWN），本轮未顺带分析、未升级。
2. **11 条 origImp=0** 未解阻；**E-C14 全局契约**未闭合；**SVGA #119–121 / #97** 留待另轮；**purify_master 三选一**保持 UNKNOWN。
3. 全部条目「静态判定，未运行时核验」；7 条安装结果运行时未观测（本轮不做真机测试，真机验收由 Arue 在 GPT 审查通过后进行）。
4. 成品包尚未推 `builds/`（待 GPT 事后审查通过）。

---

## 6. 验收六问逐条回答

1. **7 条 entry log 7/7？** 是（§4.1，脚本校验 7/7）。
2. **7 条 C 签名与 types 逐条对应？** 是（§1 表：签名 ↔ types 逐条列出，7/7 一致）。
3. **最终构建成功？是否完整记录尝试与错误？修法是否守两轮？-55 三件套大小/SHA 齐全？** 是（§3：三次尝试全部记录，A/B 非编译失败而是版本/计数语义修正，未「改证据」；最终 C 成功；三件套大小与 SHA 齐全）。**未把最终成功描述为首次成功。**
4. **只装 7 条、253 条仍 pending、无 NULL 传 HushPatch？** 是（§2/§4.6）。
5. **默认 0 下 OFF 原样调 orig（参数未改写）？** 是，逐条实际 C 调用参数：
   - #2 `orig_(self, _cmd)`
   - #4 `orig_(self, _cmd, container, needRemoveHandler)`（对应 types：self@0、_cmd@8、arg1 容器@16、arg2 block@24；与 P3-CORRECTION 出口 A 一致）
   - #5/#6/#7 `orig_(self, _cmd)`
   - #11 `orig_(self, _cmd)`
   - #13 `orig_(self, _cmd, viewController)`
   参数均原样透传，无改写/重排；#4 特别按 `self, _cmd, container, needRemoveHandler` 顺序。
6. **replacement/original 逐条对应、orig 回填路径、SKIP 未计入 installed 且不调用未回填 orig？** 是：§1 表逐条 replacement↔orig 指针地址对应；`HushPatch hookClass:` 内部 `MSHookMessageEx(cls, sel, replacement, origOut)` 成功后由系统回填 `origOut`（`HuskPatch.m` 只在该路径写 origOut）；SKIP 路径在 `MSHookMessageEx` 之前 return NO、不写 origOut，orig 指针保持 static NULL，replacement 内 `if (!orig) …` 守卫不调用；`installed` 仅计首次 OK，`OK(已装载)` 归 already、SKIP 归 skipped。

---

## 7. HANDOFF §1 记录（措辞见任务书 §6，提交后由 HANDOFF 补记填实际 SHA/commit）

> 实施（2026-12-05，依据本轮结果 `results/task-048-054-impl1.md`，内容 SHA-256 与结果引入 commit 以 HANDOFF §1 补记与本轮提交报告为准——本文件不能自引用自身内容哈希）：054-IMPL1 已接线 7 条 CLOSED splash hook（#2 返回 NO 抑制开屏；#4 ON 返回 nil / OFF 返回 orig 对象，参数映射按 P3-CORRECTION 出口 A `self,_cmd,container,needRemoveHandler`；#5/#6/#7 GDT/KS/Pangle `show*Splash` ON 只写日志 / OFF 调 orig；#11 `presentBluedSplashImageViewController`、#13 `presentInViewController:` ON 不 present / OFF 调 orig），门控 key `purify_splash_ad`（默认 0，OFF 原样透传）；安装器 `HushInstallPurify` 恢复 7 条安装（installed 只计首次 OK，SKIP/已装载分列，运行时结果未观测、静态预期均 OK），253 条继续计数，`Tweak.x` 已取消注释（有效代码）；编包 -55（`make -j1 package DEBUG=0`），三件套 deb/dylib/plist 与 SHA-256 见本轮 §3，待 GPT 事后审查通过后再推 `builds/`。未接线 15 条保持原分级；11 条 origImp=0 未解阻；E-C14 未闭合；SVGA 另轮。真机测试由 Arue 在 GPT 审查通过后进行。