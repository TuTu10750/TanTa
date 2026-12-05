# 任务 048-054-IMPL1 — Purify 实施轮第 1 轮：7 条 CLOSED splash hook 接线 + 编包 -55

- task_id: 048 · task_revision: 054-IMPL1 · 类型：实施（接线 + 编译 + 产包；不做真机测试、不写运行时观测任务、不碰授权门禁）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**（无独立执行记录时不写自记结束时间；自记时间须标注「执行者自记，未独立核验」）
- 结果文件：`results/task-048-054-impl1.md`（执行完立即推 GitHub 并报内容 SHA-256）
- 成品包：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名，不带版本号；**等 GPT 事后审查通过后再推 `builds/`**，本轮先留沙盒工作目录并在结果文件中报 SHA-256 与大小）
- 依据：054-P3 结果（`b75c07c1…`）+ P3-CORRECTION 结果（`362c4776…`）+ P2 §3（#2 候选链）+ P2-CORRECTION §1（9 条日志闸门更正）+ 终极方案 §4 路线第 2 步 + hook 纪律技能
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-054-IMPL1，Purify 实施轮第 1 轮；(2) 结果文件 `results/task-048-054-impl1.md`，边界为实施（接线 + 编包），不做真机测试；(3) 三条铁规则——先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

---

## 0. 基线与漂移

