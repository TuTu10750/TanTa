# task-027 GPT 暂缓 -44：token 缓存生命周期竞态核查（结论：Q1/Q3 不成立 → 修 -45）

## 一、四问逐项回答 + 代码证据

### Q1：`HushSnapCacheToken` 写入时是否检查写入 sid == 当前 sid？—— **不成立（-44 缺此检查）**
- -44 的 `HushSnapCacheToken`（HushAntiRecallSnapshot.m）在 `sid = HushSnapSidKey(sidObj)` 后**直接 `setObject:token forKey:sid`，无任何 sid == sCurrentSid 校验**。
- 这是竞态缺口：旧会话延迟写入可直接进 map。

### Q2：该检查与会话切换清理是否一致同步保护？—— **锁一致，但缺检查**
- -44：`HushSnapCacheToken` 用 `sSnapLock`，`HushSnapPruneTokensExcept` 用 `sSnapLock`（同一把锁），但**没有 sid 校验**，所以"检查与清理一致"无从成立。且 `sCurrentSid` 的更新（`HushSnapSetCurrentSid`）当时**不在 sSnapLock 内**（裸赋值），校验即使加也不原子。

### Q3：是否存在旧会话延迟写入在清理后重新进 map 的路径？—— **成立（-44 有竞态）**
- `HushSnapCacheToken` 唯一调用点：`Modules/HushAntiRecall.m:1179`，在 `HushRepl_GJIMDBService_p_messageWithToken_msgId_` 钩子内（宿主调 `p_messageWithToken:msgId:` 时触发），**调用线程 = 宿主 DB 查询线程（任意后台线程）**。
- 竞态场景：当前 A → 切到 B（`SetCurrentSid` 清理删 A、保留 B）→ A 的延迟 DB 回调执行 `HushSnapCacheToken(A的token)` → 无 sid 校验 → `setObject:A forKey:A` → **A 被放回 map**，破坏"只保留当前会话"，延长旧 token 生命周期。

### Q4：map 的读/写/清理是否全部同一把锁？—— **成立**
- 读 `HushSnapGetTokenForSid`：`sSnapLock`；写 `HushSnapCacheToken`：`sSnapLock`；清理 `HushSnapPruneTokensExcept`：`sSnapLock`。**同一把锁 ✓**（但 sCurrentSid 变量本身 -44 未纳入锁保护）。

**判定**：Q1 不成立、Q3 成立 → 按 instructions 第6条**只修这个生命周期竞态**，编 -45，不动其他冻结项。

## 二、修了什么（-45，只修生命周期竞态）

1. **写入侧加当前 sid 校验**（Q1）：`HushSnapCacheToken` 在 `sSnapLock` 内，`if (!sCurrentSid || ![sid isEqualToString:sCurrentSid])` 则**拒绝写入**，打日志 `[Snap] token写入拒绝 sid=… ≠ 当前sid=…（旧会话延迟写入）`，return。
2. **统一锁保护**（Q2/Q4）：`sCurrentSid` 的更新与清理全部纳入 `sSnapLock`：
   - `HushSnapSetCurrentSid`：锁内更新 sCurrentSid + 判断 changed + 锁内清理（`HushSnapPruneTokensExceptLocked` 无锁内部版，避免 NSLock 重入死锁），锁外打清理日志。
   - `HushSnapCurrentSid()` 改为锁内读。
   - 写入校验（CacheToken 锁内读 sCurrentSid 比较）与清理（SetCurrentSid 锁内改 sCurrentSid）在**同一把 sSnapLock** 下互斥 → 消除"清理后延迟写入"竞态。
3. **不动的部分**：实例缓存、sDbQueue、完成计数 HushSnapMarkSidDone、4 秒完成行、017/018 全未动；五处诊断日志保留；清理日志保留；未启用后备路线；未混入原版四项差异。

**修复后时序保证**：切到 B 时锁内 sCurrentSid=B、清理删 A；A 的延迟写入在锁内校验 `A != B` → 拒绝。即使 A 写入与切 B 并发，锁保证二者串行：要么 A 先写（当时 sCurrentSid=A，合法，随后被切 B 清理删掉），要么切 B 先（sCurrentSid=B，A 写入被拒）。**任何顺序都不会让 A 残留在 map。**

## 三、编包结果（-45）

- deb：`com.hush.bluedhush_5.19.4-45+debug_iphoneos-arm64.deb`（145666 字节）
- dylib：`BluedHush.dylib` **861760 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-45+debug_iphoneos-arm64.deb`
- 验证：`token写入拒绝`、`token缓存清理`、五处诊断日志编入；`p_getAllMessagesWithToken` = 0。
- GitHub builds 已更新（只留 -45，旧的 -44 已删）。

## 四、钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- 冻结项未动。

## 五、最终结论

**-45 放行真机复测。** Q1/Q3 竞态已修（写入 sid 校验 + sCurrentSid/清理统一锁），Q4 锁一致性保持，Q2 随 Q1 修复成立。

## 六、下次真机测试判据（三级，任何一级不满足就停，把日志 + .ips 发回）

- **第一级 token 缓存恢复**：写入后读取**命中**，token 非 nil、类正确（GJIMSessionToken），map 指针和 sid 一致；清理日志齐全（会话切换前后缓存条数、清理的 sid、剩余条数）；**若出现 `token写入拒绝`，说明旧会话延迟写入被正确拦截**（预期行为，非故障）。
- **第二级数据库查询恢复**：逐条查库实际执行，查询成功数增加，结果合理；不卡主线程/复检队列。
- **第三级快照比对恢复**：比对实际完成，出现有效比对记录；能识别快照有、库中消失的消息；还原写库成功。
- **最终功能级**：现发、现撤一条**新的**消息 → 下次复检 `发现撤回>0` → `[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`。**没有真实撤回事件不能宣称功能验收通过；缓存恢复不等于功能已修复。**
- 重点观察：五处诊断日志齐全；map 指针写读一致；弱改强后读取命中；**切换到另一个聊天再回来，旧会话 token 是否被清理、新会话 token 是否正常、有无 `token写入拒绝` 误伤当前会话**；三个缓存点 ptr 是否一致。
