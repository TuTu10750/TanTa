# 任务 065 — 面板玻璃+对齐：删入口球自动漂移 + 宿主窗口真玻璃 + 跟随对齐（新搭建）

- task_id: 065 · task_revision: 065-PANEL-GLASS-ALIGN · 类型：修 UI（3 项）+ 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 064 已交付并真机验证（Arue 2026-12-06 21:00–21:01，46.5 秒录屏 + 亲手上传 `BHOverlay.log`）。Arue 原话三点：①最外面、也就是开启总面板前的悬浮球不需要浮动；②透明度还不够液态玻璃那种质感；③面板是会跟悬浮球动了但是还没对齐。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061/062/063/064 的先例）。
- 证据：`BHOverlay.log` 全文（Arue 亲手上传，build=064-20261206，见 §1.1 逐行引用）；46.5 秒录屏（父侧 1fps 抽帧 47 帧核实，见 §1.1④）；064 代码基线（Ai-TuTu commit `cf2adf00`，BHOverlay.m SHA-256 `c2d71fada9a3…`，约 1560 行；Tweak.xm SHA `5393c47c8f78…`，BHSwitchEnabled 31 处，均未动）。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 064 提交 `cf2adf00`（BHOverlay.m SHA-256 `c2d71fada9a3…`，约 1560 行；`kBHBuildTag = @"064-20261206"`）；拉取最新 main 核对这 7 个文件在，再动手。核对 Tweak.xm SHA-256 仍为 `5393c47c8f78…` 且 `BHSwitchEnabled` 仍 31 处——064 未动它，本轮也不动。
4. 设计稿：Ai-TuTu `projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），玻璃与位置以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m 优先；不动 BHSettings.* 与 Tweak.xm 的门控；不加新功能）

### 1.1 现状核对（每项先读代码核对，再动手修；结论写进结果 §1）

**① 三次点按全是 fallback，玻璃是 none（日志铁证，见 §1.1①）**

`BHOverlay.log`（Arue 亲手上传，`/var/mobile/Containers/Data/Application/DC4FFCF0-3374-4F7E-BDDD-56ABD3B205C8/Documents/BHOverlay.log`）三次点按一字不差重演：

```
[2026-12-06 21:00:19] tap: ballCenter={400.00, 258.93} overlayHidden=0 panel=no
[2026-12-06 21:00:19] tap candidates: [UIWindow lvl=0 f={{0, 0}, {440, 956}} key=0 hid=0 root=BluedBaseTabbarController] [BDReleasingProgressWindow lvl=999 f={{8, 72}, {70, 100}} key=0 hid=1 root=(null)] [BDLivePlayWindow lvl=1000 f={{327.5, 711.5}, {105, 187}} key=0 hid=1 root=(null)] [BHOverlayWindow lvl=2001 f={{372.00, 230.93}, {56, 56}} key=1 hid=0 root=UIViewController] ...
[2026-12-06 21:00:19] host chosen: nil
[2026-12-06 21:00:19] no host window, go fallback
[2026-12-06 21:00:19] render: branch=fallback glass=none tintAlpha=0.14 dimAlpha=0.05 host=BHOverlayWindow
```

21:00:44（`tap: ballCenter={394.60, 222.40}`）和 21:00:50（`tap: ballCenter={332.26, 133.36}`）同样是 `host chosen: nil` → `render: branch=fallback glass=none`。结论：面板一次都没进宿主窗口，全程退路 tint、玻璃是 none——这就是没有液态玻璃质感的根因；tint 从 0.38 降到 0.14 再降也没用，因为根本没用到玻璃。

**② 根因：063 的“只认 key”把宿主筛掉了（代码铁证，见 §1.1②）**

- `bhHostWindow`（064 版 L1350–1378）：先排除自身 gBHWindow、hidden、非 normal level、非全屏——这几条都对；然后 `if (w.isKeyWindow) { best = w; break; } // 只认 key window，避免加到不可见窗口`（L1370）。
- 日志点按候选里：宿主窗口 `[UIWindow lvl=0 f={{0, 0}, {440, 956}} key=0 hid=0 root=BluedBaseTabbarController]` 明明在场、全屏、level normal、不隐藏，但 `key=0`；而 `[BHOverlayWindow lvl=2001 ... key=1]` 自己抢了 key=1（064 setup L1162 设 `windowLevel = UIWindowLevelAlert + 1.0`，iOS 把 key 给了最上层可见窗口）。
- 所以循环走到头 best 仍是 nil → `host chosen: nil`。063 的筛选在 062 的 key-window 假设下是对的，但真机上宿主窗口 key=0 是常态（自家球窗口抢了 key），“只认 key”正好把唯一正确的宿主筛掉。
- 另两个候选（BDReleasingProgressWindow lvl=999 hid=1、BDLivePlayWindow lvl=1000 hid=1）本来就被 hidden/level 排除，不用管。

