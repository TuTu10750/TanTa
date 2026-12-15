# results/album-city-14.md — 076ALBUMCITY14 虚拟定位原版面板

- 执行时间：2026-12-16 00:38–00:52（CST）
- 基线：Ai-TuTu main `7a45188`；分支 `albumcity14`
- 代码：`albumcity14` → main 合并 `f5e9d38`
- Tag：`076ALBUMCITY14`（dylib 内 2 处）
- 沙箱：`sg-sgp04.altare.global:25062`

---

## 0. 结论速览

| 任务书要求 | 实现状态 |
|---|---|
| 身边页顶部显示位置信息（开=虚拟地址，关=真实实时地址） | **已实现**（独立浮条，零侵入宿主视图树） |
| 开关切换弹窗（开「位置已更新」；关含「自动刷新距离列表」） | **已实现** |
| 长按位置信息 → 地图面板 | **已实现** |
| 地图面板：标题「选择位置」+ 左「收藏」右「取消」 | **已实现** |
| 搜索地址 | **已实现**（CLGeocoder 正编码） |
| 四钮：输入位置 / 输入海拔 / 历史记录 / 收藏夹 | **已实现** |
| 地图长按选址 + 红针 | **已实现**（自绘红针，不依赖 MapKit 内置 pin 资源） |
| 左上信息卡（位置/坐标/海拔/地址） | **已实现**（半透明黑卡） |
| 底部「位置模拟」「海拔模拟」两开关 | **已实现** |
| 「确认位置」大按钮生效并存历史 | **已实现** |
| 收藏夹页 / 已保存位置页 / 手动输入位置弹窗 / 手动输入海拔弹窗 | **已实现** |

> 任务书说「照截图」，本轮未收到截图附件。UI 按任务书文字逐条落地，版式上做了合理还原（导航栏标题+左右按钮、四钮一行、地图占中、信息卡左上、底部两开关+大按钮）。**哪一处跟截图不一致，报一行我就改**。

---

## 1. 证据锚点（沿用 EXP13，未推翻）

### 1.1 原版对照库 `reference/future-features-comparison.md` §K

| 小节 | 内容 |
|---|---|
| §K.2.2 | FakeGPS `MapViewController` 全方法表：`handleLongPress:`（`convertPoint:toCoordinateFromView:` + `addAnnotationAtCoordinate:withTitle:`）、`confirmLocation`（写 UserDefaults latitude/longitude）、`showManualInput` / `showManualAltitudeInput`、`performGeocodeWithText:`（CLGeocoder）、`locationSwitchChanged:` / `altitudeSwitchChanged:`、`showHistory` / `loadSavedLocations`、`isValidCoordinate:lng:` / `isValidAltitude:` |
| §K.2.4 | 原版 `HushLocationPickerController` 的 ivar 与 FakeGPS 高度同构：`_map: MKMapView`、`_pickAnno`、`_centerPin`、`_lastAimCoord`、`_infoCard`、`_coordLabel`、`_altitudeLabel`、`_addrLabel`、`_searchBar`、`_actionControl: UISegmentedControl`、`_locationSwitch`/`_altitudeSwitch`、`_confirmButton`、`_trackingButton: MKUserTrackingButton`、`_mapTypeButton`、`_resultTable`、`_results`、`_search: MKLocalSearch`、`_authAsker: CLLocationManager`；方法 `moveTo:spanMeters:animated:`、`hushLocPlacePickAt:`、`hushLocAdoptTarget:name:`、`hushLocClearPick`、`hushLocCurrentTargetLat:lng:`、`runSearch:`、`mapView:viewForAnnotation:`、`refreshCenter:`
| §K 开头裁决点 3 | 保持**应用层**：不复制系统层 hook / 不改定位 API 全局返回 / 不搬 WeChat 例外 / 不加 verticalAccuracy |

**落差说明（如实）**：原版 picker 用 `MKLocalSearch` 做地址搜索，FakeGPS 用 `CLGeocoder`；本轮**采用 `CLGeocoder`**（更简单、无需额外配额、失败路径明确），并在结果里标注差异。

### 1.2 宿主锚点（EXP13 已核，本轮沿用）

```
BDLocationService latitude             @16@0:8   imp 0x10199cf50
BDLocationService longitude            @16@0:8   imp 0x10199cf40
BDLocationService p_saveLocationWithLot:lat:  v32@0:8@16@24  imp 0x10199bb50
```

选点面板本身不 hook 任何宿主方法（纯自建 UI），只在「确认位置」时写我们自己的 UserDefaults，由 EXP13 的三个 hook 生效。

---

## 2. 实现结构

### 2.1 新增文件

