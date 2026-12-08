# 任务 074 REV12 · 第一次真正实现数据层去除（M-2/M-3）+ 爱心换打法 + 探头重跑

- task_id: 074 REV12 · build tag `074R12-20261208`
- 基线：Ai-TuTu 提交 `930a9df3`（074 REV11）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev12.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV11

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的新规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV11 的前科，见 §0.3 L-2）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号。** REV11 结果文件行号多处不准（dispatch_after 实际 :257-261，结果写 :487-497；BHSweepFixMineHeader 新 :125，结果写 :119；bh_table_heightRow :105-119，结果写 :105-121；BHNestedTableContentHeight :160-181，结果写 :165-180；BHPatchClass skip 块 :183-189，结果写 :183-192；BHRemove.m 改前行数 342 应为 352）。CGSizeZero 行号争议已裁定：基线 779561bd 实测在 :120，REV10 验收（:120）对，REV11 任务书（:224）错——本任务书不再引用 :224。

**本任务书的行号引用规则：** 凡写了行号的，都是 REV11 验收分身对 930a9df3 实测过的（见 §0.3 末的基线清单）；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。特别注意：REV11 任务书引用的探头函数行号（BHProbeMineHeaderM2 :882-939、BHProbeMineVC :947-977、BHProbeAll :996-1127）是 779561bd 的旧号——930a9df3 里 BHRemoveSweep.m 全文件只有 592 行，旧号已失效，§1.11 动手前必须重新 grep。kick 调用点、BHProbeChatHeader 的旧行号同理作废。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- M-3 的 `reloadData` 是唯一例外（一处、一次性、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有 6 个装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 4 List + 8 Grid 隐藏行先记模型再决定）；不许动 072 与面板；不许碰 LiveContainer。

### 0.1 REV11 真机测试结论（2026-12-08 14:49–14:52 CST，`rev11-test-analysis.md` 全文）

证据：`BHOverlay-dad0d156.log`（1381 行累计，REV11 本轮 14:48:20 起）、`BHViewDump-20261208-144956.txt`（69,574 B，773 行，聊天列表）、`BHViewDump-20261208-145002.txt`（187,477 B，1929 行，身边页）、`BHViewDump-20261208-145023.txt`（50,704 B，537 行，聊天窗口）、视频 `7367a3fb…mp4`（77.3 秒，720×1564）。**没有我的页 dump**，我的页证据只来自日志 mine probe + 视频。dump 格式只给 frame 原点不给尺寸，行高只能从相邻原点间距和日志推断。

**F0（启动不崩）通过：** 两次启动都有安装日志（14:48:20 与 14:49:26，均在启动 2 秒内），日志连续到 14:50:47，无中断；`reentrancy blocked` ×0（M-2 未误触发）；三击取证三次全成功（14:49:56 聊天列表、14:50:02 身边、14:50:23 聊天窗口）；身边→聊天→身边→我的→聊天窗口→身边，5 次以上切页无崩。注意：两次启动的 App 容器 UUID 变了，说明两次启动之间 Arue 重装过一次 App；探头是在第二次启动里跑的（14:49:36–37）。

**Arue 四点反馈全部证实（去广仍是遮挡不是去除）：**

1. 「白块时有时无，占位，列表被盖住了一点点」——证实。身边主表 12 行被藏但占位：4 个 `BDNearbyListTableViewCell` hidden=1（y=227/387/547/947，dump 145002 L395/L461/L526/L582）+ 8 个 `BDNearbyGridCell` 全 hidden=1（y=1.0–971.7，约 138.7pt 间距，L636–L1434），高度全保留。聊天列表 3 个 `BDSessionCell` hidden=1（y=185/335/860，dump 144956 L498/L450/L546），插在 9 个可见行（75pt 间距）之间，高度保留。身边嵌套表仍在 y=109（dump 145002 L1560），而 sweep 把 header 高压到 67.0，嵌套表溢出 header 边界约 109pt，盖住列表顶部；视频 f_015（约 14:50:17）身边页顶部约 250pt 白区，f_002（约 14:49:10）同一页无白区——白块是位置性的。聊天列表白块是竞态性的：dump 14:49:56 时 header 未塌；视频 f_013/f_014（14:50:07–12，relayout 之后）聊天列表干净——宿主重建 header ↔ sweep 再清零，来回拉锯，所以「时有时无」。
2. 「爱心又出来了」——证实。聊天窗口 dump 145023（14:50:23）里两处心形全是 visible：右上 `BDPagView @378,100 hidden=0`（L491，PAGView @0,-234）与第三处 `BDPagView @382,2.5 hidden=0`（L304，PAGView @0,-205.3）。日志：进聊天窗口约 14:50:20 → 探头 14:50:21 报 `@382,2.5 hidden=0 res=unknown` → 直到 14:50:27 才 `removed BDPagView` ×2（L1360/L1362），心形在屏上至少亮了约 7 秒；Arue 14:52 还看到爱心，说明要么 @378,100 没被删掉，要么宿主删后又重建——日志 14:50:27 之后再无 PAG 相关行，无法区分，REV12 必须记清每次删的是哪个实例、并检测重建。输入栏第 4 个按钮 `UIButton @301.5,59 hidden=1`（L~292）仍藏住，没复发。
3. 「我的页之前只有 vip 卡片，划不到底下，现在能划证明白块是遮挡不是去除」——证实。视频 f_011（约 14:49:57，我的页）：蓝卡 `BDMineVipPurchasePrivilegeCardView` 完整可见（约 147pt，与 P-B 基线 147.4 吻合），卡片以下整屏白空（约 540pt），页面可滚动。日志 mine probe 在 Arue 就在我页上时连续失败：`no host window`（14:48:27）、`no mine collection found`（14:49:33）、`gave up after 30s`（14:49:57）；直到 14:50:07（Arue 已回聊天列表）才在后台层级里找到 collection，patch 了 `BDMineViewController3` 的 delegate，并 `removed` 蓝卡 + 8 个服务 cell。铁证：14:50:07 删完之后 mine probe 读到的 section 计数仍是 10 个 section、9 个各 1 项、sec3=0（L1283–1292），collection frame {{0,0},{440,873}}，supp sec1–9 全 0.0×0.0——数据源一个 item 都没少，只是视图藏起来了，格子还在，所以能划进白空。Arue 的判断是对的。
4. 「全程没闪退」——通过（见上 F0）。

### 0.2 探头结果汇总（日志 14:49:36–37，L1153–1196；存在性为主，返回值基线基本没有）

