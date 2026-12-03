# 任务 048 — 执行记录（含轮次历史索引 + 第四轮 C）

## 轮次历史索引（4C-D，简洁；git 保留完整原始记录）
- **第一轮**（P0/P1受阻/P2定义）：P0 备份完成（project-48.tar.gz，SHA `e46c1f131cf339477ddcd7f468c8e97d1c3846a03f1633cfc54367f32da8a86d`，已推 project-sync/，不覆盖-38）；P1 因当时无原版源受阻（未编造）；P2 定义指标未实现。关键教训：不得按 key 直译。仍有效限制：P0 已闭合不重复备份。
- **第二轮**（commit 032f456）：曾按 key 直译 65 项被 GPT 否 → 回滚；随后获原版源 `docs/p1-panel-labels.md`。教训：不许按 key 猜。仍有效：映射须以 docs 为唯一来源。
- **第三轮**（commit 162e468）：交付完整 116 行映射表 `results/p1-key-mapping.md`（唯一 67 / 候选 19 / 未匹配 30），未填代码未编译。
- **4A**（commit fc9fc4f、96bf26d）：只读核对——spoof 冲突裁决（version_spoof↔spoof_lite 冻结，剔除 version_spoof）、read_receipt 维持「悄悄查看」唯一、可填 66、P2 四项只读（无免 hook 路径，需新增 hook）、定时核对、旧表 p1-key-label-mapping.md 加 superseded 标注。
- **4B**（commit aebf025）：填 66 项唯一标题（来源 p1-key-mapping 唯一列）+ diff 审计（136 行 key 零改/仅 66 title 变/AntiRecall 三文件零变更）+ 编 -51 试包（deb 103258 SHA `bf3be3e4…`，dylib 439488 SHA `fd97266a…`）推 builds。真机验收不通过（见 4C 背景）。
- **4C**（commit 93f076d 任务书；本轮只读调查）：见下。

仍长期有效的限制：-47 冻结；AntiRecall 三文件零改动；66 已填不改；30 未匹配保持原值；spoof 冻结；不启动 049；P0 已闭合。

## 第四轮 C 节（task_id=048 / task_revision=4C，只读调查，不改代码/不编译/不产包/不推 builds）
> 完整裁决与审计见新建 `results/task-048-4c-adjudication.md`；本节为摘要。

### 背景
4B 真机验收（Arue 12:13–12:14 视频）不通过：①约 50 行仍英文 key（与 4B TODO=50 一致）；②面板单层长列表，与原版 9 组入口+子面板结构差距大；③虚拟定位等功能点不开（行点击无子面板/选择器）。

### 4C-A 19 项候选裁决（结论：升级唯一 0 项 / 需新证据 18 / spoof_lite 冻结 1（19候选=18+1；version_spoof 另计）/ 保留 0）
- 事实（已证实）：19 候选 key 绝大多数仅为 HushKeys/HushConfig 配置键定义，**无功能实现代码**；docs 对应标签多为操作/数值行或与相邻 key 语义重叠，缺 key↔标签直接对应。
- 故 18 项判「需新证据」，缺：①原版 key↔标签直接对应表；②工程各 key 功能实现代码。争用对（image_save_menu/watermark、chat_emoji/match_emoji_bar、hide_live_entry/purify_live_entry）一并需新证据。spoof_lite/version_spoof 继续冻结。逐项见 4c-adjudication.md 表。

### 4C-B 交互审计（已证实）
- `didSelectRowAtIndexPath` **为空**（仅 deselectRow）→ 点击任何行无动作。
- 所有行统一渲染为开关（showSwitch:YES），无操作行/选择器/子面板/导航。
- `Modules/HushLocation.m` 为 hook 登记骨架，replacement=NULL，注释「替换函数待实现」→ 定位功能未实现；virtual_location/altitude_sim/location_sim 仅配置键、无实现。
- 归属：虚拟定位等**主要是功能未实现（051 定位）**；"行点击无子面板/无长按选址"属 UI 入口缺失（048），但底层功能未实现时单做 UI 入口无实效。开关状态可存取但无消费者。

