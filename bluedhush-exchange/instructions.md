# 任务 074 REV6 · 干净去除：去位置不去显示 + 首帧不闪 + 粉色心形

- task_id: 074 REV6 · build tag `074R6-20261207`
- 基线：Ai-TuTu 提交 `8c66f29c`（074 REV5）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev6.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV5

## §0 为什么再返工（REV5 真机证据，2026-12-07 20:30–20:32）

REV5 机制全开火了（日志 16 条 removed，全目标命中除 SuperCall 未出现；header 缩到 186.0；无 watchdog、无崩溃），但 Arue 的抱怨全部属实，根因就一个：**藏住了，位置没收回来**。证据（日志 BHOverlay-d898a4c5.log、5 份 dump BHViewDump-20261207-203036/-203048/-203100/-203107/-203147、101 秒录屏；dump 已推 TanTa dumps/）：

1. 身边 header 缩到 186pt 就到底（日志两行 `header shrunk to 186.0`），录屏里回到顶部仍有约 225pt 白块。186 = 109（`BDNearbyTopFixView` 里 0–109pt 完全空的顶带，嵌套表从 y=109 起步，是 TopFixView 唯一直接孩子）+ 约 77（表内容，主要是 `BDTabSwitchView` 那一节）。另有 3 个空 plain `UITableViewCell`（通用类名）没塌。
2. 聊天两卡：`BDSessionCallLiveHeader` hidden=1，但两个 `BDSessionCallLiveCardView` 孩子 5 秒后 dump 里又是 hidden=0——宿主重建/复位了 hidden，遍历按类名去重后不再重复藏。聊天列表顶部白块约 208pt，滚动后才塌。
3. 我的 VIP 卡：日志证明切页同一秒就藏了（20:31:10，第一次滑动在 20:31:11），但首帧先画出来，视觉上要到下一次重绘/滑动才不见；且藏完后我的页下方整页是空的（格子没了、位置还在）。
4. 深圳：藏住了，但冷启动闪约 5 秒（2–4 秒可见，约 5 秒消失；日志 removed 在 20:30:20，安装在 20:30:18）。
5. 新目标：聊天窗口粉色心形（见 §4）。
6. SuperCall：104 秒测试里一次没出现，无法验证；同城活动/动态：仍无 dump。

旧料结论（已清查封存资料）：原版去广是数据层去除，不是视图层隐藏——数据源过滤、高度方法归零、setter 吞数据、展示入口拦截、宿主自带开关 `is_filter_ads`；起步源码 fkj 自己就是藏视图配高度归零（`setBannerContainerView:` hidden=YES + `setBannerContainerViewHeightCons:` constant=0）。REV6 按这个方向改。

本轮总验收标准：**切到任何一页，第一帧就看不到任何目标，也看不到它们留下的空白；回到顶部没有白块；不滑动也干净。** 像那个地方本来就是那样的。

## §1 身边 header 真清零（目标：header 收到只剩切换栏一节，约 77pt；顶部白块≈0）

