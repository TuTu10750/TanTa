# 任务 074 REV18 · 修目标值 1.0→67 + header 写回粘住 + 蓝卡复测 + M-1 参数形状

- task_id: 074 REV18 · build tag `074R18-20261208`
- 基线：Ai-TuTu 提交 `6f86694`（074 REV17 代码提交，`6f866949ec4eb7fb6bb945f411fee8293063f731`，父提交 `4345955`）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev18.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV17（REV17 已交付可装，见 §0.4）

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。**REV10 的教训写在这里：REV10 把 Enhancer 反编译的 M-2~M-6 替换逻辑照搬过来，真机一打开就栈溢出闪退——原版没有我们的插件结构，照抄等于把别人的内脏塞进我们的身体，排异是必然的。**

行号铁律（REV12/REV13/REV14/REV15/REV16/REV17 六轮前科，见 §0.1）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV17 结果文件 §5 表 17 行里实测对 11 行、错 4 行、范围起止不准 2 行（文件表 `BHOverlay.m` 写 2431 实测 2430、`BHRemoveSweep.m` 写 952 实测 992；去广注释写 :581 实测 :580；MineHeader 写「:344 附近」实测 :364-365；purgeResidual 写 :562 实测 :604——4345955 的旧行号；扫藏 key 写 :366 实测 :396/:408——4345955 的旧行号；§4 表 header fixed 写 :308 实测 :345；`:781` 实测 :782），本轮起草分身已对 `6f86694` 逐项 grep 实测（见 §0.5 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**凡引用 REV17 验收记录的行号，先以 `6f86694` 复核一遍再引用**——验收记录本身写对的部分可以直接引，但它的行号仍可能随文件改动位移，不许盲抄。

**提交口径（REV13/REV14/REV15/REV16/REV17 五轮的教训，本轮不许再写错）：** `6f86694` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；REV17 结果文件称工作树产物 dylib `d9c31880450c`（261,696 B）、TanTa 归档的干净检出产物 dylib `f9a78313d776`（261,696 B）、deb `c0e7c734684d`（78,034 B）、plist `8c97ffce`（76 B），父侧二进制核查已证实 TanTa 三件套与结果文件一致（deb 内 dylib SHA = 独立 dylib SHA，Mach-O arm64，tag `074R17` ×1、`074R16` ×0，取样串 0 处，key 串 1/1/3/2/2/1 全对）。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`）。结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。**树 SHA 的断言要么写清计算口径（算的是哪个目录、含不含 tree 条目、排序规则、用的什么命令），要么删掉**——REV14 的无口径树 SHA 已证明无法复现，本轮不许再写同款无口径断言。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（REV13 M-4 的教训，已修，本轮保留）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- **新 replacement 写之前先核类型编码**（REV15 铁律，F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名。**本轮升级为铁律 ①：只记编码不校验 = 没核对，等于直接放行——REV16 闪退就是这么放行的。**
- **继承来的方法不许钩**（REV15 铁律，L-5 的教训）：安装前查 `definesSelf`（该类自己是否实现了该方法），继承来的方法只探不钩；`method_setImplementation` 改到超类方法会影响全部子类。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 3 个隐藏用户行 + 聊天列表第 12/15 行隐藏 cell 先记模型再决定）；不许动 072 与面板结构（§1.8 只做真机测量、不改代码）；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**（REV15 铁律，M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展到我的页服务 cell**：sweep 藏行、高度归零、数据层 `numberOfItems` 三路的门控 key 必须相同（REV16 已修完，见 §2）。
- **防抖必须覆盖全部关闭入口**（REV15 铁律，M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致；只给其中一条加防抖等于没堵住闪关。
- **y=109 不许只改 frame 就声称修好**（REV15 铁律，M-2 的教训）：必须先核对约束来源（constraints / translatesAutoresizingMaskIntoConstraints / KVO / 回溯），给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。**本轮已定 (a)：见 §0.1，修法改成约束级（REV17 §1.2），frame.y=0 不许再当修法。**
- **白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（REV16 新增铁律）。
- **崩溃验收第一关不过不许往下做**（REV17 新增铁律 ⑦）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做。
- **本轮新增铁律 ⑧：目标值算坏时用 contentSize 兜底**（见 §1.1）：ch < 1.0 时目标高必须取 contentSize，不许让目标值变成 1.0；sumH 求和时自动高度（rowHeight ≤ 0）不许直接取 −1.0 参与求和——−1.0 是 `UITableViewAutomaticDimension` 的哨兵值，不是高度。
- **本轮新增铁律 ⑨：header 高度修法先定位再选，不许只写 frame 就声称修好**（见 §1.2）：写回后 +0.5s/+2s/+5s 记 header 高、probe header 约束清单、probe 宿主方法返回值/调用时机，三选一按 probe 结果；frame 写回只作兜底，不许当主修法。
- **本轮新增铁律 ⑩：写回后 +5s 的 header 高必须仍是目标值，「粘了 1 秒」不算修好**（见 §1.2）：REV17 刷新结束后的写回只粘了约 1 秒且无 dump 证实视觉状态——本轮验收必须有写回后 +5s 的 header 高仍是 67 的日志 + 3 份 dump，缺一不可。

### 0.1 REV17 验收结论 + REV17 真机结论（本轮的全部缺陷输入）

**REV17 验收记录（`rev17-verification-summary.md`，192 行，2026-12-08 21:47；Verdict：条件交付，真机未测）**：0 致命，1 中危，3 低危。REV16 的闪退路径已在代码侧消除（取样器默认下线、r16 全删、降级版 void 签名、definesSelf + 返回码 `v` 校验）；F-1 soulmate 状态层未动且逐行复核仍成立；白块两处修法（约束 constant→0、contentH 后备）不装新钩子、不改回调签名、不引入新的闪退路径。

- **中危 M-1（§1.1：两项校验只落实了一项半——参数形状未比对）**：任务书 §1.1 第 4 步明确要求“参数须是 `(id, SEL, NSArray *)` 形状，不符记日志跳过”。代码只比对了返回码：`rc = enc[0]`，`rc != 'v'` 记 skip 并返回（`BHRemoveSweep.m:804-808`）；`enc[1]` / `enc[2]` / 参数段全仓无任何比对。结果文件 §1.1④ 与 §3 铁律 ① 只写了返回码比对，未提参数形状，等于把“两项校验”说成了已落实。定性中危不致命：**本 build 不受影响**——安装代码在 `#if BH_ENABLE_PA_SAMPLER` 块内（宏=0 不编译），且 `definesSelf` 校验（:795-801）与返回码校验（:804-808）都已落实；REV16 闪退的直接机制（void 返回被当成 NSArray* retain）已被返回码校验挡住。但宏改 1 启用时，参数形状不符的方法仍会被装上——正是 REV16 闪退那类“签名靠推测”的风险。**REV18 恢复取样前必须补**：解析 `enc` 的参数段，比对 `(id, SEL, NSArray *)`，不符记日志跳过；补完之前不许把宏改 1。→ §1.4。
- **低危 L-1（结果文件计数与行号错误，第六轮重演）**：文件表行数 `BHOverlay.m` 写 2431 实测 2430、`BHRemoveSweep.m` 写 952 实测 992；§5 行号复核表 17 行里实测对 11 行、错 4 行、范围起止不准 2 行（去广注释 :581→实测 :580、MineHeader「:344 附近」→实测 :364-365、purgeResidual :562→实测 :604、扫藏 key :366→实测 :396/:408，均为 4345955 的旧行号；backtrace :127-135→实测 :127-134；约束修法 :227-256 起止各松 2 行；`#if` 块 :766-814→实测 :766-815；校验 :789-816→实测 :789-815；空实现 :818-819→实测 :818-820）；§4 表 header fixed 写 :308 实测 :345；`:781` 实测 :782；计数口径未写明（编译态 18/25、源码态 19/26）且未逐个列出。→ §1.12。
- **低危 L-2（小注释残留，共 3 处）**：调用点 :480 的注释仍写 “REV16 §1.2 P-A 取样”——现调的是下线空实现，注释与行为不符；`sessionId==-1` 禁令注释随旧取样块删除而丢失（4345955 的 `BHRemoveSweep.m:713` 有禁令注释，新文件全仓 0 处）；约束修法成功时不更新 `gR16LastWriteY`（只改了约束 constant，未写 frame、未记 write，下轮 probe 的 `last-write` 仍是旧值）。→ §1.12。
- **低危 L-3（干净检出未独立复现，与 REV16 L-6 同款）**：结果文件称 `/root/clean17` 21:30:44–21:31:04 0 error、21:33 推送；验收方无沙箱编译，未独立复现；但时序自洽（提交 21:30:43 → 编译结束 21:31:04 → 推送 21:33），干净 dylib `f9a78313d776` ≠ 工作树 `d9c31880450c`，树 SHA 只断关系层，写法合规。→ §4.3。
- **L-4（L-7 续：节流计数器 UB/GS 共用不修——已按任务书处置，不算缺陷）**：结果文件写明不修 + 理由，符合任务书 §1.9 第 5 点“不修写明理由”。记一笔，不升缺陷。
- **编码未拿到，不算违反任务书**：结果文件 §1.1① 明确写“没拿到真实方法签名”（设备容器未导出，`rg -i 'BHOverlay|ips'` 全空；窗口内 0 行 = 未证实，不写「不存在」）。任务书 §1.1 第 1 步“先确认编码再装”是装钩子的前置条件；本轮钩子根本没装，编码未确认不影响本版不崩。**编码确认仍是下轮恢复取样的前置条件**，不是本轮的缺项。→ §1.5。

**REV17 真机测试分析（`rev17-test-analysis.md`，266 行，2026-12-08 22:09；证据：Arue 22:09 反馈 + 9 份 dump + 1 份日志 + 1 张截图）**：

