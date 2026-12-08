# 任务 074 REV14 · 修 REV13 验收 2 中危 + 真机 3 新问题（M-4 双装同守卫 / 身边三卡片 / 面板点按延迟）

- task_id: 074 REV14 · build tag `074R14-20261208`
- 基线：Ai-TuTu 提交 `cfe32df`（074 REV13 代码提交）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev14.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV13

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的新规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV12/REV13 的前科，见 §0.3）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV13 结果文件仍有多处行号不准（BHStoreOrig“6 处”实为 5 处、M-1 else 把基线 :107 当现行号写、探头行号“区”写法差 2–5 行、P-J“9 项”实为 11 项、guard 总数“19”实为 18），本轮起草分身已对 `cfe32df` 逐项 grep 实测（见 §0.3 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。

**提交口径（REV13 验收的新发现，本轮不许再写错）：** `cfe32df` 本身已含 `.theos/*` 构建产物 + deb，不是纯“代码”提交；`e330254` 的 deb 内 dylib 是**工作树产物**（`1f559284dd3d`，69,366 B），不是归档来源；TanTa `builds/` 里归档的才是**干净检出产物**（dylib `c5238747a02d…`，228,176 B）。结果文件不许再写“cfe32df（代码）+ e330254（构建产物）”，按这三句话写清：cfe32df 含构建产物、e330254 的 deb 为工作树产物、TanTa 归档为干净产物。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`），“不同即证明干净重编”的推理虽弱，但结论有 TanTa 实物佐证。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（本轮 M-4 的教训，见 §1.4）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有 6 个装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 4 List + 8 Grid 隐藏行先记模型再决定）；不许动 072 与面板结构（§1.6 修点按延迟、§1.8 补球数除外，见各条）；不许碰 LiveContainer。

### 0.1 REV13 真机测试结论（2026-12-08 16:56–16:58 CST，`rev13-test-analysis.md` 全文 25,776 B；本次任务书的 §1.4–§1.8 全部由此而来）

证据：`BHOverlay-39cae108.log`（1087 行，115,371 B，16:56:07–16:58:06）+ 录屏 `24625c16…mp4`（87.76 秒，720×1564，30fps）。**本次没有 BHViewDump**——所有涉及视图层级、frame 尺寸、hidden 状态的结论只能靠日志实测值 + 视频画面推断，无法像 REV11 那样用 dump 逐行坐实；下文凡写“未证实”处均指缺 dump 导致无法确认，不许当作已证实引用。

**先说结果：**
1. **身边页横幅占位——证实，没去除干净。** 视频 63–66 秒顶部三张卡片「在线匹配 / 语音交友 / 社交测试」是 `BDNearbySceneMatchingTableViewCell` 里的 3 个 `BDNearbySceneMatchingItemView`（不是 M-4 通话模块，也不是交友横幅），在列表刷新重建窗口里完整出现，header 高度从 67 跳到 168pt，持续约 4–14 秒。列表首行被顶边裁掉半行也证实（视频 0.5 秒），与 header 高度 67↔168 跳变后 contentOffset 未修正有关。**与 REV11 的嵌套表 y=109 溢出不是同一根因的说法已被推翻**：身边页 dump（17:16:37，`BHViewDump-20261208-171637.txt` L1554）里嵌套表仍是 `frame=@0.0,109.0`，而日志 22 次 `nearby header fixed` 全写 `nested.frame={{0, 0}, …}`——sweep 是先写 frame 再记日志，日志值是自证值（见 dumps2 §②，`rev13-test-analysis-dumps2.md`）。这次仍是 y=109 溢出 + 高度不回落的双重问题。→ §1.5。
2. **悬浮球点按不灵敏——证实。** 每次点球开面板都要等约 2 秒（4 次开面板全是点后 2–3 秒才 present），第一次开面板只存活约 2 秒就关了（16:57:18 验证开 → 16:57:19 关），Arue 得连点好几下。根因：0.35 秒三击仲裁 + present/verify 分阶段检查（+0.3s/+0.5s）+ 窗口枚举，全在主线程串行，动作延迟约 2 秒；延迟使用户连点，排队的切换动作随后把刚打开的面板又关掉（闪关）。watchdog 全程正常（4 次全是 `ok (panel on screen)`），不是 watchdog 捣乱；三击取证一次也没触发（最高 count=2）。→ §1.6。
3. **我的页数据层去除——第一轮结论已被 dumps2 推翻，新口径：数据源级成立、视图级不成立、整体不成立。** 数据源确实回 0（M-3 八个 section `orig=1 -> 0`，probe 计数 sec0=1、其余 0，`vipCardHeight 147.4 -> 0.0`）；但我的页 dump ×3（17:14:58/17:15:01/17:16:33，各 359 行）里 8 个服务 cell 一个不少，全在层级里、`hidden=1`、占着旧布局位置（y=258/358/447，L13/L30/L42/L83/L91/L96/L110/L130），蓝卡也在层级里（L234）。桥断在 `reloadData`——全量 20 分钟日志里 `reloadData` 行是 **0 次**，REV13 的一次性 reload 一次也没触发，collection 从没重新布局。**视觉层这仍是遮挡，不是去除**，与 REV11 同一失败模式。→ §1.3（新增 P0 核心条，修 reloadData 断桥）与 §4.5。
4. **F0 通过。** 119 秒连续日志无中断、无闪退，切页 5 次以上；但 `reentrancy blocked` 从 REV11 的 ×0 暴涨到 ×132——全是 M-4 的误拦风暴（见 §0.2），不崩，但暴露了 M-4 两方法共用同一守卫的真问题。→ §1.4。
5. **爱心大幅改善，但“不复现”未证实。** 22 次 hit 全部同秒藏（`heart hidden (lifecycle)` 22/22，每次 hit 后 2 行内必有 hidden），比 REV11 的 7 秒延迟强得多；但宿主在进窗口后 8 秒内反复重建 PAG（hit 簇 16:56:45–53），每次重建都是一次新的 hit+藏，中间有没有闪一下，视频正好是灰屏、又无 dump，无法确认。**（17:13 勘误已纠正：闪一下是真的——Arue 肉眼确认，见 §0.5 #10 与 §1.7；本句“无法确认”的写法作废。）**
6. **面板去广球 11/12。** f_52 与 f_83 两帧里去广功能球 11 个，「我的服务」未见；12 个功能球的环形布局里左下约 210–225° 位置（我的VIP 与通话之间）是空的。未证实是缺失还是遮挡。→ §1.8。标签「我的VIP」5 字清晰可读，未见溢出 dot；「我的服务」因球未见，无从判断——REV13 验收的低中危标签溢出判断在真机上没有复现（我的VIP 这一项不成立）。
7. **聊天列表干净，聊天窗口灰屏是 BDSecurityView 录屏白化**（不是插件卡死）：整屏均匀浅灰、状态栏与悬浮球仍在、灰屏时段日志有 trail 点按与滑动，App 在响应；与 reentrancy 132 无时间重叠。以后别再录聊天窗口，改靠 dump + 日志。

**第二轮证据（2026-12-08 17:16，Arue 上传；专项分析已出，`rev13-test-analysis-dumps2.md` 158 行、26,562 B）：** 4 份 BHViewDump + 1 份全量日志——我的页 dump ×3（`BHViewDump-20261208-171458.txt` / `-171501.txt` / `-171633.txt`，各 359 行；171458 与 171501 字节相同，171633 仅 L234 一行不同：蓝卡 `hidden=0` → `hidden=1`）与身边页 dump ×1（`BHViewDump-20261208-171637.txt`，1827 行），另 `BHOverlay-0d6fdee8.log` 1706 行（16:56:07–17:16:40 全量）。**本次没有聊天列表/聊天窗口 dump，名称旁第三处心形仍无 dump 定位（§1.7 不变）。** dumps2 的两处推翻已落实进本任务书：① 我的页第一轮结论推翻（8 cell 全在层级里 `hidden=1`、蓝卡 L234 在层级里、`reloadData` 20 分钟 0 次）→ 新增 §1.3、改写 §1.2/§4.5；② 嵌套表 y“落点已修好”推翻（dump L1554 y=109，日志 y=0 是自证值）→ 改写 §1.5 的 M-1 修法与 §4.1。**计数口径纠正（父侧粗查的三处子串计数已在 dumps2 §⑥纠正）：** 身边页 `BDNewNavigationTitleView ×11` 实为标题 2 个（L1743/L1754）；我的页 `×3` 实为底栏 TagView（L336/L347/L358）；`BDNearbySceneMatching ×4` 实为 1 cell + 3 item view（L1565/L1568/L1578/L1588）。本任务书凡引 dump 类名计数一律以整行类名（` frame=` 前的 token）为准，不许用子串 grep 计数（见 §5 备注）。

### 0.2 REV13 验收缺陷承接（`rev13-verification-summary.md`，2026-12-08 16:13–16:20；条件交付，2 中危 + 低危全部带进 REV14）

#### 中危 M-1：爱心开关没接管 (b) 生命周期路径（REV13 任务书 §1.6 未做彻底）

- `R12PagHeartDidChangeSuperview`（`BHRemoveSweep.m:41-67`，处理 @378,100 与 @382,2.5 两处）仍在 `:47` 判 `BHSwitchEnabled(BHKeyNoDatingBanner)`——还是旧的“横幅”key，REV13 没改它；其 `:62` 日志却写 `(key=BHSwitch_no_chat_heart)`，**日志谎报了门控 key**。
- `inspectSubtree` 的通用藏块（`:293`）也仍判 BHKeyNoDatingBanner；输入栏心形按钮 @301.5,59（`BHSweepKeyboardHeart`，walk 里 `:386` 置 hit、通用藏块 `:400-401` 走 BHKeyNoSessionCallCard，inspectSubtree 里走 BHKeyNoDatingBanner）——**从来没走过爱心 key**。
- 实际效果：只有 @378,100 顶心经 `:384` 的 `BHSweepHeartView` 路径受爱心开关管。爱心关 + 横幅开时，:385 刚恢复 @378,100，同一次 walk 的 :389 又经 (b) 路径把它藏回去；@382,2.5 全程不受爱心开关管。**§4.3“开关关恢复”对爱心不成立。**
- 落在本任务书：§1.1。

#### 中危 M-2：面板“9 项”三处同错 + 通用藏块 key 错配

- 去广实际 12 项，结果 §1.7、§6、代码注释 `:577`/`:968` 四处都写 9。源头是 REV13 任务书 §1.7 的 7+2=9 没跟上 §1.6 的 +3。§6 是给 Arue 的安装指引，“9 个开关”后列 12 个名字会让他数懵。
- walk 通用藏块（`:400-401`）把 `BDMineVipPurchasePrivilegeCardView`（我的页蓝卡）与 `BDNearbyTopFixAtTheMomentView_V2`（身边元素）都挂在 BHKeyNoSessionCallCard 下——REV12 是挂 BHKeyNoDatingBanner，REV13 只是换了一个错 key，没按功能分对（蓝卡应走 BHKeyNoMineVip）。sweep 藏是 M-2 数据层去除的备份，影响有限，但开关语义是错的。
- UI 风险：12×48pt 按钮按 r=110 排布，30° 间隔弦长约 57pt > 48pt，不重叠；但 5 字符标签（“我的VIP”“我的服务”）11pt 重体约 55pt 宽，塞在 34pt 的 dot 内，label 无 adjustsFontSizeToFitWidth——会溢出 dot、与邻按钮标签轻微挤占。真机上「我的VIP」未见溢出（见 §0.1 第 6 点），「我的服务」因球未见，无从判断。
- 落在本任务书：§1.2。

#### 低危 L-1：结果文件行号多处不准（REV12 前科重演）

- BHStoreOrig 调用点“6 处”实为 5 处（`:219/:233/:412/:586/:603`），列出的 4 个行号全错（差 6–27 行）。是笔误 + 漏列，不是漏了调用点——5 处都走带守卫的 BHStoreOrig，功能无影响。
- M-1 else `:107` 是基线旧号，现行 `:130`（文件 617→666 行后整体下移；else :130、nested.frame :135、日志 :169-170）。结果把基线行号当现行号写。
- 探头行号“区”写法差 2–5 行（实测 BHProbeMineHeaderM2 :498、BHProbeMineVC :550、BHProbeAll :576；结果写 :500 区 / :545 区 / :571 区）。
- P-J“9 项”实为 11 项（9 个 fkj 代表 + 2 个心形）；cellForRowAtIndexPath:“3 处”实为 4 处；guard 总数“19”实为 18（gIn_sizeItem 声明已随 bh_coll_sizeItem 删除，只剩注释提及）；skip 口径注释“:210-214”实为 :207。
- 没有一处影响功能，但“行号全部 grep 实测”的声称不成立。REV14 任务书必须点名：结果文件行号逐条重 grep，禁止“区”字样。
- 落在本任务书：§1.10。

#### 低危 L-2：P-J 旧探测行没删

- BHProbeAll 里 `viewDidAppear:`（:618）、`layoutSubviews`（:620）仍在跑，heartSwitchClick: 被探两次（:617 + pj[]）。“剔除继承方法”的声称是假的：新数组是加上去的，旧行没删。只读探测，无功能影响。
- 落在本任务书：§1.9。

#### 低危 L-3：其余诚实延期（不扣分，REV14 必补）

- M-1 取样未做（P-A hook 没装）、P-H/P-K/P-J 采样 0 条、§1.11 身份确认未做、VC2 约束手术未做、kick 未改记实测值、第三处 PAG 资源名仍 unknown、3 个空 plain cell 未归零、爱心 (a) 状态层未做、estimatedHeight 未补、gridDataSources 未用——结果如实承认，与代码一致。
- 潜伏边缘（不扣分）：BHStoreOrig :219 对 addMissing 方法存 NULL orig；no-overwrite 守卫会把 NULL 值 NSValue 当“已存在”而跳过后来的真 orig 写入。现无重叠安装路径可触发，REV13 之前就有；REV14 修 BHStoreOrig 时顺手处理（NULL 不占槽）。
- 注释 stale：Sweep :420-423 仍写“每 2 秒重试、命中即停、30 秒放弃”，定时器已删；:286 附近已改好，这处漏了。
- F-1 笔误：结果称旧引用“现为 :656、:538 区、:771”——:538 是 BHKeyNoCallModule，不是 mine key；实际 mine key 引用在 :446/:656/:771。
- NSTimer 注释范围小错：结果写“现 :265-273”，:272-273 是另一段注释。
- 提交 framing 水分：见 §0.0 提交口径。
- 落在本任务书：§1.11、§1.12。

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规）

本轮起草前已查 `rev9-vs-original-comparison.md` 与 `rev9-deep-dive-2.md` 与本次修复相关的部分，对照结论如下（与本次修复无关的不展开）：

- **M-4 两方法（本次 §1.4 的关键对照）：** Enhancer 注册表给 `p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 各登了一个**独立 replacement**（`0x6a82c` 与 `0x6a888`，深挖二轮 §1.4，C 级）：两方法开关开都返 NO，尾调 orig；门控 key 是 `HeIsNoLiveRecommendEnabled`（去直播推荐）。**原版从没把两个方法装进同一个 replacement——REV13 的“两方法共用同一 replacement”是我们自己的发明，与原版做法背道而驰。** 行为目标只取“各返 NO、各调各的 orig”；实现按我们自己的运行时补丁机制重写（各用独立 replacement + 独立 flag），不许照抄 Enhancer 的 replacement 函数体。另注意：key 名与方法名的字面不符，不要按 key 名反推方法分工；两近义方法的分工（总开关/子模块？）仍开放，真机探测只记存在性与正常返回值，不猜分工。
- **身边页数据层去除（本次 §1.5 (a) 路的对照）：** fkj Hook 4（`setAdmsArray:` / `setOriginUserAdsArray:` 空实现——广告数组根本不进存储，`Tweak.xm` L305/L310；`insertBigMapAndOperationWithModel:` 传 nil，L296）+ Hook 7（`p_constructWithModel:` / `insertNewUerListWithModel:` 之后从 `listDataSources` 过滤，L393–400）是身边页数据层去除的三段齐全路线；REV8 日志证实 5 方法 exists，REV9 已接线。**`BDNearbySceneMatchingTableViewCell` 在原版里没有任何数据层门控**：Hush 注册表只登记了它的 `cellHeight`（L59），origImp 为 0、replacement 为 NULL，纯登记——原版没给这张卡留过数据层入口。行为目标：三卡片若要数据层去除，落点只能从 P-K 候选（`listDataSources` / `gridDataSources` / `objectsForListAdapter:` / `p_listAdapterWithModel:` / `BDNearbyInsertFloor.insertFloorWithModel:` / `.itemsWithModel:`）里探，探不到就老实走 sweep 收高度 (b) 路，不许编一个 SceneMatching 专属门控。另：原版对“宿主反复拉数据”的标准答案是**每个数据到达入口都拦一遍**（Hook 7 在每一次 `p_constructWithModel:` 与 `insertNewUerListWithModel:` 之后都过滤；Hook 10 在 `p_processWithNewVisitors:` / `refreshVisitor` / `loadMoreVisitor` 三个入口后都过滤——刷新/加载更多这两条重建路径也被覆盖），(a) 路若落地，刷新重建入口必须同等覆盖，不许只拦首建。
- **面板入口（本次 §1.6/§1.8 的对照）：** 原版三处资料里没有任何悬浮球/面板入口的证据（设计文档 36 开关里只有 `purify_call_header` / `purify_session_card` 两个 CANDIDATE 级开关名，无 key 级对应、无入口实现）；面板是**我们自己的设计**，点按延迟与球数问题按我们自己的机制修，不许往原版里找答案、更不许照抄。
- **sweep / frame 改写无原版先例**（对照报告 §5 第 1 点已定性）：原版只在数据入口与赋值点拦截，没有任何 sweep、定时扫描、frame 改写的证据；`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，(b) 路的收高度 + 修正 contentOffset 按我们自己的机制写，不许声称“原版就是这么做的”。

REV13 代码基线（`cfe32df`，本任务书起草分身实测，执行时先 grep 复核再改）：
- `BHSettingsKeys.h`（21 行）：5 个新 key 的 `#define` 在 :17–21（`BHKeyNoMineVip` :17、`BHKeyNoMineService` :18、`BHKeyNoCallModule` :19、`BHKeyNoSessionCallCard` :20、`BHKeyNoChatHeart` :21）。
- `BHRemoveDelegatePatch.m`（788 行）：11 个 r12_ replacement；`BHStoreOrig` :61（调用点 5 处：:219、:233、:412、:586、:603；:219 存 NULL orig）；`r12_shouldDisplayCallModule` :532（守卫 `gIn_r12Call` :531），安装在 :625–626（两方法共用同一 replacement，注释 :624 原话“两方法共用同一 replacement 语义：开关开返 NO”）；guard 声明共 18 个（`gIn_sizeItem` 已随 bh_coll_sizeItem 删除）；`BHInstallOne` already-patched 第二条检查 :577–583。
- `BHRemoveSweep.m`（666 行）：`R12PagHeartDidChangeSuperview` :41–67（门控 :47、日志 :61–62）；`BHSweepClass` :193–203（蓝卡 :198、SuperCall :199、TopFix :200、NewKeyBoard :202）；`BHSweepKeyboardHeart` :206–214；`inspectSubtree` :283–310（门控 :293）；walk 心形 :384–385、键盘心 :386、NewKeyBoard :392、会话卡 kick :396–398、通用藏块 :400–401；`BHSweepFixNearbyHeader` :102–172（`ch = nested.contentSize.height` :118、回落求和只在 `ch <= 1.0` 时跑 :119–133、else if (!c) :130、nested.frame :135、日志 :169–170）；旧注释 :420–423（:422 原话“每 2 秒重试、命中即停、30 秒放弃”）；探头 `BHProbeMineHeaderM2` :498、`BHProbeMineVC` :550、`BHProbeAll` :576；`BHProbeAdsModel` :526–545（7 字段）；P-J 旧行 :617（heartSwitchClick:）、:618（viewDidAppear:）、:620（layoutSubviews），pj[] :623–642（11 项）；pk[] :647–660（10 项）；P-A 存在性探测 :579/:581。
- `BHOverlay.m`（2320 行）：去广 items :570–582（12 项：7 原有 :570–576 + 5 新增 :578–582）；注释 :577 与 :968 写“9 项”（错）；半径判断 :968 `(n >= 7) ? 110.0 : 100.0`；`ballTouchUpInside` :1473–1523（仲裁：`_ballTapWindow` 1.5s :1271、`_ballOpenDelay` 0.35 :1272、等窗口 `left` 的二次 dispatch_after :1500–1521）；`logCandidates` :1629–1646（每次 present 枚举全部 window）；present 流程 :1777–1800（立即 verify、+0.3s recheck、+0.5s log）；`verifyPanelInHost` :1722–1732；`recheckPanelAfterDelay` :1802–1817；`presentFromEntry` :658–670；tick :689；`panelDidCloseAll` :1871–1873；`kBHBuildTag` :13（`074R13-20261208`）。
- `BHRemove.m`（339 行）：L-3 已清理 :174；`Tweak.xm`（912 行）：tag 注释 :810。
- 全仓 grep `074R1[0-2]` 为 0 处（7 文件逐个核过）。
- REV13 三件套（父侧二进制核查 2026-12-08 16:13，TanTa builds/ 提交 fdf3476）：deb 69,362 B `ee802669…`、dylib 228,176 B `c5238747…`（干净检出产物）、plist 76 B `8c97ffce…`（自 070 未变）；Mach-O arm64；tag `074R13` ×1、`074R10/11/12` ×0；`reloadData` 字符串 ×2（日志串 + selector）；5 个 key（1/1/2/2/2，与结果 §5 表逐数一致）；deb 内 dylib SHA = 独立 dylib SHA。**REV13 条件交付，已交 Arue 从 REV11 升级装。**

