# 任务 054-P1 — Purify hook 级消费者映射（只读）

- task_id: 048 · task_revision: 054-P1 · 类型：只读消费者映射（不改代码、不编译、不产包、不新增 hook、不恢复安装器代码）
- 前置：054-P0 已阶段性通过（2026-12-05 10:16，GPT 会话 14「阶段性通过」，0 候选为诚实结果；260 条处置表算术已核：BLOCKED 11、PLAUSIBLE→UNKNOWN 181、NOT_PLAUSIBLE 68）；050 已阶段性通过（2026-12-05 09:35，GPT 会话 14）。本轮为终极方案 §4 第 2 行（054 Purify）的第二阶段，按 GPT 10:16 路线：优先做 hook 级消费者映射，不先做全局 E-C14 行为契约，不直接进入 hook 接线实施。
- 本任务书须经 GPT 审查至「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。（送审会话：会话 14；若会话 14 已达上下文上限，父侧开新会话 15——会话 14 在 10:16 裁决回复末尾已出现「上下文窗口已达上限」提示。）
- 修订：本稿为 REV1（GPT 新会话 15 2026-12-05 10:27 首轮裁决「方案可执行」，无需修改任务书主体、无需新增补证轮：§12 填入 GPT 审查边界；§3 补入标准 1/2 须分别可核验的执行解释；§1 补入差额 UNKNOWN 诚实收敛 4 条件；其余按裁决接受）。GPT 裁决基于任务书要点及父侧核验说明，未逐字审查全文。GPT 复审通过后以本稿推送。

## 0. 前置与基线

1. **只交一个新文件**：结果文件 `results/task-048-054-p1.md`（本轮全部证据、映射记录与候选清单）。**推送时序**：结果文件执行完**立即推 GitHub**并报内容 SHA-256（新立规，不得等 GPT 审查）；GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。本轮不产包（只读映射，无成品包）。
2. **命名核对**：结果文件 `results/task-048-054-p1.md` 已按 HANDOFF §4 与既往轮次核对——HANDOFF §4 格式为 `results/task-XXX-<英文短名>.md`；054 用 `task-048-054-design.md`、054-REV1 用 `task-048-054-rev1.md`、050 用 `task-048-050.md`、054-P0 用 `task-048-054-p0.md`。本轮取 `task-048-054-p1.md`（task-048-<revision> 词干，与 054-P0 结构一致）；若 GPT 要求加短名，改为 `task-048-054-p1-mapping.md`，改动须记录。
3. **审计基线**：源码快照 `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`；`HushSettingsRows.inc` SHA-256 `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`；父侧行表 SHA-256 不可直接读取 → UNKNOWN。调查路径：工程源码 `/tmp/r2work/BluedHush`；宿主 7.50.3 脱壳二进制 `/tmp/imgc048/Blued`（C1-REV1 同款路径；若路径有变，记录实际路径）；原版 dylib `/root/bluedhush/`（P0 实际路径为 `/tmp/imgc048/OriginalHush.dylib`，见 P0 §0；若路径有变，记录实际路径）。记录执行时仓库 commit、结果推送 commit 与源码基线 commit（结果推送 commit 与源码基线不同源，须分别记录）。
4. **基线复核（DIRECT，与 054/050/P0 一致，无新漂移方可继续）**：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / Purify 11 / Nearby 7）；P0 处置勾稽 BLOCKED 11、PLAUSIBLE→UNKNOWN 181、NOT_PLAUSIBLE 68，合计 260（184+76=260；184−3=181；76−8=68，见 §4）。漂移先记录、不强行凑平、不改冻结基线。
5. **054 / 054-REV1 / 050 / 054-P0 结论逐项（本轮的全部出发点，以原文为准）**：
   - 054 设计（`results/task-048-054-design.md`，44,806 B，内容 SHA-256 `1990b6c9…`，blob `878a3e43…`，commit `fa8c73f1`）：§1 36 项全 CANDIDATE（行 26–61，注册默认值全 0 DIRECT，-54 实际全 UNKNOWN，消费者读取全工程 0 处限搜索范围，hook 对应无 key 级）；§2 260 条（205 B + 55 UNKNOWN types，replacement 全 NULL，对应 key 全「—」，契约除签名外全 UNKNOWN）；§3 11 条全 BLOCKED_ORIG_UNKNOWN；§4 23 vs 24 差 1 未定位、三选一 UNKNOWN、A/B 并列不选方案；§5 `HushInstallPurify` 为计数循环（`Modules/HushPurify.m:276–288`，未调 `HushPatch hookClass`），entry 日志 0/260，`Tweak.x:45` 注释「临时禁用，二分定位」原因 UNKNOWN；§0 设计内矛盾已裁决（048-C §3.2「orig IMP：完整」记漂移，以 11 条实测为准）。
   - 054-REV1（`results/task-048-054-rev1.md`，6,642 B，内容 SHA-256 `dce79a59…`，blob `c0fa3beb…`，commit `8d8e521e`）：四来源逐项核查均无 23 项显式名称清单；副标题原文「只开关本大类的净化细项（23 项；独立项不受控）」；结构规则推导 24 项 vs 所述 23 项，差 1 未定位不猜补；E-C05 未闭合/P3，master 关系 UNKNOWN，三选一 UNKNOWN，不选 gating 方案。GPT 08:43「阶段性通过（只读设计阶段）」，054 阶段性闭合。
   - 050 执行结果（`results/task-048-050.md`，10,748 B，内容 SHA-256 `a1d32248…`，blob `5194c1d5…`）：0/20 hook、0/5 开关接线，未改代码、未恢复安装器、未编译、未产 -55 包（按「无证据不接线」纪律的诚实负结果）；5 条 UIKit 方法的目标 ABI 降级为 UNKNOWN（SDK 签名独立保留 CORROBORATED）；superclass 链 1 级终止（class_t.superclass=0）；保存闸门 getter 类型 `i16@0:8`（B 档 DIRECT），orig IMP BLOCKED_ORIG_UNKNOWN，调用点为 AntiRecall `HushAntiRecall.m:525–539` 两个透传桩；`deleteFlashListFromFile` 登记在 `Modules/HushPurify.m:178`（origImp 0x5a134，属 054 轮）。GPT 09:35「阶段性通过」（证据处置阶段；功能接线与真机实施尚未开始）。
   - 054-P0 执行结果（`results/task-048-054-p0.md`，46,815 B，412 行，内容 SHA-256 `d3b24260…`，blob `67098c53…`，执行时仓库 commit `967280a`）：§0 基线无漂移；原版 hook 表按 class+selector 解析实测 **485** 条独立条目（非 048-IMG-C 所称 508，见 §1）；§1 证据台账纠正已落实（5 条 UIKit 方法目标 ABI 降 UNKNOWN，SDK 签名留 CORROBORATED）；§2 superclass=0 四项复核静态部分闭合（class_t 地址 0x108d327d8 来自 `__objc_classlist`；Blued 二进制无 `LC_DYLD_CHAINED_FIXUPS`，文件值 0 为普通指针值；运行时 NOT_OBSERVED），链与 5 条方法归属继续 UNKNOWN；§3 漏斗：Pass 1 184 条有登记线索（PLAUSIBLE）、76 条无登记（NOT_PLAUSIBLE），另 11 条 origImp=0（BLOCKED，其中 3 条同时有登记）；Pass 2 消费者证据在 hook 级 UNKNOWN——原版 key 槽 xref 无法定位到某条 hook 的 replacement 函数（原版 hook 表条目不携带 replacement 地址，安装器映射未逐条还原），ON 行为契约 E-C14 未闭合；§4 36 开关逐项表全部无候选（19 个开关槽 xref=0，注「原版仅默认表」）；§5 完整 260 行处置表（BLOCKED 11、PLAUSIBLE→UNKNOWN 181、NOT_PLAUSIBLE 68）；§6 `deleteFlashListFromFile` 6 项核查完成证据处置（types `v16@0:8` 为宿主 `BluedFileCache` 元类 class_ro 实测，B 档 DIRECT；origImp 0x5a134 仍 BLOCKED_ORIG_UNKNOWN；门禁开关 UNKNOWN；行为 UNKNOWN）；§7 SVGA 两份契约分别记录，本轮不选；§8 明写「本轮 0 候选」，未进入接线或功能实施；§9 台账更新（485 条、184/260 登记线索、36 key 槽 xref 计数、deleteFlash types、superclass 四项静态结论）；§10 边界确认（只读，未写 replacement、未恢复安装器、未改代码、未编译、未产包、未新增 hook）；§11 未闭合 6 项（首项即本轮任务：184 条 PLAUSIBLE 的 hook 级消费者映射）。
   - **GPT 10:16 路线（本任务书的直接依据，会话 14）**：054-P0「阶段性通过」——0 候选符合 09:51 裁决，不要求为凑候选自动扩大调查；260 条处置算术一致；485 vs 508 接受为台账计数修正、不视为基线漂移，但计数规则须在下一轮基线说明中补明（见 §1）；superclass=0 复核符合 09:51 要求（静态闭合、运行时 UNKNOWN 保留正确）；deleteFlash 六项核查已完成「证据处置」，不是六项业务事实全部闭合，BLOCKED_ORIG_UNKNOWN 与行为 UNKNOWN 继续保留，不得接线或移植 Enhancer 实现；**下一轮优先做 hook 级消费者映射，而不是先做全局 E-C14 行为契约**——184 条 PLAUSIBLE 只有登记线索，尚不能映射到具体 replacement 消费者，先恢复原版安装器/replacement 映射，才能知道哪些 hook 真正读取哪些 key，避免对 260 条做无目标的行为反汇编；11 条 origImp=0 运行时核验暂不优先（没有候选依赖时不应触碰阻塞项）；19 个 key 槽 xref=0 的开关列入「未发现直接消费者证据」清单，不自动扩大分析、不推断无效；执行时间记录矛盾记为记录瑕疵，须更正或明确标注（见 §2），不影响证据结论、不要求重跑 P0。