- 1.1 把 0–109pt 空顶带折掉：嵌套表 frame 的 y 从 109 改到 0（或等效做法），TopFixView 只剩实际内容。只改一次、非滚动、幂等，写清为什么不会循环。
- 1.2 3 个空 plain `UITableViewCell` 高度归零：它们是通用类名，不许按类杀——按 indexPath/位置或空内容判定，在 delegate 高度方法里返回 0。`BDTabSwitchView`（距离/在线切换）**必须保留**，不许动。
- 1.3 保留 REV5 的收缩（contentSize 算法、TopFixView 缺失不许清 0、contentH ≤ 1.0 返回）。
- 1.4 数据层（fkj Hook 4/7 移植，先验后钩）：`BDNearbyDataAdapter insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` 把 originalAd/adBanner 传 nil；`setAdmsArray:` / `setOriginUserAdsArray:` 空实现；`BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 之后从 listDataSources 删 `BDNearbyInsertFloor` 与 `SearchUsersData` 且 `is_ads != 0` 的条目。**先验后钩**：运行时 `class_getInstanceMethod` / `respondsToSelector` 核对每个方法在 7.50.3 里存在才钩；不存在的跳过并在结果里逐条写明“不存在，未钩”；**不许编方法名**。这三组名字是 5.19.4 时代的，7.50.3 未必还在。

## §2 聊天卡藏住且粘住 + header 高度归零

- 2.1 去重只去重**日志**，不去重动作：每次遍历/inspect 都要把目标视图的 hidden 重新设成 YES，哪怕这个类已经记过 removed（宿主会复位 hidden，dump 203048 已证实）。
- 2.2 `BDSessionCallLiveCardView` 自身 hidden 必须为 1，不许只靠父级 header 藏。
- 2.3 聊天 header 高度归零：旧料里 `BDSessionListHeader1` 有 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:` / `p_updateHeaderHeight`（宿主按数据算头高）。先验存在性，存在就钩高度方法在内容全清时返回 0；不存在就用 delegate 高度路 + 容器高度归零。结果里写明走的哪条。

## §3 首帧闪现（全页通用，头号修法）

- 3.1 安装时立即全量遍历一次（`[BHRemoveSweep sweepNow]` 在 install 里直接调，不只靠 didAddSubview/activate 通知）。深圳冷启动闪 5 秒、切页闪现，都是安装/切页后第一轮遍历来得太晚。
- 3.2 比 willDisplay 更早的介入：目标行在 `cellForRowAtIndexPath:` 里就先 hidden（不要等 willDisplay）；estimated 高度方法（`estimatedHeightForRowAtIndexPath:` / `estimatedHeightForHeaderInSection:`，delegate 有就用、没有就补实现）对目标行返回 0，让第一帧按塌掉的高度画。
- 3.3 验收用录屏帧查：切页后第 1 帧就不许出现任何目标（见 §9）。

## §4 粉色心形（新目标，两处都去）

- 4.1 主目标：聊天窗口右上角 `BDPagView @378,100`（孩子 `PAGView @0,-234`），聊天窗口根 UIView 的顶层浮层，203100 L530 / 203107 L531 两份 dump 同位置复现。判定必须按父链 + 位置限定，**不许全窗杀 `BDPagView`**（同窗口另有 `BDPagView @382,2.5` 等别的实例）。
- 4.2 输入栏心形按钮：`NewKeyBoard` 内第 4 个按钮 `UIButton @301.5,59`（橙红色心形，点它弹出「对话爱心进度」弹窗）。按图片/动作识别，位置作兜底；一并去掉（入口没了弹窗也就打不开）。结果里写明两处分别是怎么认出来的、去没去掉。
- 4.3 旧料说明：`BDChatHeartSoulmateCell layoutSubviews` / `BDPrivateChatSetingController heartSwitchClick:` 只是原版 hook 登记，原版运行日志里 0 次出现，「对话爱心进度」字串在旧料里不存在——**不许拿这两个当心形依据**，以本次 dump 定位为准。若发现心形由 soulmate 开关（`GJIMSessionService setSoulmate_enable:...`）驱动，上报，不许擅自拨开关。

## §5 我的 VIP 卡 + 我的页空白

