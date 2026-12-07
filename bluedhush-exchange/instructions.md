# 任务 068 — 面板完全打不开：轨迹窗吃触摸 + 入口球 pan 识别器卡 UIControl（新搭建）

- task_id: 068 · task_revision: 068-PANEL-WONT-OPEN · 类型：bug 修（067 回归：面板打不开）+ 诊断日志补强 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 067 已交付并真机验证（Arue 2026-12-07 10:18 收到三件套，build 067-20261207）。Arue 2026-12-07 10:41 真机反馈（原话）：「面板完全打不开了」。日志文件 `~/workspace/user/files/BHOverlay-e662c1b5.log`（397 行）已由父侧取回并逐行核对——本轮验收必须在真机上重做点球开面板 + 067 三项功能复测。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061/062/063/064/065/066/067 的先例）。
- 证据：067 源码（Ai-TuTu `projects/bluedhush/BHOverlay.m`，父侧 2026-12-07 从 Ai-TuTu main 取回全文核对，内容 SHA-256 `e451963f39b6…`，2135 行，git blob `b66da3b2…`，build 067-20261207；行号引用以该版本为准；GitHub 连接器 get_file_contents 复核 blob SHA 一致）；066 基线（`~/workspace/bluedhush-067/BHOverlay-066.m`，1561 行）；Arue 真机反馈 2026-12-07 10:41（文字消息 + BHOverlay-e662c1b5.log）。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. **不走沙箱**：Altare 沙盒已删（2026-12-07 09:30 控制台核实，0 台应用），Minis 沙盒执行通道已停用。本轮编译走 GitHub：源码推 Ai-TuTu → Actions（`.github/workflows/bluedhush.yml`）编译 → 取回 artifact trio 验后交付。禁止尝试沙箱编译、禁止重建沙盒。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 067 提交 `92fd7611`（BHOverlay.m SHA-256 前 12 `e451963f39b6`，2135 行，blob `b66da3b2…`；`kBHBuildTag = @"067-20261207"`；BHSettingsKeys.h blob `5e720759…`，810 B，16 行；BHSettings.m blob `48b975c2…`，1391 B，45 行；BHOverlay.h `90fa94a7987a`，8 行）；拉取最新 main 核对这 5 个文件在，再动手。核对 Tweak.xm SHA-256 仍为 `5393c47c8f78…` 且 `BHSwitchEnabled` 仍 31 处——067 未动它，本轮也不动。
4. 日志证据（本任务书 §1.1 就是诊断结论，数字全部写死，不许凭感觉改）。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m；不动 Tweak.xm、不动 BHSettingsKeys.h、不动 BHSettings.m、不动 12 个开关 key）

### 1.1 现状核对（每项先读代码核对，再动手修；结论写进结果 §1）

**① 事一核实：067 两段会话里入口球从未收到触摸（已证实，日志逐行对过）**

- 日志文件 397 行。067 会话只有末尾两段：L390–393（2026-12-07 10:39:27）与 L394–397（10:39:59），每段只有 4 行：`trail: window installed level=2001 interaction=NO`、`host chosen: UIWindow root=BluedBaseTabbarController isSelf=0 bounds={{0, 0}, {440, 956}} hidden=0 key=0`、`build=067-20261207`、`log=/var/mobile/Containers/Data/Application/D4C36A10-8498-410E-820A-770E93BBB3EF/Documents/BHOverlay.log`。L389 是上一段 066 会话的收尾（08:37:46 `panel closed, entry restored`）。
- 全文件 grep `press:` / `trail: type` / `closed:` = **0 命中**。而 066 会话里每次点入口球都有 `tap:` 行（L176、199、213、227、284、320、346），面板开着时每秒都有 `tick#` 行。
- 日志不是丢了：`BHLogWriteLine`（L29–64）每行都是 NSFileHandle 打开 → seek 到末尾 → 写 → close，无缓冲；`build=` / `log=` 两行能落文件，`press:` 行若写过一定也在文件里。结论：067 两段会话里入口球一次触摸都没收到，`openPanel` 一次都没进，面板一次都没开——不是面板开出来又关了，是压根没开。
- `tick#` 为 0 是后果不是原因：`tick#` 日志在 BHPanel 的 `tick:`（L834），display link 只在 `presentFromEntry`（L620）里创建——面板没开就没有 tick。

**② 事二核实：根因第一——轨迹窗 gBHTrailWindow 把全屏触摸都吃了（已证实，代码 + 日志双证据）**

