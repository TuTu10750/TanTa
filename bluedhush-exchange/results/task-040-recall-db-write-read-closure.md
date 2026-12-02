# task-040 撤回状态数据库写入—查询映射闭环（只读分析 + 最小只读 DB 核验）

## 〇、唯一核心问题答案：**E（证据不足，无法区分 A/D），但已排除 B/C**

**问题**：114 的撤回状态 2，是没写进数据库，还是写进 deleteState 但查询映射丢失？

**答案：E —— 已排除 B（查询 SQL 未读 deleteState）和 C（查询映射丢失），但 A（没写入）与 D（写入后被覆盖）无法用现有静态材料区分。**

- **排除 B**：`p_messageWithToken:msgId:` 查询 SQL 是 **`SELECT * FROM %@ %@`**（含 deleteState 列），非缺列。
- **排除 C**：该查询 selector 链**含 `setDeleteStatus:`**（executeQuery→next→intForColumn/stringForColumn/longForColumn→setXxx→**setDeleteStatus**），即 deleteState 列**有映射回模型 deleteStatus**。
- **A vs D 未区分**：
  - `p_updateMessage:` SQL = `UPDATE messageTable SET deleteState=?, distance=?, ... WHERE sessionType=? AND sessionId=? AND (msgLocalId=%u | messageId=%llu)`。`deleteState` 是 SET 子句**第 1 个绑定参数**（来自模型 deleteStatus）。
  - 分支：`cbz w23(localId), 0x101c7431c`——**localId!=0 → msgLocalId WHERE；localId==0 → 跳 0x101c7431c（另一分支）**。
  - **114 localId=0 → 走 0x101c7431c 分支**，该分支的 SQL 格式串未能可靠读出（0x107d8bfd8 非 __NSConstantString，结构异常）→ **该分支用 msgLocalId 还是 messageId WHERE 未证实**。
  - 若该分支用 msgLocalId=0 WHERE → 匹配不到真实行（真实行 localId 非0）→ UPDATE 0 行 → **A（没写入）**；若用 messageId WHERE → 能匹配 → **D（写 2 后被后续更新覆盖）**。二者静态无法区分。

## 一、P0 闭环五步（分步报告）

1. **模型字段**：撤回时新建内存模型 deleteStatus=2（日志 20:53:29 已证实，与 type=55 同秒）；20:53:31 起复检查询读回 0（已证实）。
2. **SQL 绑定参数**：`p_updateMessage:` 读模型 `deleteStatus` → `numberWithUnsignedChar:` → 绑定 SQL `deleteState = ?`（**SET 子句第 1 个 ?**）。**注意**：selector 链出现 `numberWithUnsignedChar:` 只证明存在该转换调用，**不能单凭它证明传入值就是 2**，更不能证明 SQL 最终写入成功（绑定值=2 未直接证实）。`executeUpdate:` 在 `inDatabase:`/`dbQueueLock` 内调用；返回值/错误码未逐条证实。
3. **查询列**：`SELECT * FROM %@ %@` 含 deleteState；`setDeleteStatus:` 映射存在（**排除 B/C**）。
4. **事务边界**：`p_updateMessage:` 在 `dbQueueLock` + `inDatabase:` 内 `executeUpdate:`；**方法返回≠SQLite 事务已提交**（未确认提交时序）；异步延迟写入/默认值重置未证实。
5. **后续覆盖 vs 映射丢失**：映射丢失已排除（C）；**后续覆盖（D）未证实**——需看 20:53:29 之后是否有其他更新同一 messageId=114 行的调用把 deleteState 写回 0。

## 二、P1 最小只读数据库核验：**受限，未执行**

- **测试 DB 挂载已卸载**：`/var/minis/mounts/逆向插件测试/`（含 120159476DB.sqlite）当前不存在（只剩 `blued原版插件` 挂载）。**无法对 114 做 deleteState 撤回前/后/读回后的物理核验**。
- 因此 **114 的 deleteState 物理值未证实**（不能拿查询模型值 0 代替数据库物理值）。
- 若要完成 P1：需 Arue 重新挂载**当时的一致性数据库副本**（含主文件 + WAL/SHM 状态），只读核验 messageId=114 行的 deleteState；且须记录文件路径/大小/WAL 状态/连接/读取时间（防检查错副本、防忽略未 checkpoint 的 WAL）。

