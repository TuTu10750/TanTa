# 任务 FLEX Stage 2 · 融合进 BluedHush 主插件（增强分类球开关 + 独立 FLEX 悬浮球）

- task_id: FLEX Stage 2 融合 · build tag `074R22-20261209`
- 基线：主插件 REV20 提交 `c3851e2`（完整 hash `c3851e289eb9ba4b4f2ae74f469917caaf9b87ad`，父 `326a2ea`，2026-12-08 16:46:36 UTC）；FLEX 上游 `63a6f58`（完整 hash `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`，2026-06-11 15:33:57 -0500）；`libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（arm64 单架构，install name `/usr/lib/FLEX.dylib`，`_OBJC_CLASS_$_FLEXManager` 可见；**不许换基线，不许重编**）
- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage2.md`
- 编译：沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Theos `/root/theos`，iPhoneOS16.5.sdk，clang 18.1.3），不走 GitHub Actions；成品归档见 §4
- **本轮目标只有一个：把 Stage 0/1/修复/汉化四轮验证过的 FLEX 能力原样搬进 BluedHush 主插件，入口按 Arue 2026-12-09 17:46 亲口定的新设计——开关放在增强分类球里，开关开出现独立 FLEX 悬浮球，开关关悬浮球消失。** Arue 原话：“基本功能都有了，可以融合进我们插件配合来开始完善插件了”。**本轮不修白块、不碰卡片行、不做 Stage 3（直达视图层级、取证联动）。**

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：① 原工程数据对照；② GitHub 类似项目；③ 行动。**本轮的对照已做完，就是集成调研与 Stage 0/1/修复/汉化四轮的结论（见 §0.1–0.4），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄致栈溢出闪退的教训仍有效）。**适用范围写清楚：FLEX 是第三方开源库（BSD 3-clause），不是原版 BluedHush 插件**——本轮不改 FLEX 源码、不抄原版插件的任何实现；搬进主插件的三件套（修法 A/B、汉化）全部是 flextest 里已验证过的调用侧代码，原样移植。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号、SHA、大小一律以实测为准，禁止凭记忆写。本任务书 §0.5 的清单是起草分身对四份验收报告与仓库现状逐项复核的（报告 SHA 见 §0.5）；凡写了行号、文件数的，都是实测过的；凡没写行号的，执行时先 grep / `find` 再动手。
- 提交口径：结果文件写清五句话——主插件代码提交（Ai-TuTu 哪个提交，父提交必须是 `c3851e2`，见 §0.4）、`libFLEX.dylib` 取自 TanTa 哪个路径（SHA + 大小）、沙箱里编出的 REV22 三件套是哪个 SHA、TanTa 归档的 REV22 三件套是哪个 SHA、`builds-flex/stage2/` 镜像的 SHA（与 `builds/` 一致）；沙箱产物 SHA 与 TanTa 归档 SHA 必须一致，不一致写清原因。**推送时间以 GitHub API / 提交时间为准**（Stage 0 的 L-1：结果文件写 13:22，API 实测 13:18:16 CST，差 4 分钟；本轮不许再写错）。
- 同一修法最多两轮：**本轮是 FLEX 融合第 1 轮**；若本轮融合出问题，修一轮（FLEX-S2F1）后仍不行就停手等父侧决策，不许自开第三轮。

### 0.1 Stage 0 / Stage 1 / 修复 / 汉化四轮结论（本轮的全部问题输入）

- **Stage 0 重试通过，C-1 满足**（`flex-stage0-retry-verification-summary.md`，100 行，12,721 B，SHA `d8af433a…`；0 致命 0 中危 3 低危）：`libFLEX.dylib` 1,571,988 B，SHA `ba7db9da…`，arm64 单架构，`_OBJC_CLASS_$_FLEXManager` 与 `_OBJC_METACLASS_$_FLEXManager` 都在；10 个框架全在（Foundation / CoreFoundation / UIKit / CoreGraphics / ImageIO / QuartzCore / Security / SceneKit 强加载；UserNotifications / AVFoundation 弱加载；另多 1 个 WebKit 私有框架弱加载）；`___isPlatformVersionAtLeast` 已静态编入，无 libclang_rt 动态依赖；`.a` 来源 LLVM 官方 `llvmorg-18.1.8` 包（整包 838,639,376 B，SHA `4573b7f2…`；包内 `.a` 437,424 B，SHA `44674d36…`）。
- **Stage 1 沙箱侧通过**（`flex-stage1-verification-summary.md`，96 行，15,678 B，SHA `789f3e20…`；0 致命 0 中危 5 低危）：测试包 `FLEXTest.deb` 512,868 B，SHA `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f`；内含 dylib 53,268 B，SHA `7ca86fce…`；Ai-TuTu 提交 `12541bb`（父 `c970870`）+ `d6b23c4`；filter 只含 `com.danlan.xiaolan`；7 份 LICENSE 齐全；测试 dylib 与 FLEX 零链接依赖。
- **Stage 1 修复沙箱侧通过、真机通过**（沙箱验收 `flex-stage1-fix-verification-summary.md`，184 行，21,788 B，SHA `9edd2360…`，0 致命 0 中危 5 低危；真机分析 `flex-stage1-fix-device-analysis.md`）：修复包 `FLEXTest-fix.deb` 1.0.0-2，518,078 B，SHA `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478`；内含 dylib 70,828 B，SHA `6b214905…`；Ai-TuTu 提交 `a21a45c`。**候选 A 证实**：首次 show 前 appKeyWindow 就是 40×40 红球窗（`{{369.6,523.6},{40,40}}` level=2001 key=1，2026-12-09 16:47:49），宿主主窗 440×956 当时 key=0。**修法 A 有效**：key 恢复到主窗，explorerWindow `{{0,0},{440,956}}`，工具栏 `{{0,62},{440,75}}`，+0.3s 稳定无回缩。**修法 B 有效**：show 后换玻璃 2 处（`UIGlassEffect` → `UIBlurEffect(SystemMaterial)`），+0.3s 残留 0。**点选已证实**：选中 `BDNearbyHeaderView {(0,0),(440,277)}`，绿框 + 描述行，正好是白块那个 header。
- **全汉化 S1L1 不通过、S1L2 沙箱侧通过**（S1L1 验收 `flex-stage1-i18n-verification-summary.md`，116 行，15,690 B，SHA `8bd32987…`，0 致命 1 中危 M-1 阻塞 5 低危；S1L2 验收 `flex-stage1-i18n-fix-verification-summary.md`，131 行，16,976 B，SHA `74cc101b…`，0 致命 0 中危 6 低危）：补丁包 `FLEXTest-i18n-fix.deb` 1.0.0-4，525,510 B，SHA `1a9743087d6416cac38c99f38b2ed998ceab11da16806dbe04da38e0e6138329`；内含 dylib 88,204 B，SHA `58c742fd…`；Ai-TuTu 提交 `60f3c32`（父 `eecf8de`，2026-12-09 17:26:09 CST）；词典 363 条（`kFLEXI18NPairCount = 363`），14/14 可翻 emoji 行原样进词典（emoji + 双空格保留），TSV ↔ `FLEXI18NDict.h` 逐条一致，生成脚本复跑逐字节复现，双向抽查 10/10；匹配逻辑一字未改，`Tweak.xm` 0 改动，修法 A/B 原样保留；守卫字符集 `.():/{}` 已对齐，离线自检 0 拒；L-3/L-4 已修；L-1/L-2 未修（结果文件数字复现不出，不影响包本身）；L-5 未闭合（3 条静态 transient 串 `Setting superclasses…` / `Saving Image…` / `Browse Bundle as Database…` 既未进词典也未进未翻清单）；§1.1 抽取表漏 1 行（`⏳  NSURLCache.sharedURLCache`，代码标识、按规则本就不翻，用户侧零影响）。

