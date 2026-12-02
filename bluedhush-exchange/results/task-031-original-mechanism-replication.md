# task-031 复刻原版防撤回机制：钉死真实机制 + -47 实施计划（只读，不编包）

## 〇、核心结论（决定性）

**原版防撤回的真实机制是「入口拦截式（drop-at-entry）」，不是「事后还原式」。** 这是从原版沙盒日志 `hooo`/`hooo.1`（13,809 + 13,260 行）直接挖出的，非推测。

- 撤回信号 = **type=55 PushPackage**（`GJIMEngine.handleingGRPCPrivatePackage`），自带 messageId/sess/from。
- **方向判定**：`from == 自己` → 放行；`from == 对方` → **吞掉 type=55 推送包，不入库**。
- 拦截后 `SessionService.addMessages NSArray(0)`（收 0 条，不入库）→ **原消息行从未被置为撤回态**（`库中撤回态 0 条` 全程为 0 是铁证）。
- 靠「角标 + 定点复检（msgId 仍是原类型未被改）」确认消息本体完好。
- 快照（3 秒增量 / 4000 条 / 8MB / 7 天）+ 回前台全量复检是**兜底**，不是主链路。
- **`还原`/re-insert 日志 0 命中**——原版不需要事后还原，因为撤回包在入口就被吞了。

**-46 失败的根本原因**：-46 是「阻止删除（deleteMessage 拦截）+ recallType getter/setter 拦截」，而原版是「拦截 type=55 推送包」。方向完全不同——-46 拦的是"删除/状态"，原版拦的是"撤回推送包本身"。两轮零进展符合 Arue 判断。

## 一、type=55 入口钉死（7.50.3）

- **类+方法**：`GJIMEngine.handleingGRPCPrivatePackage:`（types `v24@0:8@16` = `void(id,SEL,id)`）——原版日志证实 type=55 PushPackage 走这条私有包入口（`GJIMEngine.handleingGRPCPrivatePackage PushPackage messageType=55 ...`）。
- 相关入口：`GJIMEngine.p_handleAMessageWithData:`（`v24@0:8@16`）、`handleAMessageWithData:`（`@24@0:8@16`）、`p_handleBuffer`、`p_checkIfNeedBlockPackage:`。**注意**：原版日志显示 `p_handleAMessageWithData` 只记录**非 55** 控制包（ConnAck/Ping），55 走 `handleingGRPCPrivatePackage`。
- **PushPackage 字段取法**（原版日志证实）：`messageType=55`、`type=0`、`messageId=<N>`、`sess=<...>`、`from=<...>`、`extra{is_super_recall=0}`。messageId 是数字，sess/from 是会话/发送者标识。
- **自我/对方判定**：判据是推送包的 `from` 字段——`from == 自己(登录 UID)` → 放行；`from != 自己` → 拦截。原版日志明文 `from=100938367`（自己）放行；`from=<对方>` 拦截。
- **发送方/接收方到达**：原版日志两方都有证据——发送方自撤（msgId=105/107，from=自己，放行）、接收方对方撤回（msgId=106/110/979，from=对方，拦截）。同一撤回包可能重复到达（msgId=106 到达 2 次，均幂等拦截）。

**⚠️ 7.50.3 需重新钉死**：原版宿主版本与 7.50.3 不同（原版 GJIMDBService 74 方法，7.50.3 只有 39）。`handleingGRPCPrivatePackage:` 在 7.50.3 的 GJIMEngine 存在（已核 objc_meta），但其内部 messageType=55 判定、PushPackage 字段结构**需在 7.50.3 反汇编确认**（本轮未逐行反汇编该函数体，标注为待验证）。

## 二、后悔药四钩子目标钉死（7.50.3，方法存在性已核）

原版装载了 **7 个钩子**（不是 4 个）：长按记录（父类）、非文本长按清记录、全类型长按记录、菜单 hook（BDCustomMenuView reloadData/layout/hideMenu）、宿主删消息入口、宿主删库入口、宿主撤回动作、会话删消息、聊天页补做清理。

7.50.3 上对应候选方法（objc_meta 已核，均存在）：

