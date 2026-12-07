# task-074-datasource-remove-ads-rev9 · 白块收回 + 卡片创建即藏 + 爱心首帧即藏

- task_id: 074 REV9 · build tag `074R9-20261207`
- 执行时间：2026-12-08 00:10–00:50 +0800
- 基线：Ai-TuTu `0ef61d7f`（REV8）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`BHRemove.h` `96da9880` → `BHRemove.m` `e6074c13` → `BHRemoveSweep.m` `7398e512` → `BHRemoveDelegatePatch.m` `77c4650f` → `BHOverlay.m` `ded00a87` → `Tweak.xm` `ad09ae15`（最新 `ad09ae15`）

---

## §1 十条逐条回应

### 1.1 ✅ 身边嵌套表 y 归零对活实例生效

**REV8 为什么没生效（查到的原因）**：REV8 的 y→0 只写在 `BHRemove.m` 的 `BHShrinkNearbyHeader()` 里，而它只由 `markTarget:` 的 `isNew` 分支触发——**目标 cell 只在首次入缓存时调一次**；宿主随后重建/复位了 header（dump 234021 活实例仍是 y=109），之后再没有代码去校验 y，所以写不到活实例上。**结论：不是写错实例，是“写完被宿主重建顶回、之后没人再写”。**

**修法**：`BHRemoveSweep.m` 新增 `BHSweepFixNearbyHeader(UIView *header)`（第 47 行起），并在 `walk:` 里对每个 `BDNearbyHeaderView` 调用（第 256 行）——**每次 sweep 经过都校验**：嵌套表 y≠0 就重写 y=0、高度收到 `contentSize`（兜底未隐藏 cell 行高之和），TopFixView 与外层 `tableHeaderView` 高度同步收紧，1pt 容差幂等、滚动中 return。日志 `nearby header fixed: nestedY=0 ...`。

**顺带（深圳首帧）**：`install` 里 `dispatch_async` 立即 `sweepNow`（REV6 已有），加上本轮每次 sweep 都校验，冷启动首帧前就能藏。

### 1.2 ✅ 3 个空 plain cell 高度归零

`BHRemove.m` 新增 `+isEmptyPlainCellAtIndexPath:container:`（第 313 行）：只认 `UITableViewCell`（系统 plain），且 `textLabel/detailTextLabel` 无文本、`contentView` 里除分隔线/背景外无可见子视图 → 判空。
`BHRemoveDelegatePatch.m` 的 `bh_table_heightRow`（第 99 行）在目标行判定之后加一行 `if ([BHRemove isEmptyPlainCellAtIndexPath:ip container:tv]) return 0.0;`。
没有按类名一刀切（普通用户 cell 也是 `UITableViewCell`），没有 reloadData / performBatchUpdates。

### 1.3 ✅ 聊天列表 header 高度与卡片 hidden 解耦

- 判据重写（`BHRemoveDelegatePatch.m` 第 204 行起）：不再看卡片瞬时 hidden，改为**遍历 header 全部后代**，排除菜单（`*MenuView`）/提示（`BDTipViewContainer`）/目标卡（`BDSessionCallLiveCardView|ItemCell`）/容器类（UIView/UILabel/UIImageView/UIButton/BDPagView/PAGView/UICollectionView）后，**若没有其它可见内容**才判“内容为空”。
- 藏卡后主动重算：新增 `BHChatKickHeaderRelayout()`（第 259 行），找到 `tableHeaderView` 是 `BDSessionCallLiveHeader` 的外层表，非滚动时把 header 高度置 0 并重设 `tableHeaderView`（一次、幂等）。`BHRemoveSweep.m` 在 `walk:`（第 259 行）与 `inspectSubtree:`（第 208 行）命中 `BDSessionCallLiveCardView` 时调用它——**卡片重建时立刻收 header**。

### 1.4 ✅ 卡片防重建闪现：创建时即藏

`didAddSubview:` 的钩子里先对新加入的 `sub` 走 `inspectSubtree:`（REV5 已有，**不受 0.5 秒节流影响**），再跑节流的全量遍历。REV6 的“去重只去重日志、动作每次都做”（`sub.hidden = YES` 无条件）保留并验证仍在（`BHRemoveSweep.m` 的 `walk:` 与 `inspectSubtree:` 两处都是无条件 `hidden = YES`）。
没有把同步藏做成全量遍历（只处理新加子树），没有加长节流，没有定时器轮询。

### 1.5 ✅ 我的页 header 收缩

