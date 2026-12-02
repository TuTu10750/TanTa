# task-039 撤回状态持久化与显示语义核验（只读分析与诊断）

## 〇、三个核心问题的明确答案

### Q1：deleteStatus 是否持久化？复检读回为 0 的原因

**事实（已证实，日志铁证）**：
- msgId=114（对方撤回）：20:53:29 与 type=55 同秒 `setDeleteStatus 值=2`（行2841）；**20:53:31 起 13+ 轮复检查询全部读回 `setDeleteStatus 值=0`**（行3665/3818/3969…，localId=0）。
- 即：deleteStatus=2 只落在**撤回时新建的内存模型**上，后续 `p_messageWithToken:msgId:` 读回的模型是 0。

**分三层报告**：
- **模型层**：撤回时内存模型 deleteStatus=2（已证实）。反汇编 0x101c86f7c：**直接 `strb w9(=2),[x20,ivar_off_0x4b8]` 写 `_deleteStatus` ivar**（不经 setter），两条分支——①`tbnz w24,#0` 标志为 0 时写 2；②`messageType==0x156(342)` 且 某字段==`[[sharedInstance BDMediator_uid] integerValue]` 时写 2。另日志显示还有经 **setDeleteStatus setter** 的路径（我们的 hook 抓到值=2）。
- **数据库层**：`GJIMDBService.p_updateMessage:`（imp 0x101c740e0）selector 链**含 `deleteStatus` + `numberWithUnsignedChar:` + `executeUpdate:`**——即它**读取模型 deleteStatus 字段并 executeUpdate 写库**（已证实读该字段）。但 **SQL 物理列名是 `deleteState`**（二进制含 `INSERT INTO messageTable (..., deleteState, ...)`；查询含 `deleteState = 1`），**模型 `deleteStatus` ↔ DB `deleteState` 的映射规则未证实**；且未找到字面 `UPDATE messageTable SET`（应为动态 stringWithFormat 拼接）。**DB 是否真把 2 写入 deleteState 列：未证实**（测试 DB 挂载已卸载，无法直接核对；异步提交边界未确认）。
- **查询映射层**：`p_messageWithToken:msgId:` 读回 deleteStatus=0（日志已证实）。是"DB 没存"还是"存了但查询映射没还原"：**未证实**。

**Q1 结论**：deleteStatus=2 **未在复检查询模型还原**（已证实）；**是否持久化到 DB 的 deleteState 列未证实**（区分"DB 没存"与"存了但查询没还原"需下一轮最小诊断；不得因 DB 无同名列 deleteStatus 就断定未持久化——物理列是 deleteState）。

### Q2：0/1/2 语义（全部赋值点 + 样本）

**日志相关性（部分证实）**：
- **值=0**：接收消息（112/111 localId=0；114 查询态 localId=0）
- **值=1**：发送消息（113 localId=1796215913；70 localId=1795181743）——**值=1 与真实 localId 非零/发送对应**
- **值=2**：撤回（仅 114 在 20:53:29 一次，PushPackage 新建模型）

**赋值点清单**：
1. **setDeleteStatus setter**：`GJIMMessageModel.setDeleteStatus:`（types `v20@0:8C16`，纯 `strb` 写 ivar 0x4b8）；日志抓到值=2 经此路径。
2. **直接 ivar 写入**（不经 setter）：撤回处理函数 **0x101c86f7c** 内 `strb w9(=2),[x20,0x4b8]` 两处——①标志分支 ②`messageType==342 && 字段==登录UID` 分支。**这是 GPT 警告的"直接 ivar 写入"，只追 setter 会漏掉。**
3. `initWithPushPackage:`（imp 0x100d4d484）selector 链**无 setDeleteStatus/deleteStatus/常量2**——**它本身不设 deleteStatus**（撤回设值在 0x101c86f7c 层，非 initWithPushPackage 内）。

**语义未证实**：值=1 与发送、值=0 与接收、值=2 与撤回只是**本批样本相关性**，不能仅凭相关性定性（GPT 约束：不得据 setter 值直接推断业务语义）。

### Q3：原版处理撤回的阶段 + PushPackage 链路安全边界

**当前 host 接收方撤回链路（日志已证实）**：
`BDChatMessageManager.didReceiveGRPCStreamMessage:` → type=55 到达（行2838：messageType=55 from=100938367 messageId=114 sessionId=100938367 类=PushPackage）→ `GJIMSessionService.p_handlePushPackage:` → **0x101c86f7c（读 messageType/from==BDMediator_uid → init 构造 GJIMMessageModel → 直接写 deleteStatus=2）** → `setContent_`（**插件已拦截空内容写入**："blocked, skip orig (setContent empty)"）→ `updateMessage_` → `GJIMDBService.p_updateMessage_` → `BDMessageViewController_updateMessages_updateType_`（UI 刷新）。

**关键修正（task-033 结论）**：`deleteMessage:` 全日志 **0 次**——接收方撤回**不走** `GJIMSessionService.deleteMessage:`。task-033 的该结论不再作为接收方撤回主拦截点。