### 0.4 回滚与升级基线

REV13 已交付 Arue（deb 69,362 B `ee802669…`、dylib 228,176 B `c5238747…`、plist 76 B `8c97ffce…`，`~/workspace/your_files/`），F0 已真机通过（119 秒连续日志无中断、切页 5 次以上），我的页数据层去除**未成立**（dumps2 推翻：数据源回 0 是真的——5 次 probe × 8 section orig=1→0、vipCardHeight 147.4→0.0 ×5、无 1×1 cell；但 dump 里 8 cell 全在层级里 `hidden=1`、蓝卡也在，`reloadData` 20 分钟 0 次——数据源级成立、视图级不成立、整体不成立）。**REV14 从 REV13 升级安装**，不许先回滚再装。**REV14 若闪退，回滚 REV13，不回滚 072**——理由：REV13 已证实 F0 通过，且它是 REV14 的基线；072 太旧（无 M-2/M-3 数据层去除、mine probe 30 秒找不到、面板只有 9 开关、爱心 7 秒才删），回滚 072 等于丢掉两轮已证实的进展；REV13 三件套保留在 `~/workspace/browser_downloads/sess-222252260/`（browser-download-20261208T0812*），`~/workspace/your_files/` 里是同一份。REV12（F-1/F-2/F-3）、REV10（启动即闪退）、REV9 全部禁装。

