# 任务 054-P0 — Purify 证据优先筛选（只读）

- task_id: 048 · task_revision: 054-P0 · 类型：只读证据筛选（不改代码、不编译、不产包、不新增 hook）
- 前置：054 已阶段性闭合（2026-12-05 08:43，GPT 会话 14「阶段性通过（只读设计阶段）」，054-REV1 结果 commit 8d8e521e，6,642 B，内容 SHA-256 dce79a59…，blob c0fa3beb…；E-C05 未闭合/P3，master 关系 UNKNOWN）；050 已阶段性通过（2026-12-05 09:35，GPT 会话 14「阶段性通过」，证据处置阶段；功能接线与真机实施尚未开始）。本轮为终极方案 §4 第 2 行（054 Purify）的证据优先阶段，按 GPT 09:35 路线，不直接进入 hook 接线实施。
- 本任务书须经 GPT 会话 14 审查至「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。
- 修订：本稿为 REV1（GPT 会话 14 2026-12-05 09:51 裁决「方案可执行」后修订：§6 deleteFlashListFromFile 核查由 5 项改为 6 项（types 单列第 3 项，GPT 第 4 问非阻断建议）；§10 验收第 5 项同步为 6 项；§13 填入 GPT 审查边界；其余按裁决接受）。GPT 裁决基于任务书要点及父侧核验说明，未逐字审查全文。GPT 复审通过后以本稿推送。

## 0. 前置与基线

1. **只交一个新文件**：结果文件 `results/task-048-054-p0.md`（本轮全部证据、筛选记录与候选清单）。**推送时序**：结果文件执行完**立即推 GitHub**并报内容 SHA-256（新立规，不得等 GPT 审查）；GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。本轮不产包（只读筛选，无成品包）。
2. **命名核对**：结果文件 `results/task-048-054-p0.md` 已按 HANDOFF §4 与既往轮次核对——HANDOFF §4 格式为 `results/task-XXX-<英文短名>.md`；054 用 `task-048-054-design.md`、054-REV1 用 `task-048-054-rev1.md`、050 用 `task-048-050.md`、R2 实施用 `task-048-r2-implementation.md`。本轮取 `task-048-054-p0.md`（task-048-<revision> 词干，与 054-REV1 结构一致）；若 GPT 要求加短名，改为 `task-048-054-p0-screening.md`，改动须记录。
3. **审计基线**：源码快照 `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`；`HushSettingsRows.inc` SHA-256 `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`；父侧行表 SHA-256 不可直接读取 → UNKNOWN。调查路径：工程源码 `/tmp/r2work/BluedHush`；宿主 7.50.3 脱壳二进制 `/tmp/imgc048/Blued`（C1-REV1 同款路径；若路径有变，记录实际路径）；原版 dylib `/root/bluedhush/`。记录执行时仓库 commit、结果推送 commit 与源码基线 commit（结果推送 commit 与源码基线不同源，须分别记录）。
4. **基线复核（DIRECT，与 054/050 一致，无新漂移方可继续）**：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / Purify 11 / Nearby 7）。漂移先记录、不强行凑平、不改冻结基线。
5. **054 / 054-REV1 / 050 结论逐项（本轮的全部出发点，以原文为准）**：
   - 054 设计（`results/task-048-054-design.md`，44,806 B，内容 SHA-256 `1990b6c9…`，blob `878a3e43…`，commit `fa8c73f1`）：§1 36 项全 CANDIDATE（行 26–61，注册默认值全 0 DIRECT，-54 实际全 UNKNOWN，消费者读取全工程 0 处限搜索范围，hook 对应无 key 级）；§2 260 条（205 B + 55 UNKNOWN types，replacement 全 NULL，对应 key 全「—」，契约除签名外全 UNKNOWN）；§3 11 条全 BLOCKED_ORIG_UNKNOWN；§4 23 vs 24 差 1 未定位、三选一 UNKNOWN、A/B 并列不选方案；§5 `HushInstallPurify` 为计数循环（`Modules/HushPurify.m:276–288`，未调 `HushPatch hookClass`），entry 日志 0/260，`Tweak.x:45` 注释「临时禁用，二分定位」原因 UNKNOWN；§0 设计内矛盾已裁决（048-C §3.2「orig IMP：完整」记漂移，以 11 条实测为准）。
   - 054-REV1（`results/task-048-054-rev1.md`，6,642 B，内容 SHA-256 `dce79a59…`，blob `c0fa3beb…`，commit `8d8e521e`）：四来源逐项核查均无 23 项显式名称清单（`docs/p1-panel-labels.md` 全文、`results/048S-panel-architecture/` 7 文件、`results/p1-key-mapping.md` 全文、其余 P1 材料，措辞限在所列文件/章节范围）；副标题原文「只开关本大类的净化细项（23 项；独立项不受控）」；结构规则推导 24 项 vs 所述 23 项，差 1 未定位不猜补；E-C05 未闭合/P3，master 关系 UNKNOWN，三选一 UNKNOWN，不选 gating 方案。GPT 08:43「阶段性通过（只读设计阶段）」，054 阶段性闭合。
   - 050 执行结果（`results/task-048-050.md`，10,748 B，内容 SHA-256 `a1d32248…`，blob `5194c1d5…`）：0/20 hook、0/5 开关接线，未改代码、未恢复安装器、未编译、未产 -55 包（按「无证据不接线」纪律的诚实负结果）；5 条 UIKit 方法的目标 ABI 降级（见 §1）；superclass 链 1 级终止（见 §2）；保存闸门 getter 类型 `i16@0:8`（B 档 DIRECT），orig IMP BLOCKED_ORIG_UNKNOWN，调用点为 AntiRecall `HushAntiRecall.m:525–539` 两个透传桩；`deleteFlashListFromFile` 登记在 `Modules/HushPurify.m:178`（见 §6）；安装器未恢复。GPT 09:35「阶段性通过」（证据处置阶段；功能接线与真机实施尚未开始）。
   - **GPT 09:35 路线（本任务书的直接依据，会话 14）**：不直接进入 054 的 hook 接线实施；先做 054 范围内的只读 P0 证据筛选，针对 36 个开关及 260 条 hook，找出有明确 Purify 功能依赖、消费者证据和可描述 ON 行为的候选项；对有证据的候选项，才进入后续实施审查；对没有证据的 hook，继续 UNKNOWN / 不接线，不要求全量 260 条都补齐后才能推进；如果 P0 仍没有任何 hook 达到接线条件，054 可以提交阶段性证据处置结果，但不得把 0 接线包装成 Purify 功能实施完成；不需要建立覆盖 Gallery 全部 20 条和 Purify 全部 260 条的全局只读大任务；Gallery 本轮处置完成、暂时封存，只把 superclass=0 作为一项定点元数据复核（见 §2），不重开全模块。
