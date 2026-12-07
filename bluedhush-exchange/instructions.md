# 任务 074 REV3 · REV2 三个残留缺陷修复

- task_id: 074 REV3 · build tag `074R3-20261207`
- 基线：Ai-TuTu 提交 `3d22a2b9`（074 REV2，BHOverlay.m 2310 行，BHRemove.m 201 行，BHRemoveDelegatePatch.m 150 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev3.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV2

## §0 为什么再返工（父侧代码核查结论，REV2 成品不交付）

REV2 成品已下到本地验过（deb 49,756 B / dylib 175,668 B，SHA 与结果一致，tag 074R2-20261207 在，二进制里 `delegate patched`、`noteSkipped` 都在，reloadData 为 0，deb 内 dylib 与单拎的一致）。代码核查确认 REV2 的修法 2、4 做对了，但还剩三个缺陷，其中③大概率会在验收里直接撞上，所以不交付、直接返工：

1. **子类实例的原实现丢了（无声的）**：防递归的 skip 是对的，但 `BHOrigIMP([self class], _cmd)` 只按运行时类名查。delegate 是已 patch 类的子类时，`BHPatchClass` 跳过、不在子类名下存 orig，运行时查不到 → `o = NULL`，宿主原来的 delegate 方法就悄悄不执行了；高度回退到 `tv.rowHeight`、尺寸回退到 `CGSizeMake(1,1)`、willDisplay 丢了宿主的副作用。更糟的是 `class_getInstanceMethod` 拿的是继承来的方法，`method_setImplementation` 改的是**定义方基类**的方法表——给子类 patch 会把基类的实现改掉，影响所有兄弟子类。只在每个 delegate 类自己实现这些方法时才没事，宿主的类层级从这边看不到，不能赌。
2. **单开关关闭恢复不了（死代码）**：`isTargetIndexPath` 里 L195–198 的“缓存命中后再确认开关”与 L186 查的是同一个组合条件，两个开关都关时 L186 早就返回了，只开一个时条件永远为假——这段复核永远跑不到。而且 `gBHTargetRows` 只存 `"section/row"` 字符串，不带类名/开关信息，逐行查开关根本没法做。后果：只关 `no_dating_banner`、留着 `no_carousel` 时，已缓存的交友行照样高度 0，只有两个开关全关才恢复。
3. **下拉刷新后缓存变脏（最可能撞上）**：indexPath 缓存从不在数据重载时清。身边下拉刷新、翻页后，同一个 indexPath 换了内容（原来是目标行，现在是正常行），`heightForRow` 照样按缓存返回 0；willDisplay 里非目标分支只恢复 `hidden = NO`，不把脏条目从缓存里剔掉——错的那行一直塌着，直到重启 App 或两个开关全关。验收里“身边下拉刷新 3 次”就是直接测这个，撞上的概率很大。

REV2 做对了的保留：orig 按类存、防子类递归的 skip 思路、补充视图只藏自己、首屏有界重查（计数闸 + 滚动中不触发）、reload 全删、非目标恢复 hidden、日志走 BHLog、没编方法名。

## §1 任务

### 1.1 orig 按定义方类存，子类实例也要能调到原实现

- patch 落点改为**定义方类**：先找到真正定义该方法的类（沿 superclass 链找，或用 `class_addMethod` 把实现先加到目标类上再替换），不许只改继承来的 Method 而动到基类方法表。
- orig 查找改为沿 superclass 链走：`BHOrigIMP([self class], _cmd)` 查不到时，往父类继续查，直到找到定义方存的那份；查不到再回退（写清回退值是什么）。
- 子类继承已 patch 父类时仍不许重复 patch、不许递归（REV2 的 skip 思路保留），但跳过后子类实例运行时必须能调到正确的原实现，不能是 NULL。

### 1.2 缓存逐行带开关信息，单开关关闭也要恢复

- `gBHTargetRows` 里每条 indexPath 必须同时记下它属于哪个开关（`no_dating_banner` 还是 `no_carousel`，或记目标类别）。
- 高度/size 方法里查**该行自己的开关**：关了就走原实现，不查缓存、不返回 0。
- 删掉 L195–198 那段永远跑不到的复核（或改成真正能跑到的逻辑，写清）。

### 1.3 缓存命中错位时要自我清理

- willDisplay 里：某 indexPath 在缓存里、但当前 cell **不是**目标类时，把该 indexPath 从缓存里剔除（脏条目自我清理），并对该容器做一次有界重查（走 1.4 的触发器，滚动中不触发、每容器每轮最多一次），让错塌的行恢复高度。
- 数据重载（reloadData / 下拉刷新）后缓存里旧的 indexPath 全部作废或按 1.3 的办法逐行清理——选一种，写清为什么不会把还没展示的目标行误清。

### 1.4 首屏重查触发器补一个缺口（REV2 遗留的小问题）

- REV2 的触发器在滚动中会把“那一次”白白消耗掉（先更新了 `gBHLastCount` 才查滚动状态），导致首屏塌不掉要等下一个新目标。改成：滚动中**不更新**计数、不消耗触发机会，等不滚动了再触发。

### 1.5 其余不变

- delegate swizzle 方向不变；收窄条件（delegate 类名含 BDNearby/BDSession/BDMine/BDChat）不变；18 类目标与开关归属不变。
- 补充视图只藏自己、不进缓存，保留；非目标 cell 恢复 `hidden = NO` 保留；BHRemove 日志继续走 BHLog。
- 072 代码不动；不碰 frame、不调 reloadData、不调 performBatchUpdates/beginUpdates 循环。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体。
- 深圳入口、我的页蓝卡、呼唤 + 超级曝光仍未定位，等 Arue 用新版在对应状态三击取 dump，不许猜。

## §2 验收（只看真机行为）

- 2.1 `BHOverlay.log` 里必须出现 `[BHRemove] removed <类名>` 行；零条即失败。
- 2.2 三页目标消失且**无留白，包括首屏第一帧**（若仍有首帧原高，写明，不要报通过）。
- 2.3 聊天页列表**不许整页塌没**（会话行必须都在，只去呼唤/直播精选块）。
- 2.4 身边下拉刷新 3 次：目标不闪回，**正常行也不许消失**（缺陷 3 的回归项）。
- 2.5 只关 `no_dating_banner`（留着 `no_carousel`），重进页面（**不重启 App**），交友类目标恢复出现；反过来只关 `no_carousel` 也一样。
- 2.6 正常行内容不消失；日志里无无界循环。
- 2.7 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.8 build tag `074R3-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m / BHRemoveDelegatePatch.m 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：orig 现在按什么存、子类实例怎么调到原实现；缓存每行怎么带开关；脏条目怎么自我清理；首屏触发器滚动中还消不消耗。
- 未闭合项清单（如实写哪些目标仍未定位、为什么）。
