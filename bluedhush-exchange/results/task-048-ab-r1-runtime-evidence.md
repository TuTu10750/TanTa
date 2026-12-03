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

## 第三批运行时证据（2026-12-03 15:57–16:00，GPT 裁决 16:02）

### 定位与追踪 7 开关
- 面板：4 小分类 / 9 项；Arue 先全关再按顺序开（全部 =ON，按面板自上而下）。
- 拨动：
  - switch_virtual_location = 虚拟定位（mapping 唯一匹配）
  - switch_real_location_mask = 真实位置混淆（mapping 候选→闭合）
  - switch_track = 位置追踪（唯一匹配）
  - switch_physical_track = 物理追踪（唯一匹配）
  - switch_track_instant = 快速定位（mapping 候选→闭合）
  - switch_fold_coord = fold 精确坐标（试验）（唯一匹配）
  - switch_map_avatar_clear = 地图找人头像清晰
- 第 7 项定性：Arue 确认动作顺序为先拨「地图找人头像清晰」开关、再点「地图找人头像缓存清理」；日志顺序一致：[Panel] switch_map_avatar_clear = ON（15:57:41.285）→ [MapAvatar] 缓存已清理（15:57:44.274，内存 0 条 + 磁盘文件已删）。map_avatar_clear 归属清晰开关；mapping 表第 47 行唯一匹配（缓存清理）被推翻；不应把后续缓存清理日志误当成该开关的行名或开关行为。
- 清理操作行（地图找人头像缓存清理）点按时无 [Panel] switch 行，仅有 [MapAvatar] 缓存已清理功能证据——暂记为无关联开关 key 的 ActionRow（口径：未观测到 key，不等于证实无 key；不得因本次无 [Panel] 行就虚构 key 或断言任何实现路径下都不存在 key）。

### 九组项数普查完成
- 定位与追踪 9 项 = 7 开关 + 2 非开关（清理操作行 + 已激活信息行）；三行「已开 0/2、0/4、0/1」为 section footer，不计入项数。
- 九组总计 142 行 / 109 开关 / 33 非开关（净化 36/36/0、聊天 23/16/7、隐私 30/26/4、视奸 8/4/4、照片 11/5/6、风控 10/7/3、自动化 10/5/5、入口 5/3/2、定位 9/7/2）。此前 31 为八组观测值，现由定位新增 2 个非开关行更新为 33，不构成矛盾。本次原版面板观察范围内的完整普查，保留逐分类计数依据。

### GPT 裁决（会话 (9)，2026-12-03 16:02）
- 7 项开关关联全部闭合；清理操作行暂记 ActionRow 的口径可接受；九组完整普查接受为 142 行、109 开关、33 非开关。
- R1 最终冻结仍 NO，R2 启动仍 NO。九组项数普查已完成，解除阻塞。剩余阻塞更新为：switch_chat_album 本尊行归属未闭合；switch_image_save_menu 行归属未闭合；longpress_nearby 真实归属未知（旧「长按底栏「身边」」候选已撤销）；49 项 UI 归属仍需逐项闭合。
- 执行边界：批准本批作为 R1 增量运行时证据与完整项数普查记录，修订 mapping 表中 7 项关联及第 47 行旧归属，更新总计为 142 / 109 / 33。不得修改冻结的 A/B/C/D 基线，不重复静态扫描，不启动 R2。

## 最终状态（第三批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 = 18 项关联闭合；推翻 3 项（area / nearby_mark / past_entangle 的“无对应开关”判断、longpress_nearby 候选、mapping 表第 47 行）；九组项数普查完成 142 / 109 / 33。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：switch_chat_album、switch_image_save_menu、longpress_nearby 三键行归属 + 49 项 UI 归属。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第四批运行时证据（2026-12-03 16:28–16:30，GPT 裁决 16:30）

### 照片与相册两行
- 面板：3 小分类 / 11 项；拨前 Arue 已清空日志。
- switch_chat_gallery = 展览馆入口（mapping 候选→闭合；拨动 OFF→ON）。
- switch_chat_gallery_ball = 聊天页照片墙球（mapping 唯一匹配→闭合；拨动 OFF→ON）。
- 拨动顺序与行序一致（先展览馆入口，后照片墙球）。
- [Vanished] 旁证（行为证据，口径已接受）：「别想玩消失」与「展览馆」开关状态变化时，展览馆入口即时刷新；入口可见性受两者共同影响。限制范围：仅支持入口刷新与两个开关状态有关；不据此推导额外的 key 归属、调用链或完整逻辑条件；不把 [Vanished] 日志替代 [Panel] 的直接开关关联证据。

### chat_album 三候选均排除
- switch_chat_album ≠ 展览馆入口（switch_chat_gallery）、≠ 聊天页照片墙球（switch_chat_gallery_ball）、≠ 聊天页相册 + 备注（switch_chat_album_strip）。本尊行仍未知。
- 下一步：照片与相册中尚未确认的行（普通照片入库、自动导入 Eric 大佬插件的闪照、发布时核对已选张数），继续按“直接拨动记录 + Arue 行名确认”闭合，不仅凭名称相似性归属。

