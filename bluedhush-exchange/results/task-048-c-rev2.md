# 任务 048-C-REV2 — watermark inventory 修正（只读记录修正）

- task_id: 048 · task_revision: C-REV2 · 类型：只读记录修正（不改代码、不编译、不产包、不推 GitHub）
- 执行：2026-12-04 23:55–00:05 · 沙盒 sg-sgp03
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与基线

| 项 | 值 |
|---|---|
| 仓库 Git commit（执行时） | `3252c3b`（048-C-REV2 任务书推送后） |
| 源码快照 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` |
| 调查路径 | `/tmp/r2work/BluedHush` |
| `HushSettingsRows.inc` SHA-256 | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` |
| 父侧行表 SHA-256 | 当前父侧不可直接读取 → UNKNOWN（历史父侧 proj-48AB 仅作对照） |

**基线复核**：109 SwitchRow；唯一 key 108（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28；20 项面板有 mapping 无全部在 Defaults。均与 C-REV1 一致。

**漂移记录**：任务书 §3.1 旧表述“switch_watermark 不在 109 行内”与实测冲突；本轮实核为 **行表第 74 行（SwitchRow 序号 65）**，属 109 行 inventory。仅记录，不改源码/证据。

---

## 1. watermark 行 74 证据（DIRECT）

| 字段 | 值 | 证据 |
|---|---|---|
| 行表位置 | `HushSettingsRows.inc` 第 74 行；SwitchRow 序号第 65 个 | DIRECT（文件实测） |
| key | `switch_watermark` | DIRECT |
| 行标题 | 去水印存图 | DIRECT |
| 所在组/段 | 隐私与特权 / 限制解放 | DIRECT |
| 消费者证据 | 全工程（`.m`/`.h`/`.inc`/Tweak.x）grep `isEnabled:`/`setEnabled:`/`stringForKey:`/字面 key/常量名/动态拼接：仅命中 `HushKeys.h`（常量声明）、`HushKeys.m`（常量赋值）、`HushDefaults.inc`（默认 0）、本行表；**0 处读取**。AntiRecall 的 album_ban_save / feed_pic_ban_save 是透传桩（只日志 + 调 orig，不读 key） | DIRECT（在所列范围内未发现读取） |
| 注册默认值 | `0`（OFF），来源 `HushDefaults.inc` | DIRECT（源码默认） |
| 真机当前有效状态 | **UNKNOWN**（设备侧配置导出不可得；仅源码默认值不能代替真机状态） | UNKNOWN |
| 归属 | **UNKNOWN**，不预设 Gallery/050 | — |

**口径**：消费者状态是独立属性：`在所列范围内未发现读取`（不等于不存在消费者）；不把“无消费者”当第五类，不把 watermark 排除出 109 行。

---

## 2. 109 行分类重算表（四类互斥 + 消费者状态独立列）

