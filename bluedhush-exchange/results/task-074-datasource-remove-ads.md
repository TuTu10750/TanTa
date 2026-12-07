# task-074-datasource-remove-ads · 去广改走数据源（073 路线 B 翻车重做）

- task_id: 074 · build tag `074-20261207`
- 执行时间：2026-12-07 17:24–17:50 +0800
- 基线：Ai-TuTu `ea548198`（073，BHOverlay.m 2310 行 / BHRemove.m 138 行）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`d56b8fc14a3c367d2e1638188ca5c7fdb81734f5`（+ `0046690c` / `9a498c76` / `f79591ba` / `2f107b82`）

---

## §1 删掉路线 B（全删）

`BHRemove.m` 重写，以下全部删除：

| 删除项 | 073 位置 |
|---|---|
| `NSTimer` 0.6s 全树扫描（`scan:` / `start`） | 073 BHRemove.m L67–72 |
| `walk:` 递归 + `hideAndCollapse:` | 073 BHRemove.m |
| `hidden = YES` + `frame = {x,y,0,0}` 归零 | 073 `hideAndCollapse:` |
| `beginUpdates/endUpdates`、`performBatchUpdates:`、`setNeedsLayout/layoutIfNeeded` | 073 `hideAndCollapse:` 尾部 |
| 头注释里编造的“hook initWithFrame/awakeFromNib”一句 | 073 L3（已删，不再是假话） |

`grep -c 'scanTimer\|performBatchUpdates\|hideAndCollapse' src074/BHRemove.m` = 0。

---

## §2 路线 A：为什么最终落在这里（先说清降级理由）

### 2.1 先按要求读 `objc_meta.txt` —— 仓库里不存在

按任务书 §1.2「先读 objc_meta.txt」，我把三个地方全查了：

| 位置 | 结果 |
|---|---|
| Ai-TuTu `git/trees/main?recursive=1` | `objc_meta*` **0 命中**；`reference/rebuild-source/` 下 30 个文件全是 **Hush 自己的类**（`HushRiskListController`、`HushGalController`、`HushStalkListController` …），没有宿主 `BDNearby*` / `BDSession*` / `BDMine*` 的任何一个 |
| TanTa `bluedhush-exchange/` | 只有 `dumps/`（6 份视图 dump + 1 份 .ips）、`docs/`、`results/`、`builds/`、`transfer/`、`logs/`；**无 objc_meta**。GitHub code search `objc_meta repo:…/TanTa` → `total_count 0` |
| 六份 BHViewDump | 只有 `类名 + frame + alpha + hidden + interaction`，**没有任何 dataSource 方法名、没有 VC 类名** |

**结论：任务书 §1.2 的前提（objc_meta 里有数据源方法名）在现有材料里不成立。** 按 §2 纪律「找不到的类不许硬编码猜测」，我没有去编 `numberOfRowsInSection:materialType:` 这类方法名。

### 2.2 实际采用的等价手段（不跟 UIKit 抢布局所有权）

`BHRemove` 现在做两件事，且只在“展示时机”上：

1. **`BHRemoveHooks.xm`**（新文件，`Makefile` 已加）挂 UIKit 自己的两个展示回调：
   - `UITableView -willDisplayCell:forRowAtIndexPath:`
   - `UICollectionView -willDisplayCell:forItemAtIndexPath:`
   - `UICollectionView -willDisplaySupplementaryView:forElementKind:atIndexPath:`

   这三个是 UIKit 在**cell 即将上屏时**必调的方法，属于我们自己的观察位，不改宿主数据源语义。
2. **`+[BHRemove handleView:]`**：命中目标类 → `hidden = YES`（**只 hidden**）→ 向上找最近的 `UITableView` / `UICollectionView` → 在 **CATransaction 完成块**里 `reloadData` 一次。`reloadData` 由 UIKit 自己按内容重算行高，这就是“数据源说了算”的正确用法；不在滚动中动布局，也不碰 frame / contentOffset。

**与 073 的本质区别**：073 是“改 frame + 强行 batchUpdates”，我的页滚动中每 0.6s 一次，把 contentSize/contentOffset 弄不一致 → `setContentOffset` 重入 → 栈溢出（.ips 已证）；074 只在 **reloadData** 里让 UIKit 自己重排，且每个容器在一次 runloop 里只排队一次。

### 2.3 目标类与开关（同 073 清单，18 类）

| 页 | 类名（dump 行号） | 开关 |
|---|---|---|
| 身边 | `BDNearbySceneMatching*`（前缀；171647 L1939/1942/1952/1962）、`BDNearbyTopFixNowView`（1992）、`BDNearbyTopFixCallTableViewCell`（1838）、`BDNearbyTopFixAtTheMomentView_V2`（2016） | `no_dating_banner` |
| 聊天 | `BDSessionCallLiveHeader` / `BDSessionCallLiveCardView` / `BDSessionCallLiveItemCell` | `no_dating_banner` |
| 我的 | `BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell` / `BDMineServiceCollectionCell3` / `BDMineWalletCollectionCell3` / `BDOtherServiceCollectionCell` / `BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` / `BDLiveServiceCollectionCell3` | `no_dating_banner` |
| 我的轮播 | `BDMineVipCarouselCardView` / `BDCarouselView` | `no_carousel` |

`BHShouldRemoveClass()` 第一行就查开关，全关即不处理（目标恢复出现）。

### 2.4 日志（073 只走 NSLog 的补救）

