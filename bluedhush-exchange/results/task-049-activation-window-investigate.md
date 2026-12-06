# 任务 049-ACTIVATION-WINDOW-INVESTIGATE — 只读定位「已过激活期限」根因（本轮：基线不符，按 §0 停止）

- task_id: 049 · task_revision: 049-ACTIVATION-WINDOW-INVESTIGATE · 类型：只读证据——**本轮未做分析、未改源码、未编译、未产包**
- 执行锚点：执行时仓库 commit `4ebd04b863`（任务书推送，2026-12-06T05:37:03Z = 13:37:03 +08）；结果引入 commit 见提交报告；**结束时间未核实**

## 0. 基线核对（执行前实测）

| 项 | §0 基线 | 实测 | 结论 |
|---|---|---|---|
| 工程路径 | `/tmp/r2work/BluedHush` | 存在、可读 | ✔ 可用 |
| `HushLicense.m` | `91b9382261eeea3c372e8e6570312c5ad755ac1e4327de0bae6e14fa6800d565` | **同值** | ✔ 一致 |
| `HushConfig.m` | `c3a8167644c8ba5c9665862885d3e2e53711bc35002b66b30e58570da64a65a0` | **同值** | ✔ 一致 |
| `HushSettingsModels.m` | `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd`（任务书标注「实现轮改后」） | **`8a27fef9a516edfdae540368a65d73ab927173d93af8071a709dd4e560f8acac`** | ✘ **不符** |
| 原版 dylib | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-…3DFD` | 大小与 SHA **同值** | ✔ 一致 |

### 停止判定（§0：任一不符即停，记录实际 SHA 并停止，不得继续分析）

- `HushSettingsModels.m` 实际 SHA = **`8a27fef9a516edfdae540368a65d73ab927173d93af8071a709dd4e560f8acac`**，与 §0 所列 `59e2dd41…` **不同**。
- 该差异**有明确来源**：`59e2dd41…` 是 **049-ACTIVATION-UI-CONTINUE 实现轮之前**的 Models 基线；实现轮已按批准范围改动 Models（导入头、修复 `:534` 谎称日志、`rowType==3` 可点 + didSelect），其改动后的 SHA 即当前的 `8a27fef9…`（实现轮结果 §1.2 有完整记录，属**已批准改动**，不是漂移/污染）。
- 但按 §0 字面要求（「三份文件任一实际 SHA 与下列基线不符，必须记录实际 SHA 并停止；不得继续分析」），**本轮在读取任何被分析代码之前停止**：未抄录 `+parseCode:` / `+failureReason:code:` / `+isActivated:` / `+expiryTimestamp:`，未反汇编原版 HushLicense，未做对照、假设检验与定位结论。

### 只读完整性证据（执行前后）

| 项 | 执行前 | 执行后 |
|---|---|---|
| `HushLicense.m` | `91b93822…d565` | 同（未触碰） |
| `HushConfig.m` | `c3a81676…5a0` | 同（未触碰） |
| `HushSettingsModels.m` | `8a27fef9…acac` | 同（未触碰） |
| `git status --short` | 工程为**非 git 工程**（此前轮次已确认：`fatal: not a git repository`），无 git 状态可比 | 同 |
| builds/ 与工程产物目录 | 本轮未执行任何编译/打包；仅做 `ls`/`sha256sum` 只读操作 | 未产生、未修改任何产物（`-58` trio 仍在 `/tmp/im58/` 与线上 `builds/`，未经本轮改动） |

- 结论：**本轮零写入**——三份源码未变、未编译、未产包、未推 builds/。

## 1. 待父侧确认（解除停表的最小条件，二选一）

1. **接受实现后的当前基线**：把 §0 第 1 项的 `HushSettingsModels.m` 基线更新为 **`8a27fef9a516edfdae540368a65d73ab927173d93af8071a709dd4e560f8acac`**（说明：该值为 049 实现轮已批准改动的结果，与实现轮结果 §1.2 记录一致），其余两项不变；随后即可继续本轮只读分析（`+parseCode:` / `+failureReason:code:` / `+isActivated:` / `+expiryTimestamp:` 逐行抄录 + 原版 window 段反汇编 + 对照 + 六假设检验 + 定位结论）。
2. **指定另一份可核验的同一工程副本**（若父侧本地另有工作副本）：提供其绝对路径，我按其三份文件实际 SHA 重新核对后再继续。

- 补充：本轮涉及的**故障点集中在 `HushLicense.m`（其 SHA 与基线完全一致）**；Models 的差异只影响「UI 侧调用」，不影响 `+failureReason:code:` 的 window 判定逻辑。因此若父侧只批注「Models 以当前 SHA 为准」，分析可立即展开，无需改动任何文件。

## 2. 未闭合项

1. **根因未定位**（本轮按 §0 停止，未进入分析）。
2. 真机现象维持：激活 UI 可弹出/输入/提示失败，通用码报「激活码已过激活期限」，6 个门禁开关仍锁。
3. K1（`bh.license.code`）逐键设备证据仍未找到（补证轮结论延续）。
4. `expiryTimestamp` = MIN(window, first+duration) 属源码 TODO，仍为**部分证实**。
5. 全程未出现任何激活码值；未使用真实码，也未构造/记录合成码。

## 3. HANDOFF §1 记录

> 停止报告（2026-12-06，依据 `results/task-049-activation-window-investigate.md`）：049-ACTIVATION-WINDOW-INVESTIGATE **在分析前按 §0 停止**——`HushSettingsModels.m` 实测 SHA **`8a27fef9…acac`** ≠ §0 所列 `59e2dd41…`；差异来源明确为 **049 实现轮已批准的 Models 改动**（导入头 / 修 `:534` 谎称日志 / `rowType==3` 可点），非漂移；`HushLicense.m`（`91b93822…`）与 `HushConfig.m`（`c3a81676…`）与基线一致，原版 dylib 大小/SHA 一致。本轮**零写入**：未抄录/未反汇编/未对照/未做假设检验，未改源码、未编译、未产包。解除停表最小条件：父侧把 Models 基线更新为 `8a27fef9…`（或指定另一可核验副本），即可继续只读定位；故障点集中在 SHA 与基线一致的 `HushLicense.m`，Models 差异只影响 UI 侧调用。真机现象（通用码报「已过激活期限」、6 门禁仍锁）维持待查。
