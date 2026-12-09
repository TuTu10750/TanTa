# 任务 FLEX Stage 1 修复 · 一次真机复测验证候选 A 并修 A、B 两处（iOS 27 列表堆左上角）

- task_id: FLEX Stage 1 修复 · build tag `FLEX-S1F1-20261209`
- 基线：TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib`，1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（arm64 单架构，install name `/usr/lib/FLEX.dylib`，`_OBJC_CLASS_$_FLEXManager` 可见；Stage 0 重试验收已独立核对，见 §0.1）；FLEX 上游提交 `63a6f58`（2026-06-11，完整 hash `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`，提交时间 2026-06-11 15:33:57 -0500；**不许换基线**，不要用 release 5.22.10，那是 2022-10-20 的旧版）；Ai-TuTu `projects/flextest/` 现状（Stage 1 提交 `12541bb`，父 `c970870`，只动 `projects/flextest/` 12 个文件；`d6b23c4` 只改 control）
- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage1-fix.md`
- 编译：沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Theos `/root/theos`，iPhoneOS16.5.sdk，clang 18.1.3），不走 GitHub Actions；修复测试包归档 TanTa `bluedhush-exchange/builds-flex/stage1/`（见 §0.4）
- **本轮目标只有一个：在 Arue 的 iOS 27 真机上一次复测同时做两件事——① 用验证日志钉死候选 A（explorerWindow 是不是用了小球窗口的 bounds 创建）；② 应用 A、B 两处调用侧修法，看 FLEX 工具条能不能正常铺开。** 仍是最小测试 tweak，不接增强分类球、不做 `BHSwitch_flex_debug` 开关、不做面板集成、不改 BluedHush 主工程的任何功能逻辑（那是 Stage 2 的活）。**Arue 2026-12-09 15:44 下令“都修”：A、B 两个候选一起修。** 两处修法都无效就停手等父侧决策，不许再叠加第三种修法（见 §3.2）。

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮的对照已做完，就是根因调查报告（见 §0.1）与 Stage 1 的结论（见 §0.2），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄 Enhancer M-2~M-6 替换逻辑导致栈溢出闪退的教训仍有效）。**适用范围写清楚：FLEX 是第三方开源库（BSD 3-clause），不是原版 BluedHush 插件**——本轮不改 FLEX 源码、不抄原版插件的任何实现；两处修法都在调用侧（FLEXTest 自己的代码里）做，不动 FLEX 的类与方法。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号、SHA、大小一律以实测为准，禁止凭记忆写。本任务书 §0.5 的清单是起草分身对根因报告与 Stage 1 验收报告逐项复核的（报告 SHA 见 §0.5）；凡写了行号、文件数的，都是实测过的；凡没写行号的，执行时先 grep / `find` 再动手。
- 提交口径：结果文件写清五句话——libFLEX.dylib 取自 TanTa 哪个路径（SHA + 大小）、修复测试 tweak 的代码提交（Ai-TuTu 哪个提交，见 §1.3）、沙箱里编出的修复测试包是哪个 SHA、TanTa 归档的修复测试包是哪个 SHA、Stage 1 测试包的 SHA（`c8e53c1e…`，见 §0.2）以便对照；沙箱产物 SHA 与 TanTa 归档 SHA 必须一致，不一致写清原因。**推送时间以 GitHub API / 提交时间为准**（Stage 0 的 L-1：结果文件写 13:22，API 实测提交时间是 13:18:16 CST，差 4 分钟；本轮不许再写错）。
- 同一修法最多两轮：**本轮是 FLEX 修复第 1 轮**；若本轮两处修法都无效，停手等父侧决策，不许自行开第 2 轮修法、不许叠加第三种修法（见 §3.2）。

### 0.1 对照依据：根因调查报告（本轮任务书的唯一依据，§5/§8）

根因调查报告 `flex-list-pileup-root-cause.md`（437 行，34,075 B，SHA-256 `bd507456b18369c38832f72aa009438273de8afc1b88bf696c6eb591b7eac1c9`；基线 FLEX `63a6f58` 已本地核对 hash 与提交时间一致）：

1. **最可能根因（候选 A，可能性高）**：`FLEXManager.m:55` 的 explorerWindow 懒加载 getter 只用创建那一刻 `FLEXUtility.appKeyWindow.bounds` 定一次 frame，`showExplorer`（`:73-82`）与 `hideExplorer`（`:84-85`）只改 `hidden`，全仓库没有任何代码重算 explorerWindow.frame。第一次 `showExplorer` 时若 keyWindow 不是 Blued 主窗（440×956）而是某个 40×40 / 56×56 的小球窗口，explorerWindow 就永远只有那么大，工具条 5 个按钮宽被压成 0 或负数，5 枚 18pt 图标 + 5 行 12pt 标题全挤在左上角。几何推演吻合：40×40 情形算出堆叠区 x≈31–49、y≈65–109，实测黑块 x 29.3–52、y 59.7–95.3，下方 “C” 痕（103–112）正好是按钮底部居中的标题残笔。工具条几何常数：`flex_toolbarTopMargin` 默认 100（`NSUserDefaults+FLEX.m:56-61`）、工具条高约 74pt（`FLEXExplorerToolbar.m:311-318` 的 `sizeThatFits:`）、拖拽柄宽 42pt（`FLEXResources` 3x 图 126×30px）、`kToolbarItemHeight` = 44。
2. **旁证（主窗确实不是 keyWindow）**：`BHOverlay-be8560be.log` 里主窗（440×956，`BluedBaseTabbarController`）在 15:13:20/24/28/32 四次采样 `key=0`。**诚实边界**：日志没有列出当时到底哪个窗口是 key，“是 40×40 球窗”这一步是几何推断而非实测，本轮 §1.1 的验证日志就是为了把这一步钉死。
3. **上游先例（Issue #655）**：FLEX Issue #655 “FLEX toolbar collapses to the left”（2023-02-14，2024-08-25 关闭），https://github.com/FLEXTool/FLEX/issues/655 。2025-12-08 与 2025-12-29 的两条评论确认“showExplorer 时窗口未就绪 → 工具条塌到左侧”的机制。我们的情形是同一机制的变体：不是“启动太早”，而是“运行时 keyWindow 被小球窗口占了”。
4. **第二候选（候选 B，可能性中，作为叠加因素）**：`FLEXExplorerToolbar.m:50-56` 的工具条背景在 iOS 26+ 用 `UIGlassEffect`（PR #737，2026-04-02 合并，https://github.com/FLEXTool/FLEX/pull/737），玻璃要采样所在窗口背后的内容；在 dlopen 注入的独立小窗口里可能采不到宿主内容而退化成黑底。**只解释“为什么是黑的”，解释不了“为什么只有 23pt 宽”**，须叠加在 A 之上才完整。12 处 `@available(iOS 26, *)` 全清单见根因报告 §6；除工具条玻璃外，其余与本次黑块无关。
5. **验证方案（根因报告 §8，本轮照搬）**：沙箱侧无法验证（没有 iOS 运行时）；验证必须上真机，只需要一次、只加日志。判定表见本任务书 §3.3。
6. **修复量级（根因报告 §9）**：小。候选 A 的调用侧修法不改 FLEX 源码（show 前保证全屏 frame 或先把主窗设回 key），FLEX 内修法也只有 `FLEXManager.m:55` 一处；候选 B 是工具条背景一处分支降级。**本轮只做调用侧修法，不改 FLEX 源码**（FLEX 内修法是备选，本轮不做）。

