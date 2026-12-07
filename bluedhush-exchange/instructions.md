# 任务 067 — 收回还触摸 + 入口球按压回弹爆开 + 新功能“操作轨迹”（新搭建）

- task_id: 067 · task_revision: 067-TOUCH-TRAIL · 类型：bug 修（收回后宿主触摸）+ 入口球分裂动画完善 + 新功能操作轨迹 + 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 066 已交付并真机验证中（Arue 2026-12-06 23:14 收到三件套，build 066-20261206）。Arue 2026-12-07 09:04 真机反馈三点（原话）：①「分类球在收回到悬浮球，app 页面就滑不了也点不了了，只能点悬浮球功能球这些」；②「悬浮球分成分类球的动画也不够完善，我点击它一个是会有被按压的动态反馈手势一下然后回弹爆开分出分类球」；③「如果你没办法识别到滑动，现在就要在插件里加入一个功能叫操作轨迹，能显示出我是按还是点等等这些」。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061/062/063/064/065/066 的先例）。
- 证据：066 源码（Ai-TuTu `projects/bluedhush/BHOverlay.m`，父侧 2026-12-07 从 Ai-TuTu main 取回全文核对，内容 SHA-256 `08abd8ddad01eb59e34fd401800ddc7619ffaed87f2c2748c450c20a27339178`，1561 行，build 066-20261206；行号引用以该版本为准）；Arue 真机反馈 2026-12-07 09:04（文字消息，无新录屏/日志——本轮验收必须在真机上重做收回后页面操作 + 四种手势）。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 066 提交 `381584f1`（BHOverlay.m SHA-256 前 12 `08abd8ddad01`，1561 行；`kBHBuildTag = @"066-20261206"`；BHSettingsKeys.h SHA-256 前 12 `0a481a651bbc`，16 行；BHSettings.h `549284b22e46`，17 行；BHSettings.m `2cfcf739a4a2`，45 行；BHOverlay.h `90fa94a7987a`，8 行）；拉取最新 main 核对这 7 个文件在，再动手。核对 Tweak.xm SHA-256 仍为 `5393c47c8f78…` 且 `BHSwitchEnabled` 仍 31 处——066 未动它，本轮也不动（轨迹开关不接 Tweak.xm，见 §1.4⑦）。
4. 设计稿：本任务书 §1.2/§1.3/§1.4 就是设计稿（数字全部写死，不许凭感觉改）。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（主改 BHOverlay.m；BHSettingsKeys.h 与 BHSettings.m 只加轨迹开关 1 个 key；不动 Tweak.xm、不动 12 个开关 key）

### 1.1 现状核对（每项先读代码核对，再动手修；结论写进结果 §1）

**① 事一核实：收回后宿主触摸被谁吃了（已证实两条，排除一条）**

- 已证实 A（定序 bug，根因）：`panelDidCloseAll`（L1551–1558）先清 `_panelFallback = NO`（L1555），再调 `[self restoreEntry]`（L1557）；而 `restoreEntry`（L1330–1347）里把 gBHWindow 帧重置回 56×56 的分支只在 `if (_panelFallback)` 内（L1333–1336）。结论：凡是走退路（fallback）开出来的面板，收回时帧重置分支永远走不到。
- 已证实 B（退路会把窗口扩成全屏）：`showPanelInHost:fallback:`（L1443–1478）退路分支 L1465 `gBHWindow.frame = [UIScreen mainScreen].bounds;` + L1466 `gBHWindow.hidden = NO;`。gBHWindow 是 `setup`（L1236–1237）建的独立窗口，`windowLevel = UIWindowLevelAlert + 1.0`（=2001），平时 56×56。退路打开时它变成全屏、可见、key 窗口。
- A+B 合起来 = Arue 症状的完整解释：退路收回后，gBHWindow 以全屏、2001 层、可见、key 的状态留在最上层，宿主窗口的所有触摸都被它吃掉；只有 `_ball`（它的子视图，停在 `_ballCenter`，56×56）还能收到点按——页面滑不了、点不了，悬浮球还能点，完全对得上。
- 退路可达性（已证实）：`openPanel`（L1435–1442）host 为 nil 时直接走退路；`abortPanelAndMaybeFallback`（L1533–1549）host 分支验证失败时转退路。065 日志三次点按都是 `branch=host`，不等于退路从未发生——验证失败、宿主窗口瞬时不可见都会走退路；且只要发生过一次退路打开，之后每次收回都复现。
- 已证实 C（次要缺口，无防御）：`restoreEntry` 非退路分支（L1337–1339）只做 `gBHWindow.hidden = NO` + `_ball.hidden = NO`，从不碰 `gBHWindow.frame`，也从不把宿主窗口重新变 key。帧一旦被某次退路扩成全屏，之后所有收回都保持全屏——没有一条代码能把它收回来。
- 已排除 D（不许再查的方向）：host 分支正常收回时 `panelDidCloseAll`（L1551–1553）确实执行 `[_panel removeFromSuperview]; _panel = nil;`，面板本身会被摘掉；`_bg`（`buildBalls`，约 L572–575）是 BHPanel 内的全屏透明视图 + 点按手势（空白点按关闭），随面板一起摘掉，收回后不在层级里。结论：事一的根因不在“面板没摘掉”，在 gBHWindow 的帧 + key 状态。Minis 不许把修法写成“收回时再 remove 一次 panel”——那是修错地方。
- 补充核实（已证实）：全文件无 `hitTest:` / `pointInside:` 重写（grep 0 命中），命中走默认 UIKit；`_closingAll` 只在 `closeAll`（L1127）置 YES、永不置 NO——但 BHPanel 每次打开都新建（`showPanelInHost` 约 L1470 `_panel = [[BHPanel alloc] init…]`），状态不跨实例，这不是 bug，不许“修”它。
- `hideEntry`（L1316–1329）核实：host 分支面板打开期间 `gBHWindow.hidden = YES`（L1323），退路分支只藏球（L1321）；面板打开期间宿主触摸被面板本身吃掉是设计（空白点按关闭），不是 bug。

