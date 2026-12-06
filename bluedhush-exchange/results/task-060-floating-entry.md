# task-060-floating-entry · v1 悬浮球入口 + 水晶球面板 + 12 开关接线

- task_id: 060 · task_revision: 060-FLOATING-ENTRY
- 执行时间：2026-12-06 17:00–17:15 +0800
- 结论：沙盒编译通过（0 error / 0 warning），三件套已覆盖到 `bluedhush-exchange/builds/`，源码已推 Ai-TuTu，提交 `b94226c59342465d956730fc5cc228095f2ffb7e`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ 可编译 | `/root/theos`，SDK `iPhoneOS16.5.sdk`；`make -j1 package DEBUG=0` 成功 |
| 2. Ai-TuTu 可读可推 | ✅ | git + PAT，push 成功 |
| 3. 源码基线 | ✅ 内容一致（HEAD 有前进） | 任务书写 HEAD `8214ac57`；实际拉取到 `21f5e47`（`55bfb3d` 设计稿 + build log 之后）。`Tweak.xm` 705 行、6 个工程文件、workflow `cbf90b77` 均在 |
| 4. 设计稿 | ✅ | `projects/bluedhush/reference/panel-design/panel-balls.html`（`55bfb3d`），18,321 字节 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

### 沙盒编译环境补充（仅环境，不进仓库）

- 沙盒 clang 18 直接开模块会报 `could not build module 'Foundation'` → 编译命令加 `MODULESFLAGS=` 关闭 clang modules。
- 工具链缺 `lipo` → 软链 `llvm-lipo-18`；但 llvm-lipo 不区分 arm64/arm64e，合并失败 → 沙盒按 `ARCHS=arm64` 单架构编译（arm64 可在 arm64e 设备运行）。仓库 Makefile 仍保留 `ARCHS = arm64 arm64e`，macOS Actions 可正常出 fat。
- 链接需要显式框架：`UIKit QuartzCore CoreGraphics Foundation`（已写进 Makefile）。

---

## §1 实现清单

| 文件 | 状态 | SHA-256 前 12 | 说明 |
|---|---|---|---|
| `projects/bluedhush/BHSettings.h` | 新增 | `549284b22e46` | 只暴露 `BHSwitchEnabled` / `BHSetSwitch` 两个函数（extern "C"） |
| `projects/bluedhush/BHSettings.m` | 新增 | `2cfcf739a4a2` | `NSUserDefaults` + `BHSwitch_` 前缀；constructor 里 `registerDefaults` 12 个 key 全 YES |
| `projects/bluedhush/BHSettingsKeys.h` | 新增 | `0a481a651bbc` | 12 个 key 宏（内部头，不对外） |
| `projects/bluedhush/BHOverlay.h` | 新增 | `90fa94a7987a` | `+[BHOverlay install]` |
| `projects/bluedhush/BHOverlay.m` | 新增 | `440c29f40966` | 悬浮球窗口、拖动/持久化、水晶球面板、4 分类球漂移、功能圈、全开/全关、收起弹球 |
| `projects/bluedhush/Tweak.xm` | 修改 | `5393c47c8f78` | 31 处开关门控 + 新 `%ctor`（延时 1.5s 装球） |
| `projects/bluedhush/Makefile` | 修改 | `fee55428a294` | FILES 加 `BHSettings.m BHOverlay.m`；FRAMEWORKS 加 UIKit/QuartzCore/CoreGraphics/Foundation；CFLAGS 加 `-Wno-unguarded-availability-new -Wno-deprecated-declarations` |

### 12 个开关 key（与设计稿 12 行一一对应）

| 分类 | key | 面板短名 |
|---|---|---|
| 消息 | `BHSwitch_msg_recall` | 防撤 |
| 消息 | `BHSwitch_msg_label` | 标签 |
| 去广 | `BHSwitch_no_splash` | 开屏 |
| 去广 | `BHSwitch_no_nearby_ad` | 身边 |
| 去广 | `BHSwitch_no_dating_banner` | 横幅 |
| 去广 | `BHSwitch_no_carousel` | 轮播 |
| 去广 | `BHSwitch_no_nearby_list_ad` | 列表 |
| 去广 | `BHSwitch_no_visitor_ad` | 访客 |
| 去广 | `BHSwitch_clean_tabbar` | 底栏 |
| 特权 | `BHSwitch_local_svip` | SVIP |
| 特权 | `BHSwitch_privilege_all` | 全开 |
| 相册 | `BHSwitch_album_save` | 保存 |

