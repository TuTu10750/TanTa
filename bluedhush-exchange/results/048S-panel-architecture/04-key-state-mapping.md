# 04 UI 项目 · key · 读写状态 · 功能消费者 对应关系（task_id=048 / task_revision=048-S）

> 证据等级：已证实（原版 UI 证据 + 工程读写代码证据）/ 部分证实（只确认一端）/ 未证实（仅命名或语义）/ 冲突（多 key 争用或矛盾）。
> 区分 UI 状态与功能运行状态：①UI 能否正确显示 ②能否持久化 ③是否存在功能消费者 ④功能行为是否真正发生。

## 链路结构（工程）
`原版 UI 项 → 工程 HushSettingsRows.inc 行(group,key,title) → 配置 key(switch_*) → 读：HushConfig isEnabled: / 写：HushPanel switchChanged→setEnabled(NSUserDefaults) → 功能消费者：各 Module(HushAntiRecall/HushPurify/HushLocation/… 的 replacement)`
- 已证实：key 定义于 HushKeys.m / HushConfig.m；面板读写走 HushConfig（NSUserDefaults switch_* 键）；开关状态可持久化（写 NSUserDefaults）。
- 已证实（关键差距）：**大量功能消费者缺失**——Modules/HushLocation.m 等为 hook 登记骨架 replacement=NULL（注释“替换函数待实现”）；即 UI 开关能存值，但无模块读取并改变行为。

## 四类典型映射（样本；完整 116 行见 p1-key-mapping.md）
| 原版 UI 项 | 工程 key | 读 | 写 | 功能消费者 | 证据等级 | ①显示②持久③消费者④行为 |
|---|---|---|---|---|---|---|
|消息防撤回|switch_anti_recall|HushConfig|HushConfig|HushAntiRecall(有实现)|部分证实(UI+键证实;行为属-47冻结)|①是②是③是(但-47冻结)④未验证|
|闪照转照片|switch_flash_photo|HushConfig|HushConfig|HushPurify/HushAntiRecall?|部分证实|①是②是③需核④未证实|
|虚拟定位|switch_virtual_location|HushConfig|HushConfig|HushLocation(replacement=NULL)**未实现**|已证实(未实现)|①是②是③**否**④**否**|
|海拔/位置模拟|switch_altitude_sim/switch_location_sim|HushConfig|HushConfig|无(选址面板未实现)|已证实(未实现)|①是②是③否④否|
|伪装客户端版本|switch_version_spoof|HushConfig|HushConfig|?|**冲突**|与 spoof_lite 争用,冻结|
|悬浮球入口|float_ball|HushConfig|HushConfig|HushFloatBall?|部分证实|①是②是③需核④未证实|

## 冲突与争用（保留，不在结构设计自动解决）
- **switch_version_spoof ↔ switch_spoof_lite**：争用同一原版「伪装客户端版本」，冲突冻结；除非找到区分二 key 的独立证据。
- switch_image_save_menu ↔ switch_watermark（去水印存图）；purify_chat_emoji ↔ purify_match_emoji_bar（大表情）；switch_hide_live_entry ↔ purify_live_entry（直播入口）——均「需新证据」，不填、不合并、不擅自二选一。

## 一 key 多用 / 一 UI 多 key / 临时 vs 持久
- 未证实：是否存在多 UI 项共用一 key、或一 UI 项涉多 key（docs 仅标签，未给 key 映射；工程 key 命名与 docs 标签无直接对照表 → 多数只能部分证实）。
- 默认值：全部 key 默认关（HushConfig 默认 false，需核）；持久化：是（NSUserDefaults switch_*）。
- 临时运行状态（如定位当前坐标）：非 switch_* 持久开关，属运行态，未纳入本表。

## 依赖关系（硬性）
- **虚拟定位/海拔模拟/位置模拟：048 可设计 UI 入口，但 051 底层功能实现前，不得宣称可用功能**（现状：功能未实现，只是可点击空壳甚至点不动）。
- 快滚（P2）：需新增 hook，未授权，未实现。

## 结论
- 已证实：key 定义、面板读写、持久化链路存在；**功能消费者广泛缺失**（replacement=NULL）。
- 部分证实：各 key ↔ 原版标签映射（唯一匹配 66 有语义依据但非原版直接对照；候选/未匹配无映射）。
- 未证实/冲突：key↔标签直接对照表缺失、spoof 及其它争用、默认值细节。
- **UI 状态≠功能生效**：多数开关「显示/持久化=是，功能消费者=否，行为=否」。
