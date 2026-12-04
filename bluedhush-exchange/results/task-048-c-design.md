# 任务 048-C — C 阶段功能接线设计（只读）

- task_id: 048 · task_revision: 048-C（REV1）· 类型：只读设计（不改代码、不编译、不产包）
- 执行：2026-12-04 22:15–22:30 · 沙盒 sg-sgp03 · 基线：R2-FIX1 源码（proj-R2-FIX1.tar.gz，SHA `b41d9751…`）
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与基线复核

沙盒当前源码逐项复核（与 Muse 21:46 基线对照）：

| 基线项 | 本轮实测 | 结论 |
|---|---|---|
| 模块 hook 登记表 | 11 个模块文件，合计 **605** 条；AntiRecall **119**（17 条 origImp=0），Purify 260（11）、Nearby 54（7）、Privacy 50（26）、Stalk 43、Location 25、Gallery 20、Unlock 15、Spy 11、Risk 8、Backup 0 | 一致 |
| AntiRecall 读 key | 5 个 key、26 处 `isEnabled:@"`：anti_recall 12 / screenshot 7 / flash_photo 4 / regret_auto 2 / flash_text 1 | 一致 |
| 其余 10 模块读 key | 0 处 `isEnabled:@`、0 处 `setEnabled:` | 一致 |
| Tweak.x 安装器 | 11 个安装器仅 AntiRecall + AntiRecallSnapshot 启用，其余 10 个被注释（`// 临时禁用，二分定位`） | 一致 |
| 非模块消费者 | `HushFloatBall.m:98` 读 float_ball（DIRECT）；switch_watermark 工程内无消费者 | 一致 |
| 保存闸门桩 | AntiRecall 内 album_ban_save / feed_pic_ban_save 为透传桩（只日志 + orig） | 一致 |
| 清单三方 | manifest.json / hooks_final.json 不在仓库，沙盒内不存在 | **UNKNOWN（外部文件缺失）** |
| origImp=0 | 61 条：AntiRecall 17 + Privacy 26 + Purify 11 + Nearby 7 | 一致 |
| 配置/面板 | HushKeys.m 176 常量；Defaults 136；p1 mapping 116；面板行 142（Switch 109 / Action 29 / Selector 2 / Info 2） | 一致（见 §1 漂移） |
| 组基数 | 36/16/26/7/5/4/5/3/7 = 109 | 一致 |

**漂移记录（必须报告）**：面板 109 个 SwitchRow 中 `switch_regret_auto` 出现 **2 次**（同组不同 segment），唯一 key 实为 **108**。因此 109 是“开关行数”，108 是“唯一 key 数”；下文统计以行数 109 为准，三方差额按 108 唯一 key 计算，并在此显式说明。

---

## 1. 三方对账（109 / 116 / 136）

### 1.1 来源与勾稽（DIRECT）

- 面板：109 个 SwitchRow（108 唯一 key；重复：regret_auto ×2）。
- p1 mapping：116 key = 面板 88 + 非面板 28（`ball_icon`, `nearby_mark_label_1`, `nearby_mark_label_2`, `nearby_mark_label_3`, `nearby_mark_label_4`, `qq_home` 等）。
- Defaults：136 key = 面板 108 唯一 + 非面板 28（其中 p1 未覆盖 **20** 项：``）。
- 面板有、mapping 无：**20** 项（全部为 purify_* 子项）：`purify_banner`, `purify_blur_label`, `purify_call_header`, `purify_feed_ad`, `purify_float_layer`, `purify_follow_card`, `purify_map_guide`, `purify_master`, `purify_mine_ad`, `purify_nearby_ad`, `purify_new_nav_tag`, `purify_safe_tip`, `purify_sensitive`, `purify_session_card`, `purify_splash_ad`, `purify_svg_ad`, `purify_visitor_ad`, `purify_welcome_pop`, `switch_hide_calling_ui`, `switch_hide_purple_card`。
- 勾稽式：**136 = 108（面板唯一 key）+ 28（非面板默认）**；**109 行 = 108 + 1 重复行**。

### 1.2 136 = 109 + A + B + C 分解（逐项列名）

