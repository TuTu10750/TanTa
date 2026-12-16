# BluedHush 无缝衔接交接（2026-12-16 17:30 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位应用层三钩子设点生效；身边页顶部两行位置信息无底色居中、不飘（EXP21 已修）；点按开/关弹窗；长按进地图面板。
- EXP22 真机两问题（Arue 2026-12-16 17:30 原话）：「面板打不开，而且顶部信息文字应该是只出现在身边页上面才对，现在进入其他页面或者别人主页还显示在那个位置」
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP23 面板打不开 + bar 只在身边页显示（开关可点不许回归）

Tag：076ALBUMCITY23。基线 EXP22 真机包。一轮修两问题，不许只修一个。

## §0 先看照片，再动手
定版九图：TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图 + exp20-panel.html）。形态/材质/布局以照片为准。
失败反例：`reference/exp21-fail/` 四图、`reference/exp22-fail/` 两图、本轮新增 `reference/exp23-fail/` 两图：
- `exp23-fail-bar-on-profile.svg`：别人主页顶部仍显示「虚拟定位开 / 上海市 黄浦区 人民大道」——错。bar 只许出现在身边页。
- `exp23-fail-nearby-ok.svg`：身边页 bar 居中深色可读——对，修隐藏时不许把这个弄坏/弄飘。
做完逐张对照自检，结果文件逐项对照（定版图 vs 本轮实现 vs 失败图差异是否消除）。

## §1 EXP22 真机日志证据（BHOverlay-50151119.log，17:28–17:29）
### 面板打不开：长按命中，死在 viewDidLoad 建玻璃
- 长按 6 次全命中：`v22 bar long-press frame=({131},{70},{178},{34}) center=(220,87)` + `bar long-press -> open panel`。不是没命中。
- 首次判定行在：`v22 judge compat=1 sdk=26 reduceTransparency=0 reduceMotion=1`（compat 键存在 → 判定不支持真玻璃，应走 fallback 降级）。
- 但全程 `glass route` 0 行、`card built` 0 行、`v22 card=` 0 行、`entrance` 0 行、`v22 hit` 0 行；每次只有 `v22 panel shown glass=?` / `v22 glass mode=none` / `v21 water route=cpu`（glassMode/water 在 present 后立刻读，viewDidLoad 没跑完所以是 ?/none）。
- 代码实查（Ai-TuTu main BHVLocPanel.m bhv_makeGlass 降级段）：base 是 UIVisualEffectView 后执行 `[base addSubview:tint]`——直接往 UIVisualEffectView 本体加子视图。Apple 规则：子视图必须加进 `contentView`，直接 addSubview 会抛异常/令 effect 失效（查证：UIVisualEffectView 文档与已知 crash 案例）。judge 之后、route 日志之前正好卡在这段，viewDidLoad 中断、card 没建成、viewDidAppear/playEnter 永不发生 → 面板打不开。tint 还没设 frame/autoresizing（零尺寸）。
- reduceMotion=1 是 Arue 真机开了减弱动态效果：动效/水面降级属预期，但面板本体必须照常打开，不许被它门控掉。

### bar 其他页面不隐藏：nav 全栈找 Nearby
- 全程 `bar show` 只有 1 行（17:28:43 `v19 bar show reason=nearby-in-chain(tab0) topVC=BDNearbyBViewController`），`bar hide` 0 行。进别人主页后判定从未翻转。
- 代码实查（BHVLocBar.m bhv_visibility）：遍历选中 tab 的 **nav.viewControllers 全栈**，栈里任何一层类名含 Nearby/MakeFriends 就 found=YES。进别人主页时身边页还在 nav 栈底 → 永远 nearby-in-chain → 永不隐藏。这就是根因，不是判定没跑。

### 结果文件声称 vs 真机
- results/album-city-22.md 声称判定后走 fallback blur-ultrathin + tint 0.06、面板半透明、viewDidAppear 接上 playEnter、水滴绘制、帧数日志。真机：route/card/entrance/hit 全 0 行，面板根本没打开——声称的降级路线在真机第一步就中断了，自检只核了 strings 串存在，没核执行路径能走完。
- 声称 bar 未改动是红线——但 bar 只在身边页显示这条从未真机成立过（全栈判定），本轮必须修且不许弄飘。