6. **终极方案 §4 第 2 行（本轮范围）**：054 Purify hook 级消费者映射（184 条 PLAUSIBLE 优先）+ 485 计数口径补明 + P0 时间记录勘误；不接线、不恢复安装器代码、不编译、不产包。证据来源：054 设计；054-REV1；050；054-P0；048-IMG-C/D（原版 508 条 hook 表说法出处）；fkj 起步源码与姐妹工程；Enhancer 抽取报告；原版 dylib。
7. **裁决点 5 的 3 条硬约束（终极方案 §5，GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §4 表，以 P0 §5 处置表为准）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。

## 1. 485 vs 508 计数口径（GPT 2026-12-05 10:16 要求，本轮基线说明中补明，不重跑 P0）

**现状（三个数字，须在本轮逐项核对、不得只写一种）**：

| 数字 | 来源 | 含义 |
|---|---|---|
| 508 | 048-IMG-C:62 原文：「原版插件 hook 表（0x238000–0x23c800，24 字节/条，共 **508 条**）」 | 048-IMG-C 所称的原版 hook 表条目数 |
| 768 | 由 048-IMG-C 同句的区段与条目大小推导：0x23c800−0x238000 = 0x4800 = 18,432 B；18,432 / 24 = **768** | 若区段全为 24 字节条目，槽位数应为 768，与同句所称 508 自相矛盾 |
| 485 | P0 §0 实测：按 class+selector 解析原版 hook 表区（0x238000–0x23c800），得 **485** 条独立 (class,sel) | P0 的去重后独立条目数 |

**须补明的 4 项（缺一不可，逐项记录，无法归类记 UNKNOWN）**：

1. **原始 508 的来源与计数口径**：048-IMG-C 的 508 是如何计得的（原始条目数？去重后？是否含无效/空槽？）；核查 048-IMG-C 全文有无其他计数口径说明（同文件 :37、:87 两处亦称「508 条 hook 表」，须一并核对口径是否一致）。
2. **485 的去重键是否为 class+selector**：复核 P0 的解析方法——解析工具与命令、条目结构定义（每条字段与偏移）、去重键、去重前后条目数；记录从原始槽位到 485 的完整推导链。
3. **是否过滤空项、无效项、重复项或特定类别**：逐类记录过滤规则与过滤数量（空槽数、重复 (class,sel) 数、无效条目数、被排除的类别及理由）；768 个槽位与 485 条独立条目之间的差额（283）须逐项归类：重复、空槽、无效、非 hook 数据（如区段内含其他表/填充）或其他。
4. **508 到 485 的差额如何逐项归类**：23 的差额（508−485）须说明——是 048-IMG-C 计数口径不同（例如 508 为去重前原始条目数），还是 048-IMG-C 的 508 本身有误；若目前无法归类，明确记 UNKNOWN，不得强行凑平。