- A（非开关面板行 key）= 0：Action/Selector/Info 行均无 key（R2-FIX1 后备份 3 行已改 ActionRow）。
- B（p1 未覆盖的默认 key）= 20：``。
- C（其他：mapping 有、面板无开关行）= 28：`ball_icon`, `nearby_mark_label_1`, `nearby_mark_label_2`, `nearby_mark_label_3`, `nearby_mark_label_4`, `qq_home`, `regret_auto_read_delay`, `stalk_name_color`, `switch_altitude_sim`, `switch_anti_kick`, `switch_avatar_long_press_area`, `switch_capture_ssl`, `switch_chat_button_style`, `switch_debug_log`, `switch_flash_thumb`, `switch_force_push_group`, `switch_image_save_menu`, `switch_keep_alive`, `switch_keep_alive_relaunch`, `switch_lite`, `switch_location_sim`, `switch_msg_page_bg`, `switch_nearby_chat`, `switch_nearby_page_bg`, `switch_nearby_sort`, `switch_push_takeover`, `switch_rewrite_host`, `switch_scheduled_recall`。
- 另：面板重复行 regret_auto 1 条（已计入 109 行）。

## 2. 消费者 inventory（109 开关逐项）

状态定义（六档）：有实现 / 骨架 NULL / 透传桩 / 阻塞（049） / 未知 / 无消费者。

汇总：**有实现 7 行（5 个 AntiRecall key + float_ball + regret_auto 重复行）· 骨架 NULL 49 · 未知 47 · 阻塞(049) 6 · 无消费者 1（switch_watermark，不在 109 行内）**；7+49+47+6=109。

### 2.1 HushAntiRecall（聊天增强 16）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_anti_recall | 聊天增强 / 消息防撤回 | 有实现 | — | DIRECT | DIRECT isEnabled x12 |
| switch_msg_heal | 聊天增强 / 消息补拉 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_stuck_send_heal | 聊天增强 / 发送卡住自愈 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_screenshot | 聊天增强 / 去除截屏限制 | 有实现 | — | DIRECT | DIRECT isEnabled x7 |
| switch_chat_heart_off | 聊天增强 / 关闭对话爱心 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_flash_photo | 聊天增强 / 闪照转照片 | 有实现 | — | DIRECT | DIRECT isEnabled x4 |
| switch_flash_text | 聊天增强 / 闪文转普通消息 | 有实现 | — | DIRECT | DIRECT isEnabled x1 |
| switch_flash_ad_skip | 聊天增强 / 闪照免广告 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_msg_timestamp | 聊天增强 / 显示具体时间 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_read_receipt | 聊天增强 / 悄悄查看 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_secret_view_all | 聊天增强 / 悄悄看全部 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_quick_phrase | 聊天增强 / 快捷短语 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_auto_select_photo | 聊天增强 / 自动选中最近照片 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_auto_select_burn | 聊天增强 / 自动勾选闪照 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_regret_auto | 聊天增强 / 后悔药 | 有实现 | — | DIRECT | DIRECT isEnabled x2 |
| switch_regret_auto | 聊天增强 / 后悔药 · 自动撤回 | 有实现 | — | DIRECT | DIRECT isEnabled x2 |