### 0.2 S1L2 真机侧初步证实（2026-12-09 17:45 截图，Arue 发回）

- Arue 装 `FLEXTest-i18n-fix.deb` 1.0.0-4 后发回的 Globals 菜单截图：标题 `💪  FLEX`、右上 `完成` 已是中文；行标题 `🎟  App 代理`、`🔑  主窗口`、`🌴  根视图控制器`、`🍪  Cookie` 已是中文；区头 `其他` 已是中文。
- 代码标识行按规则保持英文：`🚀  UIApplication.sharedApplication`、`📋  UIPasteboard.generalPasteboard`、`💻  UIScreen.mainScreen`、`📱  UIDevice.currentDevice`、`📡  NSURLSession.sharedSession`、`⏳  NSURLCache.sharedURLCache`、`🔔  NSNotificationCenter.defaultCenter`、`📎  UIMenuController.sharedMenuController`、`🗄  NSFileManager.defaultManager`、`🌎  NSTimeZone.systemTimeZone`、`🗣  NSLocale.currentLocale`、`📅  NSCalendar.currentCalendar`、`🏃🏻‍♂️  NSRunLoop.mainRunLoop`、`🧵  NSThread.mainThread`、`📚  NSOperationQueue.mainQueue`——与 S1L2 验收 §2.2 的“代码标识不翻”规则一致，不是缺陷。
- 同一张截图里 FLEX 红色悬浮球与红色取证球同时可见、互不遮挡——两个球共存已有真机先例。
- **诚实边界**：这只是汉化机制的初步证实（菜单行中文已显示），不是 Stage 2 融合的证实；C-2① 的完整回答（工具栏 + menu + views + 点选全套）仍以 §5 真机步骤为准。

### 0.3 C-1 / C-2 已满足，C-3 是本轮要实现的

| 前置条件 | 状态 | 依据 |
|---|---|---|
| C-1 沙箱编通 | **满足** | Stage 0 重试通过（§0.1）；`libFLEX.dylib` 已有，不重编 |
| C-2 真机跑通 | **满足** | Stage 1 修复真机通过（§0.1）：dlopen 过 amfi（候选 A 路径 `/Blued.app/Frameworks/libFLEX.dylib`）、FLEX 能打开能用、私 API 未造成可见故障、窗口层级不冲突（球 2001 > FLEX 1999） |
| C-3 默认关 + 独立开关 + 网络监听强制关 | **本轮实现** | 开关 `BHSwitch_flex_debug` 默认关（§1②）；网络监听启动时强制 `NO` 且每次 show 前读一次记日志（§1④） |

### 0.4 主插件基线 REV20 与白块现状（本轮不许动）

- **基线 REV20，提交 `c3851e2`**（`rev20-verification-summary.md`，条件交付，0 致命 0 中危 2 低危；F-1 格式串 8 对 8、M-1 三条直调改延后调度已修）：三件套 deb 80,698 B，SHA `0ddbb798eb605392ec48e6344da429151f4a5f18d928a04cf39713e2428aac07`；dylib 278,664 B，SHA `f3844a602a0840b33ebe7669af21181538173cc1c52027ad1c38e6f8c6a954ec`；plist 76 B，SHA `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。control：包名 `com.aitu.bluedhush`、版本 1.0.0、架构 iphoneos-arm64、依赖 mobilesubstrate (>= 0.9.5000)；filter plist 含 `com.danlan.xiaolan` 与 `com.bluecity.blued` 两个 bundle（与 flextest 只写一个不同，**保持原样**）；`Tweak.xm` 912 行；`BHOverlay.m` 2431 行；`Makefile` 的 `BluedHush_FILES` 共 7 个文件（`Tweak.xm BHSettings.m BHOverlay.m BHRemove.m BHRemoveDelegatePatch.m BHRemoveSweep.m BHRev14Soulmate.m`），**无 `BHProbeP1.m`**。
- Arue 2026-12-09 09:27 真机首测：没有闪退，但白块还在；header 稳在 277（=109+101+67），导航栏下空白 174pt，首行头像顶 287pt 无被吞。**本轮融合后 header 仍应是 277**——变了即污染，停下查。
- 回滚仍是 REV17；禁装：REV19、REV18、REV16、REV14、REV12、REV10、REV9。
- **REV21 修法版（提交 `2b48400`）是 shelved 候选、禁装**（后被 `bbab637` revert）；**REV21-P1 探针（提交 `10f275e`）只读，P-1 未证实**（`rev21-p1-verdict.md`，279 行，28,682 B，SHA `a0b61811…`：entry 10–13 五条方法探针调用数全 0，`numberOfRows` 哨兵 -1；日志不是从启动开始、entry 1–9 缺失、下拉刷新 0 次，判未证实而非 Fail；补测仍待做）。
- **基线陷阱（必读）**：Ai-TuTu 当前 HEAD（`60f3c32`）的 `projects/bluedhush/` 里含有探针代码——`Tweak.xm:8` `#import "BHProbeP1.h"`、`:806` `BHProbeP1Install()`、`Makefile` 的 `BluedHush_FILES` 含 `BHProbeP1.m`（`BHProbeP1.h` 595 B、`BHProbeP1.m` 14,612 B）。**本轮基线是 `c3851e2`，不是 HEAD**：要么从 `c3851e2` 分支出来做融合，要么先把探针文件从 HEAD  revert 干净。REV22 的 dylib 里 `074R21P1` 出现 0 次、`BHProbeP1` 出现 0 次（见 §3.1）。

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 集成调研报告 `flex-integration-research.md`（358 行，34,495 B，SHA `5414f71d…`；结论“有条件能集成”，路线 A + 三个前置条件） | §4.1 公开 API（`showExplorer` 主线程要求）、§4.3 `setSkippedViewPredicate` 排除 BH* 视图、§4.4 关闭路径（面板先收起、球 toggle-FLEX）、§4.5 入口日志、§5 窗口层级（FLEX 1999、入口球 2001）、§6.3 网络默认关、§10 Stage 2 计划 | A（GitHub API / raw 拉取 / 文件直读实测） | §1 全部依据；§2 铁律；§3 验收标准 |
| 2 | Stage 1 修复任务书 `task-flex-stage1-fix-taskbook.md`（216 行，48,593 B，SHA `7f5b5570…`，tag `FLEX-S1F1-20261209`） | §1.1 验证日志、§1.2 修法 A（A1 主窗设回 key + A2 show 前强制 frame）、§1.3 修法 B（show 后换玻璃，每次 show 都做）、§2 铁律 ㉜–㉞ | A（起草实测） | §1⑤ 三件套移植；§3.1 静态检查 |
| 3 | S1L2 任务书 `task-flex-stage1-i18n-fix-taskbook.md`（84 行，7,902 B，SHA `43f1a02d…`，tag `FLEX-S1L2-20261209`）+ S1L2 验收报告（§0.1） | §1.1 emoji 词典、§1.2 L-1–L-5、§1.3 屏幕串覆盖表 | A（代码 + 二进制核对） | §1⑤ 汉化移植；§3.1 词典核对 |
| 4 | REV20 验收记录 `rev20-verification-summary.md`（§0 提交与文件、§2 二进制核对、§3 计数核对） | 三件套 SHA、replacement 20/20、guard 29/29、control/filter、文件表（11 个文件 SHA） | A（代码 + 二进制核对） | §0.4 基线；§3.1 回归核对 |
| 5 | 仓库现状（2026-12-09 17:47 实测，HEAD `60f3c32`） | `projects/bluedhush/`：`BHOverlay.m` 2431 行，增强分类球 `:599-603`（只 1 个功能球「轨迹」，key `BHKeyTouchTrail`）；`BHSettingsKeys.h` 22 行，19 个 key，无 flex key；`BHSettings.m`：`BHAllKeys()` 全注册 `@YES`（见 §1② 的默认关陷阱）；取证球 `BH_ENABLE_DUMP_BALL 1`，红色 40pt + 「取证」标签，`:1457-1500`；`projects/flextest/`：`Tweak.xm` 418 行，`Makefile`（`PACKAGE_VERSION = 1.0.0-4`，`FLEXTest_FILES = Tweak.xm FLEXI18N.m`，before-package 拷 libFLEX + 7 LICENSE），`FLEXI18N.h`（`FLEXI18NStart(UIWindow *)` / `FLEXI18NStop(void)`），`vendor/libFLEX.dylib` 1,571,988 B，`vendor/licenses/` 7 份 | A（raw 直读实测） | §1②–⑥ 全部接线点；§2 铁律 |

