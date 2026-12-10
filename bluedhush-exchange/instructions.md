# 任务书：REV25 + REV26 合并只读探针（REV26-MERGED-PROBE-REV1）

Tag: `REV26-MERGED-PROBE`
新 build tag: `074R26M1`
task_revision: `REV26-MERGED-PROBE-REV1`
宿主：Blued 7.50.3
基线：Ai-TuTu main 实际 HEAD `7e111ecf4def33cf7abbe83417a17dba6eac83cf`（本地挂载 `~/workspace/aitu-tu-069`，分支 main，2026-12-07 03:00:17 UTC，commit `bluedhush: build log [skip ci]`，工作区干净；Minis 分支时记录实际 HEAD，不一致即停，不得自动切换基线或覆盖文件）
归档：三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）；主结果 `bluedhush-exchange/results/task-rev26-merged-probe.md` + 附件（见 §12），Minis 执行完立即推 GitHub
任务性质：只读调查、运行时证据采集；产物性质：独立探针候选 build；是否允许修法：禁止；是否允许改变宿主业务行为：禁止

## §0 证据锚点（只读对照，不靠猜）

1. **合并由来与未执行声明**：REV25（同城门控探针，tag `SAME-CITY-SWIPE-PROBE-20261210`）与 REV26 REV1（白块调用链探针，tag `WHITE-109-CALLSTACK-PROBE-20261210-REV1`）均已起草、**均从未贴给 Minis、均从未执行**；本轮唯一有效执行指令是 REV26-MERGED-PROBE-REV1，**不得把两份历史任务书分别执行两次**。GPT 第三轮裁决（`gpt-debate-white109-merged-verdict.md`，会话 28，2026-12-10 19:59）：批准合并为单一探针 build，不批准修法。HANDOFF.md §1 已刷新并推上 TanTa（commit `a4c7a8f63347078e3be8deee87c8aa612c7c09de`），新会话先读 HANDOFF.md §1 再读 instructions.md。
2. **原工程对照**：老师原版 Hush 5.19.4 对同城左滑四层（源码/注册表/dylib 字符串/运行日志）0 命中，什么都没做；第三方原版 BluedEnhancer 2.20.3 做了手势返 NO + x 钳 0 双保险（登记与行为见 `same-city-swipe-investigation.md`），**只作对照参考**；两个原版均无针对身边页白块 / 109 / totalHeight 的已知处理；GitHub 公开检索亦无任何仓库 hook 过第三方 App 的计算型 header 高度 getter（`p_totalHeight` 29 命中全是苹果 SDK 头文件）。跟进修法必须融进我们自己的插件结构和运行时补丁机制，按我们自己的运行时补丁机制重写；**REV10 直接照抄致栈溢出闪退是教训**。本轮是探针，修法一行不许进。
3. **REV24 已确立的数字**（`white-109-hunt-device-analysis.md`，2026-12-10 18:43–18:45，build 074R24，日志 12,437 行）：白块仍 277（7/7 dump 最小可见 cell y=277.0，`headerH=277.0` ×876 行）；B1 同刻采样 46 行，`total−footer−top=109` 在 **46/46 行**成立；footer=67.0 全程恒定且 REV23F1 已证实是加项（67→111 与 ret 277→321 精确同步 +44）；switchTop 两轮证伪（不是加项）；top 稳态 101.0；`tableView:heightForHeaderInSection:` 与 `tableView:heightForFooterInSection:` 两个 delegate 方法两轮调用均为 0 次；聊天闪修复 CHAT-FIX-A1 与 CHAT-FIX-A2 调用各 0 次（覆盖缺口，不是修法失败）；12 个采样候选全恒定、无一等于 109；searchBarView 全程 nil（-1.0 哨兵，未测到）；crash 0 次。
4. **三态时序（REV24）**：A 启动初 2 行 ret=total=176.0；B 过渡 2 行 ret=277.0、total=176.0、top=0、switchTop=101；C 稳态 42 行 ret=total=277.0、top=101。**注意：A 态的 top / switchTop 值从未在任何一轮日志摘要里列出，本轮必须实测记录，不许从 B/C 态反推补齐。目标高度只写 168pt（277−109）；A 态与 B 态的实测 totalHeight 数值绝不是目标。**
5. **GitHub 新假设 H1-CARD-101+8**（`github-research-white109-samecity.md` §3）：109 = 隐藏的场景匹配卡片行 101 + 8pt 间距。算术全对：P3 测过 `+cellHeight` 恒 101.0；稳态 `ret−sum` 恒 8.0；101+8=109；top=0 时 109 仍在，与 top 无关。关键口子：P3（P-1 Fail）只证伪了 `heightForRow` 问 `+cellHeight` 的**行高路径**，没证伪 `totalHeight` 内部把卡片行高度计入总和的**求和路径**；dump 里 `BDNearbySceneMatchingTableViewCell` 全程 `hidden=1`，藏起来不等于没算高度。H2（tableHeaderView 与吸顶栏两段合成）、H3（floating 预留高度）、H4（sectionHeaderTopPadding / estimated 高度分量）见该报告 §3，本轮 C 项一次补齐读值（甲类已完成，见第 6 条）。
6. **甲类 REV26-PRE 全部完成**（包位置 `~/workspace/goals/bluedhush/hidden_files/REV26-PRE/`，MANIFEST：`REV26-PRE/REV26-PRE-MANIFEST.md`；41 张截图；抓取 2026-12-10 19:16–19:54 CST；身边页稳态 C；Blued 7.50.3；REV24 build 074R24-20261210）：
   - TopFix 链全是 67：TopFix 自身 440×67、内层表 440×67、contentSize 67；四条 Masonry 约束全是贴边（内层表 top/left/right/bottom == TopFix 对应边，1:1，无 constant、无 multiplier），无 height 约束、无 109 相关量；HeaderView 唯一子视图就是 TopFix。GPT 第二层（TopFix 内部约束/子视图藏 109）基本排除。
   - HeaderView 就是白块：frame 440×277，六个 frame 变体一致、无 transform；`_accessoryViewFrame` {0,0,0,0}；277−67=210 的空白不是藏了视图，是 frame 高度本身就是 277。
   - C 项（UIKit 表格布局）全部排除：tableHeaderView 就是 BDNearbyHeaderView（高 277）；sectionHeaderTopPadding=0；estimatedSectionHeaderHeight=0；estimatedSectionFooterHeight=0；allowsHeaderViewsToFloat 记 UNAVAILABLE_IN_FLEX（FLEX 只出方法签名、无属性行，未点 Call）。
   - ScrollView 六项：frame 440×956、contentSize {880,956}（440×2，两页并排）、contentInset 全 0、adjustedContentInset 全 0、contentOffset {0,0}、safeAreaInsets {62,0,83,0}（标准值）。
   - BVC/导航栏：BVC 为 BDNearbyBViewController 0x127cc8700（ScrollView delegate，ivar `_delegate` 一致）；view.frame 440×956；additionalSafeAreaInsets {0,0,0,0}；navigationController 为 BluedNavigationController 0x127cc0c00；navigationBarHidden=1，navigationBar frame (0,-106;440,44)，hidden=YES，translucent=1；导航带来的 inset/offset 调整均为 0。GPT 第三层（contentInset/安全区/导航栏联动）彻底排除。
   - D1：场景匹配 cell 实例存在（hidden=1），frame 高 ≈ 0（1.19e-07）；内含 3 个 BDNearbySceneMatchingItemView，均为 127×89，x=15/148/281，y=6；布局 6+89+6=101。数据在、只是藏起来了；hidden=1 不等于没卡片。数据源内容 FLEX 看不到，待本轮补证。
   - H-APPLY 新候选（只记录、不先 hook）：bd_setFrame:（Blued 全局 frame 写入方法，多处出现）、_rectForTableHeaderView、heightForAutohidingTableHeaderView、_setHeightForTableHeaderViewHiding:、_pinsTableHeaderView、_isTableHeaderViewHidden。
   - **MANIFEST 声明：本包仅为 REV24 稳态快照，不得冒充 A/B/C 时序证据。** 实例地址分属不同代（抓取期间页面自然重建），绝不拼成一条链。
