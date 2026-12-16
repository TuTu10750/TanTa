# BluedHush 无缝衔接交接（2026-12-16 19:47 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位：应用层三钩子设点生效；bar 居中不飘、只在身边页显示；开关/按钮可点；主面板能打开、清透、水面动效已出现；五子卡已改悬浮卡形态（EXP25），但可读性与动效未过关（见下）。
- EXP25 真机结论（Arue 2026-12-16 19:46 原话）：「顶上文字没了，变成了位置坐标，打开/收起动效更乱了，乱飘，选项的子卡片太透明了完全看不清」
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 面板类任务书必须附参考照片+细节图，形态/材质/布局以照片为准，文字为辅；做完逐张对照自检。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP26 bar 地址恢复 + 动效简化求稳 + 子卡可读性（红线不回归）

Tag：076ALBUMCITY26。基线 EXP25 真机包。本轮三件事：①bar 第二行恢复地址文字；②打开/收起动效简化成单一动画通道，不许乱飘；③子卡加磨砂衬底到看得清。开关可点、主卡清透、水面不许回归。

## §0 先看照片，再动手
1. 主面板定版九图：TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图 + exp20-panel.html）。其中 detail-bar/detail-top 是 bar 地址文字的定版形态。
2. 子卡定版图：`reference/exp25-subcard/` 8 张 SVG + exp25-subcard.html（main/coord/alt/hist/fav/search/detail/keyboard）。子卡可读性以这组图为准：衬底透但文字、列表项一眼看清。
3. 失败反例（本轮新增）：`reference/exp26-fail/` 4 张真机视频帧 SVG 包裹：
   - `exp26-fail-bar-coords.svg` bar 第二行是坐标 31.229292, 121.4749，不是地址
   - `exp26-fail-subcard-unreadable.svg` 海拔子卡与主卡、背后列表三层文字糊在一起，完全看不清
   - `exp26-fail-entrance-drift.svg` 打开动效中卡片位置/尺寸乱飘
   - `exp26-fail-exit-drift.svg` 收起动效中卡片乱飘留重影
   另有旧反例 `reference/exp21-fail/`、`exp22-fail/`、`exp23-fail/`、`exp24-fail/`、`exp25-fail/`。
做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除），不许只写「一致」。

## §1 EXP25 真机证据（日志 BHOverlay-0720d3e8.log 19:43–19:44 + 视频 40.9s 逐帧）
### 已成立（红线）
- bar frame 恒 ({131},{70},{178},{34}) center=220，只身边页显示，无飘移；长按开面板两次 present ok=1。
- 子卡形态已是悬浮卡：subcard open/close kind=0/1/2/3 多轮，hostScale=0.955 hostAlpha=0.38 有日志；hit seg/search/close/map 齐，开关可点。
- 水面 tap ripple、frames 推进、关面板 water stop 有行。
### Bug 清单（逐项定性）
1. **bar 地址变坐标**：视频全程 bar 第二行显示「31.229292, 121.4749」。但日志反地理是成功的——19:43:55、19:44:08 两次 `reverse geocode lat=31.229231 lng=121.474909 addr=上海市 黄浦区 人民大道`。定性：bar 标签在 install 时用目标坐标填了第二行，之后反地理结果只更新了面板信息、没回写 bar；或 bar 刷新路径又被坐标覆盖。不是反地理没跑，是 bar 没接上地址。
2. **打开/收起乱飘**：视频帧显示呼出/收起过程中卡片中心和尺寸多段跳变、与子卡交叉重影。日志 entrance landed dur=859/886ms、exit dur=464ms，时长本身不离谱，但画面乱——定性为多段动画叠加同一 transform（掉落位移+生长缩放+Q 弹+高光+水面各自改 transform/alpha，锚点随尺寸变化漂移），子卡入场又与主卡退后动画交叉。Arue 原话「更乱了，乱飘」，本轮求稳优先于花哨。
3. **子卡太透明看不清**：子卡沿用主卡 clear-tint-0.05 无衬底，hostAlpha=0.38 的主卡退后不够暗，子卡文字与主卡文字、背后列表三层叠在一起（失败图）。定版子卡图里是有衬底可读性的，实现把衬底省了。
4. **搜索子卡无日志**：hit search 两次（19:44:33），全程无 subcard open kind=search 行；搜索子卡到底开没开、开的是什么形态，日志对不上账，本轮必须补齐。
5. **旧文案残留**：日志仍有「reduceMotion=1 (若=1 水面/动效降级属预期)」，EXP24 已作废该口径，删掉（EXP25 任务书已要求，未执行）。

## §2 bar 地址恢复（写死）
- bar 第二行永远优先显示地址文字（如「上海市 黄浦区 人民大道」），形态对照 exp20 detail-bar/detail-top 图；坐标只允许作反地理未返回前的临时兜底，且必须在反地理成功后立即回写替换，不许常驻。
- 反地理触发点补齐：install 时若有已存目标点立即反地理回写 bar；设点/确认/子卡选点/开关切换后都回写 bar（开=虚拟地址，关=真实实时地址）；反地理失败自动重试（至少 3 次、间隔递增），全失败才保留坐标兜底并打日志说明。
- bar 文案更新走单一入口函数，禁止其他路径直接写坐标进 bar；日志打 `v26 bar addr=<地址或coord-fallback> src=<install/confirm/pick/toggle/retry>`，真机日志能对账每一次 bar 文字变化。

