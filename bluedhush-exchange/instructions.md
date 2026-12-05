# 任务 054-P3 — Purify 22 条 splash_ad 剩余证据闭合（只读）

- task_id: 048 · task_revision: 054-P3 · 类型：只读证据闭合（不改代码、不编译、不产包、不新增 hook、不恢复安装器代码、不重扫、不重做映射、不重新验证已闭合候选）
- 前置：054-P2 已阶段性通过（GPT 复审 2026-12-05 12:35，会话 15，五项逐项全过）；本轮承接 P2 §6 与 P2-CORRECTION §5 剩余的两项未闭合工作——6 条 UNKNOWN 重新定位真实 key 消费者关系 + 15 条 PARTIAL 闭合极性/返回值/副作用/orig 调用形态及必要的 `finished:` 回调语义；#2 唯一候选不重分析；不把补证工作并入实施轮；只读、逐条证据闭合，不因 P2 通过而降低候选标准。
- 本任务书须经 GPT 审查至「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。（送审会话：会话 15，https://chatgpt.com/c/6b13762f-abbc-83ec-9c0c-3832f8c9062f；会话 14 已满。）
- 修订：本稿为 REV1（GPT 会话 15 2026-12-05 12:45 裁决「需修改」，六项修改点逐项落实：§7 填入 GPT 审查边界；§1 补入直接消费者/间接门控分级与「未找到」四项诚实收敛条件及范围上限；§2 补入 types 逐条必需、orig 槽静态判定标注规则与 finished: YES 未闭合不得 CLOSED；§3/§5 补入执行完成不自动阶段性通过；其余按裁决接受，无需再另起一轮结构性复审）。GPT 裁决基于任务书要点及父侧核验说明，未逐字审查全文。GPT 复审通过后以本稿推送。

## 0. 前置与基线

1. **只交一个新文件**：结果文件 `results/task-048-054-p3.md`（本轮全部闭合记录）。**推送时序**：结果文件执行完**立即推 GitHub**并报内容 SHA-256（新立规，不得等 GPT 审查）；GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。本轮不产包（只读闭合，无成品包）。
2. **命名核对**：结果文件 `results/task-048-054-p3.md` 已按 HANDOFF §4 与既往轮次核对——HANDOFF §4 格式为 `results/task-XXX-<英文短名>.md`；054 用 `task-048-054-design.md`、054-P0 用 `task-048-054-p0.md`、054-P1 用 `task-048-054-p1.md`、054-P1-CORRECTION 用 `task-048-054-p1-correction.md`、054-P2 用 `task-048-054-p2.md`、054-P2-CORRECTION 用 `task-048-054-p2-correction.md`。本轮取 `task-048-054-p3.md`（task-048-<revision> 词干，与 054-P2 结构一致）；若 GPT 要求加短名或改名，改为指定名，改动须记录。
3. **审计基线**：源码快照 `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`；`HushSettingsRows.inc` SHA-256 `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`；父侧行表 SHA-256 不可直接读取 → UNKNOWN。调查路径：工程源码 `/tmp/r2work/BluedHush`；宿主 7.50.3 脱壳二进制 `/tmp/imgc048/Blued`（161,699,808 B，P0/P1/P2/P2-CORRECTION 实际路径；若路径有变，记录实际路径）；原版 dylib `/root/bluedhush/`（P0/P1/P2/P2-CORRECTION 实际路径为 `/tmp/imgc048/OriginalHush.dylib`，2,993,960 B；若路径有变，记录实际路径）。记录执行时仓库 commit、结果推送 commit 与源码基线 commit（结果推送 commit 与源码基线不同源，须分别记录）。
4. **基线复核（DIRECT，与 054/050/P0/P1/P2/P2-CORRECTION 一致，无新漂移方可继续）**：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / Purify 11 / Nearby 7）；P0 处置勾稽 BLOCKED 11、PLAUSIBLE→UNKNOWN 181、NOT_PLAUSIBLE 68，合计 260；P1 勾稽 133+48=181、22+111=133，候选 0；P2 统计 CLOSED 1 / PARTIAL 15 / UNKNOWN 6，合计 22，候选 1（#2）；P2-CORRECTION 9 条分支栏全部更正（见 §0 第 6 项），P1 正式勘误已记录（见 §0 第 7 项）。漂移先记录、不强行凑平、不改冻结基线。
5. **054-P2 结论逐项（本轮的全部出发点，以原文为准）**：
   - 054-P2 执行结果（`results/task-048-054-p2.md`，7,960 B，81 行，内容 SHA-256 `d4579184e89375ae2eb3e55be9d857b98e61d5871e25175c5d0e67f6e2110317`，blob `beae5150…`，结果引入 commit `e57ae9073` 服务器时间 11:57:01，HANDOFF 更新 commit `aae00bfd7` 11:57:41，父侧补记核验 commit `99c7a928`；执行时仓库 commit `6fee916`）：§0 基线无新漂移，重要发现——P1 的 22 条为“replacement ≤1600B 窗口命中 key”，窗口跨函数边界；按函数边界（LC_FUNCTION_STARTS）重扫后，6 条在其自身函数体内未命中 key 读取（#3/#8/#9/#10/#12/#14），其 P1 命中来自相邻函数；其余 16 条函数内实际读取 key；P1 的“22 条均读 key”应更正为“16 条函数内直读 + 6 条窗口跨函数误读”。§1 22 条逐条核实表（函数边界反汇编，每条含函数长度、函数内读 key 指令、首个条件分支地址/目标、blr 计数、结论；全表见本稿 §1/§2 出发点对照表）。§2 核实方法执行记录——反汇编边界为每条 replacement 至下一个 LC_FUNCTION_STARTS 边界（非 1600B 窗口）；读 key 为函数体内 `adrp+ldr`/`adr`；分支记录读 key 后首个条件分支；数据流链仅 #2 完成（w22←isEnabled 返回 → tbz w22），其余行只到“分支地址/目标”，未完成寄存器—比较—跳转全链，记 PARTIAL；orig 记录 blr 数量，无 blr 不等同“无 orig”（可能 tail-br），未逐条确认，记缺口；统计 CLOSED 1 / PARTIAL 15 / UNKNOWN 6。§3 候选清单——唯一候选 `AppDelegateModel isNeedShowSplashAd`（P0 #5，replacement 0x1364e4）：gating key `purify_splash_ad`（槽 0x2392c8，DIRECT）；消费者点 replacement 0x1364e4，读 key 0x13651c adrp + 0x136524 ldr x2,[x8,#0x2c8]（DIRECT）；数据流 isEnabled 返回 → mov x22,x0（0x136534）→ tbz w22,#0,0x136558（0x136540）；ON 行为 tbz 不跳 → 0x136544 `mov w0,#0` → 0x136554 ret，返回 0（抑制开屏），不调 orig（DIRECT）；OFF 行为 tbz 跳 0x136558 → 0x13655c ldr x2,[0x298d18] → 0x136574 `br x2`，尾调 orig，返回 orig 的 BOOL（DIRECT）；types `B16@0:8`（宿主 `Blued` AppDelegateModel class_ro，B 档 DIRECT）；三要素 + types 全闭合 → CANDIDATE。其余 21 条不列候选。§4 证据台账更新（22 条函数边界长度、函数内读 key 地址、首个分支地址/目标、blr 计数；P1 窗口跨函数误读 6 条的更正；#2 的完整 ON/OFF 链与 types）。§5 边界与冻结确认（只读，未写 replacement、未恢复安装器、未改代码、未编译、未产包、未新增 hook）。§6 未闭合 4 项（15 条 PARTIAL 的极性、返回值/副作用与 orig 调用形态未闭合；6 条函数内未读 key 的消费者关系需在别的函数/helper 重新定位；#2 之外的 types 未逐条确认；11 条 origImp=0 运行时核验未做）——**本轮承接其中第 1、2 项，并把第 3 项（#2 之外的 types）纳入 §2 逐条核对；第 4 项（11 条 origImp=0 运行时核验）不在本轮范围**。
   - **GPT 12:04 事后审查裁决（会话 15，054-P2「需补做，暂不授予阶段性通过」）**：已取得结果保留有效，不重做；唯一阻塞为 9 条 PARTIAL 分支栏地址顺序矛盾 + P1 跨阶段勘误；最小补做清单 3 项由 054-P2-CORRECTION 承接（见 §0 第 6 项）；下一轮 054-P3 承接 6 条 UNKNOWN 重新定位 + 15 条 PARTIAL 闭合，不并入实施轮。
   - **GPT 12:10 补正任务书审查裁决（会话 15，「方案可执行」，六问逐项全过）**：执行边界见 054-P2-CORRECTION 任务书 REV1 §8——「读 key 之后的第一个条件分支」不得自动认定为消费分支；「读 key 未消费」最低证据四项（反汇编至 ret/覆盖全部出口、检查寄存器传播、证明未进入任何条件分支或控制流比较、helper 跟进一层仍无法确认则记 UNKNOWN）与「已排查范围」具体写法；HANDOFF §1 勘误方式与措辞；复审直接交补正结果 + 原始 P2 结果 + HANDOFF §1；时间只写可核验锚点；补正本身不授予阶段性通过。**本轮沿用上述全部执行解释，不得放宽**（其中第 1、2 项为 §1/§2 的证据标准）。
   - **GPT 12:35 复审裁决（会话 15，授予 054-P2「阶段性通过」，五项逐项全过；本轮的直接依据）**：补正结果 + 原始 P2 结果 + HANDOFF §1 提交通过；9 条分支更正通过（原分支日志闸门定性、更正后分支读 key 之后且数据流闭合、ON/OFF 与极性）；分级与统计通过（9 条维持 PARTIAL，1/15/6 仍成立）；P1 勘误通过（措辞/引用/6 条机制地址齐全，P1 通过不撤销，父侧补记 HANDOFF commit `caa8022e` 属正确交付纠偏）；候选/台账/边界/时间通过（#2 仍唯一候选）。**阶段性通过仅表示定点行为核实与最小补正达标，不表示 22 条全部 CLOSED，也不表示 E-C14 全局契约闭合。下一轮 054-P3 范围仍为：6 条 UNKNOWN 重新定位真实 key 消费者关系；15 条 PARTIAL 继续闭合极性、返回值／副作用、orig 调用形态及必要的 `finished:` 回调语义；#2 唯一候选不重分析；不把补证工作并入实施轮。P3 仍应保持只读、逐条证据闭合，不因 P2 阶段性通过而降低候选标准。**
   - **#2 CANDIDATE 成立保留（GPT 12:04、12:35 两次确认）**：三要素与 types 均闭合，候选成立，但只代表该条局部契约闭合，不代表 E-C14 全局闭合。本轮不得重复验证 #2，不得以任何方式改动其结论。