**② 事二核实：入口球现在没有按压态（已证实）**

- 入口球是 `BHBallView : UIControl`（L197），带 `startBreathing`（L269，1.0↔1.06 循环缩放，1.7s）/ `stopBreathing`（L281）；`setup`（L1264–1267）只给它挂了 `UIPanGestureRecognizer`（`handlePan:`）和 `UITapGestureRecognizer`（`handleTap:`）。
- `handleTap:`（L1310–1314）只在抬起后触发识别才调 `openPanel`；全文件没有任何 touch-down 处理——按下瞬间球没有任何视觉反馈，066 的爆开是直接从静止态进 `presentFromEntry`（L612–624，easeOutBack 0.55s，逐颗 60ms 错开）。
- `handlePan:`（L1283–1308）`if (_panel) return;`，拖动时改 `gBHWindow.center` 或 `_ball.center`，松手保存 `BHBallCenterX/Y`——拖动与点按现在靠两个手势识别器共存。
- `restoreEntry`（L1340–1347）已有回弹关键帧（0.4→1.08→0.96→1.0，0.45s，easeOut）可作回弹参考形状。

**③ 事三核实：现在没有任何手势观测与轨迹绘制（已证实）**

- 全文件 grep "trail" 0 命中；无任何覆盖宿主触摸的观测代码；BHPanel 的 `_bg` 手势只在面板打开时存在，且是关闭用的点按识别器，不是观测器。
- BHSettings.m（45 行，SHA-256 `2cfcf739…`）：`BHAllKeys`（L7–14）12 个 key，registerDefaults 全 YES；`BHSwitchEnabled`（L25–35）对任何 `BHSwitch_` 前缀、无存储值的 key 返回 YES（L31–32）；`BHSetSwitch`（L37–44）拒绝非 `BHSwitch_` 前缀（L38）。结论：新 key `BHSwitch_touch_trail` 不注册也默认 ON，但本轮仍要求显式注册（见 §1.4⑦）。
- BHSettingsKeys.h（16 行，SHA-256 `0a481a65…`）：12 个 `#define`（L4–15），新 key 加第 13 行，不许改现有 12 行。
- 开关接线边界（已证实）：轨迹开关只管 overlay 绘制 + 日志，不门控任何 hook——Tweak.xm 的 31 处门控与它无关，本轮不动 Tweak.xm。

### 1.2 事一：收回后把触摸完整还给宿主