### 0.5 证据锚点（沿用 REV13 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §1.1/§1.2/§1.4、§5 M-1~M-6 | A–E | 行为目标对照（只取目标，不抄实现）；M-4 两 replacement、身边数据层三段齐、SceneMatching 无门控 |
| 2 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | §1 F 轴（M-2~M-6 行为目标）、§2 G 轴、§5（12 条修正）、§6（10 项检查清单） | B/C/D | **行为目标最高权威**；M-4 §1.4（两独立 replacement 各返 NO、尾调 orig） |
| 3 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3 | C | 只读行为目标（返 0.0 / 返 nil / 按类返 0），**不许照抄 replacement 函数体** |
| 4 | REV13 验收记录 `rev13-verification-summary.md`（2026-12-08 16:13–16:20） | 中危 M-1/M-2、低危 L-1/L-2/L-3、REV14 必补清单 7 条、二进制核查全过 | A（代码实测） | §0.2、§1.1、§1.2、§1.9、§1.10 |
| 5 | REV13 测试分析 `rev13-test-analysis.md`（25,776 B，2026-12-08 16:56–16:58） | §① F0/reentrancy 132、§② 三卡片 + 裁剪、§③ 点按延迟 + 闪关、§④ 球数 11/12、§⑥ 我的页数据层（原结论已被 dumps2 推翻，见 #11）、§⑩ Arue 补证据清单 | A（真机实测） | §1.4–§1.6、§1.8、§4 验收对照 |
| 10 | REV13 测试分析勘误（2026-12-08 17:13，Arue 亲口纠正 + 父侧抽帧复核） | 勘误 1 第三处心形（名称旁爱心，视频约 11–13 秒）、勘误 2 闪一下（同秒藏≠首帧无粉色）、verdict 修正（爱心整体不算成立） | A（真机实测） | §1.7、§4.2 |
| 11 | 第二轮证据分析 `rev13-test-analysis-dumps2.md`（158 行，26,562 B，2026-12-08 17:14–17:16） | 我的页 dump ×3（各 359 行）、身边页 dump ×1（1827 行）、全量日志 1706 行（16:56:07–17:16:40）；无聊天列表/窗口 dump；两处推翻（我的页、嵌套表 y）+ SceneMatching dump 级坐实 + 主表 2+8 行 + 深圳入口 hidden=1 | A（真机 dump） | §1.2、§1.3、§1.5、§1.11、§4.1、§4.5——**条件式口子已全部兑现，见 §0.5 末“#11 口子兑现清单”** |
| 6 | REV13 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev13.md`（25,321 B） | §1 逐条回应、§5 文件 SHA、三件套、§6 安装指引 | B（行号多处不准，见 §0.2 L-1；其余属实） | 只取属实部分；行号、“9 项”、BHStoreOrig“6 处”、P-J“9 项”等声称一律不采信，以 §0.3 基线清单为准 |
| 7 | REV13 任务书 `task-074-datasource-remove-ads-rev13-taskbook.md`（370 行，74,021 B） | §0.3 行号勘误表、§1.1–§1.13、§3 铁律、§4 验收 | A（起草实测） | §1.11–§1.12 的原清单续做；§3 铁律继承 |
| 8 | REV11 真机证据（`rev11-test-analysis.md` 22,625 B；日志 + 3 份 dump + 视频） | 身边 12 行占位、嵌套表 y=109、爱心 7 秒、我的页遮挡 | A（真机实测） | §1.5 的对照基线（嵌套表 y=109 是 REV11 与 REV13 两轮共同的几何问题，三卡片是 dump 级证实的新证据） |
| 9 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.5 (a) 路 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表（REV13 新增，本轮验收对照用；**括号内为全量 20 分钟日志数，括号外为第一轮窗口数**）：reentrancy blocked ×132（全量 **136**，新增 4 行全在 17:16 身边页重进时；全是 M-4 `-shouldDisplayCallModule`，与 `M-4 entry: -p_shouldDisplayCallModule orig=0 -> 0` 严格 1:1 交替；另 `M-4 entry: -p_shouldShowCallModule orig=1 -> 0` ×18 不配 blocked）；`nearby header fixed` ×21（全量 **22**；18 次 67.0、1 次 77.0、**3 次 168.0**，16:57:38/39/42）；`nested.frame` y 日志里 21/21 次为 0（全量 22/22 次）——**但 dump L1554 y=109，日志值是自证值，不许再当修好的证据**；`row off by switch ip=0/2 mask=1` 1 次（全量仍 1 次，16:57:38，藏行后高度仍 168 约 14 秒才回 67）；点球到 present 2–3 秒（4 次全是）、ring 再晚约 2 秒、#1 面板只存活约 2 秒（16:57:18 开 → 16:57:19 关）；heart hit 22 次 + `heart hidden (lifecycle)` 22 次（每次 hit 后 2 行内必有 hidden，22/22 同秒）；`res=unknown` 22/22；mine probe 9/9 `via=registered`（全量 **22 次**，仍全部 `via=registered`）；M-3 entry 40 次 = 8 section × 5 次（全部 `orig=1 -> 0`）；M-2 entry 35 次（`vipCardHeight orig=147.4 -> 0.0` ×5）；M-3 cell class ×5（全量 **7 次**，全部 `440.0x258.0`，无 1×1）；M-5 `p_sessionCallLiveHeaderIfNeeded hit=1 -> nil` ×90；P-H/P-K/P-J 采样 0 条（全量仍 0 条）；`reloadData` 行 0 次（**全量 20 分钟仍 0 次**，`M-3 reloadData` 行也是 0 次）；`mine header shrunk` 行 0 次（全量）；`switch off` / `restored` 行 0 次（开关恢复未测）；新窗口（17:00 之后）`present` / `closed: ok` 行 0 条（面板一次没开）。

### 0.5.1 §0.5 #11 口子兑现清单（本次修订，旧编号 §1.2/§1.4/§1.10/§4.1/§4.5 → 新编号 §1.2/§1.5/§1.11/§4.1/§4.5）

- **§1.2（M-2）：兑现。** 条件式口子字样已去掉，换成 dumps2 实测结论与 dump 行号（8 cell 的类名 + 行号 + y 值、蓝卡 L234、header 258pt、`mine header shrunk` 0 次）。
- **§1.5（原 §1.4，SceneMatching）：兑现。** 条件式口子字样已去掉，换成 dumps2 实测结论（cell L1565 `hidden=1`、3 item 全 `hidden=0`、`row off by switch` 全量仅 1 次）+ 先定位断点三步 + 补充验收。
- **§1.11（原 §1.10，身份确认）：部分兑现。** 视图层身份已定（dumps2 §②：主表 2 List + 8 Grid 藏着、Grid 疑似残留、页脚与 List 布局一致），已写进条目；**模型层身份（model 类名 + is_ads KVC 取值 + sessionId）兑现不了**——P-H/P-K/P-J 全量 0 条，仍写“无结论不编模型类名”，原因：dumps2 是视图结构证据，给不出模型字段值，须等真机采样。
- **§4.1（身边页验收）：兑现。** “条件式验收”字样已去掉，换成 dumps2 实测结论（SceneMatching cell L1565、嵌套表 L1554 y=109）+ 改写后的验收口径（dump y=0、height 返 0 次数、`row off by switch` 0 次、contentSize ≤67+1pt）。
- **§4.5（我的页验收）：兑现。** 条件式验收字样已去掉，换成 dumps2 实测结论（8 cell 全在、`reloadData` 0 次）+ 改写后的验收口径（dump 里不存在、划到底实测、header 258 归属写清）。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排）

### 1.1 P0 中危 M-1（验收遗留）：爱心开关接管 (b) 生命周期路径

- 病因（§0.2 M-1）：`R12PagHeartDidChangeSuperview`（`BHRemoveSweep.m:41-67`）在 `:47` 判 `BHSwitchEnabled(BHKeyNoDatingBanner)`，日志 `:61-62` 却写 `(key=BHSwitch_no_chat_heart)`——门控与日志说的不是同一个 key；`inspectSubtree` 通用藏块 `:293` 同判 BHKeyNoDatingBanner；键盘心形按钮 @301.5,59（`BHSweepKeyboardHeart` :206-214）在 walk 里 `:386` 置 hit、通用藏块 `:400-401` 走 BHKeyNoSessionCallCard，在 inspectSubtree 里走 BHKeyNoDatingBanner——三条路没一条走爱心 key。后果：爱心关 + 横幅开时，:385 刚恢复 @378,100，同一次 walk 的 :389 又经 (b) 路径把它藏回去；@382,2.5 全程不受爱心开关管；§4.3“开关关恢复”对爱心不成立。
- 做法：
  1. `R12PagHeartDidChangeSuperview` 的 `:47` 门控改走 `BHKeyNoChatHeart`（`BHSettingsKeys.h:21` 已有 `#define`，不许另起名）；`:61-62` 的日志 key 改实——日志里写的 key 必须与 `:47` 实际判的 key 是同一个，改完 grep 核对两者一致。
  2. `inspectSubtree` 的 `:293` 通用藏块：**心形类（`BHSweepHeartView` / `BHSweepKeyboardHeart` 命中的）改走 `BHKeyNoChatHeart`**，其余类按 §1.2 的分 key 方案走各自的 key，不许整个块一刀切改成爱心 key（会把蓝卡、会话卡也挂到爱心开关上，重演 M-2 的错配）。
  3. 键盘心形按钮 @301.5,59：walk 里 `:386` 的 hit 与 `:400-401` 的通用藏块、inspectSubtree 里的藏块，统一改走 `BHKeyNoChatHeart`；`BHSweepKeyboardHeart` 的位置判定（:206-214，`NewKeyBoard` 内第 4 个 UIButton，x≈301.5,y≈59）不动；`NewKeyBoard` 自身仍不藏（:291/:392 的 `hit = NO` 保留，会连输入栏一起消失）。
  4. 恢复路径对齐：`:385` 的开关关恢复（`!BHSwitchEnabled(BHKeyNoChatHeart) && sub.hidden` → `sub.hidden = NO`）保留；inspectSubtree 里补一条对等恢复分支——开关关时已被 (b) 路径藏掉的心形要能恢复，不许只藏不恢复。恢复只针对心形类，不许恢复蓝卡/会话卡（那是 §1.2 各自 key 的事）。
- 禁止：只改日志 key 不改门控（日志与门控打架是本次的病根，改日志不改门控等于换个说法继续谎报）；只改 :47 不改 :293 与键盘心按钮（留一条旧路，开关关恢复照样不成立）；把通用藏块整个改成爱心 key。
- 验收（新增“开关关恢复”项，一票否决，见 §4.3）：开关全开时进聊天窗口 2 秒内两处心形全藏（与 REV13 的 22/22 同秒藏一致）；**关爱心重进聊天窗口，两处心形（@378,100 与 @382,2.5）都恢复显示，键盘心形按钮 @301.5,59 也恢复**；**关横幅不影响爱心**（横幅关、爱心开时，两处心形仍藏）；日志里每次 hit 行的 key 与实际门控一致（grep 验收：`heart hit … (key=BHSwitch_no_chat_heart)` 的行只出现在爱心 key 判定的路径里）。

### 1.2 P0 中危 M-2（验收遗留）：通用藏块按类分 key + 面板计数纠正

- 病因（§0.2 M-2）：`BHSweepClass`（`BHRemoveSweep.m:193-203`）把 `BDMineVipPurchasePrivilegeCardView`（:198）、`BDSuperCallBannerView4`（:199）、`BDNearbyTopFixAtTheMomentView_V2`（:200）、`NewKeyBoard`（:202）等 8 类一视同仁地判 hit，walk 通用藏块 `:400-401` 与 inspectSubtree `:293` 再用一个 key 一刀切——REV12 挂 BHKeyNoDatingBanner，REV13 换成 BHKeyNoSessionCallCard，只是换了一个错 key。蓝卡应走 BHKeyNoMineVip，身边元素应走身边 key，SuperCall/会话卡走 BHKeyNoSessionCallCard。
- 做法（二选一，**写明选了哪个与理由**）：
  - (a) 通用藏块按类分 key：`BHSweepClass` 的 hit 判定不变（仍按类名判是不是目标），但藏/恢复时按类走各自的 key——`BDMineVipPurchasePrivilegeCardView` 走 `BHKeyNoMineVip`（:17）；`BDNearbyTopFixAtTheMomentView_V2` 走身边 key `BHKeyNoNearbyAd`（与身边广告同 key，写清为什么是这个 key）；`BDSuperCallBannerView4` 与 `BDSessionCallLiveCardView` / `BDSessionCallLiveHeader` / `BDSessionCallLiveItemCell` 走 `BHKeyNoSessionCallCard`（:20）；`NewKeyBoard` 自身仍不藏（只藏里面的心形按钮，见 §1.1）。inspectSubtree `:293` 与 walk `:400-401` 两处同步改，改完 grep 核对两处分 key 一致。
  - (b) 把蓝卡/TopFix 移出通用块：`BHSweepClass` 里删 `BDMineVipPurchasePrivilegeCardView` 与 `BDNearbyTopFixAtTheMomentView_V2` 两项，蓝卡只走 M-2 数据层去除（`r12_classVipCardHeight` 等 11 个 replacement），TopFix 只走身边 key 的独立路径（写清是哪条路径、文件 + 行号）；移出后全仓 grep 确认两类不再经过通用藏块。
  - 无论选 (a) 还是 (b)，都必须同时做：**面板计数纠正**——`BHOverlay.m:577` 与 `:968` 两处注释里的“去广分类 9 项”全改为 **12 项**（去广 items :570-582 实为 12 项：7 原有 :570-576 + 5 新增 :578-582）；结果文件 §6 的开关清单按 12 个重写（开屏/身边/横幅/轮播/列表/访客/底栏/我的VIP/我的服务/通话/会话卡/爱心），不许再写“9 个开关”。
  - 5 字符标签溢出：真机确认——面板展开后「我的VIP」「我的服务」两个标签是否溢出 dot、是否与邻球标签挤占（REV13 真机上「我的VIP」未见溢出，「我的服务」因球未见，无从判断；本轮 §1.8 补球后一并确认）。若溢出，把标签缩到 4 字以内（「我的VIP」→「VIP卡」或「我的卡」，「我的服务」→「服务」或「我的服」，写明改成什么）；若不溢出，写明真机画面证据（截图/帧号），不许凭推测写“不溢出”。
- 禁止：只改注释里的“9 项”不改通用藏块的 key（计数是小事，错配才是中危）；把蓝卡挂到爱心 key 或横幅 key 上（换一个错 key 不算修）；动分类球结构、动效、悬浮球（本次只改 key 分配与注释/标签）。
- 验收：关「我的VIP」重进我的页，蓝卡恢复（M-2 数据层恢复同验，见 §4.3）；关「会话卡」不影响蓝卡（蓝卡仍藏）；关「身边」重进身边页，TopFix 元素恢复；面板去广 12 球逐个点名可读（见 §1.8）；结果文件与代码注释里的“9 项”全改为 12 项（grep 验收：`9 项` / `9 个开关` 全仓 0 处）。
- **dumps2 结论已兑现（§0.5 #11 口子已兑现）：** 我的页 dump ×3（`BHViewDump-20261208-171458.txt` / `-171501.txt` / `-171633.txt`，各 359 行）实测：8 个服务 cell 全在层级里 `hidden=1`、占旧布局位置（y=258/358/447；`BDMineServiceCollectionCell3` L13、`BDMineWalletCollectionCell3` L30、`BDHealthServiceCollectionCell` L42、`BDMenHealthCareCenterCollectionViewCell` L83、`BDMineBannerCell` L91、`BDMineBannerTwoImageCollectionViewCell` L96、`BDOtherServiceCollectionCell` L110、`BDLiveServiceCollectionCell3` L130），蓝卡 `BDMineVipPurchasePrivilegeCardView` 在层级里（L234；前两份 dump `hidden=0`、第三份才翻成 `hidden=1`，父视图 `BDMineNewHeaderView3` L195 一直 `hidden=1`）；header 高 258pt（M-3 cell class 7 次全是 `440.0x258.0`）；`mine header shrunk` 全量 0 次——sweep 没收过 header，258 是谁给的见 §4.5。本条的蓝卡/服务 cell 可视化验收口径改为：**dump 里不存在**（不是 `hidden=1`），断桥是 reloadData（见 §1.3）。

### 1.3 P0 M-3 / reloadData 断桥（新增核心条，dumps2 推翻后的第一修复）

