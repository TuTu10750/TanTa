# 任务 074 REV13 · 修 REV12 三致命（F-1/F-2/F-3）+ 四中危 + 补 mine probe 与全部探测

- task_id: 074 REV13 · build tag `074R13-20261208`
- 基线：Ai-TuTu 提交 `b172ba3a`（074 REV12）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev13.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV12

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的新规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV12 的前科，见 §0.3 M-4）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号。** REV12 结果文件 14 处行号全错、L634 撞号（见 §0.3 行号勘误表）。CGSizeZero 行号争议已裁定：基线 779561bd 实测在 :120，REV10 验收（:120）对，REV11 任务书（:224）错——本任务书不再引用 :224。

**本任务书的行号引用规则：** 凡写了行号的，都是本任务书起草分身对 `b172ba3a` 逐项 grep 实测过的（见 §0.3 末的基线清单）；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**特别注意：REV12 验收记录里 M-1 else 的行号也写错了——它写 :80，实测在 `BHRemoveSweep.m:107`（函数从 :79 起，else 分支在 :107，见 §0.3 基线清单）；本任务书一律引用 :107，不许再抄 :80。** REV11 任务书引用的探头函数旧行号（:882–1127，779561bd）早已作废；REV12 结果文件引用的行号全部作废，以 §0.3 勘误表为准。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；`BHStoreOrig` 已存在不覆盖（见 F-2）；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- 新 key 必须先有 `#define` 再引用（见 F-1）；开关关必须调 orig 恢复（见 F-3）；`@try/@finally` 必须成对，置标志的函数必须清标志（见 F-3）；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致（见 F-1）。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有 6 个装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 4 List + 8 Grid 隐藏行先记模型再决定）；不许动 072 与面板代码（§1.7 加两个开关入口除外）；不许碰 LiveContainer。

### 0.1 REV11 真机测试结论（2026-12-08 14:49–14:52 CST，`rev11-test-analysis.md` 全文；REV12 未做真机测试，以下结论仍是本轮验收对照）

证据：`BHOverlay-dad0d156.log`（1381 行累计，REV11 本轮 14:48:20 起）、`BHViewDump-20261208-144956.txt`（69,574 B，773 行，聊天列表）、`BHViewDump-20261208-145002.txt`（187,477 B，1929 行，身边页）、`BHViewDump-20261208-145023.txt`（50,704 B，537 行，聊天窗口）、视频 `7367a3fb…mp4`（77.3 秒，720×1564）。**没有我的页 dump**，我的页证据只来自日志 mine probe + 视频。dump 格式只给 frame 原点不给尺寸，行高只能从相邻原点间距和日志推断。

**F0（启动不崩）通过：** 两次启动都有安装日志（14:48:20 与 14:49:26，均在启动 2 秒内），日志连续到 14:50:47，无中断；`reentrancy blocked` ×0（M-2 未误触发）；三击取证三次全成功（14:49:56 聊天列表、14:50:02 身边、14:50:23 聊天窗口）；身边→聊天→身边→我的→聊天窗口→身边，5 次以上切页无崩。注意：两次启动的 App 容器 UUID 变了，说明两次启动之间 Arue 重装过一次 App；探头是在第二次启动里跑的（14:49:36–37）。

**Arue 四点反馈全部证实（去广仍是遮挡不是去除）：**

1. 「白块时有时无，占位，列表被盖住了一点点」——证实。身边主表 12 行被藏但占位：4 个 `BDNearbyListTableViewCell` hidden=1（y=227/387/547/947，dump 145002 L395/L461/L526/L582）+ 8 个 `BDNearbyGridCell` 全 hidden=1（y=1.0–971.7，约 138.7pt 间距，L636–L1434），高度全保留。聊天列表 3 个 `BDSessionCell` hidden=1（y=185/335/860，dump 144956 L498/L450/L546），插在 9 个可见行（75pt 间距）之间，高度保留。身边嵌套表仍在 y=109（dump 145002 L1560），而 sweep 把 header 高压到 67.0，嵌套表溢出 header 边界约 109pt，盖住列表顶部；视频 f_015（约 14:50:17）身边页顶部约 250pt 白区，f_002（约 14:49:10）同一页无白区——白块是位置性的。聊天列表白块是竞态性的：dump 14:49:56 时 header 未塌；视频 f_013/f_014（14:50:07–12，relayout 之后）聊天列表干净——宿主重建 header ↔ sweep 再清零，来回拉锯，所以「时有时无」。
2. 「爱心又出来了」——证实。聊天窗口 dump 145023（14:50:23）里两处心形全是 visible：右上 `BDPagView @378,100 hidden=0`（L491，PAGView @0,-234）与第三处 `BDPagView @382,2.5 hidden=0`（L304，PAGView @0,-205.3）。日志：进聊天窗口约 14:50:20 → 探头 14:50:21 报 `@382,2.5 hidden=0 res=unknown` → 直到 14:50:27 才 `removed BDPagView` ×2（L1360/L1362），心形在屏上至少亮了约 7 秒；Arue 14:52 还看到爱心，说明要么 @378,100 没被删掉，要么宿主删后又重建——日志 14:50:27 之后再无 PAG 相关行，无法区分，REV13 必须记清每次删的是哪个实例、并检测重建。输入栏第 4 个按钮 `UIButton @301.5,59 hidden=1`（L~292）仍藏住，没复发。
3. 「我的页之前只有 vip 卡片，划不到底下，现在能划证明白块是遮挡不是去除」——证实。视频 f_011（约 14:49:57，我的页）：蓝卡 `BDMineVipPurchasePrivilegeCardView` 完整可见（约 147pt，与 P-B 基线 147.4 吻合），卡片以下整屏白空（约 540pt），页面可滚动。日志 mine probe 在 Arue 就在我页上时连续失败：`no host window`（14:48:27）、`no mine collection found`（14:49:33）、`gave up after 30s`（14:49:57）；直到 14:50:07（Arue 已回聊天列表）才在后台层级里找到 collection，patch 了 `BDMineViewController3` 的 delegate，并 `removed` 蓝卡 + 8 个服务 cell。铁证：14:50:07 删完之后 mine probe 读到的 section 计数仍是 10 个 section、9 个各 1 项、sec3=0（L1283–1292），collection frame {{0,0},{440,873}}，supp sec1–9 全 0.0×0.0——数据源一个 item 都没少，只是视图藏起来了，格子还在，所以能划进白空。Arue 的判断是对的。
4. 「全程没闪退」——通过（见上 F0）。

### 0.2 探头结果汇总（日志 14:49:36–37，L1153–1196；存在性为主，返回值基线基本没有）

| 组 | 结果 | 对 REV13 的价值 |
|---|---|---|
| P-A（M-1） | `BDSessionViewController setAllSessions:` 存在；`p_insertRecommendUserModelsIfNeeded`（复数）存在；`p_insertRecommendUserModelIfNeeded`（单数）**不存在** | M-1 过滤器目标锁定复数方法；但插入模型的 `sessionId == -1` 判定仍未证实——REV13 须先取样再写过滤器（§1.9） |
| P-B（M-2） | `BDMineHeaderView3` 存在；`+vipCardHeight` 存在，**基线 = 147.4**；`-vipCardHeight`、`-updateVipCardHidden:`、`-updateVipCard`、`-layoutSubviews` 全存在 | M-2 已实现但带病（F-3），REV13 修开关关恢复（§1.2）；147.4 是验收标尺（实现后该值应为 0，开关关应回 147.4） |
| P-C（M-3） | `BDMineViewController2` 与 `3` 都存在；`sizeForItem` / `numberOfItems` / `cellForItem` 全存在；`BDMineViewController3 collectionView:numberOfItemsInSection:` 存在 | M-3 已实现但带病（F-2 + reloadData 重武装），REV13 解双 patch（§1.3）与修 reloadData（§1.4）；注意 `BDMineViewController3` 的 delegate 已被 sweep patch（14:50:07）——同一方法只装一套钩子 |
| P-D | `BDNearbyTopFixView p_shouldDisplayCallModule` 存在；`p_shouldShowCallModule` 存在（即 M-4） | M-4 已实现，门控 key 待定（§1.6） |
| P-E（M-5） | `BDSessionListHeader1 preferredHeight` 不存在；`preferredHeightForCallSection:liveSection:items:` 不存在；`p_contentHeight` 不存在；`p_baseHeaderHeight` 存在（已 patch）；`BDSessionViewController p_sessionCallLiveHeaderIfNeeded` 存在 | M-5 已实现（`p_sessionCallLiveHeaderIfNeeded` 返 nil），门控 key 待定（§1.6）；三个高度方法不存在，别再探 |
| P-F | soulmate 相关：`GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:` 存在；`UserBasic soulmate_enable/stage1/stage2` 存在 | 爱心状态层路线有抓手（§1.6 备选 (a)，REV12 未做） |
| P-G | `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:` 存在；`BDNearbyTopFixView p_topHeight` 存在 | 两方法在 7.50.3 真实存在（与深挖二轮“Enhancer 0 命中”相反）；身边 header 高度兜底可走这条路（见 §3 不许编第三种方法） |
| P-H KVC | **只做了存在性，没取到值**：`probe is_filter_ads: absent`（14:48:22、14:49:27，行里没写是哪个类）与 `probe BDVIPPrivilegeConfigModel is_filter_ads: exists`（14:49:37）并存；`is_ads` / `adms_type` / `adms_mark` / `aid` 的取值一行都没有 | P-H 未闭合；REV13 必须在模型实例上读 KVC 取值（§1.10） |
| P-I | `BDVIPPrivilegeConfigModel is_filter_ads` 存在 | 实例/类属性质仍未写明；结合 P-H 一起补（§1.10） |
| P-J | `BDPrivateChatSetingController heartSwitchClick:` 存在；`viewDidAppear:` 存在；`BDChatHeartSoulmateCell layoutSubviews:` 存在；另 `BDNearbyBViewController viewDidLoad`、`BDNearbyTopFixView layoutSubviews`、`BDNearbyTopFixCallTableViewCell layoutSubviews`、`BDSessionViewController viewDidLoad`、`BDChatImageCell layoutSubviews`、`BDChatVideoCell layoutSubviews` 全存在 | 心形开关/状态层有抓手；但 `viewDidLoad` / `layoutSubviews` 是继承方法，存在性本身不说明问题（REV11 验收已指出 P-J 这部分不可信），REV13 重写 P-J 时别再拿继承方法充数（§1.10） |
| P-K | `BDChatMessageManager handleReceiveMessage:` 不存在；`BDMessageViewController setContent:` 不存在；`probe P-K: M-007/M-008 landing candidates (see result file)`——空话，无具体方法名 | P-K 仍未落地；REV13 必须给出具体候选方法名 + 存在性，不许再写“见结果文件”（§1.10） |
| 其他 | `is_filter_ads`（14:48:22/14:49:27 的 probe）absent；`data hook` 5 个全存在（`BDNearbyDataAdapter insertBigMap…` / `setAdmsArray:` / `setOriginUserAdsArray:` / `SubPageManager p_constructWithModel:` / `insertNewUerListWithModel:`，14:48:21、14:49:27） | fkj Hook 4/7 的数据层方法在 7.50.3 真实存在——数据层去除有路 |

