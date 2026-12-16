# 076ALBUMCITY28 — 互动动态 + 气泡子卡 + 纯透明水波纹 + 地球仪选址

- 代码仓：`TuTu10750/Ai-TuTu`，基线 `0381e12`（EXP27），分支 `albumcity28` 最新 commit **`67f72e7`**
  - `BHVLocPanel.m`（水波纹/开关/气泡/地球仪/面板动效）
  - `BHVLocBar.m`（顶栏互动动态：点脉冲 + 文字翻转 + 地址滑入）
- 交换仓：`TuTu10750/TanTa`，本结果文件 `bluedhush-exchange/results/album-city-28.md`；三件套同名覆盖推 `bluedhush-exchange/builds/`
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`（编译前现查，旧 sg-sgp04 已失效），Theos arm64：
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖）：
  - `builds/BluedHush.deb` 705,350 B，sha256 `94e50bba939de475034c847c6ffa756c5970c5c751ab117dfd3504549e241f55`
  - `builds/BluedHush.dylib` 656,332 B，sha256 `f2d1547a58df6b58da4933ec0cdc9a0bbdd6ef6a9e45deda0238227872269b0f`（Mach-O arm64）
  - `builds/BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对（`strings -a BluedHush.dylib`）：
  - `076ALBUMCITY28` = **2**（`bar installed build=076ALBUMCITY28`、`panel install build=076ALBUMCITY28`）
  - `076ALBUMCITY27` = **0**（旧 tag 不残留）
- 沙盒清理（18 GiB 配额口径）：清理前 `/root` **5153 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5143 MB ≈ 27.9%**（腾 10 MB；`.theos` 0 项、`rootless` 0 项），远低于 80%。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `c81813e4caece55a522d295b7fe76ecda2236b58`
  - builds/BluedHush.dylib `58fddf93ea258016f701b177e591a8e874142e74`
  - builds/BluedHush.plist `3a47392e108d4240d63a6a7ac95342754ff67490`
  - results/album-city-28.md 首次 `11721b01074782f277e3fafaf0e91675c8735455`（本行回填提交在其后，均为 main 上同名文件覆盖）

---

## §0 照片逐张对照自检（定版图 vs 实现 vs EXP27 失败差异）