### 0.2 Stage 1 的结论（本轮的全部问题输入）

Stage 1 沙箱侧验收通过（`flex-stage1-verification-summary.md`，96 行，15,678 B，SHA `789f3e209b775daead5f888d55b6836673b673fe7fa59d995f22c9bf49e25c7f`；0 致命、0 中危、5 低危；测试包 TanTa `builds-flex/stage1/FLEXTest.deb`，512,868 B，SHA `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f`；Ai-TuTu 提交 `12541bb` / `d6b23c4`；推送 `dd9595a`，API 实测 2026-12-09 14:57:55 CST）。Stage 1 真机侧分析（`flex-stage1-device-analysis.md`，166 行，18,076 B，SHA `3c367b7b35dd736cd2e8ca059cefe8cb009e4eb4bca1a51470e05529968c4cda`）：

- **Stage 1 真机侧结论：未证实**（不是通过，也不是不通过）。C-2 三项：① 未证实（dlopen 层过，渲染层未证实；私 API 未证实）；② 通过（候选 A 路径 `/Blued.app/Frameworks/libFLEX.dylib` 过 amfi）；③ 未完全证实。
- 真机实测（`BHFlexTest.log`，22 行，1,423 B）：15:12:20 `%ctor`；15:12:21 测试球创建 level=2001；15:12:24 点球 → dlopen 候选 A 成功（`0x39993aab0`）→ `FLEXManager got` → `networkObserverEnabled=0` → `showExplorer called`；15:12:26 hide；15:12:27 show；15:12:44 hide；15:12:45 show。共 5 次点球、3 次 show、2 次 hide，**无闪退**。
- Arue 2026-12-09 15:24 亲口定论：**“flex打开就是左上角黑块，是列表全堆在一块了”**。四张截图左上同一位置黑块，黑像素数 3556 / 4224 / 4141 / 4140；REV20 对照截图（09:26，未装 FLEX）同一区域干净。黑块外框约 23×36 pt，位于 (29.3, 59.7) pt，下方 “C” 形小痕约 (26–32, 103–112) pt。屏幕 440×956 pt。
- 主插件未受影响：BHOverlay 日志（15:13:18–15:13:45，1,225 行）`error|exception|crash|abort` 全 0 行；header 稳在 277.0；蓝卡 hidden=1。**缺口**：FLEX 操作时间窗 15:12:20–15:12:45 的主插件日志缺失，只有 BHFlexTest.log 覆盖；本轮真机步骤里日志必须从启动开始记完整（见 §1.4）。
- Stage 1 测试 tweak 的结构（本轮改的起点，Ai-TuTu `12541bb`）：独立工程 `projects/flextest/`，3 类文件（`Tweak.xm` + `Makefile` + `control`，另有 `FLEXTest.plist` filter）；`%ctor` 只记日志 + 1 秒后建球；球 40pt 红色白字 `FLEX`，level 2001，可拖动，单击 toggle；dlopen 先 A（同目录 `dladdr()`）后 B（`/Library/Application Support/FLEXLoader/`）；`objc_getClass` 动态取类；show/hide 包在主线程 dispatch 里；只读 `flex_networkObserverEnabled`，不写。**注意 Stage 1 验收记下的粗糙边**：`gFTShown` 在 dispatch 后立即置位，若 show 失败下一次点按会走 hide 而不是重试 show——本轮修法代码里必须改掉这个语义（见 §1.1 第 5 条）。

### 0.3 C-2 剩余未知（本轮只回答这两项，不回答集成体验问题）

| # | 未知 | 本轮要给出的答案格式 |
|---|---|---|
| C-2①（续） | FLEX 工具条在 iOS 27 上能不能正常铺开、私 API `_statusBarWindow` 与 `_canAffectStatusBarAppearance` 是否存在 | 修法后工具条全宽可见、5 按钮可点、“views” 层级页能开（截图为证）即“能跑”；状态栏正常即私 API 未造成可见故障。仍只写“弹出来了”不算回答，必须有工具条全宽截图 + 层级页截图 |
| 候选 A 证实/证伪 | 第一次 showExplorer 时 keyWindow 是不是小球窗口、explorerWindow.frame 是不是同样小 | 按 §3.3 判定表，只取“证实”或“证伪”其一，附 §1.1 的验证日志逐行原文 |

**不回答的问题（本轮不许写进结果文件当结论）**：增强分类球接线好不好用、开关默认关合不合理、直达视图层级页顺不顺、FLEX 里的网络/堆/文件工具好不好用——这些是 Stage 2 / Stage 3 的事，本轮只字不提，只验上面两项。

### 0.4 回滚与归档基线

**当前设备应为 REV20**（条件交付，0 致命 0 中危 2 低危；三件套 deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`，在 `~/workspace/your_files/` 有存档；探针版 P-1 三件套在 `~/workspace/your_files/probe-p1/`，只用于采数据；TanTa `builds/` 里的探针版三件套 deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`）。**本轮修复测试包与 REV20 共存，不卸载 REV20、不覆盖 REV20**——修复测试包是独立包、独立 bundle ID（见 §1.3），装上去只多一个测试球，不动主插件的任何文件；测完卸载修复测试包即恢复，REV20 不用重装也能继续用（若修复测试包导致 Blued 异常，卸载后重装 REV20 恢复，见 §1.4 第 7 条）。

