# 任务 074 REV2 · REV1 四个缺陷修复

- task_id: 074 REV2 · build tag `074R2-20261207`
- 基线：Ai-TuTu 提交 `33e0188a`（074 REV1，BHOverlay.m 2310 行，BHRemove.m 182 行，BHRemoveDelegatePatch.m 146 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev2.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV1

## §0 为什么再返工（父侧代码核查结论，REV1 成品不交付）

REV1 的成品已下到本地验过（deb 48,936 B / dylib 175,596 B，SHA 与结果一致，tag 074R1-20261207 在），但代码核查发现四个缺陷，REV1 装上大概率会出事，所以不交付、直接返工：

1. **全局 orig_* 跨类共用，有栈溢出风险**：`orig_table_willDisplay` 等 5 个原实现指针是文件级全局，每调一次 `BHPatchDelegateObject` 就覆盖一次。身边和我的若是两个不同 delegate 类，后 patches 会盖掉先 patches 的原实现，第一个类调到错的原实现；更糟的是若 B 类继承已 patch 的 A 类，`class_getInstanceMethod(B, sel)` 拿到的是已换过的 `bh_*`，再 `method_setImplementation` 一次，`orig_*` 就等于 `bh_*` 自身 → `bh_*` 调 `orig_*` 等于调自己 → **无限递归 → 栈溢出**。073 那次闪退就是栈溢出，宿主对失控递归很敏感，这个必须先修。
2. **关开关恢复不了已缓存的行**：`bh_table_heightRow` / `bh_coll_sizeItem` 里完全不查开关，`gBHTargetRows` / `gBHTargetContainers` 也从不清。Arue 把 `no_dating_banner` / `no_carousel` 关掉后，已缓存的目标行照样返回高度 0 / CGSizeZero，白行一直留到重启 App。
3. **补充视图会拖垮整个容器**：`handleView:`（补充视图/头视图分支）把**整个容器**标成目标，`isTargetIndexPath` 随后对该容器里**每一个** indexPath 都返回 YES。聊天页的 `BDSessionCallLiveHeader` 就是补充视图头——它一出现，整个聊天列表的 cell 尺寸全变 0，整页内容塌没，不是只去头。
4. **首屏第一帧塌不掉且无补救**：高度查询先于 willDisplay，首屏第一次展示时缓存还是空的，目标行按原高度渲染；代码里没有任何触发器让高度重查（没 reload、没 beginUpdates、没 setNeedsLayout），已展示的行只在宿主自己重查高度时（滚动、reload、旋转）才塌。REV1 结果 §3 承认了这一点，但没给机制。

REV1 做对了的保留：删了错钩子、delegate swizzle 方向对、reload 全删、非目标恢复 hidden、日志走 BHLog、没编方法名。

## §1 任务

### 1.1 orig 必须按类存，不许全局共用（头号修法）

- 5 个 `orig_*` 全局指针删掉，改按类存原实现（例如 NSMapTable 类 → IMP，或 associated object 挂在 delegate 类上）。
- 同一个类只 patch 一次；若 `class_getInstanceMethod` 拿到的已经是 `bh_*` 自身（子类继承已 patch 的父类），**不许再 patch**，直接跳过并记日志。
- 不许用 `method_exchangeImplementations` 绕过去，除非能证明每类只换一次且无递归。

### 1.2 补充视图只记自己的 indexPath，不许标整个容器

- 删 `gBHTargetContainers` 整容器标记。补充视图命中时只缓存它自己的 (容器, elementKind, indexPath)。
- `isTargetIndexPath` 只对缓存里的 (容器, indexPath) 对返回 YES，其余一律走原实现。

### 1.3 高度/size 方法里也要查开关，缓存要能清

- `bh_table_heightRow` / `bh_coll_sizeItem` 先查开关：对应开关关了，立即走原实现（返回原高度/尺寸）。
- 开关状态变化时，已缓存的目标行必须恢复：要么清 `gBHTargetRows` 里相关条目，要么高度方法里查开关后直接返回原值（选一种，写清）。

### 1.4 首屏第一帧要有一次有界的重查触发

- 首次缓存进目标行后，对该容器做**一次**有界重查（例如一次 `beginUpdates/endUpdates`，或一次 `setNeedsLayout`），且只在非滚动状态、每个容器每轮数据最多一次，绝不由 willDisplay 反复触发、绝不 reloadData。
- 若实在找不到安全的触发方式，如实写“首屏保留原高度、滚动后才塌”，不要报“已解决”。

### 1.5 其余不变

- delegate swizzle 方向不变；收窄条件（delegate 类名含 BDNearby/BDSession/BDMine/BDChat）不变；18 类目标与开关归属不变。
- 非目标 cell 恢复 `hidden = NO` 保留；BHRemove 日志继续走 BHLog。
- 072 代码不动；不碰 frame、不调 reloadData、不调 performBatchUpdates/beginUpdates 循环。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体。
- 深圳入口、我的页蓝卡、呼唤 + 超级曝光仍未定位，等 Arue 用新版在对应状态三击取 dump，不许猜。

## §2 验收（只看真机行为）

- 2.1 `BHOverlay.log` 里必须出现 `[BHRemove] removed <类名>` 行；零条即失败。
- 2.2 三页目标消失且**无留白，包括首屏第一帧**（若 1.4 未做成，写明首屏留白，不要报通过）。
- 2.3 聊天页列表**不许整页塌没**（缺陷 3 的回归项：会话行必须都在，只去呼唤/直播精选块）。
- 2.4 身边下拉刷新 3 次不闪回；我的页大力上下滑 10 次不白屏、不闪退；三页来回切 5 次不闪。
- 2.5 关掉 `no_dating_banner` / `no_carousel` 后重进页面（**不重启 App**），目标恢复出现。
- 2.6 正常行内容不消失；日志里无无界循环。
- 2.7 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.8 build tag `074R2-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m / BHRemoveDelegatePatch.m 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：orig 现在按什么存、怎么防子类递归；补充视图现在记什么；开关关闭后缓存怎么恢复；首屏重查触发器是什么、为什么不会循环。
- 未闭合项清单（如实写哪些目标仍未定位、为什么）。