**p_handlePushPackage: 静态**（imp 0x101ca7970，types `@24@0:8@16`）：按 sessionType/sessionId 值（1/5/2/0xa/0x11/0x12/0x13/0x24/3/0xb）分支处理不同推送，**无 messageType==55 判定**（task-032 已析）。**它可能不只处理撤回，还承担其他 PushPackage 必要处理**（最强反对意见：入口阻断可能丢回执/同步副作用/误伤其他类型包/host 与 DB 状态不一致）。

**原版三类证据**：①hook 安装记录（有："会话删消息已挂钩"等，仅证明挂钩）；②原版运行时日志（hooo/hooo.1，有 type=55 拦截记录）；③原版二进制实际实现（**沙盒无原版 dylib，未挂载，未证实**）。**不得用当前重建版行为或 UI 结果代替原版实现**。

**风险比较（不选定实现点）**：
- 入口拦截（p_handlePushPackage/handleingGRPCPrivatePackage）：可能丢回执/同步副作用/误伤其他包。
- 模型状态处理（0x101c86f7c 写 deleteStatus=2 处 / setDeleteStatus setter）：需区分撤回与其他业务，直接 ivar 写入难 hook。
- 更新前拦截（p_updateMessage 前）：需区分撤回与普通更新。

## 一、P1-3 发送方自撤路径

- 20:53:46 有 updateMessage_ 链（session→message service→p_updateMessage→updateMessages:updateType:），但**尚未证明由自撤触发**（静态优先，不新增 hook 追链）。113 自撤无 type=55、无 deleteMessage、无 setDeleteStatus:2（值仍 1）。**自撤是否汇入接收方撤回的更新方法：未证实。**

## 二、P2 普通删除 vs 撤回边界对照（五问）

| 问 | 普通删除（task-033） | 撤回（task-039） | 结论 |
|---|---|---|---|
| 是否都设 deleteStatus=2 | 是（deleteMessage: 内 setDeleteStatus:2） | 是（0x101c86f7c 直接写 + setter） | **都设 2** |
| 是否都清空内容 | 是（setContent:） | 是（setContent:，插件已拦空写） | **都清 content** |
| 是否都更新同一 DB 字段 | 是（p_updateMessage） | 是（p_updateMessage） | **都 updateMessage** |
| 是否都触发相同 UI 更新 | 是（updateMessages:updateType:） | 是 | **都触发** |
| 后续清理是否不同 | 未证实 | 未证实 | 未证实 |

**结论：deleteStatus=2 不是撤回专属标志**（部分证实）——普通删除和撤回都设 2、都清 content、都 updateMessage。

## 三、读写闭环诊断设计（下一轮最小诊断，不实现）

统一记录格式：**对象地址 + 类名 + msgId + localId + sid + 线程 + 时间 + deleteStatus**，在四阶段打点：①`initWithPushPackage:` 后 ②`p_updateMessage:` 入口 ③`p_updateMessage:` 完成后 ④`p_messageWithToken:msgId:` 返回后。直接读 DB `messageTable.deleteState` 列（非 deleteStatus）核对持久化；区分"DB 未存"与"存了但查询未还原"；确认 p_updateMessage 的 dbQueueLock/inDatabase 事务边界与提交时序（方法返回≠事务提交）。

## 四、模型多份副本检查

114 撤回时 deleteStatus=2 的对象（PushPackage 新建，行2841 栈）与后续查询读回 0 的对象（复检 p_messageWithToken 返回）**是否为同一实例：未证实**（日志有对象地址但需逐条比对）。**不得把不同实例的 2→0 说成同一对象状态变化。**

## 五、七条约束遵守声明

1. 未据 UI 消失推断 DB 删除（Q1 明确 DB 持久化未证实）；2. 未据 DB 行存在推断应显示；3. 未据 setter 值直接定性业务语义（Q2 标相关性）；4. 未把不同实例字段变化说成同一对象（第四节标未证实）；5. 未把方法返回当事务提交（第三节要求确认事务边界）；6. 原版实现无法证实处标未证实（Q3 三类证据分列，原版 dylib 缺失）；7. 静态无法解决的（DB 持久化/映射/对象身份）指出下一轮最小诊断，未扩大 hook 范围。

## 六、Arue 界面复核对照位置（并行，待补）

| 消息 | 撤回后立即 | 退会话重进 | 重启App |
|---|---|---|---|
| 113（自撤） | 待补 | 待补 | 待补 |
| 114（对方撤回） | 待补 | 待补 | 待补 |

## 七、最终结论

- Q1：deleteStatus=2 未在查询模型还原（已证实）；DB 持久化（deleteState 列）未证实（挂载卸载+映射未证实）。
- Q2：0/1/2 与接收/发送/撤回相关（部分证实），语义未证实。
- Q3：接收方撤回走 type=55→p_handlePushPackage→0x101c86f7c（直接写 deleteStatus=2）→setContent→updateMessage→p_updateMessage→UI；**不走 deleteMessage:**。原版实现未证实（dylib 缺失）。
- **task-038 阶段性结论保持**（RECEIVER_RECALL_PUSH_PATH_OBSERVED），**不标 PHASE_B 完成、不标 -47 可实施**。task-032 快照/还原/其他推送路径仍为未完成。