残留目标速查（dump 实测，§1 各条的验收对照）：
- 身边嵌套表：`UITableView @0,109 hidden=0`（145002 L1560），sweep 日志声称 `nestedY=0 nestedH=67.0 headerH=67.0`（13 次，14:49:36 有一次 77.0）；嵌套表内 3 个空 plain cell 全部还在、可见（L1561、L1701、L1706，仅含 `_UISystemBackgroundView` + UIView + 分隔线）；`BDNearbyTopFixCallTableViewCell @0,0 hidden=1`（L1566，内含完整 `BDNearbyCallView` + 2 个 `BDPagView`）；`BDNearbySceneMatchingTableViewCell @0,0 hidden=1`（L1667，内含 3 个 `BDNearbySceneMatchingItemView` + `BDPagView`）；`BDNearbyTopFixAtTheMomentView_V2 @341,13 hidden=1`（L1754）。
- 深圳入口：`BDNewNavigationTitleView @69,0 hidden=1`（L1856）已藏；第一个 @9,0 hidden=0（L1845）。
- 聊天列表：`BDSessionCallLiveHeader @0,0 hidden=1`（144956 L599），其内 2 张 `BDSessionCallLiveCardView` hidden=0（L601 @15,12、L616 @223,12，内含 `BDPagView @3,4 hidden=0` 与内层 `BDPagView @9.7,9.7 hidden=1`）；`BDSessionCallLiveItemCell hidden=1`（L632）；`UICollectionView @0,120 hidden=0`；`Blued.BDSessionListMenuView @0,234 hidden=1`；`BDTipViewContainer @0,10 hidden=1`；`BDDefaultMapView @0,84 hidden=1`。header relayout `headerH -> 0` 共 5 次（14:49:49、14:49:59、14:50:27、14:50:29、14:50:32），但 dump（14:49:56，两次 relayout 之间）首行仍在 y=185——relayout 没落到实处，或宿主立刻重建。
- 聊天窗口：见 §0.1 第 2 点；`BDChatLiveAlertView @164,115 hidden=0`（L492）可见，非目标，别误伤；`Blued.BDMessageTagView` hidden=1 已藏。
- 我的页 8 个服务 cell（日志 14:50:07 `removed`）：`BDMineServiceCollectionCell3`、`BDMineWalletCollectionCell3`、`BDHealthServiceCollectionCell`、`BDMenHealthCareCenterCollectionViewCell`、`BDMineBannerCell`、`BDMineBannerTwoImageCollectionViewCell`、`BDOtherServiceCollectionCell`、`BDLiveServiceCollectionCell3`。
- `BDSuperCallBannerView4`：三份 dump 里 0 命中，仍无实例；但探头确认 `showNsnofyView` 存在（View4 与 View3 都有）。
- 同城活动/动态：仍无 dump，类名未知，不猜。

### 0.3 REV12 验收缺陷承接（`rev12-verification-summary.md`，2026-12-08 15:33；三致命 + 四中危全部带进 REV13）

#### 致命 F-1：新开关宏从未定义，推送的源码树编不过（源码/二进制脱钩）

- `BHKeyNoMineVip` / `BHKeyNoMineService` 在 `BHRemoveDelegatePatch.m`（:419、:601、:673）与 `BHSettings.m`（:14）四处被引用，但整个 `b172ba3a` 树里没有任何 `#define`，字面串 `BHSwitch_no_mine_vip` / `BHSwitch_no_mine_service` 全仓 0 处。
- `BHSettingsKeys.h` 只有 16 行（结果声称的 `:18` 不存在）；`BHSettings.h` 与基线逐字节相同（结果 §5 的“16 行（+2 key）”是假的）；REV12 提交链里没有任何一次提交改过 `BHSettingsKeys.h`（`19f5be6e` 是空提交）。
- Minis 声称的“编译 3 轮通过、0 error”不可能是这份推送代码编出来的。
- **父侧二进制佐证**：下载的 dylib 字符串里 `no_mine_vip` 出现 1 次——二进制来自另一份没推上来的本地源码，源码与二进制已脱钩。
- 落在本任务书：§1.1。

#### 致命 F-2：`sizeForItem` 被两套钩子叠 patch，我的页全部 cell 塌成 1×1pt

- `r12_sizeForItem`（M-3）与 sweep 的 `bh_coll_sizeItem`（`BHPatchClass` specs）同时盯 `BDMineViewController2/3` 的 `collectionView:layout:sizeForItemAtIndexPath:`。
- 两边共用同一个 `gBHOrigIMPs[定义方类::sel]` 槽，`BHStoreOrig` 是无条件覆盖：无论谁后装，后装者都会把槽里原来的 orig 换成先装者的 replacement IMP；先装者的 orig 查询于是查到自己，触发重入守卫返回 `(1,1)`。
- REV11 真机证据已证实 VC2/VC3 三方法全存在、VC3 的 delegate 确实被 sweep patch，所以这是正常使用顺序（+1.4s 装完 → 用户进我的页 → setDelegate 触发 `BHPatchClass`）下必定命中的路径，不是理论风险。
- 结果文件“同一方法只装一套钩子…不叠加”是假的——`BHInstallOne` 的 already-patched 检查只认自己的 IMP，认不出 sweep 的 IMP。
- 落在本任务书：§1.3。

#### 致命 F-3：M-2 开关关了恢复不了（REV9 F1 翻版）

- `r12_classVipCardHeight`（实际 :421）：关开关时直接 `return 0.0`，根本没调 orig——结果声称的“关调 orig”是假的。
- 两个 `vipCardHeight` replacement（:421 与 :433）都没有 `@try/@finally`，重入标志置 YES 后永不清零：第一个调用之后所有调用都走守卫分支返回 0.0。
- 附带后果：之后每次调用都会刷一条 `reentrancy blocked M-2 +vipCardHeight` 日志，会污染 REV13 本来要跟进的“守卫误报”判断。
- 落在本任务书：§1.2。

#### 中危 M-1：M-3 的 reloadData 不是一次性的，混合 section 下会无限循环

- `gR12ScheduleOneShotReload`（:617-625）在 async 块里把 `gR12ReloadArmed` 重新置 YES；`gR12SecClass` 只登记每 section 首次见到的类名——若某 section 首见类名不隐藏、但同 section 内另有隐藏类 cell，则每次 reload 都会重新建出那些隐藏 cell、再次命中、再次 reload，无限循环。均匀 section 下能自终止，但每次进我的页、数据刷新后首次命中仍会各触发一次 reloadData，伴随闪烁。“一次性”应改为“同一时刻最多挂起一次，可反复触发”。
- 落在本任务书：§1.4。

#### 中危 M-2：M-4/M-5/M-6/爱心共用 `BHKeyNoDatingBanner`

