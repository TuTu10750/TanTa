# task-034 GJIMSessionService.deleteMessage 调用来源/删除状态语义/ID 映射验证（Phase A→B，-47 冻结）

## 〇、完成标准回答（本轮核心）

**问题：能否在 7.50.3 上准确识别撤回导致的删除，同时完整保留普通删除行为？**

**答：目前不能（静态不足以判定，须 Phase B 真机验证）。** 已静态确认删除落点 `GJIMSessionService.deleteMessage:` 及其内部动作，但"谁能可靠区分撤回 vs 普通删除"（调用者/上下文参数）静态未定位；`setDeleteStatus:2` 语义、localId↔msgId 映射均未证实。已编只读诊断包（-47DIAG）供真机验证。**-47 继续冻结。**

## 一、Phase A 静态分析结果

- **`setDeleteStatus:` 实现**（imp 0x101c87ed8，types `v20@0:8C16` = `void(id,SEL,unsigned char)`）：反汇编 `strb w2, [x0, x8]`（x8=ivar 偏移 0x108ccf000+0x4b8）——**纯 setter，直接把 byte 值写入 `_deleteStatus` ivar，无枚举/无分支逻辑**。`2` 是 byte 值，**语义（撤回/删除/隐藏/其他）未证实**。
- **字段定义**：`GJIMMessageModel.localId` = `TI,N,V_localId` → **int**；`GJIMMessageModel.msgId` = `TQ,N,V_msgId` → **unsigned long long**。二者是消息模型的两个不同字段（localId 本地 ID，msgId 服务器消息 ID）。
- **`GJIMSessionService.deleteMessage:` 的 selector 引用全链**（imp 0x101c8cf54，types `v24@0:8@16`）：`messageArr → count → objectAtIndexedSubscript: → localId → msgId → setDeleteStatus:2 → p_notifyDelegate: → setContent: → gji_updateMessage: → new → countByEnumerating... → copy → addObject:`。即遍历 messageArr 按 localId 匹配 → `setDeleteStatus:2` + 清 content + `gji_updateMessage:` 写库。
- **`GJIMMessageService.deleteMessage:` vs `GJIMSessionService.deleteMessage:` 调用关系**（**部分证实**）：反汇编 `GJIMMessageService.deleteMessage:`（imp 0x101c9de88）selector 链含 `sessionId → sessionType → gji_sessionTokenWithId:type: → isActiveMessage: → messageServiceDict → objectForKeyedSubscript: → gji_string → deleteMessage: → ...`。即它从 `messageServiceDict` 取出 messageService 后**调用 `deleteMessage:`**（对 messageService 发）。**推断 GJIMMessageService.deleteMessage → [messageService deleteMessage:] → GJIMSessionService.deleteMessage**（messageService 很可能是 GJIMSessionService 实例）。**但无直接 bl 到 0x101c8cf54（动态派发），仅 selector 链推断，标"部分证实"。** 这修正 task-033"两方法无关"的说法——**二者是调用关系（上层→下层）**。
- **`gji_updateMessage:` 参数/更新字段**：objc_meta 搜不到该原名（可能不同版本改名）；从 `GJIMSessionService.deleteMessage:` 反汇编看，它在 setContent: 后被调用（写库更新消息）。**更新字段未逐条证实**（依赖 DB p_updateMessage）。

## 二、Phase B 只读诊断包（已编，推 builds/）

- **builds/ 路径**：`bluedhush-exchange/builds/com.hush.bluedhush_5.19.4-47DIAG_iphoneos-arm64.deb`（102304 字节）+ `BluedHush.dylib`（439280 字节）+ `BluedHush.plist`。
- **性质**：只读诊断包——hook 只打日志，**绝不阻断、不改行为、不改状态**（replacement 里只 log 后原样调 orig）。**不由 Minis 安装**，由主聊天在 GPT 审查后交付 Arue 执行。
- **只读日志 hook 清单（2 个）**：
  1. `GJIMSessionService.deleteMessage:`（types `v24@0:8@16`）：打印 入参消息类名、msgId、localId、messageArr 条数、线程、`[NSThread callStackSymbols]`（调用栈回溯）；随后调 orig（不阻断）。
  2. `GJIMMessageModel.setDeleteStatus:`（types `v20@0:8C16`）：打印 值、消息类名、msgId、localId、线程、调用栈；随后调 orig。
