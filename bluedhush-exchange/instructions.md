# 任务 048-055-P1-CORRECTION-2 — 工具记录澄清（只读增量）

- task_id: 048 · task_revision: 055-P1-CORRECTION-2 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 只澄清 P1-CORRECTION 结果中的工具使用记录；不重新反汇编、不重跑 P1、不改已核验的指令、行为或分级（除非工具核对发现原记录确有错误）。
- 本轮不批准接线；055 接线轮继续冻结，接线须另立实施轮并另行审查。

## 0. 身份核验（全部通过方可开始；任一不符即停止）

| 项 | 基线 | 核对方式 |
|---|---|---|
| canonical（原版 dylib，唯一地址底本） | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）/ arm64；沙盒路径 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 分析文件（仅交叉参照） | 沙盒内工作副本 `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 与 canonical 相同 / arm64；缺失时记「缺失」并只用 canonical 继续，不阻塞 | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| P1-CORRECTION 结果文件（底本） | `results/task-048-055-p1-correction.md`，6,883 B，内容 SHA-256 `adf9fd8cdbe1ce2fcb173017a183229ccc4dc1f49a3ec3fabd473aa94f6e3c4f` | 大小 + 完整 SHA-256 |
| P1 结果文件 | `results/task-048-055-p1.md`，13,125 B，内容 SHA-256 `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01` | 大小 + 完整 SHA-256 |
| 055-P0 结果文件 | `results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641` | 大小 + 完整 SHA-256 |
| 055-P0-CORRECTION 结果文件 | `results/task-048-055-p0-correction.md`，5,158 B，内容 SHA-256 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整） | 大小 + 完整 SHA-256 |
| TYPES-RECOVERY 结果文件 | `results/task-048-055-host-types-recovery.md`，7,262 B，内容 SHA-256 `f689cdece6fde2f8ec5808db01c476bf273027fb08ebc3fff16e9ec5f4a21944` | 大小 + 完整 SHA-256 |
| 宿主 IPA | 完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 大小 + 完整 SHA-256 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；缺失或 SHA 不符时先从已核验 IPA 只读重解并复核后再开始，重解后仍不符则停止 | 大小 + 完整 SHA-256 |
| 地址依据 | 所有指令地址一律以 canonical 原版 dylib 的虚拟地址（VA）为准；工具输出若为文件偏移，须明确标注「文件偏移」并换算或并列 VA，不得与虚拟地址混用 | 逐项核对 |

## 1. 工具记录澄清

**背景**：P1-CORRECTION 结果 §1 方法段一处称使用 Capstone 反汇编，另一处称底层为 `llvm-objdump`，但只明确记录了 `python3 /tmp/p1c.py`（脚本 SHA-256 `455fcf708ac09b0065e708ac3bd411b4600d037d2892a407dbab035c9f9886db`），未给出实际 llvm-objdump 命令及参数。事后审查已确认 #14/#15 逐条指令证据、w21 来源追踪、GT/NE 与行为语义、分级与未闭合项全部通过；唯一缺口是无法确认 Capstone 与 llvm-objdump 的实际使用关系（主分析 / 交叉验证 / 报告误记）。

**补证内容（逐项必做）**：
1. **核实实际工具链**：以 P1-CORRECTION 轮的实际执行为准（脚本 `/tmp/p1c.py` 仍在沙盒时核对其实测内容与 SHA-256；脚本不在或 SHA 不符时记「脚本未保留/已漂移」，并按保留的命令历史或输出记录核实，不得编造命令），确认：(a) 反汇编主分析用的是 Capstone 还是 llvm-objdump；(b) 另一工具是否实际使用、用于何种核对；(c) 「底层 llvm-objdump」一句是实际使用还是误记。
2. **按实际使用情况三选一记录**：
   - 若实际使用了 llvm-objdump：补记实际命令、参数及其输出如何用于核对 canonical VA；
   - 若脚本实际只使用 Capstone：修正「底层 llvm-objdump」的表述，准确记录 Capstone 版本/调用方式及脚本命令；
   - 若两者都使用：分别列明主分析工具与交叉验证工具及各自实际命令。
3. **一致性核对**：用已澄清的工具链复核 P1-CORRECTION §1 的四条关键指令（#14/#15 各四条）VA 与机器码是否与原记录一致；一致则维持原指令、行为与分级不变；若发现原记录确有错误，按实际指令修正行为描述并重新评定该行分级，逐项说明理由。**不得无故改变已核验的指令、行为或分级。**
4. 逐行记录实际使用的命令与工具（命令原文、参数、脚本路径与 SHA-256、Capstone 版本如适用）。

**禁止事项**：不重新反汇编 #14/#15 之外的行；不重跑 P1；不改 P1/P1-CORRECTION 的其他行结论与分级（除 §1 第 3 项确有错误外）；不写替换实现；不接线。

## 2. 交付物与停止规则

- 只新增结果文件 `results/task-048-055-p1-correction-2.md`（§0 身份核验 + §1 工具记录澄清 + §2 未闭合项 + §3 HANDOFF §1 记录）；执行完立即推并报内容 SHA-256。§3 的 HANDOFF §1 记录须明确引用本轮结果文件中的实际结论，不得将 PARTIAL 或 UNKNOWN 提升为已闭合。不得改写 055-P1-CORRECTION/055-P1/055-HOST-TYPES-RECOVERY/055-HOST-UPLOAD-VERIFY-CORRECTION-2/055-HOST-UPLOAD-VERIFY-CORRECTION/055-HOST-UPLOAD-VERIFY/055-HOST-CORRECTION-3-CLOSURE-3/055-HOST-CORRECTION-3-CLOSURE-2/055-HOST-CORRECTION-3-CLOSURE/055-HOST-CORRECTION-3/055-HOST-CORRECTION-2/055-HOST-CORRECTION/055-HOST/055-P0/055-P0-CORRECTION/任何已有结果文件。
- 只读：不改代码、不编译、不产包、不新增 hook、不接线。-47 零改动。R1 冻结未动。
- 结束时间未核实不得推算；实际 SHA 与 commit 执行后补记。
- §0 任一不符即停止；工具核对发现原记录错误时按 §1 第 3 项修正并重新评定分级，不得隐瞒差异。

## 3. 审查记录（父侧）

GPT 会话 21 结果事后审查（2026-12-06 01:28）：055-P1-CORRECTION「需补做」——身份核验、#14 关键指令、#15 关键指令、w21 来源追踪、GT/NE 与行为语义、分级与未闭合项全部通过；唯一需补做项：工具与命令记录——报告一处称 Capstone 反汇编、另一处称底层 llvm-objdump，但只记录了 `python3 /tmp/p1c.py`，未给出实际 llvm-objdump 命令及参数，无法确认是 Capstone 主分析、llvm-objdump 交叉验证还是报告误记。只需澄清工具记录，不必重新反汇编或重跑 P1；若实际使用 llvm-objdump 则补记命令/参数及 VA 核对方式，若只用 Capstone 则修正「底层 llvm-objdump」表述并记录 Capstone 版本/调用方式，若两者都用则分别列明；不得改变已核验的指令、行为或分级，除非工具核对发现原记录确有错误。工具记录闭合后，可对 P1-CORRECTION 作「阶段性通过」，并确认 P1 行为证据足以支撑下一步接线实施轮任务书的起草；接线仍须另立实施轮审查，本次不解除冻结。