### GPT 裁决（会话 (9)，2026-12-03 16:30）
- 2 项关联闭合；[Vanished] 旁证口径可接受；R1 最终冻结仍 NO，R2 启动仍 NO。
- 剩余阻塞：switch_chat_album、switch_image_save_menu、longpress_nearby 三键行归属 + 49 项 UI 归属。九组项数普查已完成，不再是阻塞项；本批不新增计数阻塞。
- 执行边界：批准本批作为 R1 增量运行时证据记录，更新 mapping 中两项关联及 switch_chat_album 的候选排除；不得修改冻结的 A/B/C/D 基线，不重复静态扫描，不启动 R2。

## 最终状态（第四批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 = 20 项关联闭合；推翻 3 项；chat_album 三候选均排除。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：switch_chat_album、switch_image_save_menu、longpress_nearby 三键行归属 + 49 项 UI 归属。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第五批运行时证据（2026-12-03 16:31–16:33，GPT 裁决 16:33）

### 照片与相册剩余三行
- 面板：3 小分类 / 11 项；拨前 Arue 已清空日志；Arue 确认拨动行序：普通照片入库 → 自动导入 Eric → 导入 Eric 的闪照 → 发布核对张数。
- switch_chat_album = 普通照片入库（拨动 OFF→ON，16:31:08）。**chat_album 本尊找到**；此前三个候选（展览馆入口、照片墙球、聊天页相册 + 备注）全部排除，不再保留为候选。
- switch_legacy_auto_import = 自动导入 Eric 大佬插件的闪照（mapping 唯一匹配→闭合；拨动 OFF→ON，16:31:11–12；拨动时弹出玻璃确认卡，确认后日志记“用户已确认；下次启动生效”——支持该开关存在确认及延迟生效行为，不进一步推断其内部持久化机制）。
- switch_auto_pick_photo = 发布时核对已选张数（拨动 OFF→ON，16:31:14–15）。mapping 表曾记其与「自动选中最近照片」重叠无法区分——本次按面板归属 + Arue 确认行序判定为照片与相册内发布时核对已选张数；不得再与聊天增强中的「自动选中最近照片」混淆。
- 导入 Eric 的闪照为操作行：点按无 [Panel] switch 行，暂记无关联开关 key 的 ActionRow（与定位清理行同口径：未观测到 key ≠ 证实不存在 key，不得自行构造 key）。
- 照片与相册 5 个开关全部闭合：switch_chat_gallery—展览馆入口；switch_chat_gallery_ball—聊天页照片墙球；switch_chat_album—普通照片入库；switch_legacy_auto_import—自动导入 Eric 大佬插件的闪照；switch_auto_pick_photo—发布时核对已选张数。

### GPT 裁决（会话 (9)，2026-12-03 16:33）
- 3 项关联全部闭合；导入 Eric 的闪照暂记 ActionRow 口径可接受；R1 最终冻结仍 NO，R2 启动仍 NO。
- 剩余阻塞：switch_image_save_menu 行归属未闭合；longpress_nearby 行归属未闭合；49 项 UI 归属未闭合，仍需逐项核验。switch_chat_album 已闭合，从阻塞清单移除。
- 执行边界：批准本批作为 R1 增量运行时证据，更新 mapping 中三项关联，撤销 switch_chat_album 的全部旧候选记录；不得修改冻结的 A/B/C/D 基线，不重复静态扫描，不启动 R2。

## 最终状态（第五批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 + 第五批 3 项 = 23 项关联闭合；推翻 3 项；chat_album 本尊找到；照片与相册、定位与追踪两组开关全部闭合。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：switch_image_save_menu、longpress_nearby 两键行归属 + 49 项 UI 归属。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第六批运行时证据（2026-12-03 16:44–16:47，GPT 裁决 16:47）

### 入口与手势
- 面板：1 小分类 / 5 项；拨前 Arue 已清空日志；16:44:16–36 重拨。
- float_ball = 悬浮球入口（[Panel] float_ball = ON 16:44:18；旁证 [FloatBall] 悬浮球已挂载）。入口组 3 个开关全部闭合。
- ball_icon = 悬浮球样式（字符串配置，非开关；[BallIcon] 行按点选顺序与图标一一对应）：气泡闪电=bubble_bolt、星芒=sparkle、骑手彩虹=rider、魔鬼=fish、Blued 水印=blued_mark、瘫了贴箱=blued_label。视频行副标题滞后一拍（最后点瘫了贴箱时仍显示 Blued 水印）不推翻映射；证据优先级为实际图标表现、点选顺序与 [BallIcon] 行为记录，而非延迟的副标题。
- longpress_nearby = 长按动作（字符串配置，非开关；[TabLP] 行）：menu=弹出菜单、stalk=直接打开「视奸列表」。本尊行归属闭合；已观测值闭合。须区分两层：longpress_nearby 对应「长按动作」选择器已闭合；该选择器所有可能配置值的完整枚举尚未完全闭合。
- module 值口径：menu、stalk 已由运行时日志证实；module 仅为命名规律推断，尚无运行时证据，不计入已证实枚举值；不得因 menu、stalk 已闭合就自动补齐第三个值。后续只需在原版选择器中实际选中「模块单」，核对 [TabLP] 输出即可，不需重查整个入口组。
- 再确认：长按底栏「身边」仍为 switch_avatar_long_press_area（16:44:31）；长按「我的」跳黑名单仍为 switch_blacklist_jump（16:44:36）；两者不能合并，不能恢复已撤销的候选归属。
- 入口与手势 5 行全部绑定（3 开关 + 2 选择器），继照片与相册、定位与追踪后第三个全闭的组。

