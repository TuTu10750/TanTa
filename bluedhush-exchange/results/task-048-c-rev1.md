# 任务 048-C-REV1 — 048-C 补证记录（只读）

- task_id: 048 · task_revision: C-REV1 · 类型：只读补证（不改代码、不编译、不产包、**不推 GitHub**）
- 执行：2026-12-04 23:40–23:55 · 沙盒 sg-sgp03
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与基线

### 0.1 沙盒基线身份（本轮结论以此快照为准）

| 项 | 值 |
|---|---|
| 仓库 Git commit（执行时） | `adf01bb`（048-C-REV1 任务书推送后；源代码未在 Git 内） |
| 源码快照 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` |
| 调查路径 | `/tmp/r2work/BluedHush`（由上述 tar 解压） |
| `HushSettingsRows.inc` SHA-256 | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` |
| 父侧行表 | 当前父侧文件不可直接读取；以仓库 `project-sync/proj-48AB.tar.gz` 内行表作**历史父侧对照**（非当前父侧） |

### 0.2 基线复核

| 基线 | 实测 | 结论 |
|---|---|---|
| 面板 SwitchRow | 109 行；唯一 key 108；`switch_regret_auto` 重复 2 行 | 一致（重复确认） |
| Defaults / mapping | 136 / 116 | 一致 |
| 有实现 | 7 行 = 6 唯一 key + 1 重复行 | 一致 |
| origImp=0 | 61 条（17/26/11/7） | 一致 |

**漂移（本轮新增，必须记录）**：
1. **两行后悔药重复绑定**：沙盒 `HushSettingsRows.inc` 第 20、21 行都绑定 `switch_regret_auto`；历史父侧（proj-48AB）第 91 行绑 `switch_scheduled_recall`、第 92 行绑 `switch_regret_auto`。两处不一致，属 R2 行表重建缺陷（按 docs 标题匹配时把「后悔药」也匹配到 regret_auto），**以沙盒实测为准，且不据此推翻 R1**。
2. **switch_watermark 行归属**：任务书 §3.1 称“不在 109 行内”，但沙盒第 74 行（隐私与特权·限制解放「去水印存图」）确实是 109 个 SwitchRow 之一 → **任务书表述与实测冲突，记漂移**；本报告按实测记录（在 109 内，状态=无消费者），归属仍不预设为 050。

---

## 1. 补证一：regret_auto 两行与 switch_scheduled_recall

### 1.1 两行证据链（逐行）

| UI 标题 | 行类型 | 实际绑定 key（行表行号） | 点击/回调链 | 运行时读取 key | 证据等级 |
|---|---|---|---|---|---|
| 后悔药 | SwitchRow（行 20） | `switch_regret_auto` | 通用：`HushSwitchCell`→`onToggle`（HushSettingsModels.m:559–560）→`HushModuleDetailController hushToggleKey:`（:531）→`HushConfig setEnabled:forKey:`；key 由该行 `HushSwitchItem.key` 传入 | 未发现针对“手动预约撤回”的 `isEnabled:@"switch_regret_auto"` 读点（AntiRecall :352/:377 是自动撤回回执路径，不是本行） | 绑定 DIRECT；消费者 UNKNOWN |
| 后悔药·自动撤回 | SwitchRow（行 21） | `switch_regret_auto` | 同上通用链 | `HushAntiRecall.m:352`（didReceivePhotoLook）、`:377`（didReceivePhotoRevoke）读 `switch_regret_auto`，行为=照片已阅后自动撤回调度（TODO） | 绑定 DIRECT；消费者 DIRECT |

- 通用回调确实把“行绑定 key”透传：`hushToggleKey:` 内使用传入 key 调 `setEnabled:`，不含查表/分支改 key；因此两行各自“UI→key”绑定成立，但两行 key 相同（重复行）。
- **两处 `isEnabled:@"switch_regret_auto"` 都服务“自动撤回”一行**（照片已阅/撤回回执），**没有**服务“后悔药”手动行的读点；手动行消费者未发现 → UNKNOWN。

### 1.2 与 R1 原始运行时证据对照

