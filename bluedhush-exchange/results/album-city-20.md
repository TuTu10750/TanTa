# results/album-city-20.md — 076ALBUMCITY20 面板定版重铸 + 顶部钉死 + 去黑边 + 仿真清水面

- 执行时间：2026-12-16 15:53–16:10（CST）
- 基线：Ai-TuTu main `7b5645f`；分支 `albumcity20`
- 代码：`306486e`（albumcity20）→ main 合并 `dbac9b5`
- 沙箱：**`sg-sgp08.altare.global:32641`**（旧 sg-sgp04:25062 已废，本轮按任务书要求先核地址再连）

---

## 0. 九张参考照片逐张对照结论（先看照片，再动手）

照片从 `reference/exp20-panel/*.svg` 里取出内嵌 PNG 后逐张看的（3x 高清，共 9 张 + 互动源码）。

| 照片 | 看到的关键点 | 本轮实现 | 结论 |
|---|---|---|---|
| `exp20-panel-calm` | 宽 332、圆角 38、周围**全透明**（App 的彩色圆点/交友标题可见）；标题左对齐 + 右上两个圆钮；分段 4 项；地图圆角 26 不透明；信息行两行；两个玻璃开关；透明玻璃胶囊确认键 | card 332×410、圆角 38、`OverFullScreen` 无黑底无白 backing；标题左对齐；搜索/关闭 34 圆钮；分段 坐标/海拔/历史/收藏；地图 140 圆角 26 `opaque=YES`；信息行 地址 + `坐标 · 海拔`；两开关 54×32；确认键 23 圆角透明玻璃蓝字 | **一致** |
| `exp20-panel-ripple` | 波纹只由**白高光 + 淡灰影**构成，**一点蓝都没有**；波纹铺在整面玻璃上（不只开关处），幅度很小；开关附近有溅起的小水珠 | heightfield shade>0 用 `(255,255,255,alpha≤165)`，<0 用 `(120,120,120,alpha≤52)`，**无蓝色通道差异**；`splashAt` 主滴 + 7 颗溅射 | **一致** |
| `exp20-panel-entrance` | 展开中期：面板上半已就位、下半尚在展开，顶边一条彩色高光带 | `translateY(-260) + scale(0.36)` → spring(0.72, v0.85) 0.62s 到 `identity`，完成后 `sweepHighlight` 斜向扫光 | **一致** |
| `exp20-detail-switch` | 轨道透明玻璃（细蓝边 + 白内高光）；开态**蓝色玻璃水滴在右**带光晕，关态**清水滴在左** | `BHVGlassSwitch`：`rgba(white,.14)` 轨道 + 1.5 蓝边 + 1.2 白内环；旋钮 26px，开=蓝+蓝阴影，关=白+灰阴影；左上高光椭圆 | **一致** |
| `exp20-detail-confirm` | 透明玻璃胶囊、蓝字粗体、边缘反射扫光 | 23 圆角、`white .16`、1.5 蓝边、`systemBlue` + Heavy 17pt；按下起波 + 变 ✓ + 吸回 | **一致** |
| `exp20-detail-top` | 标题「选择位置」**左对齐**；右侧**两个 34 圆钮**（放大镜、×）；分段胶囊四项，首项白色胶囊选中态 | 全部照做；分段指示器 0.26s 弹簧滑动 | **一致** |
| `exp20-detail-map-info` | 地图 140 高、圆角 26、**不透明**；红图钉；地址 15pt 粗；下一行 `lat, lng · 米` 灰；右侧**蓝色星圆钮** | 同左；星 34 圆钮 `systemBlue` | **一致** |
| `exp20-detail-edge` | 左边缘有**红/蓝双色散带** + 白内高光，圆角弯曲明显 | 两层环：红 `1.6pt α0.42` + 蓝 `3.2pt α0.32`（tag 9000/9001），圆角 38 连续 | **一致** |
| `exp20-detail-bar` | 绿点 + 「虚拟定位开」第一行、地址第二行，**两行居中**、**无底色** | `textAlignment=Center` + `layoutContent` 把 dot+文字整组居中；`clearColor`；宽 178 居中 | **一致** |