## §1 任务范围（只做下面 6 件，不多做）

**总原则：原样移植，不重新发明。** 修法 A/B、汉化、dlopen、toggle、日志全部从 `projects/flextest/`（提交 `60f3c32`）原样搬进主插件，只改日志前缀与入口接线（面板开关 → FLEX 球）；不改 FLEX 源码、不重编 libFLEX、不碰卡片行、不碰 12 组 hook。

### ① 把 libFLEX.dylib 打进主插件 deb，按需 dlopen

- 同一个文件，不重编：取 TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib`（1,571,988 B，SHA `ba7db9da…`），归档前核对 SHA，不一致就停下，先查是不是拷错了文件。
- 打包：沿用 flextest `Makefile` 的 before-package 写法，把 `libFLEX.dylib` 拷进 deb 的 `Library/MobileSubstrate/DynamicLibraries/`（与 `BluedHush.dylib` 同目录，候选 A 的 `dladdr()` 拼路径才能找到它）+ 7 份 LICENSE 拷进 `usr/share/doc/com.aitu.bluedhush/`（FLEX 主 LICENSE + 6 份第三方，沿用 `projects/flextest/vendor/licenses/` 的 7 个文件，不许只附主 LICENSE）。
- **dlopen 只在用户点 FLEX 悬浮球那一刻才发生**（见 ②③）：`%ctor` 里不 dlopen、启动时不 dlopen、开关开时不 dlopen、面板打开时不 dlopen。第一次点球时先试候选 A（`dladdr()` 取自身路径拼同目录 `libFLEX.dylib`），A 失败记 `dlerror()` 原文再试候选 B（`/Library/Application Support/FLEXLoader/libFLEX.dylib`）；A 成功就停，不再试 B。两条路径的 `dlerror()` 各自单独一行，不许混成一行写。
- 主 dylib 与 FLEX 零链接依赖：只 `dlopen` + `objc_getClass("FLEXManager")` 动态取类（flextest `Tweak.xm:239-243` 的写法原样搬）；FLEX 头文件不进主工程，只声明最小 `@interface FLEXManager`（`+sharedManager` / `-showExplorer` / `-hideExplorer`）。
- dlopen 失败时 fail-safe：记一行日志（`dlerror()` 原文一字不许改），球留在原地，下一次点按重试，不闪退、不藏球、不弹面板。

### ② 入口：开关在增强分类球里，开关控制独立 FLEX 悬浮球（Arue 2026-12-09 17:46 亲口纠正，本轮入口唯一设计）

- **开关放在增强分类球的面板里**：`BHOverlay.m:599-603` 的增强分类 `items` 数组加第 2 个功能球——`@{ @"key": BHKeyFlexDebug, @"short": @"调试" }`（2 字，沿用 DESIGN.md 短词规则；「轨迹」不动，仍是第 1 个）。沿用现有 items 数组驱动的开关球机制，不另发明开关 UI。
- **开关 `BHSwitch_flex_debug`，默认关**。新增 key 常量 `BHKeyFlexDebug` 到 `BHSettingsKeys.h`（值 `@\"BHSwitch_flex_debug\"`，与现有 19 个 key 同口径）。
- **默认关的陷阱（必读，写错即不可交付）**：`BHSettings.m` 的 `BHAllKeys()` 会给表里每一个 key 注册 `@YES`，且 `BHSwitchEnabled` 在值取不到（nil）时返回 YES。**所以 `BHKeyFlexDebug` 不许放进 `BHAllKeys()`**；必须在启动时单独给它注册 `@NO`（例如启动时显式 `registerDefaults:@{ BHKeyFlexDebug: @NO }`，或等价的单独注册路径，二选一，写清走了哪种）。验收时二进制与真机双重核对：全新安装（无旧偏好残留）后开关必须是关、FLEX 球必须不存在（见 §3.1、§5）。
- **开关开 → FLEX 悬浮球出现；开关关 → FLEX 悬浮球立即消失**：
  - 开：立即创建一个独立的 FLEX 悬浮球（见 ③），不需要杀进程、不需要重进 App、不需要先点别的球；开关翻开的那一刻球就出现。
  - 关：悬浮球立即消失（窗口销毁或隐藏，写清走了哪种）；**若 FLEX 正开着，一并收起/关闭**（先 `hideExplorer`、停汉化定时器，再撤球——顺序写死，不许只撤球留着 FLEX 窗口在上面）。
  - 开关状态持久化沿用现有 `BHSetSwitch` / `NSUserDefaults` 机制；App 重启后若开关仍是开，启动时恢复建球（只建球，不 dlopen，见 ①）；若开关是关，启动时不建球。
- **dlopen 与开关的关系写死**：开关关着时永远不 dlopen、不加载任何 FLEX 代码、不创建 FLEX 球窗口、不调用任何 FLEX 方法；开关只是“让球出现”，加载发生在点球那一刻（见 ①③）。
- **取证球保持独立不动**：红色取证球（`BH_ENABLE_DUMP_BALL 1`，40pt + 「取证」标签，`BHOverlay.m:1457-1500`）的代码、窗口、默认位置、单击 dump 行为一律不动；FLEX 球与取证球互不干扰（默认位置不许盖住取证球，两个球都可拖动，见 §3.1、§5）。

