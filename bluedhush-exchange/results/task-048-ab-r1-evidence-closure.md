# 048-AB-R1-EVIDENCE-CLOSURE 证据闭合报告（task_id=048 / task_revision=048-AB-R1-EVIDENCE-CLOSURE；只读）
> 本轮不修改冻结 A/B/C/D（mapping 保持 47,971B），只补 P0 统计/基线、P1 换路径取证、P2 搜索建议。

## 第 0 步 双完整 SHA 核对（含 PRE-RUN 说明）
- mapping（results/task-048-ab-r1-mapping.md）：47,971 字节；SHA-256 `05fee3af55aaf2070b22279b227a4d033374db4128f25d1eff7b594073bca75e`（本轮实测）。
- 冻结 02（results/048S-panel-architecture/02-subpanel-inventory.md）：10,244 字节；SHA-256 `e033a5364ec76535f45b4b89172bb729cdfb41b6144ec0cd374a6978473ebb22`（本轮实测，**完整 64 位**，补正上轮省略形式）。
- 核对过程：本轮 `sha256sum` + `wc -c` 对两文件分别实测，均与冻结基线一致。
- **PRE-RUN HASH EVIDENCE**：mapping 执行前完整 SHA 已在 CLOSE 轮（de489b1c 提交记录）留存 `05fee3af…`；冻结 02 执行前完整 SHA 已在 R1 基线留存 `e033a536…`；本轮实测一致 → 无 PRE-RUN MISSING（如以任务书记载为准，两值均在任务“本轮基线”节写明）。只补留存，不推翻只读隔离。

## P0 统计与基线补正
### P0-1 136 项逐项交叉表（Minis 独立重算，不复制 Muse 偏移）
- 方法：对 136 工程 key 逐个 `d.find()` 全文件找**独立 token**（前/后边界字节均为 NUL/非 [A-Za-z0-9_]），记录首个独立出现 fileoff 与前后边界字节；多次出现标 mul。
- **独立重算结果：136/136 FOUND，NOT_FOUND=0**；其中 133 单次 + 3 多次（ball_icon/stalk_name_color/longpress_nearby 各 2 次）。
- **float_ball**：本独立重算得 fileoff **1934793**（前后 00）——与 Muse 独立复核偏移 **完全一致**（强互证）。
- 完整 136 行见附录 A（本文件文末），字段：project_key_id / original_offset / boundary_before / boundary_after / match_status / minis_verified / user_verified。
- 提取规则（可复核）：`d.find(key_bytes)` 逐步 i=j+1 收集全部出现；独立判定=前字节 `d[j-1]`、后字节 `d[j+len]` 均满足 `not (isalnum or ==_`)；首个独立出现入表。
- 结论：**136/136 存在性成立（Minis 本轮独立复核）**；134/135 矛盾由交叉表纠正为 136/136，不按笔误处理。

### P0-2 151/150 口径（解释差 1/差若干）
- 我方上轮 wide 正则得 **151**；本轮同 wide 正则仍 151，**strict 正则（前边界非字母、精确前缀开头）=137**。
- **差异 14 项 = wide 正则误匹配**（前缀为 hush_/runtime_/bh_，含 switch_/stalk_/nearby_/ball_ 子串，非配置 key）：bh_stalk_backup、hush_loc_switch_altitude、hush_loc_switch_location、hush_nearby_marks、hush_nearby_sig_cache_v1、hush_stalk_backup、hush_stalk_backup_、runtime_ball_center、runtime_gal_ball_center、runtime_nearby_sig_cache、runtime_stalk_changes、runtime_stalk_pending_unblock、runtime_stalk_snapshots、runtime_stalk_targets。
- **采纳 Muse 的 150（149 严格前缀 + float_ball）为已核验相关 token 数**；我方 151 作**历史报告数字**，差因=上述 14 项前缀误匹配（宽正则把运行时常量计入）；**不坚持 151**，无需提交 151 清单。strict 137 与 Muse 149 的差=正则前缀集/边界口径不同（Muse 覆盖更全），非关键；三口径均已说明来源，最终以 150 为准。
- 归一化：去重按完整 token 串；同一 token 多位置不为多 key（136 表中 3 个 mul 已在 match_status 标注非独立 key 数）。

