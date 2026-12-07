# 任务 069：去广完善 + 增强分类球 + 轨迹去文字 + 动效打磨

> 基线 = 068 提交 `11521357` + tag `068-20261207`。
> REV1（2026-12-07 12:16）：Arue 纠正两点——① §1.6 改为挂现有去广开关实现（功能已在去广里，只是没实现；身边页上面两块属去交友横幅），不再硬去掉；② 新增 §2.5：开分类球后横框去除（会挡住功能球）。其余不变。若已按旧版开工，以本版为准重读。
> 构建 tag：`069-20261207`。结果文件：`bluedhush-exchange/results/task-069-cleanup-enhance.md`（TanTa 仓库）。
> 只改 `BHOverlay.m` / `BHSettingsKeys.h` / `BHSettings.m` / `Tweak.xm`（按需）。
> 编译走 GitHub Actions，不走沙箱。不推 IPA / 可执行文件 / 原版 dylib / 老师材料 / 激活码值。

---

## §0 基线与先读要求

### 0.1 基线（动手前先对上，错一个就停下来问）

| 文件 | 基线状态（068 提交 `11521357`） |
|---|---|
| `BHOverlay.m` | 2155 行，SHA-256 `4649f242de76…`（注意：068 结果文件曾笔误写成 `4648…`，以实测为准），`kBHBuildTag = @"068-20261207"`（L12） |
| `Tweak.xm` | 806 行，SHA-256 `5393c47c8f78…`（067 基线，未变） |
| `BHSettingsKeys.h` | 16 行，13 个 key（12 功能 + `BHKeyTouchTrail @"BHSwitch_touch_trail"`） |
| `BHSettings.m` | 45 行，`BHAllKeys` 列全部 13 个 key，默认值全 YES |
| 构建 tag | 本任务改为 `069-20261207`（只改 `kBHBuildTag`；`Tweak.xm` 不动则不动它） |

### 0.2 第一要务：先读清楚再动手（工程量大，这条是硬要求）

动手写任何一行代码之前，必须先把下面四样读完、定位清楚：

1. **读新日志** `BHOverlay-6929239d.log`（068 真机实测，671 行，沙盒 UUID `6F7DA6C5-6A57-412E-BCD5-4849757B6A88`）。068 verdict 见附录 A——重点是轨迹坐标异常那 5 条（§3.6 的核查项就从这里来）。
2. **读沙盒挂载内容**。Minis 上已挂载 app 沙盒文件夹（UUID `6F7DA6C5-6A57-412E-BCD5-4849757B6A88`，与新日志里的沙盒 UUID 一致，即同一份 app）。**挂载内容只读查阅，禁止修改 / 删除沙盒内任何文件。** 查什么：宿主类表、视图层级、相关资源文件、以及每个要去掉的区块到底属于哪个类 / 哪个方法。
3. **读当前源码 + 参考材料**：Ai-TuTu `projects/bluedhush/` 当前源码；`reference/host-glass-inventory/`（身边 / 我的 / 聊天三页的控制器类名与方法线索，见附录 C）；starter-source 分类材料。
4. **看录屏 + 截图**：50 秒录屏（身边页 / 我的页 / 操作轨迹实测）与聊天页截图，逐项定位每个要去掉的区块在画面上的位置，再对应到类 / 视图。核查事实见附录 B。

**找不到类名不许硬编码猜。** 某个要去掉的区块，如果在沙盒 + 日志 + 源码里定位不到所属类 / 方法，就先不动它，把"定位不到、缺什么证据"写进结果文件，不要编一个类名上去凑数。定位到一半拿不准的，同样写进结果文件，不要凭感觉下手。

### 0.3 068 真机 verdict（回归基线，见附录 A 全文）

068 修复已确认有效：轨迹窗 `interaction=NO windowInteraction=0`，hitTest probe 为 nil，面板能开（`panel verified` ×8）、能收（`closed: ok` ×7，收起后页面恢复可操作），按压 ×7，轨迹 点按 ×56 / 滑动 ×13 / 拖动 ×2 / 按压 ×0（按压本轮没人做 0.5s+ 按住，属未覆盖，不是故障），无报错 / 崩溃。069 不得把这些弄坏（验收 §3.5）。

### 0.4 录屏核查先说清楚的一件事：「增强」黄色 pill 不存在

50 秒录屏抽约 22 帧，全程没有出现「增强」二字。黄色 pill 只有三类：轨迹标记 pill（点按 / 滑动）、打开态横条 pill（全关 / 轨迹开 / ✕）、分类球本身。最像「增强」的两个是小漂移态的去广分类球（白底圆，「去广」+ 闪光图标）和打开态横条里的「轨迹开」黄 pill。**结论：068 成品里没有增强分类球，「增强」是 069 新建的第 5 个分类球。** 任务书不写"已有增强 pill"；Minis 真机复核确认无同名元素后再建（§2.2 末）。

