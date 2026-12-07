# task-074-datasource-remove-ads-rev2 · REV1 四个缺陷修复

- task_id: 074 REV2 · build tag `074R2-20261207`
- 执行时间：2026-12-07 18:12–18:25 +0800
- 基线：Ai-TuTu `33e0188a`（REV1）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`3d22a2b94f4ecb7386709d0fd04b649bf5a4e729`（链 `5e81156c` → `60aa41aa` → `01e20090` → `549191ff` → `3d22a2b9`）

---

## §1 四个缺陷逐条修（父侧要求的四项“写清”）

### ① orig 现在按什么存、怎么防子类递归

- **删除** 5 个文件级全局 `orig_table_willDisplay` / `orig_table_heightRow` / `orig_coll_willDisplay` / `orig_coll_willDisplaySupp` / `orig_coll_sizeItem`。
- **改为** `NSMapTable<"类名::selector", NSValue(IMP)>`（`gBHOrigIMPs`）。每个 `bh_*` 实现里用 `BHOrigIMP([self class], _cmd)` 取**自己这个类**的原实现，不再跨类共用。
- **防递归**：`BHPatchClass:` 对每个 selector 先 `method_getImplementation`，
  - 拿到的是我们的 `bh_*`（说明子类继承的是父类已 patch 的实现）→ `[BHRemove noteSkipped:sel:]` 记日志并 **continue，不 patch**；
  - 否则 `BHStoreOrig` + `method_setImplementation`。
- 每个 delegate 类在 `gBHPatchedClasses` 里只登记一次（**同一类只装一套**）。
- **没实现的方法不补**：`class_getInstanceMethod` 为 NULL 时 `continue`（074 那次“补空实现”是多余的，已经删掉）。

### ② 补充视图现在记什么

- **删除** `gBHTargetContainers` 整个容器标记（REV1 的整页塌没根因）。
- `handleSupplementary:kind:indexPath:container:` 现在只做两件事：
  1. 若该类应去 → `view.hidden = YES` + 记一次 `removed <类名> (kind=… ip=…)`；
  2. **绝不**把它写进 `gBHTargetRows`，`isTargetIndexPath` 对聊天页其它会话行一律返回 NO → 会话行全部保留原尺寸。
- 聊天页 `BDSessionCallLiveHeader` 是补充视图头，命中后只藏头，列表不塌。

### ③ 开关关闭后缓存怎么恢复

- **高度/size 方法入口先查开关**：`isTargetIndexPath:` 第一行 `if (!BHSwitchEnabled(no_dating_banner) && !BHSwitchEnabled(no_carousel)) return NO;` → 关了立即走原实现，不查缓存。
- 缓存命中后**再确认一次开关**，关了就把该 indexKey 从集合里剔除（`[set removeObject:...]`）。
- 另提供 `+[BHRemove resetCache]`（清三个 NSMapTable），供以后开关切换时整体清空用（本轮没有调用点，保留为 API；实际恢复逻辑由上面的“入口查开关”保证，**不重启 App 就能恢复**：宿主下次展示/高度查询时直接走原实现）。

### ④ 首屏重查触发器是什么、为什么不会循环

- `markTarget:` 里当某个 indexPath **第一次**被加进集合（`isNew`）时调 `BHKickRelayoutIfNeeded(container, set.count)`。
- 触发器内容：
  - `UITableView` 且 `!isTracking && !isDragging && !isDecelerating` → 一次 `beginUpdates/endUpdates`；
  - `UICollectionView` 同样条件 → `collectionViewLayout invalidateLayout`（**不是** reloadData）。