- 修复测试包归档到 TanTa `bluedhush-exchange/builds-flex/stage1/`：`FLEXTest-fix.deb`（含修复后测试 tweak dylib + 随包带的 `libFLEX.dylib` 副本，见 §1.3）。**不许覆盖 `bluedhush-exchange/builds-flex/stage1/FLEXTest.deb`**（Stage 1 的产物，覆盖即事故）；**不许覆盖 `bluedhush-exchange/builds-flex/libFLEX.dylib`**（Stage 0 重试的产物，覆盖即事故）；**不许碰 `bluedhush-exchange/builds/` 里的任何东西**（REV20/探针版三件套正在用，覆盖即事故）；**不许把修复测试包写进 `builds/`**。
- 修复测试包里的 `libFLEX.dylib` 副本必须与 `builds-flex/libFLEX.dylib` 的 SHA 一致（`ba7db9da…`），归档前核对，不一致就停下，先查是不是拷错了文件。
- 沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Ubuntu 24.04，新加坡节点）：真实配额按 cgroup 算——1.65 核 CPU、约 4.4 GiB 内存（`memory.max` 4724461568）、15 GiB 盘；`nproc` / `free` / `df` 报的 16 核 / 约 125 GiB / 876 GiB 是宿主机整机数字，**别按它规划**。编译用 `-j1` / `-j2`，编前先看 `memory.current`。工具链：clang 18.1.3、Theos `/root/theos`、iPhoneOS16.5.sdk、JDK 17。Minis 的安装指令在 `/var/minis/skills/altare-run/scripts/altare-run.sh`，免密通道已通。

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 根因调查报告 `flex-list-pileup-root-cause.md`（437 行，34,075 B，SHA `bd507456b18369c38832f72aa009438273de8afc1b88bf696c6eb591b7eac1c9`） | §2 渲染链走读（FLEXManager.m:51-60 / FLEXUtility.m:37-61 / FLEXExplorerToolbar.m:130-200 / 311-318）、§3 像素几何对照、§4 宿主侧证据（主窗 key=0 四次）、§5.1 候选 A（Issue #655）、§5.2 候选 B（FLEXExplorerToolbar.m:50-56，PR #737）、§6 12 处 iOS 26 清单、§8 验证方案、§9 修复量级与止损 | A（FLEX 源码直读 + 真机日志/截图实测 + 公开渠道核查） | §0.1 全部依据；§1.1–1.2 修法依据；§3.3 判定表 |
| 2 | Stage 1 真机侧分析 `flex-stage1-device-analysis.md`（166 行，18,076 B，SHA `3c367b7b35dd736cd2e8ca059cefe8cb009e4eb4bca1a51470e05529968c4cda`；结论未证实，C-2② 通过、①③ 未证实） | §1 日志、§3 黑块像素比对、§4 dump 盲区、§5 主插件未受影响 | A（真机日志/截图/dump 实测） | §0.2 全部依据；§1.4 真机步骤 |
| 3 | Stage 1 沙箱验收 `flex-stage1-verification-summary.md`（96 行，15,678 B，SHA `789f3e209b775daead5f888d55b6836673b673fe7fa59d995f22c9bf49e25c7f`；沙箱侧通过，0 致命 0 中危 5 低危） | §0 核查总表（deb 512,868 B SHA `c8e53c1e…`、dylib 53,268 B、filter plist、LICENSE 7 份）、§1 L-1–L-5 | A（代码 + 二进制核对） | §0.2 基线；§1.3 打包基线；§3.1 静态检查 |
| 4 | Stage 1 任务书 `task-flex-stage1-taskbook.md`（217 行，46,490 B，SHA `d05b290c3770bd1c4500eb9f77f4cff7afbcf7e891a6539de196d607e63af9c0`；tag `FLEX-S1-20261209`） | §1.1–1.3 步骤体例、§2 铁律、§3 验收体例、§4 交付口径 | A（起草实测） | 本任务书的格式参考；§2 铁律继承 |
| 5 | Stage 0 重试独立验收报告 `flex-stage0-retry-verification-summary.md`（100 行，12,721 B，SHA `d8af433aa9dfe1df3b99eda25bba9e40bc824dad6e0f7d25deff4dbbff3e95fb`；结论通过，0 致命 0 中危 3 低危；C-1 满足） | §0 核查总表（产物 SHA/大小/架构/符号/框架清单/`.a` 闭环） | A（代码 + 二进制 + 上游复核） | §0 基线；§1.3 落盘路径；§3 验收标准 |

## §1 任务（沙箱改测试 tweak → Arue 真机一次复测：验证日志钉死 A + 两处修法同测，缺一不可）

**总原则：只改测试 tweak，不改 FLEX 源码、不改主工程；验证与修法同一次复测做完，不分两轮。** 测试 tweak 里除了 Stage 1 已有的四件事（`%ctor`、测试球、`dlopen`、`showExplorer` / `hideExplorer`），本轮只加两件：① 验证日志（§1.1）；② 两处调用侧修法（§1.2 修法 A、§1.3 修法 B）。多一件即超范围。

### 1.1 沙箱：验证日志（钉死候选 A，加进 FLEXTest，不改行为，只记日志）

在点按回调里，dlopen 成功后、`showExplorer` 之前，和 `showExplorer` 之后，各打一组日志（日志文件仍用 `BHFlexTest.log`，与主插件的 `BHOverlay.log` 分开；每行带时间戳精确到秒与进程名；日志从 App 启动开始记，不许只截尾巴）。以下每行必须有，缺一行即验收缺证据：

1. **show 前——全部窗口清单**：遍历 `UIApplication.sharedApplication.windows`，每行打印：`class / frame / windowLevel / hidden / isKeyWindow`。**这一组是钉死 A 的决定性证据**：15:12:24 那一刻到底哪个窗口是 key、它多大，就看这一组。另单列一行 `appKeyWindow` 的 class 与 bounds（与窗口清单对照——`FLEXUtility.appKeyWindow` 认的就是 `UIApplication.keyWindow`，见根因报告 §2.2）。
2. **show 前——explorerWindow 创建前的状态**：`showExplorer` 之前，记一行“explorerWindow 是否已创建”（FLEXManager 的 explorerWindow 是懒加载，只创建一次；本次复测必须从杀进程重进开始，见 §1.4 第 1 条，否则上一次会话里已创建的小窗口会污染本次验证）。
3. **show 后——explorerWindow 与工具条的 frame**：`showExplorer` 之后立即打印：`explorerWindow.frame`、`explorerViewController.view.bounds`、`view.safeAreaInsets`、`explorerToolbar.frame`、5 个 toolbar item 各自的 frame、`dragHandle.frame`。explorerWindow 的取法：先查 FLEX 公开头文件 `FLEXManager.h` 里 `explorerWindow` 是否暴露——暴露了就直接取；没暴露就用 `valueForKey:@"explorerWindow"` 或在 `UIApplication.windows` 里按 `FLEXWindow` 类扫出来。**三种取法只许用调用侧运行时手段，不许改 FLEX 源码、不许给 FLEX 的类加方法。**
4. **show 后——修法 A/B 的生效记录**：修法 A 改了 frame 的，记 `frame before=<…> after=<…>`；修法 B 换了 effect 的，记 `glass replaced count=<n> before=<类名> after=<类名>`（见 §1.2 第 4 条、§1.3 第 4 条）。改没改、改了几处，都要写进日志，不许只写“已修复”。
5. **Stage 1 的粗糙边必须改掉**：`gFTShown` 不许在 dispatch 后立即置位。改成：只在 `showExplorer` 真正调完且无异常后置位；若 show 失败（抛异常或 explorerWindow 仍是小尺寸），下一次点按必须重试 show，而不是走 hide。**toggle 语义以实际状态为准，不以标志位为准。**

