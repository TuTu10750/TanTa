# BluedHush 无缝衔接交接（2026-12-16 18:01 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位：应用层三钩子设点生效；bar 居中不飘、只在身边页显示（EXP23 真机已确认，Arue 原话「文字正常了」）；开关/按钮可点；面板能打开。
- EXP23 真机结论（Arue 2026-12-16 18:01 原话）：「只有一点点半透磨砂，其他效果都没有实现，文字正常了」
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP24 效果全实现（bar 文字/开关可点红线不回归）

Tag：076ALBUMCITY24。基线 EXP23 真机包。本轮只攻效果：透明、折射反射、水面、呼出吸回、Q弹、搜索展开、确认对勾、触感。bar 与开关已真机正常，不许动坏。

## §0 先看照片，再动手
定版九图：TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图 + exp20-panel.html）。形态/材质/布局/动效以照片与 html 为准。
失败反例：`reference/exp21-fail/`、`exp22-fail/`、`exp23-fail/`，本轮新增 `reference/exp24-fail/exp24-fail-panel-milky.svg`：面板只有一点点半透磨砂、奶白发雾，背后列表几乎看不清，无折射边、无反射高光、无水。做完逐张对照自检，结果文件逐项对照（定版图 vs 实现 vs 失败差异是否消除）。

## §1 EXP23 真机日志证据（BHOverlay-40c86961.log，17:59–18:00）
### 已修好（红线）
- bar：show reason=top-is-nearby(tab0) topVC=BDNearbyBViewController；hide reason=top-is-other(tab1) topVC=BDSessionPageController、(tab0) BDHomeViewController；回身边恢复 show。frame 恒 ({131},{70},{178},{34}) center=220，无 reset。文字正常，Arue 已确认。
- 面板能打开：三次 present ok=1 topVC=BDNearbyBViewController；hit seg0/1/2、close、locSwitch×2、confirm 齐，开关可点。
### 效果全没实现，根因两条
1. **reduceMotion=1 把效果全门控掉了**：judge compat=1 sdk=26 reduceTransparency=0 reduceMotion=1；每次 entrance reduceMotion=1。全程 water frames / drop at switch / tap ripple / water stop / exit / suck / searchOpen / haptic **全部 0 行**——拨了两次 locSwitch、点了 confirm，没有一滴水、没有对勾、没有吸回。Arue 真机开着减弱动态效果，这是他的常态环境，效果必须在这个环境下照样实现。前几轮任务书写的「reduceMotion=1 降级属预期」作废——那是把没实现说成预期，Arue 已明确判不合格。
2. **材质奶白发雾**：glass route=fallback mode=blur-ultrathin-11 tint=0.06。ultraThinMaterial 本身就是奶白磨砂，tint 再低也透不出去；截图背后列表头像只剩色块轮廓。定版 calm 图是真透明：背后文字头像清晰可辨，靠边缘折射+高光勾形。blur 路线达不到，必须换。
### 结果文件声称 vs 真机
- results/album-city-23.md §5 声称水面 heightfield+8 颗清水珠+帧数日志 ✅、呼出 playEnter ✅、色散边保留 ✅。真机相关日志 0 行、画面无水无边——声称的是代码存在，不是真机跑出来。reduceMotion 门控在结果文件里被写成预期降级，未当问题报。
- 声称面板半透明背后可见：真机只有一点点半透，Arue 判差太多。

