# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 00:05 刷新）

## 给 Minis 的对接信息
- 本任务 EXP29，tag `076ALBUMCITY29`，基线 EXP28 真机包（代码分支 `albumcity28` commit `67f72e7`）。Arue 2026-12-16 23:35 给真机反馈，助手复述五点、Arue 23:57 确认「对，就是这个意思，动手」，看互动 UI 后 2026-12-17 00:01 定版批准本规格。以本任务书 + §0 照片为准。
- 项目：自研 BluedHush 插件，代码仓 `TuTu10750/Ai-TuTu` 的 `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` 的 `bluedhush-exchange/`（instructions.md 是本任务书，reference/ 是对照资料，results/ 放结果文件，builds/ 放三件套）。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译路线：Ai-TuTu 改代码 → Altare 沙盒 Theos 交叉编 arm64（-j1/-j2）→ 三件套推 TanTa `bluedhush-exchange/builds/`。Altare 地址编译前必须先查控制台现地址再连，不得凭记忆直接用（旧 `sg-sgp04` 已失效；2026-12-16 观察到 `sg-sgp08:32641`，节点会迁移，连不上先查控制台）。配额 1.65 核 / 4GiB / 18GiB 磁盘（cgroup 口径，宿主机 nproc/free/df 数字不作数）。
- 交付规矩：结果文件 `results/album-city-29.md` 执行完立即推 GitHub（不等审查）；三件套只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist` 同名覆盖、不带版本号。installed=0 不许交付。结果文件写明推送 commit。
- 当前状态：白块 EXP12 已真机拍板定版，不得回归，不得重引入 contentInset/contentOffset；隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认；同城现状 Arue 说影响不大先放着，不要动。虚拟定位应用层三钩子设点生效；bar 居中不飘、只在身边页、开/关状态与地址单一数据源同步、顶栏互动动态（EXP28 已成立）；开关可点；地图放大图标键、无边框磨砂玻璃地球、底下小胶囊「取消/确认」（EXP28 形态已成立，方向/缩放本轮修）。
- **水波纹冻结**：EXP28 水波纹 Arue 真机判「非常好，不要动」。本轮禁止改动水波纹代码路径与参数（BHVWaterView 绘制/圈数/衰减/触发点全保留），只许在日志前缀升 v29 时改字符串。验收含波纹与 EXP28 一致。
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 面板类任务书必须附参考照片+细节图，形态/材质/布局以照片为准，文字为辅；做完逐张对照自检。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP29 主面板微透折射 + 子卡气泡修复 + 地球跟手旋转与缩放选址（水波纹冻结、红线不回归）

Tag：076ALBUMCITY29。基线 EXP28 真机包。本轮五件事：①主面板去白板改微透折射；②水波纹一点不要动；③子卡点不出来修根因，气泡从选项冒出；④地球旋转不要反方向、灵敏跟手；⑤地球打开最大化当前位置、双指缩放、缩到最小整球。

## §0 先看照片，再动手（全部新图，SVG 包裹内嵌原图）
定版图 `bluedhush-exchange/reference/exp29-panel/`（+ `exp29-panel.html` 互动源）：
1. `exp29-main.svg` 微透折射主面板：隐约透出后面列表、边缘折射色散边+高光、内容可读，不是白板也不是全透
2. `exp29-ripple.svg` 水波纹细节（标注：与 EXP28 一致，一点不要动）
3. `exp29-bubble.svg` 气泡子卡从「收藏」选项正下方冒出，箭头对准选项中心，主卡不消失
4. `exp29-globe-max.svg` 地球打开：最大化当前位置，图钉在当前坐标、球面放大到当前区域（与小面板同一位置）
5. `exp29-globe-mid.svg` 地球中间缩放层级
6. `exp29-globe-min.svg` 地球缩到最小：整个地球
7. `exp29-capsules.svg` 底下小巧液态玻璃胶囊细节：位置信息 +「取消」/「确认」
失败反例 `bluedhush-exchange/reference/exp29-fail/`（EXP28 真机截图 2026-12-16 23:32）：
8. `exp29-fail-panel-whiteboard.svg` 主面板白板（水波纹在此图里是对的，不要动波纹）
9. `exp29-fail-bubble-dead.svg` 点选项后子卡没出来（面板上只有波纹圈、无气泡）
10. `exp29-fail-globe-whole.svg` 地球打开就是一整个球（应先最大化当前位置）、胶囊偏大
另有旧定版/反例 `reference/exp28-panel/`、`reference/exp28-fail/` 及更早，冲突时以 exp29 定版图为准；水波纹形态以 EXP28 真机效果为准。
做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除），不许只写「一致」。

## §1 EXP28 真机证据（截图三张，无本轮日志）
本轮 Arue 只给了截图、没有日志，如实记录：以下定性靠截图 + EXP28 代码（`albumcity28` `67f72e7`，`BHVLocPanel.m`）对照定位，不靠猜。
Arue 原话（2026-12-16 23:35）：「主面板过于白板了，要带点微透折射，但是目前水波纹效果非常好，不要动，子卡点不出来，3d地球选址不要反方向，另外打开后要显示当前位置，跟在外面面板时的位置一样，属于最大化当前位置，当缩放到最小才是一整个地球的信息」
### 已成立（红线，不许回归）
- 水波纹明显、纯透明无蓝（截图 8 可见大圈透明波纹，Arue 判非常好）——冻结，见对接信息。
- bar 开状态绿点+虚拟地址、主卡尺寸/地图/放大图标键/开关/确认位置都在；地球无边框悬浮、磨砂玻璃、图钉、底下胶囊「取消/确认」形态在。
### Bug 清单（逐项定性，附代码证据）
1. **主面板白板**：截图 8 面板近乎纯白、后面列表透不出来。代码证据：`bhv_makeGlass` 走 `UIBlurEffectStyleSystemThickMaterialLight` + 白 tint 0.55（日志串 `glass route=blur-thick blur=thick tint=0.55`），厚磨砂+半白叠加就是白板根源。定性：材质档位太厚太白，要往微透折射方向调（§2），不是改布局。
2. **子卡点不出来**：截图 9 点选项后只有波纹、无气泡。代码证据（根因已定位）：`openSubCard:` 把气泡 card 建好、子视图全加进 card、设 `self.subCard = card`、播 alpha/scale 动画、打 `bubble open` 日志——但**从未把 card 加进视图层级**（全文件 `[self.view addSubview:` 只有 dim、主 card、地球 overlay 三处，openSubCard 内没有）。气泡不在层级里，动画和日志都是对空气播的，所以点什么都不出来。定性：漏 addSubview，不是命中/手势问题（seg 按钮 target 正常、水波纹能触发证明点击到达）。修法见 §3，且日志要能证明气泡真在层级里。
3. **地球旋转反方向**：Arue 真机判拖动方向反。代码证据：`rotateByDX:dy:` 里 `bhg_rotY(dx * 0.010)` + `bhg_rotX(-dy * 0.010)`，且灵敏度 0.010 rad/px 只有定版预览 0.02 的一半（钝）。定性：符号与预览手感不一致，本轮按 §4 改符号+灵敏度，并写可验收的方向判据。
4. **地球打开是整球、无缩放**：截图 10 打开即整个地球。代码证据：地球只有 pan（maximumNumberOfTouches=1）+ tap 两个手势，**没有 pinch 手势**；球半径 R=148×scale 写死，无缩放状态。定性：缩放功能根本没做，本轮新增（§5），打开默认最大化当前位置。
5. **胶囊偏大**（截图 10 附带）：底下位置胶囊与取消/确认胶囊比定版图大一号，按 `exp29-capsules.svg` 缩小巧。

## §2 主面板微透折射（去白板）
- 目标形态照 `exp29-main.svg`：面板隐约透出后面的身边列表（头像/文字轮廓可辨但不抢读）、边缘有玻璃折射感（色散边红/蓝双环保留、高光边）、斜向反射光带；标题/选项/地址/开关/确认文字全部可读。
- 方向：从 EXP28 厚磨砂 tint 0.55 往微透调——降 tint、换更薄的 blur 档或 clear 玻璃路线自选，但两条红线：纯白白板=失败（截图 8 形态），全透明看不清=失败（EXP27 alpha 0.05 反例）。文字可读靠字重/阴影/局部衬底补，不靠把整卡糊白。
- 气泡子卡衬底同方向微透，但气泡内文字必须可读、不与主卡叠字（可比主卡略实一档）。
- 日志：`v29 glass route=<路线> blur=<档位> tint=<实值>`，实值必须与代码一致；结果文件写明选了哪条路线、tint/blur 实值，并对照截图 8 说明白板如何消除。

## §3 子卡气泡修复（根因：漏 addSubview）
- 修根因：`openSubCard:` 建好的气泡 card 必须 `[self.view addSubview:card]` 并置于主卡之上（bringSubviewToFront），再播从选项长出的动画。只改这一处不够验收——必须证明气泡真出来了（见日志要求）。
- 形态照 `exp29-bubble.svg`：点坐标/海拔/历史/收藏（及搜索），气泡从所点选项正下方冒出，箭头指着该选项、锚点对准选项中心（误差 ≤2pt），从选项处长出来（scale 约 0.25→1 + alpha 0→1，约 0.4s 弹性）；气泡左右钳制屏内、箭头随钳制修正仍对准。
- 主卡一直都在：气泡打开期间主卡 alpha=1、scale=1，不消失、不淡化；返回/关闭气泡缩回选项处，主卡全不透明、无顿挫；切换选项旧气泡先收、新气泡从新选项冒出，同一时刻只一个。
- 功能不丢：坐标校验落点、海拔更新、历史使用/清除/空态、收藏长按备注编辑持久化、搜索真开、键盘上移（底边距键盘顶 ≥12pt）。
- 日志（每次点击成对，缺一按没实现报）：`v29 hit seg<0-3>`（已有 hit 行保留）、`v29 bubble open kind=<coord/alt/hist/fav/search> anchorX=<选项中心x> arrowX=<箭头x> inHierarchy=1`（inHierarchy 必须实测 `card.superview != nil` 后再打，不许写死）、`v29 bubble close kind=<...>`、`v29 bubble returned hostAlpha=1.0`。

## §4 地球旋转跟手（不要反方向）
- 方向判据（验收按这个判）：手指右拖，球面内容（陆地/图钉）跟着往右移；左拖左移；下拖内容下移；上拖上移。EXP28 是反的，改 `rotateByDX:dy:` 符号到满足判据为止，结果文件写明改前/改后符号。
- 360 度自由拖动保留：上下左右任意翻转，轨迹球式无极角钳制；松手惯性滑转自然衰减，惯性方向与拖动方向一致。
- 灵敏度按定版预览手感：整球层级约 0.02 rad/px（EXP28 的 0.010 太钝）；缩放层级越高（放大看当前位置时）灵敏度按比例降低，避免一拖飞出当前区域（预览用 0.02/sqrt(zoom)，可参考）。
- 日志：`v29 globe rotate dx=<px> dy=<px> zoom=<层级>`（拖动结束打一行汇总即可，不要逐帧刷屏）。

## §5 地球缩放选址（打开最大化当前位置，缩到最小整球）
- 打开地球：与外面小面板地图同一位置——球面放大到当前选点区域（最大化当前位置），图钉在当前坐标且位于画面中心附近，地址/坐标胶囊显示当前选点。形态照 `exp29-globe-max.svg`。不是打开就一整个球。
- 双指捏合缩放：连续缩放，放大上限=最大化当前位置层级（再捏大不超），缩小下限=整个地球（球完整入画，形态照 `exp29-globe-min.svg`）；中间层级照 `exp29-globe-mid.svg`。缩放以双指中心/球心为锚，不跳、不飘；缩放与单指旋转手势不打架（双指时不旋转、单指时不缩放）。
- 各缩放层级点按选址都准：点按落图钉、坐标按当前旋转+缩放反算更新；放大层级点按精度要对得上画面位置（点哪图钉落哪）；转到背面图钉隐藏、转回可见。
- 无边框悬浮、磨砂液态玻璃保留 EXP28 形态；底下胶囊按 `exp29-capsules.svg` 缩小巧：位置信息一颗 +「取消」/「确认」两颗小胶囊（确认就两个字）；放大键只要图标。关闭键玻璃圆键保留。
- 「确认」回填主面板（地图图钉/地址/坐标同步，bar 随单一数据源刷新）；「取消」/关闭不改选点。回主面板全不透明无淡化。
- 日志：`v29 globe open zoom=max lat=<纬度> lng=<经度>`、`v29 globe zoom=<层级>`（捏合结束打）、`v29 globe pick lat=<纬度> lng=<经度> zoom=<层级>`、`v29 globe confirm lat=<纬度> lng=<经度>` / `v29 globe cancel`、`v29 globe close`。

## §6 回归红线
- 水波纹冻结：效果/参数/触发与 EXP28 一致，禁止改 BHVWaterView 绘制与圈数衰减；日志 `v29 ripple at=<switch/confirm/tap> rings=<圈数>`、`v29 water frames=<n>` 推进、`v29 water stop (calm)` 照旧。
- bar 只身边页显示、居中不飘、长按开面板、点按切换互动动态与弹窗文案照 EXP28；开关/按钮全可点 hit 日志齐；点击跟手不卡。
- 主卡 332 宽、圆角 38、dimAlpha=0；长按地图选址、图钉、收藏星照旧；确认存历史、位置/海拔模拟开关语义照旧；钩子 installed=1。
- 白块 277→140 等既有功能不回归；bd_statusBar_H 不碰。

## §7 日志与验收
v29 日志至少含：judge、glass route+blur/tint 实值、bar state 行（每次切换成对）、bar anim、panel present ok、entrance landed dur+frame、exit done dur、confirm check、hit 各控件、bubble open（kind 全、anchorX/arrowX 对齐、inHierarchy=1 实测）/close/returned hostAlpha=1.0、keyboard shift、ripple、water frames 推进、water stop (calm)、globe open zoom=max、globe zoom、globe pick、globe confirm-or-cancel、globe close、bar show/hide reason+topVC。缺一行按没实现报，不许用「代码存在」充数；尤其 bubble open 没有 inHierarchy=1 实测行、或气泡没真加进层级，整轮按子卡未修报。
真机清单：长按开面板（微透折射、透出后面、内容可读、不是白板）→ 拨开关（水波纹与 EXP28 一样好）→ 依次点坐标/海拔/历史/收藏（气泡从该选项冒出、箭头对准、主卡不消失）→ 返回（主卡全不透明不顿）→ 点地图放大图标键（打开最大化当前位置、图钉在当前坐标）→ 右拖/下拖地球（内容跟手同向、不反）→ 双指缩小到整球 → 双指放大回当前位置 → 各层级点按落图钉（坐标准）→「确认」回主面板回填 → 再开地球「取消」→ 确认位置对勾收起 → 进别人主页 bar 隐藏、回身边恢复。
结果文件逐项对照 §0 全部 10 图，写明每项日志证据行、glass 实值、旋转符号改前/改后、缩放层级范围实测值。

## §8 编译与交付
- 编译前查 Altare 控制台现地址（不得凭记忆；旧 sg-sgp04 失效，2026-12-16 观察到 sg-sgp08:32641，必须复核）。
- 沙盒清理：编译前清 .theos 缓存/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；磁盘超 85% 先清再编。
- Tag 076ALBUMCITY29 进 dylib strings，旧 tag 076ALBUMCITY28 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-29.md 立即推，写明推送 commit、清理数字、照片对照、每项日志证据。installed=0 不许交付。