---

## §1 目标清单

### 1.1 身边页去广：全部完全去除 + 去掉占位 + 页面适配（不能留空白）

- 去掉「等你聊天」那一行（含入口）。注意：录屏 t30 的「此刻等你聊天」子页（219 人正在等你聊、智能排序 / 距离优先、3 列人网格、随机速聊每日 3 次 / 开启呼唤）是从这一行点进去的；入口去掉后该子页即不可达——**核实无其他入口**（例如其他页面是否还有跳转到该子页的入口），有则写进结果文件。
- 去掉它上面的三个卡片：在线匹配（粉，今日剩 10 次 / 实时缘分速配）/ 语音交友（紫，声音遇见真诚 / 今日剩 5 次）/ 社交测试（黄绿，测测你的 GBTI）。
- 去掉「深圳」城市页：点顶部「深圳」打开的城市选择页，含入口按钮（顶栏「交友 深圳」里的「深圳」）。入口去掉后城市选择页即不可达——**核实无其他入口**（例如动态页的城市 toast `BDChoseCityToastView`、身边页其他城市入口），有则写进结果文件。
- 线索类名（先验证再动手，不要直接当结论用）：`BDNearbyBViewController`（389 方法，顶栏 / 城市，`_showTopCityBubbleView`、`p_selectedPlaceMarkNoti:`、`cityChange:`）、`BDNearbyMakeFriendsController`（171，交友列表容器，`_topView @"BDNearbyTopFixView"`、`_callPopView @"BDNearbyCallPopView"`）、`BDNearbyTopFixAtTheMomentView`（32）/ `BDNearbyTopFixAtTheMomentView_V2`（59）/ `BDNearbyTopFixAtTheMomentTipsView`（21）（"AtTheMoment" = 此刻 / 等你聊天一带）、`BDNearbyTopFixView`。
- fkj starter 里**没有**这些目标的现成 hook（grep 等你 / 在线匹配 / 语音交友 / 社交测试 / 呼唤 / 直播精选 / BLUED X / 创作有光 / 直播频道 / 我的钱包 / 健康服务——零命中），必须从沙盒定位，不能抄 starter。

### 1.2 我的页：只留最上面个人信息 + 右上角设置按钮，其余全部去掉

- 保留：顶部个人信息（头像、名字、关注、粉丝、来访）+ 右上角齿轮设置按钮。
- 去掉（录屏 t02 / t06 / t10 / t14 确认的全部其余区块）：BLUED X 横幅（蓝渐变，开通会员尊享 36 项特权）、呼唤（快速交友聊天）+ 超级曝光（动态上热门）、更多服务（影子特权包…）、我的钱包（弯豆充值）、健康服务（HIV 服务 / 健康商城 / 淡蓝公益 HIV 检测 / 男性健康关爱中心 / HIV 健康科普）、其他服务（彩虹分 74 / 彩虹权益 / 帮助与反馈）、创作有光横幅（Blued 2026 年度十大…；一周 PLOG 为轮播第二项）、直播频道（快速开播 / 开启直播，粉丝团 / 财富等级 LV0）。
- 线索类名：`BDMineViewController2`（50，实际 Tab，`setupUI` + collectionView + `navView @"BDMineTransNavView"` + `_bgGradientLayer`）、`BDMineViewController`（56，`setText_banners:`、`setOthers:`）、`BDMineHeaderView`（93，头像 / 名字 / 关注 / 粉丝 + VIP 卡 `p_setupVipCardData:`）。
- 约定：「66% 编辑资料」pill 与来访红点徽章（+30）默认保留（属于个人信息头）；如 Arue 另有说法，以验收反馈为准，下一任务处理，不要在本任务里顺手扩范围。

### 1.3 聊天页：去掉最上面「开启呼唤」「直播精选」两个卡片

- 聊天页截图确认：标题 聊天 + 16 未读 badge；两卡片开启呼唤（更多人看到你，一键开启）/ 直播精选（热门帅哥主播，去看直播）；其下聊天列表；悬浮球在右边缘。
- 线索类名：`BDSessionViewController`（402，`viewWillAppear:` 调 `p_sessionListHeader1IfNeeded` 与 `p_sessionCallLiveHeaderIfNeeded`——很可能是两卡片的构建入口，**先验证再动手**）、`BDSessionPageController`（75）、`BDSessionCell`（173）。

### 1.4 新增「增强」分类球，轨迹开关移入；轨迹文字去掉只留图形

- 第 5 个分类球「增强」（§2.2）。
- 操作轨迹开关从各组横条移入增强球（§2.2）。
- 轨迹标记的文字提示去掉（点按 / 按压 / 滑动 / 拖动四字），只保留标记图形（§2.3）。

### 1.5 悬浮球动效打磨

