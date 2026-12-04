# 任务 048-C1 — Gallery 只读调查（050 前置）

- task_id: 048 · task_revision: 048-C1 · 类型：只读调查（不改代码、不编译、不产包）
- 前置：048-C 已评「阶段性通过，Purify 状态差分保留未闭合」（GPT 会话 13 裁决 2026-12-04 23:58）；048-C1 Gallery 只读调查可按已批边界推进。048-C 设计（task-048-c-design.md）P2 排序首位即 050 Gallery。
- 修订：本稿为草稿 REV1（GPT 会话 13「需修改」裁决 2026-12-05 00:02，定点修订 1 项：§6 推送时序冲突；原草稿 `task-048-c1-draft.md` 不动）
- 执行：沙盒 sg-sgp03 · 不产试包
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证 / CANDIDATE=候选 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到

---

## 0. 前置与推送确认（先做，再调查）

**新立规（Arue 2026-12-04 23:58 指出：Minis 执行完不推 GitHub，害他复制粘贴）：结果文件 Minis 执行完立即推 GitHub。C-REV1 / C-REV2 任务书里的「不推 GitHub / 推送由父侧在 GPT 审查通过后执行」指令已作废；今后任务书不再写「不推 / 父侧推」。**

本轮执行第 0 步，先把滞留沙盒的两个结果文件推上 GitHub，再开始 §1–§3 调查：

1. `results/task-048-c-rev1.md`（15,182 B，C-REV1 补证稿）与 `results/task-048-c-rev2.md`（C-REV2 inventory 修正稿），两个文件立即推送，不得再以「等 GPT 通过」为由滞留沙盒。
2. 推送后在结果报告 §0 报告每个文件的 SHA-256（推送后实测值），并核对 `task-048-c-rev2.md` 内确实包含完整 109 行分类表：逐行计数须为 109 行，不能只有汇总表；switch_watermark 在表中出现且只出现一次（行 74 / Switch#65）。
3. 记录执行 commit 与源快照 SHA-256 作审计基线（GPT 23:58 裁决的限定要求）：本次 C1 执行的仓库 commit、源码快照（project-sync tarball SHA-256）、`HushSettingsRows.inc` SHA-256、实际调查的源码路径；父侧行表 SHA-256 若不可直接读取标 UNKNOWN。**区分两个 commit：结果推送 commit（§0 第 1 项两文件推送后产生的 commit）与 C1 调查所依据的源码基线 commit；若两者相同，注明相同即可，避免推送旧结果后 HEAD 变化造成基线歧义。**
4. 基线复核（只读；发现漂移先报告再继续）：109 SwitchRow、唯一 key 108（switch_regret_auto 重复 2 行）、四类 7/49/47/6=109、Defaults∩面板 108/108、Defaults−面板 28、mapping∩面板 88、mapping−面板 28，均与 C-REV1/C-REV2 一致；不符的记漂移写进结果报告 §0，不得按旧数继续做表。
5. 冻结：R1 冻结不动；AntiRecall 零改动（-47 冻结）；switch_image_save_menu 保持 OPEN。

---

## 1. Gallery 5 开关逐项证据链

调查对象：照片与相册组 5 个开关（行号以沙盒当前 `HushSettingsRows.inc` 为准复核）：

| 行 | key | 行标题 | C-REV2 分类 |
|---|---|---|---|
| 119 | switch_chat_album | 普通照片入库 | 骨架 NULL |
| 120 | switch_chat_gallery | 展览馆入口 | 骨架 NULL |
| 121 | switch_chat_gallery_ball | 聊天页照片墙球 | 骨架 NULL |
| 126 | switch_legacy_auto_import | 自动导入 Eric 大佬插件的闪照 | 骨架 NULL |
| 129 | switch_auto_pick_photo | 发布时核对已选张数 | 骨架 NULL |

每项逐一核查并给出五字段证据链（缺一不可）：

