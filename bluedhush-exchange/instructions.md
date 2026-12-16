# BluedHush 无缝衔接交接 / 对接信息（2026-12-16 22:34 刷新，Minis 必须新开会话读本节接手）

## 给新会话 Minis 的对接信息
- 本任务 EXP28，tag `076ALBUMCITY28`，基线 EXP27 真机包。Arue 2026-12-16 22:33 已看互动 UI 定版批准本规格，并明确：本次任务卡带对接信息、Minis 需要新开会话。旧会话上下文不要带入，以本任务书 + §0 照片为准。
- 项目：自研 BluedHush 插件，代码仓 `TuTu10750/Ai-TuTu` 的 `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` 的 `bluedhush-exchange/`（instructions.md 是本任务书，reference/ 是对照资料，results/ 放结果文件，builds/ 放三件套）。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译路线：Ai-TuTu 改代码 → Altare 沙盒 Theos 交叉编 arm64（-j1/-j2）→ 三件套推 TanTa `bluedhush-exchange/builds/`。Altare 地址编译前必须先查控制台现地址再连：旧 `sg-sgp04.altare.global -p 25062` 已失效；2026-12-16 实查观察到 `sg-sgp08.altare.global -p 32641`，但节点会迁移，不得凭记忆直接用，连不上先查控制台。配额 1.65 核 / 4GiB / 18GiB 磁盘（cgroup 口径，宿主机 nproc/free/df 数字不作数）。
- 交付规矩：结果文件 `results/album-city-28.md` 执行完立即推 GitHub（不等审查）；三件套只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist` 同名覆盖、不带版本号。installed=0 不许交付。结果文件写明推送 commit。
- 当前状态：白块 EXP12 已真机拍板定版，不得回归，不得重引入 contentInset/contentOffset；隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认；同城现状 Arue 说影响不大先放着，不要动。虚拟定位应用层三钩子设点生效；bar 居中不飘、只在身边页、开/关状态与地址单一数据源同步（EXP27 已成立）；主面板中档磨砂 tint≈0.55 可读（EXP27 已成立）；开关可点。
- EXP27 真机判退（Arue 2026-12-16 22:09 原话）：「面板还是怪，顶上文字开跟关一点互动动态都没有，面也是，看了子卡返回来主卡还会顿一下，不是流畅动效，水滴效果也没很明显，而且子卡看了菜单再返回整合面板都淡化了，地图加入一个放大按键，点击放大按键会将地图放大为悬浮卡方便选址定位，先出互动UI，确保没问题把图片，细节图等等推上任务卡，本次任务卡需带上对接信息，minis需要新开会话」随后逐条定版（见 §2–§5），22:33 批准推送，并明确放大键只要一个图标、不要「放大地球」文字。
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 面板类任务书必须附参考照片+细节图，形态/材质/布局以照片为准，文字为辅；做完逐张对照自检。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP28 互动动态 + 气泡子卡 + 纯透明水波纹 + 地球仪选址（红线不回归）

Tag：076ALBUMCITY28。基线 EXP27 真机包。本轮五件事：①顶栏与面板开/关要有可见互动动态、过渡流畅；②子卡改气泡从所点选项冒出、主卡不消失、返回不淡化不顿；③水波纹明显、纯透明玻璃反射、一点蓝不要；④地图放大图标键 + 无边框磨砂液态玻璃地球仪 360° 选址；⑤点击跟手不卡。

## §0 先看照片，再动手（全部新图，SVG 包裹内嵌原图）
定版图 `bluedhush-exchange/reference/exp28-panel/`（+ `exp28-panel.html` 互动源）：
1. `exp28-main.svg` 主面板：中档磨砂可读，地图右下放大图标键（只要图标、无文字）
2. `exp28-bar-on.svg` 顶栏开：绿点脉冲 +「虚拟定位开」+ 虚拟地址
3. `exp28-bar-off.svg` 顶栏关：灰点收缩 +「虚拟定位关」+ 真实地址
4. `exp28-ripple.svg` 纯透明水波纹细节：白高光 + 淡灰影，一点蓝不要，不是水滴
5. `exp28-bubble.svg` 气泡子卡从「收藏」选项正下方冒出，箭头对准选项中心，主卡不消失
6. `exp28-returned.svg` 子卡返回后主卡全不透明、无淡化残留
7. `exp28-map-expand.svg` 小地图右下放大图标键细节（只要图标，不要「放大地球」文字）
8. `exp28-globe.svg` 无边框磨砂液态玻璃地球悬浮（无面板边框）
9. `exp28-globe-capsules.svg` 地球选址图钉 + 底下液态玻璃反射胶囊（位置信息 +「取消」/「确认」小胶囊）
10. `exp28-switch-detail.svg` 开关细节：玻璃旋钮拉伸滑动 + 水面透明波纹荡开
失败反例 `bluedhush-exchange/reference/exp28-fail/`（EXP27 真机视频帧）：
11. `exp28-fail-frame-1.5.svg` EXP27 面板开启态
12. `exp28-fail-frame-4.5.svg` 子卡开着时主卡淡化重影（「手动输入海拔」与主卡文字叠在一起）
13. `exp28-fail-frame-8.svg` 子卡返回后主卡仍带淡化感、开关旋钮发蓝
14. `exp28-fail-frame-12.svg` EXP27 面板收起/后续态
另有旧定版/反例 `reference/exp20-panel/`、`reference/exp25-subcard/`、`reference/exp21-fail/` 至 `reference/exp27-fail/`，冲突时以 exp28 定版图为准。
做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除），不许只写「一致」。

## §1 EXP27 真机证据（日志 BHOverlay-73685575.log 22:04–22:06 + 视频 15.5s 逐帧）
### 已成立（红线，不许回归）
- bar 状态同步成立：toggle 0/1 与 `v27 bar state=off/on dot=gray/green addr=上海市 黄浦区 人民大道 src=tap/refresh` 成对；bar frame 恒 ({131},{70},{178},{34}) center=220。
- 主面板 tint=0.55、entrance landed 453–483ms、exit done 363–364ms、frame ({54},{273},{332},{410})、dimAlpha=0。
- 子卡能开能关（kind=0/1/2/3）、keyboard shift 有行、water stop (calm) 有行。
### Bug 清单（逐项定性）
1. **顶栏/面板开跟关没有互动动态**：bar 切换只有文字/点色瞬时替换（日志 toggle 后直接 bar state 行，无任何过渡动画行）；面板 entrance/exit 只有整卡淡入缩放，Arue 判「面板还是怪」。定性：状态变化没有可见的联动动画过程。
2. **子卡返回主卡顿一下 + 整面板淡化**：子卡 open 日志 `hostScale=0.955 hostAlpha=0.38`——主卡被压到 0.38 不透明度退后；帧证据 frame-4.5 子卡与主卡文字重影叠字，返回后整面板仍带淡化感。定性：EXP27「主卡内容隐藏」实际走的是 hostAlpha 退后路线，主卡全程半透，返回恢复又顿。
3. **水效果不明显**：water frames 多次停在 30、maxA=0.0000、drops=0；只有点关闭时 tap ripple 两次、frames 到 56–61。开关拨动无 drop/ripple 行（本轮 hit 只有 seg/close）。定性：水面基本没被操作触发，波纹看不见。
4. **地图没有放大选址**：小地图无放大键，大范围选址不方便（Arue 新增要求，定版为地球仪，见 §5）。
5. **开关旋钮发蓝**：帧证据位置模拟开关旋钮呈蓝色，与定版纯透明玻璃反射不符（Arue 明确一点蓝不要）。

## §2 顶栏与面板互动动态（流畅，不怪不飘不顿不重影）
- 顶栏点按切换必须有可见联动动画（约 0.35–0.45s）：状态点颜色/大小脉冲过渡、状态文字翻转或淡入滑动切换、第二行地址淡入滑动换新；动画与开关值/bar 单一数据源同步，终态仍是开=绿点「虚拟定位开」+虚拟地址、关=灰点「虚拟定位关」+真实地址。形态照 `exp28-bar-on.svg` / `exp28-bar-off.svg`。
- 面板打开/收起：单条动画、从 presentation 值接续、终态 transform=identity 且 frame 精确等于定版值（主卡 332×410）；内容随卡一起出现，不分段后蹦、不乱飘、不重影；中途反向操作不跳。reduceMotion 值照打、效果照做，不许门控。
- 点击跟手：所有控件 touchDown 即有视觉响应（高亮/缩放/波纹起），不许等动画播完才响应；动画期间控件仍可点。日志 hit 行带时间戳可对账响应延迟。
- 日志：`v28 bar anim state=<on/off> dur=<ms>`、`v28 entrance landed dur=<ms> frame=<定版frame>`、`v28 exit done dur=<ms>`，bar state 行照 EXP27 保留成对。

## §3 气泡子卡（从选项冒出，主卡不消失）
- 坐标/海拔/历史/收藏（及搜索）子卡改气泡形态：从所点选项正下方冒出，气泡箭头指着该选项、锚点对准选项中心，从选项处长出来（transformOrigin 在选项中心，scale 约 0.25→1 + alpha 0→1，约 0.4s 弹性缓动）；气泡左右钳制在屏内，箭头位置随钳制修正仍对准选项中心。形态照 `exp28-bubble.svg`。
- 主卡一直都在：气泡打开期间主卡保持全不透明（alpha=1、scale=1），禁止 hostAlpha=0.38 式退后淡化，禁止主卡消失/隐藏内容；气泡衬底中档磨砂（与主卡同档 tint≈0.55）保证气泡内文字可读、不与主卡叠字。
- 返回/关闭气泡：气泡缩回选项处（反向动画），主卡全不透明、无淡化残留、无顿挫；切换选项时旧气泡先收、新气泡从新选项冒出，同一时刻只一个气泡。
- 功能不丢：坐标校验落点、海拔更新、历史使用/清除/空态、收藏长按备注编辑持久化、搜索真开、键盘上移（底边距键盘顶 ≥12pt）。
- 日志：`v28 bubble open kind=<coord/alt/hist/fav/search> anchorX=<选项中心x> arrowX=<箭头x>`、`v28 bubble close kind=<...>`、`v28 bubble returned hostAlpha=1.0`，anchorX 与 arrowX 必须对齐（误差 ≤2pt）。

## §4 纯透明水波纹 + 开关特效（一点蓝不要）
- 水波纹明显：点按/拨开关/确认时，以触点为中心荡开多圈透明波纹（白高光边 + 淡灰影边，纯透明玻璃反射质感），扩散衰减后水面恢复平静并停模拟省电；闲时平静无涟漪。形态照 `exp28-ripple.svg`。不是水滴：不要落滴主体、不要水滴造型。
- 一点蓝不要：波纹、开关旋钮/填充、确认按钮等本轮触及元素禁止蓝色着色（含 EXP27 帧里发蓝的旋钮）；只用白高光 + 淡灰影 + 透明。
- 开关特效：玻璃旋钮拉伸滑动（按下/滑动时旋钮横向拉长、松手回弹），同时面板水面透明波纹荡开；不要圆圈环式特效。形态照 `exp28-switch-detail.svg`。开关可点、hit 日志齐、位置模拟开关与 bar 同源。
- 日志：`v28 ripple at=<switch/confirm/tap> rings=<圈数>`、`v28 water frames=<n>`（操作后 frames 必须明显推进，不许停在 30 且 maxA=0）、`v28 water stop (calm)`。

## §5 地图放大键 + 地球仪选址
- 小地图右下加放大按键：只要一个放大图标（圆形玻璃键），不要「放大地球」或任何文字。形态照 `exp28-map-expand.svg`。
- 点放大键进入地球仪选址：去掉面板边框，地球直接悬浮（无卡片边框/底板）；磨砂液态玻璃效果——半透、磨砂、高光反射、边缘光晕，陆地/经纬线透过磨砂可见。形态照 `exp28-globe.svg`。
- 360 度自由拖动旋转：上下左右任意方向可翻转（轨迹球式，无极角钳制），灵敏跟手（轻拖即转），松手带惯性滑转并自然衰减停下。
- 点按球面落图钉选址：图钉落在点按处，坐标按球面反算更新；转到背面时图钉隐藏、转回可见。
- 地球底下位置信息与按键做悬浮液态玻璃反射胶囊，尺寸小巧不要过大：位置信息一颗胶囊（地址 + 坐标），按键两颗小胶囊「取消」和「确认」（确认就两个字，不要「确认选址」）。形态照 `exp28-globe-capsules.svg`。另有关闭键（玻璃圆键）。
- 「确认」把地球选点回填主面板（地图图钉/地址/坐标同步更新，bar 地址随单一数据源刷新），回到主面板；「取消」/关闭键不改选点直接回主面板。回主面板后主卡全不透明、无淡化。
- 日志：`v28 globe open`、`v28 globe pick lat=<纬度> lng=<经度>`、`v28 globe confirm lat=<纬度> lng=<经度>` / `v28 globe cancel`、`v28 globe close`。

## §6 回归红线
- bar 只身边页显示、居中不飘、长按开面板、点按切换弹窗文案照原版；开关/按钮全可点 hit 日志齐。
- 主卡 332×410、圆角 38、dimAlpha=0、中档磨砂 tint≈0.55 可读；纯白不透明=失败，全透明看不清=失败。
- 长按地图选址、图钉、收藏星照旧；确认存历史、位置/海拔模拟开关语义照旧；钩子 installed=1。
- 白块 277→140 等既有功能不回归；bd_statusBar_H 不碰。

## §7 日志与验收
v28 日志至少含：judge、glass route+blur/tint 实值、bar state 行（每次切换成对）、bar anim、panel present ok、entrance landed dur+frame、exit done dur、confirm check、bubble open/close/returned（kind 全、anchorX/arrowX 对齐、hostAlpha=1.0）、keyboard shift、ripple、water frames 推进、water stop (calm)、globe open/pick/confirm-or-cancel/close、bar show/hide reason+topVC、hit 各控件。缺一行按没实现报，不许用「代码存在」充数。
真机清单：点 bar 切开（圆点/文字/地址联动动画）→ 再点切关（联动动画）→ 长按开面板（流畅不怪）→ 依次点坐标/海拔/历史/收藏（气泡从该选项冒出、箭头对准、主卡不消失）→ 返回（主卡全不透明不顿）→ 拨位置/海拔开关（旋钮拉伸 + 透明波纹明显、无蓝）→ 点地图放大图标键（无边框磨砂玻璃地球悬浮）→ 拖地球 360° 翻转（灵敏、松手惯性）→ 点球面落图钉（坐标更新）→ 点「确认」回主面板（选点回填）→ 再开地球点「取消」→ 确认位置对勾收起 → 进别人主页 bar 隐藏、回身边恢复。
结果文件逐项对照 §0 全部 14 图，写明每项日志证据行与动画时长实测值。

## §8 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 观察到 sg-sgp08:32641，必须复核，不得凭记忆）。
- 沙盒清理：编译前清 .theos 缓存/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；磁盘超 85% 先清再编。
- Tag 076ALBUMCITY28 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-28.md 立即推，写明推送 commit、清理数字、照片对照、每项日志证据。installed=0 不许交付。
