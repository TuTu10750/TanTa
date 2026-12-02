# task-028 GPT 暂缓 -45：锁结构重入核查（结论：两问全过 → -45 直接放行，不改代码）

## 一、两问逐项回答 + 代码证据

### Q1：`HushSnapSetCurrentSid` 持 sSnapLock 时，调用的清理函数是否会再次获取 sSnapLock？—— **不会（无重复加锁）**

逐行说明锁的获取/释放：

- `HushSnapSetCurrentSid`（HushAntiRecallSnapshot.m:127）：
  - **132 行** `[sSnapLock lock];`（获取锁）
  - 133 行 `changed = ...`
  - 134 行 `sCurrentSid = [sid copy];`
  - **136 行** `HushSnapPruneTokensExceptLocked(sid, &before, &removed, &after);`（持锁调用清理）
  - **138 行** `[sSnapLock unlock];`（释放锁）
- `HushSnapPruneTokensExceptLocked`（114 行定义）：
  - 函数体 115–124 行：`sTokenBySid.count` / `keyEnumerator` / `removeObjectForKey` / 输出参数赋值——**全程无 `[sSnapLock lock]` / `[sSnapLock unlock]`**（已 grep 确认：114 行定义后到 132 行之间没有任何 sSnapLock 操作；132/138 是 SetCurrentSid 的）。
  - 函数名带 `Locked` 后缀，语义即「调用方必须已持锁，本函数不再加锁」。

**结论：清理函数内部不再获取 sSnapLock，SetCurrentSid 只加锁一次（132）、释放一次（138），无重复加锁、无死锁。** ✓

### Q2：`HushSnapCacheToken` 的 sid 比较和 setObject 是否处于同一临界区？—— **是（同一临界区，中间无解锁）**

逐行说明（HushAntiRecallSnapshot.m `HushSnapCacheToken`）：

- **79 行** `[sSnapLock lock];`（获取锁）
- **81 行** `if (!sCurrentSid || ![sid isEqualToString:sCurrentSid]) {`（sid 比较，在锁内）
  - 83 行 `[sSnapLock unlock];`（**仅拒绝分支**：比较不通过时解锁并 return，此路径不写入）
- **88 行** `[sTokenBySid setObject:token forKey:sid];`（写入，仍在锁内）
- **91 行** `[sSnapLock unlock];`（正常路径释放锁）

**结论：sid 比较（81 行）与 setObject（88 行）在 79–91 同一临界区内，两次操作之间没有解锁（唯一解锁在 83 行是拒绝分支，之后直接 return 不执行 setObject）。比较-写入原子。** ✓

## 二、判定

**两问全部成立（有代码证据，不存在重复加锁）→ 按 instructions 第3条：-45 直接放行，不改代码、不编包。**

- Q1：`HushSnapPruneTokensExceptLocked` 无内部加锁，SetCurrentSid 持锁调用，无重入死锁。
- Q2：CacheToken 的 sid 比较与 setObject 同一临界区，原子。

## 三、钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- 冻结项未动（本任务未改任何代码）。

## 四、最终结论

**放行真机复测的版本号：-45**（deb `com.hush.bluedhush_5.19.4-45+debug_iphoneos-arm64.deb`，dylib 861760 字节，已在 GitHub builds/）。本轮未改代码、未编包。

## 五、下次真机测试判据（三级，任何一级不满足就停，把日志 + .ips 发回）

- **第一级 token 缓存恢复**：写入后读取**命中**，token 非 nil、类正确（GJIMSessionToken）；出现 `token写入拒绝` 为预期拦截行为；清理日志齐全（会话切换前后缓存条数、清理的 sid、剩余条数）。
- **第二级数据库查询恢复**：逐条查库实际执行，查询成功数增加，结果合理；不卡主线程/复检队列。
- **第三级快照比对恢复**：比对实际完成，出现有效比对记录；能识别快照有、库中消失的消息；还原写库成功。
- **最终功能级**：现发、现撤一条**新的**消息 → 下次复检 `发现撤回>0` → `[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`。**没有真实撤回事件不能宣称功能验收通过；缓存恢复不等于功能已修复。**
- 重点观察：五处诊断日志齐全；map 指针写读一致；弱改强后读取命中；切换到另一个聊天再回来旧会话 token 是否被清理、新会话 token 是否正常；三个缓存点 ptr 是否一致；**切换会话时不卡死、不闪退**（锁结构运行时验证）。
