# task-041 原版 dylib 身份核验 + P0-5 原版实现还原 + P1 证据边界

## 〇、最终结论（四个独立问题，不合并）

1. **原版静态实现（课程原始 dylib）**：**handleingGRPCPrivatePackage: replacement 不吞包，转发 orig**（P2-1 已证实）；其余撤回路径 replacement 部分还原（P2-2/3/4 部分）。
2. **原版实际加载身份**：**未证实**（无原版沙盒进程映像证据；SHA 只证课程材料一致）。
3. **原版运行时行为**：拦截 type=55 后消息内容保留、deleteState=1（主流值）——**部分证实**（040 附录已降级）。
4. **重建版差距**：重建版撤回生效（114 消失），原版撤回不生效（消息行保留）——行为差距已证实；**最安全阻断点未确定**（P3 待定）。

## 一、P0 原版 dylib 身份核验（通过）

| 项 | 值 |
|---|---|
| 路径 | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` |
| 大小 | **2,826,832 字节** ✓ |
| SHA-256 | **57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063** ✓（完全一致） |
| 文件类型 | Mach-O 64-bit arm64 dynamically linked shared library (DYLIB) ✓ |
| CPU | ARM64 / subtype ALL ✓ |
| LC_UUID | **4C4C4458-5555-3144-A1F0-8DB24AFF3DFD** |
| 反汇编工具 | llvm-objdump-18，arm64 |

**两层身份（不合并）**：
- **课程原始材料身份：已证实**（SHA 完全一致）。
- **原版沙盒加载身份：未证实**（无原版沙盒进程实际加载模块路径/映像证据）。

## 二、P0-B：040 结果措辞修正附录（已追加到 task-040 文件）

已在 `results/task-040-original-sandbox-direct-comparison.md` 末尾追加「GPT 审查修正附录（2026-12-02）」，只追加不改正文。降级/修正内容：
- "消息行完全保持原样" → 降级为"部分账本消息的数据库行仍存在且内容保留，整体行为有较强证据支持，但尚未证明所有行前后完全不变"。
- 账本样本三类：39 条 deleteState=1、5 条=0、其余无行（分开记录）。
- deleteState=1 改称"当前数据库主流取值"（非"默认值"）；主值/初始化默认值/拦截后值三概念分开。
- 原版 DB 的 114 不归入原版拦截样本（来源未明，可能诊断版同步）。
- P0-2 WAL/SHM 冻结不完整（已记）。
- 原版 dylib 已找回，实际加载身份待核验。
- 记录：task-040 原 commit（6d58bc0）、本次 task-041 commit；原始正文不变。

## 三、P2 原版 replacement 实现还原（重点 P2-1）

### P2-1：`GJIMEngine.handleingGRPCPrivatePackage:` replacement（0x53b10）—— **已证实：不吞包，转发 orig**

反汇编（0x53b10，VM 地址）：
- 53b28-53b30：保存 self/_cmd/arg。
- 53b44-53b58：对 arg 调方法（`bl 0x1d6930`）+ 比较（`bl 0x1d6960`，w2=4）。
- 53b60：`cbz w0, 0x53ba4` 分支。
- 53b64-53b9c：调 **辅助函数 `0x61b50`**（日志/诊断，见下）+ 再比较。
- **53bb8-53bcc：`adrp x8,0x297000; ldr x8,[x8,#0x518]; blr x8`** —— **取 orig IMP 指针并调用（转发原实现）**。
- 53bd0：返回 arg。

**结论**：原版 handleingGRPCPrivatePackage replacement = **判断 messageType/sessionType + 记日志（0x61b50）+ 转发 orig（blr），不吞 type=55 包、不提前返回**。→ **原版不在 handleing 入口拦截撤回**（与重建版不同：重建版在此只记日志也转发，一致）。

**辅助函数 0x61b50**（被 handleing replacement 调用）：大函数，对 arg 多次 `bl 0x1d6930`（objc_msgSend 类）+ `bl 0x1d6960`（比较）+ 构造日志字符串（`stringWithFormat`，格式串 0x24b000+0x918），按 messageType/sessionType 分支记日志。**是诊断日志函数，非拦截**（部分证实；未逐分支完全还原，停止条件 C）。

### P2-2/P2-3/P2-4（部分证实）

- **p_handlePushPackage: replacement（0x51258）**：闪照转存大函数（本地背景 + 反汇编开头一致：对 arg 调方法、比较、构造日志），**末尾需进一步确认是否调 orig**（本轮未逐行到末尾，标部分证实）。
- **recallType getter replacement（0x52c90，本地反汇编）**：先调 orig，`switch_anti_recall` 开且返回值非 0 时记"[Chat] 撤回标记清零 recallType=%d"并**返回 0**。→ 影响读取（getter 清零），**不直接阻止撤回写入**（部分证实）。
- **initWithPushPackage: replacement（0x59e78）**：本轮未反汇编，**未证实**。
- **updateMessage:/addMessages:/gji_updateMessage:**：本轮未逐条追踪，**未证实**是否在撤回路径被阻断。

### P2-5 地址类型核验

- 0x53b10 / 0x51258 / 0x59e78 / 0x52c90 均为 **Mach-O VM 地址**（__text vmaddr=0x4000，size=0x1d2918；这些地址在 0x4000~0x1d6918 范围内），非文件偏移。

### P2 决定性答案（允许"不知道"）

**原版究竟在哪个阶段阻断撤回？**
- **已证实**：原版 **不** 在 `handleingGRPCPrivatePackage:` 入口吞 type=55 包（转发 orig）。
- **未完全确认**：原版撤回进入宿主处理（p_handlePushPackage/initWithPushPackage/updateMessage）后，消息仍保留——阻断可能在 **recallType getter 清零 + setContent 拦截 + updateMessage 阶段**，但**具体阻断点未完全还原**（handleing 转交的辅助函数/下游函数未全部追完；停止条件 C）。**不因 UI 保留消息或 DB 存在记录反向补足控制流。**

## 四、P1 原版数据库证据边界（补齐）

| 文件 | 存在 | 大小 | 修改时间 | SHA-256(前16) |
|---|---|---|---|---|
| 100938367DB.sqlite | 是 | 132,726,784 | 2026-12-02 22:01:04 | 09546d9c83c6fa08 |
| 100938367DB.sqlite-wal | **否** | — | — | — |
| 100938367DB.sqlite-shm | **否** | — | — | — |

- **无 WAL/SHM** → 主库即完整状态，不存在"未 checkpoint 的 WAL"问题。
- 查询用 `file:...?mode=ro`（只读），未 checkpoint/repair/VACUUM/写入。
- 注：查询时主库修改时间 22:01（原版进程可能仍在写）；**严格同一时间点一致性未保证**（进程活跃），标部分。
- **39/5/无行 三类复核**（前 50 账本）：**deleteState=1：39、=0：5、无行：6**（与 task-040 的 39/5/5 接近，无行数因 DB 更新变为 6）。三类独立记录，不合并。
- 不强行解释 0/1/2 业务语义。

## 五、证据等级汇总

| 结论 | 等级 |
|---|---|
| 原版 dylib 课程材料 SHA 一致（2,826,832/57c990af…） | 已证实 |
| 原版沙盒实际加载身份 | 未证实 |
| handleingGRPCPrivatePackage replacement 不吞包、转发 orig | **已证实** |
| 原版不在 handleing 入口拦截撤回 | **已证实** |
| p_handlePushPackage/initWithPushPackage/updateMessage 撤回路径处理 | 部分证实/未证实 |
| 原版拦截后 deleteState=1 主流值 + content 保留 | 部分证实（040 附录已降级） |
| 原版最安全阻断点 | 未证实（P3 待定） |
| 原版 DB 无 WAL/SHM | 已证实 |

## 六、最终结论

- **P0 通过**（SHA 一致），**P0-B 附录已追加**，**P2-1 决定性答案已得（原版不吞包，转发 orig）**，**P1 证据边界已补（无 WAL/SHM，39/5/6）**。
- **P2 整体部分证实**：原版不在入口吞包；撤回阻断在模型/更新阶段，但**具体阻断点未完全还原**（停止条件 C）。
- **-47 继续冻结**：原版最安全阻断点未确定；P3（-47 最小实现决策）不在本任务。
- 保持：task-038 阶段性结论不变；task-040 以附录为准；不标 PHASE_B 完成、不标 -47 可实施。

---

## GPT 审查修正附录（2026-12-02，task-042）

- 原 task-041 commit：68b8e3d；本附录对应 task-042。
- **P2-1 收紧**：handleingGRPCPrivatePackage replacement 0x53bb8 从 0x297518 加载并 blr——**静态控制流**调用**保存的 orig IMP**（槽位读取已证实，安装写入该槽未定位→部分证实）；**现有证据不支持该入口直接吞 type=55 包**（非证明后续完整处理）；限**课程原版 dylib**（不自动等于原版沙盒加载版本）。接受"不在 handleing 入口拦截撤回"为最强结论，不扩大为"type=55 必然完整通过后续处理"。
- **P1 降级**：无 WAL/SHM/-journal 不足证主库完整；journal_mode=delete（文件头 0x01/0x01 + PRAGMA 佐证）；原版进程可能仍在写，未排除并发写入；完整 SHA 09546d9c83c6fa080adb4b2e734983d89e474a3bdb53e97738a8b49ec73e0cd1。39/5/6 仅本次 50 样本分布。
- 原始正文保持不变。