- 用缓动曲线、弹簧物理、速度连续完善动态动画逻辑与曲线，减少生硬感、顿感，做到流畅自然（§2.4）。改前录屏留底、改后同场景录屏对照。

### 1.6 新去除项挂到现有去广开关下实现（Arue 纠正：功能已在去广里，只是没实现）

- §1.1–1.3 的新去除项**不再硬去掉**，全部挂到现有去广开关下实现：**开关门控——开 = 去掉，关 = 恢复**；开关默认开（与现有 12 开关默认值一致）；不新增开关（去广环 7 颗已满）。
- 映射按开关名字语义定。Arue 已明确：**身边页上面两块属去交友横幅**。原版依据（封存 054 设计，36 项 purify 清单）：`purify_banner` 全局横幅、`purify_session_card` 聊天页卡片、`switch_purify_mine_page` 我的页净化、`purify_mine_ad` 我的页广告、`purify_call_header` 呼唤头——原版里这些去除本就是开关门控的净化功能，v1 的 7 个去广开关是其子集落点。
- 映射表（Minis 按表实现，结果文件逐项写明实际挂的开关；映射拿不准的写进结果文件，不要擅自改挂）：
  - `BHSwitch_no_dating_banner` 去交友横幅：身边页三卡片（在线匹配/语音交友/社交测试）、等你聊天行、聊天页开启呼唤、聊天页直播精选、我的页 BLUED X 横幅、我的页呼唤+超级曝光。
  - `BHSwitch_no_carousel` 去轮播广告：我的页创作有光横幅（轮播，含一周 PLOG 第二项）。
  - `BHSwitch_no_nearby_ad` 去身边广告：深圳入口（身边页顶栏入口清理）。
  - `BHSwitch_no_dating_banner` 去交友横幅（暂挂）：我的页其余服务区块（更多服务、我的钱包、健康服务、其他服务、直播频道）——v1 无 `switch_purify_mine_page`，暂挂横幅统一门控；如 Arue 要单拆开关，下一任务处理。
- 开关语义与现有 7 个去广开关一致（开 = 去掉，关 = 恢复）；生效时机与现有开关相同；开关读 `BHSettings` 现有 key，不新增 key。

---

## §2 实现要点

### 2.1 去除手段：两条路线（按顺序选）

**路线 A（首选）：BOOL getter / 数据源返回空。** 复用 `Tweak.xm` 现有模式（806 行，SHA `5393c47c8f78…`）：

| 现有 Hook | 模式 | 复用点 |
|---|---|---|
| Hook 4 `BDNearbyDataAdapter` | 数据源返回 nil + 吞 `setAdmsArray:` / `setOriginUserAdsArray:` | 数据层去除的首选范式 |
| Hook 6 `_TtC5Blued24BDAdPicturesCarouselView` | 吞 `setAdDataArray:`（空数据） | 数据为空即无内容、无占位 |
| Hook 7 `BDNearbyMakeFriendsSubPageManager` | `%orig` 后过滤数组（去掉 `BDNearbyInsertFloor` 项与 `is_ads != 0` 的项） | 列表混排内容的数据层过滤 |

- 新目标能走数据源的一律走数据源（例如「等你聊天」行若是列表 section / 数据源项，返回空；三卡片若是 header 数据，返回空；聊天页两卡片若是 header 数据，返回空）。
- 所有新 hook 遵守 hook-discipline：首行入口日志；入口日志为 0 时只查安装、不改函数体；同一方法只装一套钩子；同一修法最多两轮；写 replacement 前先核 `objc_meta.txt`（类型）。

**路线 B（次选）：视图 hide + 强制重新布局消占位。** 复用 Hook 5 `_TtC5Blued22BDDatingListHeaderView` 模式：`view.hidden = YES` + 高度约束 `constant = 0`（或父容器重新布局 / 移除）。

- **禁止只 hidden 不消高度**（会留空白）；禁止只改透明度；禁止把视图移出屏幕外假装去掉。
- 每处去除后录屏 / 截图对照：同一页面、同一滚动位置，去除前后对比，无空白残留、无错位、无崩溃。
- 路线 A 走不通才用路线 B；用路线 B 的地方，在结果文件里逐项写明类名、方法、约束处理。

### 2.2 增强球：第 5 个分类球（`BHOverlay.m`）