1. **key→模块归属**：按 048-C §1.3 规则判定。现况：5 项仅凭面板组名「照片与相册」对应 HushGallery → 一律 CANDIDATE，不得升 CORROBORATED、不得作为接线依据。须核查：HushGallery hook 表内是否有该 key 功能对应的宿主类 / 方法；原版 dylib 内该 key 全局槽位 xref（048-IMG-D 方法：找读该 key 的 getter / hook 替换函数）；多模块都列入记冲突 UNKNOWN。
2. **hook 登记**：HushGallery 模块表共 20 条登记，逐条列出（宿主类 / 方法 / types / origImp）；每条注明与 5 个 key 中哪一项功能对应，或无对应（逐项列出，不得只给总数）。核对 20 条的 origImp 是否完整（048-C 统计 61 条 origImp=0 分布为 Nearby 7 / Privacy 26 / Purify 11 / AntiRecall 17，Gallery 应为 0 条——须逐条实测确认，有缺失标 BLOCKED_ORIG_UNKNOWN，不得假定存在可调用的原始 IMP）。
3. **replacement 状态**：20 条逐条核对 replacement 是 NULL 骨架 / 透传桩 / 有实现。048-C 基线为 20 条全 NULL；有变化的逐条记录文件 + 行号，不得按旧数抄。
4. **消费者读取**：全工程 grep `isEnabled:@"<key>"` / `setEnabled:` / `stringForKey:` / 字面 key / 常量名 / 动态拼接，记录搜索范围、排除目录、搜索模式；048-C 基线为其余 10 模块读 key 0 处。静态搜索未发现只能表述为「在所列范围内未发现读取」，不能直接证明不存在消费者。
5. **证据等级**：每项标 DIRECT / CORROBORATED / CANDIDATE / UNKNOWN（048-C §1.3 收紧版定义：DIRECT 仅限某模块 replacement 实际读该 key 且调用链与功能对应；CORROBORATED 须 hook 表、类方法、调用链及功能证据四者相互印证，缺一不可）。

**特别核查**：switch_chat_gallery / switch_chat_gallery_ball 的「展览馆入口 / 聊天页照片墙球」是否对应原版已证实的展览馆入口与照片墙球（048-C §5 交付物第 7 项、R1 运行时证据：展览馆入口与照片墙球须录视频）；switch_legacy_auto_import 涉及第三方插件闪照导入，须核查原版有无对应功能证据，不得凭 key 名推断。

---

## 2. 安装器恢复条件只读验证（不恢复、不改 Tweak.x、不编译）

现状（048-C §0/§2.2）：Tweak.x 内 11 个安装器只有 AntiRecall + AntiRecallSnapshot 启用；其余 10 个被注释禁用（`// 临时禁用，二分定位`），HushGallery 安装器在禁用之列。

只读验证内容（逐项核对，缺项记 UNKNOWN）：

1. **禁用原因追溯**：查 git 历史 / 任务记录，确认是哪一轮、为定位什么问题禁用的 Gallery 安装器；相关提交、日志、已知故障；查不到记 UNKNOWN，不得推测。
2. **安装内容核对**：Gallery 安装器对应代码位置（Tweak.x 行号）与安装内容：`hookClass` 调用清单、模块初始化、注册的 hook 条目（与 §1 的 20 条登记逐条对上，差数先报告）。
3. **entry 日志就绪检查**：Gallery 模块内 replacement 首行是否已补齐入口日志（Hook 纪律规则 1）；未补齐的逐项列出（恢复前须先补，见第 4 项）。
4. **恢复前置条件清单**：逐项列出恢复 Gallery 安装器须满足的条件——一次只启用一个模块的安装器；恢复前该模块内须先补齐 entry 日志；恢复后首要验收是 entry 日志出现（测的是日志不是功能）；记录入口日志、初始化及回归结果，确认无回归后再启用下一个；一次全开不准；某模块恢复失败只停该模块。恢复顺序与 048-C P2 规划顺序一致（Gallery 首位）。
5. **本轮不恢复**：只验证条件，不启用安装器、不改 Tweak.x、不编译；恢复本身是后续 050 实施前置，由实施轮任务书定通过标准与责任归属。