### 4C-C 三份清单
1. 标签缺口：可填 0；需新证据 18；spoof_lite 冻结 1（version_spoof 另计）；30 未匹配保持原值；66 已填不改。
2. 交互故障：①didSelectRow 空（048 UI）；②全行当开关无操作/选择器（048 UI 接线）；③虚拟定位/海拔/位置功能未实现（051）；④无长按选址入口（048，依赖051）。
3. 架构差异：原版 9 组入口+子面板 vs 工程单层平铺 10 组、无二级导航/返回路径 → 属独立「面板架构任务」，4C 不实施重构。

### 复核
- 本轮无代码修改、无 inc 变更、未编译、未产 -51/新包、未推 builds；AntiRecall 三文件零改动；-47 冻结；不启动 049；P0 已闭合。
- `.last_task` 保持 task-048（4C 为同号新 revision，按 task_id+revision 识别，未改 .last_task 触发）。
- 结论：4C 只读调查完成；4A 升级 0 项，交互问题主体归 051/架构任务；后续按 Muse/GPT 决定（补证据、或转 051/架构任务）。


## 第四轮 S 节（task_id=048 / task_revision=048-S，只读设计，不改代码/不编译/不产包）
> 完整设计见 `results/048S-panel-architecture/` 下 01–07 七个文件；本节为索引与摘要。

### 第0步 4C 统计补正（已完成）
- 已按 GPT 裁定补正：19 项候选 = 18 项需新证据 + 1 项 spoof_lite 冻结；switch_version_spoof 冲突冻结另计、不入 19 候选统计。已同步修正 task-048-4c-adjudication.md 与 ui-wrap-up 4C-A 节（原“17”改为“18”、spoof 说明修正）。

### 交付物（results/048S-panel-architecture/）
1. **01-main-panel.md**：主面板 9 组入口（组名/副标题/计数，docs 已证实）+ 搜索框；布局视觉参数标未确认；工程当前为单层平铺 10 组（差异表）。
2. **02-subpanel-inventory.md**：9 组子面板逐项清单，**强制四列**（原版行类型/工程当前/目标/差距）；原版 SwitchRow≈109/ActionRow≈20/SelectorRow≈2+选址2/InfoRow2；**工程当前全部渲染为 SwitchRow（已证实）**。
3. **03-navigation-map.md**：原版 主→9子面板→二级弹层/名单页 逻辑树（部分证实+推断）；工程当前单层无导航（didSelectRow 空）。
4. **04-key-state-mapping.md**：UI项→key→读(HushConfig)→写(NSUserDefaults)→消费者(Module)；证据等级；**UI状态≠功能生效**（多数开关显示/持久化=是，消费者/行为=否，因 Module replacement=NULL）；spoof 等争用保留；虚拟定位依赖 051。
5. **05-entry-compatibility.md**：底栏长按/悬浮球/宿主深链当前均开单一面板；改 9 组子面板后仍兼容开主面板；直达子面板需后续参数化；地图长按属 051。
6. **06-unknowns-and-conflicts.md**：未证实（布局数值/交互/key↔标签直接对照/功能消费者全貌/默认值/深链）、冲突（spoof、watermark×image_save_menu、chat_emoji×match_emoji_bar、hide_live_entry×purify_live_entry）、缺证清单。
7. **07-implementation-plan.md**：分层实施（A纯UI/B导航架构/C功能接线/D依赖051/E新hook）+ 依赖/风险/验收标准；建议拆独立任务、先补关键证据再动架构。

### 核心结论
- 原版 9 组入口+子面板+二级结构有 docs 证据（部分证实）；布局数值/交互细节/key↔标签直接对照/功能消费者全貌**未证实**。
- 工程当前：单层长列表、全行当开关、点击无行为、功能多未实现 → 不能作为原版设计可靠模板（按 GPT 方法：原版行类型还原 + 工程差距分析，强制双列）。
- 虚拟定位等可用性依赖 051；048 仅设计 UI 入口，不宣称功能可用。