### 1.2 沙箱：修法 A（必做，不改 FLEX 源码；必须发生在第一次 showExplorer 之前）

**修法目标**：第一次 `showExplorer` 时，explorerWindow 按当前 scene/screen bounds 全屏创建（440×956），而不是按某个小球窗口的 bounds 创建。**时机是铁律**：explorerWindow 是懒加载只创建一次，修复必须发生在第一次 `showExplorer` 之前；一旦它已用小 bounds 创建出来，事后任何 frame 重设都救不回来，必须杀进程重进（见 §1.4 第 1 条）。

1. **A1——先把主窗设回 key**：点按回调里，在 dlopen 成功、`FLEXManager` 取到之后、第一次访问 explorerWindow 之前，先找到 Blued 主窗（`rootViewController` 是 `BluedBaseTabbarController`、bounds 为全屏 440×956 的那个窗口），对它调 `makeKeyWindow`。目的：让 `FLEXUtility.appKeyWindow`（认 `UIApplication.keyWindow`，根因报告 §2.2）在 explorerWindow 懒加载创建的那一刻返回主窗 bounds。日志记一行 `[BHFlexTest] key restored to host window=<class> bounds=<…>`；若找不到全屏主窗，记 `[BHFlexTest] key restore failed: no fullscreen host window` 并继续走 A2，不许停。
2. **A2——show 前强制重设 explorerWindow.frame**：第一次 `showExplorer` 之前，先访问 explorerWindow（触发懒加载创建），立即把它的 frame 设为当前 foreground `UIWindowScene` 的 bounds（取 `keyWindow.windowScene` 或 `UIApplication.sharedApplication.connectedScenes` 里 foregroundActive 的 scene；若取不到 scene，退回 `UIScreen.mainScreen.bounds`；取了哪条写进日志）。同时若 `explorerWindow.windowScene` 为空，补上主窗的 `windowScene`。日志记一行 `[BHFlexTest] explorerWindow frame set to <…> from <scene/screen>`。**注意顺序**：A1 必须在第一次访问 explorerWindow 之前（A1 晚了，懒加载已用小 bounds 建完，A2 的 frame 重设是事后补救——本次复测里若 A1 已晚，A2 仍要做并记下顺序，验收时按 §3.3 判定）。
3. **A1/A2 都不许碰 FLEX 源码**：不许改 `FLEXManager.m:55`、不许改 `FLEXUtility.m:37-61`、不许给 `FLEXManager` 或 `FLEXWindow` 加分类/方法；只在 FLEXTest 自己的点按回调里做。**不许用 swizzle**（不 hook FLEX 的任何方法）。
4. **修法 A 的生效判定写进日志**：`showExplorer` 之后（§1.1 第 3 条那组日志里），`explorerWindow.frame` 必须是全屏（440×956，允许 ±1pt 浮点误差）；不是全屏即修法 A 未生效，结果文件里写清 `frame before/after` 与 A1/A2 各自的日志行，不许写“已修复”了事。

### 1.3 沙箱：修法 B（必做，不改 FLEX 源码；showExplorer 之后做）

**修法目标**：工具条背景的 `UIGlassEffect` 在 dlopen 的独立小窗口里采不到宿主内容退化成黑底时，把它换成普通模糊或不透明底色，保证工具条在 iOS 27 注入窗口上可见。**只解释颜色，不解释宽度**——修法 B 单独不能修好堆叠，必须与修法 A 叠加（根因报告 §5.2）。

1. **时机**：`showExplorer` 之后做（工具条在 `FLEXExplorerViewController.viewDidLoad` 里才创建，show 之前遍历不到它）。在主线程做；若 `showExplorer` 后立即遍历时工具条还没建完，下一 runloop 再试一次（`dispatch_async(dispatch_get_main_queue(), ...)` 兜一层），两次都记日志。
2. **做法**：从 explorerWindow 的视图层级递归遍历，找到全部 `UIVisualEffectView`，其中 `effect` 的类名含 `Glass`（即 `UIGlassEffect`，iOS 26+ 才有，判断时用 `@available(iOS 26, *)` 守卫，不许在低系统上直接引用该类）者，把 `effect` 换成 `[UIBlurEffect effectWithStyle:UIBlurEffectStyleSystemMaterial]`；若换完仍全黑，再把该 view 的 `effect` 置 nil 并设 `backgroundColor` 为不透明底色（`[UIColor systemBackgroundColor]` 或 FLEX 的 `secondaryBackgroundColorWithAlpha:1.0`，二选一，写清走了哪种）。**只动调用侧运行时遍历，不改 FLEX 源码、不改 FLEX 的类、不给 FLEX 的类加方法、不 swizzle。**
3. **范围**：只遍历 explorerWindow 自己的视图层级（工具条及其子视图），不许遍历宿主主窗的视图层级；只换 `UIVisualEffectView` 的 effect，不许动其他 view 的属性；不许动 `FLEXExplorerToolbar` 的 frame、约束或布局代码（布局是修法 A 的事）。
4. **生效记录**：日志记一行 `[BHFlexTest] glass replaced count=<n> before=<UIGlassEffect> after=<UIBlurEffect/nil+opaque>`（n 为实际换掉的个数，0 也要写 0）；若一个都没找到，记 `[BHFlexTest] glass replaced count=0 (no UIGlassEffect found)`，不许写“已处理”。
5. **每次 show 都做**：修法 B 在每次 `showExplorer` 之后都跑一遍（工具条可能在 hide/show 循环里重建），每次都记 §1.3 第 4 条那行日志。

### 1.4 沙箱：打包成可自签安装的修复测试包（与主插件不冲突，可卸载、不覆盖）

