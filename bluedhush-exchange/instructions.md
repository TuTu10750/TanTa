# BluedHush 无缝衔接交接（2026-12-16 18:33 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位：应用层三钩子设点生效；bar 居中不飘、只在身边页显示、文字正常；开关/按钮可点；主面板能打开、清透、水面动效已出现（EXP24）。
- EXP24 真机结论（Arue 2026-12-16 18:21 原话）：「动效动态有了，但是其他面板比如海拔，收藏夹这些面板也要做成悬浮卡片才行，而且风格跟我们现在的液态动效不一样，还有掉落动效啥的没优化好，很多bug」
- Arue 2026-12-16 18:33 已定版子卡悬浮玻璃卡形态（互动预览确认），本轮连掉落优化一起做。
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 面板类任务书必须附参考照片+细节图，形态/材质/布局以照片为准，文字为辅；做完逐张对照自检。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP25 子卡悬浮玻璃卡 + 掉落动效优化（红线不回归）

Tag：076ALBUMCITY25。基线 EXP24 真机包。本轮两件事：①坐标/海拔/历史/收藏/搜索五个子面板全改悬浮玻璃卡，与主面板同款液态风格；②呼出掉落/关闭吸回动效优化到定版参数。bar 文字、开关可点、清透、水面不许回归。

## §0 先看照片，再动手
1. 主面板定版九图：TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图 + exp20-panel.html）。
2. 子卡定版图（本轮新增）：`reference/exp25-subcard/`，共 8 张 SVG 包裹内嵌原图 + exp25-subcard.html：
   - `exp25-subcard-main.svg` 主面板（子卡关闭时形态）
   - `exp25-subcard-coord.svg` 坐标子卡（纬度/经度玻璃输入框 + 取消/确认玻璃按钮，主面板退后变暗缩放）
   - `exp25-subcard-alt.svg` 海拔子卡
   - `exp25-subcard-hist.svg` 历史子卡（玻璃胶囊列表项 + 清除/返回）
   - `exp25-subcard-fav.svg` 收藏子卡（备注名在前、地址坐标在后、长按备注）
   - `exp25-subcard-search.svg` 搜索子卡（搜索框 + 结果胶囊项）
   - `exp25-subcard-detail.svg` 细节放大（列表胶囊/按钮/边缘色散高光）
   - `exp25-subcard-keyboard.svg` 键盘弹出时子卡上移不被遮
3. 失败反例（本轮新增）：`reference/exp25-fail/` 4 张真机截图 SVG 包裹：
   - `exp25-fail-favorites-fullscreen.svg` 收藏夹全屏白页
   - `exp25-fail-history-fullscreen.svg` 已保存的位置全屏白页
   - `exp25-fail-altitude-alert.svg` 手动输入海拔系统弹窗+键盘遮挡
   - `exp25-fail-coord-alert.svg` 手动输入位置系统弹窗+键盘遮挡
   另有旧反例 `reference/exp21-fail/`、`exp22-fail/`、`exp23-fail/`、`exp24-fail/`。
做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除），不许只写「一致」。

