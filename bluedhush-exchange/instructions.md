# 任务 074 REV4 · 第二种杀法 + 身边 header 收缩 + 深圳分页去除

- task_id: 074 REV4 · build tag `074R4-20261207`
- 基线：Ai-TuTu 提交 `80e26b90`（074 REV3，BHOverlay.m 2310 行，BHRemove.m 235 行，BHRemoveDelegatePatch.m 179 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev4.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV3

## §0 背景（REV3 真机结果，2026-12-07 18:52–18:55）

REV3 钩子只开了两页：身边 2 条 removed、我的 8 条，聊天 0 条；purge dirty 全程 0 次。五个残留（证据：TanTa `bluedhush-exchange/dumps/` 里 20261207-185306 至 185523 九份 dump，commit 42371da7）：

1. 身边顶部白块：`BDNearbyTopFixCallTableViewCell` 与 `BDNearbySceneMatchingTableViewCell` 已 hidden=1，但它们在 `BDNearbyHeaderView`（外层 UITableView 的 tableHeaderView）里的嵌套 UITableView 中，行塌 0 后 header 高度没缩，白块还在。
2. 聊天顶上两卡：`BDSessionCallLiveCardView` ×2 是 `BDSessionCallLiveHeader` 的普通 UIView 子视图，不是 cell，delegate willDisplay 永远够不着；`BDSessionCallLiveHeader` 本身也是普通 UIView，根本不是 supplementary view（REV1 轮把它当补充视图是错的）。
3. `BDSessionCallLiveItemCell` 在内层 UICollectionView 里，delegate 已 patch 但 willDisplay 没开火——最可能是 delegate 没实现 `willDisplayCell`，而 REV3 明确「不补空实现」。
4. 我的蓝卡是 `BDMineVipPurchasePrivilegeCardView`（购买卡，「BLUED X 开通会员尊享 36 项特权」），不在 18 个目标里。
5. 推广卡 `BDSuperCallBannerView4`（立即聊天）是悬浮覆盖层（tab 栏控制器直接子视图，20 秒自动关闭），不在任何表里，delegate 钩子看不到。

## §1 任务

### 1.1 身边 header 收缩（头号修法）

- 目标行塌 0 之后，把 `BDNearbyHeaderView` 的高度缩掉（重设 frame / 重新赋值 `tableHeaderView`，选一种，写清）。
- 只做一次、只在非滚动状态；不 reloadData；不碰其他 header。

### 1.2 第二种杀法：key-window 遍历，只藏不碰布局

- 给普通 UIView 目标加一路遍历：从 key window 往下找匹配类，只设 `hidden = YES`。
- **红线（073 的教训，一个都不许碰）**：不碰 frame、不清零、不调 `beginUpdates/endUpdates` / `performBatchUpdates` / `setNeedsLayout` / `layoutIfNeeded`、不在滚动中动布局。
- 触发方式要写清：不能是无尽定时器。建议在页面切换/视图出现后做一次有界检查；`BDSuperCallBannerView4` 是瞬时的（20 秒自动关闭），遍历要在它出现时能 catches 到（例如 window 有新子视图加入时检查，或前台/切页后短时有界检查一次并有明确停止条件）。
- 走这路的目标类：`BDSessionCallLiveCardView`、`BDSessionCallLiveHeader`、`BDMineVipPurchasePrivilegeCardView`、`BDSuperCallBannerView4`（连带 `Blued.BDSuperCallBannerPhotoCell`）、`BDNearbyTopFixAtTheMomentView_V2`（身边「此刻」按钮，普通 UIView，185313:1816，hidden=0）。
- 每个遍历命中都要记一行 `[BHRemove] removed <类名>`（BHLog），和 delegate 路的日志格式一致。

### 1.3 delegate 没实现 willDisplay 的要补

