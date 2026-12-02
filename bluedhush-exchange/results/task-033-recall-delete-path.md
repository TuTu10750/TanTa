# task-033 7.50.3 撤回删除真实路径追踪（只读，不编包，-47 已冻结）

## 〇、决定性判别结果（本轮核心，已定位）

**真正导致接收方原消息消失/状态变化的调用链：`GJIMSessionService.deleteMessage:`（imp 0x101c8cf54，types `v24@0:8@16`）。**

反汇编 selector 链（按执行顺序，全部经 __objc_stubs selref 解析确认）：
```
messageArr（取消息数组）
  → count → objectAtIndexedSubscript:（遍历）
  → localId（按 localId 匹配目标消息）
  → 找到后：
     setDeleteStatus:2   （设删除状态=2，消息状态改变！）
     p_notifyDelegate:   （通知 delegate）
     setContent:         （清空内容！）
     gji_updateMessage:  （写库更新！）
```

**即：`GJIMSessionService.deleteMessage:` 遍历 messageArr 按 localId 找到目标消息，`setDeleteStatus:2` + `setContent:`（清空）+ `gji_updateMessage:`（写库）——这就是原消息"消失/状态变化"的真正落点。**

## 一、完整调用链与参数流

- **撤回信号 → 删除的真实落点**：`GJIMSessionService.deleteMessage:`（setDeleteStatus:2 + 清 content + updateMessage）。
- **参数**：`deleteMessage:` 的 arg（x2）= 要删除的消息对象；方法内遍历 `self.messageArr` 按 `localId` 匹配该消息 → `setDeleteStatus:2`。
- **与 task-032 的关系**：`GJIMEngine.handleingGRPCPrivatePackage:` 对方撤回分支只调 `msgReceiptRequestType:...`（发回执+通知 delegate），**不直接删本地**。真正删除在 `GJIMSessionService.deleteMessage:`。**两者是不同层：入口分发 vs 实际删除。**
- **原版日志印证**：原版装载日志 `[Chat][后悔药] 会话删消息已挂钩`——**原版 hook 的正是 `GJIMSessionService.deleteMessage:`**（"会话删消息"）。这是原版防撤回的核心 hook 点之一，与本次反汇编定位一致。

**⚠️ 调用者（谁调 deleteMessage）未静态定位**：objc 动态派发，静态 bl 找不到直接调用点。撤回信号（type=55）→ 上层（delegate `gji_responsePushPackage:` / sync 包 / `GJIMMessageService.deleteMessage:`）→ `GJIMSessionService.deleteMessage:` 的具体调用者需真机断点或更深的 selector 引用分析确认（见"最小真机验证方案"）。

## 二、四判别点逐项回答

1. **发送方 vs 接收方是否同一删除链**：**部分证实**。`GJIMSessionService.deleteMessage:` 是统一删除方法（setDeleteStatus:2）。发送方自撤、接收方对方撤回若都触发删除，走同一方法；但入口不同（发送方可能直接调，接收方经回执/delegate）。**具体入口分支未静态确认。**
2. **普通删除 vs 撤回如何区分**：**未证实**。`deleteMessage:` 内 `setDeleteStatus:2` 是固定值，方法本身不区分。区分靠**调用者传入的上下文**（谁调、传什么消息）——需看调用者。**不能仅凭方法名认定是撤回入口**（GPT 警告）。
3. **messageId 从撤回信号到删除是否一致**：**部分证实**。`deleteMessage:` 用 `localId` 匹配（不是 messageId）；撤回信号用 messageId。**localId ↔ messageId 的映射需确认**（DB 里 msgLocalId=0、messageId=数字，二者关系待查）。
4. **删除发生在通知前/后/同步包处理中**：**未证实**。`deleteMessage:` 内 `p_notifyDelegate:` 在 `setDeleteStatus:2` 之后——即先改状态再通知。但"删除相对撤回通知的时序"需真机。

## 三、两个边界