- `buildGroups`（L530–556）新增第 5 组：title `增强`，full `增强`，icon `"wand.and.stars"`（SF Symbols；iOS 14+ 有；若真机不显示，换 `"slider.horizontal.3"`），items 只有一项：`{BHKeyTouchTrail, short: 轨迹}`。
- `spotForIndex:`（L557–570）**必须新增第 5 个漂移锚点**。现状只有 4 个锚点，`default:` 分支与 idx 3 同点 `(0.62W, 0.62H)`——idx 4 会与 idx 3 重叠。新增一个点（例如 `(0.50W, 0.85H)` 或 `(0.80W, 0.80H)`，自选），与现有 4 点保持 ≥62px 分离（漂移分离阈值，见 tick: L741）。
- 顺带审计全文件写死的 "4"：`bhIsRenderable` L629 `count < 4`（5 颗仍通过，不用改，但要确认）；其余均按 `_balls.count` / `_groups.count` 循环，已查无其他按球数写死的逻辑；**L1813 的 `i < 4` 是 4 个轨迹识别器（tap / pan / LP0 / LP05），与球数无关，别碰**。
- 轨迹 pill 取消：五组横框全部取消（§2.5），轨迹 pill 不再建；`buildBarForGroup:`（L975–1048）的横框部分与 `refreshTrailPill`（L1049–1052）随横框删除，死代码一并清理，不要留着"以后用"。
- 增强组无横条：轨迹开关只剩环内「轨迹」功能球一个入口，点按切换，黄填表示开；不显示 n/m，不显示全开 / 全关 pill，不显示「操作轨迹 已开 / 已关」文字。
- 功能球「轨迹」：点按即切换 `BHKeyTouchTrail`（与其他功能球同一处理）；开态黄填（与其他球一致）。
- 语义不变：`BHKeyTouchTrail` 仍不计入任何 n/m、不参与任何全开 / 全关、不进 `Tweak.xm`；开关默认开（`BHSettings.m` 默认全 YES 已含该 key）。
- 视觉：分类球 56px 玻璃球 + 2 字名「增强」+ 线条漫画风图标，与其余四球一致；不引入新颜色。
- 真机复核：验收前确认宿主里不存在已有的「增强」元素（录屏 50s 全程未见「增强」二字，见 §0.4）；若沙盒 / 真机上另有同名入口，先停下来写进结果文件，不要重复造。

### 2.3 轨迹标记去文字，只留图形

- `trailLabelPill:` 的 4 处调用全部去掉：L1979「拖动」/ L2079「点按」/ L2093「按压」/ L2130「滑动」；方法本身删除（避免死代码）。
- 只留图形（其余代码不动）：
  - 点按：28px 黄实心圆（L2072–2078）。
  - 按压：黄圆环 + 0.35s 放大到 44/14 倍（L2086–2097）。
  - 滑动：黄折线 + 箭头（L2100–2129）。
  - 拖动：实时白线、完成变黄（L1965–1984，含 live line）。
- 其余不变：标记最多 8 个（超了删最旧，L2044–2049）、1.0s 后 0.3s 淡出（`trailScheduleFade` L2055–2067）、轨迹开关语义不变。
- 注意：去掉文字后，四种手势仅靠图形区分——点按（实心圆）vs 按压（圆环 + 放大）vs 滑动（线 + 箭头）vs 拖动（白线 → 黄线），图形本身已有区分，不用补新图形；验收录屏核对四种图形都能认出来。

### 2.4 动效打磨（现状逐段定位 + 具体改法）

现状（`BHOverlay.m`，行号以 068 基线为准）：

- `tick:` L644–830（CADisplayLink 60fps，L620）：漂移速度向 24pt/s 指数衰减 `expf(-dt*1.8)`；每帧 1% 概率随机转向 ±45°；边界硬钳制 + 速度取反（硬反弹）；两球 <62px 硬推开；展开组硬排斥到 170px（每帧直接改 center）；呼吸 `1.0+0.045*sin(now*brSp+brPhase)`；果冻 `1.0+0.1*jelly*sin(jt*14)`；展开球 bob `sin(_bobT*0.9)*6, sin(_bobT*1.25)*9` @1.15×。
- 飞入：0.55s `BHEaseOutBack`（L635–640，c1=1.70158），0.06s stagger。
- 功能球环展开：0.52s keyframes，0.045s stagger（L923–944）——**注意：关键帧从 relativeStartTime 0.70 才开始动，前 70% 时间球静止，后 0.15s 内完成移动（顿感来源之一）**。
- 按压：TouchDown 0.08s 到 0.85 / alpha 0.75（L1416–1421）；松手 CAKeyframeAnimation transform.scale `[0.85,1.08,0.96,1.0]`、keyTimes `[0,0.55,0.8,1.0]`、0.45s、单一 easeOut（L1438–1445）——固定关键帧表，不是真弹簧；且与 0.45s alpha 动画、0.45s 后 dispatch_after 开面板三段串行。
- 取消按压：0.15s 回 identity（L1462–1468）。
- `closeAll` L1154–1190：0.45s easeIn，0.05s stagger，飞回入口、缩到 0.35、alpha 0——easeIn 起步慢后段加速，收尾发冲；1.0s watchdog。
- 拖动：`handlePan` L1377–1405——1:1 跟手，无弹簧滞后，松手速度直接丢弃、无减速滑行、无落点回弹。
- 呼吸：`BHBallView startBreathing` L269–280——CABasicAnimation transform.scale 1.0→1.06，1.7s，autoreverse，无限循环，easeInEaseOut（与按压 transform 打架，故按压前先 `stopBreathing` L1414）。
- 轨迹标记淡出：1.0s 后 0.3s UIView 默认曲线淡出（L2055–2067）。
- 涟漪 `showRippleAt` L955–970：0.55s 放大 2.1× + 淡出（默认曲线）。

