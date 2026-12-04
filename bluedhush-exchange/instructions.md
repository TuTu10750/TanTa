# 任务 054 — Purify 净化中心只读设计（实施前置）

- task_id: 048 · task_revision: 054 · 类型：只读设计（不改代码、不编译、不产包）
- 前置：048-C 已评「阶段性通过，Purify 状态差分保留未闭合」；048-C1 已阶段性闭合（2026-12-05 00:49，GPT 会话 13）；本轮为 048-C P2 排序第 2 位（054 Purify）的实施前置设计，类比 048-C1 之于 050 Gallery。C1 闭合不自动批准本轮执行内容；本任务书须经 GPT 辩论到「方案可执行」后方可推送执行。
- 类型判定（只读设计，不是实施接线）：048-C §3.2 把 054 列为实施阶段，但其前置均未闭合——E-C14（486 条 NULL replacement 行为契约未定）、E-C05（purify_master gating 未证实）、E-C02（Purify 11 条 origImp=0 未逐条核验）、E-C15（types 未核验）、§2.2 安装器恢复未验证。无 DIRECT 或充分 CORROBORATED 证据的 key 不得直接指定模块并接线（048-C §1.3 第 5 项）；无契约不得接线（§2.1 第 3 项）。本轮只产设计与证据，不写 replacement、不恢复安装器、不编译、不产包。
- 修订：本稿为草稿 REV1（GPT 会话 13「需修改」裁决 2026-12-05 01:01，定点修订 2 项：§3 收紧 origImp=0 解阻标准、§4 明确本轮不裁定实施方案；原草稿 `task-048-054-draft.md` 不动）

## 0. 前置与基线

1. 本轮只交一个新文件 `results/task-048-054-design.md`，执行完**立即推 GitHub**（新立规：结果文件执行完立即推，不得等待 GPT 对结果的审查；GPT 对执行结果进行事后审查）。不得再写「不推/父侧推」。
2. 记录执行 commit 与源快照 SHA-256 作审计基线：本次 054 执行的仓库 commit、源码快照（project-sync tarball SHA-256）、`HushSettingsRows.inc` SHA-256、实际调查的源码路径；父侧行表 SHA-256 若不可直接读取标 UNKNOWN。**区分两个 commit：结果推送 commit 与 054 调查所依据的源码基线 commit；若两者相同，注明相同即可。**
3. 基线复核（DIRECT）：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / Purify 11 / Nearby 7）。均与 C-REV1/C-REV2 一致；漂移先记录、不强行凑平、不改冻结基线。
4. **设计内矛盾待实测裁决**：048-C §3.2 称 Purify「orig IMP：完整」，与 §0「Purify 11 条 origImp=0」及 E-C02 冲突；以 `HushPurify.m` 实测 `, 0 },` 计数为准，记漂移，不得采信任一表述。

## 1. Purify 36 开关逐项证据链

36 项全部骨架 NULL（C-REV2 行 26–61，行表行号见下）；注册默认值全 0（DIRECT，C-REV1 §2.3）；-54 真机逐项实际状态全 UNKNOWN（状态差分未闭合：无净化子面板截图、无设备配置导出，不得从默认值或主面板 36/36 计数反推 ON/OFF）；P1 摘要状态：35 ON，唯 `purify_ad_sdk_load` OFF（父侧既有证据摘要，非本轮 DIRECT）。

