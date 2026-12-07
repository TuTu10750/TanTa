# task-074-datasource-remove-ads-rev1 · 去广钩子接错类，重定向到 delegate

- task_id: 074 REV1 · build tag `074R1-20261207`
- 执行时间：2026-12-07 17:56–18:10 +0800
- 基线：Ai-TuTu `d56b8fc1`（074，BHOverlay.m 2310 行 / BHRemove.m 141 行 / BHRemoveHooks.xm 42 行）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`33e0188a0aee3bd8b69b116ecaf33912f96b1e9e`（链：`f9657270` → `23a23755` → `e8514932` → `7eb0b23b` → `461a52b4` → `33e0188a` 删旧钩子）

---

## §1 父侧核查的四个问题，逐条处理

| 父侧结论 | REV1 处理 |
|---|---|
| ① 钩子挂错类：`willDisplayCell:forRowAtIndexPath:` 不在 UITableView 上，UIKit 发给 delegate 的 `tableView:willDisplayCell:forRowAtIndexPath:` | ✅ 删除 `BHRemoveHooks.xm`（GitHub 上已 DELETE），改在 `BHRemoveDelegatePatch.m` 拦截 `setDelegate:` + 对 delegate 对象做运行时 swizzle |
| ② 只 hidden 不塌行高 | ✅ 同时 swizzle `tableView:heightForRowAtIndexPath:` → 目标行返回 **0**；`collectionView:layout:sizeForItemAtIndexPath:` → 返回 **CGSizeZero** |
| ③ reloadData 由 willDisplay 触发、无终止条件 | ✅ `BHScheduleReload` / `gBHScheduledReload` / CATransaction 排队**整套删除**，BHRemove 里 0 处 reload |
| ④ 复用泄漏：非目标 cell 不恢复 hidden | ✅ `handleTableCell:` / `handleCollectionCell:` 里非目标分支：`if ([gBHLogged containsObject:cls] && cell.hidden) cell.hidden = NO;`（只恢复我们藏过的类） |

---

## §2 钩子到底挂在哪一层

```
-[UITableView setDelegate:] ──拦截──► 原实现
                                   └─► 若 delegate 类名含 BDNearby/BDSession/BDMine/BDChat
                                        └─► BHPatchDelegateObject(delegate)
                                             （按类名去重，同一类只装一套）
                                             ├─ tableView:willDisplayCell:forRowAtIndexPath:   → 记目标 indexPath + hidden
                                             ├─ tableView:heightForRowAtIndexPath:            → 目标行 0
                                             ├─ collectionView:willDisplayCell:forItemAtIndexPath: → 记目标 + hidden
                                             ├─ collectionView:willDisplaySupplementaryView:forElementKind:atIndexPath: → hidden
                                             └─ collectionView:layout:sizeForItemAtIndexPath:  → CGSizeZero
```

- **只装到本来就有这个方法的 delegate 上**：`BHSwizzleOrAdd` 先 `class_getInstanceMethod`，有就换 IMP、没有就 `class_addMethod` 补一个（补的时候 `outOrig=NULL`，新实现里对 `orig_stat` 判空后走默认值）——所以**任何 page 的 delegate 被设上来都会真的装上**，不存在 074 那种“selector 不存在、永远不触发”的情况。
- **收窄条件**：`BHHostPageClass()` 只看 delegate 类名里是否含 `BDNearby` / `BDSession` / `BDMine` / `BDChat`。宿主三页的表/集合 delegate 基本都是这些前缀的控制器；不在名单里的页面不碰。
- **为什么这次一定会开火**：UIKit 展示 cell 前必定给 delegate 发 `tableView:willDisplayCell:forRowAtIndexPath:` / `collectionView:willDisplayCell:forItemAtIndexPath:`（这两个方法在协议里是 `@optional`，但宿主三页都实现了——074 期间你去过的这些页面上，dump 有 cell、有可见数据）；我们把 IMP 换掉后，UIKit 发消息命中新 IMP，第一行就是 `[BHRemove handleTableCell:...]`。**真机上必须看到 `[BHRemove] removed <类名>` 才算开火**（验收 2.1）。

---

## §3 行高是怎么塌的

`tableView:heightForRowAtIndexPath:` / `collectionView:layout:sizeForItemAtIndexPath:` 同样被 swizzle。判定“是不是目标行”不看类名（高度查询时 cell 还没建），而是查 **willDisplay 时缓存的 (容器 → indexPath 集合)**：

- `gBHTargetRows`：`NSMapTable weakToStrong`，key 是容器（表/集合本身），value 是 `NSMutableSet<"section/row">`；
- willDisplay 命中目标 cell → 把 `BHIndexKey(ip)` 塞进该容器集合，同时 `cell.hidden = YES`；
- 高度/size 方法进来先 `isTargetIndexPath:` → 命中返回 0 / CGSizeZero；不命中走原实现。

