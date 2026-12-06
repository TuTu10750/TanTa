# 任务 048-055-IMPL1-CORRECTION-2 — 055 接线实施结果证据补正第二轮（只补证据与记录，不重接线、不重编译）

- task_id: 048 · task_revision: 055-IMPL1-CORRECTION-2 · 类型：结果证据补正第二轮（只读源码核查 + 新结果文件记录；不改代码、不编译、不产包、不碰授权门禁实现）
- 补正对象：055-IMPL1-CORRECTION 执行结果文件 `results/task-048-055-impl1-correction.md`（16,016 B，内容 SHA-256 `1571bb3182d860ffb8ed8e84593fd698308d106b248b480a369e60ec2de5b801`）在 GPT 会话 22 事后审查（2026-12-06 02:37）中被裁「需补做」的 3 项。**本轮不重做接线、不重新编译、不改原版、不改重建工程源码、不改已有结果文件**；只核查已完成的源码，把缺失的可审计证据写进新的结果文件。
- 本轮只做静态证据补正；**不做真机测试**；接线冻结在本轮审查通过后仍按原范围执行（仅限已接线的 DIRECT 8 行）。

## 0. 身份核验与证据基线（全部通过方可开始；任一不符即停止）

| 项 | 基线 | 核对方式 |
|---|---|---|
| canonical（原版 dylib，唯一地址底本） | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）/ arm64；沙盒路径 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 分析文件（仅交叉参照） | 沙盒内工作副本 `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 与 canonical 相同 / arm64；缺失时记「缺失」并只用 canonical 继续，不阻塞 | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 055-P0 结果文件 | `results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641` | 大小 + 完整 SHA-256 |
| 055-P0-CORRECTION 结果文件 | `results/task-048-055-p0-correction.md`，5,158 B，内容 SHA-256 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整） | 大小 + 完整 SHA-256 |
| TYPES-RECOVERY 结果文件 | `results/task-048-055-host-types-recovery.md`，7,262 B，内容 SHA-256 `f689cdece6fde2f8ec5808db01c476bf273027fb08ebc3fff16e9ec5f4a21944` | 大小 + 完整 SHA-256 |
| P1 结果文件 | `results/task-048-055-p1.md`，13,125 B，内容 SHA-256 `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01` | 大小 + 完整 SHA-256 |
| P1-CORRECTION 结果文件 | `results/task-048-055-p1-correction.md`，6,883 B，内容 SHA-256 `adf9fd8cdbe1ce2fcb173017a183229ccc4dc1f49a3ec3fabd473aa94f6e3c4f` | 大小 + 完整 SHA-256 |
| P1-CORRECTION-2 结果文件 | `results/task-048-055-p1-correction-2.md`，5,514 B，内容 SHA-256 `3ef7113f40c4d931510fc6e79bf1f309c7a775d8ca8233d199137b616b575ba9` | 大小 + 完整 SHA-256 |
| 055-IMPL1 结果文件 | `results/task-048-055-impl1.md`，9,283 B，内容 SHA-256 `1f1d4e297c2168c2aa06b3ca42fb6bf45ae8de5d7ec5ace5baee5011ae71a0fb` | 大小 + 完整 SHA-256 |
| 055-IMPL1-CORRECTION 结果文件（本轮补正对象） | `results/task-048-055-impl1-correction.md`，16,016 B，内容 SHA-256 `1571bb3182d860ffb8ed8e84593fd698308d106b248b480a369e60ec2de5b801` | 大小 + 完整 SHA-256 |
| 宿主 IPA | 完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 大小 + 完整 SHA-256 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；缺失或 SHA 不符时先从已核验 IPA 只读重解并复核后再开始，重解后仍不符则停止 | 大小 + 完整 SHA-256 |
| 重建工程 | IMPL1 结果文件记录的工程路径 `/tmp/r2work/BluedHush`（与 054-IMPL1/IMPL2 同一份）；先核对工程绝对路径与 `control` 当前版本号并记录；**禁止**把原版 dylib 的 `__bss` slot 地址（0x298xxx）或原版 replacement 地址（0x11xxxx/0xd7xxx/0xbaxxx）当作重建工程的地址使用——那些只是原版证据，重建工程的 orig 由本工程自己的 hook 机制（MSHookMessageEx）在运行时填入；若工程路径已不存在或源码文件已不在，相应项记「未核实（工程路径/源码不在）」，**不得**凭记忆或重建代码代替证据 | 记录路径 + control 版本 + 源码文件存在性 |
| 源码版本锚定（IMPL1 执行时源码） | 沿用 CORRECTION 轮的锚定结论并复核：工程为非 git 工程（`git rev-parse HEAD` → `fatal: not a git repository`，无 `.git`），改用文件哈希锚定。执行前复核：(1) `Modules/HushUnlock.m` 当前 SHA-256 仍为 `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`（与 IMPL1 部署源 `/var/minis/workspace/HushUnlock_new.m` 字节一致）；(2) `Tweak.x` 当前 SHA-256 仍为 `a8573c07e3f319d0951fb5c06a5679ced87a903cc3bd618ab03b31326fa68131`（相对 054-IMPL2 快照 `proj-054-IMPL2.tar.gz` 仅第 46 行一处）；(3) `control` 当前仍为 `5.19.4-57`（SHA-256 `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3`）。任一哈希不符或文件已不在，记录差异/未核实，**停止**将当前源码作为 IMPL1 原始实现的补证依据，**不得**擅自恢复、重建或修改源码（只读核查到此为止） | 记录文件 SHA + 核对结论 |
| 地址依据 | 所有原版指令地址一律以 canonical 原版 dylib 的虚拟地址（VA）为准；工具输出若为文件偏移，须明确标注「文件偏移」并换算或并列 VA，不得与虚拟地址混用 | 逐项核对 |

## 1. 补正内容（逐项必做；只补证据与记录）

**铁律**：本轮只读已完成的源码，**不写任何替换实现、不调 HushPatch、不改重建工程任何源码文件、不编译、不产包**；所有证据一律从沙盒内现存源码文件原文抄录（附文件绝对路径、行号、逐字片段），**禁止用省略号替代关键代码段**（非关键的重复同构行可用「同构，逐行列出」方式完整展开，不得只写「…」代替）；**禁止**凭记忆、凭 IMPL1/CORRECTION 结果文件的结论摘要、或凭重新编写的代码代替证据；核查不到的事实记「未核实」并写明原因，不得编造。

### 1.1 补做项（1）：补齐 orig-IMP 回填证据

从重建工程源码文件 `Modules/HushUnlock.m` 原文完整抄录以下证据，逐项写进新结果文件（每项附文件绝对路径 + 行号 + 逐字源码；关键段不得用省略号替代）：

1. **orig 指针声明全集**：完整抄录全部 8 个 `orig_*` 函数指针声明（CORRECTION 结果文件第 36–46 行只抄了前 6 个、后 4 个写了「…」——本轮须把第 43–46 行的另 4 个 long long orig 指针逐字抄全）。
2. **HushUnlockInstallOne 实际函数体**：完整抄录该函数从函数头到函数尾的全部代码（含 `HushPatch hookClassMethod:/hookClass: … original:orig` 的回填调用上下文），不得用省略号替代函数体内任何关键行。
3. **8 个安装调用的连续代码**：完整抄录 8 处 `HushUnlockInstallOne(...)` 调用（CORRECTION 结果文件第 132–163 行只抄了第 1 处、其余 7 处写了「同构」——本轮须把其余 7 处逐一抄录，含各自的类名、selector、replacement、`(IMP *)&orig_…` original 参数与 isCls 参数），确认 8 处均传入各自的 `(IMP *)&orig_…`。
4. **回填链核对**：把 1–3 的抄录证据连起来核对：声明 → 安装调用传 `(IMP *)&orig_…` → `HushPatch … original:orig` 回填 → 替换内调 `orig_*` 指针，给「通过 / 不通过 / 未核实」并附证据指针。

### 1.2 补做项（2）：补齐 PARTIAL 排除证据

从重建工程源码文件 `Modules/HushUnlock.m` 原文完整抄录以下证据，逐项写进新结果文件：

1. **完整 HushInstallUnlock 安装器**：完整抄录 `HushInstallUnlock` 函数从函数头到函数尾的全部代码（含 DIRECT 8 行注册调用与 PARTIAL 计数段），不得用省略号替代任何关键行；确认安装器内仅注册 DIRECT 8 行。
2. **PARTIAL selectors 未注册的检索证据**：给出实际检索范围（文件绝对路径 + 全文）与检索词（PARTIAL 7 行的 7 个 selector 字符串逐一列出）及检索结果（每个 selector 在安装调用中的出现次数：应为 0 次注册调用；`partialKeys` 计数处出现除外，须逐条说明），足以复核 PARTIAL selectors 没有注册。
3. **计数核对**：记录全文 `HushRepl_*` 替换函数个数（应为 8）、`HushUnlockInstallOne(` 出现次数（应为 9 = 1 处函数定义 + 8 处 DIRECT 调用），并说明计数方法。

### 1.3 补做项（3）：明确 orig-null 防御分支的条件行为，并修正 HANDOFF 无条件表述

1. **逐行记录 orig-null 防御分支的条件行为**（定性：运行时防护，不直接认定为接线行为缺陷；但必须记录条件行为，不得概括成「所有情况下均调 orig 并返回 orig 值」）：
   - #11：orig 未回填时记日志并返回 0；只有 orig 已回填时才执行正常 orig 路径。
   - #5：orig 未回填时返回 0.0；正常路径调用 orig 并返回其值。
   - #7：orig 未回填时记日志并提前返回；正常路径调用 orig。
   - #14/#15：orig 未回填时 origVal 取 0；local-vip 开启时仍返回 1，关闭时返回 0。
   - #1/#10/#12：同样逐行核对并记录其 orig-null 防御分支（若有）或记「无防御分支」。
   - 统一说明：任务书「否则调 orig 并返回 orig 值」描述的是正常 orig 可用路径，未明确规定 orig 未回填的异常路径；上述 guard 属于实现的额外异常处理语义，不构成已证实的接线缺陷；guard 仅处理 orig 指针未回填情形，其实际触发条件及真机表现尚未验证；若 hook 安装成功但 orig 仍为空，当前代码会走上述降级行为；后续是否要求调整该行为，应另行决定（本轮不决定、不改代码）。
2. **修正措辞**：CORRECTION 结果文件 §1.2「任务书使用了旧称」相关表述按事后审查建议修正为更精确的说法——「任务书使用了旧称/错误扩展名，工程实际安装器文件为 `Tweak.x`」；**不得**断言两种扩展名曾是同一物理文件（无历史文件证据）；更正只写进本轮新结果文件，不改写 CORRECTION 结果文件原文。
3. **修正 HANDOFF 表述**：本轮新结果文件的 §3 HANDOFF §1 记录中，§2.6 (a)–(g) 的结论须带条件表述——明确 (a)–(g) 通过的前提是「正常 orig 可用路径」，并注明 orig-null 防御分支的条件行为已另行记录、真机表现未验证；**不得**再写无条件的「(a)–(g) 全通过」。

### 1.4 保留限制（须写入结果文件，不得淡化）

- 本轮只补证据与记录，不改变 IMPL1/CORRECTION 的任何行为结论；IMPL1 的未闭合项继续保留：15 行 orig slot 目标地址在原版均「未证实」；#5/#7 的原版日志行未复制（已记录缺口）；PARTIAL 7 行仍为只计数、未接线；全部「静态判定，未运行时核验」。
- 本轮不解除真机验证前的运行时未验证状态；真机测试与回滚另行安排。
- 若 §1.1/§1.2 任一证据项核查出与 IMPL1/CORRECTION 结果文件结论不一致（例如某行实际代码与已记录行为不符），如实记录不一致内容并重新评定该行，不得隐瞒、不得按原结论照抄。

## 2. 交付物与停止规则

- 只新增结果文件 `results/task-048-055-impl1-correction-2.md`（§0 身份核验 + §1 补正证据（1.1/1.2/1.3 逐项） + §2 未闭合项 + §3 HANDOFF §1 记录）；执行完立即推并报内容 SHA-256。§3 的 HANDOFF §1 记录须明确引用本轮结果文件中的实际结论，不得将补正证据说成新的接线行为、不得把静态验收说成运行时验证、不得写无条件的「(a)–(g) 全通过」。
- 不得改写 055-IMPL1-CORRECTION/055-IMPL1/055-P1-CORRECTION-2/055-P1-CORRECTION/055-P1/055-HOST-TYPES-RECOVERY/055-HOST-UPLOAD-VERIFY-CORRECTION-2/055-HOST-UPLOAD-VERIFY-CORRECTION/055-HOST-UPLOAD-VERIFY/055-HOST-CORRECTION-3-CLOSURE-3/055-HOST-CORRECTION-3-CLOSURE-2/055-HOST-CORRECTION-3-CLOSURE/055-HOST-CORRECTION-3/055-HOST-CORRECTION-2/055-HOST-CORRECTION/055-HOST/055-P0/055-P0-CORRECTION/任何已有结果文件。
- 不动重建工程任何源码文件，不编译，不产包。-47 零改动。R1 冻结未动。
- 结束时间未核实不得推算；实际 SHA 与 commit 执行后补记。
- §0 任一不符即停止；§1 任一证据项核查出与 IMPL1/CORRECTION 结论不一致时如实记录并停止按原结论照抄，不得降级交付。

## 3. 审查记录（父侧）

GPT 会话 22 事后审查（2026-12-06 02:37）：055-IMPL1-CORRECTION「需补做」——① §0 身份核验与 §0.1 源码版本锚定通过（基线与父侧核验一致；非 git 工程已转为文件哈希锚定；HushUnlock.m 与 IMPL1 部署源字节一致，Tweak.x 相对 IMPL2 快照仅第 46 行变化，control 版本与 SHA 均有记录；mtime 同刻只能作为辅助证据，不能单独证明源码身份；本结果主要依赖字节一致性与快照 diff，锚定方式成立）；② §1.1 DIRECT 8 行源码证据需补做（8 个签名与入口日志、#11 OR 顺序、#14/#15 orig-before-key 与 max(orig,1)、#5/#7 实际函数体均有关键代码，主体证据充分；但 orig-IMP 回填部分以省略号省略了声明与安装调用之间的中间内容，PARTIAL 排除部分也主要是计数与搜索结论、缺少完整安装器上下文；任务书要求连续上下文与可独立审计的源码证据，这两部分尚未完全达到）；③ §1.2 Tweak.x/Tweak.xm 文件身份结论通过（措辞建议修正：将「同一文件旧称」更精确地表述为「任务书使用了旧称/错误扩展名，工程实际安装器文件为 Tweak.x」；若没有历史文件证据，不必断言两种扩展名曾是同一物理文件）；④ §1.3 #7 org→orig 更正通过（源码实际调用 orig，记录修正成立；父侧转录误抄已说明，以结果文件 §1.1 第 1) 项正确入口日志为准，不将父侧转录错误归责于执行结果）；⑤ §2 未闭合项通过；⑥ §3 HANDOFF §1 记录需补做（静态/运行时边界说明正确，未把补证说成新接线；但「§2.6 (a)–(g) 全通过」过于绝对：orig-null 防御分支与任务书行为描述的关系未明确，且 orig 回填及 PARTIAL 排除证据尚不完整）；⑦ 只读边界通过。orig-null 防御分支定性：运行时防护，不直接认定为接线行为缺陷，但必须记录其条件行为——#11 orig 未回填时记日志并返回 0，只有 orig 已回填时才执行正常 orig 路径；#5 返回 0.0；#7 记日志并提前返回；#14/#15 origVal 取 0，local-vip 开启时仍返回 1、关闭时返回 0；任务书「否则调 orig 并返回 orig 值」描述的是正常 orig 可用路径，未明确规定 orig 未回填的异常路径，因此 guard 不构成已证实的接线缺陷，但属于实现的额外异常处理语义，不能概括成「所有情况下均调 orig 并返回 orig 值」；建议在补充记录中明确 guard 仅处理 orig 指针未回填情形、实际触发条件及真机表现尚未验证、若 hook 安装成功但 orig 仍为空当前代码会走降级行为、后续是否要求调整该行为应另行决定。总结论：需补做 3 项（(1) 补齐 orig-IMP 回填证据：完整抄录 orig 指针声明、HushUnlockInstallOne 实际函数体中 HushPatch ... original:orig 的回填上下文、以及 8 个安装调用传入 (IMP *)&orig_… 的连续代码，不用省略号替代关键段；(2) 补齐 PARTIAL 排除证据：抄录完整 HushInstallUnlock 安装器中 DIRECT 8 行注册及 PARTIAL 计数段，并给出实际搜索范围与结果，足以复核 PARTIAL selectors 没有注册；(3) 在补充结果记录中明确 orig-null 防御分支的条件行为，并修正 HANDOFF 中「全部通过」的无条件表述；静态核查结论与运行时未验证状态继续分开）。补做仅限源码证据与结果记录，不要求重接线、改工程源码、编译、产包或真机测试；补齐后再做窄审；事后审查通过不代表真机运行已验证。

GPT 会话 22 任务书审查（2026-12-06 02:41）：055-IMPL1-CORRECTION-2「方案可执行」——① 补做范围对应性通过；② §0 身份基线与源码锚定通过；③ §1.1 orig-IMP 回填证据通过；④ §1.2 PARTIAL 排除证据通过；⑤ §1.3 orig-null 条件行为通过；⑥ 冻结与停止规则通过；⑦ 执行口径与范围通过。执行提醒（不阻止通过）：§1.1「8 个 orig 指针声明全集」应以源码中实际声明为准，若某项不存在、命名或类型与既有记录不同，必须记录差异并停止按旧结论照抄；§1.2 selector 搜索应明确区分「全文字符串命中」与「实际注册调用命中」，避免仅凭全文出现次数为 0/1 就推断是否注册。本轮仅批准只读证据补正与新增结果记录；执行后仍须对 CORRECTION-2 结果做窄审，当前不预先认可执行结果，也不授权接线、编译、产包或真机测试。