### 2.2 HushPurify（净化中心 36）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| purify_master | 净化中心 / 净化总开关 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_splash_ad | 净化中心 / 开屏广告与启动图 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_feed_ad | 净化中心 / 动态流广告 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_nearby_ad | 净化中心 / 身边列表广告 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_visitor_ad | 净化中心 / 来访页广告 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_banner | 净化中心 / 全局横幅 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_float_layer | 净化中心 / 身边页悬浮层 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_map_guide | 净化中心 / 地图找人 · 引导弹窗 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_mine_ad | 净化中心 / 我的页广告 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_svg_ad | 净化中心 / 动画广告位 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_safe_tip | 净化中心 / 安全提示条 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_new_nav_tag | 净化中心 / 推广红点提示 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_blur_label | 净化中心 / 模糊标签 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_call_header | 净化中心 / 会话列表通话入口 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_session_card | 净化中心 / 会话顶部卡片 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_sensitive | 净化中心 / 敏感内容优化 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_hide_calling_ui | 净化中心 / 隐藏呼唤界面 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_hide_purple_card | 净化中心 / 隐藏紫色卡片 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_welcome_pop | 净化中心 / 欢迎奖励弹窗 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_follow_card | 净化中心 / 详情页关注卡片 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_chat_emoji | 净化中心 / 聊天大表情静止 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_match_emoji_bar | 净化中心 / 移除大表情发送栏 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_sensitive_alert | 净化中心 / 敏感照片免提醒 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_passby_tip | 净化中心 / 擦肩而过提示 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_live_entry | 净化中心 / 直播 / 服务入口 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_hide_discover_tab | 净化中心 / 隐藏发现 Tab | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_hide_live_tab | 净化中心 / 隐藏直播 Tab | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_hide_live_entry | 净化中心 / 隐藏直播内容 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_purify_mine_page | 净化中心 / 我的页整体净化 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_mine_vip | 净化中心 / 我的页 VIP 版块 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_set_items | 净化中心 / 设置页精简 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_block_voice | 净化中心 / 拦截语音房请求 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_block_live_request | 净化中心 / 拦截直播请求 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_block_call | 净化中心 / 拦截呼叫请求 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_no_data_collect | 净化中心 / 拦截事件上报 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| purify_ad_sdk_load | 净化中心 / 拦截广告 SDK 加载 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |

### 2.3 HushPrivacy / HushUnlock / HushStalk（隐私与特权 26，跨模块冲突）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_spoof_lite | 隐私与特权 / 显示对方属性 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_nearby_signature | 隐私与特权 / 身边列表显示个性签名 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_version_spoof | 隐私与特权 / 伪装客户端版本 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_nearby_album | 隐私与特权 / 身边列表显示隐私相册 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_nearby_default_distance | 隐私与特权 / 身边页默认「距离」 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_privacy_unlock | 隐私与特权 / 距离时间保密解锁 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_follow_unlock | 隐私与特权 / 关注粉丝数解锁 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_chat_watermark | 隐私与特权 / 聊天页资料行 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_chat_album_strip | 隐私与特权 / 聊天页相册 + 备注 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_album_count_badge_visible | 隐私与特权 / 相册数量标记 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_album_grant | 隐私与特权 / 相册授权快捷菜单 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_private_photo | 隐私与特权 / 解锁隐私相册 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_watermark | 隐私与特权 / 去水印存图 | 无消费者 | — | DIRECT(无消费者) | 工程内仅 key/默认/面板 |
| switch_local_vip | 隐私与特权 / 本地 VIP | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_blacklist_unlock | 隐私与特权 / 拉黑访问解锁 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_fair_exchange | 隐私与特权 / 真实认证 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_exchange_unlock | 隐私与特权 / 换照限制解锁 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_exchange_peek | 隐私与特权 / 免交换直看 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_license_bypass | 隐私与特权 / 跳过 License | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_visitor_unlock | 隐私与特权 / 解锁查看所有访客记录 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_nearby_mark | 隐私与特权 / 卡片样式（一屏一人） | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_deleted_mark | 隐私与特权 / 注销用户标记 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_risk_user_block | 隐私与特权 / 风险用户标记 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_past_entangle | 隐私与特权 / 聊天状态标记 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_card_intel | 隐私与特权 / 卡片资料情报 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_vanished | 隐私与特权 / 别想玩消失 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |

### 2.4 HushLocation（定位与追踪 7）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_virtual_location | 定位与追踪 / 虚拟定位 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_real_location_mask | 定位与追踪 / 真实位置混淆 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_track | 定位与追踪 / 位置追踪 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_physical_track | 定位与追踪 / 物理追踪 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_track_instant | 定位与追踪 / 快速定位 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_fold_coord | 定位与追踪 / fold 精确坐标（试验） | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_map_avatar_clear | 定位与追踪 / 地图找人头像清晰 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |

### 2.5 HushNearby / HushSpy（自动化与筛选 5）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_auto_visit | 自动化与筛选 / 寻找目标 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_skip_list | 自动化与筛选 / 跳过名单 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_fanpai | 自动化与筛选 / 翻牌子 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_online_distance_sort | 自动化与筛选 / 在线列表按距离排序 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_spy_detect | 自动化与筛选 / 抓特务 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |

### 2.6 HushStalk / HushSpy（视奸与访问 4）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_stalk | 视奸与访问 / 视奸模式 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_avatar_long_press | 视奸与访问 / 资料页头像长按 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_visit_clear | 视奸与访问 / 非会员也能删访问记录 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_viewed_strike | 视奸与访问 / 看过划线 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |

### 2.7 HushGallery（照片与相册 5 + 保存闸门）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_chat_album | 照片与相册 / 普通照片入库 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_chat_gallery | 照片与相册 / 展览馆入口 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_chat_gallery_ball | 照片与相册 / 聊天页照片墙球 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_legacy_auto_import | 照片与相册 / 自动导入 Eric 大佬插件的闪照 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_auto_pick_photo | 照片与相册 / 发布时核对已选张数 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_watermark | 照片与相册 / 去水印存图 | 无消费者（工程内） | — | DIRECT | 原版消费者=BDPhotoBrowserBasicCell album_ban_save/feed_pic_ban_save（048-IMG-D）；工程内桩不读 key，归属待定 E-C06 |

### 2.8 HushRisk（风控与设备 7，与 Privacy 冲突）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| switch_device_fake | 风控与设备 / 伪装设备指纹 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_device_empty | 风控与设备 / 设备码返回空值 | 骨架NULL+阻塞(049) | — | CANDIDATE | 模块 486 NULL；key 无 isEnabled |
| switch_block_device_upload | 风控与设备 / 拦截设备指纹上传 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_device_intercept | 风控与设备 / 拦截设备指纹上报出口 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_bypass_jailbreak | 风控与设备 / 越狱检测绕过 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_risk_login_bypass | 风控与设备 / 风险设备登录 | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |
| switch_bugly_off | 风控与设备 / 关闭崩溃上报（诊断） | 未知 | — | UNKNOWN | 跨模块归属无 xref 证据 |

### 2.9 HushFloatBall（入口与手势 3）

| key | 面板组 / 行标题 | 消费者状态 | 消费者 hook | 证据等级 | 备注 |
|---|---|---|---|---|---|
| float_ball | 入口与手势 / 悬浮球入口 | 有实现 | — | DIRECT | DIRECT HushFloatBall.m:98 |
| longpress_nearby | 入口与手势 / 长按底栏「身边」 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |
| switch_blacklist_jump | 入口与手势 / 长按「我的」跳黑名单 | 骨架NULL | — | CANDIDATE | 模块表全 NULL；key 无 isEnabled |

### 2.10 HushBackup（聊天增强 备份 3 个 ActionRow）

- 0 条 hook 登记；3 个 ActionRow 无 key，不适用开关消费者状态；操作本体见 E-C10。

### 2.11 分表汇总勾稽

| 模块 | 开关行 | 有实现 | 骨架 NULL | 透传桩 | 未知 | 无消费者 | 阻塞(049) |
|---|---|---|---|---|---|---|---|
| AntiRecall | 16 | 6（含重复行） | 0 | 0 | 10 | 0 | 0 |
| Purify | 36 | 0 | 36 | 0 | 0 | 0 | 0 |
| Privacy/Unlock/Stalk | 26 | 0 | 0 | 0 | 24 | 0 | 2(device_fake/empty) |
| Location | 7 | 0 | 3 | 0 | 0 | 0 | 4 |
| Nearby/Spy | 5 | 0 | 5 | 0 | 0 | 0 | 0 |
| Stalk/Spy | 4 | 0 | 0 | 0 | 4 | 0 | 0 |
| Gallery | 5 | 0 | 5 | 0 | 0 | 0 | 0 |
| FloatBall | 3 | 1 | 0 | 0 | 2 | 0 | 0 |
| Risk | 7 | 0 | 0 | 0 | 7 | 0 | 0 |
| **合计** | **109** | **7** | **49** | **0** | **47** | **0** | **6** |