- 一个开关控制 5 处功能（交友横幅、通话模块、聊天会话卡、SuperCall 横幅、聊天窗口爱心），无独立 key；用户关“去交友横幅”会连带恢复其余 4 处。
- 落在本任务书：§1.6。

#### 中危 M-3：NSTimer 与 PAG 读取代码根本没删（§1.6 两处声称失实）

- `r10timer`（2 秒重复、最多 30 tick，:242-243）与 `gBHMineProbeTimer`（:481）都在；:266-279 的 filePath/pagFile 读取与 `res=` 日志仍在，每 tick 运行直至命中。“已下线 / 已删”的说法与代码不符。
- 落在本任务书：§1.5。

#### 中危 M-4：结果文件行号系统性错误，“行号全部 grep 实测”不成立

- 除 `reloadData :623` 唯一准确外，M-2/M-3/M-4/M-5/M-6 的 14 处行号全部错位 1–48 行；`L634` 被同时写给两个函数，实际两者都不在 L634；新增 replacement 数写 9 个实为 11 个、总数写 17 实为 19。行号不可作为验收依据，REV13 任务书引用行号前必须重 grep。
- 落在本任务书：§0.0（铁律）+ §1.13 + §5（行号诚实）。

#### 低危

- **L-1**：Sweep :286 注释误导——声称“每次进页再跑（见 sweepNow 里的按页分流）”，但 `sweepNow` 无探头调用、无按页分流；探头只在安装时跑一次。落在本任务书：§1.5（删注释）+ §1.12（接进页再跑）。
- **L-2**：面板无 M-2/M-3 开关入口（结果如实承认）。用户无法手动开关这两个功能；与 F-1 叠加，开关体系目前不可验证。落在本任务书：§1.7。
- **L-3**：其余如实承认的延期（不扣分，REV13 必补）：VC2 约束手术未做（`gR12VipSavedHeight` 恒 0）、3 个无 `3` 后缀类名未逐个核存在性、M-1 取样未做（`sessionId == -1` 仍未证实）、§1.9 身份确认未做、§1.10 探测全部未做、kick 未改记实测值、L-3 两项未清理、进页再跑未接、第三处 PAG 资源名未补读。落在本任务书：§1.9–§1.12；(a) 状态层备选仍未做，留 §6 第 12 项。

#### REV12 结果文件行号勘误表（起草分身对 b172ba3a 实测，REV12 结果声称 vs 实际）

| 函数 / 位置 | REV12 结果声称 | 实测（b172ba3a） |
|---|---|---|
| r12_classVipCardHeight | L420 | :421 |
| r12_instVipCardHeight | L437 | :433 |
| r12_updateVipCardHidden | L455 | :444 |
| r12_updateVipCard | L470 | :456 |
| r12_layoutSubviews | L487 | :473 |
| r12_shouldDisplayCallModule | :503 | :490 |
| r12_showNsnofyView | :515 | :503 |
| r12_sessionCallLiveHeaderIfNeeded | :527 附近 | :515 |
| BHInstallREV12Targets | L525 | :561 |
| gR12IsHiddenServiceClass | L568 | :604 |
| gR12ScheduleOneShotReload | L616 | :617 |
| r12_numberOfItems | L592 | :629 |
| r12_cellForItem | L604 | :645 |
| r12_sizeForItem | L634 | :665 |
| BHInstallREV12MineService | L634 | :682 |
| reloadData 调用 | :623 | :623 ✓（唯一准确） |
| L634 实际内容 | — | `r12_numberOfItems` 里的 `if (gR12MineServiceOn()) {`，既不是 r12_sizeForItem 也不是安装函数 |
| 新增 replacement 个数 | 9 个（总数 17） | **11 个（总数 19）** |

REV12 代码基线（b172ba3a，本任务书起草分身实测，执行时先 grep 复核再改）：
- `BHSettingsKeys.h`（16 行）：13 个 `#define`（:4–16），**无 `BHKeyNoMineVip` / `BHKeyNoMineService`**；引用处：`BHRemoveDelegatePatch.m:419`、`:601`、`:673`，`BHSettings.m:14`。
- `BHSettings.m`（47 行）：`BHAllKeys()` :7–17（含 :14 的两个未定义宏），`registerDefaults` 循环 :22–24（全 YES）。
- `BHRemoveDelegatePatch.m`（690 行）：11 个 r12_ replacement（:421、:433、:444、:456、:473、:490、:503、:515、:629、:645、:665）；`BHStoreOrig` :58–61（无条件 `setObject`，无“已存在不覆盖”）；`BHPatchClass` :161，specs[] :167–176（sizeForItem 项 :174），`bh_coll_sizeItem` :146；`BHInstallOne` already-patched 检查 :532（只比 `method_getImplementation(m) == imp`，即只认自己的 IMP）；`BHInstallREV12Targets` :561（constructor :560，`dispatch_after` 1.4s 在 :562，`BHInstallREV12MineService` 在 :588 调）；`BHInstallREV12MineService` :682（:686–688 装三件套）；`gR12SecClass` :597（只登记每 section 首次见到的类名，:654）、`gR12VipSavedHeight` :598（恒 0，只有 :598 初始化与 :673 判断两处引用）、`gR12ReloadArmed` :599、重武装 :624、`gR12ScheduleOneShotReload` :617–625、真实 `reloadData` 调用 :623（唯一一处，:622 是日志串）；`r12_classVipCardHeight` :421（关开关 `return 0.0`，不调 orig；无 `@try/@finally`，标志置 YES 后永不清零）、`r12_instVipCardHeight` :433（关开关调 orig 是对的，但同样无 `@try/@finally`）、`r12_updateVipCardHidden` :444（带 `@try/@finally`，`arg | 开关` 属实）；`BHRemoveDelegateInstall` :395（constructor，立即装 setDelegate 钩子）。
- `BHRemoveSweep.m`（617 行）：`R12PagHeartDidChangeSuperview` :38（walk 里 :379 调；**不是真正的生命周期钩子**——没有任何 `didMoveToSuperview` / `didChangeSuperview` 的 hook，只在全量 sweep 的 `walk:` 里被调用，靠 0.5s 节流 sweep 驱动）；`BHSweepFixNearbyHeader` :79（else 改 `else if (!c)` 在 **:107**，不是 REV12 验收记录写的 :80；`nested.frame` 实测值 :112，日志 :146–147）；`BHSweepFixMineHeader` :154；`r10timer` :242–243（2 秒重复、最多 30 tick，仍在）；PAG 资源读取 :266–279（filePath/pagFile + `res=` 日志，仍在）；误导注释 :286（原文照录：“删掉 +9/+9.5/+10 秒三处 dispatch_after；改成「安装即跑一次」+ 每次进页再跑（见 sweepNow 里的按页分流）”——`sweepNow` 里没有任何探头调用与按页分流）；`dispatch_async` 安装即跑一次 :287–291；`gBHMineProbeTimer` :414、:481（2 秒重复，仍在）；`BHProbeMineHeaderM2` :495、`BHProbeMineVC` :522、`BHProbeAll` :548；`sweepNow` :351。
- `BHRemove.m`（339 行）：`BHNestedTableContentHeight` :160–181（未建好的行计 0，无 else；每行两次 `indexPathForCell:` 在 :173–174）。
- `BHRemoveDelegatePatch.m` :183–193：`numberOfItemsInSection:` skip 比较是死代码（specs[] 里根本没有它）。
- `Tweak.xm`（912 行）：`BHSwitchEnabled` 31 处；`no_mine` 0 处（面板无 M-2/M-3 开关入口）；:810 注释 tag `074R12`。`BHOverlay.m`（2314 行）：:13 `kBHBuildTag` `074R12-20261208`。
- REV12 三件套（父侧二进制核查 2026-12-08 15:29，TanTa builds/ 提交 1a70475/24bf30f）：deb 67,452 B `b3952aaf…`、dylib 227,984 B `6baeb266…`、plist 76 B `8c97ffce…`（自 070 未变）；Mach-O arm64；tag `074R12` ×1、`074R11` ×0；`reloadData` 字符串 ×2（日志串 + selector）；`no_mine_vip` 字符串 ×1（F-1 脱钩证据）。**REV12 不交付，不许装。**

### 0.4 回滚与升级基线

REV11 已交付 Arue（deb 64,364 B `306b6c0a…`、dylib 211,456 B `e3d63c7a…`、plist 76 B `8c97ffce…`，`~/workspace/your_files/`），F0 已真机通过。**REV13 从 REV11 升级安装**，不许先回滚再装（除非 REV13 闪退，见 §4.0）。回滚底线仍是 072（`~/workspace/browser_downloads/sess-3487793241/`，deb 46,096 B `b9ffd749…`、dylib 158,192 B `e73f1c26…`、plist 76 B `8c97ffce…`；dylib 内 tag `072-20261207`，无 BHRemove、不走递归路）。REV10（`074R10-20261208`，`779561bd`）启动即闪退，禁装；REV9 仍禁装；**REV12 禁装**（F-1/F-2/F-3，见 §0.3）。REV11 原件保留在 `~/workspace/browser_downloads/sess-2461846340/`；REV12 原件（deb 67,452 B `b3952aaf…`、dylib 227,984 B `6baeb266…`）也在同一目录下，以 `browser-download-20261208T0728*` 文件名保存，仅作取证，不许交付。

