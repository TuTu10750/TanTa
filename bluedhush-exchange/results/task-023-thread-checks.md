# task-023 GPT 审查 -40：三项线程安全核查（结论：核查1通过，核查2/3不通过 → 修 -41）

## 核查1：completion 队列归属（死锁能/不能发生）—— **通过**

**反汇编证据**（`p_messageWithToken:msgId:` imp `0x101c6f920` + block invoke `0x101c6fa74`）：
- 主函数（imp 0x101c6f920）在**调用者线程**（我们的 `sDbQueue`）执行，逻辑：
  - `0x101c6f988: bl _dispatch_semaphore_create`（建信号量）
  - `0x101c6f990: ldr x23,[x19,#0x8]`（x19=self，x23 = GJIMDBService 的 `[self+8]` ivar）
  - `0x101c6f9e8: mov x0,x23; 0x101c6f9ec: bl objc_msgSend`（把 completion block 派发到 `[self+8]`）
  - `0x101c6f9f8: bl _dispatch_semaphore_wait`（在 sDbQueue 上等信号量）
- completion block 在 **`[self+8]`（GJIMDBService 内部队列/服务，宿主私有）** 执行，signal 信号量。

**死锁结论：不可能发生。**
- `sDbQueue` 是我们 `dispatch_queue_create("com.hush.antirecall.db")` **自建的私有串行队列**，宿主二进制里对它**零引用**，completion 绝不可能被派发到 sDbQueue。
- sDbQueue 等的是 `[self+8]` 队列上的 block，两个不同队列，无循环依赖。
- 结构性保证：宿主不知道 sDbQueue 存在 → 不存在「执行队列等 completion、completion 又需同一队列」的死锁。

## 核查2：4 秒超时后的迟到回调 —— **不通过（已修）**

**-40 原实现的问题**：
- 逐条查库 `p_messageWithToken:msgId:` 是**同步**调用（semaphore_wait 等完成才返回），本身无「异步请求超时后仍在后台跑」的迟到回调。
- 但 -40 的**还原触发在固定 4 秒兜底里**（`dispatch_after(4s)` 里 `dispatch_async(sDbQueue, 还原)`）。若 sDbQueue 逐条查库超过 4 秒仍未全部完成，4 秒兜底会用**当时不完整的 sToRestore** 触发还原 → 迟到发现（4 秒后才查出的）撤回**漏还原**；且 sDbQueue 查库完成后无第二次还原触发。

**修法（-41）**：
- 还原改为在 **`HushSnapRecheckOneSid` 全部 sid 查库完成时触发**（`sDoneSids >= sTotalSids`），此时在 sDbQueue 上，数据完整，直接同步调 `HushSnapRestoreOnDbQueue`。
- 4 秒兜底**只打「复检慢(4秒未全部完成)」告警日志，不再触发还原**。
- 因逐条查库是同步的，完成即数据完整，无迟到回调、无重复还原（`sIntercepted` 集合仍防同 msgId 重复还原）。

## 核查3：NSMapTable 锁与强引用 —— **部分通过（格式已修）**

- **锁保护** ✓：`HushSnapCacheToken` 与 `HushSnapGetTokenForSid` 对 `sTokenBySid` 的所有读写都在 `sSnapLock` 锁内。
- **强引用局部变量** ✓：`HushSnapGetTokenForSid` 在锁内 `id t = [sTokenBySid objectForKey:sid]`，赋给强局部变量 t（ARC retain），释放锁后 t 在查询期间保持有效；`HushSnapRecheckOneSid` 里 `id token = HushSnapGetTokenForSid(sid)` 也是强局部变量。
- **格式一致性** ⚠️→已修：-40 缓存 token 时 sid 用 `stringValue`，快照 sid 用 `longLongValue→%lld`。虽通常一致，但为杜绝数值/字符串/空格失配，-41 统一：`HushSnapCacheToken` 也走 `longLongValue`（非 0 才用）→ `[NSString stringWithFormat:@"%lld", v]`，与快照完全一致。

## 编包结果（-41）

- deb：`com.hush.bluedhush_5.19.4-41+debug_iphoneos-arm64.deb`（144260 字节）
- dylib：`BluedHush.dylib` **860976 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-41+debug_iphoneos-arm64.deb`
- 验证：`复检完成(全部查库完成触发)`、`复检慢(4秒未全部完成)`、`已缓存会话token`、`逐条查库完成` 均编入；`p_getAllMessagesWithToken` = 0（批量方法仍移除）。
- GitHub builds 已更新（只留 -41，旧的 -40 已删）。

## 钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- -39 实例缓存、sDbQueue、4 秒完成行、017 面板、018 sid 未动；未新增安装；启动 sid 缺口不修。

## 最终结论

**-41 放行真机复测。** 三项核查：核查1 通过（结构性无死锁）；核查2 不通过已修（还原改为查库全部完成时触发，4 秒兜底只告警）；核查3 格式已统一。

## 下次真机测试判据（任何一步不满足就停，把日志 + .ips 发回）

1. 进聊天**不闪退**；日志出现 `[Snap] 已缓存活DB实例`。
2. 复检不再持续「无db实例 跳过」；层①②③通过；`[Snap] 层③发起逐条查库 sid=… token=<类名> ptr=…`（token 是会话对象类名，不是 __NSCFString/NSTaggedPointerString）；`逐条查库完成 比对>0`；`[Snap] 比对` 多行；**连续多轮复检不卡死**（验证核查1）。
3. 让人真撤回一条**新的**消息 → 下次复检 `发现撤回>0` → 消息被还原（`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`）；**超时后没有重复还原、没有漏还原**（验证核查2）。
4. 重点观察：`已缓存会话token` 的 class 是否会话对象；三个缓存点 ptr 是否一致；弱引用释放后有无反复 nil。