### 复核
- 本轮只读设计：**未改 HushSettingsRows.inc、未改任何控制器/View/delegate/hook、未增删 key、未调分组、未改 AntiRecall、未实现功能、未编译/打包、未产 -48、未推 builds**。
- AntiRecall 三文件零改动；-47 冻结；-51 不改；不启动 049；P0 已闭合。
- `.last_task` 保持 task-048（048-S 为同号新 revision，按 task_id+revision 识别；定时器任务号比对漏检问题不在本轮修）。
- 结果记录 task_id=048、task_revision=048-S。
## 048-AB 节（面板架构实施；task_id=048 / task_revision=048-AB / build=-52）
- **第0步备份**：proj-48AB.tar.gz（80586B，SHA `e9afca34…`）已推 project-sync、SHA 一致、解压验证 29 文件；改前关键 SHA：inc `9b689dc1…`、AntiRecall `05b0b583…`、Snapshot `54a877a0…`、Tweak.x `a07f4205…`、-51 dylib `fd97266a…`。白名单=仅 HushSettingsPanel.m。
- **A 主面板 9 组**：buildModel 改 9 组（顺序同 048-S：净化中心/聊天增强/隐私与特权/定位与追踪/自动化与筛选/视奸与访问/照片与相册/入口与手势/风控与设备）；每组 `__group__` NavigationRow（组名+副标题+已开x/y）；点→push 子面板。组内容=原10组近似并入9组（**近似映射，未逐项对齐，待核**）。搜索复用现有 UISearchController（过滤9组入口）。
- **B 子面板**：新增 HushSubpanelController（同文件）；按组过滤 kHushRows 建行；SwitchRow 走 HushConfig（未接消费者）；点击仅日志不执行业务。**行类型未区分**：全部 SwitchRow，ActionRow/SelectorRow/InfoRow 标记待实现（无 key↔类型证据，不猜）。
- **diff 审计**：仅 HushSettingsPanel.m 变（275→374）；inc/AntiRecall.m/Snapshot.m/Tweak.x 零 diff。
- **试包 -52**（仅静态检查+真机候选，非验收版）：deb 105900B SHA `530e90c9…`；dylib 439792B SHA `a0b612f3…`；plist 305；已推 builds。编入验证：HushSubpanelController/__group__/9组名/中文标题均在。
- **未完成**：行类型区分、二级页/弹层容器（名单/设备检测/选址/相册管理/备份等）、组内容逐项对齐、搜索导航、Arue 真机回归；048 结案五项未全达。
- 约束遵守：inc 不变、无虚假业务、入口复用未变、UI 状态 static 非业务键、不改 AntiRecall/-47、不启 P2/051/049。## 048-AB-R1 节（只读设计核对；task_id=048 / task_revision=048-AB-R1）
- **第0步 文件数更正**：原 048-AB 报告记备份解压 29 文件 → **实际 39**（核验：`tar tzf proj-48AB.tar.gz | grep -v '/$' | wc -l`=39；备份 SHA `e9afca34…` 已核验；已完成不重备）。原 29 记录保留为当时事实，此处更正，后续汇总不再引用 29。
- **基准冻结**：048-S 02 = results/048S-panel-architecture/02-subpanel-inventory.md，10244B，SHA `e033a536…`（核对一致，R1 期间不变）。
- **模型纠正采纳**：配置型行(key) 与 UI 型行(独立 UI 行定义) 分离；UI 行可无 key（∅ 语义=原版无配置key，非遗漏）；不为凑表臆造。
- **四张表**（详见 `results/task-048-ab-r1-mapping.md`）：表A 主面板9组映射；表B 子面板内容逐项（基准冻结02，9组）；表C 独立 UI 行定义（19 字段，含 ∅ key 的 ActionRow/SelectorRow/InfoRow 共 ~30 条）；表D 导航与搜索映射（含重复/无效处理、搜索导航硬化）。
- **未证实清单**：key↔原版标签直接对照缺、功能消费者全貌缺、布局/交互细节缺、部分行真实类型待证实、搜索范围未证实、组内容近似需 R2 复核——均标「待证实」，不臆造。
- **R2 输入**：R2 可照表B/C/D 实施行类型/二级页容器/搜索导航，无需再猜；二级页均仅 UI 骨架、不执行业务；∅ key 不得臆造。
- **复核**：本轮只读——未改代码/inc/控制器/hook、未增删 key、未编包、未推 builds；AntiRecall 三文件零改动；-47 冻结；-52 未动；不启 049/051/C/E。## 048-AB-R1-SUPPLEMENT 节（-52 实机证据核对；task_id=048 / task_revision=048-AB-R1-SUPPLEMENT；只读）
- **文件数更正**：原 29 → 实际 39（`tar tzf ...|grep -v '/$'|wc -l`=39；备份 SHA `e9afca34…`；已核不重备）。
- **-52 受限真机验收结论：未整体通过**（GPT 2026-12-03 13:58 会话(8)）。九组入口显示通过；九组子面板均可进入（视奸补齐后第2项转通过）；返回/三入口/连续交替未测；**搜索过滤不通过**（截图无搜索框，与报告称复用 UISearchController 冲突）；子面板内容复刻不通过；主面板副标题/计数不通过；**风控与设备空白不通过**；跳过 License 状态差异待证实。
- **本轮补充核对（S01–S10，见 results/task-048-ab-r1-mapping.md 补充节）**：
  - **风控空白根因（已证）**：048-AB `HushGroupMap` 写 `@"风险/检测"`（typo）≠ inc 实际 group `@"风险"`（该组仅 1 行）；风控 7 项实际在 隐私/反检测(6)+解锁(1) → group 过滤=0 行 → 空白。非原版无行，是映射缺陷。
  - **group 级近似映射造成大面积错位（已证）**：附近 18 行整组塞自动化；界面/其他 16 行整组塞聊天增强；隐私/反检测 15 行(含风控6)+解锁塞隐私；相册 11 行混入聊天/隐私项；定位混 auto_visit；视奸混抓特务；入口混 qq_home/auto_pick_photo。**根因：原版9组按功能、工程10组按 key 前缀，group 不重排无法对齐。**
  - **主面板差异**：无副标题、无已开x/y计数、无 chevron（拆三项，均待原版证据/待证实）。
  - **搜索差异**：代码有 UISearchController，实机无搜索入口 → 报告与实机冲突，搜索不能验收为已实现。
  - **表C 校正**：original_class=原版 UI 构造类型（无类名填「未取得原版类名(UI语义:…)」，禁反推）；assoc ∅ 仅=原版无 key，与“关联未查明”分离。
  - **发送增强第五项**：原版5开关+2数值；工程缺“自动选图数量”key → 该值=无 key 独立 SelectorRow（表C UIL-CH-03），不臆造 key。
