# P1 116 key 完整映射表（以 docs/p1-panel-labels.md 为唯一来源；本轮只交表，不填标题不改代码不编译）

统计：共 116 项 = 唯一匹配 73 + 候选匹配 16 + 未匹配 27。（2026-12-03 第 11 批运行时证据修订：3 候选 + 3 未匹配升级为唯一；3 项推翻见文末修订记录。）工程 136 行中含数值/操作/信息/段标题等非开关行，与原版 109 开关非一一对应；下表仅对每个配置 key 按语义匹配，未强凑。原版分组仅记录，不重排工程分组。

| # | 工程key | 原版中文标题 | 原版分组 | 原版说明 | 映射依据 | 匹配状态 | 差异/原因 |
|---|---|---|---|---|---|---|---|
| 1 | float_ball | 悬浮球入口 | 入口与手势 | 屏幕上挂一个悬浮按钮，点它打开本面板 | docs 入口与手势·入口与手势 | 唯一匹配 | 工程分组「其他」与原版「入口与手势」不同，仅记录不重排 |
| 2 | ball_icon | 悬浮球样式 | 入口与手势 | 矢量绘制，选完立即生效（操作行） | docs 入口与手势 | 候选匹配 | 原版为操作「选择」，工程为配置行，行类型不同 |
| 3 | switch_lite | — | — | 未提供 | docs 9组无「轻量模式」开关 | 未匹配 | 语义无明确对应，保留原值待确认 |
| 4 | qq_home | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 5 | switch_chat_button_style | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 6 | switch_nearby_page_bg | — | — | 未提供 | docs 9组无对应 | 未匹配 | 疑似页面背景配置，非面板开关 |
| 7 | switch_nearby_signature | 身边列表显示个性签名 | 隐私与特权·资料透视 | 身边列表第三行显示个性签名 | docs 隐私与特权·资料透视 | 唯一匹配 | — |
| 8 | switch_msg_page_bg | — | — | 未提供 | docs 9组无对应 | 未匹配 | 页面背景配置，无对应开关 |
| 9 | switch_anti_recall | 消息防撤回 | 聊天增强·消息处理 | 撤回后消息仍留在本地（标注已拦截） | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 10 | switch_msg_heal | 消息补拉 | 聊天增强·消息处理 | 推送不灵时自动补拉积压消息 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 11 | switch_stuck_send_heal | 发送卡住自愈 | 聊天增强·消息处理 | 消息已送达却显示发送中时自动修显示 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 12 | switch_flash_photo | 闪照转照片 | 聊天增强·消息处理 | 闪照变普通照片，可反复查看 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 13 | switch_flash_text | 闪文转普通消息 | 聊天增强·消息处理 | 限时文本转普通文本，永久可读 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 14 | switch_auto_select_photo | 自动选中最近照片 | 聊天增强·发送增强 | 点开相册自动选中最新一张 | docs 聊天增强·发送增强 | 唯一匹配 | — |
| 15 | switch_auto_select_burn | 自动勾选闪照 | 聊天增强·发送增强 | 相册里自动勾「闪照」并记住选择 | docs 聊天增强·发送增强 | 候选匹配 | burn→阅后销毁，原版写「自动勾选闪照」，语义近似但需核对 |
| 16 | switch_album_grant | 相册授权快捷菜单 | 隐私与特权·我的隐私 | 长按聊天键盘表情按钮一键开关隐私相册授权 | docs 隐私与特权·我的隐私 | 唯一匹配 | — |
| 17 | switch_blacklist_jump | — | — | 未提供 | docs 仅「拉黑访问解锁」一项，已被 blacklist_unlock 占用 | 未匹配 | 与 blacklist_unlock 语义重叠，无法可靠区分，保留待确认 |
| 18 | switch_flash_thumb | — | — | 未提供 | docs 9组无「闪照缩略图」开关 | 未匹配 | 无对应开关 |
| 19 | switch_flash_ad_skip | 闪照免广告 | 聊天增强·消息处理 | 看闪照前不再要求看广告/加时 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 20 | switch_nearby_chat | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 21 | switch_nearby_album | 身边列表显示隐私相册 | 隐私与特权·资料透视 | 身边列表显示对方隐私相册缩略图 | docs 隐私与特权·资料透视 | 唯一匹配 | — |
| 22 | switch_nearby_default_distance | 身边页默认「距离」 | 隐私与特权·资料透视 | 进身边页筛选栏自动回到距离 | docs 隐私与特权·资料透视 | 唯一匹配 | — |
| 23 | switch_nearby_mark | — | — | 未提供 | docs 9组无对应 | 未匹配 | 附近标记配置，无明确对应开关 |
| 24 | switch_card_intel | 卡片资料情报 | 隐私与特权·账号标记 | 卡片上显示对方情报小字（黑名单·隐身等） | docs 隐私与特权·账号标记 | 唯一匹配 | — |
| 25 | nearby_mark_label_1 | — | — | 未提供 | docs 9组无对应 | 未匹配 | 疑为标记标签配置值，非开关行 |
| 26 | nearby_mark_label_2 | — | — | 未提供 | docs 9组无对应 | 未匹配 | 同上 |
| 27 | nearby_mark_label_3 | — | — | 未提供 | docs 9组无对应 | 未匹配 | 同上 |
| 28 | nearby_mark_label_4 | — | — | 未提供 | docs 9组无对应 | 未匹配 | 同上 |
| 29 | switch_nearby_sort | — | — | 未提供 | docs 列表筛选段仅「翻牌子」「在线列表按距离排序」 | 未匹配 | 无独立对应 |
| 30 | switch_online_distance_sort | 在线列表按距离排序 | 自动化与筛选·列表筛选 | 在线列表按距离由近到远排 | docs 自动化与筛选·列表筛选 | 唯一匹配 | — |
| 31 | switch_screenshot | 去除截屏限制 | 聊天增强·消息处理 | 聊天页允许截屏，不再提示/黑屏 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 32 | switch_read_receipt | 悄悄查看 | 聊天增强·已读与痕迹 | 对方看不到已读（对全部会话生效） | docs 聊天增强·已读与痕迹 | 唯一匹配 | — |
| 33 | switch_secret_view_all | 悄悄看全部 | 聊天增强·已读与痕迹 | 同悄悄查看+无痕访问 | docs 聊天增强·已读与痕迹 | 唯一匹配 | — |
| 34 | switch_deleted_mark | 注册用户标记 | 隐私与特权·账号标记 | 被删/注销的人标红「消失过」（需开「别想玩消失」） | docs 隐私与特权·账号标记；第 11 批运行时证据 | 唯一匹配 | 第 11 批运行时证据闭合；行名按视频（映射表原写注销用户标记） |
| 35 | switch_msg_timestamp | 显示具体时间 | 聊天增强·消息处理 | 每条消息显示完整时间 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 36 | switch_chat_watermark | 聊天页资料行 | 隐私与特权·资料透视 | 未提供 | docs 隐私与特权·资料透视；第 11 批运行时证据 | 唯一匹配 | 第 11 批运行时证据闭合 |
| 37 | switch_chat_heart_off | 关闭对话爱心 | 聊天增强·消息处理 | 关闭对话爱心进度 | docs 聊天增强·消息处理 | 唯一匹配 | — |
| 38 | switch_chat_album_strip | 聊天页相册 + 备注 | 隐私与特权·资料透视 | 聊天页标题下显示对方相册与备注 | docs 隐私与特权·资料透视 | 候选匹配 | album_strip→相册条，语义近似需核对 |
| 39 | switch_risk_user_block | 风险用户标记 | 隐私与特权·账号标记 | 主页⚠️标记风险/诈骗，列表标红 | docs 隐私与特权·账号标记 | 唯一匹配 | — |
| 40 | switch_spoof_lite | 显示对方属性 | 隐私与特权·资料透视 | 未提供 | docs 隐私与特权·资料透视；第 11 批运行时证据 | 唯一匹配 | 第 11 批推翻原候选归属（伪装客户端版本）；4A 冲突解决；version_spoof 仍唯一对应伪装客户端版本（冻结） |
| 41 | switch_map_avatar_clear | 地图找人头像缓存清理 | 定位与追踪·地图 | 重置高清头像映射缓存（操作行） | docs 定位与追踪·地图 | 唯一匹配 | 原版为操作，工程为配置行 |
| 42 | switch_blacklist_unlock | 拉黑访问解锁 | 隐私与特权·限制解放 | 被对方拉黑后仍能查看其主页 | docs 隐私与特权·限制解放 | 唯一匹配 | — |
| 43 | switch_fair_exchange | 真实认证 | 隐私与特权·限制解放 | 未提供 | docs 隐私与特权·限制解放；第 11 批运行时证据 | 唯一匹配 | 第 11 批推翻原行名（原：免交换直看）；免交换直看实为 switch_exchange_peek |
| 44 | switch_exchange_unlock | 换照限制解锁 | 隐私与特权·限制解放 | 换照与认证次数不再受限 | docs 隐私与特权·限制解放 | 唯一匹配 | — |
| 45 | switch_exchange_peek | 免交换直看 | 隐私与特权·限制解放 | 收到公平换照时无需回送直接看 | docs 隐私与特权·限制解放；第 11 批运行时证据 | 唯一匹配 | 第 11 批运行时证据闭合 |
| 46 | switch_privacy_unlock | 距离时间保密解锁 | 隐私与特权·资料透视 | 未提供 | docs 隐私与特权·资料透视；第 11 批运行时证据 | 唯一匹配 | 第 11 批推翻原行名与分组（原：限制解放·解锁隐私相册）；解锁隐私相册实为 switch_private_photo |
| 47 | switch_follow_unlock | 关注粉丝数解锁 | 隐私与特权·资料透视 | 对方用会员隐藏关注/粉丝数时显示真实值 | docs 隐私与特权·资料透视；第 11 批运行时证据 | 唯一匹配 | 第 11 批运行时证据闭合 |
| 48 | switch_risk_login_bypass | 风险设备登录 | 风控与设备·检测绕过 | 越狱设备重新登录不再被拦下 | docs 风控与设备·检测绕过 | 唯一匹配 | — |
| 49 | switch_image_save_menu | — | — | 未提供 | docs「去水印存图」语义接近但可能与 watermark 冲突 | 候选匹配 | image_save_menu 与 watermark/去水印存图 关系需核对 |
| 50 | switch_private_photo | 解锁隐私相册 | 隐私与特权·限制解放 | 绕过权限校验直接查看对方隐私相册 | docs 隐私与特权·限制解放；第 11 批运行时证据 | 唯一匹配 | 第 11 批运行时证据闭合 |
| 51 | switch_album_count_badge_visible | 相册数量标记 | 隐私与特权·资料透视 | 昵称旁标出隐私相册张数 | docs 隐私与特权·资料透视 | 唯一匹配 | — |
| 52 | switch_watermark | — | — | 未提供 | docs「去水印存图」可能与 image_save_menu 共用 | 候选匹配 | 与 image_save_menu 语义重叠需核对 |
| 53 | switch_local_vip | 本地 VIP | 隐私与特权·限制解放 | 本地解锁高级筛选等会员功能 | docs 隐私与特权·限制解放 | 唯一匹配 | — |
| 54 | switch_virtual_location | 虚拟定位 | 定位与追踪·虚拟定位 | 首页交友右侧入口显隐；长按地图选点 | docs 定位与追踪·虚拟定位 | 唯一匹配 | — |
| 55 | switch_altitude_sim | 海拔模拟 | 定位与追踪·选址面板 | 选址面板内：是否按所选海拔生效 | docs 定位与追踪·选址面板 | 唯一匹配 | 原版选址面板内开关 |
| 56 | switch_location_sim | 位置模拟 | 定位与追踪·选址面板 | 选址面板内：决定是否按所选点生效 | docs 定位与追踪·选址面板 | 唯一匹配 | 原版选址面板内开关 |
| 57 | switch_track | 位置追踪 | 定位与追踪·追踪 | 进他人主页后台预计算，点按钮看结果 | docs 定位与追踪·追踪 | 唯一匹配 | — |
| 58 | switch_rewrite_host | — | — | 未提供 | docs 9组无「重写Host」 | 未匹配 | 无对应开关 |
| 59 | switch_capture_ssl | — | — | 未提供 | docs 9组无「SSL抓包」 | 未匹配 | 无对应开关 |
| 60 | switch_anti_kick | — | — | 未提供 | docs 9组无「防踢下线」 | 未匹配 | 无对应开关 |
| 61 | switch_license_bypass | 跳过 License | 隐私与特权·限制解放 | 播放器/UGC授权校验一律通过 | docs 隐私与特权·限制解放 | 唯一匹配 | — |
| 62 | switch_force_push_group | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 63 | switch_push_takeover | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 64 | switch_keep_alive | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 65 | switch_keep_alive_relaunch | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 66 | switch_past_entangle | — | — | 未提供 | docs 9组无对应 | 未匹配 | 无对应开关 |
| 67 | switch_quick_phrase | 快捷短语 | 聊天增强·发送增强 | 键盘上方一排常用语 | docs 聊天增强·发送增强 | 唯一匹配 | — |
| 68 | switch_scheduled_recall | — | — | 未提供 | docs 发送增强有「后悔药」但无「定时撤回」独立项 | 未匹配 | 无独立对应开关 |
| 69 | switch_regret_auto | 后悔药 · 自动撤回 | 聊天增强·发送增强 | 发相册照片后自动预约撤回 | docs 聊天增强·发送增强 | 唯一匹配 | — |
| 70 | regret_auto_read_delay | 已读后延迟秒数 | 聊天增强·发送增强 | 自动撤回前等对方已读的秒数（默认10） | docs 聊天增强·发送增强 | 唯一匹配 | 数值项 |
| 71 | switch_version_spoof | 伪装客户端版本 | 隐私与特权·资料透视 | 让服务器按新版下发完整资料 | docs 隐私与特权·资料透视 | 唯一匹配 | — |
| 72 | switch_physical_track | 物理追踪 | 定位与追踪·追踪 | 点物理追踪按钮才开始解算 | docs 定位与追踪·追踪 | 唯一匹配 | — |
| 73 | switch_track_instant | 快速定位 | 定位与追踪·追踪 | 点按钮约4-7秒解算完弹结果卡 | docs 定位与追踪·追踪 | 候选匹配 | track_instant→即时追踪，与快速定位语义近似需核对 |
| 74 | switch_fold_coord | fold 精确坐标（试验） | 定位与追踪·追踪 | 物理追踪优先直取服务端坐标；默认关 | docs 定位与追踪·追踪 | 唯一匹配 | — |
| 75 | switch_real_location_mask | — | — | 未提供 | docs「真实位置混淆」语义接近 | 候选匹配 | real_location_mask→真实位置掩码 vs 真实位置混淆，需核对 |
| 76 | switch_auto_visit | — | — | 未提供 | docs「寻找目标」为批量访问入口 | 候选匹配 | auto_visit→自动访问 vs 寻找目标，需核对 |
| 77 | switch_fanpai | 翻牌子 | 自动化与筛选·列表筛选 | 按签名/备注/距离过滤身边列表 | docs 自动化与筛选·列表筛选 | 唯一匹配 | — |
| 78 | switch_skip_list | 跳过名单 | 自动化与筛选·批量访问 | 主页点🚫加名单，自动访问跳过 | docs 自动化与筛选·批量访问 | 唯一匹配 | — |
| 79 | switch_auto_pick_photo | — | — | 未提供 | docs 已有「自动选中最近照片」(auto_select_photo) | 未匹配 | 与 auto_select_photo 重叠，无法可靠区分 |
| 80 | switch_chat_album | — | — | 未提供 | docs「聊天页相册+备注」可能与 chat_album_strip 共用 | 未匹配 | 与 chat_album_strip 重叠 |
| 81 | switch_spy_detect | 抓特务 | 自动化与筛选·访客分析 | 打开后每次进来访页自动累计频次 | docs 自动化与筛选·访客分析 | 唯一匹配 | — |
| 82 | switch_chat_gallery | — | — | 未提供 | docs 有「展览馆入口」 | 候选匹配 | chat_gallery→聊天图库 vs 展览馆入口，需核对 |
| 83 | switch_chat_gallery_ball | 聊天页照片墙球 | 照片与相册·保存与归档 | 聊天页右上角📷悬浮球看本会话照片 | docs 照片与相册·保存与归档 | 唯一匹配 | — |
| 84 | switch_legacy_auto_import | 自动导入 Eric 大佬插件的闪照 | 照片与相册·Eric | 启动时自动把旧插件闪照复制进展览馆 | docs 照片与相册·Eric | 唯一匹配 | — |
| 85 | switch_vanished | 别想玩消失 | 隐私与特权·账号标记 | 检测谁删了你/注销了 | docs 隐私与特权·账号标记 | 唯一匹配 | — |
| 86 | switch_stalk | 视奸模式 | 视奸与访问·视奸 | 在意的人加入名单，一键访问并记录变化 | docs 视奸与访问·视奸 | 唯一匹配 | — |
| 87 | switch_avatar_long_press | 资料页头像长按 | 视奸与访问·视奸 | 资料页长按头像加名单/切无痕/看历史 | docs 视奸与访问·视奸 | 唯一匹配 | — |
| 88 | switch_avatar_long_press_area | — | — | 未提供 | docs 9组无「头像长按区域」 | 未匹配 | 无对应开关（疑为区域配置值） |
| 89 | stalk_name_color | 昵称颜色 | 视奸与访问·视奸 | 视奸名单名字染色（操作行） | docs 视奸与访问·视奸 | 候选匹配 | 原版为操作「选择」，工程为配置行 |
| 90 | longpress_nearby | 长按底栏「身边」 | 入口与手势 | 长按弹出功能菜单 | docs 入口与手势 | 候选匹配 | longpress_nearby→长按附近，语义近似需核对 |
| 91 | switch_visit_clear | 非会员也能删访问记录 | 视奸与访问·访问记录 | 删记录被会员拦住时插件代冲销 | docs 视奸与访问·访问记录 | 唯一匹配 | — |
| 92 | switch_viewed_strike | 看过划线 | 视奸与访问·访问记录 | 我访问过的人名字加删除线 | docs 视奸与访问·访问记录 | 唯一匹配 | — |
| 93 | switch_debug_log | 日志等级 | 风控与设备·诊断 | 六档可调（操作行） | docs 风控与设备·诊断 | 候选匹配 | debug_log→调试日志 vs 日志等级，需核对 |
| 94 | switch_block_device_upload | 拦截设备指纹上传 | 风控与设备·设备指纹 | 阻止把设备指纹上传给服务器 | docs 风控与设备·设备指纹 | 唯一匹配 | — |
| 95 | switch_bypass_jailbreak | 越狱检测绕过 | 风控与设备·检测绕过 | 让 App 认为设备没越狱 | docs 风控与设备·检测绕过 | 唯一匹配 | — |
| 96 | switch_device_fake | 伪装设备指纹 | 风控与设备·设备指纹 | 设备指纹固定为随机值 | docs 风控与设备·设备指纹 | 唯一匹配 | — |
| 97 | switch_device_empty | 设备码返回空值 | 风控与设备·设备指纹 | 风控取指纹时返回空值 | docs 风控与设备·设备指纹 | 唯一匹配 | — |
| 98 | switch_device_intercept | 拦截设备指纹上报出口 | 风控与设备·设备指纹 | 阻断风控 SDK 上报出口 | docs 风控与设备·设备指纹 | 唯一匹配 | — |
| 99 | switch_bugly_off | 关闭崩溃上报（诊断） | 风控与设备·诊断 | 关掉 Bugly，崩溃改落系统报告 | docs 风控与设备·诊断 | 唯一匹配 | — |
| 100 | switch_visitor_unlock | 解锁查看所有访客记录 | 隐私与特权·限制解放 | 非会员也能看全部来访 | docs 隐私与特权·限制解放 | 唯一匹配 | — |
| 101 | purify_live_entry | 直播 / 服务入口 | 净化中心·入口与Tab | 去掉相册/直播/健康等入口 | docs 净化中心·入口与Tab | 唯一匹配 | — |
| 102 | purify_set_items | 设置页精简 | 净化中心·入口与Tab | 去掉设置页认证/直播/扫一扫等8项 | docs 净化中心·入口与Tab | 唯一匹配 | — |
| 103 | purify_mine_vip | 我的页 VIP 版块 | 净化中心·入口与Tab | 去掉我的页顶部会员卡片 | docs 净化中心·入口与Tab | 唯一匹配 | — |
| 104 | purify_block_call | 拦截呼叫请求 | 净化中心·网络拦截 | 点呼叫不再发出请求 | docs 净化中心·网络拦截 | 唯一匹配 | — |
| 105 | purify_block_voice | 拦截语音房请求 | 净化中心·网络拦截 | 切断语音房服务器 | docs 净化中心·网络拦截 | 唯一匹配 | — |
| 106 | purify_ad_sdk_load | 拦截广告 SDK 加载 | 净化中心·网络拦截 | 掐断穿山甲/广点通广告拉取 | docs 净化中心·网络拦截 | 唯一匹配 | — |
| 107 | purify_chat_emoji | — | — | 未提供 | docs 界面元素有「聊天大表情静止」 | 候选匹配 | chat_emoji→聊天表情，与大表情静止/移除大表情栏 需核对 |
| 108 | purify_match_emoji_bar | — | — | 未提供 | docs 界面元素有「移除大表情发送栏」 | 候选匹配 | match_emoji_bar→匹配表情栏 vs 移除大表情发送栏，需核对 |
| 109 | purify_sensitive_alert | — | — | 未提供 | docs 界面元素有「敏感照片免提醒」/「敏感内容优化」 | 候选匹配 | sensitive_alert 对应哪个敏感项需核对 |
| 110 | purify_passby_tip | 擦肩而过提示 | 净化中心·界面元素 | 去掉消息上方擦肩而过小标签 | docs 净化中心·界面元素 | 唯一匹配 | — |
| 111 | switch_hide_discover_tab | 隐藏发现 Tab | 净化中心·入口与Tab | 从底栏移除发现页（需重启） | docs 净化中心·入口与Tab | 唯一匹配 | — |
| 112 | switch_hide_live_entry | — | — | 未提供 | docs 有「隐藏直播内容」/「直播服务入口」 | 候选匹配 | hide_live_entry 与 purify_live_entry/隐藏直播内容 重叠需核对 |
| 113 | switch_hide_live_tab | 隐藏直播 Tab | 净化中心·入口与Tab | 从底栏移除直播页（需重启） | docs 净化中心·入口与Tab | 唯一匹配 | — |
| 114 | switch_block_live_request | 拦截直播请求 | 净化中心·网络拦截 | 阻止直播拉流与下播请求 | docs 净化中心·网络拦截 | 唯一匹配 | — |
| 115 | switch_no_data_collect | — | — | 未提供 | docs 9组无「禁止数据采集」 | 未匹配 | 无对应开关 |
| 116 | switch_purify_mine_page | 我的页整体净化 | 净化中心·入口与Tab | 我的页只留核心功能 | docs 净化中心·入口与Tab | 唯一匹配 | — |