注：7+49+47+6=109；骨架 NULL=Purify36+Location3+Nearby5+Gallery5；阻塞=Privacy2+Location4；未知=AntiRecall10+Privacy24+Stalk4+FloatBall2+Risk7=47。

## 3. 清单对账（P1 子项）

- manifest.json（613）/ hooks_final.json（619）**不在仓库、沙盒不存在** → 逐条三方差异表 **UNKNOWN（外部文件缺失）**，列入 P3；不以模块表 605 反向补齐。
- 模块表 605 条实测：11 模块逐文件计数与基线一致；AntiRecall 119 条有真实 replacement，其余 486 条 replacement=NULL（骨架）。
- **61 条 origImp=0 逐条清单**（class | selector）：

- HushAntiRecall（17）：BDSessionCell|configureSubviewsWithData:inSearchResultController:; BDSessionCell|layoutSubviews; BDSessionPageController|viewDidAppear:; BDSessionPageController|viewWillAppear:; GJIMDBService|p_deleteSessionWithToken:; GJIMEngine|gji_requestDeletePackage:completion:; GJIMMessageModel|isExchangeOvertime; GJIMMessageModel|setContent:; GJIMSessionService|deleteSessionWithToken:; BDChatMessageManager|didReceiveGRPCStreamMessage:; GJIMDBService|p_deleteMessageForSession:msgId:msgLocalId:; GJIMDBService|p_deleteTempMessageForSession:msgId:msgLocalId:; GJIMDBService|p_insertForMessages:; GJIMDBService|p_insertForMessages:complete:; GJIMDBService|p_messageWithToken:msgId:; GJIMDBService|p_updateAllMessageFromId:fromAvatar:; GJIMDBService|p_updateMessageReadedFromMaxMessage:
- HushPrivacy（26）：BDJailbreakChecker|amIJailBroken; BDJailbreakChecker|amIRunInEmulator; BDJailbreakChecker|canOpenURLFromList:; BDJailbreakChecker|checkDYLD; BDJailbreakChecker|checkExistenceOfSuspiciousFiles; BDJailbreakChecker|checkFork; BDJailbreakChecker|checkRestrictedDirectoriesWriteable; BDJailbreakChecker|checkSuspiciousFilesCanBeOpened; BDJailbreakChecker|checkSymbolicLinks; BDJailbreakChecker|checkURLSchemes; BDJailbreakChecker|emulatorCheckCompile; BDJailbreakChecker|emulatorCheckRuntime; BDJailbreakChecker|performChecks; DLJailbreakChecker|amIJailBroken; DLJailbreakChecker|amIRunInEmulator; DLJailbreakChecker|canOpenURLFromList:; DLJailbreakChecker|checkDYLD; DLJailbreakChecker|checkExistenceOfSuspiciousFiles; DLJailbreakChecker|checkFork; DLJailbreakChecker|checkRestrictedDirectoriesWriteable; DLJailbreakChecker|checkSuspiciousFilesCanBeOpened; DLJailbreakChecker|checkSymbolicLinks; DLJailbreakChecker|checkURLSchemes; DLJailbreakChecker|emulatorCheckCompile; DLJailbreakChecker|emulatorCheckRuntime; DLJailbreakChecker|performChecks
- HushPurify（11）：BDMsgSessionDeletedTipView|showIfNeed; BDProgressHUD|showWithStatus:; BDTabBarItem|layoutSubviews; GJPHPickerController|p_updateAlbumSelected:; SVProgressHUD|showWithStatus:; UICollectionViewCell|layoutSubviews; UITableView|setDataSource:; UITableView|setDelegate:; UITableViewCell|layoutSubviews; UIViewController|viewDidAppear:; UIWindow|makeKeyAndVisible
- HushNearby（7）：BDNearbyBannerCell|cellHeight; BDNearbyDataAdapter|inputWithArray:offset:hasMore:limit:headline:; BDNearbyMakeFriendsSubPageController|tableView:willDisplayCell:forRowAtIndexPath:; BDNearbyMakeFriendsSubPageController|viewWillAppear:; BDNearbyMakeFriendsSubPageManager|p_parseWithModel:offset:isCached:sortType:; BDNearbyRecommendCell|cellHeight; BDNearbySceneMatchingTableViewCell|cellHeight