改法（逐项可落地，缺一不可，只调数字不改结构不算完成）：

a. **漂移改真弹簧**：每颗球加速度–速度状态（vx, vy），目标速度 24pt/s 方向缓变（用角速度连续转向代替每帧 1% 概率 ±45° 跳变）；边界用软弹簧回弹（进入边界带即施加与侵入深度成正比的回复力，速度不归零、不取反，保留切向速度）；两球分离用弹簧斥力（重叠量成正比的力，平滑分开，不硬推）；展开组 170px 排斥同样改弹簧力，不直接写 center。
b. **速度连续**：所有位置变化走同一积分器（`tick:` 内 dt 积分），禁止在 `tick:` 外直接改 `ball.center`（除初始化 / 拖动）；弹出 / 收起 / 飞入的动画曲线与漂移速度衔接（动画结束时把末速度交给漂移系统，不从 0 冷启动）。
c. **环展开关键帧**：去掉 0.70 死区（关键帧从 0 开始，或改用 spring 动画）；duration 按距离定（远球稍长，近球稍短，基准 0.45s ± 0.1s）；stagger 保持 0.045s；iOS 17+ 优先用 UIViewPropertyAnimator + UISpringTimingParameters（dampingRatio ~0.8），低系统回落到现有 keyframes 但补齐前段。
d. **呼吸缩放**：保持正弦连续相位（现有 `1.0+0.045*sin` 已是连续相位，保留），但呼吸与果冻 / 展开 bob 叠加时用同一相位时钟（now），避免多正弦拍频抖动；按压打断呼吸后恢复时从当前相位续接，不从 1.0 重起。
e. **拖动跟手**：pan 时球位置用弹簧追踪手指（stiffness ~300，damping ~20，滞后 1–2 帧的跟随感而非死跟）；松手时取 `velocityInView` 速度，带减速滑行（摩擦衰减 `expf(-dt*3)`）直至速度 <5pt/s 再交回漂移；落点 clamp 用软边界。
f. **按压回弹**：把固定关键帧表 `[0.85,1.08,0.96,1.0]` 换成真弹簧（CASpringAnimation 或 UIView spring，dampingRatio 0.55–0.65，initialVelocity 从按压下压速度继承）；松手瞬间不重置 transform（不从 0.85 硬起跳，用当前 presentation 值续接）。
g. **收起 closeAll**：easeIn 改 easeInOut 或 spring（起步不再发滞、收尾不再发冲）；stagger 0.05s 保留；收尾 scale 0.35 → 0 的 alpha 与漂移交接平滑。
h. **标记淡出**：0.3s 默认曲线改 easeOut（或 easeOutCubic），1.0s 停留不变。
i. **性能**：动画期间不重建 UIVisualEffectView / 不改 blur 参数（blur 只建一次）；`tick:` 内避免重复创建对象（复用 NSValue / CGPoint 计算）；真机验收录屏核对动画期间无掉帧感。
j. **留底对照**：改动前先用 068 成品录一段基准（身边页漂移 + 开合 + 拖动 + 按压，同一场景、同一时长）；改完后同一场景再录一段，两段并排验收；动效验收以录屏为准，不以模拟器为准。
- 禁止：只调数字不改结构（比如只把 0.55 改成 0.45 交差）；禁止引入第三方动画库；禁止为"顺滑"牺牲响应（点球开面板仍须在松手后立即有反馈）。

### 2.5 开分类球后横框去除（Arue 纠正：会挡住功能球）

- 现状问题（Arue 2026-12-07 12:15 截图）：去广环展开时，底部横框（分类名 + n/m + 全开 / 全关 pill + 轨迹 pill + ✕）盖住了下方功能球（列表球被盖掉一半），功能球点不到。
- 改法：**任意分类环打开时，横框不渲染**（隐藏，不是透明、不是移走）。五组横框同规则。
- 收起路径改为空白点按（已存在：点空白处收起，066 设计）；✕ 随横框一起消失，收起不再依赖 ✕。
- 后果写清楚：环打开时全开 / 全关 pill 与 n/m 显示不可用；逐个开关仍可用（点功能球本身）；轨迹开关状态仍看功能球本身的黄填态。不要为了保全开 / 全关另加新入口。
- 验收见 §3.2。

---

## §3 验收（逐项，缺一不可）

