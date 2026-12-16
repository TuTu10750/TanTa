# BluedHush 无缝衔接交接（2026-12-16 17:00 刷新）

## 当前状态
- 白块 EXP12 已真机拍板定版，不得回归；不得重引入 contentInset/contentOffset 改法。隐私相册解锁、角标、保存无水印、截图不黑屏、左右滑翻页、照片全屏、底栏三栏均已真机确认。同城现状 Arue 说影响不大先放着，不要动。
- 虚拟定位：应用层 BDLocationService 三钩子设点生效；身边页顶部两行位置信息无底色居中；点按出开/关弹窗；长按进地图面板。
- EXP20 真机三问题：面板白死、开关点不了、顶部文字飘。EXP21 修好后两项：Arue 2026-12-16 16:56 原话「文字不会飘了，面板还是不对，太死了，跟我们预览的差太多了」。开关真机可拨（视频+日志 hit 行齐）。
- 本轮 EXP22 只攻面板材质+水面可见。bar 钉死与开关可点是回归红线，不许改坏（见 §1）。
- 参考资料：TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。
- 先抓齐问题再推；不乱推理乱猜，讲证据；installed=0 不许交付；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 结果文件立即推 GitHub；三件套只叫 BluedHush.deb/.dylib/.plist 同名覆盖不带版本号。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP22 面板材质换思路 + 水面可见（bar/开关不许回归）

Tag：076ALBUMCITY22。基线 EXP21 真机包。两轮材质没进展，本轮按查证结论换路线，不许再反射挑方法碰运气。

## §0 先看照片，再动手
定版九图在 TanTa `bluedhush-exchange/reference/exp20-panel/`（calm/ripple/entrance/detail-switch/detail-confirm/detail-top/detail-map-info/detail-edge/detail-bar，SVG 包裹内嵌原图，另有 exp20-panel.html 互动源码）。形态/材质/布局以照片为准。
失败反例：`bluedhush-exchange/reference/exp21-fail/` 四图 + 本轮新增 `bluedhush-exchange/reference/exp22-fail/` 两图（Arue 真机视频抽帧）：
- `exp22-fail-panel-white.svg`：EXP21 面板仍纯白不透明、无折射反射，背后列表完全看不到；顶部文字已居中可读、开关已拨动（这两项已修好）。
- `exp22-fail-panel-white2.svg`：同上复现，海拔模拟已开，面板仍白死。
做完逐张对照自检，结果文件逐项对照（定版图 vs 本轮实现 vs 失败图差异是否消除）。

## §1 回归红线（已修好，不许动坏）
- 顶部文字钉死：基准只认宿主主窗口，x=131/center=220（屏宽 440），开菜单/移球/FLEX 后不飘，深色字可读。EXP21 日志 bar frame 恒 ({131},{70},{178},{34}) center=220.0，无 reset。
- 开关/按钮全部可点：wtap cancelsTouchesInView/delays 全 NO、shouldReceiveTouch 避开 UIControl，hit 日志齐（locSwitch/altSwitch/confirm/close 真机已打）。
- dimAlpha=0、card 332×410、圆角 38、钩子 installed=1、功能不丢（收藏/关闭/搜索/手动坐标海拔/历史/收藏夹长按备注/长按选址/位置海拔模拟/确认存历史/弹窗原版文案）。

## §2 EXP21 真机日志证据（BHOverlay-5a83c538.log，16:53–16:54）
- 玻璃实际走了 UIGlassEffect：`v21 UIGlassEffect meta methods(3): supportsSecureCoding,effectWithGlass:,effectWithStyle:`；`v21 glass picked +effectWithStyle: effectCls=UIGlassEffect`；`card=({54},{273},{332},{410}) dimAlpha=0.0 glass=UIGlassEffect-effectWithStyle: water=cpu`；`cardBg=clear glassAlpha=1`。即不是降级 SystemMaterial、不是白 backing、不是 dim——UIGlassEffect 本体在真机渲染成纯白不透明。
- 代码实查（Ai-TuTu main BHVLocPanel.m bhv_makeGlass）：候选反射挑中 effectWithStyle: 后以 `objc_msgSend(gCls, sel, 0L)` 调用——传的是 0。
- 水面：hit locSwitch/altSwitch 多次、hit confirm/close 有，但全程无 `drop at switch`、无 `tap ripple`、无 `water stop (calm)`、无 entrance/exit 行。代码实查：playEnter/playExit/sweepHighlight 定义了但从未被调用（无 viewWillAppear/viewDidAppear 调用点）；splashOnSwitch/cardTapped/startIfNeeded 全被 bhv_reduceMotion() 门控且不打日志；BHVWaterView render 只画 heightfield 高光/灰影，水滴本体从未绘制（定版 html 是画清水珠的）。