6. **终极方案 §4 第 2 行（本轮范围）**：054 Purify 证据优先筛选（36 开关 + 260 条 hook）；不接线、不恢复安装器、不编译、不产包。证据来源：054 设计；054-REV1；050；fkj 起步源码与姐妹工程；Enhancer 抽取报告；原版 dylib（048-IMG-C 所称 508 条 hook 表）；048-IMG-C/D。
7. **裁决点 5 的 3 条硬约束（终极方案 §5，GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §5 表，以 054 设计 §2 表为准）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。

## 1. 证据台账纠正（GPT 2026-12-05 09:35 裁决第 2 问，本轮先行纠正）

050 结果 §1.2 把 5 条 UIKit 方法的 types 记为 CORROBORATED（SDK 头文件推导），GPT 09:35 裁决：该等级不能按现有证据完整成立，目标方法 ABI 应降级为 UNKNOWN，SDK 签名本身保留为 CORROBORATED 参考证据。本轮按两层台账纠正如下（纠正记入本轮结果文件 §1，不重跑 050、不改 050 结果文件）：

| 证据对象 | 状态 | 依据 |
|---|---|---|
| `UIView.h` 中对应 UIKit 方法签名（didMoveToSuperview:240、layoutSubviews:251、setAlpha::304、setFrame::185、setHidden::307） | CORROBORATED | 050 §1.2 SDK 头文件推导：didMoveToSuperview / layoutSubviews `v16@0:8`；setAlpha: `v24@0:8d16`；setFrame: `v48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`；setHidden: `v20@0:8B16`（头文件是声明推导，不是运行时元数据） |
| 目标类 `BDPersonPrivacyAlbumCollectView` 的真实 superclass 链 | UNKNOWN | 050 §1.1：class_t.superclass=0，1 级终止，未能继续核查（复核见 §2） |
| 5 条 hook 在目标类上的方法归属 | UNKNOWN | 目标类 class_ro 无此方法（C1-REV1 / 050 一致）；未证明由该类或其继承链实现/继承 |
| 5 条目标 hook 的完整接线 ABI | UNKNOWN / 不接线 | 链未确认前不得把 SDK 同名方法的签名直接认定为目标 hook 的完整 ABI |

**措辞纪律**：结果文件中不得写「5 条 types 已确认（CORROBORATED）」为目标 ABI 结论；只能写已核查的事实——「SDK 签名 CORROBORATED，目标 ABI UNKNOWN」。050 结果 §1.2 的表述按此纠正。

**路径笔误修订记录（GPT 09:35 第 5 问）**：050 结果 §1.2 标题写 SDK 路径为 `/root/theos/iPhoneOS16.5.sdk/...`，正确路径为 `/root/theos/sdks/iPhoneOS16.5.sdk/...`（050 §1.2 正文实际路径）；属于文档路径笔误，仅记入修订记录，无须补做，不影响 SDK 签名内容及 050 不接线结论。

## 2. superclass=0 定点元数据复核（050 遗留，GPT 09:35 最小复核要求 4 项）

**背景**：050 §1.1：目标类 `BDPersonPrivacyAlbumCollectView` 的 class_t.superclass 原始值 = **0x0**（DIRECT：`Blued` 二进制 class_t +0x8 读取），核查级数 1 级，停在父类指针为 0。GPT 09:35：读数可疑，值得下一轮定点复核，但不应直接判定 Minis 读错；仅凭静态文件中 +0x8 读到 0，不能证明运行时真实 superclass 也是 NULL。可能原因（GPT 列举，不预设哪一项）：未完成的 dyld rebase / chained fixups、读取的 class_t 地址不正确、class_t 与 class_ro 混淆、目标类元数据本身存在特殊情况。

**复核 4 项（缺一不可，顺序执行）**：