- **重复撤回是否重复删除**：**未证实**。`deleteMessage:` 无显式去重（每次调用都遍历+setDeleteStatus:2）。重复撤回是否重复触发需真机。
- **删除时快照是否已存**：**未证实**。取决于快照定时扫描（3秒）与撤回时序，需真机。

## 四、`setDeleteStatus:2` 语义

- 反汇编确认 `deleteMessage:` 内固定 `setDeleteStatus:2`（`mov w2,#2; bl setDeleteStatus:`）。
- **2 的语义（撤回 vs 普通删除 vs 其他）未证实**——需对照 DB 的 deleteState 字段（task-029 见 messageTable.deleteState：0=正常，1=有 20 行系统消息）。**deleteStatus:2 与 DB deleteState 的对应关系需真机核对。**

## 五、假设—证据表

| # | 假设 | 状态 |
|---|---|---|
| 1 | `GJIMSessionService.deleteMessage:` 是真正改变消息状态的方法 | **已证实**（反汇编：setDeleteStatus:2+setContent+gji_updateMessage） |
| 2 | 它遍历 messageArr 按 localId 匹配 | **已证实**（selector 链） |
| 3 | 原版 hook 点是它（"会话删消息已挂钩"） | **已证实**（原版日志 + 反汇编一致） |
| 4 | 撤回信号如何调用到 deleteMessage | **未证实**（调用者动态派发，未静态定位） |
| 5 | setDeleteStatus:2 = 撤回 | **未证实**（需真机核对 DB deleteState） |
| 6 | 普通删除与撤回走同一 deleteMessage | **未证实**（需看调用者上下文） |
| 7 | localId ↔ messageId 映射 | **未证实**（DB msgLocalId=0、messageId 数字，关系待查） |
| 8 | 发送方/接收方同一删除链 | **部分证实**（同一方法，入口分支未确认） |
| 9 | 重复撤回重复删除 | **未证实** |
| 10 | 删除时快照已存 | **未证实** |

## 六、最小真机验证方案（静态无法确定的分支）

1. 在 `GJIMSessionService.deleteMessage:` 入口打日志（参数：消息对象 localId/msgId、调用线程、调用栈回溯 `[NSThread callStackSymbols]`），确认**谁调用它**、撤回时是否被调用、arg 是什么。
2. 在 `setDeleteStatus:` 打日志（值），确认撤回时是否 `setDeleteStatus:2`、普通删除时值是否不同。
3. 对照 DB messageTable.deleteState 变化（撤回前后），确认 deleteStatus:2 ↔ deleteState 映射。
4. 发送方自撤 vs 接收方对方撤回 分别测，确认是否同一链、入口是否不同。

**以上是真机验证方案，不得自行补成确定结论。**

## 七、最终结论

- **决定性判别结果已给出**：真正删除路径 = `GJIMSessionService.deleteMessage:`（setDeleteStatus:2 + 清 content + gji_updateMessage 写库）。原版"会话删消息已挂钩"印证这是原版核心 hook 点。
- **-47 是否具备实施条件**：**仍不具备**。已定位删除落点，但缺：①调用者（撤回信号→deleteMessage 的链，决定 hook 点选 deleteMessage 还是其调用者）②setDeleteStatus:2 语义（撤回 vs 普通删除）③localId↔messageId 映射 ④普通删除/撤回区分。这些需最小真机验证（第六节）。
- **方向修正**：task-032 排除 `handleingGRPCPrivatePackage:`（只发回执）后，本轮定位到真正删除点 `GJIMSessionService.deleteMessage:`——**与 -46 已钩的 `GJIMMessageService.deleteMessage:` 是不同类的方法**（-46 钩的是 GJIMMessageService，真正删除在 GJIMSessionService）。这是重要区别，-47 若 hook 需对准 `GJIMSessionService.deleteMessage:`。
- **未完成项（不得标已完成）**：032 的 D（定时快照）、E（还原副作用）、C（其他推送入口完整关系）、H 部分；本轮调用者、setDeleteStatus 语义、localId 映射、四判别点部分、两边界均为未证实。