- 5.1 卡本身已知（`BDMineVipPurchasePrivilegeCardView`），日志已证明切页同一秒藏了；本轮修的是 §3 首帧闪现（卡不许在任何一帧出现）+ 5.2 的页面空白。
- 5.2 我的页结构先读后写：TanTa dumps/ 里 REV3 测试的 9 份 `BHViewDump-20261207-185xxx.txt`，grep `BDMineServiceCollectionCell3` / `BDMineVipPurchasePrivilegeCardView` 找到我的页那份，读清 8 个服务格 + VIP 卡去掉后是谁在占位置（supplementary 头/尾高度还是 section 高度），再按 §1 同款做法归零。结构读不清时加诊断：我的页进页时把 collection 的 section/supplementary 结构记进 `BHOverlay.log`，结果里上报，**不许猜类名**。
- 5.3 旧料说明：`BDMineVipPurchasePrivilegeCardView` 在全部旧注册表里 0 条 hook；fkj 走的是 `BDPrivilegeService isHavingThePrivilege:` 返回 YES + `LoginData` vip 字段强制 SVIP 的间接路线——那是特权路线，不是去广，不许混进来。

## §6 深圳冷启动闪

- 由 §3.1 安装时立即遍历解决，不另起机制。验收：安装后任何一帧都不许出现「深圳」，「交友」一直在。

## §7 SuperCall / 同城活动

- SuperCall：目标保留；本轮若测试中出现，要求 removed 日志 + 20 秒内一张 dump；没出现就如实写“未出现，未验证”，不许写“已验证”。
- 同城活动/动态子视图：仍无 dump，类名未知，本轮不做，等 Arue 补 dump，不许猜。

## §8 其余不变 + 小修 + 探查

- REV5 的遍历骨架、inspectSubtree、`class_addMethod` 补实现、逐行开关 mask、脏条目清理、有界重查、深圳祖先链限定全部保留。
- 安装日志行文案改成 REV6（REV5 的行还写着 074R3，是旧文案）。
- 072 代码不动；不调 reloadData；不碰 frame（除 §1.1 嵌套表 y 与 header 收缩外）；不调 performBatchUpdates/beginUpdates 循环。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体。
- 探查（只记日志，不改行为）：`BDVIPPrivilegeConfigModel is_filter_ads` 是否存在、当前返回值是什么——原版去广走的就是这个宿主自带开关；本轮只探查上报，不许擅自拨到 YES，下轮再定。

## §9 验收（只看真机行为，录屏帧为准）

- 9.1 身边页回到顶部：白块≈0（列表顶着「距离/在线」标签栏）；`header shrunk to` 应接近切换栏一节的高度（约 77pt 一带），不是 186；下拉刷新 3 次后仍无白块；正常行不消失；`BDTabSwitchView` 还在。
- 9.2 聊天列表切入：顶部白块≈0，不用滑动；两张卡不出现；5 秒后一张 dump 里 `BDSessionCallLiveCardView` 自身 hidden=1。
- 9.3 我的页切入：VIP 蓝卡在任何一帧都不出现；页尾不留大段空白（内容收到的地方页就结束）；8 个服务格仍去掉。
- 9.4 深圳：安装后任何一帧都不出现；「交友」一直在。
- 9.5 聊天窗口：右上角粉色心形没了；输入栏心形按钮没了；点原按钮位置不弹「对话爱心进度」。
- 9.6 SuperCall 出现时立刻消失（没出现就写未验证）；推广卡、我的 VIP 卡、聊天两卡同 9.2/9.3。
- 9.7 只关 `no_dating_banner`（留 `no_carousel`）重进页面（不重启 App），交友类目标恢复、轮播类仍去；反之也一样。
- 9.8 我的页大力上下滑 10 次不白屏不闪退；三页来回切 5 次不闪；面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 9.9 build tag `074R6-20261207`；日志里 `[BHRemove] removed` 覆盖全部目标类（含 `BDPagView` 心形那一处，记清是哪个实例）。

## §10 交付

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：§1.4 每个方法验到存在还是不存在、钩了还是跳过；§2.3 走的哪条高度路；§4 两处心形分别怎么认出、去没去掉；§5.2 我的页空白是谁在占位置、怎么归的零；§8 探查 `is_filter_ads` 的结果。
- 未闭合项清单（如实写哪些目标仍未定位、为什么；同城活动子视图写明等 dump；SuperCall 写明出现与否）。