1. **核对目标 class_t 地址及其来源，确认不是 class_ro 地址**：记录 class_t 地址的来源（`__objc_classlist` / `__objc_data` / 其他段）、地址计算过程与核对方法；若地址来源有误，记错误并重新定位。
2. **核对 class_t 布局和 superclass 字段偏移**：记录所用的 class_t 结构定义来源（运行时头文件或文档）、各字段偏移、superclass 字段确为 +0x8 的依据；若布局理解有误，记错误并纠正。
3. **若来自静态 Mach-O，检查相关 fixup / rebase 信息，区分文件原始值与运行时值**：记录检查的 fixup 段/条目、该地址是否在 rebase / chained-fixup 范围内、文件值 0 是否可能是未重定位的占位。
4. **若可获得只读运行时元数据，优先核对真实 superclass**：只读观察（不得为核验新增 hook 或改动冻结模块，见 §9）；记录运行时 superclass 的类名与核对方法；若无法获得，记 NOT_OBSERVED，不得用静态读数反推运行时值。

**判定**：4 项闭合且真实 superclass 确认 → 更新 §1 台账（链状态 + 方法归属）；任一项无法确认 → 链与归属继续 UNKNOWN，5 条方法继续不接线。复核结果不影响 050「阶段性通过」结论（已裁决），只影响台账。**本节只复核这一项元数据，不重开 Gallery 全模块**（GPT 09:35 路线）。

## 3. 筛选方法（三要素 + 漏斗）

**候选三要素（缺一不可，缺任一不列候选）**：

1. **功能依赖**：该 hook 的宿主方法服务于某个 Purify 面板功能（广告位 / 界面元素 / 入口与 Tab / 网络拦截四类，结构规则见 `docs/p1-panel-labels.md:159–160`）。可接受证据（至少一项，逐项注明等级）：
   - (a) 原版 dylib 同类/同选择子 hook 的 replacement 反汇编行为（DIRECT）；
   - (b) fkj 起步源码 / 姐妹工程同类/同选择子 hook 的原始实现（CORROBORATED，交叉证据）；
   - (c) Enhancer 抽取报告同类/同选择子 hook 的已反汇编行为（CORROBORATED，交叉证据；仅报告 §3 已反汇编的约 25 条，登记未分析项不算行为证据）；
   - (d) 宿主方法语义 + 宿主调用链（调用方与调用时机，DIRECT 限静态范围）。
   仅方法名含 ad / banner / splash 等语义相似不算充分证据，至多记为线索（CANDIDATE 以下），须另有 (a)–(d) 之一才升候选。
2. **消费者证据**：原版 dylib 内某 Purify 开关 key 的全局槽 xref 落在该 hook 宿主类/调用链区域（048-IMG-D 方法），或原版 dylib 的 hook 表 / replacement 内读该 key（DIRECT 限静态范围）。重建工程内 0 读取是已知基线（054 §1），不得把重建工程的 0 读取当作消费者证据缺失的唯一依据；原版槽 xref 是旁证，重建工程内已定位的消费者点才是未来接线依据（050 §3 同款规则）。找不到消费者证据 → 该 hook 不列候选。
3. **ON 行为可描述**：ON 时是否调 orig、调用次数、参数/返回值改写、副作用、线程与对象生命周期；逐字段写清，缺字段记 UNKNOWN。无原版证据的 ON 行为一律 UNKNOWN，不得编行为（054 任务书 §2 同款规则）。

**types 状态（单列记录，不属三要素）**：每条候选 hook 记录 types 现状（B / CORROBORATED / UNKNOWN，来源为 054 设计 §2 表）；UNKNOWN 的候选实施前须先按 C1-REV1 办法从宿主 class_ro 确认（050 §1 同款 ABI 前置）；链未确认时按 GPT 09:08 条件处理（SDK 推导 CORROBORATED，目标 ABI UNKNOWN 则不接线）。

**漏斗（顺序不可颠倒）**：

- **Pass 0 清单核对**：36 开关（054 设计 §1 行 26–61）+ 260 条 hook（054 设计 §2 #1–260）逐行核对，确认无漂移；漂移先记录、不强行凑平。
- **Pass 1 全量初筛（260 条，低成本，不反汇编）**：宿主方法语义 + fkj / Enhancer 交叉引用 + 原版 dylib hook 表（048-IMG-C 所称 508 条）有无同类/同选择子登记及 replacement 状态 → 每条记 PLAUSIBLE（有功能依赖线索，附线索来源）/ NOT_PLAUSIBLE（无线索，记原因）/ BLOCKED（11 条 origImp=0，见 §5；只确认状态，不进入候选）。
- **Pass 2 定点深查（仅 PLAUSIBLE）**：原版 key 槽 xref 分区 + 定点反汇编原版 replacement（只读，只反汇编该 hook 在原版内的 replacement 函数体，不扩大范围）→ 判定三要素 → CANDIDATE / UNKNOWN（记缺口）。
- **Pass 3 开关汇总（36 项）**：每开关列候选 hook 清单或无候选 + 缺口（缺口按三要素分项记录）；purify_master 交互 UNKNOWN（见 §11）。

**禁止事项**：不得按方法名猜 gating key；不得把 36 开关默认分摊到 260 条 hook 上；不得把 fkj / Enhancer 的行为直接当作 BluedHush 原版行为（交叉证据须标注来源与等级）；不得因发现登记就自动接线（登记 ≠ 功能证据）；不得新增 hook；不得为凑候选数量降低三要素标准。

## 4. 36 开关筛选