---

## 3. watermark 归属调查（只作待核归属候选，不得预先归入 050）

**已证实证据（C-REV2，执行时逐项核实，不得直接抄结论）**：switch_watermark 是行表第 74 行 / Switch#65（隐私与特权 / 限制解放，标题「去水印存图」），归入未知 47；全工程 grep 仅命中 HushKeys.h（常量声明）、HushKeys.m（常量赋值）、HushDefaults.inc（默认 0）、本行表，**0 处读取**；AntiRecall 的 album_ban_save / feed_pic_ban_save 是透传桩（只日志 + 调 orig，不读 key）；注册默认值 0；真机当前有效状态 UNKNOWN；归属 UNKNOWN。

**原版证据（048-IMG-C/D，已裁决，执行时核对引用，不得改写结论）**：原版 dylib 内保存资格 hook 读 switch_watermark（全局槽 0x2390c8，12 处代码引用），不是 switch_image_save_menu（槽 0x2390b0，0 处引用）；album_ban_save / feed_pic_ban_save 的 getter（0x11bb08 / 0x11bb9c）：`isEnabled:` 读 switch_watermark → true 返回 0（放行），false 尾调 orig；isSecurity / isChatProtection 读 switch_private_photo + switch_watermark；面板佐证为「限制解放」组「去水印存图」。

调查任务：

1. 结合上述两组证据，判断 watermark 的保存闸门功能是否指向 Gallery（050）：须写明支持 / 反对 / 无法判断的逐项理由。注意区分两个层面——**原版行为**（getter 读 key，12 处引用）与**重建工程现状**（透传桩不读 key，Gallery 20 条全 NULL）：原版有消费者不等于重建工程已接线；重建工程无消费者不等于原版无此功能。
2. 核查 `BDGlobalConfig is_open_pic_ban_save`（048-C E-C06：Purify 表内，NULL）与 watermark 闸门的关系：是否为同一闸门的不同入口；证据不足记 UNKNOWN，不得合并。
3. **禁令**：不得预先归入 Gallery（050）；不得凭 key 名（watermark / 去水印存图）、面板组名、注册默认值推断归属；不得因「保存」二字就把闸门划给 Gallery。
4. 结论只能是以下三种之一，并写明证据缺口：UNKNOWN（证据不足）/ CANDIDATE（有单项弱证据指向 Gallery，须列出证据与缺口）/ 有证据的指向（须达 CORROBORATED 标准：hook 表、类方法、调用链及功能证据四者相互印证）。若结论为 CANDIDATE 或有证据的指向，须同时列出补齐决定性证据的方法（原版运行时证据 / key 读点 xref / 宿主调用链）。

---

## 4. 交付物

只产一个文件：`results/task-048-c1.md`（新建，不原位改写已有文件）。结构：

0. 前置与推送确认（§0 两文件推送 SHA-256、109 行表核对、执行 commit 与源快照 SHA-256、基线复核 + 漂移记录）
1. Gallery 5 开关逐项证据（§1：每项五字段证据链 + Gallery 20 条 hook 登记表 + origImp 核对）
2. 安装器恢复条件（§2：禁用原因追溯、安装内容核对、entry 日志就绪检查、恢复前置条件清单）
3. watermark 归属调查（§3：原版证据 vs 重建现状、is_open_pic_ban_save 关系、结论 + 证据缺口）
4. 边界与冻结确认（R1 冻结、AntiRecall 零改动、image_save_menu OPEN、61 条 origImp=0 阻塞状态）

报告内每个结论标证据等级；UNKNOWN 不得写成肯定句；不得出现无来源的数字。

---

## 5. 不做（边界）

