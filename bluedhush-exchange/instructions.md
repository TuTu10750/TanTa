# 任务 074 REV17 · 修 REV16 新致命闪退 + 白块 (a) 约束级修法 + contentH<=1 早返

- task_id: 074 REV17 · build tag `074R17-20261208`
- 基线：Ai-TuTu 提交 `4345955`（074 REV16 代码提交，父提交 `6591c7b`）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev17.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV15（REV16 已禁装，见 §0.4）

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的规矩 + 行号铁律（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。

行号铁律（REV12/REV13/REV14/REV15/REV16 五轮前科，见 §0.1）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV16 结果文件 §5 表 23 行里实测对 17 行、错 6 行（replacement 18→实测 19、guard 25→实测 26、`cellForRowAtIndexPath:` 5→实测 4、`BHR12CallerTag` 写「:708 区」实测 :720、P-A 安装写 :757-768 实测 :756-768、contentH 写 :242-256 实测 :240-252），本轮起草分身已对 `4345955` 逐项 grep 实测（见 §0.3 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**凡引用 REV16 验收记录的行号，先以 `4345955` 复核一遍再引用**——验收记录本身写对的部分可以直接引，但它的行号仍可能随文件改动位移，不许盲抄。

**提交口径（REV13/REV14/REV15/REV16 四轮的教训，本轮不许再写错）：** `4345955` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；REV16 结果文件称工作树产物 dylib `9096e4f5d68f`（261,752 B）、TanTa 归档的干净检出产物 dylib `f8386a20f808`（261,752 B），父侧二进制核查已证实 TanTa 三件套与结果文件一致（deb `79665ba52470…` 78,524 B、dylib `f8386a20f808…` 261,752 B、plist `8c97ffce…` 76 B，Mach-O arm64，tag `074R16` ×1、`074R10–074R15` ×0，deb 内 dylib SHA = 独立 dylib SHA）。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`）。结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。**树 SHA 的断言要么写清计算口径（算的是哪个目录、含不含 tree 条目、排序规则、用的什么命令），要么删掉**——REV14 的无口径树 SHA 已证明无法复现，本轮不许再写同款无口径断言。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（REV13 M-4 的教训，已修，本轮保留）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；写 replacement 前先核 objc_meta.txt。
- **新 replacement 写之前先核类型编码**（REV15 铁律，F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名。**本轮升级为铁律 ①：只记编码不校验 = 没核对，等于直接放行——REV16 闪退就是这么放行的。**
- **继承来的方法不许钩**（REV15 铁律，L-5 的教训）：安装前查 `definesSelf`（该类自己是否实现了该方法），继承来的方法只探不钩；`method_setImplementation` 改到超类方法会影响全部子类。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 3 个隐藏用户行 + 聊天列表第 12 行隐藏 cell 先记模型再决定）；不许动 072 与面板结构（§1.5 只做真机测量、不改代码；§1.2 新开关进面板除外）；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**（REV15 铁律，M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展到我的页服务 cell**：sweep 藏行、高度归零、数据层 `numberOfItems` 三路的门控 key 必须相同（REV16 已修完，见 §2）。
- **防抖必须覆盖全部关闭入口**（REV15 铁律，M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致；只给其中一条加防抖等于没堵住闪关。
- **y=109 不许只改 frame 就声称修好**（REV15 铁律，M-2 的教训）：必须先核对约束来源（constraints / translatesAutoresizingMaskIntoConstraints / KVO / 回溯），给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。**本轮已定 (a)：见 §0.1，修法改成约束级（§1.2），frame.y=0 不许再当修法。**
- **白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（REV16 新增铁律）。
- **崩溃验收第一关不过不许往下做**（本轮新增铁律 ⑦）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做。

### 0.1 REV16 验收结论 + REV16 真机结论（本轮的全部缺陷输入）

**REV16 验收记录（`rev16-verification-summary.md`，2026-12-08 20:10；Verdict：条件交付）**：0 致命，2 中危，7 低危。REV15 的 2 中危已在代码侧修好（y109 caller 探针改写、purgeResidual 接线）；F-1 soulmate 状态层未动且逐行复核仍成立；新装的 P-A 取样钩子自称“纯透传”，验收据此定中危不致命。**这个定级被真机推翻了，见下条纠正。**

- **验收定级纠正（REV16 M-1：中危 → 致命根因）**：验收记录把 `BHInstallSetAllSessionsSampler`（`BHRemoveSweep.m:756-768`）缺 definesSelf + 类型编码只记不校验定为中危，理由是“钩子本身是纯透传（调 orig、原样返回、不改数组），签错概率低”。**这个理由在 ARC 下不成立**：replacement 声明成 `NSArray *` 返回，而真实方法返回 void 时，ARC 会在调用后对 x0 做 `objc_retainAutoreleasedReturnValue`——void 调用后 x0 里残留的垃圾被当成对象 retain，直接读坏 class bits 触发 EXC_BAD_ACCESS。所谓“纯透传”在返回类型错配时根本不是透传，是致崩。**REV17 起，任何新 replacement 的类型编码校验缺失一律按致命处理，不许再定中危、不许再写“签错概率低”。**
- **中危 M-1（§1.2：P-A 取样钩子安装时既没查 `definesSelf`，也没校验类型编码——只记了原文）**：安装代码只做类存在 → 方法存在 → 记 `typeEncoding` 原文（:763）→ 已 patch 检查（:765）→ 存 orig（:766）→ `method_setImplementation`（:767）。`definesSelf` 在 `BHRemoveSweep.m` 全文件 0 处；`method_getTypeEncoding` 全文件只在 :762 出现一次，且只记日志不比对。结果文件 §3 自查表把「记原文」写成「核对」，以偏概全。→ §1.1。
- **中危 M-2（§1.1：y109 backtrace 的 12 行栈帧走了 `NSLog`，进不了 `BHOverlay.log`）**：`BHR16BacktraceTag`（`BHRemoveSweep.m:125-133`）用 `NSLog` 打 `y109 backtrace depth=`（:127）与 `y109 bt[0..11]`（:129）共 12 行；`BHLog` 才是既写 `NSLog` 又写 `Documents/BHOverlay.log` 的入口（`BHOverlay.m:71`）。调用点在 `BHSweepFixNearbyHeader` 内部 :223，不在 walk（:123-124 注释写错）。→ §1.2。
- **低危 L-1（结果文件计数与行号错误，共 6 处——第五轮重演，且这次计数本身错了两处）**：replacement 结果文件写 18 个，实测 **19 个**（12 r12_ + 6 BHR14_ + 新增 `r16_setAllSessions` :733）；guard 写 25 个不变，实测 **26 个**（+ `gInR16SetAllSessions` :716）；`cellForRowAtIndexPath:` 写 5 处，实测 **4 处**；`BHR12CallerTag` 写「:708 区」，实测 :720 且含禁用「区」字；P-A 安装写 :757-768，实测 :756-768；contentH 写 :242-256，实测 :240-252。§5 文件表只列 9 个文件，漏 `BHOverlay.h` 与 `BHRemove.h`（未改、同 SHA）。→ §1.9。
- **低危 L-2（结果文件编码损坏）**：§1.2 标题含 2 个 U+FFFD 替换字符（`EF BF BD` ×2，应为 `P-A`）。→ §1.9。
- **低危 L-3（注释陈旧，共 3 处）**：`BHOverlay.m:581-582` 与 `:977` 注释仍写「去广分类 12 项」——面板已是 13 项（新增「官方号」:587）；`BHR16BacktraceTag` 上方注释（:123-124）把调用点写成 walk，实际在 `BHSweepFixNearbyHeader` 内部 :223。→ §1.9。
- **低危 L-4（§1.1 探针：`last-write` 恒记 0.0，首轮观测失真）**：探针块里 `lastWriteYForThis` 从表里读出后，在记日志前被无条件覆写成 `0.0`（:196）；表里只在写回成功时才记值（:232，写的值恒为 0.0），「从没写过」时表里是 −1.0 哨兵，日志仍会写成 0.0——第一轮观测会谎称「上次写过 0」。→ §1.2。
- **低危 L-5（§1.2：结果文件「读不到记 absent」与代码不符）**：`gR16SampleDesc`（:719-731）对 9 个字段先 `respondsToSelector`，不响应就 `continue` 跳过——字段名根本不出现在描述串里；只有 KVC 抛异常才记 `<kvc-threw>`。代码里没有 `absent` 字样。→ §1.9。
- **低危 L-6（干净检出未独立复现，与 REV15 L-4 同款）**：结果文件称 `/root/clean16` 19:58:54 0 error、20:01 推送；验收方无沙箱编译，未独立复现；但时序自洽（提交 19:58:22 → 编译结束 19:58:54 → 推送 20:01），干净 dylib `f8386a20f808` ≠ 工作树 `9096e4f5d68f`，树 SHA 只断关系层，写法合规。→ §4.3。
- **低危 L-7（§1.7 节流计数器 UB/GS 共用，可忽略）**：三个节流计数器按 getter 名分（enable/stage1/stage2），UB 与 GS 共用同一计数器（如 `gR16LogTickEnable` 同时被 UB enable :49 与 GS enable :87 递增）——采样率是「两路合计每 100 次记 1 次」，不是「每路每 100 次记 1 次」。结果文件 §5 表只列 UB 的 3 个节流点（:49/:61/:73），GS 的 3 个（:87/:99/:111）只在正文里。→ §1.9（可选）。

**REV16 真机测试分析（`rev16-test-analysis.md`，244 行，2026-12-08 20:13；证据：Arue 20:13 反馈 + 3 份 dump + 1 份日志 + 1 份 .ips）**：

- **P0 新致命——闪退已定性，根因已定位到函数**：启动后约 3 秒主线程崩溃，.ips（`Blued-2026-12-08-201217.ips`，procLaunch 20:12:12.6857，captureTime 20:12:15.7373）证实 EXC_BAD_ACCESS / SIGSEGV，KERN_INVALID_ADDRESS at `0x000002e9f9401008`；崩溃帧 `objc_retain +16`，下一帧就是我们 dylib 里的 `r16_setAllSessions`（+147392，0x23FC0，`BHRemoveSweep.m:733` 本体）；崩溃点是调完 orig 后 `objc_retainAutoreleasedReturnValue` 对返回值做 retain——真实 `-setAllSessions:` 返回 void，我们的 replacement 却声明成 `NSArray *`，ARC 把 void 调用后 x0 里残留的垃圾（`-[__NSArrayI dealloc]` 里的代码地址，x0=`0x19dafd29c`）当对象 retain，直接读坏 class bits。取样循环、9 字段 KVC、soulmate、sweep 全在崩溃点之后，一次没跑到，已排除。**直接致崩 = 返回类型错配；M-1 缺的两项校验里，类型编码只记不校验是直接放行者，definesSelf 缺失只是加重嫌疑。** 崩溃的就是交付的 REV16 dylib（.ips usedImages[25] uuid `4c4c44ae-5555-3144-a11f-90d82667b36d` 与归档 dylib LC_UUID 完全一致）。未竟的确认：真实方法的类型编码尚未拿到（安装日志行在崩溃会话的丢失日志和重开会话被截断的头部里；`~/workspace/bluedhush-work/classes.json` 与 `bl_calls.jsonl` 里没有 `setAllSessions` 条目）。→ §1.1。
- **P0 白块还在**：身边页 dump（201223/201233，各 1,852 行）里嵌套表 y 仍 109.0、header 高仍 277、首行内容 y 仍 277。sweep 每轮都跑到内容高计算，但 14 次全在 `contentH<=1` 早返（:252）被堵死，`nearby header fixed` / `nearby y still 109` 0 行——是「跑到了但早返」，不是「没跑到」。**y109 probe 给出的约束清单证明 (a)**：topFix 上一条 MASLayoutConstraint 把嵌套表顶边钉在 109.0（active=1），frame 写 0 会被布局引擎推回来。backtrace 走了 NSLog，文件里拿不到——验收 M-2 的预言应验了，但 (a) 不需要 backtrace 也能定。→ §1.2。
- **REV16 条件交付的其余验收项**：M-4 调用模块门控正常（182 行 `orig=1 -> 0`）；我的页 8 cell + 蓝卡仍在（只藏未除）；F-1、面板、开关恢复、P-A 取样数据本轮全部未测（用户没进灵魂伴侣聊天、没点主球、没关开关、重开会话没进聊天列表；崩溃会话的日志已丢）。
- **日志窗口局限（全文通用）**：`BHOverlay-742b8df8.log` 只有 20:12:21–20:12:41 约 20 秒，首行截断（中段开头），属于**重开后**的会话；崩溃会话的日志已丢，.ips 是它的唯一记录。**窗口内 0 次 ≠ 功能没跑过**，下文凡写“窗口内 0 次”都只陈述窗口内计数，不外推。本轮任务书要求：探测类结论（深圳 5 个 selector、P-A 存在性、类型编码）必须以**完整日志**（从启动开始、首行不截断）为准，窗口内 0 行先写“窗口内 0 行，未证实”，不许写“没跑过”或“不存在”。

### 0.2 REV16 缺陷承接（逐条落点，不许漏）

| 缺陷 | 等级 | 落点 |
|---|---|---|
| F-0 REV16 新致命闪退：`r16_setAllSessions` 返回类型错配（`NSArray *` vs 真实 void），启动 3 秒主线程 EXC_BAD_ACCESS | **致命（本轮第一）** | §1.1 |
| M-1 P-A 安装缺 definesSelf + 类型编码只记不校验（直接放行者） | 中危 → 本轮按致命标准修 | §1.1 |
| M-2 y109 backtrace 走 NSLog，进不了 `BHOverlay.log`；注释把调用点写错（walk vs `BHSweepFixNearbyHeader` 内部 :223） | 中危 | §1.2 |
| L-1 结果文件计数/行号错 6 处（replacement 19、guard 26、cellForRow 4 处）+ §5 文件表漏 2 个文件 | 低危（并入 §1.9/§5） | §1.9、§5 |
| L-2 结果文件 U+FFFD 乱码 2 处（「P-[U+FFFD]」） | 低危 | §1.9 |
| L-3 注释陈旧 3 处（面板「12 项」已是 13 项、backtrace 调用点） | 低危 | §1.9 |
| L-4 `last-write` 恒记 0.0（−1.0 哨兵被覆写） | 低危 | §1.2 |
| L-5 「读不到记 absent」与代码不符（代码静默跳过） | 低危 | §1.9 |
| L-6 干净检出未独立复现 | 低危 | §4.3 |
| L-7 soulmate 节流计数器 UB/GS 共用 | 低危（可选） | §1.9 |
| REV16 真机：白块未修（嵌套表 y=109、header 277pt、contentH<=1 早返 ×14） | P0（本轮第二） | §1.2 |
| REV16 真机：(a) 约束已证实（topFix.constraint#1 MASLayoutConstraint top const=109.0 active=1） | P0（修法依据） | §1.2 |
| REV16 真机：我的页 8 cell + 蓝卡仍在层级里（只藏未除；`visibleCells=1`） | P1 | §1.3 |
| REV16 真机：F-1、面板、开关恢复、P-A 取样数据全部未测 | P1 | §1.4、§1.5、§1.7 |
| REV16 真机：身边 3 隐藏用户行（557/837/917，837 行两份 dump 间状态不一致）+ 聊天列表第 12 行隐藏 cell 未定性 | P1 | §1.6 |
| REV16 其余未闭合（验收记录末尾清单 7 条） | 按原清单续做 | §1.3–§1.9、§6 |

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规）

本轮起草前已复核 `rev9-vs-original-comparison.md` §5 M-1、REV15 真机分析 §3.2、REV16 真机分析 §2.3 对照结论如下：

- **M-1 聊天卡数据层（本次 §1.1 的对照，关键一条）：原版 M-1 从不用返回值。** 原版机制是推荐卡会话在进会话数组前就被过滤/跳过插入，卡片视图永不创建，宿主重建也建不出来。原版证据：运行日志 `hooo:6548` `[Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`、`hooo:6549` `[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`、`hooo:6553` `[Purify] 跳过插入推荐会话（语音交友卡片）`（三词在两份日志里共 210 行）；注册表 `hooks_final.json` 登记 1 条 `BDSessionViewController setAllSessions:`（imp `0x13df80`，orig slot `0x2990a0`）。**原版的过滤动作发生在调 orig 之前、作用于输入数组，返回值从未被读取——REV16 凭空加的「调 orig 拿原数组」这一步，才引入了对返回值的依赖，才撞上 void 返回崩溃。** 只取行为目标——“在 `setAllSessions:` 层过滤，让目标会话根本不进数组”；谓词不许照抄原版的 `sessionId==-1`：服务消息与小蓝情报局是常驻官方账号会话（有真实时间戳“昨天”/“12-05”、副标题、头像），不是原版日志里的单张 `sessionId=-1` 推荐入口卡，也不是语音交友卡片——M-1 的现成证据不能直接套用；`sessionId==-1` 谓词本身也未证实（REV14/REV15/REV16 三轮取样未做，REV16 的取样器首调即崩）。**谓词必须由取样定（见 §1.1），取样器稳定运行之前不许写任何过滤器。**
- **sweep / frame 改写无原版先例**（对照报告 §5 第 1 点已定性）：原版只在数据入口与赋值点拦截，没有任何 sweep、定时扫描、frame 改写的证据；`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，(a) 约束级修法 + contentH 目标法按我们自己的机制写，不许声称“原版就是这么做的”。
- **三卡片门控 key（已修，保留对照）：** 原版对 `BDNearbySceneMatchingTableViewCell` 没有任何数据层门控（Hush 注册表只登记了它的 `cellHeight`，origImp 为 0、replacement 为 NULL，纯登记）。三卡片的门控 key 是我们自己的设计（sweep 藏行 + 高度归零两路都挂「身边」开关），REV15 已对齐（扫藏 :369、高度组位 `BHRemove.m:19` / 映射 :48-51 / SwitchOn :94），本轮只验收、不重做。
- **M-4 两方法（已修，保留对照）：** Enhancer 注册表给 `p_shouldDisplayCallModule` 与 `p_shouldShowCallModule` 各登了一个独立 replacement（`0x6a82c` 与 `0x6a888`），各返 NO、各尾调 orig。REV14 已按此拆分，本轮只验收、不重做。
- **soulmate 状态层（已修，保留对照）：** 原工程 `HushAntiRecall.m:774–790` 三个 getter 均为 `static int`；REV15 已按此修好并真机通过，本轮只做 F-1 回归验收，不重做。

REV17 代码基线（`4345955`，本任务书起草分身实测，执行时先 grep 复核再改）：
- 11 个文件行数与 SHA-256 前 12（起草分身从 `raw.githubusercontent.com/TuTu10750/Ai-TuTu/4345955/projects/bluedhush/` 拉取并重算，与 REV16 验收记录一致）：`BHOverlay.m` 2430 行 `627dfa30b53b`；`BHOverlay.h` 9 行 `06e0f203522b`；`BHRemove.m` 408 行 `ebadeb8e27b2`；`BHRemove.h` 35 行 `89ff8f49cb8b`；`BHRemoveDelegatePatch.m` 890 行 `4e23c0170780`；`BHRemoveSweep.m` 939 行 `db57f168e998`；`BHRev14Soulmate.m` 209 行 `44a91b7f91b5`；`BHSettings.m` 49 行 `b285316e815c`；`BHSettingsKeys.h` 22 行 `a5b5306bf578`；`Tweak.xm` 912 行 `1fec6c49ca52`（tag 注释 :810，现为 `074R16`）；`Makefile` 28 行 `4fab7bec536e`（未改）。
- `BHRemoveSweep.m`：`r16_setAllSessions` :733（`static NSArray *r16_setAllSessions(id self, SEL _cmd, NSArray *sessions)`；重入分支 :734；orig 调用 :738 `orig = ((NSArray *(*)(id, SEL, NSArray *))gR16OrigSetAllSessions)(self, _cmd, sessions)`；取样 entry :740-744；逐项 24 条 :747-750；`return orig` :751）；orig 槽 `gR16OrigSetAllSessions` :715、守卫 `gInR16SetAllSessions` :716、轮次计数 `gR16SampleRounds` :717；`gR16SampleDesc` :719-731（9 字段 :724：`sessionId` / `uid` / `name` / `nickName` / `is_ads` / `type` / `sessionType` / `officialType` / `isOfficial`；`respondsToSelector` 不响应就 `continue` :725；KVC 抛异常记 `<kvc-threw>` :726-729）；`BHInstallSetAllSessionsSampler` :756-768（类存在 :757-758、方法存在 :759-761、类型编码**只记日志** :762-763、已 patch 检查 :765、存 orig :766、`method_setImplementation` :767、patched 日志 :768；`definesSelf` 全文件 0 处；`method_getTypeEncoding` 全文件只在 :762 出现一次）；安装调用点 :438（启动 dispatch_async 块，与 soulmate 安装、`BHProbeAll` :441 同批）；`BHR16BacktraceTag` :125-133（`NSLog` :127/:129）；调用点 :223（在 `BHSweepFixNearbyHeader` 内部）；y109 probe 日志 :222；`BHSweepFixNearbyHeader` :136（嵌套表滚动早返 :152、外层表滚动早返 :277、无 TopFix :144、无嵌套表 :150、无外层表 :275、`contentH<=1` 早返 :252）；`gR16LastY` :120、`gR16LastWriteY` :121；探针块 :186-226（哨兵 −1.0 :188/:189、去重 :194、**`lastWriteYForThis = 0.0` 覆写 :196**、更新 `gR16LastY` :226）；y 写回 :227-233（y→0 :228、高→ch :229、frame 写回 :231、记 `gR16LastWriteY` :232）；contentH 目标块 :240-252（声明 :240、循环 :241-251、早返 :252）；`nearby y still 109` :286；`nearby header fixed` 四数 :308；`BHSweepFixMineHeader` :318（第二处 `contentH<=1` 静默返回 :326，见 §1.2）；`BHSweepGatingKey` :354（服务 cell cases :359-366 → `BHKeyNoMineService`；三卡片 → `BHKeyNoNearbyAd` :369）；walk purgeResidual :562（日志 :563）；walk 调 `BHSweepFixNearbyHeader` :578、`BHSweepFixMineHeader` :579；`BHProbeShenzhenSource` :775（5 个候选 selector 在 :778：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`）；`BHProbeAdsModel` :799；`BHProbeAll` :849（`setAllSessions:` 存在性探测 :852、`p_insertRecommendUserModelsIfNeeded` 复数 :854、单数 `p_insertRecommendUserModelIfNeeded` :855；`BHProbeShenzhenSource` 调用 :894）；`BHR15CallerTag` 已整段删除（只剩注释 :27/:114-115）；`yProbed` 已删除（只剩注释 :193）。
- `BHRemove.m`：`BHGroupMask` 枚举 :15-21（`BHGroupNone` = 0、`BHGroupDatingBanner` = 1<<0、`BHGroupCarousel` = 1<<1、`BHGroupNearbyAd` = 1<<2、`BHGroupMineVip` = 1<<3、`BHGroupMineService` = 1<<4 :21）；`BHGroupForClass` :47（服务 cell 映射 :63-74，`return BHGroupMineService` :74；蓝卡 :83-85，`return BHGroupMineVip` :84）；`BHGroupSwitchOn` :93-101（MineService 分支 :99）；`gBHTargetRowsCount` :27；`markTarget` :253；`purgeResidual` :289（日志 :311/:314）；`purgeIfDirty` :319（调用点 :340/:352）；`isTargetIndexPath` :376；`isDelegatePatched` :396。
- `BHRemove.h`：`isTargetIndexPath` :26、`markTarget` :28、`purgeIfDirty` :29、`isDelegatePatched` :31、`purgeResidual` :32。
- `BHRemoveDelegatePatch.m`：`BHStoreOrig` :61（调用点 5 处：:243/:257/:436/:626/:643）；`gR16SceneHits` :150（断点 ① 日志 :165）；`BHR12CallerTag` :720；`gR12ScheduleOneShotReload` :752（`[target reloadData]` :765，全仓唯一真实调用）；`r12_numberOfItems` :782（调度点 :808）；`r12_cellForItem` :819（cell class 日志 :844）；reload 日志 `cv=%p` :764、生效检测 :774；安装类型编码 `q@:@q` / `@@:@@` :886-887；replacement 共 **19 个**（12 个 r12_ + 6 个 r14_ soulmate + 1 个 `r16_setAllSessions`）；guard 声明共 **26 个**（DelegatePatch 19 个 + Soulmate 6 个 + `gInR16SetAllSessions` :716）；`cellForRowAtIndexPath:` 出现 **4 处**、0 处真实调用。
- `BHOverlay.m`：tag :13（`074R16-20261208`）；取证球宏 :15（=1）；`BHLog` 定义 :71（先 `NSLog` 再写文件）；毫秒时间戳 ivar :1201-1205；`backgroundTapped` :922（防抖 `"background"` :923）；`ballTapped:` :932（防抖 `"category"` :933）；`ballTouchUpInside` :1613（tap 日志 :1620-1621）；`ballDoBounceAndOpen` :1644（防抖 `"ball"` :1646）；`present: begin` :1845、`present: ok` :1900、`closed: ok` :2005；`openGroupAtIndex` :943、半径 :977（`(n >= 7) ? 110.0 : 100.0`，注释仍写「12 项」见 L-3）；`dumpBallTapped:` :1521（日志 :1523）、`dumpViewHierarchy` :1572（`closeAll` 前置 :1575）；去广 item「官方号」:587。
- `BHRev14Soulmate.m`：6 个 getter 全 `static int`（UB :42/:54/:66、GS :80/:92/:104），flag 各独立；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次），计数器 :29-31（UB/GS 共用，见 L-7）；节流点 UB :49/:61/:73、GS :87/:99/:111；`BHR15DefinesSelf` 与 `BHR15IntegerReturn` 判定函数保留（安装循环用）。
- `BHSettingsKeys.h`（22 行）：`BHKeyNoOfficialAcct` :22（`BHSwitch_no_official_acct`）；`BHSettings.m` AllKeys :16。
- 全仓 grep `074R15` 为 0 处；`074R16-20261208` 1 处（`BHOverlay.m:13` `kBHBuildTag`）；`triple` / `tap count` 为 0 处；`每 2 秒重试` 为 0 处。
- **基线位移提醒（6591c7b → 4345955，REV16 结果文件 §5 表抄错的行号，本轮一律按 4345955 写）**：`BHSweepFixNearbyHeader` :130 → :136；`BHR12CallerTag` :708 → :720；P-A 安装 :757-768 → :756-768；contentH :242-256 → :240-252；`BHRemove.m` markTarget :249 → :253、purgeResidual :285 → :289、purgeIfDirty :315 → :319、isTargetIndexPath :372 → :376、isDelegatePatched :392 → :396、`gBHTargetRowsCount` :26 → :27；`BHOverlay.m` present begin/ok/closed ok :1844/:1899/:2004 → :1845/:1900/:2005、ballTouchUpInside :1612 → :1613、dumpViewHierarchy :1571 → :1572；`BHRemoveSweep.m` BHProbeShenzhenSource :653 → :775、BHProbeAll :727 → :849、BHProbeAdsModel :677 → :799、GatingKey :308 → :354；`BHRev14Soulmate.m` getter :33/:45/:57/:71/:83/:95 → :42/:54/:66/:80/:92/:104。

### 0.4 回滚与升级基线

REV16 已验收为**条件交付**（0 致命、2 中危、7 低危，2026-12-08 20:10），**但真机首测即出新致命闪退，REV16 禁装**。REV16 三件套（deb `79665ba52470…` 78,524 B、dylib `f8386a20f808…` 261,752 B、plist `8c97ffce…` 76 B）已从 `~/workspace/your_files/` 撤下，不许再装。**设备当前应为 REV15**（Arue 20:13 反馈后已回滚；若设备上仍是 REV16，先回滚 REV15 再装 REV17）。**REV17 从 REV15 升级安装**，不许先回滚再装（已经是 REV15 的直接升级）。**REV17 若闪退，回滚 REV15，不回滚 REV13/072**——理由：REV15 已证实 F0 通过（F-1 真机通过、窗口内 0 crash）且它是 REV17 的升级基线；REV13 太旧（无 soulmate 状态层、三卡片 key 未对齐、y109 探针未埋），回滚 REV13 等于丢掉两轮已证实的进展。**REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点（沿用 REV16 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | REV16 真机测试分析 `rev16-test-analysis.md`（244 行，2026-12-08 20:13） | §0 结论、§1 白块根因、§2 闪退根因（.ips 定位到函数 + 反汇编）、§5 REV17 清单 16 条、§6 验收项状态 | A（真机实测 + .ips） | **本轮 §0 的核心证据锚点**；§1.1–§1.2 的全部真机输入 |
| 2 | REV16 验收记录 `rev16-verification-summary.md`（224 行，2026-12-08 20:10） | 0 致命（定级被真机推翻，见 §0.1 纠正）、2 中危 M-1/M-2、7 低危 L-1~L-7、§5 行号复核表、REV17 修复清单 7 条 | A（代码实测） | §0.1、§1.1/§1.2/§1.9、§4——**本轮任务书的全部代码侧缺陷输入** |
| 3 | REV16 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev16.md`（16,551 B，248 行；代码提交 `4345955`，构建提交未单独列） | §1 逐条回应、§5 文件 SHA + 行号复核表、§6 安装指引 | B（行号 6 处错、计数 2 处错、2 个 U+FFFD 乱码；其余属实） | 只取属实部分；行号、计数一律不采信，以 §0.3 基线清单为准 |
| 4 | REV16 任务书 `task-074-datasource-remove-ads-rev16-taskbook.md`（313 行，110,594 B） | §0.3 基线清单、§1.1–§1.8、§3 铁律、§4 验收 | A（起草实测） | §2 保留项、§3 铁律继承；§0.3 的 `6591c7b` 行号已按 §0.3 末的位移表修正为 `4345955` |
| 5 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §5 M-1（`setAllSessions:` 过滤） | B（运行日志）+ D（注册表） | §1.1 的行为目标对照（只取“会话数组层过滤”这一件事，**原版从不用返回值**） |
| 6 | REV16 真机证据（Arue 20:13 上传） | 日志 `BHOverlay-742b8df8.log`（1,720 行，20:12:21–20:12:41，首行截断，属重开会话）；dump 201223/201233（身边页，各 1,852 行）、201237（我的页，343 行）；.ips `Blued-2026-12-08-201217.ips`（97,612 B，procLaunch 20:12:12.6857，captureTime 20:12:15.7373，崩溃会话唯一记录） | A（真机实测 + .ips） | §1.1 闪退、§1.2 白块、§1.3 我的页的全部 dump/日志/.ips 引用 |
| 7 | 原工程 soulmate 证据 `HushAntiRecall.m:774–790` | 三个 getter 均为 `static int` | A（原工程源码） | F-1 已修的对照根源；本轮只验收回归，不重做 |
| 8 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.1 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表（REV16 真机，20 秒窗口 + .ips，grep 实测，验收对照用）：日志总行数 1,720；`EXC` / `crash` / `SIGSEGV` 0 行（窗口未覆盖崩溃时刻，不代表没闪退）；.ips EXC_BAD_ACCESS / SIGSEGV 1 次（启动后约 3 秒，主线程，`r16_setAllSessions` +147392）；`nearby skip` 14 行（全部 `contentH<=1`，其余 5 个早返分支 0 次）；`y109 probe` 30 行（3 块 × 10 行）；`nearby header fixed` / `nearby y still 109` 0 行；`P-A` / `setAllSessions` / `sampler` 0 行；`1.7a` / `soulmate` 0 行；`heightRow probe` 861 行（ret=−1.0 ×810，ret=0.0 ×51）；`mark ip=` 42 行（身边页 0/2 mask=4 ×34；我的页 1/0–9/0 mask=16 ×8——mask=16 是新 `BHGroupMineService`）；`M-4 entry` 182 行；`M-3 reload` 32 行（sec=1/2/4，cv=`0x13abb4e00`，caller=other）；`dumpball` ×3 / `ballTapped` 0 次；`present` 0 行；`switch off` / `restored` 0 行；`removed` 10 行；嵌套表 y 109.0 / 109.0（两份身边页 dump）；header 高 277 / 首行内容 y 277.0；我的页 8 cell + 蓝卡全部 hidden=1 仍在；REV16 代码侧：replacement 19 个、guard 声明 26 个、`BHStoreOrig` 调用点 5 处、`reloadData` 真实调用 1 处（:765）、`triple` / `tap count` 0 处。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排）

### 1.1 P0 闪退根因（REV16 新致命；本轮第一，先确认编码再装）

- 病因（§0.1）：REV16 启动后约 3 秒主线程 EXC_BAD_ACCESS，.ips 证实崩溃帧是 `objc_retain`，下一帧就是我们 dylib 里的 `r16_setAllSessions`（+147392）；崩溃点是调完 orig 后 `objc_retainAutoreleasedReturnValue` 对返回值做 retain——真实 `-setAllSessions:` 返回 void，我们的 replacement 却声明成 `NSArray *`（`BHRemoveSweep.m:733`），ARC 对 void 调用后 x0 里残留的垃圾（`-[__NSArrayI dealloc]` 里的代码地址）做了 retain。取样循环、9 字段 KVC、soulmate、sweep 全在崩溃点之后，一次没跑到，已排除。直接致崩 = 返回类型错配；M-1 缺的两项校验里，类型编码只记不校验是直接放行者，definesSelf 缺失只是加重嫌疑。
- 做法（按顺序，不许跳步）：
  1. **先确认编码再装**：从**完整启动日志**（首行不截断，从启动开始）读 P-A 安装行记下的类型编码（`BHRemoveSweep.m:763` 记的 `typeEncoding=%s` 原文）——REV16 的安装日志行在崩溃会话的丢失日志和重开会话被截断的头部里，本轮必须先拿到完整日志读回这行；或 class-dump Blued 7.50.3 的 `-setAllSessions:`，直接读方法签名。确认返回类型是 `v`（void）还是 `@`。**若是 `v`，§0.1 根因证实，按第 2–4 步修；若是 `@`，重新解释崩溃（先看编码再定修法，不许没证据就改）。** 编码原文 + 来源（完整日志行原文 / class-dump 输出）写进结果文件。
  2. **P-A 取样钩子 REV17 默认下线**：`r16_setAllSessions`（:733）与 `BHInstallSetAllSessionsSampler`（:756-768）本轮**不装**——安装调用点 :438 那行注释掉或加开关门控（写明选了哪种），`gR16OrigSetAllSessions` :715、`gInR16SetAllSessions` :716、`gR16SampleRounds` :717、`gR16SampleDesc` :719-731 一并下线（不留死代码在启动路径上；若留作以后轮次恢复，写明留在哪里、默认不跑）。**先恢复稳定再谈取样。** 若 Minis 认为必须保留一个降级取样版才能交差，选**只装不迭代、只记 entry 不做 KVC**的降级版（replacement 只记一行 entry 日志 + 调 orig 透传，不读数组、不做 KVC、不记 backtrace），并在结果文件写明选了降级版与理由；**不许不经父侧同意就恢复完整取样。**
  3. **重写（若恢复取样，不论完整版还是降级版）**：replacement 必须按真实签名写成 **void 返回**——调 orig、返回 void；**取样读输入 `sessions` 数组，不读返回值**（M-1 原版从不用返回值，REV16 凭空加的“调 orig 拿原数组”才是引入返回值依赖的那一步；见 §0.3）。新 replacement 的签名形如 `static void r17_setAllSessions(id self, SEL _cmd, NSArray *sessions)`，函数体内不许出现对 orig 返回值的 retain / 赋值 / `.count` / 快速枚举；重入分支同样调 orig 后直接返回（不许 `return sessions` 冒充 void 返回——void 函数里不许有返回值表达式）。
  4. **补 M-1 两项校验再装**：安装前查 `definesSelf`（方法是否定义在本类——用 class 自有方法表 vs `class_getInstanceMethod` 区分，继承来的只探不钩，记日志跳过；`BHRev14Soulmate.m` 的 `BHR15DefinesSelf` 判定函数可复用，写明复用还是另写）；校验类型编码（`method_getTypeEncoding` 的返回值**必须比对**，不许只记日志：期望返回码是确认后的真实返回码——若确认是 `v`，期望 `v` 就拒装非 `v` 的；参数须是 `(id, SEL, NSArray *)` 形状，不符记日志跳过）。**只记不校验不许再出现**（见 §3 新增铁律 ①）。校验结果写进结果文件的存在性三档（存在性 + `definesSelf` + `typeEncoding` 原文 + 比对结论）。
  5. **9 字段 KVC 恢复前，先评估“返回值是合法非数组对象”的潜在风险**：若编码确认是 `v`，取样读输入数组时仍须先 `isKindOfClass:` 校验输入 `sessions` 是 NSArray（再 `orig.count` / 快速枚举）；逐项 KVC 前仍先 `respondsToSelector`（`gR16SampleDesc` :719-731 的既有防护保留），抛异常记 `<kvc-threw>`；字段缺席按 §1.9 口径记 `字段=absent`（别静默跳过）。评估结论（风险点 + 防护）写进结果文件。
- 禁止：编码没确认就装任何版本的取样器；replacement 声明成 `NSArray *` 返回；读 orig 返回值（赋值 / `.count` / 快速枚举 / retain 任一）；只记类型编码不校验；不查 `definesSelf` 就装；把 `return sessions` 写进 void 函数；取样器下线了还留安装调用点 :438 在启动路径上跑。
- 验收（一票否决，见 §4.0，**本轮第一关**）：**启动 10 秒不崩 + 进聊天列表 3 次不崩**先过，再谈白块与取样；验收不过不许往下做。编码原文 + 来源写进结果文件；取样器下线状态（不装 / 降级版）写进结果文件；若恢复取样，void 签名 + 读输入数组 + 两项校验逐项写进结果文件；`074R17` 启动日志行（`build=074R17-20261208`）出现。

### 1.2 P0 白块（第二；(a) 约束已证实 + contentH<=1 早返）

- 病因（§0.1）：身边页 dump 里嵌套表 y 仍 109.0、header 高仍 277、首行内容 y 仍 277。sweep 每轮都跑到内容高计算，但 14 次全在 `contentH<=1` 早返（`BHRemoveSweep.m:252`）被堵死，`nearby header fixed` / `nearby y still 109` 0 行——是「跑到了但早返」，不是「没跑到」。**y109 probe 给出的约束清单证明 (a)**：topFix.constraint#1 一条 MASLayoutConstraint（top，const=109.0，active=1）把嵌套表顶边钉在 topFix 顶边下 109pt——y=109 是**约束驱动**的，frame 写 0 会被布局引擎在下一轮推回来。backtrace 走了 NSLog，文件里拿不到——验收 M-2 的预言应验了，但 (a) 不需要 backtrace 也能定。
- 做法（按顺序，不许跳步）：
  1. **(a) 约束级修法**：改 topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）的 **constant 为 0**（或停用该约束，二选一，写明选了哪个与理由）；**不要再写 frame.y=0**（见 §3 新增铁律 ⑤）。约束的查找路径：y109 probe 的约束清单（`BHSweepFixNearbyHeader` :136 内探针块 :186-226，topFix 约束 4 行）已能定位到这条约束——修法代码里写清是按约束的类（MASLayoutConstraint）+ 属性（top，attr=3）+ first/second（UITableView / BDNearbyTopFixView）定位的，还是按约束数组下标定位的（下标定位须先核对下标与约束的对应关系，不许凭猜写下标）。改完复测 y-read 是否仍为 109（探针块 :186-226 保留，y-read 日志为证）。
  2. **修 `:252` 早返**：`contentH<=1` 时**不许直接 return**——改为「本次算不出来，下一轮布局/滚动结束再试」，或用嵌套表 frame / contentSize 做后备（写明选了哪个与后备值的来源）。早返是 REV16 目标法修法的截断点，必须拆掉。**同款静默返回一并修**：`BHSweepFixMineHeader`（:318）里的 `if (contentH <= 1.0) return;`（:326）同样不许静默返回，改为记一行诊断日志再返回（或同款重试/后备，写明选了哪个）。
  3. **skip 点补诊断**：在 `contentH<=1` 的 skip 行同处（:252）记 `sumH`、`ch`、`numberOfSections` / `numberOfRows`、visibleCells 数、`rowHeight`、`nested.hidden`、`nested.frame`，区分分析 §1.3 的三种可能：(i) sweep 跑在嵌套表数据还没加载的瞬间（0 行）；(ii) sweep 时 visibleCells 为空且 rowHeight≤0（自动尺寸 −1 会把 sumH 拉负再 floor 到 1.0）；(iii) sweep 扫到的是另一个空的/陈旧的嵌套表实例。**三种可能先记诊断值再定，不许凭空选一个。** 诊断值 + 判定写进结果文件。
  4. **修 M-2**：y109 backtrace 改走 `BHLog`（`BHRemoveSweep.m:125-133` 的 `BHR16BacktraceTag` 里两行 `NSLog` :127/:129 改成 `BHLog`），让 `y109 bt[0..11]` 进 `BHOverlay.log`；顺带修两处注释（调用点在 `BHSweepFixNearbyHeader` 内部 :223，不是 walk；「每隔 12 帧」改成「前 12 帧各一行」）。
  5. **修 L-4**：`last-write` 别把 −1.0 哨兵覆盖成 0.0 再记（:196 的 `lastWriteYForThis = 0.0;` 覆写删掉；表里 −1.0 未写过时如实记 −1.0，写过时记写回的值）。
- 禁止：再写 frame.y=0 当修法；`contentH<=1` 直接 return（:252 与 :326 两处）；凭空选 (i)/(ii)/(iii) 其中一个；backtrace 继续走 NSLog；`last-write` 继续覆写哨兵；把 sweep 日志的 `nested.frame` 值当作修好的证据；在布局回调里改 frame 形成“布局→改 frame→再布局”循环；钩继承来的 `layoutSubviews`。
- 验收（一票否决，见 §4.1）：连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全是 0、header 高 67、首行完整可见；`nearby header fixed` 日志补 before/after（header 现高、目标高、嵌套表 y 的 before/after）；`nearby y still 109` 行 0 次（或出现后 1 秒内回 0）；约束修法（constant 改 0 或停用）的代码位置 + 改后 y-read 写进结果文件；skip 点诊断值 + (i)/(ii)/(iii) 判定写进结果文件。**验收以 dump 为准，日志 y=0 不算。**

### 1.3 P1 我的页收尾（REV16 真机机制缺口；用已装的区分日志判三假说）

- 病因（§0.1）：我的页 dump（201237，343 行）里 8 个服务 cell + 蓝卡仍在层级里 `hidden=1`——只藏未除。M-3 reload 效应（+5s 检查）：8 个 section 全部 `numberOfItems=0 visibleCells=1`（cv=`0x13abb4e00`）——numberOfItems 已是 0，但仍有 1 个可见 cell（非服务 cell 或 header 残留）。三假说仍未区分：(a) dump 的 collection 与 probe 的不是同一实例；(b) reload 后宿主又重建并重新建了 cell；(c) reload 未实际生效。
- 做法（先判再修，**不许盲选**）：
  1. **用 REV16 已装的区分日志判**：(a) 实例指针——reload 日志 `cv=%p`（`BHRemoveDelegatePatch.m:764`）与 dump 里 2 个 UICollectionView 的指针核对，reload 的是不是 dump 里那个 collection；(b) 重建检测——`M-3 cell class` 日志的时间戳（:844，`t=%.3f`）核对 reload 之后是否又有同 indexPath 的 cellForItem 命中（有 = 宿主重建）；(c) 生效检测——reload 后 +1s/+5s 的 `M-3 reload effect`（:774，`numberOfItems` + `visibleCells` + `cv=%p`）核对仍返 0 且 visibleCells 为 0 = 生效、返 1 或 visibleCells 非 0 = 未生效。`other` 调用方用 `BHR12CallerTag`（:720）的栈展开（`caller other bt[%lu]`，走 `BHLog`，进文件日志）核对。三组日志的结果写进结果文件，写明三个假设各证实/证伪。
  2. **按证据修**：(a) 证实（实例不同）→ 把 reload 的目标改成 dump 里那个 collection 实例（登记时两个实例都记，reload 时两个都触发，或只触发 dump 里那个，写明选了哪个与理由）；(b) 证实（宿主重建）→ 在重建路径上补拦截（`cellForItem` 命中即藏 + 高度 0 已有，查重建后 `numberOfItems` 是否仍返 0，若重建后宿主绕过了我们的 `numberOfItems`，写明绕过点再定修法）；(c) 证实（reload 未生效）→ 查 `reloadData` 的调用方与调用时机（`gR12ScheduleOneShotReload` :752，`[target reloadData]` :765）。
  3. **wallet/other/live 三 cell 高度**：查它们在 `cellForItem` 时仍有高度（REV15：100/89/138）的原因——是 `sizeForItem` 对这三类返了宿主尺寸，还是它们的尺寸根本不走 `sizeForItem`（走 flow layout 的 `itemSize` 或 estimatedSize）。**不许把目标项改成返 `CGSizeZero`**（铁律）；0 高靠 `numberOfItems` 返 0 + reload（M-3 原设计），查清尺寸来源后写进结果文件。
- 禁止：凭空选一个假设写进结论；不加区分日志就动手改 reload 逻辑（区分日志 REV16 已装，本轮是**读日志判**，不是重装）；把目标项改成返 `CGSizeZero`；在 height/cell 回调里调 `cellForRowAtIndexPath:`（REV10 闪退的根因）。
- 验收（一票否决，见 §4.2）：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代——REV15 §4.5 的同一要求，本轮必须做）。

### 1.4 P1 开关恢复全测（REV16 §4.3 未测；「我的服务」key 已修完，本轮只做真机实测）

- 病因（§0.1）：窗口内无 `switch off` / `restored` 行，REV16 §4.3 全项未测。代码侧已修完：新组位 `BHGroupMineService` = 1<<4（`BHRemove.m:21`）、8 个服务 cell 类改映（:63-74，`return BHGroupMineService` :74）、`BHGroupSwitchOn` 分支（:99）、扫藏路径对齐（`BHRemoveSweep.m:361-366`）、数据层本来就是 `BHKeyNoMineService`（`BHRemoveDelegatePatch.m:696`，未改）；真机 mark 行 `mask=16`（REV16 分析 §1.5）证明高度路径已生效。
- 做法：**开关恢复逐项重进验证**（全开测完再做，逐项写进结果文件）：关「爱心」重进聊天窗口（两处心形 @378,100 与 @382,2.5 + 键盘心形按钮 @301.5,59 都恢复）；关「身边」重进身边页（三卡片恢复，扫藏恢复 + 高度恢复，两路都恢复）；关「会话卡」不影响三卡片（三卡片仍藏）；关「横幅」不影响三卡片（三卡片仍藏）且不影响爱心（横幅关、爱心开时，两处心形仍藏）；关「通话」看 M-4 嵌套调用恢复 orig（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页（`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt）；**关「我的服务」重进我的页（8 个服务 cell 恢复——本轮特别单测，REV16 修完 key 映射后首次实测）**；关新加的官方账号开关，看服务消息和小蓝情报局的开关门控是否已接线（取样器下线中，过滤器未写，开关关时两会话应**不受影响**——若关开关反而藏了两行，写明是止血带误接线并修掉）；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- 禁止：只改高度路径不改扫藏路径（或反过来）——三路 key 已一致，本轮不许再动映射；把 8 个服务 cell 挂到「横幅」key 上当作修好（换一个错 key 不算修）；没测就写“恢复正常”。
- 验收（一票否决，见 §4.2）：上述 8 项逐项通过，开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:366` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。

### 1.5 P1 面板（REV16 §4.4 未测；只做真机测量，不改代码）

- 病因（§0.1）：REV16 §4.4 全项未测——窗口内无 `present` / `close` / `ballTapped` 日志（Arue 本轮没点主球）。代码侧已修（防抖三入口 + bounce 并行），本轮只做真机测量，**不改面板代码**。
- 做法：点球 4 次取毫秒时间戳（tap 日志 `BHOverlay.m:1620-1621`、present begin :1845、present ok :1900、closed ok :2005），每组只点一下、等 3 秒，记 `tap->open` / `begin->ok` / `tap->ok` 各 4 次；单点不闪关（只点一下、等 3 秒，面板稳定打开不闪关）；连点 3 次不闪关（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；去广 13 球逐个点名截图（「我的服务」与新增「官方号」:587 在列，逐个点名）。`close: debounced` 日志行存在（防抖真实触发过至少 1 次，或写明“复现中无重复关闭动作触发防抖”并给出复现过程）。
- 禁止：没测就改面板代码；凭猜改面板延迟（毫秒时间戳对比必须有）；动 watchdog、拖动手势、分类球、动效。
- 验收（一票否决，见 §4.2）：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。

### 1.6 P1 残留行（REV16 已接线，本轮只做真机验收 + 定性）

- 病因（§0.1）：`purgeResidual` 已接进 walk（`BHRemoveSweep.m:562`，日志 :563），REV15 中危 M-2 已修好，代码侧验收已过；身边页 dump 里 3 个隐藏主表行（`BDNearbyListTableViewCell`，y=557/837/917，`hidden=1`，类与用户行相同，不在任何 sweep 目标表里，身份不明；**837 行在 201223 可见、201233 隐藏，两份 dump 间状态不一致**）；聊天列表第 12 行隐藏 cell（y=860，dump 192051 L546，`BDAnimatedImageView @169.7,19.0 hidden=0`，身份不明）。
- 做法：
  1. **真机验收 purgeResidual**：跑通后按 REV15 §1.6 验收：残留行在缓存里 0 条（日志记 purge 次数：`purge residual total=… remain=…` `BHRemove.m:311/:314`）；`walk purge residual <cls> = N`（`BHRemoveSweep.m:563`）出现（purge 次数 > 0 或写明“本轮无残留行可 purge”并给出缓存为空的证据）。
  2. **三行 + 一 cell 定性**：身边 3 个隐藏用户行与聊天列表第 12 行隐藏 cell，用 P-H 取样定性（`BHProbeAdsModel` :799，7 字段逐项记 `is_ads` / `sessionId` + 采样次数）；若是残留行（indexPath 已不在当前数据里），`purgeResidual` 剔除后 dump 里不再出现；若是宿主自藏的当前布局行，写明“宿主自藏，插件不动”并给出模型证据（P-H 取值）；**身份确认前不许扩大隐藏范围**（§3 铁律）。
- 禁止：`purgeResidual` 接了线却不跑（调用点写了但触发条件永远不满足，等于还是死代码）；只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）。
- 验收：`purgeResidual` 调用日志出现（purge 次数 > 0 或写明“本轮无残留行可 purge”并给出缓存为空的证据）；3 行 + 1 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）。

### 1.7 P1 F-1 回归（REV16 本轮未测）

- 病因（§0.1）：REV16 真机分析 §3.1——`soulmate` 0 行、`1.7a` 0 行，用户本轮没进灵魂伴侣聊天窗口，且 1.7a 本就有节流——0 行无法区分「节流生效」还是「没进窗口」。REV15 的 F-1 通过结论**本轮未复测**，REV17 仍需一次进出灵魂伴侣聊天的实测。
- 做法：进「奔波尔灞_」聊天（有真实灵魂伴侣）连续进出 3 次不闪退；soulmate 日志已节流（`BHR16_LOG_SAMPLE` 宏 `BHRev14Soulmate.m:32`，每 100 次记第 1 次），`orig=1 -> 0` 行只在首 100 次内出现——**别当没压**，节流后的首 N 次内可查即为压制证据；开关关恢复行、类型校验跳过行、安装日志照常记（不节流），实测时一并核对。
- 禁止：没进灵魂伴侣聊天就写“F-1 通过”；把节流后的 0 行写成“没压”或“没跑”。
- 验收（一票否决，见 §4.2）：进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。

### 1.8 P1 深圳入口数据层去除（等 5 个候选 selector 存在性结果）

- 病因（§0.1）：深圳入口仍是 hidden 不是去除（dump 201223 L1786，第二个 `BDNewNavigationTitleView` @69.0 `hidden=1`；另一入口 @9.0 hidden=0 正常可见）。探测 `BHProbeShenzhenSource`（`BHRemoveSweep.m:775`，5 个候选 selector 在 :778：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，`BHProbeAll` 末尾调用 :894）在 REV16 窗口内 0 行——先确认探测跑没跑，再做数据层去除。
- 做法：
  1. **先确认探测跑没跑**：以完整日志（从启动开始、首行不截断）为准，核对 `§1.6 probe BDNewNavigationView -…: exists/absent` 5 行是否出现；若完整日志里仍无这 5 行，先查 `BHProbeAll`（:849）的触发（调用方 :441，行号执行时 grep 复核）与 `BHProbeShenzhenSource` 的调用（:894）是否真的走了，再做去除。**窗口内 0 行先写“窗口内 0 行，未证实”，不许写“探测没跑”或“方法不存在”。**
  2. **存在则数据层去掉该项**：5 个候选里存在的方法，核对方法性质（实例/类方法、`definesSelf`）后写替换（数据层去掉该标题项，sweep 的藏 `BHRemoveSweep.m:342/:444`、`isNearbyNavTitle` :376/:381 保留作兜底——行号执行时 grep 复核，`4345955` 的 sweep 文件已比 `6591c7b` 长 122 行，禁止抄旧行号）；不存在写“不存在，不做”并继续 `hidden=1` 兜底。方法名不编，跑通了再写替换。
- 禁止：探测结果没出来就写替换；把 `hidden=1` 当去除写进结果文件；编方法名。
- 验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 1.9 P2 日志节流续做 + 结果文件计数/行号纠正（REV16 L-1/L-2/L-3/L-5/L-7）

- 病因（§0.1）：REV16 结果文件计数错两处（replacement 18→实测 19、guard 25→实测 26）、行号错 6 处、2 个 U+FFFD 乱码、3 处陈旧注释、「读不到记 absent」与代码不符、节流计数器 UB/GS 共用。
- 做法：
  1. **计数重算（本轮基数）**：replacement **19 个**（逐个列出：12 个 r12_ + 6 个 r14_ soulmate + 1 个 `r16_setAllSessions` :733——若 §1.1 下线取样器，replacement 变 18 个，逐个重算列出，写明增减）；guard **26 个**（逐个列出，含 `gInR16SetAllSessions` :716——若 §1.1 下线取样器，guard 变 25 个，逐个重算列出）；`cellForRowAtIndexPath:` **4 处**（逐个列出）；`BHStoreOrig` 调用点 5 处（:243/:257/:436/:626/:643）；`reloadData` 真实调用 1 处（:765）。
  2. **行号纠正**：`BHR12CallerTag` :720（不是 :708）、P-A 安装 :756-768（不是 :757-768）、contentH :240-252（不是 :242-256）；删「区」字样；修 U+FFFD 乱码（「P-[U+FFFD]」→「P-A」）；§5 文件表补齐 11 个文件（REV16 漏了 `BHOverlay.h` 9 行 `06e0f203522b` 与 `BHRemove.h` 35 行 `89ff8f49cb8b`）。
  3. **注释更新**：`BHOverlay.m` 两处「去广分类 12 项」改成 13 项（:581-582、:977）；`BHR16BacktraceTag` 上方注释（:123-124）改成调用点在 `BHSweepFixNearbyHeader` 内部 :223；§5 节流点表补 GS 的 :87/:99/:111。
  4. **P-A 字段缺席口径**：`gR16SampleDesc`（:719-731）对不响应的字段记 `字段=absent`（别静默跳过），或结果文件如实写「不响应字段在串里缺席」；二选一，写明选了哪个。
  5. **节流计数器 UB/GS 共用（L-7，可选修）**：三个节流计数器按 getter 名分（enable/stage1/stage2），UB 与 GS 共用同一计数器——采样率是「两路合计每 100 次记 1 次」。对 1% 量级的节流目标无实质影响，本轮可选修；修了写明分路后的计数器名与行号，不修写明“不修，理由”。
- 禁止：计数不重算就抄 18/25；行号抄 REV16 结果文件的错数；「区」字样再出现；U+FFFD 乱码再出现；注释与代码打架。
- 验收（P2，非一票否决）：计数与行号逐项与 `4345955`→新提交的 diff 一致；§5 文件表 11 个文件齐全；注释与代码一致。

## §2 保留 REV16 已做对的部分

REV16 验收属实的部分全部保留（只改 §1 写明的部分，其余不动；行号已按 `4345955` 重 grep）：

- F-1 soulmate 状态层：6 个 getter 全 `static int`（`BHRev14Soulmate.m` UB :42/:54/:66、GS :80/:92/:104），orig 以 `int (*)(id, SEL)` 调；安装循环真调 `definesSelf`（:184）+ 类型编码校验（:190），不通过记日志跳过；探测 :160/:162（7 行）；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次），节流点 UB :49/:61/:73、GS :87/:99/:111。**本轮只做 F-1 回归验收（§1.7、§4.2），不重做状态层。**
- M-1 三卡片两路 key 对齐：扫藏 `BHSweepGatingKey` :369、高度组位 `BHRemove.m:19` / 映射 :51-52 / SwitchOn :97，两路 key 都是 `BHKeyNoNearbyAd`；真机 mark 行 `mask=4` 证明高度路径生效。本轮只验收、不重做。
- M-3 reloadData 断桥：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:782`，调度调用 :808）；`gR12ScheduleOneShotReload` :752（`[target reloadData]` :765，全仓唯一真实调用）；武装条件 `gR12ReloadedSections` :692；`BHR12CallerTag` :720 真读 `callStackSymbols` 前 11 帧；`numberOfItems` 回调内无同步 `reloadData`；`r12_cellForItem`（:819）里旧调度点已删。**本轮不重做代码，只做真机验收（见 §1.3 与 §4.2）。**
- M-4 双装同守卫拆分：两 replacement 各有独立 guard（`gIn_r12CallDisplay` :559、`gIn_r12CallShow` :571）与 `@finally`（:569/:581）；安装只剩 :665/:666 各一处；`BHStoreOrig` 仍 5 处（:243/:257/:436/:626/:643），:61 NULL 不占槽逻辑正确。真机 182 行 `orig=1 -> 0`，门控正常。
- 三击仲裁与三击取证已删干净：`triple` / `tap count` 全仓 0 处；`ballTouchUpInside`（`BHOverlay.m:1613`）单击直通 `ballDoBounceAndOpen`（:1644）。
- present 提速：`logCandidates` 包在 `#if DEBUG` 里（定义 :1732、调用 :1841 附近，行号执行时 grep 复核），release 不跑；+0.3s recheck 与 +0.5s log 两次 dispatch 合并为一次（只留 recheck）。
- 毫秒时间戳已就位：ivar :1202-1206；tap 日志 :1620-1621、present begin :1845、present ok :1900、close :2005。
- 13 球：去广 items :571-587（13 项，新增「官方号」:587）；`openGroupAtIndex` :943、for 循环 :977，无截断；半径 :977（`(n >= 7) ? 110.0 : 100.0`）。**§1.5 逐个点名 13 球。**
- 取证球：宏 `BH_ENABLE_DUMP_BALL` :15（=1），全部代码包在宏里；创建 :1488-1489、手势 :1511/:1513、tap :1521、pan :1526、位置 key :1516-1517（与主球分开）；dump 文件名复用 `viewDumpPath` :1524；frame 日志 :1349。
- M-1 爱心开关接管 (b) 路径：门控 :53、日志 :64（key 同源）；`BHSweepGatingKey` :354-355 按类分 key；walk 分 key 块 :569-571；键盘心 :571 走爱心 key。
- M-2 面板计数纠正：`BHOverlay.m:581` 注释已改为 13 项（:977 注释仍写「12 项」，见 L-3，本轮 §1.9 修）；`9 项` / `9 个开关` 全仓 0 处。
- P-J 旧探测行已删；pj[] 11 项、pk[] 10 项。
- Sweep 旧注释已改写；“每 2 秒重试”全仓 0 处。
- 身边页高度求和恒算 + contentOffset 修正：`BHSweepFixNearbyHeader` :136（求和 :156-167 附近，行号执行时 grep 复核、contentOffset 修正 :251-259 附近、日志 :308）。
- 干净检出可编 + 二进制一致：REV16 干净检出 0 error（`/root/clean16`，19:58:54，结果文件称；验收未独立复现，见 §0.1 L-6）；父侧二进制核查全过（见 §0.0）。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证已拿掉**（主球三击仲裁与三击取证全部删除，取证只走副球）。
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13/REV14/REV15/REV16 全部禁令 + 本轮新增 7 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13/REV14/REV15/REV16 五轮前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。**引用验收记录的行号先复核一遍再引用**（验收记录的行号仍可能随文件改动位移，不许盲抄）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV16 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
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
- **旧 tag 文案清零**：全仓库 grep `074R16` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R17 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.7 只采数据；证实后的轮次再写。**本轮 §1.1 的取样器下线中，过滤器更不许写。**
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
- **我的页机制缺口先加日志区分三个假设再修，不许凭空选**（§1.3 的教训）：(a) 实例不同 / (b) 宿主重建 / (c) reload 未生效，三个假设的证实/证伪必须写进结果文件；只修其中一个而不写另外两个的判定结果，视为没做。
- **soulmate 日志节流不许动功能逻辑**（§1.7 的教训）：节流只改日志调用；getter 返回值、orig 调用、重入守卫、安装逻辑任一处动了，视为功能回归，必须重做 F-1 回归验收。
- **本轮新增 ①：replacement 返回类型必须与真实方法类型编码一致，安装前校验、不符拒装——只记不校验不许再出现**（REV16 闪退的直接放行者）：`method_getTypeEncoding` 的返回值必须比对（返回码 + 参数形状），只记日志不比对 = 没核对；校验缺失一律按致命处理，不许再定中危、不许再写“签错概率低”；“纯透传”不是免校验的理由——返回类型错配时，ARC 会对 void 调用后的 x0 垃圾做 retain，透传本身就是致崩路径。
- **本轮新增 ②：取样读输入数组，不读返回值**（M-1 原版从不用返回值）：任何取样器只读传入的 `sessions` 参数，不许调 orig 拿返回值再读；函数体内不许出现对 orig 返回值的赋值 / `.count` / 快速枚举 / retain。
- **本轮新增 ③：P-A 取样钩子在编码确认前默认下线**（REV16 闪退的教训）：编码未确认、两项校验未补齐之前，取样器不装；降级版（只记 entry 不做 KVC）也须先确认编码再装，不许先装后确认。
- **本轮新增 ④：contentH<=1 不许直接 return**（REV16 白块的截断点）：`BHSweepFixNearbyHeader` :252 与 `BHSweepFixMineHeader` :326 两处，算不出来时改为重试/后备 + 记诊断日志，不许静默放弃。
- **本轮新增 ⑤：(a) 约束问题用约束修法，不许再写 frame.y=0**（REV16 真机已证实 (a)）：topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）改 constant 或停用；frame 写 0 会被布局引擎推回来，再写就是同一修法第三轮（铁律：同一修法最多两轮）。
- **本轮新增 ⑥：白块验收以 dump 为准**（REV13/REV15/REV16 三轮的教训）：嵌套表 y、header 高度、首行完整，一律以 dump 为准；`nearby header fixed` 日志只作辅助，不许单独作为“修好”的证据。
- **本轮新增 ⑦：崩溃验收第一关不过不许往下做**（REV16 闪退的教训）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做；结果文件不许把“白块修了”写在“启动不崩”前面。

## §4 验收标准（一票否决项：4.0 → 4.1 → 4.2 → 4.3，任意一项不过即不可交付；P-A 谓词数据仍为“待取样器稳定运行后定”，不许写已定）

### 4.0 启动不崩 + 进聊天列表 3 次不崩（一票否决，**本轮第一关**）
- 启动 10 秒不崩（无 EXC_BAD_ACCESS / SIGSEGV / SIGABRT / 栈溢出 / 卡死）；进聊天列表 3 次不崩（从首页点进聊天列表，再返回，再进，3 次循环）；`074R17` 启动日志行（`build=074R17-20261208`）出现；崩溃日志无新增。
- **第一关不过不许往下做**（§3 新增铁律 ⑦）；结果文件不许把“白块修了”写在“启动不崩”前面。

### 4.1 白块（一票否决）
- 连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 全是 0、header 高 67、首行完整可见；`nearby header fixed` 日志补 before/after（header 现高、目标高、嵌套表 y 的 before/after）；`nearby y still 109` 行 0 次（或出现后 1 秒内回 0）。
- 约束修法（constant 改 0 或停用）的代码位置 + 改后 y-read 写进结果文件；skip 点诊断值 + (i)/(ii)/(iii) 判定写进结果文件。
- 验收以 dump 为准（§3 新增铁律 ⑥）。

### 4.2 我的页 / 开关恢复 / 面板 / F-1 / 残留行 / 深圳入口（一票否决）
- 我的页：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代）。
- 开关恢复：关爱心/关身边/关会话卡/关横幅/关通话/关我的VIP/关我的服务逐项重进验证（见 §1.4）；开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:366` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。
- 面板：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。
- F-1：进「奔波尔灞_」聊天连续进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。
- 残留行：`purgeResidual` 调用日志出现（purge 次数 > 0 或写明“本轮无残留行可 purge”并给出缓存为空的证据）；3 行 + 1 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）。
- 深圳入口：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 4.3 干净检出 + 行号 grep（一票否决）
- 编译前 `git clone` 新目录，不用本地改过的树；编译完成 0 error；编出的 dylib 里 `strings` 能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清（三句话）。
- 结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号与 `4345955`→新提交的 diff 一致；**行号错 1 处即不可交付**（REV12 的教训）。
- 计数口径（本轮基数）：replacement 19 个（若 §1.1 下线取样器变 18 个，逐个重算列出，写明增减）；guard 26 个（若下线取样器变 25 个，逐个重算列出）；`cellForRowAtIndexPath:` 4 处；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）。
- 旧 tag 文案清零：全仓库 grep `074R16` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）。

### 4.4 P-A 谓词数据（不验收“已定”，只验收“已取样”）
- P-A 谓词数据仍为**“待取样器稳定运行后定”**，不许写已定；取样器下线中，本轮**不验收谓词**；若恢复取样（完整版或降级版），验收只看取样日志是否出现（`P-A sess[i]` 行 + 字段值 + 样本数），不验收谓词结论。
- **不许写 `sessionId==-1` 或任何未取样的谓词。**

### 4.5 验收清单（按 §1 条目逐条打勾；未测写未测，不许写“通过”）
| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | 启动 10 秒不崩 + 进聊天列表 3 次不崩；编码原文 + 来源；取样器下线状态 | |
| 1.2 | 3 份 dump 嵌套表 y 全 0、header 高 67、首行完整；`nearby header fixed` before/after；skip 点诊断值 + (i)/(ii)/(iii) 判定 | |
| 1.3 | reload 后 5 秒 dump 里 8 cell + 蓝卡不存在；三假说判定；wallet/other/live 尺寸来源；划到底实测 | |
| 1.4 | 8 项开关恢复逐项通过；`switch off` / `restored` 日志；三路 key 一致 grep | |
| 1.5 | 点球到 present ≤0.5s、ring ≤1s（4 次全过）；单点不闪关；连点 3 次不闪关；收起 ≤0.5s；13 球逐个点名 | |
| 1.6 | purgeResidual 调用日志；3 行 + 1 cell 定性；当前布局行无隐藏占位 | |
| 1.7 | 进出「奔波尔灞_」聊天 3 次不闪退；`orig=1 -> 0` 首 100 次内出现；6 getter 全 `static int` | |
| 1.8 | 深圳入口去除或 hidden=1（写明哪种）；5 个候选 selector 存在性逐条 | |
| 1.9 | 计数重算 + 行号纠正 + 乱码修 + 注释更新 + P-A 字段口径 | |

## §5 交付（结果文件写到 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev17.md`，Minis 执行完立即推 GitHub，不等审查；成品包等父侧验过再交付）

- **逐条回应 §1**：每条写「做了什么 / 代码位置（文件 + 行号，以新提交 grep 实测为准）/ 日志或 dump 证据 / 验收结果」；没做的写「没做」+ 原因，不许写“已完成”冒充。
- **行号复核**：结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号错 1 处即不可交付。
- **计数口径**：replacement 19 / guard 26 / `cellForRowAtIndexPath:` 4 处为本轮基数（若 §1.1 下线取样器，replacement 18 / guard 25，逐个重算列出，写明增减）；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）；计数不重算就抄 18/25，视为没做。
- **探测项三档**：存在性 + `definesSelf` + `typeEncoding` 原文，逐条写（`§1.7a probe`、`§1.6 probe`、`§1.2 probe` 三类）；窗口内 0 行先写“窗口内 0 行，未证实”，不许外推为“没跑过”或“不存在”。
- **写法诚实**：没做的写「没做」+ 原因；未测的写「未测」+ 原因；不确定的写「未证实」+ 缺什么证据；**不许写“已完成”冒充、不许把日志的 y=0 当修好的证据、不许把 `hidden=1` 当去除写进结果文件、不许写 `sessionId==-1` 或任何未取样的谓词。**
- **§5 文件表补齐 11 个文件**（REV16 漏了 `BHOverlay.h` 与 `BHRemove.h`，本轮补齐）：`BHOverlay.m`、`BHOverlay.h`、`BHRemove.m`、`BHRemove.h`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHRev14Soulmate.m`、`BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`Makefile`——每行写文件名 + 行数 + SHA-256 前 12 位（以新提交 grep 实测为准）。
- **提交口径按 §0.0 写清**（三句话：代码提交是否含构建产物、树内产物 SHA、TanTa 干净检出产物 SHA；树 SHA 声称须写明计算方法或删除）。
- **本轮新增铁律 ① 的验收证据**：取样器下线状态（不装 / 降级版）+ 编码原文 + 来源 + 两项校验结果，逐项写进结果文件；若恢复取样，void 签名 + 读输入数组 + 两项校验逐项写进结果文件。

## §6 未闭合清单 + 安装指引（大白话）

### 未闭合清单（本轮结束后仍可能剩下的，写进结果文件 §6）
- P-A 谓词数据：取样器下线中，谓词未定；待取样器稳定运行后定（下轮再写过滤器）。
- 服务消息 / 小蓝情报局：本版仍在（取样器下线中，谓词未定）；REV15 已定位行 5 / 行 8，P-H 取样后定谓词。
- 我的页：三假说判定结果（§1.3）若证实 (b) 宿主重建，重建路径拦截可能留到下轮。
- 深圳入口：5 个候选 selector 存在性结果（§1.8）若全不存在，写“不存在，不做”并继续 hidden=1 兜底。
- 同城活动 / 动态类名：仍无证据，待 dump。
- SuperCall：`BDSuperCallBannerView4` 仍 0 个 dump 实例，未验证。
- 3 个空 plain cell：未归零（REV15 遗留，见 §0.2）。
- `estimatedHeightForRowAtIndexPath:`：未补（REV15 遗留）。
- `gridDataSources`：未用（REV15 遗留）。
- VC2 约束手术：未做（REV15 遗留）。
- 192104 官方账号文章页的 owner：未证实（REV15 遗留）。
- 聊天列表第 12 行隐藏 cell：本轮 §1.6 定性后若身份仍不明，留到下轮。
- 身边 3 个隐藏用户行（557/837/917）：本轮 §1.6 定性后若身份仍不明，留到下轮。
- soulmate 节流计数器 UB/GS 共用（L-7）：本轮可选修，不修写明理由。

### 安装指引（大白话，给 Arue 的话）
- 设备当前是 **REV15**（REV16 禁装，启动 3 秒闪退）→ **直接装 REV17（不要先回滚）**；REV17 若闪退回滚 **REV15**；REV14/REV12/REV10/REV9 都禁装，别碰。
- 先测**启动 10 秒不崩 + 进聊天列表 3 次不崩**，再测白块；取证改用**红色副球**（点一下就出 dump，别点主球三击——主球三击已拿掉）。
- 服务消息 / 小蓝情报局**本版仍在**（取样器下线中，谓词未定），别指望这版去掉；白块修没修好以 dump 为准，眼睛看 + 副球 dump 一起发回来。
- 装完先别急着测别的：启动 10 秒不崩、进聊天列表 3 次不崩，这两关过了再往下测；有一关不过就停手，把日志和 .ips 发回来，别硬测。
