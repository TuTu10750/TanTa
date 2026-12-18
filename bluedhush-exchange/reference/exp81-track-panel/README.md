# EXP81 追踪面板参考图（防走样）

这是追踪面板（空壳），v6 定版预览。Arue 已确认形态，EXP81 已编译进插件（076ALBUMCITY81）。

## 每张看什么
- `track-open.svg`：展开态。布局看这张——标题「追踪」+橙色「未接入」徽标+✕、状态副文「空壳面板 · 只记本地偏好 · 不发请求 · 不算坐标」、底部四行开关 位置追踪/物理追踪/快速定位/fold 精确坐标（试验）。卡宽 300、圆角 38、居中悬浮、周围无遮罩宿主透出。
- `track-on.svg`：开关态。物理追踪与 fold 同时开（fold 独立不参与三模式互斥），底部 toast「「fold 精确坐标」已记偏好 · 未接入」。
- `track-closed.svg`：收起态。点空白/✕收起后回到身边页，只剩悬浮球。
- `widget.html`：互动预览源码，浏览器打开可点球展开、摸面板看水波纹、拨开关、点空白收起，动效节奏以它为准。

## 材质制作（参照锚点：虚拟定位面板）
- 虚拟定位面板是 Minis 经手制作的，材质参照锚点就是它（BHVLocPanel.m 的 bhv_makeGlass / bhv_applyEdgeFringe / BHVWaterView / BHVGlassSwitch / BHVLocSweepOnce），追踪面板直接复用这套函数。痒了么面板 Minis 没接触过，不要拿它当参照。
- 只仿材质、面板动效、触摸动效；布局是追踪自己的，不要照抄虚拟定位面板的搜索行/地图区/信息卡/大确认按钮。
- 玻璃：渐变 rgba(255,255,255,.34→.16→.26)、ultraThin blur alpha 0.62、斜向反射带 0.28→0→0.14；边缘红 1.6px/蓝 3.2px 色散 + 白内高光 1.2px；深字 + 白色柔光阴影保可读。
- 面板动效：展开 .42s spring damping .88/vel .25、scale .94→1、origin 中心；收起 .35s easeIn scale→.94 alpha→0；高光入场完成后 .5s 扫过、宽=卡宽 50%、alpha 0/.16/0、裁圆角内。
- 触摸动效：触摸面板任意处水波纹 3 环、拨开关 4 环，逐环 d0=26+i·6→d1=148+i·34、dur=.72+i·.12s、delay=i·.06s、白高光边无蓝；开关 56×33，knob .30s spring damping .66/vel .6、按压拉伸 1.36× .12s、track 白 .26→.42（无绿）；按钮按压 .08s scale .94/alpha .86、松开 .20s spring .6/.5；toast .22s 淡入、停 1.3s、.22s 淡出。动效无视减弱动态。
- 开关语义：位置/物理/快速三模式互斥（再点已开的全关），fold 精确坐标（试验）独立默认关；只存本地偏好（BHTrackModeLocation/Physical/Instant、BHTrackFoldCoord）并 toast 提示未接入。
- 入口：定位分类第二项「追踪›」（与「虚拟」并排），点开面板；入口 key BHKeyTrackPanel 只开面板不作功能开关。
