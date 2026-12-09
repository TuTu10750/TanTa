# 任务 FLEX Stage 1 · 最小 tweak 真机验 libFLEX 能不能跑（iOS 27）

- task_id: FLEX Stage 1 真机验证 · build tag `FLEX-S1-20261209`
- 基线：TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib`，1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（arm64 单架构，install name `/usr/lib/FLEX.dylib`，`_OBJC_CLASS_$_FLEXManager` 可见；Stage 0 重试验收已独立核对，见 §0.1）；FLEX 上游提交 `63a6f58`（2026-06-11，完整 hash `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`，提交时间 2026-06-11 15:33:57 -0500；**不许换基线**，不要用 release 5.22.10，那是 2022-10-20 的旧版）
- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage1.md`
- 编译：沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Theos `/root/theos`，iPhoneOS16.5.sdk，clang 18.1.3），不走 GitHub Actions；测试包归档 TanTa `bluedhush-exchange/builds-flex/stage1/`（新建子目录，见 §0.4）
- **本轮目标只有一个：在 Arue 的 iOS 27 真机上，用一个最小测试 tweak 回答 C-2 的三项未知——FLEX 能不能跑、私 API 在不在、自签环境 dlopen 能不能过 amfi。** 只验能不能跑，不接增强分类球、不做 `BHSwitch_flex_debug` 开关、不做面板集成、不改 BluedHush 主工程的任何功能逻辑（那是 Stage 2 的活）。**三项未知里任何一项答不上来，本轮就不通过**，写清缺了哪项证据，等父侧定夺。

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮的对照已做完，就是集成研究与 Stage 0 / Stage 0 重试的结论（见 §0.1–0.3），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄 Enhancer M-2~M-6 替换逻辑导致栈溢出闪退的教训仍有效）。**适用范围写清楚：FLEX 是第三方开源库（BSD 3-clause），不是原版 BluedHush 插件**——本轮不改 FLEX 源码、不抄原版插件的任何实现，只是把已编好的 `libFLEX.dylib` 在真机上加载起来验一次；测试 tweak 的写法（`%ctor` + `dlopen` + `objc_getClass`）按我们自己的运行时机制写，不照搬 FLEXLoader 的 `%ctor` 自启逻辑（见 §1.1 第 5 条）。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号、SHA、大小一律以实测为准，禁止凭记忆写。本任务书 §0.5 的清单是起草分身对研究文件与两份验收报告逐项复核的（报告 SHA 见 §0.5）；凡写了行号、文件数的，都是实测过的；凡没写行号的，执行时先 grep / `find` 再动手。
- 提交口径：结果文件写清四句话——libFLEX.dylib 取自 TanTa 哪个路径（SHA + 大小）、测试 tweak 的代码提交（Ai-TuTu 哪个提交，见 §1.3）、沙箱里编出的测试包是哪个 SHA、TanTa 归档的测试包是哪个 SHA；后两者必须一致，不一致写清原因。**推送时间以 GitHub API / 提交时间为准**（Stage 0 的 L-1：结果文件写 13:22，API 实测提交时间是 13:18:16 CST，差 4 分钟；本轮不许再写错）。
- 同一修法最多两轮：**本轮是真机验证 spike，不是修法，不占修法轮次**；Stage 2 / Stage 3 / Stage 4 是下一轮的事（见 §5）。

### 0.1 Stage 0 重试的结论（C-1 已满足，本轮的全部问题输入）

Stage 0 重试结果文件（TanTa `bluedhush-exchange/results/task-flex-stage0-retry.md`，182 行，13,337 B，SHA `dbb3eb3eacf153c14653179639da08836b97040c32ae7eb2ef501d3ab5088fba`；推送提交 `d08f364`，API 实测 2026-12-09 14:18:48 CST；回填 `de5ee66`）与独立验收报告（`flex-stage0-retry-verification-summary.md`，100 行，12,721 B，SHA `d8af433aa9dfe1df3b99eda25bba9e40bc824dad6e0f7d25deff4dbbff3e95fb`），**判定：Stage 0 重试通过（编出），0 致命、0 中危、3 低危**。前置条件 **C-1 满足**，Stage 1 前置条件已具备。

验收实测值（本轮基线，照抄即错——照抄前先对一下验收报告 §0 核查总表）：

- 产物：TanTa `builds-flex/libFLEX.dylib`，**1,571,988 B**，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`，与结果文件声称完全一致（验收报告 §0 第 1–2 行）。
- 架构：Mach-O 64-bit **arm64 单架构**，thin，非 fat，magic `0xfeedfacf`（验收报告 §0 第 3 行）。
- 符号：symtab（941 个符号）里 `_OBJC_CLASS_$_FLEXManager` 与 `_OBJC_METACLASS_$_FLEXManager` 都在，类型 `0xf`，section 16（验收报告 §0 第 4 行）。
- install name：`LC_ID_DYLIB` = **`/usr/lib/FLEX.dylib`**（验收报告 §0 第 5 行；**这是 Theos 打包时定的 install name，不是真机落盘路径**——自签环境实际落盘路径与 dlopen 路径本轮再定，见 §1.2）。
- 框架：10 个全在——Foundation / CoreFoundation / UIKit / CoreGraphics / ImageIO / QuartzCore / Security / SceneKit 为 `LC_LOAD_DYLIB`（强加载）；**UserNotifications / AVFoundation 为 `LC_LOAD_WEAK_DYLIB`（弱加载）**；另多 1 个 WebKit 私有框架弱加载（`LC_LOAD_WEAK_DYLIB`，`/System/Library/PrivateFrameworks/WebKit.framework/WebKit`）。`otool -L` 里无 libclang_rt 动态依赖；`___isPlatformVersionAtLeast` 不是未定义符号（已静态编入）（验收报告 §0 第 6–8 行、§1 L-1）。
- `.a` 来源已闭环：LLVM 官方 `llvmorg-18.1.8` 包整包 838,639,376 B 下载实测，SHA `4573b7f25f46d2a9c8882993f091c52f416c83271db6f5b213c93f0bd0346a10`；包内 `.a` 437,424 B，SHA `44674d36b874b2cb761d9c9f5ec0382535fd9b9640122ad0925dca485499630f`，fat arm64+arm64e（验收报告 §0 第 16–17 行）。官方未公布该资产 SHA-256（Minis 已如实披露，验收报告 §0 第 18 行）——本轮不用再验 `.a`，只验真机。
- 干净重编：175/175，0 error，EXIT=0，14:07:11→14:14:03；构建日志 240 行已上 TanTa（验收报告 §0 第 11–12 行）。
- 3 条低危全是文档/证据口径缺口，不影响结论：L-1 弱加载未写明；L-2 增量首编无日志佐证；L-3 链接命令原文未在日志里回显（验收报告 §1）。**本轮吸取 L-3 的教训：测试 tweak 的完整构建命令必须写进结果文件或构建日志，不许只留一行 `Linking ...`。**
- FLEX 源码 0 改动（独立 clone 基线 hash/时间/干净状态全对）；BluedHush 主工程未碰；`builds/` 探针版三件套 SHA 未变（验收报告 §2 铁律复核）。

### 0.2 调研报告结论（本轮真机验的全部依据）

调研报告（`flex-integration-research.md`，358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`；结论“有条件能集成”，路线 A：FLEX 单独编 `libFLEX.dylib` + dlopen 按需加载，入口挂在面板「增强」分类球下新增的功能球上，默认不开）：