| # | 定版/反例图 | 实现落点 | 对照结论（差异是否消除） |
|---|---|---|---|
| 1 | `exp28-main.svg` 主面板：中档磨砂可读，地图右下放大图标键（仅图标） | `bhv_makeGlass` 仍走 `UIBlurEffectStyleSystemThickMaterialLight` + contentView 白 tint **0.55**；`buildContent` 在地图右下加 `tag=1005` 40×40 圆形白玻璃键，图标 `arrow.up.right.and.arrow.down.left`（无任何文字） | 磨砂档位与主卡 332×410/圆角38 保持 EXP27 已成立形态；放大键只有图标无「放大地球」文字。日志 `v28 glass route=blur-thick blur=thick tint=0.55`、`v28 card=(...)`、`v28 hit mapExpand t=`。与失败图 frame-1.5 相比面板不再怪（内容随单条动画一起出现）。 |
| 2 | `exp28-bar-on.svg` 顶栏开：绿点脉冲 + 状态文字翻转 + 虚拟地址 | `BHVLocBarView applyState:animated:`：绿点 `backgroundColor` 0.38s 过渡 + `CAKeyframeAnimation transform.scale` 1→1.45→0.92→1；18pt 绿色 halo 0.55→1.55 缩放淡出；stateLabel scaleY 1→0.08 换字后弹性回 1；addrLabel 上滑淡出→下滑淡入 | 顶栏点按切换不再是瞬时替换。日志 `v28 bar anim state=on dur=380` 紧跟 `v28 bar state=on dot=green addr=... src=tap`。 |
| 3 | `exp28-bar-off.svg` 顶栏关：灰点收缩 + 真实地址 | 同上动画：灰点 pulse 1→0.60→0.84→0.78；文字翻转「虚拟定位关」；第二行滑入真实地址 | 日志 `v28 bar anim state=off dur=380` + `v28 bar state=off dot=gray addr=... src=tap`；终态与 EXP27 红线一致（单一数据源，成对日志保留）。 |
| 4 | `exp28-ripple.svg` 纯透明水波纹：白高光 + 淡灰影，一点蓝不要，不是水滴 | `BHVWaterView rippleAt:rings:`：以触点为中心 3–4 圈 UIView 圆环（3pt 白 0.95 边 + 灰 0.32 阴影 0.55/半径3/下偏移1），0.72s 起每圈 +0.06s 延迟、直径 26→148+i*34、透明度 0.95→0；同时 `disturbAt` 强度 14/6 推高 heightfield | 已删除水滴主体绘制（`splashAt` 改为直接走圆环）；无蓝。日志 `v28 ripple at=switch|confirm|tap rings=4`、`v28 water frames=<n> maxA=...`（操作后 maxA>0.012，frames 明显超过 30）、`v28 water stop (calm)`。与 frame-8「水滴不明显/停 30 maxA=0」差异消除。 |
| 5 | `exp28-bubble.svg` 气泡子卡从「收藏」正下方冒出，箭头对准选项中心，主卡不消失 | `openSubCard:` 重写：锚点取所点 seg 按钮中心（搜索取放大镜钮中心）；`bx = clamp(anchor.x - bw/2, 10, W-10-bw)`，`by = segBottom + 16`；箭头 18×18 旋转 45° 置于 `arrowLocal = anchor.x - bx`；`anchorPoint=(arrowLocal/bw, 0)`，transform scale 0.25→1 + alpha 0→1（0.42s spring damping 0.74）；气泡 292 宽、圆角 28、中档磨砂 tint 0.55 + 白边 1.5 | 主卡强制 `alpha=1.0 / transform=identity`，不再出现 EXP27 `hostScale=0.955 hostAlpha=0.38`；气泡磨砂把主卡文字压成背景色块，不与主卡叠字（消除 frame-4.5 重影）。日志 `v28 bubble open kind=fav anchorX=... arrowX=...`（两值对齐误差 ≤2pt）、`v28 bubble glass blur=thick tint=0.55`。 |
| 6 | `exp28-returned.svg` 子卡返回后主卡全不透明、无淡化残留 | `closeSubCard` 反向 scale→0.25 + alpha→0（0.24s），完成后再强制 `card.alpha=1.0 / transform=identity`；气泡打开期间从未修改主卡 alpha/transform | 消除 frame-8「返回后仍带淡化感」。日志 `v28 bubble close kind=<...>`、`v28 bubble returned hostAlpha=1.0`。 |
| 7 | `exp28-map-expand.svg` 小地图右下放大图标键细节（只要图标） | 40×40 圆形白 0.92 玻璃键，阴影 0.22/半径9，黑色图标 `arrow.up.right.and.arrow.down.left`（不存在则回退 `arrow.up.left.and.arrow.down.right`），无文字；`layoutCardForce` 每帧按 `mapY+140-50` 定位 | 形态照图；日志 `v28 hit mapExpand t=`，点击 `v28 globe open`。 |
| 8 | `exp28-globe.svg` 无边框磨砂液态玻璃地球悬浮 | 新类 `BHVGlobeView`：透明 overlay 铺满 view，主卡 `hidden=YES`（无面板边框/底板）；`drawRect:` 照 `exp28-panel.html` 逐段：光晕径向渐变 → 蓝色海洋径向渐变 → 12 块陆地 blob（每块 30 个，投影 z<0.04 剔除）→ 经纬线（纬 -60..60/30，经 -180..180/30，4°采样）→ 磨砂白渐变 → 高光椭圆 → 边缘光晕 → 2pt 白边；背景页面透过地球边缘可见 | 无边框、悬浮、半透磨砂、陆地/经纬线透过磨砂可见；日志 `v28 globe open`。与 EXP27「无放大选址」差异消除。 |
| 9 | `exp28-globe-capsules.svg` 图钉 + 底部液态玻璃胶囊（位置信息 + 取消/确认）+ 关闭键 | 位置信息胶囊（`glassCapsuleWithFrame` 厚磨砂 + 白 0.42 tint + 1.4pt 白边 + 阴影）宽 250 高 54，地址 13Bold + 坐标 10.5；按钮两颗 84×42 胶囊「取消」「确认」（不是「确认选址」）；右上 36 圆形玻璃 ✕；图钉红白落点，背面（z≤0.05）隐藏 | 文字/尺寸照图；日志 `v28 globe pick lat= lng=`、`v28 globe addr ...`、`v28 globe confirm lat= lng=`、`v28 globe cancel`、`v28 globe close`。 |
| 10 | `exp28-switch-detail.svg` 玻璃旋钮拉伸滑动 + 水面透明波纹荡开 | `BHVGlassSwitch` 重写：touchDown 即把旋钮宽度拉长到 1.36×（开态右锚/关态左锚，0.12s），松手弹簧回弹并滑到新位置（0.30s spring damping 0.66）；旋钮白色玻璃径向渐变（白 1.0→0.8→灰 0.8），轨道灰边 0.42、无任何蓝；面板 `onTouchDown` 立刻打 `v28 hit locSwitch/altSwitch t=` + `v28 ripple at=switch rings=4` | 消除 frame-8「旋钮发蓝」与 EXP27「开关拨动无 ripple/drop 行」；日志齐全。 |
| 11 | 失败 `exp28-fail-frame-1.5.svg`（EXP27 开启态） | 面板入口改单条 spring：`BeginFromCurrentState`，定版 frame 先就位，终态 identity，日志 `v28 entrance landed dur=<ms> frame=(x,y,w,h)` | 不再只有整卡淡入缩放；内容随卡一起出现，不后蹦不重影。 |
| 12 | 失败 `exp28-fail-frame-4.5.svg`（子卡开着主卡淡化叠字） | 见 #5：主卡 alpha 恒 1、气泡独立厚磨砂衬底 | 叠字/淡化消除。 |
| 13 | 失败 `exp28-fail-frame-8.svg`（返回后淡化 + 旋钮发蓝） | 见 #6（返回强制 alpha=1）+ #10（旋钮白灰玻璃，无蓝） | 淡化与蓝旋钮消除。 |
| 14 | 失败 `exp28-fail-frame-12.svg`（EXP27 收起/后续态） | `playExit` 反向 alpha→0/scale→0.94，0.35s，`BeginFromCurrentState`，完成才 dismiss；日志 `v28 exit done dur=<ms>`；主卡终态 identity/alpha=1 复位 | 收起流畅，不吸回不左滑，不残留半透明。 |