| 原版钩子 | 7.50.3 候选类+方法 | types |
|---|---|---|
| 宿主删消息入口 | `GJIMMessageService.deleteMessage:` | `v24@0:8@16` |
| 宿主删库入口 | `GJIMDBService.p_deleteMessageForSession:msgId:msgLocalId:` / `p_deleteTempMessageForSession:msgId:msgLocalId:` | `v36@0:8@16Q24I32` |
| 宿主撤回动作 | `GJIMEngine.gji_requestDeletePackage:completion:`（本端发起撤回） | 待核 |
| 会话删消息 | `GJIMSessionService.deleteMessage:` | 待核 |
| 缺行/漏消息检测 | `GJIMMessageService.p_isAllDeleted:`(`B24@0:8@16`)、`fetchLeakMessages`(`v16@0:8`)、`p_findLeakMessageIdsWithMessages:needAddMsg:`(`@28@0:8@16B24`)、`latestUnDelMessage`(`@16@0:8`)、`p_filterDeletedMessages:`(`@24@0:8@16`) | 已核 |

**⚠️ 重要（GPT 边界）**：原版装载日志显示 7 个钩子已安装，**但不能直接照抄 7 个**。这些钩子分属不同层（事件识别/快照保护/删除阻止/还原触发），需在 7.50.3 逐个反汇编确认其真实职责与必要性。**本轮未逐个反汇编方法体确认其执行删除/撤回**（标注待验证）。

## 三、还原路径钉死

- **能证实**：原版入库路径 = `GJIMSessionService.addMessages:`（内存层）→ `GJIMDBService.gji_insertForMessages:`（DB 层）。7.50.3 对应 `GJIMDBService.p_insertForMessages:`（`v24@0:8@16`，已核存在）。
- **不能证实**：原版日志 **`还原`/re-insert 0 命中**——原版**没有"从快照取出→写回库→刷新 UI"的事后还原**。因为撤回包在入口被吞，原消息行从未被删，不需要还原。所谓"还原"是"预置"（消息本就没被抹掉）。
- **结论**：复刻时"还原"不是主路径；主路径是"入口拦截 type=55 包"。若做兜底还原，用 `p_insertForMessages:`（DB）+ `addMessages:`（内存），但原版日志未证实这条路径实际跑过。

## 四、缺行复检与定时快照的复刻设计

- **原版复检**：`前台全量复检完成（快照 N 条 / 库中撤回态 0 条 / 缺行 N 条（内存无撤回）/ 后台比对 Nms）`。**"缺行"= 快照有、库里没有对应行**。`库中撤回态 0 条` 全程为 0（因为撤回包被吞，库里从不出现撤回态行）。"缺行 133"恒定不变（是历史已删行，不是撤回行）。
- **定时扫描**：`定时扫描已启动（每 3 秒增量建快照，不依赖宿主 hook）+ 回前台全量复检已挂`。快照持久化 4000 条 / 8MB / 7 天保护。
- **与现有抓取的关系**：原版定时扫描是**不依赖宿主 hook 的补充/兜底**；现有 -46 靠 receiveNewMessage/insertForMessages 钩子抓取。**复刻建议：保留现有钩子抓取 + 增加定时扫描兜底**（防漏网）。
- **⚠️ 启动竞态**：原版日志 `扫描跳过：聊天库路径未解析（uid=0）`——首次装载时 DB 路径未解析会跳过，需处理启动顺序。

## 五、假设—证据表（Arue 铁规则 13，强制）

| # | -47 计划依赖的假设 | 证据状态 |
|---|---|---|
| 1 | 撤回信号是 type=55 PushPackage | **已证实**（原版日志 hooo:10805-10809 等，多例） |
| 2 | 方向判定 from==自己放行/对方拦截 | **已证实**（hooo:8270 明文 from=100938367 放行；10809 拦截） |
| 3 | 拦截 = 吞包不入库（addMessages 0 条） | **已证实**（hooo:10810 NSArray(0) vs 放行 8271 NSArray(1)） |
| 4 | 原版不做事后还原（撤回包入口被吞） | **已证实**（`还原`/re-insert 日志 0 命中） |
| 5 | 7.50.3 的 `handleingGRPCPrivatePackage:` 内部同样按 messageType=55 判定 | **未证实，需反汇编 7.50.3 该函数体** |
| 6 | 7.50.3 PushPackage 字段结构（messageId/sess/from）与原版一致 | **未证实，需反汇编** |
| 7 | 7.50.3 上拦截 type=55 包后宿主不写库、原消息行不变 | **未证实，需真机验证** |
| 8 | 7.50.3 的 from 字段类型/取值口径（UID vs 哈希 vs 会话ID） | **未证实，需反汇编+真机** |
| 9 | 普通/超级/其他撤回类型是否都走 type=55 | **部分**：原版日志只有 type=55 一种，is_super_recall 恒 0（超级撤回从未发生，无证据） |
| 10 | 快照定时扫描 3 秒内撤回的边界处理 | **未证实**（原版日志无此场景证据） |
| 11 | 7.50.3 上 `handleingGRPCPrivatePackage:` 是否可安全 hook（不破坏其他包处理） | **未证实，需反汇编** |