### ③ FLEX 悬浮球（独立球，点球打开 FLEX）

- 移植 flextest 的球（`Tweak.xm:396-411` `BHFTCreateBall` + `BHFlexBallView`，原样搬，只改日志前缀）：40×40 红色圆形球，白字 `FLEX`（11pt），窗口 level `UIWindowLevelAlert + 1.0` = 2001（压过 FLEX 窗口 1999，球永远在 FLEX 工具条上面，看得见、点得到），默认停在屏幕右下角附近（flextest 口径：`x = W-60, y = H-120`；**默认位置不许盖住取证球**，若与取证球默认位置重叠，往上挪一格，写清最终坐标），可拖动（pan，4pt 阈值，拖动后不触发点按）。
- **单击 = toggle FLEX**：FLEX 未开则 `showExplorer`（先修法 A、再 show，见 ⑤），已开则 `hideExplorer`。toggle 语义以实际状态为准，不以标志位为准：`gFTShown` 只在 show 成功且全屏后置位（S1F1 已修的粗糙边，不许改回去）；show 失败下一次点按必须重试 show，而不是走 hide。
- FLEX 打开期间：面板先收起（点球时若面板开着，按点空白收起的同一路径收起面板，再 dlopen、再 show）；FLEX 开着的时候点主入口球 = `hideExplorer`（toggle-FLEX），不许再把面板弹出来（面板在宿主 keyWindow level 0，会被 FLEX 盖住，弹出来也看不见）。
- FLEX 球的窗口只收自己 40×40 矩形内的触摸，其余漏给下层（flextest 口径）；球窗口永不 `makeKeyWindow`（主插件一贯规则）。
- 日志：沿用 flextest 的日志文件 `BHFlexTest.log`（与主插件的 `BHOverlay.log` 分开，免得混在一起分不清是谁写的；日志前缀 `[BHFlexTest]` 原样保留，移植时不许改名）；以下每行必须有，缺一行即验收缺证据：`[BHFlexTest] ctor`、`[BHFlexTest] ball created level=2001`、`[BHFlexTest] ball tap`、`[BHFlexTest] dlopen try <路径>`、`[BHFlexTest] dlopen ok <handle>` 或 `[BHFlexTest] dlopen fail <dlerror() 原文>`、`[BHFlexTest] FLEXManager got` 或 `nil`、`[BHFlexTest] networkObserverEnabled=<0/1>`（每次 show 前读一次，必须是 0）、`[BHFlexTest] showExplorer called` / `[BHFlexTest] hideExplorer called`、`[BHFlexTest] key restored to host window=<…>`、`[BHFlexTest] explorerWindow frame set to <…>`、`[BHFlexTest] fixA effective=<0/1>`、`[BHFlexTest] glass replaced count=<n>`、`i18n scan replaced=<n> skipped=<n> dict=363`、`i18n total replaced=<n>`、`i18n guard selfcheck rejected=<n> dict=363`。每行带时间戳（精确到秒）与进程名，日志从 App 启动开始记，不许只截尾巴。

### ④ 网络监听强制关（代码里写死，不许留能打开的口子）

- 启动时显式写 `NSUserDefaults` 的 `flex_networkObserverEnabled = NO`（防止哪次 FLEX 升级改了默认值、或 Arue 手滑打开后忘关；调研报告 §6.3：FLEX 默认就是 NO，但本轮再加一道保险）。
- 每次 show 前读一次该 key 并记进日志（必须是 0，见 ③ 日志清单）；若发现它是 1，先停下写进结果文件，不许继续测、不许继续 show。
- 代码里 `setNetworkDebuggingEnabled:YES` 出现 0 次；`flex_networkObserverEnabled = YES` 出现 0 次；不许在真机步骤里打开 FLEX 的网络工具页；不许给 FLEX 的网络开关留任何调用侧入口。
- 验收标准里加一条：开 FLEX 前后各抓一次 Blued 正常请求（身边页列表能刷出来），网络监听开关状态记进日志。

### ⑤ 修法 A、修法 B、全汉化三件套从 flextest 原样搬进主插件，行为不变

- **修法 A（首次 show 前按屏幕尺寸保证窗口全屏，flextest `Tweak.xm:251-296` 原样搬）**：A1——点按回调里，在 dlopen 成功、`FLEXManager` 取到之后、第一次访问 explorerWindow 之前，先找到 Blued 主窗（`rootViewController` 是 `BluedBaseTabbarController`、bounds 为全屏 440×956 的那个窗口），对它调 `makeKeyWindow`；若找不到全屏主窗，记 `key restore failed` 并继续走 A2，不许停。A2——第一次 `showExplorer` 之前，先访问 explorerWindow（触发懒加载创建），立即把它的 frame 设为当前 foreground `UIWindowScene` 的 bounds（取不到 scene 则退回 `UIScreen.mainScreen.bounds`；取了哪条写进日志）。**时机是铁律**：A1 必须在第一次访问 explorerWindow 之前，A2 必须在第一次 `showExplorer` 之前；explorerWindow 是懒加载只创建一次，事后补救无效。`showExplorer` 之后 `explorerWindow.frame` 必须是全屏（440×956，允许 ±1pt 浮点误差），不是全屏即修法 A 未生效。
- **修法 B（玻璃换 blur，flextest `Tweak.xm:124-151` 原样搬）**：`showExplorer` 之后做（工具条在 `viewDidLoad` 里才创建，show 之前遍历不到它）；从 explorerWindow 的视图层级递归遍历，找到全部 `UIVisualEffectView`，其中 effect 类名含 `Glass`（`UIGlassEffect`，iOS 26+ 才有，判断时用 `@available(iOS 26, *)` 守卫，不许在低系统上直接引用该类）者，把 effect 换成 `[UIBlurEffect effectWithStyle:UIBlurEffectStyleSystemMaterial]`；若换完仍全黑，再把该 view 的 effect 置 nil 并设不透明底色（沿用 S1F1 的二选一，写清走了哪种）。只遍历 explorerWindow 自己的视图层级，不许遍历宿主主窗；只换 effect，不许动 frame、约束或布局代码。**每次 show 都做一遍**（工具条可能在 hide/show 循环里重建），每次都记 `glass replaced count=<n>`。
- **全汉化运行时替换（flextest `FLEXI18N.h/.m` + `FLEXI18NDict.h` + `i18n-zh.tsv` + `gen_i18n_dict.py` 原样搬，提交 `60f3c32` 的版本，363 条）**：`FLEXI18NStart(UIWindow *explorerWindow)` 在 show 成功且全屏后调用，`FLEXI18NStop()` 在 hide 时调用；扫描根为 explorerWindow，不另建窗口；可见期间每 0.5 秒复扫一次（主线程，弱引用，hide 时 invalidate）；覆盖控件与容错四条（㊀ 精确全串匹配、㊁ 单条 `@try/@catch` 隔离、㊂ 只改文字不动结构、㊃ 翻不出保持英文）原样保留；词典文件随代码提交（Ai-TuTu 可见、可审）。**本轮不改词典**：S1L2 的 3 条漏网 transient 串（`Setting superclasses…` / `Saving Image…` / `Browse Bundle as Database…`）仍按 S1L2 L-5 的结论留在未翻清单里，不在本轮补词典、不重编词典。
- **三件套的顺序写死**（S1L1 验收 §5 的顺序，搬进主插件不变）：pre-show 扫描 → A1 主窗设回 key → A2 强制 explorerWindow 帧 → `showExplorer` → `fixA effective` → post-show dump + 换玻璃 → +0.3s 复测 → 汉化启动。`showExplorer` / `hideExplorer` / 修法 A / 修法 B 全包在 `dispatch_async(dispatch_get_main_queue(), ...)` 里（`explorerWindow` 的 getter 有 `NSAssert(NSThread.isMainThread, ...)`，FLEXManager.m:57）。
- **`setSkippedViewPredicate` 排除 BH* 视图**（调研报告 §4.3）：第一次 dlopen 成功后、第一次 show 之前调一次，把我们的球/面板视图排除在 FLEX 点选之外（谓词：类名以 `BH` 开头即跳过）；只调一次，不许每次 show 都调。