### 0.5 证据锚点（沿用 REV12 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §1.1/§1.2/§1.3、§5 M-1~M-6 | A–E | 行为目标对照（只取目标，不抄实现） |
| 2 | 深挖第一轮 `rev9-deep-dive.md`（63,785 B） | §1 A 轴、§2 B 轴、§5/§6 | A–E | M-1 谓词未证实、落单跳过 4 条 |
| 3 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | §1 F 轴（M-2~M-6 行为目标）、§2 G 轴、§5（12 条修正）、§6（10 项检查清单） | B/C/D | **行为目标最高权威**；§1.2–§1.5 的目标数字以它为准 |
| 4 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3 | C | 只读行为目标（返 0.0 / 返 nil / 按类返 0），**不许照抄 replacement 函数体** |
| 5 | REV11 真机证据（§0.1：日志 + 3 份 dump + 视频） | `BHOverlay-dad0d156.log`、`BHViewDump-20261208-144956/145002/145023.txt`、视频 `7367a3fb…mp4` | A（真机实测） | §1 全部条目；§4 验收对照 |
| 6 | REV11 验收记录 `rev11-verification-summary.md`（2026-12-08 14:32） | 中危 M-1/M-2、低危 L-1~L-4、7 文件 SHA | A（代码实测） | §0.1、§1.7、§1.12 |
| 7 | REV11 测试分析 `rev11-test-analysis.md`（22,625 B） | §① 四点 verdict、§② 残留清单、§③ M-1 复现判定、§④ 探头汇总、§⑤ REV12 输入 | A（真机实测） | §1 全部条目按 §⑤ 优先级 |
| 8 | REV12 验收记录 `rev12-verification-summary.md`（2026-12-08 15:33） | 三致命 F-1/F-2/F-3、四中危、低危、行号勘误表、REV13 必补清单 10 条 | A（代码实测） | §0.3、§1.1–§1.7、§1.13 |
| 9 | REV12 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev12.md`（15,994 B） | §1 逐条回应、§5 文件 SHA、三件套 | C（多处失实，见 §0.3） | 只取属实部分（M-2/M-3/M-4/M-6/爱心 (b) 代码真实存在且已接线）；行号、NSTimer、reloadData“一次性”、key 定义等声称一律不采信 |
| 10 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.10 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表沿用 REV12 §0.5（落单跳过 4 条、FanPai 220 条、首条过滤 `hooo:6549` / `hooo.1:10376`、照片墙悬浮球 `hooo.1:10366`、我的页 header 收缩目标约 247–252pt），不重复贴。本轮新增数字：P-B 基线 `+vipCardHeight=147.4`；mine probe 删后 section 计数 10 个 section、9 个各 1 项、sec3=0；身边隐藏行 4 List + 8 Grid；聊天隐藏会话行 3 个；心形删晚约 7 秒；header relayout 5 次；sweep `nestedH=67.0` 13 次（一次 77.0）；REV12 新增 replacement 实为 11 个（总数 19，不是结果声称的 9 个/17 个）。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排）

### 1.1 P0 F-1：补两个开关宏，并从干净检出证明推送树可编（本轮第一条，不做完后面全免谈）

- 病因（§0.3 F-1）：`BHKeyNoMineVip` / `BHKeyNoMineService` 被四处引用（`BHRemoveDelegatePatch.m:419`、`:601`、`:673`，`BHSettings.m:14`），但 `BHSettingsKeys.h`（16 行，13 个 `#define`，:4–16）里没有任何对应定义；REV12 提交链里没有任何一次提交改过 `BHSettingsKeys.h`（`19f5be6e` 是空提交）。推送的源码树根本编不过，Minis 声称的“编译 3 轮通过”不可能是这份代码编出来的；二进制 dylib 里 `no_mine_vip` 字符串出现 1 次、推送源码里 0 次，源码与二进制已脱钩。
- 做法：
  1. 在 `BHSettingsKeys.h` 补两个 `#define`：`BHKeyNoMineVip` → `@"BHSwitch_no_mine_vip"`，`BHKeyNoMineService` → `@"BHSwitch_no_mine_service"`（值与 `BHSettings.m:14` 引用处、`BHRemoveDelegatePatch.m:419/:601/:673` 引用处逐字一致；不许另起名、不许改字面串）。
  2. **从干净检出重新编译验证**：`git clone` 一个新目录（不许用本地改过的树、不许用 Minis 之前编过的 `src074r12/` 残留目录），在干净检出的树上跑 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error 才算过；编译日志里记清检出目录、提交号、编译开始/结束时间。
  3. **核对二进制字符串与源码一致**：编出的 dylib 里 `strings` 必须能查到 `BHSwitch_no_mine_vip` 与 `BHSwitch_no_mine_service`（各 ≥1 处）；同时全仓 grep 引用宏的四处与定义处一一对应，缺一处即未完成。
  4. 结果文件必须写清构建输入与推送提交的先后关系与 SHA 核对（构建时间与提交时间、构建输入 tar 的 SHA 与推送提交的树 SHA 是否同一份文件；REV11 的做法是构建 14:19、推送 14:26、同一份 tar，照此写）。
- 禁止：只在本地补定义不推送；只推送定义不重编；用旧二进制冒充新编的；把 `#define` 写进别的文件（必须在 `BHSettingsKeys.h`，与 13 个旧 key 同处）。
- 验收：干净检出 0 error 编过；dylib 字符串含两个新 key；推送提交的树 SHA 与构建输入一致；`BHSettingsKeys.h` 行数变为 18 行（16 + 2）且两个 `#define` 在列。

### 1.2 P0 F-3：修 M-2 开关关恢复 + 两个 vipCardHeight replacement 补 `@try/@finally`

- 病因（§0.3 F-3）：`r12_classVipCardHeight`（:421）关开关时直接 `return 0.0`，根本没调 orig——REV9 F1 翻版；两个 `vipCardHeight` replacement（:421 与 :433）都没有 `@try/@finally`，重入标志置 YES 后永不清零，第一个调用之后所有调用都走守卫分支返回 0.0，且每次调用刷一条 `reentrancy blocked M-2 +vipCardHeight` 日志。
- 做法：
  1. 修 `:421` 的关开关分支：开关关 → 调 orig 原样返回（与 :433 实例版 `if (!gR12MineVipOn()) return o ? o(self,_cmd) : 0.0;` 同款写法；orig 为 NULL 时返 0.0 并记一行日志说明 orig 缺失，不许静默返 0.0 冒充恢复）。
  2. 给 :421 与 :433 两个 replacement 补 `@try/@finally`：进函数置标志后所有返回路径都经过 `@finally` 清标志（参照 :444 `r12_updateVipCardHidden` 已有的 `@try/@finally` 写法）；**补完后逐个检查本轮新增的 11 个 replacement，凡是置标志的都必须有成对的清标志**，结果文件列出 11 个 replacement 各自的守卫写法（有 @try/@finally 还是无，写清）。
  3. 入口日志采 orig 返回值保持（:429、:440 的 `M-2 entry` 日志），修完后每方法每次调用都应记一次（不再是“每启动只记一次”），基线采集才算闭环。