- `installTrailWindow`（L1731–1757）：全屏窗口（`w.frame = [UIScreen mainScreen].bounds`，L1747），`windowLevel = UIWindowLevelAlert + 1.0`（=2001，L1748），只给 root view 设了 `userInteractionEnabled = NO`（L1752），`hidden = NO`（L1753），永不 `makeKeyWindow`。它在 `setup`（L1336）里创建，晚于 gBHWindow（约 L1290）——同为 2001 层，后建的在上，轨迹窗是屏幕上最顶层的窗口。
- `BHOverlayWindow`（L1213–1216）是空壳 `UIWindow` 子类，全文件无 `hitTest:` / `pointInside:` 重写（066 与 067 两个文件 grep 均为 0 命中），窗口自身也从没设过 `userInteractionEnabled = NO`。
- UIKit 命中规则：root view 的 `userInteractionEnabled = NO` 只让 root view 自己在 hitTest 里返回 nil；窗口本身 `userInteractionEnabled` 默认 YES、未隐藏、alpha 1、点在 bounds 内、无子视图命中时，`hitTest:` 按 UIView 默认实现返回窗口自身。于是全屏任意一点的触摸都被轨迹窗领走、递给窗口自身、无人处理、就此消失——gBHWindow（球在里面）、宿主窗口、挂在它们上面的轨迹观测器，全都收不到触摸。
- 067 任务书 §1.4② 的注释（L1723–1724）写反了因果：「轨迹窗 rootView 与全部子视图 userInteractionEnabled=NO，命中测试永远返回 nil」——这句话只对 root view 本身成立，对窗口不成立。这是 067 的错误假设，不是实现笔误。
- 同一机制本项目早有定论：067 任务书 §1.1① 已证实“全屏、2001 层、可见的窗口留在最上层，宿主窗口的所有触摸都被它吃掉”——当时说的是退路扩大的 gBHWindow，而 067 的轨迹窗是同款形状（全屏 + 2001 + 可见），只是把 56×56 的入口窗设计白白绕过去了。入口窗坚持 56×56 正是为了不挡触摸，轨迹窗全屏等于把这条防线拆了。
- 日志佐证（全部对得上）：`press: down`（`ballTouchDown:` L1399）是球收到触摸后第一行日志，0 行；`trail: type=…` 行 0 行——轨迹观测器挂在 gBHWindow root view（`installTrailBallObservers` L1776–1786）与宿主窗口（`refreshTrailHostObservers` L1787–1806）上，触摸到不了这两个窗口，观测器当然一次都没触发；`closed:` / `tick#` 0 行——面板从未打开。球本身大概率可见（轨迹窗 `backgroundColor = clearColor`），Arue 点的是看得见的球，只是点按到不了球。

**③ 事三核实：根因第二——入口球自己的 pan 识别器用默认参数，会延迟 UIControl 的触摸并卡死拖动（已证实，修法见 §1.3）**

- `setup`（L1326–1327）给球挂的 `UIPanGestureRecognizer`（`handlePan:`）一个参数都没设：`delaysTouchesBegan` 默认 YES（pan 识别器默认值）、`cancelsTouchesInView` 默认 YES、`delegate` 为 nil。
- (a) `delaysTouchesBegan = YES` 会扣住球的 `touchesBegan`：快速点一下，TouchDown（压下 0.85 的视觉反馈）要等到抬起、pan 失败后才连同 touchesEnded 一起刷出来——压下动画用户根本看不见；按住 1 秒不动，pan 一直不失败，压下态全程不出现。067 事二“按下瞬间缩小变暗”在这种接线下做不出来。
- (b) `delegate` 为 nil 时 `shouldRecognizeSimultaneously` 默认 NO：一旦轨迹 LP0（`minimumPressDuration = 0.0`，L1764，挂在球的 superview 上）按下瞬间进入 Began，球的 pan 就被迫失败——**067 里入口球拖不动**，即使轨迹窗修好也一样。066 没这个问题：066 的点按是 `UITapGestureRecognizer`（`handleTap:` L1310–1314，066 文件 L1266–1267），识别器直接从窗口拿触摸，不走 view 的 touch 方法延迟；067 换成 UIControl 四事件后，pan 的默认参数才开始咬人。
- 轨迹识别器本身的参数是对的：`trailMakeRecognizers`（L1759–1775）四个识别器都设了 `cancelsTouchesInView = NO`、`delaysTouchesBegan = NO`（L1769–1772），`delegate = self`（L1773），delegate 方法只返回同时识别 YES（L1813–1818）——核对通过，这一组不许动、不许“顺手改阈值”。LP0/LP05 不是本次打不开的原因，但修完窗之后若 `press:` 仍不出现，它们是下一个怀疑对象（见 §2 第 9 条）。