1. **公开 API（报告 §4.1，FLEXManager.h 全文已读）**：`[[FLEXManager sharedManager] showExplorer]` 打开工具条；`hideExplorer` 关掉；`toggleExplorer` 切换；`presentEmbeddedTool:` 直达某个工具页。**注意：`explorerWindow` 的 getter 里有 `NSAssert(NSThread.isMainThread, ...)`（FLEXManager.m:57）——`showExplorer` / `hideExplorer` 必须在主线程调用**，不要从后台线程或 `%ctor` 里直接调（本轮触发在球的点按回调里，本来就在主线程，见 §1.1 第 4 条）。
2. **dlopen 模式是 10 年的老路（报告 §7）**：XueshiQiao/FLEXLoader（★230，2026-09-06 仍更新）+ buginux/FLEXLoader（★70）就是 `%ctor` 读开关 → `dlopen(libFLEX.dylib)` → `[[FLEXManager sharedManager] showExplorer]`，同一套动作在越狱插件里跑了 10 年。buginux Tweak.xm:55-104 全文已读，是本轮最小 tweak 的结构参考（**只参考结构，不照抄自启逻辑**，见 §1.1 第 5 条）。
3. **没有 rootless / 自签环境的先例（报告 §7、§0.3）**：所有 loader 都写死 `/Library/Application Support/...`（rootful 越狱路径），例如 XueshiQiao 的 `dlopen(/Library/Application Support/FLEXLoader/FLEXDylib.dylib)`（报告 §7 表格行）。自签环境下 dylib 放哪、怎么签名、dlopen 能不能读到，是我们独有的坑，**本轮实测，不许抄答案**（见 §1.2）。
4. **私 API（报告 §3.3 第 4 条，带出处）**：`FLEXWindow.m:33-45` 的 `+initialize` 用 `class_addMethod` 给自己加 `_canAffectStatusBarAppearance` 与 `_canBecomeKeyWindow`（注释明说 "it is private API"）；`FLEXExplorerViewController.m:445-451` 的 `statusWindow` 在 iOS 16 以下用 `valueForKey:@"_statusBarWindow"` 取状态栏窗口。自签安装不走 App Store 审核，私 API 能跑，但 **iOS 27 上这些私 API 是否还在、无人验过**，本轮真机验（见 §1.4 第 3 条）。
5. **窗口层级不冲突（报告 §5，实测数字）**：FLEX explorerWindow level `UIWindowLevelAlert - 1` = **1999**，全屏，`pointInside` 只把工具条区域的触摸交给自己，其余漏给下层；我们的入口球窗口 gBHWindow level `UIWindowLevelAlert + 1.0` = **2001**，56×56。结论：球压得过 FLEX（2001 > 1999），入口球永远在 FLEX 工具条上面，看得见、点得到。**本轮要实测验证这条**：FLEX 打开时测试球是否还在上面、点不点得到（见 §1.4 第 4 条）。面板正常分支在宿主 keyWindow（level 0），FLEX 一开就会盖住面板——本轮不接面板，不触发；但测试球与 FLEX 的层级关系必须实测。
6. **网络监听默认关（报告 §6.3）**：`flex_networkObserverEnabled` 的默认值是 `boolForKey:` 取不到 key 时的 NO（NSUserDefaults+FLEX.m:68-70，无 `registerDefaults` 预置 YES 的记录）；FLEX 装上去、打开工具条，网络监听默认是不开的，只有用户进 FLEX 的网络设置手动打开才会 swizzle（FLEXNetworkObserver.m:98-117 注释也写了 "lazy injection, keep the impact lower"）。**本轮只看默认状态，不许开网络监控**（见 §2 新铁律 ㉛）。
7. **FLEX 默认不 hook 任何东西**（报告 §0、§6.2）：网络监听默认关、只在用户打开对应工具时才 swizzle；与我们现有的 25 个 replacement（BD* 类）零重叠。本轮测试 tweak 不写任何 replacement，不碰任何 BD* 类（见 §1.1 第 1 条）。

### 0.3 C-2 的三项未知（本轮只回答这三项，不回答集成体验问题）

| # | 未知 | 出处 | 本轮要给出的答案格式 |
|---|---|---|---|
| C-2① | iOS 27 上 FLEX 能不能跑、私 API `_statusBarWindow` 与 `_canAffectStatusBarAppearance` 是否存在 | 调研报告 §6.1 表格行：iOS 27（Arue 的手机）**未证实**，没有任何公开证据说 FLEX 在 iOS 27 上跑过 | 存在 / 不存在，各附证据：`showExplorer` 弹出与否 + 状态栏行为是否正常 + 私 API 探测日志（见 §1.4 第 3 条）。只写“弹出来了”不算回答私 API 是否存在，必须有探测行 |
| C-2② | 自签环境下 dlopen 能不能过 amfi、dylib 放哪、怎么签名 | 调研报告 §7、附录 B：无先例，Stage 1 真机验；验收报告 §3 第 2 条：install name 是 `/usr/lib/FLEX.dylib`，实际落盘路径 Stage 1 再定 | 能过 / 不能过，附证据：两种候选路径各试一次的 dlopen 结果 + `dlerror()` 原文（见 §1.2）；落盘路径写清最终采用的那一条，不许两条都含糊带过 |
| C-2③ | FLEX 窗口与入口球层级是否如研究预期不冲突 | 调研报告 §5：FLEX 1999、入口球 2001，球压得过 FLEX | 冲突 / 不冲突，附证据：FLEX 打开时测试球的截图（球在上面看得见）+ 点球能关 FLEX 的操作记录（见 §1.4 第 4 条） |