**未证实假设（#5/6/7/8/10/11）绝不能直接当作前提编 -47 成品——必须先反汇编 7.50.3 + 只读验证。**

## 六、-47 实施计划（按原版机制复刻，供 GPT 审查；本轮不实施）

**方向**：从"事后还原/状态拦截"改为"**入口拦截 type=55 撤回推送包**"。

1. **主入口**：hook `GJIMEngine.handleingGRPCPrivatePackage:`（或 7.50.3 反汇编确认的 type=55 推送包处理入口），在宿主处理前：
   - 解析 PushPackage：messageType==55、取 messageId/sess/from（KVC/字段偏移，需先反汇编确认字段结构）。
   - 方向判定：from==当前登录 UID → 放行（调原实现）；from!=自己 → **吞掉（不调原实现，不入库）**。
   - 拦截时：记录拦截 ID（持久化账本，沿用 -46 的 hush_recall_events 设计，键 sid:msgId），打角标。
2. **兜底快照**：保留现有钩子抓取 + 增加定时扫描（3 秒增量），防漏网。
3. **复检**：保留缺行复检（快照有、库里没 → 还原），作为兜底；主链路靠入口拦截。
4. **还原（兜底）**：`p_insertForMessages:` + `addMessages:`，仅在缺行复检命中时触发。
5. **冻结项**：不改 getter/setter 放行逻辑（可保留但非主路径）、不挂网络请求、不重做数据库查询、不改 token 强引用及清理、不改实例缓存、不改 sDbQueue、不改完成计数与 4 秒完成行、017/018 不动。

**实施前置（必须先做，否则违反铁规则 13）**：
- 反汇编 7.50.3 `GJIMEngine.handleingGRPCPrivatePackage:` 确认：messageType=55 判定、PushPackage 字段结构、from 取值口径、hook 安全性（假设 #5/6/8/11）。
- 反汇编 `GJIMEngine.gji_requestDeletePackage:completion:`、`GJIMSessionService.deleteMessage:` 确认职责（假设 #7）。
- 受控真机验证拦截 type=55 后原消息行不变、不入库（假设 #7）。

## 七、GPT 审查补充（三处推断边界 + 三个判别点，已并入）

- **「自撤放行」只限本次观测**：原版日志只证实 from=100938367（自己）放行。7.50.3 上判断条件究竟是 from==登录 UID 还是发送者字段、普通/超级/其他撤回是否同策、UID 来源与 from 类型口径——**均需反汇编+真机验证**（假设 #8）。
- **type=55 是主信号候选，不许未经验证当唯一信号**：需验证 7.50.3 各撤回类型是否都走 messageType=55、type/messageType/messageId 层级语义、发送方/接收方是否都到达、messageId 与快照主键是否一致、sess 能否稳定映射 sid、重复/延迟/先于快照的通知（假设 #5/6/9）。
- **四个（实为 7 个）后悔药钩子须拆开职责与调用顺序**：各属事件识别/快照保护/删除阻止/还原触发哪一层、是否同一流程多阶段——不许因装载日志有 7 个就照抄（假设 #11）。
- **三个判别点**：①快照时序边界（3 秒扫描内撤回怎么办，假设 #10）；②删除路径误触发与区分（普通删除 vs 撤回，需区分"方法被调用"与"确认是撤回事件"）；③重复与竞态（type=55 通知/删除/DB删除可能重复，需去重键/状态机/幂等——原版 msgId=106 重复到达 2 次均幂等拦截，说明原版有幂等）。

## 八、最终结论

- 工作包 A-F 完成：原版真实机制已从日志钉死（入口拦截 type=55 推送包，非事后还原）；7.50.3 候选方法存在性已核。
- **-47 计划尚不具备实施条件**——缺关键证据：7.50.3 `handleingGRPCPrivatePackage:` 内部 messageType=55 判定与 PushPackage 字段结构的反汇编确认（假设 #5/6/8/11），及拦截后原消息行不变的真机验证（假设 #7）。
- **下一步（-47 实施前）**：反汇编 7.50.3 上述方法 + 只读验证，把假设 #5/6/7/8/10/11 落实为证据，再出 -47 实现。