6. **054-P2-CORRECTION 结论逐项（本轮 §2 的出发点，以原文为准）**：
   - 054-P2-CORRECTION 执行结果（`results/task-048-054-p2-correction.md`，24,331 B，175 行，内容 SHA-256 `417f17d8c69394ca05192f0e4dff68a843f9f653e555758aa0026558b6f1bf8c`，blob `559c3f21…`；执行时仓库 commit `03f6596d0e5c7d7fa273c60e5894c841985d763a` 任务书 REV1 推送 2026-12-05T04:15:52Z = 12:15:52 +08:00；本轮为手动接手执行，无定时 watch 窗口；结束时间未核实）：§0 基线无新漂移；关键 key 复核（DIRECT）：槽 `0x2392c8` 位于 `__DATA_CONST,__const`，内容为指向 `__cfstring` 区 `CFSTR "purify_splash_ad"` 的指针；9 条函数各自在本函数体内只有 1 处读取该槽（`adrp x8,#0x239000` + `ldr x2,[x8,#0x2c8]`），并各自只有 1 处 `-isEnabled:` 消息发送；反汇编工具链 `llvm-objdump` + capstone 5.0.7；函数边界取 LC_FUNCTION_STARTS 的下一个起点；桩符号复核（DIRECT）：`0x1d6960 = _objc_msgSend`、`0x1d6930 = _objc_retain`、`0x1d6954 = _objc_retainAutoreleasedReturnValue`、`0x1d6918 = _objc_release`、`0x1d6bac = _objc_retainBlock`。
   - §1 9 条分支栏更正总表（更正后消费分支，本轮 §2 沿用，不得重用原错误分支）：#11 读 0x137ab0 → `cbz w23` 0x137acc → 0x137b14；#13 读 0x137c94 → `cbz w24` 0x137cb0 → 0x137cec；#15 读 0x137f20 → `cbz w26` 0x137f3c → 0x137f68；#16 读 0x138078 → `cbz w25` 0x138094 → 0x1380c0；#17 读 0x1381c8 → `cbz w26` 0x1381e4 → 0x138210；#18 读 0x138320 → `cbz w26` 0x13833c → 0x138368；#19 读 0x13846c → `cbz w25` 0x138488 → 0x1384b4；#20 读 0x1385ac → `cbz w25` 0x1385c8 → 0x1385f4；#21 读 0x1386ec → `cbz w25` 0x138708 → 0x138734。原列分支全部证实为 `HushLogger isEnabledForLevel:3` 日志闸门（返回值进 w8，地址早于读 key），非消费分支。ON 侧不调 orig：#11 仅写日志，#13 不 present，#15–#21 以 BOOL YES 调用 `finished:`（`w1=#1`，YES 语义未运行时核验）；OFF 侧尾调 orig：#11 为 `br x2` 尾调（orig 槽 0x298d70，调用点 0x137b34），其余为 `blr x8`（orig 槽 #13 0x298d88 调用点 0x137d00、#15 0x298d98 调用点 0x137f88、#16 0x298da0 调用点 0x1380dc、#17 0x298da8 调用点 0x138230、#18 0x298db0 调用点 0x138388、#19 0x298db8 调用点 0x1384d0、#20 0x298dc0 调用点 0x138610、#21 0x298dc8 调用点 0x138750），参数原样还原。9 条全部维持 PARTIAL，不升级 CLOSED，未列候选；9 条共性：同一编译模板（入口 retain 参数 → 日志闸门 → `[HushConfig shared]` → `ldr x2,[0x2392c8]` → `-isEnabled:` msgSend → `cbz w<ret>` → ON 侧仅写日志/触发 `finished:`、OFF 侧 `ldr orig 槽` + `blr`）；9 条返回值均为 void（末条为 `b _objc_release` 尾调）。
   - §2 HANDOFF §1 正式勘误（见 §0 第 7 项）。§3 台账更新（9 条更正后证据位置、6 条误读最终状态、#2 候选状态不变、台账更新内容、复审提交材料）。§4 边界（只读，未重扫 619、未重做 133+48、未重验 #2、未做 P3 工作、未解阻 11 条 origImp=0）。§5 未闭合 6 项——**本轮承接其中第 4 项（6 条误读真实消费者未定位）与第 5 项（15 条 PARTIAL 的极性/返回值/副作用；其中 #11/#13/#15–#21 已按 §1 更正，其余行为面缺口按第 1–3 项保留）；第 1 项（9 条 PARTIAL：无运行时核验、orig 槽内容静态判定）属 §2 闭合内容的一部分（静态部分闭合，运行时部分保留）；第 2 项（`finished:` YES 语义推断）属 §2 闭合内容；第 3 项（#11 ON 返回值依赖日志消息返回值）属 §2 闭合内容；第 6 项（E-C14 未闭合、11 条 origImp=0 未做、#2 之外 types 未逐条确认）中 types 部分纳入 §2，E-C14 与 origImp=0 不在本轮**。
7. **P1 正式勘误已记录（GPT 12:04 裁决，P2-CORRECTION §2，HANDOFF §1，父侧补记 commit `caa8022e`；GPT 12:35 复审通过）**：P1「22 条均读 key」更正为「16 条函数内直读 + 6 条 P1 窗口跨函数误读（#3/#8/#9/#10/#12/#14）」；依据 P2 结果（内容 SHA `d4579184…`，引入 commit `e57ae9073`）；6 条误读机制：#12 函数仅 12 B，窗口扫到 #13 读 key 0x137c94；#3 窗口覆盖 #4 读 key 0x1374f8；#8/#9/#10 窗口覆盖 #11 读 key 0x137ab0；#14 窗口覆盖 #15 读 key 0x137f20。原始 P1 文件不改写；P1 阶段性通过（11:35）不撤销，仅该子结论降级；133/181 mapping 与 133+48 勾稽不受影响。父侧 commit `99c7a928` 临时注记的待定状态由本条正式勘误取代，历史保留不改写。**本轮不再重做该勘误**；§1 的 6 条 UNKNOWN 重新定位即该勘误的后续工作（真实消费者关系），不得把勘误本身重议。
8. **终极方案 §4（本轮范围）**：054 Purify 证据闭合——§1 6 条 UNKNOWN 重新定位 + §2 15 条 PARTIAL 闭合；不接线、不恢复安装器代码、不编译、不产包、不重扫、不重做映射、不重新验证 #2。证据来源：054 设计；054-REV1；050；054-P0；054-P1；054-P1-CORRECTION；054-P2；054-P2-CORRECTION；048-IMG-C/D；fkj 起步源码与姐妹工程；Enhancer 抽取报告；原版 dylib。
9. **裁决点 5 的 3 条硬约束（终极方案 §5，GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §1 的 6 行 + §2 的 15 行，以 P2 §1 与 P2-CORRECTION §1 为准）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。