7. **GPT 前两轮裁决要点**（详见 `gpt-debate-white109-verdict.md` 与 `gpt-debate-white109-planning.md`，会话 28）：需补证，暂不批准修法 hook；109 已定位到计算关系中，但还没定位到代码来源中——算术关系成立不等于宿主真的按三个独立组件相加；首选落点是 `BDNearbyBViewController` 里实际把高度应用到 `BDNearbyHeaderView` 的方法，具体 selector 待调用栈确认，不许凭类名猜；直接 hook totalHeight / p_totalHeight 减 109 明确不批准（共享语义风险：所有调用方都会拿到改过的值）。

## §1 接手与基线核验

- 新会话开始后，先读 TanTa/bluedhush-exchange/HANDOFF.md §1，再读 instructions.md 的 REV26-MERGED-PROBE-REV1。必须确认 HANDOFF 已包含：REV22 回滚情况；REV23 拒收原因；REV23F1 聊天闪修复 CHAT-FIX-A1..A5；REV24 真机结论；同城调查现状；REV25、REV26 原任务书未贴给 Minis、未执行；GitHub H1-CARD-101+8 假设；GPT 前两轮裁决；REV26-PRE 甲类证据；禁止安装版本清单。不得把未执行的 REV25、REV26 任务书描述为已完成。
- 源码基线：以本任务书头部的实际 HEAD（`7e111ecf4def33cf7abbe83417a17dba6eac83cf`）为准。执行前必须记录 Git commit、工作区是否干净、相关源码文件 SHA-256、tables/objc_meta-7.50.3.txt SHA-256、当前 REV24 build 身份、当前插件运行时补丁机制入口。任务书不得凭记忆填写不存在或未经核实的 commit、SHA 或路径。如果实际基线与本任务书不一致，停止，不得自动切换基线或覆盖文件。
- 命名（全文统一）：聊天闪修复 CHAT-FIX-A1..A5（冻结不动）；高度生产链 H-PROD；高度应用链 H-APPLY；switchTop 写入位置 H-SWITCH-WRITE；H1 卡片行假设 H1-CARD-101+8；同城门控 CITY-GATE；同城滚动序列 CITY-OFFSET。高度生产链/应用链不得再称旧 A1/A2（旧命名已废弃，防与 CHAT-FIX-A1..A5 混淆）。

