# 任务 048-055-P1-CORRECTION — #14/#15 原始指令证据补证（只读增量）

- task_id: 048 · task_revision: 055-P1-CORRECTION-REV1 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 只补 #14/#15 两行关键指令的逐条原始证据；不重跑整个 P1，不重反汇编其他行，不写替换实现，不接线。
- 本轮不批准接线；055 接线轮继续冻结，接线须另立实施轮并另行审查。
- REV1：仅在 §1 第 3 项补充 w21 数据来源追踪要求（GPT 会话 21 审查「需修改」唯一项）；其余范围、基线、逐条指令要求、交付物与冻结边界未动。

## 0. 身份核验（全部通过方可开始；任一不符即停止）

| 项 | 基线 | 核对方式 |
|---|---|---|
| canonical（原版 dylib，唯一地址底本） | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）/ arm64；沙盒路径 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 分析文件（仅交叉参照） | 沙盒内工作副本 `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 与 canonical 相同 / arm64；缺失时记「缺失」并只用 canonical 继续，不阻塞 | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| P1 结果文件（底本） | `results/task-048-055-p1.md`，13,125 B，内容 SHA-256 `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01` | 大小 + 完整 SHA-256 |
| 055-P0 结果文件 | `results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641` | 大小 + 完整 SHA-256 |
| 055-P0-CORRECTION 结果文件 | `results/task-048-055-p0-correction.md`，5,158 B，内容 SHA-256 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整） | 大小 + 完整 SHA-256 |
| TYPES-RECOVERY 结果文件 | `results/task-048-055-host-types-recovery.md`，7,262 B，内容 SHA-256 `f689cdece6fde2f8ec5808db01c476bf273027fb08ebc3fff16e9ec5f4a21944` | 大小 + 完整 SHA-256 |
| 宿主 IPA | 完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 大小 + 完整 SHA-256 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；缺失或 SHA 不符时先从已核验 IPA 只读重解并复核后再开始，重解后仍不符则停止 | 大小 + 完整 SHA-256 |
| 地址依据 | 所有指令地址一律以 canonical 原版 dylib 的虚拟地址（VA）为准；工具输出若为文件偏移，须明确标注「文件偏移」并换算或并列 VA，不得与虚拟地址混用 | 逐项核对 |

## 1. #14/#15 原始指令证据补证

**背景**：P1 结果称 #14（`is_vip_annual_mark`，repl 0x118974）与 #15（`is_vip_mark`，repl 0x1188f0）的行为是：先调 orig → x19；`cmp x19,#1` + `csinc x8,x19,xzr,gt` + `cmp w21,#0` + `csel x0,x8,x19,ne` → key≠0 返回 max(orig,1)，key==0 返回 orig。事后审查确认该行为结论的语义成立（A64 CSINC：条件成立时 Xd = Xn，条件不成立时 Xd = Xm+1；故 `csinc x8,x19,xzr,gt` 即 GT 时 x8=x19、否则 x8=1，等价于 max(x19,1)）。唯一缺口是报告未逐条列出这两行的关键指令 VA 与原始指令文本。

**补证内容（逐项必做）**：
1. **#14（repl 0x118974）**：在 canonical 原版 dylib 中定位该 replacement，逐条列出 `cmp x19,#1`、`csinc x8,x19,xzr,gt`、`cmp w21,#0`、`csel x0,x8,x19,ne` 四条指令各自的 canonical VA、原始指令文本（反汇编输出原文）及对应机器码（4 字节 hex）。同时列出该序列前后直接相关的指令（如调 orig 的 `blr` 指令 VA 与 slot VA、返回指令），以便核对序列完整性。
2. **#15（repl 0x1188f0）**：同样逐条列出对应四条指令的 canonical VA、原始指令文本及机器码；**不得仅写「与 #14 同构」或「132 B 相同」代替逐条记录**。若 #15 的序列与 #14 在操作数、条件码或顺序上有任何差异，逐项写明。
3. **条件来源再确认**：按实际指令重新确认 signed GT 的条件来源（`cmp x19,#1` 后的 NZCV）与 NE 的条件来源（`cmp w21,#0`，w21 为 local_vip key 读取值），并记录结论：key≠0 时返回 max(orig,1)、key==0 时返回 orig。**另须追踪 w21 数据来源（证据链最后一段）**：对 #14、#15 分别记录 w21 的来源指令（canonical VA、原始指令文本及机器码），明确追踪 w21 是否由 local_vip key 读取结果赋值或传递而来；如来源已在 P1 报告中完整证明，可引用 P1 的具体行号或 VA，不必重复整个 key 分析；若来源无法闭合，必须将「NE 判断的是 local_vip key」标为未证实，并据此重新评估该行行为描述与分级，不得仅凭 `cmp w21,#0` 直接确认 key 语义。
4. **分级裁定**：若实际指令与 P1 报告转录一致，维持 #14/#15 为 DIRECT；若存在操作数或条件码差异，按实际指令修正行为描述并重新评定该行分级（DIRECT 或 PARTIAL，逐项说明理由）。不得只改文字不改分级，也不得只维持分级不核对指令。
5. 逐行记录实际使用的反汇编命令与工具（如 `llvm-objdump` 参数、脚本路径与 SHA-256）。