**不回答的问题（本轮不许写进结果文件当结论）**：增强分类球接线好不好用、开关默认关合不合理、直达视图层级页顺不顺、FLEX 里的网络/堆/文件工具好不好用——这些是 Stage 2 / Stage 3 的事，本轮只字不提，只验上面三项。

### 0.4 回滚与归档基线

**当前设备应为 REV20**（条件交付，0 致命 0 中危 2 低危；三件套 deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`，在 `~/workspace/your_files/` 有存档；探针版 P-1 三件套在 `~/workspace/your_files/probe-p1/`，只用于采数据；TanTa `builds/` 里的探针版三件套 deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`）。**本轮测试包与 REV20 共存，不卸载 REV20、不覆盖 REV20**——测试 tweak 是独立包、独立 bundle ID（见 §1.3），装上去只多一个测试球，不动主插件的任何文件；测完卸载测试包即恢复，REV20 不用重装也能继续用（若测试包导致 Blued 异常，卸载测试包后重装 REV20 恢复，见 §1.4 第 6 条）。

- 测试包归档到 TanTa `bluedhush-exchange/builds-flex/stage1/`（**新建子目录**）：`FLEXTest.deb`（含测试 tweak dylib + 随包带的 `libFLEX.dylib` 副本，见 §1.3）。**不许覆盖 `bluedhush-exchange/builds-flex/libFLEX.dylib`**（Stage 0 重试的产物，覆盖即事故）；**不许碰 `bluedhush-exchange/builds/` 里的任何东西**（REV20/探针版三件套正在用，覆盖即事故）；**不许把测试包写进 `builds/`**。
- 测试包的 `libFLEX.dylib` 副本必须与 `builds-flex/libFLEX.dylib` 的 SHA 一致（`ba7db9da…`），归档前核对，不一致就停下，先查是不是拷错了文件。
- 沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Ubuntu 24.04，新加坡节点）：真实配额按 cgroup 算——1.65 核 CPU、约 4.4 GiB 内存（`memory.max` 4724461568）、15 GiB 盘；`nproc` / `free` / `df` 报的 16 核 / 约 125 GiB / 876 GiB 是宿主机整机数字，**别按它规划**。编译用 `-j1` / `-j2`，编前先看 `memory.current`。工具链：clang 18.1.3、Theos `/root/theos`、iPhoneOS16.5.sdk、JDK 17。Minis 的安装指令在 `/var/minis/skills/altare-run/scripts/altare-run.sh`，免密通道已通。

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | Stage 0 重试独立验收报告 `flex-stage0-retry-verification-summary.md`（100 行，12,721 B，SHA `d8af433aa9dfe1df3b99eda25bba9e40bc824dad6e0f7d25deff4dbbff3e95fb`；结论通过，0 致命 0 中危 3 低危；C-1 满足） | §0 核查总表（产物 SHA/大小/架构/符号/框架清单/`.a` 闭环）、§1 L-1/L-2/L-3、§3 未闭合第 2 条（落盘路径 Stage 1 再定） | A（代码 + 二进制 + 上游复核） | §0.1 基线；§1.2 落盘路径；§3 验收标准 |
| 2 | Stage 0 重试结果文件 `results-task-flex-stage0-retry.md`（182 行，13,337 B，SHA `dbb3eb3eacf153c14653179639da08836b97040c32ae7eb2ef501d3ab5088fba`；推送 `d08f364`，API 实测 2026-12-09 14:18:48 CST） | §1.6 产物核验、§1.7 归档（`builds-flex/` 7 个文件）、§5 未闭合 | A（沙箱实测） | §0.1 基线；§0.4 归档基线 |
| 3 | 调研报告 `flex-integration-research.md`（358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`；结论“有条件能集成”，路线 A + 三个前置条件） | §4.1 公开 API（`showExplorer` 主线程要求）、§5 窗口层级（1999/2001）、§6.1 iOS 27 未证实、§6.3 网络默认关、§7 先例（dlopen 老路 + 无 rootless/自签先例）、§10 Stage 1 计划 | A（GitHub API / raw 拉取 / 文件直读实测） | §0.2 全部依据；§1.1–1.4 步骤依据；§3 验收标准 |
| 4 | Stage 0 首轮验收报告 `flex-stage0-verification-summary.md`（139 行，16,583 B，SHA `013afbb25949ceeb877efe526f528d96a6d5abd6dbc5c15d14fc6ec10491ea42`；判定不通过，0 致命 0 中危 2 低危） | §2 独立复核（40 条 `-I`、67 组同名头文件、94 处 `@available`）、§4 三条出路评估（推荐路线 ①） | A（代码 + 二进制 + 上游复核） | §0.1 背景（首轮失败根因）；§1.5 失败路径口径 |
| 5 | Stage 0 重试任务书 `task-flex-stage0-retry-taskbook.md`（206 行，41,805 B，SHA `47a54d8d28d250e406d23fde4ebbc595a607c9a24fe4bb7ce01983be2825e386`；tag `FLEX-S0R1-20261209`） | §0.4 沙箱基线、§1.1–1.8 步骤体例、§2 铁律、§3 验收体例、§4 交付口径 | A（起草实测） | 本任务书的格式参考；§2 铁律继承 |
| 6 | REV21-P1 探针验收记录 `rev21-probe-verification-summary.md`（条件交付，0 致命 0 中危 4 低危；提交 `10f275e`） | 探针版三件套 SHA（deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`） | A（代码 + 二进制核对） | §0.4 归档基线（不许覆盖 builds/ 探针版）；§4 提交口径 |

## §1 任务（沙箱做最小测试 tweak → Arue 真机验三项未知，缺一不可）

**总原则：最小闭环，只验能不能跑。** 测试 tweak 里除了 `%ctor`、一个测试球、`dlopen`、`showExplorer` / `hideExplorer`，什么都不加；不写任何 replacement、不 hook 任何 BD* 类、不碰网络、不碰面板、不碰开关。FLEX 源码一个字不改；`libFLEX.dylib` 原样用 Stage 0 重试编出的那一个，不重新编。