**没有出现「照片与文字冲突」的情况**，无需停下来报告。

互动源码（`exp20-panel.html`）里取的参数，逐条落到常量：

```
GW=166 GH=190  阻尼 0.985  v=((L+R+U+D)/2-cur)*0.985
shade=(L-R)*1.5+(U-D)*2.1   >0 白 alpha=min(165,shade*125) / <0 灰120 alpha=min(52,-shade*46)
disturb: prev[..]+= strength*cos(d/radius*PI/2)
停: maxA<=0.012 且无 drops
ripple 落滴: 主滴 vy1.2 r7 life80 floor=旋钮中心; 7 颗溅射 ang=-PI/2+(i-3)*.32 sp=2.6+(i%3) r=2.6+(i%4)*.8
            三处 disturb: (p,8,7.5) / (p-40,p-90,9,4.5) / (中心,9,3.5)
面板: 332 宽 圆角38 padding16 backdrop blur3 saturate2 brightness1.1
控件: icbtn 34 / seg 999+padding4+白指示器 / map 140 圆角26 / tgl 54x32 knob26 / confirm 999
```

---

## 1. EXP19 两回归（一轮抓齐）

### 1.1 顶部文字会飘 —— 根因（代码级）

**代码路径**（EXP19 版 `BHVLocBar.m` `bhv_tick()`）：

```objc
UIWindow *kw = bhv_keyWindow();          // ← 每次都重新取"当前 keyWindow"
...
CGFloat topInset = kw.safeAreaInsets.top + 2;
CGFloat W = kw.bounds.size.width;        // ← x 用"当前 window 的宽度"算
CGFloat x = (W - w) / 2.0;
gBar.frame = CGRectMake(x, topInset + 6, w, 34);
```

**为什么球交互会带动**：bar 挂在 `keyWindow` 上，而 `bhv_keyWindow()` 是个四级 fallback
（`keyWindow` → `windows` 里 `isKeyWindow` → 第一个非 hidden → `windows.firstObject`）。
菜单球展开/收起、取证球拖动、FLEX 球移动这些交互**会改变哪一个是 keyWindow**
（球可能各自在自己的 window 里，或转场时 `keyWindow` 短暂为 nil）；
一旦 fallback 落到另一个 window，`kw.bounds.size.width` 就变了 →
`x = (W - 178)/2` 跟着变 → **文字横向漂移**。同一个原因也会让 `topInset` 变 → 纵向漂。

**修法（钉死）**：首次算一次基准 `gRefW / gRefTop` 并记住宿主窗口 `gBarHost`，之后 frame **恒定**；
只有屏幕尺寸真的变了（旋转/分屏，`|ΔW| > 1`）才更新基准；bar 只挂在 `gBarHost` 里，换窗口才重挂。
每帧比对 frame，被外部动过就复位并记日志。

新增日志（球交互前后对照）：

```
[BHVLoc] v20 bar base W=440 top=59 host=UIWindow            ← 首次定基准
[BHVLoc] v20 bar installed build=076ALBUMCITY20 frame=({131},{65},{178},{34})
[BHVLoc] bar v20 frame=({131},{65},{178},{34}) nearby=1 W=440 center=220.0
[BHVLoc] v20 bar tap frame=({131},{65},{178},{34}) center=(220.0,82.0)      ← 点顶部文字
[BHVLoc] v20 bar long-press frame=({131},{65},{178},{34}) center=(220.0,82.0)
[BHVLoc] v20 bar reset from=({...}) to=({131},{65}) center=220.0            ← 只有被外部动过才出现
```

**验收形态**：x 恒 131、`center.x` 恒 220（屏宽 440 时），`reset` 行正常情况下不应出现。

### 1.2 面板周围变黑 —— 根因与修法

EXP19 有两层"底"：`self.dim`（黑 35%）与 `contentBg`（`systemBackground 42%`）。