### ⑥ 主插件现有 12 组 hook 与全部开关行为不变；REV20 白块状态不变；不碰卡片行代码

- 12 组 hook（`msg_recall`、`msg_label`、`no_splash`、`no_nearby_ad`、`no_dating_banner`、`no_carousel`、`no_nearby_list_ad`、`no_visitor_ad`、`clean_tabbar`、`local_svip`、`privilege_all`、`album_save`）与后续开关（`no_mine_vip`、`no_mine_service`、`no_call_module`、`no_session_call_card`、`no_chat_heart`、`no_official_acct`、`touch_trail`）的行为一律不变；replacement 实测仍是 20/20、guard 仍是 29/29（REV20 §3 的计数，见 §3.1）。
- REV20 白块状态不变：header 仍是 277（=109+101+67）；三态目标（423.5/277.0/322.5/176.0）与三态机逻辑 diff 为空；不改任何高度、约束、frame 相关的代码。
- **不碰卡片行代码（P-1 未证实，REV21 修法候选仍 shelve，不许顺手合入）**：不许出现 `p_shouldShowRecommendModule` 返 NO、不许出现 `BHSwitch_no_scene_match`、不许出现 `+cellHeight` 替换、不许改 `nearbySceneMatchingModelArray`、不许改 `synchronizeTopHeaderWithHeight:` 之外的任何高度方法。`2b48400` 的任何一行代码都不许出现（见 §3.1 的 grep 核对）。

## §2 铁律（REV19/REV20 铁律继承 + Stage 0 的 4 条 + Stage 0 重试的 2 条 + Stage 1 的 3 条 + S1F1 的 3 条 + S1L1 的 4 条 + 本轮新增 4 条）

继承（Stage 1 任务书 §2、S1F1 任务书 §2、S1L1 任务书 §2 逐条仍有效，执行时先读一遍再动手；与本轮无关的条目——例如 BHLog 格式串、sweep 守卫、height 回调禁调 `cellForRowAtIndexPath:`——本轮不写 BluedHush 高度代码，不触发，但铁律本身仍有效）：
- 原工程资料只作排错对照，不直接照抄；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规）。**本轮适用范围见 §0.0**：FLEX 是第三方开源库，不是原版插件；本轮不改 FLEX 源码、不抄原版插件实现。
- 同一修法最多两轮（**本轮是 FLEX 融合第 1 轮**）；写 replacement 前先查 076 表（本轮不写 replacement，不触发）；计数必须当天重算，不许沿用旧算式；**结果文件必须写 TanTa 推送提交**（推送时间以 GitHub API / 提交时间为准，见 §0.0）。
- 不许碰 LiveContainer（Ai-TuTu `projects/livecontainer-autopip/`，Arue 2026-12-05 说过不汇报也不碰）；不许碰 Ai-TuTu 里其他项目的文件夹与仓库根目录外的配置；Minis 结果文件执行完立即推，不等审过。

Stage 0 新增（4 条，继续有效，违反即不可交付）：
- **新铁律 ㉓：不改 FLEX 源码。** 任何一个 .m / .h / .mm / .c 都不许改（改一行即分叉，以后没法跟上游）；编译错误只记不改；需要改源码才能编过时，停下写进结果文件等父侧定夺。
- **新铁律 ㉔（本轮改写）：只改 `projects/bluedhush/`，flextest 只读作参考。** 本轮主工程就是 `projects/bluedhush/`（与 Stage 0/1 相反——那几轮不许碰主工程）；`projects/flextest/` 只读作移植参考，一律不动（不动它的 `Tweak.xm`、`FLEXI18N.m`、词典、`Makefile`、control、vendor）；`builds-flex/` 里的 `libFLEX.dylib` 与 stage1 成品不许覆盖。
- **新铁律 ㉕：不碰 instructions.md 以外的 TanTa 路径。** 本轮只写四处：结果文件 `bluedhush-exchange/results/task-flex-stage2.md`、产物 `bluedhush-exchange/builds/`（REV22 三件套，见 §4）、镜像 `bluedhush-exchange/builds-flex/stage2/`（同名三件套，见 §4）、构建日志 `bluedhush-exchange/results/task-flex-stage2-build.log`（见 §1⑥/§4）；`instructions.md`、`README.md`、其他 `results/` 文件、`builds-flex/libFLEX.dylib`、`builds-flex/stage1/` 一律不碰。
- **新铁律 ㉖：行号、SHA、大小全部实测。** 结果文件里的每一个数字（文件数、行数、字节数、SHA-256、SDK 版本、clang 版本、编译耗时、推送时间）都要有实测命令与输出作依据；凭记忆写的数字一律按错算。

Stage 0 重试新增（2 条，继续有效）：
- **新铁律 ㉗：`.a` 来源只认 LLVM 官方发布包。** 本轮不用 `.a`（不重新编 FLEX），但 `libFLEX.dylib` 只认 TanTa `builds-flex/` 里 Stage 0 重试编出的那一个（SHA `ba7db9da…`）；不许 Minis 自己重编一个顶替、不许从别处下一个 dylib 顶替。
- **新铁律 ㉘：不许写 shim。** 主插件代码里不许出现任何 `__isPlatformVersionAtLeast` 的自实现。

Stage 1 新增（3 条，继续有效；㉙ 改写）：
- **新铁律 ㉙（本轮改写）：入口只走增强分类球里的开关 + 独立 FLEX 球。** 开关在增强分类球面板里（§1②），FLEX 球独立悬浮（§1③）；不许在主插件里另起第三种入口（不许常驻菜单、不许手势触发、不许自动弹出）；测试用的 40pt 红球只存在于 flextest 测试包里，主插件里的 FLEX 球是 §1③ 的那一个，不许把 flextest 的 `%ctor` 自建球逻辑搬进来（主插件里球只由开关创建）。
- **新铁律 ㉚：REV22 是正式功能，不是测试包。** 包名、版本、描述按主插件口径写（见 §4）；不许把它写成“测完即卸载”的测试包、不许用 flextest 的包名 `com.aitu.bluedhush.flextest`；结果文件里不许声称“FLEX 已集成”之外的任何未验证结论（汉化效果与 C-2① 的完整回答仍以 §5 真机为准）。
- **新铁律 ㉛：不许开网络监控。** 见 §1④；代码里 `setNetworkDebuggingEnabled:YES` 出现 0 次；`flex_networkObserverEnabled = YES` 出现 0 次；每次 show 前必须读一次并记日志（必须是 0）。

