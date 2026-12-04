# 任务 054 — Purify 净化中心只读设计（实施前置）

- task_id: 048 · task_revision: 054 · 类型：只读设计（不改代码、不编译、不产包）
- 执行：2026-12-05 01:11–01:40 · 沙盒 sg-sgp03
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与基线

| 项 | 值 |
|---|---|
| 仓库 commit（执行时） | `efc13c7`（054 任务书推送后） |
| 源码快照 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` |
| 调查路径 | `/tmp/r2work/BluedHush`（工程）；`/tmp/imgc048/Blued`（宿主 7.50.3 脱壳二进制） |
| `HushSettingsRows.inc` SHA-256 | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` |
| 父侧行表 SHA-256 | 不可直接读取 → UNKNOWN |

- 基线复核（DIRECT）：109 行 / 108 唯一 key；四类 7/49/47/6；Defaults∩面板 108、−28；mapping∩面板 88、−28；61 条 origImp=0（AntiRecall 17 / Privacy 26 / **Purify 11** / Nearby 7）。
- **设计内矛盾裁决（§0 第 4 项）**：048-C §3.2 写 Purify「orig IMP：完整」，与 048-C §0/E-C02 的「Purify 11 条 origImp=0」冲突。本轮以 `kHushPurifyHooks[]` 完整登记表逐行枚举实测：**11 条 origImp=0**（DIRECT）→ 048-C §3.2 表述记漂移，不采信“完整”。

---

## 1. Purify 36 开关逐项证据表

共同事实：注册默认值全 0（DIRECT）；-54 真机逐项实际状态全部 UNKNOWN（无净化子面板截图、无设备配置导出；状态差分未闭合，不反推）；P1 摘要=35 ON / 仅 `purify_ad_sdk_load` OFF（父侧既有摘要，非本轮 DIRECT）；消费者读取：全工程 0 处 `isEnabled:`/`setEnabled:`/`stringForKey:`（DIRECT 限范围）；hook 登记对应：260 条均为首页/广告/面板宿主，**无 key 级对应**；归属仅凭组名 → CANDIDATE。

| 行 | key | 标题 | 注册默认 | -54 实际 | P1 摘要 | 消费者读取 | hook 对应 | 证据等级 |
|---|---|---|---|---|---|---|---|---|
| 26 | purify_master | 净化总开关 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 27 | purify_splash_ad | 开屏广告与启动图 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 28 | purify_feed_ad | 动态流广告 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 29 | purify_nearby_ad | 身边列表广告 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 30 | purify_visitor_ad | 来访页广告 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 31 | purify_banner | 全局横幅 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 32 | purify_float_layer | 身边页悬浮层 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 33 | purify_map_guide | 地图找人 · 引导弹窗 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 34 | purify_mine_ad | 我的页广告 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 35 | purify_svg_ad | 动画广告位 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 36 | purify_safe_tip | 安全提示条 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 37 | purify_new_nav_tag | 推广红点提示 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 38 | purify_blur_label | 模糊标签 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 39 | purify_call_header | 会话列表通话入口 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 40 | purify_session_card | 会话顶部卡片 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 41 | purify_sensitive | 敏感内容优化 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 42 | switch_hide_calling_ui | 隐藏呼唤界面 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 43 | switch_hide_purple_card | 隐藏紫色卡片 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 44 | purify_welcome_pop | 欢迎奖励弹窗 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 45 | purify_follow_card | 详情页关注卡片 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 46 | purify_chat_emoji | 聊天大表情静止 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 47 | purify_match_emoji_bar | 移除大表情发送栏 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 48 | purify_sensitive_alert | 敏感照片免提醒 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 49 | purify_passby_tip | 擦肩而过提示 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 50 | purify_live_entry | 直播 / 服务入口 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 51 | switch_hide_discover_tab | 隐藏发现 Tab | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 52 | switch_hide_live_tab | 隐藏直播 Tab | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 53 | switch_hide_live_entry | 隐藏直播内容 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 54 | switch_purify_mine_page | 我的页整体净化 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 55 | purify_mine_vip | 我的页 VIP 版块 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 56 | purify_set_items | 设置页精简 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 57 | purify_block_voice | 拦截语音房请求 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 58 | switch_block_live_request | 拦截直播请求 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 59 | purify_block_call | 拦截呼叫请求 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 60 | switch_no_data_collect | 拦截事件上报 | 0 | UNKNOWN | ON | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |
| 61 | purify_ad_sdk_load | 拦截广告 SDK 加载 | 0 | UNKNOWN | OFF | 0 处（未发现读取） | 无 key 级对应 | CANDIDATE |

---

## 2. Purify 260 条 hook 登记契约表（E-C14）

说明：`types` 来源 B=宿主 Blued 7.50.3 类方法表；缺失 55 条标 UNKNOWN。契约字段（参数/返回/副作用/OFF 是否调 orig/ON 行为与调用次数/orig 缺失处理/线程与生命周期）**无原版行为证据 → 全部 UNKNOWN**，不按方法名猜测。replacement 全部 NULL 骨架（`HushInstallPurify` 未调用 `HushPatch hookClass`，仅计数）。对应开关 key 均为「—」。