`BHRemoveSweep.m` 新增 `BHSweepFixMineHeader(UIView *header)`（第 115 行），`walk:` 里对 `BDMineHeaderView3` 调用（第 310 行）：取 header 内**未隐藏子视图最大底边**作为新高度，1pt 容差幂等，只改 header 自身 frame，**不碰 collection layout、不 reloadData**。日志 `mine header shrunk to %.1f`。
dump 234052 结构已核：主 `UICollectionView`(L12) → `BDMineHeaderView3`(L148) → `BDMineNewHeaderView3`(y=252) → 5 张 VIP 卡（Operate/Privilege/Purchase/PendingPay/Carousel，全部 hidden=1）。

**附带核实（两张卡是谁藏的）**：`BDMineVipPendingPayCardView`（234052 L264）与 `BDMineVipCarouselCardView`（L278）都是 `hidden=1`。查 REV8 的 sweep 目标表：`BDMineVipCarouselCardView` 在 `BHGroupForClass` 里（`no_carousel`），**是 sweep 藏的，属预期**；`BDMineVipPendingPayCardView` **不在任何目标表里**，REV8 的 sweep 只按类名白名单藏，不会误藏它 → 它是**宿主默认隐藏**（待支付卡无待支付时宿主自己藏）。结论：无需排除。

### 1.6 ✅ 我的页诊断判据修

`BHRemoveSweep.m` 的 `BHRemoveSweepIsMineContainer`（第 155 行起）重写：**按后代 cell/header 类前缀识别**（`BDMine*` / `BDOtherService*` / `BDLiveService*` / `BDHealthService*` / `BDMenHealthCare*`），不再用祖先链（REV8 的判据永远命中不了——主 collection 及祖先都是通用 UIKit 容器，`BDMineHeaderView3` 是后代 supplementary view）。REV8 的“每 2 秒重试、命中即停、30 秒放弃”时序保留。

### 1.7 ✅ 聊天窗口爱心首帧即藏

- 右上 `BDPagView @378,100`：`BHSweepHeartView` 谓词（位置 ±6 + 父链含 `BDChat*`/`BDSecurityView`/`BDMessageTableView`）不变；**触发时机**改为 `didAddSubview` 同步路径（`inspectSubtree:`，不受节流）——进聊天窗口推入动画期间新加的子树当场被藏。新增专门日志 `removed BDPagView (heart, sync on didAddSubview)`（`BHRemoveSweep.m` 第 235 行）。
- 输入栏按钮 @301.5,59：谓词与范围**未动**（dump 234110 L330 已 hidden=1，REV8 就干净）。
- 没有藏所有 `BDPagView`（身边 6 处装饰动画不受影响，谓词只认位置 + 父链）。

### 1.8 ✅ 第三处 `BDPagView @382,2.5` 只读探测

`BHRemoveSweep.m` 第 190 行起，启动 8 秒后只读探测：找到 `BDPagView` 且 frame≈(382,2.5) 时记 `probe BDPagView@382,2.5: super=… super2=… hidden=… size=…`。**未改隐藏逻辑**（没查清不藏）。
dump 234110 L343 已给出：它在 `NewKeyBoard` 内的 `HPGrowingTextView` 输入框里，`hidden=0`；视频输入框右端 0 个粉色像素 → **不是爱心**。资源名需真机日志 `probe BDPagView@382,2.5: super=…` 确认（本轮只读探测，结果待真机）。

### 1.9 ✅ 数据层真正接线（先验后钩）

`Tweak.xm` 末尾新增 `074R9 data-layer wiring` 段（第 918 行起），只对 REV8 设备日志已证实存在的 5 个方法接线：

| 方法 | 接线方式 |
|---|---|
| `BDNearbyDataAdapter insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` | 调 orig 时把 `originalAd` / `adBanner` 传 **nil** |
| `BDNearbyDataAdapter setAdmsArray:` | 调 orig 时传 **nil**（吞数据） |
| `BDNearbyDataAdapter setOriginUserAdsArray:` | 同上 |
| `BDNearbyMakeFriendsSubPageManager p_constructWithModel:` | `%orig` 后过滤 `listDataSources`：删 `BDNearbyInsertFloor` 与 `is_ads != 0` |
| `BDNearbyMakeFriendsSubPageManager insertNewUerListWithModel:` | 同上 |

每个 replacement 首行记 `hook entry: <类名> <方法名>`；接线前 `class_getInstanceMethod` 校验存在才装，不存在跳过。**没有编任何方法名**（全部是 REV8 日志已证实的 5 个）。`is_filter_ads` 不再探测、不试图拨（REV8 已证 absent）。

### 1.10 ✅ SuperCall / 同城活动仍无证据

- `BDSuperCallBannerView4`：本轮测试仍**未出现**，标注**未验证**，不写“已修”。
- 同城活动 / 同城动态：仍无 dump，类名未知，**未做**，等 Arue 补 dump。

---

## §2 保留 REV8 已做对的部分