- 验收（新增“开关关恢复”项，一票否决）：开关开时 `+vipCardHeight` 实测为 0（基线 147.4）；**开关关重进我的页，`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt（REV8 实测）**；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行（标志不再卡死）。

### 1.3 P0 F-2：解 `sizeForItem` 双 patch + `BHStoreOrig` 加“已存在不覆盖”

- 病因（§0.3 F-2）：`r12_sizeForItem`（:665）与 sweep 的 `bh_coll_sizeItem`（:146，经 `BHPatchClass` :161、specs[] :167–176、sizeForItem 项 :174）同时盯 `BDMineViewController2/3` 的 `collectionView:layout:sizeForItemAtIndexPath:`。两边共用同一个 `gBHOrigIMPs[定义方类::sel]` 槽，`BHStoreOrig`（:58–61）是无条件 `setObject` 覆盖：无论谁后装，后装者都会把槽里原来的 orig 换成先装者的 replacement IMP；先装者的 orig 查询于是查到自己，触发重入守卫返回 `(1,1)`，我的页全部 cell 塌成 1×1pt。REV11 真机已证 VC2/VC3 三方法全存在、VC3 的 delegate 确实被 sweep patch，正常使用顺序（+1.4s 装完 → 用户进我的页 → setDelegate 触发 `BHPatchClass`）下必定命中。`BHInstallOne` 的 already-patched 检查（:532）只比 `method_getImplementation(m) == imp`，即只认自己的 IMP，认不出 sweep 的 IMP，所以“不叠加”的声称是假的。
- 做法（二选一，**写明选了哪个与理由**，不许含糊）：
  - (a) 把 `sizeForItem` 从 `BHPatchClass` specs[] 里摘掉（M-3 接管）：删 specs[] 里 :174 的 sizeForItem 项；同时确认 `bh_coll_sizeItem`（:146）不再被任何路径安装（全仓 grep 调用点，列出）；M-3 的 `r12_sizeForItem`（:665）保留，继续走 `BHInstallREV12MineService`（:682）。
  - (b) 删 `r12_sizeForItem`（:665）、保留 sweep 版 `bh_coll_sizeItem`（:146）：删 :665 函数 + :688 的安装行；M-3 的扣减逻辑（:673 的 `gR12VipSavedHeight` 扣减分支）若保留，必须改由 sweep 版 `bh_coll_sizeItem` 承接，或写明扣减分支随 `r12_sizeForItem` 一起删、验收只看 `numberOfItems` + 藏 cell 的效果。
  - 无论选 (a) 还是 (b)，都必须同时做：**给 `BHStoreOrig`（:58–61）加“已存在不覆盖”**——槽里已有值时不许覆盖（记一行日志说明跳过覆盖），或统一 orig 槽归属（写清哪个安装路径拥有该方法的 orig 槽、另一个路径只读不写）。**杜绝后装者覆盖先装者 IMP**，这是根因修法，不是只摘掉一个安装点。
  - 修完后全仓 grep：`collectionView:layout:sizeForItemAtIndexPath:` 的安装点只剩一处（列出文件 + 行号）；`BHStoreOrig` 的所有调用点列出，逐个确认不会互相覆盖。
- 禁止：只摘掉一个安装点、不修 `BHStoreOrig` 的无条件覆盖（下次再加一个方法还会叠）；只改注释声称“不叠加”而不改代码；把两个 replacement 都留着、靠安装顺序赌不叠（两种安装顺序都收敛到同一塌陷结果，见 §0.3 F-2）。
- 验收（新增项，一票否决）：我的页 service 区 cell 尺寸正常（**非 1×1pt**，dump 或日志实测尺寸写进结果文件）；`sizeForItem` 安装点全仓只剩一处；`BHStoreOrig` 已存在不覆盖（代码位置写进结果文件）；`BDMineViewController2` 与 `3` 各进一次我的页，cell 尺寸均正常。

### 1.4 P0 M-1：`reloadData` 改为真正一次性（或改诚实口径）

- 病因（§0.3 中危 M-1）：`gR12ScheduleOneShotReload`（:617–625）在 async 块里把 `gR12ReloadArmed` 重新置 YES（:624）；`gR12SecClass` 只登记每 section 首次见到的类名（:597、:654）——若某 section 首见类名不隐藏、但同 section 内另有隐藏类 cell，则每次 reload 都会重新建出那些隐藏 cell、再次命中、再次 reload，无限循环。均匀 section 下能自终止，但每次进我的页、数据刷新后首次命中仍会各触发一次 reloadData，伴随闪烁。
- 做法（二选一，写明选了哪个）：
  - (a) 真正一次性：每 section 或每次数据加载只触发一次，命中后不再重武装（删 :624 的重武装行；武装状态按 section 或按数据加载周期重置，写清重置条件）；验证均匀 section 自终止（`numberOfItems` 返 0 后不再建 cell，不再触发）。
  - (b) 去掉重武装并改口径：若 (a) 做不到，删 :624 的重武装行，口径改为“**同一时刻最多挂起一次，可反复触发**”，不许再写“一次性”。
  - 无论选哪个，都必须修 `gR12SecClass` 只登记首次见到的类名的短板：同 section 内出现第二个隐藏类 cell 时也要能触发（或写明为什么首次登记已足够，附日志证据）。
- 验收：进我的页 3 次，每次 `reloadData` 触发次数写进日志（次数 + 触发原因）；混合 section（首见类不隐藏、同 section 另有隐藏类）下不无限循环（日志里 reload 次数有上限且收敛）；结果文件写清选的是 (a) 还是 (b) 与实测触发次数；全仓 `reloadData` 真实调用仍只在 :623 一处（其余是注释/日志字符串）。

### 1.5 P0 M-3：定 NSTimer 去留 + PAG 资源名补读归属 + 删 :286 误导注释

- 病因（§0.3 中危 M-3 + 低危 L-1）：REV12 结果声称“每 2 秒 NSTimer 已下线”“PAG 资源读取代码已删”，与代码不符——`r10timer`（:242–243，2 秒重复、最多 30 tick）与 `gBHMineProbeTimer`（:414、:481，2 秒重复）都在；:266–279 的 filePath/pagFile 读取与 `res=` 日志仍在，每 tick 运行直至命中。另 `BHRemoveSweep.m:286` 的注释声称“每次进页再跑（见 sweepNow 里的按页分流）”是假的——`sweepNow`（:351）里没有任何探头调用与按页分流，探头只在安装时跑一次（:287–291）。
- 做法（二选一，写明选了哪个与理由）：
  - (a) 删 NSTimer：删 `r10timer`（:242–243 整个 block）与 `gBHMineProbeTimer`（:414、:479–485 相关代码），并确认爱心 (b) 路径与探头不依赖它们（爱心靠 `R12PagHeartDidChangeSuperview` :38 在 walk 里 :379 调，不靠 timer；探头靠安装即跑一次 :287–291，不靠 timer；删完逐项确认并写进结果文件）。
  - (b) 留 NSTimer 并修正声称：保留两个 timer，写明它们还在跑、为什么还要跑（第三处 PAG 资源名还没读到，需要重试）、每次 tick 的日志是什么；结果文件不许再写“已下线”。
  - 无论选 (a) 还是 (b)：**PAG 资源名补读归属 (b) 路径重写**——第三处 `BDPagView @382,2.5` 的资源名读取（:266–279 的 filePath/pagFile 逻辑）要么并进 (b) 路径的 `R12PagHeartDidChangeSuperview`（:38）里（命中时同步读资源名、记日志），要么写明为什么仍留在 timer 里、归属谁；**删掉 :286 的误导注释**（整行删，或改写为与代码一致的说法，写清探头实际触发方式）。
- 验收：两个 timer 的去留写清（删了写删的位置、留了写留的理由）；第三处 PAG 资源名在结果文件里写明（资源名 + 渲染内容 + 判定依据）或写明读不到的原因与下一步，不许编一个资源名；:286 注释与代码一致（grep 验收时列出该行原文）。

### 1.6 P1 M-4/M-5/M-6/爱心独立 key（或书面确认共用开关是 Arue 接受的取舍）

- 现状（§0.3 中危 M-2）：M-4（`r12_shouldDisplayCallModule` :490）、M-5（`r12_sessionCallLiveHeaderIfNeeded` :515）、M-6（`r12_showNsnofyView` :503）、爱心新旧两条路径全部借用 `BHKeyNoDatingBanner`——用户关掉“去交友横幅”一个开关，会同时恢复交友横幅、通话模块、聊天会话卡、SuperCall 横幅、聊天窗口爱心共 5 处功能；开关默认 ON 时默认行为无影响，但用户无法单独开关其中任何一项。
- 做法（二选一，写明选了哪个）：
  - (a) 独立 key：为 M-4、M-5、M-6、爱心各加独立 key（或按功能分组加 key，写清分组），**先在 `BHSettingsKeys.h` 加 `#define`（F-1 的教训：先定义再引用），再在 `BHSettings.m` 的 `BHAllKeys()` 里加进默认数组（默认全 YES），再在面板加对应开关入口（见 §1.7 的做法）**；每个 replacement 的门控 key 改走新 key，入口日志记 key 名。
  - (b) 书面确认共用：结果文件写清一个开关控 5 处功能的完整后果（列出 5 处功能名 + 关开关后各处恢复的表现），**由父侧转交 Arue 定夺，不许擅自定**——结果文件里写“待 Arue 确认”，不许写“已确认”或“Arue 同意”。
- 禁止：偷偷加 key 不写进结果文件；加了 key 却不加 `#define`（F-1 翻版）；把 5 处功能拆成 5 个 key 却只给面板加 1 个开关。
- 验收：选 (a) 则每个功能有独立开关且面板可操作（§4.8 回归逐项验证）；选 (b) 则结果文件有完整的 5 处后果清单 + “待 Arue 确认”字样。

### 1.7 P1 面板加 `no_mine_vip` / `no_mine_service` 两个开关入口

- 现状（§0.3 低危 L-2）：`Tweak.xm` 里 `no_mine` 0 处，面板没有 M-2/M-3 的开关入口；`BHSettings.m:14` 的两个 key 靠 `registerDefaults` 全 YES（:22–24 循环）生效，用户无法手动开关这两个功能；与 F-1 叠加，开关体系目前不可验证。
- 做法：
  1. 在面板的去广分类里加两个开关：`no_mine_vip`（我的页 VIP 蓝卡去除，对应 `BHKeyNoMineVip`）与 `no_mine_service`（我的页服务 cell 去除，对应 `BHKeyNoMineService`），默认全开（与 v1“开关默认全开”一致）。
  2. 开关走现有面板机制（`BHSwitchEnabled` 核定，`Tweak.xm` 里 `BHSwitchEnabled` 目前 31 处，新增后计数写进结果文件）；开关状态变更后重进我的页即生效（不要求重启 App，若需重启则写明）。
  3. **注意 §3“禁动面板代码”的例外**：本轮只加这两个开关入口，不改面板结构、不改悬浮球、不改分类球、不改动效；改动范围写进结果文件（文件 + 行号）。
