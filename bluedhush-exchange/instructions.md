# 任务 074 REV1 · 去广钩子接错类，重定向到 delegate

- task_id: 074 REV1 · build tag `074R1-20261207`
- 基线：Ai-TuTu 提交 `d56b8fc1`（074，BHOverlay.m 2310 行，BHRemove.m 141 行，BHRemoveHooks.xm 42 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev1.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 074

## §0 为什么返工（父侧代码核查结论，074 成品不交付）

074 的成品已下到本地验过（deb 47,628 B / dylib 175,232 B，SHA 与结果一致，tag 074-20261207 在），但代码核查发现钩子接错了地方，**这版装上手机大概率什么都去不掉**，所以不交付、直接返工：

- **钩子接错了类**：`willDisplayCell:forRowAtIndexPath:` 是 `UITableViewDelegate` 的方法——UIKit 发的是 `tableView:willDisplayCell:forRowAtIndexPath:`（3 个参数，第一个是表本身）给表的 **delegate**，从来不会发给 `UITableView` 自己。`BHRemoveHooks.xm` 把 2 参数的 `willDisplayCell:forRowAtIndexPath:` / `willDisplayCell:forItemAtIndexPath:` 钩在 `UITableView` / `UICollectionView` 上，这些 selector 在这两个类上根本不存在，没有任何东西会向它们发这条消息——`handleView:` 永远不会被调用。真机日志里只会有 `installed (74…)` 一行，零条 `[BHRemove] removed`。**二进制里有 074 字串不证明钩子会开火，只有真机日志里的 removed 行能证明。**
- **只 hidden 不塌行高**：行高/尺寸由数据源、delegate、layout 说了算，074 全没碰；藏 cell 不塌行高，`reloadData` 也只是按原数据重算同样的高度——就算钩子开火了，白洞照样在。
- **reloadData 无终止保护**：`handleView:` 每次命中目标都排队一次 reload，排队去重只在一次 CATransaction 内有效；reload 后数据源不变、目标 cell 重新展示、willDisplay 再命中、再 reload——无界循环。
- **复用泄漏**：被藏的目标 cell 被复用到正常行时，`handleView:` 对非目标直接返回、不恢复 `hidden=NO`，正常内容会跟着消失。
- **偏离任务书**：074 任务书 §1.3 退路只允许“willDisplay 藏、不碰 frame、不调任何重排”，074 加的 reloadData 机制是任务书没授权的。

074 做对了两件事，REV1 保留：没编数据源方法名（objc_meta.txt 确实不存在，已核 Ai-TuTu 362 条、TanTa 3,625 条，0 命中）；日志已改走 BHLog。

## §1 任务

### 1.1 钩子改到 delegate 身上（核心修法）

- 删掉钩在 `UITableView` / `UICollectionView` 上的三个 2 参数 willDisplay 方法。
- 改拦截 `-[UITableView setDelegate:]` / `-[UICollectionView setDelegate:]`，在 delegate 被设上去时对该 delegate 对象做运行时方法替换（swizzle），钩它真正的 delegate 方法：
  - `tableView:willDisplayCell:forRowAtIndexPath:`
  - `collectionView:willDisplayCell:forItemAtIndexPath:`
  - `collectionView:willDisplaySupplementaryView:forElementKind:atIndexPath:`
- 只对宿主三页的表/集合视图生效，不要全 App 无差别 swizzle 每一个 delegate；用类名/容器特征收窄（以实际代码为准，写清收窄条件）。
- **行高必须一起解决**：只藏 cell 不塌行高是 074 的死穴。REV1 必须同时处理高度——优先方案：对同一 delegate 的 `tableView:heightForRowAtIndexPath:` / `collectionView:layout:sizeForItemAtIndexPath:` 做 swizzle，目标行返回 0 / CGSizeZero。目标行的判定不许猜：只用 willDisplay 时已确认是目标类的 indexPath 缓存来判定（并写清首屏首次展示时高度查询先于 willDisplay 的时序问题怎么处理——若首屏第一帧塌不掉，写明，不要假装解决了）。
- 若高度方案实在做不到，退路：只藏，不调 reloadData、不碰 frame、不调任何重排，并在结果里如实写“行高未塌、会留白”，不要写“无留白”。

### 1.2 删掉 reloadData 机制

- 删 `BHScheduleReload` / `gBHScheduledReload` / CATransaction 排队这套。任何 reload 都必须有终止条件：同一容器在一次数据变化里最多一次，且绝不由 willDisplay 触发。
- 073 的 `performBatchUpdates` / `beginUpdates` / frame 归零继续禁。

### 1.3 复用泄漏修掉

- willDisplay 里非目标 cell 必须恢复 `hidden = NO`（只动自己藏过的类，不乱动别的属性）。

### 1.4 其余不变

- 目标清单同 074（18 类），开关归属不变（`no_dating_banner` / `no_carousel`，全关即恢复）。
- BHRemove 日志继续走 BHLog 写进 `BHOverlay.log`，逐条 `[BHRemove] removed <类名>`。
- 072 代码不动：`panelOnScreen`、watchdog 双重确认、三击 0.35 秒仲裁、拖动 1:1 跟手、轨迹。
- Hook 纪律：写 replacement 前先核 `objc_meta.txt`（没有就写明没有、不许编）；同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 只查安装、不准改函数体；同一修法最多两轮。
- 深圳入口、我的页蓝卡、呼唤 + 超级曝光仍未定位，等 Arue 用新版在对应状态三击取 dump，不许猜。

## §2 验收（只看真机行为）

- 2.1 `BHOverlay.log` 里必须出现 `[BHRemove] removed <类名>` 行——这是钩子开火的唯一证明；零条即失败。
- 2.2 三页目标消失且**无留白**（若行高方案未做成，写明留白，不要报通过）。
- 2.3 身边下拉刷新 3 次不闪回；我的页大力上下滑 10 次不白屏、不闪退；三页来回切 5 次不闪。
- 2.4 日志里 reload 次数有界，不出现无界循环。
- 2.5 正常行内容不消失（复用泄漏已修）。
- 2.6 关掉 `no_dating_banner` / `no_carousel`，目标恢复出现。
- 2.7 面板、1:1 拖动、轨迹、三击取证仍正常；无 `watchdog: panel lost`。
- 2.8 build tag `074R1-20261207`。

## §3 交付

- Ai-TuTu 提交号、BHOverlay.m / BHRemove.m / BHRemoveHooks.xm 行数与 SHA-256 前 12、Tweak.xm 未动证明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。
- 写清：钩子到底挂在哪一层（setDelegate 拦截 + delegate swizzle），行高是怎么塌的（或没塌），以及为什么这次钩子一定会开火。
- 未闭合项清单（如实写哪些目标仍未定位、为什么）。