### 3.1 去广（每项录屏 / 截图对照，无空白、无错位、无崩溃）

- 身边页：三卡片消失、等你聊天行消失、顶部「深圳」按钮消失；列表顶到导航栏下，无空白条；左右滑动 交友 / 动态 切换正常；「此刻等你聊天」无入口（已核实无其他入口）。
- 我的页：只剩个人信息头 + 设置按钮；其余区块全部消失，页面不留空白段；设置按钮可点；下拉 / 滚动正常。
- 聊天页：两卡片消失，聊天列表顶到标题下，无空白；未读 badge 正常。
- 全量回归：三页来回切换 3 次无崩溃；杀进程重进，去除仍然生效。
- 开关门控：每项去除挂到 §1.6 映射表的开关下；开关关掉 → 对应内容恢复（生效时机与现有开关一致）；开关打开 → 内容去掉；默认全开。结果文件附映射实测表。

### 3.2 增强球

- 5 颗分类球漂移，互不重叠，5 个锚点各不相同；点「增强」展开，环内只有「轨迹」一颗功能球；无横条（§2.5，开环不渲染）；点「轨迹」功能球切换开关，黄填表示开；其余四组亦无横条、无轨迹 pill；开关默认开；开关语义不变（不计 n/m、不进全开 / 全关）。
- 开任意分类球 → 环内功能球全部可见，无任何横框遮挡；点空白处收起；收起后入口球回来。
- 真机确认无已有的「增强」元素（与录屏核查一致）。

### 3.3 轨迹去文字

- 四种手势只出图形无文字：点按黄实心圆、按压黄圆环 + 放大、滑动黄线 + 箭头、拖动白线 → 黄线；录屏逐帧核对无「点按 / 按压 / 滑动 / 拖动」四字出现。
- 按压专项：页面上 0.5s+ 按住不动，出按压圆环（068 实测本轮未覆盖，见附录 A）。

### 3.4 动效

- 改前 / 改后同场景录屏对照：漂移无跳变、边界无硬弹、展开无死区顿挫、拖动有跟手滞后 + 松手滑行、按压回弹自然、收起不发冲；Arue 肉眼验收为准。

### 3.5 068 回归四项

- 点球开面板；按压回弹后爆开；拖动球跟手、松手位置保存；收起后面板消失、页面可点可滑（`closed: ok`）；收起用点空白处（✕ 已随横框取消，§2.5）。

### 3.6 坐标核查（附录 A 遗留异常）

- 点球后轨迹黄点落在球心上（±10pt 内）；页内任意点按黄点落在手指点上；日志 `trail: from` 坐标全部落在 440×956 屏内。
- 核查方法：源码中核对 trail 手势处理里的 `locationInView:` 参数与 `trailNewMarkContainer` 的坐标空间是否同一空间；若确认是坐标空间 bug，写明根因，最小修法随 069 一并提交（只改坐标换算，不动分类逻辑），并在结果文件里单列说明。

### 3.7 日志验收

- 新日志含 `build=069-20261207`；`panel verified` / `entry hidden` / `closed: ok`；无 error / crash / fault；`trail: switch` 开关正常。

---

## §4 交付

- 结果文件 `bluedhush-exchange/results/task-069-cleanup-enhance.md`（TanTa 仓库），内容：改了哪些文件 + 行号、每项去除的类 / 方法与路线（A / B）、增强球实现位置、轨迹去文字位置、动效改动清单（改前 / 改后参数对照表）、验收录屏说明、遗留问题（定位不到的类、坐标异常根因、未覆盖项）。
- 代码推 Ai-TuTu `projects/bluedhush/`（`BHOverlay.m` / `BHSettingsKeys.h` / `BHSettings.m` / `Tweak.xm` 按需）；构建 tag `069-20261207`；GitHub Actions 编译，不走沙箱；成品三件（deb / dylib / plist）走 Actions artifact。
- 不推：IPA / 可执行文件 / 原版 dylib / 老师材料 / 激活码值；不改沙盒内文件；不碰 `projects/livecontainer-autopip/` 与其他项目文件夹。
- 验收不过：同一修法最多两轮（hook-discipline），第二轮仍不过就停下来写进结果文件，不要硬磨第三轮。

---

## 附录 A：068 真机 verdict（新日志 `BHOverlay-6929239d.log`，671 行）