- **§4.0 第一关过了（未崩）**：会话至少 56 秒、跨 6 个页面（身边/我的/聊天列表/聊天窗口/设置/官方号文章），日志内 EXC/SIGSEGV/objc_retain/watchdog 全部 0 行，Arue 口头「一切正常」——REV16 的启动 3 秒闪退已消除。严格说「进聊天列表 3 次」只有 2 次有 dump 实证，第 3 次只有 tab 点按痕迹（22:08:19 点聊天 tab，无 dump 佐证）；`build=074R17` 启动日志行 0 行是窗口没覆盖启动段，不是没装（9 份 dump 全部带 074R17 tag，M-4/M-5 入口行证明钩子在跑）。→ §4.0（本轮 3 次都要有 dump 或明确的 tab 点按 + 日志佐证）。
- **P0 白块还在，根因已收窄到两点**：① 约束修法 (a) **生效且持久**——嵌套表 y 在 22:07:24 还是 109，22:07:26 已是 0，22:08:17 仍是 0；但首行仍在 277，白块是 **header 高度 277**，与嵌套表 y 无关。② sweep 的 header 高度写回（277→1.0）在**刷新期间 1–2 秒内就被宿主推回 277**（22:08:15/16 两次写回，22:08:17 dump 仍是 277）；刷新结束后（22:08:19 写回）日志显示 header 约 1.0 维持了约 1 秒（两次静默返回），但**22:08:19 之后没有 dump**，视觉状态未证实。③ 目标值本身也是错的：sweep 算出的目标是 1.0，任务书要的是 67——(ii) 已证实（sumH=-4.0，rowHeight=-1.0 自动高度 + 已塌成 1pt 的 cell 帧），contentSize 67 被写反的守卫条件漏掉；就算写回粘住了，1.0 也会把分类 pills 一起藏掉。→ §1.1、§1.2。
- **(a) 已闭合**：constant 109→0 生效且持久（220724→220726→220817，y=109→0→0）。y=109 这条线可以结案，不用再碰。`constraintFIX` / `frameFallback` / `y109 probe` 本轮窗口内 0 行不是「修法没跑」，是触发条件已不成立（y 恒为 0，`fabs(nf.origin.y) >= 0.5` 永不成立）——0 行是修法生效的旁证。
- **(ii) 已证实**：`nearby contentH<=1 fallback` 6 行全同值（`contentH=1.0 -> ch=1.0 (sumH=-4.0 sections=1 rows=5 visible=5 rowH=-1.0 nested.hidden=0 nested.frame={{0, 0}, {440, 1}})`）：(i) 已排除（rows=5 visible=5，数据已加载）；(ii) 已证实（rowH=-1.0 自动高度 + 4 个可见 plain cell 帧高全部 ≤1.0，每行贡献 −1.0，合计 sumH=-4.0；cell 帧高 ≤1.0 是因为嵌套表自身的 frame 高已被之前某轮 sweep 写成 1.0——**自强化塌陷**）；(iii) 已排除（`nested.frame={{0,0},{440,1}}`、`visible=5`、`contentSize={440, 67}` 与 dump 里的嵌套表是同一实例，6 行诊断值一字不差）。→ §1.1。
- **守卫写反了（代码侧新缺陷，REV18 必修）**：源码 `if (beforeCS.height > 1.0 && beforeCS.height < ch) ch = beforeCS.height;`（`BHRemoveSweep.m:183`）只在 contentSize **小于** ch 时才信 contentSize；本轮 ch=-4.0，contentSize 高 67（正是 pills 容器的真实内容高，`contentSize={440, 67.000000596046448}`）因「67 < −4.0 为假」被漏掉。→ §1.1。
- **header 高度写回在刷新期间不持久（主因 1）**：22:08:15 写 277→1.0；22:08:16 sweep 读到的 `oldHeaderH` 又是 277.0——**1 秒内已被推回**；22:08:16 再写；22:08:17 dump 首行仍是 277——**2 秒内再次推回（dump 实证）**。两次写回时外层表 contentOffset=-67（正在刷新），`MJRefreshChinaHeader @0,-67` 可见；刷新中的宿主重载/重布局把 header 高度按宿主模型（109+168=277）重新算回。→ §1.2。
- **header 高度没有数据层钩子（结构性原因）**：`p_baseHeaderHeight` 是**聊天列表**头（`BDSessionListHeader1`，`BHRemoveDelegatePatch.m:421`），不是身边页。身边页 header 高的宿主方法（`synchronizeTopHeaderWithHeight:` / `p_topHeight`）在 `BHRemoveSweep.m:931-932` 只有存在性 probe，没有 hook。也就是说 277 完全由宿主模型控制，sweep 的 frame 写回是唯一的、且是脆弱的修法——宿主一重载/重布局就推回。REV18 必须从宿主方法入手（见 §1.2）。→ §1.2。
- **contentOffset 补偿没起作用**：三次 `before==after`。源码 `off.y = MAX(-outer.contentInset.top, off.y - dH)`（:338）——刷新时 contentInset.top=67，-67-276=-343 被钳制回 -67；刷新后 inset.top=0，0-276 被钳制回 0。补偿逻辑被自己的钳制挡住，本轮等于没推——但这不是白块主因（主因是 header 高度本身被推回），记一笔即可。→ §1.2（补偿逻辑随 header 修法一并复核，不单独成项）。
- **我的页蓝卡 hidden 翻转（未证实是退化还是时序）**：5 张 VIP 卡里 Operate / Privilege / PendingPay / Carousel 仍是 hidden=1，但**蓝卡 `BDMineVipPurchasePrivilegeCardView` L234 是 hidden=0（可见），REV16 同位置（201237 L234）是 hidden=1**。VIP 卡藏匿代码本轮未动（diff 只动了 BHOverlay.m、BHRemoveSweep.m、Tweak.xm），所以更可能是**时序**：dump 在页面刚加载、藏匿动作还没跑到新实例时抓到；或是刷新后新实例尚未藏。**只有一份我的页 dump，无法区分**——REV18 需我的页 dump ×2（间隔 5 秒）复测。→ §1.3。
- **其余验收项**：M-4 门控正常（55 行，orig=1→0 ×29）；M-5 正常（30 行，hit=1 -> nil）；我的页 8 cell 仍只藏未除；F-1 只有 1 行 soulmate 且 orig=0→0，不算通过；开关、面板、P-A 谓词、深圳入口数据层本轮全部未测/未做；聊天列表第 12 行（y=860）隐藏 cell 仍在，另新增第 15 行（y=1085）隐藏 cell，身份均未知；身边页 3 隐藏用户行位置全变（220724：557、157；220726：757、917、557；220817：721、481、81），身份仍未知。→ §1.6–§1.11。
- **日志窗口局限（全文通用）**：`BHOverlay-3d1ae77b.log` 只有 22:08:02–22:08:20 约 18 秒，首行截断，属于**同一会话的尾部**；会话头部（22:07:24 前）在窗口外，6 份 dump（22:07:24–58）在日志窗口之外。**窗口内 0 次 ≠ 功能没跑过**，下文凡写“窗口内 0 次”都只陈述窗口内计数，不外推。本轮任务书要求：探测类结论（深圳 5 个 selector、P-A 存在性、类型编码）必须以**完整日志**（从启动开始、首行不截断）为准，窗口内 0 行先写“窗口内 0 行，未证实”，不许写“没跑过”或“不存在”。**Minis 必须让 Arue 导一份从启动开始不截断的完整日志（启动→进聊天列表 3 次→身边页），上一轮窗口外的启动段丢了，本轮不许再丢**（见 §1.5、§4.0）。

### 0.2 REV17 缺陷承接（逐条落点，不许漏）

| 缺陷 | 等级 | 落点 |
|---|---|---|
| M-1 两项校验只落实一半——参数形状 `(id, SEL, NSArray *)` 未比对 | 中危（本轮第一批） | §1.4 |
| L-1 结果文件计数/行号错（文件表 2 处、§5 表错 4 行、§4 表 :308→:345、`:781`→:782、计数口径未写明未逐个列出） | 低危（并入 §1.12/§5） | §1.12、§5 |
| L-2 小注释残留 3 处（:480 注释仍写 REV16 取样、`sessionId==-1` 禁令注释丢失、约束修法成功时不更新 `gR16LastWriteY`） | 低危 | §1.12 |
| L-3 干净检出未独立复现 | 低危 | §4.3 |
| 编码未拿到实证（设备容器未导出） | 未闭合（本轮第一批） | §1.5 |
| REV17 真机：白块未修——目标值 1.0 算错（守卫写反 + sumH 自强化塌陷） | **P0-1（本轮第一）** | §1.1 |
| REV17 真机：白块未修——header 高度写回刷新期间 1–2 秒内被推回 277，刷新结束后只粘约 1 秒且无 dump 证实 | **P0-2（本轮第二）** | §1.2 |
| REV17 真机：蓝卡 hidden=0 翻转（退化还是时序未证实） | **P0-3（本轮第三）** | §1.3 |
| REV17 真机：我的页 8 cell + 蓝卡仍在层级里（只藏未除；三假说未判） | P1 | §1.6 |
| REV17 真机：开关恢复 8 项、面板、F-1、残留行定性、深圳入口、P-A 谓词全部未测/未做 | P1 | §1.7–§1.11 |
| REV17 真机：聊天列表第 12 行（y=860）+ 第 15 行（y=1085）隐藏 cell、身边页 3 隐藏用户行身份未知 | P1 | §1.9、§1.11 |
| REV17 其余未闭合（验收记录末尾清单 6 条） | 按原清单续做 | §1.6–§1.12、§6 |

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规）

本轮起草前已复核 `rev9-vs-original-comparison.md` §5 M-2/M-5 与 `rev9-deep-dive-2.md` F 轴 §1.3/§1.5，对照结论如下（**只作排错对照参考，不直接照抄原版；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写**）：

- **M-5 聊天 header 高度方法（本次 §1.2 的对照，关键一条）：原版 Enhancer 的五处高度/取头方法开关开全返 0.0/nil。** F 轴反汇编（C 级行为证据，`rev9-deep-dive-2.md` §1.5）：`preferredHeight` 返 0.0（`0x6b27c`）、`p_contentHeight` 返 0.0（`0x6b540`）、`p_baseHeaderHeight` 返 0.0（`0x6b4e4`）、`preferredHeightForCallSection:liveSection:items:` 返 0.0 不调 orig（`0x6b2d8`）、`p_sessionCallLiveHeaderIfNeeded` 返 nil（`0x6b21c`，最强的一口）；门控 key 均为 `HeIsNoCallHeaderEnabled`。只取行为目标——“**宿主高度方法由开关门控，开关开返回目标值**”；**不取实现模板**——replacement 地址、orig 槽位、helper 调用一律不许照抄。更重要的一点：**M-5 的五处方法全是聊天 header（`BDSessionCallLiveHeader`）的**，我们自己的 `p_baseHeaderHeight` 钩子（`BHRemoveDelegatePatch.m:421`）也是聊天列表头——**身边页 header 高 277 的来源不在 M-5 里**。不许把 M-5 的返 0.0 照搬到身边页方法上，那是 REV10 照抄栈溢出的同款错误。
- **身边页 header 高的宿主方法在原版里 0 命中（本次 §1.2 先 probe 再选修法的对照依据）**：`p_topHeight` / `synchronizeTopHeaderWithHeight:` 在 Enhancer 里 0 命中，仍是 D 级，无原版行为可抄（`rev9-deep-dive-2.md` §0 第 11 行）。原版从未面对过身边页三层嵌套表 + 277 header 的结构，无原版解法可抄——REV18 的 P0-2 必须先 probe 再选修法，不许凭空选一个“原版就是这么做的”修法。
- **M-2 我的页 VIP 卡宿主方法（本次 §1.3 的对照）**：F 轴反汇编（C 级，`rev9-deep-dive-2.md` §1.3）：`vipCardHeight` 类方法（`0x8763c`）与实例方法（`0x87698`）开关开返 0.0；`updateVipCardHidden:`（`0x876f4`）无分支、恒调 orig，但参数改写为 `arg | 开关`——开关开强制 hidden=YES，关则原参数透传；`updateVipCard`（`0x8774c`）先调 orig，开关开 → `[self vipHeaderView] setHidden:YES`；`layoutSubviews`（`0x877d0`）先调 orig，开关开且 `vipHeaderView.isHidden == NO` 时才置 YES。门控 key 均为 `HeIsRemoveMineVipEntryEnabled`。只取行为目标——“**VIP 卡显隐由宿主方法 + 开关门控，藏匿动作发生在宿主方法里**”；不取实现模板。蓝卡 hidden=0 翻转的复测（§1.3）先按这个行为目标想：`updateVipCardHidden:` 在新实例上没跑到，还是页面刚加载时序没赶上——先分清，再修。
- **M-3 服务 cell 尺寸方法（本次 §1.6 的对照）**：`sizeForItemAtIndexPath:` **不是返回 `CGSizeZero`**（F 轴 §1.7 逐指令证实）：先调 orig 取 CGSize；仅 section 0、开关开、且缓存 double > 0 时，高度减缓存值，宽度不变；其余情况原样返回。真正收槽位的是 `numberOfItemsInSection:` 按类返回 0 + `cellForItemAtIndexPath:` 按类藏 cell + 异步 `reloadData` + VC2 约束手术。**REV18 任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法**（铁律，见 §3）。
- **sweep / frame 改写无原版先例**（对照报告 §5 第 1 点、§6 第 1 点已定性）：原版只在数据入口与赋值点拦截，没有任何 sweep、定时扫描、frame 改写的证据；`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，(a) 约束级修法 + contentH 目标法按我们自己的机制写，不许声称“原版就是这么做的”。
- **M-1 聊天卡数据层（保留对照，§1.5 的背景）**：原版 M-1 从不用返回值——原版机制是推荐卡会话在进会话数组前就被过滤/跳过插入，卡片视图永不创建；原版证据 `hooo:6548/6549/6553`（`setAllSessions: 过滤 1 项推荐卡`）。只取行为目标——“在 `setAllSessions:` 层过滤，让目标会话根本不进数组”；谓词不许照抄原版的 `sessionId==-1`：服务消息与小蓝情报局是常驻官方账号会话，不是原版日志里的单张 `sessionId=-1` 推荐入口卡。**谓词必须由取样定，取样器稳定运行之前不许写任何过滤器。**

### 0.4 回滚与升级基线

REV17 已验收为**条件交付**（0 致命、1 中危、3 低危，2026-12-08 21:47），**真机首测第一关已过（56 秒多页无崩溃），REV17 不闪退，可以留着用**。REV17 三件套（deb `c0e7c734684d…` 78,034 B、dylib `f9a78313d776…` 261,696 B、plist `8c97ffce…` 76 B）已交付到 `~/workspace/your_files/`。**设备当前应为 REV17**（Arue 22:09 反馈后已装 REV17；若设备上仍是 REV15，直接装 REV18 也行，REV18 的基线与 REV17 同源；若设备上仍是 REV16，先回滚 REV15 再装 REV18）。**REV18 从 REV17 升级安装**，不许先回滚再装（已经是 REV17 的直接升级）。**REV18 若闪退，回滚 REV15，不回滚 REV13/072**——理由：REV15 已证实 F0 通过（F-1 真机通过、窗口内 0 crash）且它是 REV17/REV18 的升级基线；REV13 太旧（无 soulmate 状态层、三卡片 key 未对齐、y109 探针未埋），回滚 REV13 等于丢掉三轮已证实的进展。**REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点（沿用 REV17 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | REV17 真机测试分析 `rev17-test-analysis.md`（266 行，2026-12-08 22:09） | §0 结论、§1 白块根因（(a) 闭合、(ii) 证实、守卫写反、写回不粘住）、§5 根因结论、§6 REV18 清单 13 条、§7 验收项状态 | A（真机实测 + dump + 日志） | **本轮 §0 的核心证据锚点**；§1.1–§1.3 的全部真机输入 |
| 2 | REV17 验收记录 `rev17-verification-summary.md`（192 行，2026-12-08 21:47） | 0 致命、1 中危 M-1、3 低危 L-1/L-2/L-3、§5 行号复核表、REV18 修复清单 6 条 | A（代码实测） | §0.1、§1.4/§1.12、§4——**本轮任务书的全部代码侧缺陷输入** |
| 3 | REV17 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev17.md`（14,949 B，211 行；代码提交 `6f86694`） | §1 逐条回应、§5 文件 SHA + 行号复核表、§6 安装指引 | B（行号 6 处错、计数 2 处错；其余属实） | 只取属实部分；行号、计数一律不采信，以 §0.5 末基线清单为准 |
| 4 | REV17 任务书 `task-074-datasource-remove-ads-rev17-taskbook.md`（346 行） | §0.3 基线清单、§1.1–§1.9、§3 铁律、§4 验收 | A（起草实测） | §2 保留项、§3 铁律继承；§0.3 的 `4345955` 行号已按 §0.5 末的位移表修正为 `6f86694` |
| 5 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §5 M-2（`vipCardHeight` + `updateVipCardHidden:`）、M-5（聊天 header 高度方法）、M-3（`sizeForItem` 不是 CGSizeZero） | B（运行日志）+ D（注册表） | §1.2/§1.3/§1.6 的行为目标对照（**只取行为目标，不取实现模板**） |
| 6 | 原版深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | F 轴 §1.3 M-2（5 条，全 C）、§1.5 M-5（5 条，全 C）、§1.7 M-3（6 条，全 C）、§0 第 11 行（`p_topHeight` / `synchronizeTopHeaderWithHeight:` 在 Enhancer 里 0 命中） | C（反汇编行为证据） | §1.2 先 probe 再选修法的对照依据；§1.3 蓝卡行为目标；§1.6 尺寸来源 |
| 7 | REV17 真机证据（Arue 22:09 上传） | 日志 `BHOverlay-3d1ae77b.log`（120,139 B，1,258 行，22:08:02–22:08:20，首行截断，属同一会话尾部）；dump 220724/220726/220817（身边页）、220744（我的页）、220751/220811（聊天列表）、220754（聊天窗口）、220758（设置页）、220805（官方号文章页）；截图 `C6438F4E-…-9AA14D2D-… .jpg`（1320×2868，身边页「正在刷新」） | A（真机实测） | §1.1/§1.2 白块、§1.3 蓝卡、§1.6–§1.11 的全部 dump/日志引用 |
| 8 | 原工程 soulmate 证据 `HushAntiRecall.m:774–790` | 三个 getter 均为 `static int` | A（原工程源码） | F-1 已修的对照根源；本轮只验收回归，不重做 |

