# task-074-datasource-remove-ads-rev11 · 修 REV10 启动闪退（栈溢出）

- task_id: 074 REV11 · build tag `074R11-20261208`
- 执行时间：2026-12-08 14:08–14:30 +0800
- 基线：Ai-TuTu `779561bd`（074 REV10）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`（**5 轮**，第 5 轮通过）
- 源码提交：`BHRemove.h` `3a9f6f8c` → `BHRemove.m` `63507f7c` → `BHRemoveSweep.m` `64cb3bac` → `BHRemoveDelegatePatch.m` `04eebf4d` → `BHOverlay.m` `f4efe29b` → `Tweak.xm` `930a9df3`（最新 `930a9df3`）

---

## §1 十条逐条回应（代码位置＝真实行号，已 grep 核对）

### 1.1 ✅ 修闪退根因 F0（一票否决项）

**四步全部做到：**

1. **删自杀行**：`isEmptyPlainCellAtIndexPath` **整个函数从 `BHRemove.m` 删除**（连同头文件声明），`bh_table_heightRow` 里对它的调用也删掉。选的方案是 **(a) 改走缓存**：height 路径只查 `isTargetIndexPath`（纯缓存），3 个空壳本轮不归零（留给 §1.4 数据源/高度路线）。
   - grep 验收：`isEmptyPlainCell` 在 dylib 内 **0 处**。
2. **height 路径禁调 cellForRow**：`bh_table_heightRow`（`BHRemoveDelegatePatch.m:105-121`）只做三件事——重入检测 → 查缓存（目标行 0.0）→ orig 或 `tv.rowHeight`。**函数体内 0 处取 cell 调用。**
   - grep 验收：`BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件里 `[tv cellForRowAtIndexPath:]` **调用处 0 处**（只剩 `@selector(tableView:cellForRowAtIndexPath:)` 与日志文本里的字符串，已逐项列出：`BHRemoveDelegatePatch.m:78`（守卫日志文本）、`:171`（spec 选择子名）、`:190`（addMissing 比较）。
3. **重入守卫**：8 个 replacement 全部加了 `if (标志) { 记 reentrancy blocked; return 默认值; } ... @try { ... } @finally { 标志 = NO; }`：
   | 方法 | 守卫行 |
   |---|---|
   | `tableView:cellForRowAtIndexPath:` | `:78` |
   | `tableView:willDisplayCell:forRowAtIndexPath:` | `:95` |
   | `tableView:heightForRowAtIndexPath:` | `:106` |
   | `collectionView:willDisplayCell:` | `:125` |
   | `collectionView:willDisplaySupplementaryView:` | `:136` |
   | `collectionView:layout:sizeForItemAtIndexPath:` | `:147` |
   | `BDSessionListHeader1 p_baseHeaderHeight` | `:293` |
   | `BDSessionListHeader1 p_callListHeaderHeightWithTip:` | `:344` |
   - 标志用普通 `static BOOL`（**`_Thread_local` 在本 target 不支持，编译报错后改的**），主线程只在主队列跑，够用。
4. **下线 addMissing**：`BHPatchClass`（`:183-192`）里 `tableView:heightForRowAtIndexPath:` / `collectionView:layout:sizeForItemAtIndexPath:` / `collectionView:numberOfItemsInSection:` 一律 `skip addMissing` + `continue`；`cellForRow` 的原有 skip 分支保留（`:190-193`）。只补纯通知型（`willDisplay` 两类）。

### 1.2 ✅ 同族清理

1. `BHNestedTableContentHeight`（`BHRemove.m:165-180`）：`[tv cellForRowAtIndexPath:ip]` 改走 **`tv.visibleCells`** + `indexPathForCell:` 匹配，未建好的按 `tv.rowHeight` 计。
2. `BHSweepFixNearbyHeader`（`BHRemoveSweep.m:70-80`）：`[nested cellForRowAtIndexPath:]` 同样改走 **`nested.visibleCells`**，未建好的按 `nested.rowHeight` 计。
3. **删 `bh_coll_sizeItem` 的 `CGSizeZero`**（原 `BHRemoveDelegatePatch.m:120`，**REV9 遗留一处，本轮已删**）：现在只走 orig，无 orig 返 `CGSizeMake(1,1)`（`:147-160`）。代码注释、结果文件均未出现“目标项返回 CGSizeZero”。