- 只读调查：不接线、不改代码、不编译、不产包、不出试包号。
- 不修改 Tweak.x、不恢复安装器（只读验证，见 §2）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN 状态）；R1 结论不推翻。
- AntiRecall 三文件零改动（-47 冻结）；不改产品面板代码。
- 不绕授权门禁、不碰 License 语义、不改 `HushKeyNeedsActivation` / `isActivated`。
- 不猜、不补齐、不合并重复行；不为未归属 key 新建开关行；不编 replacement 行为；不为 switch_image_save_menu 写消费者。
- 不原位改写已有结果文件。§0 的两个旧结果文件推送除外（新立规：执行完立即推 GitHub）。

---

## 6. 验收（GPT 审查标准）

**推送时序（统一口径，§0 与本节一致，不得误读）：任务书须经 GPT 辩论到「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。本节「才推」仅指任务书推送执行，不指结果文件推送。**

1. §0 两文件已推 GitHub，SHA-256 已报告；`task-048-c-rev2.md` 内完整 109 行分类表已核对（逐行计数 109 行，watermark 只出现一次）；执行 commit 与源快照 SHA-256 已记录。
2. 5 开关逐项证据链完整（归属、hook 登记、replacement 状态、消费者读取、证据等级五字段齐全）；Gallery 20 条 hook 登记逐条列出，origImp 逐条核对。
3. 安装器恢复条件逐项核对（禁用原因、安装内容、entry 日志就绪、恢复前置清单）；未恢复、未改 Tweak.x、未编译。
4. watermark 归属未预设（结论仅 UNKNOWN / CANDIDATE / 有证据的指向，证据缺口写明；未凭名称或默认值推断归属）。
5. §5 红线全部遵守；61 条 origImp=0 仍为逐条 BLOCKED_ORIG_UNKNOWN。

---

## 7. 停止规则

1. 某 key 三源无法确认消费者 → 记 UNKNOWN，不得猜归属、不得凭空编实现（其余已闭合项继续）。
2. 调查需要改动 R1 冻结基线（mapping、108 闭合、switch_image_save_menu 状态）→ 停下并报告，不得擅自改动。
3. 调查需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
4. 调查需要改动 AntiRecall 三文件（-47 冻结）→ 停下并报告。
5. 109 / 116 / 136 对账对不上 → 先报告差数，不得强行凑平。
6. 将无 DIRECT 或充分 CORROBORATED 证据的 key 直接指定模块并接线 → 停下并报告。
7. 61 条 origImp=0 的登记未经逐条核验即进入接线实施 → 停下并报告（BLOCKED_ORIG_UNKNOWN 硬阻塞）。
8. **统一原则：本轮若发现任何基线漂移，只记录实际值、差异和影响；不得为了满足既有统计或验收数字而修改源码、配置或证据。无法取得直接证据的项目标 UNKNOWN，并继续其他可独立闭合的调查项。**
9. **接手确认三条铁规则**：先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

---

## 附录：材料位置

- 048-C 设计：`bluedhush-exchange/results/task-048-c-design.md`（§0 基线、§1.3 归属规则、§2.2 安装器追溯、§3.2 P2 排序、§4 E-C06 保存闸门缺口）
- 048-C-REV1 补证稿：`bluedhush-exchange/results/task-048-c-rev1.md`（§3 修正总表；本轮 §0 先推送）
- 048-C-REV2 修正稿：`bluedhush-exchange/results/task-048-c-rev2.md`（完整 109 行分类表；本轮 §0 先推送并逐行核对）
- 面板基线：`bluedhush-exchange/results/p1-key-mapping.md`（116 行）、`bluedhush-exchange/results/048S-panel-architecture/04-key-state-mapping.md`
- 保存链原版证据：`bluedhush-exchange/results/task-048-img-c.md`、`task-048-img-d.md`
- Hook 纪律：`~/workspace/custom-skills/bluedhush-hook-discipline/SKILL.md`（父侧；沙盒内若无则按本任务书 §7 第 9 项执行）
- 沙盒内路径：工程源码（project-sync 同步）、原版 dylib `/root/bluedhush/`、宿主脱壳版 `/root/blued/`、类型编码 `/root/blued/objc_meta.txt`