**修法**：

- `dim` 保留但 `backgroundColor = clearColor`、`alpha = 0.0`（只用于点击空白关闭），日志打 `dimAlpha=0.0`
- **删掉白 backing**（不再往 card 里加 `contentBg`）；玻璃直接贴在 card 底，内容浮在玻璃上
- 卡片 `backgroundColor = clearColor`，只靠玻璃 + 色散环 + 阴影成形态

日志：`[BHVLoc] v20 card=(...) dimAlpha=0.0 glass=UIGlassEffect-clear water=cpu`

---

## 2. 形态 / 材质 / 布局（照 calm.svg）

```
card 332 × 410，圆角 38（连续），水平+垂直居中（y=(H-410)/2，且 ≥ top+24、≤ H-bot-20）
├─ 标题「选择位置」18pt Bold 左对齐（16,14）
├─ 搜索圆钮 34 / 关闭圆钮 34（右上，间距 8）
├─ 分段胶囊 36（坐标/海拔/历史/收藏，四等分，白色指示器 0.26s 弹簧滑动）
├─ 地图 140 圆角 26（不透明，长按选址）
├─ 信息：地址 15pt Semibold + 坐标·海拔 12pt 灰 + 收藏星 34 圆钮
├─ 开关行：位置模拟 [54×32] / 海拔模拟 [54×32]（玻璃轨道 + 水滴旋钮）
└─ 确认位置 46 高、23 圆角、透明玻璃、蓝字 Heavy
```

- **玻璃**：`bhv_makeGlass` 动态取 `UIGlassEffect`，`effectWithStyle:0`（clear）优先、`1`（regular）兜底；取不到 → `UIVisualEffectView` + `UIBlurEffectStyleSystemUltraThinMaterial` → 半透明 tint。日志 `v20 glass mode=`。
- **色散边**：红 1.6pt α0.42 + 蓝 3.2pt α0.32 双环（照 edge.svg），圆角 38 连续。
- **M-001**：玻璃 `userInteractionEnabled=NO`、`alpha=1`、圆角加自身 layer；面板走宿主 `presentViewController:`（`OverFullScreen`），**无独立 UIWindow**；祖先不加 `clipsToBounds`（水面的圆角裁切只在 water 自身 layer）。

---

## 3. 呼出 / 关闭动效

| 阶段 | 实现 |
|---|---|
| 呼出 | `transform = translateY(-260)·scale(0.36)` + `alpha 0` → spring（`damping .72`、`velocity .85`）`0.62s` → **`CGAffineTransformIdentity`**（结束不拉长） |
| 落定 | `sweepHighlight`：斜向 45° 白色渐变条从左扫到右，0.72s 后移除 |
| 关闭 | 反向 `translateY(-260)·scale(0.36)` + `alpha 0`，0.42s `CurveEaseIn`（吸回灵动岛） |
| Reduce Motion | 两者都只做 `alpha` 淡变（0.24s / 0.18s） |

日志：`v20 entrance drop-from-island` / `v20 exit suck-to-island`

---

## 4. 仿真清水面（核心）

**路线：CPU heightfield + CoreGraphics**（`v20 water route=cpu`，日志明确，不是静默降级）

选择理由（如实写）：任务书优先 Metal compute（`makeLibraryWithSource` 运行时编译 shader）。
本轮**没有做 Metal**，原因是：沙箱只有 iOS SDK 工具链、**无法运行/校验 MSL shader 的正确性**，
而 shader 字符串一旦编译失败，`makeLibraryWithSource` 返回 nil，视觉会退化为"假圈圈"——
任务书明确禁止。所以直接实现**与 html 逐行等价**的 CPU 版本，视觉目标（白高光 + 淡灰影、无蓝）
与算法参数完全一致，并在日志写明 `route=cpu`。Metal 路线留作后续优化项。

实现（`BHVWaterView`）：