数字总表（REV17 真机，18 秒窗口 + 9 份 dump，grep 实测，验收对照用）：日志总行数 1,258（22:08:02–22:08:20）；会话总时长 ≥56 秒（22:07:24–22:08:20，9 份 dump + 1 截图）；`EXC` / `SIGSEGV` / `objc_retain` / `watchdog` 0 行；`nearby contentH<=1 fallback` 6 行（全同值：`contentH=1.0 -> ch=1.0 (sumH=-4.0 sections=1 rows=5 visible=5 rowH=-1.0 nested.hidden=0 nested.frame={{0, 0}, {440, 1}})`）；`nearby header fixed` 3 行（全是 `headerH=277.0->1.0 target=1.0`）；`nearby contentOffset` / `nested offsets` 3 / 3 行（三次 before==after）；`nearby skip: outer scrolling` 1 行；`constraintFIX` / `frameFallback` / `y109 probe` 0 行（修法已完成）；`P-A` / `setAllSessions` / `sampler` / `P-A sampler disabled` 0 行（取样器下线中，安装行在窗口外）；`heightRow probe` 1,126 行（ret=-1.0 ×1,114，ret=0.0 ×12，全 ip=0/2）；`mark ip=` 8 行（全是 `0/2 rows@mark=5 mask=4`）；`M-4 entry` 55 行（`orig=1 -> 0` ×29）；`M-5 entry` 30 行（`hit=1 -> nil`）；`soulmate` / `heart` 1 / 1 行（同一行，GS `orig=0 -> 0`）；`dumpball` ×3 / `present` 0 次 / `ballTapped` 0 次；`switch off` / `restored` / `removed` 0 行；`purgeResidual` / `purge` 0 行；`trail:` 12 行（滑动 6、点按 6，含 tab 点按 3 次）；嵌套表 y 109.0 / 0.0 / 0.0（三份身边页 dump）；header 高 277 / 首行内容 y 277.0（三份一致）；我的页 8 cell hidden=1、蓝卡 hidden=0（翻转，未证实）；聊天列表隐藏 cell 第 12 行（y=860）+ 第 15 行（y=1085）；REV17 代码侧：replacement 编译态 18 / 源码态 19 个、guard 编译态 25 / 源码态 26 个、`BHStoreOrig` 调用点 5 处、`reloadData` 真实调用 1 处（:765）、`triple` / `tap count` 0 处。

REV18 代码基线（`6f86694`，本任务书起草分身实测，执行时先 grep 复核再改）：
- 11 个文件行数与 SHA-256 前 12（起草分身从 `raw.githubusercontent.com/TuTu10750/Ai-TuTu/6f86694/projects/bluedhush/` 拉取并重算，与 REV17 验收记录一致）：`BHOverlay.m` 2430 行 `fbb8d885dc2a`；`BHOverlay.h` 9 行 `06e0f203522b`；`BHRemove.m` 408 行 `ebadeb8e27b2`；`BHRemove.h` 35 行 `89ff8f49cb8b`；`BHRemoveDelegatePatch.m` 890 行 `4e23c0170780`；`BHRemoveSweep.m` 992 行 `6d1850cf9878`；`BHRev14Soulmate.m` 209 行 `44a91b7f91b5`；`BHSettings.m` 49 行 `b285316e815c`；`BHSettingsKeys.h` 22 行 `a5b5306bf578`；`Tweak.xm` 912 行 `9daa770a6c1a`（tag 注释 :810，现为 `074R17`）；`Makefile` 28 行 `4fab7bec536e`（未改）。
- `BHRemoveSweep.m`：`BHSweepFixNearbyHeader` :138（嵌套表滚动早返 :154、外层表滚动早返 :314-317、无 TopFix :146、无嵌套表 :152、无外层表 :312）；探针块 :186-226（哨兵 −1.0 :191、去重 :195、`translatesAutoresizingMaskIntoConstraints` :198-203）；约束修法 :229-255（触发 :235、constraintFIX :243、frameFallback :252）；frame 写回 :256-259（`gR16LastWriteY` 更新 :259——**只在 frame 写回路径上，约束修法成功时不更新，见 L-2**）；sumH 求和段 :170-181（求和循环 :171-180、可见 cell 分支 :178、未建好分支 :179）；**守卫 :183**（`if (beforeCS.height > 1.0 && beforeCS.height < ch) ch = beforeCS.height;`）；floor :184（`if (ch < 1.0) ch = 1.0;`）；contentH 后备 :281-288（诊断 :282、`contentH = ch` :287、floor :288）；topFix 高度写回 :291；外层表查找 :304-311；header 高度写回 :318-330（幂等静默返回 :320-327、`y still 109` 痕迹 :324-326、写回 :328-330）；contentOffset 补偿 :332-341（钳制 :338）；`nearby header fixed` :345；`nested offsets` :348；`BHSweepFixMineHeader` :355（诊断 :364-365、幂等返回 :370）；walk purgeResidual :604（日志 :605）；walk 调 `BHSweepFixNearbyHeader` :620、`BHSweepFixMineHeader` :621；`BHSweepGatingKey` :396（服务 cell return :408）；`BHR16BacktraceTag` :127-134（`BHLog` :129/:131）；`gR16LastY` :120、`gR16LastWriteY` :121；`BHInstallSetAllSessionsSampler` :789-815（`definesSelf` :795-801、返回码校验 :804-808、`method_setImplementation` :813）；降级版 `r17_setAllSessions` :772；`BH_ENABLE_PA_SAMPLER` :764（=0）；`#if` 块 :766-815；空实现 :818-820；安装调用点 :480（注释仍写 “REV16 §1.2 P-A 取样”，见 L-2）；`BHProbeMineHeaderM2` :729、`BHProbeMineVC` :876；P-B probe :736-746（`vipCardHeight` :736-738、`updateVipCardHidden:` :740-742、`updateVipCard` :744-746）；`BHProbeShenzhenSource` :828（5 个候选 selector 在 :831：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，调用 :947）；`BHProbeAll` :902（P-E :920-925、P-F :927-930、**P-G :931-932**：`synchronizeTopHeaderWithHeight:` :931、`p_topHeight` :932，只有存在性 probe）；`sessionId==-1` 全仓 0 处（禁令注释已丢失，见 L-2）。
- `BHRemove.m`：`BHGroupMask` 枚举 :15-21（`BHGroupMineService` = 1<<4 :21）；`BHGroupForClass` :47（服务 cell 映射 :66-74，`return BHGroupMineService` :74；蓝卡 :83-85，`return BHGroupMineVip` :84）；`BHGroupSwitchOn` :93-101（MineService 分支 :99）；`markTarget` :253；`purgeResidual` :289（逐项日志 :311、汇总日志 :314——**只在 purged>0 时才记，本轮 §1.9 补 `purged=0` 明文**）；`purgeIfDirty` :319；`isTargetIndexPath` :376；`isDelegatePatched` :396。
- `BHRemoveDelegatePatch.m`：`BHStoreOrig` :61（调用点 5 处：:243/:257/:436/:626/:643）；`BHR12CallerTag` :720；`caller other bt` :736；M-3 reload 日志 `cv=%p` :764、`[target reloadData]` :765（全仓唯一真实调用）；生效检测 `effect(+1s/+5s)` :774；`r12_numberOfItems` :782（调度点 :808）；`r12_cellForItem` :819（cell class 日志 `t=%.3f` :844）；M-2 :468-532（类 vipCardHeight :476-488、实例 vipCardHeight :494-505、`r12_updateVipCardHidden` :510-520、`r12_updateVipCard` :522-532）；`vipCardHeight` 安装 :657；`gR12MineServiceOn` :696（数据层 key）；`p_baseHeaderHeight` 替换 :344、安装表 :421（**聊天列表头，不是身边页**）；replacement 共 **编译态 18 / 源码态 19 个**（12 个 r12_ + 6 个 r14_ soulmate + 源码态 `r17_setAllSessions` :772）；guard 声明共 **编译态 25 / 源码态 26 个**（DelegatePatch 19 个 + Soulmate 6 个 + 源码态 `gInR17SetAllSessions` :768）；`cellForRowAtIndexPath:` 出现 **4 处**、0 处真实调用。
- `BHOverlay.m`：tag :13（`074R17-20261208`）；取证球宏 :15（=1）；`BHLog` 定义 :71（先 `NSLog` 再写文件）；`build=%@` 日志 :1353（读 `kBHBuildTag`）；dump 首行 tag :1582；去广 13 项注释 :580/:977；毫秒时间戳 ivar :1201-1205；`backgroundTapped` :922（防抖 `"background"` :923）；`ballTapped:` :932（防抖 `"category"` :933）；`ballTouchUpInside` :1613（tap 日志 :1620-1621）；`ballDoBounceAndOpen` :1644（防抖 `"ball"` :1646）；`present: begin` :1845、`present: ok` :1900、`closed: ok` :2005；`openGroupAtIndex` :943、半径 :977（`(n >= 7) ? 110.0 : 100.0`）；`dumpBallTapped:` :1521（日志 :1523）、`dumpViewHierarchy` :1572；去广 item「官方号」:587。
- `BHRev14Soulmate.m`：6 个 getter 全 `static int`（UB :42/:54/:66、GS :80/:92/:104），flag 各独立；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次），计数器 :29-31（UB/GS 共用，L-7 已定不修）；节流点 UB :49/:61/:73、GS :87/:99/:111；`BHR15DefinesSelf` 与 `BHR15IntegerReturn` 判定函数保留（安装循环用，:184/:190）。
- `BHSettingsKeys.h`（22 行）：`BHKeyNoOfficialAcct` :22（`BHSwitch_no_official_acct`）；`BHSettings.m` AllKeys :16。
- 全仓 grep `074R16` 为 0 处；`074R17-20261208` 2 处（`BHOverlay.m:13` `kBHBuildTag`、`Tweak.xm:810` 注释）；`triple` / `tap count` 为 0 处；`每 2 秒重试` 为 0 处。
- **基线位移提醒（4345955 → 6f86694，REV17 结果文件 §5 表抄错的行号，本轮一律按 6f86694 写）**：`BHOverlay.m` 2431 → 2430 行；`BHRemoveSweep.m` 952 → 992 行；去广注释 :581 → :580；MineHeader :344 附近 → :364-365；purgeResidual :562 → :604；扫藏 key :366 → :396/:408；header fixed :308 → :345；backtrace :127-135 → :127-134；校验 :789-816 → :789-815；空实现 :818-819 → :818-820；`BHProbeShenzhenSource` :775 → :828；`BHProbeAll` :849 → :902；`BHProbeAdsModel` :799 → :852。`BHSweepFixNearbyHeader` :136 → :138；`BHSweepFixMineHeader` :318 → :355。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排，P0 在前）