| # | 宿主类 | 方法 | types | 档 | origImp | repl | key | 契约 |
|---|---|---|---|---|---|---|---|---|
| 1 | ABUNativeAdsManager | loadAdData | `v16@0:8` | B | 0x13f6d4 | NULL | — | 除签名外 UNKNOWN |
| 2 | ABUNativeAdsManager | loadAdDataWithCount: | `v24@0:8Q16` | B | 0x13f7b8 | NULL | — | 除签名外 UNKNOWN |
| 3 | AppDelegate | application:didFinishLaunchingWithOptions: | `B32@0:8@16@24` | B | 0x791f4 | NULL | — | 除签名外 UNKNOWN |
| 4 | AppDelegateModel | getSplashAdForColdLaunch | `v16@0:8` | B | 0x13786c | NULL | — | 除签名外 UNKNOWN |
| 5 | AppDelegateModel | isNeedShowSplashAd | `B16@0:8` | B | 0x1364e4 | NULL | — | 除签名外 UNKNOWN |
| 6 | AppDelegateModel | p_getSplashAdvertisementForColdLaunch | `v16@0:8` | B | 0x1378f4 | NULL | — | 除签名外 UNKNOWN |
| 7 | AppDelegateModel | removeAllSplashAdViews: | `v24@0:8q16` | B | 0x13797c | NULL | — | 除签名外 UNKNOWN |
| 8 | AppDelegateModel | showSplashAd: | `v20@0:8B16` | B | 0x13637c | NULL | — | 除签名外 UNKNOWN |
| 9 | AppDelegateModel | updateMessagesUnreadCount:showWeakBadge:roomType: | `v36@0:8Q16B24Q28` | B | 0x13da4c | NULL | — | 除签名外 UNKNOWN |
| 10 | AppGlobalVariable | legal_comply | `q16@0:8` | B | 0x10bea8 | NULL | — | 除签名外 UNKNOWN |
| 11 | AppGlobalVariable | legal_comply_album | `q16@0:8` | B | 0x10bef0 | NULL | — | 除签名外 UNKNOWN |
| 12 | BDADXBaseSplashAdManager | assembleSplashContainerView:needRemoveHandler: | `@32@0:8@16@?24` | B | 0x13749c | NULL | — | 除签名外 UNKNOWN |
| 13 | BDADX_Blued_Splash_Image_ViewController | presentBluedSplashImageViewController | `v16@0:8` | B | 0x137a18 | NULL | — | 除签名外 UNKNOWN |
| 14 | BDADX_Blued_Splash_Image_ViewController | removeBluedSplashImageViewController | `v16@0:8` | B | 0x137b58 | NULL | — | 除签名外 UNKNOWN |
| 15 | BDADX_Blued_Splash_Video_ViewController | viewDidLoad | `v16@0:8` | B | 0x137b64 | NULL | — | 除签名外 UNKNOWN |
| 16 | BDAnimatedImageView | setImage: | `v24@0:8@16` | B | 0x14d39c | NULL | — | 除签名外 UNKNOWN |
| 17 | BDAudioServiceCollectionViewCell | awakeFromNib | `v16@0:8` | B | 0x13c4b0 | NULL | — | 除签名外 UNKNOWN |
| 18 | BDAudioServiceCollectionViewCell | layoutSubviews | `UNKNOWN` | — | 0x13c4dc | NULL | — | 除签名外 UNKNOWN |
| 19 | BDAvatarAnnotationView | setImage: | `v24@0:8@16` | B | 0xd876c | NULL | — | 除签名外 UNKNOWN |
| 20 | BDAvatarAnnotationView | setMapFriendUid: | `v24@0:8@16` | B | 0xd85dc | NULL | — | 除签名外 UNKNOWN |
| 21 | BDAvatarLocationModel | is_hide_distance | `q16@0:8` | B | 0x117ac8 | NULL | — | 除签名外 UNKNOWN |
| 22 | BDAvatarSurroundingRequest | requestArgument | `@16@0:8` | B | 0xd7ce8 | NULL | — | 除签名外 UNKNOWN |
| 23 | BDAvatarSurroundingRequest | use_pay_map | `q16@0:8` | B | 0xd7bf0 | NULL | — | 除签名外 UNKNOWN |
| 24 | BDBluedSplashAdHotLimitView | layoutSubviews | `UNKNOWN` | — | 0x138888 | NULL | — | 除签名外 UNKNOWN |
| 25 | BDBottomTabLiveRequest | requestUrl | `@16@0:8` | B | 0x13e93c | NULL | — | 除签名外 UNKNOWN |
| 26 | BDBurnAfterReadManager | exchangeCount | `Q16@0:8` | B | 0x770a8 | NULL | — | 除签名外 UNKNOWN |
| 27 | BDCanOpenSuperCallRequest | requestUrl | `@16@0:8` | B | 0x141334 | NULL | — | 除签名外 UNKNOWN |
| 28 | BDColdLaunchLoadingView | shouldShowColdLaunchLoadingForIdentifier: | `UNKNOWN` | — | 0x138920 | NULL | — | 除签名外 UNKNOWN |
| 29 | BDDataCollectManager | sharedInstance | `UNKNOWN` | — | 0x13fc74 | NULL | — | 除签名外 UNKNOWN |
| 30 | BDDirectCallingStateView | countdown | `q16@0:8` | B | 0x13e2f4 | NULL | — | 除签名外 UNKNOWN |
| 31 | BDEmotionChatCell | prepareForReuse | `v16@0:8` | B | 0x14d2f0 | NULL | — | 除签名外 UNKNOWN |
| 32 | BDEmotionChatCell | setupData | `v16@0:8` | B | 0x14d244 | NULL | — | 除签名外 UNKNOWN |
| 33 | BDGDTSplashAdManager | showGDTSplash | `v16@0:8` | B | 0x1375c0 | NULL | — | 除签名外 UNKNOWN |
| 34 | BDGlobalBannerView | showNsnofyView | `v16@0:8` | B | 0x13b08c | NULL | — | 除签名外 UNKNOWN |
| 35 | BDGlobalConfig | ban_applestore_review | `q16@0:8` | B | 0x10bdd0 | NULL | — | 除签名外 UNKNOWN |
| 36 | BDGlobalConfig | is_open_pic_ban_save | `q16@0:8` | B | 0x11bd50 | NULL | — | 除签名外 UNKNOWN |
| 37 | BDGlobalConfig | is_vip | `@16@0:8` | B | 0x118554 | NULL | — | 除签名外 UNKNOWN |
| 38 | BDGlobalConfig | legal_comply | `q16@0:8` | B | 0x10be18 | NULL | — | 除签名外 UNKNOWN |
| 39 | BDGlobalConfig | legal_comply_album | `q16@0:8` | B | 0x10be60 | NULL | — | 除签名外 UNKNOWN |
| 40 | BDGlobalConfig | private_chat_auth_limit | `q16@0:8` | B | 0x77014 | NULL | — | 除签名外 UNKNOWN |
| 41 | BDGlobalConfig | vip_expire_days | `@16@0:8` | B | 0x118648 | NULL | — | 除签名外 UNKNOWN |
| 42 | BDGlobalConfig | vip_status | `q16@0:8` | B | 0x1184d0 | NULL | — | 除签名外 UNKNOWN |
| 43 | BDGlobalConfig | vip_type | `q16@0:8` | B | 0x118448 | NULL | — | 除签名外 UNKNOWN |
| 44 | BDHealthServiceCollectionCell | layoutSubviews | `v16@0:8` | B | 0x13c268 | NULL | — | 除签名外 UNKNOWN |
| 45 | BDHomeDynamicAlbumModel | is_hide_distance | `i16@0:8` | B | 0x117b24 | NULL | — | 除签名外 UNKNOWN |
| 46 | BDHomeDynamicController | fromSourse | `@16@0:8` | B | 0xd8078 | NULL | — | 除签名外 UNKNOWN |
| 47 | BDHomePageAlbumCell | applyPrivacyAlbumStatus: | `v24@0:8q16` | B | 0x1197e8 | NULL | — | 除签名外 UNKNOWN |
| 48 | BDHomePageAlbumCell | awakeFromNib | `v16@0:8` | B | 0x119b2c | NULL | — | 除签名外 UNKNOWN |
| 49 | BDHomePageAlbumCell | blurImage:withRadius: | `@32@0:8@16d24` | B | 0x119714 | NULL | — | 除签名外 UNKNOWN |
| 50 | BDHomePageAlbumCell | configurePrivacyAlbumStatus:isSelf: | `v24@0:8i16B20` | B | 0x119984 | NULL | — | 除签名外 UNKNOWN |
| 51 | BDHomePageAlbumCell | setUserAlbum:isSelf: | `v28@0:8@16B24` | B | 0x119ca8 | NULL | — | 除签名外 UNKNOWN |
| 52 | BDHomePageBlockController | p_changeBlockStatus: | `v20@0:8B16` | B | 0x11c548 | NULL | — | 除签名外 UNKNOWN |
| 53 | BDHomePageBlockController | reloadDataForChangeRelationship | `v16@0:8` | B | 0x11c750 | NULL | — | 除签名外 UNKNOWN |
| 54 | BDHomePageBlockController | setBlockTip: | `v24@0:8@16` | B | 0x11c65c | NULL | — | 除签名外 UNKNOWN |
| 55 | BDHomePageBlockController | updateWithUserInfo: | `v24@0:8@16` | B | 0x11c7e0 | NULL | — | 除签名外 UNKNOWN |
| 56 | BDHomePageBlockController | viewDidAppear: | `UNKNOWN` | — | 0x11c870 | NULL | — | 除签名外 UNKNOWN |
| 57 | BDHomePageBlockController | viewDidLayoutSubviews | `UNKNOWN` | — | 0x11c928 | NULL | — | 除签名外 UNKNOWN |
| 58 | BDHomePageHeaderView | layoutSubviews | `v16@0:8` | B | 0x17ac14 | NULL | — | 除签名外 UNKNOWN |
| 59 | BDHomePageHeaderView | setInfoTagView: | `v24@0:8@16` | B | 0x11abec | NULL | — | 除签名外 UNKNOWN |
| 60 | BDHomePageHeaderView | setProtectLockState: | `v24@0:8@16` | B | 0x11a924 | NULL | — | 除签名外 UNKNOWN |
| 61 | BDHomePageHeaderView | setUserInfo: | `v24@0:8@16` | B | 0x11aac4 | NULL | — | 除签名外 UNKNOWN |
| 62 | BDHomePageHeaderView | updatePrivateAlbum | `v16@0:8` | B | 0x11a9e0 | NULL | — | 除签名外 UNKNOWN |
| 63 | BDHomePageHeaderView | updateWithUserInfo:isCacheData: | `v28@0:8@16B24` | B | 0x11ab58 | NULL | — | 除签名外 UNKNOWN |
| 64 | BDHomePhotoModel | audit_status | `i16@0:8` | B | 0x11ac80 | NULL | — | 除签名外 UNKNOWN |
| 65 | BDHomePhotoModel | setAudit_status: | `v20@0:8i16` | B | 0x11ad14 | NULL | — | 除签名外 UNKNOWN |
| 66 | BDHomeViewController | fromSourse | `@16@0:8` | B | 0xd7fe0 | NULL | — | 除签名外 UNKNOWN |
| 67 | BDHomeViewController | isUnlockPrivateAlbum | `B16@0:8` | B | 0x11a68c | NULL | — | 除签名外 UNKNOWN |
| 68 | BDHomeViewController | p_presentFollowSomeoneSecretlyVCWithType: | `v20@0:8i16` | B | 0x14e538 | NULL | — | 除签名外 UNKNOWN |
| 69 | BDHomeViewController | p_scheduleFollowSomeoneSecretlyVC | `v16@0:8` | B | 0x14e4a8 | NULL | — | 除签名外 UNKNOWN |
| 70 | BDHomeViewController | p_updatePrivatePhoto | `v16@0:8` | B | 0x11a7ac | NULL | — | 除签名外 UNKNOWN |
| 71 | BDHomeViewController | setIsUnlockPrivateAlbum: | `v20@0:8B16` | B | 0x11a720 | NULL | — | 除签名外 UNKNOWN |
| 72 | BDHomeViewController | viewDidAppear: | `v20@0:8B16` | B | 0x117700 | NULL | — | 除签名外 UNKNOWN |
| 73 | BDHomeViewController | viewDidDisappear: | `v20@0:8B16` | B | 0xbb3fc | NULL | — | 除签名外 UNKNOWN |
| 74 | BDHomeViewController | viewWillAppear: | `v20@0:8B16` | B | 0xbb45c | NULL | — | 除签名外 UNKNOWN |
| 75 | BDIndexPageCoversManager | p_showBluedImageSplash:currentWinAdModel:isColdLaunch:finished: | `v44@0:8@16@24B32@?36` | B | 0x138108 | NULL | — | 除签名外 UNKNOWN |
| 76 | BDIndexPageCoversManager | p_showBluedVideoSplash:currentWinAdModel:isColdLaunch:finished: | `v44@0:8@16@24B32@?36` | B | 0x138260 | NULL | — | 除签名外 UNKNOWN |
| 77 | BDIndexPageCoversManager | p_showFloatingLayerAds:image:finished: | `v40@0:8@16@24@?32` | B | 0x14cf2c | NULL | — | 除签名外 UNKNOWN |
| 78 | BDIndexPageCoversManager | p_showGDTSplash:isColdLaunch:finished: | `v36@0:8@16B24@?28` | B | 0x138638 | NULL | — | 除签名外 UNKNOWN |
| 79 | BDIndexPageCoversManager | p_showKSSplash:isColdLaunch:finished: | `v36@0:8@16B24@?28` | B | 0x1384f8 | NULL | — | 除签名外 UNKNOWN |
| 80 | BDIndexPageCoversManager | p_showPangleSplash:isColdLaunch:finished: | `v36@0:8@16B24@?28` | B | 0x1383b8 | NULL | — | 除签名外 UNKNOWN |
| 81 | BDIndexPageCoversManager | showCoverWithType:currentShowAdModel:currentWinAdModel:extroInfo:isColdLaunch:finished: | `v60@0:8Q16@24@32@40B48@?52` | B | 0x137d34 | NULL | — | 除签名外 UNKNOWN |
| 82 | BDIndexPageCoversManager | showFloatingLayerAfterNearbyPageShown | `B16@0:8` | B | 0x14ce98 | NULL | — | 除签名外 UNKNOWN |
| 83 | BDIndexPageCoversManager | showSplashAd:currentWinAdModel:isColdLaunch:finished: | `v44@0:8@16@24B32@?36` | B | 0x137398 | NULL | — | 除签名外 UNKNOWN |
| 84 | BDIndexPageCoversManager | showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished: | `v44@0:8@16@24B32@?36` | B | 0x137e58 | NULL | — | 除签名外 UNKNOWN |
| 85 | BDIndexPageCoversManager | showSplashAd_Normal:isColdLaunch:finished: | `v36@0:8@16B24@?28` | B | 0x137fbc | NULL | — | 除签名外 UNKNOWN |
| 86 | BDKSSplashAdManager | showKSSplash | `v16@0:8` | B | 0x1376a4 | NULL | — | 除签名外 UNKNOWN |
| 87 | BDLivePullLiveRequest | requestUrl | `@16@0:8` | B | 0x13ea20 | NULL | — | 除签名外 UNKNOWN |
| 88 | BDLiveServiceCollectionCell | awakeFromNib | `v16@0:8` | B | 0x13c528 | NULL | — | 除签名外 UNKNOWN |
| 89 | BDMenHealthCareCenterCollectionViewCell | layoutSubviews | `v16@0:8` | B | 0x140200 | NULL | — | 除签名外 UNKNOWN |
| 90 | BDMessageRecentSendPhotoModel | isPorn | `B16@0:8` | B | 0x14d754 | NULL | — | 除签名外 UNKNOWN |
| 91 | BDMessageRecentSendPhotoModel | vertifyStatus | `c16@0:8` | B | 0x76d18 | NULL | — | 除签名外 UNKNOWN |
| 92 | BDMessageSafetyTipView | getSafetyTipViewHeight | `d16@0:8` | B | 0x13b69c | NULL | — | 除签名外 UNKNOWN |
| 93 | BDMessageSafetyTipView | initWithFrame:info: | `@56@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16@48` | B | 0x13b55c | NULL | — | 除签名外 UNKNOWN |
| 94 | BDMineBannerCell | layoutSubviews | `UNKNOWN` | — | 0x13fd54 | NULL | — | 除签名外 UNKNOWN |
| 95 | BDMineBannerTwoImageCollectionViewCell | layoutSubviews | `UNKNOWN` | — | 0x13fee4 | NULL | — | 除签名外 UNKNOWN |
| 96 | BDMineHeaderView2 | layoutSubviews | `v16@0:8` | B | 0x140758 | NULL | — | 除签名外 UNKNOWN |
| 97 | BDMineSVGAFloatView | initWithFrame: | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | B | 0x13c6a4 | NULL | — | 除签名外 UNKNOWN |
| 98 | BDMineServiceCollectionCell | layoutSubviews | `v16@0:8` | B | 0x140074 | NULL | — | 除签名外 UNKNOWN |
| 99 | BDMineViewController2 | collectionView:cellForItemAtIndexPath: | `@32@0:8@16@24` | B | 0x140f6c | NULL | — | 除签名外 UNKNOWN |
| 100 | BDMineViewController2 | collectionView:numberOfItemsInSection: | `q32@0:8@16q24` | B | 0x140dd8 | NULL | — | 除签名外 UNKNOWN |
| 101 | BDMineVipOperateView | layoutSubviews | `UNKNOWN` | — | 0x1404c4 | NULL | — | 除签名外 UNKNOWN |
| 102 | BDMineWalletCollectionCell | layoutSubviews | `UNKNOWN` | — | 0x14038c | NULL | — | 除签名外 UNKNOWN |
| 103 | BDMsgSafetyTipView | getSafetyTipViewHeight | `d16@0:8` | B | 0x13b730 | NULL | — | 除签名外 UNKNOWN |
| 104 | BDMsgSessionDeletedTipView | showIfNeed | `v16@0:8` | B | 0 | NULL | — | 除签名外 UNKNOWN |
| 105 | BDNetworkAgent | sessionTaskForRequest:error: | `@32@0:8@16^@24` | B | 0xbb65c | NULL | — | 除签名外 UNKNOWN |
| 106 | BDNewNavigationTitleViewTagView | layoutSubviews | `v16@0:8` | B | 0x13b87c | NULL | — | 除签名外 UNKNOWN |
| 107 | BDNewNavigationTitleViewTagView | updatetext: | `v24@0:8@16` | B | 0x1428c4 | NULL | — | 除签名外 UNKNOWN |
| 108 | BDNewNavigationTitleViewTagView | updatetext:colors: | `v32@0:8@16@24` | B | 0x142920 | NULL | — | 除签名外 UNKNOWN |
| 109 | BDNormalCallingStateView | countdown | `q16@0:8` | B | 0x13e388 | NULL | — | 除签名外 UNKNOWN |
| 110 | BDOtherServiceCollectionCell | awakeFromNib | `v16@0:8` | B | 0x13c38c | NULL | — | 除签名外 UNKNOWN |
| 111 | BDPangleSplashAdManager | showPangleSplash | `v16@0:8` | B | 0x137788 | NULL | — | 除签名外 UNKNOWN |
| 112 | BDPhotoBrowserDynamic | is_hide_distance | `i16@0:8` | B | 0x117b80 | NULL | — | 除签名外 UNKNOWN |
| 113 | BDPhotoBrowserPrivacyAlbumCell | setupPhotoData: | `v24@0:8@16` | B | 0x11b920 | NULL | — | 除签名外 UNKNOWN |
| 114 | BDPrivacyAlbumCell | showMaskViewOrNot: | `v20@0:8B16` | B | 0x11a294 | NULL | — | 除签名外 UNKNOWN |
| 115 | BDPrivateChatSetingController | heartSwitchClick: | `v24@0:8@16` | B | 0x14e2e8 | NULL | — | 除签名外 UNKNOWN |
| 116 | BDPrivateChatSetingController | viewDidAppear: | `v20@0:8B16` | B | 0x14e1fc | NULL | — | 除签名外 UNKNOWN |
| 117 | BDProgressHUD | showWithStatus: | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 118 | BDSMeiIDManager | getShumeiDeviceId | `@16@0:8` | B | 0x154afc | NULL | — | 除签名外 UNKNOWN |
| 119 | BDSVGAAnimationView | playWithResource:bundle:completion: | `v40@0:8@16@24@?32` | B | 0x14d594 | NULL | — | 除签名外 UNKNOWN |
| 120 | BDSVGAAnimationView | playWithURLString:completion: | `v32@0:8@16@?24` | B | 0x14d684 | NULL | — | 除签名外 UNKNOWN |
| 121 | BDSVGAAnimationView | startAnimation | `v16@0:8` | B | 0x14d4b0 | NULL | — | 除签名外 UNKNOWN |
| 122 | BDSecurityView | secure_updateSecure: | `v20@0:8B16` | B | 0x11c014 | NULL | — | 除签名外 UNKNOWN |
| 123 | BDSecurityView | setup | `v16@0:8` | B | 0x11c0a0 | NULL | — | 除签名外 UNKNOWN |
| 124 | BDSessionCallRequest | requestUrl | `@16@0:8` | B | 0x14116c | NULL | — | 除签名外 UNKNOWN |
| 125 | BDSessionListHeader | setCallListView: | `UNKNOWN` | — | 0x13bf6c | NULL | — | 除签名外 UNKNOWN |
| 126 | BDSessionListHeader1 | layoutSubviews | `v16@0:8` | B | 0x14d91c | NULL | — | 除签名外 UNKNOWN |
| 127 | BDSessionListHeader1 | p_baseHeaderHeight | `d16@0:8` | B | 0x14da5c | NULL | — | 除签名外 UNKNOWN |
| 128 | BDSessionListHeader1 | p_callListHeaderHeightWithTip: | `d20@0:8B16` | B | 0x13bec4 | NULL | — | 除签名外 UNKNOWN |
| 129 | BDSessionListHeader1 | p_callNewGuestHeaderHeightWithTip: | `d20@0:8B16` | B | 0x14d9b4 | NULL | — | 除签名外 UNKNOWN |
| 130 | BDSessionListHeader1 | p_updateHeaderHeight | `v16@0:8` | B | 0x14daf0 | NULL | — | 除签名外 UNKNOWN |
| 131 | BDSessionListHeader1 | setCallListView: | `v24@0:8@16` | B | 0x13bdd0 | NULL | — | 除签名外 UNKNOWN |
| 132 | BDSettingShadowRequest | uploadShadowLocation:longitude:latitude:isOpen:shadowId:success:failed: | `v68@0:8@16d24d32B40q44@?52@?60` | B | 0xbad34 | NULL | — | 除签名外 UNKNOWN |
| 133 | BDSettingViewController | tableView:cellForRowAtIndexPath: | `UNKNOWN` | — | 0x142404 | NULL | — | 除签名外 UNKNOWN |
| 134 | BDSettingViewController | tableView:heightForRowAtIndexPath: | `d32@0:8@16@24` | B | 0x14266c | NULL | — | 除签名外 UNKNOWN |
| 135 | BDSettingViewController | viewDidAppear: | `UNKNOWN` | — | 0x161aa0 | NULL | — | 除签名外 UNKNOWN |
| 136 | BDSettingViewController | viewDidDisappear: | `UNKNOWN` | — | 0x16203c | NULL | — | 除签名外 UNKNOWN |
| 137 | BDSettingViewController | viewDidLoad | `v16@0:8` | B | 0x141418 | NULL | — | 除签名外 UNKNOWN |
| 138 | BDSettingViewController | viewWillAppear: | `v20@0:8B16` | B | 0x161a74 | NULL | — | 除签名外 UNKNOWN |
| 139 | BDSplashImageAdViewController | presentInViewController: | `v24@0:8@16` | B | 0x137bec | NULL | — | 除签名外 UNKNOWN |
| 140 | BDSplashImageAdViewController | viewDidLoad | `v16@0:8` | B | 0x138778 | NULL | — | 除签名外 UNKNOWN |
| 141 | BDSplashVideoAdViewController | viewDidLoad | `v16@0:8` | B | 0x138800 | NULL | — | 除签名外 UNKNOWN |
| 142 | BDSuperCallCardCell | layoutSubviews | `v16@0:8` | B | 0x13e608 | NULL | — | 除签名外 UNKNOWN |
| 143 | BDSuperCallingCardConfigView | collectionView:numberOfItemsInSection: | `q32@0:8@16q24` | B | 0x13e4b4 | NULL | — | 除签名外 UNKNOWN |
| 144 | BDSuperCallingCardFriendView | layoutSubviews | `v16@0:8` | B | 0x13e570 | NULL | — | 除签名外 UNKNOWN |
| 145 | BDSuperCallingCardTopView | layoutSubviews | `v16@0:8` | B | 0x13e41c | NULL | — | 除签名外 UNKNOWN |
| 146 | BDTabBarConfig | animationImages_dark | `UNKNOWN` | — | 0x13d1f8 | NULL | — | 除签名外 UNKNOWN |
| 147 | BDTabBarConfig | animationImages_light | `UNKNOWN` | — | 0x13d1ac | NULL | — | 除签名外 UNKNOWN |
| 148 | BDTabBarConfig | normalImages | `UNKNOWN` | — | 0x13d160 | NULL | — | 除签名外 UNKNOWN |
| 149 | BDTabBarConfig | selectedImages | `UNKNOWN` | — | 0x13d244 | NULL | — | 除签名外 UNKNOWN |
| 150 | BDTabBarConfig | titles | `UNKNOWN` | — | 0x13d114 | NULL | — | 除签名外 UNKNOWN |
| 151 | BDTabBarItem | layoutSubviews | `v16@0:8` | B | 0 | NULL | — | 除签名外 UNKNOWN |
| 152 | BDTabSwitchView | scrollToTabAtIndex:animated: | `v28@0:8q16B24` | B | 0x13eb04 | NULL | — | 除签名外 UNKNOWN |
| 153 | BDVideoFileManager | deleteAllVideos | `v16@0:8` | B | 0x5a2e4 | NULL | — | 除签名外 UNKNOWN |
| 154 | BDVideoFileManager | deleteVideoPath: | `v24@0:8@16` | B | 0x5a3bc | NULL | — | 除签名外 UNKNOWN |
| 155 | BDVisitBottomView | initWithFrame: | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | B | 0x13aed4 | NULL | — | 除签名外 UNKNOWN |
| 156 | BELicenseHelper | checkLicenseResult: | `B24@0:8@16` | B | 0x11cb78 | NULL | — | 除签名外 UNKNOWN |
| 157 | BLYSDKManager | startWithAppInfo:delegate: | `v32@0:8@16@24` | B | 0x159848 | NULL | — | 除签名外 UNKNOWN |
| 158 | BUNativeAdsManager | loadAdData | `UNKNOWN` | — | 0x13f8b4 | NULL | — | 除签名外 UNKNOWN |
| 159 | BUNativeAdsManager | loadAdDataWithCount: | `UNKNOWN` | — | 0x13f998 | NULL | — | 除签名外 UNKNOWN |
| 160 | BUNativeExpressAdManager | loadAdData | `UNKNOWN` | — | 0x13fa94 | NULL | — | 除签名外 UNKNOWN |
| 161 | BUNativeExpressAdManager | loadAdDataWithCount: | `UNKNOWN` | — | 0x13fb78 | NULL | — | 除签名外 UNKNOWN |
| 162 | BaseModel | is_hide_distance | `i16@0:8` | B | 0x116e04 | NULL | — | 除签名外 UNKNOWN |
| 163 | BaseModel | is_hide_last_operate | `i16@0:8` | B | 0x116e60 | NULL | — | 除签名外 UNKNOWN |
| 164 | BluedFileCache | clearAllCache | `UNKNOWN` | — | 0x5a20c | NULL | — | 除签名外 UNKNOWN |
| 165 | BluedFileCache | deleteFlashListFromFile | `UNKNOWN` | — | 0x5a134 | NULL | — | 除签名外 UNKNOWN |
| 166 | BluedTabBar | p_showFindBubble | `v16@0:8` | B | 0x13d290 | NULL | — | 除签名外 UNKNOWN |
| 167 | BluedTabBar | releaseAllAtItemIndex: | `v24@0:8Q16` | B | 0x13d8c0 | NULL | — | 除签名外 UNKNOWN |
| 168 | BluedTabBar | releaseForKey:atItemIndex: | `v32@0:8@16Q24` | B | 0x13d85c | NULL | — | 除签名外 UNKNOWN |
| 169 | BluedTabBar | requestLiveTabItemConfig | `v16@0:8` | B | 0x13d90c | NULL | — | 除签名外 UNKNOWN |
| 170 | BluedTabBar | retainForKey:atItemIndex: | `v32@0:8@16Q24` | B | 0x13d7f8 | NULL | — | 除签名外 UNKNOWN |
| 171 | BluedTabBar | setBadgeValue:atItemIndex: | `v32@0:8Q16q24` | B | 0x13d29c | NULL | — | 除签名外 UNKNOWN |
| 172 | BluedTabBar | setCustomImage:atItemIndex: | `v32@0:8@16q24` | B | 0x13d734 | NULL | — | 除签名外 UNKNOWN |
| 173 | BluedTabBar | setEntryBadgeText:atItemIndex: | `v32@0:8@16q24` | B | 0x13d3e0 | NULL | — | 除签名外 UNKNOWN |
| 174 | BluedTabBar | setFocusBadgeValue:tItemIndex: | `v32@0:8@16q24` | B | 0x13d4e8 | NULL | — | 除签名外 UNKNOWN |
| 175 | BluedTabBar | setWaringHidden:atItemIndex: | `v28@0:8B16q20` | B | 0x13d5f0 | NULL | — | 除签名外 UNKNOWN |
| 176 | BluedTabBar | updateTabBarLiveItemWithConfig: | `v24@0:8@16` | B | 0x13d9a0 | NULL | — | 除签名外 UNKNOWN |
| 177 | CSJNativeAdsManager | loadAdDataWithCount: | `v24@0:8q16` | B | 0x13ec38 | NULL | — | 除签名外 UNKNOWN |
| 178 | CSJNativeAdsManager | loadAdDataWithCount:invokeByPublisher: | `v28@0:8q16B24` | B | 0x13ed34 | NULL | — | 除签名外 UNKNOWN |
| 179 | CSJNativeExpressAdManager | loadAdData | `v16@0:8` | B | 0x13ee38 | NULL | — | 除签名外 UNKNOWN |
| 180 | CSJNativeExpressAdManager | loadAdDataWithCount: | `v24@0:8q16` | B | 0x13ef1c | NULL | — | 除签名外 UNKNOWN |
| 181 | CSJNativeExpressAdManager | loadAdDataWithCount:invokeByPublisher: | `v28@0:8q16B24` | B | 0x13f018 | NULL | — | 除签名外 UNKNOWN |
| 182 | CSJSplashAd | loadAdData | `v16@0:8` | B | 0x13f11c | NULL | — | 除签名外 UNKNOWN |
| 183 | ChatKeyBoardModel | showGiftView | `v16@0:8` | B | 0x152790 | NULL | — | 除签名外 UNKNOWN |
| 184 | DynamicRepostModel | is_hide_distance | `i16@0:8` | B | 0x117bdc | NULL | — | 除签名外 UNKNOWN |
| 185 | GJPHPickerController | p_updateAlbumSelected: | `v24@0:8@16` | B | 0 | NULL | — | 除签名外 UNKNOWN |
| 186 | GMNativeAdsManager | loadAdDataWithCount: | `v24@0:8q16` | B | 0x13f200 | NULL | — | 除签名外 UNKNOWN |
| 187 | GMNativeAdsManager | loadAdDataWithMediaSlotConfigIDs:sign: | `v32@0:8@16q24` | B | 0x13f2fc | NULL | — | 除签名外 UNKNOWN |
| 188 | GMNativeExpressAdManager | loadAdDataWithCount: | `v24@0:8q16` | B | 0x13f3f8 | NULL | — | 除签名外 UNKNOWN |
| 189 | GMSplashAd | loadAdData | `v16@0:8` | B | 0x13f4f4 | NULL | — | 除签名外 UNKNOWN |
| 190 | GMSplashAd | loadAdDataWithMediaSlotConfigIDs:sign: | `v32@0:8@16q24` | B | 0x13f5d8 | NULL | — | 除签名外 UNKNOWN |
| 191 | GXWatchdog | checkConnectOrHeart | `v16@0:8` | B | 0x53424 | NULL | — | 除签名外 UNKNOWN |
| 192 | GtkDbStore | cleanExpireData | `v16@0:8` | B | 0x59f68 | NULL | — | 除签名外 UNKNOWN |
| 193 | GtkDbStore | cleanExpireDataInPaylodMsg: | `v24@0:8d16` | B | 0x5a040 | NULL | — | 除签名外 UNKNOWN |
| 194 | HPGrowingTextView | becomeFirstResponder | `B16@0:8` | B | 0xa0418 | NULL | — | 除签名外 UNKNOWN |
| 195 | HomeDataProvider | fromSourse | `@16@0:8` | B | 0xd802c | NULL | — | 除签名外 UNKNOWN |
| 196 | LiveVideoAnchor | is_hide_distance | `q16@0:8` | B | 0x117c38 | NULL | — | 除签名外 UNKNOWN |
| 197 | LivingUserCardUser | is_hide_distance | `i16@0:8` | B | 0x117c94 | NULL | — | 除签名外 UNKNOWN |
| 198 | LoginData | device_safe | `i16@0:8` | B | 0x153fa0 | NULL | — | 除签名外 UNKNOWN |
| 199 | LoginData | vbadge | `i16@0:8` | B | 0x1189f8 | NULL | — | 除签名外 UNKNOWN |
| 200 | MKUserLocation | coordinate | `UNKNOWN` | — | 0xb9d20 | NULL | — | 除签名外 UNKNOWN |
| 201 | NSFileManager | fileExistsAtPath: | `UNKNOWN` | — | 0x15a310 | NULL | — | 除签名外 UNKNOWN |
| 202 | NSFileManager | fileExistsAtPath:isDirectory: | `UNKNOWN` | — | 0x15a3e8 | NULL | — | 除签名外 UNKNOWN |
| 203 | NSFileManager | isExecutableFileAtPath: | `UNKNOWN` | — | 0x15a540 | NULL | — | 除签名外 UNKNOWN |
| 204 | NSFileManager | isReadableFileAtPath: | `UNKNOWN` | — | 0x15a4d0 | NULL | — | 除签名外 UNKNOWN |
| 205 | NSJSONSerialization | JSONObjectWithData:options:error: | `UNKNOWN` | — | 0x11d854 | NULL | — | 除签名外 UNKNOWN |
| 206 | NSMutableURLRequest | setURL: | `UNKNOWN` | — | 0x136578 | NULL | — | 除签名外 UNKNOWN |
| 207 | NSURLCache | removeAllCachedResponses | `UNKNOWN` | — | 0x5a62c | NULL | — | 除签名外 UNKNOWN |
| 208 | NSURLCache | removeCachedResponsesSinceDate: | `UNKNOWN` | — | 0x5a664 | NULL | — | 除签名外 UNKNOWN |
| 209 | NSURLSession | dataTaskWithRequest:completionHandler: | `UNKNOWN` | — | 0x136f88 | NULL | — | 除签名外 UNKNOWN |
| 210 | NetworkWatchdog | checkConnectOrHeart | `v16@0:8` | B | 0x53458 | NULL | — | 除签名外 UNKNOWN |
| 211 | NewKeyBoard | p_configBtnStatus: | `v20@0:8B16` | B | 0x11cb20 | NULL | — | 除签名外 UNKNOWN |
| 212 | NewKeyBoard | p_showKeyboardStateRecentPhoto | `v16@0:8` | B | 0x53a48 | NULL | — | 除签名外 UNKNOWN |
| 213 | NewKeyBoard | setGiftButton: | `v24@0:8@16` | B | 0x1526b4 | NULL | — | 除签名外 UNKNOWN |
| 214 | NewKeyBoard | sinaFaceBoardPressed: | `v24@0:8@16` | B | 0x11cb4c | NULL | — | 除签名外 UNKNOWN |
| 215 | NewKeyBoardPhotoView | actionDes: | `v24@0:8@16` | B | 0x5387c | NULL | — | 除签名外 UNKNOWN |
| 216 | NewKeyBoardPhotoView | p_systemPhotoVertify: | `v24@0:8@16` | B | 0x76e78 | NULL | — | 除签名外 UNKNOWN |
| 217 | NewKeyBoardPhotoView | p_vertifyItem | `v16@0:8` | B | 0x76dd8 | NULL | — | 除签名外 UNKNOWN |
| 218 | NewKeyBoardPhotoView | resetLoadData | `v16@0:8` | B | 0x53850 | NULL | — | 除签名外 UNKNOWN |
| 219 | PrivateChatViewController | p_ifShowMatchEmojiView | `v16@0:8` | B | 0x14c848 | NULL | — | 除签名外 UNKNOWN |
| 220 | PrivateChatViewController | tableView:cellForRowAtIndexPath: | `@32@0:8@16@24` | B | 0x14c754 | NULL | — | 除签名外 UNKNOWN |
| 221 | SDWebImageManager | loadImageWithURL:options:context:progress:completed: | `@56@0:8@16Q24@32@?40@?48` | B | 0xd88c0 | NULL | — | 除签名外 UNKNOWN |
| 222 | SDWebImageManager | loadImageWithURL:options:progress:completed: | `@48@0:8@16Q24@?32@?40` | B | 0xd8a08 | NULL | — | 除签名外 UNKNOWN |
| 223 | SVProgressHUD | showErrorWithStatus: | `UNKNOWN` | — | 0x11d38c | NULL | — | 除签名外 UNKNOWN |
| 224 | SVProgressHUD | showImage:status: | `UNKNOWN` | — | 0x11d710 | NULL | — | 除签名外 UNKNOWN |
| 225 | SVProgressHUD | showInfoWithStatus: | `UNKNOWN` | — | 0x11d134 | NULL | — | 除签名外 UNKNOWN |
| 226 | SVProgressHUD | showNetwork02WithStatus: | `UNKNOWN` | — | 0x11d5e4 | NULL | — | 除签名外 UNKNOWN |
| 227 | SVProgressHUD | showNetworkWithStatus: | `UNKNOWN` | — | 0x11d4b8 | NULL | — | 除签名外 UNKNOWN |
| 228 | SVProgressHUD | showSuccessWithStatus: | `UNKNOWN` | — | 0x11d260 | NULL | — | 除签名外 UNKNOWN |
| 229 | SVProgressHUD | showWithStatus: | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 230 | SceneDelegate | scene:willConnectToSession:options: | `v40@0:8@16@24@32` | B | 0x7917c | NULL | — | 除签名外 UNKNOWN |
| 231 | SceneDelegate | sceneDidBecomeActive: | `v24@0:8@16` | B | 0x791b8 | NULL | — | 除签名外 UNKNOWN |
| 232 | SearchUsersData | distance | `d16@0:8` | B | 0x116f4c | NULL | — | 除签名外 UNKNOWN |
| 233 | SearchUsersData | is_hide_distance | `i16@0:8` | B | 0x116ea8 | NULL | — | 除签名外 UNKNOWN |
| 234 | SearchUsersData | is_hide_last_operate | `i16@0:8` | B | 0x116f04 | NULL | — | 除签名外 UNKNOWN |
| 235 | SearchUsersData | last_operate | `i16@0:8` | B | 0x117040 | NULL | — | 除签名外 UNKNOWN |
| 236 | TXVodLicenseCheckManager | checkValid: | `B20@0:8i16` | B | 0x11cc7c | NULL | — | 除签名外 UNKNOWN |
| 237 | TXVodLicenseCheckManager | checkValidForPlayerMonet | `B16@0:8` | B | 0x11cd24 | NULL | — | 除签名外 UNKNOWN |
| 238 | UICollectionViewCell | layoutSubviews | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 239 | UITabBarController | setViewControllers:animated: | `UNKNOWN` | — | 0x13c7c4 | NULL | — | 除签名外 UNKNOWN |
| 240 | UITableView | layoutSubviews | `UNKNOWN` | — | 0x117528 | NULL | — | 除签名外 UNKNOWN |
| 241 | UITableView | setDataSource: | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 242 | UITableView | setDelegate: | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 243 | UITableViewCell | contentView | `UNKNOWN` | — | 0x56458 | NULL | — | 除签名外 UNKNOWN |
| 244 | UITableViewCell | layoutSubviews | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 245 | UIViewController | addChildViewController: | `UNKNOWN` | — | 0xbca08 | NULL | — | 除签名外 UNKNOWN |
| 246 | UIViewController | presentViewController:animated:completion: | `UNKNOWN` | — | 0xbc884 | NULL | — | 除签名外 UNKNOWN |
| 247 | UIViewController | viewDidAppear: | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 248 | UIWindow | makeKeyAndVisible | `UNKNOWN` | — | 0 | NULL | — | 除签名外 UNKNOWN |
| 249 | UserAlbum | audit_status | `i16@0:8` | B | 0x119fb8 | NULL | — | 除签名外 UNKNOWN |
| 250 | UserAlbum | isBlank | `B16@0:8` | B | 0x11a0dc | NULL | — | 除签名外 UNKNOWN |
| 251 | UserAlbum | setAudit_status: | `v20@0:8i16` | B | 0x11a04c | NULL | — | 除签名外 UNKNOWN |
| 252 | UserAvatar | audit_status | `i16@0:8` | B | 0x11a170 | NULL | — | 除签名外 UNKNOWN |
| 253 | UserAvatar | setAudit_status: | `v20@0:8i16` | B | 0x11a204 | NULL | — | 除签名外 UNKNOWN |
| 254 | UserSetting | is_global_view_secretly | `Q16@0:8` | B | 0x1171c0 | NULL | — | 除签名外 UNKNOWN |
| 255 | UserSetting | is_prohibit_chat_screenshot | `i16@0:8` | B | 0x11c354 | NULL | — | 除签名外 UNKNOWN |
| 256 | UserSetting | is_traceless_access | `i16@0:8` | B | 0x11711c | NULL | — | 除签名外 UNKNOWN |
| 257 | UserSettingModel | is_traceless_access | `i16@0:8` | B | 0x117484 | NULL | — | 除签名外 UNKNOWN |
| 258 | ZOAUHandler | loginPre:type:apiKey:RL: | `v44@0:8d16i24@28@?36` | B | 0x157d84 | NULL | — | 除签名外 UNKNOWN |
| 259 | ZOAUHandler | loginPre:type:apiKey:RL:ifDebug: | `UNKNOWN` | — | 0x157b0c | NULL | — | 除签名外 UNKNOWN |
| 260 | ZOAUHandler | loginPre:ua:type:apiKey:RL:ifDebug:ifGM: | `v60@0:8d16@24i32@36@?44B52B56` | B | 0x157810 | NULL | — | 除签名外 UNKNOWN |