1. **包信息（写死）**：包名仍 `com.aitu.bluedhush.flextest`（与主插件 `com.aitu.bluedhush` 不冲突）；版本 **`1.0.0-2`**（与 Stage 1 的 `1.0.0-1` 区分，写错版本即不可交付）；tweak 名仍 `FLEXTest`；描述写清“FLEX Stage 1 修复验证用测试包（修法 A 窗口全屏 + 修法 B 玻璃降级），测完即卸载，不含任何 BluedHush 功能”。**不许用主插件的包名、版本号、tweak 名**，不许把修复测试包写成正式功能。
2. **代码基线**：在 Ai-TuTu `projects/flextest/` 的 Stage 1 提交 `12541bb`（父 `c970870`）之上改，只改测试 tweak 自己的文件（`Tweak.xm` 为主，`Makefile` / `control` 只改版本号与描述）；**不许动 `projects/bluedhush/` 下的任何文件**；不许把 FLEX 源码拷进测试工程；测试 dylib 与 FLEX 仍零链接依赖（只 `dlopen` + `objc_getClass`，见 Stage 1 任务书 §1.1）。
3. **目标应用**：只在 Blued 里加载。filter 只写 `com.danlan.xiaolan`（Blued 7.50.3 主 bundle；plist 里另有 `com.bluecity.blued`，filter 以 `com.danlan.xiaolan` 为准，写清只写了这一个）。其他 App 里不加载、不建球、不记日志。
4. **打包方式**：沿用 Stage 1 的打包方式（Theos `make package`，dylib 不签名，Arue 按装 REV20 的同一流程自签安装——**不新发明安装流程**）。`ARCHS=arm64`，只编 arm64 单架构；`TARGET := iphone:clang:latest:7.0`（与 BluedHush 主工程同口径）。
5. **包内容**：修复后测试 tweak dylib（`FLEXTest.dylib`）+ `libFLEX.dylib` 副本（与 `builds-flex/libFLEX.dylib` 的 SHA 一致，`ba7db9da…`，归档前核对，见 §0.4）+ LICENSE 文本（FLEX 主 LICENSE + 6 份第三方 LICENSE，沿用 `builds-flex/` 里已归档的那 7 个文件，不许只附主 LICENSE）。**包里不许含 BluedHush 主插件的任何文件**（不含 `BluedHush.dylib`、`BluedHush.plist`、不含任何 BH* 开关定义）。
6. **构建命令原文必须进日志**：完整编译命令 + 完整打包命令 + 全部 stdout/stderr 原文（吸取 Stage 0 重试 L-3 的教训，不许只留一行 `Linking ...`）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
7. **归档**：编出的 `FLEXTest-fix.deb` 归档到 TanTa `bluedhush-exchange/builds-flex/stage1/FLEXTest-fix.deb`；归档前核对 SHA 与沙箱产物 SHA 一致；同时把修复后测试 tweak 的 dylib 单独归档一份 `builds-flex/stage1/FLEXTest-fix.dylib`（SHA 写进结果文件，方便父侧单独核对）。**不许覆盖 `builds-flex/stage1/FLEXTest.deb`、不许覆盖 `builds-flex/libFLEX.dylib`，不许碰 `builds/`。**

### 1.5 真机：Arue 的步骤（照着做，每步留证据）

Arue 在 iOS 27 真机上做，Blued 7.50.3，设备上应装着 REV20（见 §0.4）。**以下 8 步按顺序做，一步留一个证据，跳步即证据缺口**：

1. **杀进程重进**：先把 Blued 进程杀掉再重进（explorerWindow 懒加载只创建一次，不杀进程测不到修法 A 前后的差别；Stage 1 那轮的窗口状态会污染本次验证）。证据：`BHFlexTest.log` 从启动开始的完整日志（首行是 `[BHFlexTest] ctor`，不截断）。
2. **装修复测试包**：按装 REV20 的同一流程自签安装 `FLEXTest-fix.deb`（先卸载 Stage 1 的 `FLEXTest` 1.0.0-1，再装 1.0.0-2；不卸载 REV20，不覆盖任何东西）。证据：安装成功的截图（或安装器显示已安装 1.0.0-2 的截图）。
3. **进 Blued，看球**：打开 Blued，进身边页，看屏幕右下角有没有 40pt 红色 `FLEX` 测试球。证据：截图一张（球在右下角看得见）+ `BHFlexTest.log` 里有 `[BHFlexTest] ctor` 这一行。
4. **点球，开 FLEX**：点一下测试球，等 FLEX 工具条弹出来。证据：截图一张（FLEX 工具条在屏幕顶部，Blued 身边页在下面）+ 日志里的 `[BHFlexTest] dlopen ok`、`[BHFlexTest] FLEXManager got`、`[BHFlexTest] showExplorer called` 三行 + `[BHFlexTest] networkObserverEnabled=0` 这一行 + §1.1 的验证日志组（窗口清单 + explorerWindow.frame + toolbar.frame + 5 个 item 的 frame）。**这一步同时完成两件事：验证日志钉死候选 A（§3.3），修法 A/B 后的工具条状态（§3.2）。**
5. **工具条能不能用**：看工具条 5 个按钮是不是全宽排开、字清不清楚、背景透不透（修法 B 的效果）；点一下工具条上的 Views，进层级页，看身边页的 view 树能不能列出来、行是不是正常排列。证据：工具条全宽截图一张 + 层级页截图一张 + 状态栏正常的截图一张（状态栏正常即私 API 未造成可见故障；状态栏错位/消失或一开层级就闪退，记下来走 §1.6）。
6. **层级不冲突**：FLEX 开着的时候，看测试球还在不在 FLEX 工具条上面（球 2001 > FLEX 1999，球应该在上面看得见）；再点一下测试球，看 FLEX 能不能关掉（toggle 关）。证据：FLEX 开着时球在上面的截图 + 点球后 FLEX 关掉、回到 Blued 身边页的截图 + 日志里的 `[BHFlexTest] hideExplorer called` 这一行。
7. **Blued 是否正常**：FLEX 关掉后，在身边页下拉刷新一次，看列表能不能刷出来、头像能不能加载；再进一次聊天列表，看有没有闪退。证据：刷新后的身边页截图 + 日志里无闪退记录。**这一步是“FLEX 没把 Blued 搞坏”的证据**，不是集成体验验收。
8. **卸载修复测试包、恢复**：卸载 `FLEXTest` 修复测试包（只卸这一个，不动 REV20）；卸载后重进 Blued，看身边页是否正常、测试球是否已消失。证据：卸载后的 Blued 截图（无测试球）+ 一句话“已卸载，Blued 正常”。**若修复测试包导致 Blued 异常且卸载后仍异常，重装 REV20 恢复（REV20 三件套在 `~/workspace/your_files/`，见 §0.4），并把异常写进结果文件。**

### 1.6 失败路径（三种失败，分别写清要记什么，不许自行绕过去）