### GPT 裁决（会话 (9)，2026-12-03 16:47）
- 3 项关联全部闭合；module 待证实口径正确；R1 最终冻结仍 NO，R2 启动仍 NO。
- 剩余阻塞：① switch_image_save_menu（唯一尚未闭合的明确开关行归属）；② 49 项 UI 归属。longpress_nearby 从阻塞清单移除；module 待证实属配置枚举完整性问题，不重新列为行归属阻塞。
- 执行边界：批准本批作为 R1 增量运行时证据，更新三项关联；不得修改冻结的 A/B/C/D 基线，不重复静态扫描，不启动 R2。
- 注意：第六批完整回复返回后，会话 (9) 页面底部出现“上下文窗口已达上限”提示——本批裁决完整性不受影响，但同一会话后续发送可能受限；下一批裁决须开新会话 (10)。

## 最终状态（第六批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 + 第五批 3 项 + 第六批 3 项 = 26 项关联闭合；推翻 3 项；chat_album、longpress_nearby 两本尊均已找到；照片与相册、定位与追踪、入口与手势三组全部闭合。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：仅 switch_image_save_menu 一键行归属 + 49 项 UI 归属。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第七批运行时证据（2026-12-03 16:47–16:53，GPT 裁决 16:53，新会话 (10)）

### 聊天增强（4 小分类 / 23 项；视频 48.6 秒 + 日志 16 条 [Panel]，顺序一一对应；入组 0/16 → 出组 16/16）
- 消息处理（9 开关）：消息防撤回=switch_anti_recall；消息补拉=switch_msg_heal；发送卡住自愈=switch_stuck_send_heal；去除截屏限制=switch_screenshot；关闭对话爱心=switch_chat_heart_off；闪照转照片=switch_flash_photo；闪文转普通消息=switch_flash_text；闪照免广告=switch_flash_ad_skip；显示具体时间=switch_msg_timestamp。
- 已读与撤回（2 开关）：悄悄查看=switch_read_receipt（再确认）；悄悄看全部=switch_secret_view_all（再确认）。
- 发送增强（5 开关）：快捷短语=switch_quick_phrase；自动选中最近照片=switch_auto_select_photo；自动勾选闪照=switch_auto_select_burn；后悔药=switch_scheduled_recall（再确认）；后悔药·自动撤回=switch_regret_auto（再确认）。
- 12 项新闭合（映射表原状态：11 项唯一匹配，auto_select_burn 候选匹配）；4 项再确认维持。
- 证据层级区分：switch_auto_select_burn 由候选升级为运行时归属闭合，不得反向声称映射表此前已唯一匹配。switch_auto_select_photo 与 switch_auto_pick_photo 必须保留为两个独立 UI 项，不得混淆。
- 非开关行（不计入 16 开关统计）：自动选图数量=SelectorRow（独立保留，不分配开关 key）；历史闪照转照片、历史闪文转普通消息=ActionRow（不分配开关 key）；已读后延迟秒数=设置导航行（key 未闭合）；备份聊天记录、还原聊天记录、管理备份=ActionRow。
- 执行结果 ≠ 归属证据：历史转换成功 0 不代表转换功能不存在，也不代表对应开关关闭；解密失败与取数上限属执行结果。已读后延迟秒数弹框显示 1 但无确认动作与对应日志，继续保持未闭合。

### GPT 裁决（新会话 (10)「裁决聊天增强闭合」https://chatgpt.com/c/6b112da3-7d0c-83ec-8db6-c0a78bbd0fa6，2026-12-03 16:53）
- 阶段性通过：聊天增强组 16/16 全闭（第四个全闭合分组）；12 项新关联闭合；4 项再确认维持；本批不需要补做、不需要重复测试、不需要扩大实验范围。
- R1 最终冻结仍 NO，R2 启动仍 NO。已闭合的四组锁定本轮裁决，不因后续其他组的调查而重复拨动；本批 16 个开关纳入正式映射基线。
- 审查要求：49 项必须区分已证实归属、候选归属、未归属、非开关行，不能只给出一个完成率数字。后续严格限定：只读核对现有映射表和证据索引；仅对 switch_image_save_menu 补充必要运行时证据；49 项逐条核对，不重复已闭合的四组；不修改功能代码、不新增 hook、不重编试包；不把 SelectorRow、ActionRow、导航行强行纳入开关 key 统计。

## 最终状态（第七批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 + 第五批 3 项 + 第六批 3 项 + 第七批 12 项 = 38 项关联闭合；推翻 3 项；照片与相册、定位与追踪、入口与手势、聊天增强四组全部闭合。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：仅 switch_image_save_menu 一键行归属 + 49 项 UI 归属（须按已证实/候选/未归属/非开关行四类逐条核对）。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第八批运行时证据（2026-12-03 16:52–16:58，GPT 裁决 16:58，会话 (10)）