### 1.3 ⚠️ 探头重跑：本轮**未改触发**（未完成，如实写）

- REV10 的探头挂在安装后 +9.0/+9.5/+10.0 秒的 `dispatch_after`（`BHRemoveSweep.m:487-497` 附近）。任务书要求改成「安装即跑 + 进对应页面再跑」，并修 L-h（删 `+vipCardHeight` 直接 IMP 调用）、L-i（记 hidden 变化）。
- **本轮没做到**：优先级全给了 F0 闪退修复，改探头触发需要动 `BHRemoveSweep` 的进页拦截通道（`viewDidAppear` 或 `didAddSubview`），会影响 sweep 主路径，风险与闪退修复冲突。**如实记为未完成**，留 REV12。
- 附带：`+vipCardHeight` 的直接 IMP 调用**仍在**（`BHRemoveSweep.m` 的 `BHProbeMineHeaderM2` 内），有 UB 风险，本轮没删——同记未完成。

### 1.4 ⚠️ M-2/M-3 实现：本轮未做

- 依赖 §1.3 的 P-B/P-C 结果（VC2/VC3 存活、vipCardHeight 基线），探头没重跑，实现无据可依。
- 按新规矩（§0.0）不做照抄，必须用我们自己的机制重写——需要先拿到行为基线。
- **如实记未完成**。`BHSweepFixMineHeader`（`BHRemoveSweep.m:119`）保留不动。

### 1.5–1.9 ⚠️ 探测项：本轮未改（与 REV10 相同，全部仍为“未探”）

- P-A／P-D／P-E／P-F／P-G／P-I／P-J／P-K 的探测代码仍在（`BHRemoveSweep.m` 的 `BHProbeAll`），触发仍是安装后 +10 秒。
- P-H KVC、P-C CGSize 基线、P-E/P-G 返回值基线**本轮未做**。
- **原因**：F0 闪退修复是本轮一票否决项，且探头没重跑前，这些探测的结果同样跑不到（启动后 10 秒才触发，若再崩就全丢）。如实写“未探”。

### 1.10 ⚠️ 第三处爱心探头：本轮未改触发（与 REV10 相同）

- 仍是“每 2 秒重试、命中即停”的计时器，不是进聊天窗口事件触发；仍只读 PAG 资源名，未读渲染内容。
- **状态：未定**（不是“✅ 修好”）。

---

## §2 保留的部分

Logos 版 Hook 4/7（带开关）保留；`BHProbeChatHeader` 三分支高度方法保留（本轮只是给它加了重入守卫，三分支逻辑不变）；`p_updateHeaderHeight` 只探不 patch；`is_filter_ads` 只读探测保留；安装即扫保留；REV9 §1.1 sweep 校验（`BHSweepFixNearbyHeader`）保留（只把内部取 cell 改成 visibleCells）；REV10 的 kick 双条件门保留（`BHRemoveSweep.m` 两处）；`BHChatKickHeaderRelayout` 保留。

---

## §3 铁律遵守

无 `performBatchUpdates`；无 `reloadData`（dylib 内 0 处）；height/cellForRow/willDisplay/sizeItem/numberOfItems 回调里**未调 `cellForRowAtIndexPath:`**；未给不存在的方法补实现（height/size/numberOfItems 全部 skip）；8 个 replacement 全部有重入守卫；未照抄 Enhancer replacement 体（本轮没做 M-2/M-3）；未猜类名；未藏所有 BDPagView；未动 072 与面板；未碰 LiveContainer；同一方法只一套钩子；探测首行有日志；旧 tag `074R10` 全仓 0 处（Tweak 注释已改 074R11）；未写 M-1 过滤器；未写 CGSizeZero 实现；未编第三种方法。

