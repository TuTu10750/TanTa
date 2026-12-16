# BluedHush 无缝衔接交接（2026-12-16 21:15 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位：应用层三钩子设点生效；bar 居中不飘、只在身边页显示、第二行地址已恢复；开关/按钮可点；主面板能打开、水面动效已出现；五子卡悬浮卡形态、子卡磨砂衬底已生效（EXP26）。
- EXP26 真机结论（Arue 2026-12-16 21:14 原话）：「面板开启收起问题还是那样，面板要优化一下，现在太透了不方便观看内容，顶上发现问题了吗，不管开关都是显示的定位关，面板动效也有问题，太奇怪」
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 面板类任务书必须附参考照片+细节图，形态/材质/布局以照片为准，文字为辅；做完逐张对照自检。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP27 bar 状态跟随开关 + 主面板可读性 + 动效再简化（红线不回归）

Tag：076ALBUMCITY27。基线 EXP26 真机包。本轮三件事：①bar 开/关状态跟随开关（单一数据源）；②主面板加适度磨砂衬底到看得清内容；③打开/收起动效再简化成一条淡入+缩放。开关可点、水面、bar 只身边页不许回归。

## §0 先看照片，再动手
1. 主面板定版九图：TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图 + exp20-panel.html）。detail-bar/detail-top 是 bar 开/关文字+状态点+地址的定版形态；主面板衬底可读性以 calm 图为准（透但内容一眼看清）。
2. 子卡定版图：`reference/exp25-subcard/` 8 张 SVG + exp25-subcard.html（main/coord/alt/hist/fav/search/detail/keyboard）。
3. 失败反例（本轮新增）：`reference/exp27-fail/` 4 张真机视频帧 SVG 包裹：
   - `exp27-fail-bar-always-off.svg` 开启弹窗「位置已更新」已弹，bar 仍灰点+「虚拟定位关」+虚拟地址
   - `exp27-fail-main-too-clear.svg` 主面板太透，标题/分段/开关/确认与背后列表文字糊在一起
   - `exp27-fail-subcard-ghost.svg` 子卡开着时主卡内容仍透出重影（副行叠字）
   - `exp27-fail-panel-motion.svg` 面板开启/收起动效奇怪（整卡已全尺寸出现、无自然过渡感）
   另有旧反例 `reference/exp21-fail/`、`exp22-fail/`、`exp23-fail/`、`exp24-fail/`、`exp25-fail/`、`exp26-fail/`。
做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除），不许只写「一致」。

## §1 EXP26 真机证据（日志 BHOverlay-67c98223.log 21:12–21:13 + 视频 42.3s 逐帧）
### 已成立（红线）
- bar frame 恒 ({131},{70},{178},{34}) center=220，只身边页显示；第二行地址已恢复「上海市 黄浦区 人民大道」，bar addr 回写行 6 条。
- 子卡衬底生效：subcard glass blur=thick tint=0.55 三次，海拔/历史子卡文字可读；subcard open kind=1/2/3、close/closed 齐。
- 开关可点：hit locSwitch 两次、drop at switch+haptic 两次；水面 frames 推进到 1132、关面板 water stop (calm)；「降级属预期」旧文案已删（0 行）。
### Bug 清单（逐项定性）
1. **bar 不管开关都显示定位关**：开关值本身在变——bar 点按 toggle 0→1→0→1（21:12:34/37/39/41），面板内 locSwitch=0→1（21:13:01/03），开/关弹窗都正常弹（视频帧「位置已更新」「虚拟定位已关闭」）。但 bar 全程灰点+「虚拟定位关」。日志只有 bar addr 回写行，**没有任何 bar 状态（开/关文字+点色）回写行**；toggle=0 时连 addr 回写都没有（真实地址 21:12:29 已查到「深圳市 龙岗区 3号线/龙岗线」，从未写进 bar），toggle=1 才回写虚拟地址。定性：bar 状态文字/点色在建 bar 时写死为关，之后没有任何路径按开关值刷新；addr 刷新也只认虚拟地址。开关值与 bar 显示是两套数据源。
2. **主面板太透看不清内容**：glass route=fallback clear-tint-0.05 alpha=0.05 无 blur，帧证据标题「选择位置」下透出列表用户名、分段/坐标副行/开关/确认按钮与背后列表文字叠字。EXP24–26 为治「白死」把清透推过头，Arue 本轮明确「太透了不方便观看内容」。子卡 thick tint=0.55 已证明中档衬底可读且仍有玻璃感，主卡照此档位靠。
3. **打开/收起动效奇怪**：entrance landed dur=751ms、exit dur=465ms，时长不离谱，但帧里整卡接近全尺寸直接出现、内容与背后叠字，过渡不自然；子卡开着时主卡 hostAlpha=0.38 退后不够，副行文字透出与子卡叠字重影（失败图）。多轮掉落/生长/Q弹/吸回叠加仍未做出自然感，本轮按 Arue 要求再简化：只留淡入+轻微缩放一条动画，求稳求自然，不再追求掉落。
4. **附带缺口**：本轮日志 search 0 行、keyboard 0 行、confirm 0 行（Arue 本轮未操作到，不算新 bug，但 v27 日志规格照旧保留，缺行按没实现报）。

