# 06 未证实事项、冲突与缺失证据（task_id=048 / task_revision=048-S）

## A. 未证实事项（事实与推断分开；均为「缺证据」，不臆断）
1. **布局视觉参数**：主面板 9 组的排列（纵向/网格）、行高、图标、间距、对齐、分隔线、分组背景、状态标识（圆点/进度条）——无截图数值证据，未证实。
2. **不可见的点击行为**：各组入口触发方式（点/长按）、返回按钮与系统手势细节、滚动位置是否保留、关闭后是否恢复主面板状态、弹窗/选择器呈现方式（半屏/全屏/actionsheet）——docs 为可见文字，交互不可见，未证实。
3. **key ↔ 原版标签直接对照表**：缺（docs 只有标签；工程只有 key；无官方 key dump/Preferences），故 116 key→109 开关的映射多为语义推断（唯一匹配 66 亦非原版直接对照，仅语义充分）。
4. **功能消费者实现状态**：仅抽样确认 HushLocation replacement=NULL 未实现；其余 Module（HushPurify/HushGallery/HushBackup 等）replacement 是否实现、是否读取对应 key，**未逐项核实**。
5. **默认值**：各 switch_* 默认是否全关、是否有默认开项，未逐项核实。
6. **外部/深链入口**：宿主深链、URL scheme、快捷入口，未证实。

## B. 冲突（保留，不在结构设计自动解决）
1. **switch_version_spoof ↔ switch_spoof_lite**：争用原版「伪装客户端版本」，冻结；除非有区分二者的独立证据。
2. switch_image_save_menu ↔ switch_watermark：均指「去水印存图」，争用，需新证据。
3. purify_chat_emoji ↔ purify_match_emoji_bar：大表情相关两项，归属不明，需新证据。
4. switch_hide_live_entry ↔ purify_live_entry：直播入口相关，重叠，需新证据。

## C. 缺失证据清单（补证方向，供 Muse/Arue 决定）
- ①原版 key↔标签对应：需原版 Preferences plist / key dump / 原版工程 key 表。
- ②功能实现与消费者：需逐 Module 核对 replacement 是否实现、是否读 key、功能行为是否发生（含真机）。
- ③布局数值：需原版主面板/子面板高清截图或测量。
- ④交互行为：需原版真机录屏（进入子面板、返回、弹窗、选址）。
- ⑤30 未匹配 + 18 需新证据候选：见 4C-A 裁决（results/task-048-4c-adjudication.md）逐项缺证。

## D. 结论
- 本设计文档的「原版九组结构/子面板项/行类型」**有 docs 证据**（部分证实）；「布局数值、交互细节、key↔标签直接对照、功能消费者全貌」**缺证据（未证实）**。
- 不把 docs 可见项之外的行为当已知；不把工程当前"全开关"当作原版行类型。