**③ 对齐：field 冻在屏幕正中，panel 在夹紧边界上乱跳（日志铁证，见 §1.1③）**

- 全部 tick# 行（21:00:20–21:00:59，60 帧一记）：`field={220, 478}` 全程不动——就是 440×956 屏幕正中。主面板一次都没跟球走。
- 同期 `panel=`（即 _funcPanel.center，子面板中心）：在 (148–292, 511–599) 之间跳，例如 21:00:22 `{292, 511.24}` → 21:00:24 `{292, 539.51}` → 21:00:25 `{283.23, 547.87}` → 21:00:31 `{159.69, 589.64}` → 21:00:33 `{148, 591.81}` → 21:00:36 `{156.77, 599.13}`；并时不时 `panel=nil`（21:00:20、21:00:21、21:00:31、21:00:37、21:00:40、21:00:42、21:00:45、21:00:55、21:00:57–59）。
- 速度毛刺：21:00:39 `tick#1200 ball0={49.62, 200.81} v={-49.73, -353.84}`；下一记 21:00:40 `tick#1260 ball0={110.00, 57.55} v={58.96, -52.71}`——一秒内 ball0 从 (49,200) 跳到 (110,57)。
- **已核实：速度毛刺不是坐标 bug**——`closeSubPanel`（L1041–1056）关子面板时给被点球一个 kick：`speed = 184.0 + intensity * 336.0`（184–520 px/s，随机方向），速度 357 正好落在 kick 区间；下一秒速度 79 符合 `stepPhysics` 的指数阻尼（ns = 24 + (357−24)·exp(−1.8) ≈ 79）。所以毛刺本身是设计内的 kick，不要当 bug 追。
- **panel 乱跳的真成因（代码）**：`positionFuncPanelForGroup`（L~801–810）把子面板锚在被点分类球上：`bc = [_field convertPoint:_balls[idx].center toView:self]`（换算本身是对的），然后 `cx = MIN(MAX(bc.x, 148.0), W−148.0)`、`cy = MIN(MAX(bc.y, 148.0), H−184.0)`，再 `_funcPanel.center = (cx, cy + 29.0)`。440 宽屏幕上 cx 夹紧范围只有 [148, 292]——被点球在 field 内横向可到 [80, 360]，两边各 68px 被夹掉；y 再固定 +29。结果：子面板中心 ≠ 球心，球一到 field 边上子面板就钉在夹紧边界上（日志里 148 / 292 反复出现就是钉住的证据），球一动它就跳。
- **主面板不动的真成因（代码）**：`ballTick:`（L1208–1250）开头 `if (_panel && _panelFallback) return; // 退路：面板居中，不跟随`；`handlePan:`（L1265）开头同样 `if (_panel && _panelFallback) return; // 退路面板居中，不跟随拖动`。三次点按全走 fallback，所以：自动漂移停、手指拖动也不跟随、主面板钉在屏幕正中——日志里 field={220,478} 全程不动与代码一致。录屏里“面板会动”动的是子面板（跟被点分类球），不是主面板跟入口球。
- **坐标系混账的另一处**：tick# 行把三个不同坐标系的值并排记——`ball0` 是 _balls[0].center（_field 局部坐标，0–340）、`field` 是屏幕坐标、`panel` 是容器坐标。`field={220,478}` 与 `ball0={158,143}` 两数根本不能直接比——当前日志格式下“偏移约 0”没法核对。本轮修日志：同一行里 field、球心、子面板中心全部换算到屏幕坐标再记。
- **panel=nil 的含义**：tick# 行的 panel 字段是 `_funcPanel`（子面板），无子面板打开时就是 nil——本身是符合设计的；但 nil 的行没法核对对齐。本轮改成：每行必记主面板 field 中心（面板开着它就一直在），子面板中心另起一个字段，有就记、没有记 `sub=none`。