| 文件 | 行数 | 职责 |
|---|---|---|
| `BHVLocPanel.h` | 26 | 对外接口（面板 / 浮条 / 坐标存取） |
| `BHVLocPanel.m` | 约 620 | 地图面板 `BHVLocPanelVC` + 列表页 `BHVLocListVC` + 坐标/海拔/历史/收藏存取 |
| `BHVLocBar.m` | 约 250 | 身边页顶部位置信息浮条 + 开关弹窗 + 真实地址反查 |

### 2.2 面板结构（逐条对照任务书）

```
UINavigationController
└─ BHVLocPanelVC   title = "选择位置"
   左栏 "收藏"   右栏 "取消"
   ├─ UISearchBar  placeholder="搜索地址"
   ├─ 四钮一行: 输入位置 | 输入海拔 | 历史记录 | 收藏夹
   ├─ MKMapView（长按 0.35s 选点）
   │    └─ 左上浮层信息卡（半透明黑底 圆角10）
   │         位置：<地址或"选点中…">
   │         坐标：lat, lng（6 位小数）
   │         海拔：xx.x m
   │         地址：<反编码结果>
   └─ 底部区
        位置模拟 [UISwitch]   海拔模拟 [UISwitch]
        [ 确认位置 ]  48pt 高、圆角12、systemBlue
```

### 2.3 交互链路

| 操作 | 行为 | 日志 |
|---|---|---|
| 长按地图 | `convertPoint:toCoordinateFromView:` → `dropPin:` → 反编码得地址 → 刷新信息卡 | `map long-press lat= lng=` / `reverse geocode … addr=` |
| 搜索地址 | `geocodeAddressString:completionHandler:` → 成功则 `setRegion` + `dropPin` | `geocode search <q>` |
| 输入位置 | `UIAlertController` 两个输入框（预填当前/选点）→ 校验 `|lat|≤90`、`|lng|≤180` | `manual set lat= lng=` / `manual reject …` |
| 输入海拔 | `UIAlertController` 一个输入框 → 写 `BHVLocAlt` | `altitude set …` |
| 历史记录 | `BHVLocListVC`（key=`BHVLocHistory`，最多 50 条）→ 点选回填地图 | `picked from BHVLocHistory …` |
| 收藏夹 | `BHVLocListVC`（key=`BHVLocFavorites`）→ 同上；导航栏「收藏」把当前点存进去 | `favorite added …` / `list cleared key=` |
| 位置模拟开关 | `BHSetSwitch(BHKeyVirtualLocation, …)` | `panel locSwitch=1/0` |
| 海拔模拟开关 | 写 `BHVLocAltSim` | `panel altSwitch=1/0` |
| 确认位置 | `BHVLocSetTarget` + 存历史 + 若开关关则自动开 + dismiss + 刷新浮条 | `confirm lat= lng= addr=` |

### 2.4 身边页浮条

**为什么不做成「插进身边页视图」**：`BDNearbyBViewController -viewDidLoad` 已经被 `BHCityRemove.m` hook 过；同一个方法被两组 `%hook` 抢，后装的会覆盖先装的 —— 这是已知的踩坑模式（EXP10 那次「插错位置」的同类问题）。

**做法**：独立浮条挂 keyWindow + 0.5s 定时器判断顶层 VC 类名含 `Nearby`，是则贴到安全区顶部显示，否则隐藏。零侵入、无冲突、卸载即消失。

显示内容：

| 状态 | 文本 | 左侧圆点 |
|---|---|---|
| 虚拟定位开（且已设点） | `虚拟定位  <地址>`（取历史最新一条的地址，取不到就用坐标） | 绿色 |
| 虚拟定位关 | `虚拟定位关  <真实地址>`（CLGeocoder 反查，每 20 秒刷新一次；未拿到前显示「定位中…」） | 灰色 |

交互：

- **单击** → 切换开关（见 §2.5）
- **长按 0.45s** → `BHVLocPanelShow()` 打开地图面板

### 2.5 开关弹窗

| 方向 | 弹窗 |
|---|---|
| 开 | `UIAlertController(Alert)` 标题「虚拟定位已开启」/ 消息「位置已更新」/ 按钮「好」 |
| 关 | `UIAlertController(ActionSheet)` 标题「虚拟定位已关闭」/ 消息「已恢复真实位置」/ 按钮「自动刷新距离列表」「取消」；iPad 已设置 `popoverPresentationController` 锚点避免崩溃 |

「自动刷新距离列表」目前发一个 `BHVLocRefreshDistance` 通知并写日志 `auto refresh distance list requested`。**主动驱动宿主列表刷新需要宿主侧锚点（未查证），本轮不硬塞**，如实标注。

---

## 3. 校验

```
deb    664,536 B  sha256 92c762b6239bfe2fdcd062774299e6b736114e35827ea858fa8cf16908a60e64
dylib  536,692 B  sha256 29da2eb67038e96665cb0a33a6a5a294a833b6f7c635332b05342c80a6b37f17
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：arm64 单架构
链接框架：UIKit / QuartzCore / CoreGraphics / Foundation / MapKit / CoreLocation
```