- **清单**：054 设计 §1 表（行 26–61），36 项全 CANDIDATE（仅凭组名），注册默认值全 0（DIRECT），-54 实际全 UNKNOWN，消费者读取全工程 0 处（限搜索范围），hook 对应无 key 级。逐项核对行号 / key / 标题与 054 设计 §1 一致（漂移先记录）。36 项 key：行 26 purify_master（净化总开关）、27 purify_splash_ad、28 purify_feed_ad、29 purify_nearby_ad、30 purify_visitor_ad、31 purify_banner、32 purify_float_layer、33 purify_map_guide、34 purify_mine_ad、35 purify_svg_ad、36 purify_safe_tip、37 purify_new_nav_tag、38 purify_blur_label、39 purify_call_header、40 purify_session_card、41 purify_sensitive、42 switch_hide_calling_ui、43 switch_hide_purple_card、44 purify_welcome_pop、45 purify_follow_card、46 purify_chat_emoji、47 purify_match_emoji_bar、48 purify_sensitive_alert、49 purify_passby_tip、50 purify_live_entry、51 switch_hide_discover_tab、52 switch_hide_live_tab、53 switch_hide_live_entry、54 switch_purify_mine_page、55 purify_mine_vip、56 purify_set_items、57 purify_block_voice、58 switch_block_live_request、59 purify_block_call、60 switch_no_data_collect、61 purify_ad_sdk_load（拦截广告 SDK 加载；P1 摘要仅本项 OFF，其余 35 项 ON；P1 摘要为父侧既有摘要，非本轮 DIRECT）。
- **每开关的筛选记录**：原版 key 全局槽 xref 情况（048-IMG-D 方法：槽地址、引用数、落区）；Pass 2 产生的候选 hook 清单；若无候选，记缺口（消费者证据缺失 / 功能依赖缺失 / ON 行为缺失，三选一或多选）。
- **purify_master（行 26）**：只筛消费者证据与候选 hook；master 与子项的运行时关系（E-C05/P3、三选一）不在本轮裁定（见 §11）；23 项清单差 1 未定位，不在本轮重议。
- **归属规则（048-C §1.3 沿用）**：仅凭面板组名「净化中心」对应 → CANDIDATE，不得升 CORROBORATED；多模块候选或证据冲突 → UNKNOWN。
- **注意**：054 §1 的「消费者 0 处」只限重建工程搜索范围（GPT 01:27 裁决），不得扩大为全工程/原版绝对不存在；P0 的消费者证据须在原版 dylib 内另行核查。

## 5. 260 条 hook 筛选

- **清单**：以 054 设计 §2 表（#1–260，`results/task-048-054-design.md`，commit `fa8c73f1`，内容 SHA-256 `1990b6c9…`）为准；逐条处置结论：CANDIDATE / UNKNOWN（记缺口）/ NOT_PLAUSIBLE（Pass 1 无功能依赖线索）/ BLOCKED_ORIG_UNKNOWN（11 条，见下）。结果文件须交完整 260 行处置表（不是只报数字），每行含：宿主类、方法、types（档）、origImp、Pass 1 线索、Pass 2 三要素判定、处置。
- **11 条 origImp=0（054 设计 §3，全 BLOCKED_ORIG_UNKNOWN）**：`BDMsgSessionDeletedTipView showIfNeed`；`BDProgressHUD showWithStatus:`；`BDTabBarItem layoutSubviews`；`GJPHPickerController p_updateAlbumSelected:`；`SVProgressHUD showWithStatus:`；`UICollectionViewCell layoutSubviews`；`UITableView setDataSource:`；`UITableView setDelegate:`；`UITableViewCell layoutSubviews`；`UIViewController viewDidAppear:`；`UIWindow makeKeyAndVisible`。本轮只确认其 BLOCKED 状态未变（静态对应仍 UNKNOWN、未进行运行时核验），不解阻、不列候选；运行时 IMP 核验不在本轮范围（054 §3 同款标准：静态对应关系不得单独解阻）。
- **预识别的筛查锚点（须逐条按 §3 三要素验证，不得预设为候选）**：
  - SVGA 三条 #119–121 + #97：见 §7。
  - `deleteFlashListFromFile` #165：见 §6。
  - `BDGlobalConfig is_open_pic_ban_save` #36（types `q16@0:8`，origImp 0x11bd50，`HushPurify.m:49` 登记）：与 watermark 闸门是否同一入口 UNKNOWN（C1 §3.2 沿用，050 §4 沿用），不合并；本轮只筛查，不裁定归属。
  - fkj 交叉证据组（`BluedHook-main/Tweak.xm`，12 组 hook 原始实现）：开屏广告（`AppDelegateModel showSplashAd:`）、身边广告（`setAdmsArray:` / `setOriginUserAdsArray:` / `insertBigMapAndOperation…`）、相亲横幅（`BDDatingListHeaderView`）、广告轮播（`BDAdPicturesCarouselView setAdDataArray:`）、身边列表广告过滤（`BDNearbyInsertFloor`、`SearchUsersData is_ads`）、底栏净化（移除 Live / Discover Tab）。逐条核对 260 表中有无同类/同选择子登记，记交叉引用，不自动升候选。
  - Enhancer 交叉证据（`enhancer-key-materials.md` §3.6）：SVGA 三条条件拦截（已反汇编 DIRECT）；开屏 `isNeedShowSplashAd → NO` 是最简契约（见该报告 §3.6）；`BDMineSVGAFloatView` 不在 Enhancer hook 表内（485 条中无此条，DIRECT）。