**④ 事四核实：已排除的三条路（不许再查的方向）**

- 接线没错：`ballTouchDown:` / `ballTouchUpInside:` / `ballTouchUpOutside:` 三个方法都在 BHOverlay 类里（L1395、L1406、L1436），`addTarget` 目标就是 self（L1329–1332）；新处理函数里没有跨类 ivar 引用（067 修过的 `_closingAll` 跨类引用那一类问题，本轮复查无同类：`ballTouchDown:` 只用 `_panel` / `_ballSpringing` / `_ballPressed` / `_ball` / `_ballCenter`，全是 BHOverlay 自己的 ivar）。触摸是没到球，不是处理函数丢了。
- 球创建没走到——排除：`setup` 末尾的 `BHLog(@"build=")`（L1349）与 `BHLog(@"log=")`（L1350）都在 067 日志里（L392、L396）；球的创建（L1312–1324）在它们之前，`if (!host) return;` 早退分支若走过，`build=` 行不会出现。球已创建、已加到 gBHWindow root view 上。
- `openPanel` 的 `if (_panel) return` 守卫（L1582）卡住——排除：新启动时 `_panel` 为 nil；`openPanel` 第一行就是 `logCandidates`（L1583，记 `tap candidates:`），日志里 0 行；且 `press: down`（L1399）在 `openPanel` 之前，同样 0 行——失败点在 `openPanel` 上游。注意：`ballTouchDown:` 的守卫（L1396）在日志行之前，若 `_panel` 真卡住非 nil 也会吞掉 `press:` 行——所以 §1.3 要求把日志移到守卫之前，下次一眼就能区分。
- 球自己的 `userInteractionEnabled` 链没断：球是 UIControl（默认 YES），superview 是 gBHWindow root view（默认 YES，从未设 NO），gBHWindow（默认 YES）——链本身没问题，断点在轨迹窗挡在前面。`bhHostWindow` 的筛选也已核对通过：跳过 gBHWindow（L1522）、跳过非 Normal 层（L1524，轨迹窗 2001 本来就被排除），宿主选择没错。

### 1.2 事一：轨迹窗放行触摸（根因第一，一行修法）

1. `installTrailWindow`（L1731–1757）里，在 L1752（root view 设 NO）之后，给窗口本身加一行：`w.userInteractionEnabled = NO;`。窗口的 hitTest 第一步就是 `userInteractionEnabled == NO → return nil`，触摸直接漏到下层的 gBHWindow 与宿主窗口；标记子视图本来就全是 `userInteractionEnabled = NO`（L2012、2020、2057、2071），只负责画，不接摸，窗口设 NO 对绘制零影响；轨迹窗上没挂任何识别器，不存在“观测器收不到触摸”的副作用。
2. 不许用另一条路：不许给 BHOverlayWindow 加 `hitTest:` 重写——BHOverlayWindow 是 gBHWindow 与轨迹窗共用的类，gBHWindow 必须接摸，靠 flag 区分是多余代码；一律用窗口 `userInteractionEnabled = NO` 这一行。
3. 不许拆轨迹窗、不许把标记改画到宿主窗口、不许关掉轨迹功能——067 的轨迹功能原样保留，只修放行。
4. 注释改掉：L1723–1724 的错误注释改成正确说法——「窗口本身 userInteractionEnabled=NO，hitTest 直接返回 nil，触摸漏到下层；只给 root view 设 NO 是不够的（窗口自身会接住触摸）」。
5. 验收见 §2 第 1–2 条。

### 1.3 事二：入口球 pan 识别器放行 + 诊断日志补强