| 基线项 | 复核方式 | 结果 |
|---|---|---|
| 源码快照 `project-sync/proj-R2-FIX1.tar.gz` | `sha256sum` | `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` — 与 P0–P3-CORRECTION 一致（DIRECT），无漂移方可开工；不一致则停并报告 |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — 一致（DIRECT） |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json` | 109 行 / 108 唯一 key，重复键仅 `switch_regret_auto` — 无漂移 |
| P3 统计 | 沿用已核验值 | CLOSED 7 / PARTIAL 9 / UNKNOWN 6（合计 22）；候选 1+6（#2 + #4/#5/#6/#7/#11/#13）；054-P3 阶段性通过（2026-12-05 14:20，GPT 会话 16） |
| 工程路径 | 实测 | 沙盒工作拷贝 `/tmp/r2work/BluedHush`；原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；若路径有变，记录实际路径 |
| 工具链 | 实测 | Theos `/root/theos` + iPhoneOS16.5.sdk；`make -j1 package DEBUG=0`（沙盒约 2G 内存，只用 -j1；release 加 DEBUG=0） |

**本轮出发点（已核对的对应关系，执行前复核）**：`Modules/HushPurify.m` 的 `kHushPurifyHooks` 表第三字段当前值与 P3 安装器表的 **replacement 地址**逐条一致（#2 0x1364e4、#4 0x13749c、#5 0x1375c0、#6 0x1376a4、#7 0x137788、#11 0x137a18、#13 0x137bec）——**该字段是原版 dylib 内 replacement 函数地址，不是 orig IMP**。orig 槽地址见 §2 各条（0x298d18/d38/d40/d48/d50/d70/d88，P3 §0 安装器登记表）；orig IMP 由 `MSHookMessageEx` 在安装时经 `origOut` 回填，**不得把表第三字段当作 orig 使用**。安装器现状：`HushInstallPurify()` 只计数（pending=260，installed=0），未调 `HushPatch`；`Tweak.x` 中 `HushInstallPurify();` 仍被注释（临时禁用，二分定位）。

---

## 1. 本轮 hook 清单与证据状态

**接线范围（仅 7 条，全部 CLOSED，全部有三要素 + types）：**

| # | 宿主类 | 方法 | replacement | types（宿主 class_ro，DIRECT） | orig 槽（安装器登记） | 证据来源 |
|---|---|---|---|---|---|---|
| 2 | AppDelegateModel | `isNeedShowSplashAd` | 0x1364e4 | `B16@0:8`（ro 未单列，P2 §3 B 档 DIRECT） | 0x298d18（inst 0x133f7c） | P2 §3 |
| 4 | BDADXBaseSplashAdManager | `assembleSplashContainerView:needRemoveHandler:` | 0x13749c | `@32@0:8@16@?24`（ro 0x1081d5898，entry 0x1081d5618） | 0x298d38（inst 0x13401c） | P3 §2 + P3-CORRECTION §1.1（出口 A） |
| 5 | BDGDTSplashAdManager | `showGDTSplash` | 0x1375c0 | `v16@0:8`（ro 0x10812f278，entry 0x10812ef78） | 0x298d40（inst 0x134044） | P3 §2 |
| 6 | BDKSSplashAdManager | `showKSSplash` | 0x1376a4 | `v16@0:8`（ro 0x10829bfe0，entry 0x10829bd78） | 0x298d48（inst 0x13406c） | P3 §2 |
| 7 | BDPangleSplashAdManager | `showPangleSplash` | 0x137788 | `v16@0:8`（ro 0x10827ac38，entry 0x10827aa28） | 0x298d50（inst 0x134094） | P3 §2 |
| 11 | BDADX_Blued_Splash_Image_ViewController | `presentBluedSplashImageViewController` | 0x137a18 | `v16@0:8`（ro 0x10803a408，entry 0x108039750） | 0x298d70（inst 0x134140） | P3 §2 + P2-CORRECTION §1 |
| 13 | BDSplashImageAdViewController | `presentInViewController:` | 0x137bec | `v24@0:8@16`（ro 0x1081855b0，entry 0x108184ac0） | 0x298d88（inst 0x1341ac） | P3 §2 + P2-CORRECTION §1 |

**不在本轮范围内（15 条，一律不接线、不顺带分析、不升级分级）：**#1（PARTIAL，ON 尾部 `b 0x1434c0` 未展开）、#15–#21（PARTIAL，`finished:` YES 语义「静态推断，未运行时核验」）、#22（PARTIAL，types UNKNOWN）、#3/#8/#9/#10/#12/#14（UNKNOWN，本轮已检查范围内未找到真实消费者）。**SVGA 三条 #119–121（`BDSVGAAnimationView` playWithResource:/playWithURLString:/startAnimation）与 #97 `BDMineSVGAFloatView` 不在本轮**（purify_svg_ad，另轮按终极方案 §5 裁决点 1 处理）。**其余 238 条 Purify 表项不碰**（253 条待实现保持计数状态）。

**先核 types 再写替换（铁规则）**：写每条 replacement 之前，先在沙盒宿主 `Blued` 的 class_ro 中复核 §2 给出的 types 字符串（ro 地址 + entry 地址逐项对）；复核不一致则该条停住不写、不猜、不拿同类或相邻 hook 的 types 顶替，并在结果文件中如实记录。**绝不使用默认 `void (id, SEL, id)` 模板**（2026-12-01 签名根因）。

---

## 2. 7 条逐条接线规范

**通用写法（7 条全同，缺一不可）：**

1. **入口日志首行**：replacement 函数的第一条语句必须是入口日志，写在任何 gate、检查、函数调用之前，格式 `[HushLogger log:@"[Purify] 入口 <类名> <方法名>"];`（例如 `[HushLogger log:@"[Purify] 入口 AppDelegateModel isNeedShowSplashAd"];`）。无入口日志的 hook 视为未安装。
2. **门控读取**：入口日志之后读开关，`BOOL enabled = [[HushConfig shared] isEnabled:HushKeyPurifySplashAd];`（`HushKeyPurifySplashAd` = `@"purify_splash_ad"`，见 `HushKeys.h:141`；注册默认值 0，见 `HushDefaults.inc:107`）。**默认值 0 的安全含义**：开关关时 7 条全部走 OFF 路径原样调 orig，与未装 hook 行为一致；接线本身不改变默认行为。
3. **orig 调用**：OFF 路径经 `HushPatch hookClass:selector:replacement:original:` 安装时回填的 orig 函数指针调用（静态声明见各条），参数原样传入，不得改写、不得重排。orig 函数指针按 `HushAntiRecall.m` 既有命名法声明，例如 `static BOOL (*orig_AppDelegateModel_isNeedShowSplashAd)(id, SEL);`（`:` 换 `_`，无参数名）。
4. **同一方法只装一套钩子**：写代码前先在全工程 grep 每条的类 + selector，确认无其他模块已安装；有则停住报告，不得叠加第二套。
5. **block 参数一律按 `id` 声明**：只透传给 orig，**不得调用、不得解析 block 签名、不得猜 block 内部结构**。
6. **开工前先核 HushPatch 接口契约（GPT 审查补项）**：写任何一条 replacement 之前，先在当前工程中核对 `HushPatch.h` / `HushPatch.m` 的实际声明与实现（本地已核对，沙盒拷贝须复核）：`hookClass:selector:replacement:original:` 的 replacement 形参为 `IMP`（C 函数指针须显式转 `(IMP)` 传入），original 形参为 `IMP *`（须传 orig 指针变量的地址，即 `(IMP *)&orig_...`）；成功路径先 `*origOut = orig` 再调 `MSHookMessageEx` 回填；`SKIP_CLASS` / `SKIP_METHOD` 返回 NO 且**不回填**（文件作用域 static 指针初始为 NULL，SKIP 项的 orig 指针必须保持 NULL、**不得调用**）；`OK(已装载)`（去重集合已含该键）直接返回 YES、**同样不回填**——因此只有首次安装返回 OK 时 orig 指针才有效，OFF 路径只在安装成功时走。调用形式逐条写为 `[HushPatch hookClass:@"<类名>" selector:@selector(<方法>) replacement:(IMP)HushRepl_... original:(IMP *)&orig_...]`，7 条的类名、selector、orig 指针地址逐条与 §2 对照。

### 2.1 #2 `AppDelegateModel isNeedShowSplashAd`（P2 §3 完整链）

- **签名**：`static BOOL HushRepl_AppDelegateModel_isNeedShowSplashAd(id self, SEL _cmd)`；orig 指针 `static BOOL (*orig_AppDelegateModel_isNeedShowSplashAd)(id, SEL);`；types `B16@0:8`。
- **证据链**：读 key 0x13651c `adrp` + 0x136524 `ldr x2,[x8,#0x2c8]` → `-isEnabled:` 0x13652c → `mov x22,x0` 0x136534 → `tbz w22,#0,0x136558` 0x136540。
- **ON**（key 开）：`return NO;`（0x136544 `mov w0,#0` → 0x136554 `ret`），**不调 orig**，抑制开屏。
- **OFF**（key 关）：`return orig_AppDelegateModel_isNeedShowSplashAd(self, _cmd);`（tbz 跳 0x136558 → 0x13655c `ldr x2,[0x298d18]` → 0x136574 `br x2` 尾调 orig，返回 orig 的 BOOL）。

### 2.2 #4 `BDADXBaseSplashAdManager assembleSplashContainerView:needRemoveHandler:`（P3 §2 + P3-CORRECTION §1.1 出口 A）

- **签名**：`static id HushRepl_BDADXBaseSplashAdManager_assembleSplashContainerView_needRemoveHandler_(id self, SEL _cmd, id container, id needRemoveHandler);`；orig 指针 `static id (*orig_BDADXBaseSplashAdManager_assembleSplashContainerView_needRemoveHandler_)(id, SEL, id, id);`；types `@32@0:8@16@?24`。
- **证据链**：读 key 0x1374f8 → `-isEnabled:` 0x137504 → `mov x24,x0` 0x137508 → `cbz w24` 0x137514 → 0x137558。
- **参数映射（P3-CORRECTION 纠正后，以此为准；P3 原标注已废弃）**：调用 orig 前 x0=x22=self（入口 0x1374bc）、x1=x21=_cmd（入口 0x1374b8）、x2=x19=容器对象（入口 0x1374b4）、x3=x20=`needRemoveHandler:` block（入口 0x1374b0）；与 types `@32@0:8@16@?24` 逐项一致。**不得沿用 P3 原文「x0=x22 容器、x1=x21 `needRemoveHandler:`」的错误标注**。
- **ON**（key 开）：`return nil;`（0x137594 `mov x21,#0` → `_objc_autoreleaseReturnValue`；ARC 下直接 `return nil;`），不组装容器，**不调 orig**。
- **OFF**（key 关）：`return orig_...(self, _cmd, container, needRemoveHandler);`（0x137558 `ldr x8,[0x298d38]` → 0x137560–0x13756c 四参数还原 → 0x137570 `blr x8` → 返回 orig 的对象）。

### 2.3 #5 `BDGDTSplashAdManager showGDTSplash`（P3 §2）

- **签名**：`static void HushRepl_BDGDTSplashAdManager_showGDTSplash(id self, SEL _cmd)`；orig 指针 `static void (*orig_BDGDTSplashAdManager_showGDTSplash)(id, SEL);`；types `v16@0:8`。
- **证据链**：读 key 0x137600 → 0x13760c → `mov x22,x0` 0x137610 → `cbz w22` 0x13761c → 0x137668。
- **ON**：只写一条抑制日志（例如 `[HushLogger log:@"[Purify] 已过滤 showGDTSplash"];`）后 `return;`（0x137620–0x137664 日志，尾部 `b _objc_msgSend`），**不调 orig**。
- **OFF**：`orig_BDGDTSplashAdManager_showGDTSplash(self, _cmd);`（0x137668 `ldr x2,[0x298d40]` → 0x137684 `br x2` 尾调 orig）。

### 2.4 #6 `BDKSSplashAdManager showKSSplash`（P3 §2）

- 与 #5 同构，仅类名、地址、槽位不同。签名 `static void HushRepl_BDKSSplashAdManager_showKSSplash(id self, SEL _cmd)`；orig 指针同名法；types `v16@0:8`。
- **证据链**：读 key 0x1376e4 → 0x1376f0 → `mov x22,x0` 0x1376f4 → `cbz w22` 0x137700 → 0x13774c。
- **ON**：抑制日志后 `return;`，**不调 orig**。**OFF**：`orig_...(self, _cmd);`（0x13774c `ldr x2,[0x298d48]` → 0x137768 `br x2`）。

### 2.5 #7 `BDPangleSplashAdManager showPangleSplash`（P3 §2）

- 与 #5 同构。签名 `static void HushRepl_BDPangleSplashAdManager_showPangleSplash(id self, SEL _cmd)`；orig 指针同名法；types `v16@0:8`。
- **证据链**：读 key 0x1377c8 → 0x1377d4 → `mov x22,x0` 0x1377d8 → `cbz w22` 0x1377e4 → 0x137830。
- **ON**：抑制日志后 `return;`，**不调 orig**。**OFF**：`orig_...(self, _cmd);`（0x137830 `ldr x2,[0x298d50]` → 0x13784c `br x2`）。

### 2.6 #11 `BDADX_Blued_Splash_Image_ViewController presentBluedSplashImageViewController`（P3 §2 + P2-CORRECTION §1）

- **签名**：`static void HushRepl_BDADX_Blued_Splash_Image_ViewController_presentBluedSplashImageViewController(id self, SEL _cmd)`；orig 指针同名法；types `v16@0:8`。
- **证据链**：读 key 0x137ab0 → `-isEnabled:` 0x137abc → `mov x23,x0` 0x137ac0 → `cbz w23` 0x137acc → 0x137b14。（P2 原列分支 0x137a58 是 HushLogger 日志闸门，早于读 key，**不是消费分支**，不得据此写 gate。）
- **ON**：抑制日志后 `return;`（0x137ad0 落入日志闸门，0x137aec–0x137b00 `logLevel:format:` 或 0x137b38–0x137b54 `noteFiltered:`，尾部 `b _objc_msgSend`），不 present，**不调 orig**；**无 `finished:` 回调**（明记，不得补一个）。
- **OFF**：`orig_...(self, _cmd);`（0x137b18 `ldr x2,[0x298d70]` → 0x137b34 `br x2` 尾调 orig）。

### 2.7 #13 `BDSplashImageAdViewController presentInViewController:`（P3 §2 + P2-CORRECTION §1）

- **签名**：`static void HushRepl_BDSplashImageAdViewController_presentInViewController_(id self, SEL _cmd, id viewController)`；orig 指针 `static void (*orig_BDSplashImageAdViewController_presentInViewController_)(id, SEL, id);`；types `v24@0:8@16`。
- **证据链**：读 key 0x137c94 → 0x137ca0 → `mov x24,x0` 0x137ca4 → `cbz w24` 0x137cb0 → 0x137cec。（P2 原列分支 0x137c3c 是日志闸门，**不是消费分支**。）
- **ON**：抑制日志后 `return;`（0x137cb4 日志闸门 → 0x137ce8 `b 0x137d18`），不 present，**不调 orig**；**无 `finished:` 回调**（明记，不得补一个）。
- **OFF**：`orig_...(self, _cmd, viewController);`（0x137cf0 `ldr x8,[0x298d88]` → x0/x1/x2 还原 → 0x137d00 `blr x8`；两路汇合 0x137d18，返回值 void）。

---

## 3. 安装器改造（只改两处）

### 3.1 `Modules/HushPurify.m`：7 条装机 + 253 条继续计数

- 在 `kHushPurifyHooks` 表上方（或表后）按 §2 写 7 个 replacement 函数 + 7 个 orig 指针静态声明；函数名按 §2，不得另起名。
- 改写 `HushInstallPurify()`：对 §1 表中的 7 条逐条调 `[HushPatch hookClass:selector:replacement:original:]`（replacement 传 §2 的函数指针，original 传对应 orig 指针地址）；其余 253 条保持现有计数逻辑（pending++），**不得向 `HushPatch` 传 NULL replacement**。
- 表头注释纠正：把「按深挖报告 §6 的原 IMP 地址逐个反编译」改为「第三字段为原版 dylib 内 replacement 函数地址（P3 安装器表 repl 列），不是 orig IMP；orig 由安装时 `MSHookMessageEx` 经 `origOut` 回填」。同时在 7 条表项行尾加注释标 orig 槽，例如 `{ "AppDelegateModel", "isNeedShowSplashAd", 0x1364e4 }, // orig slot 0x298d18, inst 0x133f7c`。**不重排、不改值、不动其余 253 行。**
- 安装汇总日志改为实数（GPT 审查补项）：installed **只在 `HushPatch` 首次安装返回 OK 时递增**（`OK(已装载)` 不重复计入）；pending 按未安装的其余 253 条计数；**若 7 条中有 SKIP，结果必须报告实际成功数，不得汇总成「已装 7 条」**（代码里用变量累加，不得写死数字）。
- 安装失败处理：`HushPatch` 已在内部记 `SKIP_CLASS` / `SKIP_METHOD` 并继续下一条；7 条中任一条 SKIP 不得中断其余 6 条，不得为 SKIP 的条目改写 types 或换 selector 重试；结果文件中逐条记录安装结果（OK / SKIP_CLASS / SKIP_METHOD / OK(已装载)）。

### 3.2 `Tweak.x`：只取消注释一行

- 把 `// HushInstallPurify();  // 临时禁用，二分定位` 改为 `HushInstallPurify();`（保持它在原注释块中的位置）。**取消注释前须核实该行不在外围 `/* ... */` 块注释内**（本地 `Tweak.x:45` 为 `//` 行注释且全文件无块注释，沙盒拷贝须复核）；取消注释后 grep 确认最终源码中的 `HushInstallPurify();` 是有效代码行，而不是仍被块注释屏蔽。**不改动其他模块的注释行、不调整 %ctor 内调用顺序、不碰 `kHushHostBundleID` 与授权自检逻辑。**

---

## 4. 编译与产包（-55）

1. 构建命令：`export THEOS=/root/theos && make -j1 package DEBUG=0`（-j1 是硬性要求；沙盒约 2G 内存，并行编译会 OOM）。构建编号 **-55**（上一包是 -54；050 未产包，-55 未被占用）。
2. 编译失败处理：**不许改证据去凑编译**——types 不符、签名冲突、重复 hook 等问题先停住，在结果文件中如实记录错误原文与已定位原因；同一修法最多两轮，两轮无进展换思路并记录（hook 纪律规则 4、8）。
3. 产包：构建成功后取 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式命名，不带版本号），记录三者大小与 SHA-256；包暂存沙盒工作目录，**等 GPT 事后审查通过后再推 `builds/`**（成品包不适用「执行完立即推」规则）。`builds/` 只留最新一份。
4. 静态核查（编译通过后必做，写入结果文件 §4）：
   - `grep` 核查：7 个 replacement 函数首行均为入口日志；全工程除 `HushPurify.m` 外无新增 `hookClass` 调用；7 条类 + selector 在其他模块中无重复安装。
   - `nm`/`llvm-objdump` 核查：产出 dylib 含 7 个 replacement 符号；`HushInstallPurify` 符号存在。
   - `git diff --stat`（或等价 diff）核查：改动文件只有 `Modules/HushPurify.m` 与 `Tweak.x`（加新快照 tarball 除外）；`Modules/HushAntiRecall.m`、`HushAntiRecallSnapshot.m`、`HushAntiRecallSnapshot.h` 零改动；`HushLicense.*`、`HushSettingsRows.inc`、`HushDefaults.inc` 零改动。
5. 快照：把修改后的工程重新打包为 `project-sync/proj-054-IMPL1.tar.gz`，随结果文件一并推上 GitHub；结果文件中记录新旧快照 SHA-256。

---

## 5. 交付物与验收

**结果文件 `results/task-048-054-impl1.md` 必须包含：**

- §0 基线复核（快照 SHA、行表 SHA、执行时仓库 commit、工具链实测路径；结束时间未核实或标注自记）。
- §1 7 条逐条接线记录：每条写明 types 复核结果（ro/entry 地址是否对上）、C 签名、ON/OFF 实现对照的证据地址、orig 指针声明、安装结果（OK / SKIP_*）。
- §2 源码 diff 摘要：逐条列文件、行号范围、改动内容（replacement 函数、orig 指针、安装器调用、表头注释、Tweak.x 一行）；附新快照 SHA-256。
- §3 编译结果：完整构建命令、成功/失败、产物三件套的大小与 SHA-256、构建日志关键行（失败时贴错误原文）。
- §4 静态核查表：§4 第 4 项的三项 grep/nm/diff 核查逐项给结果。
- §5 未闭合项清单：15 条未接线（#1、#15–#21、#22、#3/#8/#9/#10/#12/#14）保持原分级；11 条 origImp=0 未解阻；E-C14 未闭合；SVGA #119–121/#97 留待另轮；purify_master 三选一保持 UNKNOWN；全部条目「静态判定，未运行时核验」。
- §6 HANDOFF §1 记录（见 §6，逐字填入实际 SHA/commit 后由 Minis 或父侧补记）。

**决定性验证问题（本轮验收只认这六问，缺一不可）：**

1. 7 个 replacement 是否首行均为入口日志？（grep，7/7）
2. 7 条 C 签名是否与 §2 的 types 字符串逐条对应？（逐条列签名 + types）
3. 最终构建是否成功；是否完整记录全部构建尝试与错误；修法是否遵守最多两轮限制；-55 三件套大小及 SHA-256 是否齐全？**不得把修复后的成功描述为首次构建成功。**（GPT 审查补项：§4 允许编译失败后修复，旧措辞「一次构建通过」与之歧义，已改。）
4. 安装器是否只装 7 条（253 条仍为计数 pending，无 NULL 传给 `HushPatch`）？
5. 默认值 0 下 OFF 路径是否原样调 orig（参数未改写）？（逐条对照 §2 的 OFF 证据地址；**结果文件须逐条列出实际 C 调用参数与 §2 声明的对应关系，尤其 #4 的 self, _cmd, container, needRemoveHandler。**）
6. 7 条 `HushPatch` 调用的 replacement/original 参数是否逐条对应；成功安装时 orig 指针回填路径是否确认；SKIP 项是否未被计入 installed，且不会调用未回填的 orig？（GPT 审查补项）

---

## 6. HANDOFF §1 正式记录（逐字措辞，SHA/commit 以实际推送回填）

> 实施（2026-12-05，依据本轮结果 `results/task-048-054-impl1.md`，内容 SHA-256 与结果引入 commit **以 HANDOFF §1 补记与本轮提交报告为准**——本文件不能自引用自身内容哈希，故此处不写自身 SHA）：054-IMPL1 已接线 7 条 CLOSED splash hook（#2 `AppDelegateModel isNeedShowSplashAd` 返回 NO 抑制开屏；#4 `BDADXBaseSplashAdManager assembleSplashContainerView:needRemoveHandler:` ON 返回 nil / OFF 返回 orig 对象，参数映射按 P3-CORRECTION 出口 A；#5/#6/#7 GDT/KS/Pangle `show*Splash` ON 只写日志 / OFF 调 orig；#11 `presentBluedSplashImageViewController` ON 不 present / OFF 调 orig；#13 `presentInViewController:` ON 不 present / OFF 调 orig），门控 key 均为 `purify_splash_ad`（默认值 0，OFF 原样透传）；安装器 `HushInstallPurify` 已恢复 7 条安装（若有 SKIP，按实际成功数写，不得写 7 条）、253 条继续计数，`Tweak.x` 已取消注释；编包 -55（`make -j1 package DEBUG=0`），三件套 SHA 见本轮结果 §3，待 GPT 事后审查通过后再推 `builds/`。未接线 15 条（#1、#15–#21、#22、#3/#8/#9/#10/#12/#14）保持原分级；11 条 origImp=0 未解阻；E-C14 未闭合；SVGA 另轮。真机测试由 Arue 在 GPT 审查通过后进行。

---

## 7. GPT 审查裁决填空区（REV1 时由父侧填入，不由执行者填写）

**GPT 审查裁决（2026-12-05 14:38，会话 16）：「需修改」，暂不授予「方案可执行」。** 整体实施范围合理，7 条 CLOSED hook 接线设计与 P3-CORRECTION 出口 A 一致；无扩大到 15 条未闭合项、SVGA、-47 或授权模块的理由。GPT 原文：「执行前只需落实以下三项」——父侧理解为三项写进 REV1 后即可推 Minis 执行（与 P3 12:45「需修改」先例同口径）；「方案可执行」的正式授予以 GPT 事后审查为准，若事后审查另有要求，再按裁决办。以下三项为执行前必须补正的验收与安装约束，不要求重做 P3、不要求重新分析 7 条 hook：

1. **范围：通过。** 只接线 7 条 CLOSED，15 条保持原分级；SVGA 另轮；-47、HushLicense、HushSettingsRows.inc、HushDefaults.inc 零改动。#1 ON 尾部 b 0x1434c0 不影响本轮，不得顺带追查；#15–#21 finished: YES 仍是静态推断，不升级；11 条 origImp=0 与 E-C14 继续作为全局未闭合项记录，不得因本轮接线或编包自动关闭；不做真机测试的边界合理。
2. **逐条接线规范：基本通过，补一项核对。** #2/#4/#5/#6/#7/#11/#13 的签名、types、ON/OFF、orig 槽均与证据一致；#4 用出口 A 参数映射、block 按 id 透传不调用；#11/#13 不沿用 P2 原列日志闸门分支，纠正正确。**补项**：每条写入前除核对 class_ro types 外，还须在当前工程中核对 HushPatch 实际方法声明与实现（replacement 是否接受 C 函数指针、original 是否为 orig 函数指针的输出地址、成功时是否回填 orig、SKIP 时是否留下可误调的未初始化 orig、类名/selector/orig 指针地址是否逐条正确）。已按父侧核对的 HushPatch.h/.m 实际接口写入 §2 第 6 条（replacement 为 IMP 须显式转 `(IMP)`；original 为 `IMP *` 须传 `(IMP *)&orig_...`；成功路径 `*origOut = orig` 后调 `MSHookMessageEx`；SKIP 不回填、static 指针初始 NULL 不得调用；`OK(已装载)` 不回填、只有首次 OK 时 orig 有效）。
3. **安装器改造：方向正确，补防误计数。** 只改 HushPurify.m 与 Tweak.x、7 装 253 计、表第三字段为 replacement 地址、orig 安装时回填，均正确。**补项**：installed 只在 HushPatch 确认安装成功后递增，pending 按其余 253 条计；有 SKIP 时报告实际成功数，不得汇总成「已装 7 条」；取消 Tweak.x 注释时须核实该行不在外围 `/* ... */` 块注释中，静态检查确认最终源码中的 `HushInstallPurify();` 是有效代码。已写入 §3.1、§3.2（本地 Tweak.x:45 为 `//` 行注释且全文件无块注释，沙盒拷贝须复核）。
4. **编译与产包：通过，验收措辞统一。** make -j1 package DEBUG=0、-55、产物等审查后再推 builds/、新快照归档均合理。**补项**：§4 允许编译失败后修复与 §5 第 3 问「一次构建通过」歧义，Q3 已按 GPT 建议改写为「最终构建是否成功；是否完整记录全部构建尝试与错误；修法是否遵守最多两轮限制；-55 三件套大小及 SHA-256 是否齐全。不得把修复后的成功描述为首次构建成功。」
5. **验收五问：补强。** 现有五问方向正确，但缺安装器输出指针与失败状态验收。**补项**：新增第 6 问（7 条 HushPatch 调用的 replacement/original 参数逐条对应、成功安装时 orig 回填路径确认、SKIP 未计入 installed 且不调用未回填 orig）；OFF 路径验收须逐条列实际 C 调用参数与 §2 声明的对应关系，尤其 #4 的 self, _cmd, container, needRemoveHandler。已写入 §5 Q5、Q6。
6. **修改清单（三项，均已写入 REV1）**：① §2/§3 增加 HushPatch 接口与 orig 输出指针契约核对；② §3.1 明确 installed 只计成功安装、SKIP 不得计入，确认 Tweak.x 调用行未被外围块注释屏蔽；③ §5 将「一次构建通过」改为最终构建成功并完整记录尝试，增加 replacement/orig 参数及 orig 回填验收。以上修改均属任务书精确补强，不扩大实施范围，不要求重开 P3。审查依据：本轮提交的 054-IMPL1 任务书及其中列明的 P3-CORRECTION 接线依据；此裁决是任务书审查，不代表已对工程源码或二进制执行独立核验。

---

## 8. revision

task_id: 048 · task_revision: 054-IMPL1
