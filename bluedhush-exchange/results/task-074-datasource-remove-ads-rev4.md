# task-074-datasource-remove-ads-rev4 · 第二种杀法 + 身边 header 收缩 + 深圳分页去除

- task_id: 074 REV4 · build tag `074R4-20261207`
- 执行时间：2026-12-07 19:08–19:22 +0800
- 基线：Ai-TuTu `80e26b90`（REV3：BHOverlay.m 2310 行，BHRemove.m 235 行，BHRemoveDelegatePatch.m 179 行）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码最终提交：`7ac78586d8d416ebccf08e5a2823ba55dfe09d91`
  （链 `cc6b99ac` BHRemoveSweep.m → `dd63cf1a` BHRemove.h → `18a6ee93` BHRemove.m → `856f7293` BHRemoveDelegatePatch.m → `de320449` BHOverlay.m → `7ac78586` Makefile）

---

## §1 五处改动（父侧要求的四项“写清”）

### 1.1 header 怎么缩的、为什么不会循环

- 目标行塌 0 后调 `BHShrinkNearbyHeader(container)`：
  1. `BHOuterTableForContainer()` 从命中的内层容器沿 superview 往上找**外层 UITableView**；
  2. 取 `outer.tableHeaderView`，类名必须是 `BDNearbyHeaderView`；
  3. 找它下面的 `BDNearbyTopFixView`，用其**未隐藏子视图的最大 maxY** 作为新高度；同时把 TopFixView 自身高度也设成该值；
  4. 若 `fabs(旧高 − 新高) < 1.0` 直接返回（**幂等**）；否则设 header frame 并**重新赋值** `tableHeaderView`（一次重排）。
- **为什么不会循环**：① 只在 `isNew`（该 indexPath 首次入缓存）时调一次；② 有 1pt 容差，等高即返回，不会再赋值；③ 滚动中（tracking/dragging/decelerating）直接返回。

### 1.2 遍历法什么时候触发、什么时候停、为什么不会在滚动中动布局

新增 `BHRemoveSweep.m`：

| 触发 | 说明 |
|---|---|
| `UIView -didAddSubview:` | 每次有子视图加入时做一次**带 0.5s 节流**的检查（瞬时卡如 `BDSuperCallBannerView4` 加入即命中） |
| `UIApplicationDidBecomeActive` | 一次 |
| `UIWindowDidBecomeKey` | 一次 |

- **什么时候停**：遍历是**一次性**的（没有定时器），走完树就返回；`didAddSubview` 路径由 `gBHLastSweep` 节流（0.5s 内最多一次），所以不会因一次布局刷几百个子视图而反复遍历。
- **为什么不碰布局**：遍历里**只做** `sub.hidden = YES/NO`，没有 frame、没有 `beginUpdates`、没有 `setNeedsLayout`。深度上限 40 层，防误入超深树。
- 走遍历的目标类：`BDSessionCallLiveHeader`、`BDSessionCallLiveCardView`、`BDSessionCallLiveItemCell`、`BDMineVipPurchasePrivilegeCardView`、`BDSuperCallBannerView4`（含 `…BDSuperCallBannerPhotoCell`）、`BDNearbyTopFixAtTheMomentView_V2`。
- 命中记一行 `[BHRemove] removed <类名>`（去重）。

### 1.3 哪个 delegate 是补了实现才开火的

- `BHRemoveDelegatePatch.m`：`class_getInstanceMethod` 为 NULL 时**不再 continue**，改为 `class_addMethod(cls, sel, 我们的实现, types)` 并记 `[BHRemove] added missing <selector> on <类名>`。
- 目标典型：聊天内层 UICollectionView 的 delegate 没实现 `collectionView:willDisplayCell:forItemAtIndexPath:` → 现在补上后 willDisplay 会开火，`BDSessionCallLiveItemCell` 能被 delegate 路杀掉；同时 1.2 的遍历法也兜底。
- 补实现时 orig 存 NULL，新实现里 `o` 判空后走内置回退（高度 `rowHeight`、size `1×1`、willDisplay 无副作用），**不会崩**。

### 1.4 新增目标类

| 类 | 归属 | 走哪条路 |
|---|---|---|
| `BDMineVipPurchasePrivilegeCardView` | `no_dating_banner` | `BHGroupForClass` 已加入（delegate 路也会命中，若它是 collection cell）；另由遍历兜底 |
| `BDSuperCallBannerView4` / `…BDSuperCallBannerPhotoCell` | `no_dating_banner` | 仅遍历（悬浮覆盖层） |
| `BDNearbyTopFixAtTheMomentView_V2` | `no_dating_banner` | 仅遍历（普通 UIView，delegate 路够不着） |
| `BDSessionCallLive*` | `no_dating_banner` | 遍历为主 + delegate 补实现兜底 |

### 1.5 深圳入口怎么藏的、该页怎么确认不可达

- **藏法**：遍历里对 `BDNewNavigationTitleView` 做**位置判定**：`40 < frame.origin.x < 120` 才藏。
  - dump 185313：第一个在 `x=9.0`（「交友」）——**永远不碰**；第二个在 `x=69.0`（「深圳」）——藏掉。