- 病因（dumps2 §①，`rev13-test-analysis-dumps2.md`）：数据源回 0 是真的（M-3 八个 section `orig=1 -> 0`，probe 计数 sec0=1、其余 0，`vipCardHeight 147.4 -> 0.0`），但三份我的页 dump 里 8 个服务 cell 一个不少，全在层级里、`hidden=1`、占着旧布局位置（y=258/358/447）；蓝卡也在层级里（L234）。桥断在 `reloadData`——全量 20 分钟日志里 `reloadData` 行是 **0 次**，`M-3 reloadData` 行也是 0 次，REV13 的一次性 reload 一次也没触发，collection 从没重新布局。**视觉层这仍是遮挡，不是去除。**
- 断桥机制（代码级，`BHRemoveDelegatePatch.m`，cfe32df 实测）：触发链只挂在 `r12_cellForItem`（:717）命中隐藏类 cell 之后——:751 记 `M-3 entry: cellForItem hid ...`，:755 调 `gR12ScheduleOneShotReload`；`gR12ScheduleOneShotReload`（:676）每 section 只武装一次，:679 已武装时**静默 return（无日志，分不清“没触发”与“被抑制”）**，async 块里 :683 记 `M-3 reloadData (once per section, ...)` 再 :684 `[target reloadData]`；`r12_numberOfItems`（:689）在原数量变化时解除该 section 的已重载标记（:696-701），命中隐藏类时 :706 记 entry 并返 0。本轮 8 个服务 cell 是日志窗口外首次加载时建的，窗口内 `r12_cellForItem` 只跑到 sec=0 header（`M-3 cell class` 7 次全是 `440.0x258.0`），:755 一次也没走到——**触发器与“cell 在窗口内被建出来”耦合，建 cell 的时机一过就永远不触发。** 另：M-3 调用与 probe route 行时间重合（probe 读 `numberOfItems` 驱动了 `r12_numberOfItems`，`BHSweepRouteProbes` :352 经 `BHProbeMineHeaderM2` :498 / `BHProbeMineVC` :550 调 probe），调用方疑似 probe 而非布局，需 backtrace 区分。
- 做法：
  1. **先证明触发条件**：`gR12ScheduleOneShotReload`（:676）里补两行日志——:679 已武装跳过时记一行（写清 section + 已武装原因）；async 块（:683-684）触发时记 backtrace（`[NSThread callStackSymbols]` 前 10 帧）+ 调用方。`r12_numberOfItems`（:689）与 `r12_cellForItem`（:717）的 M-3 entry 行（:706/:751）各加 backtrace 取样（每 section 前 3 次，避免日志洪水），区分调用方是 probe（`BHSweepRouteProbes` :352 / `BHProbeMineHeaderM2` :498 / `BHProbeMineVC` :550 的调用链）还是 collection 布局（UICollectionView 布局/刷新链）。取样结果写进结果文件。
  2. **触发器与 cellForItem 解耦（二选一，写明选了哪个与理由）**：(a) `numberOfItems` 首次返 0 即调度——`r12_numberOfItems`（:689）在返 0 的分支（:706 之后）调 `gR12ScheduleOneShotReload`（:676），只调度、不直接调 `reloadData`（reloadData 仍走 :683-684 的 async 块；**numberOfItems 回调内同步调 reloadData 会重入布局，禁止**）；武装条件沿用现有 `gR12ReloadedSections`（:652）+ 数量变化重置（:696-701），不许另起一套武装标志；(b) probe 路由触发——probe 读到登记 collection 的目标 section 计数为 0、且层级里仍有该 section 的 cell 时调度一次（写清判定条件与去重办法，不许每次 probe 都调度）。不许两个都做、不许不选。
  3. **验收口径改死**：不再以“计数回 0”为据——**dump 层级里 cell 不在**才是去除（8 个服务 cell 在 dump 里不存在，不是 `hidden=1`）；日志里 reloadData 触发行带 backtrace，调用方写清是 numberOfItems 路、cellForItem 路还是 probe 路；进我的页 3 次，每次 reloadData 触发次数 + 触发原因写进日志（与 §4.9 对齐）。
- 禁止：`numberOfItems` 回调内同步调 `reloadData`（重入布局）；在 `cellForItem` 里再加第二个调度点（触发器只许一处）；把“计数回 0”继续当去除的证据；backtrace 全量记（每 section 前 3 次，超了采样记）；把 probe 驱动的 M-3 entry 当成布局驱动写进结果文件（没 backtrace 不许定性调用方）。
- 验收（一票否决，见 §4.5）：dump 里 8 个服务 cell 不存在（不是 `hidden=1`）；蓝卡不存在（M-2 同验，见 §1.2）；reloadData 触发行 ≥1 次/每轮数据加载且带 backtrace；M-3 entry backtrace 能区分 probe 与布局调用方；`M-3 reloadData` 行不再是 0 次。

### 1.4 P0 新致命 M-4 双装同守卫（真机发现）：两方法各用独立守卫