1. `setup`（L1326–1327）球的 pan 识别器加三行：`pan.cancelsTouchesInView = NO;`、`pan.delaysTouchesBegan = NO;`、`pan.delegate = self;`（BHOverlay 已声明 `<UIGestureRecognizerDelegate>`，L1224，delegate 方法 L1813–1818 返回 YES）。修完后：TouchDown 在按下瞬间到达（压下动画看得见），LP0 与球的 pan 可以同时识别（球拖得动）。
2. `ballTouchDown:`（L1395–1405）诊断前移：把 `BHLog(@"press: down …")` 移到守卫（L1396）之前，改成 `BHLog(@"press: down? panel=%@ springing=%@", _panel ? @"yes" : @"no", _ballSpringing ? @"yes" : @"no")`，守卫仍保留、行为不变——下次若 `_panel` 卡住非 nil，日志里一眼看得到。
3. `setup` 末尾（`BHLog(@"log=")` L1350 之前）加两行安装证明日志：① 球的安装状态 `BHLog(@"ball: window=%@ frame=%@ center=%@ hidden=%d interaction=%d superview=%@", …)`（gBHWindow 的类名/frame、_ball.center、_ball.hidden、_ball.userInteractionEnabled、_ball.superview 的类名）；② 轨迹窗命中探针 `UIView *hit = [gBHTrailWindow hitTest:_ballCenter withEvent:nil]; BHLog(@"trail: hitTest probe ballCenter=%@ -> %@", NSStringFromCGPoint(_ballCenter), hit ? NSStringFromClass(hit.class) : @"nil");`（轨迹窗是全屏原点窗口，屏幕坐标可直接当 hitTest 入参；`withEvent:nil` 合法）——探针必须返回 nil，否则即未通过，不许继续往下编。
4. `installTrailWindow` 的安装日志（L1756）改成 `trail: window installed level=2001 interaction=NO windowInteraction=NO`，把窗口本身的 interaction 状态也写进日志。
5. 不许改的：`trailMakeRecognizers` 的四个识别器参数（L1769–1773）与阈值（LP0 0.0s / LP05 0.5s，L1764、L1767）一处不许动；UIControl 四事件仍是唯一打开路径，不许把 `UITapGestureRecognizer` 加回来；`openPanel` 的 `if (_panel) return` 守卫保留。
6. 验收见 §2 第 3–4、9 条。

### 1.4 回归：067 的三项功能原样保留

1. 收回还触摸：`restoreEntry` 无条件重置 56×56（L1471–1474）、`panelDidCloseAll` 先恢复再清标志（L1694–1695）、收回后宿主窗口重新变 key（L1699–1701）、`closed: ok` 断言（L1708–1716）——全部保留，一处不许动。
2. 按压回弹爆开：`ballTouchDown:` / `ballTouchUpInside:` / `ballTouchUpOutside:` / `ballCancelPress`（L1395–1455）的时序（压下 0.85 → 回弹 0.85→1.08→0.96→1.0 → 爆开）保留；`handlePan:` Began 时取消按压态（L1365–1367）保留。
3. 操作轨迹：观测器挂点（球 superview L1776–1786、宿主窗口 L1787–1806）、分类阈值、标记样式、开关 `BHSwitch_touch_trail`（BHSettingsKeys.h 第 13 行、BHSettings.m `BHAllKeys`）全部保留。
4. 063/064/065 防死局（验证、0.3s recheck、1s 看门狗、终态只许“分类球可见”或“入口球回来”）一处不许动；`_bg` 空白点按关闭保留；`closeAll` 的 0.45s easeIn 飞回 + 1.0s 看门狗保留；066 的 6 项 UI（满屏漂、飞出、Q 弹环、收回弹飞、收回全部、玻璃）不变。
5. 验收见 §2 第 5–8 条。

### 1.5 编译与交付