## §2 全局禁止事项

1. 只读探针，不得加入修法代码。
2. 不得修改 totalHeight、p_totalHeight、switchTop 的业务返回值或存储值。
3. 不得修改 BDNearbyHeaderView.frame。
4. 不得修改 contentOffset、contentInset、adjustedContentInset。
5. 不得修改 _disableScroll。
6. 不得改变同城分页门控结果。
7. 不得改变 tab 数据、卡片数据源、cell hidden、frame 或约束。
8. 不得新增定时器、延迟重写、持续纠正 frame 的逻辑。
9. 不得全局 hook UIView setFrame: 或无条件记录全局 bd_setFrame: 调用栈。
10. 不得无证据批量安装 UIKit 私有方法 hook。
11. 不得修改聊天闪修复 CHAT-FIX-A1..A5。
12. 不得修改 D1 sessionName 区分键。
13. 不得修改现有 FLEX 融合实现。
14. 不得把同城页左滑线既有结论重新打开。
15. 不得在探针版中混入任何修法候选。

## §3 方法与类型编码核验

- 所有新增探针方法必须先核对 tables/objc_meta-7.50.3.txt（076 方法表）。要求：找到真实类名、selector、类型编码；对 expected 和 runtime encoding 使用同一套结构化归一化规则；只忽略 ABI frame size、argument offset 等布局数字；保留返回类型、参数数量、参数类型、指针层级、数组长度、结构体、block、qualifier；不得全局删除所有数字；记录原始 encoding、归一化结果、比对结果。
- 不匹配、未知或无法确认的 selector 一律跳过。同一方法只允许安装一套 hook。每个探针入口第一条有效操作必须记录入口日志。入口日志为 0 时，只允许检查安装状态，不得修改函数体。
- 安装行逐条记 `installed=1/0` 与 enc，安装前附模拟复算 MATCH。不许再出现 REV23 式安装失败（expect 未归一化）。

## §4 探针模块 CITY-GATE（同城分页门控，REV25 原样并入）

4.1 目标：只读确认门控 ①–③ 的实际输入和判断结果，不改变宿主原始行为。
4.2 门控定义（逐项记 0/1，写进结果文件）：
- ① bvc=1/0：沿响应链找到 `BDNearbyBViewController`；
- ② nav=1/0：取到该 VC 的 `newNavigationView`；
- ③ tabs=N：读导航视图的 `configModel` 与 `tabLabelModels`，要求 `tabLabelModels.count >= 2`；tab1=1/0：`tabLabelModels[1]` 存在且就是同城 tab（见 4.5）；gate=1/0：①–③ 全成立。
- ④ 的开关语义（`HeIsFlipModeEnabled` / `HeIsNoRegionTabEnabled`）是 Enhancer 自家开关，本轮不复刻、不判定，只记我们这一侧 `BHSwitch_no_nearby_ad` 的开关状态作对照。
4.3 采集项：门控 ① 的输入、结果；门控 ② 的输入、结果；门控 ③ 的输入、结果；_disableScroll 当前值及读取时机；CITY-OFFSET（contentOffset.x 完整变化序列）；当前页面身份；当前 scrollView 对象地址；tabLabelModels[1] 的存在状态、对象身份和必要只读字段；进入同城、离开同城、返回身边页的生命周期节点。
4.4 落点（全部只读：只记日志，不改返回值、不改参数、不写 ivar；每个采样点缺失记 `-1.0` / `nil` 哨兵，**绝不把哨兵算进任何求和**）：
- CITY-GATE-1a `BDNearbyScrollView gestureRecognizerShouldBegin:`：每次调用时采样——入参手势是不是自家 `panGestureRecognizer`（是/否）、门控 ①–③ 是否成立、`_disableScroll` 读值；**返回值一律取 orig 的原值返回**，不许返 NO。
- CITY-GATE-1b `BDNearbyScrollView setContentOffset:` 与 `setContentOffset:animated:`：每次调用时采样 `contentOffset.x` / `y`（左滑过程中的实际取值序列，**只记不钳**）；原样调 orig，参数一个字节不改。
- CITY-GATE-1c 入身边页时（`BDNearbyBViewController viewDidAppear:` 或首次采样时）采一次门控链全貌：响应链能否找到 BVC、能否取到 `newNavigationView`、`tabLabelModels.count`、第 2 个 tab 模型的身份（见 4.5）。
4.5 tabLabelModels[1] 身份确认：对 `tabLabelModels[1]` 依次试 `title` / `label` / `name` / `tabTitle`（`valueForKeyPath` 安全取，nil 即跳过），记第一个非空的字符串值；结果文件附试过的键清单与各键命中情况。若全部键都取不到，如实写“tab[1] 身份未确认 + 试过的键”，不许编造。
4.6 _disableScroll 只读变化：每次采样都记读值；身边页静止、左滑进行中、切到同城页后三段各取一段读值对照。**不许写 1、不许试写**，只读。
4.7 CITY-OFFSET：每次调用记一行；结果文件附左滑一次的完整 x 序列（从 0 到切页目标值，含中间值），并统计静止值、最大值、切页后稳定值。
4.8 禁止：不得写 _disableScroll；不得钳制或重设 contentOffset.x；不得修改分页动画；不得修改 tabLabelModels；不得改变门控分支；不得以探针名义执行修法。
4.9 判定口径（写进结果文件）：门控 ①–③ 逐项写成立/不成立；若全成立，写“路线 1 门控在我侧成立，可进修法”；若任一不成立，逐项写哪一项不成立、取不到的原因（nil / count 不足 / 身份未确认），并写“路线 1 门控不成立，需改门控或换路线”；不许硬判成立。
4.10 验收：能区分身边页和同城页；门控 ①–③ 的输入和输出可追溯；contentOffset.x 序列来自真实运行，不是探针构造；tabLabelModels[1] 的对象身份和读取结果明确；无分页行为变化；无 crash；无重复 hook。