**④ 入口球漂移与视频核实（见 §1.1④）**

- 日志 `ball tick#` 行（面板关闭期间）：`ball tick#120 center={363.52, 311.04} v={14.90, -21.28} panel=closed`、21:00:44 `center={396.09, 224.52} v={-14.90, -21.28} panel=closed`、21:01:35 `center={180.48, 613.44} v={14.90, -21.28} panel=closed`——开面板前入口球一直在以 20–28px/s 漂移（064 加的）。
- 录屏 1fps 抽帧核实（47 帧，Blued 交友页）：f008 主面板打开（分类球 去广/消息/相册/特权 + ✕）；f015 特权子面板（SVIP/特权/全开，横条“特权 2/2 已开”）；f020 去广子面板（7 个功能钮：开屏/底栏/身边/访客/横幅/列表/轮播，横条“去广 7/7 已开”）；f025 消息子面板（防撤/消息/标签）；f035 面板关闭、入口球在右上；f040 特权子面板（中心约 (160,595)，与 f015 的约 (220,565) 相比已漂走——子面板跟着被点球漂，但对不准）。
- 去广 7 标签：f020 里顶部三颗开屏/底栏/身边挤在圆环顶端，标签贴着圆圈上沿；主面板淡出到 alpha 0.12 后残留的分类球标签在子面板字底下重影。修法见 §1.2③。

### 1.2 修复

**① 删入口球自动漂移（只删开面板前入口球的，分类球不动）**

1. 删掉入口球的自动漂移：setup 里随机初速度（L~1193–1196 `va`/`vs` 20–28px/s）、`_ballLink` CADisplayLink 创建（L1201）、`ballTick:` 里的每帧积分（`_ballCenter += _ballVelocity * dt`，L1225–1226）与碰边反射（L1228–1231）全部删掉；`ball tick#` 节流日志随之一并去掉（拖动跟随的验证改走新的 tick 对齐日志，见 ③.4）。
2. 保留：手指拖动（handlePan 全套：translation、clampCenter、保存 BHBallCenterX/Y）；restore（L1099）；面板打开后跟随逻辑（球被手指拖动时面板跟着走——handlePan 里的 `[_panel bhMoveFieldToPoint:newCenter]` 保留；ballTick 里跟随那句随 ballTick 一起删，拖动跟随只走 handlePan 一条路，不要留两条）。
3. 主面板内分类球的漂移（tick:/stepPhysics/_velocities）一律不动。
4. 入口球静止时位置：仍用保存的 BHBallCenterX/Y（或默认右缘 62% 高），不动。
5. 验收：录屏里开面板前面板外的小球静止不动（前后两帧同位）；手指拖动时球和面板一起走、松手停住；分类球在主面板内继续漂。

**② 宿主窗口解析 + 真玻璃（根因修法）**