| 行表行号 | Switch# | key | 标题 | 组 | 四类之一 | 消费者状态（独立） | watermark 默认值 | 证据 |
|---|---|---|---|---|---|---|---|---|
| 3 | 1 | switch_anti_recall | 消息防撤回 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 4 | 2 | switch_msg_heal | 消息补拉 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 5 | 3 | switch_stuck_send_heal | 发送卡住自愈 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 6 | 4 | switch_screenshot | 去除截屏限制 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 7 | 5 | switch_chat_heart_off | 关闭对话爱心 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 8 | 6 | switch_flash_photo | 闪照转照片 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 9 | 7 | switch_flash_text | 闪文转普通消息 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 10 | 8 | switch_flash_ad_skip | 闪照免广告 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 11 | 9 | switch_msg_timestamp | 显示具体时间 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 14 | 10 | switch_read_receipt | 悄悄查看 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 15 | 11 | switch_secret_view_all | 悄悄看全部 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 16 | 12 | switch_quick_phrase | 快捷短语 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 17 | 13 | switch_auto_select_photo | 自动选中最近照片 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 19 | 14 | switch_auto_select_burn | 自动勾选闪照 | 聊天增强 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 20 | 15 | switch_regret_auto | 后悔药 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 21 | 16 | switch_regret_auto | 后悔药 · 自动撤回 | 聊天增强 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 26 | 17 | purify_master | 净化总开关 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 27 | 18 | purify_splash_ad | 开屏广告与启动图 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 28 | 19 | purify_feed_ad | 动态流广告 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 29 | 20 | purify_nearby_ad | 身边列表广告 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 30 | 21 | purify_visitor_ad | 来访页广告 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 31 | 22 | purify_banner | 全局横幅 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 32 | 23 | purify_float_layer | 身边页悬浮层 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 33 | 24 | purify_map_guide | 地图找人 · 引导弹窗 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 34 | 25 | purify_mine_ad | 我的页广告 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 35 | 26 | purify_svg_ad | 动画广告位 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 36 | 27 | purify_safe_tip | 安全提示条 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 37 | 28 | purify_new_nav_tag | 推广红点提示 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 38 | 29 | purify_blur_label | 模糊标签 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 39 | 30 | purify_call_header | 会话列表通话入口 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 40 | 31 | purify_session_card | 会话顶部卡片 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 41 | 32 | purify_sensitive | 敏感内容优化 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 42 | 33 | switch_hide_calling_ui | 隐藏呼唤界面 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 43 | 34 | switch_hide_purple_card | 隐藏紫色卡片 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 44 | 35 | purify_welcome_pop | 欢迎奖励弹窗 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 45 | 36 | purify_follow_card | 详情页关注卡片 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 46 | 37 | purify_chat_emoji | 聊天大表情静止 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 47 | 38 | purify_match_emoji_bar | 移除大表情发送栏 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 48 | 39 | purify_sensitive_alert | 敏感照片免提醒 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 49 | 40 | purify_passby_tip | 擦肩而过提示 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 50 | 41 | purify_live_entry | 直播 / 服务入口 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 51 | 42 | switch_hide_discover_tab | 隐藏发现 Tab | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 52 | 43 | switch_hide_live_tab | 隐藏直播 Tab | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 53 | 44 | switch_hide_live_entry | 隐藏直播内容 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 54 | 45 | switch_purify_mine_page | 我的页整体净化 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 55 | 46 | purify_mine_vip | 我的页 VIP 版块 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 56 | 47 | purify_set_items | 设置页精简 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 57 | 48 | purify_block_voice | 拦截语音房请求 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 58 | 49 | switch_block_live_request | 拦截直播请求 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 59 | 50 | purify_block_call | 拦截呼叫请求 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 60 | 51 | switch_no_data_collect | 拦截事件上报 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 61 | 52 | purify_ad_sdk_load | 拦截广告 SDK 加载 | 净化中心 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 62 | 53 | switch_spoof_lite | 显示对方属性 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 63 | 54 | switch_nearby_signature | 身边列表显示个性签名 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 64 | 55 | switch_version_spoof | 伪装客户端版本 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 65 | 56 | switch_nearby_album | 身边列表显示隐私相册 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 66 | 57 | switch_nearby_default_distance | 身边页默认「距离」 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 67 | 58 | switch_privacy_unlock | 距离时间保密解锁 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 68 | 59 | switch_follow_unlock | 关注粉丝数解锁 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 69 | 60 | switch_chat_watermark | 聊天页资料行 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 70 | 61 | switch_chat_album_strip | 聊天页相册 + 备注 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 71 | 62 | switch_album_count_badge_visible | 相册数量标记 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 72 | 63 | switch_album_grant | 相册授权快捷菜单 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 73 | 64 | switch_private_photo | 解锁隐私相册 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 74 | 65 | switch_watermark | 去水印存图 | 隐私与特权 | 未知 | 在所列范围内未发现读取；存在 2 个透传桩（album_ban_save/feed_pic_ban_save，不读 key） | 0 | DIRECT（行/默认/未发现读取） |
| 75 | 66 | switch_local_vip | 本地 VIP | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 76 | 67 | switch_blacklist_unlock | 拉黑访问解锁 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 77 | 68 | switch_fair_exchange | 真实认证 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 78 | 69 | switch_exchange_unlock | 换照限制解锁 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 79 | 70 | switch_exchange_peek | 免交换直看 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 80 | 71 | switch_license_bypass | 跳过 License | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 81 | 72 | switch_visitor_unlock | 解锁查看所有访客记录 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 82 | 73 | switch_nearby_mark | 卡片样式（一屏一人） | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 85 | 74 | switch_deleted_mark | 注销用户标记 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 86 | 75 | switch_risk_user_block | 风险用户标记 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 87 | 76 | switch_past_entangle | 聊天状态标记 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 88 | 77 | switch_card_intel | 卡片资料情报 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 89 | 78 | switch_vanished | 别想玩消失 | 隐私与特权 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 92 | 79 | switch_virtual_location | 虚拟定位 | 定位与追踪 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 93 | 80 | switch_real_location_mask | 真实位置混淆 | 定位与追踪 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 94 | 81 | switch_track | 位置追踪 | 定位与追踪 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 95 | 82 | switch_physical_track | 物理追踪 | 定位与追踪 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 96 | 83 | switch_track_instant | 快速定位 | 定位与追踪 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 97 | 84 | switch_fold_coord | fold 精确坐标（试验） | 定位与追踪 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 98 | 85 | switch_map_avatar_clear | 地图找人头像清晰 | 定位与追踪 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 101 | 86 | switch_auto_visit | 寻找目标 | 自动化与筛选 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 103 | 87 | switch_skip_list | 跳过名单 | 自动化与筛选 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 106 | 88 | switch_fanpai | 翻牌子 | 自动化与筛选 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 108 | 89 | switch_online_distance_sort | 在线列表按距离排序 | 自动化与筛选 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 109 | 90 | switch_spy_detect | 抓特务 | 自动化与筛选 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 111 | 91 | switch_stalk | 视奸模式 | 视奸与访问 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 112 | 92 | switch_avatar_long_press | 资料页头像长按 | 视奸与访问 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 117 | 93 | switch_visit_clear | 非会员也能删访问记录 | 视奸与访问 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 118 | 94 | switch_viewed_strike | 看过划线 | 视奸与访问 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 119 | 95 | switch_chat_album | 普通照片入库 | 照片与相册 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 120 | 96 | switch_chat_gallery | 展览馆入口 | 照片与相册 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 121 | 97 | switch_chat_gallery_ball | 聊天页照片墙球 | 照片与相册 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 126 | 98 | switch_legacy_auto_import | 自动导入 Eric 大佬插件的闪照 | 照片与相册 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 129 | 99 | switch_auto_pick_photo | 发布时核对已选张数 | 照片与相册 | 骨架 NULL | 无读取（模块表 NULL） |  | DIRECT（行/分类） |
| 130 | 100 | float_ball | 悬浮球入口 | 入口与手势 | 有实现 | 读取该 key（isEnabled，模块 replacement 内） |  | DIRECT（行/分类） |
| 132 | 101 | longpress_nearby | 长按底栏「身边」 | 入口与手势 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 134 | 102 | switch_blacklist_jump | 长按「我的」跳黑名单 | 入口与手势 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 135 | 103 | switch_device_fake | 伪装设备指纹 | 风控与设备 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 136 | 104 | switch_device_empty | 设备码返回空值 | 风控与设备 | 阻塞(049) | 无读取（模块表 NULL；门禁阻塞） |  | DIRECT（行/分类） |
| 137 | 105 | switch_block_device_upload | 拦截设备指纹上传 | 风控与设备 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 138 | 106 | switch_device_intercept | 拦截设备指纹上报出口 | 风控与设备 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 139 | 107 | switch_bypass_jailbreak | 越狱检测绕过 | 风控与设备 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 140 | 108 | switch_risk_login_bypass | 风险设备登录 | 风控与设备 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |
| 143 | 109 | switch_bugly_off | 关闭崩溃上报（诊断） | 风控与设备 | 未知 | 在所列范围内未发现读取 |  | DIRECT（行/分类） |

