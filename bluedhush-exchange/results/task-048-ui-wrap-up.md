# 任务 048 — UI 收尾（第二轮：P1 部分填充完成 / P2 只读未实现）

## 1）第一轮（P0 备份完成、P1 受阻、P2 待实现）
- P0：project-48.tar.gz（39 文件、409882 字节、SHA e46c1f13…）已推 project-sync/，解压验证通过。
- P1 第一轮受阻：当时未找到原版标签源（dylib 无 UI 标签表、沙盒无 Preferences），未编造 116 行。
- P2：定义指标，未实现。

## 2）第二轮（P1 标签填充与对账结果 / P2 只读判断）
### P1 标签源
- 唯一来源：`bluedhush-exchange/docs/p1-panel-labels.md`（Muse 提供，9 组 109 开关逐项转录 + 数值/操作/信息行 + 分组副标题；各组计数与主面板一致）。文档明确：**116 key ≠ 116 英文标签；不许按 key 猜，未匹配保留原值/标待确认。**

### P1 填充做法与结果
- 行表结构 `{分组, key, title, subtitle, icon, 已解析}`（HushSettingsPanel.m 第13行）；**只改第 3 列 title（显示文案），第 2 列 key（switch_*）不动、功能/持久化不变**；第 1 列工程现有分组名（已中文）不动。
- 逐项对照 116 个英文 key：**可靠匹配到原版开关的 65 个，填原版确切中文标题**；**无法可靠对应的 51 个标「待确认」、保留原 key 名不强行翻译**（遵从"不猜"）。
- 完整 116 行逐项对照表见 `bluedhush-exchange/results/p1-key-label-mapping.md`（字段：工程分组 | key | 原版中文填充 | 原版分组 | 状态）。
- 已填示例：switch_anti_recall→「消息防撤回」(聊天增强·消息处理)、switch_device_fake→「伪装设备指纹」(风控与设备·设备指纹)、float_ball→「悬浮球入口」(入口与手势)、switch_virtual_location→「虚拟定位」(定位与追踪)。
- 待确认示例（保留原 key，未猜）：switch_lite、qq_home、switch_chat_button_style、switch_nearby_mark、nearby_mark_label_1~4、switch_rewrite_host、switch_capture_ssl、switch_anti_kick、switch_force_push_group、switch_push_takeover、switch_keep_alive*、switch_no_data_collect、purify_chat_emoji、purify_match_emoji_bar 等 51 个——文档 9 组内无明确对应开关，故标待确认。

### 行类型对账（按收紧要求1，不把109开关与136行一一对应）
- 136 行 ≠ 109 开关：含数值项（regret_auto_read_delay 已读后延迟秒数、switch_altitude_sim/location_sim 选址面板内开关）、操作行、信息行、段标题等。本工程行表是"配置键行"结构，与原版面板"开关+操作+数值+信息"混排不是逐行对应；本轮只对每个 key 行按其功能语义匹配原版开关名，**不宣称 136=109**。

### P2 只读可行性判断
- 工程内**无快滚实现**；"单次手势跨越行数翻倍"须从零写滚动偏移加速 hook（UIScrollView/聊天列表）+ 真机调参验证"不丢行"数据序列。本轮 P2 只读，**未实现**（不违反"无证据不编入"）。

## 3）变更审计（硬性门槛3）
- diff -rq（当前 vs P0 备份）：**仅 HushSettingsRows.inc 变化**（纯 UI 文案文件）；其余 Only in 为 *.before 备份/辅助脚本。
- `diff -q` 证明：**Modules/HushAntiRecall.m 无变化** ✓、**HushAntiRecallSnapshot.m 无变化** ✓。
- **结论：AntiRecall 代码零变更，有 diff 证据；未新增 hook、未碰撤回机制；-47 继续冻结。**

## 4）未完成项（P2 实现路径 & -48 编包状态）
- P2 快滚：**未实现**。路径：需从零写滚动加速 hook（候选 hook UIScrollView decelerationRate/setContentOffset 或聊天列表 pan），并真机验证五项指标 + 数据序列（连续/跳过/重复/错位/边界/排序）；风险高，须真机反复调参。
- 构建：本轮试编 **P1-only 包 `com.hush.bluedhush_5.19.4-50_iphoneos-arm64.deb`**（含 65 原版中文 + 51 待确认保留 key，无 P2）：deb 103256 字节 SHA-256 `abd49de349003a2ef056632feeb17aa43348903112a8d3513288bbed0f82a09a`；内部 dylib 439488 字节 SHA-256 `52c9d16e460c87ddaf8d73adb19869d47514e2381d83367f64c9db77521ae27a`。
- **说明**：该包 P1 仅部分完成（51 项待确认仍显示英文 key，非全中文）、P2 缺失、未真机验收，**不冒充完整 -48**；是否推 builds / 真机验收待定。

## 结论
- P1：**部分完成**（65/116 填原版中文并编译通过；51 待确认保留原值未猜；AntiRecall 零变更已审计）。
- P2：**未实现**（只读判断）。
- -47 仍冻结；不宣布撤回机制任何结论。
