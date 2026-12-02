# task-043 闭合 p_handlePushPackage: type=55 分支（只读）

## 〇、决定性答案（重大进展，部分证实）

**原版在 p_handlePushPackage: replacement 的 type=55 分支跳过 orig 调用（不转发原实现）——撤回包不进入原实现，这是让撤回失效的关键阶段（包分发/状态变更前）。**

**P0 闭合证据（p_handlePushPackage: replacement 0x51258，VM 地址）**：
1. `0x52004: cmp x21, #0x37`（55）→ `0x52008: b.ne 0x52a24`（非 305/55 跳 52a24）。
2. **type=55（及 305）→ 0x5200c 分支**：记日志 + 调 `_HushKeyValue`(0x3aca4) + 辅助 0x45890/0x5d580/0x5f054 + 标志检查 `[0x297790]`（`cmn x8,#1; b.ne 0x52ac0`；0x52ac0 是 `bl 0x1d69a8`(os_log?) 后回 0x52190，非拦截）。
3. **汇合到 0x52a24**（b.ne 目标）：`0x52a2c: cmp x21, #0x37`（55）→ **`0x52a30: b.eq 0x52a60`**（type=55 **跳过** 0x52a3c）；`0x52a34: cmp x21,#0x131`（305）→ `0x52a38: b.eq 0x52a60`。
4. **`0x52a3c-0x52a50`: `adrp x8,0x297000; ldr x8,[x8,#0x498]; ...; blr x8`** —— **只有非 305/55 的消息才调用这个 orig（[0x297498]）**。
5. **0x52a60 → 返回**（清理栈，`b 0x1d699c`）。

**结论**：**type=55（及 305）→ 0x52a60 返回，跳过 0x52a3c 的 blr orig（[0x297498]）→ 撤回包不转发给原实现**。这支持"p_handlePushPackage 是撤回失效主战场"假设（反向检验结果 (a)：type=55 分支跳过 orig）。

**⚠️ 证据边界（未闭合）**：
- 0x297498 是否确为 `p_handlePushPackage:` 的 orig IMP 保存槽位——**槽位存在 + replacement 读取已证实，安装代码写入该槽位未定位 → 部分证实**（不写"已证实是 host orig"）。
- type=55 分支（0x5200c→0x52a24）内部是否还有**其他** orig 调用（3 处 blr 中 51d6c 在 0x51d6c < 0x52000，5170c/51754 也在前半段，**不在 type=55 分支**；但未逐条穷举全段）→ 部分证实。
- x21 来源：`0x51ff4: bl 0x1d6960`（对 x28 调 messageType 类）→ x21 = 消息类型值；`cmp #0x131`(305) 与 `cmp #0x37`(55) 的关系——**不能仅凭常量数值认定是两个消息类型**，需 messageType 实际取值（未真机）→ 标部分。

## 一、P0 六项"不得出"结论的逐项说明

| 不得出的结论 | 本轮证据 |
|---|---|
| type=55 到达后一定被拦截 | **部分证实**：type=55 跳过 blr orig（[0x297498]）→ 不转发，倾向"被拦截"；但 orig slot 未闭合、分支内未穷举 |
| 标志位就是防撤回开关 | **不得出**：`[0x297790]` 仅知"被检查"（cmn/b.ne），来源/写入者/是否 switch_anti_recall 控制**未追** → 只写"标志位检查" |
| _HushKeyValue 一定记录撤回状态 | **不得出**：仅知被调用（0x3aca4），**未追其实现** → 未证实 |
| 0x45890 一定执行阻断 | **不得出**：仅知被调用，**未追实现** → 未证实 |
| 函数在该分支不会调 orig | **已证实（局部）**：type=55 → 0x52a60 跳过 0x52a3c blr；但**不排除**分支内其他 blr（部分） |
| 该函数一定是最终让消息保留的阶段 | **不得出**：仅证 type=55 不转发 orig，未证下游状态/持久化 → 未证实 |

## 二、反向检验结论

- type=55 → 跳过 orig（[0x297498]）→ 原实现不接收撤回包 → **(a) 分支跳过 orig、改变后续处理** → **主战场假设得到支持**（非推翻）。
- **但**："调用 orig 不等于没有拦截" 的反面也成立——此处是**不调 orig**，更强；仍需证最终状态效果（P1/P2 未追，未闭合）。

## 三、P1（updateMessage / gji_updateMessage）

- **本轮未反汇编**（时间/篇幅），**未证实**。待查：GJIMSessionService.updateMessage:（0x53ff4）、GJIMMessageService.updateMessage:（0x54284）、GJIMDBService.gji_updateMessage:（0x5436c）的 SQL/表/字段/WHERE/绑定/执行结果。
- 注：042 已从**宿主 7.50.3** 反汇编出 p_updateMessage SQL（`UPDATE messageTable SET deleteState=?,... WHERE ...`），但那是**重建版宿主**，**不等于原版 dylib 的 gji_updateMessage 实现**（原版是另一套 p_/gji_ 方法）。**不能混用**。

## 四、P2（addMessages / setter / ivar）

- **未追**，**未证实**。setter/直接 ivar 三条状态通道未厘清。

## 五、证据等级汇总

| 结论 | 等级 |
|---|---|
| p_handlePushPackage replacement 对 type=55 跳过 blr orig（[0x297498]），直接返回 | **部分证实**（分支闭合；orig slot 未闭合、分支内未穷举） |
| 原版在 p_handlePushPackage 让 type=55 不进入原实现（撤回失效关键阶段） | **部分证实** |
| 0x297498 是 orig IMP slot | 部分证实（槽位读取证实，安装写入未定位） |
| 标志位 [0x297790] 是防撤回开关 | 未证实（仅知被检查） |
| _HushKeyValue / 0x45890 阻断撤回 | 未证实（仅知被调用） |
| updateMessage/gji_updateMessage 持久化路径 | 未证实（未追） |
| setter/ivar | 未证实（未追） |

## 六、P3 四项准入条件更新

1. **type=55 控制流 + orig IMP 关系**：**部分闭合**（type=55 跳过 0x52a3c blr orig 已证；orig slot 0x297498 安装写入未定位、分支内未穷举）。
2. **PushPackage → 消息模型关键状态变化路径**：**未闭合**（initWithPushPackage 已证不改状态；p_handlePushPackage 之后→模型/下游未追）。
3. **消息状态 → 数据库持久化路径**：**未闭合**（P1 未追）。
4. **getter/setter 与直接 ivar**：**未厘清**。

→ **仍不具备 P3 决策条件**（但 P0 取得决定性进展：type=55 分支不转发 orig）。

## 七、最终结论

- **P0 闭合**：p_handlePushPackage replacement 对 type=55 分支**跳过 orig（[0x297498]），直接返回**——撤回包不进入原实现（部分证实，orig slot/分支穷举未闭合）。
- P1/P2 未追（未证实）。
- **原版在哪个阶段让撤回失效**：**部分还原**——**p_handlePushPackage replacement 的 type=55 分支不转发 orig（包分发/状态变更前）**；但完整状态/持久化路径未闭合，仍写"未完全确认"（不写成"原版在 p_handlePushPackage 阶段让撤回失效"已定论）。
- **-47 继续冻结**；P3 不具备决策条件；保持 task-038/040/041/042 阶段性结论。