**判定**：4 项补明且推导可复现（第三方按记录的方法能重算出同一数字）→ 485 可作为后续任务的唯一基线；任一项无法确认 → 485 仍为本轮工作基线（P0 已实测），但须在结果文件中明确标注「计数口径未完全闭合」，后续任务不得以 485 为唯一基线引用而不附带本说明。**本节只补计数口径，不重跑 P0、不改 P0 结果文件**（P0 文件已推送定稿，见 §2 同款约束）。GPT 10:27 补充（执行解释）：508→485 差额无法逐项归类时记 UNKNOWN 可接受，但须同时满足——①已执行可复现的推导与核对；②明确列出已知差额类别与无法归类部分；③不将 UNKNOWN 解释为差额已解决；④不再把 485 表述为无条件唯一基线。

**措辞纪律**：结果文件中不得只写「485（非 508）」而不附计数口径；不得把 048-IMG-C 的 508 直接判定为错误（须先完成 4 项核查，口径不同与计数错误是两种结论）；不得为凑 508 而人为补数（P0 已正确拒绝此做法）。

## 2. 执行时间记录勘误（GPT 2026-12-05 10:16 要求，只改记录、不重跑任务）

**事实**：054-P0 结果文件头写「执行：2026-12-05 10:05–10:40 · 沙盒 sg-sgp03」；但该文件在 10:09 前后已推送到 GitHub（父侧核对：10:09:47 的 watch 巡检尚未见新文件，10:11:34 的巡检已见 `results/task-048-054-p0.md`，即文件在 10:09:47–10:11:34 之间上库）。结束时间 10:40 与交付时间客观矛盾，疑似 Minis 记录错误。

**勘误规则（逐项执行，缺项记 UNKNOWN）**：

1. **以可核验的时间为依据**：查 GitHub 上引入 `results/task-048-054-p0.md` 的 commit 时间（commit SHA 与时间戳）、watch 首次发现时间、Minis 执行回复中的时间记录；逐项列出来源与时间值。
2. **更正结束时间**：按第 1 项的可核验记录给出更正后的执行时间区间；若无法确定真实结束时间，改为「结束时间未核实」，不得凭推测把 10:40 改成某个具体时间。
3. **不改动技术结论**：勘误只改时间记录，不改动 P0 的技术结论、处置表或证据等级。
4. **留痕**：勘误记录写入本轮结果文件 §1（勘误节），并随 HANDOFF §1 补记（见 §7）。

**重要约束**：**不得原地重写 `results/task-048-054-p0.md`**（结果文件一经推送即为定稿，内容 SHA-256 `d3b24260…` 已存档；原地重写会破坏已存档的 SHA 对照）。勘误以本轮结果文件的勘误节 + HANDOFF §1 补记的方式记录。在勘误完成前，P0 的时间字段标注为「内部矛盾、待勘误」，不得作为可靠执行时间引用。

## 3. 映射方法（证据标准 + 漏斗）

**本轮目标**：对 184 条 PLAUSIBLE hook，逐条确定某个 Purify 开关 key 是否真实控制该 hook——即 key 与该 hook 的 replacement 之间存在可定位的消费关系。P0 的失败点正在于此：key 槽 xref 只能证明地址引用，不能证明某条 hook 的 replacement 真正读取该 key；原版 hook 表条目不携带 replacement 地址，安装器映射未逐条还原。

**消费者映射的证据标准（每条映射须注明证据类型与等级）**：

1. **安装器映射（首要证据）**：只读恢复原版安装器的注册映射——原版 dylib 内哪段代码/数据把哪个 replacement 地址登记到哪个 (class, selector) 上。记录：安装器函数/方法地址、映射表地址与条目格式、该 hook 的 replacement 地址。可接受证据：安装器代码反汇编（DIRECT，静态）、映射表逐条解析（DIRECT，静态）。若安装器映射无法逐条还原，记 UNKNOWN 并说明阻塞点（例如映射表经间接寻址、动态计算或混淆），不得用「表中有登记」代替「映射已还原」。
2. **replacement 读 key（决定性证据）**：该 hook 的 replacement 函数体内实际读取某 key（读 key 全局槽、调 key 读取 helper、或条件分支依赖 key 值）。记录：replacement 函数地址范围、读 key 指令地址、所读 key 的槽地址。可接受证据：replacement 函数体反汇编（DIRECT，静态）。仅方法名含 ad / banner / splash 等语义相似不算证据；仅 key 槽 xref 计数不算证据。
3. **key 槽 xref 落点（辅助证据，须与 1 或 2 联合）**：某 key 槽的 xref 目标地址落在该 hook 的 replacement 函数地址范围内。单独的 xref 计数（P0 §4 的数字）**不**构成消费者证据——P0 已裁决：xref 只能证明地址引用、不能证明实际读取或控制行为。记录 xref 目标地址与 replacement 地址范围的包含关系。
4. **交叉证据（仅作检索线索，不作证明）**：fkj 起步源码 / 姐妹工程 / Enhancer 抽取报告中同类/同选择子 hook 的行为（CORROBORATED，交叉证据），只用于提示「去哪里找映射」，不得直接当作 BluedHush 原版的消费关系。Enhancer 报告仅 §3 已反汇编的约 25 条可作行为参照，登记未分析项不算行为证据。

**映射结论分级（每条 hook 唯一结论）**：