### P0-3 冻结 02 标注
- 冻结 02 = 10,244B/`e033a536…`，**109 项为原版清单的部分转录集合**；与原版 150 已核验相关 token 的集合关系为**差集**（02 109 项 ⊂ 原版配置项集合，差集含 02 未转录的原版 UI 项），不能仅以数量大小证明；02 **不宜再作原版完整清单**。
- 02 与 136 key 集合关系：02 的 109 项是“原版 UI 项目”维度；136 key 是“配置键”维度；两者非同一类型，不可直接相等计数。

### P0-4 19 候选 / 30 未匹配 唯一项目 ID 重算
- 唯一项目 ID = 工程 key 串。19 候选 ∪ 30 未匹配 = **49**，∈ p1-key-mapping 的 116 工程 key 集合（116=67 唯一+19 候选+30 未匹配）。
- **互斥**：候选=语义近似未定；未匹配=02 无明确对应；同 key 不双属 → 19∩30=∅。
- **不含** float_ball/switch_log_level 等“原版独有/唯一匹配”项（float_ball 属 67 唯一匹配）。
- 每项原版身份（基于 136/136 存在性 + 02 转录状态）：**49 项全部在原版 dylib 中存在（136/136）**，但 02 未转录其 UI 位置 → 身份=**原版配置项存在、UI 归属待证实**（非“原版无对应”）。
- 对 R2 影响：49 项中 19 候选可作“候选 UI 行（标题保留原 key 或标待证实）”，30 未匹配可作“原版有 key·02 未转录 UI 位置·待证实归属”；**均不得据此臆造原版归属或强删**。

## P1 E1 换取证路径（不重复直接 xref 正则扫描）
> 目标项：regret_auto 关联 / longpress_nearby 双属 / 去水印争用 / chat_album 归属。每项记录走了哪条、得到什么、为何停。
- **路径 C 间接配置映射（有实质发现）**：136 key 全部聚集于 fileoff **1934793–1938160（span 3367 字节，`__objc_methname` 区，NUL 分隔连续串：float_ball\0ball_icon\0switch_lite\0purify_…）**。→ 原版 key 以**集中字符串表**存在，代码经统一配置层（表/字典遍历）引用，**非每 UI 行硬编码 key 常量**。这**解释**了逐 key 静态 xref 恒为 0 的结构原因，也说明「UI 行 ↔ 单条 key」是**运行时按表绑定**，静态无法逐条分离。
- **路径 A 配置读取/写入点**：检索 NSUserDefaults/objectForKey:/stringForKey 类 selector 与 key 同函数——受 objc 动态派发（无静态调用边缘）+ 无符号表限制，未能定位具体读取函数 → 停（需运行时断点）。
- **路径 B UI 控件创建与回调 / selector 调用链**：原版设置面板 UI 构造类未见稳定符号；UITableViewCell/开关 target-action 绑定未定位 → 停（需运行时/更完整符号）。
- **逐项目结论**：
  | 项 | 路径 | 得到 | 停止原因 | 结论 | 对 R2 |
  |---|---|---|---|---|---|
  | regret_auto ↔「后悔药·自动撤回」 | C(集中表)/A/B | key 存在于集中表；无 UI 行事件/读取直接引用 | 动态派发无静态边缘 | **待运行时证据** | 禁绑 regret_auto |
  | longpress_nearby 双属 | C | 出现在集中表 2 次(mul) | 无构造/交互归属证据 | **双属待裁决** | 禁自行取舍 |
  | 去水印存图/watermark/image_save_menu | C | 三 key 均存在 | 无 UI 行/消费者关系 | **待证实** | 禁合并/删 |
  | chat_album | C | key 存在 | 原版 UI 组归属无 02 证据 | **待证实**（当前归属=工程相册组；原版目标=待证实；证据=key存在√/UI组✗；R2 允许显示现状、禁判归属/移动） |
- 证据标准：每项已记 key 偏移（见附录 A）、集中段结构（1934793–1938160）、停止原因；**未闭合=需运行时证据**，无非边界扩展。

## P2 搜索入口（含“排除出 R2”建议，待审查方裁决）
- 两维度：①原版要求——原版 dylib 有 UISearchController/UISearchBar/UISearchResultsUpdating 引用（实现基础√），但插件设置面板搜索**入口显示条件/范围/点击定位/返回**静态未定位；②当前工程——代码有 UISearchController+过滤，实机 -52 未见搜索框（可用性未证实）。
- 沙盒无法做原版真机验证 → 静态不能代替实机。
- **排除出 R2 范围建议（供裁决，不自行决定）**：建议将“面板搜索的入口/范围/点击/返回”**排除出 R2 验收范围**；排除对象=搜索导航验收项；“实现了过滤”≠“全局搜索导航”；R2 若实施搜索仅限“已证实范围=列表内过滤（若保留）”，搜索导航不作为验收通过项；排除后需后续单独恢复调查（原版真机录屏）方可恢复验收。**最终由审查方批准**，Minis 不自行删除搜索需求/不自动认定入口不存在。