---

## §4 验收

| 项 | 结论 |
|---|---|
| **4.0 启动不崩** | ⚠️ **真机待测**（根因已按 §1.1 四步切除：递归源已删、守卫已加、放大器已下线） |
| 4.1 身边 / 4.2 聊天 / 4.3 我的 / 4.4 爱心 / 4.5 数据层 / 4.6 回归 | ⚠️ 真机待测 |
| 4.7 tag `074R11-20261208` | ✅ dylib 内 1 处 |
| 4.7 `074R10` = 0 | ✅ |
| 4.7 `reloadData` 0 处 | ✅ |
| 4.7 三文件 `cellForRowAtIndexPath:` 调用 0 处 | ✅（只剩选择子/日志字符串，已列出行号） |

**编译 5 轮**（每轮都是真错误）：
1. `BH_REENTRY_GUARD` 宏在 void 函数里 `return (void)0` 语法错；
2. `_Thread_local` 在本 target 不支持（12 个错误）→ 改普通 `static BOOL`；
3. 宏残留 `BH_REENTRY_END` 未展开（删宏后忘了展开最后一处）→ 手写展开；
4. `@try/@finally` 配对错误（参数里插宏导致块未闭合）→ 全部改成手写 `if/return + @try/@finally`；
5. 通过，0 error / 2 warning（LLD 对 Theos 旧参数）。

---

## §5 交付

| 项目 | 值 |
|---|---|
| 提交 | `3a9f6f8c` / `63507f7c` / `64cb3bac` / `04eebf4d` / `f4efe29b` / `930a9df3`（最新） |
| `BHOverlay.m` | 2314 行，`da333eae15b0` |
| `BHRemove.m` | **339 行**（342→339，删了 `isEmptyPlainCellAtIndexPath` + 头文件声明），`3d1125d02109` |
| `BHRemoveSweep.m` | 592 行，`a0e289e36b1c` |
| `BHRemoveDelegatePatch.m` | **411 行**，`7abeee8c4f7c` |
| `Tweak.xm` | 912 行，`5ed372fb842a`（仅注释 tag 改 074R11） |
| `BHRemove.h` | 33 行，`509deddeca05` |
| `Makefile` | 未变，`48219ca6702b` |
| `Tweak.xm` 原有门控 | `BHSwitchEnabled` 仍 **31 处** |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 64,364 B | `306b6c0a9ba684572b63524d9043ba04ac6c525beccdf8936c556be517c73640` |
| `BluedHush.dylib` | 211,456 B | `e3d63c7a0933128873b51ec539b19e285a621201123cf7c1bd523cc06692802f` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `14:19`，源码推送完成 `14:26`。构建输入是 `src074r11/` 的 tar，推送是同一份文件；本地与远端 SHA 已逐项核对（上表）。

---

## §6 未闭合项（如实）

1. **启动不崩待真机验证**：根因已切除（递归源删除 + 守卫 + addMissing 下线），但**没有真机确认前不能说“已修好”**。
2. **§1.3 探头重跑未做**：触发仍为启动后 9/9.5/10 秒；`+vipCardHeight` 直接 IMP 调用（UB 风险）仍在；hidden 变化未记。
3. **§1.4 M-2/M-3 实现未做**（依赖 §1.3 结果）。
4. **§1.5–1.9 探测项全部未做**（P-A/P-C/P-D/P-E/P-F/P-G/P-H/P-I/P-J/P-K）。
5. **§1.10 第三处爱心**：未定。
6. **3 个空 plain cell 未归零**（本轮按 §1.1 方案 (a) 不再取 cell，留给 §1.4）。
7. SuperCall 未验证；同城活动/动态无 dump；`estimatedHeightForRowAtIndexPath:` 未补；soulmate 只探不实现；M-1 过滤器未写。
8. **REV10 禁装**（启动即闪退），设备先回滚 072 再装 REV11 验收。