## 修订记录（运行时证据轮，2026-12-03 第 11 批，GPT 裁决 17:55，会话 (10)）

| key | 旧映射 | 新映射 | 性质 | 证据 |
|---|---|---|---|---|
| switch_spoof_lite | 候选→伪装客户端版本 | 唯一→显示对方属性（隐私与特权·资料透视） | 推翻 | 第 11 批 [Panel] 行序第 1 位；4A 冲突解决 |
| switch_privacy_unlock | 唯一→限制解放·解锁隐私相册 | 唯一→资料透视·距离时间保密解锁 | 推翻（行名+分组） | 第 11 批 [Panel] 行序第 5 位 |
| switch_private_photo | 未匹配 | 唯一→限制解放·解锁隐私相册 | 升级闭合 | 第 11 批 [Panel] 行序第 11 位 |
| switch_fair_exchange | 唯一→免交换直看 | 唯一→真实认证（隐私与特权·限制解放） | 推翻 | 第 11 批 [Panel] 行序第 15 位 |
| switch_exchange_peek | 未匹配 | 唯一→免交换直看（隐私与特权·限制解放） | 升级闭合 | 第 11 批 [Panel] 行序第 17 位 |
| switch_deleted_mark | 候选→注销用户标记 | 唯一→注册用户标记（隐私与特权·账号标记） | 升级闭合+行名修正 | 第 11 批 [Panel] 行序第 21 位；行名按视频 |
| switch_follow_unlock | 候选→关注粉丝数解锁 | 唯一→关注粉丝数解锁 | 升级闭合 | 第 11 批 [Panel] 行序第 6 位 |
| switch_chat_watermark | 未匹配 | 唯一→聊天页资料行（隐私与特权·资料透视） | 升级闭合 | 第 11 批 [Panel] 行序第 7 位 |

