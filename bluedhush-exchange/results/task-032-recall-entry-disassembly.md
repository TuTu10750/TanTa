# task-032 7.50.3 撤回推送入口反汇编与 Hook 安全性核验（只读，不编包）

## 〇、本轮唯一问题的回答（先给结论）

**问题：在 7.50.3 上，能否安全地只拦截对方的撤回推送包，同时完整保留其他宿主消息处理行为？**

**答：尚不能确认——`handleingGRPCPrivatePackage:` 对「对方撤回」只发回执、不交给 delegate 入库，撤回的删除/状态变更真正路径不在该入口。仅凭此入口无法证明"吞掉对方撤回包能阻止撤回"，也无法证明"不影响其他消息"。故 -47 不具备实施条件。**

## 一、A. 主入口控制流（`GJIMEngine.handleingGRPCPrivatePackage:` 逐条反汇编）

- **签名**：`v24@0:8@16` = `void(id self, SEL, id pushPackage)`，imp `0x101c7e5c0`。
- **selector 全部解析**（selref→__objc_methname）：`messageType`、`sessionType`、`sessionId`、`messageId`、`from`、`isReadedFlag`、`header`、`integerValue`、`sharedInstance`、`BDMediator_uid`、`p_checkIfNeedBlockInternationalPackage:`、`gji_multiDelegate`、`gji_responsePushPackage:`、`msgReceiptRequestType:groupChat:sessionType:messageType:from:to:msgId:`、`addMessageReceiptWithSessionType:messageType:sessionId:messageId:from:receivedAck:type:`。

**控制流（arg=x19=PushPackage）**：
1. `p_checkIfNeedBlockInternationalPackage:` → 国际包处理分支。
2. `header` / `isReadedFlag` / `sessionType ∈ {4,5,8}` → 特殊包跳 `0x101c7e824`。
3. **`x22 = arg.messageType`**（`bl messageType`）。
4. **`cmp x22, #0x37`（55）→ `b.ne 0x101c7e788`**：**messageType != 55 走 788 分支**。
5. **messageType == 55 分支（0x101c7e6e8）**：
   - `x21 = [[sharedInstance BDMediator_uid] integerValue]` = **当前登录用户 UID**（`sharedInstance` 对全局类 0x108c8c000+0x6f8 发，再 `BDMediator_uid`，再 `integerValue`）。
   - `w25 = arg.from`（`bl from`）。
   - **`cmp x21, x25`（登录UID vs from）→ `b.eq 0x101c7e824`**：**from == 自己 → 跳 824**。
   - **from != 自己（对方撤回）→ 0x101c7e6f0 分支**：取 sessionType/messageType/sessionId/messageId/登录UID → 调 **`msgReceiptRequestType:groupChat:sessionType:messageType:from:to:msgId:`**（只发回执请求）→ 跳 814 返回。
6. **788 分支（非 55）**：`cmp x21,x25`（登录UID vs from）→ 相等跳 824 → 否则调 `addMessageReceiptWithSessionType:messageType:sessionId:messageId:from:receivedAck:type:`（w7=1）→ 814。
7. **824 分支**：`gji_multiDelegate` → `respondsToSelector:gji_responsePushPackage:` → 响应则 `gji_responsePushPackage:`（**把包交给 delegate = 真正的消息处理/入库路径**）→ 返回。

**关键结论（A）**：
- **messageType==55 是明确分支**（`cmp #0x37`），7.50.3 与原版一致 ✓。
- **方向判定 = `from == [[sharedInstance BDMediator_uid] integerValue]`（当前登录 UID）**：相等（自己）→ 824（delegate 处理）；不等（对方）→ **6f0 只发回执，不调 delegate**。
- **即：7.50.3 宿主对「对方撤回的 55 包」本来就不交给 delegate 入库，只发回执。** 撤回的删除/状态变更**不在本入口发生**。

## 二、B. 字段结构与身份判断

