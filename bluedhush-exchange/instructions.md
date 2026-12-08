# 任务 074 REV16 · 修 REV15 验收 2 中危 + 真机白块根因 + 服务消息/小蓝情报局

- task_id: 074 REV16 · build tag `074R16-20261208`
- 基线：Ai-TuTu 提交 `6591c7b`（074 REV15 代码提交，父提交 `d27c83a`）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev16.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV15

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV12/REV13/REV14/REV15 四轮前科，见 §0.1）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV15 结果文件 §1.x 正文仍有约 7 处行号错误（全是照抄 `d27c83a` 基线行号，见 §0.1 末），本轮起草分身已对 `6591c7b` 逐项 grep 实测（见 §0.3 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**凡引用 REV15 验收记录的行号，先以 `6591c7b` 复核一遍再引用**——验收记录本身写对的部分可以直接引，但它的行号仍可能随文件改动位移，不许盲抄。

**提交口径（REV13/REV14/REV15 三轮的教训，本轮不许再写错）：** `6591c7b` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；REV15 结果文件称工作树产物 dylib `9a6919c40308`（261,648 B）、TanTa 归档的干净检出产物 dylib `f00800382f5c`（261,648 B），父侧二进制核查已证实 TanTa 三件套与结果文件一致（deb `e72a583945da…` 76,180 B、dylib `f00800382f5c…` 261,648 B、plist `8c97ffce…` 76 B，Mach-O arm64，tag `074R15` ×1、`074R10–074R14` ×0，deb 内 dylib SHA = 独立 dylib SHA）。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`）。结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。**树 SHA 的断言要么写清计算口径（算的是哪个目录、含不含 tree 条目、排序规则、用的什么命令），要么删掉**——REV14 的无口径树 SHA 已证明无法复现，本轮不许再写同款无口径断言。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（REV13 M-4 的教训，已修，本轮保留）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- **新 replacement 写之前先核类型编码**（REV15 铁律，F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名。
- **继承来的方法不许钩**（REV15 铁律，L-5 的教训）：安装前查 `definesSelf`（该类自己是否实现了该方法），继承来的方法只探不钩；`method_setImplementation` 改到超类方法会影响全部子类。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 3 个隐藏用户行 + 聊天列表第 12 行隐藏 cell 先记模型再决定，见 §1.6）；不许动 072 与面板结构（§1.5 只做真机测量、不改代码；§1.2 新开关进面板除外）；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**（REV15 铁律，M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展到我的页服务 cell**：sweep 藏行、高度归零、数据层 `numberOfItems` 三路的门控 key 必须相同（见 §1.4）。
- **防抖必须覆盖全部关闭入口**（REV15 铁律，M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致；只给其中一条加防抖等于没堵住闪关。
- **y=109 不许只改 frame 就声称修好**（REV15 铁律，M-2 的教训）：必须先核对约束来源（constraints / translatesAutoresizingMaskIntoConstraints / KVO / 回溯），给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。**本轮新增：白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（见 §3 新增铁律）。

### 0.1 REV15 验收结论 + REV15 真机结论（本轮的全部缺陷输入）

**REV15 验收记录（`rev15-verification-summary.md`，2026-12-08 18:52；Verdict：条件交付）**：0 致命，2 中危，5 低危。F-1 已修好并逐行证实（6 个 soulmate getter 全 `static int`，安装循环真调 `definesSelf` + 类型编码校验，二进制 UTF-16 日志串对上 25 个 guard）。

- **中危 M-1（§1.3：y=109 约束调查的第 ④ 项探针先天失效——caller 永远是 `sweep`）**：`BHR15CallerTag`（`BHRemoveSweep.m:115`）的循环从 `callStackSymbols` 第 1 帧查起，而它只在 `BHSweepFixNearbyHeader` 内部 :203 被调用——第 1 帧必定就是 `BHSweepFixNearbyHeader` 本身，循环第一轮就命中 `containsString:@"BHSweepFixNearbyHeader"` 返回 `@"sweep"`。`hostLayout` 分支在该调用路径上是死代码，永远走不到。叠加：`yProbed` 静态集合（:174-178）永不清掉，同一嵌套表实例终身只记一次；注释写“每实例每轮只记一次”，实现是“每实例终身一次”。任务书 §1.3 的 (a)/(b) 判定树以 caller 为主判据，实测 caller 恒为 `sweep` 会把“宿主布局推回 109”误判成“y 归零本身没生效”。→ §1.1。
- **中危 M-2（§1.6：`purgeResidual` 是死代码——有函数、零调用点）**：`+[BHRemove purgeResidual:]`（`BHRemove.m:285`，日志 :307/:310）存在且逻辑正确，`markTarget`（:249，日志 :268）也确实记了 `rows@mark`，但全仓 grep 除定义与头文件声明（`BHRemove.h:32`）外没有任何调用点。任务书 §1.6 验收（残留行缓存 0 条、日志记 purge 次数）不可能通过。结果文件如实标了“代码有、调用未接”，诚实但不等于完成。→ §1.6。
- **低危 L-1（行号错误，约 7 处正文 + 1 处表格范围——第四轮重演，但计数全对）**：§5 表 23 行逐行核对，22 行全对，只有蓝卡组位一行范围不准（`:73-77 附近`，实际映射块 :76-81）。§1.x 正文错 7 处，全是照抄任务书 §0.3 的 `d27c83a` 基线行号：present begin/ok/closed ok（:1819-1820/:1873-1875/:1978-1980 → 实测 :1844/:1899/:2004）、cellForRow 的 `BHRemove.m :170` → :183、`markTarget :236` → :249、`gBHTargetRowsCount :22-23` → :26、`BHRemove.h :35` → :32。另“前 11 帧”实为 10 帧、`BHStoreOrig` 注释 :219 实为 :231。→ §1.5（本轮行号口径）+ §5。
- **低危 L-2（§1.4：关闭入口清单漏了一处 + 一处标错行）**：结果文件称 `closeAll` 调用点是“:923/:927”——:923 实际是 `if (_closingAll) return;`；真正漏掉的是 `dumpViewHierarchy` 里的 `[_panel closeAll]`（`BHOverlay.m:1574`，导 dump 前先关面板）。功能影响为零（取证 dump 的前置动作，不是闪关路径），但清单不完整。→ §1.5 清单补全 + §5。
- **低危 L-3（§1.1：类型校验比任务书窄了一档——可接受的偏差）**：任务书要求校验返回码 `i` + 参数类型；实际只验返回码，接受全部整型码（`i I s S l L q Q c C B`），不验参数。这批 getter 都是无参 property getter，F-1 的危险情形已被排除。REV16 可收紧为只接受 `i` + 验参数，但不阻塞。→ §1.7 续做（可选）。
- **低危 L-4（干净检出未独立复现）**：结果文件称 `/root/clean15` 18:41:57 0 error、18:46 推送；验收方无沙箱编译，未独立复现；但结果文件已删掉无口径树 SHA 数字断言，改写为关系层断言，写法合规；提交时间 18:41:17 UTC → 干净编译结束 18:41:57 → 推送 18:46，时序自洽。→ §4.6。
- **低危 L-5（断点 ① 与深圳数据层去除诚实未做，留给下轮）**：断点 ①（SceneMatching 行 height 回调计数）未做——`BHRemoveDelegatePatch.m` 与 `d27c83a` SHA 完全一致；深圳探测已埋（5 个候选 selector），存在性结果要等真机日志。→ §1.1（断点 ①）+ §1.8（深圳）。

**REV15 真机测试分析（`rev15-test-analysis.md`，293 行，2026-12-08 19:21；证据：Arue 19:21 反馈 + 6 份 dump + 1 份日志 + 2 张截图）**：

- **F-1 真机通过。** 窗口内 `EXC` / `crash` / `SIGSEGV` = 0 行；进出灵魂伴侣聊天多次不闪退。GS（`GJIMChatSessionModel`）994 行中的 944 行，UB（`UserBasic`）50 行；真实非零 orig 被压成 0 共 246 次（GS 202 + UB 44：`orig=1→0` 232 次 + `orig=2→0` 14 次）。Arue 肉眼确认爱心去除：聊天列表截图里「奔波尔灞__」名字后无粉色心形；聊天窗口 dump 里两处 `BDPagView` 均 `hidden=1`。**但两处 PAG 心形仍是“建出来再藏”**：47 对 hit/hide（@382,2.5 ×25 + @378,100 ×22），同秒藏 ≠ 首帧无粉色，首帧是否粉一下仍只能靠 Arue 肉眼——他说没了，就是没了。
- **白块根因（一句话）：三卡片行藏了且高度回调返 0，但嵌套表 y=109 与 header 高度 277pt 从未被收回——`BHSweepFixNearbyHeader` 在 65 秒窗口内 0 条日志，扫藏与高度两路只完成了“藏”，没完成“收高度”。** 算术对齐：嵌套表 y=109 + 高约 168 = 277，恰好等于主表 header 高度 277pt（主表首行用户 cell 内容 y=277，dump 192014 L512）。截图白块约 130–150pt（在线 pills 与首用户之间）。关键设计缺陷：`contentH` 是从嵌套表**当前 frame**算的——宿主把嵌套表恢复成 y=109/高 168 后，`contentH = 109+168 = 277` 恰好等于 header 现高，函数走 `|header − contentH| < 1` 静默返回，认为“已正确”，不写日志也不改高度。**sweep 的“收高度”逻辑以宿主恢复后的 frame 为基准，量不出差值，永远静默。** 另：两份 dump 间用户行 y 757→837，说明 Arue 在滑动，而 sweep 在嵌套/外层表 `isTracking/isDragging/isDecelerating` 时直接返回（`BHRemoveSweep.m:143` / :241 早返分支）——窗口内 0 条 `nearby header fixed` 也可能是“没跑到”而非“跑了但静默”，下一轮必须先区分这两种情况。→ §1.1。
- **服务消息 + 小蓝情报局（新目标，Arue 19:21 原话：「另外还需要去除两样，一个是服务通知，一个是小蓝情报局」）**：聊天列表 dump 192051（773 行）共 12 个 `BDSessionCell`（11 可见 + 1 隐藏 y=860）。服务消息 = 第 5 行（dump L306，内容 y=335），头像蓝色信封圆标，副标题「Blued活动：天渐冷想认识你的心在升温❤️」（❤️ 是副标题文字里的字符，不是视图）；小蓝情报局 = 第 8 行（dump L162，内容 y=560），头像蓝色放大镜圆标 + 紫色 V 徽标（`UIImageView @169.7,18.7 hidden=0`，全 dump 唯一可见的徽标位视图），副标题「让聊得来的人，从你的日常认识你」。两者都是普通 `BDSessionCell`，无专属 cell 类；sessionId/模型类型 dump 里没有（无文本、无 KVC），**类/模型证据未找到，身份靠行序 + 徽标结构双重对照定位**，待 P-A 取样定性。192104（146 行）是官方账号文章列表页（`BDOfficialAccountSingleImgCell` ×3），应为点进其中一个后的页面，**具体是哪一个未证实**。→ §1.2。
- **我的页：数据层 `numberOfItems` 返 0（8 个 section，`orig=1 -> 0` ×16）+ `reloadData` 各触发一次（8 触发 + 8 跳过），但 dump 里 8 个服务 cell + 蓝卡仍在层级里 `hidden=1`——按 dump 标准仍是遮挡不是去除。** `cellForItem` 日志：5 个 0.0 高、3 个仍有高度（wallet 100、other 89、live 138）。`numberOfItems` 调用方分类全是 `other`（任务书要的是 layout|probe 区分，实测未达到预期）。dump 里有 2 个 UICollectionView，服务 cell 是第一个（L12）的直接子视图。机制缺口未证实，三种可能：(a) dump 的 collection 与 probe 的不是同一实例；(b) reload 后宿主又重建并重新建了 cell；(c) reload 未实际生效。**不许凭空选一个。** → §1.3。
- **开关恢复：未测。** 窗口内无 `switch off` / `restored` 行。另注意一个 latent keying 问题：我的页服务 cell 在 `BHGroupForClass` 里挂的是 `BHGroupDatingBanner`（mask=1，8 行 `mark ip=1/0`…`9/0`），即它们的高度/藏行门控走「横幅」key（`BHKeyNoDatingBanner`），**不是**「我的服务」key（`BHKeyNoMineService`）；只有蓝卡单独挂 `BHGroupMineVip`（mask=8）。关「我的服务」是否真恢复这 8 个 cell，本轮未测，REV16 必须逐项核对。→ §1.4。
- **面板：窗口内无 `present` / `close` / `ballTapped` 日志（Arue 本轮没点主球），tap→ok 未测。** “其他的都挺完美的”逐项对账见分析 §4：爱心去除 ✓、三卡片藏 ✓、聊天列表干净 ✓（两张 `BDSessionCallLiveCardView` hidden=1、M-5 `hit=1 -> nil` ×277）、我的页视觉干净 ✓（但 dump 标准下仍是遮挡）、通话模块门控 ✓（M-4 `p_shouldShowCallModule orig=1 -> 0` ×29）、取证球工作 ✓（`dumpball` ×5）。未证实：面板开合毫秒时间戳、单点不闪关、连点 3 次不闪关、去广 12 球逐个、拖动、轨迹、深圳入口（仍 hidden 不是去除，dump L1746）。→ §1.5。
- **日志节流（P2）：soulmate getter 入口日志 994 行，占日志 1,821 行的 55%，GS enable 约 11 次/秒。** 入口日志应节流（只记首 N 次或采样），否则真机日志没法看。功能无影响，只改日志量。→ §1.7。
- **日志窗口局限（全文通用）：`BHOverlay-07c47a5c.log` 只有 19:20:15–19:21:20 共 65 秒，首行截断（只导了尾段），插件在 19:20:15 之前已经在跑。窗口内 0 次 ≠ 功能没跑过，下文凡写“窗口内 0 次”都只陈述窗口内计数，不外推。** 本轮任务书要求：探测类结论（深圳 5 个 selector、P-A 存在性）必须以**完整日志**（从启动开始、首行不截断）为准，窗口内 0 行先写“窗口内 0 行，未证实”，不许写“没跑过”或“不存在”。

### 0.2 REV15 缺陷承接（逐条落点，不许漏）

| 缺陷 | 等级 | 落点 |
|---|---|---|
| M-1 y109 caller 探针先天失效 + `yProbed` 永不清 | 中危 | §1.1 |
| M-2 `purgeResidual` 死代码（有函数、零调用点） | 中危 | §1.6 |
| L-1 行号错误约 7 处正文 + 1 处表格范围 | 低危（并入 §1.5/§5） | §1.5、§5 |
| L-2 关闭入口清单漏 `dumpViewHierarchy` :1574 + 一处标错行 | 低危 | §1.5、§5 |
| L-3 类型校验比任务书窄了一档（只验返回码、不验参数） | 低危（可选收紧） | §1.7 |
| L-4 干净检出未独立复现 | 低危 | §4.6 |
| L-5 断点 ① 未做、深圳数据层去除未做 | 低危 | §1.1、§1.8 |
| REV15 真机：白块未修（嵌套表 y=109、header 277pt） | P0（本轮核心） | §1.1 |
| REV15 真机：服务消息 + 小蓝情报局（新目标） | P0（新目标） | §1.2 |
| REV15 真机：我的页 cell 仍在层级里（reload 触发但未消失） | P1 | §1.3 |
| REV15 真机：开关恢复全项未测 + 「我的服务」错 key 嫌疑 | P1 | §1.4 |
| REV15 真机：面板毫秒时间戳未测 | P1 | §1.5 |
| REV15 真机：soulmate 日志 55% 占比 | P2 | §1.7 |
| REV15 其余未闭合（§1.7 诚实项、结果 §6 清单） | 按原清单续做 | §1.7、§6 |

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规）

本轮起草前已复核 `rev9-vs-original-comparison.md` §5 M-1、`rev9-deep-dive-2.md` 与 REV15 验收记录引用的原工程证据，对照结论如下：

- **M-1 聊天卡数据层（本次 §1.2 的对照）：** 原版机制是推荐卡会话在进会话数组前就被过滤/跳过插入，卡片视图永不创建，宿主重建也建不出来。原版证据：运行日志 `hooo:6548` `[Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`、`hooo:6549` `[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`、`hooo:6553` `[Purify] 跳过插入推荐会话（语音交友卡片）`（三词在两份日志里共 210 行）；注册表 `hooks_final.json` 登记 1 条 `BDSessionViewController setAllSessions:`（imp `0x13df80`，orig slot `0x2990a0`）。7.50.3 存在性：类 `BDSessionViewController` 存在（REV8 日志有 `delegate patched: BDSessionViewController`）；方法 `setAllSessions:` 是否存在**未探**（`BHProbeAll` :730 已埋存在性探测，存在性结果等完整日志）。**只取行为目标——“在 `setAllSessions:` 层过滤，让目标会话根本不进数组”；谓词不许照抄原版的 `sessionId==-1`**：服务消息与小蓝情报局是常驻官方账号会话（有真实时间戳“昨天”/“12-05”、副标题、头像），不是原版日志里的单张 `sessionId=-1` 推荐入口卡，也不是语音交友卡片——M-1 的现成证据不能直接套用；`sessionId==-1` 谓词本身也未证实（REV14/REV15 两轮取样未做）。**谓词必须由本轮 P-A 取样定（见 §1.2），取样前不许写任何过滤器。**
- **sweep / frame 改写无原版先例**（对照报告 §5 第 1 点已定性）：原版只在数据入口与赋值点拦截，没有任何 sweep、定时扫描、frame 改写的证据；`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，(a)/(b) 路的收高度 + 修正 contentOffset 按我们自己的机制写，不许声称“原版就是这么做的”。
- **三卡片门控 key（已修，保留对照）：** 原版对 `BDNearbySceneMatchingTableViewCell` 没有任何数据层门控（Hush 注册表只登记了它的 `cellHeight`，origImp 为 0、replacement 为 NULL，纯登记）。三卡片的门控 key 是我们自己的设计（sweep 藏行 + 高度归零两路都挂「身边」开关），REV15 已对齐（扫藏 :314、高度组位 :19/映射 :48-51/SwitchOn :94），本轮只验收、不重做。
- **M-4 两方法（已修，保留对照）：** Enhancer 注册表给 `p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 各登了一个独立 replacement（`0x6a82c` 与 `0x6a888`），各返 NO、各尾调 orig。REV14 已按此拆分，本轮只验收、不重做。

REV16 代码基线（`6591c7b`，本任务书起草分身实测，执行时先 grep 复核再改）：
- 11 个文件行数与 SHA-256 前 12（起草分身从 `raw.githubusercontent.com/TuTu10750/Ai-TuTu/6591c7b/projects/bluedhush/` 拉取并重算，与 REV15 验收记录一致）：`BHOverlay.m` 2429 行 `d72febe6c9a1`；`BHOverlay.h` 9 行 `06e0f203522b`；`BHRemove.m` 404 行 `f50d1ef78a03`；`BHRemove.h` 35 行 `89ff8f49cb8b`；`BHRemoveDelegatePatch.m` 848 行 `da8f8171ceee`（与 `d27c83a` 同 SHA，未改）；`BHRemoveSweep.m` 817 行 `daf98c89008c`；`BHRev14Soulmate.m` 200 行 `4e7e2d90b2bb`；`BHSettings.m` 48 行 `8bb8b8f60bc1`（未改）；`BHSettingsKeys.h` 21 行 `d80e8dec21db`（未改）；`Tweak.xm` 912 行 `6c55db03826c`（tag 注释 :810，现为 `074R15`）；`Makefile` 28 行 `4fab7bec536e`（未改，`BHRev14Soulmate.m` 在 FILES :20）。
- `BHRemoveSweep.m`：`BHR15CallerTag` 声明 :28、定义 :115（循环 `i=1..10`，:120 查 `containsString:@"BHSweepFixNearbyHeader"` 返回 `@"sweep"`）、调用点 :203（在 `BHSweepFixNearbyHeader` 内部）；`BHSweepFixNearbyHeader` :130（嵌套表滚动早返 :143、求和 :156-167、`ch` 取值 :168-170、`yProbed` 静态集合 :174-178、y109 探针日志 :182/:188/:197/:203、y 写回 :206-208、contentH 取顶栏可见子视图最大底边 :211-216、`contentH <= 1.0` 返回 :217、断点 ②③ :225-226、外层表滚动早返 :241、静默返回 :244（`|header − contentH| < 1`）、header 赋值 :245-247、contentOffset 修正 :251-259、日志 `nearby header fixed` :261-264）；sweep 触发：`UIApplicationDidBecomeActiveNotification` / `UIWindowDidBecomeKeyNotification` → `sweepNow`（:348/:354），`didAddSubview` 钩子 → `inspectSubtree` + `sweepThrottled`；`BHSweepGatingKey` :308（SceneMatching → `BHKeyNoNearbyAd` 在 :314）；`BHProbeShenzhenSource` :653（5 个候选 selector 在 :657，`BHProbeAll` 末尾调用 :772）；`BHProbeAdsModel` :677（7 字段：`is_ads` / `adms_type` / `adms_mark` / `aid` / `uid` / `can_close` / `sessionId`）；`BHProbeAll` :727（`setAllSessions:` 存在性探测 :730、`p_insertRecommendUserModelsIfNeeded` 复数 :732、单数 `p_insertRecommendUserModelIfNeeded` :733）；pj[] :775（11 项）、pk[] :798（10 项）。
- `BHRemove.m`：`BHGroupMask` 枚举 :15-19（`BHGroupNone` = 0、`BHGroupDatingBanner` = 1<<0、`BHGroupCarousel` = 1<<1、`BHGroupNearbyAd` = 1<<2、`BHGroupMineVip` = 1<<3）；`BHGroupForClass` :42 起（三卡片 → `BHGroupNearbyAd` :48-51；TopFix 三类 → `BHGroupDatingBanner` :52-56；会话卡一族 → `BHGroupDatingBanner` :57-61；**我的页 8 个服务 cell 类 → `BHGroupDatingBanner` :62-71**；蓝卡 → `BHGroupMineVip` :76-81，`return` 在 :81）；`BHGroupSwitchOn` :90（身边组分支 :94、蓝卡组分支 :95）；`gBHTargetRowsCount` :26；`markTarget` :249（日志 :268 `mark ip=%@ rows@mark=%ld mask=%lu`）；`purgeResidual` :285（日志 :307/:310）；`purgeIfDirty` :315（调用点 :336/:348）；`isTargetIndexPath` :372（全仓唯一调用点 `bh_table_heightRow` 内 `BHRemoveDelegatePatch.m:156`）；`isDelegatePatched` :392。
- `BHRemove.h`：`isTargetIndexPath` :26、`markTarget` :28、`isDelegatePatched` :31、`purgeResidual` :32。
- `BHRemoveDelegatePatch.m`：`BHStoreOrig` :61（调用点 5 处：:231/:245/:424/:614/:631）；`bh_table_heightRow` :150（`isTargetIndexPath` 调用 :156）；`gR12ReloadedSections` :680；`BHR12CallerTag` :708（循环 `i=1..11`，`i < 12`；查 `BHSweepRouteProbes` / `BHProbeMine` / `mine probe` → `probe`，查 `UICollectionView` / `layoutAttributes` / `reloadData` / `prepareLayout` / `layoutSubviews` → `layout`，其余 → `other`）；`gR12ScheduleOneShotReload` :722（skipped 日志 :727、caller :731、log :734、`[target reloadData]` :735）；`r12_numberOfItems` :740（重置 :751、caller 采样 :763、调度点 :766）；`r12_cellForItem` :777（hid 日志 :811）；安装 :844/:845；replacement 共 18 个（12 个 r12_ + 6 个 r14_ soulmate）；guard 声明共 25 个（DelegatePatch 19 个 + Soulmate 6 个）。
- `BHOverlay.m`：tag :13（`074R15-20261208`）；取证球宏 :15（=1）；毫秒时间戳 ivar :1201-1205（`_lastBallTapMs` :1201、`_lastPresentMs` :1202、`_panelJustOpened` :1205）；`dropCloseShouldSkip:` :1217 → `shouldDropClose:` :1221（日志 :1225）；`backgroundTapped` :921-922（防抖 `"background"` :922）；`ballTapped:` :932（防抖 `"category"`）；`ballDoBounceAndOpen` :1644-1645（防抖 `"ball"` :1645，`[self openPanel]` 立即执行 :1669）；`ballTouchUpInside` :1612（tap 日志 :1619-1620）；`present: begin` :1844、`present: ok` :1899、`closed: ok` :2004；`openGroupAtIndex` :942、半径 :976（`(n >= 7) ? 110.0 : 100.0`）；`dumpBallTapped:` :1520（日志 :1522）、`dumpViewHierarchy` :1571（`closeAll` 前置 :1574）；`logCandidates` 定义 :1731（调用 :1841，包在 `#if DEBUG` 里）。
- `BHRev14Soulmate.m`：6 个 getter 全 `static int`（UB :33/:45/:57、GS :71/:83/:95），flag 各独立（:32/:44/:56/:70/:82/:94）；`BHR15DefinesSelf` :108、`BHR15IntegerReturn` :120；探测 :135；安装 :160（`definesSelf` 检查 :175、类型编码检查 :181）。
- `BHSettingsKeys.h`（21 行）：`BHKeyNoNearbyAd` :7、`BHKeyNoMineVip` :17、`BHKeyNoMineService` :18、`BHKeyNoCallModule` :19、`BHKeyNoSessionCallCard` :20、`BHKeyNoChatHeart` :21。**新 key 加在 :21 之后（新 :22 起），先 `#define` 再引用，见 §1.2。**
- 全仓 grep `074R1[0-4]` 为 0 处；`triple` / `tap count` 为 0 处；`每 2 秒重试` 为 0 处；`cellForRowAtIndexPath:` 5 处、0 处真实调用（`BHRemove.m` :183 注释、`BHRemoveDelegatePatch.m` :118 注释、:123 日志串、:205 `@selector`、:225 比较）。
- **基线位移提醒（d27c83a → 6591c7b，REV15 结果文件 §1.x 抄错的行号，本轮一律按 6591c7b 写）**：`purgeIfDirty` :259 → :315；`markTarget` :236 → :249；`gBHTargetRowsCount` :22-23 → :26；`BHRemove.h` :35 → :32；`BHOverlay.m` present begin/ok/closed ok :1819-1820/:1873-1875/:1978-1980 → :1844/:1899/:2004；`BHRemove.m` cellForRow 注释 :170 → :183；蓝卡组位 :73-77 → :76-81。

### 0.4 回滚与升级基线

REV15 已验收为**条件交付**（0 致命、2 中危、5 低危，2026-12-08 18:52），**可以装机测试**，设备当前应为 REV15。REV15 三件套（deb `e72a583945da…` 76,180 B、dylib `f00800382f5c…` 261,648 B、plist `8c97ffce…` 76 B）已交付到 `~/workspace/your_files/`。**REV16 从 REV15 升级安装**，不许先回滚再装。**REV16 若闪退，回滚 REV15，不回滚 REV13/072**——理由：REV15 已证实 F0 通过（F-1 真机通过、窗口内 0 crash）且它是 REV16 的升级基线；REV13 太旧（无 soulmate 状态层、三卡片 key 未对齐、y109 探针未埋），回滚 REV13 等于丢掉一轮已证实的进展。**REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点（沿用 REV15 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | REV15 真机测试分析 `rev15-test-analysis.md`（293 行，2026-12-08 19:21） | §0 结论、§2 白块根因、§3 服务消息/小蓝情报局、§5 开关恢复、§6 我的页、§7 REV16 清单 | A（真机实测） | **本轮 §0 的核心证据锚点**；§1.1–§1.8 的全部真机输入 |
| 2 | REV15 验收记录 `rev15-verification-summary.md`（174 行，2026-12-08 18:52） | 0 致命、2 中危 M-1/M-2、5 低危 L-1~L-5、§5 行号复核表、REV16 修复清单 6 条 | A（代码实测） | §0.1、§1.1/§1.5/§1.6/§1.7、§4——**本轮任务书的全部代码侧缺陷输入** |
| 3 | REV15 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev15.md`（22,226 B，299 行；代码提交 `6591c7b`，构建提交 `4b8acf4`） | §1 逐条回应、§5 文件 SHA + 行号复核表、§6 安装指引 | B（行号约 7 处错、1 处表格范围不准；其余属实） | 只取属实部分；行号、计数一律不采信，以 §0.3 基线清单为准 |
| 4 | REV15 任务书 `task-074-datasource-remove-ads-rev15-taskbook.md`（317 行，110,594 B） | §0.3 基线清单、§1.1–§1.7、§3 铁律、§4 验收 | A（起草实测） | §2 保留项、§3 铁律继承；§0.3 的 `d27c83a` 行号已按 §0.3 末的位移表修正为 `6591c7b` |
| 5 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §5 M-1（`setAllSessions:` 过滤） | B（运行日志）+ D（注册表） | §1.2 的行为目标对照（只取“会话数组层过滤”这一件事，**不抄 `sessionId==-1` 谓词**） |
| 6 | REV15 真机证据（Arue 19:21 上传） | 日志 `BHOverlay-07c47a5c.log`（1,821 行，19:20:15–19:21:20，首行截断）；dump 192014/192017（身边页，各 1,812 行）、192048（我的页，343 行）、192051（聊天列表，773 行）、192104（官方账号页，146 行）、192107（聊天窗口，308 行）；截图 ×2 | A（真机实测） | §1.1 白块、§1.2 两官方账号、§1.3 我的页的全部 dump/日志行号引用 |
| 7 | 原工程 soulmate 证据 `HushAntiRecall.m:774–790` | 三个 getter 均为 `static int` | A（原工程源码） | F-1 已修的对照根源；本轮只验收回归，不重做 |
| 8 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.2 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表（REV15 真机，65 秒窗口，grep 实测，验收对照用）：日志总行数 1,821；`EXC` / `crash` / `SIGSEGV` 0 行；`reentrancy blocked` 0 行；`soulmate` / `1.7a` 行 994（GS 944 + UB 50，占 55%）；soulmate 非零 orig→0 共 246 次（`orig=1→0` 232 + `orig=2→0` 14）；`orig=1 -> 0` 全日志 277（soulmate 232 + M-4 29 + M-3 16）；`M-5 entry` hit=1→nil ×277；heart hit/hidden 对 47（@382,2.5 ×25 + @378,100 ×22）；`mark ip=` 18（身边 0/2 ×10 + 我的 1/0…9/0 ×8）；`M-3 entry` 24（cellForItem 8 + numberOfItems 16）；`M-3 reloadData` 16（触发 8 + 跳过 8）；`nearby header fixed` / `y109 probe` / `nearby breakpoint` / `1.7a probe|install` / `present: ok` 0 行；`dumpball: tapped -> dump` ×5；`switch off` / `restored` 0 行；`M-2 entry: vipCardHeight orig=147.4 -> 0.0` ×3；`M-4 entry: p_shouldShowCallModule orig=1 -> 0` ×29；REV15 代码侧：replacement 18 个、guard 声明 25 个、`BHStoreOrig` 调用点 5 处、`reloadData` 真实调用 1 处（:735）、`triple` / `tap count` 0 处。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排）

### 1.1 P0 白块根因修法（REV15 验收 M-1 + 真机白块根因；本轮核心）

- 病因（§0.1）：三卡片行藏了且高度回调返 0，但嵌套表 y=109 与 header 277pt 从未收回。根因链有三环：(a) `BHR15CallerTag`（`BHRemoveSweep.m:115`）只在 `BHSweepFixNearbyHeader` 内部 :203 被调用，第 1 帧必是函数本身，caller 恒为 `sweep`，`hostLayout` 分支死代码——(a)/(b) 判定树的主判据不可信；(b) `yProbed` 静态集合（:174-178）永不清，同一实例终身只记一次，宿主推回 109 时的第二次观测拿不到；(c) `BHSweepFixNearbyHeader`（:130）的收高度逻辑以宿主恢复后的 frame 为基准：`contentH` 从顶栏可见子视图最大底边算（:211-216），宿主把嵌套表恢复成 y=109/高 168 后 `contentH = 277` 恰好等于 header 现高，走 :244 `|header − contentH| < 1` 静默返回，不写日志也不改高度。另：窗口内 0 条 `nearby header fixed` 也可能是“没跑到”（嵌套/外层表滚动时 :143/:241 早返）而非“跑了但静默”，下一轮必须先区分这两种情况。断点 ①（SceneMatching 行 height 回调返回值与次数）REV15 诚实未做。
- 做法（按顺序，不许跳步）：
  1. **先区分“没跑到”还是“跑了但静默”**：在两个滚动早返分支（:143 嵌套表、:241 外层表）各加一行区分日志（如 `nearby sweep skipped (scrolling nested)` / `(scrolling outer)`，写清是哪个分支），再跑一轮真机：若早返日志出现，说明 sweep 在滚动时被挡住，修法要补“滚动结束后再跑一次”的触发（`scrollViewDidEndDecelerating` / `scrollViewDidEndDragging` 类回调——先探该类自己是否实现了对应方法，`definesSelf` 判定，继承方法不许钩）；若早返日志 0 行且 `nearby header fixed` 仍 0 行，说明跑到了但静默返回，走第 3 步。**不许不区分就动手改收高度逻辑。**
  2. **修 `BHR15CallerTag`（:115）**：不要在 `BHSweepFixNearbyHeader` 内部取调用栈（第 1 帧必是自己）。二选一，写明选了哪个与理由：(i) KVO 观测 `nested.frame`——给嵌套表实例挂一次 KVO（`observeValueForKeyPath:` 落点写清类 + 行号），frame 变化时记 old→new + backtrace（`[NSThread callStackSymbols]` 前 10 帧），宿主布局推回 109 的那次变化自带调用链；(ii) 在 sweep 入口记前后值 + backtrace——每次进 `BHSweepFixNearbyHeader` 先记“上次写 0、本次读 109”的前后值（存一个 per-instance 的上次 y 值），读到 109 时记一次带 backtrace 的观测。**不许保留“在 sweep 内部调 BHR15CallerTag”的写法。** `yProbed`（:174-178）改成每轮清掉（或按“上次 y 值”去重：只有 y 值变化时才记），保证 y 每次回 109 都记一次。约束清单 ①②③ 项（:182/:188/:197）保留不动。
  3. **修 `BHSweepFixNearbyHeader` 静默返回（:244）**：`contentH` 不能只从嵌套表**当前 frame**算。改成以**目标高度**为基准与 header 现高比：目标嵌套表高 = `ch`（:168-170，已按藏行后求和算出，hidden 行计 0），目标嵌套表 y = 0，目标顶栏底边 = `ch`（pills 在嵌套表内，见分析 §2.1）；`contentH` 取目标值（而不是 `CGRectGetMaxY(嵌套表现有 frame)`），再与 header 现高比——差值 ≥1pt 就赋值并记 `nearby header fixed` 的 before/after（header 现高、目标高、嵌套表 y 的 before/after 四个数全记）。**header 高度未变但 y=109 时仍要记日志并尝试约束级修正**：y≠0 时不许静默返回，记一行 `nearby y still 109 (header unchanged)` 并按第 4 步的 (a)/(b) 判定走。`contentH <= 1.0` 返回（:217）与 `fabs(hf.size.height - contentH) < 1.0` 的幂等逻辑保留（只改基准，不改容差）。
  4. **(a)/(b) 选择（REV15 §1.3 的判定树，用修好后的探针数据定）**：caller 全是 `hostLayout` 且 `nested.constraints` 里有 top/height 约束 → (a) 约束级修法（停用或修正该约束，写清约束的类 + 属性 + 值）；caller 是 `hostLayout` 但无相关约束、`translatesMask=1` → (b) 布局回调重断言（钩子落点先核该类自己是否实现了 `layoutSubviews`——`definesSelf` 判定，继承方法不许钩，写清钩的方法 + 类 + 行号）；caller 是 `sweep`（修好后的探针仍报 sweep）→ y 归零本身没生效，问题不在约束层，先修 y 写回（:206-208）再议。**不许两个都做、不许不核对就选；选完的判据与数据写进结果文件。**
  5. **补断点 ①**：在 `bh_table_heightRow`（`BHRemoveDelegatePatch.m:150`）里给 SceneMatching 行加返回值 + 次数计数日志（只计数、不取 cell——REV10 闪退的根因，height 回调里调 `cellForRowAtIndexPath:` 仍禁）：每刷新一次记一次（返回值、次数、该行是否在 `gBHTargetRows` 缓存里——`markTarget` `BHRemove.m:249` 是唯一入口）。断点 ②③ 已有（:225-226、`isDelegatePatched` `BHRemove.m:392`），本轮只补 ①，不重做 ②③。
- 禁止：保留“在 sweep 内部调 `BHR15CallerTag`”的写法；只改 frame 赋值（或只收紧容差）就声称修好；把 sweep 日志的 `nested.frame` 值当作修好的证据；在布局回调里改 frame 形成“布局→改 frame→再布局”循环；钩继承来的 `layoutSubviews`；动 `BHSweepFixNearbyHeader` 的 y 归零逻辑（:206-208，保留为每轮 sweep 的校验兜底）；不区分“没跑到”与“跑了但静默”就改收高度逻辑。
- 验收（一票否决，见 §4.1）：连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全是 0、header 高 67、首行完整可见；`nearby header fixed` 日志补 before/after（header 现高、目标高、嵌套表 y 的 before/after）；`nearby y still 109` 行 0 次（或出现后 1 秒内回 0）；每次刷新后 SceneMatching 行 height 回调返 0 的次数 ≥1（断点 ① 日志为证）；约束调查四项结果 + (a)/(b) 选择依据写进结果文件。

### 1.2 P0 服务消息 + 小蓝情报局（新目标；先探测后去除）

- 病因（§0.1）：Arue 19:21 新需求。两者都是普通 `BDSessionCell`，无专属 cell 类；sessionId/模型类型 dump 里没有，身份靠行序 + 徽标结构双重对照定位（服务消息 = 聊天列表第 5 行，dump 192051 L306，内容 y=335；小蓝情报局 = 第 8 行，dump L162，内容 y=560，V 徽标 `UIImageView @169.7,18.7 hidden=0`）。192104 那个官方账号页（`BDOfficialAccountSingleImgCell` ×3）具体是谁的未证实。第 12 行隐藏 cell（y=860，L546）身份不明。
- 做法（先探测、再定谓词、最后写过滤器；顺序不许乱）：
  1. **先确认探测跑没跑**：`BHProbeAll`（`BHRemoveSweep.m:727`）在 65 秒窗口内 0 行——窗口首行截断，0 行不等于没跑过。**本轮先以完整日志（从启动开始、首行不截断）为准**，核对 `BHProbeAll` 是否跑过、`setAllSessions:` 存在性探测（:730）的结果是什么；若完整日志里仍无 `BHProbeAll` 行，先修探测触发（触发点见 `BHProbeAll` 调用方 :385，行号执行时 grep 复核）再做取样。**窗口内 0 行先写“窗口内 0 行，未证实”，不许写“没跑过”或“不存在”。**
  2. **P-A 取样（M-1 同款行为目标的取样，不许先写过滤器）**：给 `BDSessionViewController setAllSessions:` 装入口日志 + 原样透传 orig + backtrace（`[NSThread callStackSymbols]` 前 10 帧），复现进聊天列表页，导出会话数组逐项记：sessionId、名字、类型/官方标识、`is_ads`（字段名以取样时实际读到的为准，不许编）；连续采 10 次以上，定位服务消息与小蓝情报局两项的字段值；同时记 backtrace（谁调 `setAllSessions:`、谁插推荐会话），并核对 `p_insertRecommendUserModelsIfNeeded` 复数形式（:732）与单数形式（:733）的存在性（`BHProbeSel` 结果写进结果文件）。取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件。**谓词未证实前不许写 M-1 过滤器**（REV14/REV15 两轮的同一禁令）。
  3. **P-H KVC 取值**：`BHProbeAdsModel`（`BHRemoveSweep.m:677`，7 字段：`is_ads` / `adms_type` / `adms_mark` / `aid` / `uid` / `can_close` / `sessionId`）已接线——本轮跑真机采两 cell 模型的逐字段值（存在性 + 采样到的值 + 采样次数）；模型指针按 P-H 原设计取（`setDelegate:` 命中聊天列表容器时登记可见 cell 的 model，见 :677-680 注释）；取不到就写取不到的原因与下一步，不许编字段值。
  4. **192104 定主 + 第 12 行隐藏 cell 定性**：下次测试点进服务消息与小蓝情报局各导一份 dump（标题文本靠截图确认，dump 看类），确认 192104 那个官方账号页到底是谁的；第 12 行隐藏 cell（y=860）同 P-A 取样里找（是否在数组里、sessionId 多少、是不是第三个官方账号）。
  5. **取样定谓词后走 `setAllSessions:` 层过滤**：谓词由第 2/3 步的取样数据定（写清谓词的字段 + 值 + 样本数 + 反例检查：正常用户会话行不满足该谓词）；在 `setAllSessions:` 替换里过滤掉谓词命中的会话（原样透传 orig，只剔除命中项，记一行过滤日志：过滤 N 项、保留 M 项）；开关关时原样返回 orig 数组（不过滤）。**不许写 `sessionId==-1` 或任何未取样的谓词**（见 §3 新增铁律）；**不许照抄原版 M-1 的替换函数体**，只取“会话数组层过滤”这一行为目标，按我们自己的运行时补丁机制重写。视图层藏 cell 只作止血带（REV13 教训：藏而不去留白块），且止血带的门控 key 必须与过滤器的 key 相同（§3 两路同 key 铁律）。
  6. **新增独立开关 key**：先在 `BHSettingsKeys.h` 加 `#define`（新 :22 起，见 §0.3），再在代码里引用。key 名由取样结果定：若两官方账号同属一类官方账号模型，给一个合 key（如 `BHKeyNoOfficialAcct` / `BHSwitch_no_official_acct`）；若字段不同，各给一个（如 `BHKeyNoServiceMsg` / `BHKeyNoOfficialAcct`）。**不要复用 `BHKeyNoDatingBanner` / `BHKeyNoSessionCallCard`**（REV13/REV14 的错 key 教训）。面板去广组里加对应开关（12 球变 13/14 球，半径公式 `(n >= 7) ? 110.0 : 100.0` 在 `BHOverlay.m:976`，加球后实测有无重叠，有重叠才调半径/角度，不许凭猜改布局算法）。
- 禁止：取样前写过滤器；写 `sessionId==-1` 或任何未取样的谓词；照抄原版 M-1 的替换函数体；复用 `no_dating_banner` / `no_session_call_card` 的 key；把视图层藏 cell 当成去除写进结果文件；编类名、编字段名（`setAllSessions:` / `p_insertRecommendUserModelsIfNeeded` / `GJIMChatSessionModel` 之外，字段名一律以取样结果为准）。
- 验收（一票否决，见 §4.2）：两会话在聊天列表 dump 里**不存在**（不是 hidden）；关开关重进聊天列表，两会话恢复；192104 那个官方账号页同步验证（点进恢复后的账号，页面正常打开）；谓词的字段 + 值 + 样本数 + 反例检查写进结果文件；`setAllSessions:` 过滤日志（过滤 N 项、保留 M 项）写进结果文件。

### 1.3 P1 我的页收尾（REV15 真机机制缺口；先加日志区分再修）

- 病因（§0.1）：`numberOfItems` 返 0（8 个 section，`orig=1 -> 0` ×16）+ `reloadData` 各触发一次（8 触发 + 8 跳过），但 4 秒后的 dump 里 8 个服务 cell + 蓝卡仍在层级里 `hidden=1`。`cellForItem` 日志：5 个 0.0 高、3 个仍有高度（wallet 100、other 89、live 138）。`numberOfItems` 调用方分类全是 `other`（`BHR12CallerTag` :708 的分类未达到 layout|probe 预期）。dump 里有 2 个 UICollectionView，服务 cell 是第一个（L12）的直接子视图。机制缺口未证实，三种可能：(a) dump 的 collection 与 probe 的不是同一实例；(b) reload 后宿主又重建并重新建了 cell；(c) reload 未实际生效。
- 做法（先加日志区分三个假设，再按证据修；**不许凭空选一个**）：
  1. **加区分日志（不改行为，只加日志）**：(a) 实例指针——在 mine collection 登记回调（`mine collection registered` 行）与 `gR12ScheduleOneShotReload`（:722）里都记 collection 实例指针（`%p`），核对 reload 的是不是 dump 里那个 collection（dump 里 2 个 UICollectionView，各记指针）；(b) 重建检测——在 `r12_cellForItem`（:777）的 hid 日志（:811）里加时间戳 + indexPath，核对 reload 之后是否又有同 indexPath 的 cellForItem 命中（有 = 宿主重建）；(c) 生效检测——reload 后 1 秒、5 秒各记一次 `numberOfItems` 返回值 + `visibleCells` 数量（仍返 0 且 visibleCells 为 0 = 生效；返 1 或 visibleCells 非 0 = 未生效）。三组日志的结果写进结果文件，写明三个假设各证实/证伪。
  2. **按证据修**：(a) 证实（实例不同）→ 把 reload 的目标改成 dump 里那个 collection 实例（登记时两个实例都记，reload 时两个都触发，或只触发 dump 里那个，写明选了哪个与理由）；(b) 证实（宿主重建）→ 在重建路径上补拦截（`cellForItem` 命中即藏 + 高度 0 已有，查重建后 `numberOfItems` 是否仍返 0，若重建后宿主绕过了我们的 `numberOfItems`，写明绕过点再定修法）；(c) 证实（reload 未生效）→ 查 `reloadData` 的调用方与调用时机（`BHR12CallerTag` :708 的 `other` 分类要展开：栈前 11 帧里既无 probe 符号也无 UICollectionView/layout 符号——把前 11 帧的符号原样记下来，写清 `other` 到底是谁）。
  3. **wallet/other/live 三 cell 高度**：查它们在 `cellForItem` 时仍有高度（100/89/138）的原因——是 `sizeForItem`（:822）对这三类返了宿主尺寸，还是它们的尺寸根本不走 `sizeForItem`（走 flow layout 的 `itemSize` 或 estimatedSize）。**不许把目标项改成返 `CGSizeZero`**（铁律）；0 高靠 `numberOfItems` 返 0 + reload（M-3 原设计），查清尺寸来源后写进结果文件。
- 禁止：凭空选一个假设写进结论；不加区分日志就动手改 reload 逻辑；把目标项改成返 `CGSizeZero`；在 height/cell 回调里调 `cellForRowAtIndexPath:`（REV10 闪退的根因）。
- 验收（一票否决，见 §4.5）：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代——REV15 §4.5 的同一要求，本轮必须做）。

### 1.4 P1 开关恢复全测（REV15 §4.3 未测；先修「我的服务」错 key 再测）

- 病因（§0.1）：窗口内无 `switch off` / `restored` 行，REV15 §4.3 全项未测。另有一个 latent keying 问题：我的页 8 个服务 cell 类在 `BHGroupForClass`（`BHRemove.m:62-71`）里挂的是 `BHGroupDatingBanner`（mask=1），即它们的高度/藏行门控走「横幅」key（`BHKeyNoDatingBanner`），**不是**「我的服务」key（`BHKeyNoMineService`）；只有蓝卡单独挂 `BHGroupMineVip`（:76-81，mask=8）。
- 做法：
  1. **先修 key 映射，再测恢复**：`BHGroupMask`（:15-19）新增组位（下一位 `1<<4`，如 `BHGroupMineService`，注释写明门控 key 是 `BHKeyNoMineService`）；`BHGroupForClass` 里 8 个服务 cell 类（:62-71）从 `BHGroupDatingBanner` 改映到新组位；`BHGroupSwitchOn`（:90）加新组位的分支，查 `BHSwitchEnabled(BHKeyNoMineService)`。**sweep 藏行路径也要对齐**：grep `BHSweepGatingKey`（:308）与 `BHSweepClass` 里这 8 个类的门控 key，改成同一个 `BHKeyNoMineService`（两路同 key 铁律；若 sweep 侧本来就走 `BHKeyNoMineService`，写明“sweep 侧已对，无需改”并贴 grep 证据）。改完 grep 确认：8 个服务 cell 类在高度路径、扫藏路径、数据层 `numberOfItems` 三路的 key 都是 `BHKeyNoMineService`。
  2. **开关恢复逐项重进验证**（全开测完再做，逐项写进结果文件）：关「爱心」重进聊天窗口（两处心形 @378,100 与 @382,2.5 + 键盘心形按钮 @301.5,59 都恢复）；关「身边」重进身边页（三卡片恢复，扫藏恢复 + 高度恢复，两路都恢复）；关「会话卡」不影响三卡片（三卡片仍藏）；关「横幅」不影响三卡片（三卡片仍藏）且不影响爱心（横幅关、爱心开时，两处心形仍藏）；关「通话」看 M-4 嵌套调用恢复 orig（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页（`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt）；**关「我的服务」重进我的页（8 个服务 cell 恢复——本轮特别单测，第 1 步修完 key 映射后再测）**；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- 禁止：不修 key 映射就测「我的服务」恢复（测了也测不出真恢复）；只改高度路径不改扫藏路径（或反过来）；把 8 个服务 cell 挂到「横幅」key 上当作修好（换一个错 key 不算修）。
- 验收（一票否决，见 §4.3）：上述 8 项逐项通过，开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据写进结果文件。

### 1.5 P1 面板（REV15 §4.4 未测；只做真机测量，不改代码）

- 病因（§0.1）：REV15 §4.4 全项未测——窗口内无 `present` / `close` / `ballTapped` 日志（Arue 本轮没点主球）。代码侧已修（防抖三入口 + bounce 并行），本轮只做真机测量，**不改面板代码**。
- 做法：点球 4 次取毫秒时间戳（tap 日志 `BHOverlay.m:1619-1620`、present begin :1844、present ok :1899、closed ok :2004），每组只点一下、等 3 秒，记 `tap->open` / `begin->ok` / `tap->ok` 各 4 次；单点不闪关（只点一下、等 3 秒，面板稳定打开不闪关）；连点 3 次不闪关（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；去广 12 球逐个点名截图（「我的服务」在列；若 §1.2 新开关已进面板，球数按实际写，逐个点名）。`close: debounced` 日志行存在（防抖真实触发过至少 1 次，或写明“复现中无重复关闭动作触发防抖”并给出复现过程）。
- 禁止：没测就改面板代码；凭猜改面板延迟（毫秒时间戳对比必须有）；动 watchdog、拖动手势、分类球、动效。
- 验收（一票否决，见 §4.4）：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。

### 1.6 P1 残留行（REV15 验收 M-2 死代码 + 身边 3 隐藏用户行 + 聊天列表第 12 行隐藏 cell）

- 病因（§0.1）：`purgeResidual`（`BHRemove.m:285`，日志 :307/:310）有函数、零调用点；身边页 dump 里 3 个隐藏主表行（`BDNearbyListTableViewCell`，y=557/837/917，`hidden=1`，类与用户行相同，不在任何 sweep 目标表里，窗口内无 mark 行，身份不明）；聊天列表第 12 行隐藏 cell（y=860，dump 192051 L546，`BDAnimatedImageView @169.7,19.0 hidden=0`，身份不明）。
- 做法：
  1. **`purgeResidual` 接线**：在 sweep 的 `walk`（`BHRemoveSweep.m`，`+walk:depth:`，`BHSweepFixNearbyHeader` 调用点 :515 附近）里，遇到 `UITableView` / `UICollectionView` 容器时调一次 `+[BHRemove purgeResidual:]`（声明 `BHRemove.h:32`）；或在 `markTarget`（`BHRemove.m:249`）同批调用，写明选了哪个落点与理由。跑通后按 REV15 §1.6 验收：残留行在缓存里 0 条（日志记 purge 次数：`purge residual total=… remain=…` :310）。
  2. **三行 + 一 cell 定性**：身边 3 个隐藏用户行与聊天列表第 12 行隐藏 cell，用 P-H 取样定性（`BHProbeAdsModel` :677，7 字段逐项记 `is_ads` / `sessionId` + 采样次数）；若是残留行（indexPath 已不在当前数据里），`purgeResidual` 剔除后 dump 里不再出现；若是宿主自藏的当前布局行，写明“宿主自藏，插件不动”并给出模型证据（P-H 取值）；**身份确认前不许扩大隐藏范围**（§3 铁律）。
- 禁止：`purgeResidual` 接了线却不跑（调用点写了但触发条件永远不满足，等于还是死代码）；只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）。
- 验收：`purgeResidual` 调用日志出现（purge 次数 > 0 或写明“本轮无残留行可 purge”并给出缓存为空的证据）；3 行 + 1 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）。

### 1.7 P2 日志节流（soulmate getter 入口日志 55% 占比；只改日志量，不改功能）

- 病因（§0.1）：soulmate getter 入口日志 994 行，占日志 1,821 行的 55%，GS enable 约 11 次/秒。真机日志没法看。功能无影响，只改日志量。
- 做法：6 个 soulmate getter（`BHRev14Soulmate.m` :33/:45/:57/:71/:83/:95）的入口日志改成只记首 N 次（如首 20 次）或采样记（如每 100 次记 1 次），二选一，写明选了哪个与 N 值；首 N 次之后不再记入口行，但**开关关恢复、类型校验跳过、安装日志照常记**（诊断用的关键行不许节流）。节流只改日志调用，不改 getter 的返回值、orig 调用、重入守卫、安装逻辑。
- 禁止：节流时动功能逻辑（返回值、orig、守卫、安装任一处都不许动）；把诊断关键行（开关关恢复、类型校验跳过、安装）也节流掉；改完不写 N 值与采样规则。
- 验收（P2，非一票否决）：soulmate 入口日志占比降到 10% 以下（或写明节流规则与实测占比）；功能回归：进「奔波尔灞_」聊天 3 次不闪退、非零 orig 仍被压成 0（日志里 `orig=1 -> 0` 行仍出现，节流后的首 N 次内可查）。

### 1.8 P1 深圳入口数据层去除（等 `BHProbeShenzhenSource` 的 5 个候选 selector 存在性结果）

- 病因（§0.1）：深圳入口仍是 hidden 不是去除（dump 192014 L1746，第二个 `BDNewNavigationTitleView` @69.0 `hidden=1`）。探测 `BHProbeShenzhenSource`（`BHRemoveSweep.m:653`，5 个候选 selector 在 :657：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，`BHProbeAll` 末尾调用 :772）在 65 秒窗口内 0 行——先确认探测跑没跑，再做数据层去除。
- 做法：
  1. **先确认探测跑没跑**：以完整日志（从启动开始、首行不截断）为准，核对 `§1.6 probe BDNewNavigationView -…: exists/absent` 5 行是否出现；若完整日志里仍无这 5 行，先查 `BHProbeAll`（:727）的触发（调用方 :385，行号执行时 grep 复核）与 `BHProbeShenzhenSource` 的调用（:772）是否真的走了，再做去除。**窗口内 0 行先写“窗口内 0 行，未证实”，不许写“探测没跑”或“方法不存在”。**
  2. **存在则数据层去掉该项**：5 个候选里存在的方法，核对方法性质（实例/类方法、`definesSelf`）后写替换（数据层去掉该标题项，sweep 的藏 `BHRemoveSweep.m:342/:444`、`isNearbyNavTitle` :376/:381 保留作兜底）；不存在写“不存在，不做”并继续 `hidden=1` 兜底。方法名不编，跑通了再写替换。
- 禁止：探测结果没出来就写替换；把 `hidden=1` 当去除写进结果文件；编方法名。
- 验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

## §2 保留 REV15 已做对的部分

REV15 验收属实的部分全部保留（只改 §1 写明的部分，其余不动；行号已按 `6591c7b` 重 grep）：

- F-1 soulmate 状态层：6 个 getter 全 `static int`（`BHRev14Soulmate.m` :33/:45/:57/:71/:83/:95），orig 以 `int (*)(id, SEL)` 调；安装循环真调 `definesSelf`（:175）+ 类型编码校验（:181），不通过记日志跳过；探测 :135（7 行）；真机通过（窗口内 0 crash、非零 orig 压 0 共 246 次、Arue 肉眼确认爱心去除）。**本轮只做 F-1 回归验收（§4.0），不重做状态层。**
- M-1 三卡片两路 key 对齐：扫藏 `BHSweepGatingKey` :314、高度组位 `BHRemove.m:19` / 映射 :48-51 / SwitchOn :94，两路 key 都是 `BHKeyNoNearbyAd`；真机 mark 行 `mask=4` 证明高度路径生效。本轮只验收、不重做。
- M-3 reloadData 断桥：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:766`，全仓唯一调度点）；`gR12ScheduleOneShotReload` :722（skipped 日志 :727、caller :731、log :734、`[target reloadData]` :735）；武装条件 `gR12ReloadedSections` :680 + 数量变化重置 :751；`BHR12CallerTag` :708 真读 `callStackSymbols` 前 11 帧；`numberOfItems` 回调内无同步 `reloadData`；`r12_cellForItem`（:777）里旧调度点已删。**本轮不重做代码，只做真机验收（见 §1.3 与 §4.5）。**
- M-4 双装同守卫拆分：两 replacement 各有独立 guard（`gIn_r12CallDisplay` :547、`gIn_r12CallShow` :559）与 `@finally`（:557/:569）；安装只剩 :653/:654 各一处；`BHStoreOrig` 仍 5 处（:231/:245/:424/:614/:631），:61 NULL 不占槽逻辑正确。
- 三击仲裁与三击取证已删干净：`triple` / `tap count` 全仓 0 处；`ballTouchUpInside`（`BHOverlay.m:1612`）单击直通 `ballDoBounceAndOpen`（:1644）。
- present 提速：`logCandidates` 包在 `#if DEBUG` 里（定义 :1731、调用 :1841），release 不跑；+0.3s recheck 与 +0.5s log 两次 dispatch 合并为一次（:1902，只留 recheck）。
- 毫秒时间戳已就位：ivar :1201-1205；tap 日志 :1619-1620、present begin :1844、present ok :1899、close :2004。
- 12 球：去广 items :570-585（12 项）；`openGroupAtIndex` :942、for 循环 :976，无截断；半径 :976（`(n >= 7) ? 110.0 : 100.0`）。**§1.2 新开关进面板后球数按实际写，逐个点名。**
- 取证球：宏 `BH_ENABLE_DUMP_BALL` :15（=1），全部代码包在宏里；创建 :1431-1436、手势 :1510/:1513、tap :1520、pan :1526、位置 key :1516-1517（与主球分开）；dump 文件名复用 `viewDumpPath` :1524；frame 日志 :1348。
- M-1 爱心开关接管 (b) 路径：门控 :50、日志 :64（key 同源）；`BHSweepGatingKey` :308-314 按类分 key；inspectSubtree 恢复分支 :398 起；walk 分 key 块 :495-515；键盘心 :320 走爱心 key。
- M-2 面板计数纠正：`BHOverlay.m:577` 与 :976 注释已改为 12 项；`9 项` / `9 个开关` 全仓 0 处。
- P-J 旧探测行已删：:767-768 现为注释；pj[] :775（11 项）、pk[] :798（10 项）。
- Sweep 旧注释已改写；“每 2 秒重试”全仓 0 处。
- 身边页高度求和恒算 + contentOffset 修正：`BHSweepFixNearbyHeader` :130（求和 :156-167、contentOffset :251-259、before 值 :147-150、日志 :261-264）。
- 干净检出可编 + 二进制一致：REV15 干净检出 0 error（`/root/clean15`，18:41:57，结果文件称；验收未独立复现，见 §0.1 L-4）；父侧二进制核查全过（见 §0.0）。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证已拿掉**（主球三击仲裁与三击取证全部删除，取证只走副球）。
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13/REV14/REV15 全部禁令 + 本轮新增 5 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13/REV14/REV15 四轮前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。**引用验收记录的行号先复核一遍再引用**（验收记录的行号仍可能随文件改动位移，不许盲抄）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV15 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边装饰性 PAG 不在心形谓词内，心形只认位置 + 父链谓词（`R12PagHeartDidChangeSuperview`，位置容差 @378,100 ±6、@382,2.5 ±4 + super 链过滤）。
- **禁在身份确认前扩大隐藏范围**：身边 3 个隐藏用户行 + 聊天列表第 12 行隐藏 cell 先记模型再决定（§1.6），确认前不许加新隐藏目标。
- **禁动 072 与面板结构**：watchdog、悬浮球、分类球、动效一律不动；**本轮例外：§1.5 只做真机测量（不改面板代码）、§1.2 新开关进面板（只加开关，不改布局算法本身，除非实测重叠才调半径/角度）**。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。**`BHStoreOrig` 已存在不覆盖 + NULL 不占槽**（F-2 的教训 + REV14 §1.10 的潜伏修法：槽里已有值时不许覆盖，记一行日志说明跳过覆盖；imp 为 NULL 时不占槽，允许后来的真 orig 写入）。
- **新 key 必须先有 `#define` 再引用**（F-1 的教训）：任何新开关 key，先在 `BHSettingsKeys.h` 加 `#define`，再在代码里引用；引用了未定义的宏即不可交付。
- **开关关必须调 orig 恢复**（F-3 的教训）：任何 replacement 的关开关分支必须调 orig 原样返回，不许直接返 0.0 / nil / 默认值冒充恢复；orig 为 NULL 时返默认值并记一行日志说明 orig 缺失。
- **推送源码树必须从干净检出可编译，二进制字符串必须与源码一致**（F-1 的教训）：编译前 `git clone` 新目录，不用本地改过的树；编出的 dylib 里 `strings` 必须能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清，不许再写“d27c83a（代码）+ 构建产物提交”同款含糊话。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R15` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R16 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.7 只采数据；证实后的轮次再写。**本轮 §1.2 的过滤器只在 P-A 取样定谓词后写，取样前不许写。**
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。
- **不许谎报已删 / 已下线**：声称删掉的代码必须全仓 grep 为 0 处；声称下线的 timer 必须全仓 grep 无创建点；声称改掉的注释必须与代码一致；**声称改掉的日志 key 必须与实际门控的 key 是同一个**（M-1 的教训）。
- **不许凭猜改面板延迟**（§1.6 的教训）：没上毫秒时间戳（ball tap / present / verify / close 四处）就动手改，视为没做；改完必须有改前改后的毫秒时间戳对比。
- **新 replacement 写之前先核类型编码**（F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名；**安装前查 `definesSelf`**（L-5 的教训）：继承来的方法只探不钩。
- **两条藏匿路径必须用同一个开关 key**（M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展：我的页服务 cell 的 sweep 藏行、高度归零、数据层 `numberOfItems` 三路 key 必须相同（见 §1.4）。**
- **防抖必须覆盖全部关闭入口**（M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致。
- **y=109 不许只改 frame 就声称修好**（M-2 的教训）：必须先核对约束来源，给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。
- **本轮新增：服务消息/小蓝情报局的过滤谓词必须由 P-A 取样定，不许写 `sessionId==-1` 或任何未取样的谓词**（§1.2 的教训）：取样前写过滤器即不可交付；谓词的字段 + 值 + 样本数 + 反例检查必须写进结果文件；原版 M-1 的 `sessionId==-1` 只作对照，不作谓词。
- **本轮新增：新开关 key 先 `#define` 再引用，错 key 复用即不可交付**（REV13/REV14 的教训）：§1.2 的官方账号 key 与 §1.4 的「我的服务」key 映射，执行时先 grep 现有 key 表再动手；把目标挂到「横幅」/「会话卡」key 上当作修好，视为没修。
- **本轮新增：白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（REV13/REV15 两轮的教训）：嵌套表 y、header 高度、首行完整，一律以 dump 为准；日志的 `nested.frame` y 值、contentOffset 修正值只作辅助，不许单独作为“修好”的证据；窗口内 0 行先写“窗口内 0 行，未证实”，不许外推为“没跑过”或“不存在”。
- **本轮新增：我的页机制缺口先加日志区分三个假设再修，不许凭空选**（§1.3 的教训）：(a) 实例不同 / (b) 宿主重建 / (c) reload 未生效，三个假设的证实/证伪必须写进结果文件；只修其中一个而不写另外两个的判定结果，视为没做。
- **本轮新增：soulmate 日志节流不许动功能逻辑**（§1.7 的教训）：节流只改日志调用；getter 返回值、orig 调用、重入守卫、安装逻辑任一处动了，视为功能回归，必须重做 F-1 回归验收。

## §4 验收（设备验收标准，全部可量化；一票否决项不过即不可交付）

- **4.0 启动不崩、F0（一票否决，本轮第一条）**：从 REV15 升级安装 REV16，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R16-20261208)`；**`reentrancy blocked` 按守卫拆分统计——M-4 嵌套误拦归零**（`reentrancy blocked M-4` 全仓 0 行；若仍有，逐条写清是哪个方法、在什么调用链下被拦）；其余守卫的 blocked 各写清是哪种（真递归还是误拦）；**F-1 回归：进「奔波尔灞_」聊天（有真实灵魂伴侣）连续进出 3 次不闪退**（REV15 真机通过的场景，本轮必须回归）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- **4.1 身边页白块（一票否决，本轮核心）**：连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全是 0、header 高 67、首行完整可见（视频 0.5 秒同款裁剪不再出现；日志补 `table.contentOffset` 修正前后的值）；`nearby header fixed` 日志补 before/after（header 现高、目标高、嵌套表 y 的 before/after 四个数）；`nearby y still 109` 行 0 次（或出现后 1 秒内回 0）；每次刷新后 SceneMatching 行 height 回调返 0 的次数 ≥1（断点 ① 日志为证）；`row off by switch` 开关全开时 0 次；`nested.contentSize` 藏行后 ≤67+1pt；约束调查四项结果 + (a)/(b) 选择依据写进结果文件。**验收以 dump 为准，日志 y=0 不算。**
- **4.2 服务消息 + 小蓝情报局（一票否决，本轮新目标）**：两会话在聊天列表 dump 里**不存在**（不是 hidden）；关开关重进聊天列表，两会话恢复；192104 那个官方账号页同步验证（点进恢复后的账号，页面正常打开）；谓词的字段 + 值 + 样本数 + 反例检查写进结果文件；`setAllSessions:` 过滤日志（过滤 N 项、保留 M 项）写进结果文件；P-A 取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件。
- **4.3 开关关恢复（一票否决）**：**关爱心重进聊天窗口，两处心形恢复**（@378,100 与 @382,2.5 都恢复；键盘心形按钮 @301.5,59 也恢复）；**关横幅不影响爱心**（横幅关、爱心开时，两处心形仍藏）；**关「身边」重进身边页，三卡片恢复**（扫藏恢复 + 高度恢复，两路都恢复）；**关「会话卡」不影响三卡片**（三卡片仍藏）；**关「横幅」不影响三卡片**（三卡片仍藏）；**关通话 M-4 嵌套调用恢复 orig**（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页，`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt；**关「我的服务」重进我的页，8 个服务 cell 恢复**（§1.4 修完 key 映射后单测）；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- **4.4 面板（一票否决）**：**点球到 present ≤0.5 秒、ring ≤1 秒**（毫秒时间戳实测，4 次点按全过，改前改后对比写进结果文件）；**单次点按只开一次**（只点一下、等 3 秒，面板稳定打开不闪关）；**连点 3 次不闪关**（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；**去广球逐个点名**（截图或 dump 里逐个点名，「我的服务」在列；§1.2 新开关进面板后按实际球数写）；`close: debounced` 日志行存在（或写明复现中无重复关闭动作触发防抖并给出复现过程）。
- **4.5 数据层标尺（我的页，一票否决）**：`+vipCardHeight` 实现后实测为 0（入口日志采的返回值，基线 147.4）；mine probe 的 section 计数里目标 section 变为 0；**reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡不存在**（不是 hidden）；**我的页划到底实测无白空**（Arue 滑到底并截图/录屏，静态 dump 不能代）；**我的页 service 区 cell 尺寸正常（非 1×1pt，dump 或日志实测尺寸写进结果文件）**；mine probe 9/9 `via=registered` 保持，不再 `gave up after 30s`；蓝卡从进页到被删的间隔 ≤ 5 秒；**M-3 reloadData 真机验证**：进我的页 3 次，每次 reloadData 触发次数 + 触发原因（调用方是 numberOfItems 路、cellForItem 路还是 probe 路，backtrace 区分）写进日志；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；header 258 是谁给的写清（`mine header shrunk` 日志 0 次的前提下，`vipCardHeight=0` 与 sweep 各贡献了多少）。
- **4.6 干净检出可编 + 源码/二进制一致（一票否决）**：推送的源码树从干净检出（`git clone` 新目录）0 error 编过；编出的 dylib 里 `strings` 能查到全部 key（5 个旧 key `BHSwitch_no_mine_vip` / `no_mine_service` / `no_call_module` / `no_session_call_card` / `no_chat_heart` 各 ≥1 处 + §1.2 新 key 各 ≥1 处）；构建输入 tar 的 SHA 与推送提交的树 SHA 一致（构建时间与提交时间的先后关系写清）；提交口径按 §0.0 写清（6591c7b 含构建产物、工作树产物与 TanTa 归档干净产物的 SHA 各写清）；`BHSettingsKeys.h` 行数与 `#define` 个数写清（新 key 在列）；**树 SHA 的断言要么写清计算口径（目录、tree 条目、排序、命令），要么删掉**。
- **4.7 行号全部 grep 实测（一票否决）**：结果文件每条代码位置写文件 + 真实行号，父侧逐项 grep 核对；**禁止“区”字样**；replacement 个数按实数写（6591c7b 是 18 个，本轮新增/删除后重算，逐个列出）；guard 声明个数按实数写（6591c7b 是 25 个，逐个列出）；`9 项` / `9 个开关` 全仓 0 处；`074R15` 全仓 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 M-3 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处（出现 5 处：注释/日志串/`@selector`/比较，逐个列出）。
- **4.8 日志节流（P2，非一票否决）**：soulmate 入口日志占比降到 10% 以下（或写明节流规则与实测占比）；节流后功能回归：进「奔波尔灞_」聊天 3 次不闪退、非零 orig 仍被压成 0（节流后的首 N 次内可查）。
- 4.9 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现；M-5 `p_sessionCallLiveHeaderIfNeeded hit=1 -> nil` 在工作（REV15 真机 ×277）。
- 4.10 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹正常；主球三击已拿掉（连点 3 次不出 dump）；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。进我的页 3 次，每次 `reloadData` 触发次数写进日志（次数 + 触发原因），混合 section 下不无限循环。
- **4.11 独立取证悬浮球（一票否决）**：点红色取证球 1 次，1 秒内出 dump 文件（`BHViewDump-YYYYMMDD-HHMMSS.txt`，行数 > 0，含 `kBHBuildTag` 074R16）；连续点 3 次出 3 份不重名（时间戳秒级不同，3 个文件都在 Documents 里）；**主球连点 3 次只开/关面板、不出 dump**（`BHViewDump-*` 文件数不变，验证三击已彻底拿掉；`triple-tap` / `tap count` 日志行全仓 0 处）；拖动后位置记忆与主球互不干扰（拖取证球后主球位置不变，反之亦然，重启后两球位置都恢复）；取证球不出现在面板球阵里（面板展开截图里只有去广球 + 分类球，无红色取证球）；开关全关时取证球仍可导 dump；关宏编译后取证球全仓无代码路径。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系、构建输入 tar 的 SHA 与推送提交的树 SHA 是否同一份文件）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV15。**干净检出证明**（检出目录、提交号、编译开始/结束时间、0 error 行、dylib 字符串里全部 key 的 grep 结果，含 §1.2 新 key）。
- **§1 的 8 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。§1.1 写明 caller 取样改写选了 (i) 还是 (ii) 的理由、静默返回修前修后的基准对比、断点 ① 的计数；§1.2 写明 P-A 取样数据（sessionId/is_ads 分布 + backtrace）原样、谓词的字段 + 值 + 样本数 + 反例检查、新 key 的 `#define` 位置；§1.3 写明三个假设的证实/证伪与 `other` 调用方的栈符号原样；§1.4 写明三路 key 一致的 grep 证据与 8 项开关恢复结果；§1.5 写明 `tap->open` / `begin->ok` / `tap->ok` 各 4 次实测数；§1.6 写明 `purgeResidual` 的调用落点与 purge 次数、3 行 + 1 cell 的定性；§1.7 写明节流规则（首 N 次或采样）与实测占比；§1.8 写明 5 个候选 selector 的存在性结果逐条。
- **行号复核（REV13 L-1 / REV14 M-4 / REV15 L-1 的教训）**：结果文件 §5 必须有一节“行号复核”——每条代码位置写清是“本轮 grep 实测”还是“沿用任务书行号（已复核）”，并写清复核方法（`grep -n` 命令 + 文件 + 提交号）；凡是“区”字样、凡是与代码矛盾的句子，一律视为未做。BHStoreOrig 调用点按实数写（5 处 + 行号）；replacement 18 个、guard 25 个逐个列出（改动后重算）；pj[] 11 项、pk[] 10 项；**引用验收记录的行号先复核一遍再引用**（验收记录的行号仍可能随文件改动位移；本轮任务书 §0.3 末已列出 d27c83a → 6591c7b 的位移表，执行时复核）。
- **计数口径（dumps2 的教训）**：dump 里的类名计数以**整行类名**（` frame=` 前的 token）为准，不许用子串 grep 计数。已纠正的例子：身边页 `BDNewNavigationTitleView ×11` 实为标题 2 个；我的页 `×3` 实为底栏 `BDNewNavigationTitleViewTagView`；`BDNearbySceneMatching ×4` 实为 1 cell + 3 item view。结果文件凡引 dump 计数，写清是整行类名数还是子串数，子串数一律视为未核对。**本轮新增：聊天列表 dump 里的行序引用必须写清 dump 文件名 + 行号 + 内容 y（如 192051 L306 y=335），不许只写“第 5 行”**（行序会随列表滚动变化）。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。P-H 的 KVC 取值逐字段写（存在性 + 采样到的值 + 采样次数）；P-A 的取样数据（sessionId/is_ads 分布 + backtrace）原样写进结果文件；P-K 的候选方法清单逐条写（类名 + 方法名 + 存在性 + 落点判断）。**soulmate 探测项逐条写类型编码三档**：存在性 + `definesSelf` + `method_getTypeEncoding` 原文，`UserBasic` 与 `GJIMChatSessionModel` 各三行。**本轮新增：窗口内 0 行的探测项写“窗口内 0 行，未证实”，并写清完整日志是否已核对（从启动开始、首行不截断）；不许把窗口内 0 行写成“没跑过”或“不存在”。**
- **写法诚实**：`BHNestedTableContentHeight` 未建好的行计 0 还是计 rowHeight，按选完的写，不许两处说法打架；§1.2 两官方账号未定写「未定」，不许写「✅ 修好」；M-6 采不到调用写「未触发」，不许写「已修」；M-1 谓词未证实写「未证实」，不许写「已证实」；`reloadData` 不许再写“一次性”（按 §1.3 选完的口径写）；NSTimer 删了写删的位置、留了写留的理由，不许写“已下线”却还在跑；日志 key 与实际门控的 key 是同一个；面板延迟不许凭猜改（毫秒时间戳对比必须有）；**`NSUserDefaults` 不许写成 `HTTPUserDefaults`**（REV14 结果文件笔误，本轮结果文件写错即视为未核对）；树 SHA 不写无口径断言；**白块验收以 dump 为准，不许把日志 y=0 当修好**；**我的页三个假设不许凭空选，不许只写一个不写另外两个的判定**。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补；3 个空 plain cell 的去留写明；VC2 约束手术做没做与原因；3 个无 `3` 后缀类名的存在性逐个写；第三处心形若是 (b) 文字层写“待 Arue 确认”；§1.8 深圳数据层去除的状态逐条写，不许漏列）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **身边页 dump 已够，不必重补旧的**：2 份 dump（19:20:14/19:20:17，各 1,812 行）已到手，结论已出（SceneMatching cell 藏行在、嵌套表 y=109、主表 3 List 隐藏行）；下次测试补 REV16 修完后的新 dump（验证 y=0、三卡片行已除、首行不再裁剪），并补首行裁剪的实测。
2. **聊天列表 dump 已够定位，不必重补旧的**：1 份 dump（19:20:51，773 行）已到手，结论已出（服务消息第 5 行、小蓝情报局第 8 行、第 12 行隐藏 cell）；下次测试补 REV16 修完后的新 dump（验证两会话已从数组里消失）+ 点进两个官方账号各一份新 dump（192104 定主）。
3. **我的页 dump 已够，不必重补旧的**：1 份 dump（19:20:48，343 行）已到手，结论已出（8 cell + 蓝卡全在、`reloadData` 触发但未消失）；下次测试的重点改为**划到底实测**（Arue 滑到底并截图/录屏）+ REV16 修完后的新 dump（验证 cell 已从层级里消失）。
4. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
5. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；M-6 以日志为准，若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
6. **第三处爱心的 PAG 资源名与渲染内容**：§1.7 补读后若仍读不到，写明读不到的原因与下一步，不许编一个资源名。第三处心形（名称旁）本轮已确认：聊天列表截图名字后无心形 ✓，窗口 dump 无名字旁心形视图 ✓（dump 无文本，若心形是昵称文字则看不出；截图为准已通过）——若以后再出现，先按 (a) 徽标视图 / (b) 昵称文字两档定性，(b) 须先向 Arue 确认要不要动对方昵称文字。
7. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
8. **3 个空 plain cell**：本轮若 §1.3 还没归零，留给下轮的数据层路线，不许在 height 回调里取 cell。
9. **M-007/M-008 落地**：§1.2 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV17，M-009 兜底；不许凭空猜基类名。
10. **M-1 过滤器**：§1.2 谓词证实后的轮次再写，本轮只采数据 + 写过滤器（谓词由取样定）。
11. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
12. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
13. **REV15/REV14/REV12/REV10/REV9 禁装**：REV15（条件交付，`074R15-20261208`，`6591c7b`）是 REV16 的升级基线与回滚位，REV16 若闪退回滚 REV15；REV14（F-1 致命 + 4 中危，`074R14-20261208`，`d27c83a`，启动后进灵魂伴侣聊天大概率闪退）、REV12（F-1/F-2/F-3）、REV10（`074R10-20261208`，`779561bd`，启动即闪退）、REV9 全部禁装。设备从 REV15 升级装 REV16（见 §0.4），REV16 若闪退回滚 REV15，不回滚 REV13/072。
14. **爱心 (a) 状态层已修为 REV15 P0 并真机通过**：不再是备选；(b) 路径保留作兜底。本轮只做 F-1 回归验收。
15. **独立取证悬浮球（REV14 §1.13，已交付）**：40pt 红色球挂「取证」标签，默认右下角，单击即导 dump；主球三击取证已拿掉，取证只走副球；成品时移除或并入功能由 Arue 定（`BH_ENABLE_DUMP_BALL` 宏集中控制）。**长期原则（§2）**：主球只做插件功能，取证测试都走副球；以后新增取证手段先上副球，不要回主球上加。

### §6 安装指引（给 Arue 的大白话）

1. 设备当前是 REV15 → **直接装 REV16**（不要先回滚）。REV14 / REV12 / REV10 / REV9 一个都别装。REV16 若闪退，回滚 REV15（不是 REV13/072）。
2. **先测 F-1 回归**：进「奔波尔灞_」的聊天窗口，连续进出 3 次——一次都不能闪退（这版没动状态层，回归一下就行）。
3. **再看白块**：进身边页，顶上「在线」那行下面、第一个人上面那块白的还在不在——这版修的就是它。刷新一次、滚一下再看，白块应该没了，第一个人应该顶着导航栏下面直接出现。
4. **再看两个官方账号**：进聊天列表，「服务消息」和「小蓝情报局」这两行应该没了（不是藏起来，是真没了）。点进它们原来那个位置看看，别的地方别乱。
5. 点一下黄球、等 3 秒：面板应该 0.5 秒内就开、不闪关；再点去广分类，等环散开后数一数——去广功能球应该是 12 个加新加的官方账号开关，「我的服务」在不在、标签挤不挤，看一眼告诉我。
6. 看日志就看设备上 App 的 `Documents/BHOverlay.log`，找这些行：
   - `build=074R16-20261208`（版本对不对）
   - `nearby header fixed: nestedH=67.0`（三卡片那 168 不应该再出现；白块修没修就看这行）
   - `nearby y still 109` 应该 0 行（有就说明 y 还没收回来）
   - `M-3 reloadData (once per section, sec=... caller=layout|probe)`（我的页重排的调用方到底是谁）
   - `§1.7a probe … typeEncoding=`（爱心状态层的类型行还在）
   - `dumpball: tapped -> dump`（取证球）
   - `close: debounced`（防抖真实触发过，复现连点时看）
7. 顺手导 dump（点红色取证球，单击就出，不用再三击黄色主球）：**身边页一份 + 聊天列表一份 + 我的页一份**（验证白块没了、两个官方账号没了、我的页 cell 没了）；**点进服务消息和点进小蓝情报局各一份**（确认 192104 那个官方账号页到底是谁的）；**我的页滑到底截图/录屏**（静态 dump 看不出白空，必须滑到底）。
8. 开关恢复实测（全开测完再做）：关「爱心」重进聊天窗口，看两处心形 + 名字旁的心形回不回来；关「横幅」看爱心受不受影响；关「身边」看三卡片回不回来；关「会话卡」/关「横幅」看三卡片受不受影响（应该不受影响）；关「通话」看 M-4 还拦不拦；关「我的VIP」看蓝卡回不回来；**关「我的服务」看 8 个服务 cell 回不回来**（这版修了它们的 key，重点测）；关新加的官方账号开关，看服务消息和小蓝情报局回不回来。
9. 进聊天窗口首帧有没有粉色，**以你眼睛为准**（录屏灰屏看不见，别录聊天窗口）。
10. 取证改用红色副球：以后导 dump 点右下角红色「取证」球，单击就出，不用再三击黄色主球；主球连点 3 次应该只开/关面板、不出 dump（如果还出 dump，说明三击没删干净，告诉我）。
