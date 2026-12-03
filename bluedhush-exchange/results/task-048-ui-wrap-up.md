# 任务 048 — UI 收尾（第三轮：只交 P1 完整映射表；不改代码、不编译）

> 依据 round 3 补充（GPT「需补做」）：本轮只做调查与交付映射表，不填标题、不改 HushSettingsRows.inc、不编译、不重排分组。

## 1）第一轮（P0 备份完成、P1 受阻、P2 待实现）
- P0：project-48.tar.gz（39 文件、409882 字节、SHA e46c1f13…）已推 project-sync/，解压验证通过。
- P1 第一轮受阻（无原版源，未编造）；P2 定义指标未实现。

## 2）第二轮 → 第三轮（P1 完整映射表）
- 来源：`docs/p1-panel-labels.md`（Muse 提供；9 组 109 开关逐项转录 + 数值/操作/信息行；各组计数与主面板一致）。
- 产出：**完整 116 行映射表** `results/p1-key-mapping.md`，每行 7 字段：工程key | 原版中文标题 | 原版分组 | 原版说明 | 映射依据(文档段) | 匹配状态 | 差异/原因。
- 统计：**116 项 = 唯一匹配 67 + 候选匹配 19 + 未匹配 30**。
  - 唯一匹配 67：key 语义与原版某开关名明确对应（如 switch_anti_recall→消息防撤回/聊天增强·消息处理、switch_device_fake→伪装设备指纹/风控·设备指纹、switch_virtual_location→虚拟定位/定位·虚拟定位）。
  - 候选匹配 19：语义近似但需核对（如 switch_auto_select_burn↔自动勾选闪照、switch_track_instant↔快速定位、switch_spoof_lite↔伪装客户端版本、switch_read_receipt↔悄悄查看 等），已列具体差异原因。
  - 未匹配 30：原版 9 组内无明确对应开关（如 switch_lite、qq_home、switch_chat_button_style、switch_nearby_mark、nearby_mark_label_1~4、switch_rewrite_host、switch_capture_ssl、switch_anti_kick、switch_force_push_group、switch_push_takeover、switch_keep_alive*、switch_no_data_collect 等），保留原 key、未猜。
- **数量关系对账（按收紧要求）**：工程 136 行 ≠ 原版 109 开关 ≠ 116 配置 key。136 行含数值项/操作行/信息行/段标题等非开关行；本表只对 116 个配置 key 按语义匹配，未强凑一一对应；原版分组仅记录，**未重排工程分组**。

## 3）变更审计（硬性门槛3）
- 本轮**未改任何代码**：HushSettingsRows.inc 已 `diff -q` 证明与 P0 备份完全一致（未填 title）。
- AntiRecall.m / Snapshot.m 与 P0 备份一致（零变更）。
- **未编译、未产出 -48、未推 builds。** diff 证据：HushSettingsRows.inc 与 /tmp/p48audit 备份 identical。

## 4）未完成项（P2 & -48 状态）
- P2 快滚：**未实现**（本轮只读判断）；实现需从零写滚动加速 hook + 真机验证数据序列，风险高需另排。
- -48：**未编**（本轮不编译）。P1 仅到「映射表」阶段，标题填充与工程分组处理需后续轮次（按 round 3 边界，重排分组超范围需另行提出）。

## 结论
- P1：**映射表已交付**（116 行完整、67 唯一/19 候选/30 未匹配、未强凑、未猜）；标题尚未填入代码（本轮不允许）。
- P2：未实现。-47 仍冻结。