---

## 3. Purify 11 条 origImp=0 逐条核验（E-C02）

枚举方式：完整登记表逐行枚举（`kHushPurifyHooks[]` 260 行），`, 0 },` 仅作辅助（结果一致）。

| # | 宿主类 | 方法 | types | 静态对应（原版 dylib） | 运行时可调用 | 结论 |
|---|---|---|---|---|---|---|
| 1 | BDMsgSessionDeletedTipView | showIfNeed | `v16@0:8` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 2 | BDProgressHUD | showWithStatus: | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 3 | BDTabBarItem | layoutSubviews | `v16@0:8` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 4 | GJPHPickerController | p_updateAlbumSelected: | `v24@0:8@16` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 5 | SVProgressHUD | showWithStatus: | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 6 | UICollectionViewCell | layoutSubviews | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 7 | UITableView | setDataSource: | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 8 | UITableView | setDelegate: | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 9 | UITableViewCell | layoutSubviews | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 10 | UIViewController | viewDidAppear: | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |
| 11 | UIWindow | makeKeyAndVisible | `UNKNOWN` | UNKNOWN（宿主方法不在插件 dylib 内，反编译对应关系未取得） | 未进行运行时核验 | **BLOCKED_ORIG_UNKNOWN** |

- 解阻标准：须同时有静态对应 + 运行时可调用证据（IMP 存在、地址有效、types 与调用约定匹配、生命周期条件）；本轮只读环境**未进行运行时核验**，11 条全部保持 BLOCKED，不进入接线。
- `BDGlobalConfig is_open_pic_ban_save`（:49，origImp 0x11bd50）属 260 条之一，replacement NULL；与 watermark 闸门同一入口无证据 → UNKNOWN，不合并（C1 §3.2 沿用）。