| 行 | key | 标题 | 行 | key | 标题 |
|---|---|---|---|---|---|
| 26 | purify_master | 净化总开关 | 44 | purify_welcome_pop | 欢迎奖励弹窗 |
| 27 | purify_splash_ad | 开屏广告与启动图 | 45 | purify_follow_card | 详情页关注卡片 |
| 28 | purify_feed_ad | 动态流广告 | 46 | purify_chat_emoji | 聊天大表情静止 |
| 29 | purify_nearby_ad | 身边列表广告 | 47 | purify_match_emoji_bar | 移除大表情发送栏 |
| 30 | purify_visitor_ad | 来访页广告 | 48 | purify_sensitive_alert | 敏感照片免提醒 |
| 31 | purify_banner | 全局横幅 | 49 | purify_passby_tip | 擦肩而过提示 |
| 32 | purify_float_layer | 身边页悬浮层 | 50 | purify_live_entry | 直播/服务入口 |
| 33 | purify_map_guide | 地图找人·引导弹窗 | 51 | switch_hide_discover_tab | 隐藏发现 Tab |
| 34 | purify_mine_ad | 我的页广告 | 52 | switch_hide_live_tab | 隐藏直播 Tab |
| 35 | purify_svg_ad | 动画广告位 | 53 | switch_hide_live_entry | 隐藏直播内容 |
| 36 | purify_safe_tip | 安全提示条 | 54 | switch_purify_mine_page | 我的页整体净化 |
| 37 | purify_new_nav_tag | 推广红点提示 | 55 | purify_mine_vip | 我的页 VIP 版块 |
| 38 | purify_blur_label | 模糊标签 | 56 | purify_set_items | 设置页精简 |
| 39 | purify_call_header | 会话列表通话入口 | 57 | purify_block_voice | 拦截语音房请求 |
| 40 | purify_session_card | 会话顶部卡片 | 58 | switch_block_live_request | 拦截直播请求 |
| 41 | purify_sensitive | 敏感内容优化 | 59 | purify_block_call | 拦截呼叫请求 |
| 42 | switch_hide_calling_ui | 隐藏呼唤界面 | 60 | switch_no_data_collect | 拦截事件上报 |
| 43 | switch_hide_purple_card | 隐藏紫色卡片 | 61 | purify_ad_sdk_load | 拦截广告 SDK 加载 |

结果文件须展开为完整 36 行证据表（行 / key / 标题 / 注册默认值 / -54 实际 / P1 摘要 / 消费者读取 / hook 登记对应 / 证据等级）。归属规则（048-C §1.3）：仅凭面板组名「净化中心」对应 → CANDIDATE，不得升 CORROBORATED，不得作为接线依据；多模块候选或证据冲突 → UNKNOWN；每项注明证据等级，不得把组名对应写成已证实归属。

## 2. Purify 260 条 hook 登记逐条契约表（E-C14）

逐条列出 `Modules/HushPurify.m` 的 `kHushPurifyHooks[]` 全部 260 条（048-C §0：260 条全 NULL），每行：宿主类 / 方法 / types / origImp / replacement（NULL）/ 对应开关 key（有则填，无则填 —）/ 契约字段 / 证据等级。契约字段按 048-C §2.1 第 3 项：方法签名及 types、参数 / 返回值 / 副作用、OFF 是否调 orig、ON 具体行为及是否调 orig 与调用次数、orig 不存在时处理、主线程 / 异步回调 / 对象生命周期。缺任一字段的 hook 记该字段 UNKNOWN 并列入缺口；**不得按方法名猜测 ON 行为**，无原版证据的契约字段一律 UNKNOWN，不得编行为。

- types 证据档：A. `objc_meta.txt` types 行；B. 宿主二进制 ObjC 类方法表；C. 登记表/源码显式 types 常量。无法确认记 UNKNOWN 并说明缺口（C1-REV1 同款规则）。
- `BDGlobalConfig is_open_pic_ban_save`（`HushPurify.m:49`，origImp 0x11bd50，NULL）属 260 条之一，照常列入；其与 watermark 闸门是否同一入口**无直接证据 → UNKNOWN，不合并**（C1 §3.2 已裁决）。

## 3. Purify 11 条 origImp=0 逐条核验（E-C02，解阻标准收紧）

**11 条以完整登记表逐行枚举为主**（`HushPurify.m` 的 `kHushPurifyHooks[]` 逐行核对）；`, 0 },` 文本搜索只作辅助核对，不得作为枚举主依据，避免文本模式漏项或误计；§0 第 4 项矛盾解决后以实测数为准。