### 净化中心（4 小分类 / 36 项；视频 52.3 秒 + 日志 36 条 [Panel]，顺序一一对应；入组 0/36 → 出组 36/36）
- 广告位（10）：净化总开关=purify_master；开屏广告与启动图=purify_splash_ad；动态流广告=purify_feed_ad；身边列表广告=purify_nearby_ad；来访页广告=purify_visitor_ad；全局横幅=purify_banner；身边页悬浮层=purify_float_layer；地图找人·引导弹窗=purify_map_guide；我的页广告=purify_mine_ad；动画广告位=purify_svg_ad。
- 界面元素（14）：安全提示条=purify_safe_tip；推广红点提示=purify_new_nav_tag；模糊标签=purify_blur_label；会话列表通话入口=purify_call_header；会话顶部卡片=purify_session_card；敏感内容净化=purify_sensitive；隐藏呼叫界面=switch_hide_calling_ui；隐藏紫色卡片=switch_hide_purple_card；欢迎奖励弹窗=purify_welcome_pop；详情页关注卡片=purify_follow_card；聊天大表情静止=purify_chat_emoji；移除大表情发送栏=purify_match_emoji_bar；敏感照片免提醒=purify_sensitive_alert；擦肩而过提示=purify_passby_tip。
- 入口与 Tab（7）：直播 / 服务入口=purify_live_entry；隐藏发现 Tab=switch_hide_discover_tab；隐藏直播 Tab=switch_hide_live_tab；隐藏直播内容=switch_hide_live_entry；我的页整体净化=switch_purify_mine_page；我的页 VIP 版块=purify_mine_vip；设置页精简=purify_set_items。
- 网络拦截（5）：拦截语音房请求=purify_block_voice；拦截直播请求=switch_block_live_request；拦截呼叫请求=purify_block_call；拦截事件上报=switch_no_data_collect；拦截广告 SDK 加载=purify_ad_sdk_load。
- 36 项全部为新闭合（映射表原状态：19 项无表内行、5 项候选、11 项唯一、1 项未匹配）。行名以视频为准：switch_hide_live_entry 对应「隐藏直播内容」（不得按 key 字面改写 UI 名）；switch_no_data_collect 对应「拦截事件上报」（原未匹配不影响本次闭合）。

### GPT 裁决（会话 (10)，2026-12-03 16:58）
- 阶段性通过：净化中心组 36/36 全闭（第五个全闭合分组）；36 项新关联全部通过；本批无需要补做的开关关联实验。
- 锁定事项一：purify_master 的 UI—Key 关联闭合，但其副标题「只开关本大类净化细项（23 项；独立项不受控）」的实际控制范围未证实——不得推断具体是哪 23 项，不得把副标题扩展成已验证的运行时控制关系。
- 锁定事项二：purify_ad_sdk_load（P1 净化组唯一原本关闭的开关）关联已闭合；原始状态（关）与本次试验结束状态（开）须分别保存，不得把本次拨动结果覆盖成原始默认状态；建议映射表分 original_state 与 runtime_test_state 两栏。
- 锁定事项三：防撤回前台全量复检（快照 3487 / 库中撤回态 0 / 缺行 131 / 后台比对 202ms）仅为进入净化中心时触发的独立旁证，与 36 项关联隔离——不得据此推断 131 条全部属于撤回消息、不得推断防撤回功能存在故障、不得推断净化开关改变了防撤回行为、不得作为任何净化 key 的归属证据。
- R1 最终冻结仍 NO，R2 启动仍 NO；五组锁定，不重复拨动；不得因本批 36 项全过就提前宣布映射工程完成。

## 最终状态（第八批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 + 第五批 3 项 + 第六批 3 项 + 第七批 12 项 + 第八批 36 项 = 74 项关联闭合；推翻 3 项；照片与相册、定位与追踪、入口与手势、聊天增强、净化中心五组全部闭合。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：仅 switch_image_save_menu 一键行归属 + 49 项 UI 归属（须按已证实/候选/未归属/非开关行四类逐条核对）。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。

## 第九批运行时证据（2026-12-03 17:04–17:14，GPT 裁决 17:14，会话 (10)）

### 自动化与筛选（3 小分类 / 10 行 = 5 开关 + 5 非开关行；视频 76.9 秒确认结构，重拨日志 17:12:18–17:12:31 含 5 条 [Panel]，顺序与视频行顺序一致；出组全开，主面板 5/5）
- 寻找目标 = switch_auto_visit（17:12:18.578）
- 跳过名单 = switch_skip_list（17:12:21.119）
- 翻牌子 = switch_fanpai（17:12:26.666）
- 在线列表按距离排序 = switch_online_distance_sort（17:12:27.657）
- 抓特务 = switch_spy_detect（17:12:31.053）
- 映射表原状态：4 项唯一匹配（skip_list、fanpai、online_distance_sort、spy_detect）；1 项候选匹配（auto_visit 无行名，本批由运行时证据闭合——本批最重要的新增关联）。

