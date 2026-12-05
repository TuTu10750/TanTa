# 任务 054-P2 — Purify 22 条 splash_ad 定点 ON/OFF 行为核实（只读）

- task_id: 048 · task_revision: 054-P2 · 类型：只读定点行为核实（不改代码、不编译、不产包、不新增 hook、不恢复安装器代码）
- 前置：054-P1 已阶段性通过（2026-12-05 11:35，GPT 会话 15 定点复审：三项补正全部通过，CORRECTION 自身文件头时间瑕疵以 HANDOFF §1 一笔勘误处理）；054-P1-CORRECTION 结果已回（`results/task-048-054-p1-correction.md`，7,718 B，124 行，内容 SHA-256 `472365ea…`，blob `58910d27…`，提交 `169594ea`）。本轮为终极方案 §4 第 2 行（054 Purify）的第三阶段，按 GPT 11:35 路线：对 P1 定点的 22 条 splash_ad 逐条核实 ON/OFF 行为，不需要重新扫描全局 hook，也不需要先闭合 E-C14 全局契约。
- 本任务书须经 GPT 审查至「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。（送审会话：会话 15。）
- 修订：本稿为 REV1（GPT 会话 15 2026-12-05 11:44 首轮裁决「方案可执行」，七问逐项全过：§8 填入 GPT 审查边界；§2 补入读 key 须证明影响分支的执行解释与 helper 共引四项注明；§3 候选判定补入 types 为必需条件；其余按裁决接受，不要求另起 REV2）。GPT 裁决基于任务书要点及父侧核验说明，未逐字审查全文。GPT 复审通过后以本稿推送。

## 0. 前置与基线