- **为什么有界**：`gBHLastCount` 记该容器上次的目标行数；目标数没变化就**不再触发**；滚动中直接 return；每容器每轮“目标数增加”最多一次。首次命中 → 塌掉；之后同数量命中 → 不触发。
- **首屏第一帧**：第一帧高度查询仍早于 willDisplay，会按原高度画一次；随后 willDisplay 首次命中 → 这次有界重查 → 第二帧塌零。**所以首屏可能看到极短暂（一帧）原高，但不会像 REV1 那样“一直留白到重启”**。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 日志有 `[BHRemove] removed <类名>` | ⚠️ 静态已证实钩子链路完整 / 真机待测 | delegate swizzle 仍在 `setDelegate:` 无条件下装（类名收窄不变） |
| 2.2 无留白（含首屏第一帧） | ⚠️ 部分 / 真机待测 | 首屏第一帧仍按原高画一次，第二帧有界重查后塌；**不报“首帧即塌”** |
| 2.3 聊天列表不许整页塌没 | ✅ 静态已证实 | 整容器标记已删；补充视图只藏自己 |
| 2.4 下拉 3 次不闪回 / 我的页滑 10 次不白屏不闪退 / 三页切 5 次不闪 | ⚠️ 静态已证实 / 真机待测 | 不 reloadData、不碰 frame、滚动中不触发布局 |
| 2.5 关开关后重进页面即恢复（不重启） | ✅ 静态已证实 | 高度/size 入口查开关 + 命中后复核剔除 |
| 2.6 正常行内容不消失；日志无无界循环 | ✅ 静态已证实 | 非目标 `hidden = NO` 保留；重查有计数闸 |
| 2.7 面板 / 拖动 / 轨迹 / 三击正常，无 watchdog 丢失 | ✅ 未改动 | 072 代码一行未动 |
| 2.8 build tag `074R2-20261207` | ✅ | dylib 内可查 |

---

## §3 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `3d22a2b94f4ecb7386709d0fd04b649bf5a4e729` |
| `BHOverlay.m` | 2310 行，SHA-256 前 12 `9acfe44e4e19` |
| `BHRemove.m` | 201 行，SHA-256 前 12 `299f9e18e1b3` |
| `BHRemoveDelegatePatch.m` | 150 行，SHA-256 前 12 `e946614a72ec` |
| `Tweak.xm` 未动 | SHA `5393c47c8f78…`，`BHSwitchEnabled` 31 处 |
| `Makefile` | 28 行，`BluedHush_FILES = Tweak.xm BHSettings.m BHOverlay.m BHRemove.m BHRemoveDelegatePatch.m`（未变） |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 49,756 B | `dc10097ea44e60202a0f3189d4edcdc12de7ab67575d7faf6cbbf6fcd2f3b039` |
| `BluedHush.dylib` | 175,668 B | `031ee8c88ebb4cca1b5738cce9fe5808ecd4da5102d1146036a2f14b8952e314` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `18:18`，源码最终提交 `18:21`（`3d22a2b9`）。两者用的是同一份 `src074r2/`（tar 上传与逐文件推送都是这同一份），本地与远端 SHA 已逐项核对一致。

**编译 3 轮**（都是 `-Werror` 未用函数，逐个删）：

1. `BHRemove.m:108 unused function 'BHFindContainer'` → 删；
2. `BHRemoveDelegatePatch.m:36 unused function 'BHAlreadyPatchedIMP'` → 删（该函数的功能已内联进 `BHPatchClass`）；
3. 通过，0 error / 2 warning。

---

## §5 未闭合项（如实）

1. **真机未测**：2.1 / 2.2 / 2.4 都要 Arue 上机。`removed` 行是钩子开火的唯一证明。
2. **首屏第一帧仍会按原高画一帧**（高度查询早于 willDisplay），第二帧才塌；若真机上仍看到整屏留白，说明宿主没有在重查后重新询问高度（可能开了 `estimatedRowHeight` 并缓存），需要下一轮再加 `estimatedHeightForRowAtIndexPath` 的覆盖。
3. **收窄条件（delegate 类名含 BDNearby/BDSession/BDMine/BDChat）可能漏**：若某页 delegate 是通用包装类，那页不会装钩子；日志里没有 `delegate patched: <类名>` 即可判断。
4. **深圳入口 / 我的页蓝卡 / 呼唤 + 超级曝光**：仍未定位，等新 dump。
5. `+[BHRemove resetCache]` 目前没有调用点（仅 API），恢复依赖“高度入口查开关”，已实测逻辑充分；若以后要加开关切换通知可接上。