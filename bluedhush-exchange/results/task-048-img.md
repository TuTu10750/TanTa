# 任务 048-IMG — image_save_menu 沙盒对照（只读查询）· A/B 补做完成版

task_id: 048 · task_revision: 048-IMG · 执行时间: 2026-12-04（补做 2026-12-03 因沙盒故障未跑的沙盒对照 A/B）· 新沙盒 sg-sgp03.

> 结论等级：DIRECT=直接观测 / CORROBORATED=旁证 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到（≠不存在）。本轮不把只读共现包装成因果。

## 一、数据来源与可达性
- 原版沙盒数据：本地实时挂载 `/var/minis/mounts/Blued原版插件`（含 2026-12-03 保存事件时段日志/配置/DB）；另仓库快照 `bluedhush-sandbox-data/`（2026-12-02 归档，hooo 19478 行、DB、hush 数据）用于历史段对照。
- 工程端：`livecontainer/Data/Application/334B9464-…/`（com.danlan.xiaolan.app）。经核：其 `Documents/hooo` 与 `Library/Preferences/com.danlan.xiaolan.plist` 与"Blued原版插件"挂载**内容一致（plist 同 SHA `d7412052…`，hooo 首尾一致）→ 实为同一 App 容器的两个挂载视图，工程端无独立副本可对照**（DIRECT）。
- 系统照片库/DCIM：**不可达**（无 DCIM/Photos 挂载）→ 最终保存文件位置 UNKNOWN。

## 二、任务1 — 两个 Key 当前值（两时点复核）
- 配置文件：宿主 NSUserDefaults `com.danlan.xiaolan.plist`（bplist00）。两时点：2026-12-02 快照 457,994B/4241键/SHA 932802e2…；2026-12-03 21:59 当前 460,673B/4246键/SHA d7412052…；**switch_ 键数均 82**。
- **`switch_image_save_menu` = NOT_PRESENT（两次均无；日志 4 段+本轮亦无该键名）→ DIRECT**：该键在运行配置中不存在（不是 OFF；缺失≠关闭；是否有默认/运行时赋值证据=无）。82 键中其余多数均有显式值（插件写默认），故此键缺失属**结构性缺席**。
- **`switch_watermark` = True（两次一致）**；chat_gallery/legacy_auto_import=True。值 True ≠ 照片带水印结果（水印另见资料页相册，聊天照片本就无水印，见补充说明）。

## 三、任务2 — 保存窗口文件变化（扩展范围）
- 核心窗口 2026-12-03 18:20:48–18:21:08（设备本地时区，文件系统秒级精度）。
- App 沙盒 Documents/Library/tmp：18:19–18:23 **零文件新建/修改（DIRECT find，两容器一致）**。
- `.beacon/`（腾讯 COS 缓存）：18:20 有 `.COS_beacon.db-wal/-shm/.plist` 更新（缓存写入，非照片保存，DIRECT）。
- hush 数据文件：`hush_gallery_index/badge/pics` mtime 19:51–19:55（窗口后约 1.5h，非窗口内）；`hush_local_store` 21:59。
- 系统照片库/DCIM：不可达（UNKNOWN）。**不得因 Documents 无新图判"插件未落盘"**——最终保存文件在照片库，本轮不可达。

## 四、任务3 — 运行日志（hooo）
- 覆盖：`hooo` 首行 18:13:40「日志已清空（卡片内清空）」→ 覆盖 18:13:40–21:59:08；之前段已截断（日志轮转/清空，DIRECT）。`hooo.1` 为更早段。
- 核心窗口 18:20:48–18:21:08 逐行（DIRECT）：
  - `18:20:50.311 [Chat][push] PushPackage messageType=2 messageId=116`（图片推送到达）
  - `18:20:50.310/311/312 [Chat][聊天相册] 归档图片：msg=116 ×3`（**接收瞬间自动归档**，属 chat_gallery/legacy_auto_import=True 路径）
  - `18:20:50 前台全量复检/角标命中「已拦截撤回」/Purify/Tab角标/时间戳写入` 等
  - **全程无「保存照片/保存到相册/saveMenu」类日志（NOT_OBSERVED）**
  - `18:20:54.678 [Chat][后悔药] 菜单 hook 装载：reloadData/layout/hideMenu（Blued.BDCustomMenuView）` → **插件 hook 的是宿主菜单类 BDCustomMenuView（CORROBORATED：菜单由宿主构建）**