---

## 4. purify_master gating（E-C05）

### 4.1 23 项清单对应

- 原版副标题原文仅写「只开关本大类的净化细项（23 项；独立项不受控）」，**未逐项列出 23 项名称**（docs 转录无清单）。
- 因此 23 项 → 36 key 的逐项映射**无法建立**；粗算 24 与 23 的差 1 亦无法定位。记录差数：**23 vs 24 未解决（UNKNOWN）**，不猜补、不改写原文。

### 4.2 三选一

- 实际改子项 / 仅 UI / 仅 gate：**UNKNOWN**（无运行时拨动证据）。

### 4.3 两方案并列（不选择、不形成接线指令）

| 方案 | 做法 | 利 | 弊 | 所需原版证据 | 待决问题 |
|---|---|---|---|---|---|
| A | 每个子项消费者读子项 key 时同时读 `purify_master`（总开关短路） | 与「总开关控制子项」语义直观一致 | 260 条 hook 每条都要加读，重复、易漏；独立项边界难保证 | 原版运行时：拨 master 看子项实际行为（gate/UI） | 是否所有子项受控？独立项哪些？ |
| B | 在 `HushConfig isEnabled:` 层面对 master 做短路 | 改一处覆盖全部 | 影响所有 key 读取路径，风险大；与 `hush_explicit_` 语义交互未定 | 原版 dylib 中 master 读点与 isEnabled 实现关系 | 短路粒度（哪些 key 组）？会不会误伤非 purify key？ |

