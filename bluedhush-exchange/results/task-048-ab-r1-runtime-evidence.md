# 048-AB-R1-RUNTIME-EVIDENCE 运行时证据增量记录（task_id=048；只读增量，不改冻结 A/B/C/D）

> 来源：Arue 在原版插件（BluedHush 5.19.4，真机）里拨动开关，原版日志 `[Panel]` 行直接记录 key；Arue 本人确认拨动的 UI 行名与顺序。日志值（设备标识/坐标/激活码/URL 参数/他人 uid）不转录。
> GPT 裁决：会话 (9)“审查裁决核验”，2026-12-03 ~15:44，标题「048 原版真机运行时证据裁决」，结论「3 项关联闭合，1 项计数修正」。

## 证据一：后悔药对闭合

- 「后悔药」= switch_scheduled_recall；「后悔药·自动撤回」= switch_regret_auto。
- 第一段（15:37:28–30，聊天增强内）：先 switch_regret_auto OFF→ON，后 switch_scheduled_recall OFF→ON。
- 第二段（15:42:07–10，聊天增强内；Arue 亲口确认顺序）：先拨「后悔药」→ switch_scheduled_recall OFF→ON（15:42:07.655 / 15:42:08.254），后拨「后悔药·自动撤回」→ switch_regret_auto OFF→ON（15:42:09.121 / 15:42:09.670）。
- 两段顺序相反但映射无矛盾：日志分别记录各自 key。regret_auto 关联阻塞解除，属直接运行时绑定证据；E1 对应结论已更新。

## 证据二：去水印争用闭合

- 「去水印存图」= switch_watermark。
- 15:37:41–44，隐私与特权面板打开期间，switch_watermark 连续拨动 6 次（OFF/ON×3）；P1 隐私与特权内水印相关行仅「去水印存图」一行（限制解放）；日志直接记录 key，面板上下文与唯一候选 UI 行吻合。
- switch_watermark 与 switch_image_save_menu 必须保持独立：前者已证实，后者本次未拨动、仍待证实；不得因两者都涉及图片保存就合并或推定归属。

## 证据三：子面板项数修正（R1 Table B/C 估计）

- 新增：自动化与筛选 3 小分类 / 10 项（P1 开关 5 → 非开关行 5）。
- 七组已观察面板非开关行合计 29：净化 0、聊天 7、隐私 4、视奸 4、照片 6、风控 3、自动化 5。
- 048-S 02 原估计 ActionRow≈20 + SelectorRow≈2 + InfoRow 2 = 约 24 项已被实际观测推翻，修正为：“已观测七组非开关行至少 29 项；定位与追踪、入口与手势尚未完成实机定位。原 24 项估计已被实际观测推翻，不得继续作为完整面板总数。”
- 不得直接把 Table B/C 最终总数冻结为 29：29 是已观测组计数、不是完整面板总量；ActionRow / SelectorRow / InfoRow 分类仍须逐行核对；缺失两组可能继续增加数量。本次只修正估计、追加证据，不改动冻结 A/B/C/D 基线。

## 仍待证实（未解除）

- longpress_nearby 双属：非开关行，无开关可拨；[Panel] 开关日志不能证明双属关系，仍需运行时观察该行实际创建、绑定或触发路径。
- switch_chat_album 本尊：本次未拨动，仍待证实。switch_chat_album_strip 的行在隐私与特权（15:38:27–29 拨动 4 次），但具体行名未确认，且已明确排除于本次裁决；strip 的证据不得转移给 chat_album 本尊。
- switch_image_save_menu：本次未拨动，仍待证实；如仍属 R2 功能绑定范围，仍是 R2 阻塞项。

## 子面板进门行（原版自报「小分类 / 项」）

| 组 | 小分类 | 项 | P1 开关 | 非开关行 |
|---|---|---|---|---|
| 净化中心 | 4 | 36 | 36 | 0 |
| 聊天增强 | 4 | 23 | 16 | 7 |
| 隐私与特权 | 4 | 30 | 26 | 4 |
| 视奸与访问 | 2 | 8 | 4 | 4 |
| 照片与相册 | 3 | 11 | 5 | 6 |
| 风控与设备 | 3 | 10 | 7 | 3 |
| 自动化与筛选 | 3 | 10 | 5 | 5 |
| 定位与追踪 | — | 未观测 | 7 | — |
| 入口与手势 | — | 未观测 | 3 | — |