1. 修定序 bug：`panelDidCloseAll` 里先恢复窗口帧再清标志——把 `restoreEntry` 调到 `_panelFallback = NO` 之前，或把帧重置做成无条件执行。改完后：无论面板是 host 还是退路开出来的，收回结束时 `gBHWindow.frame` 必须等于以 `_ballCenter` 为中心的 56×56（`CGRectMake(_ballCenter.x−28, _ballCenter.y−28, 56, 56)`），`_ball.center` 在用窗口时等于 (28,28)。
2. `restoreEntry` 加防御性重置：不分退路/host，凡进 `restoreEntry` 都把 `gBHWindow.frame` 重置为 56×56（同上），再 `gBHWindow.hidden = NO`、`_ball.hidden = NO`。以后任何路径（正常收回、看门狗收回、退路失败后恢复）都经过同一道重置，不许再有“某分支漏重置”的可能。
3. 收回后宿主窗口重新变 key：`panelDidCloseAll` 在 `restoreEntry` 之后，用 `bhHostWindow` 重新解析宿主窗口并调 `[host makeKeyWindow]`；记一行日志 `closed: gBHWindow frame=… hidden=… key=… host key=…`；host 解析为 nil 时记 `closed: host=nil` 并保持现状（球仍可用）。
4. 收回后校验：`panelDidCloseAll` 末尾加断言式日志——`_panel == nil`、`_panel.superview == nil`、`gBHWindow.frame` 是 56×56，三项同时满足才记 `closed: ok`；任一项不满足记 `closed: INCOMPLETE …` 并把当时帧/层级打出来（不许静默吞掉）。
5. 不许改的：063/064/065 防死局（验证、0.3s recheck、1s 看门狗、终态只许“分类球可见”或“入口球回来”）一处不许动；`_bg` 空白点按关闭保留；`closeAll` 的 0.45s easeIn 飞回 + 1.0s 看门狗保留。
6. 验收见 §2 第 1–2 条。

### 1.3 事二：入口球按压 → 回弹 → 爆开（时序写死）

1. 按压态来源：`BHBallView` 已是 `UIControl`（L197），用 `UIControlEventTouchDown` / `TouchUpInside` / `TouchUpOutside` / `TouchCancel` 四个事件驱动，不许再挂新手势识别器。按下（TouchDown）：先 `stopBreathing`（呼吸是 layer 上循环缩放动画，与按压 transform 打架，必须停），0.08s 内动画到缩放 0.85、alpha 0.75（略变暗）；同时记 `press: down` 日志（坐标）。
2. 松手在球内（TouchUpInside）：弹簧回 1.0 带超调——用 UIView spring（damping 约 0.55）或复用 `restoreEntry` 的关键帧形状（0.4→1.08→0.96→1.0 改成从 0.85 起：0.85→1.08→0.96→1.0，0.45s，easeOut），回弹结束后再调现有的 `openPanel`（爆开沿用 066：`presentFromEntry`，easeOutBack 0.55s，逐颗 60ms 错开）。时序必须是：压下态 → 回弹 → 爆开，三段串行，不许回弹与爆开重叠。
3. 松手在球外 / 取消（TouchUpOutside / TouchCancel）：0.15s 动画回缩放 1.0、alpha 1.0，`startBreathing` 恢复，不爆开，不调 `openPanel`。
4. 按下后拖走：手指移动超过约 10pt 即视为拖动——走现有 `handlePan`（拖动球），按压态立即取消（回 1.0 + alpha 1.0 + 恢复呼吸），抬起后不爆开。pan 识别器开始时必须能取消按压态（不许出现“拖完球还留在 0.85”）。
5. 单一打开路径：`openPanel` 只许从 TouchUpInside 这一条路进；现有的 `UITapGestureRecognizer`（`setup` L1266）必须删掉，不许留两条打开路径。删后核对：点一下球，`openPanel` 只执行一次（`logCandidates` 只出现一次；出现两次即未通过）。
6. 边界：`_panel` 已存在时按压态不触发（球已隐藏，`handleTap` 原有守卫保留含义）；`_closingAll` 进行中按压不触发；呼吸动画在按压结束（回弹完成或取消）后恢复，收回全部（`closeAll`）结束后的 `restoreEntry` 恢复呼吸逻辑不动。
7. 验收见 §2 第 3–4 条。

### 1.4 事三：新功能“操作轨迹”（BHTouchTrail）

**① 观测（只看、不拦截——这是红线）**

1. 在宿主窗口（`bhHostWindow` 解析出的窗口）与 `gBHWindow.rootViewController.view` 上各挂一个 `UITapGestureRecognizer` + 一个 `UIPanGestureRecognizer`，专用于观测手势；两个识别器必须设 `cancelsTouchesInView = NO`、`delaysTouchesBegan = NO`，不许设任何会拦截触摸的 delegate 方法。识别器只读手势，不许消费触摸。
2. 观测器在 `setup` 时挂一次；宿主窗口变化时（`openPanel` 重新解析到不同 host）重新挂，旧窗口上的先摘掉，不许重复挂（重复挂会一次手势记多行）。
3. 面板打开时观测不断——面板上的点按（分类球、功能球、横条、空白处）也要画轨迹、记日志；面板关闭后（只有悬浮球在）同样观测宿主页面手势。
4. 结果 §1 必须写明：观测器挂在哪两个视图上、`cancelsTouchesInView` / `delaysTouchesBegan` 的实际值（贴代码行号），以及“不拦截”的证明（验收 §2 第 1 条通过即证明）。

