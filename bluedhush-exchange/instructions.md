# 任务 074 REV15 · 修 REV14 验收 1 致命 + 4 中危（soulmate 返回类型 / 三卡片门控 / y=109 约束调查 / 防抖补全 / 报告口径）

- task_id: 074 REV15 · build tag `074R15-20261208`
- 基线：Ai-TuTu 提交 `d27c83a`（074 REV14 代码提交，父提交 `cfe32df`）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev15.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV14

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的新规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV12/REV13/REV14 三轮前科，见 §0.1）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV14 结果文件仍有约 15 处行号错误（§5 表明确错 7 行、§1.x 正文另错 8 处），本轮起草分身已对 `d27c83a` 逐项 grep 实测（见 §0.3 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**本轮新增：凡引用 REV14 验收记录的行号，先以 `d27c83a` 复核一遍再引用**——验收记录本身也有三处计数 slip（见 §0.1 末），不许盲抄。

**提交口径（REV13/REV14 两轮的教训，本轮不许再写错）：** `d27c83a` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；REV14 结果文件称工作树产物 dylib `6b9f606b3fd8`（228,744 B）、TanTa 归档的干净检出产物 dylib `b565adbf68ba`（228,744 B），父侧二进制核查已证实 TanTa 三件套与结果文件一致（deb `424dd2caf795…` 73,156 B、dylib `b565adbf68ba…` 228,744 B、plist `8c97ffce…` 76 B，Mach-O arm64，tag `074R14` ×1、`074R10/11/12/13` ×0，deb 内 dylib SHA = 独立 dylib SHA）。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`）。结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。**树 SHA 的断言要么写清计算口径（算的是哪个目录、含不含 tree 条目、排序规则），要么删掉**——REV14 结果文件称树 SHA `e3be1cf68624`，验收用 GitHub API 树重算 4 种变体均不匹配（项目子目录 `71a1d6b97cee`、全仓 `ca41ecfdb5dd`），该断言未获佐证，本轮不许再写同款无口径断言。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（REV13 M-4 的教训，已修，本轮保留）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- **新 replacement 写之前先核类型编码**（本轮新增，F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名。
- **继承来的方法不许钩**（本轮新增，L-5 的教训）：安装前查 `definesSelf`（该类自己是否实现了该方法），继承来的方法只探不钩；`method_setImplementation` 改到超类方法会影响全部子类。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有 6 个装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 4 List + 8 Grid 隐藏行先记模型再决定）；不许动 072 与面板结构（§1.4 修防抖、§1.7 补球数确认除外，见各条）；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**（本轮新增，M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。
- **防抖必须覆盖全部关闭入口**（本轮新增，M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致；只给其中一条加防抖等于没堵住闪关。
- **y=109 不许只改 frame 就声称修好**（本轮新增，M-2 的教训）：必须先核对约束来源（constraints / translatesAutoresizingMaskIntoConstraints / KVO / 回溯），给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。

### 0.1 REV14 验收结论（`rev14-verification-summary.md`，2026-12-08 18:18；Verdict：不可交付，不要装，留在 REV13）

**致命 F-1（§1.7 爱心 (a)：soulmate getter 返回类型错配，首测场景大概率闪退）：** `BHRev14Soulmate.m` 把 `UserBasic soulmate_enable / soulmate_stage1 / soulmate_stage2` 三个 getter 的替换声明为 `static id`（:27/:40/:53），以 `((id (*)(id, SEL))orig)` 调 orig（:32/:45/:58），拿到返回值后调 `[v isKindOfClass:[NSNumber class]]`。原工程对照：`HushAntiRecall.m:774–790` 把同类 `GJIMChatSessionModel` 的同三个 getter 声明为 **`static int`**（见 §0.3）。安装代码没有任何 `method_getTypeEncoding` 校验。若 `UserBasic` 的 getter 返回 `int`（证据指向如此）：开关默认全开 + 有真实灵魂伴侣（orig=1，即进「奔波尔灞_」聊天）时，`v` 变成野指针 `0x1`，`[v isKindOfClass:]` 直接 `EXC_BAD_ACCESS` 闪退；即使不闪退，返回 `@(0)`（NSNumber 指针）给期望 `int` 的调用方，低字非零，抑制静默失效。崩溃场景就是 Arue 的首测场景（开关默认开、进灵魂伴侣聊天），REV10 同类错误（替换签名错导致闪退）的重演。另：原工程钩的是 `GJIMChatSessionModel` 的 getter，Minis 只钩了 `UserBasic`——宿主若从会话模型读状态，(a) 可能根本不生效（未证实）。→ §1.1。

**中危 M-1（三卡片门控 key 两路全错——REV13 的 M-2 同类错误重演）：** 结果文件称三卡片由 `BHKeyNoNearbyAd`（「身边」开关）门控，实测两路都不是：扫藏路径 `BHSweepGatingKey`（`BHRemoveSweep.m:250-258`）没有 `BDNearbySceneMatchingTableViewCell` 的 case，落到默认分支 `BHKeyNoSessionCallCard`（「会话卡」开关）；高度归零路径 `BHRemove.m` 的 `BHGroupForClass`（:42-76）把 `BDNearbySceneMatching*` 映到 `BHGroupDatingBanner`（:44-48），`BHGroupSwitchOn`（:78-86）查的是 `BHKeyNoDatingBanner`（「横幅」开关）。后果：关「身边」恢复不了三卡片；关「会话卡」只恢复扫藏不恢复高度；关「横幅」只恢复高度不恢复扫藏。默认全开时三路都藏，看不出问题，一测开关恢复就露馅。→ §1.2。

**中危 M-2（y=109 约束调查没做——任务书明文禁“只改 frame 就声称修好”）：** REV14 任务书 §1.5 要求探 `translatesAutoresizingMaskIntoConstraints` / `constraints` / KVO / 回溯，定约束修还是布局回调重断言。代码里没有任何此类探测；y 处理仍是 frame 写（容差由 1.0 收紧到 0.5，`BHRemoveSweep.m:158`，起草分身实测；验收记录写成 DelegatePatch 是文件名笔误）+ 诚实的 before 值日志（`BHSweepFixNearbyHeader` `BHRemoveSweep.m:114`，before 值存于 :131-134，日志 :203）。任务书指定的断点三步定位也未按要求上报。→ §1.3。

**中危 M-3（防抖只做了一半）：** 防抖 `_panelJustOpened` 只在 `ballDoBounceAndOpen`（`BHOverlay.m:1617`，检查在 :1620-1623）里查；空白点关闭 `backgroundTapped`（:918-925）没有查。任务书要求“点球 / 点空白的关闭动作都算”。16:57:18 那次空白点闪关的候选根因仍未堵上。另：点球后 0.45 s 串行 bounce 仍在 `openPanel`（:1814）之前跑，点按→现面板大概率仍超 0.5 s 预算（结果文件自己也承认了这点）。→ §1.4。

**中危 M-4（§1.10/§5 计数自相矛盾——“行号/计数全部 grep 实测”的否决项不成立）：** 结果 §1.10 同一节内：先说 `r12_` 11 个 + `r14_` 3 个 = 14 个，又说逐项数 = 12 个 `r12_`；guard 算式 `18−1+5=24`，又说“计数器个数 = 19”。验收实测正确数字：replacement 共 **15 个**（12 个 `r12_`：classVip、instVip、updateVipCardHidden、updateVipCard、layoutSubviews、shouldDisplayCallModule、shouldShowCallModule、showNsnofyView、sessionCallLiveHeaderIfNeeded、numberOfItems、cellForItem、sizeForItem；+ 3 个 `r14_` soulmate getter）；guard 声明共 **22 个**（`BHRemoveDelegatePatch.m` 19 个 + `BHRev14Soulmate.m` 3 个）。正确算式是 18−1+2+3=22。`gIn_sizeItem` 不存在（REV13 已删）。定性：报告错误，不是代码问题；但 §4.7 否决项要求“行号全部 grep 实测”，第三轮出现同类问题（REV12/REV13 均有行号错），故升中危。→ §1.5。

**低危 L-1（行号错误，约 15 处——第三轮重演）：** §5 表明确错 7 行：爱门控 `:48`→实 `:50`、爱日志 `:63`→实 `:64`、PAG 资源名 `:86`→实 `:88`、SceneMatching 目标 `:236`→实 `:238`、soulmate getter `:42`→实 `:40`、`:56`→实 `:53`、soulmate 探测 `:62`→实 `:66`；§5 表范围不准 2 处；§1.x 正文错 8 处。结果文件“行号全部本轮 grep 实测”的说法不成立。→ §1.5。

**低危 L-2（结果文件笔误）：** §1.13 写 `HTTPUserDefaults`；代码实际是 `NSUserDefaults standardUserDefaults`（`BHOverlay.m:1524` 附近，`viewDumpPath` :1524），代码正确，只记结果文件笔误。→ §5（结果文件写法要求）。

**低危 L-3（干净检出与树 SHA 未独立复现）：** 结果称 `/root/clean14` 17:52:47–17:53:11 0 error、树 SHA `e3be1cf68624`。验收方无沙箱编译，未独立复现；GitHub API 树重算 4 种变体均不等于 `e3be1cf68624`。→ §1.5、§4.6。

**低危 L-4（§1.5 P1 两项未做且未列入未闭合清单）：** 深圳入口数据层探测、主表隐藏行残留 vs 当前行区分。结果 §6 未闭合清单没列这两项。→ §1.6。

**低危 L-5（观察项，未证实）：** soulmate 安装只查方法存在，不查 `definesSelf`（探测记了 `definesSelf`，安装没用它）。若方法是继承来的，`method_setImplementation` 会改到超类的方法，影响全部子类。需真机日志看 `definesSelf` 值才能判定。→ §1.1（安装前查 definesSelf）。

**低危 L-6（观察项，结果文件已承认）：** 点球后 0.45 s 串行 bounce 仍在 `openPanel` 前，点按→现面板大概率仍超 0.5 s；真机判定。→ §1.4。

**二进制侧全过（父侧核查，不改 verdict）：** 三件套大小/SHA/tag/键串/deb 内 dylib 一致（见 §0.0 提交口径）；`reloadData` 字符串 ×4（1 处真实调用 :735 + 2 条日志格式串 + 1 处 selector 字符串，见 §0.3）；`reentrancy blocked` ×19（19 个 guard 各一条日志串，含拆分后的 M-4 Display/Show 两条）。二进制全过只证明“编出来的东西与源码一致”，不证明“源码写对了”——F-1 是源码签名错，二进制核查查不出来。

**验收记录本身的三处计数 slip（本轮起草分身复核 `d27c83a` 发现，任务书不采信这三处）：**
1. L-4 括号注称“`purgeIfDirty` 不存在”——**与实测不符**：`purgeIfDirty` 在 `BHRemove.m:259` 确实存在，且在 `handleTableCell` :280 / `handleCollectionCell` :292 被调用。真正未做的是“记 indexPath + 当时 `numberOfRowsInSection`、区分残留行与当前布局行”的判定逻辑（见 §1.6）。任务书按实测写：机制在、用法没做。
2. §3 铁律称 `cellForRowAtIndexPath:`“共 4 处（1/3/0）”——**实测为 5 处**：`BHRemove.m` :170 注释 1 处；`BHRemoveDelegatePatch.m` 4 处（:118 注释、:123 日志串、:205 `@selector`、:225 比较），0 处真实调用；`BHRemoveSweep.m` 0 处。验收记录漏数了 :118 的注释行。任务书按 5 处写。
3. M-2 称 y 容差在“`BHRemoveDelegatePatch.m:158`”——**文件名笔误，实测在 `BHRemoveSweep.m:158`**（`if (fabs(nf.origin.y) >= 0.5)`）；`BHRemoveDelegatePatch.m:158` 附近是 `bh_table_heightRow`，与 y 容差无关。任务书按 `BHRemoveSweep.m:158` 写。

### 0.2 REV14 验收缺陷承接（逐条落点，不许漏）

| 缺陷 | 等级 | 落点 |
|---|---|---|
| F-1 soulmate getter 返回类型错配（`static id`，应为 `static int`） | 致命 | §1.1 |
| M-1 三卡片门控 key 两路全错 | 中危 | §1.2 |
| M-2 y=109 约束调查没做 | 中危 | §1.3 |
| M-3 防抖只做一半（空白点关闭没查、0.45 s bounce 仍在） | 中危 | §1.4 |
| M-4 计数自相矛盾 + 行号约 15 处错 | 中危 | §1.5 |
| L-1 行号错误约 15 处 | 低危（并入 §1.5） | §1.5 |
| L-2 结果文件笔误 `HTTPUserDefaults` | 低危 | §5 |
| L-3 干净检出与树 SHA 未独立复现 | 低危 | §1.5、§4.6 |
| L-4 §1.5 P1 两项未做且未列入未闭合清单 | 低危 | §1.6 |
| L-5 soulmate 安装不查 `definesSelf` | 观察项 | §1.1 |
| L-6 0.45 s 串行 bounce 仍在 | 观察项 | §1.4 |
| REV14 其余未闭合（§1.11 诚实项、结果 §6 清单） | 按原清单续做 | §1.7 |

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规）

本轮起草前已复核 `rev9-vs-original-comparison.md`、`rev9-deep-dive-2.md` 与 REV14 验收记录引用的原工程证据，对照结论如下（与本次修复无关的不展开）：

- **soulmate getter 返回类型（本次 §1.1 的关键对照）：** `~/workspace/bluedhush-work/project/Modules/HushAntiRecall.m:774–790` 把同类 `GJIMChatSessionModel` 的同三个 getter 的替换声明为 **`static int`**（`static int (*orig_GJIMChatSessionModel_soulmate_enable)(id, SEL)` :774、替换 `static int HushRepl_GJIMChatSessionModel_soulmate_enable(id self, SEL _cmd)` :775；stage1 :782-783、stage2 同款）。REV14 验收记录另核实：`hooks_final.json`（`~/workspace/bluedhush-work/hooks_final.json`，`1358140` 在文件里出现 110 次）里两类的三个 getter 由同一调用函数读取，类型应一致。**行为目标只取“返回 int、orig 以 `int (*)(id, SEL)` 调”；实现按我们自己的运行时补丁机制重写（`static int` 替换 + 安装前 `method_getTypeEncoding` 校验），不许照抄 HushAntiRecall 的替换函数体。** 注意：原工程的替换体是透传 + TODO（:776-778 原话“原替换行为未逐行确认；先透传”），透传行为本身不是“返 0 抑制”的证据——(a) 状态层“开关开返 0、开关关返 orig”的行为目标来自 REV14 任务书 §1.7 的设计，不是原版的原话；原版只定“类型是 int”这一件事。
- **三卡片门控 key（本次 §1.2 的对照）：** 原版对 `BDNearbySceneMatchingTableViewCell` 没有任何数据层门控（Hush 注册表只登记了它的 `cellHeight`，origImp 为 0、replacement 为 NULL，纯登记——REV14 任务书 §0.3 已定性）。**三卡片的门控 key 是我们自己的设计**（sweep 藏行 + 高度归零两路都挂「身边」开关），原版没有现成的 key 映射可抄；§1.2 的修法是“两路对齐到同一个我们自己的 key”，不是“找回原版的 key”。
- **M-4 两方法（已修，保留对照）：** Enhancer 注册表给 `p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 各登了一个独立 replacement（`0x6a82c` 与 `0x6a888`），各返 NO、各尾调 orig。REV14 已按此拆分（`BHRemoveDelegatePatch.m:548` / `:560`，独立 guard :547/:559，安装 :653/:654），本轮只验收、不重做。
- **面板入口（本次 §1.4 的对照）：** 原版三处资料里没有任何悬浮球/面板入口的证据；面板是我们自己的设计，防抖与 bounce 问题按我们自己的机制修，不许往原版里找答案、更不许照抄。
- **sweep / frame 改写无原版先例**（对照报告 §5 第 1 点已定性）：原版只在数据入口与赋值点拦截，没有任何 sweep、定时扫描、frame 改写的证据；`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，(b) 路的收高度 + 修正 contentOffset 按我们自己的机制写，不许声称“原版就是这么做的”。

REV15 代码基线（`d27c83a`，本任务书起草分身实测，执行时先 grep 复核再改）：
- 9 个文件行数与 SHA-256 前 12（起草分身从 `raw.githubusercontent.com/TuTu10750/Ai-TuTu/d27c83a/projects/bluedhush/` 拉取并重算，与 REV14 验收记录一致）：`BHSettingsKeys.h` 21 行 `d80e8dec21db`；`BHSettings.m` 48 行 `8bb8b8f60bc1`（未改）；`BHRemoveDelegatePatch.m` 848 行 `da8f8171ceee`；`BHRemoveSweep.m` 741 行 `6adcb18d08a9`；`BHRev14Soulmate.m` 108 行 `aba9bffcc2ce`；`BHOverlay.m` 2405 行 `2ac3b53190a2`；`BHRemove.m` 339 行 `e97e00307964`（未改）；`Tweak.xm` 912 行 `4415fe360f3c`（tag 注释 :810）；`Makefile` 28 行（`BHRev14Soulmate.m` 在 FILES :20）。
- `BHRev14Soulmate.m`：三个 getter `static id`（:27/:40/:53），orig 以 `((id (*)(id, SEL))...)` 调（:32/:45/:58），`[v isKindOfClass:[NSNumber class]]` 后返 `@(0)` 或 `v`；orig 槽 :22-24；探测 :66（`UserBasic` 三行 :68-70 + `GJIMSessionService setSoulmate_...` :71，`definesSelf` 只记日志 :84）；安装 :88（`class_getInstanceMethod` :98、`method_getImplementation` :100、`method_setImplementation` :105；**无 `method_getTypeEncoding`、无 `definesSelf` 检查**）；注释 :20 写明不用 `class_getMethodImplementation`（防自递归）。
- `BHRemoveSweep.m`：爱心门控 :50、日志 :64（key 同源）；`BHSweepGatingKey` :250-258（蓝卡→MineVip、TopFix→NearbyAd、导航标题→NearbyAd、心形→ChatHeart、**无 SceneMatching case**、默认→SessionCallCard）；`BHSweepClass` SceneMatching :238；inspectSubtree :349-360（gkey :349、恢复分支 :357-360）；walk 心形 :446、恢复 :447、键盘心 :448；`BHSweepKeyboardHeart` 定义 :260；soulmate 安装调用 :322（`dispatch_async` 内，与 `BHProbeMineHeaderM2` :323 / `BHProbeMineVC` :324 / `BHProbeAll` :325 同批）；探头 :564/:626/:652；`BHProbeAdsModel` :602（7 字段 :606）；P-A 存在性探测 :657（只有探测，无 hook）；`BHSweepFixNearbyHeader` :114（before 值 :131-134、求和 :140-151、y 容差 0.5 在 :158、contentOffset 修正 :191-201、日志 :203）；旧注释已改写 :487-491（“每 2 秒重试”全仓 0 处）；P-J 旧行已删 :692-693（现为注释）；pj[] :699（11 项，日志 :696）、pk[] :722（10 项）；`R12PagResourceName` 定义 :88、声明 :26；深圳 sweep 藏 :342/:444、`isNearbyNavTitle` :376/:381。
- `BHRemoveDelegatePatch.m`：`BHStoreOrig` :61（调用点 5 处：:231/:245/:424/:614/:631）；M-4 Display :548（guard :547、finally :557）、Show :560（guard :559、finally :569）、安装 :653/:654；`gR12ReloadedSections` :680；`BHR12CallerTag` :708（读 `callStackSymbols` 前 12 帧）；`gR12ScheduleOneShotReload` :722（skipped 日志 :727、caller :731、log :734、`[target reloadData]` :735）；重置 :751；`r12_numberOfItems` :740（返 0 分支 :763-767、调度点 :766）；`r12_cellForItem` :777（旧调度点已删）；安装 :844/:845；classVip :463、instVip :481、安装 :645/:646；`gR12VipSavedHeight` :682（恒 0.0）、VC2 分支 :831（永不触发）；replacement 共 15 个（12 个 r12_：:463/:481/:498/:510/:527/:548/:560/:573/:585/:740/:777/:822 + 3 个 r14_）；guard 声明共 22 个（DelegatePatch 19 个 + Soulmate 3 个）；`gIn_` 出现 78 次（DelegatePatch）；`reloadData` 真实调用全仓只在 :735 一处；`cellForRowAtIndexPath:` 5 处、0 处真实调用（:118 注释、:123 日志串、:205 `@selector`、:225 比较；`BHRemove.m` :170 注释）。
- `BHOverlay.m`：tag :13（`074R14-20261208`）；取证球宏 :15（=1）；ivar :1197；hook :1271；块 :1321；frame 日志 :1322；创建 :1431-1436；tap :1484、pan :1487；`dumpBallTapped:` :1494、`dumpBallPan:` :1500；位置 key :1516-1517；`viewDumpPath` :1524；去广 items :570-585（12 项）；注释 :577；半径 :971（`(n >= 7) ? 110.0 : 100.0`）；`openGroupAtIndex` :937、for 循环 :974；`backgroundTapped` :918-925（无防抖检查）；分类球 tap `ballTapped:` :927；`ballTouchUpInside` :1586（tap 日志 :1593-1594）；`ballDoBounceAndOpen` :1617（防抖检查 :1620-1623、0.45 s 串行 bounce 注释）；毫秒时间戳 ivar :1192-1195、`_panelJustOpened` :1196（置位 :1874、清位 :1979）；`openPanel` :1814（`#if DEBUG` 包 `logCandidates` :1816-1818、present begin :1819-1820、present ok :1873-1875、close :1978-1980、合并后的一次 dispatch :1878-1883）；`triple` / `tap count` 全仓 0 处。
- `BHRemove.m`：`BHGroupMask` 枚举 :15-19（只有 `BHGroupNone` = 0、`BHGroupDatingBanner` = 1<<0、`BHGroupCarousel` = 1<<1，**无身边组**）；`BHGroupForClass` :42-76（`BDNearbySceneMatching*` → `BHGroupDatingBanner` :44-48；`BDMineVipPurchasePrivilegeCardView` → `BHGroupDatingBanner` :71-73；会话卡一族 :50-54）；`BHGroupSwitchOn` :78-86（只查 `BHKeyNoDatingBanner` 与 `BHKeyNoCarousel`）；`markTarget` :236；`purgeIfDirty` :259（调用点 :280/:292）；`isTargetIndexPath` :316（`row off by switch` 日志 :328）；`resetCache` 保留为 API。
- `BHSettingsKeys.h`（21 行）：5 个 REV13 新 key 的 `#define` 在 :17–21（`BHKeyNoMineVip` :17、`BHKeyNoMineService` :18、`BHKeyNoCallModule` :19、`BHKeyNoSessionCallCard` :20、`BHKeyNoChatHeart` :21）。
- 全仓 grep `074R1[0-3]` 为 0 处；`9 项` / `9 个开关` 为 0 处；`triple` / `tap count` 为 0 处；`每 2 秒重试` 为 0 处。

