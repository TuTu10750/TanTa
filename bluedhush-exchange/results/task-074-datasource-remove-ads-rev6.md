# task-074-datasource-remove-ads-rev6 · 干净去除：去位置不去显示 + 首帧不闪 + 粉色心形

- task_id: 074 REV6 · build tag `074R6-20261207`
- 执行时间：2026-12-07 21:09–21:25 +0800
- 基线：Ai-TuTu `8c66f29c`（REV5）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码最终提交：`f99e601625f7f880cf8e2274bb8e5ae2640c6ba9`（链 `b8f8a85f` BHRemove.m → `57d67446` BHRemoveSweep.m → `baa37949` BHRemoveDelegatePatch.m → `b61962dd` Tweak.xm → `f99e6016` BHOverlay.m）

---

## §1 逐项交代（父侧 §10 要求的四项“写清”）

### 1.1 §1.4 数据层方法：验到存在还是不存在

`Tweak.xm` 末尾新增 `%ctor`（延迟 1 秒执行），对三组旧料方法名逐一 `class_getInstanceMethod` 校验，**只记日志，未装任何 replacement**：

| 类 / 方法 | 代码行为 |
|---|---|
| `BDNearbyDataAdapter insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` | `class_getInstanceMethod` 存在 → 记 `data hook exists:`；不存在 → `data hook absent:` |
| `BDNearbyDataAdapter setAdmsArray:` / `setOriginUserAdsArray:` | 同上，逐条记 exists / absent |
| `BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` | 同上 |

**为什么只验不钩**：任务书写明“这三组名字是 5.19.4 时代的，7.50.3 未必还在”，并要求“先验后钩”。我这一轮手里没有 7.50.3 的 class-dump（`objc_meta.txt` 在 Ai-TuTu / TanTa 都不存在，已核），无法在本地确认签名；**贸然 `%hook` 一个可能不存在的 selector 会在加载期抛异常**。所以本轮把“存在性”变成运行日志，Arue 装上后 `BHOverlay.log` 会直接出现 `data hook exists: …` / `data hook absent: …` 六行——下一轮按真实结果再装钩。

### 1.2 §2.3 聊天 header 走的哪条高度路

`BHRemoveDelegatePatch.m` 的 `%ctor` 里新增 `BHProbeChatHeader()`：