## §1 EXP24 真机证据（日志 BHOverlay-3d8cf842.log 18:18–18:20 + 视频 17.75s 逐帧 + 截图 4 张）
### 已成立（红线）
- bar：show reason=top-is-nearby(tab0) topVC=BDNearbyBViewController，frame 恒 ({131},{70},{178},{34}) center=220，无 reset、无飘移。
- 主面板：四次 present ok=1；glass route=fallback clear-tint-0.05 alpha=0.05；card 332×410 dimAlpha=0；hit seg0–3/search/close/locSwitch/fav/map 齐，开关可点。
- 水面：tap ripple、drop at switch×4（haptic=light）、water frames 持续推进、water stop (calm) 有行——动效动态确实有了。
### Bug 清单（逐项定性）
1. **子面板风格断层**：坐标/海拔是系统 UIAlertController 弹窗（截图），历史/收藏是全屏白页 UITableView（截图），与主面板液态玻璃完全两套风格。Arue 原话点名。日志侧：seg=0–3 只有 seg 行，没有任何子卡 present/形态日志。
2. **呼出没有掉落**：视频逐帧（10fps 抽帧）显示面板在约 0.1s 内以接近定版尺寸整卡淡入，内容（地图/开关/确认）分段蹦出；没有灵动岛小胶囊、没有由小到大生长、没有落地回弹。日志 entrance 只有 start/drop-from-island 两行，无阶段/时长/尺寸日志，spec sweep 在呼出后约 1.5–2s 才 done，高光扫与落定脱节。
3. **关闭不是吸回**：视频逐帧显示面板向左上滑走并留残影消失，不是缩小吸回灵动岛。日志 exit suck-to-island done 与画面不符——声称的是意图，不是实际动画。
4. **转场重影**：进/出历史、收藏全屏页时与主面板交叉淡化，画面双重曝光（视频约 9.5s、11.5s 帧）。
5. **键盘遮挡**：坐标/海拔/搜索输入时键盘弹出，确认按钮与面板下半被键盘盖住，卡片不上移（截图+视频约 5s、6.5s、14s 帧）；日志无 keyboard 相关行。
6. **水面停不下来**：water frames 一路涨到 4836 才 stop，关闭面板后仍继续跑约 10s（18:19:56 exit 后 18:20:06 才 water stop frames=1193）；平静衰减太慢、关面板不停模拟，费电且拖帧。日志里还有旧文案「reduceMotion=1 (若=1 水面/动效降级属预期)」残留——EXP24 已作废该口径，删掉。
7. **确认对勾未验证**：本轮日志 confirm 0 行（Arue 未点确认），确认水波+对勾+吸回链路仍无真机证据，本轮日志必须能对账。

## §2 子卡悬浮玻璃卡（形态以 exp25-subcard 图为准）
### 2.1 通用形态（五子卡一致）
- 子卡从主面板上方浮起：宽 332、圆角 38、清透层 white alpha 0.05（上限 0.08）、自绘折射边/色散 fringe/反射高光与主面板同一套绘制；周围全透明、无黑幕、无全屏白页、无系统弹窗。
- 主面板退后：scale 0.955、alpha 0.38、降饱和，0.45s 缓动；子卡入场 translateY 26→0 + scale 0.92→1，弹簧曲线（damping 约 0.72），不拉伸、终态 transform 归 identity。
- 关子卡（✕/返回/取消/确认完成）逆动画回主面板，主面板恢复 scale 1/alpha 1；同一时刻只开一张子卡，切换子卡先关旧再开新，不叠卡、不重影。
- 标题左、✕ 玻璃圆钮右；输入框玻璃胶囊（alpha 约 0.35 底+内高光）；列表项玻璃胶囊（备注/地址主行+坐标副行+右侧「使用/选择」）；清除/返回/取消/确认玻璃胶囊按钮（确认蓝字、次要灰字）。点按起水波（复用水面），触感轻震。
- 键盘弹出：子卡整体上移至键盘上方完整可见（底边距键盘顶 ≥12pt），收键盘回原位，动画与键盘同曲线同时长；日志打 keyboard shift 值。
### 2.2 各子卡功能（功能不丢）
- 坐标：纬度/经度两输入框预填当前值，确认校验范围后落点+逆地理更新主面板信息，取消不改。
- 海拔：海拔输入框（米），确认更新海拔模拟值与主面板信息行。
- 历史：已保存位置列表，点项使用（落点回主面板），清除清空历史（保留原版文案/确认逻辑），空列表显示空态文案不白屏。
- 收藏：坐标收藏夹列表，备注名优先显示、地址+坐标副行；长按备注名称可新增/编辑、持久化、列表即时刷新；点项使用；清除清空收藏。
- 搜索：搜索框输入出结果胶囊项，点项落点回主面板；无结果空态；不跳页。
- 原版弹窗文案（位置已更新/虚拟定位已关闭等）与确认存历史、位置/海拔模拟开关语义照旧。