- **55 条 UNKNOWN types（054 设计 §2）**：本轮只为 Pass 2 产生的候选 hook 确认 types（C1-REV1 办法：宿主 class_ro；不在目标类 class_ro 时按 GPT 09:08 条件走 superclass 链 + SDK 推导，CORROBORATED）；非候选 hook 的 types 保持 UNKNOWN，不全量补。

## 6. deleteFlashListFromFile 只读核查（GPT 09:35 第 4 问，054 待办）

- **对象**：`BluedFileCache deleteFlashListFromFile`（类方法），054 设计表 #165（types UNKNOWN，origImp 0x5a134，replacement NULL，对应 key「—」）；重建工程登记 `Modules/HushPurify.m:178`（050 §5 DIRECT）；Enhancer 对照：replacement 0x82530，orig slot 0x173d28，`HeIsSnapImgToNormalEnabled` 或 `HeIsSnapVideoToNormalEnabled` 任一开 → 直接 return 不删文件（`enhancer-key-materials.md` §3.5 DIRECT，hook 表行 428）。
- **核查 6 项（逐项记录，缺项记 UNKNOWN；GPT 09:51 建议：types 由原第 2 项拆出单列第 3 项）**：
  1. **真实功能归属**：该登记属于 Purify 模块（`HushPurify.m:178`）还是另有归属；与 5 个 Gallery 开关、36 个 Purify 开关的关系。
  2. **当前 origImp 状态及 replacement 状态**：origImp 0x5a134 的可调用性按 054 §3 解阻标准核验（未满足前 BLOCKED_ORIG_UNKNOWN）；replacement NULL 现状。
  3. **types 与 ABI 证据（GPT 09:51 建议单列，原第 2 项内含 types 现状，REV1 拆出）**：types 现状（054 设计表记 UNKNOWN，P0 按 C1-REV1 办法核查宿主 class_ro 有无该类方法）；若不在目标类 class_ro，按 GPT 09:08 条件走 superclass 链 + SDK 推导（CORROBORATED，目标 ABI UNKNOWN 则不接线）。
  4. **是否与闪照转正常相关**：原版 dylib 内该方法的 hook 登记与 replacement 行为（只读反汇编）、fkj / Enhancer 对照、宿主调用链。
  5. **是否存在已登记但未接线的状态**：重建工程登记现状（已登记、replacement NULL）与原版登记现状的对照。
  6. **是否有证据证明它受某个 Purify 开关控制**：原版 key 槽 xref / 原版 replacement 内读 key 情况；无证据 → UNKNOWN，不得默认为某开关的门禁 key（050 §5 同款规则：`switch_legacy_auto_import` 是导入闪照，不是闪照转正常）。
- **禁止**：不得因发现登记就自动接线；不得新增重复 hook；`BLUEDHOOK_VIDEO_URL` 标记只在确认对应功能及调用点后补，不得先加标记再找功能（050 §5 同款规则）。

## 7. SVGA 三条定点核查（#119–121 + #97，§3 三要素验证，不选契约）

- **对象**：#119 `playWithResource:bundle:completion:`（origImp 0x14d594，types `v40@0:8@16@24@?32`）；#120 `playWithURLString:completion:`（origImp 0x14d684，types `v32@0:8@16@?24`）；#121 `startAnimation`（origImp 0x14d4b0，types `v16@0:8`），宿主类均为 `BDSVGAAnimationView`；#97 `BDMineSVGAFloatView initWithFrame:`（origImp 0x13c6a4，types `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`）。（以上均引自 054 设计 §2 表。）
- **交叉证据（两份，均须记录，不得只取一份）**：
  - fkj 姐妹工程（`Blued-main/Tweak.xm`，985 B）：三条方法拦截即直接 return 不播放（无条件）；过滤 Blued 与极速版双包名。
  - Enhancer（`enhancer-key-materials.md` §3.6，DIRECT；hook 表行 377–379：replacement 0x6b884 / 0x6b960 / 0x6b80c，orig slot 0x173320 / 0x173328 / 0x173318）：三条条件拦截——`HeIsNoChatBigEmojiEnabled` 开 **且** 响应链含 `BDMessageViewController` / `PrivateChatViewController` 时才不播放（「关闭聊天大表情动画」）；`playWithResource:` / `playWithURLString:` 释放参数直接 return；`startAnimation` 尾调 `stopAnimation`。Enhancer hook 表（485 条）中无 #97 `BDMineSVGAFloatView`。
  - 终极方案 §5 裁决点 1（GPT 02:39）：Enhancer 条件版是当前选择的参考行为，不等于已证实为 BluedHush 原版行为；两边原版 replacement 均为 NULL 骨架，不能把 NULL 当作原始逻辑；「聊天外动画广告仍在」只作后续调查线索，须先确认该动画确实属于这三条 hook 的职责范围，避免扩大拦截范围。
- **核查要求**：三条 + #97 逐条按 §3 三要素验证（功能依赖：`purify_svg_ad` 行 35「动画广告位」与聊天大表情动画的归属；消费者证据：原版槽 xref；ON 行为：两份交叉契约分别记录，不得合并为一条）；#97 无 Enhancer 对照，记「Enhancer 无此条」。
- **本轮不选契约**：条件版与无条件版并列记录，实施轮另行取得 GPT 裁决（054 设计 §4.3 同款规则）；裁决前 SVGA 契约保持未选。