| 组 | 结果 | 对 REV12 的价值 |
|---|---|---|
| P-A（M-1） | `BDSessionViewController setAllSessions:` 存在；`p_insertRecommendUserModelsIfNeeded`（复数）存在；`p_insertRecommendUserModelIfNeeded`（单数）**不存在** | M-1 过滤器目标锁定复数方法；但插入模型的 `sessionId == -1` 判定仍未证实——REV12 须先取样再写过滤器（§1.4） |
| P-B（M-2） | `BDMineHeaderView3` 存在；`+vipCardHeight` 存在，**基线 = 147.4**；`-vipCardHeight`、`-updateVipCardHidden:`、`-updateVipCard`、`-layoutSubviews` 全存在 | M-2 可直接实现（§1.2）；147.4 是验收标尺（实现后该值应为 0） |
| P-C（M-3） | `BDMineViewController2` 与 `3` 都存在；`sizeForItem` / `numberOfItems` / `cellForItem` 全存在；`BDMineViewController3 collectionView:numberOfItemsInSection:` 存在 | M-3 可直接实现（§1.3）；注意 `BDMineViewController3` 的 delegate 已被 sweep patch（14:50:07）——同一方法只装一套钩子，先查后接 |
| P-D | `BDNearbyTopFixView p_shouldDisplayCallModule` 存在；`p_shouldShowCallModule` 存在（即 M-4） | M-4 可直接实现（§1.5） |
| P-E（M-5） | `BDSessionListHeader1 preferredHeight` 不存在；`preferredHeightForCallSection:liveSection:items:` 不存在；`p_contentHeight` 不存在；`p_baseHeaderHeight` 存在（已 patch）；`BDSessionViewController p_sessionCallLiveHeaderIfNeeded` 存在 | M-5 三个高度方法不存在，别再探；最强杠杆是 `p_sessionCallLiveHeaderIfNeeded` 返 nil（§1.8） |
| P-F | soulmate 相关：`GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:` 存在；`UserBasic soulmate_enable/stage1/stage2` 存在 | 爱心状态层路线有抓手（§1.6） |
| P-G | `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:` 存在；`BDNearbyTopFixView p_topHeight` 存在 | 两方法在 7.50.3 真实存在（与深挖二轮“Enhancer 0 命中”相反）；身边 header 高度兜底可走这条路（见 §3 不许编第三种方法） |
| P-H KVC | **只做了存在性，没取到值**：`probe is_filter_ads: absent`（14:48:22、14:49:27，行里没写是哪个类）与 `probe BDVIPPrivilegeConfigModel is_filter_ads: exists`（14:49:37）并存；`is_ads` / `adms_type` / `adms_mark` / `aid` 的取值一行都没有 | P-H 未闭合；REV12 必须在模型实例上读 KVC 取值（§1.10） |
| P-I | `BDVIPPrivilegeConfigModel is_filter_ads` 存在 | 实例/类属性质仍未写明；结合 P-H 一起补（§1.10） |
| P-J | `BDPrivateChatSetingController heartSwitchClick:` 存在；`viewDidAppear:` 存在；`BDChatHeartSoulmateCell layoutSubviews:` 存在；另 `BDNearbyBViewController viewDidLoad`、`BDNearbyTopFixView layoutSubviews`、`BDNearbyTopFixCallTableViewCell layoutSubviews`、`BDSessionViewController viewDidLoad`、`BDChatImageCell layoutSubviews`、`BDChatVideoCell layoutSubviews` 全存在 | 心形开关/状态层有抓手；但 `viewDidLoad` / `layoutSubviews` 是继承方法，存在性本身不说明问题（REV11 验收已指出 P-J 这部分不可信），REV12 重写 P-J 时别再拿继承方法充数（§1.10） |
| P-K | `BDChatMessageManager handleReceiveMessage:` 不存在；`BDMessageViewController setContent:` 不存在；`probe P-K: M-007/M-008 landing candidates (see result file)`——空话，无具体方法名 | P-K 仍未落地；REV12 必须给出具体候选方法名 + 存在性，不许再写“见结果文件”（§1.10） |
| 其他 | `is_filter_ads`（14:48:22/14:49:27 的 probe）absent；`data hook` 5 个全存在（`BDNearbyDataAdapter insertBigMap…` / `setAdmsArray:` / `setOriginUserAdsArray:` / `SubPageManager p_constructWithModel:` / `insertNewUerListWithModel:`，14:48:21、14:49:27） | fkj Hook 4/7 的数据层方法在 7.50.3 真实存在——数据层去除有路 |

残留目标速查（dump 实测，§1 各条的验收对照）：
- 身边嵌套表：`UITableView @0,109 hidden=0`（145002 L1560），sweep 日志声称 `nestedY=0 nestedH=67.0 headerH=67.0`（13 次，14:49:36 有一次 77.0）；嵌套表内 3 个空 plain cell 全部还在、可见（L1561、L1701、L1706，仅含 `_UISystemBackgroundView` + UIView + 分隔线）；`BDNearbyTopFixCallTableViewCell @0,0 hidden=1`（L1566，内含完整 `BDNearbyCallView` + 2 个 `BDPagView`）；`BDNearbySceneMatchingTableViewCell @0,0 hidden=1`（L1667，内含 3 个 `BDNearbySceneMatchingItemView` + `BDPagView`）；`BDNearbyTopFixAtTheMomentView_V2 @341,13 hidden=1`（L1754）。
- 深圳入口：`BDNewNavigationTitleView @69,0 hidden=1`（L1856）已藏；第一个 @9,0 hidden=0（L1845）。
- 聊天列表：`BDSessionCallLiveHeader @0,0 hidden=1`（144956 L599），其内 2 张 `BDSessionCallLiveCardView` hidden=0（L601 @15,12、L616 @223,12，内含 `BDPagView @3,4 hidden=0` 与内层 `BDPagView @9.7,9.7 hidden=1`）；`BDSessionCallLiveItemCell hidden=1`（L632）；`UICollectionView @0,120 hidden=0`；`Blued.BDSessionListMenuView @0,234 hidden=1`；`BDTipViewContainer @0,10 hidden=1`；`BDDefaultMapView @0,84 hidden=1`。header relayout `headerH -> 0` 共 5 次（14:49:49、14:49:59、14:50:27、14:50:29、14:50:32），但 dump（14:49:56，两次 relayout 之间）首行仍在 y=185——relayout 没落到实处，或宿主立刻重建。
- 聊天窗口：见 §0.1 第 2 点；`BDChatLiveAlertView @164,115 hidden=0`（L492）可见，非目标，别误伤；`Blued.BDMessageTagView` hidden=1 已藏。
- 我的页 8 个服务 cell（日志 14:50:07 `removed`）：`BDMineServiceCollectionCell3`、`BDMineWalletCollectionCell3`、`BDHealthServiceCollectionCell`、`BDMenHealthCareCenterCollectionViewCell`、`BDMineBannerCell`、`BDMineBannerTwoImageCollectionViewCell`、`BDOtherServiceCollectionCell`、`BDLiveServiceCollectionCell3`。
- `BDSuperCallBannerView4`：三份 dump 里 0 命中，仍无实例；但探头确认 `showNsnofyView` 存在（View4 与 View3 都有）。
- 同城活动/动态：仍无 dump，类名未知，不猜。

### 0.3 REV11 验收缺陷承接（`rev11-verification-summary.md`，2026-12-08 14:32；全部带进 REV12）

