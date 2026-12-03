# 02 九组子面板内容、行类型（强制双列）与顺序（task_id=048 / task_revision=048-S）

> 行类型：SwitchRow(开关) / ActionRow(操作) / SelectorRow(选择器/数值) / InfoRow(信息) / SectionHeader(段标题) / NavigationRow(入口)。
> 强制四列：原版行类型（docs 证据）/ 工程当前行类型（当前实现，已证实全为开关）/ 目标复刻行类型（须有原版证据）/ 实现差距。
> 工程当前事实（已证实）：HushSettingsPanel `cellForRow` 一律 `showSwitch:YES`，`didSelectRow` 空 → 所有行当前都是可拨动开关、无操作/选择器/子面板；功能侧多数 Module replacement=NULL 未实现。

## 组1 净化中心（36 开关，分 4 段）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【广告位】净化总开关|SwitchRow|SwitchRow|SwitchRow|—（工程 purify_master 已中文已解析）|
| 开屏广告与启动图/动态流广告/身边列表广告/来访页广告/全局横幅/身边页悬浮层/地图找人引导弹窗/我的页广告/动画广告位 |SwitchRow×9|SwitchRow×9|SwitchRow×9|工程净化组前20已中文；功能消费者 HushPurify 存在否需核|
|【界面元素】安全提示条/推广红点提示/模糊标签/会话列表通话入口/会话顶部卡片/敏感内容优化/隐藏呼唤界面/隐藏紫色卡片/欢迎奖励弹窗/详情页关注卡片/聊天大表情静止/移除大表情发送栏/敏感照片免提醒/擦肩而过提示 |SwitchRow×14|SwitchRow×14|SwitchRow×14|净化组部分为 TODO(key名);功能待核|
|【入口与Tab】直播/服务入口/隐藏发现Tab/隐藏直播Tab/隐藏直播内容/我的页整体净化/我的页VIP版块/设置页精简 |SwitchRow×7|SwitchRow×7|SwitchRow×7|部分 TODO(purify_live_entry 等)|
|【网络拦截】拦截语音房请求/拦截直播请求/拦截呼叫请求/拦截事件上报/拦截广告SDK加载 |SwitchRow×5|SwitchRow×5|SwitchRow×5|—|

## 组2 聊天增强（16 开关 + 2 数值 + 2 历史转换操作 + 3 备份操作 = 23 行）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【消息处理】消息防撤回/消息补拉/发送卡住自愈/去除截屏限制/关闭对话爱心/闪照转照片/闪文转普通消息/闪照免广告/显示具体时间 |SwitchRow×9|SwitchRow|SwitchRow|工程已填中文(4B)；功能消费者 HushAntiRecall/HushPurify 部分|
| 历史闪照转照片 / 历史闪文转普通消息 |ActionRow「转换」×2|SwitchRow(误)|ActionRow|缺操作回调/转换逻辑|
|【已读与痕迹】悄悄查看/悄悄看全部 |SwitchRow×2|SwitchRow|SwitchRow|已填(read_receipt/secret_view_all)|
|【发送增强】快捷短语/自动选中最近照片/自动勾选闪照/后悔药/后悔药·自动撤回 |SwitchRow×5|SwitchRow|SwitchRow|部分已填(quick_phrase/auto_select_photo/regret_auto)|
| 自动选图数量 |SelectorRow「数值 1 张」|SwitchRow(误)|SelectorRow|缺数值选择器|
| 已读后延迟秒数 |SelectorRow「数值 设置」|SwitchRow(误)|SelectorRow|缺数值选择器;regret_auto_read_delay 已填为标题但需选择器|
|【记录备份】备份聊天记录 / 还原聊天记录 / 管理备份 |ActionRow「备份/还原/查看」×3|SwitchRow(误)|ActionRow|缺备份操作入口;HushBackup 存在否需核|