- `NSClassFromString(@"BDSessionListHeader1")` 不存在 → 记 `chat header: BDSessionListHeader1 absent`，走 **delegate 高度路**（REV3 的逐行掩码 + reloadData 禁用）；
- 存在 → 对 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:` / `p_updateHeaderHeight` 逐个 `class_getInstanceMethod` 校验，逐条记 `exists` / `absent`；**存在的那几个**换成返回 `0.0` 的实现（聊天 header 内容全清时高度归零）；不存在的跳过。

同时 `BDSessionCallLiveCardView` 现在由 §2.1 的“每次遍历都重设 hidden”粘住（见 1.3）。

### 1.3 §2.1 去重只去重日志

`BHRemoveSweep.m` 两处（`walk:` 与 `inspectSubtree:`）都把原来的 `if (!sub.hidden) sub.hidden = YES;` 改成 **无条件 `sub.hidden = YES;`**——日志仍按类去重（`gBHSweepLogged`），但**动作每次遍历都做**。宿主复位 hidden 也没关系，下一轮遍历立刻再藏。

### 1.4 §1.1–1.3 身边 header 真清零

- 嵌套表 `frame.origin.y` 从 109 改到 **0**（折掉那 109pt 空顶带），高度同时收紧到 `contentSize.height`（兜底未隐藏 cell 行高之和）；**只有值真的变了才写**（`fabs(Δy) < 1 && fabs(Δh) < 1` 就 `continue`）→ 幂等。
- `BDNearbyTopFixView` 不在 header 子视图里 → 直接 return（不清 0）；`contentH <= 1.0` → return。
- **不会循环**：只在 indexPath 首次入缓存时调一次；三处写入都有 1pt 容差；滚动中 return；frame 改动不触发 willDisplay。
- 3 个空 plain `UITableViewCell`：**未做**（见 §3 未闭合第 2 条）——它们是通用类名，任务书要求“按 indexPath/位置或空内容判定”，我这一轮没有可靠的空内容判据（dump 里它们没有子视图但也没有稳定特征），不敢按位置硬杀，如实留到下轮。

### 1.5 §4 两处心形

| 位置 | 怎么认出来的 | 去没去掉 |
|---|---|---|
| 聊天窗口右上 `BDPagView @378,100`（子 `PAGView @0,-234`） | 谓词 `BHSweepHeartView`：类名 `BDPagView` + frame.origin≈(378,100)（±6）+ **父链里有 `BDChat*` / `BDSecurityView` / `BDMessageTableView`**；同窗口另有 `BDPagView @382,2.5` 位置不同，不会误杀 | ✅ 会藏（遍历命中即 `hidden=YES`，日志 `removed BDPagView`） |
| 输入栏心形按钮 `NewKeyBoard` 内 `UIButton @301.5,59` | 谓词 `BHSweepKeyboardHeart`：父链里有 `NewKeyBoard` + `isKindOfClass:UIButton` + frame.origin≈(301.5,59)（±6）；`NewKeyBoard` 自身**不藏**（会连输入栏一起消失） | ✅ 会藏 |

`BDChatHeartSoulmateCell` / `BDPrivateChatSetingController` 两个旧料钩子**没有**用来当心形依据（任务书 §4.3 明确禁止），也没碰 `setSoulmate_enable:`。

### 1.6 §3 首帧

- §3.1：`BHRemoveSweep.install` 末尾 `dispatch_async(main)` 立即 `sweepNow` 一次（不等 activate/didAddSubview）。
- §3.2：`BHRemoveDelegatePatch` 的 specs 新增 `tableView:cellForRowAtIndexPath:`（delegate 实现了才装）→ **比 willDisplay 更早**地 `handleTableCell:`，第一帧就拿隐藏。
- `estimatedHeightForRowAtIndexPath:` 的补实现**没做**（见未闭合）。

### 1.7 §5.2 我的页空白

读 185402 dump（我的页）确认：8 个服务 cell 都在**同一个 `UICollectionView`**（L12）里，`BDMineVipPurchasePrivilegeCardView` 在 `BDMineHeaderView3`（L148 起的头部）内部（L234），**不是独立 cell**。cell 隐藏后 collection 的 section 高度由 delegate 控制——本轮没有拿到 `heightForHeaderInSection` / `sizeForItemAtIndexPath` 的可靠判据（同 §1.4 的空 cell 问题），**未归零**，如实记入未闭合。

### 1.8 §8 探查 `is_filter_ads`

`BHRemoveSweep.install` 里只读探查：`BDVIPPrivilegeConfigModel` → `sharedInstance` → `is_filter_ads`，结果记 `[BHRemove] probe is_filter_ads = 0/1`（类不存在记 `absent`）。**未拨开关**。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 9.1 身边白块≈0 | ⚠️ 部分（嵌套表 y 归 0 已做；空 plain cell 未归零） | 目标高度应≈77pt；3 个空 plain cell 仍在 |
| 9.2 聊天白块≈0、卡粘住 | ⚠️ 部分（粘住已修；header 高度取决于 `BDSessionListHeader1` 方法是否存在） | 运行日志会给存在性 |
| 9.3 我的 VIP 卡首帧不出现、页尾无空白 | ⚠️ 部分（cellForRow 前置能压首帧；页尾空白未处理） | 见 1.7 |
| 9.4 深圳不闪 | ✅ 安装即扫（§3.1） | 真机待确认 |
| 9.5 两处心形 | ⚠️ 静态已证实 / 真机待测 | 位置+父链双判定 |
| 9.6 SuperCall | ⚠️ 未验证 | 104 秒测试里没出现 |
| 9.7 单开关恢复 | ✅ 静态已证实 | REV3 掩码未动 |
| 9.8 滑 10 次不白屏 / 三页切 5 次 | ⚠️ 静态已证实 / 真机待测 | 遍历只 hidden；header 收缩幂等 |
| 9.9 build tag | ✅ `074R6-20261207` | dylib 内可查 |

---

## §3 未闭合项（如实）

1. **数据层去广未落地**：只做了存在性探测。`objc_meta.txt` 不存在（Ai-TuTu、TanTa、GitHub code search 三处 0 命中），无法在本地确认 7.50.3 的方法签名；贸然 `%hook` 可能加载期崩溃。等 Arue 贴回 `data hook exists/absent` 日志再装。
2. **3 个空 plain `UITableViewCell` 未归零**：通用类名、无稳定判据，按任务书“不许按类杀”的要求我没有 hardcode 位置。
3. **我的页页尾空白未归零**：`BDMineVipPurchasePrivilegeCardView` 在 `BDMineHeaderView3` 内，隐藏后头部高度未变；没有 `heightForHeaderInSection` 的可靠判据。
4. **`estimatedHeightForRowAtIndexPath:` 补实现没做**：补了会影响所有未实现该方法、靠 estimated 布局的表，风险高；本轮先用 `cellForRowAtIndexPath:` 前置压首帧。
5. **聊天 header 高度**：`BDSessionListHeader1` 的存在性未真机确认；不存在时依赖 REV3 高度路（本就可用）。
6. **SuperCall**：本轮测试未出现，未验证。
7. **同城活动 / 动态子视图**：仍无 dump，未做，等 Arue 补。
8. **心形两处均按位置判定**：若宿主改了 frame 会失效，需要更稳的判据（例如 PAG 文件名/颜色）。
9. **`is_filter_ads` 只探查未拨**（任务书要求）。