- **R2 输入修订**：表B 必须改 group 级→**项级(key/UI行级)映射**；补副标题/计数；补搜索入口（实机缺失）；表D 搜索结果补可执行目标(面板/行/返回/缺失处理)；二级页容器（设备检测/选址/名单/相册管理/备份等）仅 UI 骨架。反对者检查：禁止按行数删改，先身份→原版归属→当前错误位置→再决定移/补/删重复/独立UI行。
- **复核**：只读——未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；-47/-52 冻结；不启 049/051/C/E。## 048-AB-R1-CLOSE 节（R1 闭合轮；task_id=048 / task_revision=048-AB-R1-CLOSE；只读）
- 基线核对：mapping 37062B / SHA `a83947f8…`（一致 √），未重做已完成证据。
- **P0-1 第五项**：自动选图数量=独立 SelectorRow 无key（闭合）；「后悔药·自动撤回」=UI行已记录；**regret_auto 关联=待证实**（仅 UI 行顺序+key 成对命名间接证据，缺直接引用反汇编）；**R2 禁绑 regret_auto**。
- **P0-2 项级映射**：按目标原版 9 组列“应收 key 清单+当前 group+处理结论”（保留/移动自X/独立UI行/待证实）；确认大面积需**项级移动**（风控7项←隐私6+解锁1；聊天增强←界面/隐私；隐私←附近/相册/解锁；自动化←附近/偷看；视奸←相册/附近；入口←附近）；**原版无对应 key 汇总（待证实，勿删勿臆造）**。
- **P0-3 表 D 可执行**：代码层有 UISearchController、**实机层-52未见搜索框/未证实→搜索不得验收为已实现**；组名搜索→子面板可执行路径；异常(重复标来源/缺失禁导航/未定位不跳/入口未显示判未通过)；搜索范围须原版证据、禁止擅扩全局搜索。
- **P1 一致性终审**：链条大体一致；列出 6 处不一致/孤立待修（longpress_nearby 双属、去水印争用、D-2 子面板搜索依赖未实现、regret_auto、原版无对应 key、归属等）。
- **硬结论（执行口径）**：**仍未达“实施者只看冻结 A/B/C/D 表即可逐项实施”硬标准**（受影响 R2 的待证实项仍在：regret_auto 关联/19候选/30未匹配+原版无对应/争用/搜索入口实机/双属裁决）→ **R1 不最终冻结、R2 不启动**。待证实项已记缺失证据与对 R2 影响/禁做动作。
- 复核：只读——未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；-47/-52 冻结；不启 049/051/C/E/R2。## 048-AB-R1-EVIDENCE-GAP 节（增量证据轮；task_id=048 / task_revision=048-AB-R1-EVIDENCE-GAP；只读；未改 A/B/C/D）
- 基线核对：mapping 47,971B/`05fee3af…`、02 10,244B/`e033a536…` 均一致；未改 mapping。
- 原版分析对象：BluedHush_5.19.4_1031-0011.dylib，2,826,832B，SHA `57c990af…`，arm64 DYLIB（单一来源）。
- **E2 决定性**：工程 136 key 与原版 dylib 151 key 比对 → **135/136 工程 key 为原版配置项**（原版二进制正面证据），仅 float_ball 原版本次未发现（待证实，不判不存在），原版独有 switch_log_level。**推翻 CLOSE “原版无对应 key”结论**：那些 key 全是原版配置项，只因冻结 02（109项）为**部分转录**（原版≥135 配置项）。B-1 “33”=工程净化组行数(key数)≠原版项目数(02=36)；19候选/30未匹配互斥、同属116工程key、不含 float_ball/switch_log_level。“移动自某组”无原版 UI 证据者改写“目标归属待证实，禁止移动”。B-7 chat_album：key 原版存在√，原版 UI 组归属待证实，R2 禁据此判定归属/移动。
- **E1**：xref 静态未能建立（adrp/cfstring 层均失败；key 可能经间接表引用）→ regret_auto 关联 / longpress_nearby 双属 / chat_album / 去水印争用 **均待证实**（缺直接引用链，对 R2 记禁做）。
- **E3**：原版 dylib 有 UISearchController/UISearchBar/UISearchResultsUpdating 引用（搜索实现基础√），但插件面板搜索入口/范围/点击/返回静态未定位 → 待原版真机证实；工程入口实机未见（未证实）。两维度区分（原版要求 vs 工程基础）。
- **建议更新清单 8 项**（改判原版无对应→原版有key+02未转录；02 标部分转录；补 switch_log_level；float_ball 待证实；移动改写规则；B-1 口径；E1 四项待证实；E3 两维度）——供审查方裁决，见 results/task-048-ab-r1-evidence-gap.md。
- **硬判定**：仍有影响 R2 的待证实项（E1 四项/候选19/未匹配30 现改判原版有key-02未转录/02不完整/搜索入口实机/范围）→ **R1 不冻结、R2 不启动**。
- 复核：只读——未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；-47/-52 冻结；不启 049/051/C/E/R2。## 048-AB-R1-EVIDENCE-CLOSURE 节（证据闭合轮；task_id=048 / task_revision=048-AB-R1-EVIDENCE-CLOSURE；只读；未改 A/B/C/D）
- **第0步 双完整 SHA**：mapping 47,971B/`05fee3af55aaf2070b22279b227a4d033374db4128f25d1eff7b594073bca75e`；冻结 02 10,244B/`e033a5364ec76535f45b4b89172bb729cdfb41b6144ec0cd374a6978473ebb22`（完整 64 位补正；PRE-RUN 留存于 CLOSE/R1 记录，本轮实测一致）。
- **P0**：136 项交叉表（Minis 独立 find 重算，**136/136 FOUND，NOT_FOUND=0**；133 单次+3 多次 ball_icon/stalk_name_color/longpress_nearby；**float_ball 1934793 与 Muse 完全一致**）；151→**采纳 150（149+float）**，解释：上轮 wide 正则含 **14 个前缀误匹配**（hush_/runtime_/bh_）；02 标注部分转录（109 项 ⊂ 原版配置集，差集表达）；19 候选∪30 未匹配=**49 互斥**，均原版存在（136/136）、02 未转录 UI 位置→待证实 UI 归属。
- **P1 换路径**：路径C 发现 **136 key 聚集 fileoff 1934793–1938160（__objc_methname 区，NUL 连续串）** → key 集中表统一引用/运行时绑定，解释静态 xref=0；路径A/B 受动态派发限制未定位 → regret_auto/longpress_nearby/chat_album/去水印 **仍待运行时证据**（R2 禁绑/禁取舍/禁判归属/禁合并）。
- **P2 搜索**：原版 dylib 有 UISearch 引用（基础√），面板搜索入口/范围/点击/返回静态未定位、沙盒无法真机 → **建议排除出 R2 验收范围**（排除对象/影响/恢复条件已列），终由审查方裁决，不自行删需求。
- **硬判定**：仍有影响 R2 阻塞项（E1 四项运行时证据 + 49 项 UI 归属）→ **R1 不冻结、R2 不启动**。
- 复核：只读——未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；未改 mapping；-47/-52 冻结；不启 049/051/C/E/R2。## 048-IMG 节（image_save_menu 沙盒只读对照；task_id=048 / task_revision=048-IMG）
- **配置源**：宿主 NSUserDefaults `com.danlan.xiaolan.plist`（bplist00，457,994B，**4241 键 / 82 switch 键**，SHA `932802e2…`）。**「Blued原版插件」与 livecontainer 内 com.danlan.xiaolan.app 容器该 plist 同 SHA → 同一数据源，无法对照区分两端。**
- **两 Key**：`switch_image_save_menu` = **NOT_PRESENT（82 键中缺失，日志 4 段+本轮均无该键名 → 无默认/运行时赋值证据；缺失≠OFF，待证实）**；`switch_watermark` = **True**（值≠照片带水印结果）；chat_gallery/legacy_auto_import = True。其余 82 键多数有显式值→插件写默认，故该键属**结构性缺失**。
- **保存窗口 18:20:30–18:22:00（核心 18:20:48–18:21:08）**：两端沙盒 18:19–18:23 **零文件变化**；但日志 18:20:50「**[Chat][聊天相册] 归档图片 msg=116**×6（18:20:50–18:21:07）」「**模型入库（第二入口）已归档 32KB 文件**」→ **日志与文件系统不一致，归档目标疑在不可达容器/时间戳回溯，标待证实**（不得因 hooo 无新图断言未落盘）。
- **日志覆盖**：hooo 首行 18:13:40「日志已清空」→ 覆盖 18:13:40–18:27:40（含窗口，但之前段已清空）；hooo.1 17:12–17:25 旧段。关键词命中 18 条全是相册归档，**无 image_save_menu/水印/保存菜单字样**（符合代码不打 key 名的预期）。
- **工程端对照**：不可得（同 SHA 同容器；Rex 非本工程）。
- **结论**：`switch_image_save_menu` 在运行配置中不存在、日志无引用 → **不能被证明控制保存菜单**（只读无法证因果；须区分"无此开关"vs"恒开"，待证实）；保存窗口确见插件归档，但更可能属 chat_gallery/legacy_auto_import(True) 路径。Arue 四命题：①宿主构建=未证实 ②键控菜单=否证倾向 ③所有照片可保存=未证实 ④原图无水印=未证实（无源↔结果对照）。
- 既有结论不变（第13/14批、108+1冻结、R1/R2 冻结）；只读未改配置/未写文件/未编译/未产包。