# 074 REV9 原版工程数据对照

- 对照时间：2026-12-08 00:13–00:30 CST
- 对照对象：REV8 真机测试三条根因（`rev8-test-analysis.md` §0.1/§3）与 REV9 任务书 10 条修法（TanTa commit `ad11f4d8`，执行中）
- 对照资料：原版 BluedHush 工程（`~/workspace/bluedhush-work/`，5.19.4 时代注册表 + 老师起步源码 fkj）与 Enhancer 2.20.3 抽取材料
- 结论先行：**REV9 没有走偏**——方向与原版一致，§1.9 与 fkj 逐项一致；但 REV9 漏掉了 6 个原版已登记的杠杆（最重要的是聊天卡数据层 `setAllSessions:` 过滤与我的页 `vipCardHeight`），且 §1.1 的 frame 改写、§1.4/§1.7 的创建时隐藏在原版三处资料里零先例。建议：**不改已在执行的 REV9 任务书**，漏掉的杠杆列入 REV10（先探后钩）。

## 0. 对照方法与证据等级

原版资料分四档，证据强度依次递减，本报告严格区分，不把低档当高档用：

| 档 | 内容 | 强度 |
|---|---|---|
| A. 真实实现代码 | fkj 起步源码 `Tweak.xm`（12 组 hook，全部有 replacement） | 最高：做法可逐行核对 |
| B. 原版运行日志 | `orig-log/hooo` + `hooo.1`，共 23,901 行原版 BluedHush 真机日志 | 高：跑出来的行为 |
| C. Enhancer 已反汇编行为 | `enhancer-key-materials.md` §3.6 等标注 DIRECT 的条目（仅开屏 `isNeedShowSplashAd → NO` 与 SVGA 三条有逐条反汇编） | 中：行为已证实，但只覆盖少数方法 |
| D. 注册表位点 | `HushPurify.m`（260 条）、`HushNearby.m`（54 条）、`HushUnlock.m`（15 条）、`hooks_final.json`（619 条）、Enhancer `enh-hooks.json`（498 条 `_MSHookMessageEx`） | 低：只证明“原版想钩这里”，replacement 为 NULL 或“未分析（仅登记）”，**不证明做法、更不证明有效** |
| E. 设计文档合同表 | `exchange-results/task-048-054-design.md`（36 开关 + 260-hook 合同表） | 低：开关证据等级全部 CANDIDATE，“消费者读取：全工程 0 处”“无 key 级对应” |

版本警告（全报告适用）：Hush 注册表是 Blued **5.19.4** 时代的；Enhancer 2.20.3 的目标宿主版本未知；REV8/REV9 面对的是 Blued **7.50.3**。5.19.4 注册表里的类名/方法名只是线索，**在 7.50.3 是否存在以 REV8 设备日志为准**。凡本报告写“原版有 X”的地方，都同时注明“7.50.3 存在性是否已证实”。

另：Arue 2026-12-08 00:16 立规（已记入 MEMORY.md 与 AGENTS.md）：新增/完善功能时顺序固定是 ①先查原工程数据对照 → ②再查 GitHub 类似项目 → ③然后才行动。REV9 任务书先推后对照就是该规矩的教训；本报告就是事后补的第 ① 步。以后任务书动笔前先完成对照，写进任务书 §0。

## 1. 白块根因：藏住高度没收回——原版怎么收高度？

根因（`rev8-test-analysis.md` §3.1）：身边嵌套表仍在 y=109、3 个空 plain cell 与 2 个已藏 cell 仍占行高（视频顶端白带 ~280pt）；聊天列表 header 藏了但高度方法仍返回原值（白带 ~241pt，首行粘在 351pt）；我的页 5 张 VIP 卡藏了但 `BDMineHeaderView3` 高 324pt 一分没缩、8 个服务 cell 槽位不动（页身 ~550pt 全空）。

### 1.1 身边 header / 嵌套表 y=109

**原版证据：**

- **fkj：无身边 header hook。** `Tweak.xm` 12 组 hook 里身边只有 Hook 4（数据层）与 Hook 7（数据层过滤），没有任何 header 高度、frame、嵌套表处理。fkj 的设计里这个问题不存在：广告数据进不了 `listDataSources`，广告行根本不建，header 不需要缩。
- **Hush 注册（D 档）：** `HushNearby.m` 登记 `BDNearbyTopFixView p_topHeight`（L64，origImp `0x1392b4`）、`tableView:heightForRowAtIndexPath:`（L66，`0x1399dc`）、`tableView:numberOfRowsInSection:`（L67，`0x13965c`）；`BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:`（L44，`0x1399f4`）、`tableView:heightForRowAtIndexPath:`（L46，`0x139e9c`）、`viewDidLayoutSubviews`（L49）；`BDNearbyMenu tableView:heightForRowAtIndexPath:`（L53）。另有三个 `cellHeight`（`BDNearbyBannerCell` L17、`BDNearbyRecommendCell` L55、`BDNearbySceneMatchingTableViewCell` L59），**origImp 均为 0**——连原实现地址都没有，纯登记。全部 replacement 为 NULL，设计文档标注“除签名外 UNKNOWN”。
- **Enhancer 注册（D 档）：** `enh-hooks.json` 登记 `BDNearbyTopFixView p_shouldDisplayCallModule`（replacement `0x6a82c`）、`p_shouldShowCallModule`（`0x6a888`）、`suspendMenuInView:`、`cancelSuspendMenu`、`tabSwitchView:didSelectItemAt:previousSelectedIndex:`、`layoutSubviews`——**没有 `p_topHeight`**。Enhancer 的思路是布尔门控（模块显不显示），不是高度改写。材料文档 L324–325 标注这两条“未分析（仅登记）”。
- **运行日志（B 档）：** `hooo` 里原版 Purify 对身边只记逐行日志（`[Purify] 身边页(MakeFriends) row=0 cell=BDNearbyListTableViewCell`，`hooo:19` 起），**零条高度归零、零条 frame 改写、零条 `cellHeight`/`p_topHeight`/`synchronizeTopHeader` 命中**。
- **7.50.3 结构差异：** REV8 dump 证明 7.50.3 的身边 header 是 `BDNearbyHeaderView → BDNearbyTopFixView → 嵌套 UITableView @0,109` 三层结构；原版资料里没有任何“嵌套表 y=109”的概念——5.19.4 的 TopFixView 自带 `tableView:heightForRowAtIndexPath:` 等方法，是另一套结构。