- **MAPPED**：同时满足——安装器映射已还原（标准 1）且 replacement 读 key 已证实（标准 2），并记录 key、replacement 地址、读 key 指令地址；进入 §6 定点 ON 行为核实。执行解释（GPT 10:27）：标准 1 和标准 2 必须分别有可核验的证据位置，不能将同一条间接证据重复包装成两个独立条件；若安装器映射存在、但 replacement 中未能确认读取对应 key，仍不得判为 MAPPED。
- **PARTIAL**：仅满足标准 1 或标准 2 之一，或仅有标准 3 辅助证据；记缺口，不列候选。
- **UNKNOWN**：三项标准均无，或安装器映射无法还原；记缺口（安装器映射缺失 / replacement 未反汇编 / 读 key 未定位），不列候选。
- **BLOCKED_ORIG_UNKNOWN**：11 条 origImp=0 保持原处置（见 §4）；其中 3 条含登记的即使映射成立也不列候选。

**漏斗（顺序不可颠倒）**：

- **Pass 0 清单核对**：184 条 PLAUSIBLE（P0 §5，见 §4）+ 36 开关（054 设计 §1 行 26–61）逐行核对，确认无漂移；漂移先记录、不强行凑平。
- **Pass 1 安装器映射恢复**：只读解析原版 dylib 内安装器（注册循环/映射表）与 replacement 地址的对应关系；记录恢复方法、映射表地址与格式、覆盖条数（184 条中有多少条能还原出 replacement 地址）；无法还原的部分记 UNKNOWN + 阻塞原因，不扩大到 68 条 NOT_PLAUSIBLE。
- **Pass 2 逐条映射（仅 184 条）**：对每条 hook，按 §3 证据标准逐项判定 → MAPPED / PARTIAL / UNKNOWN（记缺口）；每条记录 key、replacement 地址、读 key 证据、等级。
- **Pass 3 开关汇总（36 项）**：每开关列已映射 hook 清单或「未发现直接消费者证据」+ 缺口（缺口按映射标准分项记录）；purify_master 交互 UNKNOWN（见 §10）。
- **Pass 4 定点 ON 行为（仅 MAPPED 条目）**：见 §6；E-C14 全局不闭合。

**禁止事项**：不得把 key 槽 xref 直接等同于 hook 消费者；不得按方法名猜 gating key；不得把 36 开关默认分摊到 184 条 hook 上；不得把 fkj / Enhancer 的行为直接当作 BluedHush 原版行为（交叉证据须标注来源与等级）；不得因发现登记就自动接线（登记 ≠ 功能证据）；不得新增 hook；不得为凑候选数量降低三要素标准；不得把 PARTIAL 升级为 MAPPED。

## 4. 184 条 PLAUSIBLE 映射清单

- **清单**：以 P0 §5 处置表（`results/task-048-054-p0.md`，内容 SHA-256 `d3b24260…`）中 Pass1=「有」的 184 条为准，即 181 条 PLAUSIBLE→UNKNOWN + 3 条 BLOCKED（含登记）。结果文件须交完整 184 行映射表（不是只报数字），每行含：宿主类、方法、types（档）、origImp、P0 处置、安装器映射（replacement 地址 / 未还原 + 原因）、读 key 证据（key、槽地址、读 key 指令地址 / 无）、映射结论（MAPPED / PARTIAL / UNKNOWN / BLOCKED_ORIG_UNKNOWN）。
- **184 条的构成（勾稽，P0 §3/§5）**：Pass 1 有登记 184 = 181（PLAUSIBLE→UNKNOWN）+ 3（含登记的 BLOCKED：#104 `BDMsgSessionDeletedTipView showIfNeed`、#117 `BDProgressHUD showWithStatus:`、#151 `BDTabBarItem layoutSubviews`，origImp 均为 0）；无登记 76 = 68（NOT_PLAUSIBLE）+ 8（无登记的 BLOCKED：#185 `GJPHPickerController p_updateAlbumSelected:`、#229 `SVProgressHUD showWithStatus:`、#238 `UICollectionViewCell layoutSubviews`、#241 `UITableView setDataSource:`、#242 `UITableView setDelegate:`、#244 `UITableViewCell layoutSubviews`、#247 `UIViewController viewDidAppear:`、#248 `UIWindow makeKeyAndVisible`，origImp 均为 0）。181+68+11=260。
- **范围**：本轮只映射 184 条；68 条 NOT_PLAUSIBLE（含 8 条无登记 BLOCKED）只确认其「原版无登记」状态未变，不做映射工作、不扩大范围。
- **3 条含登记的 BLOCKED（#104/#117/#151）**：纳入静态映射范围（映射是静态工作，不依赖运行时 IMP 核验）；即使映射成立，仍保持 BLOCKED_ORIG_UNKNOWN、不列候选——其 orig IMP 运行时核验须另行审查（见 §10），不得以本轮映射代替解阻。
- **预识别的映射锚点（须逐条按 §3 证据标准验证，不得预设为已映射）**：
  - SVGA 三条 #119–121 + #97：P0 §7 均有原版登记，但 `purify_svg_ad` 槽 xref=0（P0 §4）；映射须回答 `purify_svg_ad` 是否在三条 + #97 的 replacement 内被读取——无直接证据则记 UNKNOWN，不得因 fkj / Enhancer 有对应实现就认定 BluedHush 原版亦然；SVGA 契约选择仍属实施轮，本轮不选。
  - `deleteFlashListFromFile` #165（types `v16@0:8`，B 档 DIRECT，P0 §6；origImp 0x5a134，replacement NULL）：P0 §6 第 6 项结论为门禁 UNKNOWN；本轮在 184 条内对其做映射核查——原版 replacement 内有无读某 Purify key 的直接证据；无则继续 UNKNOWN，不得默认某开关为门禁，不得移植 Enhancer 实现。
  - `BDGlobalConfig is_open_pic_ban_save` #36（types `q16@0:8`，origImp 0x11bd50，`HushPurify.m:49` 登记）：与 watermark 闸门是否同一入口 UNKNOWN（C1 §3.2 沿用，050 §4 沿用），不合并；本轮只映射，不裁定归属。
  - fkj 交叉证据组（`BluedHook-main/Tweak.xm`，12 组 hook 原始实现）：开屏广告（`AppDelegateModel showSplashAd:`）、身边广告（`setAdmsArray:` / `setOriginUserAdsArray:` / `insertBigMapAndOperation…`）、相亲横幅（`BDDatingListHeaderView`）、广告轮播（`BDAdPicturesCarouselView setAdDataArray:`）、身边列表广告过滤（`BDNearbyInsertFloor`、`SearchUsersData is_ads`）、底栏净化（移除 Live / Discover Tab）。逐条核对 184 表中有无同类/同选择子登记，记交叉引用，只作检索线索，不自动升映射。
  - Enhancer 交叉证据（`enhancer-key-materials.md` §3.6）：SVGA 三条条件拦截（已反汇编 DIRECT）；开屏 `isNeedShowSplashAd → NO` 是最简契约（见该报告 §3.6）；`BDMineSVGAFloatView` 不在 Enhancer hook 表内（485 条中无此条，DIRECT）。只作检索线索。