### 1.1 沙箱：做最小测试 tweak（独立工程，不碰 BluedHush 主工程）

1. **独立工程**：在 Ai-TuTu 里另起一个独立目录（例如 `projects/flextest/`，**不许放在 `projects/bluedhush/` 里面**，不许改 `projects/bluedhush/` 下的任何文件）；或在沙箱里单独立工程编，代码提交到 Ai-TuTu 时走独立提交、独立目录。工程里只有 3 个文件：`Tweak.xm`（或 `.m`，二选一，写清走了哪种）、`Makefile`、`control`（包信息见 §1.3）。**不许把 FLEX 源码拷进测试工程**——测试 tweak 只 `dlopen` 已编好的 `libFLEX.dylib`，不链接、不包含 FLEX 的任何源文件。
2. **只做四件事**（多一件即超范围）：
   - `%ctor` 里只做两件事：记一行入口日志（`[BHFlexTest] ctor`，日志文件见 §1.1 第 6 条），建一个测试球（见第 3 条）。**`%ctor` 里不许 dlopen、不许调 `showExplorer`**（`showExplorer` 必须在主线程调，`%ctor` 时机不对；调研报告 §4.1：`explorerWindow` 的 getter 里有 `NSAssert(NSThread.isMainThread, ...)`，FLEXManager.m:57）。
   - 测试球点按回调里才 `dlopen`（路径见 §1.2），然后 `objc_getClass("FLEXManager")` 取类，再调 `[[FLEXManager sharedManager] showExplorer]`。FLEX 头文件不进工程：在 `.m` 里只声明一个最小 `@interface FLEXManager`（`+sharedManager` / `-showExplorer` / `-hideExplorer`，照调研报告 §2 路线 A 第 4 条），用 `objc_getClass` 动态取类，**测试 dylib 与 FLEX 零链接依赖**。
   - 测试球点按是 toggle 语义：FLEX 未开则 `showExplorer`，已开则 `hideExplorer`（照调研报告 §4.4 的 toggle 语义，本轮先在测试球上写死，Stage 2 再搬到增强球上）。
   - 每次关键动作记一行日志（见第 6 条），判据是日志，不是“点了没反应”。
3. **测试球（触发方式，写死，不许写“随便触发”）**：一个 40pt 的红色圆形悬浮球，右上角写 `FLEX` 两个字母（白字），默认停在屏幕右下角，可拖动；**单击 = toggle FLEX（开 / 关）**。球的窗口 level 用 `UIWindowLevelAlert + 1.0` = 2001（与主插件入口球同口径，调研报告 §5），球窗口只收自己 40×40 矩形内的触摸，其余漏给下层。**不许用三击主球触发**（主球三击已拿掉，取证的活归副球；本轮测试球是独立的，不许动主球的任何行为）。**不许监听 `UIApplicationDidBecomeActiveNotification` 自动 show**（buginux 的自启逻辑，本轮不抄——自动弹会干扰 Arue 的正常操作，触发必须由他亲手点一下）。
4. **主线程**：`showExplorer` / `hideExplorer` 必须在主线程调（球的点按回调本来就在主线程，符合；但代码里要显式 `dispatch_async(dispatch_get_main_queue(), ...)` 兜一层，免得以后回调线程变了踩到 `NSAssert`）。
5. **结构参考，不照抄**：buginux Tweak.xm:55-104（`%ctor` + `dlopen` + `showExplorer`，调研报告 §7、§10 Stage 1）只参考结构；**不抄它的 `%ctor` 自启与 `DidBecomeActive` 自动 show**，不抄它的 rootful 路径（见 §1.2）。
6. **日志（入口日志，hook-discipline 规则 1）**：测试 tweak 单独写日志文件（例如 `BHFlexTest.log`，与主插件的 `BHOverlay.log` 分开，免得混在一起分不清是谁写的）；以下每行必须有，缺一行即验收缺证据：
   - `[BHFlexTest] ctor`（`%ctor` 进了）
   - `[BHFlexTest] ball tap`（球被点了一下）
   - `[BHFlexTest] dlopen try <路径>`（每次 dlopen 前，路径写全）
   - `[BHFlexTest] dlopen ok <handle>` 或 `[BHFlexTest] dlopen fail <dlerror() 原文>`（`dlerror()` 原文一字不许改，见 §1.5 第 1 条）
   - `[BHFlexTest] FLEXManager got` 或 `[BHFlexTest] FLEXManager nil`（`objc_getClass` 取到 / 取不到）
   - `[BHFlexTest] showExplorer called` / `[BHFlexTest] hideExplorer called`（调了哪个写哪个）
   - `[BHFlexTest] networkObserverEnabled=<0/1>`（每次打开 FLEX 前读一次 `NSUserDefaults` 的 `flex_networkObserverEnabled`，写清是 0 还是 1；必须是 0，见 §2 新铁律 ㉛）
   - 每行带时间戳（精确到秒即可）与进程名，日志从 App 启动开始记，不许只截尾巴。

### 1.2 沙箱：dlopen 的两条候选路径（各试一次，实测哪条能过 amfi 就写哪条）

自签环境没有先例，两条候选路径都要在代码里写出来、按顺序各试一次，**不许只写一条就交差，也不许两条都含糊带过**：

