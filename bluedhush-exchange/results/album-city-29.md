# 076ALBUMCITY29 — 主面板微透折射 + 子卡气泡修复 + 地球跟手旋转与缩放选址（水波纹冻结）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP28 `67f72e7`，分支 `albumcity29` 最新 commit **`859eceb`**（`058513b` 主体 + `859eceb` 修 `CGGradientRelease` 笔误）
  - `BHVLocPanel.m`（玻璃微透 / 气泡 addSubview 根因 / 地球缩放与旋转 / 胶囊缩小 / 日志 v29）
  - `BHVLocBar.m`（仅日志前缀 v28→v29 + tag）
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`（编译前现连确认），Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 707,710 B，sha256 `05d6f3d7a4cb86546dd3616ff04c1ab08433ad1d08f28bf08f30e76b3b2ab1d1`
  - `BluedHush.dylib` 656,624 B，sha256 `f68d2762f361a7fd2ecb199ab6fe1cb07714ef054d766c42930b028ee5ff8643`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对（`strings -a BluedHush.dylib`）：`076ALBUMCITY29` = **2**（bar installed / panel install），`076ALBUMCITY28` = **0**。
- 沙盒清理（18 GiB 配额口径）：清理前 `/root` **5151 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5144 MB ≈ 27.9%**（腾 7 MB；`.theos` 0 项、`rootless` 0 项），远低于 80%。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `fa0e330ba923fffea571556993cf31f8fed3752b`
  - builds/BluedHush.dylib `abc62fd68e9a4e37af103fe2eb5d97b4ca9b6fda`
  - builds/BluedHush.plist `c36723d940d41a4406da5a215ac1749ed1c4af0f`
  - results/album-city-29.md 首次 `e1b068b148e65153aa301a97f65000b953725d43`（本行回填提交在其后，均为 main 同名覆盖）
- 水波纹冻结核对：`@implementation BHVWaterView` 整段与 EXP28 逐行 diff，**仅注释/日志前缀 28→29 不同**，算法/圈数/衰减/触发点/参数完全一致。

---

## §0 照片逐张对照自检（10 张）

| # | 图 | 实现落点 | 差异是否消除 |
|---|---|---|---|
| 1 | `exp29-main.svg` 微透折射主面板（隐约透出后面列表、边缘色散+高光、内容可读） | `bhv_makeGlass` 重写路线 B：`UIBlurEffectStyleSystemUltraThinMaterialLight` 模糊层 **alpha=0.62**（透出后面列表轮廓）+ `CAGradientLayer` 白渐变 **0.30/0.10/0.20**（`bhvTintGrad`）+ 斜向反射带 **0.28→0→0.14**（`bhvReflect`）+ 红/蓝双色散边（1.6/3.2pt）+ 新增白内高光边 1.2pt（tag 9002）；标题/分段/信息/开关/确认全部加白色文字阴影；分段衬底 0.34、指示器 0.82、确认键 0.42、地图不透明 | 与失败图 8（厚磨砂 tint0.55 白板）对比：不再奶白，后面列表透得出、文字有阴影可读；与 EXP27 alpha0.05 全透反例对比：有渐变+白阴影+局部衬底，不发虚。日志 `v29 glass route=blur-ultraThin blur=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20`。 |
| 2 | `exp29-ripple.svg` 水波纹（与 EXP28 一致，一点不要动） | `BHVWaterView` 零改动（见上方 diff 核对）；面板触发点 `rippleAt:at:rings:` 参数未动（开关 4 圈 / 确认 4 圈 / 点按 3 圈），仅日志前缀升 v29 | 形态/参数/触发与 EXP28 一致。日志 `v29 ripple at=switch|confirm|tap rings=4|3`、`v29 water frames=<n> maxA=...`、`v29 water stop (calm)`。 |
| 3 | `exp29-bubble.svg` 气泡从「收藏」选项正下方冒出，箭头对准，主卡不消失 | **根因修复**：`openSubCard:` 在 `self.subCard = card;` 后补 `[self.view addSubview:card]; [self.view bringSubviewToFront:card];`，再播从选项中心长出的 scale 0.25→1 + alpha 0→1（0.42s spring 0.74）；箭头 18×18 旋转 45°，`anchorPoint=(arrowLocal/bw,0)`；主卡 alpha 恒 1 / identity；气泡衬底改微透略实一档（ultraThin blur alpha 0.86 + 白 0.42） | 与失败图 9（点选项只有波纹无气泡）对比：气泡真实进入视图层级，日志 **`v29 bubble open kind=fav anchorX=... arrowX=... inHierarchy=1`**（`card.superview != nil` 实测后才打）。 |
| 4 | `exp29-globe-max.svg` 地球打开：最大化当前位置，图钉在当前坐标 | `BHVGlobeView` 新增 `zoom`（1..7，默认 7）；`openGlobe` 设 `g.zoom = 7`、`setCenterLat:la lng:ln`（与外面小面板同选点，图钉投影到球心）；`zoom>=2.2` 为「铺满矩形」模式：不画球缘/高光/光晕/白边，海洋铺满矩形，陆地 blob 半径 ×zoom，网格 step=5° 加密，图钉固定在中心附近；陆地数组补到 18 块（含上海附近 6 块加密 blob） | 与失败图 10（打开即整个球）对比：打开即当前区域放大画面、图钉居中；日志 `v29 globe open zoom=max lat=... lng=...`。 |
| 5 | `exp29-globe-mid.svg` 中间缩放层级 | 双指捏合连续缩放：`_pinchStartZoom * gesture.scale` 钳制 [1,7]；`zoom>=2.2` 保持铺满矩形模式，`2.2<zoom<=3` 网格 step=30，`zoom>3` step=5；提示行更新为「中间缩放层级 · 双指捏合缩放」 | 形态照 mid 图；捏合结束日志 `v29 globe zoom=<实值>`。 |
| 6 | `exp29-globe-min.svg` 地球缩到最小：整个地球 | `zoom=1`：恢复球体模式（圆 clip、光晕、高光反射、边缘光晕、2pt 白边、step=30 经纬线）；提示行「整个地球（最小）· 双指放大回当前位置」 | 与 min 图一致；`v29 globe zoom=1.00`。 |
| 7 | `exp29-capsules.svg` 底下小巧液态玻璃胶囊 | 位置信息胶囊：高 **46**（EXP28 54），宽度按文字自适应（max(地址/坐标宽)+34，范围 150 ~ W-100）；地址 12.5 Bold + 坐标 10；「取消」「确认」胶囊 **78×36**（EXP28 84×42），间距 10，字体 13.5 Bold，底部距安全区 26；关闭键 36 圆键保留 | 与失败图 10 胶囊偏大对比：整体缩小一档；日志 `v29 globe pick/confirm/cancel/close`。 |
| 8 | 失败 `exp29-fail-panel-whiteboard.svg`（EXP28 白板） | 见 #1：厚磨砂+0.55 白 tint 已移除，改 ultraThin alpha0.62 + 渐变 0.30/0.10/0.20 | 白板消除；水波纹在该图里是对的——本轮未动波纹。 |
| 9 | 失败 `exp29-fail-bubble-dead.svg`（点选项无气泡） | 见 #3：漏 `addSubview` 根因修复 + `inHierarchy=1` 实测日志 | 气泡可点出。 |
| 10 | 失败 `exp29-fail-globe-whole.svg`（打开整球、胶囊偏大） | 见 #4/#7：默认 zoom=7 最大化当前位置 + 胶囊缩小 | 打开即放大当前点，胶囊缩小巧。 |

---

## §2 主面板微透折射（路线与实值）

- 路线：`blur-ultraThin`（`UIBlurEffectStyleSystemUltraThinMaterialLight`，effectView `alpha=0.62`）+ 白色渐变层 `0.30 / 0.10 / 0.20`（45% 处 0.10）+ 斜向反射带 `0.28 / 0 / 0.14` + 红 1.6pt α0.42 / 蓝 3.2pt α0.32 色散边 + 白内高光 1.2pt α0.85。
- 代码实值与日志一致：`v29 glass route=blur-ultraThin blur=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20`（tint=渐变中值 0.20；alpha=模糊层 0.62）。
- 白板消除逻辑：EXP28 `SystemThickMaterialLight`（奶白磨砂）+ 白 tint 0.55 叠加≈不透明；EXP29 换 ultraThin 且整层 alpha 降到 0.62，白渐变峰值仅 0.30，后面列表头像/文字轮廓透出；可读性靠标题/分段/信息/开关/确认的白色文字阴影 + 分段 0.34 / 确认 0.42 / 地图不透明衬底，不把整卡糊白。
- 气泡衬底：`v29 bubble glass route=blur-ultraThin blur=ultraThin tint=0.42 alpha=0.86`（比主卡实一档，气泡内文字可读、不与主卡叠字）。

## §3 子卡气泡修复

- 根因（EXP28 代码证据）：`openSubCard:` 建好 card、加子视图、`self.subCard = card`、播动画、打日志，但全文件 `[self.view addSubview:` 无一处把它加进层级 → 动画/日志对空气播，点选项只见波纹。
- 修法：`self.subCard = card;` 后立即 `[self.view addSubview:card]; [self.view bringSubviewToFront:card];`，其余动画/锚点/箭头逻辑保留；日志在加完并播动画后实测 `card.superview != nil`：
  `v29 bubble open kind=<coord/alt/hist/fav/search> anchorX=<选项中心x> arrowX=<箭头x> inHierarchy=1`
- 关闭：`v29 bubble close kind=<...>` → `v29 bubble returned hostAlpha=1.0`（主卡强制 alpha=1 / identity，全程未改主卡透明度）。
- 功能保留：坐标校验/海拔/历史/收藏/长按备注/搜索/键盘上移日志全部升 v29 保留。

## §4 地球旋转跟手（方向改前/改后）

- 改前（EXP28）：`bhg_rotY(+dx*0.010)` + `bhg_rotX(-dy*0.010)` —— 竖直方向反（下拖内容上移），灵敏度 0.010 偏钝。
- 改后（EXP29）：`bhg_rotY(+dx*k)` + `bhg_rotX(+dy*k)`，`k = 0.020 / sqrt(zoom)`（整球 zoom1=0.020 rad/px；zoom7≈0.00756 rad/px）。
- 方向判据数值验证（lat0=31.229231,lng0=121.474909，投影屏幕 x=+p0 / y=-p1）：
  - `rotY(+0.1)`：Δx=+0.100 → 右拖内容右移 ✓（EXP28 符号本来正确，保留）
  - `rotX(+0.1)`：Δy(screen)=+0.107 → 下拖内容下移 ✓（EXP28 是 `-dy` 得 -0.092 反方向，本轮改 `+dy`）
- 惯性：`_vx = v.x*k, _vy = v.y*k`，`CADisplayLink` 按同一 `k` 换算位移，指数衰减 e^-2.4t，方向与拖动一致，<0.02 rad/s 停。
- 360° 轨迹球无极点钳制保留；单指旋转 / 双指缩放互不打架（pan 限 1 指，pinch 需 2 指）。
- 日志：拖动结束一行 `v29 globe rotate dx=<总px> dy=<总px> zoom=<层级>`。

## §5 地球缩放选址

- 打开：`g.zoom = 7`（BHG_ZOOM_MAX），旋转中心=当前选点，图钉=当前坐标，地址/坐标胶囊=当前选点；日志 `v29 globe open zoom=max lat=<lat> lng=<lng>`。
- 范围：`BHG_ZOOM_MIN=1.0`（整球）~ `BHG_ZOOM_MAX=7.0`（最大化当前位置）；`BHG_ZOOM_FULL=2.2` 为「铺满矩形」与「整球」模式分界。
- 双指捏合：`UIPinchGestureRecognizer`，`zoom = clamp(startZoom * scale, 1, 7)` 连续缩放，以球心为锚；结束后日志 `v29 globe zoom=<实值>`。
- 点按选址：按当前 zoom 计算 `R=148*zoom*u`（u=S/360），`sx=(px-cx)/R, sy=-(py-cy)/R, sz=sqrt(1-sx²-sy²)`，`world=M^T·(sx,sy,sz)` 反算 lat/lng；`zoom<2.2` 要求落在球内（d²≤0.96），`zoom≥2.2` 允许整矩形点按；图钉在背面（z≤0.05）或出画隐藏。日志 `v29 globe pick lat=... lng=... zoom=<层级>`。
- 胶囊/提示/关闭键：见 §0 #7；提示行按层级切换文案（最大/中间/最小）。
- 确认：`v29 globe confirm lat=... lng=...` → 写 target、dropPin、地图 region、updateInfo、bar 刷新（`BHVLocBarSetVirtualAddr(...,@"globe")`）→ 回主面板（主卡 hidden=NO / alpha=1 / identity）；取消/✕：`v29 globe cancel` → 不改选点；均打 `v29 globe close`。

## §6 回归红线

- 水波纹：BHVWaterView 整段与 EXP28 逐行一致（仅前缀/注释改 v29）；面板触发点与圈数参数未动。
- bar：EXP28 互动动态代码未改（只改日志前缀 v28→v29），仍只在身边页、居中不飘、长按开面板、点按切换弹窗照旧。
- 主卡 332 宽、圆角 38、dimAlpha=0；长按地图选址、图钉、收藏星、确认存历史、位置/海拔模拟开关语义照旧。
- 无新增宿主 hook；`bd_statusBar_H` 未碰；白块 277→140 等既有模块未改。
- installed=1 日志：`v29 panel install build=076ALBUMCITY29 hasTarget=...`、`v29 bar installed build=076ALBUMCITY29 frame=(...)`。

## §7 v29 日志清单（dylib 实查在位）

`v29 judge`、`v29 glass route=... blur=... tint=0.20 alpha=0.62`、`v29 bar state=...`、`v29 bar anim state=... dur=380`、`v29 panel present ok=1`、`v29 entrance landed dur=... frame=(...)`、`v29 exit done dur=...`、`v29 confirm check`、`v29 hit <name> t=...`、`v29 bubble open kind=... anchorX=... arrowX=... inHierarchy=1`、`v29 bubble close kind=...`、`v29 bubble returned hostAlpha=1.0`、`v29 keyboard shift=...`、`v29 ripple at=... rings=...`、`v29 water frames=... maxA=...`、`v29 water stop (calm)`、`v29 globe open zoom=max lat=... lng=...`、`v29 globe zoom=...`、`v29 globe rotate dx=... dy=... zoom=...`、`v29 globe pick lat=... lng=... zoom=...`、`v29 globe confirm lat=... lng=...`、`v29 globe cancel`、`v29 globe close`、`v29 bar show/hide reason=... topVC=...`。

### 真机测试清单（Arue）

1. 长按顶栏开面板：微透折射（后面列表隐约可见、不是白板、文字可读）。
2. 拨开关：水波纹与 EXP28 一模一样（参数冻结）。
3. 依次点坐标/海拔/历史/收藏：气泡从该选项正下方冒出、箭头对准、主卡不消失（日志 `inHierarchy=1`）。
4. 点返回/✕：气泡缩回，主卡全不透明不顿（`bubble returned hostAlpha=1.0`）。
5. 点地图放大图标键：打开即最大化当前位置、图钉在当前坐标（`globe open zoom=max`）。
6. 右拖/下拖地球：内容跟手同向（`globe rotate dx= dy= zoom=`）。
7. 双指缩小到整球 → 再放大回当前位置（`globe zoom=`）。
8. 各层级点按落图钉（坐标按当前旋转+缩放反算，`globe pick ... zoom=`）。
9. 「确认」回主面板回填；再开地球「取消」不改选点；✕ 同取消。
10. 点「确认位置」对勾收起；进别人主页 bar 隐藏、回身边恢复。

## 已知限制

- 放大层级（zoom≥2.2）球面铺满 360×360 矩形，边缘为矩形硬边（与定版预览 html 一致）；如需圆角/羽化可下一轮加。
- 微透折射用 ultraThin blur alpha 0.62 + 白渐变；若真机某底色下仍偏亮，可只调 `alpha`（0.62）或渐变峰值（0.30），不改布局。
- 地球放大层级网格采样 2°、陆地 18×30 blob，CoreGraphics 每帧重绘；惯性期间 CPU 占用高于整球层级。
- 捏合以球心为锚（非双指中点），与定版预览一致；确认会同时写目标点并刷新 bar，主面板再点确认位置会再写一次历史。
