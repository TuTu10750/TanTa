# 任务 048 — 第四轮 C 只读调查报告（task_id=048 / task_revision=4C）

> 只读：不改代码、不改 inc、不编译、不产包、不推 builds。66 项已填不改；30 未匹配保持原值；spoof 冻结。每个结论分已证实/部分证实/未证实。

## 4C-A：19 项候选逐项裁决（不填标题）
裁决原则（GPT 五点）：①docs 是否有对应设置项；②原版标题是否唯一无争用；③原版说明与工程功能语义是否一致；④工程 key 是否有代码/配置证据支撑其功能；⑤是否与其他 key 争用同一原版标签。
总览事实（已证实）：工程 19 候选 key **绝大多数仅作配置键定义**（HushKeys.m/HushConfig.m 的 switch_* 常量），**无对应功能实现代码**；docs/p1-panel-labels.md 对应原版标签多为「操作行/数值行」或与相邻 key 语义重叠，缺 key↔标签的直接对应证据。因此**无一可无争议升级为唯一匹配**。

| # | key | docs对应（原版分组） | ⑤争用 | ④工程证据 | 裁决 |
|---|---|---|---|---|---|
|1|ball_icon|悬浮球样式(入口与手势，操作「选择」)|否|仅配置键,无实现|**需新证据**(缺:工程是否真为样式选项;行类型≠操作)| 
|2|switch_auto_select_burn|自动勾选闪照(聊天增强·发送增强)|否|仅配置键|**需新证据**(burn=阅后销毁 vs 勾选闪照语义)| 
|3|switch_deleted_mark|注销用户标记(隐私·账号标记)?"已删消息标记"?|否|仅配置键|**需新证据**(两种语义无法区分)| 
|4|switch_chat_album_strip|聊天页相册+备注(隐私·资料透视)|否|仅配置键|**需新证据**(album_strip=相册条,语义近似)| 
|5|switch_spoof_lite|伪装客户端版本(与version_spoof冲突)|**是(与version_spoof)**|仅配置键|**spoof冻结**(继续,不填)| 
|6|switch_follow_unlock|关注粉丝数解锁(隐私·资料透视)|否|仅配置键|**需新证据**(follow_unlock→关注 vs 粉丝数)| 
|7|switch_image_save_menu|去水印存图?(隐私·限制解放)|**是(与watermark)**|仅配置键|**需新证据**(与watermark争用)| 
|8|switch_watermark|去水印存图?|**是(与image_save_menu)**|仅配置键|**需新证据**(与image_save_menu争用)| 
|9|switch_track_instant|快速定位(定位·追踪)|否|仅配置键|**需新证据**(track_instant=即时追踪 vs 快速定位)| 
|10|switch_real_location_mask|真实位置混淆(定位·虚拟定位)|否|仅配置键|**需新证据**(掩码 vs 混淆)| 
|11|switch_auto_visit|寻找目标(自动化·批量访问)|否|仅配置键|**需新证据**(自动访问 vs 寻找目标入口)| 
|12|switch_chat_gallery|展览馆入口(照片·保存归档)|否|仅配置键|**需新证据**(聊天图库 vs 展览馆入口)| 
|13|stalk_name_color|昵称颜色(视奸·视奸,操作「选择」)|否|仅配置键|**需新证据**(行类型≠操作)| 
|14|longpress_nearby|长按底栏「身边」(入口与手势)|否|仅配置键|**需新证据**(长按附近 vs 底栏身边)| 
|15|switch_debug_log|日志等级(风控·诊断,操作「调整」六档)|否|仅配置键|**需新证据**(debug_log vs 日志等级)| 
|16|purify_chat_emoji|聊天大表情静止?(净化·界面元素)|**是(与purify_match_emoji_bar)**|仅配置键|**需新证据**| 
|17|purify_match_emoji_bar|移除大表情发送栏?|**是(与purify_chat_emoji)**|仅配置键|**需新证据**(match_emoji_bar vs 移除发送栏)| 
|18|purify_sensitive_alert|敏感照片免提醒/敏感内容优化(两项)|否|仅配置键|**需新证据**(对应哪一项不明)| 
|19|switch_hide_live_entry|隐藏直播内容/直播服务入口(与purify_live_entry重叠)|**是(与purify_live_entry)**|仅配置键|**需新证据**(重叠)| 

