# task-044 updateMessage / gji_updateMessage 与 addMessages / setter·ivar（只读）

## 〇、决定性答案（机制大幅收敛，仍标部分证实）

**原版撤回失效在"包分发"阶段**（不是模型初始化/状态变更/数据库持久化）：p_handlePushPackage: replacement 的 **type=55 分支跳过 orig（[0x297498]）不转发**（043 已证）→ **撤回包不进入原实现** → 后续 initWithPushPackage/updateMessage/写 DB **对撤回包不发生** → 消息行保持原样。

**证据链与等级**：
1. type=55 → p_handlePushPackage replacement 0x5200c 分支 → 0x52a24 → `0x52a2c cmp 55; 0x52a30 b.eq 0x52a60` 跳过 0x52a3c 的 `blr [0x297498]` → 返回（**部分证实**：043 已闭合）。
2. 未转发 orig → 原实现（`p_handlePushPackage:` 原始实现）不收到 type=55 包（**部分证实**：orig slot 0x297498 身份未闭合）。
3. 后续状态/持久化不发生（**推断**：因原实现未执行；本轮 updateMessage replacement 证实是"转发 orig + 日志、不直接写状态"，故撤回不进此链 → 自然不触及持久化）。

## 一、P1 逐条还原

### P1-1：`GJIMSessionService.updateMessage:` replacement（0x53ff4，VM 地址）

- **原始 IMP/签名**：宿主 `GJIMSessionService.updateMessage:`（`v24@0:8@16`）。
- **replacement 0x53ff4 控制流**：`0x54018-5402c` 对 arg 调方法（objc_msgSend）+ 辅助 `0x62908` + `0x65e40`（判断）；`0x54030 cbz w0,0x540a8`；`0x54034-540a4` **日志**（辅助 `0x61b50`，与 p_handlePushPackage/initWithPushPackage 同一日志函数）；`0x540a8-540b8 adrp 0x297000; ldr x8,[x8,#0x530]; ... blr x8` —— **转发 orig（[0x297530]）**。
- **strb 数 = 0** → **不直接写 ivar、不修改模型状态**。
- **结论（部分证实）**：updateMessage replacement = 判断 + 日志 + 转发 orig（[0x297530]），**不拦截、不直接改状态**。2 处 blr（均转发 orig 类，未逐条穷举分支）。

### P1-2：`GJIMMessageService.updateMessage:` replacement（0x54284）

- **本轮未反汇编**（时间/篇幅），**未证实**。两处未合并追踪（按约束 1 必须分开，此处标"未追"而非"同链"）。

### P1-3：`GJIMDBService.gji_updateMessage:`（0x5436c）

- **本轮未反汇编**，**未证实**（未追 SQL/表/字段/WHERE/绑定/执行结果）。
- **重要**：因 type=55 在 p_handlePushPackage 跳过 orig（不转发），**原实现的 gji_updateMessage 对撤回包不触发**（推断，未闭合）→ 撤回状态不写库，与"原版拦截后 deleteState 保持主流值 1、内容保留"一致（040 观察）。
- **注**：042 从重建版宿主 7.50.3 反汇编的 p_updateMessage SQL **不等于**原版 gji_updateMessage，未混用。

## 二、P2 逐条还原

- **`GJIMSessionService.addMessages:`（0x53cd4）**：**本轮未反汇编**，未证实（新增/更新/过滤未区分）。
- **setter 与直接 ivar**：**本轮未追**，未证实。三条状态通道（getter 读/直接读 ivar/直接写 ivar）未厘清；setRecallType: 维护的插件自有记录与 host 模型状态未分开核实。

## 三、反证方向结论

- **type=55 路径是否仍正常更新目标消息记录？** 本轮 updateMessage replacement 证实是"转发 orig + 日志、不直接写状态"；**但 type=55 在 p_handlePushPackage 根本不进 orig → 不进入 updateMessage 链**（推断）。因此"跳过 orig 是让撤回失效的关键阶段"解释**未被推翻**，但也**未闭合**（后续不发生的推断依赖 orig slot 身份）。
- 若后续（P1-3/gji）证实在别处对撤回包有更新，则须重新评估；本轮未取得该反证。

## 四、证据等级汇总

| 结论 | 等级 |
|---|---|
| p_handlePushPackage type=55 跳过 blr orig([0x297498])（043） | 部分证实 |
| SessionService.updateMessage replacement 转发 orig([0x297530])+日志、0 strb、不直接改状态 | **部分证实** |
| MessageService.updateMessage / gji_updateMessage | 未证实（未追） |
| addMessages / setter / 直接 ivar | 未证实（未追） |
| 原版撤回失效在"包分发"阶段（type=55 不进原实现→后续不发生） | **部分证实**（核心跳 orig 已证；"后续不发生"为推断，依赖 orig slot 身份） |
| orig slot 0x297498 是 p_handlePushPackage 原始 IMP | 未证实（槽位读取证实，安装写入未定位） |

## 五、P3 四项准入条件更新（只更新证据状态）

1. **type=55 控制流 + orig IMP 关系**：**部分闭合**（跳过 0x52a3c blr 已证；orig slot 身份未闭合）。
2. **PushPackage → 消息模型关键状态变化路径**：**部分/未闭合**（type=55 不进原实现 → 模型初始化不发生在撤回路径，强支持但依赖 orig slot）。
3. **消息状态 → 数据库持久化**：**未闭合**（gji_updateMessage 未追；但"撤回不进 orig → 不触及持久化"为推断）。
4. **getter/setter 与直接 ivar**：**未厘清**。

→ **仍不具备 P3 决策条件**（机制收敛但关键 orig 身份/后续路径未闭合）。

## 六、最终结论

- P1-1 已还原（转发 orig + 日志、不改状态）；P1-2/P1-3/P2 未追。
- **原版在哪个阶段让撤回失效**：**"包分发"阶段（p_handlePushPackage replacement 的 type=55 分支不转发 orig）**——**部分证实**（核心控制流已证；orig slot 身份、后续路径未闭合）。
- **-47 继续冻结**；P3 不具备决策条件；保持 task-038/040/041/042/043 阶段性结论，不标 PHASE_B 完成。