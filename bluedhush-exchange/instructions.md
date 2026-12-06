# 任务 060 — v1 悬浮球入口 + 水晶球面板 + 12 开关接线（新搭建）

- task_id: 060 · task_revision: 060-FLOATING-ENTRY · 类型：实现 + 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：旧逆向已暂停封存；新搭建在仓库 TuTu10750/Ai-TuTu、项目目录 projects/bluedhush/ 下进行。本轮给已编通的 v1 补入口与面板；用户已在真机上验证 v1 的 12 组功能生效，只缺入口与悬浮球。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 ARCHIVE-SANDBOX-01 的先例）。
- 方法变更（用户 2026-12-06 16:46 指定）：父侧的 GitHub 接口权限受限（批量推 403、写不了 workflow 文件），改回老方法——父侧出方案推 TanTa，Minis 在沙盒里实现并编译；编译走沙盒，不走 Actions。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，内存/磁盘有限，禁止 -j2 及以上）。
2. Ai-TuTu 可读（`TuTu10750/Ai-TuTu`，分支 main）；可推送（git + PAT）。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/` HEAD 8214ac57（6 个工程文件）+ workflow cbf90b77；`Tweak.xm` = fkj 起步源码移植（705 行），12 组 hook 全部无条件生效，无开关、无入口、无面板。首次 Actions 编译已成功（run #1，1 分 23 秒，beta success）——本轮编译走沙盒，不走 Actions。
4. 面板设计稿已在 Ai-TuTu：`projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做

### 1.1 开关存储（新文件，不要把所有东西都塞进 Tweak.xm）

- 新增设置模块（建议 `BHSettings.h` / `BHSettings.m`，放 `projects/bluedhush/` 下，Makefile 里加进编译文件列表）。
- `NSUserDefaults standardUserDefaults`，key 前缀 `BHSwitch_`，12 个开关，首次启动 `registerDefaults` 全部登记为 YES（默认全开，与 v1 行为一致）。
- 12 个 key（与设计稿 12 行一一对应）：
  - 消息：`BHSwitch_msg_recall`（防撤回 · 闪照转正常，1 个开关管 2 个分支）、`BHSwitch_msg_label`（消息小标签）
  - 去广：`BHSwitch_no_splash`（去开屏广告）、`BHSwitch_no_nearby_ad`（去身边广告）、`BHSwitch_no_dating_banner`（去交友横幅）、`BHSwitch_no_carousel`（去轮播广告）、`BHSwitch_no_nearby_list_ad`（身边列表去广告）、`BHSwitch_no_visitor_ad`（访客广告过滤）、`BHSwitch_clean_tabbar`（底栏净化）
  - 特权：`BHSwitch_local_svip`（本地 SVIP）、`BHSwitch_privilege_all`（特权全开）
  - 相册：`BHSwitch_album_save`（相册保存解锁）
- 对外只暴露两个函数：读开关（`BOOL BHSwitchEnabled(NSString *key)`）和写开关（`void BHSetSwitch(NSString *key, BOOL on)`），其余一律内部。

### 1.2 Hook 接线（开关门控，只加门控，不改替换逻辑）

- 每个 hook 方法顶部先读对应开关；OFF → 走 `%orig`（恢复宿主原行为）；ON → 保持现有 fkj 行为不变。
- 对照表（开关 → hook 方法 → Tweak.xm 行号，行号以基线版为准，执行时先核对）：
  - `BHSwitch_msg_recall` → `GJIMSessionService -p_handlePushPackage:`（L104）：type=55 分支（防撤回）与 type=24 分支（闪照转正常）共用这一个开关；执行时先核对这两个分支确实都在该方法内。
  - `BHSwitch_msg_label` → `UITableViewCell -contentView`（L181）：tag 1069 的撤回/闪照标签。
  - `BHSwitch_no_splash` → `AppDelegateModel -showSplashAd:`（L266）+ `BDIndexPageCoversManager -showSplashAd:`（L284）。
  - `BHSwitch_no_nearby_ad` → `BDNearbyDataAdapter -insertBigMapAndOperationWithModel:`（L301）+ `-setAdmsArray:`（L310）+ `-setOriginUserAdsArray:`（L315）。
  - `BHSwitch_no_dating_banner` → `_TtC5Blued22BDDatingListHeaderView -setBannerContainerView:`（L328）+ `-setBannerContainerViewHeightCons:`（L336）。
  - `BHSwitch_no_carousel` → `_TtC5Blued24BDAdPicturesCarouselView -setAdDataArray:`（L352）。
  - `BHSwitch_no_nearby_list_ad` → `BDNearbyMakeFriendsSubPageManager -p_constructWithModel:`（L398）+ `-insertNewUerListWithModel:`（L403）。
  - `BHSwitch_no_visitor_ad` → `RecentlyVisitorViewController -p_processWithNewVisitors:`（L565）+ `-refreshVisitor`（L570）+ `-loadMoreVisitor`（L575）。
  - `BHSwitch_clean_tabbar` → `BDTabBarConfig +titles/+normalImages/+selectedImages`（L598/602/606）+ `UITabBarController -setViewControllers:animated:`（L615）+ `BluedTabBar -p_showFindBubble/-p_showLiveBubbble/-setBadgeValue:atItemIndex:`（L651 起）。
  - `BHSwitch_local_svip` → `LoginData -vip_grade/-is_vip_annual/-vip_exp_lvl/-expire_type`（L435–447）+ `BDGlobalConfig -vip_type`（L456）。
  - `BHSwitch_privilege_all` → `BDPrivilegeService +isHavingThePrivilege:`（L477）。
  - `BHSwitch_album_save` → `BDGlobalConfig -is_open_pic_ban_save`（L509）+ `BDPhotoBrowserBasicCell -album_ban_save/-feed_pic_ban_save`（L518/523）。