| R1 记录（父侧既有摘要，非本轮 DIRECT） | §1.1 实测 | 结论 |
|---|---|---|
| 后悔药 = `switch_scheduled_recall`（批 1 日志 15:42:07.655 / 08.254） | 沙盒行绑定 `switch_regret_auto` | **冲突**（绑定与 R1 不一致） |
| 后悔药·自动撤回 = `switch_regret_auto`（批 1 日志 15:42:09.121 / 09.670） | 沙盒行绑定 `switch_regret_auto`；消费者 :352/:377 | **一致**（key 一致），但与上一行重复绑定 → 行级冲突 |

- **R1 不推翻**；重复绑定暂定为**工程映射/清单缺陷**，不认定为原版设计。
- 原始日志不在沙盒，具体时间核对仍为 UNKNOWN（引用任务书摘要，不标 DIRECT）。

### 1.3 switch_scheduled_recall 独立消费者检查

- 搜索范围：工程全部 `.m` / `.h` / `.inc`（含 Modules、HushSettingsPanel、HushSettingsModels、HushConfig、HushPatch、Tweak.x）；模式：字面量 + 常量名，大小写敏感；另查动态拼接（`stringWithFormat`/`stringByAppendingString`）与回调表。
- 命中：`HushKeys.h:155`（常量声明）、`HushKeys.m:152`（常量赋值）、`HushDefaults.inc:72`（默认 0）。**0 处 `isEnabled:` / `setEnabled:` / `stringForKey:`，0 处 UI 行绑定**（R2 行表无该 key）。
- 结论：**在所列范围内未发现消费者**（≠ 不存在）；标 UNKNOWN。**不删除、不合并、不认定废弃/隐藏/别名**。
- `regret_auto_read_delay`：行表第 22 行是 **SelectorRow（type 2）**，默认 `@"10"`；`HushAntiRecall.m:367/:392` 的 TODO 把它作为自动撤回延迟参数引用（非 `isEnabled:` 消费者）。关系：独立数值 key、自动撤回的延迟参数；消费者未实现（UNKNOWN）。

### 1.4 统计口径修正（进 §3）

- 109 行 UI ≠ 109 唯一 key；108 唯一 key ≠ 108 个正确绑定（后悔药行绑定与 R1 冲突）。
- “有实现 7 行” = **6 个唯一 key**（AntiRecall 5 + float_ball）+ **1 条重复行**；重复行不得重复计 key。
- 结论：**须先修正工程映射/证据表**（不在本轮改产品面板代码）；C1 可继续 Gallery 只读调查，但不得把当前重复绑定当已确认事实，更不得据此接线。

---

## 2. 补证二：Purify 36 项逐项状态差分

### 2.1 定性

两张截图分母同为 36、显示数差 1，只说明“显示状态或计数结果”存在差异；**逐项对照前不归因**（不归因于子项默认值、purify_master、有效值/持久值差异或计数口径）。

### 2.2 对照条件

- 同账号、同版本（-54）、同配置；-54 侧仅有 3 张截图（chat-enhance-2143 / main-panel-2216 / risk-device-2143），**无净化中心子面板截图**；设备侧运行时配置导出不可得（挂载不存在）。
- P1 侧状态引自任务书粘贴的 2026-12-03 09:20–09:21 截图摘要（父侧既有证据，非 DIRECT）。
- 因此：-54 逐项实际状态 **UNKNOWN**；本报告只填默认值列与可得的父侧摘要列。

### 2.3 36 项差分表（key 对齐）

说明：P1 列 = 父侧摘要（唯一 OFF 为 `purify_ad_sdk_load`，其余 35 ON）；-54 实际列 = **UNKNOWN**（无逐项直接证据）；默认列 = 沙盒 `HushDefaults.inc`。