## §3 动效简化求稳（单一通道，参数写死，reduceMotion 不门控）
### 3.1 总原则
- 任一时刻同一 view 的 transform/alpha 只允许一条动画在跑；新动画开始前先 removeAllAnimations 并从当前 presentation 值接续，不许叠加、不许跳变。
- 锚点固定：主卡动画锚点固定为灵动岛中心到定版中心的直线路径，生长用 transform scale（定版 frame 先摆好、scale 从小到 1），禁止动画过程中改 frame/bounds 导致锚点漂移；终态 transform=identity、frame 精确等于定版值（332×410）。
- 高光扫、水面只动自己的 layer，不碰卡片 transform；水面在落定后才启动，不与呼出动画抢帧。
### 3.2 呼出（一条 spring，总时长约 0.7s）
1. 定版 frame 先就位，初始 transform：scale 约 0.34（约胶囊宽）、中心对齐灵动岛中心、alpha 0→1 前 40% 完成。
2. 单条 spring（damping 约 0.82）把中心移到定版中心、scale 到 1；Q 弹只靠 spring 本身的过冲，不再叠加第二段 scaleY/scaleX 动画；不乱晃、无横向漂移、内容随卡一起动不后蹦。
3. 落定后高光扫一次（0.6s 内完成）；日志 `v26 entrance start`、`v26 entrance landed dur=<ms> frame=<定版frame>`、`v26 spec sweep done`（距 start ≤1.1s）。
### 3.3 收起/确认（一条动画，约 0.45s）
- 单条动画：中心移向灵动岛中心 + scale 缩到约 0.34 + alpha 后段淡出，结束才 dismiss；不许左滑、不许分段、不留残影；动画中途反向操作（连点开关/关闭）从当前值接续不跳。
- 确认：水波+对勾（约 0.35s）后走同一条收起动画；日志 `v26 confirm check`、`v26 exit done dur=<ms>`。
### 3.4 子卡进出（只淡入+轻微上浮）
- 子卡入场：alpha 0→1 + translateY 14→0，0.35s 单条缓动，不缩放、不弹簧过冲；主卡退后同步单条动画到 scale 0.955、alpha 0.30（比 EXP25 更暗，衬托子卡），两者同一动画组、同一时长，不交叉重影。
- 关子卡逆动画回主卡；切换子卡先关旧（0.2s 淡出）再开新，不叠卡；同一时刻只一张子卡。
- 键盘弹出子卡上移照旧（底边距键盘顶 ≥12pt），与键盘同曲线同时长，日志 keyboard shift。

## §4 子卡可读性（对照 exp25-subcard 定版图）
- 子卡加磨砂衬底：blur + 白 tint 适中（目标：背后列表只剩模糊色块、认不出字；子卡文字一眼看清），仍保留玻璃边缘折射/色散/高光；衬底参数写进日志 `v26 subcard glass blur=<值> tint=<值>`。主卡清透 alpha≤0.08 不变，不许把主卡也糊上。
- 文字加粗一档并加轻微阴影；输入框、列表项、按钮各有衬底胶囊（alpha 约 0.55–0.7 白底+内高光），与子卡衬底拉开层次；副行坐标灰字也要看得清。
- 五子卡（坐标/海拔/历史/收藏/搜索）同一套衬底与文字规格；搜索子卡必须真开、日志 `v26 subcard open kind=search`，结果项同列表胶囊。
- 功能不丢：坐标校验落点、海拔更新、历史使用/清除/空态、收藏备注长按编辑持久化、搜索选点、原版弹窗文案、确认存历史、位置/海拔模拟开关语义照旧。

## §5 回归红线
- bar 只身边页显示、居中不飘、深色可读；开关/按钮全可点 hit 日志齐；水面/衬底/子卡不拦截主面板外触摸。
- 主卡 332×410、圆角 38、dimAlpha=0、清透 alpha≤0.08；长按地图选址、图钉、收藏星、bar 长按开面板照旧；钩子 installed=1。
- 删「降级属预期」旧日志文案；reduceMotion 值照打，效果照做。

## §6 日志与验收
v26 日志至少含：judge、glass route 实值、bar addr 回写行（src 齐）、panel present ok、entrance start/landed dur+frame、spec sweep done、exit done dur、confirm check、subcard open/close（kind=coord/alt/hist/fav/search 全）、subcard glass 参数、keyboard shift、drop at switch、water frames>0、water stop (calm)、bar show/hide reason+topVC、hit 各控件。缺一行按没实现报，不许用「代码存在」充数。
真机清单：看 bar 第二行是地址不是坐标 → 长按开面板（单条 spring 掉落落定、不飘不跳）→ 依次开五子卡（衬底看得清、主卡明显退后变暗）→ 键盘上移 → 收藏长按备注 → 拨开关落滴 → 确认对勾吸回 → 再开关闭（不飘无残影）→ 进别人主页 bar 隐藏回身边恢复且仍是地址。
结果文件逐项对照 §0 全部照片（九图+子卡 8 图+失败 4 图），写明每项日志证据行与动画时长实测值。

## §7 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；超 85% 先清。
- Tag 076ALBUMCITY26 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-26.md 立即推，写明推送 commit、清理数字、照片对照、每项日志证据。installed=0 不许交付。