## 组3 隐私与特权（26 开关 + 操作/信息行）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【资料透视】显示对方属性/身边列表显示个性签名/伪装客户端版本/身边列表显示隐私相册/身边页默认距离/距离时间保密解锁/关注粉丝数解锁/聊天页资料行/聊天页相册+备注/相册数量标记 |SwitchRow×10|SwitchRow|SwitchRow|部分候选/已填;version_spoof与spoof_lite冲突冻结|
|【我的隐私】相册授权快捷菜单 |SwitchRow|SwitchRow|SwitchRow|已填(album_grant)|
|【限制解放】解锁隐私相册/去水印存图/本地VIP/拉黑访问解锁/真实认证/换照限制解锁/免交换直看/跳过License/解锁查看所有访客记录 + 卡片样式(一屏一人) |SwitchRow×10|SwitchRow|SwitchRow|部分已填;去水印存图与watermark/image_save_menu争用|
| 编辑默认评价词 |ActionRow「编辑」|SwitchRow(误)|ActionRow|缺编辑弹窗|
| 已激活 |InfoRow「查看」|SwitchRow(误)|InfoRow|缺信息行/激活详情|
|【账号标记】注销用户标记/风险用户标记/聊天状态标记/卡片资料情报/别想玩消失 |SwitchRow×5|SwitchRow|SwitchRow|部分已填(risk_user_block/card_intel/vanished);deleted_mark候选|
| 查看风险用户名单 / 查看已注销用户 |ActionRow「打开」×2|SwitchRow(误)|ActionRow|缺名单页/跳转|

## 组4 定位与追踪（7 开关 + 选址面板内 2 开关 + 操作/信息）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【虚拟定位】虚拟定位 |**SelectorRow/入口**（点=开关,长按弹选址面板）|SwitchRow|SelectorRow(开关+长按选址)|缺选址面板/长按入口;功能未实现(HushLocation replacement=NULL)|
| 真实位置混淆 |SwitchRow|SwitchRow|SwitchRow|real_location_mask 候选;功能未实现|
|【追踪】位置追踪/物理追踪/快速定位/fold精确坐标(试验) |SwitchRow×4|SwitchRow|SwitchRow|track/physical_track 已填;track_instant 候选;功能未实现(HushLocation)|
|【地图】地图找人头像清晰 |SwitchRow|SwitchRow|SwitchRow|map_avatar_clear 已填为清理?语义需核;功能未实现|
| 地图找人头像缓存清理 |ActionRow「清理」|SwitchRow(误)|ActionRow|缺清理回调|
|【授权】已激活 |InfoRow「查看」|SwitchRow(误)|InfoRow|缺信息行|
| 选址面板内：位置模拟 / 海拔模拟 |SwitchRow×2(面板内)|SwitchRow(平铺)|SwitchRow(面板内)|缺选址面板容器;功能未实现|

## 组5 自动化与筛选（5 开关 + 操作）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【批量访问】寻找目标 |SwitchRow(仅入口,点开始才批量)|SwitchRow|SwitchRow (+Action "开始")|auto_visit 候选;缺批量执行入口|
| 寻找目标设置 / 跳过名单管理 / 跳过显示方式 |ActionRow「设置/管理/切换」×3|SwitchRow(误)|ActionRow|缺设置/管理页|
| 跳过名单 |SwitchRow|SwitchRow|SwitchRow|skip_list 已填|
|【列表筛选】翻牌子 / 在线列表按距离排序 |SwitchRow×2|SwitchRow|SwitchRow|已填(fanpai/online_distance_sort)|
| 筛选规则设置 |ActionRow「设置」|SwitchRow(误)|ActionRow|缺规则页|
|【访客分析】抓特务 |SwitchRow|SwitchRow|SwitchRow|已填(spy_detect)|
| 可疑名单 |ActionRow「查看」|SwitchRow(误)|ActionRow|缺可疑名单页|

