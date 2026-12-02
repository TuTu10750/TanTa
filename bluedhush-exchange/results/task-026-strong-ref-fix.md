# task-026 -43 诊断确认 H1：缓存改强引用 + 清理机制，编 -44

## 一、改了什么、为什么（强引用改造 + 清理机制）

**根因确认（-43 真机日志）**：H1 证实——弱引用缓存写入 2 秒后失效。日志证据链：写入前 token 有效（ptr=0x15b855980 class=GJIMSessionToken sessionId=__NSCFNumber 100938367）→ 写入后 map=0x14265a680 条数=1 键=100938367 → 2 秒后读取时 map=0x14265a680 查询键=100938367（同一 map、同一键）→ 读取结果 命中=否 值nil=是 map条数=1（表里有记录，值已失效）。H2/H3 运行时反证排除（map 指针一致、键一致、表里仍有记录）。

**改动（只改缓存所有权及生命周期）**：
1. `sTokenBySid`：`strongToWeakObjectsMapTable` → **`strongToStrongObjectsMapTable`**（唯一所有权语义改动）。
2. 新增 `HushSnapPruneTokensExcept(NSString *keepSid)`：按 sid **精确清理**，只保留 keepSid，遍历 keyEnumerator 删除其他。**已取出的局部强引用不受影响**（map 删除不影响已 retain 的对象，正在执行的查询可正常结束）。
3. 会话切换触发清理：`HushSnapSetCurrentSid` 里 sid 变化时（`changed`）调 `HushSnapPruneTokensExcept(sid)`，只保留新会话 token。缓存有界，不随使用时间无限增长。
4. **清理日志**（证明真实执行）：`[Snap] token缓存清理 保留sid=… 清理前=N条 清理sid=… 剩余=M条`。
5. 保留五处诊断日志（写入前/写入后/读取时/读取结果/查询完成）；保留冻结项（实例缓存、sDbQueue、完成计数 HushSnapMarkSidDone、4 秒完成行、017/018）。

**5 条边界落实**：
- 只保留当前会话 token、会话切换清理 → `HushSnapPruneTokensExcept` + `SetCurrentSid` 的 changed 判断。
- 按 sid 精确清理、不误清新会话 → 遍历删除 `!isEqualToString:keepSid` 的项，keepSid 保留。
- 查询期间局部强引用 → `HushSnapRecheckOneSid` 里 `id token = HushSnapGetTokenForSid(sid)`（强局部变量）。
- 清理不破坏正在执行的查询 → 已取出的强引用不受 map 删除影响。
- 不改 sDbQueue/完成计数/4 秒兜底 → 未动。

## 二、编包结果（-44）

- deb：`com.hush.bluedhush_5.19.4-44+debug_iphoneos-arm64.deb`（145614 字节）
- dylib：`BluedHush.dylib` **861728 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-44+debug_iphoneos-arm64.deb`
- 验证：`token缓存清理`、五处诊断日志编入；`p_getAllMessagesWithToken` = 0。
- GitHub builds 已更新（只留 -44，旧的 -43 已删）。

## 三、钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- 冻结项未动；未新增安装；未启用后备路线。

## 四、原版挂载只读调查（只查不改，发现留待下轮）

**目录**：`/var/minis/mounts/blued原版插件`（原版 app 沙盒：Documents/Library/SystemData/tmp）。

**原版 dylib 是否存在**：**不存在**。沙盒只有运行时数据（Documents/Library），dylib 在 app bundle 内，未挂载。**无法反汇编原版调用链**——明确此限制，不用字符串搜索冒充调用链。

**运行时证据（原版防撤回真实工作的数据）**：
- `Documents/hush_recall_snapshot.plist`（8.7MB）：**原版快照持久化**。key = `"<sid>:<msgId>"`（如 `10017145:1`），value = 完整消息 dict（含 `content`、`extra` 全字段：is_match_msg/msgSource/secureNotify 等）。
- `Documents/hush_recall_intercepted.plist`：**已拦截撤回 id 列表**，`ids` 数组元素格式 `"<sid>:<msgId>"`（如 `5842022:35`），几百条——证明原版防撤回真实拦截了大量撤回。
- `Documents/hush_recall_pending.plist`：空数组（待处理队列）；`hush_scheduled_recall.plist`：空 dict。
- 其余（hush_vanished.json、hush_local_store_v1.json、hush_chat_backup 等）属别的功能，与防撤回无关。

**与强引用方案的差异（留待下轮评估，本轮不改）**：
1. **持久化**：原版快照/拦截记录**持久化到 plist**（重启不丢）；我们目前是**内存快照**（重启丢）。
2. **快照内容**：原版存**完整消息**（content + extra 全字段）；我们只存 content/type/fromId 等少数字段。
3. **key 格式**：原版 `sid:msgId`（字符串拼接）；我们 `sid|msgId`（分隔符不同，但语义一致）。
4. **原版是否实时查库/用 token**：沙盒数据无法证明（dylib 缺失），原版可能用持久化快照直接比对而非实时查库——**证据不足，不下结论**。

## 五、最终结论

**-44 放行真机复测。** H1 已证实并修复（强引用 + 清理机制）。原版调查发现（持久化、完整消息快照）留待下轮评估，本轮不改。

## 六、下次真机测试判据（三级，任何一级不满足就停，把日志 + .ips 发回）

- **第一级 token 缓存恢复**：写入后读取**命中**，token 非 nil、类正确（GJIMSessionToken），map 指针和 sid 一致；清理日志齐全（会话切换前后缓存条数、清理的 sid、剩余条数）。
- **第二级数据库查询恢复**：逐条查库实际执行，查询成功数增加，结果合理；不卡主线程/复检队列。
- **第三级快照比对恢复**：比对实际完成，出现有效比对记录；能识别快照有、库中消失的消息；还原写库成功。
- **最终功能级**：现发、现撤一条**新的**消息 → 下次复检 `发现撤回>0` → `[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`。**没有真实撤回事件不能宣称功能验收通过；缓存恢复不等于功能已修复。**
- 重点观察：五处诊断日志齐全；map 指针写读一致；弱改强后读取命中；**切换到另一个聊天再回来，旧会话 token 是否被清理、新会话 token 是否正常**；三个缓存点 ptr 是否一致。