## 1. 6 条 UNKNOWN 重新定位真实 key 消费者关系（P2 §6 第 2 项 + P2-CORRECTION §5 第 4 项）

**P2 的缺项（原文为准）**：P2 §6 第 2 项——6 条函数内未读 key（P1 窗口误读）的消费者关系需在别的函数/helper 重新定位。P2-CORRECTION §3 第 2 项——#3/#8/#9/#10/#12/#14 在 P2 中的 UNKNOWN 结论不变（函数体内未读 key）；其真实消费者关系须在别的函数/helper 重新定位，属 054-P3；CORRECTION 只定性误读机制，未建立新消费者关系。

**出发点对照表（从 P2 结果 §1 与 P2-CORRECTION §2 逐字抄录，逐行核对，6 行齐全）**：

| # | 宿主类 | 方法 | replacement | 函数长度（P2） | P1 窗口命中的读 key | 该读 key 实际所属（P2-CORRECTION §2 对照表） | P2 结论 |
|---|---|---|---|---|---|---|---|
| 3 | BDIndexPageCoversManager | showSplashAd:currentWinAdModel:isColdLaunch:finished: | 0x137398 | 260 B | 0x1374f8 | #4 `assembleSplashContainerView:needRemoveHandler:`（0x13749c） | UNKNOWN（函数内未读 key） |
| 8 | AppDelegateModel | getSplashAdForColdLaunch | 0x13786c | 136 B | 0x137ab0 | #11 `presentBluedSplashImageViewController`（0x137a18） | UNKNOWN（函数内未读 key） |
| 9 | AppDelegateModel | p_getSplashAdvertisementForColdLaunch | 0x1378f4 | 136 B | 0x137ab0 | #11 `presentBluedSplashImageViewController`（0x137a18） | UNKNOWN（函数内未读 key） |
| 10 | AppDelegateModel | removeAllSplashAdViews: | 0x13797c | 156 B | 0x137ab0 | #11 `presentBluedSplashImageViewController`（0x137a18） | UNKNOWN（函数内未读 key） |
| 12 | BDADX_Blued_Splash_Image_ViewController | removeBluedSplashImageViewController | 0x137b58 | 12 B | 0x137c94 | #13 `presentInViewController:`（0x137bec） | UNKNOWN（函数内未读 key） |
| 14 | BDIndexPageCoversManager | showCoverWithType:currentShowAdModel:currentWinAdModel:extroInfo:isColdLaunch:finished: | 0x137d34 | 292 B | 0x137f20 | #15 `showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished:`（0x137e58） | UNKNOWN（函数内未读 key） |

**每行须记录的定位字段（缺字段记 UNKNOWN，不得省略条目，不得把 P1 窗口命中当作已定位）**：

1. **本函数体内确实无读 key（复核）**：沿用 P2 函数边界法（replacement 起至下一个 LC_FUNCTION_STARTS 边界），重扫本函数体内是否读取 key 槽 0x2392c8（`adrp x8,#0x239000` + `ldr x2,[x8,#0x2c8]` 或等价形式）；记录函数起止地址与实际长度。若本次重扫发现本函数体内确有读 key（P2 结论有误），须如实记录该读 key 指令地址与数据流，并重新定级（按 §2 字段处理），不得悄悄改写 P2 结果文件；P2 原文保留，修正以本轮结果文件记录。
2. **真实消费者定位**：从 P1 窗口命中的相邻函数出发（上表「该读 key 实际所属」列），核查该相邻函数的读 key 是否确实被本条 replacement 的控制流消费。须证明以下至少一种调用/控制关系（缺一不可，只写地址相邻不算）：
   - 本条 replacement 直接调用该相邻函数（记录调用点地址、被调函数地址、调用前后参数传递）；
   - 该相邻函数直接调用本条 replacement（记录调用点地址）；
   - 本条与该相邻函数共享同一 helper/调用方，且该 helper/调用方内的 key 读取结果决定本条是否执行（记录 helper/调用方地址、读 key 地址、分支地址/目标、两路走向、数据流证明 key 槽 → msgSend → 分支）。
   记录消费函数地址、读 key 地址、分支地址/目标/两路走向、数据流证明（key 槽 → `-isEnabled:` msgSend → 返回值寄存器 → 条件跳转全链，沿用 #2 的证据深度；仅 key 槽 xref 落在函数内不算分支证据）。
3. **直接消费者与间接门控的区分（必须写明，不得混同）**：若本条自身函数体内无读 key、但其调用链上的另一函数读 key 并以分支决定本条是否执行，记为「间接门控」（记录门控函数、调用点、分支、两路走向）；间接门控**不等于**本条是直接消费者，**不得**仅凭间接门控把本条列为候选（候选判定仍按 P2 §3，三要素 + types 须落在本条自身）。若本条与相邻读 key 函数无任何调用/控制关系（仅地址相邻），记为「无关：P1 窗口误读的命中函数与本条无消费关系」，并说明已排查的调用关系。执行解释（GPT 12:45）：**直接消费者**指本函数自身读取目标 key，且 key 值进入该函数的条件分支、返回值或可确认的副作用数据流。**间接门控**指本条函数自身不读 key，而是调用链上的另一函数读取 key，并据此决定本条函数是否执行；可以记录为「间接门控关系已证实」，但不得记作本条的直接消费者；**最高 PARTIAL，不得列候选**。不能仅凭地址相邻、函数名相似、同一调用窗口或存在调用关系认定 key 消费关系；必须给出 key 读取点、调用/控制关系及分支影响的证据地址。
4. **helper 跟进**：若 key 依赖分支在 helper 内，允许跟进 helper 一层并按 GPT 11:44 共引规则注明四项（helper 地址及本次跟进层级、各 replacement 到 helper 的调用点、helper 内实际读 key/分支及行为的地址、哪些行共享该 helper 分析）；若行为依赖第二层以上 helper、动态派发或无法静态闭合的路径，停止扩展并记 UNKNOWN，不得无限追踪。
5. **找不到则保持 UNKNOWN**：沿调用链/helper 一层排查后仍未找到真实消费者，明确记「**在本轮已检查范围内未找到真实消费者**」，并注明已排查范围（本函数起止地址与实际长度、排查的调用方/helper 地址及跟进层级、未能覆盖的路径或动态调用），沿用 GPT 12:10「读 key 未消费」四项最低证据的写法（反汇编至 ret/覆盖全部出口、检查寄存器传播、证明未进入任何条件分支或控制流比较、helper 内仍无法确认则记 UNKNOWN），不得只写「已检查完整函数」。执行解释（GPT 12:45）：可记「未找到」的诚实收敛条件为四项——① 已按 LC_FUNCTION_STARTS 确认原函数体边界，并复核本函数内确无目标 key 读取；② 已检查本函数的相关直接调用关系及规定范围内的一层 helper；③ 在已检查范围内未发现可证明的直接消费关系；④ 未解决的动态派发、函数指针或跨层调用路径逐项列明。满足以上条件后方可记录，保持 UNKNOWN；**不得写成「全局不存在消费者」**。跟进范围上限为本函数 + 一层 helper，不扩展为无限调用链；若一层 helper 又调用另一层才可能消费 key，记录为未闭合路径，保持 UNKNOWN，不得为了追到结果而自行扩层。**不得凭地址相邻认定消费关系，不得为凑定位数量降低标准，不得自动列候选。**
6. **分级更新**：每行重新定级——CLOSED（真实消费者已定位且 ON 与 OFF 两分支行为均已确定、每项均有证据位置、types 已闭合；须同时满足 §2 的 CLOSED 门槛）；PARTIAL（消费者已定位但行为未全闭合，或仅定位到间接门控）；UNKNOWN（未找到真实消费者，或分支目标无法解析，或极性无法判定）。**间接门控最高只到 PARTIAL，不得升 CLOSED、不得列候选。**