- REV3「不补空实现」的策略改掉：对没实现 `willDisplayCell` 的 delegate，用 `class_addMethod` 补一个实现再 patch，否则 `BDSessionCallLiveItemCell` 永远杀不掉。
- 若 1.2 的遍历法已能兜底杀掉它，也行——但验收 2.1 必须有一条 `BDSessionCallLiveItemCell` 的 removed 日志，两种路子至少一条要开火。

### 1.4 新增目标类

- `BDMineVipPurchasePrivilegeCardView`（我的 VIP 购买卡）
- `BDSuperCallBannerView4`（立即聊天推广卡；连带 `Blued.BDSuperCallBannerPhotoCell`）
- `BDNearbyTopFixAtTheMomentView_V2`（身边「此刻」按钮）
- `BDSessionCallLiveCardView` / `BDSessionCallLiveHeader` / `BDSessionCallLiveItemCell` 已在表里，本轮改走 1.2 / 1.3 的路，不许再只靠 delegate willDisplay。

### 1.5 深圳分页：隐藏并去除（Arue 2026-12-07 19:05 亲口定）

- Arue 说「隐藏并去除该分页，我不需要那个」：把导航栏 `BDNewNavigationView` 里的第二个 `BDNewNavigationTitleView`（x=69.0，「深圳」）藏掉。
- 城市选择器页（`BDActivityCurrentCityView` / `BDActivityLoctionCell`）只能从这个入口进，入口藏掉后该页即不可达；若还能左滑/手势进该页，一并处理掉并写清。
- **不许动第一个 `BDNewNavigationTitleView`（x=9.0，「交友」）。**

### 1.6 同城活动 / 动态子视图：本轮不做，不许猜

- 录屏里身边页另有个「同城活动」子视图（三张卡 + 同城动态列表），9 份 dump 全是交友列表页，没覆盖它，类名无据。
- 本轮不许编类名、不许猜。等 Arue 在那个子视图上三击补 dump，下一轮再做。

### 1.7 其余不变

- REV3 的三项修法保留：orig 按定义方类存 + 沿父类链查；缓存逐行带开关 mask；willDisplay 错位时自我清理 + 有界重查（滚动中不消耗）。
- 072 代码不动；不调 reloadData；不碰 frame（除 1.1 的 header 收缩外）；不调 performBatchUpdates/beginUpdates 循环。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体。

## §2 验收（只看真机行为）

- 2.1 `BHOverlay.log` 里必须出现 `[BHRemove] removed <类名>` 行，覆盖：身边 2 类、我的 8 类 + `BDMineVipPurchasePrivilegeCardView`、聊天 `BDSessionCallLiveCardView` / `BDSessionCallLiveHeader` / `BDSessionCallLiveItemCell`、`BDSuperCallBannerView4`、`BDNearbyTopFixAtTheMomentView_V2`；零条即失败。
- 2.2 身边顶部白块消失（header 已缩），下拉刷新 3 次后仍无白块；正常行不消失。
- 2.3 聊天页顶部两张卡消失；推广卡出现时消失（等它弹出来再验）。
- 2.4 我的页 VIP 购买卡消失；其余 8 类仍消失。
- 2.5 导航栏「深圳」入口消失，该页不可达；「交友」入口还在。
- 2.6 只关 `no_dating_banner`（留 `no_carousel`）重进页面（不重启 App），交友类目标恢复、轮播类仍去；反之也一样。
- 2.7 我的页大力上下滑 10 次不白屏不闪退；三页来回切 5 次不闪。
- 2.8 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.9 build tag `074R4-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m / BHRemoveDelegatePatch.m 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：header 怎么缩的、为什么不会循环；遍历法什么时候触发、什么时候停、为什么不会在滚动中动布局；深圳入口怎么藏的、该页怎么确认不可达；哪个 delegate 是补了实现才开火的。
- 未闭合项清单（如实写哪些目标仍未定位、为什么；同城活动子视图写明等 dump）。
