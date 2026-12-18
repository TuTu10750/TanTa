# EXP82 追踪两面板图纸说明（给 Minis）

这是追踪功能的两块面板 + 主页入口的图纸。形态以标注图为准、文字为辅；互动形态打开 `widget.html` 亲手点完整流程（主页单按钮 → 小悬浮窗 → 结果悬浮面板）。

材质参照锚点是**虚拟定位面板**（Minis 经手制作的那套：`BHVLocPanel.m` 的 `bhv_makeGlass` / `bhv_applyEdgeFringe` / `BHVWaterView` / `BHVGlassSwitch` / `BHVLocSweepOnce`）。痒了么面板 Minis 没接触过，不作参照。

## 文件清单

| 文件 | 看什么 |
|---|---|
| `annot-home.svg` | 标注图 ①：主页单按钮 |
| `annot-loading.svg` | 标注图 ②：小悬浮窗（加载态） |
| `annot-result.svg` | 标注图 ③：结果悬浮面板（落地推水帧） |
| `state-home.svg` / `state-loading.svg` / `state-result.svg` | 三态原图（无标注） |
| `widget.html` | 互动预览源码，浏览器打开可点完整流程 |

## 图 ① 主页单按钮（annot-home.svg）

1. **已开启演示排**（仅预览用，插件里没有）：模拟追踪面板三模式互斥开关的开启状态。插件里读 EXP81 追踪面板偏好 `BHTrackModeLocation / BHTrackModePhysical / BHTrackModeInstant`。
2. **主页追踪按钮**：个人主页只出现开启模式那一项的按钮（位置追踪 / 物理追踪 / 快速定位），三模式互斥、开启一个另外两个自动关闭；无开启则主页无此按钮。位置在关注/聊天按钮行、关注按钮左侧（宿主 `BDHomePageHeaderView` 的 `followBtn` / `chatBtn` 同行，hook 其 `layoutSubviews`，类型编码 `v16@0:8`）。按钮名 = 开启模式名，白字、白 0.28 底、胶囊圆角、高 = followBtn 高。
3. **关注 / 聊天**：宿主原按钮，不动。

对应源码：`BHVLocPanel.m` 的 `bh_track_home_layout` / `bh_home_header_layout` / `BHTrackResultInstall`；开关变化后 `bh_track_home_refresh_all` 刷新主页按钮。

## 图 ② 小悬浮窗（annot-loading.svg）

点主页按钮出现，居中悬浮玻璃卡 300×246、圆角 38。约 1.6 秒后切结果面板；取消/点空白中断收起。

1. **标题**：模式名（位置追踪 / 物理追踪 / 快速定位，面板一样、名字区分），19 粗体居中。
2. **副文**：「隐藏距离处理 · UID ——」12 次级灰居中（占位）。
3. **菊花**：34×34 加载指示。
4. **状态文**：「正在验证候选位置…」14 居中。
5. **取消大按钮**：全宽胶囊高 48，白 0.6 底、蓝边框、16 粗体；按压 scale .94 / alpha .86（.08s），松开弹簧回弹（.20s damping .6）。
6. **玻璃卡本体**：材质见下「材质与动效参数」。

对应源码：`BHVLocPanel.m` 的 `BHTrackFlowController showLoadingForMode:`。

## 图 ③ 结果悬浮面板（annot-result.svg）

四边留边圆角玻璃卡悬浮（不贴底半屏），宽 min(348, 屏宽−20)、高 440、圆角 38。

1. **标题**：「◎ 对方位置 · 模式名」17 粗体左对齐，模式名随开启模式区分。
2. **关闭胶囊**：84×32，白 0.6 底蓝边框；点空白同样收起。
3. **状态胶囊**：「✓ 精确收敛 · 残余—— · 东—— 北——」占位，白 0.88 底、蓝边框、12 粗体，地图左上。
4. **目标图钉 + 落地水波**：红图钉「目标位置」，果冻落钉 + 落地推水（时序见下）。
5. **坐标胶囊**：「——, ——」占位，地图左下。
6. **定位到此**：底部三按钮之一，蓝字；点击 toast「定位到此 · 未接入」。
7. **空降地图**：底部三按钮之二；toast「空降地图 · 未接入」。
8. **重新解算**：底部三按钮之三；toast 后重演果冻落钉 + 落地推水。
9. **玻璃卡边缘**：红/蓝色散边 + 白内高光，圆角 38；地图区在卡内（示意路网：色块 + 白路 + 河，圆角 26，无真实地名坐标）。

对应源码：`BHVLocPanel.m` 的 `BHTrackFlowController showResult` / `makeMapWithFrame:` / `playPinDrop` / `landPush`。

## 果冻落钉时序（playPinDrop）

结果面板展开后延迟 .30s，图钉总时长 1.15s，变换原点在钉尖：

- 0–46%：从上方 196px 加速落下，纵向拉伸 scale(.94, 1.10)，14% 前淡入；
- 54%：触地果冻压扁 scale(1.18, .72)；
- 66% / 76% / 86% / 93%：回弹 −17px、压 scale(1.08, .88)、−6px、scale(1.03, .96) 衰减停稳。
- 落点阴影同步：高空 scale .35 淡 → 触地 .92 → 压扁瞬间胀 1.25 → 跟随收放 → 停 scale 1。

## 落地推水（landPush，触地帧 = 延迟 + 529ms）

- 地图内 4 圈涟漪以落点为中心扩散，逐环参数同面板水波纹：d0=26+i·6 → d1=148+i·34，dur=.72+i·.12s，delay=i·.06s，alpha .95−i·.12 → 0。
- 面板水被推动：水面涟漪 4 环（`BHVLocWaterRipple`）+ 高光环扩散到 620px 淡出（.95s）+ 高光扫过（`BHVLocSweepOnce` .5s alpha .16）。
- 地图轻晃 .85s 衰减（位移 ≤2.5px）；面板本身不动、不位移；没操作时平静、不持续流动。

## 材质与动效参数（与虚拟定位面板同源）

- 玻璃：渐变 rgba(255,255,255,.34→.16→.26) + blur(9px) saturate(2.2)（`bhv_makeGlass`），边缘红/蓝色散 + 白内高光（`bhv_applyEdgeFringe`），阴影 rgba(15,31,69,.32) y22 模糊 44。
- 展开 .42s spring damping .88 / vel .25，scale .94→1、alpha 0→1，原点中心；收起 .35s ease-in scale→.94。
- 高光入场完成后扫过 .5s，宽 = 卡宽 50%，alpha 0/.16/0。
- 触摸水波纹：点按面板 3 环、开关/落钉 4 环，逐环参数见上；水面 `BHVWaterView`。
- 按钮按压 scale .94 / alpha .86（.08s），松开 .20s spring damping .6 / vel .5。
- toast .22s 淡入、停 1.3s、.22s 淡出。
- 动效不门控减弱动态（reduceMotion 常开环境照做）。

## 数据状态

两面板为 UI 壳占位：状态/坐标/UID 均为占位文案，底部三按钮 toast 未接入，不发请求、不算坐标。入口日志 `[BHTrack] 入口 … build=076ALBUMCITY82`。