**方法边界**：只做这 6 行的重新定位。反汇编边界沿用 P2 §2（每条 replacement 从其地址起至下一个 LC_FUNCTION_STARTS 边界，记录函数实际长度；P2 的 ≤1600B 只是扫描窗口，不是函数边界）。**禁止**：不要求重做其他 16 条（#1/#2/#4/#5/#6/#7/#11/#13/#15/#16/#17/#18/#19/#20/#21/#22），#2 已闭合不得重复分析；不得把 P1 窗口命中（相邻函数的读 key 地址）直接写成本条的消费者证据；不得把 6 条 UNKNOWN 全部「定位成功」作为本轮目标（找不到就如实记 UNKNOWN）。

**证据标准（沿用 P2 §2、GPT 11:44 与 GPT 12:10，不得放宽）**：消费函数地址 + 读 key 指令地址 + 消费分支指令地址与目标 + orig 调用点地址或缺席说明 + 返回值为每条的必需证据位置；key 槽 xref 落点仅为辅助证据，单独计数不算；fkj / Enhancer 交叉证据只作检索线索，不得直接当作 BluedHush 原版的消费关系。

## 2. 15 条 PARTIAL 闭合（P2 §6 第 1 项 + P2-CORRECTION §5 第 1、2、3、5 项）

**P2 的缺项（原文为准）**：P2 §6 第 1 项——15 条 PARTIAL 的极性、返回值/副作用与 orig 调用形态（blr vs tail-br）未闭合。P2 §2——数据流链仅 #2 完成，其余行只到“分支地址/目标”，未完成寄存器—比较—跳转全链，记 PARTIAL；orig 记录 blr 数量，无 blr 不等同“无 orig”（可能 tail-br），未逐条确认，记缺口。P2-CORRECTION §5——第 1 项：9 条维持 PARTIAL（无运行时核验、orig 槽内容静态判定）；第 2 项：`finished:` YES 语义为静态推断；第 3 项：#11 的 ON 返回值依赖 HushLogger 日志消息返回值；第 5 项：#1/#4/#5/#6/#7/#22 本轮未重做。

**出发点对照表（从 P2 结果 §1 与 P2-CORRECTION §1 逐字抄录，逐行核对，15 行齐全；#11/#13/#15–#21 用补正结果更正后的分支，不得用 P2 原错误分支）**：

| # | 宿主类 | 方法 | replacement | 函数长度 | 读 key 指令 | 当前分支（P2 或更正后） | orig 调用形态（P2 §1 + CORRECTION §1） | 当前缺口 |
|---|---|---|---|---|---|---|---|---|
| 1 | AppDelegateModel | showSplashAd: | 0x13637c | 360 B | 0x1363c8 | 0x136408 cbz → 0x136470（P2 §1） | 未见 blr（可能 tail-br/无 orig） | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |
| 4 | BDADXBaseSplashAdManager | assembleSplashContainerView:needRemoveHandler: | 0x13749c | 292 B | 0x1374f8 | 0x137514 cbz → 0x137558（P2 §1） | blr 1 处 | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |
| 5 | BDGDTSplashAdManager | showGDTSplash | 0x1375c0 | 228 B | 0x137600 | 0x13761c cbz → 0x137668（P2 §1） | 未见 blr（可能 tail-br/无 orig） | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |
| 6 | BDKSSplashAdManager | showKSSplash | 0x1376a4 | 228 B | 0x1376e4 | 0x137700 cbz → 0x13774c（P2 §1） | 未见 blr（可能 tail-br/无 orig） | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |
| 7 | BDPangleSplashAdManager | showPangleSplash | 0x137788 | 228 B | 0x1377c8 | 0x1377e4 cbz → 0x137830（P2 §1） | 未见 blr（可能 tail-br/无 orig） | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |
| 11 | BDADX_Blued_Splash_Image_ViewController | presentBluedSplashImageViewController | 0x137a18 | 320 B | 0x137ab0 | 0x137acc `cbz w23` → 0x137b14（CORRECTION 更正后） | OFF 侧 `br x2` 尾调（orig 槽 0x298d70，调用点 0x137b34）；ON 侧仅写日志 | orig 槽内容静态判定；ON 返回值依赖日志消息返回值；无运行时核验 |
| 13 | BDSplashImageAdViewController | presentInViewController: | 0x137bec | 328 B | 0x137c94 | 0x137cb0 `cbz w24` → 0x137cec（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298d88，调用点 0x137d00）；ON 侧不 present，仅日志 | orig 槽内容静态判定；无运行时核验 |
| 15 | BDIndexPageCoversManager | showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished: | 0x137e58 | 356 B | 0x137f20 | 0x137f3c `cbz w26` → 0x137f68（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298d98，调用点 0x137f88）；ON 侧 `finished:` YES（`w1=#1` 0x137f54，`blr x8` 0x137f58） | orig 槽内容静态判定；`finished:` YES 语义为静态推断；无运行时核验 |
| 16 | BDIndexPageCoversManager | showSplashAd_Normal:isColdLaunch:finished: | 0x137fbc | 332 B | 0x138078 | 0x138094 `cbz w25` → 0x1380c0（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298da0，调用点 0x1380dc）；ON 侧 `finished:` YES（`w1=#1` 0x1380ac，`blr x8` 0x1380b0） | 同 #15 |
| 17 | BDIndexPageCoversManager | p_showBluedImageSplash:currentWinAdModel:isColdLaunch:finished: | 0x138108 | 344 B | 0x1381c8 | 0x1381e4 `cbz w26` → 0x138210（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298da8，调用点 0x138230）；ON 侧 `finished:` YES（`w1=#1` 0x1381fc，`blr x8` 0x138200） | 同 #15 |
| 18 | BDIndexPageCoversManager | p_showBluedVideoSplash:currentWinAdModel:isColdLaunch:finished: | 0x138260 | 344 B | 0x138320 | 0x13833c `cbz w26` → 0x138368（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298db0，调用点 0x138388）；ON 侧 `finished:` YES（`w1=#1` 0x138354，`blr x8` 0x138358） | 同 #15 |
| 19 | BDIndexPageCoversManager | p_showPangleSplash:isColdLaunch:finished: | 0x1383b8 | 320 B | 0x13846c | 0x138488 `cbz w25` → 0x1384b4（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298db8，调用点 0x1384d0）；ON 侧 `finished:` YES（`w1=#1` 0x1384a0，`blr x8` 0x1384a4） | 同 #15 |
| 20 | BDIndexPageCoversManager | p_showKSSplash:isColdLaunch:finished: | 0x1384f8 | 320 B | 0x1385ac | 0x1385c8 `cbz w25` → 0x1385f4（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298dc0，调用点 0x138610）；ON 侧 `finished:` YES（`w1=#1` 0x1385e0，`blr x8` 0x1385e4） | 同 #15 |
| 21 | BDIndexPageCoversManager | p_showGDTSplash:isColdLaunch:finished: | 0x138638 | 320 B | 0x1386ec | 0x138708 `cbz w25` → 0x138734（CORRECTION 更正后） | OFF 侧 `blr x8`（orig 槽 0x298dc8，调用点 0x138750）；ON 侧 `finished:` YES（`w1=#1` 0x138720，`blr x8` 0x138724） | 同 #15 |
| 22 | BDColdLaunchLoadingView | shouldShowColdLaunchLoadingForIdentifier: | 0x138920 | 376 B | 0x138974 | 0x138990 cbz → 0x138a10（P2 §1） | blr 1 处 | 数据流未闭合；极性/返回值/副作用/orig 形态未闭合 |

**每行须记录的闭合字段（缺字段记 PARTIAL/UNKNOWN，不得省略条目，不得把 P2 的分支地址/目标原样复述当作闭合）**：