| 验收项 | 内容 | 落在本任务书 |
|---|---|---|
| 中危 M-1 | `BHSweepFixNearbyHeader :80` 的 else 分支把已隐藏行也按 rowHeight 计入，可能把塌掉的嵌套表重新撑回。代码 `:79-80`：`if (c && !c.hidden) ch += …; else ch += nested.rowHeight;`。基线无 else（隐藏/未建好均计 0）。回退路径仅在 `contentSize.height ≤ 1.0` 时跑——恰是“所有行都被 delegate patch 塌成 0 高”的状态：此时目标 cell 因 0 高不在 `visibleCells` 里（或已 hidden），全部走 else，每行加一个 rowHeight，`ch` 被还原成满高，等于 sweep 自己 undo 了 delegate patch 的塌行。且与 :67 自身注释“兜底未隐藏 cell 行高之和”直接矛盾。是否命中取决于身边页嵌套表是否全是目标行（有非目标行时 contentSize>1，不走此路径）。真机证据：sweep 反复算出 `nestedH=67.0`（13 次），而两处命名目标行（TopFixCall、SceneMatching）都是 hidden=1、高度应为 0；67 的构成 dump 无法坐实（不能排除 67 就是 3 个空壳的真实高度和） | §1.7 |
| 中危 M-2 | 8 个重入守卫共用文件级 `static BOOL`，不分实例/不分表。身边页存在三层嵌套表，若宿主原实现在同步执行中合法嵌套调用同一 delegate 方法（例如外层 height 计算间接触发内层 height 计算），内层调用会被当作重入拦掉，返 0.0/(1,1)/nil，一次布局可能闪一下（下次布局重查即恢复）。另 `bh_table_cellForRow` 守卫返 nil：若宿主 cellForRow 原实现合法地调 `[tv cellForRowAtIndexPath:]` 取邻行，嵌套调用返 nil 可能让宿主出错。概率低、后果瞬时，当前设计可接受；REV11 真机 `reentrancy blocked` ×0，未误触发 | §1.11（跟进观察项）+ §4.0 |
| 低危 L-1 | 结果 §1.2 声称与代码不符：“BHNestedTableContentHeight 未建好的按 tv.rowHeight 计”是假的——该函数未建好的行计 0（无 else）；只有 `BHSweepFixNearbyHeader` 才按 rowHeight 计。两处同族改法行为不一致 | §1.7（对齐） |
| 低危 L-2 | 结果文件行号多处不准（见 §0.0 行号铁律的清单） | §0.0（铁律）+ §5（行号诚实） |
| 低危 L-3 | `numberOfItemsInSection:` skip 分支是死代码：`BHPatchClass` 的 specs[]（:167-176）里根本没有 `numberOfItemsInSection:`，:186 的比较永不可达；另 `BHNestedTableContentHeight` 每行调两次 `indexPathForCell:`（:173-174，`==` 比较多余，`isEqual:` 已够用），仅性能毛刺 | §1.7（清理） |
| 低危 L-4 | `+vipCardHeight` 直接 IMP 调用仍在（`BHRemoveSweep.m:469-475`，`@try/@catch` 包裹，UB 风险未除）；M-2/M-3、P-A/P-C/P-D/P-E/P-F/P-G/P-H/P-I/P-J/P-K、爱心事件触发全部如实未做——均属已知延期，不扣分，但 REV12 必补 | §1.11（删 IMP）+ §1.2/§1.3/§1.10/§1.6 |

REV11 代码基线（930a9df3，验收实测，执行时先 grep 复核再改）：
- `BHRemoveDelegatePatch.m`（411 行）：`bh_table_heightRow` :105-119（重入检测 → 查缓存 `isTargetIndexPath` → orig 或 `tv.rowHeight`，体内 0 取 cell）；8 处重入守卫 :78（cellForRow）、:95（willDisplay）、:106（heightForRow）、:125（coll willDisplay）、:136（coll willDisplaySupp）、:147（sizeForItem）、:293（`p_baseHeaderHeight`）、:344（`p_callListHeaderHeightWithTip:`）；`BHPatchClass` specs[] :167-176、skip 块 :183-189、cellForRow skip :190-193；CGSizeZero 仅 :150 一行注释提到，代码 0 处。
- `BHRemove.m`（339 行）：`BHNestedTableContentHeight` :160-181（改走 visibleCells，:173-174 每行两次 `indexPathForCell:`）；`isTargetIndexPath` :316-332（纯字典查，无视图调用）。
- `BHRemoveSweep.m`（592 行）：`BHSweepFixNearbyHeader` :73-80（visibleCells 改写，:67 注释“兜底未隐藏 cell 行高之和”，:80 else）；`BHSweepFixMineHeader` :125；探头 `dispatch_after` :257/:259/:261（+9/+9.5/+10 秒）；爱心 NSTimer :214（每 2 秒重试、命中即停）；PAG 资源名读取 :236-247；`+vipCardHeight` 直接 IMP 调用 :469-475。
- `Tweak.xm`（912 行）：`BHSwitchEnabled` 31 处；:810 注释 tag `074R11`。`BHOverlay.m`（2314 行）：:13 `kBHBuildTag`。`BHRemove.h` 34 物理行。

### 0.4 回滚与升级基线

REV11 已交付 Arue（deb 64,364 B `306b6c0a…`、dylib 211,456 B `e3d63c7a…`、plist 76 B `8c97ffce…`，`~/workspace/your_files/`），F0 已真机通过。**REV12 从 REV11 升级安装**，不许先回滚再装（除非 REV12 闪退，见 §4.0）。回滚底线仍是 072（`~/workspace/browser_downloads/sess-3487793241/`，deb 46,096 B `b9ffd749…`、dylib 158,192 B `e73f1c26…`、plist 76 B `8c97ffce…`；dylib 内 tag `072-20261207`，无 BHRemove、不走递归路）。REV10（`074R10-20261208`，`779561bd`）启动即闪退，禁装；REV9 仍禁装。REV11 原件保留在 `~/workspace/browser_downloads/sess-2461846340/`。

