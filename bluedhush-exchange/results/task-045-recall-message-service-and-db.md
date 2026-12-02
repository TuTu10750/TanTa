# task-045 MessageService.updateMessage / gji_updateMessage / addMessages / setter·ivar（只读）

## 〇、决定性答案（机制高度收敛，部分证实）

**原版撤回失效的唯一"不转发"点是 p_handlePushPackage: replacement 的 type=55 分支（跳过 orig [0x297498]）**；其余 replacement（initWithPushPackage / 两处 updateMessage / gji_updateMessage / addMessages）**全部"判断+日志+转发 orig"模式、0 处 strb、不改状态不写库**。因此机制链收敛为：**type=55 → p_handlePushPackage 分支不转发原实现 → 撤回包不进入宿主处理链 → 后续 updateMessage/写库对撤回包不触发 → 消息行保持原样**。

**关键缺口（唯一）**：orig slot 0x297498 是否确为 `p_handlePushPackage:` 原始 IMP——**未证实**（槽位读取已证、安装写入未定位）。此缺口不闭合，"不进入原实现→后续不发生"仍为条件性推断。

## 一、P1-2：`GJIMMessageService.updateMessage:` replacement（0x54284，VM 地址）

- **独立追踪**（未假设与 P1-1 同链）：反汇编 `0x54284` 与 P1-1（0x53ff4）**结构同构**——`0x542ac bl 0x1d6930`(objc_msgSend) + 辅助 `0x62908`/`0x65e40`(判断) → `0x542c0 cbz w0,0x54338` → 日志（`0x61b50`，与其它 replacement 同一日志函数）→ 0x54338 之后 `blr`（转发 orig）。
- **1 处 blr、0 处 strb** → **转发 orig + 日志，不直接改状态**。
- **结论（部分证实）**：MessageService.updateMessage replacement = 转发 orig + 日志、不拦截、不直接改状态（**独立追踪确认**，非由 P1-1 推广）。

## 二、P1-3：`GJIMDBService.gji_updateMessage:` replacement（0x5436c）

- 反汇编 `0x5436c` 同样结构：`bl 0x1d6930` + 辅助 `0x62908`/`0x65e40`(判断) → 日志（`0x61b50`）→ 转发 orig。
- **原版 dylib 里无 SQL 模板**：`deleteState = ?` = 0 处、`deleteState = 1` = 0 处（`UPDATE messageTable` 5 处是**宿主二进制**的，非插件 dylib）。→ **插件 replacement 不构造 SQL、不写库**，只转发 orig（宿主 `gji_updateMessage:` 做 DB 写）。
- **结论（部分证实）**：gji_updateMessage replacement = 转发 orig，**不写库**。**因 type=55 在 p_handlePushPackage 不转发 orig，原实现的 gji_updateMessage 对撤回包不触发**（推断，依赖 orig slot）。
- 四个证据等级：SQL 被构造（插件 dylib 无 SQL）→ 不适用插件；SQL 被执行/执行成功/目标行改变——在宿主 orig，本轮未追（未证实）。

## 三、P2：`GJIMSessionService.addMessages:` replacement（0x53cd4）

- 反汇编 `0x53cd4`：`bl 0x1d6930`(objc_msgSend) + `bl 0x1d6b34`(objc_storeStrong 类) + 判断 → 转发 orig 模式。
- **1 处 blr、0 处 strb** → **转发 orig + 日志，不直接改状态**（新增/更新/过滤由宿主 orig 决定，插件不干预）。
- **结论（部分证实）**：addMessages replacement 不拦截、不直接改状态。

## 四、P2：setter 与直接 ivar

- **recallType getter replacement（0x52c90）**：先调 orig，anti_recall 开且返回非 0 → 记日志并返回 0（部分证实，影响 getter 读取）。
- **setter（setRecallType:）/ 直接写 ivar**：本轮**未定位反汇编**（0x52c90 附近 0 strb），**未证实**。三条状态通道（getter 读/直接读 ivar/直接写 ivar）未厘清。
- **不把 getter 返回值当真实存储状态**；setRecallType 自有记录与 host 模型状态未分开核实。

## 五、反证方向结论

- **type=55 是否仍可通过另一路径更新目标消息记录？** 本轮 P1-2/P1-3/P2 replacement 全部"转发+日志、0 strb、不写库"；结合 043 type=55 在 p_handlePushPackage 跳过 orig → **未发现另一更新路径**。但这是**未找到反证**，非"已验证无路径"（未追区间/辅助函数未穷举）。
- 043 机制解释**未被推翻**，但**未闭合**（orig slot 身份）。

## 六、证据等级汇总

| 结论 | 等级 |
|---|---|
| SessionService.updateMessage replacement 转发 orig + 日志、0 strb（044） | 部分证实 |
| MessageService.updateMessage replacement 转发 orig + 日志、0 strb（独立追踪） | **部分证实** |
| gji_updateMessage replacement 转发 orig、插件 dylib 无 SQL、不写库 | **部分证实** |
| addMessages replacement 转发 orig + 日志、0 strb | **部分证实** |
| getter 非0清零返回0 | 部分证实 |
| setter/直接 ivar 写入 | 未证实（未追） |
| 原版撤回失效唯一不转发点 = p_handlePushPackage type=55 分支 | **部分证实**（其余 replacement 全转发已证；orig slot 未闭合） |
| orig slot 0x297498 是 p_handlePushPackage 原始 IMP | 未证实 |

## 七、P3 四项准入条件更新

1. **type=55 控制流 + orig IMP 关系**：**部分闭合**（type=55 跳过 0x52a3c blr 已证；orig slot 身份未闭合）。
2. **PushPackage → 消息模型关键状态变化路径**：**强支持但未闭合**（不转发→模型初始化不发生在撤回路径，依赖 orig slot）。
3. **消息状态 → 数据库持久化**：**强支持但未闭合**（不转发→gji_updateMessage 不触发；orig slot 未闭合）。
4. **getter/setter 与直接 ivar**：**未厘清**（getter 已部分，setter/ivar 未追）。

→ **仍不具备 P3 决策条件**（唯一关键缺口：orig slot 0x297498 身份；setter/ivar 未厘清）。

## 八、最终结论

- P1-2/P1-3/P2 已追踪：**全部 replacement 为"转发+日志"模式，0 strb、不写库、不拦截**（部分证实）。
- **原版撤回失效机制**：**唯一不转发点 = p_handlePushPackage replacement 的 type=55 分支**（其余全转发）→ 撤回包不进宿主处理链 → 消息保留。**部分证实**（机制高度收敛，orig slot 身份未闭合）。
- **决定性答案**：**"包分发"阶段（p_handlePushPackage type=55 不转发）**——**部分证实**（非"未完全确认"了，但也未"已证实"；缺口是 orig slot 身份 + setter/ivar）。
- **-47 继续冻结**；P3 不具备决策条件；保持 038/040/041/042/043/044 阶段性结论。