- **55 条 UNKNOWN types（054 设计 §2）**：本轮只为 MAPPED 条目确认 types（若定点 ON 行为描述需要，按 C1-REV1 办法从宿主 class_ro 确认；不在目标类 class_ro 时按 GPT 09:08 条件走 superclass 链 + SDK 推导，CORROBORATED）；非 MAPPED 条目的 types 保持 UNKNOWN，不全量补。

## 5. 19 个 xref=0 开关清单（「未发现直接消费者证据」，不扩大分析）

- **清单（P0 §4 实测，槽 xref=0 的 19 个开关；逐项核对槽地址与 P0 §4 一致）**：`purify_feed_ad`（0x2392d0）、`purify_visitor_ad`（0x2392b8）、`purify_banner`（0x2392e0）、`purify_float_layer`（0x239300）、`purify_mine_ad`（0x2392f8）、`purify_svg_ad`（0x239330）、`purify_safe_tip`（0x2392e8）、`purify_new_nav_tag`（0x2392f0）、`purify_blur_label`（0x239328）、`purify_welcome_pop`（0x239360）、`purify_chat_emoji`（0x239370）、`purify_match_emoji_bar`（0x239378）、`purify_sensitive_alert`（0x239380）、`switch_hide_discover_tab`（0x239390）、`switch_hide_live_tab`（0x2393b0）、`purify_mine_vip`（0x239340）、`purify_set_items`（0x239338）、`purify_block_call`（0x239348）、`switch_no_data_collect`（0x2393c0）。
- **处理规则**：本轮将此 19 项记入「未发现直接消费者证据」清单；映射时若在某条 hook 的 replacement 内发现读其中某 key 的直接证据，仍按 §3 标准正常记录映射（清单是起点不是禁区）；但不得自动对这 19 个开关扩大分析范围、不得推断其无效、不得把「原版仅默认表」当作功能结论——该表述目前只是证据描述（P0 §4 原话），不是「该开关不起作用」的结论。
- 其余 17 个开关（槽 xref>0）同样按 §3 标准逐条映射；有 xref 不等于有消费者（GPT 09:51 裁决：xref 只能证明地址引用）。

## 6. 定点 ON 行为（仅 MAPPED 条目，不闭合 E-C14 全局）

- **对象**：Pass 2 结论为 MAPPED 的条目（若无 MAPPED 条目，本节记「无 MAPPED 条目，本节无内容」，不得为凑数放宽映射标准）。
- **每条 MAPPED 的 ON/OFF 契约（按具体开关 + 具体 hook 逐字段写清，缺字段记 UNKNOWN）**：ON 时是否调 orig、调用次数、参数/返回值改写、副作用、线程与对象生命周期；OFF 时行为（调 orig 直通 / 其他）。无原版证据的 ON 行为一律 UNKNOWN，不得编行为（054 任务书 §2 同款规则）。
- **证据要求**：ON 行为须有原版 replacement 反汇编支撑（DIRECT，静态）；fkj / Enhancer 的 ON 行为只作交叉参照，不得直接当作 BluedHush 原版行为。
- **E-C14 全局不闭合**：本轮只对 MAPPED 条目做定点 ON 行为核实，不要求把 260 条的 ON 行为契约（E-C14）全局闭合；未映射条目的 ON 行为继续 UNKNOWN，留待后续轮次。

## 7. 交付

- **只交一个新文件**：结果文件 `results/task-048-054-p1.md`。内容：§0 基线复核与漂移；§1 485 计数口径补明记录（4 项逐项结论 + 可复现的推导链）；§2 P0 时间记录勘误（可核验依据 + 更正/「结束时间未核实」+ 留痕）；§3 映射方法执行记录（Pass 0–4 统计，安装器映射恢复方法与覆盖条数）；§4 完整 184 行映射表（每行含 §4 要求的字段）；§5 36 开关逐项汇总表 + 19 个 xref=0 开关清单；§6 定点 ON 行为记录（仅 MAPPED 条目）；§7 候选清单（满足三要素的 hook，每条附 gating key、消费者点、ON 行为、types 状态；0 候选时明写「本轮 0 候选」并列阻塞原因）；§8 证据台账更新（裁决点 5 第 3 条：本轮结束后更新，未分析项保持 UNKNOWN）；§9 边界与冻结确认；§10 未闭合项清单。执行完立即推 GitHub，并报告文件内容 SHA-256（**内容 SHA-256，不是 git blob SHA**；核对以内容 SHA 为准）。
- 不得改写 054 / 054-REV1 / 050 / 054-P0 / C1 / C1-REV1 结果文件（§2 勘误不原地重写 P0 文件），不得新建其他结果文件。
- HANDOFF 更新：本轮推送须随同一推送更新 `bluedhush-exchange/HANDOFF.md` 第 1 节（当前任务改为 054-P1，记录执行结果与 GPT 裁决；同时补记 054-P0 执行结果与 GPT 10:16 裁决 + P0 时间勘误——本地 HANDOFF 副本最后更新为 09:52，尚未记录 P0 结果）；HANDOFF 是唯一接手档案，每做完一次任务就更新。

## 8. 红线

