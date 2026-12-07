# 任务 074 · 去广改走数据源（073 路线 B 翻车重做）

- task_id: 074 · build tag `074-20261207`
- 基线：Ai-TuTu 提交 `ea548198`（073，BHOverlay.m 2310 行，BHRemove.m 138 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 073

## §0 事故复盘（073 为什么翻车，真机证据说了算）

073 用的路线 B（0.6 秒全树扫描 + 藏视图 + frame 归零 + 强行重排）在真机上全线失败：

- **目标藏住了，位置还在**：身边页新 dump（`BHViewDump-20261207-171647.txt`，2737 行）证实五个目标 hidden=1（`BDNearbyTopFixCallTableViewCell` L1838、`BDNearbySceneMatchingTableViewCell` L1939、三个 `BDNearbySceneMatchingItemView` L1942/1952/1962、`Blued.BDNearbyTopFixNowView` L1992、`BDNearbyTopFixAtTheMomentView_V2` L2016），但行高没塌——身边顶部、聊天顶部、我的页全是空白/白洞。行高和 cell frame 是表/集合视图按数据源说了算，藏 cell 动不了行高。
- **闪**：身边下拉刷新后等你聊天行又回来了（宿主一刷新就重建，扫描器 0.6 秒后又藏，来回拉锯）；聊天页会话行发虚重影——复用的 cell 被归零 frame 后污染了别的行。
- **闪退**：崩溃报告 `Blued-2026-12-07-171708.ips`：Blued 7.50.3，EXC_BAD_ACCESS / SIGSEGV，KERN_PROTECTION_FAILURE，地址 0x16ce93ff0 落在 Stack Guard 区——**栈溢出**。触发线程主线程，栈底 `__NSFireTimer`，往上同一循环重复 6 次（`UICollectionView setContentOffset:` → 宿主代码 → `_notifyDidScroll` → `setContentOffset:`），顶上死在通知派发。崩溃栈 51 个线程里 BluedHush.dylib 的帧是 0 个——循环跑的全是宿主代码，但触发条件是我们造的：滚动中的我的页（UICollectionView）上每 0.6 秒 `performBatchUpdates` + 归零 cell frame，布局被改乱后 contentOffset/contentSize 不一致，UIKit 钳制 contentOffset → 触发 didScroll → 宿主又设回去 → 无限重入直至撞栈。视频里也是先垮（白洞 → 整页空白）再闪退。
- **日志 0 行**：BHRemove 只走 NSLog，不进 BHOverlay.log——这轮日志里 BHRemove 相关 0 行，根本没法从 Arue 发来的文件验证去没去。
- **072 没退化**：073 段 watchdog 零次 `panel lost`，面板、三击取证都正常。

结论：**废掉路线 B，不要再跟 UIKit 抢布局所有权。改走路线 A（数据源）。**

## §1 任务

### 1.1 删掉路线 B（全删，不留尾巴）

- 删 0.6 秒全树扫描定时器。
- 删 hide + frame 归零 + `beginUpdates/endUpdates` + `performBatchUpdates` + `setNeedsLayout/layoutIfNeeded` 这套。
- 删掉 BHRemove.m 头注释里那句“hook 每个目标类的 initWithFrame/awakeFromNib”——根本没实现，别留假话。

### 1.2 改走路线 A：数据源层面让行消失

- 先读 `objc_meta.txt`，定位三页表/集合视图的数据源方法（`numberOfRows` / `numberOfSections` / `heightForRow` / `sizeForItemAtIndexPath` 之类，**以 objc_meta 为准，不许猜方法名**；073 曾因 dump 里看不到数据源方法而改走 B，这次必须从 objc_meta 找）。
- hook 数据源：目标行直接不建（行数减数），或高度/尺寸返回 0。行从数据源层面消失，空间才真正塌掉。
- 目标清单同 073（18 类，dump 真实类名）：
  - 身边：`BDNearbySceneMatchingTableViewCell` / `BDNearbySceneMatchingItemView`（前缀匹配）、`BDNearbyTopFixNowView`、`BDNearbyTopFixCallTableViewCell`、`BDNearbyTopFixAtTheMomentView_V2`
  - 聊天：`BDSessionCallLiveHeader` / `BDSessionCallLiveCardView` / `BDSessionCallLiveItemCell`
  - 我的：`BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell`、`BDMineServiceCollectionCell3` / `BDMineWalletCollectionCell3` / `BDOtherServiceCollectionCell` / `BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` / `BDLiveServiceCollectionCell3`、`BDMineVipCarouselCardView` / `BDCarouselView`
- 开关归属不变：身边/聊天/我的服务块挂 `no_dating_banner`，轮播挂 `no_carousel`，深圳入口挂 `no_nearby_ad`（类名未知，见 §1.4）；开关全关 = 目标恢复出现。

### 1.3 实在走不了 A 的目标，退路只有一条

- 只允许在 `willDisplayCell` 时 `hidden = YES`。
- **不碰 frame、不调任何重排、不在滚动中（tracking / dragging / decelerating）碰布局。**
- 复用的 cell 绝不归零 frame——这就是重影行的来源。

### 1.4 未定位项（不许猜，等新证据）

- **「深圳」城市入口**：两份新 dump 全文检索 City / ChoseCity / 深圳 / 城市 0 命中；导航栏「深圳」只是 UILabel/UIButton，没有独立城市类。等 Arue 用 074 打开城市选择器时三击取 dump，再动手。
- **我的页蓝卡**：视频里 51–53 秒那张蓝色 BLUED X 卡，大概率是 073 结果 §2.4 写明「保留」的 VIP 特权卡（`BDMineVipPurchasePrivilegeCardView` 一类），不是漏删的 `BDMineBannerCell`。074 不动它，等 Arue 用 074 在我的页三击取 dump 再确认。
- **呼唤 + 超级曝光**：与「更多服务」同 cell，已随整块处理；若要单拆，等新 dump 看内部层级。

### 1.5 日志与不动项

- BHRemove 日志改走 `BHLog` 写进 `BHOverlay.log`（逐条 `[BHRemove] removed <类名>`），别只 NSLog——这轮 0 行就是教训。
- 072 代码不动：`panelOnScreen`、watchdog 双重确认、三击 0.35 秒仲裁、拖动 1:1 跟手、轨迹。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt` 类型；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体；同一修法最多两轮。
- 保留项不变：`BDMineHeaderView3` 头部、编辑资料 pill、来访红点；`BDMarqueeView` 未确认是广告跑马灯前不动。

## §2 验收（只看真机行为，静态隐藏不算过）

- 2.1 身边三卡 + 等你聊天行消失，**无留白**；下拉刷新 3 次不闪回。
- 2.2 聊天呼唤/直播精选整块消失，无留白、无重影行。
- 2.3 我的服务块/横幅/轮播消失，无白洞；**我的页大力上下滑 10 次不白屏、不闪退**。
- 2.4 身边/聊天/我的来回切页 5 次，不闪、不白屏。
- 2.5 关掉 `no_dating_banner` / `no_carousel`，目标恢复出现。
- 2.6 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.7 `BHOverlay.log` 里能看到 `[BHRemove] removed <类名>` 逐条记录。
- 2.8 build tag `074-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 未闭合项清单（如实写哪些目标仍未定位、为什么）。