- 会话：068 段自 2026-12-07 11:43:45 起（L398），共 274 行，`build=068-20261207`；沙盒 UUID `6F7DA6C5-6A57-412E-BCD5-4849757B6A88`（与 Minis 挂载一致）；宿主窗口 bounds `{{0, 0}, {440, 956}}`。
- 轨迹窗修复确认：`trail: window installed level=2001 interaction=NO windowInteraction=0`；`trail: hitTest probe ballCenter=… -> nil`；ball: 安装态行在。
- 面板能开：`panel verified` ×8 / `entry hidden` ×8（11:45:23、11:45:29 两次打开在可见段）；`closed: ok` ×7（收起后页面恢复）。
- 按压：`press: down? panel=no springing=no` ×7 + `press: down center={380.48, 402.10}` ×7（同坐标，球未拖动）。
- 轨迹：点按 ×56、滑动 ×13、拖动 ×2、**按压 ×0**（本轮无人做 0.5s+ 按住，属未覆盖，非故障）；`trail: switch` ×8（11:45:40–41 见 off → on → off 切换）；无 error / crash / fault / exception（0 条）。
- 遗留异常（待 069 核查，见 §3.6）：5 条点按 trail 坐标超出屏幕（屏宽 440）：11:45:22 `{729.48, 786.77}`、11:45:28 `{732.81, 781.10}` `{733.48, 779.77}` `{735.48, 776.77}` `{738.81, 775.44}`；与同期球心 `{380.48, 402.10}` 小数部分相同，x 差 349.0 / 352.33 / 353.0 / 355.0 / 358.33，y 差 384.67 / 379.0 / 377.67 / 374.67 / 373.33，随时间漂移——疑似球 / 面板上识别器的 `locationInView` 坐标空间取错，或标记容器与触摸来源不在同一空间；069 须在源码中核对，验收加球心落点检查。
- 旧会话：064（12-06 21:00）、065（21:31）、066（12-07 08:34）、067（10:39:27、10:39:59，各 4 行，零 tap / press / trail / closed——068 根因证据）。

## 附录 B：录屏 / 截图核查事实（50s 录屏 + 聊天页截图）

- 身边页：顶栏「交友 深圳」+ 定位 / 菜单图标；三卡片在线匹配（粉，今日剩 10 次 / 实时缘分速配）/ 语音交友（紫，声音遇见真诚 / 今日剩 5 次）/ 社交测试（黄绿，测测你的 GBTI）；「等你聊天」行（214 人正在等你聊 + 横向头像条，首格为「开启呼唤」闪电入口）；筛选项 距离 / 在线；附近人列表带 Hi 按钮；t26 附近列表与同城动态横滑切换；t30「此刻等你聊天」子页（219 人正在等你聊、智能排序 / 距离优先、3 列人网格、随机速聊每日 3 次 / 开启呼唤）。
- 我的页：头像 + 0 关注 / 0 粉丝 / 30 来访（+30 徽章）、「66% 编辑资料」pill、BLUED X 横幅（蓝渐变，开通会员尊享 36 项特权）、呼唤（快速交友聊天）+ 超级曝光（动态上热门）、更多服务（影子特权包…）、我的钱包（弯豆充值）、健康服务（HIV 服务 / 健康商城 / 淡蓝公益 HIV 检测 / 男性健康关爱中心 / HIV 健康科普）、其他服务（彩虹分 74 / 彩虹权益 / 帮助与反馈）、创作有光横幅（一周 PLOG 为轮播第二项）、直播频道（快速开播 / 开启直播，粉丝团 / 财富等级 LV0）；右上角齿轮设置按钮在。
- 聊天页（截图）：标题 聊天 + 16 未读 badge；两卡片开启呼唤（更多人看到你，一键开启）/ 直播精选（热门帅哥主播，去看直播）；其下聊天列表；悬浮球在右边缘。
- 轨迹标记文字（录屏实测）：点按黄 pill（t02 / t14 / t42 / t47 / t49）、滑动黄 pill + 黄折线箭头（t10 / t34）；代码里四字为点按（L2079）/ 按压（L2093）/ 滑动（L2130）/ 拖动（L1979）——按压、拖动录屏未见但代码在，069 去文字须四处全去。
- 「增强」黄色 pill 真相：50s 录屏抽约 22 帧，全程无「增强」二字。黄色 pill 只有三类：轨迹标记 pill（点按 / 滑动）、打开态横条 pill（全关 / 轨迹开 / ✕）、分类球本身。最像「增强」的两个：小漂移态的去广分类球（白底圆，「去广」+ 闪光图标，t42 3× 放大确认）与打开态横条里的「轨迹开」黄 pill（t46）。结论：068 成品里没有增强分类球，「增强」是 069 新建的第 5 个分类球；任务书不写"已有增强 pill"，Minis 真机复核无同名元素后再建。
- 面板打开态（t46）：去广环展开，功能球 访客 / 横幅 / 列表 / 轮播（黄）+ 顶部被切的球（其一「身…」= 去身边广告）；横条「广告净化 7/7 已开」+ 全关 / 轨迹开 / ✕。收起态（t44 / t45 / t47 / t48）：4 颗分类球漂移（去广 / 消息 / 特权 / 相册）。
- 录屏右侧灰色竖条带「<」为系统 / 录制悬浮，与插件无关。

## 附录 C：源码锚点（068 提交 `11521357`，2026-12-07 核查）