### 0.5 证据锚点（沿用 REV11 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §1.1/§1.2/§1.3、§5 M-1~M-6 | A–E | 行为目标对照（只取目标，不抄实现） |
| 2 | 深挖第一轮 `rev9-deep-dive.md`（63,785 B） | §1 A 轴、§2 B 轴、§5/§6 | A–E | M-1 谓词未证实、落单跳过 4 条 |
| 3 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | §1 F 轴（M-2~M-6 行为目标）、§2 G 轴、§5（12 条修正）、§6（10 项检查清单） | B/C/D | **行为目标最高权威**；§1.2–§1.5 的目标数字以它为准 |
| 4 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3 | C | 只读行为目标（返 0.0 / 返 nil / 按类返 0），**不许照抄 replacement 函数体** |
| 5 | REV11 真机证据（§0.1：日志 + 3 份 dump + 视频） | `BHOverlay-dad0d156.log`、`BHViewDump-20261208-144956/145002/145023.txt`、视频 `7367a3fb…mp4` | A（真机实测） | §1 全部条目；§4 验收对照 |
| 6 | REV11 验收记录 `rev11-verification-summary.md`（2026-12-08 14:32） | 中危 M-1/M-2、低危 L-1~L-4、7 文件 SHA | A（代码实测） | §0.3、§1.7、§1.11 |
| 7 | REV11 测试分析 `rev11-test-analysis.md`（22,625 B） | §① 四点 verdict、§② 残留清单、§③ M-1 复现判定、§④ 探头汇总、§⑤ REV12 输入 | A（真机实测） | §1 全部条目按 §⑤ 优先级 |
| 8 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.10 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表沿用 REV10 §0.5 / REV11 §0.5（落单跳过 4 条、FanPai 220 条、首条过滤 `hooo:6549` / `hooo.1:10376`、照片墙悬浮球 `hooo.1:10366`、我的页 header 收缩目标约 247–252pt），不重复贴。本轮新增数字：P-B 基线 `+vipCardHeight=147.4`；mine probe 删后 section 计数 10 个 section、9 个各 1 项、sec3=0；身边隐藏行 4 List + 8 Grid；聊天隐藏会话行 3 个；心形删晚约 7 秒；header relayout 5 次；sweep `nestedH=67.0` 13 次（一次 77.0）。

## §1 任务（必须逐条做，做完逐条自验；条目按 `rev11-test-analysis.md` §⑤ 优先级标注）

### 1.1 P0-3 先修 mine probe（前置：M-2/M-3 的验收依赖它，不修它蓝卡删除永远滞后 40 秒+）

- 现状：mine probe 在 Arue 就在我页上时连续 30 秒+找不到 collection——`no host window`（14:48:27）、`no mine collection found`（14:49:33）、`gave up after 30s`（14:49:57）；却在 Arue 离开后（14:50:07）在后台层级里找到。搜索条件错了：它在前台找不见、在后台找得到，说明它找的窗口/层级不是当前 keyWindow 里我页真正挂着的那一路。
- 做法：
  1. 先定位病因再动手：记下 probe 当前找 collection 的完整路径（从哪个 window 起、按什么条件筛 view 层级、为什么前台时筛不到），日志里写清每一步的中间结果（当前 keyWindow 是哪个、我页 VC 是否在栈顶、collection 的父链是什么）。**不许没查清病因就换一套搜索条件。**
  2. 修好搜索：我页在前台时 5 秒内必须找到 collection（从进我的页起计时）。候选路子（任选其一，写明选了哪个）：（a）从当前 keyWindow 的 rootViewController 沿 presented / child 链走到 `BDMineViewController3` 再取其 collectionView；（b）在 `BDMineViewController3` 的 `viewDidAppear` 里直接登记 collectionView 指针，probe 只读登记值。**不许用启动后定时器轮询。**
  3. 修好后 probe 的 section 计数才可信：删前记一次、删后（M-2/M-3 做完）再记一次，两次计数都要进日志（见 §1.3 验收）。
- 验收：进我的页 5 秒内日志出现 `mine collection found`（或等价行）+ 首次 section 计数；不再出现 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒（REV11 是 40 秒+）。

### 1.2 P0-1 M-2：我的页蓝卡数据层去除（证据已齐，直接实现）

- 行为目标（只取目标，不抄实现；出处：深挖二轮 F 轴 §3 + REV11 §1.4，P-B 已证实存在性与基线）：
  - `BDMineHeaderView3 +vipCardHeight`（类方法）开关开返 0.0，关调 orig；实例方法 `-vipCardHeight` 同款处理。基线 147.4（P-B，日志 14:49:37）是验收标尺——实现后该值实测为 0。
  - `-updateVipCardHidden:` 恒调 orig，参数改写为 `arg | 开关`。
  - `-updateVipCard` 先调 orig，开关开藏 `vipHeaderView`。
  - `-layoutSubviews` 先调 orig，开关开且 `vipHeaderView` 未隐藏才置 YES。
- 实现机制（我们自己的，不抄 F 轴 replacement 体）：
  1. 安装走 `BHProbeChatHeader` 同款模式（方法存在才 patch；orig 按「定义方类」存进 `gBHOrigIMPs`，沿 superclass 链查回；定义方类是自己就 `method_setImplementation`，是父类就在子类上 `class_addMethod`，不碰父类方法表；方法不存在 → 记一行 `probe <方法名>: absent，不做` 日志，跳过）。**行号以 grep 实测为准**（REV11 任务书引用的旧行号已作废，见 §0.0）。
  2. 每个 replacement 首行记入口日志（类名 + 方法名 + 返回值，见 §1.11 的基线采集要求）+ REV11 §1.1 同款重入守卫（REV11 的 8 处守卫 :78/:95/:106/:125/:136/:147/:293/:344 保留不动；新增 replacement 各加一个函数级静态重入标志，进函数先判、递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志，`@try/@finally` 保证清标志——**注意 REV11 验收 M-2：标志用普通 `static BOOL`（`_Thread_local` 本 target 不支持），不分实例/不分表，低概率误拦合法嵌套调用；新增 replacement 沿用同一写法，不许擅自改成全局锁**。
  3. 开关门控：开关关 → 直接调 orig 原样返回，见 §4.8 回归。
- 禁止：照抄 F 轴反汇编的 replacement 函数体、调用顺序、缓存地址、orig 槽位；直接 IMP 调用 `+vipCardHeight` 取基线（见 §1.11，L-h 那行必须删，基线改由 hook 后入口日志采）。
- 验收：实现后 `+vipCardHeight` 实测为 0（入口日志采的返回值）；蓝卡 `BDMineVipPurchasePrivilegeCardView` 不再出现（dump 里不存在，不是 hidden）；header 高度回收（dump 里 header 高度约 247–252pt 且与可见内容匹配，REV11 §0.5 的目标数）；开关关重进我的页，VIP 卡与 header 高度恢复（约 324pt，REV8 实测）。

### 1.3 P0-1 M-3：我的页服务 cell 数据层去除（证据已齐，直接实现）