- 病因（§0.1 第 4 点 + §0.5 数字总表）：`BHRemoveDelegatePatch.m:625-626` 把 `p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 装了**同一个 replacement** `r12_shouldDisplayCallModule`（:532，守卫 `gIn_r12Call` :531，注释 :624 原话“两方法共用同一 replacement 语义：开关开返 NO”）。宿主 orig 在替换体内再次调到同一守卫的方法（Display 调 Show，或自递归——日志无法区分二者），嵌套调用被当作重入拦下：日志 `reentrancy blocked` ×132，**全部是 M-4 `-shouldDisplayCallModule`**，与 `M-4 entry: -p_shouldDisplayCallModule orig=0 -> 0` 严格 1:1 交替（blocked 在前、entry 在后）；另有 18 次 `M-4 entry: -p_shouldShowCallModule orig=1 -> 0` 不配 blocked。判定：误拦，不是真自递归——每次恰好一拦一放、有界、无栈增长、无崩；132 次里 orig 全是 0，功能结果与开关开应有的 NO 一致。**潜在风险：开关关时嵌套调用仍会被拦回 NO 而不是 orig 真值（M-4 的开关关恢复存疑，属潜伏缺陷）。**
- 原版对照（§0.3）：Enhancer 给两方法各登了一个**独立 replacement**（`0x6a82c` 与 `0x6a888`），各返 NO、各尾调 orig。**原版从没把两个方法装进同一个 replacement——REV13 的共用是与原版背道而驰的发明。** 行为目标只取“各返 NO、各调各的 orig”，实现按我们自己的运行时补丁机制重写。
- 做法：
  1. **先定性再动手**：给两个方法各加独立的入口日志（或临时各用独立 flag 跑一轮），记清嵌套调用的形状——是 Display 的 orig 调 Show，还是 Display 自递归，还是 Show 调 Display；日志里写清调用链（`_cmd` + 进入时的 flag 状态），不许凭猜改。定性结果写进结果文件。
  2. **拆分**：两方法各用独立 replacement + 独立 flag——`r12_shouldDisplayCallModule`（:532，现函数）只装 `p_shouldDisplayCallModule`，新写 `r12_shouldShowCallModule`（独立函数、独立 `gIn_r12Show` flag、独立入口日志 `M-4 entry: -p_shouldShowCallModule`）只装 `p_shouldShowCallModule`；安装 :625-626 各指各的函数，注释 :624 的“共用同一 replacement”整句删掉。两 replacement 的门控 key 都是 `BHKeyNoCallModule`（:19，M-4 独立 key 不变），行为都是开关开返 NO、开关关返 orig（`hit ? NO : orig`，与现 :532 同款写法）。
  3. orig 槽位确认：两方法的 orig 槽是不同 selector 的独立槽（`BHStoreOrig` 按 `定义方类::sel` 存），拆分后各查各的 orig，不许共用 orig 查询；拆完 grep 确认 `BHStoreOrig` 调用点仍是 5 处（:219/:233/:412/:586/:603），不许新增 orig 槽。
- 禁止：**两个方法共用同一 replacement / 同一 flag**（这是 REV10 自递归的同类错误：REV10 是 height 调 cellForRow 形成死循环，本轮是 Display/Show 共用守卫形成误拦——共享守卫 + 宿主嵌套调用 = 必误拦，任务书 §0 点名记下）；只把 flag 改名不拆 replacement（同函数即同 flag，改名没用）；只删日志不拆代码（132 次噪音没了不等于误拦修了）。
- 验收（一票否决，见 §4.0）：`reentrancy blocked` 按守卫拆分统计——**M-4 嵌套误拦归零**（`reentrancy blocked M-4` 全仓 0 行；若仍有，逐条写清是哪个方法、在什么调用链下被拦）；两方法入口日志各记各的（Display 与 Show 的 entry 行分开数，不许再 1:1 交替）；**开关关时嵌套调用恢复 orig**：关「通话」重进身边页，Display 与 Show 的 entry 日志里 orig 返回真值（Display orig=1 时返 1，不许被拦回 NO），写进结果文件。

### 1.5 P0 身边页 SceneMatching 三卡片（真机发现）：数据层门控 (a) 或收高度 (b) 二选一

- 病因（§0.1 第 1 点）：视频 63–66 秒顶部三张卡片「在线匹配 / 语音交友 / 社交测试」是 `BDNearbySceneMatchingTableViewCell` 里的 3 个 `BDNearbySceneMatchingItemView`（REV11 dump 145002 L1667 同款结构，当时 hidden=1）。**不是 M-4 通话模块**（`BDNearbyTopFixCallTableViewCell` 里的 `BDNearbyCallView`，本轮日志 Display `orig=0 -> 0` ×132、Show `orig=1 -> 0` ×18，门控在工作），**也不是交友横幅**（`BHKeyNoDatingBanner` 管的是 `BDNearbyTopFixAtTheMomentView_V2` 等）。三卡片没有任何数据层门控，只靠 sweep 藏视图。
- 高度证据（日志实测）：`nearby header fixed` 共 21 次，18 次 `nestedH=67.0 headerH=67.0`、1 次 77.0、**3 次 `nestedH=168.0 headerH=168.0`**（16:57:38/39/42，正对视频三卡片窗口）；`row off by switch ip=0/2 mask=1` 1 次（16:57:38，sweep 把嵌套表 0 区 2 行按开关关掉，全日志仅此 1 次），但同秒及之后两秒的 header 测量仍是 168（L947/L955/L986），**藏行没有让高度当场回落**；高度直到 16:57:52 才回到 67（L1030）。即：藏行 ≠ 收高度，sweep 的关行与 header 高度计算是脱节的——占位持续约 14 秒（16:57:38→52）。
- 根因定位（代码级，`BHSweepFixNearbyHeader` :102-172）：高度先取 `ch = nested.contentSize.height`（:118），回落求和（逐行累加，只计未隐藏行、未建好的行计 rowHeight）**只在 `ch <= 1.0` 时才跑**（:119-133）。宿主刷新重建后 contentSize 直接就是 168，`ch=168` 绕过了求和分支；sweep 藏行后 contentSize 不自动缩，于是高度钉在 168。
- **M-1 嵌套表 y（P0，修法改写——第一轮“y 已落到 0”已被 dumps2 推翻）：** 身边页 dump（17:16:37）L1554 嵌套表 `frame=@0.0,109.0`（`BDNearbyTopFixView` 内），而日志 22 次 `nearby header fixed` 全写 `nested.frame={{0, 0}, …}`，最近一次在 dump 后 2 秒（17:16:39）。机制（代码 + 设备证据双重证实）：`BHSweepFixNearbyHeader` 是**先写 frame（:135-139：y 归 0、高度收 ch）再记日志（:169-170）**——日志里读出来的 `nested.frame` 是它自己刚写进去的值，不是独立测量；宿主下一次布局又把它推回 109。**日志的 y=0 永远看不到 109，是自证式测量，不能再当修好的证据。** 另注意 :115 滚动中直接 return（`isTracking/isDragging/isDecelerating`），滚动时 sweep 不跑，宿主布局一动就是 109。
  - 做法：**先核对约束来源再定修法，不许凭猜。** 探针（在 y=109 被逮到的时刻记）：`nested.translatesAutoresizingMaskIntoConstraints`、`nested.autoresizingMask`、`nested.constraints`、`topFix.constraints`，以及 frame 是被谁最后改写的（:139 写回后记一次带 backtrace 的观测；宿主布局后 y 回 109 时再记一次——用 KVO 或布局回调观测，不许在布局回调里改 frame 形成循环）。根据核对结果二选一，**写明选了哪个与理由**：(a) 约束级修法——若 109 来自某条约束（top/height 约束），停用或修正该约束（写清约束的类 + 属性 + 值），frame 赋值只作兜底；(b) 布局回调重断言——若 109 来自宿主布局代码每次重算 frame，在宿主布局完成的回调里重断言 y=0（钩子落点先核该类自己是否实现了 `layoutSubviews`——继承方法不许钩，REV11 的教训；写清钩的方法 + 类 + 行号）。不许两个都做、不许不核对就选。
  - 禁止：只改 frame 赋值就声称修好（REV13 就是这么做的，dump y=109）；在布局回调里改 frame 形成“布局→改 frame→再布局”循环；钩继承来的 `layoutSubviews`；把 sweep 日志的 `nested.frame` 值当作修好的证据。
  - 验收（见 §4.1）：dump 里嵌套表 y=0（以 dump 为准，日志 y=0 不算）；连续 3 份身边页 dump（间隔 5 秒、含一次刷新）y 全是 0；滚动后 dump 一份，y 也不回 109。
- 做法（二选一，**写明选了哪个与理由**，不许含糊）：
  - (a) 找该 cell 的数据层门控：**先做 P-K 存在性探测**——pk[] :647-660 的 10 个候选（`BDNearbyDataAdapter.listDataSources` / `.gridDataSources` / `objectsForListAdapter:` / `p_listAdapterWithModel:` / `BDNearbyInsertFloor.insertFloorWithModel:` / `.itemsWithModel:` / `BDVIPPrivilegeConfigModel.is_filter_ads(-)` / `.sharedInstance(+)` / `BDNearbyDataAdapter.setAdmsArray:` / `.setOriginUserAdsArray:`）存在性跑通再写替换；**不存在就老实走 (b)**，不许编一个 SceneMatching 专属门控（原版 Hush 注册表只登记了它的 `cellHeight`，origImp 为 0、replacement 为 NULL，纯登记——原版没给这张卡留过数据层入口，见 §0.3）。存在性跑通后，按 fkj Hook 4/7 的三段齐路线写替换（广告数组不进存储 + 构造入口后过滤 `listDataSources`），并按原版标准答案覆盖**每一个数据到达入口**（首建 + 刷新 + 加载更多，Hook 7/10 的做法，不许只拦首建）。
  - (b) sweep 藏行后同步收高度 + 修正 contentOffset：藏行后不许只记 hidden——在 `BHSweepFixNearbyHeader` 里，藏行后**按未隐藏行重新算高度**（不许再只信 `contentSize.height`：contentSize 含已藏行时改走逐行累加分支，即把 :120 的“先信 contentSize”改为“contentSize 与逐行累加取小”或“藏行后强制走逐行累加”，写明选了哪种），同步写 `nested.frame` + `header.frame` + `outer.tableHeaderView`（现 :165-167 已写，改完确认三处都落到实处），并**修正 contentOffset**（header 67↔168 跳变后，把被顶边裁掉的首行拉回来，记修正前后的 `table.contentOffset` 进日志）。高度跳变窗口内（168 出现的那几秒）也要收，不能等 14 秒。
- 禁止：把三卡片当成 M-4 通话模块修（类名、日志、门控全都对不上）；把三卡片当成交友横幅修（`BHKeyNoDatingBanner` 管的不是它）；只加 sweep 藏行不收高度（REV13 就是这么做的，占位 14 秒）；在身份确认前扩大隐藏范围（§1.11 的 4 List + 8 Grid 仍按原清单走，不许借本条加新隐藏目标）；动 `BHSweepFixNearbyHeader` 的 y 归零逻辑（:135-139，21/21 次已证实有效）。
- 验收（一票否决，见 §4.1）：身边页刷新窗口（三卡片曾出现的 16:57:38–52 同款场景）不再复现占位——header 高度稳定 67（`nearby header fixed` 里 168 出现 0 次，或出现后 1 秒内回 67）；**刷新后首行完整可见**（视频 0.5 秒同款裁剪不再出现；日志补 `table.contentOffset` 修正前后的值）；身边页 dump 里 `BDNearbySceneMatchingTableViewCell` 不存在（选 (a)）或 hidden=1 且高度为 0（选 (b)，写明是哪种）；每次刷新后 SceneMatching 行 height 回调返 0 的次数 ≥1（日志行写清 indexPath + 返 0）；`row off by switch` 开关全开时 0 次、开关关时每行 1 次（写清那 1 次的含义，不许拿 20 分钟 1 次交差）；`nested.contentSize` 藏行后 ≤67+1pt。
- **补充定位（dumps2 §②，先定位断点再选 (a)/(b)，不许跳过定位直接选）：** dump 坐实 cell 藏了、行还在（L1565 `hidden=1`、3 个 item view 全 `hidden=0`、其中 2 个里的 `BDPagView` 也是 `hidden=0`）；`row off by switch` 全量 20 分钟只触发 1 次——**这 1 次不是“关行在工作”的证据**：该行是开关关时的缓存剔除行（`BHRemove.m:328`，`isTargetIndexPath` :316 在开关关时剔除缓存并记行），开关全开时它本就不该触发；真正要数的数是 height 回调对 SceneMatching 行返 0 的次数。Minis 必须先定位高度不收的断点，三步缺一不可：① 记 SceneMatching 行的 height 回调（`bh_table_heightRow` `BHRemoveDelegatePatch.m:138`，`isTargetIndexPath` :144）每次的返回值与次数（每刷新一次记一次，写清该行是否在 `gBHTargetRows` 缓存里——`markTarget` `BHRemove.m:240` 是唯一入口）；② 记嵌套表 delegate 是否在 `gBHPatchedClasses` 里（`BHPatchClass` 只在 `setDelegate:` 调用时跑，delegate 若在插件加载前已设好就永远没 patch——查安装时序）；③ 记藏行前后 `nested.contentSize` 的值。三个数对上才能定是 (a) 还是 (b) 的断点，定不了就写“断点未定位”，不许凭猜选。
- **主表隐藏行（P1，新增——dumps2 §②）：** 身边页 dump 主表（L23 `UITableView @0.0,0.0`，`BDNearbyScrollView` 内）本窗口：List 行 8 个 `hidden=0`（y=277/357/437/517/597/677/757/837，80pt 等距）+ 2 个 `hidden=1`（L511 `@0.0,387.0`、L576 `@0.0,227.0`）；Grid 行 8 个 `hidden=1`、0 个可见（L630/L744/L858/L972/L1086/L1200/L1314/L1428，y=1.0/139.7/278.3/417.0/555.7/694.3/833.0/971.7，138.7pt 等距）。Grid 行与 List 行 y 重叠（Grid 278.3 vs List 277），页脚 `MJRefreshChinaFooter @0.0,7053.0`（L1542）与约 88 行 × 80pt 的 List 布局一致——**Grid 行与 2 个 off-pitch List 行（227、387 不在 80pt 间距上）疑似旧数据加载的残留，不是当前布局的行。**
  - 做法：Minis 区分残留行与当前布局行——被藏 cell 记 indexPath + 当时 `numberOfRowsInSection`（`BHRemove.m` `markTarget` :240 的缓存键就是 indexPath；结果文件列出每个被藏 cell 的 indexPath、当时该 section 的 `numberOfRowsInSection`、以及该 indexPath 在当前数据里是否还存在）；残留行（indexPath 已不在当前数据里）从 `gBHTargetRows` 缓存里剔除（`purgeIfDirty` :259 已有，用它并记日志），不许继续对它返 height 0；当前布局行（indexPath 仍在数据里）按原清单处理。
  - 验收：当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）；残留行在缓存里 0 条（日志记 purge 次数）；全表（滚到底）隐藏占位行数写进结果文件，未滚到的写“未证实”。
  - 禁止：只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）。
- **深圳入口（P1，补充——dumps2 §②）：** dump L1743 `@9.0,0.0 hidden=0`（当前页标题“交友”）与 L1754 `@69.0,0.0 hidden=1`（深圳入口，其 Label `alpha=0.00`）——视图层藏住了，数据层去除未做。按 Arue 2026-12-07 原决定“隐藏并去除”，REV14 验收项是**去除（不建该分页）**，`hidden=1` 是现状、不是交差。
  - 做法：先探 `BDNewNavigationView` 标题数组的数据来源方法（存在性先跑，方法名不编，跑通了再写替换；不存在写“不存在，不做”并继续 `hidden=1`）；存在则数据层去掉该项，sweep 的藏（`BHRemoveSweep.m:287/:381-382`，`isNearbyNavTitle` :314）保留作兜底。
  - 验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；不许把 `hidden=1` 当去除写进结果文件。
- **dumps2 结论已兑现（§0.5 #11 口子已兑现）：** 身边页 dump（`BHViewDump-20261208-171637.txt`，1827 行）实测：`BDNearbySceneMatchingTableViewCell` L1565 `hidden=1`（cell 本身被 sweep 藏了），但它在嵌套表里占着行；3 个 `BDNearbySceneMatchingItemView`（L1568/L1578/L1588，x=15/148/281）全是 `hidden=0`；其中 2 个里的 `BDPagView` 也是 `hidden=0`（L1574/L1584，动画还在跑，父 cell 藏着所以看不见）；嵌套表 5 行全在 `@0.0,0.0`（L1555/L1560/L1565/L1599/L1604）。`row off by switch` 全量 20 分钟只触发 1 次（`BHOverlay-0d6fdee8.log` L935，16:57:38）——开关全开时该行本就不该触发（见本条补充定位）。(a)/(b) 的最终选型按本条补充定位的三步走，不许跳过定位直接选。

### 1.6 P0 面板点按延迟 + 闪关（真机发现，新退步）

- 病因（§0.1 第 2 点 + 代码级定位）：点球到 present 一律 2–3 秒（4 次全是），ring 再晚约 2 秒；#1 面板只存活约 2 秒就关了（16:57:18 开 → 16:57:19 关）；收起也慢约 2 秒。候选根因（**逐个验证再修，不许凭猜改**）：
  1. **三击仲裁拖慢单击（已定位，主嫌；本轮直接删掉，见做法第 2 步）**：`ballTouchUpInside`（:1473-1523）点后先等 `_ballOpenDelay` 0.35s（:1272），再算 `left = _ballTapWindow - 已过时间`（`_ballTapWindow` = 1.5s，:1271），`left > 0.02` 就**再等完整个剩余窗口**才调 `ballDoBounceAndOpen`（:1500-1521 的二次 dispatch_after）——单下点球实际要等 0.35 + 最长 1.5 ≈ **1.85 秒**才开面板，与真机 2 秒延迟严丝合缝。0.35 秒只是零头，1.5 秒窗口才是大头。
  2. present/verify 分阶段检查（+0.3s recheck、+0.5s log，:1794-1800）+ 每次 present 枚举 10 个 window（`logCandidates` :1629-1646，`tap candidates` 日志行）+ `verifyPanelInHost`（:1722-1732）全在主线程串行。
  3. 主线程 NSLog 极重：M-4 282 行 + M-5 90 行（119 秒内），另 mine probe 271 行——对延迟有贡献，分不清主次，需毫秒时间戳才能定量。
  4. 闪关两候选无法在秒级日志上区分：(a) 16:57:18 同秒有一记 trail 点按 `{121.33, 769.67}`（全屏坐标，下半区），落在面板透明空白区 → 点空白收起；(b) 16:57:17 第二记点球的切换动作排队到 19 秒才执行，面板刚开就被它关掉。两者都指向同一个病灶：**动作延迟约 2 秒使用户必然连点，连点必然产生排队切换**。
- 已排除项（写清，不许再往这几个方向返工）：watchdog 全 ok（4 次全是 `ok (panel on screen)`，无 `panel lost`、无自弹开干扰）；三击一次没触发（最高 count=2）——闪关不是三击触发的，但仲裁本身是延迟根因，本轮删仲裁（见做法第 2 步）；拖动手势无冲突（4 次点按的 press center 全部稳定在球心 `{410, 294.78}`，无拖动轨迹）；透明层 7 次点球全记到（15/17/20/40/41/53/55 秒共 7 次 `ball tap count`，触摸没被吞，是动作慢）；sweep 2 秒定时器已删（`scheduledTimerWithTimeInterval` 全日志 0 处、`gave up after 30s` 0 处）。
- 做法（先量后修，顺序不许乱）：
  1. **先加毫秒时间戳再修**：ball tap / present / verify / close 四处记毫秒时间戳（`CACurrentMediaTime()`，精确到毫秒），并记每次 present/close 是由第几次点按触发的（点按序号 + token/世代号）；复现时只点一下、等 3 秒，看面板是否稳定打开——用实测数据区分“延迟 2 秒”与“真没反应”、区分闪关候选 (a)/(b)。**没上时间戳就动手改，视为没做。**
  2. **删掉三击仲裁与三击取证（Arue 2026-12-08 17:20 亲口定，不用再评估，直接执行）**：删 `_ballTapWindow`（:1271）、`_ballOpenDelay`（:1272）、`_ballTapCount`（:1188）及 `ballTouchUpInside`（:1473-1523）里的仲裁逻辑（二次 dispatch_after :1500-1521、`ball triple tap -> dump` 分支 :1490-1493）；单击即开/关面板，不再等仲裁；拖动手势保留（点按/拖动阈值判定保留）。这是面板点按延迟的修复项之一（仲裁是延迟三根因之一），删后验收点球到 present ≤0.5 秒（见 §4.4）。取证的活全给副球（dump 球）做，见 §1.13。
  3. **present 的 window 枚举与 verify 移出主线程 / 只做一次缓存**：`logCandidates`（:1629-1646）的全量枚举不许每次 present 都跑（缓存 host window，只在 window 变化时重算；日志行只在 debug 时记，不许每次 present 都刷 10 个 window 的 NSLog）；立即 verify（:1786）保留，+0.3s recheck（:1794）与 +0.5s log（:1798）合并为一次（或只留 recheck，log 并进 recheck 行）。
  4. **加防抖**：present 后 0.5 秒内忽略重复切换（点球/点空白的关闭动作都算）；`_ballOpenPending` 的排队动作过期即丢（世代号/token 对不上就丢，不许排队到面板开后再执行关闭）。
  5. 主线程 NSLog 减负：M-4/M-5 的每调用一条日志改为采样记（每 10 次记 1 次，或只在开关关/异常时记全量），mine probe 的逐 section 日志合并为一行；改完记日志行数对比（119 秒窗口内从约 3 行/秒降到多少）。
- 禁止：动 watchdog（全 ok，不许碰）；动拖动手势（已排除冲突）；动面板结构、分类球、动效（本次只修响应与防抖 + 删三击仲裁）；凭猜改（没上毫秒时间戳就改，视为没做）；留三击死代码（仲裁器、计数器、`triple-tap` / `tap count` 日志行随本次一起删干净，见 §1.13）。
- 验收（一票否决，见 §4.4）：**点球到 present ≤0.5 秒、ring ≤1 秒**（毫秒时间戳实测，4 次点按全过）；**单次点按只开一次**（只点一下、等 3 秒，面板稳定打开不闪关）；**连点 3 次不闪关**（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）。

### 1.7 P0 第三处心形（名称旁爱心）+ 爱心 (a) 状态层升为 P0（Arue 2026-12-08 17:13 亲口纠正，真机发现）

- 证据（`rev13-test-analysis.md` 末尾「勘误（2026-12-08 17:13）」，父侧抽帧复核）：
  - 勘误 1：聊天列表「奔波尔灞__」行名字后面紧跟一颗粉色小爱心（视频约 11–12 秒，抽帧 f_1/f_2）；同一颗也出现在聊天窗口顶栏名字后面（视频约 13 秒，「奔波尔灞__ 💗」，抽帧 f_3）。这是**第三处心形**，与此前跟踪的两处 BDPagView（右上 @378,100、输入栏 @382,2.5）不是同一个元素，也不在 (b) 生命周期路径的打击范围内——(b) 只认 BDPagView，名称旁的心形从未被命中过，日志里没有任何一行处理它。
  - 勘误 2：Arue 肉眼确认进聊天窗口后两处 BDPagView 心形先闪一下才消失（录屏 14–16 秒是 BDSecurityView 灰屏，帧上看不见，以他眼睛为准）。机制：(b) 路径在 didAddSubview/superview 变化时才藏，视图必须先加进层级、至少渲染一帧，钩子才能命中；宿主进窗口后 8 秒内反复重建 PAG，每次重建都是一次新的“先出现、再被藏”。**同秒藏和闪一下可以同时成立**——日志“hit 后 2 行内必有 hidden、全部同秒”说的是藏得快，没说没出现过；初版报告把“藏得快”写成了接近“看不见”，是误读，认错。`removed BDPagView (heart, sync on didAddSubview)` 也救不了闪——didAddSubview 同样在加入后才触发。
  - verdict 修正：原“爱心同秒藏”改为 **爱心两处 BDPagView 藏得快（同秒），但闪一下未消除、名称旁第三处心形完全没动——爱心整体不算成立**。
- 做法（分两步，顺序不许乱）：
  1. **先 dump 定位第三处心形的视图类再定打法**：聊天列表 + 聊天窗口各一份 dump（进聊天列表点红色取证球、进「奔波尔灞_」窗口点红色取证球），看名称旁的心形是独立视图（有 class/frame）还是名字 label 文字的一部分。两种可能——(a) 灵魂伴侣徽标视图（独立视图，随名字标签一起渲染）：可视图隐藏修，门控走 `BHKeyNoChatHeart`（`BHSettingsKeys.h:21`），恢复路径与 §1.1 对齐；(b) 对方昵称文字里自带的心形字符：得走文字层（改 nickname 字符串），**不在本轮范围，须先向 Arue 确认要不要动对方昵称文字**——结果文件写“待 Arue 确认”，不许擅自定、不许写“已确认”。**无 dump 不许编类名。**
  2. **爱心 (a) 状态层备选升为 REV14 P0**：(b) 在原理上永远赢不了首帧——想做到首帧无粉色，必须走 (a)：让灵魂伴侣状态本身报“无心形”，宿主根本不建 PAG 视图。候选（P-J 已有存在性探测，先做存在性探测再写替换，禁止照抄原版 F 轴函数体）：`GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:`（探测在 `BHRemoveSweep.m:610-611`）、`UserBasic soulmate_enable` / `soulmate_stage1` / `soulmate_stage2`（:613-615）、`BDPrivateChatSetingController heartSwitchClick:`（:617，pj[] :637 同项）、`BDChatHeartSoulmateCell layoutSubviews:`（:620；注意：`layoutSubviews` 是继承方法，存在性本身不说明问题，REV11 验收已指出——只探不钩，写替换前先核 objc_meta.txt 确认该类自己是否实现了它）。做法：存在性跑通后，按我们自己的机制写替换（状态 getter 返“无心形”/开关关返 orig，不许照抄 F 轴）；(a) 与 (b) 两条路同时改是允许的（本次是 (a) 补 (b) 的原理短板，不是两条路抢同一方法——但同一方法只装一套钩子，(a) 的方法与 (b) 的方法不重叠，写清各管哪几个方法）；(a) 做完后 (b) 路径保留作兜底（宿主若仍建 PAG，(b) 同秒藏）。
- 禁止：无 dump 编第三处心形的类名；把 (b) 的 BDPagView 打法套到名称旁心形上（不是同一个元素）；擅自改对方昵称文字（须 Arue 确认）；照抄原版 F 轴的 soulmate 替换函数体；删 (b) 路径（(a) 是补位，不是替代）。
- 验收（**改口径，一票否决，见 §4.2**）：不再以日志“同秒藏”为据——**以 Arue 肉眼“进窗口首帧无粉色”+ dump 为准**；聊天列表与聊天窗口名字旁均无粉色心形（dump 里第三处心形不存在或 hidden=1）；两处 BDPagView 进窗口首帧无粉色（Arue 肉眼确认，录屏灰屏看不见心形，别再用录屏验这一项）；(a) 状态层替换的存在性 + 替换位置（文件 + 行号）写进结果文件；开关关时 (a) 状态恢复 orig（灵魂伴侣状态回来，心形回来）。

### 1.8 P1 去广球 11/12（真机发现）：先数代码，再定是缺失还是遮挡

- 现状（§0.1 第 6 点）：f_52 与 f_83 两帧里去广功能球 11 个，「我的服务」未见；12 个功能球的环形布局里左下约 210–225° 位置（我的VIP 与通话之间）是空的。三种可能无法区分：被别的球/列表文字挡住、与另一球重叠在同一角度、布局循环漏了一个。**未证实是缺失还是遮挡。** 注意：这与验收记录的“9 项”笔误是两回事——代码里去广确实是 12 项（已核），视频只看见 11 个是新问题。
- 做法：
  1. **先在代码里数**：`BHOverlay.m:570-582` 的 items 逐个点名——应为 12 项（开屏/身边/横幅/轮播/列表/访客/底栏/我的VIP/我的服务/通话/会话卡/爱心），数完写进结果文件（12 个 key 全列出）；再数 `openGroupAtIndex`（:934 起）的 buildBalls 循环——`_funcButtons` 的生成循环有没有上限、有没有按 `n` 截断、有没有第 12 个被 `removeFromSuperview` 误清（:944-946 的清旧球逻辑重点看）。
  2. **再截图/日志确认 12 球全在**：面板展开后截图（或 dump）逐球点名；日志里记每球的生成（key + 角度 + 中心坐标），12 球的角度是否均匀（30° 间隔）、「我的服务」落在哪一度、有没有两球同角度。
  3. 若真缺 1 个，补上并写明是哪里丢的（循环上限？清旧球误清？items 数组漏了？）；若只是遮挡/重叠，写明重叠位置并调半径/角度（半径判断 :968 `(n >= 7) ? 110.0 : 100.0`，12 球按 r=110 排布、30° 间隔弦长约 57pt > 48pt，理论上不重叠——若实测重叠，写清是哪两球、差几度、怎么调）。
- 禁止：只改注释里的“9 项”就声称修好了球数（§1.2 的计数纠正与本条的球数是两回事）；凭推测写“是遮挡”或“是缺失”（没截图/日志证据不许定性）。
- 验收：面板展开后去广 12 球逐个点名可读（截图或 dump 里 12 个球全在，「我的服务」在列）；12 球的角度与中心坐标写进结果文件；标签「我的VIP」「我的服务」是否溢出与 §1.2 一并确认。

### 1.9 P1 删 P-J 旧探测行（验收遗留）

- 病因（§0.2 L-2）：`BHProbeAll`（`BHRemoveSweep.m:576` 起）里 `viewDidAppear:`（:618）、`layoutSubviews`（:620）仍在跑，heartSwitchClick: 被探两次（:617 + pj[] :623-642 里的同名项）。“剔除继承方法”的声称是假的：新数组是加上去的，旧行没删。
- 做法：删 :617-620 的三行旧探测（`heartSwitchClick:` 的旧行、`viewDidAppear:`、`layoutSubviews` 各一行），只留 pj[]（:623-642）里的 11 项；删完 grep 确认 `BHProbeAll` 里不再有 `viewDidAppear:` 与 `layoutSubviews` 字样；pj[] 计数按实数写（**11 项**：9 个 fkj 代表 + 2 个心形，不许再写 9 项）。
- 禁止：只改注释不删代码行；把 pj[] 里的 heartSwitchClick: 也删了（那是新数组的合法项，留着）。
- 验收：`BHProbeAll` 里的探测行数 = 11（pj[]）+ P-K 10 项（pk[] :647-660），无 `viewDidAppear:` / `layoutSubviews`；结果文件写清 pj[] 11 项、pk[] 10 项。

### 1.10 P1 行号重 grep（验收遗留）+ BHStoreOrig：NULL 不占槽

- 病因（§0.2 L-1）：REV13 结果文件行号多处不准——BHStoreOrig“6 处”实为 5 处、M-1 else 把基线 :107 当现行号写、探头“区”写法差 2–5 行、P-J“9 项”实为 11 项、guard 总数“19”实为 18。没有一处影响功能，但“行号全部 grep 实测”的声称不成立。
- 做法：
  1. **结果文件行号逐条重 grep**，禁止“区”字样：BHStoreOrig 调用点按实数写（**5 处**：:219/:233/:412/:586/:603，逐个列出所在函数）；M-1 else **:130**、nested.frame **:135**、日志 **:169-170**（cfe32df 行号，:107 是 b172ba3a 旧号，不许再引用）；探头 **:498/:550/:576**；guard 总数 **18**；skip 口径注释 **:207**（不是“:210-214”）；cellForRowAtIndexPath: **4 处**（:106 注释、:111 日志串、:193/:213 @selector 比较），0 处真实调用。
  2. **BHStoreOrig：NULL 不占槽**：:219 的 addMissing 路径存 NULL orig（`BHStoreOrig(cls, sel, NULL)`，注释 :217-218 原话“补的时候没有原实现，orig 为 NULL，回退逻辑已内置”）——no-overwrite 守卫会把 NULL 值 NSValue 当“已存在”而跳过后来的真 orig 写入。修法：`BHStoreOrig`（:61）里 imp 为 NULL 时不占槽（不写槽、或写槽后允许真 orig 覆盖，写明选了哪个）；修完 grep 确认 :219 路径不再产生“已存在”误判；现无重叠安装路径可触发，属潜伏修法，写清是预防性的。
  3. **“6 处”笔误的复核机制写进 §5**：结果文件 §5 必须有一节“行号复核”——每条代码位置写清是“本轮 grep 实测”还是“沿用任务书行号（已复核）”，并写清复核方法（`grep -n` 命令 + 文件 + 提交号）；凡是“区”字样、凡是与代码矛盾的句子，一律视为未做（见 §5）。
- 禁止：凭记忆写行号；写“区”字样；只改一两处行号就声称“全部重 grep”。
- 验收：结果文件每条代码位置父侧逐项 grep 核对，全对；`grep -n` 的复核记录写进结果文件 §5；`9 项` / `9 个开关` / `区` 字样全仓 0 处（行号语境下）。

### 1.11 P1 其余 REV13 未闭合（按 REV13 任务书 §1.9–§1.12 的原清单续做）

- **M-1 取样（P-A hook + backtrace，REV13 诚实未做）**：给复数 `p_insertRecommendUserModelsIfNeeded` 装入口日志 + 原样透传 orig + backtrace（`[NSThread callStackSymbols]` 前 10 帧），复现进会话页转场，采插入模型的 `sessionId` / `is_ads` / 类名 / 推荐标记，连续采 10 次以上。证实 `sessionId == -1` 与推荐行对应（且正常会话行不是 -1）才写过滤器；证伪了就写「谓词证伪，过滤器不做」，取样数据原样写进结果文件。**谓词未证实前不许写 M-1 过滤器。**（REV13 任务书 §1.9 原文；P-A 存在性探测在 `BHRemoveSweep.m:579/:581`，hook 位置先 grep 再动手。）
- **P-H/P-K/P-J 采样**：`BHProbeAdsModel`（:526-545）已接线，`P-H model … = … (n=…)` 日志格式存在——本轮跑真机采值（每字段：存在性 + 采样到的值 + 采样次数）；P-K 10 个候选（pk[] :647-660）存在性跑通，逐条写落点判断；P-J 11 项（pj[] :623-642）存在性跑通。采样 0 条就写 0 条，不许编。
- **身份确认（REV13 任务书 §1.11 的原清单；dumps2 结论已出，视图层身份已定、模型层仍待探）**：身边 4 List + 8 Grid 隐藏行的身份分两层——**视图层已定**（dumps2 §②：主表本窗口 2 List + 8 Grid 藏着，List 行 8 个 `hidden=0` 均匀等距、2 个 `hidden=1` 在 off-pitch 位置 L511/L576；Grid 行 8 个全 `hidden=1`、0 个可见，y 与 List 行重叠，疑似旧数据加载的残留；页脚 L1542 与约 88 行 × 80pt 的 List 布局一致）；**模型层仍待探**（model 类名 + is_ads KVC 取值 + sessionId——P-H/P-K/P-J 全量 0 条，**无结论不编模型类名**；dumps2 是视图结构证据，给不出模型字段值，须等真机采样）；身份确认前不许扩大隐藏范围。Arue 补 dump 的指引见 §6（身边页 dump 已够，不必重补；优先补聊天列表 + 聊天窗口 dump）。
- **kick 记实测值**：`BHChatKickHeaderRelayout` 未改（REV13 诚实未改）；本轮 kick 后记 `header.frame.size.height` 实测值，不许只记内部变量；M-5 返 nil 后 kick 已无触发点（REV13 真机 `chat header relayout` / kick 行 0 次）——若仍无触发点，写明「kick 已无触发点，M-5 返 nil 取代」，不许硬造 kick 日志。
- **VC2 约束手术条件做**：先确认 VC2 是否真的在用（REV11 日志只证实 VC3 的 delegate 被 patch）；若 VC2 真的在用，做约束手术（三视图手术 + 0.5pt 缓存写入，按我们自己的机制重写，不许照抄 F 轴）；若只有 VC3 活着，写明不做、`gR12VipSavedHeight` 恒 0、扣减分支永不触发，验收只看 `numberOfItems` + 藏 cell 的效果。
- **第三处 PAG 资源名**：`R12PagResourceName`（`BHRemoveSweep.m:85`，声明 :26）读 filePath/pagFile KVC 全空，REV13 真机 `res=unknown` 22/22——本轮若仍 unknown，改走 `class_getInstanceVariable` + `object_getIvar` 取（`_pagFile`/`pag` 字段）；读不到就写读不到的原因与下一步，不许编一个资源名。
- **3 个空 plain cell**：仍不归零，留数据层路线；不许在 height 回调里取 cell（REV10 闪退的根因）。
- **爱心 (a) 状态层已升为本轮 P0，不再是备选**：见 §1.7（Arue 2026-12-08 17:13 勘误后升格）；(a) 与 (b) 同时改是允许的（§1.7 写清分工：(a) 管状态、(b) 管生命周期兜底，同一方法只装一套钩子）。本条只留记录，不再写“备选/下轮”。
- **estimatedHeight 未补**：本轮不许为赶进度硬上。
- **gridDataSources 未用**：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补（见 §1.5 (a) 路的 P-K 探测）。

### 1.12 P1 扫尾

- **Sweep :420-423 旧注释改掉**：原文“每 2 秒重试、命中即停、30 秒放弃”（:422）是定时器时代的说法，定时器已删（REV13 §1.5），改写为与代码一致的说法（探针每轮 sweep 都跑、次数有界：`gBHMineProbeCount > 60` 即停，:467）；:286 附近已改好，这处是漏网的，改完 grep 确认“每 2 秒重试”全仓 0 处。
- **BHStoreOrig :219 的 NULL orig 问题**：见 §1.10 第 2 点（NULL 不占槽），本条只验收，不重复做。
- **结果文件 §5 写清提交口径**：见 §0.0 提交口径——cfe32df 含构建产物、e330254 的 deb 为工作树产物、TanTa 归档为干净产物；本轮新提交的口径同款写清（代码提交含不含构建产物、构建产物提交的 deb 是工作树产物还是干净产物、TanTa 归档的 dylib SHA 与哪个提交一致），不许再写“cfe32df（代码）+ e330254（构建产物）”同款含糊话。

### 1.13 P1 独立取证悬浮球（dump 球，测试工具类，Arue 2026-12-08 17:18 新需求）

- 需求（Arue 原话）：“dump 先做多一个悬浮球，点击就生效，防止我们的功能悬浮球误触，当我们插件成品后在把它去除或是加入功能内”。这是**调试脚手架，不是用户功能**。
- 做法：
  1. **新增一个与主入口球完全独立的取证球**：单击即立即触发 `dumpViewHierarchy`（`BHOverlay.m:1431-1455`，主球三击取证原来调的同一个函数——主球的三击分支本轮删掉，见第 6 点），**不走三击仲裁、不经过面板开关**。取证球有自己的 tap 处理（`ballTouchUpInside` :1473-1523 删掉仲裁后就是单击直通；取证球另写一个立即触发的 handler，不许复用主球的 tap 计数逻辑）。
  2. **外观与主球严格区分**：40pt 红色球（主球是 56pt 黄色，frame 在 :1231/:1614/:1894 都是 `CGRectMake(_ballCenter.x - 28.0, _ballCenter.y - 28.0, 56.0, 56.0)`）；下方挂「取证」小标签；初始位置与主球错开（**默认右下角**，主球默认位置在 :1216 的 `clampCenter` 计算处），两球不得重叠（初始中心间距 ≥ 96pt，写进结果文件）。
  3. **交互**：支持拖动（与主球同一套 pan 手势 `handlePan:` :1321、同一套点按/拖动阈值判定，拖动阈值先 grep 再复用，不许另写一套阈值）；单击只导 dump，**不开面板、不触发 watchdog（`watchdogPanel:` :1821-1825）**；导出的 dump 文件名与原三击取证完全一致（`viewDumpPath` :1410-1416，`BHViewDump-%@.txt`，stamp `yyyyMMdd-HHmmss`），不另起格式。
  4. **位置记忆与主球互不干扰**：取证球位置单独存 NSUserDefaults（新 key，如 `BHDumpBallCenterX` / `BHDumpBallCenterY`），不许复用主球的 `BHBallCenterX` / `BHBallCenterY`（:1357-1358/:1401-1402）；拖动取证球不许动主球位置，反之亦然。
  5. **开关：用一个编译期宏集中控制**（例如 `BH_ENABLE_DUMP_BALL`，默认开），成品发布时一处关掉即移除；任务书里写明“**成品时移除或并入功能，由 Arue 定**”，不要在代码里写死。宏定义放在一处（写明文件 + 行号），取证球的全部代码（创建、显示、手势、标签）都包在这个宏里，关宏 = 全仓无取证球代码路径。
  6. **主球三击取证拿掉，取证的活全给副球做（Arue 2026-12-08 17:20 亲口定，不用再评估，直接执行）**：主球删掉三击仲裁与三击取证的全部逻辑（0.35 秒仲裁 `_ballOpenDelay` :1272、tap count 计数 `_ballTapCount` :1188、三击触发 dump 的分支 `ball triple tap -> dump` :1490-1493、二次 dispatch_after :1500-1521）；单击即开/关面板，不再等仲裁；拖动手势保留（点按/拖动阈值判定保留）。这是面板点按延迟的修复项之一（仲裁是延迟三根因之一，见 §1.5），删后验收点球到 present ≤0.5 秒。**主球上不再有任何取证路径。代码清理**：三击相关的仲裁器、计数器、日志行（`triple-tap` / `tap count` / 三击）随本次一起删干净，不留死代码；结果文件里写清删了哪些函数/行，不许谎报。上一条“主球三击取证保留不动 + 评估保留/移除”的写法作废，以本条为准。
- 禁止：往面板里加取证球的开关；动面板结构（分类球、功能球阵、动效一律不动）；取证球出现在面板球阵里（它不是功能球，不许进 `openGroupAtIndex` :934 的 buildBalls 循环）；取证球跟随去广开关（它是调试工具，开关全关时仍可导 dump）；取证球与主球共用位置 key、共用 tap 计数、共用仲裁逻辑；成品时不经 Arue 定就擅自移除或并入功能。
- 验收（一票否决，见 §4.10）：点取证球 1 次，1 秒内出 dump 文件（`BHViewDump-YYYYMMDD-HHMMSS.txt`，行数 > 0，含 `kBHBuildTag` 074R14）；连续点 3 次出 3 份不重名（时间戳秒级不同，3 个文件都在 Documents 里）；拖动后位置记忆与主球互不干扰（拖取证球后主球位置不变，反之亦然，重启后两球位置都恢复）；取证球不出现在面板球阵里（面板展开截图里只有 12 个去广球 + 分类球，无红色取证球）；开关全关时取证球仍可导 dump；关宏编译后取证球全仓无代码路径（grep `BH_ENABLE_DUMP_BALL` 关掉后的构建产物里无取证球字符串）；主球连点 3 次只开/关面板、不出 dump（`BHViewDump-*` 文件数不变，验证三击已彻底拿掉）。

## §2 保留 REV13 已做对的部分

REV13 的真修与核查属实的部分全部保留（只改 §1 写明的部分，其余不动）：

- F-1：5 个 key 的 `#define`（`BHSettingsKeys.h:17-21`）+ `BHAllKeys()`（`BHSettings.m:14-15`）+ 干净检出 0 error 编过 + 二进制 5 key 全在（1/1/2/2/2）保留。
- F-3：`r12_classVipCardHeight`（:451）与 `r12_instVipCardHeight`（:469）开关关调 orig + @finally（:466/:483）保留；11 个 replacement 守卫 11/11 成对保留。
- F-2：specs[] 只剩 5 项（sizeForItem 项已删）、`bh_coll_sizeItem` 已删、BHStoreOrig 不覆盖（:61）+ BHInstallOne 第二条检查（:577-583）保留；sizeForItem 安装点全仓只剩 :786。
- reloadData：真正一次性（选 (a) 已做）：`gR12ReloadedSections` :652、`gR12LastItemCount` :653、`gR12ScheduleOneShotReload` :676、per-section return :679、async 调用 :684、重置条件 :700、`gR12SecHideClasses`（NSMutableSet，声明 :649）保留；`[target reloadData]` 真实调用全仓只在 :684 一处。
- NSTimer：两个定时器已删（`scheduledTimerWithTimeInterval` 两文件 0 处）、`R12PagResourceName` :85、`BHSweepRouteProbes` :352（sweepNow :332 经 :345 转发）保留。
- 独立 key：三 key（:19-21）+ 面板入口（`BHOverlay.m:580-582`）保留；M-4/M-5/M-6 均是 `hit ? 默认 : orig` 写法保留。
- mine probe 登记制：setDelegate 钩子 :262、`gBHMineCollections` :79-93、`BHRegisteredMineCollection`（DelegatePatch :88，Sweep :469 调用）、`mine collection found (#N via=registered)`（:449-450）、`gBHMineProbeCount > 60` 即停（:467）保留；`gave up after 30s` 全仓 0 处。
- M-1 else：`else if (!c)` :130、nested.frame :135、日志 :169-170 保留（**不是 :107，那是 b172ba3a 旧号**）。
- 嵌套表 y 归零逻辑（`BHSweepFixNearbyHeader` :135-139）保留为每轮 sweep 的校验兜底——但**不许再声称“y 已修好”**：dumps2 推翻（dump L1554 y=109，日志 y=0 是自证值）；本轮修法按 §1.5 的 M-1 改写（先核对约束来源再定），日志 y=0 不许再当证据。
- `BHProbeAdsModel`（:526-545）与 pk[]（:647-660）/ pj[]（:623-642）接线保留；§1.11–§1.12 的未闭合按 §1.11 续做。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证拿掉**（§1.13，主球三击仲裁与三击取证全部删除，取证只走副球）。（§1.5 只修响应与防抖 + 删三击仲裁，不许动 watchdog/拖动/轨迹。）
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。
- **REV13 如实承认的延期，本轮不扣分但必补**（见 §1.11）：M-1 取样未做、P-H/P-K/P-J 采样 0 条、§1.11 身份确认未做、VC2 约束手术未做、kick 未改记实测值、第三处 PAG 资源名仍 unknown、3 个空 plain cell 未归零、爱心 (a) 状态层未做、estimatedHeight 未补、gridDataSources 未用。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13 全部禁令 + 本轮新增 2 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**本轮新增：两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训：REV13 的 :625-626 共用 `r12_shouldDisplayCallModule` + `gIn_r12Call`，宿主嵌套调用被误拦 ×132；这是 REV10 自递归的同类错误——共享守卫 + 宿主嵌套调用 = 必误拦）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做——本轮 M-4 的误拦已真机证实，拆分是修法，不是重构）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13 结果文件行号多处不准的前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV13 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画，心形只认位置 + 父链谓词（`R12PagHeartDidChangeSuperview` :41-67，位置容差 @378,100 ±6、@382,2.5 ±4 + super 链过滤）。
- **禁在身份确认前扩大隐藏范围**：身边 4 List + 8 Grid 隐藏行先记模型再决定（§1.11），确认前不许加新隐藏目标。
- **禁动 072 与面板结构**：watchdog、悬浮球、分类球、动效一律不动；**本轮例外：§1.5 修点按响应与防抖 + 删三击仲裁（不改面板结构、不改分类球、不改动效）、§1.8 只补球数确认（不改布局算法本身，除非实测重叠才调半径/角度）、§1.2 只改注释与标签、§1.13 删主球三击取证 + 加独立取证球（不改主球的面板/拖动功能、不改面板结构）**。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。**本轮新增：`BHStoreOrig` 已存在不覆盖 + NULL 不占槽**（F-2 的教训 + §1.10 的潜伏修法：槽里已有值时不许覆盖，记一行日志说明跳过覆盖；imp 为 NULL 时不占槽，允许后来的真 orig 写入）。
- **新 key 必须先有 `#define` 再引用**（F-1 的教训）：任何新开关 key，先在 `BHSettingsKeys.h` 加 `#define`，再在代码里引用；引用了未定义的宏即不可交付。
- **开关关必须调 orig 恢复**（F-3 的教训）：任何 replacement 的关开关分支必须调 orig 原样返回，不许直接返 0.0 / nil / 默认值冒充恢复；orig 为 NULL 时返默认值并记一行日志说明 orig 缺失。
- **推送源码树必须从干净检出可编译，二进制字符串必须与源码一致**（F-1 的教训）：编译前 `git clone` 新目录，不用本地改过的树；编出的 dylib 里 `strings` 必须能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清，不许再写“cfe32df（代码）+ e330254（构建产物）”。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R13` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R14 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（中危 M-1 的教训；口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.11 只采数据；证实后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。
- **不许谎报已删 / 已下线**：声称删掉的代码必须全仓 grep 为 0 处；声称下线的 timer 必须全仓 grep 无创建点；声称改掉的注释必须与代码一致；**声称改掉的日志 key 必须与实际门控的 key 是同一个**（本轮新增，M-1 的教训：:62 日志写爱心 key、:47 门控却是横幅 key）。
- **不许凭猜改面板延迟**（本轮新增，§1.6 的教训）：没上毫秒时间戳（ball tap / present / verify / close 四处）就动手改，视为没做；改完必须有改前改后的毫秒时间戳对比。

## §4 验收（设备验收标准，全部可量化；一票否决项不过即不可交付）

- **4.0 启动不崩、F0（一票否决，本轮第一条）**：从 REV13 升级安装 REV14，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R14-20261208)`；**`reentrancy blocked` 按守卫拆分统计——M-4 嵌套误拦归零**（`reentrancy blocked M-4` 全仓 0 行；若仍有，逐条写清是哪个方法、在什么调用链下被拦）；其余守卫的 blocked 各写清是哪种（真递归还是误拦）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- **4.1 身边页（一票否决，本轮核心）**：三卡片刷新窗口不再复现占位——header 高度稳定 67（`nearby header fixed` 里 168 出现 0 次，或出现后 1 秒内回 67）；**刷新后首行完整可见**（视频 0.5 秒同款裁剪不再出现；日志补 `table.contentOffset` 修正前后的值）；身边页 dump 里 `BDNearbySceneMatchingTableViewCell` 不存在（选 (a)）或 hidden=1 且高度为 0（选 (b)，写明是哪种）；**嵌套表 y 以 dump 为准（dump 里 y=0；日志 y=0 是自证值，不许再当证据）**；每次刷新后 SceneMatching 行 height 回调返 0 的次数 ≥1；`row off by switch` 开关全开时 0 次；`nested.contentSize` 藏行后 ≤67+1pt；3 个空 plain cell 的去留写明（归零或留数据层路线）。**dumps2 结论已兑现（§0.5 #11 口子已兑现）：** 身边页 dump（17:16:37，1827 行）实测：SceneMatching cell L1565 `hidden=1`、3 个 item view 全 `hidden=0`、嵌套表 L1554 y=109——本条验收以此为基线。
- **4.2 爱心（一票否决，本轮改口径）**：**进窗口首帧无粉色**（Arue 肉眼确认；录屏灰屏看不见心形，别再用录屏验这一项）；聊天列表与聊天窗口名字旁均无粉色心形（dump 为准；第三处心形若是 (b) 文字层，写“待 Arue 确认”不许擅自改）；两处 BDPagView 进窗口 2 秒内全藏且不复现（日志“同秒藏”仍记，但**不再作为“首帧无粉色”的证据**——同秒藏和闪一下可以同时成立）；(a) 状态层替换的存在性 + 替换位置（文件 + 行号）写进结果文件；开关关时 (a) 状态恢复 orig。
- **4.3 开关关恢复（一票否决）**：**关爱心重进聊天窗口，两处心形恢复**（@378,100 与 @382,2.5 都恢复；键盘心形按钮 @301.5,59 也恢复）；**关横幅不影响爱心**（横幅关、爱心开时，两处心形仍藏）；**关通话 M-4 嵌套调用恢复 orig**（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页，`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt；关「我的服务」重进我的页，服务 cell 恢复；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- **4.4 面板（一票否决，本轮新增）**：**点球到 present ≤0.5 秒、ring ≤1 秒**（毫秒时间戳实测，4 次点按全过，改前改后对比写进结果文件）；**单次点按只开一次**（只点一下、等 3 秒，面板稳定打开不闪关）；**连点 3 次不闪关**（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；**去广 12 球全在**（截图或 dump 里 12 个球逐个点名，「我的服务」在列）。
- **4.5 数据层标尺（我的页，一票否决）**：`+vipCardHeight` 实现后实测为 0（入口日志采的返回值，基线 147.4）；mine probe 的 section 计数里目标 section 变为 0；**我的页划到底实测无白空**（Arue 的判决标准：能划进白空 = 没去除；**本轮 Arue 没滑到底，静态 dump 不能代——下次测试必须滑到底并截图/录屏**）；蓝卡与 8 个服务 cell 在 dump 里不存在（不是 hidden）；**我的页 service 区 cell 尺寸正常（非 1×1pt，dump 或日志实测尺寸写进结果文件）**；mine probe 9/9 `via=registered` 保持，不再 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒。**dumps2 结论已兑现（§0.5 #11 口子已兑现）：** 我的页 dump ×3（17:14:58/17:15:01/17:16:33，各 359 行）实测：8 cell 全在层级里 `hidden=1`（L13/L30/L42/L83/L91/L96/L110/L130）、蓝卡 L234 在层级里、`reloadData` 20 分钟 0 次——本轮验收以此为基线，REV14 必须从“全在”变成“不存在”（见 §1.3）。**header 258 是谁给的**：结果文件写明——`mine header shrunk` 全量日志 0 次（`BHSweepFixMineHeader` `BHRemoveSweep.m:177-191`，只在改动时才记 :190），sweep 没收过 header；258 是数据层（`vipCardHeight=0`）给的还是 sweep 收的，Minis 必须写清（查 `BHSweepFixMineHeader` 的调用与返回值 + `vipCardHeight` 的返回值，写清两者各贡献了多少），不许含糊。
- **4.6 干净检出可编 + 源码/二进制一致（一票否决）**：推送的源码树从干净检出（`git clone` 新目录）0 error 编过；编出的 dylib 里 `strings` 能查到 5 个 key（`BHSwitch_no_mine_vip` / `no_mine_service` / `no_call_module` / `no_session_call_card` / `no_chat_heart`，各 ≥1 处）；构建输入 tar 的 SHA 与推送提交的树 SHA 一致（构建时间与提交时间的先后关系写清）；提交口径按 §0.0 写清（cfe32df 含构建产物、e330254 的 deb 为工作树产物、TanTa 归档为干净产物）；`BHSettingsKeys.h` 行数 21 行且 5 个 `#define` 在列。
- **4.7 行号全部 grep 实测（一票否决，本轮新增）**：结果文件每条代码位置写文件 + 真实行号，父侧逐项 grep 核对；**禁止“区”字样**；replacement 个数按实数写（cfe32df 是 11 个 r12_ replacement、guard 声明 18 个，本轮新增/删除后重算）；`9 项` / `9 个开关` 全仓 0 处；`074R13` 全仓 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 M-3 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处。
- 4.8 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现；M-5 `p_sessionCallLiveHeaderIfNeeded hit=1 -> nil` 在工作（REV13 真机 ×90）。
- 4.9 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹正常；主球三击已拿掉（连点 3 次不出 dump）；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。进我的页 3 次，每次 `reloadData` 触发次数写进日志（次数 + 触发原因），混合 section 下不无限循环。
- **4.10 独立取证悬浮球（一票否决，本轮新增）**：点红色取证球 1 次，1 秒内出 dump 文件（`BHViewDump-YYYYMMDD-HHMMSS.txt`，行数 > 0，含 `kBHBuildTag` 074R14）；连续点 3 次出 3 份不重名（时间戳秒级不同，3 个文件都在 Documents 里）；**主球连点 3 次只开/关面板、不出 dump**（`BHViewDump-*` 文件数不变，验证三击已彻底拿掉；`triple-tap` / `tap count` 日志行全仓 0 处）；拖动后位置记忆与主球互不干扰（拖取证球后主球位置不变，反之亦然，重启后两球位置都恢复）；取证球不出现在面板球阵里（面板展开截图里只有 12 个去广球 + 分类球，无红色取证球）；开关全关时取证球仍可导 dump；关宏编译后取证球全仓无代码路径。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系、构建输入 tar 的 SHA 与推送提交的树 SHA 是否同一份文件）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV13。**干净检出证明**（检出目录、提交号、编译开始/结束时间、0 error 行、dylib 字符串里 5 个 key 的 grep 结果）。
- **§1 的 13 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。§1.3 写明 reloadData 触发条件与 backtrace 结论（调用方是 numberOfItems 路、cellForItem 路还是 probe 路）与选了 (a) 还是 (b)；§1.4 写明嵌套调用的定性结果（Display 调 Show / 自递归 / Show 调 Display）；§1.5 写明选了 (a) 还是 (b) 与理由（选 (a) 的写清 P-K 存在性结果，选 (b) 的写清 contentOffset 修正前后的值）与断点定位三步的结论；§1.6 写明三击仲裁删了哪些行 + 改前改后的毫秒时间戳对比；§1.7 写明第三处心形是 (a) 还是 (b)、dump 证据行、(a) 状态层替换位置；§1.2 写明选了 (a) 还是 (b)；§1.13 写明删了哪些函数/行（三击仲裁 + 三击取证，逐项列出）。
- **行号复核（本轮新增，REV13 L-1 的教训）**：结果文件 §5 必须有一节“行号复核”——每条代码位置写清是“本轮 grep 实测”还是“沿用任务书行号（已复核）”，并写清复核方法（`grep -n` 命令 + 文件 + 提交号）；凡是“区”字样、凡是与代码矛盾的句子，一律视为未做。BHStoreOrig 调用点按实数写（5 处 + 行号）；M-1 else :130、nested.frame :135、日志 :169-170；探头 :498/:550/:576；guard 总数按实数写；pj[] 11 项、pk[] 10 项。
- **计数口径（本轮新增，dumps2 的教训）**：dump 里的类名计数以**整行类名**（` frame=` 前的 token）为准，不许用子串 grep 计数。已纠正的三处：身边页 `BDNewNavigationTitleView ×11` 实为标题 2 个（L1743/L1754，其余是 Label/ImageView/TagView 的子串命中）；我的页 `×3` 实为底栏 `BDNewNavigationTitleViewTagView`（L336/L347/L358）；`BDNearbySceneMatching ×4` 实为 1 cell + 3 item view（L1565/L1568/L1578/L1588）。结果文件凡引 dump 计数，写清是整行类名数还是子串数，子串数一律视为未核对。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。P-H 的 KVC 取值逐字段写（存在性 + 采样到的值 + 采样次数）；P-A 的取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件；P-K 的候选方法清单逐条写（类名 + 方法名 + 存在性 + 落点判断）。
- **写法诚实**：`BHNestedTableContentHeight` 未建好的行计 0 还是计 rowHeight，按选完的写，不许两处说法打架；§1.7 第三处心形未定写「未定」，不许写「✅ 修好」；M-6 采不到调用写「未触发」，不许写「已修」；M-1 谓词未证实写「未证实」，不许写「已证实」；`reloadData` 不许再写“一次性”（按 §1.3 选完的口径写）；NSTimer 删了写删的位置、留了写留的理由，不许写“已下线”却还在跑；日志 key 与实际门控的 key 是同一个（:62 的教训）；面板延迟不许凭猜改（毫秒时间戳对比必须有）。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补；3 个空 plain cell 的去留写明；VC2 约束手术做没做与原因；3 个无 `3` 后缀类名的存在性逐个写；第三处心形若是 (b) 文字层写“待 Arue 确认”）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **我的页 dump 已够，不必重补**：3 份 dump（17:14:58/17:15:01/17:16:33）已到手，dumps2 结论已出（8 cell 全在、`reloadData` 0 次）；下次测试的重点改为**划到底实测**（本轮 Arue 没滑到底，静态 dump 不能代白空验收）+ REV14 修完后的新 dump（验证 cell 已从层级里消失）。
2. **身边页 dump 已够，不必重补**：1 份 dump（17:16:37，1827 行）已到手，dumps2 结论已出（SceneMatching cell 藏行在、嵌套表 y=109、主表 2 List + 8 Grid 藏着）；下次测试补 REV14 修完后的新 dump（验证 y=0、三卡片行已除、首行不再裁剪），并补首行裁剪的实测（本轮 dump 时已滚到深处，顶部行不在窗口内，无法判定）。
3. **聊天列表 + 聊天窗口各一份 dump**：定位名称旁心形的视图类（§1.7 第 1 步）；并请 Arue 肉眼确认进窗口首帧有没有粉色（录屏看不见，以他眼睛为准）。
4. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
5. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
6. **第三处爱心的 PAG 资源名与渲染内容**：§1.11 补读后若仍读不到，写明读不到的原因与下一步，不许编一个资源名。
7. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
8. **3 个空 plain cell**：本轮若 §1.5 还没归零，留给下轮的数据层路线，不许在 height 回调里取 cell。
9. **M-007/M-008 落地**：§1.11 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV15，M-009 兜底；不许凭空猜基类名。
10. **M-1 过滤器**：§1.11 谓词证实后的轮次再写，本轮只采数据。
11. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
12. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
13. **REV12/REV10/REV9 禁装**：REV12（F-1/F-2/F-3）、REV10（`074R10-20261208`，`779561bd`，启动即闪退）、REV9 全部禁装。设备从 REV13 升级装 REV14（见 §0.4），REV14 若闪退回滚 REV13，不回滚 072。
14. **爱心 (a) 状态层已升为本轮 P0**（见 §1.7）：不再是备选；(b) 路径保留作兜底。
15. **独立取证悬浮球（§1.13）**：40pt 红色球挂「取证」标签，默认右下角，单击即导 dump；主球三击取证已拿掉，取证只走副球；成品时移除或并入功能由 Arue 定（`BH_ENABLE_DUMP_BALL` 宏集中控制）。**长期原则（§2）**：主球只做插件功能，取证测试都走副球；以后新增取证手段先上副球，不要回主球上加。