- 只读消费者映射：不写 replacement、不恢复安装器代码（只读恢复映射 ≠ 恢复安装器代码）、不改 `Tweak.x`、不改代码、不编译、不产包。
- 不绕授权门禁；不碰 HushLicense（049 的 6 门禁开关与本轮无关，Purify 36 开关均非门禁）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；不为未归属 key 新建开关行；不改产品面板代码。
- 不碰 050 / 056 / 055 / 052 / 053 / 057 / 058 及 051（一次一个任务；保存闸门登记在 AntiRecall 内，属 -47 冻结，本轮不碰；`is_open_pic_ban_save` 只映射不接线）。
- AntiRecall 三文件零改动（-47 冻结）；不为核验新增 hook 或改动冻结模块。
- 原版 dylib 与老师材料（fkj / Enhancer / FakeGPS / FakeTools / eric deb / 注入包 / Surge 脚本）绝不推公开仓库；只读核查，不安装、不运行、不改动。
- 不新增 hook（超出 048-C 605 清单的 hook 须单独授权）。
- 不解阻 11 条 origImp=0（运行时核验暂不优先，见 §10）；不把本轮映射当作 orig IMP 解阻。
- 不把 key 槽 xref 直接等同于 hook 消费者；不把 PARTIAL 升级为 MAPPED；不把 0 候选包装成 Purify 功能实施完成；候选清单是实施轮的输入，不是实施结论。
- 结果文件执行完立即推 GitHub 并报内容 SHA-256（不得等 GPT 审查）。

## 9. 停止规则与验收

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某 hook 的安装器映射无法还原或读 key 证据无法确认 → 该 hook 记 UNKNOWN / PARTIAL（按 §3 分级），不得猜归属、不得凭空编实现（其余 hook 继续映射）。
3. 某 hook 的 origImp=0 → 保持 BLOCKED_ORIG_UNKNOWN，不解阻、不列候选（运行时核验不在本轮范围；3 条含登记的 BLOCKED 即使映射成立亦同）。
4. 映射需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
5. 映射需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
6. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
7. 需要为核验新增 hook 或改动冻结模块 → 停下并报告，不得擅自做。
8. master gating 方案需要本轮裁定 → 停下并报告（E-C05/P3 不在本轮裁定，见 §10）。

**验收（GPT 审查标准）**：

1. §1 485 计数口径 4 项逐项有结论（508 来源与口径、485 去重键、过滤规则与数量、508→485 差额归类或 UNKNOWN；推导可复现；768 与 508 的区段算术矛盾已核对并说明）。
2. §2 P0 时间勘误已按规则记录（可核验依据逐项列出；更正后的时间区间或「结束时间未核实」；未凭推测改时间；未原地重写 P0 文件；已标注原时间字段「内部矛盾、待勘误」直至勘误完成）。
3. §4 完整 184 行映射表已交付（MAPPED / PARTIAL / UNKNOWN / BLOCKED_ORIG_UNKNOWN 四类齐全，每行有地址与证据类型；未把槽 xref 直接等同于消费者；未按方法名猜 key；未分摊开关）。
4. §5 36 开关逐项有汇总记录；19 个 xref=0 开关已列清单，未扩大分析、未推断无效。
5. §6 定点 ON 行为仅针对 MAPPED 条目（无 MAPPED 时明写无内容）；E-C14 全局未闭合已说明。
6. §7 候选清单完整（三要素证据 + types 状态）；0 候选时明写「本轮 0 候选」并列阻塞原因，不得包装成实施完成。
7. 3 条含登记的 BLOCKED（#104/#117/#151）即使映射成立仍保持 BLOCKED、不列候选。
8. 本轮结束后证据台账已更新（裁决点 5 第 3 条）；未分析项保持 UNKNOWN；68 条 NOT_PLAUSIBLE 只确认状态未扩展。

## 10. 本轮不裁定事项

- E-C14 全局闭合（只对 MAPPED 条目定点核实 ON 行为，见 §6）。
- SVGA 契约选择（条件版 vs 无条件版）：属 054 实施轮，本轮只映射不选方案。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §4 的 184 条 + §5 的 36 开关，不以 605 为分母。
- E-C05/P3 与 purify_master 三选一（改子项 / 仅 UI / 仅 gate）：054-REV1 已定为未闭合/P3，本轮不重议、不选 gating 方案；23 项清单差 1 未定位，不重议。
- 11 条 origImp=0 的运行时 IMP 核验：本轮暂不优先；待某条确实成为候选前置条件，再单独审查是否允许运行时核验（GPT 10:16 路线）。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。
- Gallery E-C14（20 条 gating key 与 ON 契约）：050 已封存，本轮不补；superclass=0 复核已在 P0 静态闭合，本轮不重做。

## 11. 待 GPT 裁决的问题清单（本稿送审时一并提交；获批的执行边界按 054-REV1 §6 / 050 REV1 §13 / 054-P0 REV1 §13 写法补入本任务书并以 REV1 推送）

1. §3 的映射方法与证据标准（安装器映射为首要证据、replacement 读 key 为决定性证据、key 槽 xref 落点为辅助证据，MAPPED 须同时满足标准 1 与标准 2）是否可接受？还是 GPT 要求某一种证据为必需、或调整 MAPPED 的门槛？
2. §4 的 184 条优先范围是否合适？68 条 NOT_PLAUSIBLE（含 8 条无登记 BLOCKED）只确认状态、不做映射，是否确实不扩展？
3. §4 中 3 条含登记的 BLOCKED（#104/#117/#151）纳入静态映射、但即使映射成立仍保持 BLOCKED_ORIG_UNKNOWN、不列候选，处理是否正确？还是 GPT 要求这 3 条完全排除在本轮映射范围之外？
4. §3 的 key 槽 xref 与 hook 消费者区分标准（xref 目标地址须落在该 hook 的 replacement 函数地址范围内才算辅助证据，单独计数不算）是否充分？还是 GPT 要求更强的证据（例如 replacement 内实际条件分支读 key）？
5. §6 的定点 ON 行为验收门槛（仅对 MAPPED 条目描述 ON/OFF 契约，E-C14 全局保持未闭合）是否可接受？还是 GPT 要求本轮同时推进 E-C14 的全局闭合？
6. §2 的时间勘误记录方式（本轮结果文件勘误节 + HANDOFF §1 补记，不原地重写 P0 结果文件，原时间字段标注「内部矛盾、待勘误」）是否可接受？还是 GPT 要求以其他形式更正（例如另存勘误文件）？
7. §1 的 485 计数口径 4 项补明要求是否足够？若 508→485 差额无法逐项归类，记 UNKNOWN 是否可接受为本轮结论？768 与 508 的区段算术矛盾（0x4800/24=768）是否应在本轮一并核对？