1. `bhHostWindow`（L1350–1378）重写筛选：**不许再要求 `isKeyWindow`**——删掉 `if (w.isKeyWindow) { best = w; break; }` 那一行。改为：候选仍排除自身 gBHWindow、hidden、非 normal level、非全屏（这几条保留）；在剩余候选中**优先选 rootViewController 是 BluedBaseTabbarController 的窗口**（日志铁证：宿主窗口 root 就是它）；若多个符合，选 level 最低、面积最大的那一个；一个都没有才返回 nil 走退路。
2. 候选日志保留（logCandidates 已有）：每次点按记一行全部候选（class/level/frame/key/hidden/root），`host chosen:` 行记选中窗口的 class + root + key（key=0 也要选中并记下来，不要当成失败）。
3. 进宿主窗口后：面板容器直接加进 host 窗口（现状 `container = host`、bringSubviewToFront，保留）；玻璃走 `UIGlassEffect`（现状 BHAddGlass iOS 26+ 优先 UIGlassEffect，保留）；`render:` 行必须出现 `branch=host glass=UIGlassEffect` 才是修好——`branch=fallback` 或 `glass=none` 即未通过。
4. 若进宿主窗口后玻璃仍灰（录屏圆里仍是灰的、列表透不出来）：把大圆（_field / _circleView）强制降级 `UIBlurEffect`（SystemUltraThinMaterial），不要再试 UIGlassEffect；退路 tint 保持 0.14 不动（退路本来就没玻璃，降 tint 没用）。降级与否凭真机录屏 + render 行定，不要凭猜。
5. tint/dim 不动：本轮不调 0.08/0.06、dim 0.05——日志已证明灰色不是 tint 的问题（全程 fallback，玻璃是 none），再降 tint 是错方向。
6. 验收：沙盒日志 render: 行 `branch=host glass=UIGlassEffect`（三次点按三次都是）；录屏里圆内列表字迹清晰、圆外无灰块；宿主窗口解析失败时仍走退路 + 看门狗（防死局不退化）。

**③ 跟随对齐（面板中心 = 球心，同一坐标系）**

1. **主面板跟入口球**：`bhMoveFieldToPoint:`（L811）与 `presentAtPoint:`（L554）的夹紧保留（field 340 宽、屏幕 440 宽，球到边上时 field 中心只能到 [178, 262]×[178, 778]，超出部分是夹紧不是 bug——日志里要分清）；但 fallback 分支里 `ballTick:` / `handlePan:` 开头的 `if (_panel && _panelFallback) return` 必须改掉：**退路里也要跟随**——手指拖动球时面板跟着走（handlePan 那句保留并放行）；自动漂移已删（见 ①），ballTick 随之删除，不再需要那句 early return。
   - 坐标系红线：退路里 gBHWindow 已在 showPanelInHost 时扩成全屏（L1427 `gBHWindow.frame = [UIScreen mainScreen].bounds`），容器坐标 = 屏幕坐标，`_ballCenter`（屏幕坐标）直接传给 `bhMoveFieldToPoint:` 是对的——不要再加一层换算；host 分支同样容器就是 host 窗口本身，坐标也是屏幕坐标。两分支统一：**field.center 每帧 = _ballCenter（夹紧后）**，不要混进球窗口原点（fallback 里 gBHWindow.frame.origin 已是 (0,0)，host 分支里球窗口根本不参与面板坐标——谁再拿 `gBHWindow.frame.origin` 去加减就是错的）。
2. **子面板跟被点分类球**：`positionFuncPanelForGroup`（L~801–810）重写锚点：子面板**圆心** = 被点球中心（`[_field convertPoint:_balls[idx].center toView:self]`，换算本身是对的，保留）；`+29y` 是视图中心与圆心之差（视图 280×338，圆在上 280，圆心 = 视图中心 −29y），**保留，不要删**——对齐以后按圆心算，不要按视图中心算。
   - 夹紧按子面板自身尺寸重算：圆心合法范围 x [148, 292]（280 宽 + 8 边距，现状是对的，保留）、y [169, 787]（338 高 + 8 边距；**现状 cy 上限 772 再 +29 = 801，会让视图底部出屏 14px，改掉**）。
   - 夹紧范围内：圆心 − 球心偏移 ≤2px；球到边上时圆心钉在夹紧边界，偏移量必须等于夹紧距离（日志可算）；不许出现既不在球心也不在边界上的乱跳值。