1. **修法 A 未生效（窗口仍小）**：`showExplorer` 之后 `explorerWindow.frame` 仍不是全屏（不是 440×956）。结果文件里写清：① §1.1 的窗口清单逐行原文（当时哪个窗口是 key、它多大）；② A1 的日志行（主窗设回 key 成功还是失败）；③ A2 的日志行（frame before/after 各是多少、从 scene 还是 screen 取的 bounds）；④ `explorerToolbar.frame` 与 5 个 item 的 frame（堆没堆）。**不许再叠加第三种修法**（例如不许改 FLEXManager.m:55、不许 swizzle、不许换 API），失败就停，写进结果文件等父侧定夺。
2. **修法 B 未生效（工具条仍全黑）**：窗口已全屏、工具条已全宽，但背景仍纯黑不透、字看不清。结果文件里写清：① §1.3 第 4 条的日志行（换了几个、换成什么）；② 工具条全宽但全黑的截图；③ 是 `UIGlassEffect` 没找到（count=0）还是换了仍黑。**不许再叠加第三种修法**，失败就停，写进结果文件等父侧定夺。
3. **一弹就闪退**：FLEX 一弹出来 Blued 就闪退。结果文件里写清：① `.ips` 崩溃日志全文（Arue 在手机上导出，发到旁聊，Minis 收到后贴进结果文件；没有 `.ips` 就写“Arue 未提供 .ips”，不许编一个）；② 闪退前最后 20 行 `BHFlexTest.log` 原文；③ 闪退时开没开网络监控（必须是没开，见 §2 新铁律 ㉛；若发现是网络监听被误开了，先写清是谁开的、怎么开的，再停）。**不许 Minis 自行改 FLEX 源码或改签名方式绕过去**；闪退就停，写进结果文件等父侧定夺。
4. **三种失败的共同点**：失败不是结论缺口——把上面要求的证据写齐了，失败本身就是本轮的交付物（见 §3.2）；**证据没写齐（缺窗口清单、缺 frame before/after、缺 `.ips`、缺最后 20 行日志）才算本轮没完成。**

### 1.7 构建日志（沙箱侧，编出来才归档；日志无论编出编不出都要推）

1. 最终版的完整构建输出（编译命令原文 + 打包命令原文 + 全部 stdout/stderr 原文）必须随结果文件一起推上 TanTa——放在结果文件附录里，或单独推 `bluedhush-exchange/results/task-flex-stage1-fix-build.log`（路径写进结果文件）；**不许只留沙箱 SHA 指纹**（Stage 0 的 L-2、Stage 0 重试的 L-3，本轮不许重犯）。
2. 中间迭代的日志至少列 SHA 指纹与沙箱路径，最终版的完整输出必须上 TanTa。
3. 编不出则不归档修复测试包（§1.4 第 7 条跳过），但日志照第 1 条推（最终版的完整输出同样要上 TanTa）。

## §2 铁律（REV19/REV20 铁律继承 + Stage 0 的 4 条 + Stage 0 重试的 2 条 + Stage 1 的 3 条 + 本轮新增 3 条）

继承（Stage 1 任务书 §2 逐条仍有效，执行时先读一遍再动手；与本轮无关的条目——例如 BHLog 格式串、sweep 守卫、height 回调禁调 `cellForRowAtIndexPath:`——本轮不写 BluedHush 代码，不触发，但铁律本身仍有效）：
- 原工程资料只作排错对照，不直接照抄；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规）。**本轮适用范围见 §0.0**：FLEX 是第三方开源库，不是原版插件；本轮不改 FLEX 源码、不抄原版插件实现。
- 同一修法最多两轮（**本轮是 FLEX 修复第 1 轮**）；写 replacement 前先查 076 表（本轮不写 replacement，不触发）；计数必须当天重算，不许沿用旧算式；**结果文件必须写 TanTa 推送提交**（推送时间以 GitHub API / 提交时间为准，见 §0.0）。
- 不许碰 LiveContainer（Ai-TuTu `projects/livecontainer-autopip/`，Arue 2026-12-05 说过不汇报也不碰）；不许碰 Ai-TuTu 里其他项目的文件夹与仓库根目录外的配置；Minis 结果文件执行完立即推，不等审过。

Stage 0 新增（4 条，继续有效，违反即不可交付）：
- **新铁律 ㉓：不改 FLEX 源码。** 任何一个 .m / .h / .mm / .c 都不许改（改一行即分叉，以后没法跟上游）；编译错误只记不改；需要改源码才能编过时，停下写进结果文件等父侧定夺。
- **新铁律 ㉔：不碰 BluedHush 主工程。** Ai-TuTu `projects/bluedhush/` 下的任何文件（`Tweak.xm`、`BHOverlay.m`、`Makefile`、开关定义、面板代码）一律不动；本轮不产生 BluedHush 代码提交、不产生 BluedHush 三件套；`builds/` 里的探针版三件套不许覆盖。
- **新铁律 ㉕：不碰 instructions.md 以外的 TanTa 路径。** 本轮只写三处：结果文件 `bluedhush-exchange/results/task-flex-stage1-fix.md`、产物目录 `bluedhush-exchange/builds-flex/stage1/`、构建日志 `bluedhush-exchange/results/task-flex-stage1-fix-build.log`（见 §1.7）；`instructions.md`、`README.md`、其他 `results/` 文件、`builds/`、`builds-flex/libFLEX.dylib`、`builds-flex/stage1/FLEXTest.deb` 一律不碰。
- **新铁律 ㉖：行号、SHA、大小全部实测。** 结果文件里的每一个数字（文件数、行数、字节数、SHA-256、SDK 版本、clang 版本、编译耗时、推送时间）都要有实测命令与输出作依据；凭记忆写的数字一律按错算。

Stage 0 重试新增（2 条，继续有效）：
- **新铁律 ㉗：`.a` 来源只认 LLVM 官方发布包。** 本轮不用 `.a`（不重新编 FLEX），但 `libFLEX.dylib` 只认 `builds-flex/` 里 Stage 0 重试编出的那一个（SHA `ba7db9da…`）；不许 Minis 自己重编一个顶替、不许从别处下一个 dylib 顶替。
- **新铁律 ㉘：不许写 shim。** 本轮不链接 FLEX，不触发；但测试 tweak 里不许出现任何 `__isPlatformVersionAtLeast` 的自实现。