**对照 REV9 §1.1（sweep 每次校验嵌套表 y，不为 0 重写并重设 `tableHeaderView`）与 §1.2（空 cell 按 indexPath + 内容判空返回 0）：**

- §1.2 的杠杆（`heightForRowAtIndexPath:` 返回 0）与原版注册位点方向一致（Hush 登记了 TopFixView 与 SubPageController 的 `heightForRowAtIndexPath:`，以及三个 `cellHeight`），但原版从未写过 replacement——“返回 0”这个值是 REV9 自己的设计，不是抄原版的。
- §1.1 的手段（改嵌套表 frame y + 重设 `tableHeaderView`）**在原版三处资料里零先例**：fkj 没有、Hush 没有、Enhancer 没有、运行日志没有。原版面对 header 高度问题时登记的杠杆是宿主自有同步方法（`p_topHeight` / `synchronizeTopHeaderWithHeight:`），不是 frame 改写。
- ** verdict：不算走偏，但 §1.1 是新发明、无原版背书。** 目标（高度收回来）与原版一致，杠杆一半在原版注册表内（§1.2）、一半不在（§1.1）。若 §1.1 真机再失败，下一跳应是宿主自有同步方法（`p_topHeight` / `synchronizeTopHeaderWithHeight:`，见 §5 M-4），而不是继续加 frame 重写。

### 1.2 聊天列表 header

**原版证据：**

- **Hush 注册（D 档）：** `HushPurify.m` L139–144 登记 `BDSessionListHeader1` 六条：`layoutSubviews`（`0x14d91c`）、`p_baseHeaderHeight`（`0x14da5c`）、`p_callListHeaderHeightWithTip:`（`0x13bec4`）、`p_callNewGuestHeaderHeightWithTip:`（`0x14d9b4`）、`p_updateHeaderHeight`（`0x14daf0`）、`setCallListView:`（`0x13bdd0`）。另有 `BDSessionListHeader setCallListView:`（L138）。`hooks_final.json` 六条内容一致（imp 字段与之一一对应）。全部 replacement 为 NULL。
- **Enhancer 注册（D 档）：** `enh-hooks.json` 登记 `BDSessionListHeader1` 六条：`initWithFrame:`（`0x6af24`）、`layoutSubviews`（`0x6afe8`）、`p_baseHeaderHeight`（`0x6b058`）、`p_callListHeaderHeightWithTip:`（`0x6b0b4`）、`p_callNewGuestHeaderHeightWithTip:`（`0x6b124`）、`p_updateHeaderHeight`（`0x6b194`）；另登记 `BDSessionCallLiveHeader` 六条：`preferredHeight`（类方法，`0x6b27c`）、`preferredHeightForCallSection:liveSection:items:`（类方法，`0x6b2d8`）、`initWithFrame:`（`0x6b3b0`）、`layoutSubviews`（`0x6b474`）、`p_baseHeaderHeight`（`0x6b4e4`）、`p_contentHeight`（`0x6b540`）。材料文档未对其中任何一条做行为分析。
- **fkj（A 档）：** Hook 5 是 fkj 全文件里**唯一一处“藏 + 高度归零配对”的已证实实现**——`_TtC5Blued22BDDatingListHeaderView setBannerContainerView:` 置 `hidden = YES`（`Tweak.xm` L323），同时 `setBannerContainerViewHeightCons:` 置约束 `constant = 0`（L331）。注意这是交友横幅（dating banner），不是聊天列表 header；但它证明了原版的模式：**藏与收高度必须在同一处配对做，只藏不收就是 REV8 的病根**。
- **运行日志（B 档）：** `hooo` 对聊天卡的处理是数据层（见 §5 M-1），**无任何聊天 header 高度日志**。
- **设计文档（E 档）：** 36 开关里有 `purify_call_header`（会话列表通话入口，L39）与 `purify_session_card`（会话顶部卡片，L40），证据等级 CANDIDATE、“无 key 级对应”——原版连开关到 hook 的映射都没证实。

**对照 REV9 §1.3（高度方法归零判据改为“开关开且除菜单/提示外只剩目标内容”，不依赖卡片瞬时 hidden；藏卡后主动重算 header 高）：**

