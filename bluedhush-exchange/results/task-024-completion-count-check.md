# task-024 GPT 审查 -41：完成计数核查（结论：核查1/3通过，核查2/4有隐患 → 修 -42）

## 四项核查结果（逐项附证据）

### 核查1：sTotalSids 赋值位置与时序 —— **通过**
- `sTotalSids = bySid.count` 在 `@synchronized(sPendingSids)` 块内一次赋值（源码「初始化本轮共享状态」块）。
- 该块在**所有 `dispatch_async(sDbQueue)` 入队之前**执行（初始化块 → 然后 for 循环入队）。
- 查询执行期间 `HushSnapRecheckOneSid` 只读 sTotalSids，不写。**时序正确，查询期间不变。**

### 核查2：每 sid 只计数一次 —— **-41 有隐患，已修**
- -41 原代码：完成时 `@synchronized(sPendingSids){ [sPendingSids removeObject:sid]; sDoneSids++; }`，`sDoneSids++` **无条件自增**，未检查 removeObject 是否真的移除了。
- 当前调用路径下每 sid 只 dispatch 一次，实际不会重复；但**代码层无去重保护**，若将来重复入队会提前达标。
- **-42 修**：统一到 `HushSnapMarkSidDone`，锁内 `if ([sPendingSids containsObject:sid]) { removeObject; sDoneSids++; }`，显式去重，重复完成不计数。

### 核查3：计数与还原触发状态的保护 —— **通过（-42 进一步收敛）**
- `sDoneSids`/`sTotalSids`/`sPendingSids` 读写都在 `@synchronized(sPendingSids)` 内；`sToRestore` 用 `@synchronized(sToRestore)` 独立锁，各自加锁无竞争。
- `HushSnapRecheckOneSid` 全在 sDbQueue 串行执行，计数天然串行，再加锁双保险。
- -42 把「算 allDone + 触发还原」也收进 `HushSnapMarkSidDone` 单点，避免多路径状态不一致。

### 核查4：无 token 跳过是否计入完成数 —— **-41 有 bug，已修**
- -41 原代码：无 token 跳过分支 `@synchronized(sPendingSids){ removeObject; sDoneSids++; } return;` —— **计入了完成数**（不会永远等不到全部完成 ✓），**但 `sDoneSids++` 后不检查 allDone → 不触发还原**。
- **Bug**：若最后一个完成的 sid 走的是跳过分支（无 token / 无 selector），`sDoneSids` 达到总数但还原永不触发 → **漏还原**。
- **-42 修**：跳过分支也调 `HushSnapMarkSidDone`，与正常完成走同一路径（去重 + 算 allDone + 触发还原）。三处完成路径（无token跳过 / 无selector / 正常完成）全部统一。

## 修了什么（-42）

- 新增 `HushSnapMarkSidDone(id db, NSString *sid)`：锁内去重计数 + 算 allDone，锁外 allDone 时触发还原。
- 三处完成路径（无 token 跳过、无 selector、正常完成）全部改为调它。
- 结果：①每 sid 只计数一次（去重）；②无 token 跳过也计入完成数且能触发还原（不再漏还原）；③计数与还原触发单点收敛。

## 编包结果（-42）

- deb：`com.hush.bluedhush_5.19.4-42+debug_iphoneos-arm64.deb`（144256 字节）
- dylib：`BluedHush.dylib` **861136 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-42+debug_iphoneos-arm64.deb`
- 验证：`复检完成(全部查库完成触发)`、`逐条查库跳过` 编入；`p_getAllMessagesWithToken` = 0。
- GitHub builds 已更新（只留 -42，旧的 -41 已删）。

## 钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- -39 实例缓存、sDbQueue、4 秒完成行、017 面板、018 sid 未动；未新增安装；启动 sid 缺口不修。

## 最终结论

**-42 放行真机复测。** 核查1/3 通过；核查2（去重）与核查4（无token跳过漏还原）的隐患已在 -42 修复。

## 下次真机测试判据（任何一步不满足就停，把日志 + .ips 发回）

1. 进聊天**不闪退**；日志出现 `[Snap] 已缓存活DB实例`。
2. 复检不再持续「无db实例 跳过」；层①②③通过；`[Snap] 层③发起逐条查库 sid=… token=<类名> ptr=…`（会话对象类名，非 __NSCFString/NSTaggedPointerString）；`逐条查库完成 比对>0`；`[Snap] 比对` 多行；**连续多轮复检不卡死**；**有 sid 无 token 时复检仍能正常完成、不卡住等全部完成**（验证核查4）。
3. 让人真撤回一条**新的**消息 → 下次复检 `发现撤回>0` → 消息被还原（`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`）；**超时后没有重复还原、没有漏还原**。
4. 重点观察：`已缓存会话token` 的 class 是否会话对象；三个缓存点 ptr 是否一致；弱引用释放后有无反复 nil。
