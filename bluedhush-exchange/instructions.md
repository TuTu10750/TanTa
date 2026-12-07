# 任务 074 REV5 · header 收缩查表 bug 修复 + 遍历节流补漏

- task_id: 074 REV5 · build tag `074R5-20261207`
- 基线：Ai-TuTu 提交 `7ac78586`（074 REV4，BHOverlay.m 2311 行，BHRemove.m 314 行，BHRemoveDelegatePatch.m 187 行，BHRemoveSweep.m 112 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev5.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV4

## §0 为什么再返工（父侧代码核查结论，REV4 成品不交付）

REV4 成品已下到本地验过（deb 52,702 B / dylib 176,932 B，SHA 与结果一致，tag 074R4 在，二进制里 `BHRemoveSweep`、`header shrunk to`、`added missing`、`sweep installed` 都在，reloadData 为 0，deb 内 dylib 一致）。代码核查确认遍历、`class_addMethod` 补实现、新目标、REV3 保留都做对了，但 header 收缩——REV4 的头号修法——**根本开不了火**：

1. **查表 bug（致命）**：`BHOuterTableForContainer` 一见容器是 UITableView 就直接返回容器本身。身边目标 cell 在 `BDNearbyTopFixView` 里的**嵌套** UITableView 中，`markTarget` 传的就是这张嵌套表；函数返回嵌套表，它的 `tableHeaderView` 是 nil（dump 185313 证实嵌套表孩子全是 cell），两个分支都直接返回，什么都没做。真正的外层表（header 是 `BDNearbyHeaderView` 的那张）在 `BDNearbyTopFixView` → `BDNearbyHeaderView` 之上，代码第一行就把这条路掐断了。不修这个，身边白块原样留着。
2. **新高度算错了**：收缩用 `BDNearbyTopFixView` 直接子视图的最大 maxY，但最大那个就是嵌套 UITableView 自己的 frame（y=109，未隐藏）。行塌 0 后嵌套表 frame 不自己缩，maxY 就还是原高——就算查表修好了，高度也缩不下去。必须按**塌掉后的实际内容**算（嵌套表 contentSize / 可见行高之和），不能按嵌套表 frame 算。
3. **bottom=0 会误清**：`BDNearbyTopFixView` 不在 header 子视图里时 `bottom` 保持 0，代码会把 header 高度设成 0。分不清“全藏完了”和“结构不是预期的”，后者不许清 0。
4. **遍历节流会漏 SuperCall 卡**：页面加载一口气加几百个子视图（<0.5 秒），只有第一次触发遍历，卡自己的 `didAddSubview` 事件被节流吃掉；`UIApplicationDidBecomeActive` / `UIWindowDidBecomeKey` 在卡出现时不会开火。卡最多等 20 秒自动关，但“加入即命中”不成立。
5. **小毛病**：`BDSuperCallBannerView4` 没进 `BHGroupForClass`（结果 §1.4 写进去了，实际只在 sweep 里）；深圳位置判定没做页面限定，key window 里任何 x∈(40,120) 的 `BDNewNavigationTitleView` 都会被藏。

REV4 做对了的保留：遍历只改 hidden、不碰布局、深度上限 40；`class_addMethod` 补实现及 NULL orig 回退；新目标类；REV3 三项。

## §1 任务

### 1.1 header 收缩重写（头号修法）

- 查表从 `container.superview` 开始找，**跳过容器本身**，沿 superview 往上走，直到找到一张 `tableHeaderView` 是 `BDNearbyHeaderView` 的 UITableView；找不到就直接返回，什么都不改。
- 新高度按**塌掉后的实际内容**算：嵌套表的 contentSize，或可见行高之和（选一种，写清）。不许用嵌套表 frame 的 maxY。
- `BDNearbyTopFixView` 不在 header 子视图里时直接返回，**不许把高度设成 0**。
- 幂等（1pt 容差）、只在 `isNew` 时调、滚动中返回，三条保留。
- 若嵌套表 frame 本身必须改才能让内容高度落地：只改一次、非滚动、幂等，并写清为什么不会循环（frame 改动本身不触发 `markTarget`）。

### 1.2 遍历节流补漏

- 全量遍历仍 0.5 秒节流，但**新加进来的子视图本身必须立刻检查**：节流拦住全量遍历时，只走该子视图的子树（深度上限 40），命中就藏。这样 SuperCall 卡加入瞬间就被 catches 住，不用等下一轮全量遍历。
- 不许加重复定时器。若要补一次延迟的全量遍历，只许一次（单次 dispatch，0.5 秒窗口后），不许循环。

### 1.3 `BDSuperCallBannerView4` 进 `BHGroupForClass`

- 把它和 `BDSuperCallBannerPhotoCell` 按 `no_dating_banner` 归属加进 `BHGroupForClass`（主杀法仍是遍历，这只是让目标表完整）。

### 1.4 深圳判定加页面限定

- 位置判定保留（40 < x < 120），再加一条：该 `BDNewNavigationTitleView` 必须在 `BDNewNavigationView` 的祖先链里（或当前可见导航栏里）。其他页面同类标题不许动。

### 1.5 其余不变

- REV4 的遍历、`class_addMethod` 补实现、新目标、REV3 三项全部保留。
- 072 代码不动；不调 reloadData；不碰 frame（除 1.1 的 header/嵌套表收缩外）；不调 performBatchUpdates/beginUpdates 循环。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体。
- 同城活动 / 动态子视图本轮仍不做（类名无据，等 Arue 补 dump，不许猜）。

## §2 验收（只看真机行为）

- 2.1 `BHOverlay.log` 里必须出现 `[BHRemove] removed <类名>` 行，覆盖：身边 2 类、我的 8 类 + `BDMineVipPurchasePrivilegeCardView`、聊天 `BDSessionCallLiveCardView` / `BDSessionCallLiveHeader` / `BDSessionCallLiveItemCell`、`BDSuperCallBannerView4`、`BDNearbyTopFixAtTheMomentView_V2`；零条即失败。
- 2.2 身边顶部白块消失（header 已缩，日志里应有 `header shrunk to` 行），下拉刷新 3 次后仍无白块；正常行不消失。
- 2.3 聊天页顶部两张卡消失；推广卡出现时**立刻**消失（不等它 20 秒自己关）。
- 2.4 我的页 VIP 购买卡消失；其余 8 类仍消失。
- 2.5 导航栏「深圳」入口消失，该页不可达；「交友」入口还在。
- 2.6 只关 `no_dating_banner`（留 `no_carousel`）重进页面（不重启 App），交友类目标恢复、轮播类仍去；反之也一样。
- 2.7 我的页大力上下滑 10 次不白屏不闪退；三页来回切 5 次不闪。
- 2.8 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.9 build tag `074R5-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m / BHRemoveDelegatePatch.m / BHRemoveSweep.m 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：查表现在从哪开始、走到哪停；新高度到底按什么算的、为什么不是嵌套表 frame；节流时新加子视图怎么立刻检查；深圳判定加了什么限定。
- 未闭合项清单（如实写哪些目标仍未定位、为什么；同城活动子视图写明等 dump）。