- 杠杆与原版注册**完全一致**：同一组方法（`p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`，定义类 `BDSessionListHeader1`），且 REV8 设备日志已证实这两方法在 7.50.3 存在并可 patch——这是原版注册表里唯一一组在 7.50.3 已证实可用的 header 高度杠杆。
- 判定逻辑（开关 + 内容判空才归零、否则调 orig）是 REV9 的新设计，原版从未写过返回值逻辑（replacement 全 NULL），无从对照——既不支持也不反对，只能靠真机验收。
- ** verdict：不走偏。** 这是三处里与原版贴合最紧的一条。

### 1.3 我的页 header（`BDMineHeaderView3` 324pt）

**原版证据：**

- **Hush 注册（D 档）：** `HushPurify.m` 登记 `BDMineHeaderView2 layoutSubviews`（L109，`0x140758`）、`BDMineVipOperateView layoutSubviews`（L114）、各服务 cell `layoutSubviews`（Service L111、Wallet L115、Banner L107、BannerTwoImage L108、Health L57、MenHealth L102；OtherService L123 与 LiveService L101 为 `awakeFromNib`）、`BDMineViewController2 collectionView:cellForItemAtIndexPath:`（L112，`0x140f6c`）与 `collectionView:numberOfItemsInSection:`（L113，`0x140dd8`）。**没有 `BDMineHeaderView3`、没有 `vipCardHeight`、没有 `updateVipCardHidden:`**——5.19.4 注册表里我的页 header 还是 View2。`hooks_final.json` / `manifest.json` / `mshook_sites.json` 三处 grep `BDMineHeaderView3` 均为 0 条；`BDMineVipPurchasePrivilegeCardView` 同样 0 条。
- **Enhancer 注册（D 档）：** `enh-hooks.json` 登记 `BDMineHeaderView3` 五条：`vipCardHeight`（类方法，replacement `0x8763c`）、`vipCardHeight`（实例方法，`0x87698`）、`updateVipCardHidden:`（`0x876f4`）、`updateVipCard`（`0x8774c`）、`layoutSubviews`（`0x877d0`）；`BDMineViewController2` 三条：`collectionView:layout:sizeForItemAtIndexPath:`（`0x8788c`）、`collectionView:numberOfItemsInSection:`（`0x8798c`）、`collectionView:cellForItemAtIndexPath:`（`0x87a54`）。材料文档 L247–249 标注 `updateVipCardHidden:` 与两条 `vipCardHeight` 均为“未分析（仅登记）”。
- **fkj（A 档）：** 无我的页 hook。
- **运行日志（B 档）：** `hooo` 里 `[Purify]` 行与“我的/mine/VIP”交集为 **0 条**——原版运行日志里我的页净化零痕迹。
- **7.50.3 存在性：** `BDMineHeaderView3` 类本身在 7.50.3 存在（REV8 dump 234052 已证实）；但 `vipCardHeight` / `updateVipCardHidden:` 两个方法在 7.50.3 是否存在**未探**。

**对照 REV9 §1.5（5 张 VIP 卡藏后 `BDMineHeaderView3` 高度相应缩减；8 服务 cell 藏后重算 layout，行高 0 或数据源剔除）：**

- 目标与原版一致；杠杆比原版粗。原版的杠杆是宿主自有方法 `vipCardHeight`（高度）+ `updateVipCardHidden:`（显隐）+ 数据源数量（`numberOfItemsInSection:`）+ 尺寸方法（`sizeForItemAtIndexPath:`，仅 Enhancer 登记）。REV9 §1.5 没点名其中任何一个，只写“高度相应缩减”“重算 layout”。
- ** verdict：方向不走偏，但漏了原版点名的杠杆（见 §5 M-2、M-3）。**

## 2. 闪现根因：宿主重建 + sweep 事后藏——原版怎么防重建？

根因（`rev8-test-analysis.md` §3.2）：两张 `BDSessionCallLiveCardView` 在三份聊天列表 dump 里翻转（23:40:39 hidden=0 → 23:40:44 hidden=1 → 23:41:04 hidden=0），宿主在两次 sweep 之间重建了新实例；sweep 只在 `didAddSubview` 时触发（0.5 秒节流），重建到下次 sweep 之间就是闪现窗口。

**原版证据：**

- **fkj（A 档）——原版防重建的正解是“数据不进”，不是“建完再藏”：**
  - Hook 4：`setAdmsArray:` / `setOriginUserAdsArray:` 空实现——广告数组根本不进存储（`Tweak.xm` L305、L310）；`insertBigMapAndOperationWithModel:` 传 nil（L296）。
  - Hook 7：`BDHook_FilterNearbyListAds` 在**每一次** `p_constructWithModel:`（L393）与 `insertNewUerListWithModel:`（L398）之后都过滤——两个数据构造入口全覆盖。
  - Hook 6：`BDAdPicturesCarouselView setAdDataArray:` 空实现（L347）——轮播广告数据加载时即拦。
  - Hook 10：`BDHook_FilterVisitorAds` 在 `p_processWithNewVisitors:`、`refreshVisitor`、`loadMoreVisitor` 三个入口后都过滤——**刷新/加载更多这两条重建路径也被覆盖**。这是原版对“宿主反复拉数据”的标准答案：每个数据到达入口都拦一遍。