| # | key | 标题 | P1 实际（父侧摘要） | -54 实际 | -54 注册默认 | 差异 | 来源 |
|---|---|---|---|---|---|---|---|
| 1 | purify_master | 净化总开关 | ON | UNKNOWN | 0 | UNKNOWN | 任务书摘要 / Defaults |
| 2 | purify_splash_ad | 开屏广告与启动图 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 3 | purify_feed_ad | 动态流广告 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 4 | purify_nearby_ad | 身边列表广告 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 5 | purify_visitor_ad | 来访页广告 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 6 | purify_banner | 全局横幅 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 7 | purify_float_layer | 身边页悬浮层 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 8 | purify_map_guide | 地图找人·引导弹窗 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 9 | purify_mine_ad | 我的页广告 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 10 | purify_svg_ad | 动画广告位 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 11 | purify_safe_tip | 安全提示条 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 12 | purify_new_nav_tag | 推广红点提示 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 13 | purify_blur_label | 模糊标签 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 14 | purify_call_header | 会话列表通话入口 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 15 | purify_session_card | 会话顶部卡片 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 16 | purify_sensitive | 敏感内容优化 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 17 | switch_hide_calling_ui | 隐藏呼唤界面 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 18 | switch_hide_purple_card | 隐藏紫色卡片 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 19 | purify_welcome_pop | 欢迎奖励弹窗 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 20 | purify_follow_card | 详情页关注卡片 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 21 | purify_chat_emoji | 聊天大表情静止 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 22 | purify_match_emoji_bar | 移除大表情发送栏 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 23 | purify_sensitive_alert | 敏感照片免提醒 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 24 | purify_passby_tip | 擦肩而过提示 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 25 | purify_live_entry | 直播/服务入口 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 26 | switch_hide_discover_tab | 隐藏发现 Tab | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 27 | switch_hide_live_tab | 隐藏直播 Tab | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 28 | switch_hide_live_entry | 隐藏直播内容 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 29 | switch_purify_mine_page | 我的页整体净化 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 30 | purify_mine_vip | 我的页 VIP 版块 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 31 | purify_set_items | 设置页精简 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 32 | purify_block_voice | 拦截语音房请求 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 33 | switch_block_live_request | 拦截直播请求 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 34 | purify_block_call | 拦截呼叫请求 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 35 | switch_no_data_collect | 拦截事件上报 | ON | UNKNOWN | 0 | UNKNOWN | 同上 |
| 36 | purify_ad_sdk_load | 拦截广告 SDK 加载 | **OFF** | UNKNOWN | 0 | UNKNOWN | 同上 |

- **默认值列 36/36 全为 0**（DIRECT）。因此 -54 截图 36/36 不可能来自注册默认；只能来自持久化/显式状态（`hush_explicit_`）——但无逐项证据，不反推。
- 结论：**逐项实际状态无法完整取得 → 状态差分未闭合**。缺 36 项 -54 实际状态；缺设备侧配置导出；P1 逐项也仅父侧摘要。**不归因默认值或计数口径。**

### 2.4 purify_master 核验

- 默认值 0（DIRECT）；P1 摘要说明为“只开关本大类的净化细项（23 项；独立项不受控）”。
- 三选一（实际改子项 / 仅 UI / 仅 gate）：**UNKNOWN**（无运行时拨动证据；23 项清单与 36 项对应关系未闭合，粗算 24 差 1 仍待证实）。
- 未改其默认值以“对齐”差异（禁令遵守）。

### 2.5 / 2.6

- §2.3 结论为“未闭合”，**§2.5 不执行**；§2.6（计数函数追踪）同样不在未闭合时执行。
- 可记录的静态事实：`hushCountTextForGroup` 分子=type0+keybound+isEnabled，分母=type0+keybound；Purify 36 项全部 keybound，分母 36。计数口径本身无异常，但**不能据此解释差异**。

---

## 3. 补证三：统计与归属表述修正

### 3.1 修正总表