1. **只交一个新文件**：结果文件 `results/task-048-054-p2.md`（本轮全部证据、逐条 ON/OFF 契约与候选清单）。**推送时序**：结果文件执行完**立即推 GitHub**并报内容 SHA-256（新立规，不得等 GPT 审查）；GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。本轮不产包（只读核实，无成品包）。
2. **命名核对**：结果文件 `results/task-048-054-p2.md` 已按 HANDOFF §4 与既往轮次核对——HANDOFF §4 格式为 `results/task-XXX-<英文短名>.md`；054 用 `task-048-054-design.md`、054-P0 用 `task-048-054-p0.md`、054-P1 用 `task-048-054-p1.md`、054-P1-CORRECTION 用 `task-048-054-p1-correction.md`。本轮取 `task-048-054-p2.md`（task-048-<revision> 词干，与 054-P0/P1 结构一致）；若 GPT 要求加短名，改为 `task-048-054-p2-splash-onoff.md`，改动须记录。
3. **审计基线**：源码快照 `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`；`HushSettingsRows.inc` SHA-256 `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`；父侧行表 SHA-256 不可直接读取 → UNKNOWN。调查路径：工程源码 `/tmp/r2work/BluedHush`；宿主 7.50.3 脱壳二进制 `/tmp/imgc048/Blued`；原版 dylib `/root/bluedhush/`（P0/P1/CORRECTION 实际路径为 `/tmp/imgc048/OriginalHush.dylib`；若路径有变，记录实际路径）。记录执行时仓库 commit、结果推送 commit 与源码基线 commit（结果推送 commit 与源码基线不同源，须分别记录）。
4. **基线复核（DIRECT，与 054/050/P0/P1 一致，无新漂移方可继续）**：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / Purify 11 / Nearby 7）；P1 勾稽 133+48=181、22+111=133、0 候选。漂移先记录、不强行凑平、不改冻结基线。
5. **054-P1 / CORRECTION 结论逐项（本轮的全部出发点，以原文为准）**：
   - 054-P1 执行结果（`results/task-048-054-p1.md`，23,846 B，267 行，内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`，blob `b218b72d…`；本地存档已逐字节核对一致）：§1 方法——扫原版 619 处 `bl MSHookMessageEx` 调用点，每点回溯 80 条指令，class 597、selector 583、两者齐全 561，与 P0 的 181 条 PLAUSIBLE 交集 133 条，未匹配 48 条；消费者判定为对每条 replacement 函数体（≤1600 B，至 ret）扫 adr / adrp+add / adrp+ldr 目标是否命中 36 个 Purify key 的全局槽或 CFString 对象。§2 汇总——133 条中 replacement 命中 Purify key 读取的 22 条，全部为 `purify_splash_ad`，其余 111 条未命中任何 Purify key；其余 35 个 key 在本轮映射范围内未发现 hook 级读取。§3 22 条消费者映射表（DIRECT）——本轮 §1 定点清单的唯一来源。§5 候选判定——22 条 splash 链 ON 行为契约 UNKNOWN，三要素缺一，不列候选；本轮候选 0。§8 未闭合第 2 项即本轮任务：22 条 splash_ad 的 ON 行为契约。
   - 054-P1-CORRECTION 执行结果（`results/task-048-054-p1-correction.md`，7,718 B，124 行，内容 SHA-256 `472365ea9df52e92e46ff4c467a17e38a810f2569f936073fd6b53a7356b0fc4`，blob `58910d27…`，提交 `169594ea` 服务器时间 11:21:49）：§1 计数口径闭合——508 为出现次数（8B 相邻扫描 508 次出现）、485 为去重唯一 (class,sel)，差 23 全为重复（14 对齐重复 + 9 额外重复）；768 为理论槽位（0x4800/24），实测 24B 对齐有效条目 498（唯一 484）+ 10 个非对齐额外对（1 新唯一 + 9 重复），260 = 270 非条目槽位 − 10 额外对，283 = 260+23；**485 可作本轮工作基线，但必须附统计定义与推导说明，不得脱离口径单独引用**。§2 三行 BLOCKED 处置——#104/#151 replacement UNKNOWN，#117 PARTIAL（replacement `0xd8e80`，调用点 `0xd6990`，1600B 未命中 key），三行 key 均 UNKNOWN，均保持 BLOCKED_ORIG_UNKNOWN。§3 时间勘误——P0 推送 `967280a` 10:03:45、10:16 为裁决时间、两轮结束时间均「结束时间未核实」。**本轮结果文件的时间记录须吸取 P0/P1/CORRECTION 的教训**：文件头不得写入无法核验的自记结束时间；执行时间以可核验锚点记录（结果引入 commit 时间、watch 首次发现窗口），结束时间无独立记录时写「结束时间未核实」（见 §4）。
   - **GPT 11:35 定点复审裁决（会话 15，本任务书的直接依据）**：授予 054-P1「阶段性通过」。§1 计数口径闭合通过（实际完成归类，证据质量高于 UNKNOWN 收尾；485 可作工作基线，但应保留其统计定义及推导说明，不应脱离口径单独引用）。§2 三条 BLOCKED 通过（#117 PARTIAL 成立：replacement 身份已恢复、key 读取未证实，故不升级为 MAPPED；不要求补交完整 561 条原始解析表）。§3 时间勘误通过。HANDOFF 与执行边界通过。CORRECTION 自身文件头「11:18–11:45」与入库 commit `169594ea` 11:21:49 矛盾，按 HANDOFF §1 一笔勘误处理，不另立文件、不再做一次补正任务；该时间字段不能作为已核实执行结束时间，11:21:49 是结果文件入库时间，不是执行结束时间。**下一阶段边界**：下一轮可以进入 054-P2（22 条 splash_ad 定点 ON 行为核实）；22 条目前仍是 replacement 直接读取 Purify key 已证实、ON/OFF 行为契约 UNKNOWN、候选 0；P2 可以逐条核实具体开关的 ON/OFF 行为，不需要重新扫描全局 hook，也不需要先闭合 E-C14 全局契约；但 P1 阶段性通过不等于实施完成，不改变 11 条 origImp=0 运行时核验、E-C14 全局闭合及其他冻结事项的状态。
   - **#117 PARTIAL 溯源 standing note（GPT 11:35）**：#117 的 `0xd6990 → 0xd8e80` 目前是补正结果中给出的明确地址证据，但父侧 grep 已交付的 P1 结果文件未找到这些地址；该证据可以作为本轮记录，但后续若要引用 #117 的 PARTIAL 作为更强结论，应保留可直接复核的调用点与 replacement 对应关系；它不影响三条 BLOCKED 的冻结状态。**同款纪律适用于本轮**：P2 的每条行为结论必须附可直接复核的证据位置（replacement 地址 + 读 key 指令地址 + 分支指令地址 + orig 调用点地址或其缺席说明），不得只写结论不写位置；22 条清单本身全部出自已交付的 P1 结果文件 §3/§4，不存在 #117 式溯源缺口（见本稿核对记录）。
6. **终极方案 §4 第 2 行（本轮范围）**：054 Purify 22 条 splash_ad 定点 ON/OFF 行为核实；不接线、不恢复安装器代码、不编译、不产包。证据来源：054 设计；054-REV1；050；054-P0；054-P1；054-P1-CORRECTION；048-IMG-C/D；fkj 起步源码与姐妹工程；Enhancer 抽取报告；原版 dylib。
7. **裁决点 5 的 3 条硬约束（终极方案 §5，GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §1 表，以 P1 §3 为准）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。

## 1. 22 条定点清单（唯一来源：P1 §3，逐条与 P1 §4 回核一致；ON/OFF 行为契约当前全部 UNKNOWN）

- 清单范围：replacement 地址 0x13637c–0x138920，全部落在开屏广告链路；分组：AppDelegateModel 5 条、BDIndexPageCoversManager 9 条、BDADXBaseSplashAdManager 1 条、三家渠道 SplashAdManager（GDT/KS/Pangle）3 条、BDADX_Blued_Splash_Image_ViewController 2 条、BDSplashImageAdViewController 1 条、BDColdLaunchLoadingView 1 条，合计 22 条。
- key 槽：`purify_splash_ad` 全局槽 **0x2392c8**（P0 §4 行 27，xref 18）；P1 证实 22 条 replacement 均直接读取该 key（DIRECT，静态，≤1600B 扫描）。**读了 key 不等于开关生效**——key 读取只是三要素之二，ON/OFF 行为须本轮逐条反汇编确定（见 §2）。
- 注册默认值：36 开关注册默认值全 0（054 设计 §1 / C-REV1，DIRECT）。**极性不得预设**：0 究竟对应 ON 还是 OFF，须从 replacement 分支结构判定，不得按方法名、默认值或面板显示猜测；无法判定记 UNKNOWN。

| # | P0 设计 # | 宿主类 | 方法 | replacement | P1 证据 | ON/OFF 契约 |
|---|---|---|---|---|---|---|
| 1 | #8 | AppDelegateModel | showSplashAd: | 0x13637c | DIRECT：读 purify_splash_ad | UNKNOWN |
| 2 | #5 | AppDelegateModel | isNeedShowSplashAd | 0x1364e4 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 3 | #83 | BDIndexPageCoversManager | showSplashAd:currentWinAdModel:isColdLaunch:finished: | 0x137398 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 4 | #12 | BDADXBaseSplashAdManager | assembleSplashContainerView:needRemoveHandler: | 0x13749c | DIRECT：读 purify_splash_ad | UNKNOWN |
| 5 | #33 | BDGDTSplashAdManager | showGDTSplash | 0x1375c0 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 6 | #86 | BDKSSplashAdManager | showKSSplash | 0x1376a4 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 7 | #111 | BDPangleSplashAdManager | showPangleSplash | 0x137788 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 8 | #4 | AppDelegateModel | getSplashAdForColdLaunch | 0x13786c | DIRECT：读 purify_splash_ad | UNKNOWN |
| 9 | #6 | AppDelegateModel | p_getSplashAdvertisementForColdLaunch | 0x1378f4 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 10 | #7 | AppDelegateModel | removeAllSplashAdViews: | 0x13797c | DIRECT：读 purify_splash_ad | UNKNOWN |
| 11 | #13 | BDADX_Blued_Splash_Image_ViewController | presentBluedSplashImageViewController | 0x137a18 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 12 | #14 | BDADX_Blued_Splash_Image_ViewController | removeBluedSplashImageViewController | 0x137b58 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 13 | #139 | BDSplashImageAdViewController | presentInViewController: | 0x137bec | DIRECT：读 purify_splash_ad | UNKNOWN |
| 14 | #81 | BDIndexPageCoversManager | showCoverWithType:currentShowAdModel:currentWinAdModel:extroInfo:isColdLaunch:finished: | 0x137d34 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 15 | #84 | BDIndexPageCoversManager | showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished: | 0x137e58 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 16 | #85 | BDIndexPageCoversManager | showSplashAd_Normal:isColdLaunch:finished: | 0x137fbc | DIRECT：读 purify_splash_ad | UNKNOWN |
| 17 | #75 | BDIndexPageCoversManager | p_showBluedImageSplash:currentWinAdModel:isColdLaunch:finished: | 0x138108 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 18 | #76 | BDIndexPageCoversManager | p_showBluedVideoSplash:currentWinAdModel:isColdLaunch:finished: | 0x138260 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 19 | #80 | BDIndexPageCoversManager | p_showPangleSplash:isColdLaunch:finished: | 0x1383b8 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 20 | #79 | BDIndexPageCoversManager | p_showKSSplash:isColdLaunch:finished: | 0x1384f8 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 21 | #78 | BDIndexPageCoversManager | p_showGDTSplash:isColdLaunch:finished: | 0x138638 | DIRECT：读 purify_splash_ad | UNKNOWN |
| 22 | #28 | BDColdLaunchLoadingView | shouldShowColdLaunchLoadingForIdentifier: | 0x138920 | DIRECT：读 purify_splash_ad | UNKNOWN |

- **不在本轮清单内（不得自动扩大）**：SVGA 三条 #119–121 + #97（`purify_svg_ad`，P0 §4 槽 xref=0，P1 未命中 key，属 054 实施轮另行处理）；48 条未映射调用点中的开屏相邻方法（#15 `BDADX_Blued_Splash_Video_ViewController viewDidLoad`、#140 `BDSplashImageAdViewController viewDidLoad`、#141 `BDSplashVideoAdViewController viewDidLoad`、#24 `BDBluedSplashAdHotLimitView layoutSubviews`）；111 条未命中 key 的已映射条目；其余 35 个 key。顺带遇到相邻逻辑时的处理见 §7 问题 4。

## 2. 核实方法（定点反汇编，逐条判定 ON/OFF 行为）

**本轮目标**：对 §1 的 22 条，逐条确定 replacement 在 `purify_splash_ad` 为 ON 与 OFF 两种取值下各做什么——即 key 值与该 hook 的行为之间存在可定位的分支关系。P1 的终点正在于此：只证实了 replacement 读 key，未逐条反汇编行为。

**逐条核实字段（每条缺字段记 UNKNOWN，不得猜）**：

1. **读 key 指令位置**：replacement 函数体内读取 `purify_splash_ad` 的指令地址（槽 0x2392c8 或 CFString 对象，二者以实测为准；若经 helper 读取，记录 helper 地址与调用点）。证据：replacement 函数体反汇编（DIRECT，静态）。P1 的 ≤1600B 扫描结论只作定位起点，本轮须给出精确指令地址。
2. **消费分支**：key 值进入的第一个条件分支指令地址、分支目标地址、两条路径各自的走向。须证明分支条件确实依赖 key 值（数据流可追踪到读 key 指令）；仅 key 槽 xref 落在函数内不算分支证据；读了 key 但值未进入任何分支（如读后丢弃）→ 该条 ON/OFF 契约记 UNKNOWN 并注明「读 key 未消费」。执行解释（GPT 11:44）：证据必须足以证明「读到的 key 值确实影响该消费分支」，而不只是地址相邻——须记录返回值寄存器、比较指令、条件跳转之间的关联；若寄存器传递或 helper 内部数据流无法确认 key 值与分支条件的关系，必须记 UNKNOWN，不得只凭「读 key 后紧接着有条件跳转」判定 CLOSED。
3. **ON 分支行为**：key 取 ON 值时——是否调 orig（调则记录 orig 调用点地址；不调则记录提前 return 地址与返回值）、参数是否改写（改写则记录改写后的参数）、有无副作用（移除视图、清理、回调 `finished:` 是否触发）、返回值（BOOL 方法返回的固定值；void 方法的 return 点）。
4. **OFF 分支行为**：key 取 OFF 值时——是否直通 orig（记录 orig 调用点地址）、有无改写；与 ON 分支的**可观察差异**逐字段写清。
5. **极性判定**：哪一分支对应 ON、哪一分支对应 OFF，须从分支结构 + key 读取语义判定；注册默认值 0 只是辅助上下文，不得单独作为极性依据；极性无法判定 → 整条记 UNKNOWN（不得按方法名猜 ON 分支）。
6. **返回值类型意识**：BOOL 方法（#2 `isNeedShowSplashAd`、#22 `shouldShowColdLaunchLoadingForIdentifier:`）须写明 ON/OFF 各返回什么固定值、该值在宿主调用点的语义（抑制开屏 / 允许开屏）；void 的 show* / p_show* / present* / remove* 方法须写明 ON 时是提前 return 跳过 orig、还是调 orig 后再清理、还是改参数后调 orig；带 `finished:` 回调的方法须写明 ON 分支是否触发回调（触发则记录调用点，不触发则记录缺席）。

**反汇编边界**：

- 每条 replacement 从其地址起反汇编至 `ret`，记录函数实际长度；P1 的 ≤1600B 只是扫描窗口，不是函数边界——若函数体超出 1600B，继续反汇编至 `ret` 并记录实际长度。
- 若 replacement 尾调用（tail-call）某个共享 helper 且 key 依赖分支在 helper 内：允许跟进 helper 一层，记录 helper 地址，并在所有受影响的行引用该 helper 的同一份分析，不必每行重复反汇编；helper 内的分支仍须按逐条核实字段记录。若 helper 内仍无法确定分支 → 相关行记 UNKNOWN 并注明原因。执行解释（GPT 11:44）：共引时至少注明 helper 地址及本次跟进层级、各 replacement 到 helper 的调用点、helper 内实际读 key/分支及行为的地址、哪些行共享该 helper 分析；若行为依赖第二层以上 helper、动态派发或无法静态闭合的路径，应停止扩展并记 PARTIAL 或 UNKNOWN，不得无限追踪，也不得把共用 helper 的结论自动套给所有调用者。
- 不得为凑行为描述扩大到宿主方法本体（orig 实现）或无关函数；不得对 22 条之外的 hook 做行为反汇编。

**结论分级（每条唯一结论）**：

- **CLOSED**：ON 与 OFF 两分支的行为均已确定，且每项均有证据位置（读 key 指令地址 + 分支指令地址 + orig 调用点地址或其缺席说明 + 返回值）。
- **PARTIAL**：仅一分支的行为已确定，或分支已定位但返回值/副作用未确定；记缺口，不列候选。
- **UNKNOWN**：两分支均未确定，或分支目标无法解析，或 key 读后未被消费，或极性无法判定；记缺口与具体原因，不列候选。
- **三要素勾选（每条）**：①安装器映射（P1 已立，replacement 地址已知，引用 P1 §3/§4）；② replacement 读 key（P1 DIRECT，本轮重定位精确指令地址）；③ ON 行为（本轮）。三项全部闭合 → 进入 §3 候选清单；缺一项即不列候选。

**交叉证据（仅作检索线索，不作证明）**：fkj 起步源码（`BluedHook-main/Tweak.xm`，`AppDelegateModel showSplashAd:` 开屏拦截）与 Enhancer 抽取报告（§3.6，`isNeedShowSplashAd → NO` 是最简契约，DIRECT 仅指 Enhancer 自身实现）只用于提示「去哪里找分支」，不得直接当作 BluedHush 原版的 ON/OFF 行为；Enhancer 的 SVGA 条件拦截与本轮无关（SVGA 不在 22 条内）。

**禁止事项**：不得把「读了 key」等同于「开关生效」；不得按方法名猜 gating 行为（如见 `removeAllSplashAdViews:` 就认定 ON 时清屏）；不得把 22 条的局部契约拼接成 E-C14 全局契约；不得为凑候选数量降低三要素标准；不得把 PARTIAL 升级为 CLOSED；不得新增 hook；不得为核验新增 hook 或改动冻结模块。

## 3. 验收

1. §1 22 条定点清单完整（类、方法、P0 设计 #、replacement 地址、P1 证据引用、ON/OFF 契约状态），与 P1 §3/§4 逐条一致；地址不符的须列入 §0 待核对项并说明。
2. 每条有 ON/OFF 契约结论（CLOSED / PARTIAL / UNKNOWN）及逐条核实字段（读 key 指令地址、分支指令地址与目标、orig 调用点地址或缺席说明、返回值、副作用、极性判定依据）；证据不足的逐条记 UNKNOWN 并写清缺口原因（分支未定位 / 目标不可解析 / 读 key 未消费 / 极性无法判定）。
3. 候选清单完整：三要素全部闭合的条目逐条列出（gating key、消费者点、ON 行为、types 状态）；**types 是候选判定的必需条件**（GPT 11:44）：候选还必须具备可确认的 Objective-C 方法签名／类型信息，至少足以正确解释返回值类型、参数布局与调用约定、BOOL/void/对象返回等行为语义、orig 调用及替换实现是否与原方法签名一致；若三要素闭合但 types 仍为 UNKNOWN，不得列为候选，应记录为「三要素闭合，types 未闭合，暂不列候选」，后续另行补证；0 候选时明写「本轮 0 候选」并列阻塞原因，不得包装成实施完成。
4. 未超出 22 条范围；未声称 E-C14 全局闭合；未把局部契约拼接成全局契约；SVGA、48 条未映射、111 条未命中、其余 35 个 key 未被擅自纳入。
5. **时间记录**：结果文件头只写可核验的时间锚点（执行时仓库 commit、结果引入 commit 时间、watch 首次发现窗口）；不得写入无法核验的自记结束时间；结束时间无独立记录时写「结束时间未核实」；P1/CORRECTION 的时间勘误结论已沿用，不重复勘误。
6. 证据台账已更新（裁决点 5 第 3 条）；未分析项保持 UNKNOWN；三要素勾选逐条可追溯到证据位置。

## 4. 交付

- **只交一个新文件**：结果文件 `results/task-048-054-p2.md`。内容：§0 基线复核与漂移；§1 22 条定点清单与逐条 ON/OFF 契约表（每条含 §2 要求的全部字段）；§2 核实方法执行记录（反汇编边界、helper 跟进记录、逐条分级统计）；§3 候选清单（三要素证据 + types 状态；0 候选时明写并列阻塞原因）；§4 证据台账更新；§5 边界与冻结确认；§6 未闭合项清单。执行完立即推 GitHub，并报告文件内容 SHA-256（**内容 SHA-256，不是 git blob SHA**；核对以内容 SHA 为准）。
- 不得改写 054 / 054-REV1 / 050 / 054-P0 / 054-P1 / 054-P1-CORRECTION 结果文件，不得新建其他结果文件。
- HANDOFF 更新：本轮推送须随同一推送更新 `bluedhush-exchange/HANDOFF.md` 第 1 节（当前任务改为 054-P2，记录 054-P1 阶段性通过裁决 2026-12-05 11:35 会话 15 + 本轮执行结果与 GPT 裁决）；HANDOFF 是唯一接手档案，每做完一次任务就更新。**注意**：CORRECTION 轮 Minis 已按任务书 §4 自行在结果提交 commit（`169594ea`）中更新了 HANDOFF §1——推送 HANDOFF 前必须先读线上最新版再改，不得用本地旧副本直接覆盖。

## 5. 红线

- 只读定点核实：不写 replacement、不恢复安装器代码、不改 `Tweak.x`、不改代码、不编译、不产包。
- 不绕授权门禁；不碰 HushLicense（049 的 6 门禁开关与本轮无关，`purify_splash_ad` 非门禁）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；不为未归属 key 新建开关行；不改产品面板代码。
- 不碰 050 / 056 / 055 / 052 / 053 / 057 / 058 及 051（一次一个任务；SVGA 属 054 实施轮另行处理，本轮不碰；`is_open_pic_ban_save` 与保存闸门属 -47 冻结，本轮不碰）。
- AntiRecall 三文件零改动（-47 冻结）；不为核验新增 hook 或改动冻结模块。
- 原版 dylib 与老师材料（fkj / Enhancer / FakeGPS / FakeTools / eric deb / 注入包 / Surge 脚本）绝不推公开仓库；只读核查，不安装、不运行、不改动。
- 不新增 hook（超出 048-C 605 清单的 hook 须单独授权）。
- 不解阻 11 条 origImp=0（运行时核验不在本轮范围）；不把本轮行为核实当作 orig IMP 解阻。
- 不把 key 槽 xref 直接等同于 hook 消费者；不把「读了 key」等同于「开关生效」；不把 PARTIAL 升级为 CLOSED；不把 0 候选包装成 Purify 功能实施完成；候选清单是实施轮的输入，不是实施结论。
- 结果文件执行完立即推 GitHub 并报内容 SHA-256（不得等 GPT 审查）。

## 6. 停止规则与验收清单

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某条 replacement 的分支无法定位或目标无法解析 → 该条记 UNKNOWN / PARTIAL（按 §2 分级），不得猜行为、不得凭空编实现（其余条目继续核实）。
3. 某条的极性无法判定 → 整条记 UNKNOWN，不得按方法名猜 ON 分支。
4. 核实需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
5. 核实需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
6. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
7. 需要为核验新增 hook 或改动冻结模块 → 停下并报告，不得擅自做。
8. 某条的 ON 行为需要运行时观察才能判定 → 记 UNKNOWN 并说明（本轮为静态核实，不做运行时核验；运行时核验属另行审查事项）。

**验收清单（GPT 审查标准）**：

1. §1 22 条清单与 P1 §3/§4 逐条一致，地址、类名、方法名全对；P0 设计 # 引用正确。
2. 每条 ON/OFF 契约有结论与证据位置；UNKNOWN 行写清缺口原因；未按方法名猜行为；未把读 key 等同于开关生效。
3. 候选清单完整（三要素证据 + types 状态）；0 候选时明写「本轮 0 候选」并列阻塞原因。
4. 未超出 22 条范围；未声称 E-C14 闭合；未拼接全局契约；SVGA 与 48 条未映射未被擅自纳入。
5. 时间记录符合 §4 要求（只写可核验锚点，结束时间未核实时明写）。
6. 证据台账已更新；未分析项保持 UNKNOWN；HANDOFF §1 已同步更新（推送前已读线上最新版）。

## 7. 本轮不裁决事项与待 GPT 裁决的问题清单

**本轮不裁决事项**：

- E-C14 全局闭合（只对 22 条做定点 ON/OFF 核实，不拼接全局契约）。
- SVGA 契约选择（条件版 vs 无条件版）：属 054 实施轮，本轮只核实 splash_ad，不选方案。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §1 的 22 条，不以 605 为分母。
- E-C05/P3 与 purify_master 三选一（改子项 / 仅 UI / 仅 gate）：054-REV1 已定为未闭合/P3，本轮不重议、不选 gating 方案；23 项清单差 1 未定位，不重议。
- 11 条 origImp=0 的运行时 IMP 核验：本轮为静态核实，暂不优先；待某条确实成为候选前置条件，再单独审查是否允许运行时核验（GPT 10:16 路线）。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。
- Gallery E-C14（20 条 gating key 与 ON 契约）：050 已封存，本轮不补；superclass=0 复核已在 P0 静态闭合，本轮不重做。
- #117 PARTIAL 溯源 standing note（GPT 11:35）：后续若要引用 #117 的 PARTIAL 作为更强结论，应保留可直接复核的调用点与 replacement 对应关系；本轮 22 条全部出自已交付的 P1 文件，无此缺口。

**待 GPT 裁决的问题清单（本稿送审时一并提交；获批的执行边界按 054-REV1 §6 / 050 REV1 §13 / 054-P0 REV1 §13 / 054-P1 REV1 §12 / 054-P1-CORRECTION REV1 §9 写法补入本任务书 §8 并以 REV1 推送）**：

1. §2 的定点反汇编证据标准（读 key 指令地址 + 消费分支指令地址与目标 + orig 调用点地址或缺席说明 + 返回值）是否足够判定一条的 ON/OFF 契约？还是 GPT 要求更强的数据流证明（例如 key 值经寄存器传递至分支条件的完整链路）？
2. §2 的极性判定规则（从分支结构判定 ON/OFF，注册默认值 0 只作辅助上下文、不得单独作据）是否可接受？还是 GPT 要求以其他方式独立确认极性（例如面板默认值与 -54 真机状态的对照）？
3. §2 的 helper 跟进规则（replacement 尾调用共享 helper 且分支在 helper 内时，允许跟进一层并多行共引同一份分析）是否可接受？还是 GPT 要求每行自含完整反汇编、不得共引？
4. §1 之外的开屏相邻方法（#15/#140/#141 viewDidLoad、#24 layoutSubviews 等 48 条未映射中的开屏方法）在反汇编 22 条时顺带遇到相关逻辑，是否允许只记一行观察、不展开行为核实？还是必须完全不记录、只字不提？
5. §3 的候选判定（ON 行为 CLOSED + 安装器映射 + 读 key 三要素全部闭合即列候选）中，types 状态是否也为必需条件？若某条三要素闭合但 types 为 UNKNOWN，是否仍可列候选（types 另行补）？
6. §4 的时间记录规则（只写可核验锚点，结束时间无独立记录时写「结束时间未核实」）是否可接受？还是 GPT 要求结果文件头保留 Minis 自记的执行起止时间并另行标注可信度？
7. P2 结果的事后审查提交方式：只提交 P2 结果文件，还是连同 P1 结果与 CORRECTION 结果一并提交？复审范围是否限于 22 条 ON/OFF 契约与候选清单，不重审 P1 的 619 调用点扫描与 133+48 勾稽？

## 8. GPT 审查边界（2026-12-05 11:44，会话 15「方案可执行」，首轮通过，不要求另起 REV2，REV1 已落实）

本次裁决基于父侧提交的任务书要点及核验说明，GPT 未逐字审查 33,299 B / 191 行全文；批准的是任务书的范围、方法与边界，不预授权 hook 接线实施；P2 结果须另行事后审查。

1. 定点反汇编证据标准：接受，不要求每条额外提交完整寄存器数据流图。必要条件：证据必须足以证明「读到的 key 值确实影响该消费分支」，而不只是地址相邻——须记录 replacement 入口及实际反汇编长度、读 key 指令地址及读取结果来源、key 值如何进入条件判断（返回值寄存器、比较指令、条件跳转之间的关联）、分支地址与跳转目标及两路控制流、ON/OFF 两路各自的 orig 调用点或提前 return 的地址和返回值、需要时记录参数改写/清理及 finished: 回调。若寄存器传递或 helper 内部数据流无法确认 key 值与分支条件的关系，必须记 UNKNOWN，不得只凭「读 key 后紧接着有条件跳转」判定 CLOSED（已补入 §2）。
2. 极性判定规则：接受，无需强制用面板默认值与 -54 真机状态独立对照。极性优先从原版代码的 key 读取语义与消费分支结构判定；注册默认值 0 只能作为辅助上下文，不得独立证明 0=ON 或 0=OFF。若静态分支结构无法可靠确定极性，整条契约保持 UNKNOWN，不得用 UI 标签、方法名或默认值补猜。真机对照可作为后续额外证据，不是本轮所有 22 条的强制前置条件。
3. Helper 跟进规则：接受，允许一层跟进并多行共引同一份分析。共引时至少注明 helper 地址及本次跟进层级、各 replacement 到 helper 的调用点、helper 内实际读 key/分支及行为的地址、哪些行共享该 helper 分析（已补入 §2）。若行为依赖第二层以上 helper、动态派发或无法静态闭合的路径，应停止扩展并记 PARTIAL 或 UNKNOWN，不得无限追踪，也不得把共用 helper 的结论自动套给所有调用者。
4. 顺带遇到范围外开屏方法：允许只记一行观察，不要求完全不记录，但不得展开行为核实。#15/#140/#141 viewDidLoad、#24 layoutSubviews 等范围外方法，若在 22 条的必要反汇编路径中顺带遇到，可以记录「顺带观察到相关开屏逻辑；不属于 P2 定点清单，本轮未核实行为契约，不改变其原有状态」。禁止继续反汇编其完整函数、追踪其 key、建立候选或把观察写入 22 条的闭合证据；若该方法并非核实 22 条所必需，不要主动跳转分析。
5. 候选判定 types 条件：types 必须作为候选判定的必要条件。三要素之外，候选还必须具备可确认的 Objective-C 方法签名／类型信息，至少足以正确解释返回值类型、参数布局与调用约定、BOOL/void/对象返回等行为语义、orig 调用及替换实现是否与原方法签名一致。若三要素闭合但 types 仍为 UNKNOWN，不得列为候选，应记录为「三要素闭合，types 未闭合，暂不列候选」，后续另行补证（已补入 §3）。
6. 时间记录规则：接受，无需保留无法独立核验的 Minis 自记结束时间。结果文件只记录可核验锚点，并明确区分执行相关仓库 commit、结果文件引入 commit 的服务器时间、watch 首次发现文件缺失／存在的时间窗口、「结束时间未核实」。Minis 自记时间若确有保留价值，可以作为明确标注的「执行者自记、未独立核验」附注，但不应作为正式时间事实，也不得用它填补已知时间矛盾。本轮任务书已采用更稳妥的规则，直接执行即可。
7. P2 结果提交与复审范围：只提交 P2 结果文件，HANDOFF §1 同推。复审时提交 results/task-048-054-p2.md 与当前线上最新版 HANDOFF §1 的更新内容或对应 commit 供核验；不需要把 P1 与 CORRECTION 结果重新作为本轮交付文件重复提交。复审范围限于 22 条清单与 P1 §3/§4 一致性、22 条 ON/OFF 契约及逐条证据位置、CLOSED/PARTIAL/UNKNOWN 分级是否有证据支撑、候选清单与 types 条件及阻塞原因、是否遵守只读边界与停止规则及时间记录规则、证据台账是否更新。不重审 P1 的 619 个调用点扫描、133+48 勾稽及已通过的 CORRECTION 计数闭合；只有当 P2 新证据直接暴露 P1 某项具体错误时，才记录为跨阶段问题，不因此自动重做 P1 全部工作。

执行边界（须保持原样）：仅核实 P1 §3/§4 的 22 条 splash_ad；每条从 replacement 反汇编至实际 ret，≤1600B 不是函数边界；读 key 不等于开关行为闭合；ON/OFF 极性不能按默认值、方法名或面板显示猜测；三要素或 types 缺项，不列候选；不解阻 11 条 origImp=0；不碰 License、R1、AntiRecall -47；不新增 hook、不编译、不产包；不修改既往结果文件；原版与老师材料不得推公开仓库。

## 9. 修订行

- 修订：本稿为 REV1（GPT 会话 15 2026-12-05 11:44 首轮裁决「方案可执行」，七问逐项全过，§8 已填入 GPT 审查边界，§2/§3 已补入执行解释；不要求另起 REV2）。

## 附录：材料位置

- 终极方案：`~/workspace/goals/bluedhush/files/BluedHush-终极方案-2026-12-05.md`（§4 第 2 行 = 054 Purify；§5 裁决点 1/4/5；§6 终极验收 GPT 修订）。
- 054-P1 执行结果：`results/task-048-054-p1.md`（23,846 B，267 行，内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`，blob `b218b72d…`；§3 22 条消费者映射表、§4 133 条逐条映射表、§5 候选判定、§8 未闭合项）。
- 054-P1-CORRECTION 执行结果：`results/task-048-054-p1-correction.md`（7,718 B，124 行，内容 SHA-256 `472365ea9df52e92e46ff4c467a17e38a810f2569f936073fd6b53a7356b0fc4`，blob `58910d27…`，提交 `169594ea`；§1 计数口径闭合、§2 三行 BLOCKED 处置、§3 时间勘误）。
- 054-P1 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-054-p1-draft-rev1.md`（45,827 B，218 行，内容 SHA-256 `7bb1c91f4ed544ced4705a0e85dd91e84b031acb1307ff00d1bb8dd55850891e`；§12 GPT 审查边界写法范本）。
- 054-P0 执行结果：`results/task-048-054-p0.md`（46,815 B，412 行，内容 SHA-256 `d3b242603eaa19dc0770c176cfc04230475d5468958be1d6ed63d98ccc036322`，blob `67098c53…`；§4 36 开关表——`purify_splash_ad` 行 27，槽 0x2392c8，xref 18；§5 260 行处置表）。
- 054 设计：`results/task-048-054-design.md`（44,806 B，内容 SHA-256 `1990b6c9…`，blob `878a3e43…`；§1 36 开关表、§2 260 条表、§3 11 条 BLOCKED、§4 master、§5 安装器）。
- 054-REV1：`results/task-048-054-rev1.md`（6,642 B，内容 SHA-256 `dce79a59…`，blob `c0fa3beb…`；E-C05 未闭合/P3）。
- 050 执行结果：`results/task-048-050.md`（10,748 B，内容 SHA-256 `a1d32248…`，blob `5194c1d5…`）。
- 048-C 设计：`results/task-048-c-design.md`（§4 接线契约、§6 E-C02/E-C05/E-C14/E-C15）。
- 048-IMG-C/D：`results/task-048-img-c.md`（14,385 B，内容 SHA-256 `04a5f8f4…`）、`results/task-048-img-d.md`（保存链路；闸门 getter 契约；key 槽 xref 方法）。
- Enhancer 抽取：`~/workspace/goals/bluedhush/hidden_files/enhancer-key-materials.md`（110,928 B；§3.6 SVGA 条件拦截与开屏 `isNeedShowSplashAd → NO` 最简契约——仅作检索线索）。
- fkj 起步源码：`~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`（12 组 hook 原始实现，含 `AppDelegateModel showSplashAd:` 开屏拦截）；姐妹工程 `~/workspace/bluedhush-work/bluedhook-candidates/batch2/Blued-main/Blued-main/Tweak.xm`（985 B，SVGA 无条件拦截）。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`（P0/P1/CORRECTION 实际路径 `/tmp/imgc048/OriginalHush.dylib`）；宿主脱壳版 `/root/blued/`（调查路径 `/tmp/imgc048/Blued`）。