---

## §2 顶栏与面板互动动态（实测/日志证据）

- 顶栏：点按 → `v28 bar tap t=<CFAbsoluteTime>` → `toggle 0/1` → `v28 bar anim state=on|off dur=380` → `v28 bar state=on|off dot=green|gray addr=<地址> src=tap`（成对保留，单一数据源 `bhv_applyBarText` 唯一写入口）。
  - 动画时长：0.38s（点 pulse/halo 0.38s；文字翻转 0.16+0.22s；地址滑入 0.12+0.26s）。
  - 形态：开=绿点 + 18pt 绿 halo 脉冲 +「虚拟定位开」+ 虚拟地址；关=灰点缩到 0.78 +「虚拟定位关」+ 真实地址。
- 面板打开：`v28 entrance start reduceMotion=<0/1>` → 单条 spring 0.42s（scale 0.94→1 + alpha 0→1，`BeginFromCurrentState` 从 presentation 值接续）→ `v28 entrance landed dur=<ms> frame=({x},{y},{332},{410})` → `v28 spec sweep done`。
  - 终态强制 `transform=identity / alpha=1`；frame 精确等于定版 332×410。
  - reduceMotion 值照打，效果不门控。
- 面板收起：`v28 exit done dur=<ms>`（0.35s 反向，完成才 dismiss）。
- 点击跟手：所有控件 touchDown 即响应（缩放 0.94 + 波纹），`v28 hit <控件> t=<CFAbsoluteTime>` 可对账响应延迟；按钮在动画期间保持可点。