- **真机测试方案（三种操作分别记录，不混测）**：
  1. 接收方收到对方撤回；2. 发送方自己撤回；3. 用户主动删除普通消息。
- **五项决定性问题**：①调用者（撤回时谁调 deleteMessage，看调用栈）②状态语义（撤回是否传 2、普通删除是否也传 2）③ID 映射（localId 能否稳定对应撤回通知的 messageId）④删除类型（普通删除/撤回是否同方法）⑤调用时序（deleteMessage 相对 type=55 通知/sync 包的先后）。
- **同时记录字段**：消息对象类名、localId、msgId、deleteStatus、调用线程、调用栈、调用前后 messageArr 对应消息是否存在、DB 更新前后相关字段（deleteState/content）。

## 三、Phase C 两个边界（静态结论）

1. **删除方法未找到匹配 localId 时**：`GJIMSessionService.deleteMessage:` 反汇编显示遍历 messageArr 用 `localId` 比较，找不到则循环结束走 0x101c8d0a0 段（仍执行 setDeleteStatus/p_notifyDelegate 等对 self 的操作）——**部分证实**：未匹配时不一定静默返回，仍可能走部分逻辑，需真机确认。
2. **setDeleteStatus:2 后异步更新**：`GJIMSessionService.deleteMessage:` 内 setDeleteStatus:2 之后紧跟 setContent: 和 gji_updateMessage:（同步链）；**是否还有后续异步更新/消息数组清理/UI 刷新未证实**（需真机看 deleteMessage 返回后的日志）。

## 四、Phase D 原版如何处理 GJIMSessionService.deleteMessage:（**未证实**）

- 原版日志仅有装载记录：`[Chat][后悔药] 宿主删消息入口已挂钩`、`[Chat][后悔药] 会话删消息已挂钩`（hooo.1:11977/11980），**没有任何 deleteMessage 的 hook 实现日志**（不打印它收到什么、怎么处理）。
- 原版方法表显示 GJIMSessionService/GJIMMessageService 都有 `deleteMessage:`，GJIMMessageService 也有 `messageArr`/`p_notifyDelegate:`/`latestUnDelMessage`。
- **结论：原版对 deleteMessage 采取三种可能（调用前阻止调用 / hook 内选择性放行 / hook 内保留消息改行为）中的哪一种，日志无法证实——未证实**。需回查原版 dylib（沙盒无，未挂载）才能确认。

## 五、假设—证据表

| # | 假设 | 状态 |
|---|---|---|
| 1 | `GJIMSessionService.deleteMessage:` 是删除落点 | **已证实**（反汇编 setDeleteStatus:2+setContent+gji_updateMessage） |
| 2 | `setDeleteStatus:` 是纯 setter、无枚举 | **已证实**（strb 写 ivar） |
| 3 | `setDeleteStatus:2` 语义=撤回 | **未证实**（需真机对照 DB deleteState） |
| 4 | localId=int、msgId=Q（unsigned long long） | **已证实**（objc_meta attributes） |
| 5 | GJIMMessageService.deleteMessage → GJIMSessionService.deleteMessage | **部分证实**（selector 链推断，无直接 bl） |
| 6 | 撤回信号 → deleteMessage 的调用者 | **未证实**（动态派发，需真机调用栈） |
| 7 | 普通删除 vs 撤回区分靠调用者上下文 | **未证实**（需真机） |
| 8 | localId ↔ messageId 稳定映射 | **未证实**（需真机） |
| 9 | 删除未匹配 localId 时行为 | **部分证实**（不静默，需真机） |
| 10 | setDeleteStatus:2 后无其他异步更新 | **未证实**（需真机） |
| 11 | 原版对 deleteMessage 的处理方式 | **未证实**（原版日志无实现证据） |

## 六、最终结论

- **Phase A 完成**：删除落点内部动作、字段类型、两 deleteMessage 调用关系（部分证实）已静态钉死。
- **Phase B 诊断包已编**（-47DIAG，只读日志，不安装），推 builds/，待 Arue 真机执行后回填调用者/语义/映射/时序。
- **Phase C 部分证实，Phase D 未证实**。
- **-47 继续冻结**：完成标准"准确识别撤回删除+保留普通删除"**尚未达到**，缺真机验证的 5 项决定性问题（尤其调用者能否区分撤回/普通删除）。**Phase B 真机数据回填前，不得进入 -47 实施设计。**
- **未完成事项保留**：task-032 的快照/还原/其他推送路径调查仍未完成，不标已完成。