- 行为目标（只取目标，不抄实现；出处：深挖二轮 F 轴 §7 + REV11 §1.4，P-C 已证实 VC2/VC3 三方法全存在）：
  - `numberOfItemsInSection:` 按类返 0：查 section→类名表（由 `cellForItemAtIndexPath:` 登记），命中且该类对应的隐藏开关开 → 返回 `0` 不调 orig；否则调 orig。11 类名→6 开关 key 映射（原版 HeIs* key 名只作对照，我方一律走 `BHSwitchEnabled` 核定，不许把 5.19.4 key 名直接当 7.50.3 的写）：

    | 类名 | 原版隐藏开关 key（对照用） |
    |---|---|
    | `BDMineServiceCollectionCell` / `BDMineServiceCollectionCell3` | `HeIsRemoveMineServiceCardEnabled` |
    | `BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` | `HeIsRemoveHealthServiceCardEnabled` |
    | `BDOtherServiceCollectionCell` | `HeIsRemoveOtherServiceCardEnabled` |
    | `BDLiveServiceCollectionCell` / `BDLiveServiceCollectionCell3` | `HeIsRemoveLiveServiceCardEnabled` |
    | `BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell` | `HeIsRemoveMineBannerEnabled` |
    | `BDMineWalletCollectionCell` / `BDMineWalletCollectionCell3` | `HeIsRemoveMineWalletEnabled` |

    本轮真机已确认的 8 个服务 cell 类名（日志 14:50:07 `removed`，§0.2）是：带 `3` 后缀的 3 个（`BDMineServiceCollectionCell3` / `BDLiveServiceCollectionCell3` / `BDMineWalletCollectionCell3`）+ 不带 `3` 后缀的 5 个（`BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` / `BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell` / `BDOtherServiceCollectionCell`）；其余 3 个无 `3` 后缀的类名（`BDMineServiceCollectionCell` / `BDLiveServiceCollectionCell` / `BDMineWalletCollectionCell`）只来自 F 轴对照表，执行时逐个核对存在性，不存在就写「不存在，不做」，不许凭记忆补。
  - `cellForItemAtIndexPath:` 先调 orig → 登记 section→类名 → 命中隐藏类则藏 cell + 一次性异步 `reloadData`（护栏见下）→ 仅 VC2 做约束手术：section 0 + VIP 开关开 + cell 是 `BDMineHeaderView2` + 未处理过（关联标志）+ 三视图（headerViewNew / bottomView / middleStackView）齐全 + header 未隐藏 + middleStackView 高度 ≥ 1.0 时，停用 `bottomViewTopToVipViewBottomConstraint`、启用 `bottomViewTopToMiddleStackViewBottomConstraint` 并 `setConstant:0.0`、藏 headerViewNew、重布局，省下的高度取整到 0.5pt 写缓存，再异步 `[[collectionView collectionViewLayout] invalidateLayout]`。VC3 是短版：无约束手术、不写缓存；section 0 处调一次开关 helper、结果丢弃，是死代码，**不抄**。
  - `sizeForItemAtIndexPath:` 先调 orig；仅 section 0、开关开、缓存 > 0 时高度减缓存值，宽度不变；其余原样返回。**不许返 CGSizeZero**。
  - VC2/VC3 共用同一缓存地址，VC3 的 `sizeForItem` 读的缓存只能由 VC2 的 cell 路径写入——**若 7.50.3 只有 VC3 活着，缓存永不写入，扣减分支永不触发；此情况结果文件写明，验收只看 `numberOfItems` + 藏 cell 的效果**。只有 VC3 活着时，VC2 的约束手术与缓存写入不做。
- 实现机制：同 §1.2（`BHProbeChatHeader` 同款模式 + 首行入口日志 + 重入守卫 + 开关门控）。**特别注意：`BDMineViewController3` 的 delegate 已被 sweep patch（日志 14:50:07）——同一方法只装一套钩子，接线前先查该方法是否已有 hook，有则复用、不许叠加。**
- `reloadData` 例外条款（全仓唯一一处，§0.0 硬约束）：**除本条 M-3 槽位回收这一处外，别处仍禁。** 本处必须同时满足三个护栏——主队列异步、一次性标志（已置则跳过、调完清标志，可重新武装）、只在命中隐藏类 cell 后触发；缺一即违规。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。
- 验收：实现后 mine probe 的 section 计数里目标 section 变为 0（REV11 本轮是 9 个各 1 项——下次要看到 0）；dump 里 8 个服务 cell 占位消失（不再出现，或 `numberOfItems` 返 0 后 section 内无 cell）；页面划到底无白空（Arue 的判决标准：能划进白空 = 没去除）；开关关重进我的页，服务 cell 恢复。

### 1.4 P0-1 M-1：聊天推荐行——先取样，再写过滤器（不许先写过滤器再补证据）

- 目标锁定：复数 `p_insertRecommendUserModelsIfNeeded` 存在（P-A，日志 14:49:36–37）；单数 `p_insertRecommendUserModelIfNeeded` **不存在**，不许再探单数、不许把单数写进任何实现。
- 做法：
  1. **取样先行**：给复数方法装入口日志 + 原样透传 orig + backtrace（`[NSThread callStackSymbols]` 前 10 帧，或等价写法），复现进会话页转场（`BDSessionPageController`），采插入模型的 `sessionId` / `is_ads` / 类名 / 推荐标记，连续采 10 次以上。入口日志必须带 backtrace，否则不算取证。
  2. **证实了再写**：只有取样证实 `sessionId == -1` 与推荐行对应（且正常会话行不是 -1），才写过滤器；证伪了（插入模型 sessionId 不是 -1，或正常行也是 -1）就写「谓词证伪，过滤器不做」，并把取样数据原样写进结果文件，留给下轮定新谓词。
  3. 过滤器写法（只有第 2 步证实后才做）：按我们自己的机制重写，不许照抄 F 轴；过滤逻辑只动数据层（不建推荐行），不许改视图层隐藏逻辑。
- 验收对照：每轮三行（移除→过滤→跳过）、过滤恒 1、保留恒 14844；4 条落单行（`hooo:7075`、`hooo:7916`、`hooo.1:10969`、`hooo.1:11835`）以区间计数法核对。取样数据（sessionId/is_ads 分布 + backtrace）必须写进结果文件。
- 禁止：谓词未证实前写 M-1 过滤器；拿 `is_ads` 当聊天推荐卡判据（Android 侧唯一命中与会话推荐卡无关，见 §1.10 P-H）；把 dump 里 3 个隐藏 `BDSessionCell`（y=185/335/860）直接当成推荐行写进代码——它们的身份待 §1.9 的模型记录确认，在此之前只叫「隐藏会话行」。

### 1.5 P0-1 M-4 + M-6（证据已齐，直接实现）