1. **数据流闭合**：读 key → `-isEnabled:` msgSend → 返回值寄存器 → 比较指令 → 条件跳转，全链逐项记录（地址、寄存器、指令）；以 #2 为范本（读 0x13651c adrp + 0x136524 ldr → mov x22,x0 0x136534 → tbz w22,#0,0x136558 0x136540）。仅地址相邻（读 key 后紧接条件跳转）但未证明条件依赖 key 值时，记 PARTIAL 或 UNKNOWN 并注明数据流缺口，不得升 CLOSED（沿用 GPT 12:10 第 1 问执行解释）。
2. **ON/OFF 两路行为**：ON 分支与 OFF 分支各自是否调 orig（调则记录 orig 调用点地址与调用形态 `blr` 还是 `br` 尾调；不调则记录提前 return 地址与返回值）、参数是否改写（orig 调用前 x0–x5 是否还原为入口保存值）、副作用（移除视图、清理、回调 `finished:` 是否触发及触发值）。能确定的写清，不能确定的记 PARTIAL 并写缺口，不得猜。**无 blr 不等同“无 orig”**：须逐条确认是 tail-br（记录 `br` 地址与 orig 槽地址）还是确实无 orig 调用（记录函数内全部出口至 ret，沿用 GPT 12:10「读 key 未消费」四项最低证据的写法）。
3. **极性判定**：哪一分支对应 ON、哪一分支对应 OFF，须从分支结构 + key 读取语义判定（沿用 CORRECTION §1 第 4 项：唯一不调 orig 的一侧为过滤分支）；注册默认值 0 只是辅助上下文，不得单独作为极性依据；极性无法判定 → 整条记 UNKNOWN（不得按方法名猜 ON 分支）。
4. **types（P2 §6 第 3 项，逐条核对）**：每条 replacement 对应宿主方法的 types 须逐条从宿主 `Blued` class_ro 核对（B 档 DIRECT），记录 types 字符串与来源（类名 + class_ro 位置）；无法确认 → types UNKNOWN，不得默认 `void(id,SEL,id)` 模板，不得写 SDK 签名当作目标方法 ABI（沿用 050 裁决：SDK 签名只记 CORROBORATED，目标 ABI 另记）。**types 未闭合的条目不得升 CLOSED**（沿用 P2 §3 三要素 + types 判定）。执行解释（GPT 12:45）：types 是逐条必需项；沿用 P2 §3 的三要素并加上 types，不能因为其他三项充分而跳过。
5. **orig 槽**：记录 orig 保存槽地址与静态判定依据（槽在本函数内仅用于该次 orig 调用、与相邻条目 orig 槽地址连续等）；`__bss` 无文件内容、运行时写入的，须明记「运行时内容未核验」；不得把静态结构判定写成已核验 orig IMP。执行解释（GPT 12:45）：orig 槽仅静态判定时，可以作为静态闭合证据，不要求一律做运行时核验，但须明确标注「静态判定，未运行时核验」；前提是槽位身份、调用路径及行为都已静态确认；若只是猜测槽位、origImp 未知或调用形态不清，不能升 CLOSED。
6. **`finished:` 回调语义（#15–#21 必做）**：ON 路径以 BOOL YES 调用 `finished:`（`w1=#1`）的语义——该 YES 表示「已完成/已结束」还是「已展示」，须以下证据之一闭合：运行时观测（YES 传入后调用方的后续行为）、调用方对 YES 的处理（宿主侧 `finished:` 消费点的分支）、或宿主方法签名/文档层面的语义；三者均无时明确标注「静态推断，未运行时核验」，不得写死。OFF 路径不调用 `finished:`（由 orig 负责）须逐条确认。#11/#13 无 `finished:` 回调，须明记。执行解释（GPT 12:45）：不能仅凭 finished: 标签或 YES 常量推断「已完成」或「已展示」。运行时观测不是唯一可接受方式；若静态调用方数据流完整、YES 的语义及后续行为均可确定，也可闭合。**finished: YES 语义尚未闭合的 #15–#21，不得升 CLOSED，维持 PARTIAL**；若只是依据命名、惯例或局部代码作推断，必须标为「静态推断」，最高 PARTIAL，不得 CLOSED。
7. **分级更新**：每行重新定级——CLOSED（ON 与 OFF 两分支行为均已确定、每项均有证据位置、types 已闭合；须同时满足第 1–6 项）；PARTIAL（仅一分支已确定，或分支已定位但返回值/副作用/types 未确定）；UNKNOWN（两分支均未确定，或分支目标无法解析，或极性无法判定）。**不得把 PARTIAL 升级为 CLOSED 除非满足全部条件；不得为凑候选数量降低标准；不得把闭合后的条目自动列为候选**（候选判定仍按 P2 §3，三要素 + types 全闭合才列候选；除 #2 外新增候选须逐条列出三要素 + types 证据）。

**方法边界**：只做这 15 行的定点闭合。#11/#13/#15–#21 沿用补正结果的更正后分支（上表「当前分支」列，逐字引用 CORRECTION §1 总表），不得重用 P2 原错误分支（#11 0x137a58、#13 0x137c3c、#15 0x137ec4、#16 0x13801c、#17 0x138170、#18 0x1382c8、#19 0x138414、#20 0x138554、#21 0x138694 均为日志闸门，已定性为非消费分支）。#1/#4/#5/#6/#7/#22 的 P2 分支地址均在读 key 之后（#1 读 0x1363c8/分支 0x136408、#4 读 0x1374f8/分支 0x137514、#5 读 0x137600/分支 0x13761c、#6 读 0x1376e4/分支 0x137700、#7 读 0x1377c8/分支 0x1377e4、#22 读 0x138974/分支 0x138990），无顺序矛盾，但数据流全链仍未闭合，本轮须补到 #2 的证据深度。若 replacement 尾调用共享 helper 且 key 依赖分支在 helper 内，允许跟进 helper 一层并按 GPT 11:44 共引规则注明四项；若行为依赖第二层以上 helper、动态派发或无法静态闭合的路径，停止扩展并记 PARTIAL 或 UNKNOWN，不得无限追踪。**禁止**：不要求重做其他 7 条（#2/#3/#8/#9/#10/#12/#14），#2 已闭合不得重复分析，6 条 UNKNOWN 的重新定位属 §1；不要求本轮把 22 条全部升 CLOSED；不做实施轮工作；不解阻 11 条 origImp=0（运行时核验不在本轮范围）。

## 3. 交付

- **只交一个新文件**：结果文件 `results/task-048-054-p3.md`。内容：§0 基线复核与漂移；§1 6 条 UNKNOWN 重新定位表（每行含 §1 要求的 6 项字段 + 直接消费者/间接门控/无关的定性 + 已排查范围）；§2 15 条 PARTIAL 闭合表（每行含 §2 要求的 7 项字段 + 分级更新）；§3 候选清单更新（#2 状态 + 本轮新增候选逐条三要素 + types，未新增则明记 0 新增）；§4 证据台账更新（6 条定位证据位置、15 条闭合后证据位置、types 逐条核对结果、统计更新）；§5 边界与冻结确认；§6 未闭合项清单。执行完立即推 GitHub，并报告文件内容 SHA-256（**内容 SHA-256，不是 git blob SHA**；核对以内容 SHA 为准）。
- 不得改写 054 / 054-REV1 / 050 / 054-P0 / 054-P1 / 054-P1-CORRECTION / 054-P2 / 054-P2-CORRECTION 结果文件，不得新建其他结果文件。
- HANDOFF 更新：本轮推送须随同一推送更新 `bluedhush-exchange/HANDOFF.md` 第 1 节（当前任务改为 054-P3，记录本轮闭合结果与 GPT 裁决；同时补记 054-P2 阶段性通过结论）。HANDOFF 是唯一接手档案，每做完一次任务就更新。**注意**：CORRECTION 轮与 P2 轮 Minis 均已按任务书 §4 自行在结果提交 commit（`169594ea`、`e57ae9073`/`aae00bfd7`）中更新了 HANDOFF §1，但 P2-CORRECTION 轮 Minis 未自行更新 HANDOFF §1（结果 §2 称已补记、线上未见，父侧以 commit `caa8022e` 补记）——**推送 HANDOFF 前必须先读线上最新版再改，不得用本地旧副本直接覆盖；若 Minis 已自行更新，先核对线上版本再补记，不得重复写同一条**。
- **本轮是否授予阶段性通过由 GPT 事后审查裁决**：不得在结果文件中提前写「054-P3 阶段性通过」；复审材料为本轮结果 + P2 结果 + P2-CORRECTION 结果 + HANDOFF §1（见 §6 第 5 问），不另立汇总文件。执行解释（GPT 12:45）：P3 执行完成只代表证据闭合并提交材料，不自动授予阶段性通过；执行结束后按第 5 问规定的材料和范围进行独立复审，再裁决是否授予。

## 4. 红线