### 非开关行（独立保留，不分配开关 key）
- 寻找目标设置（设置导航行）、跳过名单管理（管理导航行）、筛选规则设置（设置导航行）、可疑名单（查看导航行）。
- 跳过显示方式（切换导航行）：[Skip] 日志见其取值「隐藏用户」「仅划线」，对应 key 未观测，归属状态未闭合；不得擅自并入 switch_skip_list。

### GPT 裁决（会话 (10)，2026-12-03 17:14）
- 阶段性通过：自动化与筛选组 5/5 全闭（第六个全闭合分组）；5 项新关联全部通过；本批不需要补测。
- 功能行为旁证不扩大归属结论：switch_auto_visit 拨动后 [FindTarget] 静默运行启动（锁定列表类型: 在线，目标 100000 人）与 switch_fanpai 拨动后 [FanPai] 入口已注入 UIView，仅登记为功能行为旁证；「目标 100000 人」记录为日志中的配置/目标值，不得写成已实际处理 100000 人；不得仅凭这些日志证明完整业务流程、实际筛选效果或最终目标处理结果。
- R1 最终冻结仍 NO，R2 启动仍 NO；六组锁定，不重复拨动；不得为追求形式上的全部完成重新打开已有完整双证据链的六个分组。

## 第十批运行时证据（2026-12-03 17:33–17:45，GPT 裁决 17:45，会话 (10)）

### 视奸与访问（2 小分类 / 8 行 = 4 开关 + 4 非开关行；视频 43.6 秒确认结构，清日志后重拨日志 17:42:59–17:43:05 含 4 条 [Panel]，顺序与视频行顺序一致；出组全开，主面板 4/4）
- 视奸模式 = switch_stalk（17:42:59.484）
- 资料页头像长按 = switch_avatar_long_press（17:43:00.751）
- 非会员也能删访问记录 = switch_visit_clear（17:43:04.201）
- 看过划线 = switch_viewed_strike（17:43:05.318；17:33:28.770 已有一次同值记录，本次再确认）
- 映射表原状态：4 项均为唯一匹配，运行时证据与之完全一致，无推翻。switch_avatar_long_press（资料页头像长按）与 switch_avatar_long_press_area（长按底栏「身边」）为两个独立 key，不得合并。

### 非开关行（独立保留，不分配开关 key）
- 视奸列表（打开导航行）、导出视奸数据（导出 ActionRow）、导入视奸数据（导入 ActionRow）。
- 昵称颜色（选择行）：选择器三值 绿色/蓝色/黄色，终值黄色（勾选）；两段日志均无命名该 key 的行，stalk_name_color 维持候选归属，不闭合，不计入新增闭合数。

### 自动化与筛选重拨再确认（无新闭合）
- 日志等级改信息档并清空后重拨（17:39:40–17:40:07），5 条 [Panel] 行全到：switch_auto_visit、switch_skip_list、switch_fanpai、switch_online_distance_sort、switch_spy_detect（第九批已闭合，本批再确认，不增加累计数）。
- 4/5 现象解释：17:33 主面板自动化 4/5 时关闭的是 switch_auto_visit；重开后停滞的批量访问恢复收集（17:39:47 收集到 55 名，17:39:54 收集到 80 名）。结论范围限制：仅确认该次 4/5 状态对应寻找目标关闭、重开后观察到恢复收集；不得由一次观察推导全部批量访问停滞都由该开关导致；不升级为新的 UI—Key 关联。
- 跳过显示方式两值再现（隐藏用户→仅划线），key 仍未观测，维持第九批登记，不得并入 switch_skip_list。

### 方法备注（日志等级调整）
- 日志等级由详细（V）改信息（I）：[Panel] 行为 [I] 级，保留；刷屏主力为 [D] 级（ProfileIntel 体型公式、AlbumSniff、Track 签名器等），已砍掉。尾巴覆盖窗口由约 5 秒拉长到 43 秒。红线：不得降到警告档（[Panel] 行会被一起砍掉）。

### GPT 裁决（会话 (10)，2026-12-03 17:45）
- 阶段性通过：视奸与访问组 4/4 全闭（第七个全闭合分组）；4 项新关联全部通过；本批不需要补测。
- 昵称颜色候选登记正确，维持候选；不得因选择器能正常改变取值就认定已获 key 归属证据，也不得因日志无 key 就认定该选择行无 key。
- R1 最终冻结仍 NO，R2 启动仍 NO；七组锁定，不重复拨动；后续只处理剩余的 switch_image_save_menu 和 49 项 UI 归属；昵称颜色、跳过显示方式继续保留在未闭合登记中，不要为了凑齐数量而强行归属。

## 第十一批运行时证据（2026-12-03 17:46–17:55，GPT 裁决 17:55，会话 (10)）