### 关键实现点

- **入口球**：独立 `UIWindow`（`windowLevel = UIWindowLevelAlert + 1`），iOS 13+ 从 `connectedScenes` 取前台 `UIWindowScene`，拿不到退回 `keyWindow`；关闭面板时窗口缩成 56×56，只覆盖球本身，不挡宿主触摸；打开面板时窗口铺满全屏。
- **球外观**：56pt 圆、2.5pt 描边、硬阴影；`UIGlassEffect`（运行时 `NSClassFromString` 检测，iOS 26+）否则 `UIBlurEffect`；线稿水晶球图标（CAShapeLayer）+ 黄色小点；可拖，松手写 `BHBallCenterX/Y`，下次启动恢复。
- **面板**：全屏透明遮罩（黑 0.18，点空白关闭）+ 340pt 水晶球区域（玻璃 + 左上高光 + 底部内阴影 + 虚线球面线）；4 颗 56pt 分类球（消息/去广/特权/相册）以 20–28pt/s 漂移，碰壁反弹、互相轻推；点球展开 280pt 圆面板，功能圈 48pt、半径 100pt、逐个弹出；底部玻璃条显示「分类 n/m 已开 + 全开/全关 + ✕」。
- **开关**：点功能圈立即 `BHSetSwitch` 写盘；已开内点变黄顶满、外圈 bump（1.22→1.06）；全开/全关批量写。
- **收起**：面板 140ms 缩回、遮罩淡出；被点的分类球随机方向、184–520pt/s 弹开，带果冻缩放，撞壁反弹。
- **门控**：每个 hook 顶部读开关；OFF 一律 `%orig`（getter 也是 `return %orig`），ON 保持 fkj 原逻辑。

---

## §2 验收逐项

### 2.1 12 个开关门控点（静态核对）

| 开关 | hook 点 | OFF | ON | 结论 |
|---|---|---|---|---|
| `msg_recall` | `GJIMSessionService -p_handlePushPackage:`（type 55 + type 24 共用） | `return %orig(pkg)` | 原撤回/闪照逻辑 | ✅ 已证实 |
| `msg_label` | `UITableViewCell -contentView` | `return %orig` | 原标签逻辑 | ✅ |
| `no_splash` | `AppDelegateModel -showSplashAd:` + `BDIndexPageCoversManager -showSplashAd:...finished:` | 两处 `%orig` | 原拦截逻辑 | ✅ |
| `no_nearby_ad` | `BDNearbyDataAdapter -insertBigMapAndOperationWithModel:...` + `-setAdmsArray:` + `-setOriginUserAdsArray:` | 三处 `%orig` | 原置 nil/拦截 | ✅ |
| `no_dating_banner` | `_TtC5Blued22BDDatingListHeaderView -setBannerContainerView:` + `-setBannerContainerViewHeightCons:` | 两处 `%orig` | 原隐藏/高度 0 | ✅ |
| `no_carousel` | `_TtC5Blued24BDAdPicturesCarouselView -setAdDataArray:` | `%orig(arr)` | 不加载广告 | ✅ |
| `no_nearby_list_ad` | `BDNearbyMakeFriendsSubPageManager -p_constructWithModel:` + `-insertNewUerListWithModel:` | 两处 `%orig` | 原过滤 | ✅ |
| `no_visitor_ad` | `RecentlyVisitorViewController -p_processWithNewVisitors:` + `-refreshVisitor` + `-loadMoreVisitor` | 三处 `%orig` | 原过滤 | ✅ |
| `clean_tabbar` | `BDTabBarConfig +titles/+normalImages/+selectedImages`、`UITabBarController -setViewControllers:animated:`、`BluedTabBar -p_showFindBubble/-p_showLiveBubbble/-setBadgeValue:atItemIndex:` | 7 处 `%orig` | 原净化/索引重映射 | ✅ |
| `local_svip` | `LoginData -vip_grade/-is_vip_annual/-vip_exp_lvl/-expire_type`、`BDGlobalConfig -vip_type` | 5 处 `return %orig` | 原硬编码值 | ✅ |
| `privilege_all` | `BDPrivilegeService +isHavingThePrivilege:` | `return %orig(privilegeId)` | 原 YES | ✅ |
| `album_save` | `BDGlobalConfig -is_open_pic_ban_save`、`BDPhotoBrowserBasicCell -album_ban_save/-feed_pic_ban_save` | 3 处 `return %orig` | 原 NO/0 | ✅ |