## 组6 视奸与访问（4 开关 + 操作）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【视奸】视奸模式 / 资料页头像长按 |SwitchRow×2|SwitchRow|SwitchRow|已填(stalk/avatar_long_press)|
| 昵称颜色 / 视奸列表 / 导出视奸数据 / 导入视奸数据 |ActionRow「选择/打开/导出/导入」×4|SwitchRow(误)|ActionRow|缺名单页/染色/导入导出;stalk_name_color 候选|
|【访问记录】非会员也能删访问记录 / 看过划线 |SwitchRow×2|SwitchRow|SwitchRow|已填(visit_clear/viewed_strike)|

## 组7 照片与相册（5 开关 + 操作）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【保存与归档】普通照片入库 / 展览馆入口 / 聊天页照片墙球 |SwitchRow×3|SwitchRow|SwitchRow|chat_gallery_ball 已填;展览馆入口=chat_gallery 候选|
| 归并末归属照片 / 导出相册 / 导入相册 / 管理相册备份 |ActionRow「执行/导出/导入/管理」×4|SwitchRow(误)|ActionRow|缺相册管理/HushGallery 需核|
|【Eric】自动导入 Eric 大佬插件的闪照 |SwitchRow|SwitchRow|SwitchRow|已填(legacy_auto_import)|
| 导入 / 清理 Eric 闪照 |ActionRow×2|SwitchRow(误)|ActionRow|缺导入/清理回调|
|【发布】发布时核对已选张数 |SwitchRow|SwitchRow|SwitchRow|—|

## 组8 入口与手势（3 开关 + 操作）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
| 悬浮球入口 |SwitchRow|SwitchRow(工程 float_ball 已填)|SwitchRow|—|
| 悬浮球样式 |ActionRow「选择」|SwitchRow(误)|ActionRow|ball_icon 候选;缺样式选择|
| 长按底栏「身边」 / 长按「我的」跳黑名单 |SwitchRow×2|SwitchRow|SwitchRow|longpress_nearby 候选;HushTabLongPressSettings 存在|
| 长按动作 |ActionRow「选择」|SwitchRow(误)|ActionRow|缺动作选择器|

## 组9 风控与设备（7 开关 + 操作）
| 段/项 | 原版行类型 | 工程当前 | 目标 | 差距 |
|---|---|---|---|---|
|【设备指纹】伪装设备指纹/设备码返回空值/拦截设备指纹上传/拦截设备指纹上报出口 |SwitchRow×4|SwitchRow|SwitchRow|已填(device_fake/device_empty/block_device_upload/device_intercept)|
|【检测绕过】越狱检测绕过 / 风险设备登录 |SwitchRow×2|SwitchRow|SwitchRow|已填(bypass_jailbreak/risk_login_bypass)|
| 设备检测 |ActionRow「检测」(弹附加面板)|SwitchRow(误)|ActionRow|缺设备检测面板|
|【诊断】关闭崩溃上报 |SwitchRow|SwitchRow|SwitchRow|已填(bugly_off)|
| 日志等级 / 查看运行日志 |ActionRow「调整/查看」×2|SwitchRow(误)|ActionRow|debug_log 候选;缺日志面板|

## 汇总
- 原版行类型分布（部分证实，来自 docs「开关/操作「」/数值「」/信息「」」标注）：**SwitchRow ≈109**、**ActionRow ≈20**、**SelectorRow ≈2**（自动选图数量、已读后延迟秒数；另选址面板 2 开关）、**InfoRow 2**（已激活×2）、**SectionHeader 若干**。
- 工程当前：上述**全部渲染为 SwitchRow**（已证实，`cellForRow showSwitch:YES`、`didSelectRow` 空）。
- 核心差距：ActionRow/SelectorRow/InfoRow **全部被误当开关**，缺操作回调、选择器、信息行、子页面；且大量功能消费者未实现（HushLocation replacement=NULL 等）。**原版可见类型有 docs 证据；不可见的点击行为（如具体弹窗内容）标未证实。**
