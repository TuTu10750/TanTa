# task-074-datasource-remove-ads-rev3 · REV2 三个残留缺陷修复

- task_id: 074 REV3 · build tag `074R3-20261207`
- 执行时间：2026-12-07 18:32–18:45 +0800
- 基线：Ai-TuTu `3d22a2b9`（REV2）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码最终提交：`80e26b90`（链 `a676058f` BHRemove.h → `afd59d7b` BHRemoveDelegatePatch.m → `0590d598` BHOverlay.m → `99fbaf3c` Makefile → `80e26b90` BHRemove.m）

---

## §1 三个缺陷逐条修（父侧要求的四项“写清”）

### ① orig 现在按什么存、子类实例怎么调到原实现

| 环节 | REV2 | REV3 |
|---|---|---|
| 存 | `NSMapTable<"类名::selector", IMP>`，键是**运行时类** | `NSMapTable<"定义方类名::selector", IMP>`，键是 **`BHDefiningClass()` 找出的定义方类** |
| 查 | `BHOrigIMP([self class], _cmd)`，只查自己这一层 | `BHOrigIMPForInstance(self, _cmd)`：从 `[self class]` **沿 superclass 链往上查**，直到命中定义方存的那份 |
| patch 落点 | 直接 `method_setImplementation(m, …)`——`m` 可能是继承来的，等于改了**基类**方法表 | 先找定义方类：`defCls == cls` → `method_setImplementation`；`defCls != cls` → **`class_addMethod(cls, sel, imp, types)`，只给子类加一份实现，不动父类** |
| 子类继承已 patch 父类 | skip（对） | skip（保留），但**运行时能查到 orig**（沿链找到父类存的那份），不再 NULL |
| 查不到 orig 时的回退 | 高度 → `tv.rowHeight`；size → `CGSizeMake(1,1)`；willDisplay → 什么都不做 | 同左（回退值写在这里：高度 `tv.rowHeight`、size `1×1`、willDisplay 无副作用） |

**为什么这次子类实例不会再丢原实现**：orig 存在**定义方类**名下；子类实例调用 `bh_*` 时 `[self class]` 是子类，沿 superclass 链走到定义方类就能命中。同时因为 `class_addMethod` 只加在子类上，**兄弟子类不受影响**。

### ② 缓存每行怎么带开关

- `gBHTargetRows` 的值类型从 `NSMutableSet<NSString*>` 改成 **`NSMutableDictionary<"section/row", @(BHGroupMask)>`**。
- `BHGroupForClass()` 把 18 个类映射成 `BHGroupDatingBanner` 或 `BHGroupCarousel`；`markTarget:group:container:indexPath:` 存进字典时带上该 mask。
- `isTargetIndexPath:` 取出**该行自己的 mask**，调 `BHGroupSwitchOn(mask)`：只看这一行归属的那个开关，关了 → 从字典里剔除并返回 NO（走原实现）。
- **REV2 那段永远跑不到的复核已删除**，替换成真正会执行的“逐行开关判定 + 剔除”。
- 效果：只关 `no_dating_banner`（留 `no_carousel`）→ 交友类行恢复、轮播行仍去；反之也一样。不重启 App，重进页面即恢复。

### ③ 脏条目怎么自我清理

- willDisplay 的非目标分支里调 `purgeIfDirty:container:`：如果该 indexPath 在缓存中、但这次展示的 cell **不是**目标类 → 把该条目从字典剔除，记一行 `purge dirty ip=<s/r> on <容器类>`，并对该容器做一次**有界重查**（复用 §1.4 的触发器）。
- 为什么不会误清还没展示的目标行：**清理只在 willDisplay 拿到的那个具体 indexPath 上做**——那行已经展示过了、而且展示的不是目标类，说明内容确实换人了；没展示过的行不会走到这里，缓存原样保留。

### ④ 首屏触发器滚动中还消不消耗