- **本轮不选方案**；实施轮须另行取得 GPT 明确裁决；裁决前 master 与子项关系保持 UNKNOWN，不得默认。

---

## 5. 安装器恢复条件只读验证

1. `HushInstallPurify`（Modules/HushPurify.m:276–288）为**计数循环**：`(void)cls; (void)sel; pending++`，**未调用 `HushPatch hookClass`** → 即使恢复安装器，260 条 hook 也不会被实际安装（DIRECT）。
2. entry 日志就绪：260 条均无 replacement → **0/260 就绪**；恢复前须先写 replacement 并首行补入口日志（铁规则 2）。
3. 禁用原因：`Tweak.x:45` 注释「临时禁用，二分定位」；源码不在 Git，历史快照（38/48/AB）均已被注释 → 起点早于 38，原因 **UNKNOWN**，不推测。
4. 恢复前置条件：①一次只启用一个模块安装器；②先补 replacement + entry 日志；③恢复后首验=entry 日志出现（测日志不测功能）；④记录入口日志/初始化/回归，无回归再下一个；⑤一次全开不准；⑥失败只停该模块；⑦顺序 Gallery 首位、Purify 第 2 位。
5. 本轮未恢复、未改 Tweak.x、未编译（DIRECT）。

---

## 6. 边界与冻结确认