### 隐私与特权（4 小分类 / 30 行 = 26 开关 + 4 非开关行；视频 78.3 秒确认行序，清日志后逐个 OFF→ON 重拨日志 17:50:40–17:51:06 含 25 条 [Panel]，伪装客户端版本冻结未拨；出组 25/26）
- 显示对方属性 = switch_spoof_lite（17:50:40.539）
- 身边列表显示个性签名 = switch_nearby_signature（17:50:41.389；第二批已闭合，本批再确认）
- 身边列表显示隐私相册 = switch_nearby_album（17:50:42.781）
- 身边页默认「距离」 = switch_nearby_default_distance（17:50:43.656；第二批已闭合，本批再确认）
- 距离时间保密解锁 = switch_privacy_unlock（17:50:44.656）
- 关注粉丝数解锁 = switch_follow_unlock（17:50:45.606）
- 聊天页资料行 = switch_chat_watermark（17:50:46.498）
- 聊天页相册 + 备注 = switch_chat_album_strip（17:50:47.415；第二批已闭合，本批再确认）
- 相册数量标记 = switch_album_count_badge_visible（17:50:48.298；第二批已闭合，本批再确认）
- 相册授权快捷菜单 = switch_album_grant（17:50:50.158）
- 解锁隐私相册 = switch_private_photo（17:50:51.115）
- 去水印存图 = switch_watermark（17:50:51.798；第一批已闭合，本批再确认）
- 本地 VIP = switch_local_vip（17:50:52.532）
- 拉黑访问解锁 = switch_blacklist_unlock（17:50:53.803）
- 真实认证 = switch_fair_exchange（17:50:54.503）
- 换照限制解锁 = switch_exchange_unlock（17:50:55.170）
- 免交换直看 = switch_exchange_peek（17:50:56.020）
- 跳过 License = switch_license_bypass（17:50:57.566）
- 解锁查看所有访客记录 = switch_visitor_unlock（17:50:58.266）
- 卡片样式（一屏一人） = switch_nearby_mark（17:50:59.016；第二批已闭合，本批再确认）
- 注册用户标记 = switch_deleted_mark（17:51:02.187；行名按视频，映射表原写注销用户标记）
- 风险用户标记 = switch_risk_user_block（17:51:03.179）
- 聊天状态标记 = switch_past_entangle（17:51:04.095；第二批已闭合，本批再确认）
- 卡片资料预报 = switch_card_intel（17:51:05.071）
- 别想玩消失 = switch_vanished（17:51:06.517）
- 映射表原状态：新闭合 18 项中 3 项候选（spoof_lite、follow_unlock、deleted_mark）、3 项未匹配（chat_watermark、private_photo、exchange_peek），其余 12 项唯一；再确认 7 项全部与第一、二批闭合一致，落在行序对应位置，验证拨动顺序 = 面板行序。

### 3 项推翻（映射表已同步修正，见 results/p1-key-mapping.md 文末修订记录）
- switch_spoof_lite 原候选归属伪装客户端版本→实为显示对方属性；第 4A 轮冲突解决，switch_version_spoof 仍唯一对应伪装客户端版本（冻结）。
- switch_privacy_unlock 原限制解放·解锁隐私相册→实为资料透视·距离时间保密解锁；解锁隐私相册实为 switch_private_photo。
- switch_fair_exchange 原免交换直看→实为真实认证；免交换直看实为 switch_exchange_peek。

### 旁证与分组修正
- [NearbyMark] 行佐证 nearby_mark（卡片样式）与 card_intel（卡片资料预报）；[Vanished] 行佐证 vanished（别想玩消失）与展览馆入口联动（与第四批结论一致）。
- switch_risk_user_block 在原版 UI 里属于隐私与特权·账号标记，不在风控与设备——工程 inc 的「风险」组（仅此 1 行）是误分组，R2 须按行级映射纠正。

### GPT 裁决（会话 (10)，2026-12-03 17:55）
- 阶段性通过：18 项新关联全部通过；3 项原映射推翻全部成立；7 项再确认通过；隐私与特权 25/26 锁定（LOCKED_WITH_FROZEN_ITEM，不记为 26/26 全闭）；switch_version_spoof 继续冻结，不属于证据缺口；累计 101 项统计正确。
- 额外要求：3 项推翻已同步进入正式 mapping 基线（results/p1-key-mapping.md：8 行修正 + 文末修订记录，统计改为唯一 73 / 候选 16 / 未匹配 27），保留旧映射、推翻理由、新映射及本批证据索引。
- R1 最终冻结仍 NO，R2 启动仍 NO；八组锁定（七组全闭 + 隐私与特权含冻结项锁定），不重复拨动；不擅自解冻 switch_version_spoof。

## 第十二批运行时证据（2026-12-03 17:53–18:00，GPT 裁决 18:00，会话 (10)）

### 风控与设备（3 小分类 / 10 行 = 7 开关 + 3 非开关行；视频 32.1 秒确认行序，整组先清到 0/7 再逐个拨到 ON，日志 17:53:37–17:53:50 含 7 条 [Panel]，顺序与视频行序一致）
- 伪装设备指纹 = switch_device_fake（17:53:37.804）
- 设备码返回空值 = switch_device_empty（17:53:38.612）
- 拦截设备指纹上传 = switch_block_device_upload（17:53:39.471）
- 拦截设备指纹上报出口 = switch_device_intercept（17:53:40.287）
- 越狱检测绕过 = switch_bypass_jailbreak（17:53:41.671）
- 风险设备登录 = switch_risk_login_bypass（17:53:42.588）
- 关闭崩溃上报（诊断） = switch_bugly_off（17:53:50.190）
- 映射表原状态：7 项均为唯一匹配，无推翻。第 6 与第 7 项之间隔 7.6 秒：期间点了设备检测导航行（[RiskDevice] 行：设备检测卡已弹出），看完卡片回来再拨第 7 项，行序无错位，不构成证据缺口。