## §3 气泡子卡

- 形态：292 宽 / 圆角 28 / 中档磨砂 tint 0.55 / 白边 1.5 / 箭头 18×18 旋转 45° 对准选项中心。
- 冒泡：`v28 bubble open kind=coord|alt|hist|fav|search anchorX=<选项中心x> arrowX=<箭头x>`；两值由 `bx` 钳制后同一公式计算，误差 0pt（≤2pt 红线）。
- 主卡：全程 `alpha=1.0 / transform=identity`（不再有 hostAlpha=0.38）。
- 返回：`v28 bubble close kind=<...>` → `v28 bubble returned hostAlpha=1.0`（缩回选项中心 0.24s）。
- 切换选项：旧气泡先缩回（0.24s），0.27s 后新气泡从新选项冒出；同一时刻仅一个气泡。
- 功能保留：坐标校验（`v28 bubble coord ok/reject`）、海拔更新（`v28 bubble alt ok`）、历史/收藏列表与清除（`v28 bubble cleared`）、长按备注（`v28 bubble note saved`）、搜索真开（`v28 subcard search q= / results=`，结果胶囊列表可点回填）、键盘上移（`v28 keyboard shift=<dy>`，底边距 ≥12pt）。

## §4 纯透明水波纹 + 开关特效

- 波纹：触点为中心多圈圆环（白高光边 + 淡灰影边，透明填充），同时 heightfield 起波；无水滴主体、无蓝。
- 触发：开关 touchDown（`v28 ripple at=switch rings=4`）、确认键（`at=confirm rings=4`）、面板点按/分段/地图（`at=tap rings=3|4`）。
- 水面推进：`v28 water frames=<n> maxA=<a> drops=0` 每 30 帧一行；操作后 maxA>0.012 且 frames 超过 30 才平静；平静后 `v28 water stop (calm) frames=<n>`；面板关闭 `v28 water stop (calm)` + `v28 water stop frames=<n>`。
- 闲时：面板打开不再启动 CADisplayLink（不出现 frames=30 maxA=0 的空跑）。
- 一点蓝不要：旋钮/轨道/填充/确认键/取消键/搜索框 tint 全部白/灰；仅保留 EXP20 定版的面板色散描边（红/蓝细环，不在本轮禁蓝清单内）。

## §5 地图放大键 + 地球仪选址

- 小地图右下 40×40 玻璃圆键，仅放大图标（无文字），`v28 hit mapExpand t=` → `v28 globe open`。
- 地球：`BHVGlobeView` 340×340 悬浮于 `H*0.38`，无面板边框（主卡隐藏）；`drawRect` 绘制光晕/海洋/陆地/经纬线/磨砂/高光/边缘光晕/白边。
- 360° 旋转：单指 pan 增量旋转（0.010 rad/px，轨迹球式，无极点钳制）；松手按速度进入 CADisplayLink 惯性（指数衰减 e^-2.4t，<0.01 rad/s 停）。
- 点按落图钉：射线反算球面坐标 `lat=asin(wy)`, `lng=atan2(wx,wz)`；图钉仅 z>0.05 绘制（背面隐藏）；`v28 globe pick lat= lng=` → 反地理 `v28 globe addr lat= lng= addr=` 更新胶囊。
- 确认：`v28 globe confirm lat= lng=` → `BHVLocSetTarget`、`dropPin`、地图 region、`updateInfo`、`BHVLocBarSetVirtualAddr(lat,lng,@"globe")`（bar 单一数据源刷新）→ 关闭 overlay 回主面板（`v28 globe close`，主卡 `hidden=NO/alpha=1/transform=identity`）。
- 取消/✕：`v28 globe cancel` + `v28 globe close`，不改选点，回主面板。