**解阻标准（静态证据与运行时证据分离，缺一不可解阻）**：
- 静态对应证据：原版 dylib 静态反编译中找到对应方法、代码实现或地址——**仅作为原始实现对应关系证据，不得单独作为「可调用原始 IMP」的解阻依据**。
- 运行时可调用证据：目标运行环境中，确认对应 class/selector 的实际 IMP 存在、地址有效，且签名（types）与调用方式匹配，并确认调用约定与生命周期条件。
- 只有同时满足运行时可调用证据，才可将该项标记为「运行时原始 IMP 已证实」，方可解除阻塞（须贴证据）。
- 若本轮只获得静态实现对应关系，或无法取得运行时证据，则继续标记 **BLOCKED_ORIG_UNKNOWN**，不得进入接线实施，不得假定存在可调用的原始 IMP。
- 若运行时核验不属于本轮只读环境，明确记录「未进行运行时核验」，不得用静态证据替代。

## 4. purify_master gating 方案（E-C05，须 GPT 裁决）

1. **23 项清单对应**：从原版面板证据（P1 面板标签文档 `bluedhush-exchange/docs/p1-panel-labels.md` / `results/048S-panel-architecture/`）取出 purify_master 副标题原文列出的 23 项，逐项列出并映射到 §1 的 36 项 key；**23 项清单粗算得 24，差 1 待证实**——只记录差数，不得猜补缺失项，不得改写副标题原文。
2. **三选一 UNKNOWN**：purify_master 实际是改子项 / 仅 UI / 仅 gate，三选一保持 UNKNOWN（无运行时拨动证据）。
3. **两方案并列，不得默认其一**（048-C §2.3）：(A) 消费者读子项 key 时同时读 purify_master（总开关短路子项）；(B) 在 `isEnabled:` 层面面对 purify_master 做短路。逐方案列利弊与所需原版证据。**本轮只比较方案 A、B，并列列出所需证据、风险及待决问题，不选择实施方案，不形成接线指令。实施轮必须另行取得 GPT 对 gating 方案的明确裁决；裁决前 purify_master 与子项之间的运行时关系保持 UNKNOWN。**不得默认总开关存在即子项受其控制。

## 5. 安装器恢复条件只读验证（类比 C1 §2）

1. `HushInstallPurify`（`Modules/HushPurify.m`）是否调用 `HushPatch hookClass`，还是只计数循环（C1 查出 Gallery 只计数）；即使恢复安装器，260 条 hook 是否会被实际安装 → 只记录，不恢复。
2. entry 日志就绪：260 条均无 replacement（NULL），因此没有任何 entry 日志；恢复前必须先写 replacement 并首行补入口日志（铁规则 2）。未就绪项逐条计数。
3. 禁用原因追溯：`Tweak.x` 内 Purify 安装器被注释的行号与注释；查 git 历史 / 任务记录确认哪一轮、为定位什么问题禁用；查不到记 UNKNOWN，不得推测。
4. 恢复前置条件清单：①一次只启用一个模块安装器；②该模块内 replacement + entry 日志先补齐；③恢复后首要验收=entry 日志出现（测日志，不测功能）；④记录入口日志、初始化与回归，确认无回归再启用下一个；⑤一次全开不准；⑥失败只停该模块；⑦顺序与 048-C P2 一致（Gallery 首位，Purify 第 2 位）。
5. 本轮不恢复：未启用安装器、未改 Tweak.x、未编译（DIRECT：只读）。

## 6. 交付物

只交一个新文件：`results/task-048-054-design.md`（新文件；不得改写 task-048-c-design.md，不得改动其他结果文件）。内容：§0 基线与漂移（含 §0 第 4 项矛盾裁决）；§1 完整 36 行证据表；§2 完整 260 行契约表；§3 11 条 origImp=0 逐条核验；§4 master gating 两方案 + 23 项清单对应；§5 安装器恢复前置条件；§6 边界与冻结确认；§7 实施轮未闭合项清单。执行完立即推 GitHub（§0 第 1 项），并报告文件 SHA-256。

## 7. 边界