## 8. 交付

- **只交一个新文件**：结果文件 `results/task-048-054-p0.md`。内容：§0 基线复核与漂移；§1 证据台账纠正记录（含两层台账表 + 路径笔误修订记录）；§2 superclass=0 复核记录（4 项逐项结论）；§3 筛选方法执行记录（漏斗各 Pass 统计）；§4 36 开关逐项筛选表；§5 完整 260 行处置表（每行含三要素判定证据，缺项记 UNKNOWN）；§6 `deleteFlashListFromFile` 核查记录（5 项逐项结论）；§7 SVGA 定点核查记录；§8 候选清单（满足三要素的 hook，每条附 gating key、消费者点、ON 行为、types 状态；0 候选时明写「本轮 0 候选」并列阻塞原因）；§9 证据台账更新（裁决点 5 第 3 条：本轮结束后更新，未分析项保持 UNKNOWN）；§10 边界与冻结确认；§11 未闭合项清单。执行完立即推 GitHub，并报告文件内容 SHA-256（**内容 SHA-256，不是 git blob SHA**；核对以内容 SHA 为准）。
- 不得改写 054 / 054-REV1 / 050 / C1 / C1-REV1 结果文件，不得新建其他结果文件。
- HANDOFF 更新：本轮推送须随同一推送更新 `bluedhush-exchange/HANDOFF.md` 第 1 节（当前任务改为 054-P0，记录执行结果与 GPT 裁决；同时补记 050 执行结果与 GPT 09:35 裁决——本地 HANDOFF 副本最后更新为 09:15，尚未记录 050 结果）；HANDOFF 是唯一接手档案，每做完一次任务就更新。

## 9. 红线

- 只读证据筛选：不写 replacement、不恢复安装器、不改 `Tweak.x`、不改代码、不编译、不产包。
- 不绕授权门禁；不碰 HushLicense（049 的 6 门禁开关与本轮无关，Purify 36 开关均非门禁）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；不为未归属 key 新建开关行；不改产品面板代码。
- 不碰 050 / 056 / 055 / 052 / 053 / 057 / 058 及 051（一次一个任务；保存闸门登记在 AntiRecall 内，属 -47 冻结，本轮不碰；`is_open_pic_ban_save` 只筛查不接线）。
- AntiRecall 三文件零改动（-47 冻结）；不为核验新增 hook 或改动冻结模块（§2 第 4 项同款限制）。
- 原版 dylib 与老师材料（fkj / Enhancer / FakeGPS / FakeTools / eric deb / 注入包 / Surge 脚本）绝不推公开仓库；只读核查，不安装、不运行、不改动。
- 不新增 hook（超出 048-C 605 清单的 hook 须单独授权；`deleteFlashListFromFile` 已在 605 清单内（054 设计表 #165），核查不新增）。
- 不把 0 候选包装成 Purify 功能实施完成；候选清单是实施轮的输入，不是实施结论。
- 结果文件执行完立即推 GitHub 并报内容 SHA-256（不得等 GPT 审查）。

## 10. 停止规则与验收

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某 hook 的 gating key / 消费者证据 / ON 行为三源无法确认 → 该 hook 记 UNKNOWN 不列候选，不得猜归属、不得凭空编实现（其余 hook 继续筛选）。
3. 某 hook 的 origImp=0 → 保持 BLOCKED_ORIG_UNKNOWN，不解阻、不列候选（运行时核验不在本轮范围）。
4. 筛选需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
5. 筛选需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
6. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
7. 需要为核验新增 hook 或改动冻结模块（§2 第 4 项）→ 停下并报告，不得擅自做。
8. master gating 方案需要本轮裁定 → 停下并报告（E-C05/P3 不在本轮裁定，见 §11）。

**验收（GPT 审查标准）**：

1. §1 两层台账纠正已落实（目标 ABI UNKNOWN，SDK 签名 CORROBORATED，链与归属 UNKNOWN）；路径笔误已记入修订记录。
2. §2 superclass=0 复核 4 项逐项有结论（确认 / 仍 UNKNOWN + 缺口 + 复核方法记录）。
3. §4 36 开关逐项有筛选记录（候选 hook 清单或缺口三要素）。
4. §5 完整 260 行处置表已交付（CANDIDATE / UNKNOWN / NOT_PLAUSIBLE / BLOCKED_ORIG_UNKNOWN 四类齐全，每行有判定依据；未按方法名猜 key，未分摊开关）。
5. §6 `deleteFlashListFromFile` 6 项逐项有结论。
6. §7 SVGA 三条 + #97 逐条有三要素验证记录，两份交叉契约分别记录，未选契约。
7. §8 候选清单完整（三要素证据 + types 状态）；0 候选时明写「本轮 0 候选」并列阻塞原因，不得包装成实施完成。
8. 本轮结束后证据台账已更新（裁决点 5 第 3 条）；未分析项保持 UNKNOWN。

## 11. 本轮不裁定事项

- E-C05/P3 与 purify_master 三选一（改子项 / 仅 UI / 仅 gate）：054-REV1 已定为未闭合/P3，本轮不重议、不选 gating 方案；23 项清单差 1 未定位，不重议。
- SVGA 契约选择（条件版 vs 无条件版）：属 054 实施轮，本轮只核查不选方案。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §5 的 260 条 + §4 的 36 开关，不以 605 为分母。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。
- Gallery E-C14（20 条 gating key 与 ON 契约）：050 已封存，本轮不补；仅 §2 superclass=0 定点复核例外。
- 11 条 origImp=0 的运行时 IMP 核验：不在本轮范围，须另立运行时核验（054 §3 同款标准）。