Stage 1 新增（3 条，继续有效）：
- **新铁律 ㉙：不接面板、不做开关。** 不许动增强分类球、不许加任何 `BHSwitch_*` 开关（`BHSwitch_flex_debug` 是 Stage 2 的活）、不许动主插件的入口球与面板代码；测试球是测试 tweak 自己的 40pt 红球，与主插件的球无关。
- **新铁律 ㉚：测试包不许写成正式功能。** 修复测试包的包名、版本、描述必须写清是“Stage 1 修复验证用，测完即卸载”（见 §1.4 第 1 条）；不许把它当成 BluedHush 的新功能交付、不许写进主插件的更新说明、不许在结果文件里声称“FLEX 已集成”。
- **新铁律 ㉛：不许开网络监控。** 测试 tweak 不许调 `setNetworkDebuggingEnabled:YES`、不许写 `flex_networkObserverEnabled = YES`、不许在真机步骤里打开 FLEX 的网络工具页；每次打开 FLEX 前必须读一次 `flex_networkObserverEnabled` 并记进日志（必须是 0，见 §1.5 第 4 条）；若发现它是 1，先停下写进结果文件，不许继续测。

本轮新增（3 条，违反即不可交付）：
- **新铁律 ㉜：修法 A 必须发生在第一次 showExplorer 之前。** explorerWindow 是懒加载只创建一次；A1（主窗设回 key）必须在第一次访问 explorerWindow 之前，A2（frame 重设）必须在第一次 `showExplorer` 之前。事后补救无效——若日志证明 A1 做晚了，写清顺序并判修法 A 未生效，不许事后改 frame 冒充修好。
- **新铁律 ㉝：只动调用侧运行时，不动 FLEX 的类与方法。** 修法 A 只在 FLEXTest 自己的点按回调里调 `makeKeyWindow` / 设 frame；修法 B 只递归遍历 explorerWindow 的视图层级换 effect。**不许 swizzle、不许给 FLEX 的类加分类或方法、不许改 FLEXManager.m:55 与 FLEXExplorerToolbar.m:50-56。**
- **新铁律 ㉞：两处修法都无效就停，不许叠加第三种修法。** 本轮只验 A、B 两处；A 证伪则修法 A 无效、只看 B；两处都无效就停手等父侧决策。**不许自行开第 2 轮修法，不许改 FLEX 源码绕过去，不许换签名方式绕过去。**

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **基线对**：`libFLEX.dylib` 取自 TanTa `builds-flex/libFLEX.dylib`，大小 1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（§1.4 第 5 条归档前已核对）；FLEX 上游 `63a6f58`，2026-06-11 15:33:57 -0500（§0 任务头）；测试 tweak 代码基线是 Ai-TuTu `projects/flextest/` 的 Stage 1 提交 `12541bb`（§1.4 第 2 条）。
- **测试 tweak 对**：独立工程、独立目录（不在 `projects/bluedhush/` 里）；只有 Stage 1 的四件事 + 本轮新增的两件（验证日志 §1.1、修法 A §1.2、修法 B §1.3）；**0 个 replacement**（grep 验证：`MSHookMessage` / `MSHookFunction` / `replace` 出现 0 次）；不 hook 任何 BD* 类；不含任何 FLEX 源文件（`find` 验证：工程里 `.m` / `.mm` / `.c` 只有测试 tweak 自己的 1 个）；**FLEX 源码 0 改动**（`git status` / `git diff` 对 `63a6f58` 干净）。
- **修法 A 对**：A1（主窗设回 key）与 A2（show 前重设 frame）都在第一次 `showExplorer` 之前（§1.2，铁律 ㉜）；代码里无 swizzle、无 FLEX 类修改（grep 验证：`method_exchangeImplementations` / `class_addMethod` / `FLEXManager.m` 修改 0 次）。
- **修法 B 对**：只遍历 explorerWindow 的视图层级换 `UIVisualEffectView` 的 effect（§1.3）；代码里无 FLEX 类修改、无 `FLEXExplorerToolbar` 的 frame/约束改动（grep 验证：`FLEXExplorerToolbar` 的 frame 赋值 0 次——frame 是修法 A 的事）。
- **toggle 语义对**：`gFTShown` 只在 show 真正成功后置位，show 失败下一次点按重试 show（§1.1 第 5 条）。
- **主线程对**：`showExplorer` / `hideExplorer` / 修法 A / 修法 B 全包在 `dispatch_async(dispatch_get_main_queue(), ...)` 里（§1.1、§1.2、§1.3）。
- **网络监控关**：代码里 `setNetworkDebuggingEnabled:YES` 出现 0 次；`flex_networkObserverEnabled = YES` 出现 0 次（§2 新铁律 ㉛）。
- **包信息对**：包名 `com.aitu.bluedhush.flextest`、版本 **`1.0.0-2`**、tweak 名 `FLEXTest`、目标 bundle 只有 `com.danlan.xiaolan`（§1.4 第 1–3 条）；包里不含任何 BluedHush 主插件文件。
- **日志已上 TanTa**：最终版完整构建输出已随结果文件推上 TanTa（附录或单独日志文件，见 §1.7），不许只留沙箱 SHA 指纹。
- **结果文件口径**：五句话提交口径齐全（libFLEX.dylib 的 TanTa 路径 + SHA、修复测试 tweak 的 Ai-TuTu 提交、沙箱修复测试包 SHA、TanTa 归档 SHA、Stage 1 测试包 SHA `c8e53c1e…`）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；节编号唯一且顺序正确。

### 3.2 三种结局（只取其一，写死）

| 结局 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **修复通过（FLEX 能用了）** | ① §3.3 里候选 A 的判定已出（证实或证伪，写清是哪一个）；② 修法后工具条全宽可见、5 个按钮可点（截图为证）；③ Views 层级页能打开、身边页 view 树能列出来、行正常排列（截图为证）；④ 状态栏正常（截图为证）；⑤ 点测试球能关 FLEX、回到 Blued 正常（截图 + `[BHFlexTest] hideExplorer called` 为证）；⑥ 测试球在 FLEX 打开时仍在上面看得见（截图为证）；⑦ 网络监控全程关（`networkObserverEnabled=0` 日志为证）；⑧ 身边页下拉刷新正常、无闪退（截图为证）；⑨ 修复测试包可卸载，卸载后 Blued 正常、测试球消失（Arue 一句话 + 截图为证） | C-2① 补上：iOS 27 上 FLEX 能跑、私 API 未造成可见故障；前置条件 C-2 满足；下一轮 Stage 2 接面板球与开关 | 下一轮写 Stage 2 任务书（增强分类球下加「调试」功能球 + 独立开关 `BHSwitch_flex_debug` 默认关 + `setSkippedViewPredicate` 排除 BH* 视图 + 启动时强制 `networkDebuggingEnabled = NO`） |
| **修复部分通过（A 证伪、只看 B）** | ① §3.3 判候选 A **证伪**（keyWindow 是主窗、explorerWindow.frame 是全屏，但工具条仍堆）；② 修法 B 之后工具条恢复全宽可见、5 按钮可点、层级页正常（截图为证）；③ 其余条件同“修复通过”的 ④–⑨ | 堆叠另有他因（转候选 B 或根因报告 §5.3 的候选 C），但工具条已可用；C-2① 补上 | 结果文件写清 A 证伪的证据与 B 生效的证据；下一轮是否开 Stage 2 由父侧定夺（需补一轮深挖再定） |
| **修复不通过（两处都无效）** | ① §1.6 的三种失败任一出现（修法 A 未生效 / 修法 B 未生效 / 一弹就闪退）；② 该种失败要求的证据已写齐（窗口清单逐行原文 / frame before/after / `.ips` + 最后 20 行日志）；③ FLEX 源码 0 改动、BluedHush 主工程 0 改动、测试 tweak 未自行改签名绕过 amfi、未叠加第三种修法 | FLEX 集成降级为「暂缓」，除非父侧另定方案（例如 FLEX 内修法、换触发方式——**本轮不许擅自换**，等父侧定夺） | 停，不要往面板接线；结果文件写清失败种与证据，等父侧定夺；止损线：两轮修不好就 shelve FLEX，回白块主线（根因报告 §9） |