- **messageId**：`arg.messageId`（selector `messageId`），数字。
- **sess**：`arg.sessionId`（selector `sessionId`）+ `arg.sessionType`（selector `sessionType`）。
- **from**：`arg.from`（selector `from`），int（`w25 = from`）。
- **登录 UID 可靠获取**：`[[sharedInstance(全局类 0x108c8c000+0x6f8) BDMediator_uid] integerValue]`——这是 7.50.3 宿主自己用的登录 UID 取法，**可作为复刻的可靠来源**（比日志哈希可靠）。
- **发送方/接收方判定**：`from == 登录UID` → 自己（发送方）；`from != 登录UID` → 对方（接收方）。原版日志的"自撤放行/对方拦截"与此一致。
- **⚠️ 不能仅凭原版日志字段名推断**：7.50.3 的对象结构已通过反汇编确认（selector 链），但 `BDMediator_uid` 的返回类型（NSNumber→integerValue）需真机确认取值口径（UID vs 其他）。

## 三、C. Hook 安全性（-47 最重要前置）—— **未能确认安全**

- **入口是否处理普通消息/其他推送**：是。`handleingGRPCPrivatePackage:` 处理所有私有包（按 messageType/sessionType 分流），非 55 走 788 分支。
- **不调原实现是否漏副作用**：**风险高**。824 分支（from==自己）调 `gji_responsePushPackage:`（delegate 处理）；6f0 分支（对方撤回）调 `msgReceiptRequestType:...`（发回执）。若 hook 吞掉 55 包（不调原实现），会漏掉**回执发送**（对方可能重发）和 delegate 通知。
- **原实现是否有必须保留的状态更新**：824 分支的 delegate 处理是真正消息处理；6f0 分支发回执是协议必需。
- **是否存在同一推送包的其他处理入口**：**是**——`GJIMSessionService.p_handlePushPackage:`（按 sessionType 分类，无 55 判定）、`gji_responsePushPackage:`（多类实现）、sync 包路径 `parseSyncgRPCMsgPack`。撤回可能走 sync 包而非 push 包。
- **线程/重入/异常边界**：未验证。

**核心判断**：`handleingGRPCPrivatePackage:` 对「对方撤回」只发回执、不入 delegate——**撤回删除效果不在此入口**。hook 它吞包**未必能阻止撤回**（删除可能在别处），且会漏回执。**不能确认"只拦对方撤回包且不影响其他"安全。**

## 四、D. 兜底机制（3 秒增量快照）—— 本轮未逐条反汇编（时间/优先级）

- 原版日志证实：`定时扫描已启动（每 3 秒增量建快照，不依赖宿主 hook）+ 回前台全量复检已挂`；`快照淘汰：超限 N → 现存 4000 条（上限 4000 条 / 8MB；未保护 7 天）`。
- 定时器生命周期/前后台切换/分页/竞态**未在 7.50.3 反汇编确认**（标注未证实）。

## 五、E. 还原路径

- `GJIMDBService.p_insertForMessages:`（`v24@0:8@16`）+ `GJIMSessionService.addMessages:` 是入库落点（原版日志证实入库序列）。
- **原版日志 `还原`/re-insert 0 命中**——原版不做事后还原（撤回包入口被吞/宿主不入库，原消息行不变）。
- **不能因找到候选方法就默认需要复刻还原**——还原的实际调用条件和副作用未验证。

## 六、F. 假设—证据表

| # | 假设 | 状态 |
|---|---|---|
| 5 | 7.50.3 `handleingGRPCPrivatePackage:` 按 messageType=55 判定 | **已证实**（`cmp x22,#0x37`，反汇编） |
| 6 | 7.50.3 PushPackage 字段结构（messageId/sess/from） | **已证实**（selector 链：messageId/sessionId/sessionType/from） |
| 7 | 拦截后原消息行不变/不入库 | **未证实**（需真机；且本入口对方撤回本就不入 delegate） |
| 8 | from 类型/取值口径（登录UID） | **部分证实**（反汇编：from vs [[sharedInstance BDMediator_uid] integerValue]；UID 取值口径需真机） |
| 10 | 快照 3 秒内撤回边界 | **未证实** |
| 11 | hook `handleingGRPCPrivatePackage:` 安全（不影响其他消息） | **未证实，且倾向不安全**（漏回执、删除路径不在此） |
| 新增 | 非 55 推送不受影响 | **部分证实**（非55走 788 分支，与 55 分支分离） |
| 新增 | 同一撤回包重复到达处理 | **未证实**（原版日志 msgId=106 重复 2 次均幂等拦截，但 7.50.3 幂等机制未验证） |
| 新增 | 对方撤回包被吞后消息是否仍经其他路径进入会话 | **未证实**（关键缺口：删除/状态变更真正路径未定位） |
| 新增 | 发送方/接收方身份判断一致 | **部分证实**（from vs 登录UID） |
| 新增 | 普通消息/其他推送回归边界 | **未证实** |