1. **候选 A（首选）：与测试 tweak dylib 同目录。** 测试 tweak 的 dylib 落在哪，`libFLEX.dylib` 就放在同一目录下；代码里用 `dladdr()` 取测试 tweak 自身 dylib 的路径，拼出同目录下的 `libFLEX.dylib` 完整路径再 `dlopen`。**这是自签环境最可能走通的路**：dylib 与 tweak 一起装、一起签名（或一起不签名走同一注入路径），amfi 对“同目录、同签名”的放行概率最高。
2. **候选 B（备选）：`/Library/Application Support/` 下。** 沿用 FLEXLoader 的老路：`/Library/Application Support/FLEXLoader/libFLEX.dylib`（调研报告 §7：XueshiQiao 的 `dlopen(/Library/Application Support/FLEXLoader/FLEXDylib.dylib)`）。**这是 rootful 越狱路径，自签环境下该目录很可能不可写、amfi 很可能不放行**——写进代码当备选只是为了“试过、记过、能写进结果文件”，不是指望它走通。
3. **试的顺序与记录**：先 A 后 B；A 成功就停，不再试 B（结果文件写清“A 成功，B 未试”）；A 失败记 `dlerror()` 原文，再试 B；B 也失败记 `dlerror()` 原文，两种失败都走 §1.5 的失败路径。**不许在 A 没试过的情况下直接写 B 的结论**，也不许把 A、B 的 `dlerror()` 混成一行写。
4. **落盘路径的决定**：结果文件里写清最终采用的是哪一条（A 还是 B），并写清 `libFLEX.dylib` 在 deb 里实际放在哪个 layout 路径、测试 tweak 的 dylib 实际放在哪个 layout 路径；**install name `/usr/lib/FLEX.dylib` 不用改**（它是 dylib 自己的 LC_ID_DYLIB，不是落盘路径；dlopen 用的是文件路径，不是 install name）。
5. **签名**：测试 tweak 的 dylib 与 `libFLEX.dylib` 的签名方式写清走了哪种（Theos 打包默认不签名 / 随 deb 一起由 Arue 自签流程签名，二选一，写清）；**不许 Minis 自行改签名方式绕过 amfi**（例如不许私自 `ldid -S` 伪签名、不许改 entitlements、不许用别人的证书重签）；签名方式走不通就停，写进结果文件等父侧定夺（见 §1.5 第 2 条）。

### 1.3 沙箱：打包成可自签安装的 deb（与主插件不冲突，可卸载、不覆盖）

1. **包信息（写死）**：包名 `com.aitu.bluedhush.flextest`（与主插件 `com.aitu.bluedhush` 不冲突）；版本 `1.0.0-1`；tweak 名 `FLEXTest`；描述写清“FLEX Stage 1 真机验证用测试包，测完即卸载，不含任何 BluedHush 功能”。**不许用主插件的包名、版本号、tweak 名**，不许把测试包写成正式功能。
2. **目标应用**：只在 Blued 里加载。`control` 的依赖 / filter 写清目标 bundle：`com.danlan.xiaolan`（Blued 7.50.3 主 bundle；plist 里另有 `com.bluecity.blued`，filter 以 `com.danlan.xiaolan` 为准，写清只写了这一个）。其他 App 里不加载、不建球、不记日志。
3. **打包方式**：沿用 REV20 的打包方式（Theos `make package`，dylib 不签名，Arue 按装 REV20 的同一流程自签安装——**不新发明安装流程**，Arue 怎么装 REV20 就怎么装这个测试包）。`ARCHS=arm64`，只编 arm64 单架构；`TARGET := iphone:clang:latest:7.0`（与 BluedHush 主工程同口径）。
4. **包内容**：测试 tweak dylib（`FLEXTest.dylib`）+ `libFLEX.dylib` 副本（与 `builds-flex/libFLEX.dylib` 的 SHA 一致，`ba7db9da…`，归档前核对，见 §0.4）+ LICENSE 文本（FLEX 主 LICENSE + 6 份第三方 LICENSE，沿用 `builds-flex/` 里已归档的那 7 个文件，不许只附主 LICENSE）。**包里不许含 BluedHush 主插件的任何文件**（不含 `BluedHush.dylib`、`BluedHush.plist`、不含任何 BH* 开关定义）。
5. **构建命令原文必须进日志**：完整编译命令 + 完整打包命令 + 全部 stdout/stderr 原文（吸取 Stage 0 重试 L-3 的教训，不许只留一行 `Linking ...`）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
6. **归档**：编出的 `FLEXTest.deb` 归档到 TanTa `bluedhush-exchange/builds-flex/stage1/FLEXTest.deb`（新建子目录，见 §0.4）；归档前核对 SHA 与沙箱产物 SHA 一致；同时把测试 tweak 的 dylib 单独归档一份 `builds-flex/stage1/FLEXTest.dylib`（SHA 写进结果文件，方便父侧单独核对）。**不许覆盖 `builds-flex/libFLEX.dylib`，不许碰 `builds/`。**

### 1.4 真机：Arue 的步骤（照着做，每步留证据）

Arue 在 iOS 27 真机上做，Blued 7.50.3，设备上应装着 REV20（见 §0.4）。**以下 7 步按顺序做，一步留一个证据，跳步即证据缺口**：

1. **装测试包**：按装 REV20 的同一流程自签安装 `FLEXTest.deb`（不卸载 REV20，不覆盖任何东西）。证据：安装成功的截图（或安装器显示已安装的截图）。
2. **进 Blued，看球**：打开 Blued，进身边页，看屏幕右下角有没有 40pt 红色 `FLEX` 测试球。证据：截图一张（球在右下角看得见）+ `BHFlexTest.log` 里有 `[BHFlexTest] ctor` 这一行（日志从 App 启动开始记，见 §1.1 第 6 条）。
3. **点球，开 FLEX**：点一下测试球，等 FLEX 工具条弹出来。证据：截图一张（FLEX 工具条在屏幕顶部，Blued 身边页在下面）+ 日志里的 `[BHFlexTest] dlopen ok`、`[BHFlexTest] FLEXManager got`、`[BHFlexTest] showExplorer called` 三行 + `[BHFlexTest] networkObserverEnabled=0` 这一行。**这一步同时回答 C-2①（FLEX 能不能跑）与 C-2②（dlopen 过没过 amfi）**。
   - **私 API 探测（C-2① 的第二半）**：FLEX 弹出来后，看状态栏是否正常显示（时间、电量都在，没有状态栏错位/消失）；再点 FLEX 工具条的 Views（视图层级），看层级页能不能打开、身边页的 view 树能不能列出来。证据：状态栏正常的截图 + 层级页截图。状态栏正常 + 层级页能开，即私 API `_statusBarWindow` / `_canAffectStatusBarAppearance` 在 iOS 27 上未造成可见故障；状态栏错位/消失或一开层级就闪退，即私 API 可能已不在，记下来走 §1.5。