## §3 查证结论（正确 API，证据链接）
1. `+effectWithStyle:` 是 UIGlassEffect 唯一初始化入口；枚举 UIGlassEffectStyleRegular=0、UIGlassEffectStyleClear=1。EXP21 传 0 = Regular（磨砂重），定版要的是 Clear=1（高透明折射）。裸 init 材质未解析只出普通 blur。
2. 玻璃形状取自 UIView.cornerConfiguration（UICornerConfiguration uniformRadius fixedRadius:38），不取 layer.cornerRadius；clipsToBounds=NO。EXP21 只设 layer.cornerRadius，形状没进玻璃。
3. 内容放 effectView.contentView；interactive/tintColor 是 effect 属性。EXP21 内容是 card 的兄弟子视图、glass userInteractionEnabled=NO。
4. 宿主兼容性（关键）：App 带 UIDesignRequiresCompatibility=YES 时，iOS 26 玻璃视图画成不透明填充；旧 SDK 构建的 App 玻璃路径不成立、只剩 blur 观感。宿主 Blued 为旧 SDK 构建，注入的 dylib 改不了宿主 linked SDK / Info.plist 兼容键——这与「UIGlassEffect 已取到却纯白」吻合。降低透明度（Reduce Transparency）开启时玻璃同样变实色。
证据：
- https://developer.apple.com/documentation/uikit/uiglasseffect
- https://developer.apple.com/documentation/uikit/uiglasseffect/style
- https://github.com/my-name-is-jeff/vitrine/blob/HEAD/.agents/skills/liquid-glass/references/uikit.md （iOS 27 SDK 头文件核对 + tweak 真机验证的 ObjC 用法）
- https://jarx-concepts.github.io/react-native-platform-components/components/liquidglass （UIDesignRequiresCompatibility 时玻璃画不透明填充）
- https://github.com/himanshu-lal4/react-native-liquid-glassmorphism/blob/HEAD/docs/ios-26-liquid-glass.md （Regular=0/Clear=1、旧 SDK 只剩 blur）

## §4 确定路线（判定标准写死，不许碰运气）
1. 先判定宿主玻璃可用性并打日志：读宿主 Info.plist UIDesignRequiresCompatibility、dyld 主程序 SDK 版本（dyld_get_program_sdk_version）、UIAccessibilityIsReduceTransparencyEnabled()、UIAccessibilityIsReduceMotionEnabled()，v22 日志一行打齐。
2. 首选真玻璃（仅当兼容键不存在且宿主 SDK≥26 且降低透明度关）：effectWithStyle:1（Clear）、cornerConfiguration uniformRadius 38、clipsToBounds=NO、内容进 contentView、alpha=1、同窗采样（面板在宿主 key window/modal 路径，M-001）。
3. 降级路线（宿主不满足上条时直接走，不许先试玻璃再白一轮）：UIBlurEffect SystemUltraThinMaterial（或 Light）+ white tint alpha≤0.10 + 色散边/内高光/高光扫过 + 清水面。判定标准：面板必须半透明、背后列表彩色头像/文字轮廓可见；纯白不透明即失败。绝不许 SystemMaterial、绝不许白 backing、绝不许 dim>0。
4. 无论走哪条，日志打 glass 实际类、style 值、判定依据（compat/sdk/reduceTransparency）、各层 backgroundColor/alpha。

## §5 水面可见（对照 exp20-panel-ripple.svg）
- playEnter/playExit 真正接上呈现/关闭路径：呼出灵动岛掉落展开反弹固定、高光扫过；关闭吸回灵动岛；结束 transform identity 不拉长。日志 entrance/exit 必须出现。
- reduceMotion 门控打日志（v22 reduceMotion=0/1）；为 1 时水面/动效降级是预期，但日志要能证明是它关的，不许静默无日志。
- 水滴本体要绘制：清水珠（白高光+淡灰影、无蓝）落下、溅起、落回砸小波，照 exp20-panel.html 参数；heightfield 波纹扩散衰减回平静停模拟。
- 平时平静禁止环境涟漪；点/滑/拨开关才起波。开关落滴日志 drop at switch、点面板 tap ripple、平静 water stop 必须出现；v22 日志加 water 帧数（step 计数）证明模拟真跑。
- 水面不拦截触摸（userInteractionEnabled=NO），开关可点红线不破。

## §6 日志与验收
v22 日志至少含：判定行（compat/sdk/reduceTransparency/reduceMotion）、glass 实际类+style+alpha、card frame、dimAlpha=0、bar frame/center、hit 各控件、entrance/exit、drop/tap ripple/water stop/water 帧数。
真机清单：顶部文字居中→开菜单/移球/FLEX 不飘→长按开面板灵动岛掉落高光扫过、周围透明、面板半透明背后列表可见（对照 calm 图）→静置水面平静→点/滑起清水波→拨两开关落滴溅滴触感→点地图图钉跳涟漪坐标滚动→搜索展开→坐标/海拔/历史/收藏玻璃清水→收藏长按备注→确认起波对勾吸回→关闭吸回。结果文件逐项对照九图+六张失败图，写明白面板已消除的日志证据。

## §7 编译与交付
- 编译前查 Altare 控制台现地址（旧 sg-sgp04 失效；2026-12-16 实查 sg-sgp08:32641，再核）。
- 沙盒清理：编译前清 .theos/旧产物/临时/旧日志，低于 18GiB 配额 80%，报清理前后数字（配额口径，不拿宿主 df 充数）；超 85% 先清。
- Tag 076ALBUMCITY22 进 dylib strings，旧 tag 不残留。三件套同名覆盖推 TanTa builds/；结果 results/album-city-22.md 立即推，写明推送 commit、清理数字、照片对照、玻璃判定依据与实际路线。installed=0 不许交付。