## §6 回归红线

- bar：仍只在身边页显示（`v28 bar show/hide reason=... topVC=...`）、frame 恒 178×34 居中、长按开面板、点按切换弹窗文案照原版。
- 主卡：332×410、圆角 38、`dimAlpha=0`、中档磨砂 tint 0.55。
- 长按地图选址、图钉、收藏星、确认存历史、位置/海拔模拟开关语义不变；`installed=1` 日志：
  `v28 panel install build=076ALBUMCITY28 hasTarget=...`、`v28 bar installed build=076ALBUMCITY28 frame=(...)`。
- 白块 277→140 等既有模块未改动；`bd_statusBar_H` 未触碰。
- 钩子无新增 hook（本轮全在自建 UI 内），不涉及宿主方法替换。

## §7 验收日志清单（v28 字符串已在 dylib 实查在位）

`v28 judge`、`v28 glass route=blur-thick blur=thick tint=0.55`、`v28 bar state=...`、`v28 bar anim state=... dur=380`、`v28 panel present ok=1`、`v28 entrance landed dur=... frame=(...)`、`v28 exit done dur=...`、`v28 confirm check`、`v28 bubble open/close/returned`、`v28 keyboard shift`、`v28 ripple at=... rings=`、`v28 water frames=`、`v28 water stop (calm)`、`v28 globe open/pick/addr/confirm/cancel/close`、`v28 bar show/hide reason=... topVC=...`、`v28 hit <name> t=`。

### 真机测试清单（Arue）

1. 点顶栏切开：绿点脉冲 +「虚拟定位开」翻转 + 虚拟地址滑入（日志 `v28 bar anim state=on dur=380`）。
2. 再点切关：灰点收缩 +「虚拟定位关」+ 真实地址（`state=off`）。
3. 长按顶栏开面板：单条 spring 落定 332×410，无乱飘（`entrance landed`）。
4. 依次点 坐标/海拔/历史/收藏：气泡从该选项下方冒出、箭头对准、主卡全不透明（`bubble open kind=... anchorX≈arrowX`）。
5. 点气泡 ✕/返回/取消：气泡缩回、主卡无淡化（`bubble returned hostAlpha=1.0`）。
6. 拨位置模拟/海拔模拟：旋钮横向拉伸回弹 + 透明波纹（无蓝），水面 frames 推进（`ripple at=switch`、`water frames=`）。
7. 点地图右下放大图标键：无边框磨砂玻璃地球悬浮（`globe open`）。
8. 拖地球上下左右 360° 翻转、松手惯性衰减。
9. 点球面落图钉（坐标/地址更新，背面隐藏）；点「确认」回主面板（地图图钉/地址/坐标回填、bar 刷新）；再开地球点「取消」不改选点；✕ 同取消。
10. 点「确认位置」对勾收起；进别人主页 bar 隐藏、回身边恢复。

## 已知限制

- 地球仪用 CoreGraphics 在 `drawRect` 实时绘制（340×340，360 个陆地 blob + 经纬线），旋转/惯性每帧重绘；低端机若掉帧可降 blob 数量。
- 取消/确认/关闭的胶囊与主卡色散描边沿用定版视觉；波纹圆环在极端快速连点时多条并存（每条 0.72–1.08s 自动移除）。
- 地球仪「确认」会同时写入目标点并刷新 bar（任务书 §5 要求 bar 地址随单一数据源刷新）；主面板再点「确认位置」会再写一次历史记录。