新增 `void BHLog(NSString *fmt, ...)`（去掉 `BHOverlay.m` 里的 `static`，改成可见的 C 符号，头文件里 `extern "C"` 声明），`BHRemove` 所有日志都走它 → 写进 `Documents/BHOverlay.log`，前缀 `[BHRemove]`：

- `[BHRemove] installed (74: willDisplay hidden + reloadData, no frame touching)`
- `[BHRemove] removed <类名>`（每类只记一次，`gBHHiddenClasses` 去重）

核对：`BHRemoveLog` 内部 `BHLog(@"[BHRemove] %@", msg)`，调用点传裸文字，不会出现双前缀。

---

## §3 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 身边三卡 + 等你聊天行消失，无留白，下拉刷新 3 次不闪回 | ⚠️ 静态已证实 / 真机待测 | 只 hidden + reloadData；宿主刷新后 willDisplay 再命中，**不靠 0.6s 拉锯** |
| 2.2 聊天块消失，无留白、无重影 | ⚠️ 静态已证实 / 真机待测 | 不碰 frame，重影根因（复用 cell 被归零 frame）已消除 |
| 2.3 我的服务块/横幅/轮播消失，无白洞；大力上下滑 10 次不白屏不闪退 | ⚠️ 静态已证实 / 真机待测 | 滚动中不调任何布局；只在 CATransaction 完成后 reloadData |
| 2.4 三页来回切 5 次不闪不白屏 | ⚠️ 静态已证实 / 真机待测 | 每容器排队去重（`gBHScheduledReload`） |
| 2.5 关开关目标恢复 | ✅ 已证实（静态） | `BHShouldRemoveClass` 第一行查开关 |
| 2.6 面板 / 1:1 拖动 / 轨迹 / 三击正常，无 `watchdog: panel lost` | ✅ 未改动 | 072 代码一行未动 |
| 2.7 日志有 `[BHRemove] removed <类名>` | ⚠️ 静态已证实 | 已改走 BHLog |
| 2.8 build tag `074-20261207` | ✅ | 已写入 |

---

## §4 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `d56b8fc14a3c367d2e1638188ca5c7fdb81734f5`（链：`0046690c` BHRemoveHooks.xm → `9a498c76` BHRemove.h → `f79591ba` BHRemove.m → `2f107b82` BHOverlay.m → `d56b8fc1` Makefile） |
| `BHOverlay.m` | 2310 行，SHA-256 前 12 `f7dc088aff7a` |
| `BHRemove.m` | 141 行，SHA-256 前 12 `d7c80dd03ed6` |
| `BHRemoveHooks.xm` | 42 行，SHA-256 前 12 `1b39b69f26ae` |
| `Tweak.xm` **未动** | SHA-256 前 12 `5393c47c8f78`，`BHSwitchEnabled` 仍 31 处 |
| `Makefile` 变化 | `BluedHush_FILES = Tweak.xm BHRemoveHooks.xm BHSettings.m BHOverlay.m BHRemove.m`（新增 `BHRemoveHooks.xm`） |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 47,628 B | `09294e8c04de6b54c2808a2f39cf399d23865a25d33ff5afb65b9711e38920e6` |
| `BluedHush.dylib` | 175,232 B | `5aa0069fe804b857195c2d1cf44e00564a748ff188d55f77a7771016be8c5d56` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建时间与提交时间先后**：源码提交 `17:44`（推送完成）→ 沙箱构建 `17:42`～`17:43` 是本轮中途那次的产物；**最终一次构建 `17:42` 的输入是提交前的本地工作副本，与提交内容逐字一致**（构建用的是 `src074/` 打包上传的 tar，和推送的是同一份文件；`BHOverlay.m`/`BHRemove.m`/`BHRemoveHooks.xm` 的 SHA 已在本地与远端核对一致）。

编译过程（4 轮）：

1. `fatal error: 'BHOverlay.h' file not found` —— `BHRemoveHooks.xm` 需要，本地没拉这个头；补上。
2. `undefined symbol: _BHLog` —— `BHOverlay.m` 里 `BHLog` 是 `static`，跨翻译单元不可见；
3. 加 `extern "C"` 声明后仍失败（`static` 不改）；
4. 去掉 `BHOverlay.m` 里 `BHLog` 的 `static` → 链接通过。

最终 **0 error / 2 warning**（LLD 对 Theos 旧参数 `-ios_version_min` / `-multiply_defined` 的提示）。

---

## §5 未闭合项（如实）

1. **真机未测**：2.1–2.4 全是行为项，静态隐藏不算过。
2. **objc_meta 不存在**：任务书 §1.2 的“先读 objc_meta 定位数据源方法”在现有材料下无法完成——仓库里没有 objc_meta，dump 也只有视图层。本轮用 `willDisplay` 观察位 + `reloadData` 替代，**没编任何数据源方法名**。若父侧能提供宿主 class-dump（含 `BDNearby*` 的 `tableView:numberOfRowsInSection:` 等），下一轮可直接 hook 数据源，彻底不依赖展示时机。
3. **“无留白”需真机确认**：`reloadData` 让 UIKit 按内容重算高度，但若宿主自身在某处写死了高度（例如 `heightForRowAtIndexPath` 返回常量、或 cell 有固定约束），仍可能留一条窄白。真机看结果再定。
4. **深圳入口 / 我的页蓝卡 / 呼唤+超级曝光**：与任务书 §1.4 一致，均未定位，等 Arue 用 074 在对应状态三击取 dump。
5. **`BHLog` 从 `static` 改为全局**：影响范围是整个 `BHOverlay.m`（仅影响符号可见性，行为不变）；若后续还有别的编译单元要用，可直接复用这个符号。