## 12. 待 GPT 裁决的问题清单（本稿送审时一并提交；获批的执行边界按 054-REV1 §6 / 050 REV1 §13 写法补入本任务书并以 REV1 推送）

1. §3 的漏斗（Pass 0 清单核对 → Pass 1 全量初筛 → Pass 2 仅 PLAUSIBLE 定点深查 → Pass 3 开关汇总）与三要素标准（功能依赖 + 消费者证据 + ON 行为可描述，缺一不可）是否可接受为 P0 筛选方法？还是 GPT 要求调整初筛范围或要素门槛？
2. §3 的三要素中，消费者证据限定为原版 dylib 内 key 槽 xref / 原版 hook 表内读 key（重建工程 0 读取只作基线）是否充分？还是 GPT 要求另加宿主调用链等证据类型？
3. §2 的 superclass=0 复核 4 项（地址来源、布局偏移、fixup/rebase 区分、只读运行时核对）是否足够？还是 GPT 要求补充其他核查项？
4. §6 的 `deleteFlashListFromFile` 核查 5 项是否足够？types 现状是否应作为第 6 项单列，还是如草稿所写并入第 2 项？
5. §8 的 0 候选处理（明写「本轮 0 候选」并列阻塞原因，不包装成实施完成）是否可接受为本轮阶段性结果？还是 GPT 要求 0 候选时必须先补做其他证据工作？
6. §7 的 SVGA 核查（两份交叉契约分别记录，本轮不选方案）是否可接受？还是 GPT 要求 P0 直接选定一版契约供实施轮使用？

## 13. GPT 审查边界（2026-12-05 09:51，会话 14「方案可执行」，REV1 已落实）

本次裁决基于父侧提交的任务书要点及核验说明，GPT 未逐字审查 35,967 B / 203 行全文（GPT 原话）；批准的是任务书的范围、方法与边界，不预授权 hook 接线实施。

1. 三要素与漏斗：可接受，不扩大初筛范围；三要素缺一不可，方法名相似只能作检索线索；任务书不必全文复现 260 行表，但须明确引用 054 设计 §2 的准确表格及基线版本，执行时以该表完整 260 条为唯一初筛清单，结果文件交付完整 260 行逐项处置表，不得漏项、不得用汇总数字代替逐项结果。
2. 消费者证据：限定为原版 dylib 内 key 槽 xref / 原版 hook 表内读 key，充分，不强制增加宿主调用链；结果须记录消费者的具体位置与证据类型，不能只写「有 xref」或「hook 读取」；xref 只能证明地址引用、不能证明实际读取或控制行为时，降级为线索，不满足消费者证据闭合；重建工程 0 读取是基线事实，不能反向证明原版没有消费者；宿主调用链不是本轮强制项，候选成立仍缺宿主层语义时留待后续实施前核验。
3. superclass=0 复核：4 项基本充分，不扩大成 Gallery 全面复查；复核结果须分别记录静态原始值、fixup 处理情况和运行时值，不能把某一层的「0」直接解释为「无父类」或「Minis 读取错误」；运行时读取不可行时，允许明确记录 UNKNOWN 并说明阻塞原因，不得因此扩展到其他 Gallery 方法、增加 hook 或重开 E-C14。
4. deleteFlashListFromFile：5 项核查内容足够；GPT 建议将 types 从第 2 项拆成独立第 6 项便于审计（REV1 已落实，§6 现为 6 项：1 归属、2 origImp/replacement 现状、3 types 与 ABI 证据、4 是否与闪照转正常相关、5 已登记但未接线状态、6 是否受某 Purify 开关控制）；登记不等于已接线，origImp 非零不等于功能已启用，不得自动新增 hook 或重复注册。
5. 0 候选：可接受，不要求自动追加其他证据工作；结果须明确写「本轮 0 候选；未进入 hook 接线或功能实施阶段」，并逐项列出未通过或阻塞的原因；不得把「0 候选」包装成 Purify 已实施、已恢复或已完成，不得为凑候选降低三要素门槛；后续是否补证由结果中的具体阻塞证据决定，不在 P0 任务书中预设必须继续扩大调查。
6. SVGA：两份交叉契约分别记录，本轮不选方案，可接受；P0 不应直接选定实施契约；不能仅凭 Enhancer 条件式实现推断 BluedHush 原版必须采用同一条件，也不能因 fkj 存在无条件版本就直接认定其为正确契约；SVGA 契约选择留到实施前，结合原版证据、宿主行为及明确的验收预期另行裁决。

执行边界（须保持原样）：只读，不改代码、安装器或 Tweak.x；不编译、不产包；不触碰 R1 与 -47 冻结范围；不碰 License，不扩展其他模块；不新增 hook，不解阻 11 条 origImp=0；55 条 UNKNOWN types 仅在候选筛选通过后定点确认，不进行全量 ABI 追查；36 个开关逐项筛选，purify_master 只筛选，不裁定三选一；deleteFlashListFromFile 作为 054 范围内独立核查对象，不自动认定 Gallery 或 Purify 功能归属；执行后只交付规定结果文件，立即推送并报告内容 SHA-256；HANDOFF 同次更新。