- 验收：面板上有两个新开关且可点；关 `no_mine_vip` 重进我的页，蓝卡恢复（与 §1.2 的开关关恢复同验）；关 `no_mine_service` 重进我的页，服务 cell 恢复；开关全开且内容全清时高度归零。

### 1.8 P0-3 先修 mine probe（前置：M-2/M-3 的验收依赖它，不修它蓝卡删除永远滞后 40 秒+）

- 现状（REV12 明确留 REV13 的 §1.1，如实未修）：mine probe 在 Arue 就在我页上时连续 30 秒+找不到 collection——`no host window`（14:48:27）、`no mine collection found`（14:49:33）、`gave up after 30s`（14:49:57）；却在 Arue 离开后（14:50:07）在后台层级里找到。搜索条件错了：它在前台找不见、在后台找得到，说明它找的窗口/层级不是当前 keyWindow 里我页真正挂着的那一路。REV12 没动它的原因（写在结果 §1.1）：搜索路径重写需要改 `BHRemoveSweep` 的入口结构，风险与 M-3 的 delegate 安装冲突——REV13 修的时候必须先确认与 M-3 安装（`BHInstallREV12MineService` :682）无冲突，写清确认方法。
- 做法：
  1. 先定位病因再动手：记下 probe 当前找 collection 的完整路径（从哪个 window 起、按什么条件筛 view 层级、为什么前台时筛不到），日志里写清每一步的中间结果（当前 keyWindow 是哪个、我页 VC 是否在栈顶、collection 的父链是什么）。**不许没查清病因就换一套搜索条件。**
  2. 修好搜索：我页在前台时 5 秒内必须找到 collection（从进我的页起计时）。候选路子（任选其一，写明选了哪个）：（a）从当前 keyWindow 的 rootViewController 沿 presented / child 链走到 `BDMineViewController3` 再取其 collectionView；（b）在 `BDMineViewController3` 的 `viewDidAppear` 里直接登记 collectionView 指针，probe 只读登记值。**不许用启动后定时器轮询。**
  3. 修好后 probe 的 section 计数才可信：删前记一次、删后（M-2/M-3 做完）再记一次，两次计数都要进日志（见 §4.1 验收）。
- 验收：进我的页 5 秒内日志出现 `mine collection found`（或等价行）+ 首次 section 计数；不再出现 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒（REV11 是 40 秒+）。

### 1.9 P0-1 M-1：聊天推荐行——先取样，再写过滤器（不许先写过滤器再补证据）

- 目标锁定：复数 `p_insertRecommendUserModelsIfNeeded` 存在（P-A，日志 14:49:36–37）；单数 `p_insertRecommendUserModelIfNeeded` **不存在**，不许再探单数、不许把单数写进任何实现。
- 做法：
  1. **取样先行**：给复数方法装入口日志 + 原样透传 orig + backtrace（`[NSThread callStackSymbols]` 前 10 帧，或等价写法），复现进会话页转场（`BDSessionPageController`），采插入模型的 `sessionId` / `is_ads` / 类名 / 推荐标记，连续采 10 次以上。入口日志必须带 backtrace，否则不算取证。
  2. **证实了再写**：只有取样证实 `sessionId == -1` 与推荐行对应（且正常会话行不是 -1），才写过滤器；证伪了（插入模型 sessionId 不是 -1，或正常行也是 -1）就写「谓词证伪，过滤器不做」，并把取样数据原样写进结果文件，留给下轮定新谓词。
  3. 过滤器写法（只有第 2 步证实后才做）：按我们自己的机制重写，不许照抄 F 轴；过滤逻辑只动数据层（不建推荐行），不许改视图层隐藏逻辑。
- 验收对照：每轮三行（移除→过滤→跳过）、过滤恒 1、保留恒 14844；4 条落单行（`hooo:7075`、`hooo:7916`、`hooo.1:10969`、`hooo.1:11835`）以区间计数法核对。取样数据（sessionId/is_ads 分布 + backtrace）必须写进结果文件。
- 禁止：谓词未证实前写 M-1 过滤器；拿 `is_ads` 当聊天推荐卡判据（Android 侧唯一命中与会话推荐卡无关，见 §1.10 P-H）；把 dump 里 3 个隐藏 `BDSessionCell`（y=185/335/860）直接当成推荐行写进代码——它们的身份待 §1.11 的模型记录确认，在此之前只叫「隐藏会话行」。

### 1.10 P1 探测补齐（P-H / P-A / P-K / P-J）

- **P-H KVC（M-C 的延续）：** `is_ads` / `adms_type` / `adms_mark` / `aid` 在**模型实例上读取值**，不是存在性。做法：对 7.50.3 列表项模型逐个 KVC 试探，存在且 `is_ads==1` 的项即广告候选，记取值分布（每字段：存在性 + 采样到的值 + 采样次数）。字段来源（A 级，Android 源码 + 交叉印证）：lack21115/blued-7.7.4-src `VisitorListAdapter.java` + EricMo/BluedHook `AdsModule.kt removeVisitor()`——**只对照字段名，不对照类名**（Android 类名与 iOS 类名完全不同；Android 源码是 7.7.4，字段名可能已改，试探失败只代表该版本没有）。**聊天推荐卡不要拿 `is_ads` 当判据**（Android 侧唯一命中与会话推荐卡无关；聊天推荐卡的判定谓词仍只有原版日志的 `sessionId=-1` 一条线索，见 §1.9）。另记伴生字段 `uid` / `can_close`，有则记。P-H 与 P-I 一起补：`BDVIPPrivilegeConfigModel is_filter_ads` 的实例/类属性质写明（实例方法 `-` 还是类方法 `+`）。
- **P-A：** 见 §1.9（取样证实或证伪 `sessionId == -1`，取样数据进结果文件）。
- **P-K：** 给出具体候选方法名 + 存在性，**不许再写“见结果文件”**。做法：在 `BDSessionViewController` / `BDNearbyDataAdapter` / `BDNearbyInsertFloor` 附近按方法名模式筛（`objectsFor*` / `*ListAdapter*` / `*Adms*` / `*InsertFloor*`），找 Blued 的取列表方法（对应 SCInsta `objectsForListAdapter:`）或广告单元模型基类构造方法（对应 Facebook-Plus `initWithFBPandoTree:`）；每个候选记存在性 + 一句话落点判断；筛不到就写「未找到，退 M-009」，不许凭空猜基类名。M-009 兜底（广告标志 getter 返回 NO + 高度方法返回 0）只在筛不到时写，不许当首选。
- **P-J 重写：** 剔除继承方法（`viewDidLoad` / `layoutSubviews`）充数的项，只留 fkj 真实方法与心形状态层。REV10 的 10 个代表方法作废重写：每组方法必须能在 fkj `Tweak.xm` 原文里指到行号（Hook 1/2/3/5/6/8/9/10/11/12 的代表方法各 1 个，Hook 4/7 除外，已有探测）；`layoutSubviews` / `viewDidLoad` 一律不列。心形状态层方法（`heartSwitchClick:`、`setSoulmate_enable:…`、`UserBasic soulmate_enable/stage1/stage2`）按实例方法 `-` 探，任务书注明 +/-。
- 验收：结果文件逐项写存在性三档（已证实 / 未探 / 不存在）+ 取值/采样 + 日志证据行；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。

### 1.11 P1 身边主表隐藏行的身份确认（确认前不许扩大隐藏范围）

- 现状：4 个隐藏 List 行（y=227/387/547/947）+ 8 个隐藏 Grid 行（y=1.0–971.7），dump 里都是完整用户卡片（头像 + 名字 + 标签），分不清是广告/推荐行还是正常行。8 个 Grid 行合计约 1110pt 占位，是身边白块的最大头；身份待确认（疑似推荐区，勿猜）。
- 做法：给被藏行记模型——每行记 model 类名 + `is_ads` KVC 取值 + sessionId（在模型实例上读值，见 §1.10 P-H 的写法），写进日志与结果文件；再决定数据层去除还是恢复显示。Grid 行尤其要先确认是不是推荐区。
- 禁止：**在身份确认前，不许扩大隐藏范围**（不许把更多行加进隐藏目标）；不许把 4 List + 8 Grid 直接当成广告行写进代码；不许猜模型类名。
- 验收：结果文件逐行写清 12 行的身份（model 类名 + is_ads 取值 + sessionId + 判定：广告/推荐/正常）；判定为正常行的，恢复显示（或写明为什么还藏着）；判定为广告/推荐行的，走 §1.2/§1.3 同款数据层去除（不许只藏视图）。