每面板另有 1 项标注「标准版不适用」；表格留白行：sectionHeaderTopPadding setter 有（改前 自动）。

## 最终状态

- 本次运行时证据采纳；regret_auto / scheduled_recall / switch_watermark 闭合；非开关行计数修正为至少 29。
- R1 最终冻结暂不批准，R2 启动暂不批准。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第二批运行时证据（2026-12-03 15:49–15:54，GPT 裁决 15:56）

### 入口与手势一对
- 面板：1 小分类 / 5 项（P1 开关 3 → 非开关行 2：悬浮球样式、长按动作选择器）。
- 拨动（15:49:14–24，均拨前关、拨后拨回）：switch_avatar_long_press_area 6 次 ON↔OFF；switch_blacklist_jump 6 次 ON↔OFF。
- Arue 确认行名：「长按底栏「身边」」= switch_avatar_long_press_area；「长按「我的」跳黑名单」= switch_blacklist_jump。

### 隐私与特权六开关
- 面板：4 小分类 / 30 项；拨前 Arue 已清空日志（15:50:24）。
- 拨动（15:50:59–15:51:13，全部拨前关、拨后拨回）：
  - switch_nearby_signature = 身边列表显示个性签名（mapping 唯一匹配）
  - switch_nearby_default_distance = 身边页默认「距离」（mapping 唯一匹配）
  - switch_chat_album_strip = 聊天页相册 + 备注（mapping 候选匹配；第二遍确认，15:38 段与本段一致）
  - switch_album_count_badge_visible = 相册数量标记（mapping 唯一匹配）
  - switch_nearby_mark = 卡片样式（一屏一人）；[NearbyMark] 旁证“开 ⇒ 允许自动融入 / 关 ⇒ 退出卡片模式”（旁证仅支持本键卡片模式语义，不得扩大为其他 nearby 相关 key 的归属证据）
  - switch_past_entangle = 聊天状态标记
- Arue 确认行名顺序：先一屏一人，后聊天标记。

### 两项推翻（GPT 接受）
- 推翻 A：mapping 表“无对应开关”判断作废——switch_avatar_long_press_area 是真实开关（非区域配置值）；switch_nearby_mark、switch_past_entangle 均为隐私与特权内真实开关。三项应从 mapping 表“无对应开关”类移除，改为已由原版运行时证据闭合。区分：switch_avatar_long_press_area（长按底栏「身边」）与 switch_avatar_long_press（资料页头像长按）是两个不同 key、不同面板行，不得合并。
- 推翻 B：longpress_nearby ≠ 「长按底栏「身边」」，旧候选作废，真实归属未知。拨「聊天页相册 + 备注」时只出 strip 一个 key，未出 switch_chat_album → 该行已归属 strip；chat_album 本尊未由该行触发（口径收紧：不扩大为未经测试的全局行为断言）。

### 计数更新
- 八组非开关行合计 31（净化 0、聊天 7、隐私 4、视奸 4、照片 6、风控 3、自动化 5、入口 2）；定位与追踪未观测，标注“未计入 / 待观测”，31 不得写成面板完整总数。

### GPT 裁决（会话 (9)，2026-12-03 15:56）
- 8 项关联全部闭合；两项推翻成立；31 接受为当前观测值。
- R1 最终冻结仍 NO，R2 启动仍 NO。剩余阻塞：switch_chat_album 本尊行归属未找到；switch_image_save_menu 行归属未闭合（不得借用 switch_watermark 的「去水印存图」证据）；longpress_nearby 真实归属未知；49 项 UI 归属仍需逐项闭合；定位与追踪未观测、项数未知。
- 执行边界：本批可作为 R1 增量运行时证据记录，修订 mapping 中被推翻的旧判断及当前计数；不得修改冻结的 A/B/C/D 基线，不启动 R2，不重复静态扫描。

## 最终状态（第二批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 = 11 项关联闭合；两项推翻成立；非开关行当前观测 31（定位与追踪待观测）。
- R1 最终冻结暂不批准，R2 启动暂不批准。Arue 已拿到下一批可验证清单（定位与追踪项数 + 3 个关着的开关、照片与相册两行、身边页长按、聊天长按图片、净化唯一关着的开关）。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。