- 只读证据闭合：不写 replacement、不恢复安装器代码（只读恢复映射 ≠ 恢复安装器代码）、不改 `Tweak.x`、不改代码、不编译、不产包。
- 不重扫 P1 的 619 个调用点；不重复已经完成的 133+48 勾稽；不重新验证 #2（已闭合候选，不得重复分析）；不要求本轮把 22 条全部升 CLOSED；不做实施轮工作（未闭合行为契约的条目不得进入实施候选；实施轮不应承担补证工作）。
- 不改 P2/P2-CORRECTION 技术结论（函数边界纠正、6 条窗口误读解释、#2 候选链、9 条更正后分支、P1 正式勘误、统计 1/15/6、只读边界与时间记录均保留有效；本轮只更新 §1/§2 的 21 条状态，不重议已闭合部分）；不改 P1 技术结论（133/181 映射、133+48 勾稽、111 条未命中、35 个 key 未发现 hook 级读取均保留有效，仅「22 条均读 key」子结论已按 §0 第 7 项勘误降级，不重议）。
- 不绕授权门禁；不碰 HushLicense（049 的 6 门禁开关与本轮无关，`purify_splash_ad` 非门禁）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；不为未归属 key 新建开关行；不改产品面板代码。
- 不碰 050 / 056 / 055 / 052 / 053 / 057 / 058 及 051（一次一个任务；SVGA 属 054 实施轮另行处理，本轮不碰；`is_open_pic_ban_save` 与保存闸门属 -47 冻结，本轮不碰）。
- AntiRecall 三文件零改动（-47 冻结）；不为核验新增 hook 或改动冻结模块。
- 原版 dylib 与老师材料（fkj / Enhancer / FakeGPS / FakeTools / eric deb / 注入包 / Surge 脚本）绝不推公开仓库；只读核查，不安装、不运行、不改动。
- 不新增 hook（超出 048-C 605 清单的 hook 须单独授权）。
- 不解阻 11 条 origImp=0（运行时核验不在本轮范围）；不把本轮分支闭合当作 orig IMP 解阻；#2 之外的条目即使行为闭合，也须按 P2 §3（types 必需）重新判定候选，不得自动列为候选。
- 不把 key 槽 xref 直接等同于 hook 消费者；不把「读了 key」等同于「开关生效」；不把间接门控等同于直接消费者；不把 PARTIAL 升级为 CLOSED 除非满足 §2 全部条件；不得把本轮闭合包装成 054-P3 阶段性通过（阶段性通过须另行复审，见 §3）。
- 结果文件执行完立即推 GitHub 并报内容 SHA-256（不得等 GPT 审查）。

## 5. 停止规则与验收

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某条真实消费者无法定位或分支目标无法解析 → 该条记 UNKNOWN / PARTIAL（按 §1/§2 分级），不得猜行为、不得凭空编实现（其余条目继续闭合）。
3. 某条的极性无法判定 → 整条记 UNKNOWN，不得按方法名猜 ON 分支。
4. 某条 key 值在读 key 之后未进入任何分支 → 明确记「读 key 未消费」并注明已排查范围（沿用 GPT 12:10 四项最低证据），不得为凑分支而把无关分支记为消费分支。
5. 某条 types 无法从宿主 class_ro 确认 → types 记 UNKNOWN，该条不得升 CLOSED，不得写默认模板 types。
6. `finished:` YES 语义无运行时证据且无调用方处理证据 → 明确标注「静态推断，未运行时核验」，不得写死为「已完成」或「已展示」。
7. 闭合需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
8. 闭合需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
9. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
10. 需要为核验新增 hook 或改动冻结模块 → 停下并报告，不得擅自做。
11. 需要改写 P1/P2/P2-CORRECTION 原始结果文件 → 停下并报告（更新只以本轮结果文件 + HANDOFF §1 方式记录，不得原地重写）。

**验收（GPT 审查标准）**：

1. §1 6 条 UNKNOWN 重新定位表已交付（#3/#8/#9/#10/#12/#14 六行齐全，每行含 §1 要求的 6 项字段；直接消费者/间接门控/无关的定性已写明；未找到的已注明已排查范围，未省略条目）。
2. §2 15 条 PARTIAL 闭合表已交付（#1/#4/#5/#6/#7/#11/#13/#15/#16/#17/#18/#19/#20/#21/#22 十五行齐全，每行含 §2 要求的 7 项字段；#11/#13/#15–#21 用补正结果更正后分支，未重用原错误分支；types 逐条核对结果已记录；不能确认的记 PARTIAL/UNKNOWN 并说明阻塞点，未省略条目）。
3. §3 候选清单更新已记录（#2 状态不变；本轮新增候选逐条三要素 + types，未新增则明记 0 新增；未把间接门控列为候选）。
4. §4 证据台账更新已记录（6 条定位证据位置、15 条闭合后证据位置、types 逐条核对结果、统计更新：CLOSED/PARTIAL/UNKNOWN 重新验算，合计 22）；未分析项保持 UNKNOWN；未重扫 619 调用点、未重做 133+48 勾稽、未重新验证 #2、未做实施轮工作。
5. 本轮结果文件未把闭合包装成 054-P3 阶段性通过（阶段性通过须另行复审，见 §3）。执行解释（GPT 12:45）：P3 执行本身只完成证据闭合并提交材料，不自动授予阶段性通过；执行结束后按 §6 第 5 问的材料与范围独立复审，再裁决是否授予。
6. **时间记录**：结果文件头只写可核验的时间锚点（执行时仓库 commit、结果引入 commit 时间、watch 首次发现窗口）；不得写入无法核验的自记结束时间；结束时间无独立记录时写「结束时间未核实」；P0/P1/CORRECTION/P2/P2-CORRECTION 的时间勘误结论已沿用，不重复勘误。执行解释（GPT 12:10）：不要求保留未经核验的 Minis 自记起止时间；若保留自记时间，必须明确标注「执行者自记，未独立核验」，不得作为正式时间事实。

## 6. 本轮不裁定事项与待 GPT 裁决的问题清单

**本轮不裁定事项**：

- E-C14 全局闭合（只闭合 21 条定点证据，不拼接全局契约）。
- SVGA 契约选择（条件版 vs 无条件版）：属 054 实施轮，本轮不选方案。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §1 的 6 条 + §2 的 15 条，不以 605 为分母。
- E-C05/P3 与 purify_master 三选一（改子项 / 仅 UI / 仅 gate）：054-REV1 已定为未闭合/P3，本轮不重议、不选 gating 方案；23 项清单差 1 未定位，不重议。
- 11 条 origImp=0 的运行时 IMP 核验：本轮为静态核实，暂不优先；待某条确实成为候选前置条件，再单独审查是否允许运行时核验（GPT 10:16 路线）。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。
- Gallery E-C14（20 条 gating key 与 ON 契约）：050 已封存，本轮不补；superclass=0 复核已在 P0 静态闭合，本轮不重做。
- 054 实施轮（SVGA 接线、Purify 36 开关接线、安装器恢复）：本轮只做证据闭合，不接线、不恢复安装器、不编译、不产包；实施轮任务书另立，须 GPT 另行审查。
- #117 PARTIAL 溯源 standing note（GPT 11:35）：后续若要引用 #117 的 PARTIAL 作为更强结论，应保留可直接复核的调用点与 replacement 对应关系；本轮 21 条闭合全部出自已交付的 P2/P2-CORRECTION 文件，无此缺口。

**待 GPT 裁决的问题清单（本稿送审时一并提交；获批的执行边界按 054-REV1 §6 / 050 REV1 §13 / 054-P0 REV1 §13 / 054-P1 REV1 §12 / 054-P1-CORRECTION REV1 §9 / 054-P2 REV1 §8 / 054-P2-CORRECTION REV1 §8 写法补入本任务书 §7 并以 REV1 推送）**：

