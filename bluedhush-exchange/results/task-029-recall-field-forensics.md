# task-029 -45 三级比对 0：只读字段取证（核心根因已定位 + 多 DB 全查）

## 〇、核心结论（先给结论）

**比对失效有两层原因，均已取证：**

**第一层（直接原因，铁证）：插件自己的钩子拦截了比对要读的 `recallType` getter，使其恒返回 0。**
- 复检比对（`HushSnapRecheckOneSid`）：`id rt = HushSnapKV(cur, @"recallType"); if (rtv != 0) revoked=YES;` —— 读 `recallType` 判撤回。
- 但 119 条钩子里的 `HushRepl_GJIMMessageModel_recallType`（Modules/HushAntiRecall.m:941-948）：`if (anti) { return 0; }` —— 防撤回开启时 getter 被拦截，**恒返回 0**。
- hush.log 铁证：17:44:58 一轮 18 条比对，每条前都有 `[Call] GJIMMessageModel_recallType` → `[AntiRecall] recallType called` → `[AntiRecall] blocked, skip orig`。**18/18 次 recallType 读取全被拦截返回 0** → 比对永远"正常"。
- 且 `HushRepl_GJIMMessageModel_setRecallType_`（:989-1000）：`if (anti && value != 0) { blocked, skip orig; return; }` —— 宿主撤回调 `setRecallType:非0` 被拦截不写回，消息对象 recallType 保持 0。

**第二层（数据层，铁证）：撤回状态在宿主本地数据里根本没有结构化落库。**
- 主消息库 `120159476DB.sqlite.messageTable` 里 102-105 撤回后**行完全没变**：deleteState=0、content 仍在、msgExtra.is_super_recall=false。全库无任何 `is_super_recall:true`。
- **全挂载 8 个 DB 均无独立撤回事件表、无 recallType/recallStatus/revokeFlag 字段、无撤回标记记录**（subagent 全查）。
- 撤回动作的真实发生证据只在 `Statistics.sqlite` 已删除空闲页残留的 HTTP 请求采样（接口 `users/chat/cheat/private`，时间戳与 102-105 撤回时刻精确吻合），但**不含 messageId**。

**即：插件 setter 端抹掉撤回写入、getter 端抹掉撤回读取，宿主本地数据层也不记录撤回——三重叠加，复检永远检测不到撤回。**

## 一、字段级差异表（已证实 / 推断 / 未知）

| 项 | 宿主 DB 实际 | 插件快照 | 插件查询结果 | 结论 |
|---|---|---|---|---|
| msgId 102/103/104/105 行是否存在 | **存在**（messageId=102-105，sessionId=100938367，fromId=100938367） | 已抓取（hush.log 有比对） | 查询成功 19/19 | 已证实 |
| deleteState（删除标志） | **=0**（撤回后未变） | 抓取时 0 | 读到 0 | 已证实：撤回不体现在 deleteState |
| content（内容） | **仍在**（好嘟嘟姐姐/大喊大叫/太吵了/250399） | 抓取时非空 | 非空 | 已证实：撤回后 content 未清空 |
| msgExtra.is_super_recall | **=false**（撤回后仍 false） | — | — | 已证实：DB 未标记撤回 |
| recallType（消息对象 getter） | DB 无此列 | 抓取读 getter→被拦截=0 | 比对读 getter→**被拦截=0** | **已证实：getter 恒 0** |
| 独立撤回事件表 | **全 8 DB 均无** | — | — | **已证实：不存在** |
| 撤回接口请求（Statistics 空闲页） | `users/chat/cheat/private` 时间戳吻合 | — | — | 已证实（但不含 messageId） |

## 二、六项核查逐项回答