| 表述 | 修正后 |
|---|---|
| 面板开关 | 109 行 UI（SwitchRow），其中 1 行为重复行 |
| 唯一 key | 108；109 行 = 108 + 1 重复行（switch_regret_auto ×2） |
| 有实现 | 7 行 = 6 唯一 key（AntiRecall 5 + float_ball）+ 1 重复行；不得表述为“7 个已证实正确绑定” |
| 136 勾稽 | **已核验**：Defaults ⊇ 面板唯一 key（108/108），Defaults−面板 = 28；136 = 108 + 28 |
| 116 勾稽 | **已核验**：mapping∩面板 = 88，mapping−面板 = 28；116 = 88 + 28 |
| 20 项「面板有、mapping 无」 | 全部 20 项均在 Defaults 中（DIRECT：Defaults ⊇ 面板） |
| switch_watermark | 实测**在 109 行内**（隐私与特权·限制解放，行 74）；状态=无消费者（工程内仅 key/默认/面板）；归属未证实，**不预设 050**；与任务书“不在 109 行内”冲突已记漂移 |
| 61 条 origImp=0 | 逐条 BLOCKED_ORIG_UNKNOWN 不变；不解释为整模块不可调查，不擅自接线 |

### 3.1 集合勾稽表（实际集合核验）

| 集合关系 | 数量 | 名单 |
|---|---|---|
| Defaults ∩ 面板唯一 key | 108 | 面板全部唯一 key |
| Defaults − 面板唯一 key | 28 | `ball_icon`, `nearby_mark_label_1..4`, `qq_home`, `regret_auto_read_delay`, `stalk_name_color`, `switch_altitude_sim`, `switch_anti_kick`, `switch_avatar_long_press_area`, `switch_capture_ssl`, `switch_chat_button_style`, `switch_debug_log`, `switch_flash_thumb`, `switch_force_push_group`, `switch_image_save_menu`, `switch_keep_alive`, `switch_keep_alive_relaunch`, `switch_lite`, `switch_location_sim`, `switch_msg_page_bg`, `switch_nearby_chat`, `switch_nearby_page_bg`, `switch_nearby_sort`, `switch_push_takeover`, `switch_rewrite_host`, `switch_scheduled_recall` |
| mapping ∩ 面板唯一 key | 88 | —（按 mapping 表逐项交集，见 p1-key-mapping.md） |
| mapping − 面板唯一 key | 28 | 与上表 **完全同名**（本轮实测两组相同；不是预设） |
| 面板有、mapping 无 | 20 | `purify_banner`, `purify_blur_label`, `purify_call_header`, `purify_feed_ad`, `purify_float_layer`, `purify_follow_card`, `purify_map_guide`, `purify_master`, `purify_mine_ad`, `purify_nearby_ad`, `purify_new_nav_tag`, `purify_safe_tip`, `purify_sensitive`, `purify_session_card`, `purify_splash_ad`, `purify_svg_ad`, `purify_visitor_ad`, `purify_welcome_pop`, `switch_hide_calling_ui`, `switch_hide_purple_card` |

- 20 项全部在 Defaults 中（Defaults ⊇ 面板，DIRECT）。
- **两个 28 组实测同名**：记录为观测事实；仍分别保留名单，不合并为“同一组”的预设。

### 3.2 补充表字段

本报告所有关键行保留：UI row（行号）| unique key | binding evidence | consumer evidence | status 五字段；重复行（后悔药两行）单独标识，未在统计中静默合并。

---

## 4. 边界与冻结确认

- 只读：未改代码、未编译、未产包、未出新试包号；**未推 GitHub**（按任务书要求，补证稿由父侧审查后推送）。
- 未改 Tweak.x、未恢复安装器；未改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；R1 结论未推翻。
- AntiRecall 三文件零改动；未绕授权门禁、未碰 License 语义。
- 61 条 origImp=0 保持逐条 BLOCKED_ORIG_UNKNOWN。
- 未猜、未补齐、未合并重复行、未为未归属 key 新建行、未编 replacement 行为。

## 5. 未闭合项（供下一轮）

1. 后悔药手动行消费者（UNKNOWN）与两行重复绑定修正（工程映射/证据表，需另轮处理，不在本轮改代码）。
2. Purify 36 项 -54 逐项实际状态（需设备侧只读导出或子面板截图）→ 状态差分未闭合。
3. purify_master 三选一与 23 项清单对应关系（UNKNOWN）。
4. switch_watermark 归属（未定；不得预设 050）。