- **为什么用位置而不是别的**：两个实例同一个类，dump 里唯一稳定区别就是 frame.origin.x；文字不在 dump 里，不猜。
- **该页怎么确认不可达**：城市选择器（`BDActivityCurrentCityView` / `BDActivityLoctionCell`）只能从「深圳」进入——入口 `hidden = YES` 后点击不响应；若还有左滑手势直达，本轮没发现入口（9 份 dump 里没有第二处可点入口），**留作真机确认项**。

### 1.6 REV3 三项保留

orig 按定义方类存 + 沿父类链查；缓存逐行带开关 mask；willDisplay 错位自我清理 + 有界重查（滚动中不消耗）——一行未动。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 removed 行覆盖全部目标 | ⚠️ 静态已证实两条路都在 / 真机待测 | 遍历路日志 `removed <类名>`；delegate 路同格式；补实现有 `added missing` 日志 |
| 2.2 身边白块消失、下拉 3 次后仍无、正常行不消失 | ⚠️ 部分 | header 收缩已接（1pt 容差、非滚动）；真机验证 |
| 2.3 聊天两卡消失；推广卡出现时消失 | ⚠️ 静态已证实 / 真机待测 | 遍历在 `didAddSubview` 时命中 |
| 2.4 我的 VIP 购买卡消失；其余 8 类仍消失 | ⚠️ 静态已证实 / 真机待测 | 已加入目标表 |
| 2.5 「深圳」消失、「交友」还在 | ⚠️ 静态已证实 / 真机待测 | 位置判定 x∈(40,120) |
| 2.6 单开关关闭恢复 | ✅ 静态已证实（REV3 逻辑保留） | 逐行 mask |
| 2.7 我的页滑 10 次不白屏、三页切 5 次不闪 | ⚠️ 静态已证实 / 真机待测 | 遍历只改 hidden，不碰布局 |
| 2.8 面板 / 拖动 / 轨迹 / 三击正常 | ✅ 未改动 | 072 代码一行未动 |
| 2.9 build tag `074R4-20261207` | ✅ | dylib 内可查 |

---

## §3 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `7ac78586d8d416ebccf08e5a2823ba55dfe09d91` |
| `BHOverlay.m` | 2311 行，SHA-256 前 12 `0bb5b10f4e78` |
| `BHRemove.m` | 314 行，SHA-256 前 12 `a43bb52d2da4` |
| `BHRemoveSweep.m` | 112 行（新），SHA-256 前 12 `2ebcfd01360b` |
| `BHRemoveDelegatePatch.m` | 187 行，SHA-256 前 12 `54ef12aa03b4` |
| `BHRemove.h` | SHA-256 前 12 `befb9aa51762` |
| `Makefile` | SHA-256 前 12 `48219ca6702b`，`BluedHush_FILES = Tweak.xm BHSettings.m BHOverlay.m BHRemove.m BHRemoveDelegatePatch.m BHRemoveSweep.m` |
| `Tweak.xm` 未动 | `5393c47c8f78…`，`BHSwitchEnabled` 31 处 |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 52,702 B | `7603ccf9492f43a2f5477e7984ea0fa4074dda49e90f8ddda521345dfcfa1f51` |
| `BluedHush.dylib` | 176,932 B | `0f9d483e90ee51932f57c8231b558be0ca2e30a02e099279bcb08bcba4b79532` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `19:16`，源码最终提交 `19:20`（`7ac78586`）。构建输入是 `src074r4/` 的 tar，推送也是同一份文件；本地与远端 SHA 已逐项核对（上表）。

**编译 3 轮**：
1. `BHRemoveDelegatePatch.m:129 call to undeclared function 'BHLog'` → 补 `extern void BHLog(...)`；
2. `BHRemoveSweep.m:97 BHSwitchEnabled / BHKeyNoDatingBanner 未声明` → 补 `#import "BHSettings.h"` + `#import "BHSettingsKeys.h"`；
3. 通过，0 error / 2 warning（LLD 对 Theos 旧参数）。

dylib 内已核到 `074R4-20261207` / `BHRemoveSweep` / `BDSuperCallBannerView4` / `BDMineVipPurchasePrivilegeCardView` / `BDNewNavigationTitleView` / `header shrunk to` / `added missing` / `sweep installed` 全部字符串。

---

## §4 未闭合项（如实）

1. **真机未测**：2.1–2.5、2.7 都靠 Arue 上机。
2. **首屏第一帧仍按原高画一次**（REV3 遗留，未解决）；本轮 header 收缩是“目标行塌 0 之后”触发的，首帧同样差一拍。
3. **「深圳」仅靠位置判定**：若宿主改了第二个标题的 x（如适配 iPad），会失效；需要新 dump 核对。左滑手势直达城市页未核实。
4. **`BDSuperCallBannerView4`** 是 20 秒自动关闭的悬浮层：遍历在 `didAddSubview` 命中（0.5s 节流），第一次加入即藏；若它先出现再改 frame 导致重新 add，也能命中。
5. **收窄条件（delegate 类名）与遍历深度上限 40** 在极端自定义层级下可能漏，日志里没有 `removed` 即可判断。
6. **同城活动子视图**：任务书 §1.6 明确本轮不做——9 份 dump 全是交友列表页，未覆盖该子视图，**等 Arue 在该子视图三击补 dump**。
7. **呼唤 + 超级曝光 / 我的页蓝卡之外的其他区块**：本轮只补了 `BDMineVipPurchasePrivilegeCardView`；呼唤+超级曝光仍未定位。