1. **宿主 DB**：`120159476DB.sqlite.messageTable`。102-105 行存在：`messageId`=102-105、`msgLocalId`=0、`sessionId`=100938367、`messageType`=55、`deleteState`=0、`reason`=0、`msgExtra` 含 `"is_super_recall":false`、content 仍在。**撤回后这些字段均未变。** 全表无 `is_super_recall:true`；deleteState=1 的 20 行是系统/截屏保护消息，非撤回。
2. **快照**：`HushSnapCaptureMessageReason` 存 recallType 字段——但抓取时读 getter 已被拦截=0，故快照 recallType 也是 0。快照 key=`sid|msgId`。
3. **插件查询**：`p_messageWithToken:msgId:` 查 102-105，查询成功 19/19（hush.log），返回消息对象；读其 recallType 被 getter 拦截=0。
4. **撤回标记**：宿主表达撤回的真实方式——**本地无结构化撤回标记**（DB 无撤回表/字段、消息行不变、消息对象 recallType 被 setter 拦截未写、getter 拦截返回 0）。撤回只发生在服务器/网络层（Statistics 空闲页有 `users/chat/cheat/private` 请求）。
5. **比对逻辑**：`HushSnapRecheckOneSid` 读 `recallType`（≠0 判撤回）+ `content`（空判撤回）。recallType 恒 0、content 撤回后不清空 → 两条件都失效。
6. **ID 对应关系**：快照/查询/DB 的 msgId 都是 `messageId`（102-105），hush.log 比对 msgId 与 DB messageId 一致。**ID 对应正确。**

## 三、GPT 五种可能逐项评估（按优先级）

1. **撤回状态不在原消息行（独立撤回记录）** —— **成立**：DB 原行确实无撤回标记；**全 8 DB 也无独立撤回事件表**（subagent 全查）。撤回状态本地无结构化落库。
2. **查询结果是旧状态（缓存/异步/不同实例）** —— **部分成立/未定**：DB 无撤回标记，查询读到的就是"无撤回"状态；即使查询最新，recallType getter 被拦截也读不到。
3. **ID 对应错误** —— **排除**：msgId=messageId，102-105 对应正确。
4. **比对字段不完整 / 读取错误** —— **成立（直接原因）**：比对读被拦截的 recallType getter 恒 0；content 撤回后不清空。
5. **撤回事件不触发当前复检路径** —— **成立（部分）**：撤回是网络事件（`users/chat/cheat/private`），宿主本地不落结构化记录，快照比对路径无数据可读。

**优先级判断**：#4 是直接失效点（比对读被拦截的 recallType）。但 #1/#5 是更深层——**撤回信息本地根本没落库**，即使修 #4 读原始 recallType，若 setter 拦截导致 recallType 从未被设、DB 也不记录，仍检测不到。**真正修法需同时解决"撤回信息从哪来"的问题。**

## 四、A–D 四项核查

- **A. 宿主 DB 原始记录**：102-105 行存在，主键 messageId，撤回相关字段（deleteState/reason/msgExtra.is_super_recall）均未反映撤回。全库无 is_super_recall:true。
- **B. 插件快照完整字段**：抓取时 recallType getter 已被拦截=0（快照存的是被拦截后的 0）。快照存的是消息对象字段快照（content/type/fromId 等），非完整 DB 行。
- **C. 插件实际查询结果 vs 宿主 DB**：两者一致（都"正常"）——查询读的 recallType 被拦截=0，DB 也没撤回标记。**一致但都不反映撤回。**
- **D. 数据库实例与数据源**：插件通过 `GJIMDBService` 实例查（hush.log 有 `[Call] GJIMDBService_p_messageWithToken_msgId_`）。该实例查的 `120159476DB.sqlite` 就是主消息库（102-105 在此）。**但该 DB 本身不记录撤回状态**——所以实例/数据源即使正确，也查不到撤回。

## 五、E–G 三项核查

