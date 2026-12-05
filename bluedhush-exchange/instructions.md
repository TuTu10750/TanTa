# 任务 048-055-HOST-CORRECTION-2 — 候选清单勾稽与遍历失败路径补正（只读）

- task_id: 048 · task_revision: 055-HOST-CORRECTION-2 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 结果文件：`results/task-048-055-host-correction-2.md`（执行完立即推 GitHub 并报内容 SHA-256；不得改写 055-HOST-CORRECTION / 055-HOST / 055-P0 / 055-P0-CORRECTION / 任何已有结果文件）
- 本轮只读，不接线、不编包、不产包；-47 零改动；R1 冻结未动。
- 背景：055-HOST-CORRECTION 结果（`results/task-048-055-host-correction.md`，内容 SHA-256 `bbc2175f8b3119590c38c885fe879388af60359505c4060dc47a7ea5d12ecd4e`）GPT 事后审查「需补做」，3 项：① 候选数量勾稽——结果称新增 40、合计 43，GPT 逐行重计称新增 39、合计 42；**父侧已独立数表：新增 40 行（22 个 .o + 18 个其他）+ 原有 3 行 = 43 行，路径无重复**（按结果文件表行实数）；执行方须从原始扫描独立重数并以实测裁决，不得只写总数、不得沿用任一方的数字；② 按最终候选集合重新核对 7.50 串、classlist、5 类命中三项统计；③ 15 个悬空符号链接须逐条列出具体路径。上传文件核验另立任务 055-HOST-UPLOAD-VERIFY，不并入本轮。

## 0. 身份核验（canonical 与分析文件，先做）