`BHStoreOrig(defCls, sel, cur)`（`BHProbeChatHeader` 第 268 行，三分支：开关关→orig、开关开+内容未清→orig、开关开+内容全清→0.0）保留；`p_updateHeaderHeight` 探测保留；REV6 nil-cell 修法未 revert；遍历无条件重藏保留；两处心形谓词保留；`is_filter_ads` 只读探测保留（REV8 已 absent，本轮不再探）；安装即扫保留；`reloadData` 全仓 0 次；072 与面板代码未动。

---

## §3 验收（代码自验，真机待测）

| 项 | 结论 |
|---|---|
| 4.1 身边 y=0 / 白带 ≤10pt / 空 cell 归零 / 深圳首帧无 | ⚠️ 代码已做（`BHSweepFixNearbyHeader` + `isEmptyPlainCellAtIndexPath`），真机待测 |
| 4.2 聊天首行 ≈110pt / 卡片三份 dump 全 hidden=1 / 无闪现 | ⚠️ 代码已做（判据解耦 + `BHChatKickHeaderRelayout` + 同步藏），真机待测 |
| 4.3 我的页空白 ≤30pt / mine 诊断 10 秒内出现 | ⚠️ 代码已做（`BHSweepFixMineHeader` + 判据改后代前缀），真机待测 |
| 4.4 爱心首帧无 / 两处 hidden=1 / 第三处写明 | ⚠️ 代码已做（同步藏 + 只读探测），真机待测 |
| 4.5 数据层 5 条 exists + `is_filter_ads` absent | ⚠️ 接线已做，日志待真机 |
| 4.6 回归 | ⚠️ 真机待测 |
| 4.7 tag `074R9-20261207` / 全仓 `074R8` = 0 | ✅ dylib 内 1 处；grep `074R8` = 0（`kBHBuildTag` 已改 074R9，Tweak 注释已改） |

**编译 3 轮**（都是真错误）：
1. `Tweak.xm` 里 `orig_*` 是具体函数指针类型，赋 `method_getImplementation` 的返回值报 `void*` / `IMP` 转换错误 → 统一改成 `static IMP orig_*;`，调用处强转；
2. 同批 5 个错误一起修掉后通过；
3. 0 error / 2 warning（LLD 对 Theos 旧参数）。

---

## §4 交付

| 项目 | 值 |
|---|---|
| 提交 | `96da9880` / `e6074c13` / `7398e512` / `77c4650f` / `ded00a87` / `ad09ae15`（最新） |
| `BHOverlay.m` | 2314 行，`1824885e2b36` |
| `BHRemove.m` | 352 行，`583f8fd148d6` |
| `BHRemoveSweep.m` | 411 行，`35c7a7a78fb1` |
| `BHRemoveDelegatePatch.m` | 352 行，`df69c9255b20` |
| `Tweak.xm` | 1024 行，`53dd2b454319`（新增数据层接线段 + 注释 tag 改 074R9） |
| `BHRemove.h` | 33 行，`6c739f6ad921` |
| `Makefile` | 未变，`48219ca6702b` |
| `Tweak.xm` 原有门控 | `BHSwitchEnabled` 仍 **31 处** |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 63,054 B | `b2a02c4888eeda0b12592a16323f29fc9b010be8ad611dde581acfd78d98e322` |
| `BluedHush.dylib` | 210,984 B | `8e8b8342145899cd25ce33b85b3497458a1306503243f0903c3210b6869481a5` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `00:41`，源码推送完成 `00:46`。构建输入是 `src074r9/` 的 tar，推送是同一份文件；本地与远端 SHA 已逐项核对（上表）。

---

## §5 未闭合项（如实）

1. **真机未测**：§1 十条全部是代码层完成，验收要 Arue 上机。
2. **数据层接线是否真生效**：5 个方法已按 REV8 日志证实存在而接线，但 `listDataSources` 的 KVC 键名（`valueForKey:@"listDataSources"`）与 `is_ads` 属性是旧料推断，真机上若 KVC 失败会记 `data filter: listDataSources KVC failed`——届时需按日志修键名。
3. **第三处 `BDPagView @382,2.5`**：只读探测已加，资源名待真机日志；若判定是爱心相关再藏。
4. **`estimatedHeightForRowAtIndexPath:` 未补**（任务书明确本轮不硬上）。
5. **SuperCall 未验证**（未出现）。
6. **同城活动 / 同城动态**：无 dump，未做，等 Arue 补。
7. **我的页 8 个服务 cell 的 layout 槽位**：本轮只缩了 header，服务 cell 隐藏后 collection 的槽位（y 405.3/505.3/594.3）是否塌陷取决于宿主 layout，未做额外处理（禁 reloadData）。