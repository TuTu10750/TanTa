# 任务书：白块实验版 v2——筛选行锚定修复（Arue 真机反馈 2026-12-14 01:44）

Tag: `074W109EXP2`
基线：Ai-TuTu main `e2440f3d4afeebf3f68ecada5f11f7061cf47fff`（不符即停）

## §0 真机现状
EXP1 有效：277→168 命中、身边去广开关 A/B 对照闭环（关变高开变低）。缺陷（两张截图）：稳态下「距离/在线」筛选行消失（被顶到标题区上方裁掉），下拉刷新时才露出；白块往中间收。目标：168 高度保持，筛选行稳态可见可点，位于「交友」标题下方。

## §1 修复（最小实验，不探针矩阵）
1.1 保留 EXP1 的 p_totalHeight 277→168。**开关并入身边页去广（Arue 2026-12-14 01:46 定）：去掉独立的 BHSwitch_white109_fix 与面板「实验」球，门控改用身边页去广开关 BHSwitch_no_nearby_ad；去广开=168，去广关=透传恢复。** 这是最终成品形态，不是实验开关。
1.2 定位筛选行所在视图（footer/subView，p_footerHeight=67 区域）与 emptyHeader/TopFix 的布局关系：高度减 109 后子视图为何上移被裁（frame origin 未随高度调整 / autoresizing / 约束锚点）。在 synchronizeTopHeaderWithHeight: 或 refreshUI 后做最小修正：把筛选行容器 frame 的 origin.y 锚定到标题下方可见位置（以开关开时 168 布局为准，关时恢复原布局），或等价的约束修正。只动身边页 TopFix 相关视图，不碰 bd_statusBar_H、不碰聊天/同城。
1.3 日志：修正前后筛选行 frame、header 高度、去广开关状态，tag 074W109EXP2。
1.4 Altare 编译，三件套归档 TanTa builds/；结果 results/white109-fix2.md 立即推 GitHub 写明全哈希与三件套 SHA；真机清单：身边稳态筛选行可见可点、下拉刷新、身边去广开关 A/B、聊天/同城往返。
1.5 两轮修不好停下报告具体卡点，不扩围。