3. **日志统一坐标系**：tick# 行改成同一行记（全部换算到屏幕坐标）：`tick# ball=<入口球中心> field=<主面板圆心> sub=<子面板圆心|none> off=<field−ball 偏移> subOff=<子面板圆心−被点球球心>`；`panel=nil` 不许再出现——无子面板时 sub 字段记 `none`，但 field 行永远有值（面板开着 field 就在）；ball0（field 局部坐标）那栏删掉或另记一行 `ball0local=`（不要和屏幕坐标并排，容易再混）。
4. **去广 7 标签**：① 子面板打开时主面板的球与标签彻底隐藏（alpha 0，不是 0.12——0.12 的残影正是重影来源；关闭子面板再恢复）；② 7 个功能钮的环形布局重新排布，保证相邻标签间隔 ≥8px（环半径从 100 加到 110，或把顶部两颗往两侧挪，二选一，写进结果）；③ 标签始终等于 dot.bounds（064 已修，复核 7 钮全过）。
5. 验收：录屏 + 日志双重——录屏里拖动球时主面板圆心跟着球走（边上钉住时偏移量 = 夹紧距离）；子面板圆心跟着被点球走（同上）；tick 日志里 off ≈ 0（夹紧范围内）、subOff ≈ 0（同上）、无跳变（相邻两记 field 移动量 ≤ 球移动量 + 2px）、无 panel=nil；去广 7 标签两两不重叠、与主面板残影不重叠。

### 1.3 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: fix glass + align (065 host window, no ball drift, follow math)`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-065-panel-glass-align.md`。
- `kBHBuildTag` 改成本轮 `065-20261206`。

## 2. 验收

1. 入口球开面板前静止：录屏里开面板前小球前后两帧同位；手指拖动时球和面板一起走、松手停住；分类球在主面板内继续漂（录屏核对）。
2. 真玻璃：沙盒日志 render: 行三次点按三次都是 `branch=host glass=UIGlassEffect`；录屏里圆内列表字迹清晰、圆外无灰块（录屏 + 日志核对；仍是 fallback/glass=none 即未通过；仍灰则按 §1.2②第 4 条强制降级 UIBlurEffect 并写进结果）。
3. 对齐：录屏 + 日志——field−ball 偏移 ≈0（夹紧范围内）、子面板圆心−被点球 ≈0（同上）、无跳变、无 panel=nil、去广 7 标签不重叠（录屏 + 日志核对）。
4. 日志落文件：沙盒 `Documents/BHOverlay.log` 有新 render 行 + 新 tick 对齐行，build=065-20261206（Arue 翻沙盒核对；没有文件即未通过）。
5. **防死局不退化（063/064 硬性验收仍在）**：验证、1s 看门狗、一次点按终态只许“面板可见”或“小球回来”——录屏里绝不许再出现“没球也没面板”的状态；宿主窗口解析失败仍走退路。
6. 回归：12 开关门控未退化（Tweak.xm SHA 未变，BHSwitchEnabled 仍 31 处）。
7. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
8. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-065-panel-glass-align.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：① 三项现状核对结论（代码行号证据 + 日志逐行引用 + 速度毛刺的 kick 解释）；② 每项改了哪里（文件 + 行号）；③ 日志文件完整路径 + render 行格式 + 新 tick 对齐行格式 + Arue 怎么翻沙盒找。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；全部 UI 项均需真机录屏 + 沙盒日志，静态核对不能算通过）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的三件事（删入口球自动漂移 + 宿主窗口真玻璃 + 跟随对齐）；不动 BHSettings.* 与 Tweak.xm 的门控；不做真机测试（真机由 Arue 测，日志由他贴回）。
- 063/064 的防死局（验证、看门狗、终态只许“面板可见”或“小球回来”、日志落 Documents/BHOverlay.log）不许回退；唯一改动是“退路里也要跟随”（见 §1.2③第 1 条）与“ballTick 随自动漂移一起删”（见 §1.2①第 2 条）。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