### §6 安装指引（给 Arue 的大白话）

1. 设备当前是 REV13 → **直接装 REV14**（不要先回滚）。REV12 / REV10 / REV9 一个都别装。REV14 若闪退，回滚 REV13（不是 072）。
2. 装完打开 Blued，先只点一下黄色小悬浮球、等 3 秒：面板应该 0.5 秒内就开，不闪关；再点去广分类，等环散开后数一数——去广功能球应该是 12 个，「我的服务」在不在、标签挤不挤，看一眼告诉我。
3. 看日志就看设备上 App 的 `Documents/BHOverlay.log`，找这些行：
   - `build=074R14-20261208`（版本对不对）
   - `mine collection found (#1 via=registered)`（我的页登记成功）
   - `M-2 entry: +[BDMineHeaderView3 vipCardHeight] orig=147.4 -> 0.0`（开关开）
   - `M-3 cell class: ... size=WxH`（看是不是 1×1）
   - `reentrancy blocked M-4` 应该 0 行（以前是 132 行）
   - `nearby header fixed: nestedH=67.0`（三卡片那 168 不应该再出现）
4. 顺手导 dump（点红色取证球，单击就出，不用再三击黄色主球）：**优先补聊天列表一份 + 进「奔波尔灞_」窗口一份**（定位名字旁那颗粉色小爱心到底是个视图还是昵称文字里自带的字符）；我的页与身边页 dump 上轮已够，**不必重补**，REV14 修完后各补一份新的就行（验证 cell 已从层级里消失、嵌套表 y=0、三卡片行已除）。
5. 开关恢复实测（全开测完再做）：关「爱心」重进聊天窗口，看两处心形 + 名字旁的心形回不回来；关「横幅」看爱心受不受影响；关「通话」看 M-4 还拦不拦；关「我的VIP」看蓝卡回不回来。
6. 进聊天窗口首帧有没有粉色，**以你眼睛为准**（录屏灰屏看不见，别录聊天窗口）。
7. 取证改用红色副球：以后导 dump 点右下角红色「取证」球，单击就出，不用再三击黄色主球；主球连点 3 次应该只开/关面板、不出 dump（如果还出 dump，说明三击没删干净，告诉我）。
