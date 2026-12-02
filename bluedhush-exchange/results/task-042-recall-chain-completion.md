# task-042 原版撤回链路 P2-A~F 补齐 + P2-1/P1 收紧（只读）

## 〇、决定性答案

**原版在哪个阶段让撤回失效？——未完全确认。** 已排除 handleingGRPCPrivatePackage（不吞包，转发 orig）和 initWithPushPackage（转发 orig + 纯日志，不改状态）；**p_handlePushPackage: replacement 是撤回处理主战场**（含 `cmp #0x37`(55) 分支 + 多个辅助函数 + 标志检查），但**具体拦截机制未完全追完**（停止条件 C）。**不具备 P3 决策条件**（四项未全满足）。

## 一、P2-1 闭环（收紧）

- **orig 槽位核对**：replacement 0x53bb8-53bcc `adrp x8,0x297000; ldr x8,[x8,#0x518]; blr x8` 从 **0x297518** 加载。0x297518 在 __DATA 段，**静态值=0**（符合 orig IMP slot 初始态）。**槽位存在 + replacement 读取已证实；安装代码写入该槽位未定位 → 部分证实**（不能写"已证实是 host orig IMP"）。
- **type=55 分支可达性**：handleing replacement 中 messageType 判断后 fall-through 到 53bb8（未逐分支穷举，标部分）。
- **收紧后精确表述**（采用 GPT 可见部分 + 四限定）：原版 handleingGRPCPrivatePackage: replacement 的**静态控制流**显示，其在相关分支中**调用保存的 orig IMP**（非未经验证的 host 原始 IMP），并返回原始调用结果；**现有证据不支持该入口直接吞掉 type=55 包**（非证明后续一定完整处理）；此结论限于**课程原版 dylib**（不自动等于原版沙盒实际加载版本）。**接受"不在 handleing 入口拦截撤回"为当前最强结论，不扩大为"type=55 必然完整通过后续处理"。**

## 二、P2-A：`GJIMSessionService.p_handlePushPackage:` replacement（0x51258，VM 地址）

- **原始 IMP/签名**：宿主 `GJIMSessionService.p_handlePushPackage:`（`v24@0:8@16`）。
- **replacement 0x51258**：大函数（闪照转存 + 撤回处理），有 3 处 `blr x8`（5170c/51754/51d6c，均为 `x0=self,x1=_cmd,x2=arg,blr orig` 转发模式）。
- **type=55 分支（关键）**：`0x51ffc: cmp x0,#0x131(305)`；`0x52004: cmp x21,#0x37(55)`；**`0x52008: b.ne 0x52a24`**（非 305/55 走 52a24）；**305 或 55 → 0x5200c 分支**：记日志（按 305/55 选字符串）→ `bl 0x3aca4 _HushKeyValue`（插件自有函数）→ `bl 0x45890`（辅助，检查已拦截/记录）→ 多个辅助（0x5d580/0x5f054/_HushKeyValue）→ **标志检查 `[0x297000+0x790]`（`cmn x8,#1; b.ne 0x52ac0`）**。
- **是否拦截/是否调 orig**：type=55 分支有大量辅助调用和标志检查（疑似撤回拦截/记录逻辑），**但未追完到返回路径**（停止条件 C）→ **部分证实**：p_handlePushPackage 是撤回处理主战场；**未证实**：是否在此吞包/不转发 orig。
- 与本地反汇编（闪照转存、开头一致）**一致**（已核对开头指令）。

## 三、P2-B：`GJIMMessageModel.initWithPushPackage:` replacement（0x59e78，VM 地址）

- **replacement 0x59e78**：`0x59e8c-59e94: adrp 0x297000; ldr x8,[x8,#0x6b0]; blr x8`（**调 orig**）→ 调辅助 **0x6b9cc** → 日志。
- **辅助 0x6b9cc**：反汇编为**纯日志/诊断函数**（多次 `bl 0x1d6930`(objc_msgSend) + `bl 0x1d6960`(比较) + `stringWithFormat`），**0 处 strb、0 处 blr** → **不修改模型字段、不间接调用**。
- **结论（已证实）**：initWithPushPackage replacement = **转发 orig + 纯日志，不改状态、不设 deleteStatus**。

## 四、P2-C/D/E：`updateMessage:` / `addMessages:` / `gji_updateMessage:`