- M-4（身边通话模块）：`BDNearbyTopFixView p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 全存在（P-D）。实现：开关开时两方法返 NO，关调 orig。门控 key 是 `HeIsNoLiveRecommendEnabled`（去直播推荐，helper `0xadab0`），两条共用同一 helper——**注意 key 名与方法名字面不符，不要按 key 名反推方法分工**（宿主侧分工在 dylib 内无法区分）；我方一律走 `BHSwitchEnabled` 核定。安装走 §1.2 同款模式 + 首行入口日志 + 重入守卫。
- M-6（SuperCall）：`showNsnofyView` 在 `BDSuperCallBannerView4` 与 `BDSuperCallBannerView3` 上都存在（探头已确认），开关开吞掉（调 orig 前直接返回，不调 orig）。**验收以日志为准**：dump 里至今 0 实例，别等 dump——入口日志采到调用即算生效；采不到就写「未触发」，不许写「已修」或「已验证」。
- 禁止：照抄 F 轴 replacement 体；猜 SuperCall 的触发条件。

### 1.6 P0-2 爱心换打法——别再追着 PAG 藏了

- 现状（§0.1 第 2 点）：定时探头只记不删（14:50:21 探到 hidden=0 却不删）；删除靠 didAddSubview 同步钩子，但 PAG 加在深层容器（`HPGrowingTextView` / 顶栏容器）里，父级 didAddSubview 不冒泡，所以删晚了约 7 秒；删完宿主还会重建（Arue 14:52 仍看到）。REV8 时这两处在 dump 里是 hidden 的，这次变 visible 是时序退化，不是新目标。
- 新打法（二选一，优先前者；写明选了哪个，另一个写「备选，未做」）：
  - (a) **状态层**：`heartSwitchClick:`（`BDPrivateChatSetingController`，存在）与 soulmate 状态（`GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:`、`UserBasic soulmate_enable/stage1/stage2`，全存在）二选一 hook，让宿主自己不渲染心形。hook 前先记入口日志采现状（开关状态、soulmate 状态值），再决定改哪个值；改完记一次渲染结果（心形是否还出现）。**只探不改不算做；改了没验也不算做。**
  - (b) **生命周期钩子**：hook `BDPagView` 自身的 `willMoveToSuperview` / `didMoveToSuperview`，按 super 链过滤——仅藏 super 链含 `HPGrowingTextView` 的 @382,2.5 与顶栏容器的 @378,100，加进层级瞬间就藏，不等任何定时器。每个被藏实例记一行日志：坐标 + super 链 + PAG 资源名（见下）。
- 禁止：**不许藏所有 BDPagView**（身边广告 cell 里还有 6 个装饰性 PAG，REV8 定规）；不许再用每 2 秒 NSTimer 追着藏（REV11 的 :214 计时器本轮下线，改事件触发）；没查清就藏第三处。
- 第三处补读：`BDPagView @382,2.5` 的 `res=unknown` 必须补读 PAG 资源名与渲染内容（PAGView 的资源名/动画名、是否含粉色爱心帧），判定后写进结果文件：是爱心相关则按同谓词（位置 + 父链）藏，若不是则排除出心形目标。
- 验收：进聊天窗口 2 秒内两处心形全藏（REV11 是 7 秒）；切页/收发消息/弹键盘后不再复现；日志每次删要写清删的是哪个实例（@378,100 还是 @382,2.5）与 super 链；第三处在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）；输入栏第 4 个按钮 `UIButton @301.5,59` 保持 hidden=1（REV11 已藏住，别弄丢）。

### 1.7 P1 修 M-1 + 嵌套表 y 落点验证（REV11 验收中危 M-1、低危 L-1/L-3）

- 改哪里：`BHRemoveSweep.m` 的 `BHSweepFixNearbyHeader`（:73-80，:67 注释）、`BHRemove.m` 的 `BHNestedTableContentHeight`（:160-181）、`BHRemoveDelegatePatch.m` 的 `BHPatchClass`（specs[] :167-176、skip 块 :183-189、cellForRow skip :190-193）。**行号是 REV11 验收对 930a9df3 的实测，执行时先 grep 复核。**
- 做法：
  1. **`BHSweepFixNearbyHeader :80` 的 else 改为 `else if (!c)`**：仅未建好的行（`c == nil`）按 `nested.rowHeight` 计，hidden 行计 0。改完与 :67 自身注释「兜底未隐藏 cell 行高之和」对齐。**不许只改 else 不验证落点。**
  2. **`BHNestedTableContentHeight` 与 Sweep 对齐**（L-1）：两处同族改法现在行为不一致——Nested 未建好的行计 0（无 else），Sweep 按 rowHeight 计。选其一并写明：要么 Nested 也按 rowHeight 计（加 else 分支），要么明确计 0 并修正声称（结果文件写「未建好的计 0」，不许再写「按 rowHeight 计」）。选完两处行为一致。
  3. **sweep 每次修正后记 `nested.frame` 实测值**（不要只记计算值）：每次 `BHSweepFixNearbyHeader` 跑完，记一行 `nested.frame` 的实测值（x/y/宽/高）+ `rowHeight` + 每行计入值（哪行计了多少、hidden 还是未建好），把 67 的构成算清楚——67 是 3 个空壳的真实高度和，还是 else 分支给 hidden 行计入的 rowHeight，必须分得清。**只改 else 不验证落点，下次还会对着日志说“修好了”但 dump 里还是 109。** 下次 dump 验证 y 是否真为 0（REV11 dump 里嵌套表仍在 y=109，日志声称的 nestedY=0 没落到实处）。
  4. **L-3 清理**：`numberOfItemsInSection:` 的 skip 比较是死代码（specs[] 里根本没有它，:186 永不可达）——要么把它加入 specs[] 走真 skip 分支，要么删死代码并修正说法（结果文件写「specs[] 无此项，从不尝试补实现」，不许再写「一律 skip addMissing」）；`BHNestedTableContentHeight` 每行两次 `indexPathForCell:`（:173-174）去掉一次（`==` 比较多余，`isEqual:` 已够用）。
- 验收：sweep 日志里每次修正都有 `nested.frame` 实测值 + 每行计入值；67 的构成在结果文件里算清（空壳高度和 vs hidden 行计入值各多少）；下次 dump 里嵌套表 y=0（或日志实测值与 dump 一致）；3 个空 plain cell 的去留写明（REV11 方案 (a) 明确本轮不归零；本轮若归零，走数据层路线另立实现，不许在 height 回调里取 cell）。

### 1.8 P1 聊天列表 header 坍缩

- 最强杠杆：`BDSessionViewController p_sessionCallLiveHeaderIfNeeded` 返 nil（存在，P-E）。实现走 §1.2 同款模式 + 首行入口日志 + 重入守卫 + 开关门控；开关开返 nil，关调 orig。
- `preferredHeight` / `preferredHeightForCallSection:liveSection:items:` / `p_contentHeight` **不存在，别再探**（P-E 已证实）。
- 现有的 `headerH -> 0` kick 加防重建：宿主 14:49:49–14:50:32 之间重建了 5 次，kick 每次都要重新生效（每次重建后都清零，不是一次性）。kick 后记 `header.frame.size.height` **实测值**，不许只记内部变量。
- 验收：连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；首行会话回到约 110pt（导航栏下直接是会话，REV11 dump 里首行在 y=185）；进列表与下拉刷新时视频无卡片闪现；日志里每次 kick 都有 header 高度实测值。

### 1.9 P1 身边主表隐藏行的身份确认（确认前不许扩大隐藏范围）

- 现状：4 个隐藏 List 行（y=227/387/547/947）+ 8 个隐藏 Grid 行（y=1.0–971.7），dump 里都是完整用户卡片（头像 + 名字 + 标签），分不清是广告/推荐行还是正常行。8 个 Grid 行合计约 1110pt 占位，是身边白块的最大头；身份待确认（疑似推荐区，勿猜）。
- 做法：给被藏行记模型——每行记 model 类名 + `is_ads` KVC 取值 + sessionId（在模型实例上读值，见 §1.10 P-H 的写法），写进日志与结果文件；再决定数据层去除还是恢复显示。Grid 行尤其要先确认是不是推荐区。
- 禁止：**在身份确认前，不许扩大隐藏范围**（不许把更多行加进隐藏目标）；不许把 4 List + 8 Grid 直接当成广告行写进代码；不许猜模型类名。
- 验收：结果文件逐行写清 12 行的身份（model 类名 + is_ads 取值 + sessionId + 判定：广告/推荐/正常）；判定为正常行的，恢复显示（或写明为什么还藏着）；判定为广告/推荐行的，走 §1.2/§1.3 同款数据层去除（不许只藏视图）。

### 1.10 P1 探测补齐（P-H / P-A / P-K / P-J）

- **P-H KVC（M-C 的延续）：** `is_ads` / `adms_type` / `adms_mark` / `aid` 在**模型实例上读取值**，不是存在性。做法：对 7.50.3 列表项模型逐个 KVC 试探，存在且 `is_ads==1` 的项即广告候选，记取值分布（每字段：存在性 + 采样到的值 + 采样次数）。字段来源（A 级，Android 源码 + 交叉印证）：lack21115/blued-7.7.4-src `VisitorListAdapter.java` + EricMo/BluedHook `AdsModule.kt removeVisitor()`——**只对照字段名，不对照类名**（Android 类名与 iOS 类名完全不同；Android 源码是 7.7.4，字段名可能已改，试探失败只代表该版本没有）。**聊天推荐卡不要拿 `is_ads` 当判据**（Android 侧唯一命中与会话推荐卡无关；聊天推荐卡的判定谓词仍只有原版日志的 `sessionId=-1` 一条线索，见 §1.4）。另记伴生字段 `uid` / `can_close`，有则记。P-H 与 P-I 一起补：`BDVIPPrivilegeConfigModel is_filter_ads` 的实例/类属性质写明（实例方法 `-` 还是类方法 `+`）。
- **P-A：** 见 §1.4（取样证实或证伪 `sessionId == -1`，取样数据进结果文件）。
- **P-K：** 给出具体候选方法名 + 存在性，**不许再写“见结果文件”**。做法：在 `BDSessionViewController` / `BDNearbyDataAdapter` / `BDNearbyInsertFloor` 附近按方法名模式筛（`objectsFor*` / `*ListAdapter*` / `*Adms*` / `*InsertFloor*`），找 Blued 的取列表方法（对应 SCInsta `objectsForListAdapter:`）或广告单元模型基类构造方法（对应 Facebook-Plus `initWithFBPandoTree:`）；每个候选记存在性 + 一句话落点判断；筛不到就写「未找到，退 M-009」，不许凭空猜基类名。M-009 兜底（广告标志 getter 返回 NO + 高度方法返回 0）只在筛不到时写，不许当首选。
- **P-J 重写：** 剔除继承方法（`viewDidLoad` / `layoutSubviews`）充数的项，只留 fkj 真实方法与心形状态层。REV10 的 10 个代表方法作废重写：每组方法必须能在 fkj `Tweak.xm` 原文里指到行号（Hook 1/2/3/5/6/8/9/10/11/12 的代表方法各 1 个，Hook 4/7 除外，已有探测）；`layoutSubviews` / `viewDidLoad` 一律不列。心形状态层方法（`heartSwitchClick:`、`setSoulmate_enable:…`、`UserBasic soulmate_enable/stage1/stage2`）按实例方法 `-` 探，任务书注明 +/-。
- 验收：结果文件逐项写存在性三档（已证实 / 未探 / 不存在）+ 取值/采样 + 日志证据行；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。

### 1.11 P0 探头重跑（触发改 + 删 IMP + 记 hidden 变化 + 记实测 frame/size）

- 现状：探头仍挂在安装后 +9.0/+9.5/+10.0 秒的 `dispatch_after`（`BHRemoveSweep.m:257/:259/:261`，930a9df3 实测；REV11 结果文件写的 :487-497 是错的，那里是 P-B 的探测日志）。REV11 的探头是在第二次启动里才跑到的（14:49:36–37），第一次启动（14:48:20）根本没跑——触发不可靠。
- 做法：
  1. **触发改掉**：三组探头改为**安装即跑一次 + 每次进对应页面再跑一次**（我的页出现时跑 P-B/P-C，聊天页出现时跑 P-A/P-E，身边页出现时跑 P-D/P-G），不许再用启动后 9 秒 `dispatch_after`（:257/:259/:261 三处全删）。进页触发走已有的 `didAddSubview` 节流通道或页面 `viewDidAppear` 拦截（二选一，写明选了哪个，不许另造定时器）。
  2. **L-h 修掉**：删 `BHProbeMineHeaderM2` 里直接 IMP 调用 `+vipCardHeight` 的代码（`BHRemoveSweep.m:469-475` 的 `@try/@catch` 块整个删掉，930a9df3 实测；REV11 任务书写的 :897-909 是 779561bd 的旧号）。`+vipCardHeight` 返回值基线改由 §1.2 的 hook 后入口日志采（replacement 里调 orig 时记返回值），**禁止直接 IMP 调用**（`@try` 防不住 `EXC_BAD_ACCESS`）。
  3. **记 hidden 变化**：P-B 记 `updateVipCardHidden:` / `updateVipCard` / `layoutSubviews` 调用后的 hidden 前后值（hook 后由 replacement 入口日志采，探头本身只记存在性三档 + 每次调用的 hidden 前后值）。
  4. **记实测 frame/size，不要只记计算值**：探头日志要记 header 高实测值、nested.frame 实测值、table.contentSize 实测值（见 §1.7 第 3 点）；dump 格式若可能加尺寸字段，否则用日志补。
  5. **守卫误触发跟进（REV11 验收 M-2）：** 8 个守卫共用文件级 `static BOOL`，不分实例/不分表。REV11 真机 `reentrancy blocked` ×0，未误触发。本轮先只记不改：日志里一旦出现 `reentrancy blocked`，记清是哪个方法、在哪张表、当时在做什么操作，进结果文件；只有真机证实误拦了合法嵌套调用，才在下轮考虑按实例/按表分 flag。**不许没证据就重构守卫。**
- 验收：日志里 P-B/P-C/P-A~P-K 每组都有 `exists/absent` 行（安装后 30 秒内出现，不等 9 秒）；`+vipCardHeight` 直接 IMP 调用代码为 0 处（执行时先 grep 确认调用点的实际写法，再 grep 验收）；`dispatch_after` 的 +9/+9.5/+10 秒三处全删（grep 验收）；每次探头都有 hidden 前后值与实测 frame/size 行。

## §2 保留 REV11 已做对的部分

REV11 的真修全部保留（只改 §1 写明的部分，其余不动）：

- F0：自杀行已删（`isEmptyPlainCellAtIndexPath` 整删，`BHRemove.m` 352→339 行）；`bh_table_heightRow`（:105-119）只做重入检测 → 查缓存 → orig 或 `tv.rowHeight`，体内 0 取 cell；8 处重入守卫（:78/:95/:106/:125/:136/:147/:293/:344）保留；`BHPatchClass` 的 addMissing 下线保留（height/size 不补，只补纯通知型 willDisplay）。
- F1：运行时数据层接线已删；Logos 版 Hook 4 与 Hook 7 保留带开关。
- F2：`BHChatKickHeaderRelayout` 两个调用点的双条件门保留（`BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()`）。**行号以 grep 实测为准**（REV11 任务书引用的 :564-570/:672-678 是 779561bd 的旧号）。
- `BHProbeChatHeader` 三分支高度方法（开关关 → orig、开关开 + 内容未清 → orig、开关开 + 内容全清 → 0.0）不动；`p_updateHeaderHeight` 只探不 patch 不动。
- `is_filter_ads` 只读探测保留（写「保留，只读」）；安装即扫；tag `074R11` → 本轮改 `074R12`。
- REV9 §1.1 sweep 校验（嵌套表 y 每次 sweep 校验）保留；REV9 §1.3 高度方法三分支不动。
- §1.3 的 `reloadData` 例外条款保留（见 §1.3），其余位置仍禁。
- `BHProbeChatHeader` 同款安装模式保留（方法存在才 patch，orig 按定义方类存，定义方类是自己就 `method_setImplementation`，是父类就在子类上 `class_addMethod`）。

## §3 铁律（继承 REV8/REV9/REV10/REV11 全部禁令 + 本轮新增 3 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因；见 REV11 §1.1/§1.2）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**本轮新增：守卫不许擅自重构**（REV11 验收 M-2 的按实例/按表分 flag 只有真机证实误拦后才做，见 §1.11 第 5 点）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写（§1.2/§1.3 的 `BHProbeChatHeader` 同款模式）。
- **行号一律以 grep 实测为准，禁止凭记忆写行号**（本轮新增，REV11 结果文件行号多处不准的前科；见 §0.0）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV11 探头已证实存在的 5 个数据层方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画，心形只认位置 + 父链谓词（§1.6）。
- **禁在身份确认前扩大隐藏范围**（本轮新增）：身边 4 List + 8 Grid 隐藏行先记模型再决定（§1.9），确认前不许加新隐藏目标。
- **禁动 072 与面板代码**：watchdog、三击取证、悬浮球、面板、轨迹一律不动；本轮只改去广三页 + 心形 + 数据层 + 我的页诊断。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加（§1.3 的 `BDMineViewController3` delegate 已被 sweep patch，先查后接）。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R11` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R12 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 §1.3 M-3 槽位回收这一处按护栏用（主队列异步 + 一次性标志 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.4 只采数据；证实后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。