## §5 探针模块 NEARBY-HEADER（白块高度生产与应用链，REV26 REV1 按新命名改写）

5.1 H-PROD 高度生产链（全部只读：只记日志，不改返回值、不改参数、不写 ivar；调用栈用 `[NSThread callStackSymbols]` 或 backtrace 采，每行记 timestamp + 对象地址 + selector + old/new 值 + 当前控制器 + 当前页面）：
- `totalHeight` getter（每次调用记入口、返回值、调用栈）；`totalHeight` setter（每次调用记入口、传入值、调用栈）；`p_totalHeight`（若是独立计算方法，记输入、返回值、调用栈，不能只记最终数值）；每次计算时 top / footer 的读取顺序及数值一并记；相关计算方法里是否出现固定数字、加法、约束读取或其他属性读取，照实记。
- 生产链证据格式：输入数据 → top / footer / 其他输入 → 计算方法 → totalHeight 写入 → totalHeight getter 返回。
- getter、setter 与计算方法不一定处于同一条调用链；结果文件必须分别还原高度计算路径、属性写入路径、属性读取路径，不得假定三者属于同一调用链。
5.2 H-APPLY 高度应用链（同上只读 + 调用栈）：读取 totalHeight 或 p_totalHeight → `BDNearbyBViewController` 中的实际调用者 → `BDNearbyHeaderView.frame` 写入 → 最终 frame。调用方 selector 只认调用栈里实际出现的方法，**不许凭类名猜 selector**；找到后记该方法的入口、参数、调用栈。H-PROD 与 H-APPLY 的调用栈分别附结果文件，不许拼成一条。
- 候选调查对象（仅用于调查，不代表必须全部安装）：bd_setFrame:、_rectForTableHeaderView、heightForAutohidingTableHeaderView、_setHeightForTableHeaderViewHiding:、_pinsTableHeaderView、_isTableHeaderViewHidden。
- bd_setFrame: 硬约束（见 §6.1）：必须限定当前目标 HeaderView 对象；记录原始 frame、传入 frame、调用者和调用栈；不得全局修改 frame；不得无条件输出全局调用栈。
- UIKit 私有方法只有在真实调用链证明经过时，才允许进入探针安装评估；必须重新核对 runtime encoding。
- 优先从真实调用栈反向定位 `BDNearbyBViewController` 中的 selector，不得凭类名或方法名猜测。
5.3 H-SWITCH-WRITE switchTop 写入位置：**不得假设存在 setSwitchTop:**。通过 076 方法表、运行时元数据和调用栈确定真实写入方式：Objective-C setter、ivar 写入、KVC、计算方法、其他实际写入入口。记录写入前后值、时间戳、对象地址和调用栈。076 表里不存在或无 setter 的，记 `installed=0` 与原因，**不许硬造 hook 点**。
5.4 A/B/C 三态（分别记录 H-PROD + H-APPLY + 约束/几何；结果文件附三态对照表；每态至少 2 行 H-PROD 链与 2 行 H-APPLY 链，写明 p_totalHeight 变化 → totalHeight 写入 → header frame 更新的实际顺序，H-PROD 与 H-APPLY 分开写）：
- A 启动初（REV24 已知 ret=total=176；top / switchTop 实测记，不许补）；
- B 过渡（已知 ret=277、total=176、top=0、switchTop=101）；
- C 稳态（已知 ret=total=277、top=101）。
- 每条日志必须包含时间戳、控制器对象地址、HeaderView 对象地址、外层 tableView 对象地址、当前页面身份、当前生命周期阶段、原始值和探针读取值。不得将不同对象或不同生命周期阶段的数据拼接成一条计算链。
5.5 H1-CARD-101+8（验证 109 = 101 + 8）：
- 必须分别检查：卡片数据源中是否存在场景匹配数据；卡片 cell 是否存在实例；cell 的 hidden、frame、复用状态；卡片行实际布局高度；101pt 是否被 totalHeight 计算路径读取；8pt 的实际来源；101 与 8 是否真正进入 totalHeight 的计算。
- 禁止只凭 hidden=1 认定无卡片数据（甲类 D1 已证实：cell 实例存在、hidden=1、frame 高 ≈ 0、3 个 ItemView 127×89、布局 6+89+6=101）。
- 数据状态确认：必须证明当前状态确实没有场景匹配卡片数据（数据源中无场景匹配项目、cell 无实例/无对应数据对象），而不只是卡片视图 hidden=1；FLEX 无法检查数据源的，记“待本轮补证”，不得将 hidden=1 当成无卡片状态。
- 布局输入对照：记录有卡片、无卡片两种状态下各自的 top、footer、totalHeight、p_totalHeight、switchTop、header frame、当前页面身份、数据源中卡片行是否存在、卡片行高度计算结果；两种状态除卡片数据外其他布局条件须可比（top/footer、页面初始化路径、数据源数量、header 布局状态、控制器缓存值），不可比的写明差异点，不许只凭 109 消失下结论。
- 调用链确认：无卡片状态 totalHeight−footer−top=8 且有卡片状态 =109，则差值 109−8=101 与卡片行高度一致；但这只是 H1 的**必要支持证据，不是充分证据**——仍需 H-PROD 证明计算路径确实读取了卡片行高度并把它加进 totalHeight，**调用链才是最终确认依据**。
- 判定口径汇总（写进结果文件）：H1 成立 = 调用链证实读取卡片行高度并加进 totalHeight（以数据状态确认 + 布局输入对照一致为前提）；H1 死亡 = 无卡片状态下 109 仍在且调用链无 101 读取，或调用链证明是固定常量/间距组合、与卡片无关；只有数值变化、调用链未证实的，写“H1 必要支持，未最终确认”；找不到无卡片状态的，写“H1 未判别 + 已试的状态”，不许编造无卡片状态；找不到自然无卡片态就记 H1_CONTROL_STATE_UNAVAILABLE，不阻塞其他路径。
5.6 TopFix 与外部几何关联（甲类引用，不重复采）：
- 甲类 REV26-PRE 已完成的 REV24 稳态快照作为已有证据引用，不得冒充本轮 A/B/C 时序证据。
- 探针版只补充必要的动态关联：HeaderView 对象地址、TopFix 对象地址、外层 tableView 对象地址、当前控制器对象地址、header frame 写入前后值、约束 owner、firstItem、secondItem、属性、relation、multiplier、constant、isActive、当前 tableHeaderView 对象身份。不得无意义重复导出已经完整的静态视图树。
- 约束记录格式：每条约束记 owner、firstItem、firstAttribute、secondItem、secondAttribute、relation、multiplier、constant、isActive；每条约束记所属视图与两端对象是否属于 TopFix 子树（内部约束 / 与父视图之间 / 宿主页面容器外部约束 / 其他视图借用）；**multiplier 不可漏**（只记 constant 会漏掉比例约束）。
- 判定口径：某约束/视图组合“解释 109”= 数值来源明确（constant 或高度组合等于 109）**且** H-PROD 的调用链证明它参与 totalHeight 计算或 header 布局；只数值凑出 109、调用链无佐证的，写“数值巧合，未证实参与计算”；三态外部几何全不变且计算路径不读它们的，写“第三层基本排除”。
5.7 C 项（GitHub 四个读值，排除性证据，只读）：
- 这四项只能排除 UIKit 表格布局因素，不能单独证明 109 来源。读值前先确认实际 tableView 实例身份：对象地址、属于哪个控制器或页面容器、是否是当前身边页正在用的表；**不能把 BDNearbyScrollView 当作 tableView，也不能只凭类名叫 BDNearbyListTableView 就假定它是当前白块所属的表**；实例身份确认不了的，读值记“实例未确认”，不许把别的表的属性当成本表的。
- `tableHeaderView.frame.height`；`allowsHeaderViewsToFloat` 读值（只读读值，不改返回值；甲类记 UNAVAILABLE_IN_FLEX，本轮只读探针补）；`sectionHeaderTopPadding`、`estimatedSectionHeaderHeight`、`estimatedSectionFooterHeight` 读值。
- 每个读值记对象地址与三态（A/B/C）对照；取不到记 nil / -1.0 哨兵，**绝不把哨兵算进任何求和**；FLEX 里看不到的属性记 UNAVAILABLE_IN_FLEX，不许通过未知 selector 调用去取。
5.8 判定口径（H-PROD / H-APPLY，写进结果文件）：
- 109 生产路径“找到”= 以下三者之一，**且调用链证实它进入 totalHeight 计算**：① 找到明确的 109 常量；② 找到明确的间距/约束/视图尺寸组合；③ 找到卡片行高度 101 的读取及其 8pt 间距。**只有数值相加等于 109，不算找到生产路径。** “没找到”= 三态调用链完整但无任何 109 来源，写“生产路径未定位”。
- header 高度应用方法“找到”= 调用栈里有 BVC 的具体 selector 且核对 076 表通过，写明 selector 与编码；“没找到”= 调用栈里无 BVC 应用方法，写“应用方法未定位”。