### 非开关行与行为旁证（不扩大归属）
- 设备检测（检测导航行）、日志等级（六档选择行）、查看运行日志（查看导航行），均不分配开关 key。
- 设备检测行为证据：14 项宿主检查原始值全部 YES、已改写为 NO；getDeviceId 真实长度 89 → 返回空；SmAntiFraud.getVdata 长度 1017–1029（不改写，保持原样）。不得将 getVdata 归入未观测的拦截 key，不得把宿主检查结果解释为所有设备风控接口均已被绕过。
- [Chat][防撤回] 前台全量复检（快照 3497 / 库中撤回态 0 / 缺行 131 / 198ms）为已裁决的孤立旁证（第 8 批），不计入本批任何 key 关联。
- switch_risk_user_block 不属于本组（第 11 批已裁决：隐私与特权·账号标记）；原版 UI 行级归属优先于工程侧按 key 名的语义分组。

### GPT 裁决（会话 (10)，2026-12-03 18:00）
- 通过：7 项新关联全部通过，风控与设备组 7/7 正式锁定；无 key 冲突、行序错位或需补做的关联证据；累计 108 项闭合、1 项冻结，统计正确；九组开关全部完成运行时绑定。
- 108 项映射基线即日起视为受控成果：后续任何分组修正必须保留原值、修改值、证据批次和修订原因，不得直接覆盖历史记录。
- R1 最终冻结仍 NO，R2 启动仍 NO；九组锁定，不重复拨动；下一步只推进 switch_image_save_menu 和 49 项 UI 归属，不再扩大已闭合的运行时实验范围。

## 最终状态（第十二批后）
- 累计闭合：第一批 3 项 + 第二批 8 项 + 第三批 7 项 + 第四批 2 项 + 第五批 3 项 + 第六批 3 项 + 第七批 12 项 + 第八批 36 项 + 第九批 5 项 + 第十批 4 项 + 第十一批 18 项 + 第十二批 7 项 = 108 项关联闭合；推翻 6 项；九组开关全部绑定：净化中心 36、聊天增强 16、隐私与特权 25（+1 冻结）、定位与追踪 7、自动化与筛选 5、视奸与访问 4、照片与相册 5、入口与手势 3、风控与设备 7；另有 1 项明确冻结（switch_version_spoof→伪装客户端版本）。
- R1 最终冻结暂不批准，R2 启动暂不批准。剩余阻塞：仅 switch_image_save_menu 一键行归属 + 49 项 UI 归属（须按已证实/候选/未归属/非开关行四类逐条核对）。
- 不需重跑 EVIDENCE-CLOSURE，不需再做静态扫描。本记录为增量追加，不改冻结基线。108 项映射基线为受控成果，修正须留痕。

## 第十三批裁决回（2026-12-03 18:09，会话 (10)）+ 49 项四分类正式入档