### 1.1 P0-1 修目标值：ch 算坏时用 contentSize 兜底（先修这个，再谈粘住）

- 病因（§0.1）：REV17 真机已证实 (ii)——sumH=-4.0（rowHeight=-1.0 自动高度 + 已塌成 1pt 的 cell 帧），`beforeCS.height < ch` 守卫（`BHRemoveSweep.m:183`）写反，contentSize 67 被漏掉，sweep 的目标值成了 1.0；任务书要的是 67（pills 高）。就算写回粘住了，header 变成 1.0 也会把分类 pills 一起藏掉，目标本身就是错的。**先修目标值，再谈粘住——目标错了，粘住也是错上加错。**
- 做法（按顺序，不许跳步）：
  1. **修写反的守卫**（:183）：`if (beforeCS.height > 1.0 && beforeCS.height < ch) ch = beforeCS.height;` 改成 ch 算坏时用 contentSize 兜底——`if (ch < 1.0 && beforeCS.height > 1.0) ch = beforeCS.height;`。语义：sumH 求和坏掉（ch < 1.0）时，信宿主自己算出的 contentSize（REV17 真机已证实 contentSize={440, 67} 就是 pills 容器的真实内容高）；contentSize 本身也 ≤1.0 时才走 :184 的 floor（`if (ch < 1.0) ch = 1.0;` 保留）。
  2. **修 sumH 求和本身**（:170-181）：cell 帧高 ≤1.0 时不应直接取 rowHeight −1.0——−1.0 是 `UITableViewAutomaticDimension` 的哨兵值，不是高度。修法二选一，**写明选了哪个与为什么，写进结果文件**：
     - (a) cell 帧高 ≤1.0 时不取 rowHeight：该行不计入 sumH（或按 0 计），未建好的行只有 rowHeight>0 才按 rowHeight 计；
     - (b) 自动高度时按 contentSize 均摊或直接取 contentSize：rowHeight ≤ 0 时，该行的高按 `beforeCS.height / 总行数` 均摊，或 sumH<1.0 时直接 `ch = beforeCS.height`。
     **起草建议选 (b)**：REV17 真机已证实 contentSize=67 就是 pills 的真实内容高，且求和在 cell 帧已塌（自强化塌陷）时不可信，直接取 contentSize 比逐行修补更稳；但最终选哪个由 Minis 定，选 (a) 也行，**必须写明理由**，不许两个都不写。
  3. **自强化塌陷必须断掉**：嵌套表 frame 高被之前某轮 sweep 写成 1.0（诊断里的 `nested.frame={{0, 0}, {440, 1}}`）是本轮 sumH 为负的放大器。修完第 1–2 步后，topFix 高度写回（:291）与嵌套表高度写回（:256-259，`nf.size.height = ch`）用的 ch 必须是修好的 67 级数值，不许再把 1.0 写进 frame 高；结果文件写明塌陷是否断掉（fallback 诊断里 `nested.frame` 的高是否回到 67 级）。
- 禁止：守卫继续写反（`beforeCS.height < ch` 方向错了就是错）；rowHeight −1.0 继续参与求和；目标值继续是 1.0 就声称修好；把 contentSize 当「后备」写进注释却不在代码里用。
- 验收（一票否决，见 §4.1）：fallback 诊断行变成 `contentH=67.0 -> ch=67.0`（或 ch=67，容差 ±1.0）；`nearby header fixed` 的 target=67.0；dump 里 pills 可见、首行完整；sumH 求和修法选了 (a)/(b) 哪一个 + 理由写进结果文件；`nested.frame` 的高回到 67 级（塌陷断掉）。

### 1.2 P0-2 让 header 高度写回粘住——先定位再选修法，不许凭空选