### 0.4 回滚与升级基线

REV14 已验收为**不可交付**（F-1 致命 + 4 中危，2026-12-08 18:18），**不要装**。REV14 三件套（deb `424dd2caf795…` 73,156 B、dylib `b565adbf68ba…` 228,744 B、plist `8c97ffce…` 76 B）已下载到 `~/workspace/browser_downloads/sess-222252260/`（browser-download-20261208T1001*），**没有**放进 `~/workspace/your_files/`，不许当成品发给 Arue。**REV15 从 REV13 升级安装**，不许先回滚再装、不许从 REV14 升级（REV14 没装过）。**REV15 若闪退，回滚 REV13，不回滚 072**——理由：REV13 已证实 F0 通过，且它是 REV15 的升级基线；072 太旧（无 M-2/M-3 数据层去除、mine probe 30 秒找不到、面板只有 9 开关、爱心 7 秒才删），回滚 072 等于丢掉三轮已证实的进展。REV13 三件套保留在 `~/workspace/browser_downloads/sess-222252260/` 与 `~/workspace/your_files/`（同一份）。**REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点（沿用 REV14 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §1.1/§1.2/§1.4、§5 M-1~M-6 | A–E | 行为目标对照（只取目标，不抄实现）；soulmate 返回 int、SceneMatching 无门控 |
| 2 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | §1 F 轴（M-2~M-6 行为目标） | B/C/D | 行为目标最高权威；M-4 两独立 replacement |
| 3 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3 | C | 只读行为目标，不许照抄 replacement 函数体 |
| 4 | REV14 验收记录 `rev14-verification-summary.md`（208 行，2026-12-08 18:18） | F-1 + M-1~M-4 + L-1~L-6、REV15 修复清单 6 条、二进制核查待验 | A（代码实测） | §0.1、§1.1–§1.7、§4——**本轮任务书的全部缺陷输入；其中三处计数 slip 已在 §0.1 末纠正，不许盲抄** |
| 5 | REV14 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev14.md`（33,081 B，SHA `13ab8ef6b1e302bd199f82319963767e4ced883b`） | §1 逐条回应、§5 文件 SHA + 行号复核表、§6 安装指引 | B（行号约 15 处错、计数自相矛盾；其余属实） | 只取属实部分；行号、计数、树 SHA 断言一律不采信，以 §0.3 基线清单为准 |
| 6 | REV14 任务书 `task-074-datasource-remove-ads-rev14-taskbook.md`（392 行，110,594 B） | §0.3 基线清单、§1.1–§1.13、§3 铁律、§4 验收 | A（起草实测） | §1.3/§1.5/§1.6 的原要求续做；§3 铁律继承；§1.5 的 purgeIfDirty :259 引用已按实测修正（见 §0.1 末） |
| 7 | REV13 真机测试结论（`rev13-test-analysis.md` + `rev13-test-analysis-dumps2.md`） | 三卡片 + 裁剪、点按延迟 + 闪关、我的页数据源级成立视图级不成立、嵌套表 y=109、第三处心形 | A（真机实测） | §4 验收对照的基线（本轮未新增真机证据，仍以这两份为准） |
| 8 | REV13 验收记录 `rev13-verification-summary.md`（2026-12-08 16:13–16:20） | 条件交付、2 中危 M-1/M-2、低危 L-1/L-2/L-3、REV14 必补清单 7 条 | A（代码实测） | §1.7 的原清单续做；§3 铁律继承 |
| 9 | 原工程 soulmate 证据 `HushAntiRecall.m:774–790` | 三个 getter 均为 `static int` | A（原工程源码） | §1.1 的类型证据；只取“返回 int”这一件事，不抄替换体 |
| 10 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.6 (a) 路 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表（REV13 真机 + REV14 代码侧，验收对照用）：reentrancy blocked ×132（全量 20 分钟 136，全是 M-4 `-shouldDisplayCallModule`，与 entry 严格 1:1 交替；`M-4 entry: -p_shouldShowCallModule` ×18 不配 blocked）；`nearby header fixed` ×21（全量 22；18 次 67.0、1 次 77.0、3 次 168.0，16:57:38/39/42）；`nested.frame` y 日志 21/21 次为 0（全量 22/22）——但 dump L1554 y=109，日志值是自证值；`row off by switch` 全量仅 1 次（16:57:38）；点球到 present 2–3 秒（4 次全是）、ring 再晚约 2 秒、#1 面板只存活约 2 秒（16:57:18 开 → 16:57:19 关）；heart hit 22 次 + `heart hidden (lifecycle)` 22 次（22/22 同秒）；`res=unknown` 22/22；mine probe 9/9 `via=registered`（全量 22 次）；M-3 entry 40 次 = 8 section × 5 次（全部 `orig=1 -> 0`）；M-2 entry 35 次（`vipCardHeight orig=147.4 -> 0.0` ×5）；M-3 cell class ×5（全量 7 次，全部 `440.0x258.0`，无 1×1）；M-5 `p_sessionCallLiveHeaderIfNeeded hit=1 -> nil` ×90；P-H/P-K/P-J 采样 0 条（全量仍 0 条）；`reloadData` 行 0 次（全量 20 分钟仍 0 次）；`mine header shrunk` 行 0 次；`switch off` / `restored` 行 0 次；REV14 代码侧：replacement 15 个、guard 声明 22 个、`gIn_` 出现 78 次（DelegatePatch）、`reloadData` 真实调用 1 处（:735）、`triple` / `tap count` 0 处。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排）

### 1.1 P0 致命 F-1：soulmate getter 返回类型改 `int` + 安装前类型校验（REV14 验收致命项）

- 病因（§0.1 F-1）：`BHRev14Soulmate.m` 三个替换声明为 `static id`（:27/:40/:53），orig 以 `((id (*)(id, SEL))...)` 调（:32/:45/:58），再 `[v isKindOfClass:[NSNumber class]]`。原工程 `HushAntiRecall.m:774–790` 同三个 getter 是 `static int`。开关默认全开 + 有真实灵魂伴侣（orig=1）时，`v` 变成野指针 `0x1`，`[v isKindOfClass:]` 直接 `EXC_BAD_ACCESS` 闪退；即使不闪退，返回 `@(0)` 指针给期望 `int` 的调用方，低字非零，抑制静默失效。安装代码无 `method_getTypeEncoding` 校验（:88-107 只查类/方法存在、`method_getImplementation` :100 后直接 `method_setImplementation` :105），也无 `definesSelf` 检查（探测 :66-86 记了 `definesSelf` :84，安装没用它）。
- 做法：
  1. **三个替换一律改 `static int`**：`BHR14_soulmate_enable`（:27）、`BHR14_soulmate_stage1`（:40）、`BHR14_soulmate_stage2`（:53）全部改成 `static int (...)` 声明；orig 以 `int (*)(id, SEL)` 调；开关开返 `0`（int，不是 `@(0)`）；开关关返 orig 的 int 值原样；重入守卫分支返 `0`（并记 `reentrancy blocked §1.7a -soulmate_*`，与现有一致）。**不许再出现 `id v` / `[v isKindOfClass:]` / `@(0)` 这三种写法**——改完 grep 确认 `BHRev14Soulmate.m` 里 `isKindOfClass` 为 0 处。
  2. **安装前用 `method_getTypeEncoding` 校验**：`BHR14InstallSoulmateGetters`（:88）里，对每个方法先取 `method_getTypeEncoding(m)`，校验返回类型字符是 `i`（int）且参数类型与 `(id, SEL)` 一致；校验通过才装，校验不通过记一行日志（写清类名、方法名、实际 encoding 字符串）并跳过该方法，**不许凭推测装**。校验逻辑写进结果文件（贴出判定代码的位置 + 行号）。
  3. **安装前查 `definesSelf`**：复用探测 :66-86 的判定办法（`class_copyMethodList` 里有没有该 selector），该类自己没实现该方法时只记日志、不装（继承来的方法不许钩——`method_setImplementation` 会改到超类的方法，影响全部子类）。探测函数 :66 补一条：把 `definesSelf` 的判定结果也用于安装分支（现在探测记了、安装没用，改成安装也用）。
  4. **考虑并钩 `GJIMChatSessionModel` 的同三个 getter**（原工程钩的是它；先探后钩）：探测数组 :68-71 加 `GJIMChatSessionModel` 的 `soulmate_enable` / `soulmate_stage1` / `soulmate_stage2` 三行（存在性 + `definesSelf` + `method_getTypeEncoding` 三档逐条记）；存在且是 int 且自己实现的才装（独立的三个替换函数、独立 flag、独立 orig 槽，命名与 `UserBasic` 的区分开，不许复用同一 replacement）；不存在写“不存在，不做”。**装不装 `GJIMChatSessionModel` 由探测结果定，写明选了哪个与理由**——宿主若从会话模型读状态，只钩 `UserBasic` 的 (a) 可能根本不生效（REV14 验收未证实点）；若两类都装，写清各管哪条读路径、开关关时各返哪个 orig。
  5. **探测日志补类型编码**：`BHR14ProbeSoulmateState`（:66）每行补记 `typeEncoding` 字符串（`method_getTypeEncoding` 的返回值原文），`UserBasic` 与 `GJIMChatSessionModel` 各三行，共 6 行（`GJIMSessionService setSoulmate_...` 那行只记存在性，不用补类型）；真机日志里能直接看到两类 getter 的返回类型，下一轮验收不再靠推断。
- 禁止：保留任何一个 `static id` 的 soulmate 替换；凭“原工程是 int”就跳过 `method_getTypeEncoding` 校验（原工程是参考，不是本机证据——校验必须跑）；钩继承来的方法；照抄 `HushAntiRecall.m` 的替换函数体（只取“返回 int”这一件事）；把 `@(0)` 当 int 0 返回。
- 验收（一票否决，见 §4.2）：`BHRev14Soulmate.m` 里 `isKindOfClass` 0 处、`((id (*)(id, SEL))` 0 处；安装日志里每方法一条类型校验行（写清 encoding）；真机进「奔波尔灞_」聊天（有真实灵魂伴侣）**不闪退**、连续进出 3 次不闪退；开关开时首帧无粉色（Arue 肉眼确认，见 §4.2）；开关关时三 getter 返 orig 真值（日志里 `orig=1 (switch off, restored)` 出现，进聊天窗口心形恢复）；`definesSelf=0` 的方法一条都没装（日志里写清跳过的行）。

### 1.2 P0 中危 M-1：三卡片门控 key 两路对齐到同一个 key（REV14 验收中危项）

- 病因（§0.1 M-1）：扫藏路径 `BHSweepGatingKey`（`BHRemoveSweep.m:250-258`）无 SceneMatching case，落默认 `BHKeyNoSessionCallCard`；高度归零路径 `BHRemove.m` 的 `BHGroupForClass`（:42-76）把 `BDNearbySceneMatching*` 映到 `BHGroupDatingBanner`（:44-48），`BHGroupSwitchOn`（:78-86）查 `BHKeyNoDatingBanner`。两路 key 全错且各不相同。
- 做法：
  1. **扫藏路径加 case**：`BHSweepGatingKey`（:250-258）加 `BDNearbySceneMatchingTableViewCell` → `BHKeyNoNearbyAd` 的 case（与蓝卡→`BHKeyNoMineVip`、TopFix→`BHKeyNoNearbyAd` 同款写法）；加完 grep 确认 `BHSweepGatingKey` 里出现 `BDNearbySceneMatchingTableViewCell`。
  2. **高度路径新增身边组**：`BHRemove.m` 的 `BHGroupMask` 枚举（:15-19，现只有 `BHGroupNone` / `BHGroupDatingBanner` = 1<<0 / `BHGroupCarousel` = 1<<1）新增 `BHGroupNearbyAd` = 1<<2（注释写明门控 key 是 `BHKeyNoNearbyAd`）；`BHGroupForClass`（:42-76）里把 `BDNearbySceneMatching*` 这一支（:44-48）从 `BHGroupDatingBanner` 改映到 `BHGroupNearbyAd`（只动这一支，其余支不动——`BDNearbyTopFixNowView` / `BDNearbyTopFixCallTableViewCell` / `BDNearbyTopFixAtTheMomentView_V2` 仍走 `BHGroupDatingBanner`，除非另有证据表明它们也该走身边 key，不许顺手改）；`BHGroupSwitchOn`（:78-86）加 `BHGroupNearbyAd` 的分支，查 `BHSwitchEnabled(BHKeyNoNearbyAd)`。改完写清：高度路径与扫藏路径的三卡片 key 都是 `BHKeyNoNearbyAd`，两路一致。
  3. **顺带核对蓝卡在高度路径的映射**：`BHGroupForClass`（:71-73）把 `BDMineVipPurchasePrivilegeCardView` 也映到 `BHGroupDatingBanner`。Minis 先核对蓝卡是否真的会走到 `BHGroupForClass` 的高度路径（`bh_table_heightRow` / `isTargetIndexPath` :316 的调用链里有没有蓝卡类）：走得到，就一并改映到与蓝卡数据层一致的 key（`BHKeyNoMineVip`，需新增组位或复用现有机制，写明选了哪种）；走不到，写明“未到达，无影响”并给出调用链证据（grep 结果 + 行号）。不许不核对就改，也不许不核对就声称无影响。
  4. **两路同 key 的验收写进结果文件**：扫藏路径与高度路径的三卡片 key 各贴一行日志证据（`removed BDNearbySceneMatchingTableViewCell (key=BHSwitch_no_nearby_ad)` 与高度路径的对应行），grep 验收两处 key 相同。
- 禁止：只改扫藏路径不改高度路径（或反过来）；把三卡片挂到「会话卡」或「横幅」key 上（换一个错 key 不算修）；顺手改 `BDNearbyTopFixNowView` / `BDNearbyTopFixCallTableViewCell` / `BDNearbyTopFixAtTheMomentView_V2` 的映射（无证据，不许动）；新增组位后不更新 `BHGroupSwitchOn`（新增的组没人查等于没加）。
- 验收（一票否决，见 §4.1/§4.3）：关「身边」重进身边页，三卡片恢复（扫藏恢复 + 高度恢复，两路都恢复）；关「会话卡」不影响三卡片（三卡片仍藏）；关「横幅」不影响三卡片（三卡片仍藏）；开关全开时三卡片藏 + 高度收（`nearby header fixed` 里 168 出现 0 次）；两路 key 的日志证据行写进结果文件。

### 1.3 P1 中危 M-2：y=109 约束调查（按 REV14 任务书 §1.5 原要求做，不许再只改 frame）

- 病因（§0.1 M-2）：`BHSweepFixNearbyHeader`（`BHRemoveSweep.m:114`）的 y 处理仍是 frame 写（容差 0.5 在 :158）+ 诚实的 before 值日志（before 值存于 :131-134，日志 :203）；宿主下一次布局又把 y 推回 109（dump L1554 y=109，日志 22 次 y=0 是自证值）。约束来源从未核对过。
- 做法（先调查、再选修法，顺序不许乱）：
  1. **先核对约束来源（四项全记，缺一项视为没做）**：在 y=109 被逮到的时刻（sweep 跑到的那次）记：① `nested.translatesAutoresizingMaskIntoConstraints` 的值；② `nested.autoresizingMask` 的值；③ `nested.constraints` 与 `topFix.constraints` 的清单（逐条写清约束的类 + 第一项/第二项 + 属性 + 常量）；④ frame 是被谁最后改写的——sweep 写回（:158-160 附近）后记一次带 backtrace 的观测（`[NSThread callStackSymbols]` 前 10 帧），宿主布局后 y 回 109 时再记一次（用 KVO 观测 `nested.frame`，或在下一轮 sweep 开始时记“上次写 0、本次读 109”的前后值 + backtrace）。四项结果写进结果文件，缺一项写“未探”不许编。
  2. **根据核对结果二选一，写明选了哪个与理由**：(a) 约束级修法——若 109 来自某条约束（top/height 约束），停用或修正该约束（写清约束的类 + 属性 + 值），frame 赋值只作兜底；(b) 布局回调重断言——若 109 来自宿主布局代码每次重算 frame，在宿主布局完成的回调里重断言 y=0（钩子落点先核该类自己是否实现了 `layoutSubviews`——`definesSelf` 判定，继承方法不许钩，REV11 的教训；写清钩的方法 + 类 + 行号）。不许两个都做、不许不核对就选。
  3. **断点三步定位（REV14 任务书 §1.5 补充定位的原要求，本轮必须上报，不许再换成代码阅读）**：① 记 SceneMatching 行的 height 回调（`bh_table_heightRow`，`BHRemoveDelegatePatch.m` 内，行号执行时 grep）每次的返回值与次数（每刷新一次记一次，写清该行是否在 `gBHTargetRows` 缓存里——`markTarget` `BHRemove.m:236` 是唯一入口）；② 记嵌套表 delegate 是否在 `gBHPatchedClasses` 里（`BHPatchClass` 只在 `setDelegate:` 调用时跑，delegate 若在插件加载前已设好就永远没 patch——查安装时序）；③ 记藏行前后 `nested.contentSize` 的值。三个数对上才能定是 (a) 还是 (b) 的断点，定不了就写“断点未定位”，不许凭猜选。
- 禁止：只改 frame 赋值（或只收紧容差）就声称修好；把 sweep 日志的 `nested.frame` 值当作修好的证据；在布局回调里改 frame 形成“布局→改 frame→再布局”循环；钩继承来的 `layoutSubviews`；动 `BHSweepFixNearbyHeader` 的 y 归零逻辑（:158 附近，21/21 次已证实有效，保留为每轮 sweep 的校验兜底）。
- 验收（一票否决，见 §4.1）：dump 里嵌套表 y=0（以 dump 为准，日志 y=0 不算）；连续 3 份身边页 dump（间隔 5 秒、含一次刷新）y 全是 0；滚动后 dump 一份，y 也不回 109；约束调查四项结果写进结果文件；（a)/(b) 的选择依据写清。

### 1.4 P1 中危 M-3：防抖补全 + 0.45 s 串行 bounce 评估（REV14 验收中危项）

- 病因（§0.1 M-3）：`_panelJustOpened` 只在 `ballDoBounceAndOpen`（`BHOverlay.m:1617`，检查在 :1620-1623）里查；空白点关闭 `backgroundTapped`（:918-925）没有查。点球后 0.45 s 串行 bounce 仍在 `openPanel`（:1814）之前跑（注释在 `ballDoBounceAndOpen` 内“弹簧回 1.0 带超调（0.85→1.08→0.96→1.0，0.45s），回弹结束后再爆开，三段串行”），点按→现面板大概率仍超 0.5 s 预算。
- 做法：
  1. **先把全部关闭入口列出来再加防抖**：Minis 先 grep 列出所有能关面板的入口——`backgroundTapped`（:918-925，点空白）、`ballTapped:`（:927，点分类球时 `_openGroup == idx` 走 `closeSubPanel`）、`ballDoBounceAndOpen`（:1617，`_panel` 已存在时 `ballCancelPress`）、以及 `closeAll` / `closeSubPanel` 的全部调用点（逐个列出文件 + 行号）。每个关闭入口加同一道防抖检查（`_panelJustOpened && _lastPresentMs > 0 && (nowMs - _lastPresentMs) < 0.5`，与 :1620-1623 同款条件，写清每个入口的检查位置 + 行号）；防抖窗口内到来的关闭动作记一行 `close: debounced` 日志（与 `open: debounced` :1621 同款格式）。**只给 `backgroundTapped` 加、不给其他入口加，视为没做。**
  2. **0.45 s 串行 bounce 先量后定**：毫秒时间戳已就位（tap :1593-1594、present begin :1819-1820、present ok :1873-1875、close :1978-1980），本轮先量三组实测数（每组只点一下、等 3 秒）：`tap->open`、`begin->ok`、`tap->ok`，各 4 次，写进结果文件。再按实测数二选一，写明选了哪个与理由：(a) `tap->ok` ≤0.5 s，bounce 保留不动；(b) `tap->ok` 仍超 0.5 s，把 bounce 改成与 present 并行（点球后立即 `openPanel`，bounce 只动球的 transform，不阻塞 present），或去掉串行 bounce（直接 present + 回弹并行）。**不许不量就选 (a)，不许量完超了还选 (a)。**
  3. 16:57:18 空白点闪关的候选根因复核：防抖补全后，用“只点一下、等 3 秒”的复现验证——面板稳定打开不闪关（见 §4.4）；若仍闪关，记下闪关时刻的毫秒时间戳 + 触发入口（是哪个关闭入口执行的），写进结果文件，不许凭猜定性。
- 禁止：只给 `backgroundTapped` 加防抖就声称补全；动 watchdog（全 ok，不许碰）；动拖动手势；动面板结构、分类球、动效（本次只修防抖 + bounce 并行化）；凭猜改（没上毫秒时间戳对比就改，视为没做）。
- 验收（一票否决，见 §4.4）：点球到 present ≤0.5 秒、ring ≤1 秒（毫秒时间戳实测，4 次点按全过，改前改后对比写进结果文件）；单次点按只开一次（只点一下、等 3 秒，面板稳定打开不闪关）；连点 3 次不闪关（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；`close: debounced` 日志行存在（防抖真实触发过至少 1 次，或写明“复现中无重复关闭动作触发防抖”并给出复现过程）。

### 1.5 P1 中危 M-4：报告口径——行号重 grep + 计数重写 + 树 SHA 写清口径（REV14 验收中危项）

- 病因（§0.1 M-4/L-1/L-3）：结果 §1.10 计数自相矛盾（14 vs 12、24 vs 19）；§5 表明确错 7 行、§1.x 正文错 8 处；树 SHA `e3be1cf68624` 无口径、4 种变体重算均不匹配。
- 做法：
  1. **结果文件行号逐条重 grep**：对 `d27c83a` 改动后的新提交逐项 grep 实测，禁止“区”字样；每条代码位置写清是“本轮 grep 实测”还是“沿用任务书行号（已复核）”，并写清复核方法（`grep -n` 命令 + 文件 + 提交号）。**本轮的基准数字（起草分身对 `d27c83a` 实测，执行时复核）**：replacement 15 个（12 个 r12_：`BHRemoveDelegatePatch.m:463/:481/:498/:510/:527/:548/:560/:573/:585/:740/:777/:822` + 3 个 r14_：`BHRev14Soulmate.m:27/:40/:53`）；guard 声明 22 个（DelegatePatch 19 个 + Soulmate 3 个，正确算式 18−1+2+3=22）；`gIn_` 出现 78 次（DelegatePatch）；`BHStoreOrig` 调用点 5 处（:231/:245/:424/:614/:631）；`cellForRowAtIndexPath:` 5 处、0 处真实调用（:118 注释、:123 日志串、:205 `@selector`、:225 比较；`BHRemove.m` :170 注释）；`reloadData` 真实调用 1 处（:735）；`triple` / `tap count` 0 处；`每 2 秒重试` 0 处；`074R1[0-3]` 0 处。**改动后以上数字全部重算**，不许沿用旧数。
  2. **计数逐个列出，不许只写总数**：replacement 15 个逐个列出函数名 + 行号；guard 22 个逐个列出变量名 + 行号；pj[] 11 项、pk[] 10 项逐个列出（或写清数组起止行 + 项数核对方法）；去广 12 项逐个列出 key。总数与逐项数对不上，视为没做。
  3. **树 SHA 要么写清口径要么删掉**：若写“构建输入 = 推送提交”，必须写清树 SHA 的计算方法（算的是哪个目录、含不含 tree 条目、排序规则、用的什么命令），并给出可复现的命令；写不清就删掉该断言，改写“构建输入与推送提交的关系未独立证实，以 TanTa 归档产物 + 父侧二进制验证为准”。不许再写无口径的树 SHA 断言。
  4. **干净检出证明写全**：检出目录、提交号、编译开始/结束时间、0 error 行、dylib 字符串里 5 个 key 的 grep 结果；构建时间与提交时间的先后关系写清（构建在前、推送在后，同一份文件）。
- 禁止：凭记忆写行号；写“区”字样；只改一两处行号就声称“全部重 grep”；总数与逐项数对不上还写“已核对”。
- 验收（一票否决，见 §4.7）：结果文件每条代码位置父侧逐项 grep 核对，全对；`9 项` / `9 个开关` / `区` 字样全仓 0 处（行号语境下）；`074R14` 全仓 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 M-3 一处（列出位置并注明例外）。

### 1.6 P1 低危 L-4：§1.5 P1 两项补做（深圳入口数据层探测 + 主表残留行区分）

- 病因（§0.1 L-4）：REV14 任务书 §1.5 的两项 P1 未做，且未列入结果 §6 未闭合清单。**纠正一点（起草分身复核 `d27c83a`）**：REV14 验收记录称“`purgeIfDirty` 不存在”是错的——`purgeIfDirty` 在 `BHRemove.m:259` 确实存在，且在 `handleTableCell` :280 / `handleCollectionCell` :292 被调用。真正未做的是下述判定逻辑，不是该函数本身。
- 做法：
  1. **深圳入口数据层探测**：先探 `BDNewNavigationView` 标题数组的数据来源方法（存在性先跑，方法名不编，跑通了再写替换；不存在写“不存在，不做”并继续 `hidden=1` 兜底）；存在则数据层去掉该项，sweep 的藏（`BHRemoveSweep.m:342/:444`，`isNearbyNavTitle` :376/:381）保留作兜底。验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；不许把 `hidden=1` 当去除写进结果文件。
  2. **主表隐藏行残留 vs 当前布局行区分**：`purgeIfDirty`（`BHRemove.m:259`）现有的逻辑是“当前展示的 cell 不是目标类时剔除缓存”，**不区分 indexPath 是否还在当前数据里**。本轮补判定：被藏 cell 记 indexPath + 当时该 section 的 `numberOfRowsInSection`（`markTarget` `BHRemove.m:236` 的缓存键就是 indexPath；结果文件列出每个被藏 cell 的 indexPath、当时该 section 的 `numberOfRowsInSection`、以及该 indexPath 在当前数据里是否还存在）；残留行（indexPath 已不在当前数据里）从 `gBHTargetRows` 缓存里剔除（复用 `purgeIfDirty` :259 或另写剔除路径，写明选了哪个），并记日志；当前布局行（indexPath 仍在数据里）按原清单处理。验收：当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）；残留行在缓存里 0 条（日志记 purge 次数）；全表（滚到底）隐藏占位行数写进结果文件，未滚到的写“未证实”。
- 禁止：只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）；把 `hidden=1` 当去除写进结果文件。
- 验收：两项的判定结果（做没做、做成什么样、未做的写进未闭合清单）逐条写进结果文件 §6；深圳入口与主表残留行的 dump 证据行写清。

### 1.7 P1 其余 REV14 未闭合（按 REV14 任务书 §1.11 与结果 §6 的原清单续做）

- **M-1 取样（P-A hook + backtrace，REV13/REV14 两轮诚实未做）**：给复数 `p_insertRecommendUserModelsIfNeeded` 装入口日志 + 原样透传 orig + backtrace（`[NSThread callStackSymbols]` 前 10 帧），复现进会话页转场，采插入模型的 `sessionId` / `is_ads` / 类名 / 推荐标记，连续采 10 次以上。证实 `sessionId == -1` 与推荐行对应（且正常会话行不是 -1）才写过滤器；证伪了就写「谓词证伪，过滤器不做」，取样数据原样写进结果文件。**谓词未证实前不许写 M-1 过滤器。**（存在性探测在 `BHRemoveSweep.m:657`，hook 位置先 grep 再动手；同一方法只装一套钩子。）
- **P-H/P-K/P-J 采样**：`BHProbeAdsModel`（`BHRemoveSweep.m:602`，7 字段 :606）已接线——本轮跑真机采值（每字段：存在性 + 采样到的值 + 采样次数）；P-K 10 个候选（pk[] :722）存在性跑通，逐条写落点判断；P-J 11 项（pj[] :699）存在性跑通。采样 0 条就写 0 条，不许编。
- **身份确认（模型层仍待探）**：视图层已定（dumps2 §②：主表本窗口 2 List + 8 Grid 藏着，Grid 疑似残留）；**模型层仍待探**（model 类名 + is_ads KVC 取值 + sessionId——P-H/P-K/P-J 全量 0 条，**无结论不编模型类名**；dumps2 是视图结构证据，给不出模型字段值，须等真机采样）；身份确认前不许扩大隐藏范围。
- **kick 记实测值**：`BHChatKickHeaderRelayout` 未改（REV13/REV14 两轮诚实未改）；本轮 kick 后记 `header.frame.size.height` 实测值，不许只记内部变量；M-5 返 nil 后 kick 已无触发点（REV13 真机 `chat header relayout` / kick 行 0 次）——若仍无触发点，写明「kick 已无触发点，M-5 返 nil 取代」，不许硬造 kick 日志。
- **VC2 约束手术条件做**：先确认 VC2 是否真的在用（REV11 日志只证实 VC3 的 delegate 被 patch）；若 VC2 真的在用，做约束手术（三视图手术 + 0.5pt 缓存写入，按我们自己的机制重写，不许照抄 F 轴）；若只有 VC3 活着，写明不做、`gR12VipSavedHeight`（`BHRemoveDelegatePatch.m:682`，恒 0.0）扣减分支（:831）永不触发，验收只看 `numberOfItems` + 藏 cell 的效果。
- **第三处 PAG 资源名**：`R12PagResourceName`（`BHRemoveSweep.m:88`，声明 :26）读 filePath/pagFile KVC 全空，REV13 真机 `res=unknown` 22/22——本轮若仍 unknown，改走 `class_getInstanceVariable` + `object_getIvar` 取（`_pagFile`/`pag` 字段）；读不到就写读不到的原因与下一步，不许编一个资源名。
- **第三处心形（名称旁爱心，REV14 §1.7 第 1 步未做——无 dump）**：聊天列表 + 聊天窗口各一份 dump（进聊天列表点红色取证球、进「奔波尔灞_」窗口点红色取证球），看名称旁的心形是独立视图还是名字 label 文字的一部分。(a) 灵魂伴侣徽标视图：可视图隐藏修，门控走 `BHKeyNoChatHeart`，恢复路径与 REV14 §1.1 对齐；(b) 对方昵称文字里自带的心形字符：得走文字层，**不在本轮范围，须先向 Arue 确认要不要动对方昵称文字**——结果文件写“待 Arue 确认”，不许擅自定、不许写“已确认”。**无 dump 不许编类名。**
- **3 个空 plain cell**：仍不归零，留数据层路线；不许在 height 回调里取 cell（REV10 闪退的根因）。
- **estimatedHeight 未补**：本轮不许为赶进度硬上。
- **gridDataSources 未用**：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补（见 REV14 §1.5 (a) 路的 P-K 探测）。
- **同城活动 / 同城动态**：仍无 dump，类名未知，不许编；等 Arue 补 dump 再说。
- **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
- **M-3 reloadData 断桥（REV14 已修代码侧，真机未验）**：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:766`，全仓唯一调度点；`[target reloadData]` :735 唯一真实调用；`BHR12CallerTag` :708 读 `callStackSymbols` 前 12 帧）。本轮不重做代码，只做真机验收（见 §4.5）：调用方到底是 probe 路还是 layout 路、reloadData 触发次数、cell 是否从 dump 里消失。

## §2 保留 REV14 已做对的部分

REV14 验收属实的部分全部保留（只改 §1 写明的部分，其余不动）：

- M-3 reloadData 断桥：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:766`，全仓唯一调度点）；`gR12ScheduleOneShotReload` :722（skipped 日志 :727、caller :731、log :734、`[target reloadData]` :735）；武装条件 `gR12ReloadedSections` :680 + 数量变化重置 :751；`BHR12CallerTag` :708 真读 `callStackSymbols` 前 12 帧；`numberOfItems` 回调内无同步 `reloadData`；`r12_cellForItem`（:777）里旧调度点已删。**本轮不重做代码，只做真机验收（见 §1.7 末与 §4.5）。**
- M-4 双装同守卫拆分：两 replacement 各有独立 guard（`gIn_r12CallDisplay` :547、`gIn_r12CallShow` :559）与 `@finally`（:557/:569）；安装只剩 :653/:654 各一处；旧「共用同一 replacement」注释已删（仅 :544 一处注释提及原问题）；`BHStoreOrig` 仍 5 处（:231/:245/:424/:614/:631）。
- 三击仲裁与三击取证已删干净：`triple` / `tap count` 全仓 0 处；`ballTouchUpInside`（`BHOverlay.m:1586`）单击直通 `ballDoBounceAndOpen`（:1617）。
- present 提速：`logCandidates` 包在 `#if DEBUG` 里（:1816-1818），release 不跑；+0.3s recheck 与 +0.5s log 两次 dispatch 合并为一次（:1878-1883，只留 recheck）。
- 毫秒时间戳已就位：ivar :1192-1195；tap 日志 :1593-1594、present begin :1819-1820、present ok :1873-1875、close :1978-1980。
- 12 球：去广 items :570-585（12 项）；`openGroupAtIndex` :937、for 循环 :974，无截断；半径 :971（`(n >= 7) ? 110.0 : 100.0`）。
- 取证球：宏 `BH_ENABLE_DUMP_BALL` :15（=1），全部代码包在宏里；ivar :1197、创建 :1431-1436、手势 :1484/:1487、tap :1494、pan :1500、位置 key :1516-1517（与主球分开）；dump 文件名复用 `viewDumpPath` :1524；frame 日志 :1322。
- M-1 爱心开关接管 (b) 路径：门控 :50、日志 :64（key 同源）；`BHSweepGatingKey` :250-258 按类分 key；inspectSubtree 恢复分支 :357-360；walk 分 key 块 :462-476；键盘心 :448 走爱心 key。
- M-2 面板计数纠正：`BHOverlay.m:577` 与 :971 注释已改为 12 项；`9 项` / `9 个开关` 全仓 0 处。
- P-J 旧探测行已删：:692-693 现为注释；pj[] :699（11 项）、pk[] :722（10 项）。
- `BHStoreOrig` NULL 不占槽：:61 逻辑正确（NULL imp 不写槽；NULL 占位可被真 orig 覆盖）。
- Sweep 旧注释已改写：:487-491；“每 2 秒重试”全仓 0 处。
- 身边页高度求和恒算 + contentOffset 修正：`BHSweepFixNearbyHeader` :114（求和 :140-151、contentOffset :191-201、before 值 :131-134、日志 :203）。
- 干净检出可编 + 二进制一致：REV14 干净检出 0 error（`/root/clean14`，17:52:47–17:53:11，结果文件称；验收未独立复现，见 §1.5）；父侧二进制核查全过（见 §0.0）。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证已拿掉**（主球三击仲裁与三击取证全部删除，取证只走副球）。
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13/REV14 全部禁令 + 本轮新增 3 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13/REV14 三轮前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。**本轮新增：引用验收记录的行号先复核一遍再引用**（验收记录本身有三处计数 slip，见 §0.1 末）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV14 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画，心形只认位置 + 父链谓词（`R12PagHeartDidChangeSuperview`，位置容差 @378,100 ±6、@382,2.5 ±4 + super 链过滤）。
- **禁在身份确认前扩大隐藏范围**：身边 4 List + 8 Grid 隐藏行先记模型再决定（§1.7），确认前不许加新隐藏目标。
- **禁动 072 与面板结构**：watchdog、悬浮球、分类球、动效一律不动；**本轮例外：§1.4 修防抖 + bounce 并行化（不改面板结构、不改分类球、不改动效）、§1.7 只补球数确认（不改布局算法本身，除非实测重叠才调半径/角度）**。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。**本轮新增：`BHStoreOrig` 已存在不覆盖 + NULL 不占槽**（F-2 的教训 + REV14 §1.10 的潜伏修法：槽里已有值时不许覆盖，记一行日志说明跳过覆盖；imp 为 NULL 时不占槽，允许后来的真 orig 写入）。
- **新 key 必须先有 `#define` 再引用**（F-1 的教训）：任何新开关 key，先在 `BHSettingsKeys.h` 加 `#define`，再在代码里引用；引用了未定义的宏即不可交付。
- **开关关必须调 orig 恢复**（F-3 的教训）：任何 replacement 的关开关分支必须调 orig 原样返回，不许直接返 0.0 / nil / 默认值冒充恢复；orig 为 NULL 时返默认值并记一行日志说明 orig 缺失。
- **推送源码树必须从干净检出可编译，二进制字符串必须与源码一致**（F-1 的教训）：编译前 `git clone` 新目录，不用本地改过的树；编出的 dylib 里 `strings` 必须能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清，不许再写“d27c83a（代码）+ 构建产物提交”同款含糊话。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R14` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R15 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.7 只采数据；证实后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。
- **不许谎报已删 / 已下线**：声称删掉的代码必须全仓 grep 为 0 处；声称下线的 timer 必须全仓 grep 无创建点；声称改掉的注释必须与代码一致；**声称改掉的日志 key 必须与实际门控的 key 是同一个**（M-1 的教训）。
- **不许凭猜改面板延迟**（§1.6 的教训）：没上毫秒时间戳（ball tap / present / verify / close 四处）就动手改，视为没做；改完必须有改前改后的毫秒时间戳对比。
- **本轮新增：新 replacement 写之前先核类型编码**（F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名；**安装前查 `definesSelf`**（L-5 的教训）：继承来的方法只探不钩。
- **本轮新增：两条藏匿路径必须用同一个开关 key**（M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。
- **本轮新增：防抖必须覆盖全部关闭入口**（M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致。
- **本轮新增：y=109 不许只改 frame 就声称修好**（M-2 的教训）：必须先核对约束来源，给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。

## §4 验收（设备验收标准，全部可量化；一票否决项不过即不可交付）

- **4.0 启动不崩、F0（一票否决，本轮第一条）**：从 REV13 升级安装 REV15，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R15-20261208)`；**`reentrancy blocked` 按守卫拆分统计——M-4 嵌套误拦归零**（`reentrancy blocked M-4` 全仓 0 行；若仍有，逐条写清是哪个方法、在什么调用链下被拦）；其余守卫的 blocked 各写清是哪种（真递归还是误拦）；**进「奔波尔灞_」聊天（有真实灵魂伴侣）连续进出 3 次不闪退**（F-1 的首测场景）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- **4.1 身边页（一票否决，本轮核心）**：三卡片刷新窗口不再复现占位——header 高度稳定 67（`nearby header fixed` 里 168 出现 0 次，或出现后 1 秒内回 67）；**刷新后首行完整可见**（视频 0.5 秒同款裁剪不再出现；日志补 `table.contentOffset` 修正前后的值）；身边页 dump 里 `BDNearbySceneMatchingTableViewCell` 不存在（数据层门控）或 hidden=1 且高度为 0（sweep 收高度，写明是哪种）；**嵌套表 y 以 dump 为准（dump 里 y=0；日志 y=0 是自证值，不许再当证据）**，连续 3 份身边页 dump（间隔 5 秒、含一次刷新）y 全是 0，滚动后 dump 一份 y 也不回 109；每次刷新后 SceneMatching 行 height 回调返 0 的次数 ≥1；`row off by switch` 开关全开时 0 次；`nested.contentSize` 藏行后 ≤67+1pt；约束调查四项结果写进结果文件。
- **4.2 爱心（一票否决，本轮改口径）**：**进窗口首帧无粉色**（Arue 肉眼确认；录屏灰屏看不见心形，别再用录屏验这一项）；聊天列表与聊天窗口名字旁均无粉色心形（dump 为准；第三处心形若是 (b) 文字层，写“待 Arue 确认”不许擅自改）；两处 BDPagView 进窗口 2 秒内全藏且不复现（日志“同秒藏”仍记，但**不再作为“首帧无粉色”的证据**——同秒藏和闪一下可以同时成立）；(a) 状态层替换的存在性 + 类型编码 + 替换位置（文件 + 行号）写进结果文件；开关关时 (a) 状态恢复 orig（日志里 `orig=1 (switch off, restored)` 出现，进聊天窗口心形恢复）；`definesSelf=0` 的方法一条都没装。
- **4.3 开关关恢复（一票否决）**：**关爱心重进聊天窗口，两处心形恢复**（@378,100 与 @382,2.5 都恢复；键盘心形按钮 @301.5,59 也恢复）；**关横幅不影响爱心**（横幅关、爱心开时，两处心形仍藏）；**关「身边」重进身边页，三卡片恢复**（扫藏恢复 + 高度恢复，两路都恢复）；**关「会话卡」不影响三卡片**（三卡片仍藏）；**关「横幅」不影响三卡片**（三卡片仍藏）；**关通话 M-4 嵌套调用恢复 orig**（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页，`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt；关「我的服务」重进我的页，服务 cell 恢复；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- **4.4 面板（一票否决，本轮新增）**：**点球到 present ≤0.5 秒、ring ≤1 秒**（毫秒时间戳实测，4 次点按全过，改前改后对比写进结果文件）；**单次点按只开一次**（只点一下、等 3 秒，面板稳定打开不闪关）；**连点 3 次不闪关**（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；**去广 12 球全在**（截图或 dump 里 12 个球逐个点名，「我的服务」在列）；`close: debounced` 日志行存在（或写明复现中无重复关闭动作触发防抖并给出复现过程）。
- **4.5 数据层标尺（我的页，一票否决）**：`+vipCardHeight` 实现后实测为 0（入口日志采的返回值，基线 147.4）；mine probe 的 section 计数里目标 section 变为 0；**我的页划到底实测无白空**（Arue 的判决标准：能划进白空 = 没去除；**本轮 Arue 没滑到底，静态 dump 不能代——下次测试必须滑到底并截图/录屏**）；蓝卡与 8 个服务 cell 在 dump 里不存在（不是 hidden）；**我的页 service 区 cell 尺寸正常（非 1×1pt，dump 或日志实测尺寸写进结果文件）**；mine probe 9/9 `via=registered` 保持，不再 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒；**M-3 reloadData 真机验证**：进我的页 3 次，每次 reloadData 触发次数 + 触发原因（调用方是 numberOfItems 路、cellForItem 路还是 probe 路，backtrace 区分）写进日志，`M-3 reloadData` 行不再是 0 次；header 258 是谁给的写清（`mine header shrunk` 日志 0 次的前提下，`vipCardHeight=0` 与 sweep 各贡献了多少）。
- **4.6 干净检出可编 + 源码/二进制一致（一票否决）**：推送的源码树从干净检出（`git clone` 新目录）0 error 编过；编出的 dylib 里 `strings` 能查到 5 个 key（`BHSwitch_no_mine_vip` / `no_mine_service` / `no_call_module` / `no_session_call_card` / `no_chat_heart`，各 ≥1 处）；构建输入 tar 的 SHA 与推送提交的树 SHA 一致（构建时间与提交时间的先后关系写清）；提交口径按 §0.0 写清（d27c83a 含构建产物、工作树产物与 TanTa 归档干净产物的 SHA 各写清）；`BHSettingsKeys.h` 行数 21 行且 5 个 `#define` 在列；**树 SHA 的断言要么写清计算口径（目录、tree 条目、排序、命令），要么删掉**。
- **4.7 行号全部 grep 实测（一票否决，本轮新增）**：结果文件每条代码位置写文件 + 真实行号，父侧逐项 grep 核对；**禁止“区”字样**；replacement 个数按实数写（d27c83a 是 15 个，本轮新增/删除后重算，逐个列出）；guard 声明个数按实数写（d27c83a 是 22 个，逐个列出）；`9 项` / `9 个开关` 全仓 0 处；`074R14` 全仓 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 M-3 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处（出现 5 处：注释/日志串/`@selector`/比较，逐个列出）。
- 4.8 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现；M-5 `p_sessionCallLiveHeaderIfNeeded hit=1 -> nil` 在工作（REV13 真机 ×90）。
- 4.9 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹正常；主球三击已拿掉（连点 3 次不出 dump）；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。进我的页 3 次，每次 `reloadData` 触发次数写进日志（次数 + 触发原因），混合 section 下不无限循环。
- **4.10 独立取证悬浮球（一票否决）**：点红色取证球 1 次，1 秒内出 dump 文件（`BHViewDump-YYYYMMDD-HHMMSS.txt`，行数 > 0，含 `kBHBuildTag` 074R15）；连续点 3 次出 3 份不重名（时间戳秒级不同，3 个文件都在 Documents 里）；**主球连点 3 次只开/关面板、不出 dump**（`BHViewDump-*` 文件数不变，验证三击已彻底拿掉；`triple-tap` / `tap count` 日志行全仓 0 处）；拖动后位置记忆与主球互不干扰（拖取证球后主球位置不变，反之亦然，重启后两球位置都恢复）；取证球不出现在面板球阵里（面板展开截图里只有 12 个去广球 + 分类球，无红色取证球）；开关全关时取证球仍可导 dump；关宏编译后取证球全仓无代码路径。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系、构建输入 tar 的 SHA 与推送提交的树 SHA 是否同一份文件）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV14。**干净检出证明**（检出目录、提交号、编译开始/结束时间、0 error 行、dylib 字符串里 5 个 key 的 grep 结果）。
- **§1 的 7 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。§1.1 写明三个 getter 的类型编码校验结果（`UserBasic` 与 `GJIMChatSessionModel` 各三行）与装没装 `GJIMChatSessionModel` 的理由；§1.2 写明两路 key 对齐的日志证据（扫藏与高度各一行，key 相同）；§1.3 写明约束调查四项结果与选了 (a) 还是 (b) 的理由；§1.4 写明全部关闭入口的防抖位置 + `tap->ok` 实测数与选了 (a) 还是 (b)；§1.5 写明重算后的计数（逐个列出）；§1.6 写明两项 P1 的判定结果；§1.7 写明每项续做的状态。
- **行号复核（REV13 L-1 / REV14 M-4 的教训）**：结果文件 §5 必须有一节“行号复核”——每条代码位置写清是“本轮 grep 实测”还是“沿用任务书行号（已复核）”，并写清复核方法（`grep -n` 命令 + 文件 + 提交号）；凡是“区”字样、凡是与代码矛盾的句子，一律视为未做。BHStoreOrig 调用点按实数写（5 处 + 行号）；replacement 15 个、guard 22 个逐个列出；pj[] 11 项、pk[] 10 项；**引用验收记录的行号先复核一遍再引用**（验收记录有三处计数 slip，见 §0.1 末）。
- **计数口径（dumps2 的教训）**：dump 里的类名计数以**整行类名**（` frame=` 前的 token）为准，不许用子串 grep 计数。已纠正的三处：身边页 `BDNewNavigationTitleView ×11` 实为标题 2 个（L1743/L1754，其余是 Label/ImageView/TagView 的子串命中）；我的页 `×3` 实为底栏 `BDNewNavigationTitleViewTagView`（L336/L347/L358）；`BDNearbySceneMatching ×4` 实为 1 cell + 3 item view（L1565/L1568/L1578/L1588）。结果文件凡引 dump 计数，写清是整行类名数还是子串数，子串数一律视为未核对。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。P-H 的 KVC 取值逐字段写（存在性 + 采样到的值 + 采样次数）；P-A 的取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件；P-K 的候选方法清单逐条写（类名 + 方法名 + 存在性 + 落点判断）。**soulmate 探测项逐条写类型编码三档**：存在性 + `definesSelf` + `method_getTypeEncoding` 原文，`UserBasic` 与 `GJIMChatSessionModel` 各三行。
- **写法诚实**：`BHNestedTableContentHeight` 未建好的行计 0 还是计 rowHeight，按选完的写，不许两处说法打架；§1.7 第三处心形未定写「未定」，不许写「✅ 修好」；M-6 采不到调用写「未触发」，不许写「已修」；M-1 谓词未证实写「未证实」，不许写「已证实」；`reloadData` 不许再写“一次性”（按 §1.3 选完的口径写）；NSTimer 删了写删的位置、留了写留的理由，不许写“已下线”却还在跑；日志 key 与实际门控的 key 是同一个；面板延迟不许凭猜改（毫秒时间戳对比必须有）；**`NSUserDefaults` 不许写成 `HTTPUserDefaults`**（REV14 结果文件笔误，本轮结果文件写错即视为未核对）；树 SHA 不写无口径断言。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补；3 个空 plain cell 的去留写明；VC2 约束手术做没做与原因；3 个无 `3` 后缀类名的存在性逐个写；第三处心形若是 (b) 文字层写“待 Arue 确认”；§1.6 两项 P1 的状态逐条写，不许漏列）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **我的页 dump 已够，不必重补**：3 份 dump（17:14:58/17:15:01/17:16:33）已到手，dumps2 结论已出（8 cell 全在、`reloadData` 0 次）；下次测试的重点改为**划到底实测**（本轮 Arue 没滑到底，静态 dump 不能代白空验收）+ REV15 修完后的新 dump（验证 cell 已从层级里消失）。
2. **身边页 dump 已够，不必重补**：1 份 dump（17:16:37，1827 行）已到手，dumps2 结论已出（SceneMatching cell 藏行在、嵌套表 y=109、主表 2 List + 8 Grid 藏着）；下次测试补 REV15 修完后的新 dump（验证 y=0、三卡片行已除、首行不再裁剪），并补首行裁剪的实测（本轮 dump 时已滚到深处，顶部行不在窗口内，无法判定）。
3. **聊天列表 + 聊天窗口各一份 dump**：定位名称旁心形的视图类（§1.7）；并请 Arue 肉眼确认进窗口首帧有没有粉色（录屏看不见，以他眼睛为准）。
4. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
5. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
6. **第三处爱心的 PAG 资源名与渲染内容**：§1.7 补读后若仍读不到，写明读不到的原因与下一步，不许编一个资源名。
7. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
8. **3 个空 plain cell**：本轮若 §1.6 还没归零，留给下轮的数据层路线，不许在 height 回调里取 cell。
9. **M-007/M-008 落地**：§1.7 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV16，M-009 兜底；不许凭空猜基类名。
10. **M-1 过滤器**：§1.7 谓词证实后的轮次再写，本轮只采数据。
11. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
12. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
13. **REV14/REV12/REV10/REV9 禁装**：REV14（F-1 致命 + 4 中危，`074R14-20261208`，`d27c83a`，启动后进灵魂伴侣聊天大概率闪退）、REV12（F-1/F-2/F-3）、REV10（`074R10-20261208`，`779561bd`，启动即闪退）、REV9 全部禁装。设备从 REV13 升级装 REV15（见 §0.4），REV15 若闪退回滚 REV13，不回滚 072。
14. **爱心 (a) 状态层已修为本轮 P0**（见 §1.1）：不再是备选；(b) 路径保留作兜底。
15. **独立取证悬浮球（REV14 §1.13，已交付）**：40pt 红色球挂「取证」标签，默认右下角，单击即导 dump；主球三击取证已拿掉，取证只走副球；成品时移除或并入功能由 Arue 定（`BH_ENABLE_DUMP_BALL` 宏集中控制）。**长期原则（§2）**：主球只做插件功能，取证测试都走副球；以后新增取证手段先上副球，不要回主球上加。

### §6 安装指引（给 Arue 的大白话）

1. 设备当前是 REV13 → **直接装 REV15**（不要先回滚）。REV14 / REV12 / REV10 / REV9 一个都别装。REV15 若闪退，回滚 REV13（不是 072）。
2. 装完打开 Blued，先只点一下黄色小悬浮球、等 3 秒：面板应该 0.5 秒内就开，不闪关；再点去广分类，等环散开后数一数——去广功能球应该是 12 个，「我的服务」在不在、标签挤不挤，看一眼告诉我。
3. **先测 F-1 修没修**：进「奔波尔灞_」的聊天窗口，连续进出 3 次——一次都不能闪退；进窗口首帧看有没有粉色，有没有以你眼睛为准（录屏灰屏看不见，别录聊天窗口）。
4. 看日志就看设备上 App 的 `Documents/BHOverlay.log`，找这些行：
   - `build=074R15-20261208`（版本对不对）
   - `mine collection found (#1 via=registered)`（我的页登记成功）
   - `M-2 entry: +[BDMineHeaderView3 vipCardHeight] orig=147.4 -> 0.0`（开关开）
   - `M-3 cell class: ... size=WxH`（看是不是 1×1）
   - `reentrancy blocked M-4` 应该 0 行（以前是 132 行）
   - `nearby header fixed: nestedH=67.0`（三卡片那 168 不应该再出现）
   - `§1.7a install UserBasic -soulmate_enable`（爱心状态层装上，带类型校验行）
   - `M-3 reloadData (once per section, sec=... caller=layout|probe)`（我的页重排终于触发，调用方写清是 layout 还是 probe）
   - `dumpball: tapped -> dump`（取证球）
   - `close: debounced`（防抖真实触发过，复现连点时看）
5. 顺手导 dump（点红色取证球，单击就出，不用再三击黄色主球）：**优先补聊天列表一份 + 进「奔波尔灞_」窗口一份**（定位名字旁那颗粉色小爱心到底是个视图还是昵称文字里自带的字符）；我的页与身边页 dump 上轮已够，**不必重补**，REV15 修完后各补一份新的就行（验证 cell 已从层级里消失、嵌套表 y=0、三卡片行已除）。
6. 开关恢复实测（全开测完再做）：关「爱心」重进聊天窗口，看两处心形 + 名字旁的心形回不回来；关「横幅」看爱心受不受影响；关「身边」看三卡片回不回来；关「会话卡」/关「横幅」看三卡片受不受影响（应该不受影响）；关「通话」看 M-4 还拦不拦；关「我的VIP」看蓝卡回不回来。
7. 进聊天窗口首帧有没有粉色，**以你眼睛为准**（录屏灰屏看不见，别录聊天窗口）。
8. 取证改用红色副球：以后导 dump 点右下角红色「取证」球，单击就出，不用再三击黄色主球；主球连点 3 次应该只开/关面板、不出 dump（如果还出 dump，说明三击没删干净，告诉我）。