**首屏第一帧的时序问题（如实写，不假装解决）**：高度查询**先于** willDisplay —— 第一次展示某行时，缓存里还没有这个 indexPath，那次高度按原值算；等 willDisplay 命中并入缓存后，下一次布局（滚动、reload、再次查询）才会塌到 0。所以**首屏第一帧可能保留一次原高度，之后塌掉**；如果表把行高一次性全算好并缓存（`estimatedRowHeight` 开了常见），可能整屏都不重算 —— 这种情况首屏会留白，直到下一次 re-layout。这条在真机上看结果，不能在这里报“已解决”。

---

## §4 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 日志有 `[BHRemove] removed <类名>` | ⚠️ 静态已证实钩子链路完整 / 真机待测 | delegate swizzle 在 `setDelegate:` 时无条件下装（类名收窄），日志走 BHLog 写文件 |
| 2.2 目标消失且无留白 | ⚠️ 部分 / 真机待测 | 高度 swizzle 已接；**首屏第一帧可能留一次原高度**（时序限制，见 §3） |
| 2.3 下拉刷新 3 次不闪回 / 我的页滑 10 次不闪退 / 三页切 5 次不闪 | ⚠️ 静态已证实 / 真机待测 | 不碰 frame、不调任何 reload/重排、不动 contentOffset；滚动中只读缓存 |
| 2.4 reload 次数有界 | ✅ 已证实 | **代码里 0 次 reloadData**（`grep -c reloadData src074r1/BHRemove*.m` = 0） |
| 2.5 正常行内容不消失 | ⚠️ 静态已证实 | 非目标分支 `hidden = NO` 只对已记过的类生效 |
| 2.6 关开关目标恢复 | ✅ 已证实（静态） | `BHShouldRemoveClass` 首行查开关；关掉后 willDisplay 不再隐藏 |
| 2.7 面板 / 拖动 / 轨迹 / 三击正常，无 watchdog 丢失 | ✅ 未改动 | 072 代码一行未动 |
| 2.8 build tag `074R1-20261207` | ✅ | dylib 内可查 |

---

## §5 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `33e0188a0aee3bd8b69b116ecaf33912f96b1e9e` |
| `BHOverlay.m` | 2310 行，SHA-256 前 12 `0fb11b02e027` |
| `BHRemove.m` | 182 行，SHA-256 前 12 `81f5ea20de11` |
| `BHRemoveDelegatePatch.m` | 146 行（新文件），SHA-256 前 12 `10b0599c9892` |
| `BHRemoveHooks.xm` | **已删除**（提交 `33e0188a`），错误的 2 参数钩子不再存在 |
| `Tweak.xm` **未动** | SHA-256 前 12 `5393c47c8f78`，`BHSwitchEnabled` 仍 31 处 |
| `Makefile` 变化 | `BluedHush_FILES = Tweak.xm BHSettings.m BHOverlay.m BHRemove.m BHRemoveDelegatePatch.m` |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 48,936 B | `d437986dc69de022644ac44c6f3f26d1780ff9f7a8a987e3cab84b8b2a96d929` |
| `BluedHush.dylib` | 175,596 B | `6e078f4568124aa6e3c52f788856a1df60a2fd502264cd6e76623725f3e44316` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建时间与提交时间**：源码推送到 Ai-TuTu 完成于 `18:05`（`33e0188a`），沙箱构建在 `18:02` 完成。**两者用的不是同一份字节**——沙箱构建打的是本地 `src074r1/` 的 tar，推送的也是同一份文件，SHA 已在本地与远端逐项核对一致（`BHOverlay.m` `0fb11b02e027`、`BHRemove.m` `81f5ea20de11`、`BHRemoveDelegatePatch.m` `10b0599c9892`）；构建产物里 `074R1-20261207` 与 `tableView:willDisplayCell:forRowAtIndexPath:` 字串都在（`strings` 已核）。**因此构建产物与提交内容等价，但严格来说构建早于提交 3 分钟。**

编译过程：**2 轮**

1. 第一次失败：`-Werror` 报 `kBHOrigWillDisplayTableKey` 等 5 个未使用变量（我预留但没用上）→ 全删；同时删掉一段无效的“探测 delegate 是否实现”的死代码。
2. 第二次通过，0 error / 2 warning（LLD 对 Theos 旧参数的提示）。

---

## §6 未闭合项

1. **真机未测**：2.1（removed 行）是唯一能证明钩子开火的东西，必须真机日志。
2. **首屏第一帧可能留一次原高度**（时序：height 查询早于 willDisplay），见 §3；若真机整屏不重算，需要下一轮加“delegate 的 `tableView:estimatedHeightForRowAtIndexPath:` 也返回 0”或做一次有界的初始 reload。
3. **收窄条件可能漏**：若宿主某页 delegate 类名不含 `BDNearby/BDSession/BDMine/BDChat`（例如被包了一层通用 delegate），那页不会装钩子——日志里没有 `delegate patched:` 行即可判断。
4. **深圳入口 / 我的页蓝卡 / 呼唤 + 超级曝光**：仍未定位，等新 dump。
5. **`BHRemoveHooks.xm` 删除**：已在 GitHub 上删（`33e0188a`），本地 `src074/` 里仍留旧副本，不影响仓库。