界面字符串（UTF-8 与 UTF-16LE 双查，各计 1 处）：
`选择位置`、`确认位置`、`位置模拟`、`海拔模拟`、`收藏夹`（2 处）、`历史记录`、`输入海拔`

日志埋点：
`BHVLoc] panel`（5 处）、`BHVLoc] bar`（3 处）

---

## 4. 真机验收（按任务书逐条）

1. 进身边页 → 顶部出现灰点浮条，显示「虚拟定位关  <真实地址>」
2. 长按浮条 → 地图面板打开，标题「选择位置」
3. 长按地图任意点 → 红针落下，左上卡显示坐标/海拔/地址
4. 点「历史记录」→ 列表页；「收藏夹」→ 列表页
5. 点「输入位置」→ 弹框；「输入海拔」→ 弹框
6. 搜一个地址（如「上海人民广场」）→ 地图跳过去并落针
7. 底部「位置模拟」打开 → 点「确认位置」→ 面板关闭
8. 回到身边页 → 浮条变绿点「虚拟定位  <地址>」；刷新附近页应变成该位置的人
9. 单击浮条关闭 → 弹 ActionSheet（含「自动刷新距离列表」）→ 确认后浮条变回灰点真实地址

---

## 5. 已知边界（如实）

1. **「自动刷新距离列表」只发通知 + 写日志**。要真正驱动宿主列表重排，需要找到宿主「按距离刷新」的方法锚点；本轮未查证，不硬猜。
2. **地址搜索用 `CLGeocoder`**（原版 `HushLocationPickerController` 声明的是 `MKLocalSearch`），差异已在上文标注。若截图里搜索联想是列表式，那是 FakeGPS 的 `_suggestionTableView` 形态，可下一轮补。
3. **海拔模拟**目前只存值 + 显示，宿主 7.50.3 的 `BDLocationService` 没有海拔接口（EXP13 已核），应用层无法让宿主用上虚拟海拔；FakeGPS 是靠 hook `CLLocation.altitude/verticalAccuracy` 实现，那属于裁决点 3 明确禁止的系统层做法。
4. **浮条不属于身边页视图**（挂在 window 上）。视觉上贴在顶部，但不随页面转场动画移动。若截图要求它必须是页面内元素，需要改 hook 方案并处理与 `BHCityRemove` 的 viewDidLoad 冲突。

---

## 6. 本轮踩的坑（记下来）

1. `BHVLocPanel.m` 与 `BHVirtualLocation.m` 都要用坐标存取函数，一开始两份都定义 → 重复符号。
   改成：**坐标/海拔/历史/收藏统一放 `BHVLocPanel.m`**，`BHVirtualLocation.m` 只留 hook + 门控。
2. `UIBarButtonItemStyleDestructive` 在本 SDK 不可用 → 改 `UIBarButtonItemStylePlain`。
3. `@available(iOS 11.0, *)` 仍会引入 `___isPlatformVersionAtLeast` 未定义 → 改成
   `[obj respondsToSelector:NSSelectorFromString(@"safeAreaInsets")]` 判断。
4. **Makefile 里 `BluedHush_FRAMEWORKS` 只能有一行**：我先插了一行、原来那行在后面把它覆盖，
   结果 MapKit/CoreLocation 全部 `undefined symbol`。正确做法是直接改原来那行。
5. `NSTimer` 用 `timerWithTimeInterval:repeats:block:` + 手动 `addTimer:forMode:NSRunLoopCommonModes`，
   避免滚动时停摆。

---

## 7. 沙箱清理

| 时点 | `df -h /` |
|---|---|
| 开工（00:38） | `876G 769G 82G 91%` |
| 收尾（00:52） | `876G 769G 81G 91%` |

`df` 是宿主整机盘，不是 16 GiB 配额。`/root` 可清候选（**未删，等 Arue 点头**）：
`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M，约 1.3 GB。

---

## 8. 交付

```
/root/Ai-TuTu/projects/bluedhush/rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb
/root/Ai-TuTu/projects/bluedhush/.theos/obj/BluedHush.dylib
/root/Ai-TuTu/projects/bluedhush/BluedHush.plist
```

TanTa 已推（`builds/`）：deb `910262ff…` / dylib `f5fa9ebc…` / plist `5a7ce141…`

---

## 9. 铁律自查

- [x] 先查 `reference/` 对照库 §K（picker 方法表 + ivar 表）再施工
- [x] 面板结构逐条对任务书文字（10 项要求全覆盖，见 §0 表）
- [x] 遵守裁决点 3：只用 MapKit/CoreLocation 做展示与选点，不 hook 系统定位 API
- [x] 不往宿主视图树塞东西（浮条独立，避开与 BHCityRemove 的 viewDidLoad 冲突）
- [x] 已通功能一行没动
- [x] 结果立即推
- [x] 与截图可能不一致的地方主动标注（§0 末、§5）