- 病因（§0.1）：sweep 的 header 高度写回（277→1.0，`BHRemoveSweep.m:328-330`）在刷新期间 1–2 秒内就被宿主推回 277（22:08:15/16 两次写回，22:08:17 dump 仍是 277）；刷新结束后（22:08:19 写回）日志显示 header 约 1.0 维持了约 1 秒（两次静默返回 :320-327），但 22:08:19 之后没有 dump，视觉状态未证实。**结构性原因**：`p_baseHeaderHeight` 是聊天列表头，不是身边页；`synchronizeTopHeaderWithHeight:` / `p_topHeight` 只有存在性 probe（:931-932），没有 hook。277 完全由宿主模型控制，sweep 的 frame 写回是唯一的、且是脆弱的修法——宿主一重载/重布局就推回。**这是 073 路线 B（视图层）翻车的同款死路，REV18 必须走数据层（宿主方法）或「刷新后重写」的持久化方案，二选一要有证据。**
- 做法（**先定位，再选修法，不许凭空选**；定位三步全做，修法三选一按 probe 结果）：
  1. **定位 probe (a)：写回后 +0.5s/+2s/+5s 各记一次 header 实际高**（学我的页 `effect(+1s/+5s)` 的做法，`BHRemoveDelegatePatch.m:774`）：在 `BHSweepFixNearbyHeader` 写回 header 高度后（:328-330），用 dispatch_after 在 +0.5s、+2s、+5s 各读一次 `header.frame.size.height` 并记日志，格式：`nearby header persist(+0.5s): headerH=%.1f (reloaded=%d layout=%d)`（+2s、+5s 同格式）。`reloaded`/`layout` 两个标志位：写回后到读数之间是否发生过 reload（外层表 `reloadData` 被调）或 layout（`layoutSubviews` / 约束重算）——用 sweep 内已有的滚动/刷新状态 + 一次性标志记录，看它在哪个时间点被推回、推回时有没有 reload/layout。**三行日志缺一不可**，结果文件写明哪个时间点被推回、推回时有没有 reload/layout。
  2. **定位 probe (b)：probe header 自身的高度约束清单**（像 y109 probe 那样列出来，`BHRemoveSweep.m:198-203` 的格式）：在 `BHSweepFixNearbyHeader` 里 header 找到后，记 `header.translatesAutoresizingMaskIntoConstraints`（0/1）与 header 自身的高度约束清单——逐条记 `nearby header constraint#%ld %@ first=%@ attr=%ld second=%@ attr=%ld const=%.1f active=%d`（类 + 属性 + first/second + constant + active，与 y109 probe 同格式）。若 header 是 Auto Layout 驱动（translates=0 且有高度约束），frame 写回先天就粘不住——这是修法选 (2) 的证据；若 translates=1 且无高度约束，frame 写回本应粘住，推回另有原因——这是修法选 (1)/(3) 的证据。
  3. **定位 probe (c)：probe `synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 的返回值/调用时机**：
     - `p_topHeight`（`BDNearbyTopFixView` 的方法，存在性已探 :932）：在 sweep 里**直接调 topFix 的 `p_topHeight` 读返回值记日志**（只读调用，不装钩子），格式：`nearby p_topHeight ret=%.1f (headerH=%.1f)`。**先核类型编码再调**：用 `method_getTypeEncoding` 核 `p_topHeight` 的返回类型，期望 `d`（CGFloat）或 `f`；不符只记日志不调用——**不许凭推测写调用签名**（REV16 闪退的同款错误，铁律 ①）。
     - `synchronizeTopHeaderWithHeight:`（`BDNearbyMakeFriendsSubPageController` 的方法，存在性已探 :931）：给它装一个**只记日志的透传钩子**——调 orig、记参数与时间戳、不改行为，格式：`nearby syncTopHeader h=%.1f t=%.3f`。装之前先核 `definesSelf` + 类型编码（铁律 ①），不符不装；replacement 签名必须与原方法一致，开关关调 orig。**这个钩子只记日志，不改高度**——它是定位手段，不是修法。
     - 判定：若 `p_topHeight` 返回 277 或 `synchronizeTopHeaderWithHeight:` 被调时传入 277——277 来自宿主方法，修法选 (1)；若两者都不是 277 的来源，看 probe (b) 的约束清单选 (2)；若两者都不是且无高度约束，看 probe (a) 的推回时间点选 (3)。
  4. **修法三选一（按 probe 结果，写明选了哪个与为什么，写进结果文件）**：
     - (1) **宿主方法返回目标高（数据层，074 路线）**：若 277 来自宿主方法（probe (c) 证实），hook 该方法返回目标高（67，§1.1 修好的目标值）——replacement 签名与原方法一致，先核 `definesSelf` + 类型编码（铁律 ①），开关关调 orig 原样返回。**不许把 M-5 的返 0.0 照搬到身边页方法上**（M-5 是聊天 header 的方法，见 §0.3；身边页的目标是 67，不是 0）。
     - (2) **停用/改掉高度约束**：若 probe (b) 找到一条把 header 高钉在 277 的高度约束，按 (a) 约束修法的同款做法改它的 constant 或停用它（不用数组下标定位，写清定位方式）；frame 写回只作兜底。
     - (3) **刷新完成/reloadData 后重写一次（持久化重写）**：若推回只发生在刷新重载期间（probe (a) 证实刷新结束后不推回），在刷新完成（MJRefresh 结束回调 / 外层表 reload 完成）后重写一次 header 高度，并用 probe (a) 的 +5s 日志证明粘住。**不许在每次 sweep 都重写**（那是 073 定时扫描的同款死路，同一修法最多两轮）。
  5. **contentOffset 补偿一并复核**（:332-341）：REV17 真机证实三次 `before==after`——`off.y = MAX(-outer.contentInset.top, off.y - dH)`（:338）的钳制把补偿挡住了。header 高度修好后，补偿逻辑是否还被钳制挡住、首行是否完整，一并复核并写进结果文件；**补偿本身不是白块主因，不单独成项**，但修 header 时不许把它修坏（首行被顶边裁掉半行是 REV14 §1.5 的教训）。
- 禁止：**不许再只写 frame 就声称修好**（铁律 ⑨）；凭空选 (1)/(2)/(3) 其中一个（probe 三步没做完就选，视为没做）；凭推测调 `p_topHeight`（类型编码没核就调，视为没做）；给 `synchronizeTopHeaderWithHeight:` 装改行为的钩子（定位钩子只记日志）；在每次 sweep 都重写 header 高度（073 同款死路）；把 M-5 的返 0.0 照搬到身边页方法上。
- 验收（一票否决，见 §4.1）：连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全 0、**header 高 67**、首行完整；`nearby header fixed` target=67.0；写回后 +0.5s/+2s/+5s 的 header 高日志三行齐全，且 **+5s 的 header 高仍是 67**；probe (a)/(b)/(c) 的结果 + 修法三选一的选择 + 理由写进结果文件。**验收以 dump 为准，日志 y=0 不算；「粘了 1 秒」不算修好。**

### 1.3 P0-3 蓝卡 hidden=0 复测（退化还是时序，两份 dump 定）

- 病因（§0.1）：REV17 真机我的页 dump（220744 L234）里蓝卡 `BDMineVipPurchasePrivilegeCardView` 是 hidden=0（可见），REV16 同位置（201237 L234）是 hidden=1。VIP 卡藏匿代码本轮未动（REV17 diff 只动了 BHOverlay.m、BHRemoveSweep.m、Tweak.xm），所以更可能是**时序**：dump 在页面刚加载、藏匿动作还没跑到新实例时抓到；或是刷新后新实例尚未藏。**只有一份我的页 dump，无法区分**——REV18 需我的页 dump ×2（间隔 5 秒）复测。
- 做法（先复测，再定性，不许凭空选）：
  1. **我的页 dump ×2（间隔 5 秒）**：进我的页，点红色副球取证一次，等 5 秒，再取证一次。两份 dump 里蓝卡的 hidden 值逐项记进结果文件。
  2. **判定**：若两次蓝卡都是 hidden=0，**定为退化**，查 `updateVipCardHidden:`（`BHRemoveDelegatePatch.m:510-520`，r12_updateVipCardHidden）在新实例上为什么没跑到——对照原版 M-2 行为目标（§0.3：`updateVipCardHidden:` 参数改写 `arg | 开关` 强制 hidden=YES；`updateVipCard` 藏 vipHeaderView），核对：(a) 新实例的 `updateVipCardHidden:` 是否被我们的 replacement 拦到（M-2 entry 日志 `arg=%d -> %d` 是否出现）；(b) 若没拦到，是安装时 `definesSelf` 跳过了新实例的类，还是新实例走的另一条路径（`updateVipCard` / `layoutSubviews`）；(c) 若拦到了但 hidden 仍是 0，是参数改写没生效，还是宿主随后又把它改回可见。**查清再修，不许凭空改。**
  3. **若第二次变回 hidden=1，定为时序**（页面刚加载未藏），**结案**——不修代码，结果文件写明两份 dump 的 hidden 值 + 定性为时序 + 理由。
- 禁止：只有一份 dump 就定性；凭空选退化或时序；没查 M-2 entry 日志就改藏匿代码；把蓝卡 hidden=0 当成“开关没开”写进结果文件（开关状态先核对日志）。
- 验收：我的页 dump ×2（间隔 5 秒）齐全；两次蓝卡 hidden 值逐项写进结果文件；退化/时序的判定 + 证据写进结果文件；若定为退化，根因 + 修法写进结果文件。**8 cell + 蓝卡「不存在」仍是 §1.6 的未闭合项，三假说照旧用日志区分，本条只定蓝卡 hidden 翻转的性质。**

### 1.4 P1 M-1 参数形状比对（REV17 中危；恢复取样前必须补）

- 病因（§0.1）：REV17 中危 M-1——两项校验只落实了一项半。`definesSelf`（:795-801）与返回码校验（:804-808）都已落实；**参数形状未比对**，`enc[1]` / `enc[2]` / 参数段全仓无任何比对代码。宏改 1 启用时，参数形状不符的方法仍会被装上——正是 REV16 闪退那类“签名靠推测”的风险。
- 做法：
  1. **在安装函数里解析 `enc` 的参数段比对 `(id, SEL, NSArray *)`**（`BHInstallSetAllSessionsSampler`，:789-815）：在返回码校验（:804-808）之后加参数形状校验——`enc[1]` 须是 `@`（self）、`enc[2]` 须是 `:`（_cmd）、`enc[3]` 须是 `@`（sessions，`@"NSArray"` 的带引号形式也算符合，写明处理了引号）；三项全符才继续装，任一不符记日志跳过，格式：`[BHRemove] P-A install: -setAllSessions: skip (param shape mismatch enc=%s)`。**只记不校验不许再出现**（铁律 ①）。
  2. **校验结果写进结果文件的存在性三档**：存在性 + `definesSelf` + `typeEncoding` 原文 + **参数比对结论**（四档，缺一不可）。
  3. **补完之前不许把 `BH_ENABLE_PA_SAMPLER` 改 1**（:764 仍是 0）。**P-A 取样器本轮仍默认下线**，编码确认（§1.5）仍是恢复取样的前置条件——本轮只补校验代码，不恢复取样。
- 禁止：只比对返回码就声称“两项校验已落实”；参数形状比对写了却不记日志；补完校验就顺手把宏改 1（恢复取样须等 §1.5 编码确认，下轮再说）。
- 验收：参数形状比对代码位置（文件 + 行号，以新提交 grep 实测为准）写进结果文件；`enc[1]`/`enc[2]`/`enc[3]` 三项比对逐项写进结果文件；`BH_ENABLE_PA_SAMPLER` 仍是 0（二进制 0 取样串，父侧核）；存在性四档齐全。

### 1.5 P1 编码确认（仍无实证；本轮必须拿到）

- 病因（§0.1）：`-setAllSessions:` 的真实类型编码仍无实证——REV16 的安装日志行在崩溃会话的丢失日志和重开会话被截断的头部里；REV17 的设备容器未导出（6 个 `Data/Application/*` 全部 `rg -i 'BHOverlay|ips'` 空）。REV17 验收记录已定：编码确认仍是下轮恢复取样的前置条件，不是本轮的缺项；但 REV18 不能再拖——**本轮必须拿到**。
- 做法：
  1. **Minis 必须让 Arue 导一份从启动开始不截断的完整日志**（启动→进聊天列表 3 次→身边页），**上一轮窗口外的启动段丢了，本轮不许再丢**。完整日志的获取方式：Arue 在设备上打开 Blued 前先清空旧日志（或新装后首次启动即导），从启动第一行开始导到身边页，不要只截尾部 18 秒。结果文件写明完整日志的起止时间、行数、首行是否截断。
  2. **从完整日志读 P-A 安装行记下的类型编码原文**（`BHRemoveSweep.m:806` 记的 `typeEncoding=%s ret=%c` 原文）——确认返回类型是 `v`（void）还是 `@`。编码原文 + 来源（完整日志行原文）写进结果文件。
  3. **或 class-dump Blued 7.50.3 的 `-setAllSessions:`**，直接读方法签名。class-dump 输出原文写进结果文件（第 2 步与第 3 步二选一，写明选了哪个；两个都拿到更好）。
  4. **判定**：确认是 `v`，REV16 崩溃根因证实（void 返回被当成 NSArray* retain），下轮恢复取样按 §1.4 的校验 + void 签名走；确认是 `@`，**重新解释 REV16 崩溃**（先看编码再定修法，不许没证据就改）——结果文件写明重新解释的结论。
- 禁止：窗口内 0 行就写“编码不存在”或“方法不存在”（窗口内 0 行 = 未证实）；用原版 hooo 日志当编码实证（C 级说明，不是实证）；编码没确认就把宏改 1；编码确认了却不写原文 + 来源。
- 验收：类型编码原文 + 来源写进结果文件；`v`/`@` 的判定 + 下轮恢复取样的前置条件写进结果文件；完整日志的起止时间、行数、首行是否截断写进结果文件。

### 1.6 P1 我的页收尾（REV17 真机机制缺口；用已装的区分日志判三假说）

- 病因（§0.1）：我的页 dump（220744，343 行）里 8 个服务 cell + 蓝卡仍在层级里 `hidden=1`——只藏未除。M-3 reload 效应（+5s 检查）：8 个 section 全部 `numberOfItems=0 visibleCells=1`（cv=`0x13abb4e00`）——numberOfItems 已是 0，但仍有 1 个可见 cell（非服务 cell 或 header 残留）。三假说仍未区分：(a) dump 的 collection 与 probe 的不是同一实例；(b) reload 后宿主又重建并重新建了 cell；(c) reload 未实际生效。**8 cell + 蓝卡「不存在」仍是未闭合项**（§1.3 只定蓝卡 hidden 翻转的性质，不替本条结案）。
- 做法（先判再修，**不许盲选**）：
  1. **用 REV17 已装的区分日志判**：(a) 实例指针——reload 日志 `cv=%p`（`BHRemoveDelegatePatch.m:764`）与 dump 里 2 个 UICollectionView 的指针核对，reload 的是不是 dump 里那个 collection；(b) 重建检测——`M-3 cell class` 日志的时间戳（:844，`t=%.3f`）核对 reload 之后是否又有同 indexPath 的 cellForItem 命中（有 = 宿主重建）；(c) 生效检测——reload 后 +1s/+5s 的 `M-3 reload effect`（:774，`numberOfItems` + `visibleCells` + `cv=%p`）核对仍返 0 且 visibleCells 为 0 = 生效、返 1 或 visibleCells 非 0 = 未生效。`other` 调用方用 `BHR12CallerTag`（:720）的栈展开（`caller other bt[%lu]` :736，走 `BHLog`，进文件日志）核对。三组日志的结果写进结果文件，写明三个假设各证实/证伪。**本轮必须用完整日志（§1.5）判，窗口内 0 行先写“窗口内 0 行，未证实”，不许外推。**
  2. **按证据修**：(a) 证实（实例不同）→ 把 reload 的目标改成 dump 里那个 collection 实例（登记时两个实例都记，reload 时两个都触发，或只触发 dump 里那个，写明选了哪个与理由）；(b) 证实（宿主重建）→ 在重建路径上补拦截（`cellForItem` 命中即藏 + 高度 0 已有，查重建后 `numberOfItems` 是否仍返 0，若重建后宿主绕过了我们的 `numberOfItems`，写明绕过点再定修法）；(c) 证实（reload 未生效）→ 查 `reloadData` 的调用方与调用时机（`gR12ScheduleOneShotReload` :752，`[target reloadData]` :765）。
  3. **wallet/other/live 三 cell 高度**：查它们在 `cellForItem` 时仍有高度的原因——是 `sizeForItem` 对这三类返了宿主尺寸，还是它们的尺寸根本不走 `sizeForItem`（走 flow layout 的 `itemSize` 或 estimatedSize）。**不许把目标项改成返 `CGSizeZero`**（铁律；原版 M-3 的做法是高度减缓存值，不是返 CGSizeZero，见 §0.3）；0 高靠 `numberOfItems` 返 0 + reload（M-3 原设计），查清尺寸来源后写进结果文件。
- 禁止：凭空选一个假设写进结论；不加区分日志就动手改 reload 逻辑（区分日志 REV17 已装，本轮是**读日志判**，不是重装）；把目标项改成返 `CGSizeZero`；在 height/cell 回调里调 `cellForRowAtIndexPath:`（REV10 闪退的根因）。
- 验收（一票否决，见 §4.2）：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代——REV15 §4.5 的同一要求，本轮必须做）。

### 1.7 P1 开关恢复全测（REV17 §4.3 未测；「我的服务」key 已修完，本轮只做真机实测）

- 病因（§0.1）：窗口内无 `switch off` / `restored` 行，REV17 §4.3 全项未测。代码侧已修完：新组位 `BHGroupMineService` = 1<<4（`BHRemove.m:21`）、8 个服务 cell 类改映（:66-74，`return BHGroupMineService` :74）、`BHGroupSwitchOn` 分支（:99）、扫藏路径对齐（`BHRemoveSweep.m:396`、return :408）、数据层本来就是 `BHKeyNoMineService`（`BHRemoveDelegatePatch.m:696`，未改）；真机 mark 行 `mask=16`（REV16 分析 §1.5）证明高度路径已生效。
- 做法：**开关恢复逐项重进验证**（全开测完再做，逐项写进结果文件）：关「爱心」重进聊天窗口（两处心形 @378,100 与 @382,2.5 + 键盘心形按钮 @301.5,59 都恢复）；关「身边」重进身边页（三卡片恢复，扫藏恢复 + 高度恢复，两路都恢复）；关「会话卡」不影响三卡片（三卡片仍藏）；关「横幅」不影响三卡片（三卡片仍藏）且不影响爱心（横幅关、爱心开时，两处心形仍藏）；关「通话」看 M-4 嵌套调用恢复 orig（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页（`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt）；**关「我的服务」重进我的页（8 个服务 cell 恢复——本轮特别单测，REV16 修完 key 映射后首次实测）**；关新加的官方账号开关，看服务消息和小蓝情报局的开关门控是否已接线（取样器下线中，过滤器未写，开关关时两会话应**不受影响**——若关开关反而藏了两行，写明是止血带误接线并修掉）；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- 禁止：只改高度路径不改扫藏路径（或反过来）——三路 key 已一致，本轮不许再动映射；把 8 个服务 cell 挂到「横幅」key 上当作修好（换一个错 key 不算修）；没测就写“恢复正常”。
- 验收（一票否决，见 §4.2）：上述 8 项逐项通过，开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:408` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。

### 1.8 P1 面板（REV17 §4.4 未测；只做真机测量，不改代码）

- 病因（§0.1）：REV17 §4.4 全项未测——窗口内无 `present` / `close` / `ballTapped` 日志（Arue 本轮没点主球，只点了 3 次副球取证）。代码侧已修（防抖三入口 + bounce 并行），本轮只做真机测量，**不改面板代码**。
- 做法：点球 4 次取毫秒时间戳（tap 日志 `BHOverlay.m:1620-1621`、present begin :1845、present ok :1900、closed ok :2005），每组只点一下、等 3 秒，记 `tap->open` / `begin->ok` / `tap->ok` 各 4 次；单点不闪关（只点一下、等 3 秒，面板稳定打开不闪关）；连点 3 次不闪关（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；去广 13 球逐个点名截图（「我的服务」与新增「官方号」:587 在列，逐个点名）。`close: debounced` 日志行存在（防抖真实触发过至少 1 次，或写明“复现中无重复关闭动作触发防抖”并给出复现过程）。
- 禁止：没测就改面板代码；凭猜改面板延迟（毫秒时间戳对比必须有）；动 watchdog、拖动手势、分类球、动效。
- 验收（一票否决，见 §4.2）：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。

### 1.9 P1 残留行（REV17 已接线，本轮只做真机验收 + 定性 + 补一句明文日志）

- 病因（§0.1）：`purgeResidual` 已接进 walk（`BHRemoveSweep.m:604`，日志 :605），REV16 中危 M-2 已修好，代码侧验收已过；但 REV17 真机 `purgeResidual` / `purge` 日志 0 行——源码里 `purgeResidual` 只在 purged>0 时才记日志（`BHRemove.m:311/:314`），且 walk 每轮对每个 UITableView/UICollectionView 都调它（:604）。本窗口 sweep 跑了 6 次（fallback 行）且 walk 必然经过外层表/嵌套表——调用路径上必跑，0 行 = **本轮无残留可清（purged=0）**。但函数本身不记「跑了 0 次」，这是**代码路径 + 0 行的推理**，不是日志实证；任务书要的「purge 次数 > 0 或缓存为空的证据」仍缺一句明文。身边页 dump 里 3 个隐藏主表行（`BDNearbyListTableViewCell`，y=557/837/917，`hidden=1`，类与用户行相同，不在任何 sweep 目标表里，身份不明；**本轮位置全变：220724 是 557/157、220726 是 757/917/557、220817 是 721/481/81，且 220726 的 757 处同时存在一个可见行与一个隐藏行**）；聊天列表第 12 行隐藏 cell（y=860）仍在，另新增第 15 行（y=1085）隐藏 cell，身份均未知。
- 做法：
  1. **补一句「purged=0」的明文日志（别再靠推理）**：walk :604-605 只在 purged>0 时记 `walk purge residual %@ = %ld`；加一个 else 分支，purged==0 时也记一行，格式：`[BHRemove] walk purge residual %@ = 0 (缓存为空)`。**只加日志，不改 purge 逻辑**（`BHRemove.m:289-316` 的剔除条件不动）。
  2. **真机验收 purgeResidual**：跑通后按 REV15 §1.6 验收：残留行在缓存里 0 条（日志记 purge 次数：`purge residual total=… remain=…` `BHRemove.m:311/:314`）；`walk purge residual <cls> = N`（`BHRemoveSweep.m:605`）出现（purge 次数 > 0 或 `= 0 (缓存为空)` 的明文，二选一，写明是哪种）。
  3. **三行 + 两 cell 定性**：身边 3 个隐藏用户行与聊天列表第 12/15 行隐藏 cell，用 P-H 取样定性（`BHProbeAdsModel` :852，7 字段逐项记 `is_ads` / `sessionId` + 采样次数）；若是残留行（indexPath 已不在当前数据里），`purgeResidual` 剔除后 dump 里不再出现；若是宿主自藏的当前布局行，写明“宿主自藏，插件不动”并给出模型证据（P-H 取值）；**身份确认前不许扩大隐藏范围**（§3 铁律）。
- 禁止：`purgeResidual` 接了线却不跑（调用点写了但触发条件永远不满足，等于还是死代码）；只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）；补日志时顺手改剔除条件。
- 验收：`walk purge residual` 明文日志出现（purge 次数 > 0 或 `= 0 (缓存为空)`）；3 行 + 2 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）。

### 1.10 P1 F-1 回归（REV17 本轮未测）

- 病因（§0.1）：REV17 真机分析 §3.4——日志内 soulmate 只 1 行（行 98）：`§1.7a GS -soulmate_enable orig=0 -> 0 (key=BHSwitch_no_chat_heart)`——orig 本来就是 0，**没有一次非 0 值被压成 0**，不能证明压制生效。聊天窗口 dump 220754 里输入栏心形 `BDPagView @298,2.5 hidden=1`（1 处）；右上心形本 dump 未出现（与 REV15 的两处不同——可能不是灵魂伴侣聊天，或页面结构不同，未证实）。进出「奔波尔灞_」聊天 3 次本轮无证据。REV15 的 F-1 通过结论**本轮未复测**，REV18 仍需一次进出灵魂伴侣聊天的实测。
- 做法：进「奔波尔灞_」聊天（有真实灵魂伴侣）连续进出 3 次不闪退；soulmate 日志已节流（`BHR16_LOG_SAMPLE` 宏 `BHRev14Soulmate.m:32`，每 100 次记第 1 次），`orig=1 -> 0` 行只在首 100 次内出现——**别当没压**，节流后的首 N 次内可查即为压制证据；开关关恢复行、类型校验跳过行、安装日志照常记（不节流），实测时一并核对。
- 禁止：没进灵魂伴侣聊天就写“F-1 通过”；把节流后的 0 行写成“没压”或“没跑”。
- 验收（一票否决，见 §4.2）：进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。

### 1.11 P1 深圳入口数据层去除（等 5 个候选 selector 存在性结果）

- 病因（§0.1）：深圳入口仍是 hidden 不是去除（身边页 dump 里第二个 `BDNewNavigationTitleView` @69.0：220724 hidden=0（可见）→ 220726 hidden=1 → 220817 hidden=1。**22:07:24 页面刚加载时入口可见，2 秒内被我们的 sweep 藏掉**——hidden=1 的兜底在工作，但数据层去除未做）。探测 `BHProbeShenzhenSource`（`BHRemoveSweep.m:828`，5 个候选 selector 在 :831：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，`BHProbeAll` 末尾调用 :947）在 REV17 窗口内 0 行——先确认探测跑没跑，再做数据层去除。
- 做法：
  1. **先确认探测跑没跑**：以**完整日志**（从启动开始、首行不截断，见 §1.5）为准，核对 `§1.6 probe BDNewNavigationView -…: exists/absent` 5 行是否出现；若完整日志里仍无这 5 行，先查 `BHProbeAll`（:902）的触发（调用方 :483，install-once dispatch_async 块内）与 `BHProbeShenzhenSource` 的调用（:947）是否真的走了，再做去除。**窗口内 0 行先写“窗口内 0 行，未证实”，不许写“探测没跑”或“方法不存在”。**
  2. **存在则数据层去掉该项**：5 个候选里存在的方法，核对方法性质（实例/类方法、`definesSelf`）后写替换（数据层去掉该标题项，sweep 的藏（分 key `BHSweepGatingKey` :396-397，navTitle → `BHKeyNoNearbyAd`；walk 命中 :500（root）/:609（sub）；`isNearbyNavTitle:` 定义 :534）保留作兜底）；不存在写“不存在，不做”并继续 `hidden=1` 兜底。方法名不编，跑通了再写替换。
- 禁止：探测结果没出来就写替换；把 `hidden=1` 当去除写进结果文件；编方法名。
- 验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 1.12 P2 日志节流续做 + 结果文件计数/行号纠正（REV17 L-1/L-2）

- 病因（§0.1）：REV17 结果文件计数错两处（文件表 `BHOverlay.m` 2431→实测 2430、`BHRemoveSweep.m` 952→实测 992）、行号错 6 处、3 处陈旧注释、计数口径未写明未逐个列出。
- 做法：
  1. **计数重算（本轮基数）**：replacement **编译态 18 / 源码态 19 个**（逐个列出：12 个 r12_ + 6 个 r14_ soulmate + 源码态 `r17_setAllSessions` :772——若 §1.4 补完参数比对后计数有变，逐个重算列出，写明增减）；guard **编译态 25 / 源码态 26 个**（逐个列出，含源码态 `gInR17SetAllSessions` :768）；`cellForRowAtIndexPath:` **4 处**（逐个列出）；`BHStoreOrig` 调用点 5 处（:243/:257/:436/:626/:643）；`reloadData` 真实调用 1 处（:765）。
  2. **行号纠正**：去广注释 :580（不是 :581）、MineHeader :364-365（不是「:344 附近」）、purgeResidual :604（不是 :562）、扫藏 key :396/:408（不是 :366）、header fixed :345（不是 :308）、backtrace :127-134（不是 :127-135）、校验 :789-815（不是 :789-816）、空实现 :818-820（不是 :818-819）；删「区」字样；§5 文件表补齐 11 个文件（每行写文件名 + 行数 + SHA-256 前 12 位，以新提交 grep 实测为准）。
  3. **注释更新**：调用点 :480 的注释改成「调下线空实现」（现调的是下线空实现，注释与行为不符）；**恢复 `sessionId==-1` 禁令注释**（或等效文字——4345955 的 `BHRemoveSweep.m:713` 有禁令注释，6f86694 全仓 0 处，本轮恢复）；约束修法成功时更新 `gR16LastWriteY`（`BHRemoveSweep.m:259` 只在 frame 写回路径上更新，约束修法成功时也更新；或写明不更新的理由，二选一）。
  4. **节流计数器 UB/GS 共用（L-7 续，已定不修）**：三个节流计数器按 getter 名分（enable/stage1/stage2），UB 与 GS 共用同一计数器——采样率是「两路合计每 100 次记 1 次」。对 1% 量级的节流目标无实质影响，本轮不修；结果文件写明“不修，理由”。
- 禁止：计数不重算就抄 18/25；行号抄 REV17 结果文件的错数；「区」字样再出现；U+FFFD 乱码再出现；注释与代码打架。
- 验收（P2，非一票否决）：计数与行号逐项与 `6f86694`→新提交的 diff 一致；§5 文件表 11 个文件齐全；注释与代码一致。

## §2 保留 REV17 已做对的部分

REV17 验收属实的部分全部保留（只改 §1 写明的部分，其余不动；行号已按 `6f86694` 重 grep）：

- P-A 取样器默认下线：`BH_ENABLE_PA_SAMPLER 0`（`BHRemoveSweep.m:764`），`#if` 包住全部取样代码（:766-815），`#else` 分支给一个只记一行日志的空实现（:818-820）；`r16_setAllSessions` / `gR16*` 全仓 0 处；`P-A sess` 取样串源码 0 处。**本轮只补 §1.4 的参数形状比对，不恢复取样。**
- 降级版 `r17_setAllSessions`（:772）：`static void` 返回、只读输入数组、不读 orig 返回值、重入分支 bare `return;`、无返回值表达式；`@try/@finally` 成对（`gInR17SetAllSessions` :768）。**本轮不动签名，只补 §1.4 的校验。**
- 两项校验已落实的一半：`definesSelf`（:795-801，`class_copyMethodList` 查本类有无该 selector，无则 skip）与返回码校验（:804-808，`rc != 'v'` 拒装）。**本轮只补参数形状比对（§1.4），不重做已落实的两项。**
- (a) 约束修法：topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）constant 改 0（:243-245），定位按约束的类 + 属性 top + isActive，不用数组下标；frame 只作兜底（:250-255，记 `frameFallback`）。**本轮 (a) 已闭合，不用再碰。**
- contentH 两处拆早返：Sweep 侧（:281-288，`contentH = ch` 后备 + 诊断 :282）；MineHeader 侧（:364-368，记诊断后返回，不静默）。**本轮只修 §1.1 的目标值，不重做拆早返。**
- M-2 修好：`BHR16BacktraceTag`（:127-134）两处 `NSLog` 全改 `BHLog`（:129/:131）；注释改正为「调用点在 `BHSweepFixNearbyHeader` 内部」「前 12 帧各一行」。**本轮不动。**
- L-4 修好：`lastWriteYForThis = 0.0;` 覆写已删；哨兵 −1.0 如实保留（:191，注释写明）。**本轮只补 §1.12 的 `gR16LastWriteY` 更新。**
- F-1 soulmate 状态层：6 个 getter 全 `static int`（`BHRev14Soulmate.m` UB :42/:54/:66、GS :80/:92/:104），orig 以 `int (*)(id, SEL)` 调；安装循环真调 `definesSelf`（:184）+ 类型编码校验（:190），不通过记日志跳过；探测 :160/:162（7 行）；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次），节流点 UB :49/:61/:73、GS :87/:99/:111。**本轮只做 F-1 回归验收（§1.10、§4.2），不重做状态层。**
- M-1 三卡片两路 key 对齐：扫藏 `BHSweepGatingKey` :396、高度组位 `BHRemove.m:19` / 映射 :66-74 / SwitchOn :97，两路 key 都是 `BHKeyNoNearbyAd`；真机 mark 行 `mask=4` 证明高度路径生效。本轮只验收、不重做。
- M-3 reloadData 断桥：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:782`，调度调用 :808）；`gR12ScheduleOneShotReload` :752（`[target reloadData]` :765，全仓唯一真实调用）；武装条件 `gR12ReloadedSections` :692；`BHR12CallerTag` :720 真读 `callStackSymbols` 前 11 帧；`numberOfItems` 回调内无同步 `reloadData`；`r12_cellForItem`（:819）里旧调度点已删。**本轮不重做代码，只做真机验收（见 §1.6 与 §4.2）。**
- M-4 双装同守卫拆分：两 replacement 各有独立 guard（`gIn_r12CallDisplay` :559、`gIn_r12CallShow` :571）与 `@finally`（:569/:581）；安装只剩 :665/:666 各一处；`BHStoreOrig` 仍 5 处（:243/:257/:436/:626/:643），:61 NULL 不占槽逻辑正确。真机 55 行 `orig=1 -> 0`，门控正常。
- 三击仲裁与三击取证已删干净：`triple` / `tap count` 全仓 0 处；`ballTouchUpInside`（`BHOverlay.m:1613`）单击直通 `ballDoBounceAndOpen`（:1644）。
- present 提速：`logCandidates` 包在 `#if DEBUG` 里（定义 :1732、调用 :1842），release 不跑；+0.3s recheck 与 +0.5s log 两次 dispatch 合并为一次（只留 recheck）。
- 毫秒时间戳已就位：ivar :1202-1206；tap 日志 :1620-1621、present begin :1845、present ok :1900、close :2005。
- 13 球：去广 items :571-587（13 项，新增「官方号」:587）；`openGroupAtIndex` :943、for 循环 :977，无截断；半径 :977（`(n >= 7) ? 110.0 : 100.0`）。**§1.8 逐个点名 13 球。**
- 取证球：宏 `BH_ENABLE_DUMP_BALL` :15（=1），全部代码包在宏里；创建 :1488-1489、手势 :1511/:1513、tap :1521、pan :1526、位置 key :1516-1517（与主球分开）；dump 文件名复用 `viewDumpPath` :1524；frame 日志 :1349。
- M-1 爱心开关接管 (b) 路径：日志 :67（key=BHSwitch_no_chat_heart）；`BHSweepHeartView` :75、`BHSweepKeyboardHeart` :417；`BHSweepGatingKey` :396-397 按类分 key（heartHit → no_chat_heart）；walk 分 key：root :507、sub :629；walk 爱心独立判断/恢复 :611-613（开关关时恢复 hidden=NO）。
- M-2 面板计数纠正：`BHOverlay.m:580` 注释已改为 13 项（:977 注释仍写「13 项」，与代码一致）；`9 项` / `9 个开关` 全仓 0 处。
- P-J 旧探测行已删；pj[] 11 项、pk[] 10 项。
- Sweep 旧注释已改写；“每 2 秒重试”全仓 0 处。
- 身边页高度求和恒算 + contentOffset 修正：`BHSweepFixNearbyHeader` :138（求和 :170-183、contentOffset 修正 :332-341、日志 :345）。
- 干净检出可编 + 二进制一致：REV17 干净检出 0 error（`/root/clean17`，21:30:44–21:31:04，结果文件称；验收未独立复现，见 §0.1 L-3）；父侧二进制核查全过（见 §0.0）。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证已拿掉**（主球三击仲裁与三击取证全部删除，取证只走副球）。
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13/REV14/REV15/REV16/REV17 全部禁令 + 本轮新增 3 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13/REV14/REV15/REV16/REV17 六轮前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。**引用验收记录的行号先复核一遍再引用**（验收记录的行号仍可能随文件改动位移，不许盲抄）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV17 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边装饰性 PAG 不在心形谓词内，心形只认位置 + 父链谓词（`R12PagHeartDidChangeSuperview`，位置容差 @378,100 ±6、@382,2.5 ±4 + super 链过滤）。
- **禁在身份确认前扩大隐藏范围**：身边 3 个隐藏用户行 + 聊天列表第 12/15 行隐藏 cell 先记模型再决定（§1.9、§1.11），确认前不许加新隐藏目标。
- **禁动 072 与面板结构**：watchdog、悬浮球、分类球、动效一律不动；**本轮例外：§1.8 只做真机测量（不改面板代码）。**
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。**`BHStoreOrig` 已存在不覆盖 + NULL 不占槽**（F-2 的教训 + REV14 §1.10 的潜伏修法：槽里已有值时不许覆盖，记一行日志说明跳过覆盖；imp 为 NULL 时不占槽，允许后来的真 orig 写入）。
- **新 key 必须先有 `#define` 再引用**（F-1 的教训）：任何新开关 key，先在 `BHSettingsKeys.h` 加 `#define`，再在代码里引用；引用了未定义的宏即不可交付。
- **开关关必须调 orig 恢复**（F-3 的教训）：任何 replacement 的关开关分支必须调 orig 原样返回，不许直接返 0.0 / nil / 默认值冒充恢复；orig 为 NULL 时返默认值并记一行日志说明 orig 缺失。
- **推送源码树必须从干净检出可编译，二进制字符串必须与源码一致**（F-1 的教训）：编译前 `git clone` 新目录，不用本地改过的树；编出的 dylib 里 `strings` 必须能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清，不许再写“d27c83a（代码）+ 构建产物提交”同款含糊话。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。**入口日志为 0 时只查安装、不准改函数体。**
- **同一修法最多两轮**：同一方法同一修法改两轮还不行就换思路，从第一性原理找最本质原因（Arue 2026-12-02 铁律）。
- **写 replacement 前先核 `objc_meta.txt`**：方法存在性、所属类、实例/类方法性质先核对再写。
- **旧 tag 文案清零**：全仓库 grep `074R17` 应为 0 处（`kBHBuildTag` 与 Tweak.xm 注释一并改成 `074R18`；若有历史注释提及 074R17，列出并写明是历史引用）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R18 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.11 只采数据；证实后的轮次再写。**本轮 §1.4/§1.5 的取样器下线中，过滤器更不许写。**
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编第三种方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。
- **不许谎报已删 / 已下线**：声称删掉的代码必须全仓 grep 为 0 处；声称下线的 timer 必须全仓 grep 无创建点；声称改掉的注释必须与代码一致；**声称改掉的日志 key 必须与实际门控的 key 是同一个**（M-1 的教训）。
- **不许凭猜改面板延迟**（§1.6 的教训）：没上毫秒时间戳（ball tap / present / verify / close 四处）就动手改，视为没做；改完必须有改前改后的毫秒时间戳对比。
- **新 replacement 写之前先核类型编码**（F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名；**安装前查 `definesSelf`**（L-5 的教训）：继承来的方法只探不钩。
- **两条藏匿路径必须用同一个开关 key**（M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展：我的页服务 cell 的 sweep 藏行、高度归零、数据层 `numberOfItems` 三路 key 必须相同（REV16 已修完，见 §2）。**
- **防抖必须覆盖全部关闭入口**（M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致。
- **y=109 不许只改 frame 就声称修好**（M-2 的教训）：必须先核对约束来源，给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。
- **服务消息/小蓝情报局的过滤谓词必须由 P-A 取样定，不许写 `sessionId==-1` 或任何未取样的谓词**（§1.2 的教训）：取样前写过滤器即不可交付；谓词的字段 + 值 + 样本数 + 反例检查必须写进结果文件；原版 M-1 的 `sessionId==-1` 只作对照，不作谓词。
- **新开关 key 先 `#define` 再引用，错 key 复用即不可交付**（REV13/REV14 的教训）：把目标挂到「横幅」/「会话卡」key 上当作修好，视为没修。
- **白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（REV13/REV15 两轮的教训）：嵌套表 y、header 高度、首行完整，一律以 dump 为准；日志的 `nested.frame` y 值、contentOffset 修正值只作辅助，不许单独作为“修好”的证据；窗口内 0 行先写“窗口内 0 行，未证实”，不许外推为“没跑过”或“不存在”。
- **我的页机制缺口先加日志区分三个假设再修，不许凭空选**（§1.6 的教训）：(a) 实例不同 / (b) 宿主重建 / (c) reload 未生效，三个假设的证实/证伪必须写进结果文件；只修其中一个而不写另外两个的判定结果，视为没做。
- **soulmate 日志节流不许动功能逻辑**（§1.10 的教训）：节流只改日志调用；getter 返回值、orig 调用、重入守卫、安装逻辑任一处动了，视为功能回归，必须重做 F-1 回归验收。
- **本轮新增 ①：replacement 返回类型必须与真实方法类型编码一致，安装前校验、不符拒装——只记不校验不许再出现**（REV16 闪退的直接放行者）：`method_getTypeEncoding` 的返回值必须比对（返回码 + 参数形状），只记日志不比对 = 没核对；校验缺失一律按致命处理，不许再定中危、不许再写“签错概率低”；“纯透传”不是免校验的理由——返回类型错配时，ARC 会对 void 调用后的 x0 垃圾做 retain，透传本身就是致崩路径。
- **本轮新增 ②：取样读输入数组，不读返回值**（M-1 原版从不用返回值）：任何取样器只读传入的 `sessions` 参数，不许调 orig 拿返回值再读；函数体内不许出现对 orig 返回值的赋值 / `.count` / 快速枚举 / retain。
- **本轮新增 ③：P-A 取样钩子在编码确认前默认下线**（REV16 闪退的教训）：编码未确认、两项校验未补齐之前，取样器不装；降级版（只记 entry 不做 KVC）也须先确认编码再装，不许先装后确认。
- **本轮新增 ④：contentH<=1 不许直接 return**（REV16 白块的截断点）：`BHSweepFixNearbyHeader` :281-288 与 `BHSweepFixMineHeader` :364-368 两处，算不出来时改为重试/后备 + 记诊断日志，不许静默放弃。
- **本轮新增 ⑤：(a) 约束问题用约束修法，不许再写 frame.y=0**（REV16 真机已证实 (a)）：topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）改 constant 或停用；frame 写 0 会被布局引擎推回来，再写就是同一修法第三轮（铁律：同一修法最多两轮）。
- **本轮新增 ⑥：白块验收以 dump 为准**（REV13/REV15/REV16 三轮的教训）：嵌套表 y、header 高度、首行完整，一律以 dump 为准；`nearby header fixed` 日志只作辅助，不许单独作为“修好”的证据。
- **本轮新增 ⑦：崩溃验收第一关不过不许往下做**（REV16 闪退的教训）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做；结果文件不许把“白块修了”写在“启动不崩”前面。
- **本轮新增 ⑧：目标值算坏时用 contentSize 兜底**（REV17 真机已证实 (ii)）：ch < 1.0 时目标高必须取 contentSize，不许让目标值变成 1.0；sumH 求和时自动高度（rowHeight ≤ 0）不许直接取 −1.0 参与求和——−1.0 是 `UITableViewAutomaticDimension` 的哨兵值，不是高度；守卫写反（`beforeCS.height < ch`）不许再出现。
- **本轮新增 ⑨：header 高度修法先定位再选，不许只写 frame 就声称修好**（REV17 真机已证实写回不粘住）：写回后 +0.5s/+2s/+5s 记 header 高、probe header 约束清单、probe 宿主方法返回值/调用时机，三选一按 probe 结果；frame 写回只作兜底，不许当主修法；凭空选 (1)/(2)/(3) 其中一个，视为没做。
- **本轮新增 ⑩：写回后 +5s 的 header 高必须仍是目标值，「粘了 1 秒」不算修好**（REV17 真机：刷新结束后写回只粘约 1 秒且无 dump 证实）：本轮验收必须有写回后 +5s 的 header 高仍是 67 的日志 + 3 份 dump，缺一不可；结果文件不许把“粘了 1 秒”写成“修好了”。

## §4 验收标准（一票否决项：4.0 → 4.1 → 4.2 → 4.3，任意一项不过即不可交付；P-A 谓词数据仍为“待取样器稳定运行后定”，不许写已定）

### 4.0 启动不崩 + 进聊天列表 3 次不崩（一票否决，**本轮第一关**）
- 启动 10 秒不崩（无 EXC_BAD_ACCESS / SIGSEGV / SIGABRT / 栈溢出 / 卡死）；进聊天列表 3 次不崩（从首页点进聊天列表，再返回，再进，3 次循环）；**3 次都要有 dump 或明确的 tab 点按 + 日志佐证**（REV17 只有 2 次 dump + 1 次 tab 点按，本轮不许再缺）；`074R18` 启动日志行（`build=074R18-20261208`）出现；崩溃日志无新增。
- **完整日志**：本轮真机测试必须导一份从启动开始不截断的完整日志（启动→进聊天列表 3 次→身边页），起止时间、行数、首行是否截断写进结果文件；上一轮窗口外的启动段丢了，本轮不许再丢。
- **第一关不过不许往下做**（§3 新增铁律 ⑦）；结果文件不许把“白块修了”写在“启动不崩”前面。

### 4.1 白块（一票否决）
- 连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全是 0、**header 高 67**、首行完整可见；`nearby header fixed` 日志 target=67.0（`headerH=277.0->67.0 target=67.0`）；fallback 诊断行变成 `contentH=67.0 -> ch=67.0`（或 ch=67，容差 ±1.0）；`nearby y still 109` 行 0 次（或出现后 1 秒内回 0）。
- 写回后 +0.5s/+2s/+5s 的 header 高日志三行齐全，且 **+5s 的 header 高仍是 67**；probe (a)/(b)/(c) 的结果 + 修法三选一的选择 + 理由写进结果文件；sumH 求和修法选了 (a)/(b) 哪一个 + 理由写进结果文件；`nested.frame` 的高回到 67 级（塌陷断掉）。
- 验收以 dump 为准（§3 新增铁律 ⑥、⑩）。

### 4.2 我的页 / 蓝卡 / 开关恢复 / 面板 / F-1 / 残留行 / 深圳入口（一票否决）
- 蓝卡：我的页 dump ×2（间隔 5 秒）齐全；两次蓝卡 hidden 值逐项写进结果文件；退化/时序的判定 + 证据写进结果文件；若定为退化，根因 + 修法写进结果文件。
- 我的页：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代）。
- 开关恢复：关爱心/关身边/关会话卡/关横幅/关通话/关我的VIP/关我的服务逐项重进验证（见 §1.7）；开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:408` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。
- 面板：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。
- F-1：进「奔波尔灞_」聊天连续进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。
- 残留行：`walk purge residual` 明文日志出现（purge 次数 > 0 或 `= 0 (缓存为空)`）；3 行 + 2 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）。
- 深圳入口：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 4.3 干净检出 + 行号 grep（一票否决）
- 编译前 `git clone` 新目录，不用本地改过的树；编译完成 0 error；编出的 dylib 里 `strings` 能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清（三句话）。
- 结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号与 `6f86694`→新提交的 diff 一致；**行号错 1 处即不可交付**（REV12 的教训）。
- 计数口径（本轮基数）：replacement 编译态 18 / 源码态 19 个（逐个列出）；guard 编译态 25 / 源码态 26 个（逐个列出）；`cellForRowAtIndexPath:` 4 处；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）。
- 旧 tag 文案清零：全仓库 grep `074R17` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）。

### 4.4 P-A 谓词数据（不验收“已定”，只验收“已取样”）
- P-A 谓词数据仍为**“待取样器稳定运行后定”**，不许写已定；取样器下线中，本轮**不验收谓词**；本轮只验收 §1.4 的参数形状比对代码 + §1.5 的编码原文 + 来源。
- **不许写 `sessionId==-1` 或任何未取样的谓词。**

### 4.5 验收清单（按 §1 条目逐条打勾；未测写未测，不许写“通过”）
| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | fallback 诊断 `contentH=67.0 -> ch=67.0`；`nearby header fixed` target=67.0；dump 里 pills 可见、首行完整；sumH 修法 (a)/(b) 选择 + 理由 | |
| 1.2 | 3 份 dump 嵌套表 y 全 0、header 高 67、首行完整；写回后 +0.5s/+2s/+5s 日志三行齐全且 +5s 仍是 67；probe (a)/(b)/(c) 结果 + 修法三选一选择 + 理由 | |
| 1.3 | 我的页 dump ×2（间隔 5 秒）；两次蓝卡 hidden 值；退化/时序判定 + 证据；若退化则根因 + 修法 | |
| 1.4 | 参数形状比对代码位置；`enc[1]`/`enc[2]`/`enc[3]` 三项比对；`BH_ENABLE_PA_SAMPLER` 仍是 0；存在性四档齐全 | |
| 1.5 | 类型编码原文 + 来源；`v`/`@` 判定 + 下轮恢复取样前置条件；完整日志起止时间、行数、首行是否截断 | |
| 1.6 | reload 后 5 秒 dump 里 8 cell + 蓝卡不存在；三假说判定；wallet/other/live 尺寸来源；划到底实测 | |
| 1.7 | 8 项开关恢复逐项通过；`switch off` / `restored` 日志；三路 key 一致 grep | |
| 1.8 | 点球到 present ≤0.5s、ring ≤1s（4 次全过）；单点不闪关；连点 3 次不闪关；收起 ≤0.5s；13 球逐个点名 | |
| 1.9 | `walk purge residual` 明文日志；3 行 + 2 cell 定性；当前布局行无隐藏占位 | |
| 1.10 | 进出「奔波尔灞_」聊天 3 次不闪退；`orig=1 -> 0` 首 100 次内出现；6 getter 全 `static int` | |
| 1.11 | 深圳入口去除或 hidden=1（写明哪种）；5 个候选 selector 存在性逐条 | |
| 1.12 | 计数重算 + 行号纠正 + 注释更新（:480 注释、`sessionId==-1` 禁令注释、`gR16LastWriteY` 更新） | |

## §5 交付（结果文件写到 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev18.md`，Minis 执行完立即推 GitHub，不等审查；成品包等父侧验过再交付）

- **逐条回应 §1**：每条写「做了什么 / 代码位置（文件 + 行号，以新提交 grep 实测为准）/ 日志或 dump 证据 / 验收结果」；没做的写「没做」+ 原因，不许写“已完成”冒充。
- **行号复核**：结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号错 1 处即不可交付。
- **计数口径**：replacement 编译态 18 / 源码态 19 个、guard 编译态 25 / 源码态 26 个为本轮基数（逐个列出，写明口径；若 §1.4 补完参数比对后计数有变，逐个重算列出，写明增减）；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）；计数不重算就抄 18/25，视为没做。
- **探测项四档**：存在性 + `definesSelf` + `typeEncoding` 原文 + **参数比对结论**，逐条写（`§1.7a probe`、`§1.6 probe`、`§1.2 probe` 三类）；窗口内 0 行先写“窗口内 0 行，未证实”，不许外推为“没跑过”或“不存在”。
- **写法诚实**：没做的写「没做」+ 原因；未测的写「未测」+ 原因；不确定的写「未证实」+ 缺什么证据；**不许写“已完成”冒充、不许把日志的 y=0 当修好的证据、不许把 `hidden=1` 当去除写进结果文件、不许写 `sessionId==-1` 或任何未取样的谓词、不许把“粘了 1 秒”写成“修好了”。**
- **§5 文件表补齐 11 个文件**（REV16 漏了 `BHOverlay.h` 与 `BHRemove.h`，REV17 已补齐，本轮照旧）：`BHOverlay.m`、`BHOverlay.h`、`BHRemove.m`、`BHRemove.h`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHRev14Soulmate.m`、`BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`Makefile`——每行写文件名 + 行数 + SHA-256 前 12 位（以新提交 grep 实测为准）。
- **提交口径按 §0.0 写清**（三句话：代码提交是否含构建产物、树内产物 SHA、TanTa 干净检出产物 SHA；树 SHA 声称须写明计算方法或删除）。
- **本轮新增铁律 ⑧⑨⑩ 的验收证据**：目标值 67 的 fallback 诊断 + header fixed target=67.0（⑧）；probe (a)/(b)/(c) 结果 + 修法三选一选择 + 理由（⑨）；写回后 +5s 的 header 高仍是 67 的日志 + 3 份 dump（⑩），逐项写进结果文件。
- **本轮新增的验收证据**：参数形状比对代码位置 + 三项比对结论（§1.4）；类型编码原文 + 来源（§1.5）；完整日志的起止时间、行数、首行是否截断（§1.5）；我的页 dump ×2 的蓝卡 hidden 值（§1.3）。

## §6 未闭合清单 + 安装指引（大白话）

### 未闭合清单（本轮结束后仍可能剩下的，写进结果文件 §6）
- P-A 谓词数据：取样器下线中，谓词未定；待编码确认 + §1.4 校验补完、下轮恢复取样稳定运行后定（下轮再写过滤器）。
- 服务消息 / 小蓝情报局：本版仍在（取样器下线中，谓词未定）；REV15 已定位行 5 / 行 8，P-H 取样后定谓词。
- 我的页：三假说判定结果（§1.6）若证实 (b) 宿主重建，重建路径拦截可能留到下轮。
- 深圳入口：5 个候选 selector 存在性结果（§1.11）若全不存在，写“不存在，不做”并继续 hidden=1 兜底。
- 同城活动 / 动态类名：仍无证据，待 dump。
- SuperCall：`BDSuperCallBannerView4` 仍 0 个 dump 实例，未验证。
- 3 个空 plain cell：未归零（REV15 遗留，见 §0.2）。
- `estimatedHeightForRowAtIndexPath:`：未补（REV15 遗留）。
- `gridDataSources`：未用（REV15 遗留）。
- VC2 约束手术：未做（REV15 遗留）。
- 192104 官方账号文章页的 owner：未证实（REV15 遗留）。
- 聊天列表第 12 行（y=860）与第 15 行（y=1085）隐藏 cell：本轮 §1.9 定性后若身份仍不明，留到下轮。
- 身边 3 个隐藏用户行：本轮 §1.9 定性后若身份仍不明，留到下轮。
- soulmate 节流计数器 UB/GS 共用（L-7）：本轮不修，已写明理由。
- contentOffset 补偿钳制问题：随 §1.2 header 修法一并复核，若 header 修好后补偿仍被钳制挡住，留到下轮。

### 安装指引（大白话，给 Arue 的话）
- 设备当前是 **REV17**（第一关已过、不闪退）→ **直接装 REV18（不要先回滚）**；REV18 若闪退回滚 **REV15**；REV16/REV14/REV12/REV10/REV9 都禁装，别碰。
- 先测**启动 10 秒不崩 + 进聊天列表 3 次不崩**，再测白块；取证改用**红色副球**（点一下就出 dump，别点主球三击——主球三击已拿掉）。
- **这次日志要从启动开始导**：打开 Blued 之前先把旧日志清掉，启动→进聊天列表 3 次→身边页，一整份从头导回来，别只截尾巴——上轮启动那段就是这么丢的。
- 白块这么测：进身边页看「在线」下面那块白还在不在；**刷新一次、滚一下**再看，**身边页 dump 要 3 份、间隔 5 秒**（刷新后 + 滚动后都要有）；我的页 dump 要 **2 份、间隔 5 秒**（看蓝卡那张卡到底藏没藏住）。
- 服务消息 / 小蓝情报局**本版仍在**（取样器下线中，谓词未定），别指望这版去掉；白块修没修好以 dump 为准，眼睛看 + 副球 dump 一起发回来。
- 装完先别急着测别的：启动 10 秒不崩、进聊天列表 3 次不崩，这两关过了再往下测；有一关不过就停手，把日志和 .ips 发回来，别硬测。
- 日志认这几行：`build=074R18-20261208`、`P-A sampler disabled`、`nearby contentH<=1 fallback: contentH=67.0 -> ch=67.0`、`nearby header fixed: headerH=277.0->67.0 target=67.0`、`nearby header persist(+0.5s/+2s/+5s)` 三行、`nearby y109 constraintFIX:`（这轮不应该再出现，y 已经是 0 了）。