S1F1 新增（3 条，继续有效）：
- **新铁律 ㉜：修法 A 必须发生在第一次 showExplorer 之前。** 见 §1⑤；事后补救无效——若日志证明 A1 做晚了，写清顺序并判修法 A 未生效，不许事后改 frame 冒充修好。
- **新铁律 ㉝：只动调用侧运行时，不动 FLEX 的类与方法。** 修法 A 只在主插件自己的点按回调里调 `makeKeyWindow` / 设 frame；修法 B 只递归遍历 explorerWindow 的视图层级换 effect；汉化只改系统控件的文字。**不许 swizzle、不许给 FLEX 的类加分类或方法、不许改 FLEXManager.m:55 与 FLEXExplorerToolbar.m:50-56。**
- **新铁律 ㉞：两处修法都无效就停，不许叠加第三种修法。** 本轮只验 A、B 两处；A 证伪则修法 A 无效、只看 B；两处都无效就停手等父侧决策。**不许自行开第 2 轮修法，不许改 FLEX 源码绕过去，不许换签名方式绕过去。**

S1L1 新增（4 条，继续有效）：
- **新铁律 ㊱：FLEX 源码 0 改动，`libFLEX.dylib` 不重编。** 包内、vendor、TanTa 归档三处 SHA 必须仍是 `ba7db9da…`。
- **新铁律 ㊲（本轮改写）：只改 `projects/bluedhush/`；flextest 只读。** 见 ㉔；不碰主插件之外的任何项目。
- **新铁律 ㊳（本轮改写）：包名仍 `com.aitu.bluedhush`，版本仍 1.0.0；REV 编号用 REV22。** 见 §4；**禁止用 REV21 编号**（与 shelve 的修法版 `2b48400` 混淆）；成品三件套只叫 `BluedHush`（覆盖式不带版本号），归档 `builds/` 与 `builds-flex/stage2/` 两处（见 §4）。
- **新铁律 ㊴：词典文件必须随代码提交；结果文件必须附“已翻对照表 + 未翻清单 + 源码抽取统计”。** 沿用 S1L2 的表（363 条；未翻清单含 3 条漏网 transient 串与 `⏳  NSURLCache.sharedURLCache` 代码标识行，见 §1⑤）；本轮不改词典，表的内容照 S1L2 的抄，不许重算一遍冒充新数。

本轮新增（4 条，违反即不可交付）：
- **新铁律 ㊵：基线是 `c3851e2`，不是 HEAD。** 见 §0.4；REV22 的父提交必须是 `c3851e2`；`BHProbeP1.m/h` 不许进包，`Tweak.xm` 不许 import `BHProbeP1.h`、不许调 `BHProbeP1Install()`；dylib 里 `074R21P1` 与 `BHProbeP1` 出现 0 次。
- **新铁律 ㊶：开关默认关，写死在注册层。** 见 §1②；`BHKeyFlexDebug` 不许进 `BHAllKeys()`；启动时单独注册 `@NO`；全新安装后开关必须是关、FLEX 球必须不存在。
- **新铁律 ㊷：开关关时 FLEX 代码零加载。** 开关关着时不 dlopen、不建球、不调任何 FLEX 方法、不访问 `FLEXManager`；`%ctor` 里不 dlopen、不建球。违反即不可交付（静态 grep + 真机日志双重核对，见 §3.1）。
- **新铁律 ㊸：不碰卡片行，REV21 修法候选仍 shelve。** 见 §1⑥；`2b48400` 的任何一行代码都不许出现；P-1 未证实之前不写任何卡片行修法。

## §3 沙箱验收（Minis 自验 + 父侧独立复验）

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **基线对**：代码提交的父提交是 `c3851e2`（GitHub API 核实）；`Tweak.xm` 912 行基线之上只加 FLEX 集成相关改动；`BHProbeP1.m/h` 不在 `BluedHush_FILES` 里；`Tweak.xm` 里 `BHProbeP1` 出现 0 次；dylib 字符串里 `074R21P1` 出现 0 次、`BHProbeP1` 出现 0 次；`074R22-20261209` tag 字符串出现 ≥1 次。
- **改动范围对**：只改 `projects/bluedhush/`（新文件 `BHFlex.h/.m`、`FLEXI18N.h/.m`、`FLEXI18NDict.h`、`i18n-zh.tsv`、`gen_i18n_dict.py`、`vendor/libFLEX.dylib`、`vendor/licenses/` 7 份 + 改 `BHSettingsKeys.h`、`BHSettings.m`、`BHOverlay.m`、`Tweak.xm`、`Makefile`、`control` 仅限 FLEX 集成相关处）；`projects/flextest/` 0 改动；`builds-flex/libFLEX.dylib` 与 `builds-flex/stage1/` 0 改动。
- **开关默认关对**：`BHKeyFlexDebug` 不在 `BHAllKeys()` 里（grep 验证）；启动时单独注册 `@NO` 的代码行找得到（行号引用）；`BHSwitchEnabled(BHKeyFlexDebug)` 在无偏好残留时返回 NO（代码走读：nil 时不走 `BHAllKeys` 的 YES 注册、走单独注册的 NO）。
- **开关关时零加载对**：`%ctor` 里 `dlopen` 出现 0 次、`objc_getClass("FLEXManager")` 出现 0 次、建 FLEX 球调用出现 0 次；建球调用只在开关开的处理函数里出现；dlopen 调用只在 FLEX 球点按回调里出现（grep 行号引用）。
- **dlopen 路径对**：两条候选路径都在代码里（A 同目录 `dladdr()` 拼路径、B `/Library/Application Support/FLEXLoader/libFLEX.dylib`），先 A 后 B 的顺序写清；`dlerror()` 原文各自单独一行。
- **修法 A/B 对**：A1（主窗设回 key）与 A2（show 前重设 frame）都在第一次 `showExplorer` 之前（代码顺序 + 日志行号引用）；修法 B 只遍历 explorerWindow 的视图层级换 `UIVisualEffectView` 的 effect，每次 show 都做；代码里无 swizzle、无 FLEX 类修改（grep 验证：`MSHookMessage` / `MSHookFunction` / `method_exchangeImplementations` / `class_addMethod` 出现 0 次）。
- **汉化对**：`FLEXI18NStart` 只在 show 成功且全屏后调用，`FLEXI18NStop` 在 hide 时调用；词典 363 条，`kFLEXI18NPairCount = 363`；TSV ↔ `FLEXI18NDict.h` 逐条一致；生成脚本复跑逐字节复现；14 条 emoji 行逐条在词典里（emoji + 双空格原样）；容错四条（㊀–㊃）在代码里找得到对应实现（行号引用）。
- **网络监控关对**：代码里 `setNetworkDebuggingEnabled:YES` 出现 0 次；`flex_networkObserverEnabled = YES` 出现 0 次；启动时写 `flex_networkObserverEnabled = NO` 的代码行找得到；每次 show 前读一次并记日志的代码行找得到。
- **主线程对**：`showExplorer` / `hideExplorer` / 修法 A / 修法 B 全包在 `dispatch_async(dispatch_get_main_queue(), ...)` 里。
- **12 组 hook 回归对**：replacement 实测 20/20（12 个 `r12_` + 6 个 `BHR14_` + `r18_syncTopHeaderWithHeight` + `r17_setAllSessions`，逐项 grep 列出）；guard 实测 29/29（REV20 §3 口径）；`cellForRowAtIndexPath:` 真实调用 0 处；三态常量（423.5/277.0/322.5/176.0）与三态机逻辑 diff 为空。
- **卡片行零碰对**：`p_shouldShowRecommendModule` 出现 0 次；`BHSwitch_no_scene_match` 出现 0 次；`+cellHeight` 替换 0 处；`nearbySceneMatchingModelArray` 写操作 0 处；`2b48400` 的 diff 内容（`bbab637` revert 的那份）逐项 grep 不在 REV22 代码里。
- **包信息对**：control 包名 `com.aitu.bluedhush`、版本 1.0.0、架构 iphoneos-arm64、依赖 mobilesubstrate (>= 0.9.5000)；filter plist 含 `com.danlan.xiaolan` 与 `com.bluecity.blued`（与 REV20 一致）；deb 内含 `BluedHush.dylib` + `libFLEX.dylib`（SHA `ba7db9da…`）+ `BluedHush.plist` + 7 份 LICENSE；`BluedHush.dylib` 为 arm64 单架构、无 FLEX 链接依赖（`otool -L` 里无 libFLEX）；二进制字符串抽查：`074R22-20261209` ≥1、`BHSwitch_flex_debug` ≥1、`i18n scan` ≥1、`fixA effective` ≥1、`networkObserverEnabled` ≥1、`dlopen` 相关串齐全。
- **日志已上 TanTa**：最终版完整构建输出已随结果文件推上 TanTa（附录或单独日志文件，见 §4），不许只留沙箱 SHA 指纹；构建日志含 `EXIT=0` 显式一行（Stage 1 的 L-3 教训：日志里没有 EXIT 行不算干净）。
- **结果文件口径**：五句话提交口径齐全（见 §0.0）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；节编号唯一且顺序正确。