- 只读设计：未写 replacement、未恢复安装器、未改 Tweak.x、未改代码、未编译、未产包。
- R1 冻结未动（mapping、108 闭合、switch_image_save_menu OPEN）；AntiRecall 三文件零改动；未绕授权门禁；未碰 License；未改产品面板代码；未新增 hook。
- 61 条 origImp=0 仍逐条 BLOCKED_ORIG_UNKNOWN；Purify 11 条未解阻，未进入接线。
- 状态差分保留未闭合：-54 逐项 UNKNOWN；master 三选一 UNKNOWN。

---

## 7. 实施轮未闭合项清单

1. -54 Purify 36 项逐项实际状态（需设备侧只读导出或净化子面板截图）——状态差分未闭合。
2. purify_master 三选一与 23 项清单逐项映射（清单原文缺失，差 1 未定位）。
3. 260 条 NULL replacement 的行为契约（ON 行为、OFF 透传、orig 缺失处理、线程/生命周期）——全部 UNKNOWN，须原版反编译/运行时证据。
4. 55 条 types 缺失（UIKit/系统类不在宿主二进制元数据内；`objc_meta.txt` 沙盒不存在）。
5. 11 条 origImp=0 的运行时 IMP 核验（本轮未做）。
6. 安装器实现缺失（仅计数循环，未调 `HushPatch hookClass`）。
7. Gallery 与 Purify 的保存闸门归属（watermark）仍 UNKNOWN，不在本轮裁定。