## 核对记录（本稿机械核对，子代理执行）

- P1 结果文件：23,846 B、267 行（实测 `sha256sum`/`wc`），内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`；§3 22 条表与 §4 133 条逐条映射表逐条回核一致——类名、方法名、replacement 地址、P0 设计 # 全部对上（22/22）；replacement 地址范围 0x13637c–0x138920；分组验算 5+9+1+3+2+1+1=22。
- CORRECTION 结果文件：7,718 B、124 行（实测），内容 SHA-256 `472365ea9df52e92e46ff4c467a17e38a810f2569f936073fd6b53a7356b0fc4`；§1 计数口径（508 出现次数、485 去重唯一、768 理论槽位、260=270−10、23 重复、283 总差）已抄录；§2 三行 BLOCKED 处置与 §3 时间勘误已抄录。
- P0 结果文件：46,815 B、412 行（实测），内容 SHA-256 `d3b242603eaa19dc0770c176cfc04230475d5468958be1d6ed63d98ccc036322`；`purify_splash_ad` 槽 0x2392c8、xref 18 见 P0 §4 行 27（grep 核对一致）。
- P1 任务书 REV1：45,827 B、218 行（实测），内容 SHA-256 `7bb1c91f4ed544ced4705a0e85dd91e84b031acb1307ff00d1bb8dd55850891e`；§12 GPT 审查边界写法与 §3/§9 体例已参照。
- **§0 待核对项：无**——本稿引用的 22 个 replacement 地址、P0 设计 #、SHA-256、commit、槽地址均已在来源文件中找到，无一处凭记忆写入；未发现与 P1/CORRECTION/P0 原文矛盾的引用。
- 提醒父侧（HANDOFF 滞后风险）：CORRECTION 轮 Minis 已在结果提交 commit `169594ea` 中自行更新 HANDOFF §1；本稿 §4 已写明推送 HANDOFF 前必须先读线上最新版，不得用本地旧副本直接覆盖。
- 提醒父侧（GPT 会话）：会话 15 为当前在用会话（054-P1-CORRECTION 审查与 054-P1 定点复审均在会话 15）；本稿送审继续用会话 15。