## 12. GPT 审查边界（2026-12-05 10:27，新会话 15「方案可执行」，首轮通过，无需修改任务书主体，REV1 已落实）

本次裁决基于父侧提交的任务书要点及核验说明，GPT 未逐字审查 40,250 B / 208 行全文；批准的是任务书的范围、方法与边界，不预授权 hook 接线实施；本轮通过的性质是任务方案可执行，不是 054-P1 结果预先通过，执行结果仍需事后审查。

1. §3 映射方法与 MAPPED 门槛：接受。三类证据权重正确（安装器映射首要、replacement 读 key 决定性、xref 落点仅辅助）；MAPPED 同时满足标准 1 与标准 2 的门槛可接受，无需再增加第三个必需证据条件。执行解释：标准 1 和标准 2 必须分别有可核验的证据位置，不能将同一条间接证据重复包装成两个独立条件；若安装器映射存在、但 replacement 中未能确认读取对应 key，仍不得判为 MAPPED（已补入 §3）。
2. §4 184 条优先范围：接受。以 P0 §5 中 Pass1=「有」的 184 条为主范围合理且可追溯；68 条 NOT_PLAUSIBLE 只确认状态、不扩大分析范围，正确；特别是 8 条无登记 BLOCKED，不应因其处于 NOT_PLAUSIBLE 集合就自动扩大为映射对象，本轮不做范围扩张。
3. 3 条登记 BLOCKED（#104/#117/#151）：接受纳入静态映射，但必须保持原 BLOCKED 状态。映射关系与运行时可用性是两个不同问题；即使静态映射成立，仍保持 BLOCKED_ORIG_UNKNOWN，不列入候选，不得因映射成立而解阻，不得将静态消费者证据解释为 orig 已恢复或运行时行为已验证。完全排除这 3 条并非必要，草稿当前处理更有利于完整记录证据，同时不越过冻结边界。
4. §3 xref 与 hook 消费者区分：接受当前标准，不要求将 xref 升级为必需证据。须区分三层：xref 落入 replacement 说明存在地址引用关系；replacement 实际读取 key 说明存在消费者读取证据；replacement 根据 key 进入条件分支说明存在更强的行为关联证据。本轮不要求所有 MAPPED 条目都证明条件分支，但 replacement 内实际读取 key 的指令或数据流无法确认时，不能仅凭 xref 落点判为 MAPPED。
5. §6 定点 ON 行为与 E-C14：接受。E-C14 全局闭合不属于本轮必要条件；仅对 MAPPED 条目开展定点 ON/OFF 契约描述是最合适的推进方式。每个纳入定点行为核验的开关须明确对应具体开关及 hook、ON 与 OFF 的可观察行为差异、证据来源与验证范围，无法确定的行为保持 UNKNOWN。E-C14 全局未闭合，不妨碍对局部 MAPPED 条目形成可靠结论；不得把局部契约拼接成全局契约，也不得将局部行为成立表述为 E-C14 已闭合。
6. §2 P0 时间勘误方式：接受。不原地重写已推送的 P0 结果文件是正确的证据保全方式；本轮结果文件勘误节与 HANDOFF §1 同步补记，足以建立可追溯的纠错记录。执行要求：以可核验的 commit/push 时间为准；无法确定实际结束时间时明确写「结束时间未核实」；原时间字段标记为「内部矛盾、待勘误」；不得推测或伪造一个确定的结束时间；不改变 P0 的技术结论及阶段性通过裁决。不要求另建独立勘误文件。
7. §1 计数口径与 508/768/485 矛盾：接受 4 项补明要求，但必须按 UNKNOWN 诚实收敛。本轮必须核对并明确区分三个数字：508（048-IMG-C 原文声称）、768（0x238000–0x23c800 区段长度除以 24 的算术结果）、485（P0 实测独立条目数）。算术关系已确定：0x23c800−0x238000 = 18,432；18,432/24 = 768，因此原文「该区段、24 字节/条、共 508 条」三项不能同时成立。本轮应核对区段边界、条目大小、508 的实际来源及 485 的去重口径，不能强行将三者凑成一致。508→485 差额无法逐项归类时记 UNKNOWN 可接受，但须满足：①已执行可复现的推导与核对；②明确列出已知差额类别与无法归类部分；③不将 UNKNOWN 解释为差额已解决；④不再把 485 表述为无条件唯一基线（已补入 §1）。768 与 508 的区段算术矛盾必须在本轮一并核对，这是当前基线本身的内部一致性问题，不能留到后续行为分析再处理。

执行边界（须保持原样）：184 条为主映射范围，68 条 NOT_PLAUSIBLE 不扩展；3 条登记 BLOCKED 可以静态映射，但不得解阻或列入候选；xref 只能辅助，不能单独证明消费者关系；仅对 MAPPED 条目开展定点 ON/OFF 行为描述；E-C14 全局继续未闭合；P0 时间矛盾按本轮勘误，不改写原结果文件；508、768、485 的计数矛盾本轮必须核对，无法归类的差额允许 UNKNOWN；不得把 0 候选包装为实施完成，不得触碰 R1、-47、License、origImp=0 解阻或新增 hook。

## 附录：材料位置