- 纪律：不改任何 hook 的目标方法签名与替换逻辑本身；只加门控。getter 类 hook（返回值的，如 vip_grade）OFF 时必须 `%orig`，不得返回 fkj 的硬编码值。

### 1.3 悬浮球入口（用户已定：小球一直浮在界面上）

- `%ctor` 里主队列延时约 1.5s 后挂入口球（Tweak.xm 末尾有一段注释掉的 `%ctor`，里面有取 keyWindow 的现成写法可参考；iOS 13+ 走 `connectedScenes` 取前台 `UIWindowScene` 的 keyWindow，拿不到再退回 `keyWindow`）。
- 入口球：56pt 圆形，独立 overlay `UIWindow`（`windowLevel` 高于正常 UI，如 `UIWindowLevelAlert + 1`），保证 Blued 各主页面（身边/消息/我的）都可见，不被导航栏与 Tab 栏盖住；球本身不拦截除自身外的触摸。
- 外观：液态玻璃质感（`UIVisualEffectView` 系统磨砂；iOS 26+ 有 `UIGlassEffect` 则用，无则降级普通磨砂）；黑白玻璃 + 黄色点缀；图标用描边线稿（线条漫画风），不用实心色块，不给球加彩色。
- 可拖动（`UIPanGestureRecognizer`），松手停在原地；位置持久化到 `NSUserDefaults`，下次启动恢复。
- 点一下球 → 打开面板（§1.4）。球常驻，不提供隐藏入口（用户要的就是一直浮着）。

### 1.4 水晶球面板（以设计稿为准，Web 动效翻译为 UIKit 实现）

- 全屏透明遮罩（点空白处关闭面板），中间一个圆形水晶球区域（直径约 340pt，透明背景，玻璃质感 + 左上高光 + 底部内阴影）。
- 球内 4 颗分类球（56pt）缓慢随机漂移（约 20–28pt/s），碰到圆边界反弹，互相轻推不重叠；分类：消息 / 去广 / 特权 / 相册（线条图标 + 两字名，打开的球变黄）。
- 点分类球 → 以该球为中心展开一个 280pt 的圆形功能面板：中间是放大的分类球（64pt，黄色），功能以 48pt 小圆圈围成一圈（半径 100pt），逐个弹出；每个功能 = 外圈 + 内点两层；已开时内点变黄顶满外圈、外圈顶一下（放大 1.22 再落回 1.06）。
- 圆圈下面挂一条小横条：分类全名 + `n/m 已开` + 全开/全关 + ✕。
- 点圆圈空白处、中间分类球、✕ 或遮罩空白处 → 关闭：面板 140ms 缩回球里，球被弹开（随机方向 0–360°，随机力度 0.2–1，速度 184–520pt/s，带果冻回弹，撞到水晶球壁弹回）。
- 动效实现：`CADisplayLink` 或 `UIViewPropertyAnimator`，行为与设计稿一致即可，不必逐帧复刻 Web 的 rAF 物理；帧率优先（球与面板不叠多层毛玻璃，blur 能省则省）。
- 点功能圈 → 切换对应开关（写 `NSUserDefaults`），立即生效（下次进对应页面即按新状态走；不要求不重启 App 就热切换每个 hook，已生效的页面行为以开关门控为准）。

### 1.5 编译

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu（源码仓库只放文本）。

### 1.6 交付

- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: floating-ball entry + crystal panel + 12 switches`）。Makefile、control、plist 如无变化不用动。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-060-floating-entry.md`。

## 2. 验收

1. 12 个开关逐个核对门控点：OFF → `%orig`；ON → fkj 行为（静态核对逐项列出；真机由 Arue 测）。
2. 悬浮球在 Blued 各主页面可见、可拖、点开面板；面板 4 球漂移、展开/收起、功能圈开关状态正确；开关写盘后重启 App 仍在。
3. 三件套在 builds/，SHA 与结果文件一致；源码已推回 Ai-TuTu，提交可查。
4. 未改动 fkj hook 的目标方法签名与替换逻辑本身（只加门控）；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
5. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-060-floating-entry.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 实现清单（新增/改动文件 + 每文件 SHA-256 前 12 位 + 关键实现点：入口球挂载方式、面板结构、开关 key 清单）。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因）。
- §3 未闭合项（如有：未实现的动效细节、编译警告、需真机验证的项）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的事；不改沙盒源码之外的东西；不编译、不产包之外的事不做；不做真机测试（真机由 Arue 测）。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
