# task-019 复检卡死修复（换机制：批量异步查库 + 超时）

## 一、根因（反汇编实锤，不是猜）

复检卡在**逐条同步查库**这一行：

```c
cur = lookupFn(db, lookupSel, sid, msgId);   // lookupSel = p_messageWithToken:msgId:
```

反汇编 `GJIMDBService p_messageWithToken:msgId:`（imp 0x101c6f920，types `@32@0:8@16Q24`）确认它内部调用：

```
_dispatch_semaphore_create
_dispatch_semaphore_wait      ← 同步阻塞调用线程，等查询在别的队列完成
```

**队列互等链**：
- 复检跑在 `sRecheckQueue`（串行，`com.hush.antirecall.recheck`）。
- 抓取任务 `HushSnapCaptureArrayAsync` / `HushSnapDiagArrayAsync` **也 dispatch_async 到同一个 `sRecheckQueue`**。进聊天时 `updateMessages:` 全量几百条抓取任务排在该队列上。
- 复检循环里对快照每条消息**同步**调 `p_messageWithToken:msgId:`，每条都 `dispatch_semaphore_wait` 阻塞 sRecheckQueue，等一个在 DB 内部队列/主线程完成的查询。
- 逐条阻塞 × 几百条 → 5 秒窗口根本跑不完；完成行永远打不出，`[Snap] 比对` 0 行（第一条查库就堵住，比对日志在查库之后打）。

**为什么 15 次「复检开始」都打出来**：`HushLogger log` 是同步写文件，开始行在 `HushSnapRecheck` 第一行即打；定时器每 5 秒 dispatch_async 一个新复检到 sRecheckQueue，前面卡住的复检一旦 semaphore 等到（或超时返回）就继续，后续 block 得以进入并打开始行——但每条都在查库上耗掉远超 5 秒，永远走不到完成行。

**附带确认**：`p_insertForMessages:`（还原写库）也调 `_dispatch_semaphore_wait` + `_dispatch_semaphore_signal`，同步阻塞——所以还原也必须隔离到专用队列，不能放复检队列。

## 二、修法（方案 a：批量查库 + 异步回调 + 超时，换掉逐条同步查库）

反汇编确认 `p_getAllMessagesWithToken:complete:`（imp 0x101c69978，types `v32@0:8@16@?24`）**不调 dispatch_semaphore_wait**，是纯异步回调方法。据此重写复检：

1. **复检只做快操作**：拷快照 → 按 sid 分组（跳过脏 sid）→ 对每个 sid 发起异步批量查库 → **立即返回**，循环内**零同步查库、零阻塞**。
2. **批量查库**：`p_getAllMessagesWithToken:complete:` 拉该会话全量消息，回调里建 `msgId→消息` 字典，与快照逐条比对（纯内存操作，快）。比对日志、发现撤回日志、回调返回日志都在回调里打。
3. **还原隔离**：`p_insertForMessages:` 同步阻塞，挪到**专用串行队列 `sDbQueue`（com.hush.antirecall.db）**，与复检队列 / 抓取队列完全隔离，绝不互等。
4. **超时兜底**：每次复检发起后用 `dispatch_after(4s)` 在 sRecheckQueue 上打完成行——若还有 sid 未回调打「复检超时跳过」，否则打「复检完成」。**保证每次必打完成行、超时不卡后续**。

### 为什么这个不会再堵
- 复检队列上不再有任何 `dispatch_semaphore_wait`（同步查库全部移除）。
- 批量查库走异步回调，回调在系统给的队列执行，不占复检队列。
- 还原写库（唯一仍同步阻塞的调用）跑在独立 `sDbQueue`，不碰复检/抓取队列。
- 超时兜底保证即使某次回调迟迟不来，复检也必在 4 秒后打完成行并返回，下轮照常。

### 判别日志串（已确认编入 dylib，UTF-16LE）
- `[Snap] 复检开始 库中条数=… 当前sid=…`（循环入口）
- `[Snap] 发起批量查库 sid=… 快照条数=…`（每次查库前）
- `[Snap] 回调返回 sid=… 库中消息=…条 比对=…条 发现撤回=…条`（回调返回后）
- `[Snap] 复检完成 检查=…条 跳过脏sid=…条 发现撤回=…条 耗时=…ms`（循环出口）
- `[Snap] 复检超时跳过 sid=… 未回调=…个 …`（超时兜底，单独一行）

## 三、编包结果

- deb：`com.hush.bluedhush_5.19.4-38+debug_iphoneos-arm64.deb`（143660 字节）
- dylib：`BluedHush.dylib` **860480 字节**（-37 是 858400，+2080 为新逻辑）
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-38+debug_iphoneos-arm64.deb`
- GitHub builds 已更新（只留 -38 这组：deb + dylib + plist，旧的 -37 已删）

## 四、钩子安装数核对

- 119 条拦截钩子未注释安装：`HushRepl_` 出现 238 次 = 119 条（定义+登记各一），全部在装。
- 快照独立安装：**0**（快照抓取仍并入 119 条 replacement 体内，4 个调用点：CaptureArrayAsync×2 / DiagArrayAsync×2 路径）。
- 未动 017 面板修复、未动 018 sid 修复，在 -37 上累加。

## 五、下次真机测试判据（按顺序，任何一步不满足就停，把日志发回）

1. 进聊天**不卡死**（复检不再堵主线程/队列）。
2. 库填满，快照已存 sid 是**真数字**（100938367 之类，不是 0/?/nil）。
3. **每 5 秒一条「复检完成」**（或超时跳过行），且 `检查>0`；`[Snap] 比对` 出现多行、`回调返回` 每轮都有。
4. 让人**撤回一条消息** → 下次复检 `发现撤回>0`。
5. 消息被**还原**（`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`）。