- GPT 裁决：阶段性通过。四分类框架通过，49 项四分类可作为第 13 批正式结论入档，但必须保留“已证实”“候选”“未归属”之间的证据等级差异；49 项分类完成 ≠ 49 项全部归属完成；R1/R2 继续冻结。
- 49 = 已证实归属 27 + 候选归属 2 + 未归属 14 + 非开关行 6。27 项为此前批次已取得运行时证据的历史成果，本批不重新验证、不重复拨动；2 项候选不是“部分闭合”，仍缺 Key—UI 运行时关联证据；14 项未归属表示原版存在 Key 但面板普查无对应 UI 行，不能进一步推断一定是内部配置；6 项非开关行不应进入开关绑定数量。
- Q1 switch_debug_log / switch_log_level：不批准运行时绑定。debug_log 归未归属，保留在原版 Key 清单；log_level 仅 CLOSURE 表建议关联日志等级选择器，尚未运行时闭合；日志等级选择器作为非开关值类型行登记，不得伪装成已证实 Key 绑定。两者均保留在配置清单中，标记关系未证实；不丢弃 debug_log，也不直接定性为内部配置。
- Q2 14 项未归属：R2 一律不建 UI、不新增未经证实的设置入口、不因 Key 名推测功能并实现对应 UI；保留原始 Key、表行号、原始状态及未归属理由；后续如有独立运行时证据，再通过新修订记录处理。分组：网络类 rewrite_host/capture_ssl、推送类 force_push_group/push_takeover、保活类 keep_alive/keep_alive_relaunch、其他 lite/qq_home/chat_button_style/flash_thumb/nearby_chat/nearby_sort。特别指出：nearby_sort 不得塞进已闭合的在线列表按距离排序行；force_push_group 与 push_takeover 不得仅凭命名合并；“不建 UI”是有面板普查证据支持的工程决策，“内部配置”则是尚未证实的语义判断，两者必须在报告中分开写。
- Q3 nearby_mark_label_1–4：非开关类型通过，逐项映射未闭合。四项从“待寻找开关行”中排除，按非布尔值配置项管理；四值成组输出已观测，但 Key 与具体文案值的逐项对应关系尚未闭合，不得写成“4 个 Key 与 4 个文案已逐一验证”。
- Q4 switch_image_save_menu：保留为唯一未闭合的重点候选。登记 status=CANDIDATE_UNVERIFIED；ui_observation=保存照片菜单项，三次视觉确认；runtime_key_evidence=NOT_OBSERVED。可以结束本轮重复观察，但不能裁决成已证实归属，也不能从阻塞项中删除。不批准现在直接做 A/B 测试：当前无已确认的面板拨动入口，改 Key 值须先证明配置修改路径、保存机制、读取时机和恢复机制，否则即使菜单消失也无法形成可靠因果证据。后续如做 A/B，必须先建立：(1) 原始配置快照及哈希；(2) 单变量修改，其他配置保持不变；(3) 明确的冷启动或热加载条件；(4) 修改前后同一保存流程的对照记录；(5) 恢复原值并验证恢复成功。
- Q5 stalk_name_color 与跳过显示方式必须区分。stalk_name_color：三值绿/蓝/黄已观测、Key 未观测，保留为 49 项中的候选，未闭合；不得与 ball_icon/longpress_nearby（有 Key 命名日志行）同等证据等级。跳过显示方式：两值隐藏用户/仅划线已观测、无原表 Key、Key 未观测，独立的非开关选择器记录，不进入 49 项总数；不得并入 switch_skip_list，不得在 R2 中创建推测映射。
- Q6 正式结论：原表 116 行修订后统计唯一 73 / 候选 16 / 未匹配 27；49 项分类 27+2+14+6；九组面板普查 142 行（109 开关 + 33 非开关行）；109 开关行已全部绑定（108 闭合 + 1 冻结 switch_version_spoof）；49 项中不存在需要新增的面板开关行；image_save_menu 仍未取得运行时 Key 关联证据；stalk_name_color 仍为候选，不得计入闭合；14 项未归属全部保留，不新增 UI。R1 继续冻结（image_save_menu 未闭合 + 分类成果尚需进入受控基线）；R2 继续冻结（不得新增未经原版 UI 证实的开关行）。
- 三个边界：(1) 分类完成不等于 Key 语义全部查明（14 项未归属、debug_log、label_1–4 逐项值映射均保留证据限定）；(2) 候选不等于闭合（image_save_menu、stalk_name_color 不得进入 108 项闭合计数）；(3) 冻结项不等于未识别项（switch_version_spoof 已有明确 UI 归属，不得混入 14 项未归属）。第 11 批 mapping 修订保留原值、修订值、批次、理由和证据索引；第 13 批新增分类记录，不得覆盖原始 116 行表或历史状态。
- GPT 结论：当前没有理由再做九组面板的重复拨动，也没有理由继续寻找第 110 个面板开关。后续唯一值得考虑的新增运行时实验，是在具备可恢复、单变量条件后，针对 switch_image_save_menu 做有因果对照的验证。下一步只做一件事：将本批四分类及上述限定写入 mapping 的增量修订记录，保持原表不可覆盖，并把 switch_image_save_menu 单独列为剩余证据缺口（本推送即执行此步）。

## 第十四批裁决回（2026-12-03 18:14，会话 (10)）

- GPT 裁决：通过，阶段性通过，可正式入档。三个问题均确认：(1) longpress_nearby 三值枚举 {menu, sheet, stalk} 闭合；(2) module 推断撤销，记入修订记录；(3) 本批可作为第 14 批正式结论入档。
- 证据：第 25 段（2026-12-03 18:12:27–18:12:42）[TabLP] 行直接观测到 longpress_nearby=sheet（18:12:33.307），三种值均有原版运行时输出。menu = 弹出菜单（第 6、23 批已证实）；sheet = 直接打开「模块单」（第 14 批首次观测）；stalk = 直接打开「视奸列表」（第 6 批已证实）。终值 stalk，保留为本次实验结束时的实际状态。
- 正式修订：旧记录 module（基于名称及选项语义的推断）→ 新记录 sheet（第 25 段 [TabLP] 直接观测）；修订原因：原版运行时输出明确给出 longpress_nearby=sheet。撤销 module，不得继续作为枚举值、别名或已观测值引用。注意：sheet 是三个可选值之一，不是整个枚举的唯一值。
- 证据强度限定：本批以第 25 段直接观测 sheet 为依据闭合枚举；“排除法”仅为辅助说明，不单独作为闭合依据。
- 范围限定：本批只闭合 longpress_nearby 的枚举值（status=ENUMERATION_CLOSED），不新增 UI—Key 归属数量，不改变第 13 批 49 项分类，不改变此前 108 项闭合及 1 项冻结的统计；第 13 批原结论保持不变；R1/R2 继续冻结。本批消除了 longpress_nearby 的枚举完整性缺口，但不构成解除 R1/R2 冻结的理由。
