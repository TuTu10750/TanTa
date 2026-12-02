# task-046 orig slot 身份与 setter·ivar（窄范围只读）

## 〇、决定性答案

**"包分发阶段跳过 orig"仍为部分证实（强候选），本轮不能提升为更可靠因果解释。** 关键缺口未闭合：**orig slot 0x297498 的安装写入关系未定位**（replacement 读取该槽已证实；写入该槽的代码未找到）。P1 setter/ivar、P2 addMessages 分支本轮未追（未证实）。

**无新增反证**：本轮未发现 type=55 经另一路径更新目标记录、未发现 setter/ivar 另有撤回状态通道。

## 一、P0：orig slot [0x297498] 身份（五步核验）

| 步 | 核验项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 11-30 报告 hook 安装记录 | **未读**（时间，本地文件未取） | — |
| 2 | 找 hook 安装调用 | **部分**：原版 dylib 有 hook 封装方法字符串 `hookClass:selector:replacement:original:`（另 `hookClassMethod:`/`hookClass:candidates:`/`isHookedClass:selector:classMethod:`）；`MSHookMessageEx` 出现 2 次。**但具体 hook p_handlePushPackage: 的调用点未定位** | 字符串搜索 |
| 3 | 安装 orig 输出指向 0x297498 | **未证实**：搜 `adrp 0x297000` 未见 `#0x498`（见到的 0x498 都是 `0x242000` 段 add，非 DATA 0x297）；仅见 `ldr [x8,#0x498]`（多处读取） | 反汇编全文 |
| 4 | 0x52a3c-0x52a50 ldr 从该槽加载 | **已证实**（043） | `0x52a3c: adrp 0x297000; 0x52a44: ldr x8,[x8,#0x498]` |
| 5 | 安装写入槽 == replacement 读取槽 | **未证实**（安装写入未定位） | — |

**P0 结论：部分证实（读取侧证实、写入侧未定位）。**
**具体缺失证据**：①hook 封装 `hookClass:selector:replacement:original:` 的**实现**未反汇编（orig 槽如何写入/计算）；②**未找到**对 0x297498 的 `str`/`add` 写入点（可能封装内部动态计算 orig 槽，遍历 hook 表写入，非逐条 str）；③未确认 `p_handlePushPackage:` 的 orig 输出是否由该封装写入 0x297498。
**不猜测**：不能仅凭槽位读取或行为相似确认身份（GPT 要求）。

## 二、P1：setter 与直接 ivar（未追，未证实）

- **recallType getter（0x52c90）**：已部分还原（anti 开且非0→返回0 + 日志）。
- **setRecallType: setter / 直接写 ivar**：**本轮未定位反汇编**（未证实）。三条状态通道（getter 读/直接读 ivar/直接写 ivar）**未厘清**。
- **注入点说明**：039 定位的 `0x101c86f7c` 直接写 deleteStatus=2 是**重建版宿主（7.50.3）**的证据，**不等于原版 dylib** 的 setter/ivar 路径——未混淆。
- **未发现写入 ≠ 没有写入**（保留未知）。

## 三、P2：addMessages: 未穷举分支（未追，未证实）

- addMessages replacement（0x53cd4）已见 orig 转发 + 0 strb（045），但**分支未逐条追踪**，**新增/更新/过滤的具体语义未证实**；转发前后是否过滤/改数组/调参未证实。

## 四、反证方向

- 本轮**未发现**另一更新路径或另一状态通道（P1/P2 未追到，非"已排除"）。
- 043 机制解释**未被推翻、也未闭合**（orig slot 写入未定位）。

## 五、证据等级汇总

| 结论 | 等级 |
|---|---|
| 0x52a3c ldr 从 [0x297498] 加载 | 已证实 |
| 0x297498 保存 p_handlePushPackage: 原始 IMP（安装写入） | **未证实**（写入点未定位） |
| 原版有 hookClass:selector:replacement:original: 封装、MSHookMessageEx×2 | 已证实（存在） |
| p_handlePushPackage type=55 跳过 0x52a3c 间接调用点 | 部分证实（043） |
| setter/直接 ivar 三条通道 | 未证实（未追） |
| addMessages 新增/更新/过滤语义 | 未证实（未追） |
| "包分发跳过 orig"是更可靠因果解释 | **仍部分证实（不能提升）** |

## 六、P3 四项准入条件更新

1. **type=55 控制流 + orig IMP 关系**：**部分闭合**（跳过 0x52a3c 已证；orig slot 安装写入未闭合）。
2. **PushPackage → 消息模型状态路径**：未闭合。
3. **消息状态 → 数据库持久化**：未闭合。
4. **getter/setter 与直接 ivar**：**未厘清**（本轮未追）。

→ **仍不具备 P3 决策条件**。

## 七、最终结论（含是否提升因果解释）

- **可否把"包分发阶段跳过 orig"提升为更可靠因果解释？** **不能**——orig slot 0x297498 安装写入关系未定位（缺 hook 封装实现反汇编 + 写入点），"跳过该间接调用点=跳过原实现"仍依赖未经证实的槽位身份。
- **已明确未知边界**（按指令，不再无限追加调查）：P0 缺 hook 封装实现；P1/P2 本轮未追。
- **-47 继续冻结**；P3 不具备决策条件；保持 038/040-045 阶段性结论。
- **下一步建议（供 GPT 判断，不预设）**：若要闭合 orig slot，需反汇编 `hookClass:selector:replacement:original:` 封装实现（找 orig 槽写入）或从 hook 表数据流反向追踪；否则按规则保留未知，转 UI 收尾（047）。