**② 绘制（独立轨迹窗，只画、不接摸）**

1. 新建独立全屏轨迹窗口 `gBHTrailWindow`（与 `BHOverlayWindow` 同类，全屏 frame，`windowLevel = UIWindowLevelAlert + 1.0`，`backgroundColor = clear`，install 时一次 `hidden = NO`，之后永不改 hidden，永不调 `makeKeyWindow`）。它的 rootViewController.view 与全部轨迹子视图 `userInteractionEnabled = NO`——轨迹窗只负责画，命中测试永远返回 nil，触摸全部漏到下层窗口。
2. 轨迹窗必须被 `bhHostWindow` 的筛选排除：现有筛选（约 L1385–1400）按 `windowLevel != UIWindowLevelNormal` 跳过——轨迹窗是 Alert+1，本来就被排除；Minis 必须在结果 §1 写明核对结论（贴筛选行号），并保证不把轨迹窗写进候选日志的选中项。
3. 标记样式（全部黄色系，与面板一致；线宽、字号写死）：点按——半径 14 实心黄圆 + 2px 黑边 + 下方 11pt 黑字“点按”；按压——圆环从 r14 扩到 r44（0.35s）+ “按压”；滑动——沿路径 2.5pt 黄线 + 末端箭头 + “滑动”；拖动——沿路径 2.5pt 白线 + “拖动”。文字用 11pt 加粗黑字、黄底小 pill（不许直接画在深色背景上看不清）。
4. 淡出：每种标记在手势结束后 1.0s 内淡出（alpha 1→0，0.3s），淡出后 `removeFromSuperview`；同时存在的标记上限 8 个，超了先清最旧的。轨迹层只用 CAShapeLayer/UILabel，不许用图片、不许用粒子。

**③ 分类（Arue 的定义，阈值写死）**

1. 点按：按下到抬起 <0.25s，且位移 <10pt → 落点画点按标记。
2. 按压：按下后 0.5s 内未抬起、位移 <10pt → 第 0.5s 时画按压圆环（不等抬起，先画出来）；抬起后标记按 1.0s 淡出。
3. 滑动：移动中峰值速度 >500pt/s，抬起时画整条路径 + 箭头 + “滑动”。
4. 拖动：移动持续 >0.25s 且峰值速度 ≤500pt/s → 沿路径实时画连续实线，抬起时补 “拖动” 标签。
5. 分类用峰值速度判滑动/拖动，不用平均速度；一次手势只判一种类型，不许同时出两个标签。

**④ 开关（BHSwitch_touch_trail，默认 ON，挂面板里）**

1. BHSettingsKeys.h 加一行 `#define BHKeyTouchTrail @"BHSwitch_touch_trail"`（第 13 行）；现有 12 行一字不许动。
2. BHSettings.m 的 `BHAllKeys` 里加 `BHKeyTouchTrail`（注册默认 YES）；文件头注释“12 个开关”改成“12 个功能开关 + 1 个轨迹开关”。`BHSwitchEnabled` 对未注册 key 也返回 YES（L31–32）是兜底，不是注册的替代。
3. 面板里能关：横条（`buildBarForGroup`）加一个“轨迹”pill（在 全开/全关 pill 右侧），文字“轨迹开/轨迹关”，点一下切换 `BHSetSwitch(BHKeyTouchTrail, !BHSwitchEnabled(BHKeyTouchTrail))`，状态立即同步；打开任一分类组时 pill 状态与开关一致。
4. 轨迹开关不是第 13 个功能开关：不许把它塞进 4 个分类组的 items 里，不许计入横条 n/m 已开，不许出现在 全开/全关 的批量切换里，不许在 Tweak.xm 里加门控——它只管 overlay 绘制 + 日志。
5. 关掉后：不画任何标记、不写任何 `trail:` 日志行；观测器可保留挂载但处理函数入口直接 return（不许摘了重挂来回折腾）。

**⑤ 日志（每种手势一行，录屏可对照）**