- **未反汇编**（本轮时间/篇幅所限），标**未证实**。地址待查：GJIMSessionService.updateMessage:（0x53ff4）、GJIMMessageService.updateMessage:（0x54284）、GJIMSessionService.addMessages:（0x53cd4）、GJIMDBService.gji_updateMessage:（0x5436c）。**未确认是否写撤回状态、SQL 表/字段/WHERE/绑定、执行结果。**

## 五、P2-F：getter/setter 与 ivar

- **recallType getter replacement（0x52c90，本地反汇编）**：先调 orig，`switch_anti_recall` 开且返回值非 0 时记"[Chat] 撤回标记清零 recallType=%d"并**返回 0**（**部分证实**：影响 getter 读取；不直接阻止写入）。
- **setter/直接 ivar 访问**：本轮**未追**（未证实）。**getter 返回 0 是否影响持久化/展示——三条状态通道（getter 读/直接读 ivar/直接写 ivar）未厘清**，标未证实。

## 六、P1 补查（降级表述）

- **-journal/-wal/-shm**：**均不存在**（检查时）。
- **文件头**：`SQLite format 3`，读写版本字节 `0x01 0x01`（legacy rollback journal，非 WAL）。
- **journal_mode**（只读 PRAGMA）：**delete**（rollback journal）。
- **完整 SHA-256**：`09546d9c83c6fa080adb4b2e734983d89e474a3bdb53e97738a8b49ec73e0cd1`（132,726,784 字节）。
- **降级表述**：检查时主库旁未发现 WAL/SHM/-journal；journal_mode=delete（文件头 + PRAGMA 佐证）；当前只读查询基于主库完成。**但原版进程可能仍在写（修改时间 22:01），未排除并发写入，不能据此证明主库代表严格一致的完整业务状态**；39/5/6 只说明这 50 样本此次查询分布。

## 七、P2-1/P1 修正附录（已追加到 task-041）

追加到 `results/task-041-original-implementation-restoration.md` 末尾「GPT 审查修正附录（2026-12-02）」：P2-1 收紧表述（静态控制流/保存的 orig IMP/不支持直接吞包/限课程 dylib）；P1 完整性降级（无 WAL/SHM 不足证完整，journal_mode/并发/完整 SHA）。原正文不变，记录 041 原 commit（68b8e3d）与 042 commit。

## 八、证据等级汇总

| 结论 | 等级 |
|---|---|
| handleing replacement 不吞包、转发保存的 orig IMP（0x297518） | 部分证实（槽位读取证实，安装写入未闭合） |
| 原版不在 handleing 入口拦截撤回 | 部分证实（当前最强结论） |
| p_handlePushPackage 有 type=55 分支 + 复杂辅助/标志逻辑 | 已证实（静态存在） |
| p_handlePushPackage 是否吞包/不转发 orig | **未证实** |
| initWithPushPackage 转发 orig + 纯日志、不改状态 | **已证实** |
| updateMessage/addMessages/gji_updateMessage 撤回处理 | 未证实（未追） |
| getter 非0清零返回0 | 部分证实 |
| setter/直接 ivar 访问 | 未证实 |
| journal_mode=delete、无 WAL/SHM/-journal、完整 SHA | 已证实（并发写入未排除） |

## 九、P3 决策条件判断（只给判断，不决策）

四项：①type=55 控制流 + orig IMP 关系**未闭合**（handleing 部分；p_handlePushPackage 未追完）；②PushPackage→模型关键状态变化路径**未闭合**（initWithPushPackage 已证实不改状态，但 p_handlePushPackage→后续未追）；③持久化路径**未闭合**（P2-C/D/E 未追）；④getter/setter+ivar**未厘清**。
→ **不具备 P3 决策条件**。可给出"原版撤回处理链路部分还原"（handleing 不吞包、initWithPushPackage 不改状态已证实；p_handlePushPackage 是主战场但未追完）。

## 十、最终结论

- P2-1 收紧完成；P2-A 部分证实（主战场定位）；P2-B 已证实（不改状态）；P2-C/D/E 未追；P2-F 部分。
- P1 补查完成（journal_mode=delete、完整 SHA、降级表述）。
- **原版在哪个阶段让撤回失效：未完全确认**（p_handlePushPackage 未追完）。
- **-47 继续冻结**；P3 不具备决策条件；保持 task-038/040/041 阶段性结论，不标 PHASE_B 完成。