1. §1 的 6 条 UNKNOWN 定位证据标准是否足够？「间接门控」（本条调用链上的另一函数读 key 并以分支决定本条是否执行）是否算「找到真实消费者」，还是只有本条自身函数体内读 key 才算直接消费者？什么证据下可记「未找到真实消费者」并保持 UNKNOWN（诚实收敛条件）？相邻函数不是消费者的情况下，沿调用链/helper 跟进几层为限？
2. §2 的 15 条 PARTIAL 的 CLOSED 升级门槛是否正确？types 是否逐条必需（沿用 P2 §3 三要素 + types）？orig 槽内容仅静态判定、无运行时核验时，能否升 CLOSED？`finished:` YES 语义未运行时核验时，#15–#21 能否升 CLOSED，还是须维持 PARTIAL？
3. `finished:` YES 语义的判定标准：什么证据可闭合该 YES 表示「已完成/已结束」还是「已展示」（运行时观测、调用方对 YES 的处理、宿主方法签名/文档语义三者是否充分）？静态推断的上限是什么，是否允许在标注「静态推断」的前提下升 CLOSED？
4. helper 跟进层数：本轮沿用一层（GPT 11:44 共引规则）是否足够，还是 6 条 UNKNOWN 的调用链定位允许跟进两层？动态派发或无法静态闭合的路径如何收敛（记 UNKNOWN 的条件）？
5. 本轮完成后阶段性通过复审的提交方式：是否直接以本轮 P3 结果 + 原始 P2 结果 + P2-CORRECTION 结果 + HANDOFF §1 一并提交复审，还是 GPT 要求另立汇总文件？复审是否只复核 §1 的 6 条定位 + §2 的 15 条闭合 + 候选/台账/边界/时间记录，不重审 P2/P2-CORRECTION 已保留的其他结论（函数边界纠正、6 条误读机制、9 条更正后分支、#2 候选、P1 勘误）？完成本轮闭合后是否即可授予 054-P3「阶段性通过」（还是须 22 条全部 CLOSED 才授予）？
6. 本轮本身是否不授予阶段性通过（按 P1-CORRECTION 10:58 与 P2-CORRECTION 12:10 裁决的先例：本轮只完成证据闭合并提交，之后再按第 5 问的材料与范围进行阶段性通过复审）？还是 GPT 认为本轮闭合可直接与 054-P3 阶段性通过合并裁决？

## 7. GPT 审查边界（2026-12-05 12:45，会话 15「需修改」，六项修改点已落实，无需再另起一轮结构性复审，REV1 已落实）

本次裁决基于父侧提交的任务书要点及核验说明，GPT 未逐字审查 52,795 B / 204 行全文；总体方向、只读边界、对象范围和交付方式符合 12:35 的 P2 阶段性通过裁决；无需重写任务书，也无需改变 §0–§8 结构；批准的是任务书的范围、方法与边界，不预授权 hook 接线实施；P3 结果须另行事后审查，阶段性通过另行复审。

1. §1 6 条 UNKNOWN 真实消费者定位标准：定位标准基本足够，但必须明确区分直接消费者、间接门控和未找到。直接消费者：本函数自身读取目标 key，且 key 值进入该函数的条件分支、返回值或可确认的副作用数据流。间接门控：本条函数自身不读 key，而是调用链上的另一函数读取 key，并据此决定本条函数是否执行；可以记录为「间接门控关系已证实」，但不得记作本条的直接消费者；最高 PARTIAL，不得列候选。不能仅凭地址相邻、函数名相似、同一调用窗口或存在调用关系认定 key 消费关系；必须给出 key 读取点、调用/控制关系及分支影响的证据地址。「未找到真实消费者」的诚实收敛条件：已按 LC_FUNCTION_STARTS 确认原函数体边界并复核本函数内确无目标 key 读取；已检查本函数的相关直接调用关系及规定范围内的一层 helper；在已检查范围内未发现可证明的直接消费关系；未解决的动态派发、函数指针或跨层调用路径逐项列明。满足以上条件后，可以记录「在本轮已检查范围内未找到真实消费者」，保持 UNKNOWN；不得写成「全局不存在消费者」。跟进范围：本函数 + 一层 helper，不扩展为无限调用链；若一层 helper 又调用另一层才可能消费 key，记录为未闭合路径，保持 UNKNOWN；不得为了追到结果而自行扩层（已补入 §1）。
2. §2 15 条 PARTIAL CLOSED 门槛：CLOSED 门槛正确，但必须补充：静态 orig 槽判定与运行时核验是两种不同证据。CLOSED 必须同时满足：key 读取、数据流、条件分支及相关副作用完整闭合；ON/OFF 两路行为均确定且各项均有证据地址；极性确定；宿主 class_ro 的 types 逐条核对，不能用同类方法或相邻 hook 的类型替代；orig 槽身份、调用形态及参数/返回路径有足够静态证据；finished: 的 YES 语义已闭合，或该条不存在此项语义问题。types 是逐条必需项；沿用 P2 §3 的三要素并加上 types，不能因为其他三项充分而跳过。orig 槽仅静态判定时，可以作为静态闭合证据，不要求一律做运行时核验，但须明确标注「静态判定，未运行时核验」；前提是槽位身份、调用路径及行为都已静态确认；若只是猜测槽位、origImp 未知或调用形态不清，不能升 CLOSED。对于 finished: YES 语义尚未闭合的 #15–#21，不得升 CLOSED，维持 PARTIAL（已补入 §2）。
3. finished: YES 语义闭合标准：不能仅凭 finished: 标签或 YES 常量推断「已完成」或「已展示」。应区分：运行时观测（观察到 YES 被传入，并确认调用方实际如何处理）；调用方处理证据（静态追踪调用方对 YES/NO 的分支、状态更新及后续行为）；宿主签名/文档语义（可作为辅助证据，但单独通常不足以证明 YES 的业务含义）。其中，运行时观测不是唯一可接受方式；若静态调用方数据流完整、YES 的语义及后续行为均可确定，也可闭合。但如果只是依据命名、惯例或局部代码作推断，必须标为「静态推断」，最高 PARTIAL，不得 CLOSED。因此，#15–#21 只有在 YES 的实际语义有充分证据闭合后，才可升级 CLOSED；若静态证据仍不能排除「完成」与「展示」等不同含义，保持 PARTIAL（已补入 §2）。
4. helper 跟进层数与动态派发：本轮沿用一层 helper 的规则，足够且应保持。对 6 条 UNKNOWN：允许从目标函数追踪到一层直接 helper；必须证明调用/控制关系，不以地址相邻代替；若一层 helper 内仍存在未解析的动态派发、函数指针或进一步 helper，记录具体 unresolved path；不得擅自扩展到第二层、第三层；无法在限定范围内闭合时，保持 UNKNOWN，并注明已排查范围。动态派发若可由静态证据唯一解析，可按实际目标继续在既定一层范围内核验；若目标不唯一或无法解析，不得猜测（已补入 §1）。
5. P3 完成后的复审材料与范围：同意采用以下材料直接复审，不另立汇总文件：本轮 P3 结果；原始 P2 结果；P2-CORRECTION 结果；HANDOFF §1。复审范围限定为：§1 的 6 条 UNKNOWN 定位结果；§2 的 15 条 PARTIAL 闭合结果；候选、台账、边界和时间记录；P3 新证据是否影响既有结论。不重审 P2/P2-CORRECTION 已保留且未被新证据推翻的其他结论，包括函数边界纠正、6 条误读机制、9 条更正后分支、#2 候选及 P1 勘误。不要求 22 条全部 CLOSED 才能授予 P3 阶段性通过；阶段性通过的标准是本轮范围内证据工作按任务书完成、分级诚实、无越界且交付完整；仍为 PARTIAL/UNKNOWN 的条目可以保留，但不得包装为已闭合或候选。
6. P3 执行与阶段性通过是否合并：不同意合并。P3 执行本身只完成证据闭合并提交材料，不自动授予阶段性通过；执行结束后，按第 5 问规定的材料和范围进行独立复审，再裁决是否授予 054-P3「阶段性通过」。这与 P1-CORRECTION、P2-CORRECTION 的先例一致，也能避免执行报告自行宣告通过（已补入 §3/§5）。

执行约束确认（须保持原样）：本轮只做 6 条 UNKNOWN 重新定位 + 15 条 PARTIAL 闭合；只读；不重扫 619、不重做 133+48、不重验 #2、不做实施轮、不解阻 11 条 origImp=0、不碰 License/R1/-47、不新增 hook、不编译、不产包。

## 8. 修订行

- 修订：本稿为 REV1（GPT 会话 15 2026-12-05 12:45 裁决「需修改」，六项修改点逐项落实：§7 填入 GPT 审查边界；§1 补入直接消费者/间接门控分级与「未找到」四项诚实收敛条件及范围上限；§2 补入 types 逐条必需、orig 槽静态判定标注规则与 finished: YES 未闭合不得 CLOSED；§3/§5 补入执行完成不自动阶段性通过；其余按裁决接受，无需再另起一轮结构性复审）。GPT 裁决基于任务书要点及父侧核验说明，未逐字审查全文。GPT 复审通过后以本稿推送。

## 附录：材料位置