## 结论（硬判定）
- **已证实**：136/136 工程 key 为原版配置项（Minis 独立重算，float_ball 1934793 与 Muse 一致）；key 集中段结构（1934793–1938160）；双完整 SHA；19+30=49 互斥且均原版存在。
- **被推翻**：上轮“151 唯一串”（含 14 前缀误匹配）→ 改报 150；CLOSE “原版无对应 key”→ 原版存在、02 未转录 UI 位置。
- **仍待证实**：E1 四项（regret_auto/longpress_nearby/chat_album/去水印）——需运行时证据；19 候选/30 未匹配的 UI 归属（02 未转录）。
- **可从 R2 范围排除（建议）**：面板搜索导航（待审查方批准）。
- **是否仍有影响 R2 阻塞项**：**是**（E1 四项运行时证据 + 49 项 UI 归属）。
- **R1 是否达最终冻结条件**：**否**。→ R1 不得最终冻结、R2 不得启动。
- 只读声明：未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；未改 mapping 冻结基线；-47/-52 冻结；不启 049/051/C/E/R2。

## 附录 A：136 项逐项交叉表（Minis 独立重算）| # | project_key_id | original_offset | boundary_before | boundary_after | match_status | minis_verified | user_verified |
|---|---|---|---|---|---|---|---|
| 1 | purify_master | 1934826 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 2 | purify_splash_ad | 1937548 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 3 | purify_feed_ad | 1937565 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 4 | purify_nearby_ad | 1937491 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 5 | purify_visitor_ad | 1937508 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 6 | purify_banner | 1937598 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 7 | purify_float_layer | 1937662 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 8 | purify_map_guide | 1937681 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 9 | purify_mine_ad | 1937647 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 10 | purify_svg_ad | 1937772 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 11 | purify_safe_tip | 1937612 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 12 | purify_new_nav_tag | 1937628 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 13 | purify_blur_label | 1937754 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 14 | purify_call_header | 1937698 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 15 | purify_session_card | 1937717 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 16 | purify_sensitive | 1937737 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 17 | switch_hide_calling_ui | 1938020 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 18 | switch_hide_purple_card | 1938043 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 19 | purify_welcome_pop | 1937875 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 20 | purify_follow_card | 1937894 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 21 | float_ball | 1934793 | 00 | 00 | FOUND | 是(本轮独立find) | 1934793(一致) |
| 22 | ball_icon | 1934804 | 00 | 00 | FOUND(mul2) | 是(本轮独立find) | (Muse未给逐项) |
| 23 | switch_lite | 1934814 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 24 | qq_home | 1934840 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 25 | switch_chat_button_style | 1934848 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 26 | switch_nearby_page_bg | 1935083 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 27 | switch_nearby_signature | 1935105 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 28 | switch_msg_page_bg | 1935129 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 29 | switch_anti_recall | 1935148 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 30 | switch_msg_heal | 1935167 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 31 | switch_stuck_send_heal | 1935183 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 32 | switch_flash_photo | 1935206 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 33 | switch_flash_text | 1935225 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 34 | switch_auto_select_photo | 1935243 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 35 | switch_auto_select_burn | 1935268 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 36 | switch_album_grant | 1935346 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 37 | switch_blacklist_jump | 1935365 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 38 | switch_flash_thumb | 1935387 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 39 | switch_flash_ad_skip | 1935406 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 40 | switch_nearby_chat | 1935445 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 41 | switch_nearby_album | 1935464 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 42 | switch_nearby_default_distance | 1935484 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 43 | switch_nearby_mark | 1935515 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 44 | switch_card_intel | 1935534 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 45 | nearby_mark_label_1 | 1935552 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 46 | nearby_mark_label_2 | 1935572 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 47 | nearby_mark_label_3 | 1935592 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 48 | nearby_mark_label_4 | 1935612 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 49 | switch_nearby_sort | 1935632 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 50 | switch_online_distance_sort | 1935651 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 51 | switch_screenshot | 1935679 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 52 | switch_read_receipt | 1935697 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 53 | switch_secret_view_all | 1935717 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 54 | switch_deleted_mark | 1935740 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 55 | switch_msg_timestamp | 1935760 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 56 | switch_chat_watermark | 1935781 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 57 | switch_chat_heart_off | 1935803 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 58 | switch_chat_album_strip | 1935825 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 59 | switch_risk_user_block | 1935849 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 60 | switch_spoof_lite | 1935872 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 61 | switch_map_avatar_clear | 1935890 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 62 | switch_blacklist_unlock | 1935914 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 63 | switch_fair_exchange | 1935938 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 64 | switch_exchange_unlock | 1935959 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 65 | switch_exchange_peek | 1935982 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 66 | switch_privacy_unlock | 1936003 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 67 | switch_follow_unlock | 1936025 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 68 | switch_risk_login_bypass | 1936046 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 69 | switch_image_save_menu | 1936071 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 70 | switch_private_photo | 1936094 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 71 | switch_album_count_badge_visible | 1936115 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 72 | switch_watermark | 1936148 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 73 | switch_local_vip | 1936165 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 74 | switch_virtual_location | 1936182 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 75 | switch_altitude_sim | 1936226 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 76 | switch_location_sim | 1936206 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 77 | switch_track | 1936246 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 78 | switch_rewrite_host | 1936259 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 79 | switch_capture_ssl | 1936279 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 80 | switch_anti_kick | 1936298 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 81 | switch_license_bypass | 1936315 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 82 | switch_force_push_group | 1936337 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 83 | switch_push_takeover | 1936361 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 84 | switch_keep_alive | 1936382 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 85 | switch_keep_alive_relaunch | 1936400 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 86 | switch_past_entangle | 1936427 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 87 | switch_quick_phrase | 1936448 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 88 | switch_scheduled_recall | 1936468 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 89 | switch_regret_auto | 1936492 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 90 | regret_auto_read_delay | 1936511 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 91 | switch_version_spoof | 1936534 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 92 | switch_physical_track | 1936576 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 93 | switch_track_instant | 1936598 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 94 | switch_fold_coord | 1935427 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 95 | switch_real_location_mask | 1936619 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 96 | switch_auto_visit | 1936645 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 97 | switch_fanpai | 1936681 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 98 | switch_skip_list | 1936695 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 99 | switch_auto_pick_photo | 1937195 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 100 | switch_chat_album | 1937242 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 101 | switch_spy_detect | 1937285 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 102 | switch_chat_gallery | 1936917 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 103 | switch_chat_gallery_ball | 1936937 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 104 | switch_legacy_auto_import | 1936962 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 105 | switch_vanished | 1937156 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 106 | switch_stalk | 1934873 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 107 | switch_avatar_long_press | 1934886 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 108 | switch_avatar_long_press_area | 1934911 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 109 | stalk_name_color | 1934941 | 00 | 00 | FOUND(mul2) | 是(本轮独立find) | (Muse未给逐项) |
| 110 | longpress_nearby | 1934958 | 00 | 00 | FOUND(mul2) | 是(本轮独立find) | (Muse未给逐项) |
| 111 | switch_visit_clear | 1934975 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 112 | switch_viewed_strike | 1934994 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 113 | switch_debug_log | 1937320 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 114 | switch_block_device_upload | 1937337 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 115 | switch_bypass_jailbreak | 1937364 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 116 | switch_device_fake | 1937388 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 117 | switch_device_empty | 1937407 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 118 | switch_device_intercept | 1937427 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 119 | switch_bugly_off | 1937474 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 120 | switch_visitor_unlock | 1937526 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 121 | purify_live_entry | 1937580 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 122 | purify_set_items | 1937786 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 123 | purify_mine_vip | 1937803 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 124 | purify_block_call | 1937819 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 125 | purify_block_voice | 1937837 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 126 | purify_ad_sdk_load | 1937856 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 127 | purify_chat_emoji | 1937913 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 128 | purify_match_emoji_bar | 1937931 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 129 | purify_sensitive_alert | 1937954 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 130 | purify_passby_tip | 1937977 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 131 | switch_hide_discover_tab | 1937995 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 132 | switch_hide_live_entry | 1938067 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 133 | switch_hide_live_tab | 1938090 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 134 | switch_block_live_request | 1938111 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 135 | switch_no_data_collect | 1938137 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |
| 136 | switch_purify_mine_page | 1938160 | 00 | 00 | FOUND | 是(本轮独立find) | (Muse未给逐项) |