4. **层级不冲突（C-2③）**：FLEX 开着的时候，看测试球还在不在 FLEX 工具条上面（球 2001 > FLEX 1999，球应该在上面看得见）；再点一下测试球，看 FLEX 能不能关掉（toggle 关）。证据：FLEX 开着时球在上面的截图 + 点球后 FLEX 关掉、回到 Blued 身边页的截图 + 日志里的 `[BHFlexTest] hideExplorer called` 这一行。
5. **Blued 是否正常**：FLEX 关掉后，在身边页下拉刷新一次，看列表能不能刷出来、头像能不能加载；再进一次聊天列表，看有没有闪退。证据：刷新后的身边页截图 + 日志里无闪退记录。**这一步是“FLEX 没把 Blued 搞坏”的证据**，不是集成体验验收。
6. **卸载测试包、恢复**：卸载 `FLEXTest` 测试包（只卸这一个，不动 REV20）；卸载后重进 Blued，看身边页是否正常、测试球是否已消失。证据：卸载后的 Blued 截图（无测试球）+ 一句话“已卸载，Blued 正常”。**若测试包导致 Blued 异常且卸载后仍异常，重装 REV20 恢复（REV20 三件套在 `~/workspace/your_files/`，见 §0.4），并把异常写进结果文件。**
7. **发证据回来**：把 `BHFlexTest.log`（从 App 启动到最后一步的完整日志，不截断）、第 2–6 步的截图、触发前后各一张的 view dump（触发前身边页 dump 一张、FLEX 打开时身边页 dump 一张，沿用 REV20/探针的取证球导出方式），**发到本旁聊**（沿用之前 REV20/探针的发证据方式，不新发明：日志、截图、dump 直接发到旁聊，不走别的渠道）。

### 1.5 失败路径（三中失败，分别写清要记什么，不许自行绕过去）

1. **dlopen 失败**：两种候选路径（§1.2）都试过、都失败。结果文件里写清：① 两条路径各自的 `dlerror()` 原文（一字不许改，分开写，不许混成一行）；② 完整路径（A 的 `dladdr()` 拼出的路径原文 + B 的 `/Library/Application Support/FLEXLoader/libFLEX.dylib`）；③ 测试 tweak dylib 与 `libFLEX.dylib` 各自的落盘路径与签名方式（见 §1.2 第 4–5 条）；④ 沙箱环境（clang 版本、Theos 版本、SDK 路径、测试包 SHA）。**不许改签名方式绕过去，不许改 FLEX 源码，不许换基线**——失败就停，写进结果文件等父侧定夺。
2. **弹不出**：dlopen 成功、`FLEXManager` 取到了、`showExplorer` 调了，但 FLEX 工具条没弹出来。结果文件里写清：① 日志里 `[BHFlexTest] showExplorer called` 之后有没有异常行（有就原文贴出来）；② 是不是卡在 `NSAssert(NSThread.isMainThread, ...)`（是就写清调用线程）；③ 状态栏有没有变化（有变化就截图）；④ 有没有 `BHFlexTest.log` 之外的系统日志线索（有就贴出来，没有就写“无”）。**不许改调 `showExplorerFromScene:` 绕过去**（那是另一条 API，本轮只验 `showExplorer`；换 API 等父侧定夺）。
3. **一弹就闪退**：FLEX 一弹出来 Blued 就闪退。结果文件里写清：① `.ips` 崩溃日志全文（Arue 在手机上导出，发到旁聊，Minis 收到后贴进结果文件；没有 `.ips` 就写“Arue 未提供 .ips”，不许编一个）；② 闪退前最后 20 行 `BHFlexTest.log` 原文；③ 闪退时开没开网络监控（必须是没开，见 §2 新铁律 ㉛；若发现是网络监听被误开了，先写清是谁开的、怎么开的，再停）。**不许 Minis 自行改 FLEX 源码或改签名方式绕过去**；闪退就停，写进结果文件等父侧定夺。
4. **三中失败的共同点**：失败不是结论缺口——把上面要求的证据写齐了，失败本身就是本轮的交付物（见 §3.2）；**证据没写齐（缺 `dlerror()` 原文、缺 `.ips`、缺最后 20 行日志）才算本轮没完成**。

### 1.6 构建日志（沙箱侧，编出来才归档；日志无论编出编不出都要推）

1. 最终版的完整构建输出（编译命令原文 + 打包命令原文 + 全部 stdout/stderr 原文）必须随结果文件一起推上 TanTa——放在结果文件附录里，或单独推 `bluedhush-exchange/results/task-flex-stage1-build.log`（路径写进结果文件）；**不许只留沙箱 SHA 指纹**（Stage 0 的 L-2、Stage 0 重试的 L-3，本轮不许重犯）。
2. 中间迭代的日志至少列 SHA 指纹与沙箱路径，最终版的完整输出必须上 TanTa。
3. 编不出则不归档测试包（§1.3 第 6 条跳过），但日志照第 1 条推（最终版的完整输出同样要上 TanTa）。

## §2 铁律（REV19/REV20 铁律继承 + Stage 0 的 4 条 + Stage 0 重试的 2 条 + 本轮新增 3 条）

继承（REV20 任务书 §2 逐条仍有效，执行时先读一遍再动手；与本轮无关的条目——例如 BHLog 格式串、sweep 守卫、height 回调禁调 `cellForRowAtIndexPath:`——本轮不写 BluedHush 代码，不触发，但铁律本身仍有效）：
- 原工程资料只作排错对照，不直接照抄；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规）。**本轮适用范围见 §0.0**：FLEX 是第三方开源库，不是原版插件；本轮不改 FLEX 源码、不抄原版插件实现。
- 同一修法最多两轮（本轮是真机验证 spike，不占轮次）；写 replacement 前先查 076 表（本轮不写 replacement，不触发）；计数必须当天重算，不许沿用旧算式；**结果文件必须写 TanTa 推送提交**（推送时间以 GitHub API / 提交时间为准，见 §0.0）。
- 不许碰 LiveContainer（Ai-TuTu `projects/livecontainer-autopip/`，Arue 2026-12-05 说过不汇报也不碰）；不许碰 Ai-TuTu 里其他项目的文件夹与仓库根目录外的配置；Minis 结果文件执行完立即推，不等审过。