## §6 合并硬约束（四项合并风险，GPT Q1 §2）

6.1 bd_setFrame: 全局高频入口：
- bd_setFrame: 是 Blued 对 UIView 的全局扩展方法，可能被身边页、同城页、聊天页、其他控制器、大量无关 UI 组件共同调用，不得当作普通页面私有方法处理。
- 禁止在 bd_setFrame: 中执行全局 frame 修改；禁止无条件输出每次调用的完整调用栈。
- 只读探针只许对象身份过滤后记录目标 HeaderView 实例：目标对象为当前 BDNearbyHeaderView 实例；辅助关联为当前 BDNearbyBViewController 实例、当前外层 UITableView 实例；记录原始 frame、传入 frame、调用者和调用栈（按原文结构）。
- 如果入口无法确认目标对象身份，探针必须只记录安装状态，不得扩大采集范围。
- 调用栈采集需要限流或仅在目标对象匹配时执行，避免全局高频调用造成日志爆量和性能扰动。
6.2 UIKit 五个私有方法只作调查候选：
- _rectForTableHeaderView、heightForAutohidingTableHeaderView、_setHeightForTableHeaderViewHiding:、_pinsTableHeaderView、_isTableHeaderViewHidden 目前只能列为运行时调查候选，不能直接全部安装。
- 原因：属于 UIKit 内部实现，系统版本变化可能改变签名或调用行为；可能在多个 tableView 实例中被调用；可能与 bd_setFrame: 重复记录同一次 frame 更新；仅仅发现方法存在，不代表宿主这条高度计算链调用了它。
- 顺序：先观察 bd_setFrame: 的目标对象调用栈 → 确认调用者是否进入 UIKit tableHeaderView 路径 → 只有调用链确实经过某个私有方法时，才允许对该方法做只读入口探针评估；必须重新核对 runtime encoding。
- 本版可以记录这些方法是否存在、是否可识别，但不应为了“覆盖完整”而把五个 UIKit 私有方法全部安装成主动探针。
6.3 CITY-GATE 不得改变 NEARBY-HEADER 的滚动状态：
- _disableScroll 只读；contentOffset.x 只记录，不设置；tabLabelModels[1] 只读；门控 ①–③ 只记录计算结果，不改变分支结果；禁止为验证门控而调用可能触发状态改变的 setter。
- CITY-GATE 与 NEARBY-HEADER 各自使用独立的探针前缀、独立的对象过滤和独立的结果章节；共享同一份宿主基线、同一份 076 方法表、同一套类型编码归一化规则、同一运行时补丁机制、同一份日志时间基准、同一个 build；但不得合并成一条逻辑链。
6.4 命名冲突已解决：聊天闪修复 CHAT-FIX-A1..A5 冻结；高度生产链 H-PROD、高度应用链 H-APPLY、switchTop 写入位置 H-SWITCH-WRITE、H1 卡片行假设 H1-CARD-101+8、同城门控 CITY-GATE、同城滚动序列 CITY-OFFSET；全文不得再用旧 A1/A2 指代高度生产链/应用链。