- 只读设计：不写 replacement、不恢复安装器、不改 Tweak.x、不改代码、不编译、不产包。
- R1 冻结不动（mapping、108 闭合、switch_image_save_menu OPEN）；AntiRecall 三文件零改动；不绕授权门禁；不碰 License 语义；不改产品面板代码；不为未归属 key 新建开关行。
- 61 条 origImp=0 仍逐条 BLOCKED_ORIG_UNKNOWN；Purify 11 条未经 §3 核验不得进入接线。
- 状态差分保留未闭合：-54 逐项实际状态 UNKNOWN，不得从默认值或 36/36 计数推导 ON/OFF；purify_master 三选一 UNKNOWN，不得默认。
- 不碰 P2 快滚（需新增 hook，未授权）、051 定位功能本体（只标依赖）。

## 8. 验收（GPT 审查标准）

**推送时序（统一口径，§0 与本节一致）：任务书须经 GPT 辩论到「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。**

1. 完整 36 行证据表已交付（不是只报数字）：默认值 DIRECT、-54 实际 UNKNOWN、P1 摘要注明为父侧摘要非 DIRECT、消费者状态与 hook 对应逐行有证据等级。
2. 完整 260 行契约表已交付：每行含宿主类、方法、types（有来源档或 UNKNOWN）、origImp、replacement 状态、对应开关、契约字段（缺项记 UNKNOWN，不得编行为）。
3. 11 条 origImp=0 逐条核验结论完整（以完整登记表逐行枚举为主，`, 0 },` 只作辅助核对）：静态对应关系与运行时可调用证据分开记录，仅运行时已证实方可解阻，其余仍 BLOCKED_ORIG_UNKNOWN；BLOCKED 项未被纳入接线范围；未进行运行时核验的如实记录，不得用静态证据替代。
4. master gating 两方案 + 各自所需原版证据已并列；23 项清单已逐项映射，差 1 只记录不猜补；三选一保持 UNKNOWN。
5. 安装器恢复前置条件已记录；本轮未恢复、未改 Tweak.x、未编译、未产包；R1 冻结、AntiRecall 零改动、image_save_menu OPEN 均保持。

## 9. 停止规则

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某 key 三源无法确认消费者 → 记 UNKNOWN，不得猜归属、不得凭空编实现（其余已闭合 key 继续）。
3. 设计需要改动 R1 冻结基线（mapping、108 闭合、switch_image_save_menu 状态）→ 停下并报告，不得擅自改动。
4. 设计需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
5. 设计需要改动 AntiRecall 三文件（-47 冻结）→ 停下并报告。
6. manifest.json / hooks_final.json / objc_meta.txt 在沙盒内找不到 → 对应子项记 UNKNOWN 并列入 P3，不得用记忆补数。
7. 109 / 116 / 136 对账对不上 → 先报告差数，不得强行凑平。
8. 设计需要新增 hook（超出 613 清单）→ 停下并报告（P2 快滚同类：新增 hook 须单独授权）。
9. 设计将无 DIRECT 或充分 CORROBORATED 证据的 key 直接指定模块并接线 → 停下并报告（048-C §1.3 第 5 项）。
10. 61 条 origImp=0 的登记未经逐条核验即进入接线实施 → 停下并报告（BLOCKED_ORIG_UNKNOWN 硬阻塞，048-C §2.1 第 4 项）。

## 附录：材料位置

- 048-C 设计：`results/task-048-c-design.md`（§0 基线、§1.3 归属规则、§2.1 契约、§2.2 安装器、§2.3 master、§3.2 P2 排序、§4 E-C02/E-C05/E-C14/E-C15）。
- C-REV1：`results/task-048-c-rev1.md`（§2.3 36 项差分表、§2.4 purify_master）。
- C-REV2：`results/task-048-c-rev2.md`（109 行分类表，行 26–61 = Purify 36）。
- C1 / C1-REV1：`results/task-048-c1.md`、`results/task-048-c1-rev1.md`（格式范本、types 证据档、安装器只读验证范本）。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`；宿主脱壳版 `/root/blued/`；类型编码 `/root/blued/objc_meta.txt`。