**禁止事项**：不重跑整个 P1；不重反汇编 #1–#13 行；不改 P1 的其他行结论与分级；不写替换实现；不接线。

## 2. 交付物与停止规则

- 只新增结果文件 `results/task-048-055-p1-correction.md`（§0 身份核验 + §1 #14/#15 原始指令证据 + §2 未闭合项 + §3 HANDOFF §1 记录）；执行完立即推并报内容 SHA-256。§3 的 HANDOFF §1 记录须明确引用本轮结果文件中的实际结论，不得将 PARTIAL 或 UNKNOWN 提升为已闭合。不得改写 055-P1/055-HOST-TYPES-RECOVERY/055-HOST-UPLOAD-VERIFY-CORRECTION-2/055-HOST-UPLOAD-VERIFY-CORRECTION/055-HOST-UPLOAD-VERIFY/055-HOST-CORRECTION-3-CLOSURE-3/055-HOST-CORRECTION-3-CLOSURE-2/055-HOST-CORRECTION-3-CLOSURE/055-HOST-CORRECTION-3/055-HOST-CORRECTION-2/055-HOST-CORRECTION/055-HOST/055-P0/055-P0-CORRECTION/任何已有结果文件。
- 只读：不改代码、不编译、不产包、不新增 hook、不接线。-47 零改动。R1 冻结未动。
- 结束时间未核实不得推算；实际 SHA 与 commit 执行后补记。
- §0 任一不符即停止；实际指令与 P1 转录不一致时按 §1 第 4 项修正并重新评定分级，不得隐瞒差异。

## 3. 审查记录（父侧）

GPT 会话 21 结果事后审查（2026-12-06 01:04）：055-P1「需补做」——§0、十五覆盖与分级、多 key 行、重点方法、HANDOFF 与冻结边界全部通过；关键项 #14/#15 的 csinc/csel 语义：父侧提出的疑问（条件成立时 x19+1、否则 0）是把 CSINC 的条件选择方向理解反了——正确语义为条件成立时 Xd = Xn、条件不成立时 Xd = Xm+1，故 `csinc x8,x19,xzr,gt` 即 max(x19,1)，P1 的行为结论成立，父侧的疑问不成立（已认领）。唯一补做项：补充 #14/#15 两行关键指令的逐条原始证据（canonical VA + 原始指令文本 + 机器码，#15 不得用「同构」代替逐条记录；重确认 GT/NE 条件来源；转录一致则维持 DIRECT，否则修正行为并重新评定分级）。补证闭合后可对 P1 作「阶段性通过」裁决，并确认其行为证据足以支撑下一步接线实施轮任务书的起草；接线仍须另立实施轮审查，本次不解除冻结。
GPT 会话 21 任务书审查（2026-12-06 01:09）：055-P1-CORRECTION「需修改」——补做范围、身份基线、#14/#15 逐条证据、GT 条件来源、分级裁定、工具记录、交付物与冻结边界全部通过；唯一项：在 §1 第 3 项补充 w21 数据来源追踪（`cmp w21,#0` 证明 NE 检查 w21，但不能证明 w21 来自 local_vip key 读取；须记录 w21 来源指令的 VA/文本/机器码，追踪是否由 key 读取结果赋值或传递而来，P1 已证明的可引用行号或 VA，无法闭合则将「NE 判断的是 local_vip key」标为未证实并重评行为与分级）。父侧已按此修订为 REV1（仅改 §1 第 3 项 + 头部 REV1 标记），窄复审已送出，待裁决。