- Minis 执行本任务书；源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: trail window passthrough + ball pan fix (068)`）。
- 编译走 GitHub Actions（`.github/workflows/bluedhush.yml`，macos + Theos，`make -j1 package DEBUG=0` release 语义与 067 一致；构建产物不得进 Ai-TuTu）。**禁止用沙箱编译**（沙盒已删，见 §0 第 1 条）。
- 取回 artifact `bluedhush-beta`（deb/dylib/plist），核实：deb 内 dylib SHA 与独立 dylib 一致、dylib 为 arm64+arm64e 双架构、build tag `068-20261207`、plist 双包名；三件套覆盖放 `~/workspace/your_files/BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。本轮 TanTa `builds/` 归档跳过（沿用 067 的 GitHub 路线）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-068-panel-wont-open.md`。
- `kBHBuildTag` 改成本轮 `068-20261207`。

## 2. 验收

1. 点球能开面板（事一 + 事二，必过）：真机上点入口球：`press: down?` 行出现（panel=no、springing=no），按下瞬间球缩小变暗（0.85），松手回弹带超调，再爆开分出 4 颗分类球；日志里随后出现 `tap candidates:` 与 `render: branch=host glass=UIGlassEffect`；面板开着时 `tick#` 行恢复（每秒）。任一项不行即未通过。
2. 轨迹窗放行证明（事一，必过）：沙盒日志里 setup 段出现 `trail: window installed level=2001 interaction=NO windowInteraction=NO` 与 `trail: hitTest probe ballCenter=… -> nil`；探针不是 nil 即未通过，不许以“点球能开”代替这条。
3. 按压反馈与拖动（事二，必过）：按住球 1 秒不松手，球全程保持 0.85 + 变暗（不是抬起才突然变）；松手回弹爆开；拖球到新位置，杀进程重进位置还在（LP0 不再卡 pan）。拖不动或压下态看不见即未通过。
4. 守卫可诊断（事二，必过）：`ballTouchDown:` 的日志行在守卫之前——结果 §1 贴改动前后行号；若面板仍打不开，日志里必须能直接看到 `press: down? panel=yes/no` 的值。
5. 收回还触摸（067 事一复测，必过）：打开面板 → 点空白处收回全部 → 在 Blued 身边列表上下滑动、点进一个直播间、点底栏切换到“我的”再切回来，三项都正常；悬浮球仍能点开面板；日志里收回后出现 `closed: ok`，且 `gBHWindow frame` 是 56×56、host key=1。
6. 操作轨迹四种手势（067 事三复测，必过）：真机上面板关闭状态，在身边列表上逐个做：快速点一下、按住 1 秒、快速划一下、慢慢拖一下；录屏里四种标记 + “点按/按压/滑动/拖动”文字都看得清，类型判得对；日志里四行 `trail:`，时间戳与录屏动作对得上。
7. 轨迹开关（067 事三复测，必过）：面板里把轨迹关掉 → 再做四种手势，录屏里无标记、日志里无新 `trail:` 行；再打开，轨迹恢复；12 个功能开关的 n/m 计数与 Tweak.xm SHA 不变。
8. 回归（必过）：066 的 6 项 UI（满屏漂、飞出、Q 弹环、收回弹飞、收回全部、玻璃）不变；063/064/065 防死局全部保留；`render:` 行仍是 `branch=host glass=UIGlassEffect`；12 开关门控未退化（Tweak.xm SHA 未变，`BHSwitchEnabled` 仍 31 处）。
9. 排查顺序（必过）：若修完第 1–2 条后面板仍打不开，不许猜、不许换修法——先贴 `press: down?` / `trail: hitTest probe` / `ball:` 三行日志，再按顺序查：① 轨迹 LP0/LP05 是否抢触摸（临时只摘 LP0/LP05 重测一次，定位后立即恢复）；② 球的 frame/hidden/alpha；③ gBHWindow 的 key/hidden/frame。查完如实报，不猜。
10. 日志落文件：沙盒 `Documents/BHOverlay.log` 有新 `ball:` / `trail: hitTest probe` / `press:` / `closed:` 行，build=068-20261207（Arue 翻沙盒核对；没有文件即未通过）。
11. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
12. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-068-panel-wont-open.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：① 根因核实结论（轨迹窗 hitTest 机制 + 代码行号证据 + 日志行号证据；须写明“只给 root view 设 NO 为什么不够”）；② 事一改了哪里（文件 + 行号，含改掉的错误注释）；③ 事二改了哪里（文件 + 行号，含 pan 识别器三行与三处新日志行）；④ 日志文件完整路径 + `ball:` / `trail: hitTest probe` / `press:` / `closed:` 行格式 + Arue 怎么翻沙盒找。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；全部 UI 项均需真机录屏 + 沙盒日志，静态核对不能算通过）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的两件事（轨迹窗放行触摸 + 入口球 pan 识别器放行与诊断日志 + 保留 067 三项功能）；只改 BHOverlay.m；不动 Tweak.xm；不动 BHSettingsKeys.h、BHSettings.m；不动 12 个开关 key；不做真机测试（真机由 Arue 测，日志由他贴回）。
- 不许把轨迹窗删掉、不许把标记改画到宿主窗口、不许关掉轨迹功能来“修”打不开；不许把 `UITapGestureRecognizer` 加回来当打开路径；不许改 `trailMakeRecognizers` 的参数与分类阈值。
- 063/064/065 的防死局（验证、0.3s recheck、1s 看门狗、终态只许“分类球可见”或“入口球回来”、日志落 Documents/BHOverlay.log）不许回退；066 的 6 项 UI 行为不许回退。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法；观测器只读手势，不许拦截触摸。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