## §3 掉落/吸回动效优化（参数写死，reduceMotion 不门控）
### 3.1 呼出（总时长约 0.85s，一条连续动画，不许分段蹦内容）
1. 起点：灵动岛位置小胶囊（约 112×30，圆角全圆），alpha 1。
2. 掉落+生长（0–0.45s）：中心从灵动岛移到定版中心（card 332×410、圆角 38 的定版位置），尺寸同步生长；内容随卡一起缩放淡入（alpha 0→1 在前 60% 完成），地图/开关/确认不许后蹦。
3. 落地 Q 弹（0.45–0.85s）：纵向 scaleY 1.03→0.985→1.008→1 两次衰减回弹，scaleX 反相小幅（0.99→1.006→1），不乱晃、无横向漂移；终态 transform=identity、frame 精确等于定版值，不拉长不变形。
4. 高光扫：落定瞬间（约 0.5s 起）反射高光扫过一次，0.6s 完成，与回弹重叠进行，不许拖到 1.5s 后。
5. 日志：`v25 entrance start`、`v25 entrance landed dur=<ms> frame=<定版frame>`、`v25 spec sweep done`（sweep done 距 start ≤1.2s）。
### 3.2 关闭/确认吸回（约 0.45s）
- 卡片缩小并移向灵动岛、圆角收成胶囊、alpha 后段淡出；不许左滑、不许只淡出、不留残影；动画结束才 dismiss。
- 确认：先水波+文字变对勾（约 0.35s），再吸回。
- 日志：`v25 exit suck-to-island done dur=<ms>`、`v25 confirm check`。
### 3.3 水面收尾
- 平静判定收紧：maxA 低于阈值连续约 0.5s 即停；关面板/关子卡立即停模拟并清画布；日志 `v25 water stop (calm) frames=<n>`，关面板后 1s 内必须有 stop 行。
- 删掉「降级属预期」旧日志文案；reduceMotion 值照打，效果照做。

## §4 回归红线
- bar：只身边页显示、居中不飘、深色可读，判定逻辑不许改。
- 开关/按钮全可点，hit 日志齐；水面/自绘层/子卡遮罩不拦截主面板外触摸（点空白收起逻辑照旧）。
- 主面板 card 332×410、圆角 38、dimAlpha=0、清透 alpha≤0.08；钩子 installed=1。
- 长按地图选址、图钉、收藏星、位置/海拔模拟、确认存历史、bar 长按开面板照旧。

## §5 日志与验收
v25 日志至少含：judge、glass route 实值、panel present ok、entrance start/landed dur+frame、spec sweep done、exit suck-to-island done dur、confirm check、subcard open/close（kind=coord/alt/hist/fav/search）、keyboard shift、drop at switch、water frames>0、water stop (calm)、bar show/hide reason+topVC、hit 各控件。缺一行按没实现报，不许用「代码存在」充数。
真机清单：长按 bar 看小胶囊掉落生长回弹高光扫（内容不蹦）→ 依次开坐标/海拔/历史/收藏/搜索子卡（悬浮玻璃、主面板退后、关回主面板）→ 键盘弹出子卡上移 → 收藏长按备注 → 拨开关落滴 → 确认对勾吸回 → 再开关闭吸回（不左滑无残影）→ 进别人主页 bar 隐藏回身边恢复。
结果文件逐项对照 §0 全部照片（九图+子卡 8 图+失败 4 图），写明每项日志证据行与动画时长实测值。

## §6 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；超 85% 先清。
- Tag 076ALBUMCITY25 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-25.md 立即推，写明推送 commit、清理数字、照片对照、每项日志证据。installed=0 不许交付。
