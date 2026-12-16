# 076ALBUMCITY30 — 收尾：子卡缩小+玻璃水波 + 去地球改地图选址放大悬浮卡（水波纹冻结）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP29 `859eceb`，分支 `albumcity30` 最新 commit **`d3d6114`**
  - `BHVLocPanel.m`（子卡缩小/玻璃/水波触发、删除 BHVGlobeView 与全部地球代码、新增地图选址放大悬浮卡）
  - `BHVLocBar.m`（仅日志前缀 v29→v30 + tag）
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`（编译前现连确认），Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 706,528 B，sha256 `1a95589b908e23d08c5fae5c0a5cc451e75735ea1dc2480eecc1a8236f2c8e80`
  - `BluedHush.dylib` 654,552 B，sha256 `92a39f62ba23a7a47653cee80bd1d98ce067329fbff6739b96dabc0c2e7e9fbd`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对（`strings -a BluedHush.dylib`）：`076ALBUMCITY30` = **2**（bar installed / panel install），`076ALBUMCITY29` = **0**。
- 地球残留核对：dylib strings `globe` = **0**、`BHVGlobeView` = **0**；源码 `rg -i "globe|BHG_|地球"` = 0。
- 沙盒清理（18 GiB 配额口径）：清理前 `/root` **5151 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5144 MB ≈ 27.9%**（腾 7 MB；`.theos` 0 项、`rootless` 0 项），远低于 80%。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `7b2c89c2be434d56ba91484c300ff00707b60835`
  - builds/BluedHush.dylib `3307ccd9dd7411b2ab8675d59b34ce3edf6a4cd1`
  - builds/BluedHush.plist `19038a842705a911432ea5c2cccaac0263f51c19`
  - results/album-city-30.md 首次 `d6c513c4920de6e32dada99c64d38a9fd0f235e6`（本行回填提交在其后，均为 main 同名覆盖）
- 水波纹冻结核对：`@implementation BHVWaterView` 与 EXP29 逐行 diff，仅 `v29→v30` 日志前缀与注释编号不同；算法/圈数/衰减/触发参数零改动。子卡水波直接 `new` 一个 BHVWaterView 实例并调用同一 `rippleAt:rings:`，未改其任何参数。

---

## §0 照片逐张对照自检（6 张）

| # | 图 | 实现落点 | 差异是否消除 |
|---|---|---|---|
| 1 | `exp30-bubble.svg` 小子卡（历史）：宽 252、标题 14、正文 12、副文 9.5、按钮 12.5、从「历史」下方冒出、箭头对准、主卡不消失、高度收紧 | `openSubCard:` 重写：`bw=252`（屏宽不足时 W-24）、圆角 24、内边距 12；标题 14 Heavy；关闭键 26 圆键；表格行高 46、条目背景 42 高圆角 15、正文 12 Bold、副文 9.5；按钮高 34、字号 12.5、胶囊圆角 17；高度按内容计算：坐标 212 / 海拔 152 / 历史·收藏 2 条 190（每多一条 +46，最多 5 条 328 后列表滚动）/ 搜索初始 140（结果最多 5 条 324）；上限 340 且不超主卡；箭头 15×15、`by=segBottom+12`、箭头中心=选项中心；主卡 alpha=1/identity；气泡加进 `self.view` 并 `bringSubviewToFront` | 与失败图 6（占大半屏、大字、大片空白、按钮又大又低）对比：宽度 252、字号全线小一号、高度紧贴内容、按钮贴内容底部；日志 `v30 bubble open kind=hist w=252 h=190 anchorX=... arrowX=... inHierarchy=1`。 |
| 2 | `exp30-glasswater.svg` 子卡玻璃+水波细节：微透折射衬底、点按条目起纯透明玻璃反射水波（白高光+淡灰影、无蓝、无水滴） | 子卡衬底改与主卡同款：`ultraThinMaterialLight` 模糊层 alpha **0.72** + 白渐变层 **0.42/0.24/0.34**（`bhvBubbleTint`）+ 斜向反射 **0.22→0→0.12**（`bhvBubbleReflect`）+ 红 1.6pt/蓝 3.2pt 色散边 + 白内高光 1.2pt（`bhv_applyEdgeFringe(card,24)`）；子卡内新增 `BHVWaterView` 实例（圆角 24、不拦截触摸），点按条目/按钮/空白（`bubbleTapped:`）调用同一 `rippleAt:rings:4`，复用白边+灰影圆环与 heightfield | 衬底不再偏白偏实，隐约透出主卡且气泡文字可读；点按条目/按钮起波，无蓝无水滴；日志 `v30 bubble glass route=blur-ultraThin blur=ultraThin tint=0.34 alpha=0.72 grad=0.42/0.24/0.34`、`v30 ripple at=bubble rings=4`、`v30 water frames=<n>`、`v30 water stop (calm)`。 |
| 3 | `exp30-mapbig.svg` 地图选址放大悬浮卡：玻璃悬浮卡、标题「地图选址」+缩小/关闭键、大地图、当前选点图钉、底下地址坐标胶囊+取消/确认 | 地图放大键 → `openBigMap`：全屏透明 overlay + 340 宽玻璃悬浮卡（圆角 34，与主面板同款：ultraThin 0.62 + 白渐变 0.30/0.10/0.20 + 斜向反射 0.28/0/0.14 + 红/蓝色散边 + 白内高光）；标题「地图选址」17 Heavy + 右上 34 圆玻璃键（`arrow.down.right.and.arrow.up.left`，回退 xmark）；大地图区高 380 圆角 26（小屏自动收缩，最小 180）；**直接复用主面板同一个 `self.map`（MKMapView 实例）移入放大区**，同坐标/同图钉/同 region/同 delegate/同 CLGeocoder；地图内左下提示胶囊「拖动平移 · 双指缩放 · 点按选址」；信息胶囊高 46 宽自适应（地址 12.5 Bold + 坐标 10）；取消/确认 78×36 小胶囊 | 地球入口与呈现全部删除；打开即当前选点与主面板一致；日志 `v30 mapbig open lat=... lng=...`、`v30 mapbig glass route=blur-ultraThin blur=ultraThin tint=0.20 alpha=0.62`。 |
| 4 | `exp30-mappin.svg` 地图点按落图钉选址，地址/坐标随选点更新 | 放大区地图加 `UITapGestureRecognizer`（`cancelsTouchesInView=NO`、delegate 允许与地图自身 pan/pinch 同时识别）：`convertPoint:toCoordinateFromView:` → `dropPin:` → 逆地理 → 更新信息胶囊与主面板 info；拖动不触发 tap（tap 位移阈值失败），点按不平移 | 点哪图钉落哪、地址坐标随选点更新；日志 `v30 mapbig pick lat=... lng=...`。 |
| 5 | `exp30-capsules.svg` 底下小巧液态玻璃胶囊（位置信息+取消/确认，确认就两个字） | 信息胶囊高 46、宽度按文字自适应（150~CW-40，字号自适应缩放）；按钮 78×36、圆角 18、字号 13.5 Bold、间距 10、底部距卡片 14；文字「取消」「确认」（无多余字） | 与定版图尺寸/排版一致。 |
| 6 | 失败 `exp30-fail-bubble-huge.svg`（EXP29 历史子卡巨大、字体大、大片空白、按钮过大过低） | 见 #1：宽 292→252、圆角 28→24、标题 18→14、正文 15→12、副文 12→9.5、按钮 16/44 高→12.5/34 高、高度 392→按内容（2 条 190）；主面板微透材质与主面板水波纹未动 | 巨大气泡与空白消除；主面板材质/波纹与 EXP29 一致（截图 6 里主面板微透是对的，未改）。 |

---

## §2 子卡尺寸与高度（实测/代码实值）

| kind | 宽 | 高公式 | 典型 h |
|---|---|---|---|
| coord | 252 | 42 + (14+2+36) + (8+14+2+36) + 12 + 34 + 12 | 212 |
| alt | 252 | 42 + (14+2+36) + 12 + 34 + 12 | 152 |
| hist / fav | 252 | 42 + min(max(rows,1),5)*46 + 10 + 34 + 12（上限 340） | 0 条 144 / 2 条 190 / 5 条 328 |
| search | 252 | 42 + 36 + 4 + min(max(rows,1),5)*46 + 12（上限 340） | 初始 140 / 5 条 324 |

- 字号：标题 14 Heavy、条目正文 12 Bold、副文 9.5、按钮 12.5、关闭键 26 圆键、输入框 14（高 36 圆角 18）、搜索框 12。
- 高度收紧：`relayoutBubbleTable` 在搜索出结果/清除历史收藏后按行数重算高度（保持顶部不动、按钮贴底、空态「暂无记录」），列表超过 5 行只在表格内滚动。
- 机制保持：从选项下方冒出（scale 0.25→1 + alpha，0.40s spring 0.74）、箭头对准选项中心（anchorX/arrowX 同一公式，误差 0）、左右钳制屏内、主卡 alpha=1、返回缩回、切换选项旧收新冒、同一时刻一个。
- 功能保留：坐标校验、海拔更新、历史使用/清除/空态、收藏长按备注、搜索真开（结果列表可点回填）、键盘上移（`v30 keyboard shift=`，底边距 ≥12pt）。

## §3 子卡玻璃 + 水波（实值）

- 子卡玻璃：`route=blur-ultraThin blur=ultraThin tint=0.34 alpha=0.72 grad=0.42/0.24/0.34`（主卡为 alpha=0.62 / grad=0.30/0.10/0.20，子卡略实一档保证可读）；同款斜向反射 `0.22/0/0.12` + 红/蓝色散边 + 白内高光。
- 子卡水波：新建 `BHVWaterView` 实例挂在气泡 card 上（圆角 24，`userInteractionEnabled=NO`），`bubbleTapped:` 调用同一 `rippleAt:rings:4`（白 3pt 高光边 + 灰影、26→148+i*34、0.72s+0.06i、heightfield disturb 10/14 与 8/6）；`closeSubCard` 时打 `v30 water stop (calm)` 并 `stopAll`（打 `v30 water stop frames=`）。
- 主面板 `BHVWaterView` 本体零改动（仅前缀/注释 v29→v30）。

## §4 去地球 + 地图选址放大（代码处置与复用说明）

- **地球代码处置：整类删除。** 删除 `BHVGlobeView` 类（含 `bhg_mul/rotX/rotY`、矩阵、手势、drawRect、缩放/惯性、`BHG_ZOOM_*` 宏）、全部 globe overlay 方法（`openGlobe/globePicked/dismissGlobe/globeConfirmTapped/globeCancelTapped/globeCloseTapped/updateGlobeHint/globeCapsuleButton/globeBtnDown/Up`）与全部 globe 属性；`expandTapped` 改调 `openBigMap`。未保留入口/开关/隐藏路径；dylib strings 中 `globe`/`BHVGlobeView` 计数为 0。
- **复用的地图视图**：主面板 `BHVLocPanelVC.map`（`MKMapView`，`buildContent` 中创建、delegate=self、初始 region 与 `dropPin:` 图钉同源）。`openBigMap` 时记录其在 `self.card.subviews` 的原始索引，`removeFromSuperview` 后移入放大卡 `mapBox`（圆角 26、autoresize）；`dismissBigMap` 时移除放大区专用 tap、把同一 `self.map` 按原索引 `insertSubview:atIndex:` 回主卡并 `layoutCardForce:YES` 还原 140 高小地图。
- 交互：地图原生拖动/双指缩放保留；放大区新增单击 tap（delegate 允许与地图自身手势同时识别；tap 不触发拖动，拖动不误落钉）；点按 → `dropPin:` → 逆地理 → 信息胶囊（`updateBigLabels`）与主面板 info 同步；日志 `v30 mapbig pick lat=... lng=...`。
- 取消/关闭键：`v30 mapbig cancel` → 恢复打开前快照（`restoreBigMapSnapshot`：原选点/图钉/地址/坐标）→ `dismissBigMap`（`v30 mapbig close`），不改选点。
- 确认：`v30 mapbig confirm lat=... lng=...` → `BHVLocSetTarget`、更新主面板 info、`BHVLocBarSetVirtualAddr(lat,lng,@"mapbig")` 刷新顶栏单一数据源 → `dismissBigMap` 回主面板（主卡 hidden=NO / alpha=1 / identity）。
- **历史语义（不重复写两条）**：`mapbig confirm` 只回写选点/主面板/顶栏，**不写历史**；历史只在主面板「确认位置」按下时由 `confirmTapped` 写一次（与既有语义一致）。

## §5 回归红线

- 主面板水波纹：BHVWaterView 逐行一致（仅前缀 v30）；主面板触发点/圈数参数未动。
- 主面板微透折射：`bhv_makeGlass` 未改（EXP29 已成立），日志仍 `v30 glass route=blur-ultraThin blur=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20`。
- bar：仅日志前缀 v30，互动动态/单一数据源/只身边页显示不变；长按开面板、点按切换弹窗照旧。
- 主卡 332 宽、圆角 38、dimAlpha=0；长按地图选址、图钉、收藏星、确认存历史、位置/海拔模拟开关语义照旧；无新增宿主 hook；`bd_statusBar_H` 未碰；白块 277→140 等既有模块未改。
- installed=1 日志：`v30 panel install build=076ALBUMCITY30 hasTarget=...`、`v30 bar installed build=076ALBUMCITY30 frame=(...)`。

## §6 v30 日志清单（dylib 实查在位）

`v30 judge`、`v30 glass route=blur-ultraThin blur=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20`、`v30 bar state=...`、`v30 bar anim state=... dur=380`、`v30 panel present ok=1`、`v30 entrance landed dur=... frame=(...)`、`v30 exit done dur=...`、`v30 confirm check`、`v30 hit <name> t=...`、`v30 bubble open kind=... w=252 h=... anchorX=... arrowX=... inHierarchy=1`、`v30 bubble glass route=blur-ultraThin blur=ultraThin tint=0.34 alpha=0.72 grad=0.42/0.24/0.34`、`v30 bubble close kind=...`、`v30 bubble returned hostAlpha=1.0`、`v30 keyboard shift=...`、`v30 ripple at=switch|confirm|tap|bubble rings=...`、`v30 water frames=... maxA=...`、`v30 water stop (calm)`、`v30 mapbig open lat=... lng=...`、`v30 mapbig glass route=blur-ultraThin ...`、`v30 mapbig pick lat=... lng=...`、`v30 mapbig confirm lat=... lng=...`、`v30 mapbig cancel`、`v30 mapbig close`、`v30 bar show/hide reason=... topVC=...`。

### 真机测试清单（Arue）

1. 长按顶栏开面板：主面板微透折射照旧（不白板、内容可读）。
2. 拨开关：主面板水波纹与 EXP29 一样好。
3. 依次点坐标/海拔/历史/收藏：小气泡从选项正下方冒出（宽 252、字号小一号、高度贴内容无大片空白、主卡不消失）。
4. 点子卡条目/按钮/空白：子卡玻璃起纯透明水波（无蓝），日志 `v30 ripple at=bubble rings=4`。
5. 点返回/✕：气泡缩回，主卡全不透明不顿。
6. 点地图放大图标键：地图选址放大悬浮卡（无地球、当前选点/图钉一致、信息胶囊同值）。
7. 拖动/双指缩放地图：不误落钉。
8. 点按地图：图钉落点、地址坐标更新（`v30 mapbig pick`）。
9. 点「确认」：回主面板回填、顶栏同步（`v30 mapbig confirm`）；再开地图点「取消」：不改选点（`v30 mapbig cancel`）。
10. 点「确认位置」对勾收起（历史只写这一条）；进别人主页 bar 隐藏、回身边恢复。

## 已知限制

- 地图选址放大卡复用 `self.map`，打开/关闭时把同一 MKMapView 在视图层级间移动（非新建实例），关闭后主面板小地图 region 保持放大期间的平移/缩放结果（与用户刚才查看位置一致）。
- 子卡高度上限 340（小于主卡 410）；列表超过 5 条只在表格内滚动。
- 子卡搜索框字体通过 KVC `searchTextField` 设为 12（iOS 13+）；若系统不允许则保持默认字号，功能不受影响。
- 地图放大确认不写历史，历史统一由主面板「确认位置」写入一次（避免重复两条）。