### 3.2 两种结局（只取其一，写死）

| 结局 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **Stage 2 通过（融合成功）** | ① §3.1 静态检查全过；② §5 真机步骤 1–9 全部完成且证据齐全；③ 开关关时无 FLEX 球、无 dlopen（日志为证）；④ 开关开 → 球出现 → 点球 → FLEX 全屏中文可用（截图为证）；⑤ 12 组 hook 抽查正常、header 仍 277（截图/dump 为证）；⑥ 开关 3 次无闪退；⑦ 网络监听全程关（`networkObserverEnabled=0` 日志为证） | C-3 满足；FLEX 已融合进主插件增强分类球；下一轮 Stage 3（直达视图层级 + 取证联动）或回白块主线，由 Arue 定 | 下一轮由父侧定夺；本轮结果文件写清 Stage 3 的待办（不展开） |
| **Stage 2 不通过（融合失败）** | ① §3.1 任一静态检查失败（基线错、开关默认开、关时仍 dlopen、卡片行被碰、FLEX 源码被改）；或 ② §5 真机任一步失败且证据齐全（dlopen 失败两条 `dlerror()` 原文 / 弹不出 / 一弹就闪退 `.ips` + 最后 20 行日志 / 开关失灵 / 球盖住取证球点不到）；③ FLEX 源码 0 改动、主工程 12 组 hook 未动、测试 tweak 未自行改签名绕过 amfi | 融合降级为「暂缓」，除非父侧另定方案（例如换落盘路径、换签名方式、换触发方式——**本轮不许擅自换**，等父侧定夺） | 停，不要往 Stage 3 走；结果文件写清失败种与证据，等父侧定夺；止损线：融合修一轮仍不行就 shelve FLEX 回白块主线 |

### 3.3 判定

两种结局（通过 / 不通过）只取其一，§3.1 的静态检查齐全，方可算本轮完成。**融不好不是失败，是结论**——把失败种与证据写清楚就是本轮的交付物，不许为了“融进去”去改 FLEX 源码、改签名方式、换 API、开网络监控、叠加第三种修法。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage2.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（开关接线位置与默认关注册代码行、FLEX 球创建/销毁代码行、dlopen 两条路径的试法、修法 A/B 与汉化的移植对照表——flextest 行号 → 主插件行号逐项对、打包命令与完整输出、Arue 真机步骤的逐条证据、或失败路径的证据）；已翻对照表 + 未翻清单（沿用 S1L2 的表，见 ㊴）；文件 SHA + 字节数复核表（实测，不许凭记忆）；五句话提交口径（主插件 Ai-TuTu 提交、libFLEX.dylib 的 TanTa 路径 + SHA、沙箱 REV22 三件套 SHA、TanTa `builds/` 归档 SHA、`builds-flex/stage2/` 镜像 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；时间线（沙箱编译/打包/归档/推送/Arue 真机五段时间自洽）；节编号唯一且顺序正确。
- 编译：沙箱 Altare sg-sgp04（Theos `make package`，见 §1① 第 2 条），`-j1` / `-j2`（编前先看 `memory.current`；沙箱真实配额 1.65 核 / 约 4.4 GiB，别按 `nproc` 的 16 核规划）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
- 产物归档（两处，SHA 必须一致）：
  1. **主槽位**：TanTa `bluedhush-exchange/builds/BluedHush.{deb,dylib,plist}`（覆盖式，主插件一贯口径；覆盖前核对现有 `builds/` 里是探针版三件套——deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`——覆盖即表示探针版下线，写进结果文件）。
  2. **FLEX 阶段镜像**：TanTa `bluedhush-exchange/builds-flex/stage2/BluedHush.{deb,dylib,plist}`（新建子目录，同名三件套，SHA 与主槽位逐项一致；另附 `builds-flex/stage2/libFLEX.dylib` 单独归档一份，SHA `ba7db9da…`，方便父侧单独核对）。
  - **不许覆盖** `builds-flex/libFLEX.dylib`、`builds-flex/stage1/` 的任何文件；**不许把 REV22 写成 `FLEXTest` 包名**；**不许用 REV21 编号**。
- **Arue 真机证据的回传方式**：沿用之前 REV20/探针/Stage 1 的发证据方式——`BHFlexTest.log` 与 `BHOverlay.log`（从启动开始的完整日志，不截断）、截图、触发前后的 view dump 直接发到本旁聊，不走别的渠道，不新发明。Minis 收到 Arue 发回的证据后，把证据逐条对进结果文件（哪条证据对应 §5 的哪一步，写清），再推结果文件；**Arue 还没发回证据，结果文件不许写“真机已验”**，只写沙箱侧已完成的部分，等证据回来了再补。
- **回滚**：REV22 出问题 → 重装 REV20 三件套（`~/workspace/your_files/` 存档，deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`）；闪退回滚 REV17。`FLEXTest-fix.deb` 1.0.0-2 不是 REV22 的回滚（它是独立测试包，不含主插件功能）。