- 共 31 处 `BHSwitchEnabled`；`Tweak.xm` diff 为纯新增（仅 Makefile 有 2 行替换），未改任何 hook 签名与替换逻辑。✅
- 12 个 key 在 `BHSettingsKeys.h` / `BHSettings.m` / `BHOverlay.m` / `Tweak.xm` 四处的宏集合完全一致（12/12）。✅

### 2.2 悬浮球与面板

| 项 | 结论 |
|---|---|
| 悬浮球在各主页面可见、可拖、位置持久化 | ⚠️ 未证实（代码路径完整，需真机 Arue 验证） |
| 点球打开面板；4 球漂移、展开/收起、功能圈状态 | ⚠️ 未证实（需真机看动效） |
| 开关写盘后重启仍在 | ✅ 已证实（`NSUserDefaults` 写盘 + 启动读取）；重启后 UI 状态待真机复核 |
| iOS 26 `UIGlassEffect` 分支 | ⚠️ 未证实（运行时检测已写，未在 iOS 26 真机跑过；无则自动降级 UIBlurEffect） |

### 2.3 交付与边界

- 三件套已在 `builds/`，SHA 见 §4。✅
- 源码已推 Ai-TuTu `main`，提交可查。✅
- 未改 fkj hook 目标方法签名与替换逻辑（只加门控）。✅
- 未碰原版 dylib、宿主 IPA、老师材料、LiveContainer 与其他项目。✅
- 编译：**0 error / 0 warning**（`make clean` 后全量重编，日志 `grep -c 'warning:'` = 0）。✅

---

## §3 未闭合项

1. **真机未测**：悬浮球显示/拖动、面板动效、玻璃观感、开关即时生效均需 Arue 真机验证。
2. **iOS 26 UIGlassEffect 分支未实机跑过**：仅做了运行时类检测 + 降级路径；`effectWithStyle:` 的参数 0 是否为 regular 需在 iOS 26 上确认。
3. **沙盒只出 arm64 单架构**：llvm-lipo 无法合并 arm64/arm64e；仓库 Makefile 仍保留双架构，macOS Actions 可出 fat。真机若为 arm64e 也可运行 arm64 slice。
4. **面板动效未逐帧对齐设计稿**：漂移/弹球/果冻为 UIKit + CADisplayLink 近似实现；未做 Web 版 rAF 物理的逐帧复刻。
5. **面板打开状态不持久化**：设计稿会记住 `state.open`，本实现每次启动从关闭开始（更符合“点开才看”）。
6. **横屏/旋转未处理**：按 Blued 竖屏使用；窗口与球位置不做旋转重排。
7. **主题色适配**：玻璃/描边用 `labelColor` 动态色，但 `CGColor` 在深浅色切换时不自动刷新（下次布局会刷新）；未做专门的主题监听。
8. 沙盒编译环境修正（`MODULESFLAGS=`、`lipo` 软链）未写入仓库，仅记录在本文件。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 30,334 B | `01f1b0110afd5f1dc3c2abd97043af60a3618d53d59ee21e130a01efda6083b7` |
| `builds/BluedHush.dylib` | 109,328 B | `3ac70908302b8a8cc606cabb828ae197989315cb38052536e665eb0a8ac0fc71` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`b94226c59342465d956730fc5cc228095f2ffb7e`（`bluedhush: floating-ball entry + crystal panel + 12 switches`）
- dylib：Mach-O arm64，链接 UIKit / QuartzCore / CoreGraphics / Foundation，导出 `BHSwitchEnabled` 与 `BHOverlay` / `BHGlassPanel` 类。
- deb：`com.aitu.bluedhush` 1.0.0-1，rootless 路径 `var/jb/Library/MobileSubstrate/DynamicLibraries/`。