- 终极方案：`~/workspace/goals/bluedhush/files/BluedHush-终极方案-2026-12-05.md`（§4 第 2 行 = 054 Purify；§5 裁决点 1/4/5；§6 终极验收 GPT 修订）。
- 054 设计：`results/task-048-054-design.md`（commit fa8c73f1，44,806 B，内容 SHA-256 1990b6c9…，blob 878a3e43…；§1 36 开关表、§2 260 条表、§3 11 条 BLOCKED、§4 master、§5 安装器）。
- 054-REV1：`results/task-048-054-rev1.md`（commit 8d8e521e，6,642 B，内容 SHA-256 dce79a59…，blob c0fa3beb…；E-C05 未闭合/P3）。
- 050 执行结果：`results/task-048-050.md`（10,748 B，内容 SHA-256 a1d32248…，blob 5194c1d5…；§1 superclass=0、§5 `deleteFlashListFromFile` 在 `HushPurify.m:178`）。
- 054-P0 执行结果：`results/task-048-054-p0.md`（46,815 B，412 行，内容 SHA-256 d3b24260…，blob 67098c53…，执行时仓库 commit 967280a；§0 485 实测、§3 漏斗、§4 36 开关表、§5 260 行处置表、§6 deleteFlash 6 项、§7 SVGA、§8 0 候选、§11 未闭合 6 项）。
- 054-P0 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-054-p0-draft-rev1.md`（§13 GPT 审查边界写法范本；§0 命名核对写法范本）。
- 048-C 设计：`results/task-048-c-design.md`（§4 接线契约、§6 E-C02/E-C05/E-C14/E-C15）。
- 048-IMG-C/D：`results/task-048-img-c.md`（14,385 B，内容 SHA-256 04a5f8f4…；:62 508 来源句、:37/:87 另两处「508 条 hook 表」）、`results/task-048-img-d.md`（原版 508 条 hook 表；保存链路；闸门 getter 契约；key 槽 xref 方法）。
- Enhancer 抽取：`~/workspace/goals/bluedhush/hidden_files/enhancer-key-materials.md`（110,928 B；§3.5 `deleteFlashListFromFile`、§3.6 SVGA 条件拦截；hook 表 485 条，行 377–379 SVGA、行 428 `deleteFlashListFromFile`）。
- fkj 起步源码：`~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`（12 组 hook 原始实现）；姐妹工程 `~/workspace/bluedhush-work/bluedhook-candidates/batch2/Blued-main/Blued-main/Tweak.xm`（985 B，SVGA 无条件拦截）。
- 054 任务书（格式范本）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-draft-rev1.md`；054-REV1 任务书（§6 GPT 边界写法）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-rev1-draft.md`。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`（P0 实际路径 `/tmp/imgc048/OriginalHush.dylib`）；宿主脱壳版 `/root/blued/`（054 设计调查路径 `/tmp/imgc048/Blued`）。

## 核对记录（本稿机械核对，子代理执行）

- 054-P0 结果文件：46,815 B、412 行（实测），内容 SHA-256 `d3b24260…`；文件头「执行：2026-12-05 10:05–10:40 · 沙盒 sg-sgp03」与 §0、§3、§5、§6、§7、§8、§9、§11 引用逐项核对一致；§0 第 20 行：原版 hook 表区 0x238000–0x23c800、485 条独立 (class,sel)；§3：184 PLAUSIBLE / 76 NOT_PLAUSIBLE / 11 BLOCKED；§5 统计：BLOCKED 11、PLAUSIBLE→UNKNOWN 181、NOT_PLAUSIBLE 68，合计 260。
- 勾稽验算（本稿独立验算）：184+76=260；184−3（含登记 BLOCKED #104/#117/#151）=181；76−8（无登记 BLOCKED #185/#229/#238/#241/#242/#244/#247/#248）=68；181+68+11=260。11 条 BLOCKED 行已从 P0 §5 表逐行提取核对（3 条 Pass1=「有」：#104/#117/#151；8 条 Pass1=「无」：#185/#229/#238/#241/#242/#244/#247/#248）。
- 19 个 xref=0 开关：脚本计数 19，与 P0 §4 表逐行提取一致（key 与槽地址全对，见本稿 §5 清单）。
- 508 来源：048-IMG-C:62 原文「原版插件 hook 表（0x238000–0x23c800，24 字节/条，共 **508 条**）」（文件 14,385 B，内容 SHA-256 `04a5f8f4…`）；同文件 :37、:87 另两处称「508 条 hook 表」。
- **发现的算术矛盾（1 项，已写入本稿 §1 作为待核对项，非本稿错误）**：0x23c800−0x238000 = 0x4800 = 18,432 B；18,432 / 24 = **768**，与 048-IMG-C 同句所称 508 自相矛盾。三个数字待本轮核对：508（048-IMG-C 所称）、768（区段/条目大小推导）、485（P0 实测独立条目）。本稿 §1 第 4 项要求逐项归类，不得强行凑平。
- 054 设计文件：44,806 B（实测），内容 SHA-256 `1990b6c9…`；§2 表行计数 307（grep `^| [0-9]` 计得）= §1 36 行 + §2 260 行 + §3 11 行，与 P0 核对记录一致。
- 054-REV1 文件：6,642 B（实测），内容 SHA-256 `dce79a59…`；050 执行结果文件：10,748 B（实测），内容 SHA-256 `a1d32248…`。
- Enhancer 报告：110,928 B（实测），内容 SHA-256 `2a8e4746…`。
- HANDOFF §4：命名规则 `results/task-XXX-<英文短名>.md` 确在 §4（第 63 行）；结果文件 `results/task-048-054-p1.md` 符合该格式与既往词干（054 `task-048-054-design.md`、054-REV1 `task-048-054-rev1.md`、050 `task-048-050.md`、054-P0 `task-048-054-p0.md`）。
- 本地 clone 说明：`~/workspace/tanta-clone/bluedhush-exchange/results/` 内暂无 `task-048-054-design.md` / `task-048-050.md` / `task-048-054-rev1.md`（本地 clone 滞后，push-files 不更新本地 HEAD）；本稿核对以上文件均以 `~/workspace/goals/bluedhush/hidden_files/` 下的已验证存档为准（054 设计在 `exchange-results/`，054-P0 与 050 在 `hidden_files/` 根目录），仓库路径引用供 Minis 执行时使用。
- 提醒父侧（HANDOFF 滞后）：本地 HANDOFF 副本最后更新为 2026-12-05 09:52，§1 仍记 054-P0 为「已推待执行」，尚未记录 054-P0 执行结果（46,815 B，SHA d3b24260…）与 GPT 10:16「阶段性通过」裁决及时间勘误要求；054-P1 推送时须随同一推送补记（本稿 §7 已写明）。
- 提醒父侧（GPT 会话）：会话 14 在 10:16 裁决回复末尾已出现「上下文窗口已达上限」提示；本稿送审时若会话 14 已满，须开新会话 15（本稿头已注明）。