- 终极方案：`~/workspace/goals/bluedhush/files/BluedHush-终极方案-2026-12-05.md`（§4 = 054 Purify；§5 裁决点 1/4/5；§6 终极验收 GPT 修订）。
- 054-P2 执行结果：`results/task-048-054-p2.md`（7,960 B，81 行，内容 SHA-256 `d4579184e89375ae2eb3e55be9d857b98e61d5871e25175c5d0e67f6e2110317`，blob `beae5150…`，结果引入 commit `e57ae9073` 11:57:01，HANDOFF 更新 commit `aae00bfd7` 11:57:41，父侧补记核验 commit `99c7a928`；§1 22 条逐条核实表、§3 #2 候选清单、§6 未闭合 4 项）。
- 054-P2-CORRECTION 执行结果：`results/task-048-054-p2-correction.md`（24,331 B，175 行，内容 SHA-256 `417f17d8c69394ca05192f0e4dff68a843f9f653e555758aa0026558b6f1bf8c`，blob `559c3f21…`；执行时仓库 commit `03f6596d0e5c7d7fa273c60e5894c841985d763a` 12:15:52；§1 9 条更正后分支总表与逐条 6 项字段、§2 P1 正式勘误、§5 未闭合 6 项）。
- 054-P2-CORRECTION 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-054-p2-correction-draft-rev1.md`（45,142 B，199 行，内容 SHA-256 `7e0369ad8e96e6c4f61a936c7e5c13b988b9c8eba7ac8b134610f2786d5d66e7`；§8 六项 GPT 边界写法范本）。
- 054-P2 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-054-p2-draft-rev1.md`（39,601 B，内容 SHA-256 `00080ad022a950f82835fbb9f27c356e03c4f404ed2ea8d6e5e1eb829641ff95`；§2 逐条核实字段与 GPT 11:44 执行解释、§8 七项 GPT 边界写法范本）。
- 054-P1 执行结果：`results/task-048-054-p1.md`（23,846 B，267 行，内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`，blob `b218b72d…`；§3 22 条消费者映射表、§4 133 条逐条映射表、§5 候选判定、§8 未闭合项）。
- 054-P1-CORRECTION 执行结果：`results/task-048-054-p1-correction.md`（7,718 B，124 行，内容 SHA-256 `472365ea9df52e92e46ff4c467a17e38a810f2569f936073fd6b53a7356b0fc4`，blob `58910d27…`，提交 `169594ea` 服务器时间 11:21:49；§1 计数口径闭合、§2 三行 BLOCKED 处置、§3 时间勘误）。
- 054-P1 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-054-p1-draft-rev1.md`（45,827 B，218 行，内容 SHA-256 `7bb1c91f4ed544ced4705a0e85dd91e84b031acb1307ff00d1bb8dd55850891e`；§12 GPT 审查边界写法范本）。
- 054-P0 执行结果：`results/task-048-054-p0.md`（46,815 B，412 行，内容 SHA-256 `d3b242603eaa19dc0770c176cfc04230475d5468958be1d6ed63d98ccc036322`，blob `67098c53…`；§4 36 开关表——`purify_splash_ad` 行 27，槽 0x2392c8，xref 18；§5 260 行处置表）。
- 054 设计：`results/task-048-054-design.md`（44,806 B，内容 SHA-256 `1990b6c9…`，blob `878a3e43…`；§1 36 开关表、§2 260 条表、§3 11 条 BLOCKED、§4 master、§5 安装器）。
- 054-REV1：`results/task-048-054-rev1.md`（6,642 B，内容 SHA-256 `dce79a59…`，blob `c0fa3beb…`；E-C05 未闭合/P3）。
- 050 执行结果：`results/task-048-050.md`（10,748 B，内容 SHA-256 `a1d32248…`，blob `5194c1d5…`）。
- 048-C 设计：`results/task-048-c-design.md`（§4 接线契约、§6 E-C02/E-C05/E-C14/E-C15）。
- 048-IMG-C/D：`results/task-048-img-c.md`（14,385 B，内容 SHA-256 `04a5f8f4…`）、`results/task-048-img-d.md`（保存链路；闸门 getter 契约；key 槽 xref 方法）。
- Enhancer 抽取：`~/workspace/goals/bluedhush/hidden_files/enhancer-key-materials.md`（110,928 B；§3.6 SVGA 条件拦截与开屏 `isNeedShowSplashAd → NO` 最简契约——仅作检索线索）。
- fkj 起步源码：`~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`（12 组 hook 原始实现，含 `AppDelegateModel showSplashAd:` 开屏拦截）；姐妹工程 `~/workspace/bluedhush-work/bluedhook-candidates/batch2/Blued-main/Blued-main/Tweak.xm`（985 B，SVGA 无条件拦截）。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`（P0/P1/P2/P2-CORRECTION 实际路径 `/tmp/imgc048/OriginalHush.dylib`）；宿主脱壳版 `/root/blued/`（调查路径 `/tmp/imgc048/Blued`）。

## 核对记录（本稿机械核对，子代理执行）

- P2 结果文件：7,960 B、81 行（实测），内容 SHA-256 `d4579184e89375ae2eb3e55be9d857b98e61d5871e25175c5d0e67f6e2110317`；§1 表 22 行逐条核对——§1 的 6 行（#3/#8/#9/#10/#12/#14）类名、方法名、replacement 地址、函数长度、P1 窗口命中读 key 地址、blr 计数、结论均与本稿 §1 对照表逐字一致；§2 的 15 行（#1/#4/#5/#6/#7/#11/#13/#15/#16/#17/#18/#19/#20/#21/#22）类名、方法名、replacement 地址、函数长度、读 key 指令地址、分支地址/目标、blr 计数、结论均与本稿 §2 对照表逐字一致；#2（0x1364e4，CLOSED）已确认不在本轮范围；统计验算 1+15+6=22、16+6=22、6+15+1=22。
- P2-CORRECTION 结果文件：24,331 B、175 行（实测），内容 SHA-256 `417f17d8c69394ca05192f0e4dff68a843f9f653e555758aa0026558b6f1bf8c`；§1 总表 9 条更正后分支地址/目标（#11 0x137acc、#13 0x137cb0、#15 0x137f3c、#16 0x138094、#17 0x1381e4、#18 0x13833c、#19 0x138488、#20 0x1385c8、#21 0x138708）与 orig 槽地址（0x298d70/d88/d98/da0/da8/db0/db8/dc0/dc8）及调用点均与本稿 §2 对照表逐字一致；§2 勘误措辞与 6 条误读机制地址对照表已核对；§5 未闭合 6 项已按本稿 §0 第 6 项逐项归属。
- P2-CORRECTION 任务书 REV1：45,142 B、199 行（实测），内容 SHA-256 `7e0369ad8e96e6c4f61a936c7e5c13b988b9c8eba7ac8b134610f2786d5d66e7`；§8 六项 GPT 边界（12:10）已抄录为本稿 §0 第 5 项的执行解释；§1 六项更正字段与 §6 停止规则为本稿 §1/§2/§5 的体例范本。
- P1 结果文件：23,846 B、267 行（实测），内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`；P1 阶段性通过（2026-12-05 11:35，会话 15）与 6 条误读编号（#3/#8/#9/#10/#12/#14）已核对。
- GPT 三项裁决：12:04「需补做」（父侧转述，会话 15，2026-12-05 12:04）、12:10「方案可执行」（父侧转述，会话 15，2026-12-05 12:10，六问逐项全过）、12:35「授予 054-P2 阶段性通过」（HANDOFF §1 记录，2026-12-05 12:35，五项逐项全过，P3 范围逐字抄录自 HANDOFF §1「054-P2 已阶段性通过」条）；本稿未自行添加裁决内容。
- **§0 待核对项：无**——本稿引用的 21 条对照表地址、SHA-256、commit、编号均已在来源文件中找到，无一处凭记忆写入；未发现与 P2/P2-CORRECTION 原文矛盾的引用。
- 提醒父侧（HANDOFF 滞后风险）：P2-CORRECTION 轮 Minis 未自行更新 HANDOFF §1（结果 §2 称已补记、线上未见，父侧以 commit `caa8022e` 补记）；本稿 §3 已写明推送 HANDOFF 前必须先读线上最新版，若 Minis 已自行更新须先核对再补记，不得重复写同一条。
- 提醒父侧（GPT 会话）：会话 15 为当前在用会话（054-P1 审查、054-P1-CORRECTION 审查、054-P1 定点复审、054-P2 任务书审查、054-P2 事后审查、054-P2-CORRECTION 任务书审查、054-P2 阶段性通过复审均在会话 15）；本稿送审继续用会话 15。