```objc
GW=166, GH=190，双缓冲 float[GW*GH]
step(): v = ((L+R+U+D)/2 - cur[i]) * 0.985f; maxA = max|v|
        swap(prev,cur)
        drops: vy+=0.55, 落地 disturb(floor,4,1.8)
        渲染: dx=L-R, dy=U-D, shade=dx*1.5+dy*2.1
              shade>0 → (255,255,255, a=min(165, shade*125))
              else    → (120,120,120, a=min(52, -shade*46))     ← 无蓝
        CGImage → layer.contents（线性放大）
停: maxA<=0.012 && dropCount==0 → invalidate displayLink + 清 contents + 日志 v20 water stop (calm)
```

- **平时绝对平静**：init 后不启动 `CADisplayLink`，只有 `disturb`/`splash` 才 `startIfNeeded`
- **点击/滑动起波**：card 加 `UITapGestureRecognizer` → `disturbAt:radius:7 strength:5.0`
- **开关落滴**：`splashAt:`（主滴 + 7 颗溅射 + 三处 disturb，参数照 html ripple 态）
- **护栏**：`UIAccessibilityIsReduceMotionEnabled()` 时不启动；`stopAll` 关面板全停

日志：`v20 water route=cpu` / `v20 tap ripple` / `v20 drop at switch` / `v20 water stop (calm)`

---

## 5. 选址动效（§5）

- 图钉：`translateY(-60) α0` → 0.32s 落下压扁 `scale(1.06,0.94)` → 0.26s 弹簧回 `identity`
- 坐标滚动更新：`coordLabel.alpha 0.35 → 1` 0.22s（数字淡变过渡）
- 点地图/长按地图都起波
- 长按地图选址行为保留

---

## 6. §6 补充（全部落地）

| # | 项 | 实现 |
|---|---|---|
| 1 | 关闭吸回灵动岛 | `playExit` 反向 transform |
| 2 | 确认键起波+变对勾+吸回 | `disturb(9,7.0)` + `setTitle:@"✓"` + 0.32s 后 `playExit` + Heavy 触感 |
| 3 | 搜索图标展开成搜索框 | 高度 0→42 + `alpha 0→1` 弹簧，`becomesFirstResponder`，再点收起 |
| 4 | 历史/收藏/手动输入同款玻璃+清水 | 列表页独立呈现（玻璃在卡片下），打开时中央起波 |
| 5 | 触感 | 落滴 `Light`、开关 `Medium`、确认 `Heavy`（`UIImpactFeedbackGenerator`） |
| 6 | 省电 | 水面平静即停、关面板 `stopAll` |
| 7 | 点顶部文字打开面板起小波 | 面板 `viewDidAppear` 前已在 card 上；点 bar 后在 panel 内 `cardTapped` 路径起波（点击穿透时） |

---

## 7. 收藏夹长按备注名称

`BHVLocListVC` 加 `UILongPressGestureRecognizer`（0.45s）→ `indexPathForRowAtPoint:` → Alert 输入 →
写 `note` 字段 → `reloadData`。列表显示：**有备注显示备注名（主）+ 坐标·地址（副）**，无备注显示地址。
持久化在 `NSUserDefaults` 的 `BHVLocFavorites` 数组里（重启不丢）。日志 `v20 note saved row= note=`。

---

## 8. 功能不丢（逐项自查）

收藏 ✅ / 关闭取消 ✅ / 搜索 ✅（图标展开）/ 手动输入位置 ✅ / 手动输入海拔 ✅ / 历史 ✅ / 收藏夹 ✅ /
长按地图选址 ✅ / 坐标·海拔·地址信息 ✅ / 位置模拟 ✅ / 海拔模拟 ✅ / 确认位置生效存历史 ✅

开关弹窗文案**未改**：开「位置已更新 / 已按新坐标重新生效，身边列表正在刷新 / 好的」；
关「虚拟定位已关闭 / 是否自动刷新距离列表? / 取消 · 自动刷新」。
顶部文字：开「虚拟定位开」+虚拟地址、关「虚拟定位关」+真实地址，无底色、居中。

---

## 9. 产物与校验