## 附录：材料位置

- 终极方案：`~/workspace/goals/bluedhush/files/BluedHush-终极方案-2026-12-05.md`（§4 第 2 行 = 054 Purify；§5 裁决点 1/4/5；§6 终极验收 GPT 修订）。
- 054 设计：`results/task-048-054-design.md`（commit fa8c73f1，44,806 B，内容 SHA-256 1990b6c9…，blob 878a3e43…；§1 36 开关表、§2 260 条表、§3 11 条 BLOCKED、§4 master、§5 安装器）。
- 054-REV1：`results/task-048-054-rev1.md`（commit 8d8e521e，6,642 B，内容 SHA-256 dce79a59…，blob c0fa3beb…；E-C05 未闭合/P3）。
- 050 执行结果：`results/task-048-050.md`（10,748 B，内容 SHA-256 a1d32248…，blob 5194c1d5…；§1 superclass=0、§5 `deleteFlashListFromFile` 在 `HushPurify.m:178`）。
- 050 任务书 REV1：`~/workspace/goals/bluedhush/hidden_files/task-048-050-draft-rev1.md`（§13 GPT 审查边界写法范本；§0 命名核对写法范本）。
- 048-C 设计：`results/task-048-c-design.md`（§4 接线契约、§6 E-C02/E-C05/E-C14/E-C15）。
- 048-IMG-C/D：`results/task-048-img-c.md`、`results/task-048-img-d.md`（原版 508 条 hook 表；保存链路；闸门 getter 契约；key 槽 xref 方法）。
- Enhancer 抽取：`~/workspace/goals/bluedhush/hidden_files/enhancer-key-materials.md`（110,928 B；§3.5 `deleteFlashListFromFile`、§3.6 SVGA 条件拦截；hook 表 485 条，行 377–379 SVGA、行 428 `deleteFlashListFromFile`）。
- fkj 起步源码：`~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`（12 组 hook 原始实现）；姐妹工程 `~/workspace/bluedhush-work/bluedhook-candidates/batch2/Blued-main/Blued-main/Tweak.xm`（985 B，SVGA 无条件拦截）。
- 054 任务书（格式范本）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-draft-rev1.md`；054-REV1 任务书（§6 GPT 边界写法）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-rev1-draft.md`。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`；宿主脱壳版 `/root/blued/`（054 设计调查路径 `/tmp/imgc048/Blued`）。

## 核对记录（本稿机械核对，子代理执行）

- 054 设计文件：44,806 B（实测），§2 表行计数 307 = §1 36 行 + §2 260 行 + §3 11 行，与「36 / 260 / 11」一致；SVGA #119–121 origImp 0x14d594 / 0x14d684 / 0x14d4b0、#97 origImp 0x13c6a4、`deleteFlashListFromFile` #165 origImp 0x5a134（types UNKNOWN）、`is_open_pic_ban_save` #36（types `q16@0:8`，origImp 0x11bd50）均与 054 设计 §2 表逐行一致；11 条 BLOCKED 名单与 §3 表逐行一致；`HushInstallPurify` 位置 `Modules/HushPurify.m:276–288`、`Tweak.x:45` 与 §5 一致；36 开关行 26–61 与 §1 表逐行一致（key 与标题全对，`purify_ad_sdk_load` 为唯一 P1 摘要 OFF 项）。
- 054-REV1 文件：6,642 B（实测）；050 执行结果文件：10,748 B（实测）。
- Enhancer 报告：110,928 B（实测）；§3.5（行 751）、§3.6（行 778）节号一致；hook 表行 377–379 SVGA（replacement 0x6b884 / 0x6b960 / 0x6b80c，orig slot 0x173320 / 0x173328 / 0x173318）、行 428 `deleteFlashListFromFile`（replacement 0x82530，orig slot 0x173d28）与本稿 §6/§7 引用一致；报告行 789 称「054 设计表 #119–121 就是这三条，#97 不在 Enhancer hook 表里」与本稿 §7 一致。
- fkj 姐妹工程 `Tweak.xm`：985 B（实测，路径 `batch2/Blued-main/Blued-main/Tweak.xm`）；起步源码 `BluedHook-main/Tweak.xm` 路径存在。
- HANDOFF §4：命名规则 `results/task-XXX-<英文短名>.md` 确在 §4「工作流程」内；结果文件 `results/task-048-054-p0.md` 符合该格式与既往词干（054 `task-048-054-design.md`、054-REV1 `task-048-054-rev1.md`、050 `task-048-050.md`）。
- 发现的出入（1 项，均已在本稿内处理）：
  1. 054 设计 §4.3 行 357 写 `is_open_pic_ban_save`「:49」——经核对，该「:49」指 `HushPurify.m:49` 登记行，不是 054 设计 §2 表的行号（表内为 #36）。本稿 §5 一律写「#36（`HushPurify.m:49` 登记）」，避免行号混淆。
- 提醒父侧（HANDOFF 滞后）：本地 HANDOFF 副本（`~/workspace/tanta-clone/bluedhush-exchange/HANDOFF.md`）最后更新为 2026-12-05 09:15，§1 仍记 050 为「已推待执行」，尚未记录 050 执行结果（10,748 B，SHA a1d32248…）与 GPT 09:35「阶段性通过」裁决；054-P0 推送时须随同一推送补记 050 结果与裁决（本稿 §8 已写明）。