1. 每种已分类手势写一行 BHOverlay.log（BHLog 自带时间戳）：`trail: type=<点按|按压|滑动|拖动> from=<x,y> to=<x,y> dur=<秒> vpeak=<pt/s>`；点按/按压的 from==to（起止同一坐标）。
2. 开关切换记一行：`trail: switch=<on|off>`。
3. 轨迹窗创建记一行：`trail: window installed level=2001 interaction=NO`。

**⑥ 验收见 §2 第 5–7 条。**

### 1.5 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: touch trail + closeAll restores touches + press spring (067)`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-067-touch-trail.md`。
- `kBHBuildTag` 改成本轮 `067-20261207`。

## 2. 验收

1. 收回还触摸（事一，必过）：真机上打开面板 → 点空白处收回全部 → 在 Blued 身边列表上下滑动、点进一个直播间、点底栏切换到“我的”再切回来，三项都正常；悬浮球仍能点开面板。任一项不行即未通过。
2. 收回日志（事一，必过）：沙盒日志里收回后出现 `closed: ok`（或等价的三项全满足行），且 `gBHWindow frame` 是 56×56、host key=1；再做一次退路复现：杀一次宿主窗口解析（或在日志里确认一次 `branch=fallback` 的打开），收回后同样 `closed: ok`、页面可操作。
3. 按压回弹爆开（事二，必过）：录屏里点入口球：按下瞬间球缩小变暗（0.85），松手回弹带超调，再爆开分出 4 颗分类球（easeOutBack，逐颗错开）；按下后拖走不松手，球跟着手指走、抬起后不爆开；`logCandidates` 一次点按只出现一次。
4. 回归（事二，必过）：入口球拖动仍正常（拖到新位置、杀进程重进位置还在）；呼吸动画按压后恢复；066 的弹出/收回/漂移/推开/横条全部行为不变。
5. 操作轨迹四种手势（事三，必过）：真机上面板关闭状态，在身边列表上逐个做：快速点一下、按住 1 秒、快速划一下、慢慢拖一下；录屏里四种标记 + “点按/按压/滑动/拖动”文字都看得清，类型判得对；日志里四行 `trail:`，时间戳与录屏动作对得上。
6. 轨迹开关（事三，必过）：面板里把轨迹关掉 → 再做四种手势，录屏里无标记、日志里无新 `trail:` 行；再打开，轨迹恢复；12 个功能开关的 n/m 计数与 Tweak.xm SHA 不变。
7. 轨迹不挡触摸（事三，必过）：轨迹开着的状态下重复第 1 条的三项页面操作，全部正常；轨迹窗的 rootView 与子视图 userInteractionEnabled 全是 NO（结果 §1 贴核对行号）。
8. 真玻璃 + 防死局不退化：`render:` 行仍是 `branch=host glass=UIGlassEffect`；063/064/065 防死局（验证、0.3s recheck、1s 看门狗、终态只许“分类球可见”或“入口球回来”）全部保留。
9. 回归：12 开关门控未退化（Tweak.xm SHA 未变，`BHSwitchEnabled` 仍 31 处）；066 的 6 项 UI（满屏漂、飞出、Q 弹环、收回弹飞、收回全部、玻璃）不变。
10. 日志落文件：沙盒 `Documents/BHOverlay.log` 有新 `closed:` 行 + 新 `trail:` 行，build=067-20261207（Arue 翻沙盒核对；没有文件即未通过）。
11. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
12. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-067-touch-trail.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：① 事一核对结论（代码行号证据 + 定序 bug 的 before/after 行号）；② 事二改了哪里（文件 + 行号，含删掉的 tap 识别器）；③ 事三观测器挂点 + `cancelsTouchesInView` / `delaysTouchesBegan` 实际值 + 轨迹窗核对 + 开关接线（BHSettingsKeys.h 行号 + BHAllKeys 行号）；④ 日志文件完整路径 + `closed:` / `trail:` 行格式 + Arue 怎么翻沙盒找。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；全部 UI 项均需真机录屏 + 沙盒日志，静态核对不能算通过）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的三件事（收回还触摸 + 按压回弹爆开 + 操作轨迹 + 沿用 066 的面板/玻璃/防死局）；BHSettingsKeys.h 与 BHSettings.m 只加轨迹开关 1 个 key，不动 12 个开关；不动 Tweak.xm；不做真机测试（真机由 Arue 测，日志由他贴回）。
- 063/064/065 的防死局（验证、0.3s recheck、1s 看门狗、终态只许“分类球可见”或“入口球回来”、日志落 Documents/BHOverlay.log）不许回退；066 的 6 项 UI 行为不许回退。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法；观测器只读手势，不许拦截触摸。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