### 1.12 P1 扫尾：kick 记实测值 + L-3 清理 + 探头进页再跑 + VC2 约束手术条件 + 3 个无 `3` 后缀类名核存在性

- **kick 改记实测值**：现有的 `headerH -> 0` kick（聊天列表 header 坍缩）每次重建后都要重新生效（宿主 14:49:49–14:50:32 之间重建了 5 次）；kick 后记 `header.frame.size.height` **实测值**，不许只记内部变量。验收：日志里每次 kick 都有 header 高度实测值；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；首行会话回到约 110pt。
- **L-3 清理**：`numberOfItemsInSection:` 的 skip 比较是死代码（`BHPatchClass` specs[] :167–176 里根本没有它，:183–189 的比较永不可达）——要么把它加入 specs[] 走真 skip 分支，要么删死代码并修正说法（结果文件写「specs[] 无此项，从不尝试补实现」，不许再写「一律 skip addMissing」）；`BHNestedTableContentHeight` 每行两次 `indexPathForCell:`（`BHRemove.m:173–174`）去掉一次（`==` 比较多余，`isEqual:` 已够用）。
- **探头进页再跑接上**：探头目前只在安装时跑一次（`BHRemoveSweep.m:287–291` 的 `dispatch_async`）；改为安装即跑一次 + 每次进对应页面再跑一次（我的页出现时跑 P-B/P-C，聊天页出现时跑 P-A/P-E，身边页出现时跑 P-D/P-G），走页面 `viewDidAppear` 登记或已有的 `didAddSubview` 节流通道（二选一，写明选了哪个，不许另造定时器）。**接不上就删掉 :286 的误导注释**，不许留着假话（见 §1.5）。
- **VC2 约束手术（条件做）**：REV12 没写的原因是 P-C 未确认 7.50.3 上 VC2 是否真的在用（REV11 日志只证实 VC3 的 delegate 被 patch）。REV13 先确认：若 VC2 真的在用，做约束手术（三视图手术 + 0.5pt 缓存写入，见 REV12 任务书 §1.3 的目标写法，按我们自己的机制重写，不许照抄 F 轴）；若只有 VC3 活着，写明不做、`gR12VipSavedHeight` 恒 0、扣减分支永不触发，验收只看 `numberOfItems` + 藏 cell 的效果。
- **3 个无 `3` 后缀类名逐个核存在性**：`BDMineServiceCollectionCell` / `BDLiveServiceCollectionCell` / `BDMineWalletCollectionCell` 只来自 F 轴对照表，REV12 没逐个核对就写进了 `gR12IsHiddenServiceClass`（:604）的 11 类名白名单。REV13 逐个核对存在性，不存在就从白名单里摘掉并写「不存在，不做」，不许凭记忆留着。
- **M-1 else 落点验证（REV12 已修、未验证）**：`BHSweepFixNearbyHeader` 的 else 已改 `else if (!c)`（`BHRemoveSweep.m:107`，**不是 REV12 验收记录写的 :80**），`BHNestedTableContentHeight` 与 Sweep 对齐（未建好的行计 0，两处一致）；sweep 日志已记 `nested.frame` 实测值（:112 读、:146–147 记）。REV13 下次 dump 验证 y 是否真为 0（REV11 dump 里嵌套表仍在 y=109，日志声称的 nestedY=0 没落到实处）；67 的构成在结果文件里算清（空壳高度和 vs hidden 行计入值各多少）。**只改 else 不验证落点，下次还会对着日志说“修好了”但 dump 里还是 109。**

### 1.13 P0 全部行号重 grep + replacement 个数按实数写

- REV12 结果文件行号系统性错误（§0.3 M-4：14 处错位 1–48 行、L634 撞号、新增 replacement 写 9 个实为 11 个）。REV13 任务书与结果文件引用的每个行号，必须是执行者自己对 `b172ba3a`（任务书）或本轮新提交（结果文件）grep 实测的；**写不确定的行号就写“以 grep 实测为准，禁止写死”**。
- 新增 replacement 个数按实数写：**b172ba3a 里 r12_ replacement 是 11 个（总数 19），不是 9 个/17 个**；REV13 新增/删除 replacement 后，总数按实数重算并写进结果文件。
- CGSizeZero 基线在 :120（REV10 验收对、REV11 任务书 :224 错），本轮不许再引用 :224；探头函数行号以本轮 grep 实测为准（`BHProbeMineHeaderM2` :495、`BHProbeMineVC` :522、`BHProbeAll` :548，均为 b172ba3a 实测；REV11 任务书的 :882–1127 是 779561bd 的旧号，已失效）。
- 验收：结果文件每条代码位置写文件 + 真实行号，父侧逐项 grep 核对；与代码矛盾的句子一律视为未做。

## §2 保留 REV11/REV12 已做对的部分

REV11 的真修与 REV12 核查属实的部分全部保留（只改 §1 写明的部分，其余不动）：