## §7 砍掉项（GPT Q4，不重复做）

7.1 砍掉 TopFix 静态视图树重复采集——甲类已确认 TopFix 67、内层表 67、四条贴边约束、没有 height 约束、HeaderView 只有 TopFix 一个子视图；本轮不做完整静态导出，只在动态日志中保留对象地址，确保与 REV26-PRE 的对象类别和结构结论对应。
7.2 砍掉重复的 contentInset / safe-area 全量采样——甲类已完成 scrollView inset、adjusted inset、offset、safe area、additional safe area、导航栏隐藏状态；不需要每个 A/B/C 状态都重复输出一份完整几何树，只在 H-APPLY 出现异常时补充与该事件同刻的几何量。
7.3 砍掉无条件安装全部 UIKit 私有方法——不需要为了“覆盖所有可能性”而安装五个私有方法；保留它们作为调用链调查候选（见 §6.2），只有真实调用栈命中且 076/runtime 编码核验通过，才允许对其中必要方法做只读入口探针。
7.4 砍掉重复验证已经排除的第三层——不需要重新论证 contentInset.top = 109、导航栏高度补偿 109、safe-area 高度 109、TopFix 内部藏着一个 109 高度视图；这些方向已有强证据排除。
7.5 砍掉为了证明 H1 而主动制造无卡片状态——如果真机当前没有自然可用的无卡片账号或页面状态，不要修改数据源、隐藏卡片、强制构造空数据来制造对照；可以先证明有卡片状态下的计算路径是否读取 101 和 8；如果路径已经明确，就没有必要为了形式上的 A/B 对照而制造额外状态；如果无法找到无卡片自然状态，结果标记为 H1_CONTROL_STATE_UNAVAILABLE，不能因此阻塞其他计算路径的确认。