## 三、P2 普通删除对照（按 GPT 修正）

| 问 | **GJIMSessionService.deleteMessage: 静态路径** | 撤回（0x101c86f7c） | 结论 |
|---|---|---|---|
| 是否都设 deleteStatus=2 | 是（静态：setDeleteStatus:2） | 是（直接 strb 写 + setter） | 都设 2（静态） |
| 是否都清空内容 | 是（setContent:） | 是（setContent:，插件拦空写） | 都清 content |
| **是否都调用同一更新入口** | 是（updateMessage→p_updateMessage） | 是（updateMessage→p_updateMessage） | **均观察到更新入口，但具体 SQL 字段及提交结果未证实** |
| 是否都触发相同 UI 更新 | 是（updateMessages:updateType:） | 是 | 都触发 |
| 后续清理是否不同 | 未证实 | 未证实 | 未证实 |

**修正**：按 GPT，"是否都更新同一 DB 字段"改为"是否都调用同一更新入口"；"普通删除"一栏改称"GJIMSessionService.deleteMessage: 静态路径"（未等于已验证的用户普通删除行为）。**未执行 P2 运行时真机对照**（条件：仅当 P0/P1 仍无法确认时才做；本轮 P0 已给部分结论、P1 受限，暂不额外制造测试）。

## 四、114 命中分支证据等级

- 0x101c86f7c 内**存在两处直接写入 `strb w9(=2),[x20,0x4b8]`**：①`tbnz w24,#0` 标志为 0 分支；②`messageType==0x156(342)` 且 字段==`[[sharedInstance BDMediator_uid] integerValue]` 分支。
- **114 具体命中哪个分支：未证实**（缺 w24 寄存器来源与 messageType 实际值证据；现有日志只记 messageType=55，非 342，故更可能命中"标志分支"，但未证实）。
- 按 GPT：本任务不为此扩大 hook；保留"函数内存在直接写入分支，但 114 的具体命中分支未证实"。

## 五、每个结论的证据等级

| 结论 | 等级 |
|---|---|
| p_updateMessage SQL 含 deleteState=?（SET 第1参数） | 已证实（二进制 SQL 模板） |
| p_messageWithToken 用 SELECT *（含 deleteState）+ setDeleteStatus 映射 | 已证实（selector 链 + SQL 模板） |
| **排除 B（查询未读 deleteState）** | 已证实 |
| **排除 C（映射丢失）** | 已证实 |
| 114 deleteStatus=2 未在查询模型还原 | 已证实（日志） |
| A（没写入）vs D（覆盖） | **未证实（E）** |
| 114 命中 0x101c86f7c 哪个分支 | 未证实 |
| 114 deleteState 物理值 | 未证实（DB 挂载卸载） |
| 事务提交时序 | 未证实 |

## 六、最终结论与下一步（只提方向，不改代码）

- **唯一核心问题答案：E**（已排除 B/C；A/D 未区分）。**下一步拦截点建议：本轮不提出**（GPT 要求只有 A–D 有充分证据才可提）。
- **下一轮最小诊断需求**（不扩大 hook 范围）：
  1. 重挂测试 DB 一致性副本，只读核验 messageId=114 的 deleteState（区分 A/D 的直接证据）；
  2. 或最小诊断记录：`p_updateMessage:` 入口的入参对象地址 + localId/messageId + 走哪个 WHERE 分支 + `executeUpdate:` 返回值/影响行数（区分"0 行更新"=A 与"1 行但后被覆盖"=D）。
- **保持**：task-038 阶段性结论（RECEIVER_RECALL_PUSH_PATH_OBSERVED）不变；**不标 PHASE_B 完成、不标 -47 可实施**；task-032 快照/还原/其他推送路径仍为未完成。
- 本轮只读分析，不改代码、不重编、不新增 hook。

## 七、Arue 界面复核对照位置（并行，待补）

| 消息 | 撤回后立即 | 退会话重进 | 重启App |
|---|---|---|---|
| 113（自撤） | 已确认消失（21:20） | 待补 | 待补 |
| 114（对方撤回） | 已确认消失 | 待补 | 待补 |