### 3.3 候选 A 的判定表（结果文件里单列一节，只取“证实”或“证伪”其一）

| 日志结果 | 判定 | 下一步 |
|---|---|---|
| show 前窗口清单里 keyWindow 是 40×40/56×56 小球窗，且 `appKeyWindow.bounds` 同样小 | **A 证实** | 修法 A 是对症的；看 §3.2 里修法后工具条是否铺开 |
| show 前窗口清单里 keyWindow 是主窗（440×956），`appKeyWindow.bounds` 也是全屏 | **A 证伪** | 修法 A 无效、只看 B；转根因报告 §5.2（候选 B）或 §5.3（候选 C）深挖一轮 |
| show 后 `explorerWindow.frame` 是全屏、toolbar 全宽，但点 “views” 后列表才堆 | **C 浮现** | 按根因报告 §5.3 加 `tableView.frame` / `contentSize` / cell frame 日志再判；本轮先记，不展开 |
| 以上皆非 | — | 把 §1.1 的完整日志贴出来，重新排候选 |

### 3.4 判定

三种结局（修复通过 / 修复部分通过 / 修复不通过）只取其一，§3.1 的静态检查齐全，方可算本轮完成。**修不好不是失败，是结论**——把失败种与证据写清楚就是本轮的交付物，不许为了“修好”去改 FLEX 源码、改签名方式、换 API、开网络监控、叠加第三种修法。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage1-fix.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（验证日志逐行原文、修法 A/B 的代码位置与日志行、修法前后截图对照、窗口清单、打包命令与完整输出、Arue 真机步骤的逐条证据、或失败路径的证据）；候选 A 的判定（§3.3 的格式，只取证实/证伪其一，附日志原文）；C-2① 的回答（修法后工具条全宽截图 + 层级页截图 + 状态栏截图）；文件 SHA + 字节数复核表（实测，不许凭记忆）；五句话提交口径（libFLEX.dylib 的 TanTa 路径 + SHA、修复测试 tweak 的 Ai-TuTu 提交、沙箱修复测试包 SHA、TanTa 归档 SHA、Stage 1 测试包 SHA `c8e53c1e…`）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；时间线（沙箱编译/打包/归档/推送/Arue 真机五段时间自洽）；节编号唯一且顺序正确。
- 编译：沙箱 Altare sg-sgp04（Theos `make package`，见 §1.4 第 4 条），`-j1` / `-j2`（编前先看 `memory.current`；沙箱真实配额 1.65 核 / 约 4.4 GiB，别按 `nproc` 的 16 核规划）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
- 产物归档：编出则归档 TanTa `bluedhush-exchange/builds-flex/stage1/FLEXTest-fix.deb` + `builds-flex/stage1/FLEXTest-fix.dylib`（§1.4 第 7 条）；编不出则不归档，结果文件里写清失败路径（§1.6），但最终版构建日志照推（§1.7）。
- **Arue 真机证据的回传方式**：沿用之前 REV20/探针/Stage 1 的发证据方式——`BHFlexTest.log`（从启动开始的完整日志，不截断）、截图、触发前后的 view dump 直接发到本旁聊，不走别的渠道，不新发明。Minis 收到 Arue 发回的证据后，把证据逐条对进结果文件（哪条证据对应 §1.5 的哪一步，写清），再推结果文件；**Arue 还没发回证据，结果文件不许写“真机已验”**，只写沙箱侧已完成的部分，等证据回来了再补。
- **不产 BluedHush 三件套，不改主工程，不用回滚（除非修复测试包导致异常，见 §1.5 第 8 条）。** 结果文件里如实写：本轮不涉及 BluedHush 主工程；修复测试包测完即卸载。

## §5 未闭合（本轮不做，留给下一轮）

- **Stage 2**：接面板「增强」球 + 开关（增强分类球下加第 2 个功能球「调试」，2 字；点一下 = 面板收起 → dlopen（若未加载）→ showExplorer；再点球 = hideExplorer；独立开关 `BHSwitch_flex_debug` 默认关，关 = 球隐藏且 FLEX 不加载；入口日志按 §4.5；`setSkippedViewPredicate` 排除 BH* 视图；启动时强制 `networkDebuggingEnabled = NO`；连续开关 5 次无闪退）。**本轮不做。**
- **Stage 3**：直达视图层级 + 取证联动（`presentEmbeddedTool:[FLEXHierarchyViewController delegate:...]`；选中的 view 类名/frame 回写 BHOverlay.log）。**本轮不做。**
- **Stage 4**：验收与收尾（完整回归、deb 里附 FLEX LICENSE 与第三方 LICENSE、安装包体积增量写进报告）。**本轮不做。**
- fishhook 与宿主 App 的重复符号问题（Blued 是否静态链了 fishhook 未证实）：本轮只 dlopen 已编好的 dylib，不链接宿主；若 dlopen 时报重复符号，按 §1.6 第 1 条的失败路径写进结果文件，Stage 1 修复轮不展开。
- `.a` 的 arm64e 切片未单独验证（Stage 0 重试验收 §3 第 4 条；本轮不需要）。
- 任务书版本：FLEX-S1F1 起草 2026-12-09，基线 libFLEX.dylib（TanTa `builds-flex/`，SHA `ba7db9da…`）+ FLEX 上游 `63a6f58` + Ai-TuTu `projects/flextest/` Stage 1 提交 `12541bb`，tag `FLEX-S1F1-20261209`。**修复轮跑完之前不写 Stage 2 任务书。**