- `BHOverlay.m` 2155 行 SHA `4649f242de76…`（068 结果文件笔误作 `4648…`，以实测为准）；`kBHBuildTag = @"068-20261207"` L12。
- `buildGroups` L530–556（消息 / 去广 / 特权 / 相册）；`spotForIndex` L557–570；`bhIsRenderable` L629（count<4）；`tick:` L644–830；`BHEaseOutBack` L635–640；飞入 0.55s L~660–690；环展开 keyframes L923–944（0.52s，死区至 0.70）；`buildBarForGroup` L975–1048（含轨迹 pill L997–1006，`refreshTrailPill` L1049–1052）；`closeAll` L1154–1190；`handlePan` L1377–1405；`ballTouchDown` L1407–1422 / `ballTouchUpInside` L1424–1455（关键帧弹簧 L1438–1445）/ `ballCancelPress` L1460–1469；trail 识别器 L1780–1830（`trailMakeRecognizers`，LP0 / LP05）；trail 分类阈值 L1742–1746；`trailLabelPill` 调用 L1979 / L2079 / L2093 / L2130；`trailScheduleFade` L2055–2067；`trailNewMarkContainer` L2036–2053。
- `BHSettingsKeys.h` 16 行 13 keys；`BHSettings.m` 45 行 `BHAllKeys` 全 13，默认全 YES。
- `Tweak.xm` 806 行 SHA `5393c47c8f78…`（067 基线未变）；Hook 4 `BDNearbyDataAdapter`（数据源 nil + 吞 `setAdmsArray:` / `setOriginUserAdsArray:`）；Hook 5 `_TtC5Blued22BDDatingListHeaderView`（hidden + 高度约束 0）；Hook 6 `_TtC5Blued24BDAdPicturesCarouselView`（吞 `setAdDataArray:`）；Hook 7 `BDNearbyMakeFriendsSubPageManager`（%orig 后滤 `BDNearbyInsertFloor` / `is_ads!=0`）；其余：`GJIMSessionService` 防撤、`UITableViewCell` 消息标签、`AppDelegateModel` + `BDIndexPageCoversManager` 开屏、`LoginData` / `BDGlobalConfig` 本地 SVIP、`BDPrivilegeService` 特权全开、`BDPhotoBrowserBasicCell` 相册保存、`RecentlyVisitorViewController` 访客广告、`BDTabBarConfig` 底栏净化。
- fkj starter grep：等你 / 在线匹配 / 语音交友 / 社交测试 / 呼唤 / 直播精选 / BLUED X / 创作有光 / 直播频道 / 我的钱包 / 健康服务——零命中，无现成 hook，新去除须从沙盒定位。
- host-glass-inventory 线索：身边 `BDNearbyBViewController`（389）/ `BDNearbyMakeFriendsController`（171，`_topView @"BDNearbyTopFixView"`，`_callPopView @"BDNearbyCallPopView"`）/ `BDNearbyTopFixAtTheMomentView`（32）/ `_V2`（59）/ `BDNearbyTopFixAtTheMomentTipsView`（21）；聊天 `BDSessionViewController`（402，`p_sessionListHeader1IfNeeded` / `p_sessionCallLiveHeaderIfNeeded`）/ `BDSessionPageController`（75）/ `BDSessionCell`（173）；我的 `BDMineViewController2`（50）/ `BDMineViewController`（56，`setText_banners:` / `setOthers:`）/ `BDMineHeaderView`（93，`p_setupVipCardData:`）。

## 附录 D：不确定点（推送前由父侧定夺——先记在这里，Minis 见到也知道哪些还没定）

1. 「增强」pill：录屏无此物，书里已按"新建"写；若 Arue 指的其实是某个已见元素（去广球 / 轨迹开 pill），以他的纠正为准，书须改。
2. 轨迹坐标异常：根因未定，书里只列现象 + 核查要求；若 Minis 查明是坐标空间 bug，最小修法随 069 一并提交（只改坐标换算，不动分类逻辑），结果文件单列说明。
3. 「深圳」去除范围：入口按钮去掉后城市选择页即不可达；书里要求核实无其他入口（例如动态页的城市 toast `BDChoseCityToastView`、身边页其他城市入口）；若另有入口，是否一并去掉由结果文件说明、父侧定。
4. 我的页「66% 编辑资料」pill 与来访红点徽章：书里默认保留（属个人信息头）；若 Arue 要一并去掉，下一任务处理。
5. REV1 已改（Arue 2026-12-07 12:15 纠正）：新去除项不再硬去掉，改挂现有去广开关（§1.6 映射表）；原版依据见 §1.6（`purify_banner` / `purify_session_card` / `switch_purify_mine_page` 等 36 项 purify 清单）。新增 §2.5：开环去横框（横框盖住列表球，Arue 截图为证）。