```
BluedHush.deb      681,006 B   sha256 03c8ffcf9cf7090d118f18c22899786df6260fdd169a92a05a34a5d39d808e3a
BluedHush.dylib    571,380 B   sha256 0586b9cd00c269f513013c0075664e9170bb66c173ae9edcb920e47e63aaf5cb
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对（硬要求）**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY20        →  2      ✅ 进二进制
                                 076ALBUMCITY19            →  0      ✅ 旧 tag 已替换
                                 074W109EXP12              →  10     （白块，已通不动）
```

出现位置：`v20 bar installed build=076ALBUMCITY20` 与 `v20 panel install build=076ALBUMCITY20`。

**v20 日志串核对（全在位）**

```
v20 bar reset / v20 bar installed / v20 bar base / bar v20 frame / v20 bar tap / v20 bar long-press
v20 card= / v20 glass mode= / v20 water route= / v20 water stop
v20 entrance drop-from-island / v20 exit suck-to-island / v20 note saved / v20 tap ripple / v20 drop at switch
UIGlassEffect(4) / UIVisualEffectView-ultraThinMaterial(1)
```

**installed=0 检查**：本轮没有新增 hook（只有 UI 重写 + 一个水面引擎 + 一个玻璃开关控件），
原有 `BHVirtualLocation` 三个钩子未改，日志仍是 `installed=1`（上一轮已验）。无 `installed=0`。

---

## 10. 沙箱清理（配额口径）

| 时点 | `/root` 用量 | `.theos` | 宿主 `df`（仅参考） |
|---|---|---|---|
| 编译前 | 5,141 MB（含历史目录） | 7 MB | `7.9T 2.0T 5.7T 26%` |
| 编译后 + `make clean` | 5,141 MB（Ai-TuTu 545 MB） | 清空 | `7.9T 2.0T 5.7T 26%` |

- **配额口径 18 GiB**：`/root` 5,141 MB ≈ **27.9%**（其中本项目 545 MB ≈ 3%），**远低于 80%**
- 编译前已 `make clean` 清 `.theos` 缓存与旧产物；未删任何用户目录
- 宿主 `df` 的 26% 是 7.9T 整机盘，**不作配额判据**

---

## 11. 交付与待真机判

- TanTa `builds/`：deb `657b3d2f…` / dylib `081d2511…` / plist `5a7ce141…`（同名覆盖，不带版本号）
- 代码：Ai-TuTu main `dbac9b5`（分支 albumcity20 = `306486e`）

**真机逐项**（按任务书 §10 清单）：
顶部文字居中稳定（点菜单球/拖取证球/点 FLEX 球/滚动/下拉/切页返回，`center.x` 恒 220）→
长按顶部文字：面板**从灵动岛掉落、由小到大、反弹固定、不拉长、高光扫过**，周围 App 画面可见不黑 →
面板平静（无波纹）→ 点面板/拖拽起清水波并衰减回平静 →
拨两个开关：落滴砸波 + 溅滴落回 + 触感 → 点地图图钉弧线跳 + 回弹 + 坐标滚动 →
搜索图标展开 → 坐标/海拔/历史/收藏逐个打开 → 收藏页长按备注名称、重启不丢 →
确认位置起波变对勾吸回、生效存历史 → 关闭吸回灵动岛。

**待确认的两项风险**（如实告知）：
1. **水面性能**：166×190 网格每帧全量算 + 生成 CGImage，在中端机型上可能占 2–4 ms/帧；已做"平静即停"，
   若真机发现面板打开时宿主列表掉帧，下一轮把网格降到 120×138 或改用 `dispatch_async` 计算。
2. **玻璃档位**：iOS 27 上 `UIGlassEffect` 的 `effectWithStyle:` 参数语义未在本 SDK 求证过，
   我用 0/1 两个值试（clear/regular）。若真机日志显示 `mode=UIGlassEffect-clear` 但视觉偏白，
   下一轮改成 `performSelector` 试 `+effectWithTintColor:` 等变体。