## §2 修法（一轮抓齐）
### 2.1 面板能打开
1. tint 改加进 `base.contentView`（base 是 UIVisualEffectView 时），设 frame=bounds + autoresizing；或把 tint 做成 card 的兄弟层叠在玻璃之上。绝不许再对 UIVisualEffectView 本体 addSubview。真玻璃路线同理，内容/tint 一律 contentView 或兄弟层。
2. bhv_makeGlass 全程 @try/@catch 兜底：任何一步抛异常都落到 tint-0.06 半透明档并打日志 `v23 glass exception=<name> fallback=tint`，viewDidLoad 必须走完、card 必须建成。面板打不开 = 本轮失败，没有例外。
3. 材质按 EXP22 判定路线不变：compat 存在/sdk<26/降低透明度 → 直接 fallback ultraThin blur + tint≤0.10；满足才 Clear 真玻璃。纯白不透明即失败；面板半透明、背后列表头像/文字轮廓可见（对照 calm 图）。
4. present 结果日志：present completion 里打 `v23 panel present ok=1 topVC=<类名> glass=<实际 mode>`；viewDidLoad 末打 `v23 card built glass=<mode> dimAlpha=0`；viewDidAppear 打 entrance 行。glassMode 不许再在 present 后立刻读未建成的值冒充结果。
5. reduceMotion=1 时：面板照常打开（淡入即可），水面/掉落降级并打日志证明；=0 时灵动岛掉落+高光扫过+清水面照定版。开关落滴/点滑起波/平静停模拟照 EXP22 §5，水面不拦截触摸。

### 2.2 bar 只在身边页显示
1. 判定改看**当前最上层页面**：选中 tab 的 nav.topViewController（无 nav 时 selected 本身）类名含 Nearby/MakeFriends 才显示；nav 栈底有 Nearby 不算。进别人主页/二级页/其他 tab → 隐藏；返回身边页 → 恢复显示。
2. 例外保活只许两种：我们自己的开关 Alert / 地图面板 presented 在身边页之上时，bar 保持显示（presented 链顶是 Alert/BHVLocPanelVC 且其下 top 是 Nearby）。宿主其他 presented 页不保活。
3. 不确定（无 tabbar/无 selected/转场瞬间）保持上次状态防闪，但确证离开必须隐藏，不许用保活把隐藏吞掉。
4. 不飘红线不变：基准只认主窗口，x=131/center=220（屏宽 440），开菜单/移球/FLEX 不飘，深色字可读，frame 恒 ({131},{70},{178},{34})。

### 2.3 回归红线
- 开关/按钮全部可点（wtap cancels/delays 全 NO、shouldReceiveTouch 避开 UIControl），hit 日志齐。
- dimAlpha=0、card 332×410、圆角 38、钩子 installed=1、功能不丢（收藏/关闭/搜索/手动坐标海拔/历史/收藏夹长按备注/长按选址/位置海拔模拟/确认存历史/弹窗原版文案）。

## §3 日志与验收
v23 日志至少含：judge 判定行、glass route 实值（real/fallback/exception 兜底）、card built、panel present ok + topVC、entrance、bar show/hide reason + topVC（每次翻转一行）、bar frame/center、hit 各控件、drop/tap ripple/water stop（reduceMotion=1 时打明降级原因）。
真机清单：身边页 bar 居中 → 点用户进别人主页 bar 消失 → 返回 bar 恢复 → 切聊天/我的 tab bar 消失 → 回身边恢复 → 开菜单/移球/FLEX bar 不飘 → 长按 bar 面板打开（半透明、周围透明、对照 calm 图）→ 拨两开关可点落滴（或 reduceMotion 降级日志）→ 点地图选址 → 确认/关闭。结果文件逐项对照九图+失败图，写明面板打开与 bar 隐藏的日志证据行。

## §4 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径）；超 85% 先清。
- Tag 076ALBUMCITY23 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-23.md 立即推，写明推送 commit、清理数字、照片对照、glass 实际路线与 bar 判定改法。installed=0 不许交付。