- 结果：**升级为唯一匹配 0 项；继续保留英文 0 项（均非"证据充分保留"）；需新证据 18 项；spoof 冻结 1 项（spoof_lite）；另 switch_version_spoof 冲突冻结，不计入 19 项候选统计；争用待定并入需新证据（image_save_menu/watermark、chat_emoji/match_emoji_bar、hide_live_entry/purify_live_entry）。**（GPT 审查 2026-12-03 12:41 裁定补正：裁决表 19 行 = 18 项需新证据 + 1 项 spoof_lite 冻结；version_spoof 为独立冲突项，另计。）
- 统一缺证：①原版 key 与原版标签的直接对应表（Preferences 或宿主 key dump）；②工程各 key 对应实际功能的实现代码（当前多为配置键桩）。补齐二者前不升级、不按 key 直译。

## 4C-B：面板点击交互只读审计（已证实）
核心事实：
- `HushSettingsPanel.m` 的 `tableView:didSelectRowAtIndexPath:` **为空**（仅 deselectRow），**点击任何行无任何动作**（已证实）。
- `cellForRowAtIndexPath` 把**每一行统一渲染为开关**（`showSwitch:YES`，effect 字段未用于区分操作行/选择器），无子面板/选择器/导航入口（已证实）。
- `Modules/HushLocation.m` 为 **hook 登记骨架**，注释明写「替换函数待实现（replacement 为 NULL，安装时只登记不 hook）」，即**定位功能未实现**（已证实）。
- `switch_virtual_location` / `switch_altitude_sim` / `switch_location_sim` 仅在 `HushKeys.m`/`HushConfig.m` 作**配置键定义**，**无功能实现代码**（已证实）。

逐项（虚拟定位/海拔模拟/位置模拟）：
| 项 | 当前行类型 | 原版预期 | 工程点击回调 | 功能入口 | 实际路径 | 问题分类 | 归属 |
|---|---|---|---|---|---|---|---|
|虚拟定位|普通开关|身边页点两行=开关;长按弹选址面板|仅 switchChanged 改配置值;didSelect 空|无(选址面板未实现)|点开关改 NSUserDefaults,不触发定位|功能未实现(主)+UI入口缺失(次)|051定位实现；UI选址/长按入口属048但依赖功能|
|海拔模拟|普通开关|选址面板内开关|同上报值|无|改配置值|功能未实现|051|
|位置模拟|普通开关|选址面板内开关|同上报值|无|改配置值|功能未实现|051|
- 归属判定：**功能本身不生效 = 功能未实现（051 定位）**；"行点击无子面板/选择器、无长按入口" = UI 入口缺失（048 范围，但因底层功能未实现，单独做 UI 入口也无实际效果）。开关状态能存取（HushConfig）但无消费者。→ 结论：虚拟定位等**主要是功能未实现（051），非单纯 048 UI 接线**；048 能做的是补"开关→子面板/长按入口"的 UI 连线，但需功能就绪才有意义。

## 4C-C：三份清单（不实施重构）
### 清单1 标签缺口（4C-A）
- 可填（升级唯一）：**0**
- 需新证据：17（上表，缺原版key↔标签对应 + 工程功能实现证据）
- spoof 冻结：switch_spoof_lite、switch_version_spoof（2）
- 30 未匹配：保持原值（不列细目，见 p1-key-mapping.md）
- 已填 66：不改动

### 清单2 面板交互故障
1. 所有行 didSelectRow 空 → 点击行无响应（UI 入口缺失，048）
2. 所有行渲染为开关，无操作行/选择器/子面板 → 操作类/数值类项无法交互（UI 接线缺失，048）
3. 虚拟定位/海拔/位置模拟功能未实现（HushLocation replacement NULL）→ 功能未实现（051）
4. 无长按选址入口（原版长按两行弹选址面板）→ UI 入口缺失（048，依赖051）

### 清单3 原版九组入口 vs 工程单层结构差异
- 原版：主面板 **9 组入口**（净化中心/聊天增强/隐私与特权/定位与追踪/自动化与筛选/视奸与访问/照片与相册/入口与手势/风控与设备），**每组点进子面板**。
- 工程：**单层长列表**，10 组平铺（净化/其他/界面·其他/附近/防撤回·闪照/相册/解锁/风险·检测/定位·追踪/偷看·访客），无二级子面板、无导航、无返回路径分层。
- 差异：入口结构、子面板导航、状态对应、返回路径均不同；属**面板架构任务**（独立任务，4C 不实施重构）。

## 4C-D：轮次历史索引（见下，写入 task-048-ui-wrap-up.md 4C 节）