## §4 验收（设备验收标准，全部可量化；一票否决项不过即不可交付）

- **4.0 启动不崩（一票否决，本轮第一条）**：从 REV11 升级安装 REV12，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R12-20261208)` 且无 `reentrancy blocked`（守卫一行都不许出现——出现即说明递归源没删干净，或守卫误拦了合法调用，两种情况都要在结果文件里写清是哪种）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- **4.1 数据层标尺（一票否决，本轮核心）**：`+vipCardHeight` 实现后实测为 0（入口日志采的返回值，基线 147.4）；mine probe 的 section 计数里目标 section 变为 0（REV11 本轮是 9 个各 1 项——下次要看到 0）；我的页划到底无白空（Arue 的判决标准：能划进白空 = 没去除）；蓝卡与 8 个服务 cell 在 dump 里不存在（不是 hidden）。
- **4.2 爱心（一票否决）**：进聊天窗口 2 秒内两处心形全藏（REV11 是 7 秒）；切页/收发消息/弹键盘后不再复现；日志每次删写清删的是哪个实例（@378,100 还是 @382,2.5）与 super 链；第三处在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- 4.3 身边：嵌套 `UITableView` frame y=0（dump 实测，不许只看日志计算值）；视频列表顶端白带 ≤10pt；3 个空 cell 所在行高为 0 或不再出现（或结果文件写明去留与路线）；冷启动首帧导航栏只有「交友」，无「深圳」；12 行隐藏行的身份在结果文件里逐行写清（§1.9），判定为正常行的已恢复显示。
- 4.4 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话，REV11 dump 里首行在 y=185）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现；日志里每次 kick 都有 header 高度实测值。
- 4.5 我的页：视频 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度约 247–252pt 且与可见内容匹配；8 个服务 cell 占位消失；进我的页 5 秒内日志出现 mine 诊断行，不再 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒。
- 4.6 聊天窗口：视频进窗首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1；第三处 `BDPagView @382,2.5` 在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- 4.7 数据层：日志里 5 条数据层方法探测行全部为 exists（+ `is_filter_ads` 1 条 absent，见 §2）；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。**诚实口径：5 条 exists + 1 条 absent，absent 是正确结果，不许为凑「全 exists」改写日志或谎报。**
- 4.8 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹 / 三击正常；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。
- 4.9 build tag `074R12-20261208`；日志里 `[BHRemove] removed` 覆盖全部目标类；全仓库 grep `074R11` 为 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 §1.3 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处；`+vipCardHeight` 直接 IMP 调用为 0 处；`dispatch_after` 的 +9/+9.5/+10 秒三处全删。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV11。
- **§1 的 11 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。P-H 的 KVC 取值逐字段写（存在性 + 采样到的值 + 采样次数）；P-A 的取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件；P-K 的候选方法清单逐条写（类名 + 方法名 + 存在性 + 落点判断）。
- **行号诚实（REV11 L-2 的教训）**：结果文件每条代码位置必须写文件 + 真实行号，父侧逐项 grep 核对；不许写与代码矛盾的句子。**行号一律以 grep 实测为准，禁止凭记忆写行号。** 特别注意：CGSizeZero 基线在 :120（REV10 验收对、REV11 任务书 :224 错），本轮不许再引用 :224；探头函数行号以本轮 grep 实测为准，REV11 任务书的 :882–1127 是 779561bd 的旧号，已失效。
- **写法诚实**：`BHNestedTableContentHeight` 未建好的行计 0 还是计 rowHeight，按 §1.7 选完的写，不许两处说法打架；§1.6 爱心未定写「未定」，不许写「✅ 修好」；M-6 采不到调用写「未触发」，不许写「已修」；M-1 谓词未证实写「未证实」，不许写「已证实」。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补；3 个空 plain cell 的去留写明）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **我的页 dump**：REV11 本轮没有，下次测试必须补（M-2/M-3 的验收要靠它）。
2. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
3. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；§1.5 的 M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
4. **第三处爱心的 PAG 资源名与渲染内容**：§1.6 补读后若仍读不到，写明读不到的原因与下一步，不许编一个资源名。
5. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
6. **3 个空 plain cell**：REV11 方案 (a) 明确本轮不归零；本轮若 §1.7 还没归零，留给下轮的数据层路线，不许在 height 回调里取 cell。
7. **M-007/M-008 落地**：§1.10 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV13，M-009 兜底；不许凭空猜基类名。
8. **M-1 过滤器**：§1.4 谓词证实后的轮次再写，本轮只采数据。
9. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
10. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
11. **REV10/REV9 禁装**：REV10（`074R10-20261208`，`779561bd`）启动即闪退，禁装；REV9 仍禁装。设备从 REV11 升级装 REV12（见 §0.4），REV12 若闪退再回滚 072。