- 关键词（保存/图片/菜单/原图/水印/相册/下载/导出/照片…）命中 143 行；其中"保存"18 处全为 VC/位置/索引保存（非保存照片），"菜单"4 处全为后悔药 BDCustomMenuView hook。

## 五、任务4 — 工程端对照
- 与"原版"同一容器（见一），无独立数据；配置、hooo、窗口文件均同。→ 无法据工程端差异做对照（DIRECT/UNKNOWN）。

## 六、任务5 — 两张照片身份核对
- msg115：messageType=2（图），fromId=100938367，sendTime 2026-12-03 10:20:21 UTC（=18:20:21 京），messageContent=URL(与 msg116 不同)。
- msg116：messageType=2，fromId=120159476，sendTime 10:20:48 UTC（=18:20:48 京），content=`https://chatfiles.bldimg.cn/chatfiles/users/120159476/120159476_1796293245_64652.jpg`。
- → **两条不同消息（不同 messageId/时间/方向/文件 URL）→ 判为两次独立保存事件、非同图（DIRECT）**。图片实际文件在系统照片库，不可达 → SHA/尺寸/EXIF 取得 UNKNOWN（不同 URL 不能 100% 证明内容不同，仅强旁证非同一）。

## 七、结论（按等级，不混用）
- switch_image_save_menu 在运行配置**两时点均缺失**：DIRECT。
- 保存窗口（18:20:48–18:21:08）插件**无保存动作日志**：NOT_OBSERVED（限 hooo 该段；≠不存在，但该段确无）。
- 保存照片菜单由**宿主 BDCustomMenuView** 构建、插件仅 hook 其加「后悔药」项：CORROBORATED（旁证 Arue 假设(1)）。
- 插件对 msg116 归档图片：DIRECT（接收自动归档，chat_gallery 路径，非用户保存）。
- 两照片非同图/两次独立事件：DIRECT；文件级 SHA：UNKNOWN。
- **switch_image_save_menu 是否控制保存菜单：倾向否证但仍 UNKNOWN**——三条独立线索（键不存在 + 保存窗口无相关日志 + 无 saveMenu/save 相关 hook）都指向"该键未参与保存菜单"，但只读、无开关值对照，不能绝对证伪（可能恒开不写键）。
- 插件是否使"所有照片均可保存/原图无水印"：UNKNOWN（无来源↔结果有效对照；聊天照片本就无水印不属水印命题）。

## 八、证据索引 / 未检查范围
- 已查：com.danlan.xiaolan.plist（两时点）、hooo（18:13:40–21:59:08）与 hooo.1、App 沙盒 Documents/Library/tmp（18:19–18:23）、.beacon、hush_* 数据 mtime、100938367DB.sqlite messageTable(sessionId=120159476, msg 113–118)、工程端容器(同源)。
- 未查/不可达：系统照片库/DCIM 最终保存文件（无挂载）、图片文件 SHA/EXIF（文件不可达）、宿主 BDCustomMenuView 二进制（沙盒无原版宿主可执行）。
- 阴性结果限制：NOT_OBSERVED 仅覆盖所列日志时段与路径；日志 18:13:40 前已清空，早期段不可复核。

## 九、为何仍不足以最终闭合 switch_image_save_menu
- 只读无法做开启/关闭 switch_image_save_menu 的单变量对照（该键甚至不存在，无值可拨）；保存动作由宿主 BDCustomMenuView+宿主保存逻辑完成，插件侧无带日志的保存代码路径可观测；最终保存文件在不可达的照片库。要找保存相关 key，需转向宿主菜单/保存逻辑（插件未介入）或判定该 key 为废弃/未实现项。A/B 写入实验仍需五项前提（快照哈希/单变量/冷热加载/对照记录/恢复验证），本轮只读不触发。
- 既有结论不变：108 项闭合 + switch_version_spoof 冻结；R1/R2 冻结；-47/-52 冻结。未改配置/未写文件/未编译/未产包。
