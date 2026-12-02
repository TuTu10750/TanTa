# task-030 根因已定位：setRecallType 拦截时记录撤回事件，复检读插件事件记录（编 -46 release）

## 一、setRecallType 签名核对（objc_meta.txt）

- `setRecallType:` types = `v20@0:8i16` → `void(id self, SEL, int value)`。**现有钩子签名 `void(id, SEL, int)` 正确。**
- `recallType` getter types = `i16@0:8` → `int(id, SEL)`。
- `msgId` 属性：`T@"NSString"` → **msgId 是 NSString**（不是数字）。现有快照用 `unsignedLongLongValue` 转数字，事件记录用 NSString 原值。
- `_recallType` ivar：`Ti,N,V_recallType`（int）。
- 消息对象类型：`GJIMMessageModel`（setRecallType 的 self）。
- sid 获取：`HushSnapCurrentSid()`（当前会话 sid）；msgId 获取：`[self valueForKey:@"msgId"]`（KVC 直取，禁 performSelector）。

## 二、受控撤回确认的实际非 0 recallType 值

- **本轮尚未实测**（无真机操作），由 -46 真机受控撤回确认。诊断日志位置：`HushRepl_GJIMMessageModel_setRecallType_` 收到非 0 值时打 `[AntiRecall] blocked, skip orig (recallType=%ld)`，并 `[Snap] 撤回事件记录 sid=… msgId=… recallType=%d 新增=… 事件总数=…`。**真机日志里 `recallType=` 后的实际值即为实测值。**
- 按 GPT 边界：不把任意非 0 值无条件当真实撤回——本轮记录所有非 0 值到事件表，真机日志确认实际值；若正常渲染也触发非 0，需下轮加过滤（本轮先记录+观察）。

## 三、事件记录设计

- **键**：`sid:msgId`（sid=当前会话 sid 字符串，msgId=GJIMMessageModel.msgId 字符串）。
- **保存字段**：`sid`、`msgId`、`recallType`（非 0 原始值）、`time`（事件时间戳）。
- **持久化位置**：`Documents/hush_recall_events.plist`（NSDictionary，key=sid:msgId，value=dict）。安装时 `HushSnapLoadRecallEvents` 加载，记录时 `writeToFile atomically` 写盘。
- **幂等**：`HushSnapRecordRecallEvent` 锁内 `if (sRecallEvents[key] != nil) existed=YES` 不重复写；同一事件重复触发只记一次、不重复计数。还原侧 `sIntercepted` 集合仍防同 msgId 重复还原。
- **清理策略**：`HushSnapSetCurrentSid` 会话切换时调 `HushSnapPruneRecallEventsLocked(keepSid)`，只保留当前 sid 的事件，删旧会话并写盘。事件表有界，不永久增长。

## 四、复检改动点

- `HushSnapRecheckOneSid` 比对循环：**主判定 = `HushSnapHasRecallEvent(sid, msgIdStr)`**（读插件自己的撤回事件记录），命中 → `revoked=YES, state="事件记录命中"` → 走**现有快照还原链**（`sToRestore` → `HushSnapRestoreOnDbQueue`）。
- **不再依赖被拦截的 recallType getter** 判撤回。
- DB 逐条查询链（`p_messageWithToken:msgId:`）**保留作辅助对照**（记录 content 状态），**不作撤回主判定**（recallType getter 被拦截恒 0，不据此判）。
- 未改 getter、未放行 setter、未挂网络请求、未重做数据库查询。

## 五、-46 构建产物（release，DEBUG=0）

- deb：`com.hush.bluedhush_5.19.4-46_iphoneos-arm64.deb`（101210 字节，release 无 debug 后缀）
- dylib：`BluedHush.dylib` **422656 字节**（release 去符号，比 debug 版小）
- plist：305 字节
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-46_iphoneos-arm64.deb`
- 验证：`撤回事件记录`/`发现撤回(事件记录)`/`事件记录命中`/`hush_recall_events.plist` 编入；`p_getAllMessagesWithToken`=0。
- 119 钩子、快照独立安装 0、冻结项（getter/setter 放行/网络/DB查询/token强引用/sDbQueue/完成计数/4秒完成行/快照格式/017/018）均未动。
- GitHub builds 已更新（只留 -46，旧的 -45 已删）。

## 六、数据库文件名最小核对

- 活动账号 uid = **120159476**（LoginDB.loginUserTable）。
- `120159476DB.sqlite` = **活动账号(120159476)的主消息库**。文件名对应**账号 UID**，不是会话 sid——这是宿主正常命名规则（账号级 DB，内含多会话）。
- 105 在 `120159476DB.sqlite`：messageId=105、sessionId=100938367、content="250399"，与插件快照/日志一致。
- **结论：120159476DB.sqlite 就是当前宿主主消息库，不是错误数据库。** 文件名差异（120159476 vs 100938367）是账号 UID vs 会话 sid 的区别。

## 七、受控复测流程（供 Arue 用 -46 执行）

1. 记录当前会话 sid 和 hush.log 起始位置。
2. 发一条可明确识别的测试消息，记录 msgId。
3. 确认插件已抓取快照（等 10 秒或日志见「快照已存」）。
4. 由对方在同一日志窗口内撤回该消息。
5. 记录撤回时间、msgId。
6. **观察事件记录级**：日志出现 `[AntiRecall] blocked, skip orig (recallType=<非0>)` + `[Snap] 撤回事件记录 sid=… msgId=… recallType=<非0> 新增=是`；键 sid:msgId 正确；重复撤回同一条不重复记（幂等）。
7. 等下一轮复检完成。**观察复检命中级**：`[Snap] 比对 sid=… msgId=… 状态=事件记录命中` + `[AntiRecall] 发现撤回(事件记录)` + `发现撤回>0`。
8. **观察最终功能级**：`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`；消息在聊天里恢复显示。
9. 再发一条不撤回的对照消息，确认不误判为撤回。
10. 观察：拦截行为不变（撤回不显示到 UI）；`hush_recall_events.plist` 不永久增长（会话切换后旧事件被清理）。

## 八、最终结论

- 工作包完成：setRecallType 签名核对、事件记录机制（sid:msgId 键、持久化 plist、幂等、会话切换清理）、复检改读事件记录、数据库文件名核对均完成。
- **-46 可进入真机复测。** 判据三级：事件记录级（非 0 值记录、键正确、幂等）→ 复检命中级（命中事件、发现撤回>0）→ 最终功能级（现发现撤 → 还原写库成功）。