- **运行日志（B 档）——原版真机上就是这么跑的：**
  - `[FanPai] 过滤 source=60 → result=58/59`（`hooo:16` 起，每隔几秒一条）——数据层过滤是持续发生的，不是一次性的。
  - `[Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`（`hooo:6548`）、`[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`（`hooo:6549`）、`[Purify] 跳过插入推荐会话（语音交友卡片）`（`hooo:6553`）——聊天卡在会话数组层面被过滤/跳过插入（详见 §5 M-1）。`setAllSessions` / 推荐卡 / 推荐会话三词在两份日志里共 210 行。
- **Enhancer 注册（D 档）：** `BDSessionListHeader1 initWithFrame:`（`0x6af24`）、`BDSessionCallLiveHeader initWithFrame:`（`0x6b3b0`）——创建时 hook 位点存在，未分析。
- **原版无 sweep/定时/didAddSubview 证据：** 设计文档 grep `sweep` / `didAddSubview` / `定时` / `轮询` / `机制` / `原理` 零命中；`hooo` 零命中；fkj 零命中；Hush 三模块零命中。原版三处资料里**没有任何“建完再藏”的轮询式做法**。

**对照 REV9 §1.4（新加卡片子树在 `didAddSubview` 回调里同步藏，不走 0.5 秒节流；去重只去重日志）：**

- 与原版比是**弱化版，不是等价**：它仍让宿主建出视图再藏，只是把藏的时机从“0.5 秒节流后”提前到“创建回调内”。`didAddSubview` 在 `addSubview:` 内同步触发，理论上在下一帧渲染前已藏，能堵住 0.5 秒窗口；但宿主每次重建都要再藏一次，首帧竞态在理论上仍存在（若宿主还有别的插入路径）。
- 不算多余：在数据层（§1.9）未接线前，§1.4 是必要的止血带。真正的等价解是 §1.9（身边数据层）+ §5 M-1（聊天卡数据层 `setAllSessions:` 过滤）。
- ** verdict：方向一致（都是“创建时拦截”），强度弱于原版。** 原版拦在数据入口，REV9 §1.4 拦在视图创建——差了一层。

## 3. 爱心根因：进窗首帧还亮约 1 秒——原版对聊天窗口心形有没有处理？

根因（`rev8-test-analysis.md` §3.3）：视频进窗后约 1 秒右上粉色爱心清晰可见（位置与 dump 的 `BDPagView @378,100` 一致）；dump 234110（23:41:10）里它已是 hidden=1——sweep 追在后面才藏掉。输入栏按钮 `UIButton @301.5,59` 在 dump 里是 hidden=1（已藏），残留的是右上浮层。

**原版证据：**

- **fkj（A 档）：无。** 12 组 hook 里没有任何心形/爱心/soulmate 相关内容。
- **Hush 注册（D 档）：** `HushPurify.m` 仅登记两条：`BDPrivateChatSetingController heartSwitchClick:`（L128，`0x14e2e8`）、`viewDidAppear:`（L129，`0x14e1fc`）。`hooks_final.json` 另登记 `BDChatHeartSoulmateCell layoutSubviews` 1 条（三个模块文件内无此条，所属模块未核对）、`heartSwitchClick:` 2 条、`setSoulmate_enable:` 2 条。全部 replacement 为 NULL。
- **Enhancer 注册（D 档）：** 开关 key `HeIsNoHeartProgressEnabled` 存在（材料文档 L129，字符串存在性 DIRECT，含义为“去爱心进度”）；hook 位点：`BDChatHeartSoulmateCell layoutSubviews`（replacement `0x82244`）、`BDPrivateChatSetingController viewDidAppear:`（`0x8229c`）与 `heartSwitchClick:`（`0x82324`）、`GJIMChatSessionModel soulmate_enable` / `soulmate_stage1` / `soulmate_stage2`、`GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:`（`0x8197c`）、`UserBasic soulmate_enable` / `soulmate_stage1` / `soulmate_stage2`。材料文档 L176、L361、L485–487、L494、L582–584 全部标注“未分析（仅登记）”。材料文档全文 grep “心形 / 爱心 / 对话爱心”**零命中**——Enhancer 材料从未用中文讨论过心形。
- **`BDPagView`：两处原版注册表均为 0 条。** `hooks_final.json` / `manifest.json` / `mshook_sites.json` grep `BDPagView` 均为 0；`enh-hooks.json` 与 `enh-objc.json` grep `BDPagView` 均为 0。**原版根本没把 `BDPagView` 当作 hook 目标。**
- **运行日志（B 档）：** `hooo` / `hooo.1` grep `soulmate` / `heart` / `PAG` / `BDPagView` / `is_filter_ads` 全部零命中（仅有的 `heart` 命中是 `GXWatchdog` / `NetworkWatchdog` 的 `checkConnectOrHeart` 看门狗方法，与爱心无关）。
- **7.50.3 存在性：** `BDPagView @378,100` 与按钮 `@301.5,59` 在 7.50.3 dump 里已证实存在；`soulmate_enable` / `heartSwitchClick:` 等方法在 7.50.3 是否存在**未探**。

**对照 REV9 §1.7（右上 `BDPagView @378,100` 在 `viewDidAppear` / 首个 `didAddSubview` 同步藏，不走节流；按钮保持现有谓词）：**