## §2 bar 状态单一数据源（写死）
- 开关状态只有一个数据源（位置模拟开关的持久值），bar 文字、状态点、第二行地址全部由它派生，禁止建 bar 时写死、禁止各路径各写一份。
- 单一刷新入口 `bhv_refreshBar(src)`：开→第一行「虚拟定位开」+绿点+第二行虚拟地址；关→「虚拟定位关」+灰点+第二行真实实时地址。所有触发点都走它：install、bar 点按切换、面板内 locSwitch 切换、确认位置、子卡选点、回到身边页（bar show 时）。
- 切换后立即刷新（同一 runloop 内），不许等下一次 refresh；关时真实地址未返回前可暂显上次真实地址或坐标兜底，返回后立即回写，禁止关状态下常驻虚拟地址。
- 日志每次刷新打 `v27 bar state=<on/off> dot=<green/gray> addr=<地址> src=<install/tap/switch/confirm/pick/show>`，真机日志能对账每一次开关切换与 bar 显示是否一致；开关值日志与 bar state 日志必须成对出现、值一致。
- 面板内位置模拟开关初始态与 bar 状态同源：开面板时开关位置必须与 bar 显示一致，不许一边开一边关。

## §3 主面板可读性（中档磨砂，子卡同档）
- 主卡弃 clear-tint-0.05：改 blur + 白 tint 中档（参照子卡已验证的 thick tint≈0.55 档位，可微调 ±0.1），目标写死：背后列表只剩模糊色块、认不出字；面板标题/分段/地图信息/开关/确认一眼看清；仍透得出背后明暗与色块，保留玻璃感。
- 边缘折射/色散/反射高光自绘层保留；水面保留（落滴/波纹/平静停），衬底不拦截触摸；dimAlpha 仍 0，面板外不压暗。
- 子卡衬底与主卡同档（blur+tint 同参数），五子卡统一；文字加粗+轻阴影、输入框/列表项/按钮衬底胶囊照 EXP26 不退。
- 日志打 `v27 glass route=<实值> blur=<值> tint=<值>` 与 `v27 subcard glass blur=<值> tint=<值>`，参数与画面一致，不许日志写一套画面另一套。
- 纯白不透明=失败（EXP20/21 反例）；alpha 0.05 全透=失败（本轮反例）；验收标准是定版 calm 图的可读性。

## §4 动效再简化（一条动画，参数写死，reduceMotion 不门控）
### 4.1 打开
- 取消灵动岛掉落/生长/Q弹多段：定版 frame 先就位，初始 alpha=0、transform scale=0.94（锚点卡片中心），单条 spring（damping≈0.9、无明显过冲）0.45s 到 alpha=1、scale=1（identity）；内容随卡一起淡入，不后蹦、不分段出现。
- 高光扫可保留在落定后 0.5s 内完成，只动自己 layer；水面落定后才启动。
- 日志 `v27 entrance start`、`v27 entrance landed dur=<ms> frame=<定版frame>`，dur 应≈450ms。
### 4.2 收起/确认
- 关闭：同一条动画反向 alpha→0、scale→0.94，0.35s，结束才 dismiss；不吸回、不左滑、不留残影；中途反向操作从当前 presentation 值接续不跳。
- 确认：水波+对勾（约 0.35s）后走同一条收起动画；日志 `v27 confirm check`、`v27 exit done dur=<ms>`。
### 4.3 子卡进出（不重影）
- 子卡入场 alpha 0→1 + translateY 14→0，0.3s 单条缓动；主卡内容在子卡打开期间隐藏（alpha=0 或 hidden，只留主卡衬底轮廓退后 scale 0.955），禁止主卡文字透出与子卡叠字；关子卡主卡内容淡回。
- 切换子卡先关旧（0.2s 淡出）再开新，同一时刻只一张子卡；键盘上移照旧（底边距键盘顶 ≥12pt），日志 keyboard shift。
### 4.4 总原则
- 任一时刻同一 view 的 transform/alpha 只一条动画；新动画 removeAllAnimations 后从 presentation 值接续；动画中禁止改 frame/bounds；终态 transform=identity、frame 精确等于定版值（主卡 332×410）。

## §5 回归红线
- bar 只身边页显示、居中不飘、深色可读、长按开面板、点按切换弹窗文案照原版；开关/按钮全可点 hit 日志齐。
- 主卡 332×410、圆角 38、dimAlpha=0；长按地图选址、图钉、收藏星照旧；钩子 installed=1。
- 功能不丢：坐标校验落点、海拔更新、历史使用/清除/空态、收藏备注长按编辑持久化、搜索子卡真开、确认存历史、位置/海拔模拟开关语义照旧。
- reduceMotion 值照打，效果照做，不许门控。

## §6 日志与验收
v27 日志至少含：judge、glass route+blur/tint 实值、bar state 行（每次切换成对）、panel present ok、entrance start/landed dur+frame、exit done dur、confirm check、subcard open/close（kind=coord/alt/hist/fav/search 全）、subcard glass 参数、keyboard shift、drop at switch、water frames>0、water stop (calm)、bar show/hide reason+topVC、hit 各控件。缺一行按没实现报，不许用「代码存在」充数。
真机清单：点 bar 切开（bar 变绿点「虚拟定位开」+虚拟地址）→ 再点切关（灰点「虚拟定位关」+真实地址）→ 长按开面板（淡入+轻缩放、内容看得清、开关位置与 bar 一致）→ 拨位置模拟开关（bar 同步变）→ 依次开五子卡（无重影叠字）→ 键盘上移 → 收藏长按备注 → 确认对勾收起 → 再开关闭（不飘无残影）→ 进别人主页 bar 隐藏回身边恢复且状态正确。
结果文件逐项对照 §0 全部照片（九图+子卡 8 图+失败 4 图），写明每项日志证据行与动画时长实测值。

## §7 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；超 85% 先清。
- Tag 076ALBUMCITY27 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-27.md 立即推，写明推送 commit、清理数字、照片对照、每项日志证据。installed=0 不许交付。