**分类勾稽**：有实现 **7** + 骨架 NULL **49** + 未知 **47** + 阻塞(049) **6** = **109**（每行恰好一类，无重复/漏计）。

- `switch_watermark` 归入 **未知 47**（第 65 个 SwitchRow / 行表第 74 行）；消费者状态另列，不参与求和。
- 有实现 7 行 = 5 个 AntiRecall key + float_ball + regret_auto 重复行 1；唯一 key 6 个。
- 重复行 `switch_regret_auto`（行 20、21）单独保留，不与唯一 key 合并统计。

---

## 3. 「无消费者」口径说明

- 四类（有实现 / 骨架 NULL / 未知 / 阻塞 049）是 **109 行 UI 的互斥行级分类**，每行恰好一类。
- 消费者状态是 **独立属性**：有消费者 / 在所列范围内未发现读取 / UNKNOWN；**不参与四类行数求和**。
- 删除旧表述「无消费者 1 作为 109 行之外附加项」；watermark 已计入未知 47，不存在第五类。

---

## 4. 修正后的统计总表

| 表述 | 修正后 |
|---|---|
| 面板 UI | 109 行 SwitchRow（每行恰好归入四类之一） |
| 唯一 key | 108；109 行 = 108 + 1 重复行（switch_regret_auto ×2） |
| 四类 | 有实现 7 / 骨架 NULL 49 / 未知 47 / 阻塞(049) 6 = 109 |
| 有实现含义 | 7 行 = 6 唯一 key（AntiRecall 5 + float_ball）+ 1 重复行；不得表述为“7 个已证实正确绑定” |
| switch_watermark | 在 109 行内（第 74 行 / Switch#65），归入未知 47；消费者状态=在所列范围内未发现读取（另有 2 个透传桩不读 key）；默认 0；真机状态 UNKNOWN；归属 UNKNOWN（不预设 050） |
| 136 / 116 勾稽 | 136 = 108 + 28；116 = 88 + 28（C-REV1 已实核） |
| 61 条 origImp=0 | 逐条 BLOCKED_ORIG_UNKNOWN 不变 |

---

## 5. 边界与冻结确认

- 只读：未改代码、未编译、未产包；**未推 GitHub**（按任务书由父侧审查后推送）。
- 未改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；R1 结论未推翻。
- AntiRecall 三文件零改动；未绕授权门禁；未碰 License 语义；未改产品面板代码。
- 61 条 origImp=0 保持逐条 BLOCKED_ORIG_UNKNOWN。