- **原版无此证据。** 既无已证实的处理（无实现、无日志），也无反对的证据。REV9 §1.7 是全新打法。
- 值得记录的分歧：原版的心形思路走的是 **soulmate 开关/状态层**（`heartSwitchClick:`、`setSoulmate_enable:`、`soulmate_enable` getter），不是视图隐藏。按钮 `@301.5,59` 点开的是「对话爱心进度」弹窗——Enhancer 的 `HeIsNoHeartProgressEnabled` 开关名正对这个弹窗功能，说明原版想关的是“爱心进度”这个功能，而不是藏某个浮层视图。
- ** verdict：原版无处理、无反对；REV9 §1.7 无原版背书，但也不与原版冲突。** soulmate 状态层路线可作 REV10 备选（需先探 7.50.3 方法存在性）。

## 4. REV9 §1.9 数据层收尾 vs fkj Hook 4/7 逐项核对

任务书 §1.9 描述与 fkj `Tweak.xm` 真实实现逐项对照如下（方法名、参数、传 nil 位置、过滤条件逐项核对）：

| # | 任务书 §1.9 描述 | fkj 真实实现 | 结论 |
|---|---|---|---|
| 1 | `BDNearbyDataAdapter insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` 传 nil（originalAd / adBanner） | `Tweak.xm` L296：`%orig(model, nil, nil, sortType, isRefresh)`——model、sortType、isRefresh 原样透传，仅 originalAd 与 adBanner 置 nil | **一致** |
| 2 | `setAdmsArray:` 空实现 | `Tweak.xm` L305：方法体为空（注释“拦截，不存储广告数组”） | **一致** |
| 3 | `setOriginUserAdsArray:` 空实现 | `Tweak.xm` L310：方法体为空（注释“拦截，不存储广告用户数组”） | **一致** |
| 4 | `BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 之后从 `listDataSources` 过滤 | `Tweak.xm` L393–400：两方法均先 `%orig` 再调 `BDHook_FilterNearbyListAds(self)`；helper 取 `[mgr listDataSources]` 后 `removeObjectsAtIndexes:` | **一致** |
| 5 | 过滤条件：`BDNearbyInsertFloor` 与 `is_ads != 0` 的条目 | `Tweak.xm` L360–389：`isKindOfClass:[BDNearbyInsertFloor class]` 的条目移除；`valueForKey:@"is_ads"` 取值 `integerValue != 0` 的条目移除（@try/@catch 包裹） | **一致**（细节：fkj 代码里 `is_ads` 检查不对条目做类名限制，注释写的是“SearchUsersData 且 is_ads != 0”；任务书“过滤 BDNearbyInsertFloor 与 is_ads != 0 的条目”与代码行为一致，比 fkj 自己的注释更准确） |
| 6 | 接线前先验后钩：运行时核对每个方法在 7.50.3 存在才钩 | fkj 无此检查（Logos `%hook` 直接钩，不存在的方法静默不生效） | **REV9 加严，非偏离**。且 REV8 日志已证实 5 个方法在 7.50.3 全部存在，检查会通过 |
| 7 | 验收：日志 5 条数据层方法探测行全部 exists（+ `is_filter_ads` 1 条 absent，absent 是正确结果） | fkj 无 `is_filter_ads` 内容（全文无此方法）；Hush `HushUnlock.m` L23 登记 `BDVIPPrivilegeConfigModel is_filter_ads`（`0x11885c`），replacement 为 NULL；Enhancer `enh-hooks.json` 无 `is_filter_ads`；`hooo` 零命中 | **任务书口径正确**。另注：分析文件 `rev8-test-analysis.md` §6 第 9 条写的是“日志 6 条全 exists”，该写法是错的——任务书 §1.9 与 §4.5 已纠正为 5 exists + 1 absent |

**§1.9 verdict：与 fkj 逐项一致，无出入。** 这是 REV9 任务书里与原版贴合最紧的一条。

## 5. 原版有、REV9 漏掉的机制

以下 6 项按“离三条根因最近”排序。每项都注明原版证据位置、7.50.3 存在性、建议进 REV9 还是 REV10。

### M-1. 聊天卡数据层：`BDSessionViewController setAllSessions:` 过滤（最重要，直接解闪现根因）

- **机制：** 推荐卡会话在进会话数组前就被过滤/跳过插入，卡片视图永不创建，宿主重建也建不出来。
- **原版证据（B 档，运行日志）：** `hooo:6548` `[Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`；`hooo:6549` `[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`；`hooo:6553` `[Purify] 跳过插入推荐会话（语音交友卡片）`。三词（setAllSessions / 推荐卡 / 推荐会话）在两份日志里共 210 行。
- **原版证据（D 档，注册表）：** `hooks_final.json` 登记 1 条：`BDSessionViewController setAllSessions:`（imp `0x13df80`，orig slot `0x2990a0`）；`manifest.json` 同条。
- **7.50.3 存在性：** 类 `BDSessionViewController` 在 7.50.3 存在（REV8 日志 23:40:11 有 `delegate patched: BDSessionViewController`）；方法 `setAllSessions:` 是否存在**未探**。
- **建议：REV10，不改 REV9。** 理由：REV9 已在 Minis 执行中，中途改任务书风险大于收益；且该方法需先探 7.50.3 存在性（REV9 任务书自己的“先探后钩”纪律）。REV9 §1.4 可先止血；REV10 以“探 `setAllSessions:` 存在 → 过滤推荐卡会话”为第一项，与 §1.9 的身边数据层合起来才是原版同款。

### M-2. 我的页 VIP 卡宿主方法：`BDMineHeaderView3 vipCardHeight` + `updateVipCardHidden:`

- **机制：** 宿主自有 VIP 卡高度/显隐方法；Enhancer 钩住它们（推测返回 0 / 置隐藏，但行为未分析，只能说是“原版选定的杠杆”，不能说“原版就是这么返回的”）。
- **原版证据（D 档）：** `enh-hooks.json` 登记 5 条：`vipCardHeight`（类方法，replacement `0x8763c`）、`vipCardHeight`（实例方法，`0x87698`）、`updateVipCardHidden:`（`0x876f4`）、`updateVipCard`（`0x8774c`）、`layoutSubviews`（`0x877d0`）；材料文档 L247–249 标注前三条“未分析（仅登记）”。Hush 5.19.4 注册表里无此三条（当时 header 还是 View2）。
- **7.50.3 存在性：** 类 `BDMineHeaderView3` 存在（dump 234052 已证实）；两方法**未探**。
- **建议：REV10。** 理由同 M-1：需先探；REV9 §1.5 的 header 收缩若真机失败，REV10 第一跳就是探这两个方法。

### M-3. 我的页服务 cell 尺寸方法：`BDMineViewController2 collectionView:layout:sizeForItemAtIndexPath:`

- **机制：** collection-view cell 尺寸方法返回 0，服务 cell 不占位（比“藏后重算 layout”更直接）。
- **原版证据（D 档）：** `enh-hooks.json` 登记 1 条（replacement `0x8788c`），未分析；另有 `numberOfItemsInSection:`（`0x8798c`）与 `cellForItemAtIndexPath:`（`0x87a54`）。Hush `HushPurify.m` L112–113 只登记后两者，**未登记 `sizeForItemAtIndexPath:`**。
- **7.50.3 存在性：** 未探（REV8 日志里 `BDMineViewController3` 被 delegate patch，但那是另一个类；`BDMineViewController2` 在 7.50.3 是否还在用未知）。
- **建议：REV10 验收细化，不改 REV9。** REV9 §1.5 已写“行高 0 或数据源剔除”，`sizeForItemAtIndexPath:` 返回 0 已被该措辞覆盖；REV10 验收时点名该方法为首选杠杆即可，无需改任务书。

### M-4. 身边 TopFixCall 模块开关：`BDNearbyTopFixView p_shouldDisplayCallModule` / `p_shouldShowCallModule`

- **机制：** 布尔门控——模块根本不显示，比藏 cell + 高度归零更干净。
- **原版证据（D 档）：** `enh-hooks.json` 登记 2 条（replacement `0x6a82c` / `0x6a888`），材料文档 L324–325 标注“未分析（仅登记）”。Hush 登记的是高度/数量方法（`p_topHeight` 等），不是这两个开关。
- **7.50.3 存在性：** 未探。
- **建议：REV10 备选。** 若 REV9 §1.1/§1.2 真机后身边仍有残留白带，REV10 探这两个开关。

### M-5. 聊天 header 额外高度杠杆：`BDSessionCallLiveHeader preferredHeight` / `preferredHeightForCallSection:liveSection:items:` / `p_contentHeight`

- **机制：** 聊天 header 另一组高度方法（类方法 `preferredHeight` 尤其可能是总高度入口）。
- **原版证据（D 档）：** `enh-hooks.json` 登记 6 条（`preferredHeight` `0x6b27c`、`preferredHeightForCallSection:liveSection:items:` `0x6b2d8`、`initWithFrame:` `0x6b3b0`、`layoutSubviews` `0x6b474`、`p_baseHeaderHeight` `0x6b4e4`、`p_contentHeight` `0x6b540`），材料文档 L384–386 标注“未分析（仅登记）”。
- **7.50.3 存在性：** 类 `BDSessionCallLiveHeader` 存在（REV8 dump 已证实）；三个方法**未探**。
- **建议：REV10 备选。** REV9 §1.3 用的 `BDSessionListHeader1` 两个方法已在 7.50.3 证实可用，优先走通；这组作为 §1.3 失败后的第二杠杆。

### M-6. SuperCall 展示入口：`BDSuperCallBannerView4 showNsnofyView`

- **机制：** 拦截 banner 的展示方法，比藏视图更符合原版思路（展示入口拦截）。
- **原版证据（D 档）：** `enh-hooks.json` 登记 1 条（replacement `0x7810c`），材料文档 L404 标注“未分析（仅登记）”；另有 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView`（L606）。Hush 登记的是 SuperCall 卡片类（`BDSuperCallCardCell` 等 `layoutSubviews`，`HushPurify.m` L155），不是 banner 展示入口。`hooks_final.json` grep `BDSuperCallBannerView4` 为 0 条——Hush 注册表里没有它。
- **7.50.3 存在性：** 未探（REV8 全部 dump 与视频里一次都没出现）。
- **建议：REV10。** REV9 §1.10 只写未验证、等 dump 是对的；REV10 探 `showNsnofyView` 存在性，若存在则拦截展示入口。

**明确写无的：** 除以上 6 项外，原版资料里没有其他能直接解决三条根因中某一条的机制。以下三处已核对过、确认无：① 身边嵌套表 y=109 的 frame 处理——原版零证据；② 聊天窗口心形 `BDPagView` 的处理——原版零证据（两处注册表均为 0 条）；③ `is_filter_ads` 拨动——Hush 登记、Enhancer 无、运行日志零命中，从未证实可用（REV9 任务书“不许拨它”正确）。

## 6. 原版有没有明确反对 REV9 某条修法的证据？

**无明确反对证据。** 原版资料里没有任何“试过某做法翻车”的记录。以下四点是方法论分歧（不是反对），记录在案：

1. **sweep / frame 改写无原版先例。** 原版三处资料里没有任何 sweep、定时扫描、`didAddSubview` 轮询、frame 改写的证据；原版只在数据入口与赋值点拦截。REV9 §1.1 的“sweep 每次校验嵌套表 y，不为 0 就重写”与 §1.4/§1.7 的 `didAddSubview` 同步藏都是新手法。注意：073 的定时扫描翻车是 REV 系列自己的教训（栈溢出闪退），不是原版的；§1.4 的 `didAddSubview` 是系统回调、不是定时器，与 073 有本质区别，不构成反对证据。
2. **藏与收高度必须配对——这是原版支持 REV9 的证据，不是反对。** fkj Hook 5（`Tweak.xm` L323 + L331）是原版“藏 + 高度归零配对”的唯一已证实实现；REV8“只藏不收”正是违反这一模式，REV9 纠正了它。
3. **开关门控无原版先例。** 设计文档 054 证明原版自己的 36 个 Purify 开关“消费者读取：全工程 0 处”“无 key 级对应”，证据等级 CANDIDATE——原版的开关-钩子映射本身就是未证实的。REV9 §1.3 的开关门控判定同样没有原版先例可循，只能靠真机验收。
4. **Enhancer 的 SVGA 案例提醒“条件拦截”而非“一刀切”。** 材料文档 §3.6：Enhancer 的 SVGA 三条加了聊天 VC 判定（响应链含 `BDMessageViewController` 或 `PrivateChatViewController` 才拦），与 fkj“拦截即直接 return”不同。类比到 REV9：§1.2 禁止“按类名一刀切”（普通用户 cell 也是 `UITableViewCell`）、§1.7 禁止“藏掉所有 `BDPagView`”，与这一原版教训一致——REV9 任务书的这两条禁令有原版背书。

## 7. 结论与建议

### 7.1 三条根因“原版怎么说”（一句话一条）

1. **白块：** 原版的正解是数据层不建行（fkj Hook 4/7）+ 高度方法注册位点（`p_topHeight` / `p_baseHeaderHeight` / `vipCardHeight` 等），从未用 frame 改写收过高度；REV9 §1.2/§1.3/§1.5 方向与原版一致，§1.1 的 frame 改写是原版没有的新发明。
2. **闪现：** 原版靠数据入口拦截（每个构造/刷新入口都过滤，运行日志 210 行 `setAllSessions:` 过滤为证）让卡根本不建；REV9 §1.4“创建时即藏”是弱化版止血带，等价解在 §1.9 + 漏掉的 M-1。
3. **爱心：** 原版无已证实的处理（只有 `HeIsNoHeartProgressEnabled` 开关 key 与 soulmate hook 位点，无实现、无日志）；REV9 §1.7 是全新打法，无原版支持也无原版反对。

### 7.2 REV9 有没有走偏？

**没有走偏。** 10 条里 9 条与原版方向一致或无冲突；§1.9 与 fkj 逐项一致（§4 表）。唯一的方法论偏离是 §1.1 的 frame 改写（原版零先例），但它针对的是 7.50.3 特有的三层嵌套表结构，原版从未面对过该结构，无原版解法可抄——属于“新问题的新打法”，不是“有原版解法却不用”。

### 7.3 是否建议改任务书？

**不改已在执行的 REV9 任务书（TanTa commit `ad11f4d8`）。** 理由三条：① REV9 已在 Minis 执行中，中途改书风险大于收益；② 漏掉的 6 个杠杆全部需要先探 7.50.3 方法存在性，探完才能写进任务书，现在改等于让 Minis 猜；③ REV9 的 §1.4/§1.5 已能先止血，漏掉的杠杆是“更优解”不是“唯一解”。

### 7.4 REV10 清单（按优先级，本报告的发现直接进 REV10 任务书 §0）

1. 探 `BDSessionViewController setAllSessions:` 在 7.50.3 是否存在；存在则过滤推荐卡会话（M-1，聊天卡数据层收尾）。
2. 探 `BDMineHeaderView3 vipCardHeight`（类方法 + 实例方法）与 `updateVipCardHidden:` 是否存在；存在则以它们为我的页 VIP 卡杠杆，替代/补充 §1.5 的 frame 收缩（M-2）。
3. 我的页验收细化：点名 `collectionView:layout:sizeForItemAtIndexPath:` 返回 0 为 8 个服务 cell 的首选杠杆（M-3）。
4. 探 `BDNearbyTopFixView p_shouldDisplayCallModule` / `p_shouldShowCallModule` 是否存在；存在则以布尔门控替代藏 cell（M-4）。
5. 探 `BDSessionCallLiveHeader preferredHeight` / `p_contentHeight` 是否存在，作为 §1.3 失败后的第二杠杆（M-5）。
6. 探 `BDSuperCallBannerView4 showNsnofyView` 是否存在；存在则拦截展示入口（M-6）。
7. 探 soulmate 状态层方法（`GJIMSessionService setSoulmate_enable:…` / `UserBasic soulmate_enable` 等）在 7.50.3 是否存在，作为爱心 §1.7 失败后的备选路线（§3）。
8. 流程：REV10 任务书动笔前先完成本报告式对照并写进 §0（Arue 2026-12-08 00:16 立规）。

## 附录：证据索引（文件 + 行号速查）

- fkj `Tweak.xm`：Hook 4（L296–313）、Hook 5（L323、L331）、Hook 6（L347）、Hook 7（L356–401，helper L360、过滤 L364–389、钩点 L393–400）。
- `HushPurify.m`：`BDMineHeaderView2` L109、`BDMineViewController2` L112–113、`BDNewNavigationTitleViewTagView` L119–121、`BDPrivateChatSetingController heartSwitchClick:` L128 / `viewDidAppear:` L129、`BDSessionCallRequest requestUrl` L137、`BDSessionListHeader1` L139–144、`BDSuperCallCardCell` L155；origImp=0 共 11 条（含 `UITableView setDelegate:` / `setDataSource:` L254–255）。
- `HushNearby.m`：`cellHeight` L17/L55/L59（origImp 0）、`insertBigMap…` L21、`setAdmsArray:` L22、`setOriginUserAdsArray:` L23、`synchronizeTopHeaderWithHeight:` L44、`tableView:heightForRowAtIndexPath:` L46/L66、`p_topHeight` L64、`tableView:numberOfRowsInSection:` L67。
- `HushUnlock.m`：`is_filter_ads` L23。
- `hooks_final.json`（619 条）：`BDSessionListHeader1` 6 条、`BDNearbyTopFixView` 6 条、`BDSessionViewController setAllSessions:` 1 条（imp `0x13df80`）、`BDSessionCallRequest requestUrl` 1 条、`BDChatHeartSoulmateCell` 1 条、`heartSwitchClick:` 2 条、`setSoulmate_enable:` 2 条、`is_filter_ads` 2 条；`BDPagView` / `BDSuperCallBannerView4` / `BDMineVipPurchasePrivilegeCardView` / `BDSessionCallLiveHeader` / `BDSessionCallLiveCardView` / `BDMineHeaderView3` / `BDNearbyTopFixAtTheMomentView_V2` 均为 0 条。
- `enh-hooks.json`（498 条）：`BDMineHeaderView3` 5 条、`BDSessionCallLiveHeader` 6 条、`BDSessionListHeader1` 6 条、`BDNearbyTopFixView` 6 条、`BDMineViewController2` 3 条、`BDNearbyDataAdapter` 3 条、`BDNearbyMakeFriendsSubPageManager` 6 条、`BDSuperCallBannerView4 showNsnofyView` 1 条、`BDChatHeartSoulmateCell` 1 条、`BDPrivateChatSetingController` 2 条、`BDVIPPrivilegeConfigModel is_global_view_secretly` 1 条；`BDPagView` / `BDSessionCallLiveCardView` / `BDMineVipPurchasePrivilegeCardView` / `BDSessionCallRequest` / `is_filter_ads` 均为 0 条。
- `enhancer-key-materials.md`：key 全表 L129（`HeIsNoHeartProgressEnabled` / `HeIsNoCallHeaderEnabled` / `HeIsNoSuperCallBannerEnabled` / `HeIsRemoveMine*` / `HeIsEmptyAdCell`）、`BDMineHeaderView3` L247–249、`p_shouldDisplayCallModule` / `p_shouldShowCallModule` L324–325、`heartSwitchClick:` L361、`p_contentHeight` / `preferredHeight` L384–386、`BDSuperCallBannerView4 showNsnofyView` L404、soulmate 组 L485–487 / L494 / L582–584、§3.6（开屏 `isNeedShowSplashAd → NO` 与 SVGA 三条 DIRECT，L778–793）。
- `orig-log/hooo`：身边逐行日志 L19 起；`[FanPai] 过滤 source=60 → result=58/59` L16 起；`[Purify] 移除推荐入口卡` L6548 / L6557、`setAllSessions: 过滤 1 项推荐卡` L6549 / L6558、`跳过插入推荐会话` L6553 / L6559；`soulmate` / `heart`（除看门狗 `checkConnectOrHeart` 外）/ `BDPagView` / `is_filter_ads` / `BDMine` / `SessionListHeader` / `TopFix` / `cellHeight` 零命中。
- `exchange-results/task-048-054-design.md`：36 开关表 L26–56（`purify_call_header` L39、`purify_session_card` L40、`switch_purify_mine_page` L54、`purify_mine_vip` L55）、合同表 `BDSessionListHeader1` L201–205、`BDMineViewController2` L173–174、`BDPrivateChatSetingController heartSwitchClick:` L189；§0：Purify 11 条 origImp=0，开关“消费者读取 0 处、无 key 级对应”、证据等级 CANDIDATE。
- REV8 证据：`rev8-test-analysis.md` §0.1/§3/§6；`BHOverlay-00c6efb5.log` REV8 段（1436–1804 行）；REV9 任务书 `task-074-datasource-remove-ads-rev9-taskbook.md`（TanTa commit `ad11f4d8`）。