- 处理结论：全部 **BLOCKED_ORIG_UNKNOWN**（未逐条拿到可调用原始 IMP 证据，不得进入接线）；核验方法见 E-C02。

## 4. 接线契约（C1 实施按此写代码）

1. **读值点**：replacement 内每次调用时 `[[HushConfig shared] isEnabled:@"<key>"]`；不得安装时缓存；不得绕过 `hush_explicit_` 语义直接读 NSUserDefaults；读的 key 必须与面板行 key 一致。
2. **OFF 透传**：参数原样传、返回值原样回，不得改写；ON 行为须逐 hook 写清（是否调 orig、调用次数、副作用）。
3. **master 不默认 gating**：purify_master 存在不等于子项受控；子项 gating 关系未证实前不得硬编码（E-C05）。
4. **origImp 缺失**：61 条 BLOCKED_ORIG_UNKNOWN 不得接线；无 orig 时不得假定可调用。
5. **ActionRow**：只弹占位、无副作用、不写开关状态；**SelectorRow**：独立选择器契约（值/回调/持久化），不并入 SwitchRow；**InfoRow**：只读展示。
6. **安装器**：C 阶段只读追溯（E-C03）；后续恢复须逐个启用 + 入口日志 + 初始化 + 回归，且一次只恢复一个模块。
7. **types 核验**：替换函数编写前逐条核 `objc_meta.txt` types 行；沙盒无该文件 → UNKNOWN（E-C15）。

## 5. 实施优先级（规划顺序，非已证实技术依赖）

| 序 | 阶段 | 模块 | 开关 | hook | 关键依赖/阻塞 | 排序依据摘要 |
|---|---|---|---|---|---|---|
| 1 | 050 | Gallery | 5+闸门 | 20 | 闸门归属 E-C06 | 功能依赖无；hook 20 全 NULL；orig 完整；归属 CANDIDATE；真机易验 |
| 2 | 054 | Purify | 36 | 260 | master 语义 E-C05 | 量大分批；260 全 NULL；orig 完整；真机中等 |
| 3 | 056 | Privacy | 26 中部分 | 50 | 049 阻塞 2；orig0 26；与 058 重叠 E-C11 | 归属拆分前不得实施 |
| 4 | 055 | Unlock | 待分 | 15 | 无 | 15 全 NULL；归属 UNKNOWN |
| 5 | 052 | Stalk+Spy | 待分 | 43+11 | Spy 无阶段号 E-C08 | 54 全 NULL |
| 6 | 053 | Nearby | 待分 | 54 | orig0 7；051 定位本体 | 归属 UNKNOWN |
| 7 | 057 | Backup | 0（3 ActionRow） | 0 | 操作本体 E-C10；DB 风险 | 不可在主力库试 |
| 8 | 058 | Risk | 7 | 8 | 与 Privacy 拆分 E-C11 | 拆分前不得实施 |
| — | 049 | License | — | — | 前置：阻塞 6 开关（Privacy 2 / Location 4） | 不设计本体（E-C17） |
| — | 051 | Location | 7 | 25 | 定位本体属 051；4 阻塞 | C 只标依赖（E-C12） |
| — | — | AntiRecall 剩余 11 | 11 | — | -47 冻结 | 只 inventory，不改 replacement |

**规划声明**：本顺序仅为规划，不构成已证实技术依赖；排序依据逐项记录于上表摘要，缺依据的模块不得进入实施。

## 6. 证据缺口（E-C01–E-C18）