- **不消耗**。`BHKickRelayoutIfNeeded:` 第一步就判 `isTracking || isDragging || isDecelerating`，命中直接 `return`——**在更新 `gBHLastCount` 之前返回**，所以这次不算“用完一次”，等停止滚动后下一次目标行入缓存时仍会触发。
- 计数闸仍在：目标数（字典 count）与上次相同就不再触发；每次触发只做一次 `beginUpdates/endUpdates`（TableView）或 `invalidateLayout`（CollectionView），**不 reloadData**。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 日志有 `[BHRemove] removed <类名>` | ⚠️ 静态已证实 / 真机待测 | delegate swizzle 链路不变 |
| 2.2 无留白（含首屏第一帧） | ⚠️ 部分 | 首屏第一帧仍按原高画一次，第二帧塌；REV3 的滚动不消耗让“首屏”更容易在静止后立刻塌，但首帧本身没变 |
| 2.3 聊天列表不许整页塌没 | ✅ 静态已证实 | 补充视图只藏自己，不进 indexPath 缓存 |
| 2.4 下拉刷新 3 次正常行不消失 | ✅ 静态已证实（逻辑） | 脏条目自我清理 + 有界重查 |
| 2.5 只关一个开关重进页面即恢复 | ✅ 静态已证实 | 逐行 mask 判定 |
| 2.6 正常行不消失、无无界循环 | ✅ 静态已证实 | 清理只在具体 ip 上做；计数闸 |
| 2.7 面板 / 拖动 / 轨迹 / 三击正常 | ✅ 未改动 | 072 代码一行未动 |
| 2.8 build tag `074R3-20261207` | ✅ | dylib 内可查 |

---

## §3 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `80e26b90`（最终） |
| `BHOverlay.m` | 2310 行，SHA-256 前 12 `be2590e132b5` |
| `BHRemove.m` | 235 行，SHA-256 前 12 `b64d2ab41069` |
| `BHRemoveDelegatePatch.m` | 179 行，SHA-256 前 12 `0fee557ec095` |
| `BHRemove.h` | SHA-256 前 12 `6b78991f258b` |
| `Tweak.xm` 未动 | `5393c47c8f78…`，`BHSwitchEnabled` 31 处 |
| `Makefile` | 未变，SHA `96552be6cf7c` |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 50,282 B | `ee2da9f15ad04c0bdb8dc026559f3c22eb79b8a3ce8d4e478c6a870a1249dcdb` |
| `BluedHush.dylib` | 176,100 B | `5ede92f5495714b08583a10a943d0716db1c1530bf828f05c2e431721b184d6a` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建 `18:37`，源码最终提交 `18:44`。构建输入是 `src074r3/` 的 tar，提交也是同一份文件；本地与远端 SHA 已逐项核对（上表）。**严格说构建早于最终提交 7 分钟。**

**编译 3 轮**：
1. `BHRemove.h` 里 `markTarget:group:` 参数写成 `NSUInteger`、实现里写 `BHGroupMask` → `-Werror,-Wmismatched-parameter-types`；改成统一 `BHGroupType`。
2. `[self markTarget:cell container:tv indexPath:ip group:g]` 选择器顺序与声明不符 → 改成 `[self markTarget:cell group:g container:tv indexPath:ip]`。
3. 通过，0 error / 2 warning（LLD 对 Theos 旧参数的提示）。

另外推送时 `BHRemove.m` 遇到 6 次 `URLError`（GitHub 侧网络抖动），重试后以 `80e26b90` 单独提交补上；已回读确认远端内容与本地一致。

---

## §4 未闭合项（如实）

1. **真机未测**：2.1 / 2.2 / 2.4 / 2.5 都是行为项。
2. **首屏第一帧仍按原高画一次**（height 查询早于 willDisplay）。REV3 让“滚动中不消耗触发机会”，静止后会更早塌，但首帧本身没解决——要彻底解决需要覆盖 `estimatedHeightForRowAtIndexPath` 或宿主的行高缓存，下一轮再看。
3. **收窄条件（delegate 类名含 BDNearby/BDSession/BDMine/BDChat）可能漏**：日志里没有 `delegate patched: <类名>` 即可判断。
4. **深圳入口 / 我的页蓝卡 / 呼唤 + 超级曝光**：仍未定位，等新 dump。
5. `+resetCache` 仍为预留 API（无调用点），实际恢复依赖逐行 mask 判定，已够用。