Stage 0 新增（4 条，继续有效，违反即不可交付）：
- **新铁律 ㉓：不改 FLEX 源码。** 任何一个 .m / .h / .mm / .c 都不许改（改一行即分叉，以后没法跟上游）；编译错误只记不改；需要改源码才能编过时，停下写进结果文件等父侧定夺。
- **新铁律 ㉔：不碰 BluedHush 主工程。** Ai-TuTu `projects/bluedhush/` 下的任何文件（`Tweak.xm`、`BHOverlay.m`、`Makefile`、开关定义、面板代码）一律不动；本轮不产生 BluedHush 代码提交、不产生 BluedHush 三件套；`builds/` 里的探针版三件套不许覆盖。
- **新铁律 ㉕：不碰 instructions.md 以外的 TanTa 路径。** 本轮只写三处：结果文件 `bluedhush-exchange/results/task-flex-stage1.md`、产物目录 `bluedhush-exchange/builds-flex/stage1/`、构建日志 `bluedhush-exchange/results/task-flex-stage1-build.log`（见 §1.6）；`instructions.md`、`README.md`、其他 `results/` 文件、`builds/`、`builds-flex/libFLEX.dylib` 一律不碰。
- **新铁律 ㉖：行号、SHA、大小全部实测。** 结果文件里的每一个数字（文件数、行数、字节数、SHA-256、SDK 版本、clang 版本、编译耗时、推送时间）都要有实测命令与输出作依据；凭记忆写的数字一律按错算。

Stage 0 重试新增（2 条，继续有效）：
- **新铁律 ㉗：`.a` 来源只认 LLVM 官方发布包。** 本轮不用 `.a`（不重新编 FLEX），但 `libFLEX.dylib` 只认 `builds-flex/` 里 Stage 0 重试编出的那一个（SHA `ba7db9da…`）；不许 Minis 自己重编一个顶替、不许从别处下一个 dylib 顶替。
- **新铁律 ㉘：不许写 shim。** 本轮不链接 FLEX，不触发；但测试 tweak 里不许出现任何 `__isPlatformVersionAtLeast` 的自实现。

本轮新增（3 条，违反即不可交付）：
- **新铁律 ㉙：不接面板、不做开关。** 不许动增强分类球、不许加任何 `BHSwitch_*` 开关（`BHSwitch_flex_debug` 是 Stage 2 的活）、不许动主插件的入口球与面板代码；测试球是测试 tweak 自己的 40pt 红球，与主插件的球无关。
- **新铁律 ㉚：测试包不许写成正式功能。** 测试包的包名、版本、描述必须写清是“Stage 1 真机验证用，测完即卸载”（见 §1.3 第 1 条）；不许把它当成 BluedHush 的新功能交付、不许写进主插件的更新说明、不许在结果文件里声称“FLEX 已集成”。
- **新铁律 ㉛：不许开网络监控。** 测试 tweak 不许调 `setNetworkDebuggingEnabled:YES`、不许写 `flex_networkObserverEnabled = YES`、不许在真机步骤里打开 FLEX 的网络工具页；每次打开 FLEX 前必须读一次 `flex_networkObserverEnabled` 并记进日志（必须是 0，见 §1.1 第 6 条）；若发现它是 1，先停下写进结果文件，不许继续测。

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **基线对**：`libFLEX.dylib` 取自 TanTa `builds-flex/libFLEX.dylib`，大小 1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（§1.3 第 4 条归档前已核对）；FLEX 上游 `63a6f58`，2026-06-11 15:33:57 -0500（§0 任务头）。
- **测试 tweak 对**：独立工程、独立目录（不在 `projects/bluedhush/` 里）；只有 `%ctor` + 测试球 + `dlopen` + `showExplorer` / `hideExplorer` 四件事（§1.1 第 2 条）；**0 个 replacement**（grep 验证：`MSHookMessage` / `MSHookFunction` / `replace` 出现 0 次）；不 hook 任何 BD* 类；不含任何 FLEX 源文件（`find` 验证：工程里 `.m` / `.mm` / `.c` 只有测试 tweak 自己的 1 个）。
- **dlopen 路径对**：两条候选路径都在代码里（A 同目录 `dladdr()` 拼路径、B `/Library/Application Support/FLEXLoader/libFLEX.dylib`），先 A 后 B 的顺序写清（§1.2）。
- **主线程对**：`showExplorer` / `hideExplorer` 包在 `dispatch_async(dispatch_get_main_queue(), ...)` 里（§1.1 第 4 条）。
- **网络监控关**：代码里 `setNetworkDebuggingEnabled:YES` 出现 0 次；`flex_networkObserverEnabled = YES` 出现 0 次（§2 新铁律 ㉛）。
- **包信息对**：包名 `com.aitu.bluedhush.flextest`、版本 `1.0.0-1`、tweak 名 `FLEXTest`、目标 bundle 只有 `com.danlan.xiaolan`（§1.3 第 1–2 条）；包里不含任何 BluedHush 主插件文件。
- **日志已上 TanTa**：最终版完整构建输出已随结果文件推上 TanTa（附录或单独日志文件，见 §1.6），不许只留沙箱 SHA 指纹。
- **结果文件口径**：四句话提交口径齐全（libFLEX.dylib 的 TanTa 路径 + SHA、测试 tweak 的 Ai-TuTu 提交、沙箱测试包 SHA、TanTa 归档 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；节编号唯一且顺序正确。

### 3.2 两种结局（只取其一，写死）

| 结局 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **Stage 1 通过（真机能跑）** | ① dlopen 成功（A 或 B 任一条，写清是哪条，`dlerror()` 无）；② `[[FLEXManager sharedManager] showExplorer]` 弹出工具条（截图为证）；③ Views 层级页能打开、身边页 view 树能列出来（截图为证）；④ 状态栏正常（截图为证）；⑤ 点测试球能关 FLEX、回到 Blued 正常（截图 + `[BHFlexTest] hideExplorer called` 为证）；⑥ 测试球在 FLEX 打开时仍在上面看得见（截图为证，C-2③）；⑦ 网络监控全程关（`networkObserverEnabled=0` 日志为证）；⑧ 身边页下拉刷新正常、无闪退（截图为证）；⑨ 测试包可卸载，卸载后 Blued 正常、测试球消失（Arue 一句话 + 截图为证） | C-2 三项未知全部答上：iOS 27 上 FLEX 能跑、私 API 未造成可见故障、自签 dlopen 能过 amfi（落盘路径已定）、窗口层级不冲突；前置条件 C-2 满足；下一轮 Stage 2 接面板球与开关 | 下一轮写 Stage 2 任务书（增强分类球下加「调试」功能球 + 独立开关 `BHSwitch_flex_debug` 默认关 + `setSkippedViewPredicate` 排除 BH* 视图 + 启动时强制 `networkDebuggingEnabled = NO`） |
| **Stage 1 不通过（真机跑不起来）** | ① §1.5 的三种失败任一出现（dlopen 失败 / 弹不出 / 一弹就闪退）；② 该种失败要求的证据已写齐（`dlerror()` 原文 / 调用线程与异常行 / `.ips` + 最后 20 行日志）；③ FLEX 源码 0 改动、BluedHush 主工程 0 改动、测试 tweak 未自行改签名绕过 amfi | 三项未知里至少一项答不上来；前置条件 C-2 不满足，集成降级为「不建议集成」，除非父侧另定方案（例如换落盘路径、换签名方式、换触发方式——**本轮不许擅自换**，等父侧定夺） | 停，不要往面板接线；结果文件写清失败种与证据，等父侧定夺 |