- **E. 查询时序**：105 撤回约 17:44:20（UTC 09:44:20），hush.log 比对在 17:44:58（撤回后 38 秒），查询在撤回后。但读 recallType 被拦截=0，时序不影响结论。
- **F. 删除与缺失语义**：105 原消息行**仍存在**（未删除），deleteState=0。当前代码：`p_messageWithToken:msgId:` 返回消息对象（非 nil），读 recallType=0（拦截）→ 判"正常"。**未把"查不到"当正常（实际查到了），但把"被拦截的 0"当正常。**
- **G. 撤回事件独立存储**：**全 8 DB 均无独立撤回事件表**（gciopdb/zxdatabase/gtc/LoginDB/YjdlShTYSZ/httpdns/Statistics/主库全查）。撤回动作只在 Statistics.sqlite 空闲页残留 HTTP 请求采样（`users/chat/cheat/private`，不含 messageId，活表 0 行）。无 WAL/SHM。

## 六、三方对照表（105）

| 维度 | 宿主数据库（105 原始行） | 插件快照（105） | 插件查询（105） |
|---|---|---|---|
| 存在性 | 存在（messageId=105） | 已抓取 | 查询成功 |
| deleteState | 0 | 抓取时 0 | 读到 0 |
| content | "250399"（仍在） | 非空 | 非空 |
| msgExtra.is_super_recall | false | — | — |
| recallType（对象 getter） | DB 无此列 | 读 getter 被拦截=0 | 读 getter 被拦截=0 |
| 撤回标记 | **无**（全库无 is_super_recall:true、无撤回表） | 无 | 无 |
| 撤回真实证据 | Statistics 空闲页 `users/chat/cheat/private` 09:44:00-09:44:17 UTC 请求（不含 messageId） | — | — |

## 七、受控复测流程（供 Arue 执行，用已交付 -45，不需新包）

1. 记录当前会话 sid 和 hush.log 起始位置。
2. 发一条可明确识别的测试消息，记录 msgId。
3. 确认插件已抓取快照（发完等 10 秒，或日志见该 msgId「快照已存」）。
4. 由对方在同一日志窗口内撤回该消息。
5. 记录撤回时间、msgId、宿主撤回通知/事件日志。
6. 等下一轮复检完成。
7. 对照插件日志、宿主 DB 行、快照，确认状态变化是否被识别并触发还原。
8. 再发一条不撤回的对照消息，避免正常消息误判。

## 八、结论与下轮修法方向（只提方向，本轮不改代码）

- **数据偏差最可能位置**：
  1. **比对读取层（直接）**：recallType getter 被插件自身拦截恒 0，比对永远"正常"。
  2. **数据来源层（根本）**：撤回信息在宿主本地（DB + 消息对象）**没有结构化落库**——setter 被拦截不写、DB 无撤回表/字段。撤回只在服务器/网络层。
- **下轮修法方向（供 GPT 审查，本轮不改）**：
  1. 比对不能读被拦截的 `recallType` getter，应读**原始值**（`orig_GJIMMessageModel_recallType` 或 `_recallType` ivar）。
  2. **但关键**：即使读原始值，若 setter 拦截导致 recallType 从未被设、DB 也不记录撤回，仍读不到。需评估撤回信息的真实来源：
     - 方案 a：**不拦截 `setRecallType`**（放行原 setter），让撤回状态写入消息对象/DB，再靠快照复检检测——但这会改变"防撤回"的 UI 表现（撤回会显示）。
     - 方案 b：在 `setRecallType` 拦截时**记录撤回事件到插件自己的持久化表**（如原版 `hush_recall_intercepted.plist` 的做法），复检查插件自己的记录而非宿主 recallType。
     - 方案 c：挂钩撤回网络请求/通知（`users/chat/cheat/private` 或宿主撤回通知），在撤回发生时直接记快照+标记。
  3. 需确认 `p_messageWithToken:msgId:` 数据源（内存 vs DB）——决定读原始 getter 能否拿到撤回态。
- **本轮不改代码、不编包**（按 instructions 冻结）。

## 九、最终结论

- 工作包 A：**完成**。核心根因已定位（recallType getter 被拦截恒 0 + 撤回信息本地无结构化落库），多 DB 全查确认无独立撤回事件表。
- 受控复测流程：**已就绪**（见第七节，-45 已交付）。
- 数据偏差最可能位置：比对读取层（recallType getter 拦截）+ 数据来源层（撤回信息未落库）。修法留待 GPT 审查后决定。