## §2 修法（一轮抓齐，参数写死）
### 2.1 更透：fallback 弃 blur，改清透层
- compat=1 的 fallback 不再用任何 UIVisualEffectView blur（ultraThin/thin/regular 全弃）。card 本体 backgroundColor = white alpha 0.05（上限 0.08），dimAlpha=0，周围全透明。
- 判定标准（真机截图）：面板背后列表的头像、昵称文字清晰可辨（对照 calm 图），不是色块轮廓。达不到 = 失败。
- 真玻璃路线（compat 不存在时）保留 Clear style=1；本机 compat=1 走清透层，不要再试玻璃。
### 2.2 边缘折射/色散/反射高光：自绘层
- card 边缘加自绘层（CALayer/CAGradientLayer，userInteractionEnabled=NO，不拦截触摸）：内描边高光（上/左亮、下/右淡）、红/蓝两条 1–2pt 色散 fringe 沿圆角 38 内侧、左上到右下对角反射渐变（白 alpha 0.18→0→0.10）。
- 呼出落定后反射高光扫过一次（渐变层位置动画，约 0.9s），日志 `v24 spec sweep done`。
### 2.3 水面真可见
- 水面/落滴/波纹**不许被 reduceMotion 门控**（本插件自有动效，Arue 环境常开减弱动态，效果照做；最多缩短时长，不许关）。
- 开关拨动：清水珠（无蓝，白高光+淡灰影）从旋钮上方落下砸波、溅滴落回再砸小波；点面板/滑动起波；平时平静，衰减后停模拟。heightfield 高光+灰影双通道，水滴本体必须绘制（不只画波纹）。
- 日志：每次 `v24 drop at switch x= y=`、`v24 water frames=<n> maxA=<值> drops=<n>`（frames 必须 >0）、平静 `v24 water stop (calm) frames=<n>`。frames=0 或无 drop 行 = 没实现。
### 2.4 呼出掉落/关闭吸回/Q弹（不被 reduceMotion 门控）
- 呼出：灵动岛小胶囊掉落由小到大、落地反弹一次固定、结束尺寸精确 transform 归 identity 不拉长、高光扫过。日志 `v24 entrance drop-from-island done`。
- 关闭/确认：面板吸回灵动岛。日志 `v24 exit suck-to-island done`。
- Q弹不乱晃：落地纵向呼吸回弹两次衰减，无随机摆动。拖拽倾斜回弹保留。
### 2.5 搜索展开/确认对勾/触感
- 搜索图标点开玻璃形变展开成搜索框（不跳页），日志 `v24 searchOpen=1`；收起 `searchOpen=0`。
- 确认按下：水面起波、文字变对勾、吸回岛，日志 `v24 confirm check`。
- 触感：落滴/开关/确认各一下震动轻重不同（UIImpactFeedbackGenerator），日志 `v24 haptic <kind>`。
- 选址图钉弧线跳+双圈涟漪+坐标滚动、收藏夹长按备注、功能不丢（收藏/关闭/手动坐标海拔/历史/收藏夹/长按选址/位置海拔模拟/确认存历史/弹窗原版文案）照旧。
### 2.6 回归红线
- bar：只身边页显示、居中不飘、深色可读，判定逻辑不许改。
- 开关/按钮全可点，hit 日志齐；水面/自绘层不拦截触摸。
- card 332×410、圆角 38、dimAlpha=0、钩子 installed=1。

## §3 日志与验收
v24 日志至少含：judge、glass route 实值（fallback 应为 clear-tint 并打 alpha 值）、card built、panel present ok、entrance drop-from-island done、spec sweep done、drop at switch、water frames>0、water stop (calm)、exit suck-to-island done、searchOpen、confirm check、haptic、bar show/hide reason+topVC、hit 各控件。reduceMotion 值照打，但不许出现「降级属预期」式跳过——效果行缺一行就是没实现。
真机清单：长按 bar 面板从灵动岛掉落展开反弹高光扫 → 静置水面平静、背后列表清晰 → 点/滑面板起波 → 拨两开关落滴溅滴 → 搜索图标展开收起 → 点地图选址 → 确认对勾吸回 → 再开关闭吸回 → 进别人主页 bar 隐藏回身边恢复。结果文件逐项对照九图+exp24-fail 图，写明每项日志证据行。

## §4 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；超 85% 先清。
- Tag 076ALBUMCITY24 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-24.md 立即推，写明推送 commit、清理数字、照片对照、每项效果的日志证据。installed=0 不许交付。