注：switch_version_spoof → 伪装客户端版本保持唯一匹配与冻结状态不变，本批未拨动。

## 第 13 批分类记录（2026-12-03 18:09，GPT 会话 (10) 裁决：阶段性通过）

本节为增量修订记录，不修改上方原始 116 行表、不覆盖历史状态。49 项（原表 19 候选 + 30 未匹配）分类：已证实归属 27 + 候选归属 2 + 未归属 14 + 非开关行 6。

- 已证实归属 27（运行时证据闭合，见 results/task-048-ab-r1-runtime-evidence.md 第 1–12 批）：switch_watermark（52，去水印存图，批 1）、switch_scheduled_recall（68，后悔药，批 1）、switch_blacklist_jump（17，长按「我的」跳黑名单，批 2）、switch_avatar_long_press_area（88，长按底栏「身边」，批 2）、switch_nearby_mark（23，卡片样式（一屏一人），批 2）、switch_past_entangle（66，聊天状态标记，批 2）、switch_chat_album_strip（38，聊天页相册 + 备注，批 2）、switch_real_location_mask（75，真实位置混淆，批 3）、switch_track_instant（73，快速定位，批 3）、switch_chat_gallery（82，展览馆入口，批 4）、switch_chat_album（80，普通照片入库，批 5）、switch_auto_pick_photo（79，发布时核对已选张数，批 5）、ball_icon（2，悬浮球样式，批 6）、longpress_nearby（90，长按动作，批 6）、switch_auto_select_burn（15，自动勾选闪照，批 7）、switch_no_data_collect（115，拦截事件上报，批 8）、purify_chat_emoji（107，聊天大表情静止，批 8）、purify_match_emoji_bar（108，移除大表情发送栏，批 8）、purify_sensitive_alert（109，敏感照片免提醒，批 8）、switch_hide_live_entry（112，隐藏直播内容，批 8）、switch_auto_visit（76，寻找目标，批 9）、switch_spoof_lite（40，显示对方属性，批 11，推翻原候选归属伪装客户端版本）、switch_follow_unlock（47，关注粉丝数解锁，批 11）、switch_deleted_mark（34，注册用户标记，批 11）、switch_chat_watermark（36，聊天页资料行，批 11）、switch_private_photo（50，解锁隐私相册，批 11）、switch_exchange_peek（45，免交换直看，批 11）。
- 候选归属 2：switch_image_save_menu（49，CANDIDATE_UNVERIFIED；保存照片菜单项三次视觉确认，运行时 Key 证据 NOT_OBSERVED；本轮重复观察结束，A/B 测试暂不批准）、stalk_name_color（89；昵称颜色三值已观测，Key 未观测）。
- 未归属 14（原版存在，无 UI 行绑定；R2 不建 UI，全部保留；“内部配置”为未证实语义判断，不得与“不建 UI”的工程决策混写）：switch_debug_log（93，候选；与 switch_log_level 关系未证实，log_level 仅 CLOSURE 建议关联日志等级选择器）、switch_lite（3）、qq_home（4）、switch_chat_button_style（5）、switch_flash_thumb（18）、switch_nearby_chat（20）、switch_nearby_sort（29，不得塞进已闭合的在线列表按距离排序行）、switch_rewrite_host（58）、switch_capture_ssl（59）、switch_anti_kick（60）、switch_force_push_group（62）、switch_push_takeover（63）、switch_keep_alive（64）、switch_keep_alive_relaunch（65）。
- 非开关行 6（值类型，非开关；R2 不得建开关行）：switch_nearby_page_bg（6，页面背景）、switch_msg_page_bg（8，页面背景）、nearby_mark_label_1–4（25–28，卡片标记按钮文案值；四值成组输出已观测，逐 Key 顺序对应仅为推断，未闭合）。
- 另记（非 49 项）：跳过显示方式——独立的非开关选择器（两值隐藏用户/仅划线已观测，Key 未观测），不进入 49 项总数，不得并入 switch_skip_list；longpress_nearby 的 module 值——直接打开「模块单」的值未观测，module 仅命名推断，属枚举完整性问题，需实际选中核对 [TabLP] 输出。
- 剩余证据缺口（唯一）：switch_image_save_menu。R1/R2 继续冻结。九组面板不重复拨动，不寻找第 110 个开关。

## 第 14 批修订记录（2026-12-03 18:14，GPT 会话 (10) 裁决：通过）

- longpress_nearby（表行 90）：枚举值修订。旧记录 module（基于名称及选项语义的推断）→ 新记录 sheet（第 25 段 [TabLP] 直接观测，2026-12-03 18:12:33.307）。三值枚举 {menu, sheet, stalk} 闭合（status=ENUMERATION_CLOSED）：menu = 弹出菜单（第 6、23 批已证实），sheet = 直接打开「模块单」（第 14 批首次观测），stalk = 直接打开「视奸列表」（第 6 批已证实）；终值 stalk。module 已撤销，不得继续作为枚举值、别名或已观测值引用。第 13 批分类记录中“module 仅命名推断”一句以本修订为准作废。
- 本批不新增 UI—Key 归属数量，不改变第 13 批 49 项分类，不改变 108 项闭合及 1 项冻结的统计；R1/R2 继续冻结。