### 3.3 C-2 三项未知的回答格式（结果文件里单列一节，每项只取一个结论）

| 未知 | 回答格式 | 证据（缺一不可） |
|---|---|---|
| C-2① FLEX 能不能跑、私 API 在不在 | **能跑，私 API 未造成可见故障** / **不能跑** / **能跑但私 API 疑似有问题**（三选一） | 工具条截图 + 层级页截图 + 状态栏正常截图 + `[BHFlexTest] showExplorer called` 日志行；“疑似有问题”必须写清具体现象（状态栏错位/消失、一开层级就闪退，附截图或 `.ips`） |
| C-2② dlopen 能不能过 amfi、落盘路径是哪条 | **能过，落盘路径是 A（同目录）** / **能过，落盘路径是 B（`/Library/Application Support/`）** / **不能过**（三选一） | 采用的那条路径的完整路径原文 + `[BHFlexTest] dlopen ok` 日志行；不能过则两条路径的 `dlerror()` 原文各一行 + 签名方式说明 |
| C-2③ 窗口层级冲不冲突 | **不冲突** / **冲突**（二选一） | FLEX 打开时测试球在上面的截图 + 点球关 FLEX 的操作记录（截图 + `[BHFlexTest] hideExplorer called`）；冲突必须写清具体现象（球被盖住点不到 / 点球没反应，附截图） |

### 3.4 判定

Stage 1 两种结局（通过 / 不通过）只取其一，§3.1 的静态检查齐全，方可算本轮完成。**跑不起来不是失败，是结论**——把失败种与证据写清楚就是本轮的交付物，不许为了“跑起来”去改 FLEX 源码、改签名方式、换 API、开网络监控。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage1.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（测试 tweak 代码结构、dlopen 两条路径的试法与结果、打包命令与完整输出、Arue 真机步骤的逐条证据、或失败路径的证据）；C-2 三项未知的回答（§3.3 的格式，一项一行，结论 + 证据）；文件 SHA + 字节数复核表（实测，不许凭记忆）；四句话提交口径（libFLEX.dylib 的 TanTa 路径 + SHA、测试 tweak 的 Ai-TuTu 提交、沙箱测试包 SHA、TanTa 归档 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；时间线（沙箱编译/打包/归档/推送/Arue 真机五段时间自洽）；节编号唯一且顺序正确。
- 编译：沙箱 Altare sg-sgp04（Theos `make package`，见 §1.3 第 3 条），`-j1` / `-j2`（编前先看 `memory.current`；沙箱真实配额 1.65 核 / 约 4.4 GiB，别按 `nproc` 的 16 核规划）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
- 产物归档：编出则归档 TanTa `bluedhush-exchange/builds-flex/stage1/FLEXTest.deb` + `builds-flex/stage1/FLEXTest.dylib`（§1.3 第 6 条）；编不出则不归档，结果文件里写清失败路径（§1.5），但最终版构建日志照推（§1.6）。
- **Arue 真机证据的回传方式**：沿用之前 REV20/探针的发证据方式——`BHFlexTest.log`（完整，不截断）、截图、触发前后的 view dump 直接发到本旁聊，不走别的渠道，不新发明。Minis 收到 Arue 发回的证据后，把证据逐条对进结果文件（哪条证据对应 §1.4 的哪一步，写清），再推结果文件；**Arue 还没发回证据，结果文件不许写“真机已验”**，只写沙箱侧已完成的部分，等证据回来了再补。
- **不产 BluedHush 三件套，不改主工程，不用回滚（除非测试包导致异常，见 §1.4 第 6 条）。** 结果文件里如实写：本轮不涉及 BluedHush 主工程；测试包测完即卸载。

## §5 未闭合（本轮不做，留给下一轮）

- **Stage 2**：接面板「增强」球 + 开关（增强分类球下加第 2 个功能球「调试」，2 字；点一下 = 面板收起 → dlopen（若未加载）→ showExplorer；再点球 = hideExplorer；独立开关 `BHSwitch_flex_debug` 默认关，关 = 球隐藏且 FLEX 不加载；入口日志按 §4.5；`setSkippedViewPredicate` 排除 BH* 视图；启动时强制 `networkDebuggingEnabled = NO`；连续开关 5 次无闪退）。**本轮不做。**
- **Stage 3**：直达视图层级 + 取证联动（`presentEmbeddedTool:[FLEXHierarchyViewController delegate:...]`；选中的 view 类名/frame 回写 BHOverlay.log）。**本轮不做。**
- **Stage 4**：验收与收尾（完整回归、deb 里附 FLEX LICENSE 与第三方 LICENSE、安装包体积增量写进报告）。**本轮不做。**
- fishhook 与宿主 App 的重复符号问题（Blued 是否静态链了 fishhook 未证实）：本轮只 dlopen 已编好的 dylib，不链接宿主；若 dlopen 时报重复符号，按 §1.5 第 1 条的失败路径写进结果文件，Stage 1 不展开。
- `.a` 的 arm64e 切片未单独验证（Stage 0 重试验收 §3 第 4 条；本轮不需要）。
- 任务书版本：FLEX-S1 起草 2026-12-09，基线 libFLEX.dylib（TanTa `builds-flex/`，SHA `ba7db9da…`）+ FLEX 上游 `63a6f58`，tag `FLEX-S1-20261209`。**Stage 1 跑完之前不写 Stage 2 任务书。**