## §8 日志与性能要求

- CITY-GATE 和 NEARBY-HEADER 使用独立日志前缀；统一时间基准；每条事件记录对象地址和页面身份；目标对象过滤后再采集调用栈；不得对全局高频方法无条件记录完整调用栈；日志失败不得影响宿主原始逻辑；探针异常必须安全跳过；不得阻塞主线程等待日志写入；不得改变宿主原始返回值和参数。

## §9 停止条件（出现任一情况立即停止对应探针，不扩大范围）

(1) 076 方法表与实际 runtime encoding 不匹配；(2) 无法确认 selector 或参数类型；(3) 目标对象身份不明确；(4) 入口日志为 0；(5) 安装同一方法时发现已有另一套 hook；(6) 探针造成页面行为变化；(7) 探针造成刷新、分页、聊天闪回归；(8) 发现 crash、死锁或明显性能退化；(9) 需要修改宿主值才能获得目标状态；(10) 必须全局 hook UIKit 方法才能继续。停止后只报告已取得的证据和具体阻塞项，不得自行改写任务范围。
- 补充停止条件：若本轮证明 109 不在 totalHeight 的生产链中，或 109 是多个不能独立移除的布局输入，或唯一可修改的 getter 被多个页面共享、无法安全门控，则否决“减 109”这条修法路线，不强行找一个返回值 hook；这不是任务失败，是避免 REV10 那类栈溢出、闪退与布局回归。

## §10 编译与交付

- 只编译一个探针候选 build：074R26M1。编译前记录源码 commit、工作区状态、相关文件 SHA-256、076 方法表 SHA-256、新增探针方法清单、冻结方法清单、预期日志样例、禁止行为清单。产物必须独立标记为探针候选，不得覆盖或替代已冻结版本。
- 三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）。

## §11 真机验收

- CITY-GATE：身边页正常；同城页正常；左右分页正常；_disableScroll 没有被写入；contentOffset.x 没有被探针钳制；tab 数据没有变化。
- NEARBY-HEADER：白块仍保持宿主原始行为，不得因为探针而改变；header 高度、首 cell y 和 contentSize 不因探针变化；刷新正常；场景匹配 cell hidden 状态不变；同城分页正常；导航栏联动正常。
- 全局回归：聊天闪修复 CHAT-FIX-A1..A5 保持；D1 sessionName 区分键保持；FLEX 融合保持；crash = 0；无死锁；无可见卡顿；关闭探针后宿主原始行为恢复。
- 修法代码只要有一行进入本 build，即判定任务验收失败。

## §12 结果文件

- 主结果 `results/task-rev26-merged-probe.md`；证据附件 `results/rev26-merged-city-gate.log`、`results/rev26-merged-nearby-header.log`、`results/rev26-merged-method-encoding.md`、`results/rev26-merged-callchains.md`、`results/rev26-merged-h1-card.md`、`results/rev26-merged-build-manifest.md`、`results/rev26-merged-regression.md`。所有文件记录 SHA-256。
- Minis 执行完结果文件立即推 GitHub（`results/*.md`），不许等 GPT 审过才推。
- 主结果必须区分：已证实、已排除、未证实、无法采集、因停止条件而跳过。不得将候选方法存在描述为已安装，不得将安装成功描述为入口已命中，不得将数值巧合描述为计算来源。
- 结果文件必须写明：TanTa 推送 commit、Ai-TuTu 提交（含分支与合并 commit）、实际基线 HEAD、每条安装确认、CITY-GATE 的逐项判定（§4.9）、tab[1] 的键命中清单、CITY-OFFSET 的 x 序列、H-PROD / H-APPLY / H-SWITCH-WRITE / H1-CARD-101+8 的逐项判定、三态对照表、C 项读值表。
- 结果文件 diff 行数必须与实测一致；每一条“已改/已修”附 diff 行号或二进制证据；不许再写没发生的改动。

## §13 完成标准

只有同时满足以下条件才算探针任务完成：(1) CITY-GATE 证据完整；(2) NEARBY-HEADER 的 H-PROD 和 H-APPLY 分别有明确结果；(3) switchTop 写入位置有明确结果，或明确记录无法定位原因；(4) H1 有明确的证实、证伪或证据不足结论；(5) 076 编码核验完整；(6) 真机回归全部通过；(7) 没有修法代码进入 build；(8) 结果文件与 SHA-256 完整。
本任务不授权修法，不授权修改业务行为，不授权生成最终产品版。

## §14 下一步