## §5 真机步骤（给 Arue，10 步，按顺序做，一步留一个证据，跳步即证据缺口）

Arue 在 iOS 27 真机上做，Blued 7.50.3。开始前手机上应装着 REV20（或 P-1 探针版，见第 1 步）与 `FLEXTest-i18n-fix.deb` 1.0.0-4（17:45 截图那台）。

1. **先卸测试包，再装 REV22**：先卸载 `FLEXTest` 测试包（1.0.0-4；不卸会有两个 FLEX 球，分不清哪个是主插件的）；再按装 REV20 的同一流程自签安装 REV22 三件套（覆盖安装，不卸载主插件）。证据：安装成功的截图（安装器显示已安装 `com.aitu.bluedhush` 1.0.0）。
2. **杀进程重进，看开关默认关**：杀掉 Blued 进程重进；点主入口球（黄色小悬浮球）打开面板，点「增强」分类球，看里面是不是有两个开关球——「轨迹」与「调试」；「调试」开关必须是关的（灰/未选中态）。证据：增强面板截图（两个开关球都看得见，「调试」是关）+ `BHOverlay.log` 从启动开始的完整日志（首行是启动 tag `074R22-20261209`，不截断）。
3. **开关关时没有 FLEX 球**：关掉面板，回到身边页，看屏幕上有没有红色 FLEX 球——**必须没有**（只有主入口球与红色取证球）。证据：身边页截图（无 FLEX 球）+ `BHFlexTest.log` 里无 `dlopen` 行（开关关时零加载的证据）。
4. **开关开，FLEX 球出现**：再点主入口球 → 增强分类球 → 点一下「调试」开关球（开）；FLEX 红色悬浮球立即出现在屏幕右下角附近。证据：截图一张（FLEX 球看得见，取证球也在，两个球不重叠）+ 日志里的建球行（`ball created level=2001`）。
5. **开关关，FLEX 球立即消失**：再进增强面板，点一下「调试」开关球（关）；FLEX 球立即消失。证据：截图一张（FLEX 球已消失，取证球还在）+ 日志行。**若 FLEX 正开着时关开关（代码防呆路径，真机上因面板被 FLEX 盖住点不到开关，本步只验 FLEX 关着时关开关；代码侧按 §1② 的顺序验收：先 `hideExplorer`、停汉化定时器，再撤球）。**
6. **开关开，点 FLEX 球打开 FLEX**：再把「调试」打开，点一下 FLEX 红色球，等 FLEX 工具条弹出来。证据：截图一张（FLEX 工具条全宽在屏幕顶部，5 个按钮 `菜单 / 视图层级 / 点选 / 移动 / 关闭` 都是中文，Blued 身边页在下面）+ 日志里的 `[BHFlexTest] dlopen ok`、`[BHFlexTest] FLEXManager got`、`[BHFlexTest] showExplorer called` 三行 + `[BHFlexTest] networkObserverEnabled=0` 这一行 + `[BHFlexTest] fixA effective=1` 这一行。
7. **菜单中文 + 点选 header**：点工具条的 `菜单`，看 Globals 区每一行是不是中文（`App 代理` / `主窗口` / `根视图控制器` / `Cookie`，代码标识行保持英文是对的）；再点 `视图层级`，看标题是不是“视图层级树”、搜索框是不是“筛选”；再点 `点选`，点一下身边页的 header 区域，看是不是选中 `BDNearbyHeaderView {(0, 0), (440, 277)}`。证据：菜单截图一张 + 层级页截图一张 + 点选截图一张。
8. **开关 3 次无闪退 + 主插件功能抽查**：点 FLEX 球关掉 FLEX（或点工具条 `关闭`），再点开，再关掉——开关 3 次；每次都看工具条是否仍是中文、有无闪退；然后在身边页下拉刷新一次，看列表能不能刷出来、头像能不能加载；再点一下「轨迹」开关确认轨迹功能还在（开关球能正常开合）。证据：刷新后的身边页截图 + 日志里无闪退记录。
9. **header 仍是 277**：用取证球（红色取证球，点一下）导出身边页 dump 一张，配同一时刻截图一张；header 应仍是 277（=109+101+67），首行头像顶仍约 287pt。证据：dump + 截图。**header 变了（176/67/423.5）即污染，停下查，不要庆祝。**
10. **发证据回来 + 回滚口径**：把 `BHFlexTest.log` 与 `BHOverlay.log`（从 App 启动到最后一步的完整日志，不截断）、第 2–9 步的截图、dump 发到本旁聊。**若闪退或功能打不开：立即重装 REV20 三件套恢复（`~/workspace/your_files/` 存档），把日志发回，不要反复重装 REV22；闪退时附 `.ips`（手机上导出，没有就写“未提供 .ips”，不许编一个）。**

## §6 未闭合（本轮不做，留给下一轮）

- **Stage 3**：直达视图层级 + 取证联动（功能球长按或增强球下第 3 个球直接 `presentEmbeddedTool:[FLEXHierarchyViewController delegate:...]` 打开视图层级；FLEX 里选中的 view 的类名/frame 回写进 `BHOverlay.log`）。**本轮不做。**
- **Stage 4**：验收与收尾（完整回归：去广 13 开关、面板 5 分类、轨迹、取证球、FLEX 开关全开/全关各跑一遍；确认 FLEX 关时主包行为与 REV20 一致；安装包体积增量写进报告）。**本轮不做。**
- **P-1 补测**：仍待做（从启动开始的完整日志 + 5 次下拉刷新 + 配对 dump/截图；测完重装 REV20）。与本轮互不阻塞——REV22 里不含探针代码，P-1 补测仍用探针版三件套（`~/workspace/your_files/probe-p1/`）单独跑，不许在 REV22 里顺手加探针。
- **S1L2 的 3 条漏网 transient 串**（`Setting superclasses…` / `Saving Image…` / `Browse Bundle as Database…`）：仍留在未翻清单里，下一次词典轮次再补，本轮不动词典。
- fishhook 与宿主 App 的重复符号问题（Blued 是否静态链了 fishhook 未证实）：本轮只 dlopen 已编好的 dylib，不链接宿主；若 dlopen 时报重复符号，按 §3.2 的失败路径写进结果文件，Stage 2 不展开。
- `.a` 的 arm64e 切片未单独验证（Stage 0 重试验收 §3 第 4 条；本轮不需要）。
- 任务书版本：FLEX-S2 起草 2026-12-09，基线主插件 REV20 `c3851e2` + FLEX 上游 `63a6f58` + `libFLEX.dylib`（TanTa `builds-flex/`，SHA `ba7db9da…`）+ flextest `60f3c32`，tag `FLEX-S2-20261209`。**Stage 2 跑完之前不写 Stage 3 任务书。**