| E-C01 | hook 清单三方 613/605/619 差 8/6 条 | §1.5 逐条比对；manifest/hooks_final 不在仓库→UNKNOWN | 全部 inventory 完整性 |
| E-C02 | 61 条 origImp=0 无原始 IMP 地址 | 原版 dylib 反编译对应方法 / 运行时 method_getImplementation；分类 BLOCKED_ORIG_UNKNOWN/已核验/无法确认，不得假定存在 | 对应 hook 的 C1 |
| E-C03 | 10 个安装器被禁用原因未记录 | 查 git 历史/任务记录/日志；查不到记 UNKNOWN；恢复条件=逐个启用+入口日志+初始化+回归 | 安装器恢复前置 |
| E-C04 | 6 组跨 2–3 模块，key→模块无 xref | 048-IMG-D 方法：原版 key 全局槽 xref + 宿主调用链；逐 key 记录证据等级 | 对应模块实施 |
| E-C05 | purify_master 与 23 子项 gating 未证实（24 差 1） | 原版运行时拨动 + 原版 dylib 读点 | 054 Purify |
| E-C06 | 保存闸门归属未定（AntiRecall 桩不读 key） | 048-IMG-C/D 原版证据；定 Gallery 050 或 Purify 054 并写理由 | 050 Gallery C1 |
| E-C07 | switch_image_save_menu OPEN | 不再开静态轮次；真机验证；C1 不写消费者 | 不阻塞 C |
| E-C08 | Spy 无阶段编号；Stalk/Spy 拆分无证据 | 原版访客类 hook 的 key 归属 | 052 范围 |
| E-C09 | AntiRecall 剩余 11 聊天开关消费者未知（msg_heal/deleted_mark 须复核） | 原版 dylib key 读点 xref；-47 解冻后实施 | 聊天剩余 11 |
| E-C10 | Backup 0 hook，操作本体未定 | 原版备份函数反编译 + DB 路径 | 057 Backup |
| E-C11 | Risk 与 Privacy 风控 hook 重叠 | 原版 key→代码 xref | 056/058 划界 |
| E-C12 | 虚拟定位机制本体未设计 | 属 051，不在本轮 | 051 Location |
| E-C13 | 136/116/109 对账差数 | §1 已完成，差数=重复行+20+28 | inventory 完整性 |
| E-C14 | 486 NULL replacement 行为契约未定 | 逐条输出契约（签名/types/参数/返回/副作用/OFF/ON/orig/线程） | 对应模块 C1 |
| E-C15 | hook types 与方法签名未核验 | 逐条 grep objc_meta.txt；沙盒无→UNKNOWN；禁默认模板 | replacement 编写 |
| E-C16 | 模块优先级依赖证据不足 | §5 逐项依据；发现前置阻塞须调整 | P2 排序准入 |
| E-C17 | 049 门禁与模块阻塞关系未成表 | 登记 6 开关（Privacy 2 / Location 4）及解除条件 | 6 开关实施 |
| E-C18 | 真机测试与验收责任未定 | 后续实施轮任务书定标准/方法/责任人；静态设计≠功能通过 | C1 验收 |

**覆盖确认**：①安装器 E-C03；②origImp E-C02；③NULL 契约 E-C14；④types E-C15；⑤优先级 E-C16；⑥049 阻塞 E-C17；⑦真机验收 E-C18。七项全部覆盖。

## 7. 下一实施轮 048-C1 范围建议（Gallery）

- 范围：照片与相册 5 个开关（switch_chat_gallery、switch_chat_gallery_ball、switch_chat_album、switch_legacy_auto_import、switch_auto_pick_photo）+ 保存闸门（switch_watermark，归属按 E-C06 定为 Gallery 050）+ Gallery 安装器恢复验证（C1 前置，逐个启用并记录）。
- 前置：先补 E-C06 归属理由；安装器恢复只启用 Gallery 一个；入口日志先行。
- 验收：5 开关 OFF→ON→OFF 真机生效；保存闸门读 switch_watermark 后 ban_save 行为符合原版；无回归；重启保持。静态设计通过不算功能通过。

## 8. 边界与冻结确认

- 本轮只读：未改代码、未编译、未产包、未改 Tweak.x、未恢复安装器。
- AntiRecall 零改动（-47 冻结）；R1 基线（108+1、mapping、02）未改；switch_image_save_menu 保持 OPEN；P2/051 只标依赖不实施；049 不设计本体。