## 七、G. 钩子数量纠正

任务 031 报告称「后悔药实为 7 个钩子」，按单独方法算是 **9 个**。原版装载日志（hooo.1:7804-7812）逐条：
1. 长按消息记录（父类 `longPressed:`）
2. 非文本长按清记录（语音 cell `longPressed:`）
3. 非文本长按清记录（打招呼卡 cell `longPressed:`）
4. 全类型长按记录（照片/视频 `longPressed:`）
5. 菜单 hook（`Blued.BDCustomMenuView` reloadData/layout/hideMenu —— 3 个方法）
6. 宿主删消息入口
7. 宿主删库入口
8. 宿主撤回动作
9. 会话删消息
10. 聊天页出现补做清理

**准确计数**：装载日志共 9 行（7804-7812），若按"独立 hook 类别"算，长按记录类（1-4）可能属同一 `longPressed:` 钩子族（父类+子类 cell），菜单 hook 含 3 个方法。**独立 hook 方法数 ≥ 9（长按×4 + 菜单×3 + 删消息 + 删库 + 撤回动作 + 会话删消息 + 聊天页清理 = 12 个方法，归为 9 个日志类别）**。**精确类名+方法名需在 7.50.3 逐个反汇编确认（本轮未做，标注待验证）**——不能因装载日志有 9 行就照抄 9 个钩子。

## 八、H. 证据边界补齐

- **addMessages NSArray(0) 不能单独证明"推送包被吞"**：7.50.3 `handleingGRPCPrivatePackage:` 对对方撤回（from!=自己）**本就不调 delegate**（走 6f0 只发回执），所以"不入库"是宿主行为，不是插件拦截的结果。**原版日志的"吞掉 type=55 推送包"与原版宿主版本行为对应，7.50.3 宿主行为不同**——不能直接套用。
- **快照兜底 vs 主链路分开归档**：主链路 = 入口拦截（原版）；快照扫描/缺行检测/还原 = 兜底。本轮确认 7.50.3 的入口拦截路径与删除真正路径未对齐，兜底不能替代主链路。

## 九、最终结论

- **A/B 已钉死**：`handleingGRPCPrivatePackage:` 的 messageType==55 分支、`from == [[sharedInstance BDMediator_uid] integerValue]` 判定、对方撤回走 6f0 只发回执不入 delegate。selector 链全部反汇编确认。
- **C 未能确认安全**：该入口对对方撤回只发回执，撤回删除真正路径不在此；hook 吞包会漏回执、且未必阻止撤回。
- **-47 不具备实施条件**。缺的关键证据：**「对方撤回导致原消息消失/状态变更的真正路径」**——可能是 sync 包路径（`parseSyncgRPCMsgPack`）、delegate `gji_responsePushPackage:`（824 分支只 from==自己走）、或宿主收到 55 后另有 updateMessage/deleteMessage 逻辑。**必须先定位这条删除路径，才能设计"只拦对方撤回且不影响其他"的 hook。**
- **下一步**：反汇编 `parseSyncgRPCMsgPack`（sync 包撤回路径）、`gji_responsePushPackage:`（delegate 处理）、`GJIMSessionService.deleteMessage:`，定位撤回删除真正发生地；并确认 7.50.3 撤回到底走 push 包还是 sync 包。