- canonical：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，须为 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64，四项全过方可继续。
- 分析文件：`/tmp/imgc048/OriginalHush.dylib`，须与 B3 基线一致：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`。缺失或漂移时对照列记 UNKNOWN，不得用其他文件替代。
- 055-HOST-CORRECTION 结果核验：执行前先核验 `results/task-048-055-host-correction.md` 的内容 SHA-256 = `bbc2175f8b3119590c38c885fe879388af60359505c4060dc47a7ea5d12ecd4e`，不一致则停止并如实报告，不得凭印象补做。

## 1. 候选清单勾稽（本轮核心之一）

- **独立重数**：对原 10 个目录（`/root`、`/tmp`、`/opt`、`/home`、`/srv`、`/usr/local`、`/var/lib`、`/var/tmp`、`/mnt`、`/data`）按 8 种 Mach-O magic（32-bit `0xfeedface`/`0xcefaedfe`、64-bit `0xfeedfacf`/`0xcffaedfe`、FAT `0xcafebabe`/`0xbebafeca`、FAT64 `0xcafebabf`/`0xbfbafeca`）重新扫描全部大小候选，**按去重后的唯一文件路径统计**；给出最终候选总数与逐行清单（路径、大小、**完整 SHA-256**——前 12 位不能替代完整 SHA 的核验记录、filetype、ncmds、LC_UUID）。
- **勾稽裁决**：将重数结果与 055-HOST-CORRECTION 表（称 40 新增/43 合计）及 GPT 重计（称 39 新增/42 合计）逐行比对；如与 43 不符，**逐行列出差异依据**（哪一行多出/缺失/重复，路径与 SHA 为证），不得只写总数；如独立重数为 43，须列出第 40 个新增候选的完整路径、完整 SHA-256，并与原始 055-HOST-CORRECTION 候选表逐行比对，说明该行此前未被 GPT 计入的具体原因；如最终重数为 42，也必须明确说明父侧多出的那一行究竟是什么，以及是否属于重复路径、非 Mach-O 文件或其他不应计入的项目。**不得预设任一方计数为误计，以原始扫描、完整路径与完整 SHA-256 证据独立裁决。**
- **三项统计重核**：按最终候选集合重新核对 7.50 串命中（UTF-8 与 UTF-16LE）、classlist 类数（`__objc_classlist` 计数方法与实测值）、5 个指定类命中（BDPrivilegeService、BDShadowPrivilegeController、BDVIPPrivilegeConfigModel、BDPhotoBrowserBasicCell、BDGlobalConfig），逐行记录；统计口径与 055-HOST-CORRECTION 一致。

## 2. 遍历失败路径补正（本轮核心之二）

- 将 055-HOST-CORRECTION §1.1 的 16 项遍历失败逐条列出：**15 个悬空符号链接的具体路径**（不得只写通配符 `/root/theos/vendor/templates/ios/*/theos`）及各自的 Errno 2；`/data` 目录不存在（Errno 2）单独一行。
- 覆盖限制：搜索范围受权限或挂载限制时，必须记录未覆盖范围，**不得写成「全盘已排查」**。

## 3. 结论闭合（带时间边界）

- 重新闭合宿主身份结论，须明确时间边界：「**截至本轮实际扫描时点，在规定搜索范围内，未发现已完成身份确认的 7.50.3 宿主**」。对于 2026-12-05 20:27 上传至 `/root/bluedhush/` 的 236.1 MB 文件：若其外层文件命中 Mach-O magic，必须纳入本轮候选清单，记录基本身份字段，并标注「055-HOST-UPLOAD-VERIFY 待独立核验」，不得直接认定为已确认宿主；若为容器，则由 UPLOAD-VERIFY 独立检查内部 executable；无论何种情况都不能仅凭文件名和大小认定为 7.50.3 宿主。
- 055-HOST §1.1/§2/§4 维持不重做、不重抄；055 接线轮继续冻结（types 15/15 UNKNOWN）。

## 4. 交付物与停止规则

- 交付物：只新增 `results/task-048-055-host-correction-2.md`（§0 身份核验 + §1 候选清单勾稽（重数结果 + 差异裁决 + 三项统计重核）+ §2 遍历失败路径表 + §3 带时间边界的结论 + 未闭合项）。不得改写任何已有结果文件，不得新增其他文件。
- 停止规则：(1) canonical/分析文件或 055-HOST-CORRECTION 结果核验不通过 → 如实报告并停止，不得凭印象补做；(2) 重数与 43 不符 → 逐行列出差异，不得只写总数、不得编造；(3) 只读：任何情况下不改代码、不编译、不接线、不产包；**不得修改 HushLicense 源码、配置或既有构建产物，只读扫描和身份识别不等于修改 HushLicense**；(4) 结束时间未核实则保持未核实，不得推算或补造；实际 SHA 与 commit 由执行后补记，不预造结果。
- 三项决定性验证问题（GPT 窄审用）：Q1 是否从原始扫描独立重数、是否按唯一路径去重、是否逐行裁决 43/42 差异；Q2 三项统计是否按最终集合逐行重核、SHA 是否为完整值；Q3 15 条悬空链接是否逐条列出具体路径、结论是否带时间边界且不覆盖上传后文件。

## 5. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 19 结果事后审查（2026-12-05 20:36）：055-HOST-CORRECTION「需补做」，3 项——① 候选数量勾稽（GPT 重计 39/42 vs 结果称 40/43；父侧独立数表为 40/43 无重复）；② 按最终集合重核三项统计；③ 15 条悬空链接逐条列出。另立独立任务 055-HOST-UPLOAD-VERIFY 核验 20:27 上传文件，不并入本轮。055 接线轮继续冻结。

GPT 会话 19 任务书审查（2026-12-05 20:40）：055-HOST-CORRECTION-2「需修改」，2 项必须修改 + 1 项建议——① §1 删除预设「GPT 39/42 为误计」措辞，改为以原始扫描、完整路径与完整 SHA-256 证据独立裁决 43/42 差异（重数 43 须列出第 40 行完整路径与完整 SHA 并说明未被 GPT 计入的原因；重数 42 须说明父侧多出的一行是什么）；② §3 修正上传文件时间边界（20:27 上传早于本轮执行，外层命中 Mach-O magic 必须纳入本轮候选清单并标注待独立核验；容器则由 UPLOAD-VERIFY 检查内层）；③ §4 增加 HushLicense 源码、配置与既有构建产物禁止修改的明确约束。REV1 已按此修订。

GPT 会话 19 任务书 REV1 窄审复核（2026-12-05 20:43）：「方案可执行」——三项修改逐项落实，无剩余修改项；计数线索自查确认 GPT 上一轮 21 个 .o 清单漏掉了 `/tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o`（HushPrivacy 之后、HushRisk 之前），正确计数为新增 .o 22 个、其他新增 18 个、新增合计 40 个、总计 43 个；GPT 明确撤回 39/42 计数结论；但 CORRECTION-2 仍须按任务书独立重数并核验该文件完整 SHA-256 与 Mach-O 字段，不能仅凭本次计数纠正免除执行方责任。055 接线轮继续冻结。