- F0：自杀行已删（`isEmptyPlainCellAtIndexPath` 整删，`BHRemove.m` 352→339 行）；`bh_table_heightRow`（:105-119）只做重入检测 → 查缓存 → orig 或 `tv.rowHeight`，体内 0 取 cell；8 处重入守卫（:78/:95/:106/:125/:136/:147/:293/:344）保留；`BHPatchClass` 的 addMissing 下线保留（height/size 不补，只补纯通知型 willDisplay）。
- F1：运行时数据层接线已删；Logos 版 Hook 4 与 Hook 7 保留带开关。
- F2：`BHChatKickHeaderRelayout` 两个调用点的双条件门保留（`BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()`）。**行号以 grep 实测为准**（REV11 任务书引用的 :564-570/:672-678 是 779561bd 的旧号）。
- `BHProbeChatHeader` 三分支高度方法（开关关 → orig、开关开 + 内容未清 → orig、开关开 + 内容全清 → 0.0）不动；`p_updateHeaderHeight` 只探不 patch 不动。
- `is_filter_ads` 只读探测保留（写「保留，只读」）；安装即扫；tag `074R12` → 本轮改 `074R13`。
- REV9 §1.1 sweep 校验（嵌套表 y 每次 sweep 校验）保留；REV9 §1.3 高度方法三分支不动。
- §1.3 的 `reloadData` 例外条款保留（见 §1.4），其余位置仍禁。
- `BHProbeChatHeader` 同款安装模式保留（方法存在才 patch，orig 按定义方类存，定义方类是自己就 `method_setImplementation`，是父类就在子类上 `class_addMethod`）。
- **REV12 已修且核查属实的部分保留**：`BHSweepFixNearbyHeader` 的 else 已改 `else if (!c)`（`BHRemoveSweep.m:107`）；`BHNestedTableContentHeight` 未建好的行计 0（无 else，两处行为一致）；sweep 日志已记 `nested.frame` 实测值（:112 读、:146–147 记）；三处 `dispatch_after`（+9/+9.5/+10 秒）已全删，改为 `dispatch_async` 安装即跑一次（:287–291）；`+vipCardHeight` 直接 IMP 调用已整段删除（`method_getImplementation(mClassHeight)` 全仓 0 处）；M-2/M-3/M-4/M-5/M-6/爱心 (b) 的实现代码真实存在且已接线（安装函数均被 `BHInstallREV12Targets` :561 调用）——**保留代码，修 §1 写的病**，不许推倒重写。
- **REV12 如实承认的延期，本轮不扣分但必补**（见 §1.8–§1.12）：mine probe 未修、M-1 取样未做、§1.11 身份确认未做、§1.10 探测全部未做、VC2 约束手术未做、kick 未改记实测值、L-3 两项未清理、进页再跑未接、(a) 状态层未做、第三处 PAG 资源名未补读。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12 全部禁令 + 本轮新增 4 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因；见 REV11 §1.1/§1.2）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**本轮新增：置标志的函数必须清标志**（F-3 的教训：:421 与 :433 置 YES 后永不清零）；**守卫不许擅自重构**（REV11 验收 M-2 的按实例/按表分 flag 只有真机证实误拦后才做，见 REV12 任务书 §1.11 第 5 点——本轮先只记不改：日志里一旦出现 `reentrancy blocked`，记清是哪个方法、在哪张表、当时在做什么操作，进结果文件）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写（§1.2/§1.3 的 `BHProbeChatHeader` 同款模式）。
- **行号一律以 grep 实测为准，禁止凭记忆写行号**（REV12 结果文件行号多处不准的前科；见 §0.0）。**本轮新增：写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV11 探头已证实存在的 5 个数据层方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画，心形只认位置 + 父链谓词（REV12 §1.6 的 (b) 路径：`R12PagHeartDidChangeSuperview` :38，位置容差 @378,100 ±6、@382,2.5 ±4 + super 链过滤）。
- **禁在身份确认前扩大隐藏范围**：身边 4 List + 8 Grid 隐藏行先记模型再决定（§1.11），确认前不许加新隐藏目标。
- **禁动 072 与面板代码**：watchdog、三击取证、悬浮球、面板、轨迹一律不动；**本轮例外：§1.7 只加 `no_mine_vip` / `no_mine_service` 两个开关入口，不改面板结构、不改悬浮球、不改分类球、不改动效**。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加（§1.3 的 `BDMineViewController3` delegate 已被 sweep patch，先查后接）。**本轮新增：`BHStoreOrig` 已存在不覆盖**（F-2 的教训：:58–61 无条件 `setObject`，后装者覆盖先装者 IMP；槽里已有值时不许覆盖，记一行日志说明跳过覆盖，或统一 orig 槽归属）。
- **新 key 必须先有 `#define` 再引用**（本轮新增，F-1 的教训）：任何新开关 key，先在 `BHSettingsKeys.h` 加 `#define`，再在代码里引用；引用了未定义的宏即不可交付。
- **开关关必须调 orig 恢复**（本轮新增，F-3 的教训）：任何 replacement 的关开关分支必须调 orig 原样返回，不许直接返 0.0 / nil / 默认值冒充恢复；orig 为 NULL 时返默认值并记一行日志说明 orig 缺失。
- **推送源码树必须从干净检出可编译，二进制字符串必须与源码一致**（本轮新增，F-1 的教训）：编译前 `git clone` 新目录，不用本地改过的树；编出的 dylib 里 `strings` 必须能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R12` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R13 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 §1.4 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**本轮新增：不许再写“一次性”**（中危 M-1 的教训：:624 重武装使“一次性”失实；口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.9 只采数据；证实后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。
- **不许谎报已删 / 已下线**（本轮新增，M-3 的教训）：声称删掉的代码必须全仓 grep 为 0 处；声称下线的 timer 必须全仓 grep 无创建点；声称改掉的注释必须与代码一致。

## §4 验收（设备验收标准，全部可量化；一票否决项不过即不可交付）

- **4.0 启动不崩（一票否决，本轮第一条）**：从 REV11 升级安装 REV13，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R13-20261208)` 且无 `reentrancy blocked`（守卫一行都不许出现——出现即说明递归源没删干净，或守卫误拦了合法调用，两种情况都要在结果文件里写清是哪种）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- **4.1 数据层标尺（一票否决，本轮核心）**：`+vipCardHeight` 实现后实测为 0（入口日志采的返回值，基线 147.4）；mine probe 的 section 计数里目标 section 变为 0（REV11 本轮是 9 个各 1 项——下次要看到 0）；我的页划到底无白空（Arue 的判决标准：能划进白空 = 没去除）；蓝卡与 8 个服务 cell 在 dump 里不存在（不是 hidden）；**我的页 service 区 cell 尺寸正常（非 1×1pt，dump 或日志实测尺寸写进结果文件）**。
- **4.2 爱心（一票否决）**：进聊天窗口 2 秒内两处心形全藏（REV11 是 7 秒）；切页/收发消息/弹键盘后不再复现；日志每次删写清删的是哪个实例（@378,100 还是 @382,2.5）与 super 链；第三处在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- **4.3 开关关恢复（一票否决，本轮新增）**：关 `no_mine_vip` 重进我的页，`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt；关 `no_mine_service` 重进我的页，服务 cell 恢复；关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- **4.4 干净检出可编 + 源码/二进制一致（一票否决，本轮新增）**：推送的源码树从干净检出（`git clone` 新目录）0 error 编过；编出的 dylib 里 `strings` 能查到 `BHSwitch_no_mine_vip` 与 `BHSwitch_no_mine_service`（各 ≥1 处）；构建输入 tar 的 SHA 与推送提交的树 SHA 一致（构建时间与提交时间的先后关系写清）；`BHSettingsKeys.h` 行数 18 行且两个 `#define` 在列。
- 4.5 身边：嵌套 `UITableView` frame y=0（dump 实测，不许只看日志计算值）；视频列表顶端白带 ≤10pt；3 个空 cell 所在行高为 0 或不再出现（或结果文件写明去留与路线）；冷启动首帧导航栏只有「交友」，无「深圳」；12 行隐藏行的身份在结果文件里逐行写清（§1.11），判定为正常行的已恢复显示。
- 4.6 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话，REV11 dump 里首行在 y=185）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现；日志里每次 kick 都有 header 高度实测值。
- 4.7 我的页：视频 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度约 247–252pt 且与可见内容匹配；8 个服务 cell 占位消失；进我的页 5 秒内日志出现 mine 诊断行，不再 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒。
- 4.8 聊天窗口：视频进窗首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1；第三处 `BDPagView @382,2.5` 在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- 4.9 数据层：日志里 5 条数据层方法探测行全部为 exists（+ `is_filter_ads` 1 条 absent，见 §2）；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。**诚实口径：5 条 exists + 1 条 absent，absent 是正确结果，不许为凑「全 exists」改写日志或谎报。**
- 4.10 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹 / 三击正常；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。进我的页 3 次，每次 `reloadData` 触发次数写进日志（次数 + 触发原因），混合 section 下不无限循环。
- 4.11 build tag `074R13-20261208`；日志里 `[BHRemove] removed` 覆盖全部目标类；全仓库 grep `074R12` 为 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 §1.4 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处；`+vipCardHeight` 直接 IMP 调用为 0 处；`dispatch_after` 的 +9/+9.5/+10 秒三处全删（REV12 已删，本轮 grep 复核）；两个 NSTimer 的去留与代码一致（删了写删的位置、留了写留的理由）。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系、构建输入 tar 的 SHA 与推送提交的树 SHA 是否同一份文件）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV12。**本轮新增：干净检出证明**（检出目录、提交号、编译开始/结束时间、0 error 行、dylib 字符串里两个新 key 的 grep 结果）。
- **§1 的 13 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。§1.3 写明选了 (a) 还是 (b) 与理由；§1.4 写明选了 (a) 还是 (b) 与实测触发次数；§1.5 写明选了 (a) 还是 (b)；§1.6 写明选了 (a) 还是 (b)，选 (b) 的写清 5 处后果清单 + “待 Arue 确认”。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。P-H 的 KVC 取值逐字段写（存在性 + 采样到的值 + 采样次数）；P-A 的取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件；P-K 的候选方法清单逐条写（类名 + 方法名 + 存在性 + 落点判断）。
- **行号诚实（REV12 M-4 的教训）**：结果文件每条代码位置必须写文件 + 真实行号，父侧逐项 grep 核对；不许写与代码矛盾的句子。**行号一律以 grep 实测为准，禁止凭记忆写行号；写不确定的行号就写“以 grep 实测为准，禁止写死”。** 特别注意：CGSizeZero 基线在 :120（REV10 验收对、REV11 任务书 :224 错），本轮不许再引用 :224；M-1 else 在 `BHRemoveSweep.m:107`（不是 REV12 验收记录写的 :80）；新增 replacement 个数按实数写（b172ba3a 是 11 个，本轮重算）。
- **写法诚实**：`BHNestedTableContentHeight` 未建好的行计 0 还是计 rowHeight，按 §1.12 选完的写，不许两处说法打架；§1.6 爱心未定写「未定」，不许写「✅ 修好」；M-6 采不到调用写「未触发」，不许写「已修」；M-1 谓词未证实写「未证实」，不许写「已证实」；`reloadData` 不许再写“一次性”（按 §1.4 选完的口径写）；NSTimer 删了写删的位置、留了写留的理由，不许写“已下线”却还在跑；:286 注释与代码一致。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补；3 个空 plain cell 的去留写明；VC2 约束手术做没做与原因；3 个无 `3` 后缀类名的存在性逐个写）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **我的页 dump**：REV11 本轮没有，REV12 也没有，下次测试必须补（M-2/M-3 的验收要靠它）。
2. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
3. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；§1.5 的 M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
4. **第三处爱心的 PAG 资源名与渲染内容**：§1.5 补读后若仍读不到，写明读不到的原因与下一步，不许编一个资源名。
5. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
6. **3 个空 plain cell**：REV11 方案 (a) 明确本轮不归零；本轮若 §1.12 还没归零，留给下轮的数据层路线，不许在 height 回调里取 cell。
7. **M-007/M-008 落地**：§1.10 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV14，M-009 兜底；不许凭空猜基类名。
8. **M-1 过滤器**：§1.9 谓词证实后的轮次再写，本轮只采数据。
9. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
10. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
11. **REV10/REV9/REV12 禁装**：REV10（`074R10-20261208`，`779561bd`）启动即闪退，禁装；REV9 仍禁装；**REV12 禁装**（F-1/F-2/F-3，见 §0.3）。设备从 REV11 升级装 REV13（见 §0.4），REV13 若闪退再回滚 072。
12. **爱心 (a) 状态层备选仍未做**：REV12 选了 (b) 生命周期钩子，(a)（`heartSwitchClick:` / soulmate 状态）留作备选；若 (b) 仍藏不住（进窗 2 秒内藏不全、或删后重建），下轮再做 (a)，不许两条路同时改。