探针结果交父侧审查。父侧根据 H-PROD、H-APPLY、H-SWITCH-WRITE、H1 和 CITY-GATE 证据，单独裁决是否批准后续修法任务书。不得自行进入修法实现轮。

## §15 铁律

- 只探不修：不许改任何高度返回值、不许改 frame、不许改 contentInset、不许改 allowsHeaderViewsToFloat 返回值、不许写 switchTop、不许动 CHAT-FIX-A1..A5 聊天闪修法、不许动 FLEX 融合、不许动 `+cellHeight`、不许合入 REV21 修法 `2b48400`、不许回滚、不许删文件。
- 同一方法只装一套钩子；新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；写 replacement 前先核编码（076 表 + 运行时复核 + 模拟复算）。
- 目标高度只写 168pt；A 态与 B 态的实测数值不许写成目标高度。

## §16 沙箱验收（Minis 自验，写进结果文件）

1. 构建 EXIT=0，0 error；三件套大小与 SHA-256 全列；dylib 为 arm64 单架构；结果文件首行含任务 tag `REV26-MERGED-PROBE-REV1`。
2. 二进制字串：`074R26M1` 出现、`074R25-20261210` 为 0、`074R26-20261210` 为 0、`074R24-20261210` 为 0、`base=7e111ecf4def33cf7abbe83417a17dba6eac83cf` 出现；`BHProbeBundle` ≥20；六个页面球标签与 `BHSwitch_flex_debug` 在；`BHSwitch_no_scene_match` 为 0；CHAT-FIX-A1..A5 安装标签在；`probe CITY-GATE` 与 `probe NEARBY-HEADER` 各 ≥1；**改返回值代码（`orig - 109` / `ret - 109` / `totalHeight - 109` 式）、改 frame 代码、contentInset 写值代码、手势返 NO 代码、x 钳 0 代码、`_disableScroll` 写值代码 grep 0 命中**。
3. diff 范围：相对基线 HEAD 只动 CITY-GATE / NEARBY-HEADER 涉及的探针文件与 tag 行；`BHFlex.m`、`BHSettings*`、面板文件、`BHRemove*.m`（除探针文件外）、`BHChatLiveFix.m` diff 为空。
4. 启动头字串为 `probe log boot build=074R26M1 base=7e111ecf4def33cf7abbe83417a17dba6eac83cf injected=1`。

## §17 真机复测脚本（Arue 执行，Minis 不写代码）

1. 从当前 REV24 覆盖装，不卸 FLEXTest。装好先导日志，首行必须是 `probe log boot build=074R26M1 base=7e111ecf4def33cf7abbe83417a17dba6eac83cf injected=1`，不是就停；安装块里 CHAT-FIX-A1..A5 全是 installed=1，CITY-GATE 与 NEARBY-HEADER 的探针也须 installed=1（某方法在 076 表里不存在或无 setter 的，记 installed=0 与原因，不算失败）。
2. 身边：冷启动进身边页，等 3 秒（记稳态 C）；**下拉刷新 2 次**（记刷新开始/结束）；进同城页再返回身边页 1 次；**从身边页向左滑 3 次**（每次滑完等 2 秒，看是否进了同城页——进了也别慌，本轮只探不修，滑回去继续）；身边 dump×2；FLEX 里展开 `BDNearbyTopFixView` 全部后代视图并导出活动约束，截图/导出存档（与甲类 REV26-PRE 对照，缺的补齐）。
3. 若能进到无场景匹配卡片的状态（数据源中无卡片项目，不只看 hidden=1），在该状态下采一次 `totalHeight` 并 dump 一次，记 top/footer/totalHeight/p_totalHeight/switchTop/header frame 与有卡片状态对照；进不到的如实写“未找到无卡片状态”，不许硬造（记 H1_CONTROL_STATE_UNAVAILABLE）。
4. 导出从启动开始的完整日志（不要 8 秒就导），重点是 `probe CITY-GATE` / `probe NEARBY-HEADER` 行。
5. 测完重装干净 REV22；闪退回滚 REV22，REV22 有问题再回 REV17；禁装 REV19/18/16/14/12/10/9。

## §18 新会话接手要点（只读一次，不得误读）

- 新会话的唯一有效执行指令是 REV26-MERGED-PROBE-REV1。
- REV25 历史上起草过，未贴给 Minis，未执行；REV26 REV1 历史上起草过，未贴给 Minis，未执行；REV26-MERGED-PROBE 本轮唯一待执行版本。
- 先读 TanTa/bluedhush-exchange/HANDOFF.md §1，再读 instructions.md 的 REV26-MERGED-PROBE-REV1。
- REV24 现有真机基线；REV26-PRE 已完成的甲类只读快照（仅为稳态快照，不得冒充 A/B/C 时序证据）。
- CHAT-FIX-A1..A5 冻结，不得修改；D1 sessionName 冻结，不得修改；同城左滑既有结论不重新调查；禁装版本以 HANDOFF 明确列出的版本为准。
- Minis 不能因为读到 HANDOFF 中有 REV25 和 REV26 两份历史任务书，就分别执行两次。
