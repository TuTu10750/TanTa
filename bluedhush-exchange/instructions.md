# 任务 074 REV19 · 断重入路 + 白块原生基线 + 编码归一化 + 蓝卡复测

- task_id: 074 REV19 · build tag `074R19-20261208`
- 基线：Ai-TuTu 提交 `3c3c73d`（074 REV18 代码提交，`3c3c73dde75541f570debd25b7839a9a4fd26de5`，父提交 `6f86694`，GitHub API 核实，2026-12-08 22:40:07 CST；起草前已核对父子关系，基线选对——3c3c73d 是 6f86694 的直接子提交，含 REV18 的好部件：persist 探针、M-1 参数形状比对、contentSize 兜底、sumH 哨兵不求和、frameH 守卫；REV19 修它的缺陷，不另起基线）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev19.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV18（REV18 已禁装，见 §0.4）
- GPT 辩论：GPT 会话 28 第一轮裁决已回（2026-12-08 23:16，思考 49 秒），记录在 `~/workspace/goals/bluedhush/hidden_files/gpt-rev19-round1-verdict.md`；**本任务书按裁决写**，裁决的三项关键修正（P0-0 独立 Sweep 状态 + 合并调度 + 只读视图层级定位；P0-1 先确认关插件原生几何基线再选约束，67/77/277 均不得未经验证直接定目标；P0-2 类型结构解析 + runtime API 二次验证，不许全局删数字）**全部落实**，缺一项即任务书不合格
- 执行顺序（写死，不许调换）：**P0-0 → P0-1 → P0-2 → 集成验证**，各自单独通过再组合测；不许用 P0-1 的布局结果掩盖 P0-0 的重入问题，不许用 P0-2 的 Hook 安装成功替代行为验证；不许三个 P0 同时改完再一次性真机试

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律（本次最重要的约束，全书以此为准）

**原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照（减少大量排错与兼容工作量）；② 再查 GitHub 类似项目；③ 然后才行动。不是靠猜靠想。** 本任务书起草前已做第 ① 步（见 §0.3，原工程对照逐项 grep 实测）；第 ② 步：本轮三个 P0 都是我们自己的运行时机制问题（UIKit 重入、Auto Layout 约束、ObjC 编码比较），GitHub 上无直接可抄的同类修法——不硬找一个“类似项目”凑数，写明“无直接对标”比编一个强。

**原话（Arue 2026-12-08 13:42）：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。**

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** Enhancer 反编译（F 轴）只定行为目标——替换体、调用顺序、缓存地址、orig 槽位一律不许照抄，必须按我们自己的运行时补丁机制重写。违反即不可交付。**REV10 的教训写在这里：REV10 把 Enhancer 反编译的 M-2~M-6 替换逻辑照搬过来，真机一打开就栈溢出闪退——原版没有我们的插件结构，照抄等于把别人的内脏塞进我们的身体，排异是必然的。**

**Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；他不喜欢多次解释授权这件事。** 任务授权问题上以他的说法为准，不再以“是否授权”为由拒任务；核对事实与证据照旧，但不质疑授权本身。

行号铁律（REV12/REV13/REV14/REV15/REV16/REV17/REV18 七轮前科，见 §0.1）：**任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样。** REV18 结果文件 §5 表 15 行里实测对 7 行、错 4 行、范围起止不准 4 行（`r17_setAllSessions` 写 :772 实测 :913——`6f86694` 的旧行号；syncTopHeader 安装写 :847-880 实测 :868-891；约束修法 + LastWriteY 写 :240-250 实测修法 :251-272、LastWriteY :264-267；§1.12 LastWriteY 写 :246-249 实测 :264-267；8 处范围起止各差 1–3 行；`cellForRowAtIndexPath:` 写 4 处实测 5 处；时间线写“执行 22:33–22:50、推送 22:43”，TanTa 实际推送提交 `1cbd776c` 是 22:41:43 CST）。本轮起草分身已对 `3c3c73d` 逐项 grep 实测（见 §0.5 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手，禁止凭记忆补行号。**凡引用 REV18 验收记录的行号，先以 `3c3c73d` 复核一遍再引用**——验收记录本身写对的部分可以直接引，但它的行号仍可能随文件改动位移，不许盲抄。

**提交口径（REV13/REV14/REV15/REV16/REV17/REV18 六轮的教训，本轮不许再写错）：** `3c3c73d` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；REV18 结果文件称工作树产物 dylib `86c380ba90e5`（278,152 B）、TanTa 归档的干净检出产物 dylib `b45172b17dc5`（278,152 B）、deb `1cfca44a7fc9`（79,742 B）、plist `8c97ffce`（76 B），父侧二进制核查已证实 TanTa 三件套与结果文件一致（deb 内 dylib SHA = 独立 dylib SHA，Mach-O arm64，tag `074R18` ×1、`074R17` ×0，取样串 0 处，key 串 1/1/3/2/2/1 全对）。同一源码两次编译 SHA 不同是正常的（ld64 每次链接生成新的随机 LC_UUID；源码里无 `__DATE__`/`__TIME__`）。结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。**树 SHA 的断言要么写清计算口径（算的是哪个目录、含不含 tree 条目、排序规则、用的什么命令），要么删掉**——REV14 的无口径树 SHA 已证明无法复现，本轮不许再写同款无口径断言。

硬约束总览（§3 铁律展开，一条都不能漏）：
- 同一方法只装一套钩子；**两个方法不许共用同一 replacement / 同一 flag**（REV13 M-4 的教训，已修，本轮保留）；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮；**写 replacement 前先查 076 类表**（TanTa `tables/objc_meta-7.50.3.txt`，SHA `85a51876…`，295,967 行；本地副本 `hidden_files/tables/objc_meta-7.50.3.txt`）：存在性、所属类、实例/类方法性质、类型编码原文先查表（贴表行号），再用真机运行时探测复核（表未展开分类，分类方法以运行时为准）。
- **新 replacement 写之前先核类型编码**（REV15 铁律，F-1 的教训）：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志，不许凭推测写签名。**本轮升级：只记编码不校验 = 没核对，等于直接放行——REV16 闪退就是这么放行的；编码比较必须比真实 ABI 类型结构，不许全局删数字（新铁律 ⑬，见 §1.3）。**
- **继承来的方法不许钩**（REV15 铁律，L-5 的教训）：安装前查 `definesSelf`（该类自己是否实现了该方法），继承来的方法只探不钩；`method_setImplementation` 改到超类方法会影响全部子类。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView（身边广告 cell 里有装饰性 PAG）；不许在身份确认前扩大隐藏范围（身边 3 个隐藏用户行 + 聊天列表第 12/15 行隐藏 cell 先记模型再决定）；不许动 072 与面板结构（§1.8 只做真机测量、不改代码）；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**（REV15 铁律，M-1 的教训）：同一目标的 sweep 藏行路径与高度归零路径，门控 key 必须相同；一处改 key、另一处漏改，等于没修。**本轮扩展到我的页服务 cell**：sweep 藏行、高度归零、数据层 `numberOfItems` 三路的门控 key 必须相同（REV16 已修完，见 §2）。
- **防抖必须覆盖全部关闭入口**（REV15 铁律，M-3 的教训）：点球、点空白、点分类球，三个关闭入口的防抖检查必须一致；只给其中一条加防抖等于没堵住闪关。
- **y=109 不许只改 frame 就声称修好**（REV15 铁律，M-2 的教训）：必须先核对约束来源（constraints / translatesAutoresizingMaskIntoConstraints / KVO / 回溯），给出约束修还是布局回调重断言的选择依据；日志的 y=0 是自证值，不许再当修好的证据。**本轮已定 (a)：见 §0.1，修法改成约束级（REV17 §1.2），frame.y=0 不许再当修法。**
- **白块验收以 dump 为准，日志 y=0 是自证值不许再当证据**（REV16 新增铁律）。
- **崩溃验收第一关不过不许往下做**（REV17 新增铁律 ⑦）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做。**本轮第一关加刷新（新铁律 ⑭）：身边页连续刷新 5 次不崩为最低门槛，刷新是 REV18 闪退的触发动作，必须进验收。**
- **目标值算坏时用 contentSize 兜底**（REV18 铁律 ⑧，见 §0.1）：ch < 1.0 时目标高必须取 contentSize，不许让目标值变成 1.0；sumH 求和时自动高度（rowHeight ≤ 0）不许直接取 −1.0 参与求和——−1.0 是 `UITableViewAutomaticDimension` 的哨兵值，不是高度。**本轮升级为新铁律 ⑫（见 §1.2）：contentSize/sumH/fallback 一律不许再推导目标高度，目标只认内容状态对应的三态值（176/277/423.5，中间态 322.5）。**
- **header 高度修法先定位再选，不许只写 frame 就声称修好**（REV17 铁律 ⑨）：写回后 +0.5s/+2s/+5s 记 header 高、probe header 约束清单、probe 宿主方法返回值/调用时机，三选一按 probe 结果；frame 写回只作兜底，不许当主修法。**本轮按 GPT 裁决改判：三选一里数据层暂不批准作首选、改约束 constant 最值得优先验证、刷新后重写 + contentOffset 不批准作主修法（见 §1.2）。**
- **写回后 +5s 的 header 高必须仍是目标值，「粘了 1 秒」不算修好**（REV17 铁律 ⑩）：REV17 刷新结束后写回只粘约 1 秒且无 dump 证实——本轮验收必须有写回后 +5s 的 header 高仍是目标值的日志 + 3 份 dump，缺一不可。**本轮升级：目标值本身改由内容状态对应的三态值定（176/277/423.5，中间态 322.5，见 §1.2 第 3 步），+5s 仍是该目标值才算修好；且多组 persist 重写已删，不许再用延迟重写追逐宿主状态。**
- **本轮新增铁律 ⑪：Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行**（REV18 闪退的直接原因，见 §1.1）：`didAddSubview:` 只标 dirty + 合并调度异步 sweep，不许同步跑 `inspectSubtree`/`sweepThrottled`；删 sweep 调用链里一切 `-visibleCells` / `-indexPathsForVisibleRows`；独立 sweepRunning 守卫，不与 `gIn_cellForRow` 共用；Sweep 内禁调 `reloadData` / `beginUpdates` / `endUpdates` / `layoutIfNeeded` 等会触发同步 cell 创建的 API；只读视图层级遍历定位嵌套表，认不出就安全跳过、不退回 visibleCells；幂等；defer once 不许变无限重试。
- **本轮新增铁律 ⑫：Header 高度必须有唯一、可验证的权威来源**（GPT 裁决，见 §1.2）：删所有由 contentSize / sumH / fallback 动态推导目标高度的逻辑；sumH 量测与写入分离，rowHeight=-1.0 哨兵不参与求和，sumH==0 或测量失败时 fail-closed（不写高度、不补 contentOffset）；目标连续 3 次刷新稳定、无 277→67→77 或 67↔77 振荡；67、77 均不得直接定为目标（77 已排除出候选；67 留给下一轮）；目标高度按内容状态写死三态（176/277/423.5，中间态 322.5）；**禁止在数据状态不匹配时强制修改 #5**；删 +0.5s/+2s/+5s 多组 persist 重写；frame-only 写回不许再当修法。
- **本轮新增铁律 ⑬：类型编码检查必须比较真实 ABI 类型结构**（GPT 裁决，见 §1.3）：只剥顶层 ABI 偏移数字（`v24@0:8d16` → `v@:d`），嵌套类型内数字保留（`[4d]` vs `[8d]` 不同）、限定符保留（`r^v` vs `^v`）、对象与 block 区分（`@` vs `@?`）、未知编码 fail-closed；用 `method_getNumberOfArguments` / `method_copyReturnType` / `method_copyArgumentType` 做二次验证；不匹配安全跳过并记 expected / actual / mismatch reason；日志区分五种状态；不许用全局删数字的正则表达式当最终校验。

### 0.1 REV18 验收结论 + REV18 真机结论（本轮的全部缺陷输入）

**REV18 验收记录（`rev18-verification-summary.md`，185 行，2026-12-08 22:51；Verdict：条件交付，真机未测）**：0 致命，0 中危，2 低危。REV16 的闪退路径已在代码侧消除（取样器默认下线、r16 全删、降级版 void 签名、definesSelf + 返回码 `v` 校验）；F-1 soulmate 状态层未动且逐行复核仍成立；白块三处修法（守卫改 contentSize 兜底、sumH 哨兵不求和、frameH 守卫）不装新钩子、不改回调签名、不引入新的闪退路径——**这句“不引入新的闪退路径”已被真机推翻**（见下）。

- **中危 0 条**：REV17 中危 M-1 已修好（参数形状比对已补，`BHInstallSetAllSessionsSampler`，:951-960）——`enc[1]=='@'`（self）、`enc[2]==':'`（SEL）、`enc[3]=='@'`（一个对象参数），逐项记日志（:956），不符记 skip 并返回（:957-960）。`BH_ENABLE_PA_SAMPLER` 在基线里仍是 0（:905，本轮按 §1.5 改 1）。→ §1.3 的归一化修法只动比较方式，不重做参数形状比对。
- **低危 L-1（结果文件计数与行号错误，第七轮重演）**：replacement 写编译态 18 / 源码态 19，实测 **编译态 19 / 源码态 20**——漏数了本轮新增的 `r18_syncTopHeaderWithHeight`（:856，安装 :889，接线 :575）；guard 写编译态 25 / 源码态 26，实测 **编译态 26 / 源码态 27**——漏数了新增的 `gInR18SyncTopHeader`（:855）。§5 行号复核表 15 行里实测对 7 行、错 4 行、范围起止不准 4 行（`r17_setAllSessions` 写 :772 实测 :913；syncTopHeader 安装写 :847-880 实测 :868-891；约束修法 + LastWriteY 写 :240-250 实测修法 :251-272、LastWriteY :264-267；§1.12 LastWriteY 写 :246-249 实测 :264-267；8 处范围起止各差 1–3 行）；`cellForRowAtIndexPath:` 写 4 处实测 **5 处**（多 1 处是 `BHRemoveDelegatePatch.m:118` 注释里的提及）；时间线写“执行 22:33–22:50、推送 22:43”，TanTa 实际推送提交 `1cbd776c` 是 22:41:43 CST。文件表本轮全对（11 个文件行数 + SHA-256 前 12 全部一致）。→ §1.12。
- **低危 L-3（干净检出未独立复现，与 REV16/REV17 同款）**：结果文件称 `/root/clean18` 22:40:07–22:40:29 0 error、22:43 推送；验收方无沙箱编译，未独立复现；但时序自洽（提交 22:40:07 → 干净编译结束 22:40:29 → 推送 22:41:43 CST），干净 dylib `b45172b17dc5` ≠ 工作树 `d9c31880450c`（独立重编的旁证）。→ §4.3。
- **编码未拿到实证（本轮第一批，见 §1.5）**：结果文件 §1.5 明确写“没拿到真实方法签名”（设备容器未导出，`rg -i 'BHOverlay|ips'` 全空；窗口内 0 行 = 未证实，不写「不存在」）。→ §1.5。

**REV18 真机测试分析（`rev18-test-analysis.md`，282 行，43,687 B，2026-12-08 23:15；证据：Arue 22:57 反馈 + 3 份 dump + 1 份日志 + 1 份 .ips + 1 张截图）**：

- **Verdict：REV18 禁装，回滚 REV17。** 理由只有一条，但致命：REV18 引入了 REV17 没有的新闪退——启动后 16.2 秒，身边页刷新时主线程 SIGABRT（`abort() called`），崩溃 dylib 的 LC_UUID `4c4c4416-5555-3144-a12e-6215fe81081c` 与已交付 REV18 dylib 逐字节一致，崩溃链全程穿过我们自己的三个函数（cellForRow 替换 → didAddSubview 钩子 → walk 里调 `[nested visibleCells]`），最后 UIKit 在重入的 `_createPreparedCell` 里抛异常、无人接住、直接 abort。这不是 REV16 的 void/NSArray* 机制，是新机制：**建 cell 过程中同步跑 sweep，`visibleCells` 触发重入建 cell**。REV17 真机 56 秒没崩过，REV18 16 秒就崩。→ §1.1（P0-0）。
- **白块没修好，而且多了一种坏状态**：三份 dump 证明 header 高在 **277 ↔ 67 之间来回跳**（22:54:20 是 277 白块态，22:54:26 是 67 塌陷态，22:54:41 又回到 277）；日志里 target 自己也在 67 ↔ 77 之间翻（`header fixed` 两行方向相反，persist +0.5s/+2s/+5s 三组全是先报 277 再重写回 67、紧接着 target 又变 77）；截图实测首行头像顶边在 77pt、导航栏底边 103pt，**约 26pt（头像的 43%）被导航栏吞掉**——白块和吞一半是同一根因的两种表现：header 高被 frame 写回改了，但 contentOffset 没补偿，宿主又用约束/模型把它推回去。→ §1.2（P0-1）。
- **§4.0 第一关没过**：启动 16.2 秒闪退（REV16 是 3 秒）；进聊天列表 3 次无证据（崩溃会话只有身边页；重起会话日志里只有 3 次 tab 点按，无聊天列表 dump）。按 §4 门控，后面的项都不用再算「通过」。
- **§4.1 白块没过**：fallback 确实是 `sumH=0.0 -> contentSize 67.0`（日志 :917），但 target 下一轮就翻成 77.0（:1090）；persist +5s 的 header 是 277 不是 67（:2090）；dump 里首行不完整（截图 26pt 被吞）、pills 不可见；嵌套 y 是 109/0/0（:20 还是 109）；header 高是 277/67/277。**P0-1 的守卫修好了（ch 不再是 1.0），但量测本身还是坏的（sumH 恒 0.0）。**
- **蓝卡：移除本身在工作，REV17 的 hidden=0 是时序**：本轮三份 dump 全是身边页，没有我的页 dump，P0-3 的 dump 复测仍未做；但日志 22:54:36 有一行 `removed BDMineVipPurchasePrivilegeCardView (key=BHSwitch_no_mine_vip)`，Arue 口头也说「前几个版本就看不见了」——日志 + 口头一致指向「扫藏在跑、视觉上一直藏着」。REV17 dump 里那次 hidden=0 更可能是 dump 抓在 sweep 动手之前（或重建后还没来得及藏），不是退化。→ §1.4（P0-3，只复测，不修）。
- **P0-2 定位反而有新收获**：r18 的 `synchronizeTopHeaderWithHeight:` 透传钩子**没装上**——不是方法不存在，是编码检查写死了精确字符串 `v@:d`，而真机 `method_getTypeEncoding` 返回的是带偏移量的 `v24@0:8d16`，被判 `enc shape mismatch` 跳过（日志 :670/:671）。但这行日志顺带把编码本身送出来了：`syncTopHeader` 是 void + 一个 double；`p_topHeight` 是 `d16@0:8`、返回值 101.0（当时 headerH=77.0，两者不是同一个量）。另：`BDNearbyHeaderView` 自带一条高度约束 `NSLayoutConstraint const=77.0`——frame 写回打不过约束，这是 277/77 推不回去的另一半原因。→ §1.3（P0-2）、§1.2。
- **其余验收项**：M-4 正常（`p_shouldShowCallModule` 39 行，`orig=1 -> 0`）；M-5 入口正常、视觉未测；M-6 安装了、未验证；F-1 未过（只有 1 行 soulmate 且 orig=0→0，无聊天窗口视觉）；开关恢复、面板、P-A 谓词、深圳入口数据层全部未测/未做；聊天列表隐藏 cell 未测；官方号开关未测；r18 钩子没装上（新缺陷）；残留行 0 残留（明文，64 行 `walk purge residual … = 0 (缓存为空)`）；嵌套表 2 plain cell 仍在、未归零；深圳入口只藏未除（:20 可见、:26/:41 藏）；`P-A install: typeEncoding=…` 本轮依然没有。→ §1.5–§1.11。
- **075 类表任务结果（2026-12-08 23:06，Minis 22:58–23:05 执行，结果文件 115 行 9,206 B）**：**沙箱里那份 `objc_meta.txt` 从来就没存在过**——`/root/blued/` 目录整个不存在；全盘 + 记忆库 + TanTa 共 12 处搜过，全 0 命中；2026-12-07 的三条旧记录（074 主任务 17:50、REV6 21:21、069 13:01）早就写过“表不存在”；各轮实际一直用真机运行时探测（`class_getInstanceMethod` / `definesSelf` / `method_getTypeEncoding`）替代。沙箱 `/root/blued.dylib`（2,826,832 B，SHA `7ac5c1ff…`）无 `__objc_methtype` 段，只有 59 条零散编码串，反查不出方法级编码。`-setAllSessions:` 仍无实证（C 级推理不变），REV18 取样器继续下线。**结论：任务书与铁律里“写 replacement 前先核 objc_meta.txt”是一条没有实物支撑的引用，本轮起改为运行时探测优先，076 类表出来后为辅核对（076 已于 2026-12-08 23:35 出表，编码已确认 `v24@0:8@16`，见第 10 行；本轮铁律改为先查表，见 §1.5）；不许再以“表里有”写没核过的行号。**

**GPT 第一轮裁决（`gpt-rev19-round1-verdict.md`，18,455 B，2026-12-08 23:16，思考 49 秒；会话 28 第一轮回复的要点记录）**：

- **总裁决**：REV19 按三个独立 P0 修，不许合并成一次“调整后真机试试看”。三个问题分属不同层面：P0-0 是 UIKit 更新过程中的同步重入；P0-1 是 Header 高度的多个控制源互相覆盖，且测量数据无效；P0-2 是运行时类型编码检查过度严格，导致合法方法被跳过。最强反对者的关键质疑（GPT 同意）：如果 REV19 只是删 visibleCells、把高度改成 77、把编码里的数字删掉，那还是用三个局部修补掩盖三个未闭合的控制问题。REV19 必须建立三条原则：① Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行；② Header 高度必须有唯一、可验证的权威来源，不能跟随 contentSize 振荡；③ 类型编码检查必须比较真实 ABI 类型结构，不能比较格式化字符串，也不能粗暴删除数字。**最终裁决：不批准直接按“删 visibleCells + 改 77 + 删除数字”实施。必须在任务书中落实的三项关键修正：P0-0 增加独立 Sweep 状态、合并调度和只读视图层级定位；P0-1 先确认插件关闭时的原生几何基线，再选择真正控制外层 Header 的约束，67、77、277 均不得未经验证直接定为目标；P0-2 使用类型结构解析与 runtime API 二次验证，不能全局删除数字。完成以上修订后，REV19 才具备可执行性。**
- **P0-0**：我方三条方向基本正确但不完整。定为：didAddSubview: 只标记 dirty 并安排异步任务；删除 Sweep 中所有 `-visibleCells` 调用；增加独立的 Sweep 执行锁和 cell 构建期守卫；Sweep 只在主线程、延后到当前 UIKit 更新调用栈退出后执行；Sweep 采用合并调度，不允许递归调度；Sweep 不得调用会触发 cell 创建或布局更新的 API。单纯 dispatch_async 不够：异步只解决“当前调用栈同步重入”，Sweep 内部若再触发同步布局/表格更新，新的 didAddSubview: 又安排 Sweep，可能形成跨 RunLoop 的重入振荡。反例 A（只用 gIn_cellForRow 守卫）：守卫只盖 cellForRow，Sweep 从 didAddSubview 进入，原守卫没覆盖完整路径；即使把守卫加在 Sweep 入口，Sweep 被调度时 cell 构建已结束（gIn_cellForRow == NO），Sweep 内部又触发新的 cell 构建。反例 B（删 visibleCells 后 Sweep 失去定位能力）：真实风险，但不是保留 visibleCells 的理由——改用只读视图层级遍历定位目标嵌套表及其 Header，无法唯一识别就停止本次处理，不能退回 visibleCells。反例 C（异步任务漏掉刷新当下的状态）：正常代价——允许当前帧暂时保留宿主原生状态，不允许当前帧同步破坏构建过程，不允许无限重试追逐中间状态。→ §1.1。
- **P0-1**：REV19 不得继续让 Header 目标高度跟随 contentSize。现有证据足以证明原有量测链不可靠（sumH == 0；rowHeight == -1.0 是自动尺寸哨兵；contentSize == 67.0 不等于 Header 目标高度；Header 模型高度 277 与内部约束 77 不一致；frame-only 写回被约束覆盖；persist 三组延迟重写仍出现 277→67→77 振荡）。但现有证据还不足以证明 77 pt 就是宿主原生 Header 的正确目标高度。**裁决：先做关插件对照，确认宿主原生 Header 的真实几何状态；然后以宿主原生基线为目标，不再以 contentSize 推导目标值。** 67 是 fallback 写入的 contentSize（塌陷状态高度，不可直接作为目标）；77 是 `BDNearbyHeaderView` 内部约束高度（候选值，需关插件确认）；277 是宿主模型或外层 Header 当前高度（不能直接认定为正确值）。最强反对者的问题：如果宿主原生 Header 本来就是 77，为什么模型会推 277？是否 277 才是正确外层容器高度，而 77 只是内部某个子视图高度？这是必须验证的边界。三选一裁决：数据层暂不批准作首选（需宿主原生调用链证据）；改约束 constant 最值得优先验证（但必须先只读确认真正控制外层高度的那条约束的 firstItem/secondItem/active/是否被宿主重置）；刷新后重写 + contentOffset 不批准作主修法（最易再振荡，删多组 persist 重写）。→ §1.2。
- **P0-2**：不能采用“删除所有数字，然后比较 v/@/:/d/f 字符串”的粗暴归一化。方向正确（剥掉数字与偏移量、只比对类型序列），但必须限定为：只忽略方法编码中各类型之间的 frame size / argument offset 数字；保留并比较每个参数的真实类型结构、参数数量、返回类型和必要的类型限定符。规则 A–E（见 §1.3）与验收矩阵（`v@:d` vs `v24@0:8d16` 通过，vs `v@:f` / `v@:i` / `v@:dd` / `d@:d` / `v@:@@` 拒绝，未知编码安全跳过）照抄进任务书。→ §1.3。
- **执行顺序**：P0-0 → P0-1 → P0-2 → 集成验证，各自单独通过再组合测；不得用 P0-1 的布局结果掩盖 P0-0 的重入问题，也不得用 P0-2 的 Hook 安装成功替代行为验证。

**关插件原生基线分析（`rev19-baseline-analysis.md`，215 行，23,836 B，2026-12-08 23:48；证据：Arue 23:38 上传的 5 份 dump + 1 份日志 `BHOverlay-f5a45254.log`（186,325 B，1,914 行，23:37:44–23:38:10）+ 3 张截图）**：

- **结论：基线有效（可用），但不是全卸载，是“开关全关”基线。** 插件 REV18 仍在加载（dump 首行 tag `074R18-20261208`、截图里取证红球与悬浮球都在、日志通篇 `[BHRemove]` 行）；去广开关全关是实的（`removed ` 0 行、M-4 195 行全 pass-through、三卡片/蓝卡/两聊天卡/深圳入口全可见）；sweep 的改 header 路动了 3 次手（改 header 不被去广开关门控），但宿主每次 1 秒内把高度推回 423.5，三份身边页 dump 的行网格全部符合 423.5 几何。
- **五项结论：① Header 外层原生高 = 423.5pt**（日志三次改写前全 423.5、宿主 #5 约束 const=423.5 active=1、三份 dump 行网格全符；构成 109 嵌套表 y 偏移 + 101 三卡片行 + 146.5 通话行 + 67 空行 = 423.5；101+146.5+67 = 314.5 = contentSize）。**② #5 约束（`BDNearbyHeaderView` 高，const=423.5，active=1）就是控制外层 header 的那条**，GPT 方案 2 前置条件已满足；#4（TopFix 高 247.5）只管 TopFix；sweep 原目标 247.5 是错的（拿 TopFix 高当 header 高）；`p_topHeight` 返回 247.5 也不是 header 高。**③ 导航栏底边 ~103pt、首行头像顶边 ~433.5pt**（423.5+10 行内 inset），无被吞。**④ pills hidden=1 是宿主自藏**（开关全关还藏着，removed 0 行），REV19 不许再把“让 pills 可见”当目标。**⑤ 67/77/277 全不是原生**：67 = 一格空行高；77 只在 REV18 塌陷态出现过一次；277 = 423.5−146.5（M-4 拿掉通话行后宿主重算值）。
- **两条限定：限定 1**——开关全关非全卸载，下次采基线要么全卸载、要么给 sweep 加总开关；**限定 2**——233841 在日志窗口之外（23:38:41 vs 日志止于 23:38:10），无日志可对，只以 dump 几何为准。
- **修法建议（基线分析 §5）**：选方案 2（改 #5 约束），目标 176（卡片+通话都从数据层拿掉 + 偏移保持 109：109+67），67 留给下一轮；硬约束 H ≥ 93（103−10），67 必然吞 26pt 须配 contentOffset 补偿，176 不用补偿、不吞，白块从 174pt 缩到 73pt；第一步先找卡片行 SceneMatching 数据层来源（delegate 是 `BDNearbyTopFixView`，具体方法未知，不许猜）；找不到则诚实 fallback 277（不振荡、不吞，白块还在），不许硬编 176。→ §1.2。

**GPT 第二轮裁决（`gpt-rev19-round2-verdict.md`，11,942 B，2026-12-08 23:51，思考 18 秒；总裁决“需修改后执行”）**：

- **总裁决**：认可方案 2（改 #5 约束）与 176 有条件成立，但不批准任务书直接写成“找到卡片行数据层 → 拿掉卡片行 → #5 改 176”——176 要求卡片行 101pt 与通话行 146.5pt 都已消失，只移卡片、通话仍在时目标应为 322.5（423.5−101），不得写 176；这是 P0-1 最重要的逻辑缺口。
- **§1 423.5**：高度结论可信，表述为“宿主稳定恢复的 Header 几何基线”（三方勾稽：#5 active constraint 423.5、三份 dump 外层几何 423.5、日志三次改写前均为 423.5；分解 109+101+146.5+67=423.5，101+146.5+67=314.5=contentSize）。最强反对者：109 是位置量不天然等于高度分量——任务书应确认 109 与 314.5 同一坐标系、109 是 Header 顶部到嵌套表内容起点的有效空间、314.5 是从嵌套表起点到内容终点的实际 extent、两者无重复计入。插件仍加载，423.5 证明的是“插件加载、开关关闭时宿主能恢复到 423.5”，不能完全替代全卸载原生基线。
- **§2 #5 归属**：已充分确认，方案 2 的“对象选择”前置条件成立（#5 是 `BDNearbyHeaderView` 高度约束、constant=423.5、active=1；#4 的 247.5 只管 TopFix；`p_topHeight` 返 247.5 不是 Header 高）。但 #5 是当前几何控制器，不等于 constant 是唯一状态来源——宿主刷新时可能重新设置 constant。REV19 必须补充：修改 #5 前确认 owner、firstItem、secondItem、当前控制的 dimension、宿主刷新后是否重新设置 constant、约束更新的正确时机、是否存在其他控制外层 Header 的 active constraint（最小只读闭合，不用大范围重查）。
- **§3 176**：算术正确，但必须两个数据行都已移除。状态表：原生 109+101+146.5+67=423.5；卡片隐藏+通话移除 109+101+67=277；卡片+通话均移除 109+67=176；偏移归零 0+67=67。176 = 卡片 101 已移除 + 通话 146.5 已移除 + 顶部 109 保留 + 空行 67 保留。只移除卡片行而通话行仍存在，目标应为 322.5（423.5−101），不得写 176。176 不用 contentOffset 补偿正确（176+10=186，导航栏底边 103，保留约 83pt 间隔）。67 必然吞 26pt 在当前几何下正确（67+10=77，103−77=26），但“必然”应限定为当前几何条件。
- **§4 277 fallback**：有条件批准，277 是安全 fallback 不是理想目标。顺序认同（先找卡片行数据层来源 → 自研数据层路径移除 → 通话行也已移除的前提下 #5 设 176 → 找不到卡片路径则退回 277 → 不许硬编 176、不许回 67）。但 277 仍要求通话行已移除；卡片路径找不到且通话行也没移除，正确 fallback 是 423.5 不是 277。277 安全（277+10=287，远高于 103），但保留 101pt 卡片行空间、白块可能继续存在，必须如实标记为白块未完全消除，不得误报为“白块已修复”。任务书必须明确三种结果：目标态 176（卡片+通话均移除，109+67 保留）；安全 fallback 277（卡片内容仍占 101pt，通话已移除，不吞首行，白块未完全消除）；保守 fallback 423.5（卡片或通话状态无法确认时，保持宿主稳定原生几何，不强制写入不匹配的高度）。
- **§5 pills**：认同宿主自藏，REV19 不再以“让 pills 可见”为目标；但“宿主自藏”是当前状态归属，不等于所有账号/宿主状态下都应隐藏；后续产品需求要显示 pills 应作独立功能需求，不混进 P0-1。任务书写法：REV19 P0-1 不修改分类 pills 的 hidden 状态，当前 hidden=1 归属于宿主状态，作为已确认的原生行为处理，不得将 pills 可见性纳入 Header 修复验收。
- **§6 两条限定**：限定 1（开关全关非全卸载）降低绝对原生基线证明强度，不推翻 423.5；下次必须增加一次最小全卸载对照（只确认四项：Header 外层高度、#5 constant/active、嵌套表 y 偏移和 content extent、pills hidden 状态；全卸载后仍为 423.5 则现有基线可升级为真正原生基线，否则重审插件仍加载时的 Header 写入路径）。限定 2：233841 是日志窗口外的独立 view dump，不参与日志事件关联，不用于证明该时刻 Hook 执行顺序。
- **§7 最强反对者四个漏洞**：A）176 可能与宿主真实数据状态不一致（两数据行没同时移除，176 只是几何强制值，可能内容裁切/子视图越界/宿主刷新写回/空白或布局异常再现；写入 176 前确认两数据行都已从有效内容状态消失）；B）约束 constant 修改后宿主可能重新赋值（验收不能只验“写入 176 成功”，必须验刷新后仍为 176、再次进入附近页仍为 176、连续三次刷新后不恢复 423.5、不需要多组 persist 维持；若宿主会重设 #5，必须在宿主完成数据更新后、约束最终布局前选正确时机，不靠延迟重写追逐）；C）109pt 顶部空间可能是另一条布局控制（176 稳定性验收还要检查嵌套表 y 是否仍为 109、67pt 空行是否仍存在、实际 Header 底边是否为 176、首行头像是否位于 186pt 左右）；D）不要把“高度稳定”误认为“内容完整”（必须验证剩余内容确实只包含预期的 109+67 两部分，没有误删其他宿主内容）。
- **GPT 给的“REV19 P0-1 最终任务书补正”全文（6 节 + 汇总表）已逐条落进 §1.2**：1 基线认定、2 唯一高度来源、3 目标高度前置条件、4 禁止行为、5 几何安全条件、6 真机验收九条 + 漏洞 A–D 检查。→ §1.2、§4.1。

### 0.2 REV19 缺陷承接（逐条落点，不许漏）

| 缺陷 | 等级 | 落点 |
|---|---|---|
| REV18 新闪退：建 cell 中途同步 sweep 调 `visibleCells`，重入 `_createPreparedCell`，UIKit 抛内部一致性异常 → SIGABRT（16.2 秒，身边页刷新时） | **P0-0（本轮第一）** | §1.1 |
| 白块未修：header 高 277↔67 振荡、target 67↔77 翻转、sumH 恒 0.0、persist +5s 仍是 277、首行 26pt 被吞；pills hidden=1 已定为宿主自藏（基线分析 §3.4） | **P0-1（本轮第二）** | §1.2 |
| r18 钩子没装上：编码检查要求 `v@:d` 精确四字符，真机返回 `v24@0:8d16` 被判 mismatch 跳过 | **P0-2（本轮第三）** | §1.3 |
| 蓝卡 hidden=0 翻转已定为时序（REV18 分析 §4），只差 dump ×2 盖章 | **P0-3（本轮第四，只复测，不修）** | §1.4 |
| `-setAllSessions:` 编码已确认 `v24@0:8@16`（void，076 表 :5736），REV16 根因彻底证实；取样器本轮恢复（宏改 1，保留两项校验） | P1（编码已确认，不阻塞 P0） | §1.5 |
| REV18 验收 L-1：结果文件计数/行号错（第七轮重演） | 低危（并入 §1.12/§5） | §1.12、§5 |
| REV18 验收 L-3：干净检出未独立复现 | 低危 | §4.3 |
| REV18 真机：我的页 8 cell + 蓝卡仍只藏未除；三假说未判 | P1 | §1.6 |
| REV18 真机：开关恢复 8 项、面板、F-1、残留行定性、深圳入口、P-A 谓词全部未测/未做 | P1 | §1.7–§1.11 |
| REV18 真机：聊天列表第 12 行（y=860）+ 第 15 行（y=1085）隐藏 cell、身边页 3 隐藏用户行身份未知 | P1 | §1.9、§1.11 |
| REV18 真机：嵌套表 2 plain cell 未归零；`estimatedHeightForRowAtIndexPath:` 仍没补；SuperCall 仍无视觉验证 | P1 | §1.9、§1.11 |
| REV18 真机：pills 容器 hidden=1 的原因已证实为宿主自藏（基线：开关全关还藏着，removed 0 行） | 已闭合（不修，见 §1.2 第 8 步） | §1.2 |
| REV18 真机：y109 的 backtrace 行本身是坏的（同一帧重复 11 次），以后别再拿它当定位证据 | 记一笔（§3 铁律） | §3 |

### 0.3 原工程对照（只取行为目标，不取实现模板——Arue 2026-12-08 13:42 立规；本轮起草前已复核，行号 grep 实测）

本轮起草前已复核 `rev9-vs-original-comparison.md` 与 `rev9-deep-dive-2.md` F 轴，对照结论如下（**只作排错对照参考，不直接照抄原版；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写**）：

- **M-5 聊天 header 高度方法（本次 §1.2 的对照，关键一条）：原版 Enhancer 的五处高度/取头方法开关开全返 0.0/nil。** F 轴反汇编（C 级行为证据，`rev9-deep-dive-2.md` :71-75）：`preferredHeight` 返 0.0（`0x6b27c`）、`p_contentHeight` 返 0.0（`0x6b540`）、`p_baseHeaderHeight` 返 0.0（`0x6b4e4`）、`preferredHeightForCallSection:liveSection:items:` 返 0.0 不调 orig（`0x6b2d8`）、`p_sessionCallLiveHeaderIfNeeded` 返 nil（`0x6b21c`，最强的一口）；门控 key 均为 `HeIsNoCallHeaderEnabled`。只取行为目标——“**宿主高度方法由开关门控，开关开返回目标值**”；**不取实现模板**——replacement 地址、orig 槽位、helper 调用一律不许照抄。更重要的一点：**M-5 的五处方法全是聊天 header（`BDSessionCallLiveHeader`）的**，我们自己的 `p_baseHeaderHeight` 钩子（`BHRemoveDelegatePatch.m:421`，文件与 `6f86694` 字节一致）也是聊天列表头——**身边页 header 高 277 的来源不在 M-5 里**。不许把 M-5 的返 0.0 照搬到身边页方法上，那是 REV10 照抄栈溢出的同款错误。
- **身边页 header 高的宿主方法在原版里 0 命中（本次 §1.2 按三态目标修的对照依据）**：`p_topHeight` / `synchronizeTopHeaderWithHeight:` 在 Enhancer 里 0 命中（`rev9-deep-dive-2.md` :11、§1.8 :107-109），仍是 D 级，无原版行为可抄。原版从未面对过身边页三层嵌套表 + 277 header 的结构，无原版解法可抄——REV19 的 P0-1 按基线 + 三态目标修，不许凭空选一个“原版就是这么做的”修法。
- **sweep / frame 改写 / didAddSubview 触发在原版里零先例（本次 §1.1 的对照依据）**：原版三处资料里没有任何“建完再藏”的轮询式做法（`rev9-vs-original-comparison.md` :90：设计文档 grep `sweep` / `didAddSubview` / `定时` / `轮询` 零命中；`hooo` 零命中；fkj 零命中；Hush 三模块零命中）；§1.1 的手段（改嵌套表 frame y + 重设 `tableHeaderView`）在原版三处资料里零先例（同文件 :38-41），原版面对 header 高度问题时登记的杠杆是宿主自有同步方法（`p_topHeight` / `synchronizeTopHeaderWithHeight:`），不是 frame 改写。**结论：`BHSweepFixNearbyHeader` 的高度收敛是我们自己的手法，P0-0 的重入隔离与 P0-1 的基线修法按我们自己的机制写，不许声称“原版就是这么做的”；原版只告诉我们“宿主方法才是正路”，不给实现。**
- **M-2 我的页 VIP 卡宿主方法（本次 §1.4 的对照）**：F 轴反汇编（C 级，`rev9-deep-dive-2.md` :50-52）：`vipCardHeight` 类方法（`0x8763c`）与实例方法（`0x87698`）开关开返 0.0；`updateVipCardHidden:`（`0x876f4`）无分支、恒调 orig，但参数改写为 `arg | 开关`——开关开强制 hidden=YES，关则原参数透传；`updateVipCard`（`0x8774c`）先调 orig，开关开 → `[self vipHeaderView] setHidden:YES`。门控 key 均为 `HeIsRemoveMineVipEntryEnabled`。只取行为目标——“**VIP 卡显隐由宿主方法 + 开关门控，藏匿动作发生在宿主方法里**”；不取实现模板。蓝卡复测（§1.4）只定 REV17 hidden=0 的时序性质，不按这个行为目标改代码。
- **M-3 服务 cell 尺寸方法（本次 §1.6 的对照）**：`sizeForItemAtIndexPath:` **不是返回 `CGSizeZero`**（F 轴 §1.7 逐指令证实）：先调 orig 取 CGSize；仅 section 0、开关开、且缓存 double > 0 时，高度减缓存值，宽度不变；其余情况原样返回。真正收槽位的是 `numberOfItemsInSection:` 按类返回 0 + `cellForItemAtIndexPath:` 按类藏 cell + 异步 `reloadData` + VC2 约束手术。**REV19 任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法**（铁律，见 §3）。
- **M-1 聊天卡数据层（保留对照，§1.5 的背景）**：原版 M-1 从不用返回值——原版机制是推荐卡会话在进会话数组前就被过滤/跳过插入，卡片视图永不创建；原版证据 `hooo:6548/6549/6553`（`setAllSessions: 过滤 1 项推荐卡`）。只取行为目标——“在 `setAllSessions:` 层过滤，让目标会话根本不进数组”；谓词不许照抄原版的 `sessionId==-1`：服务消息与小蓝情报局是常驻官方账号会话，不是原版日志里的单张 `sessionId=-1` 推荐入口卡。**谓词必须由取样定，取样器稳定运行之前不许写任何过滤器。**

### 0.4 回滚与升级基线

REV18 已验收为**条件交付**（0 致命、0 中危、2 低危，2026-12-08 22:51），但**真机首测已推翻条件交付的前提**（启动 16.2 秒 SIGABRT 新闪退 + 白块 §4.1 全军覆没）。**REV18 禁装**，加入 REV16/REV14/REV12/REV10/REV9 的禁装之列。**设备当前应为 REV17**（Arue 23:15 分析结论后回滚；若设备上仍是 REV18，立即降级装 REV17 三件套，不要在 REV18 上重试）。REV17 三件套（deb `c0e7c734684d…` 78,034 B、dylib `f9a78313d776…` 261,696 B、plist `8c97ffce…` 76 B）在 `~/workspace/browser_downloads/sess-rev17-20261208/` 有存档。**REV19 从 REV17 升级安装**，不许先回滚再装（已经是 REV17 的直接升级）。**REV19 若闪退，回滚 REV17，不回滚 REV15**——理由：REV17 是最近一个在真机上过 §4.0 第一关的版本（56 秒、多页、0 崩溃），白块问题与 REV18 相同（277），但没有新闪退；REV15 更老，只当 REV17 也不行时的第二 fallback。**REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点（沿用 REV18 §0.5 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | REV18 真机测试分析 `rev18-test-analysis.md`（282 行，43,687 B，2026-12-08 23:15） | §1 .ips 崩溃链（新机制 SIGABRT）、§3 白块/吞一半（277↔67 振荡、target 67↔77 翻转、sumH 恒 0.0、截图 26pt 被吞）、§4 蓝卡时序结论、§9 REV19 清单 12 条、§10 验收项状态表 | A（真机实测 + .ips + dump + 日志 + 截图） | **本轮 §0 的核心证据锚点**；§1.1–§1.4 的全部真机输入 |
| 2 | GPT 第一轮裁决 `gpt-rev19-round1-verdict.md`（18,455 B，2026-12-08 23:16） | 总裁决（三条原则）、P0-0 状态机与验收条目、P0-1 三选一裁决与量测规则、P0-2 规则 A–E 与验收矩阵、执行顺序 P0-0 → P0-1 → P0-2 → 集成验证 | A（辩论裁决，父侧整理） | **本轮 §1.1–§1.3 的全部方案输入**；任务书按裁决写，逐条对账见 §5 |
| 3 | REV18 验收记录 `rev18-verification-summary.md`（185 行，2026-12-08 22:51） | 0 致命、0 中危、2 低危 L-1/L-3、§0 提交与文件表、§1.1–§1.12、§5 行号复核表、给 REV19 的修复清单 6 条 | A（代码实测） | §0.1、§1.12、§4——**本轮任务书的全部代码侧缺陷输入** |
| 4 | REV18 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev18.md`（14,732 B，233 行；代码提交 `3c3c73d`） | §1 逐条回应、§5 文件 SHA + 行号复核表、§6 安装指引 | B（行号 7 处错、计数 2 处错；其余属实） | 只取属实部分；行号、计数一律不采信，以 §0.5 末基线清单为准 |
| 5 | REV18 任务书 `task-074-datasource-remove-ads-rev18-taskbook.md`（406 行） | §0.3 基线清单、§1.1–§1.12、§3 铁律、§4 验收 | A（起草实测） | §2 保留项、§3 铁律继承；§0.3 的 `6f86694` 行号已按 §0.5 末的位移表修正为 `3c3c73d` |
| 6 | 075 类表任务结果 `task-075-objc-meta-dump.md`（115 行，9,206 B，2026-12-08 23:06） | 表从来就没存在过（12 处 0 命中）；`objc_meta.txt` 引用无实物支撑；三选一待定（Arue 23:08 定了第 ② 条：先拿到表再行动） | A（只读抽取实测） | §0.1 末、§1.5——**铁律“先核 objc_meta.txt”改为运行时探测优先（076 出表后改为先查表，见第 10 行）** |
| 7 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §5 M-2（`vipCardHeight` + `updateVipCardHidden:`）、M-5（聊天 header 高度方法）、M-3（`sizeForItem` 不是 CGSizeZero）；:90 sweep/didAddSubview 零先例 | B（运行日志）+ D（注册表） | §0.3 的行为目标对照（**只取行为目标，不取实现模板**） |
| 8 | 原版深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | F 轴 §1.3 M-2、§1.5 M-5、§1.7 M-3、§1.8 `p_topHeight` / `synchronizeTopHeaderWithHeight:` 0 命中（:11、:107-109） | C（反汇编行为证据） | §0.3 的行为目标对照；§1.2 先做基线再选修法的对照依据 |
| 9 | REV18 真机证据（Arue 22:57 上传） | 日志 `BHOverlay-a5427425.log`（201,556 B，2,115 行，22:54:34–22:54:43，崩溃后重起会话，首行截断；**崩溃会话自己的日志一行都没有**）；dump 225420/225426/225441（三份全是身边页）；截图 `E70BED4E-…-4AE6270D-… .jpg`（1320×2868，身边页首行被吞一半）；`.ips` `Blued-2026-12-08-225432.ips`（105,999 B，崩溃 22:54:32，启动 22:54:15，存活 16.2 秒） | A（真机实测） | §1.1–§1.4 的全部 dump/日志/.ips/截图引用 |
| 10 | 076 类表任务结果 `task-076-class-dump.md`（202 行，11,065 B，2026-12-08 23:35；表 `tables/objc_meta-7.50.3.txt` 15,486,647 B，SHA `85a51876…`，295,967 行，14,839 类 / 281,128 方法，TanTa 提交 `dddea8e`） | `setAllSessions:` = `v24@0:8@16`（void，表 :5736），REV16 闪退根因彻底证实；`p_topHeight` = `d16@0:8`（:23143）；`synchronizeTopHeaderWithHeight:` = `v24@0:8d16`（:29098）；`vipCardHeight` 类/实例均为 `d`（:189803/:189854）；`p_baseHeaderHeight` / `preferredHeight` / `p_contentHeight` 不在 `BDSessionViewController` 自身方法表，在 `BDSessionCallLiveHeader` 上（:8929/:8941/:8952）；分类未展开、属性 0 条 | A（dump 实测 + 父侧独立复核表 SHA/行数/编码原文） | §0.1、§1.5——**编码已确认，取样器本轮恢复；铁律改为“先查表、再运行时复核”** |
| 11 | GPT 第二轮裁决 `gpt-rev19-round2-verdict.md`（11,942 B，2026-12-08 23:51，思考 18 秒）+ 关插件基线分析 `rev19-baseline-analysis.md`（215 行，23,836 B，2026-12-08 23:48） | 423.5 宿主稳定恢复基线（三方勾稽：#5 423.5、三份 dump 423.5、日志三次改写前 423.5；109+101+146.5+67=423.5）；#5 归属确认（`BDNearbyHeaderView` 高，const=423.5，active=1；#4 247.5 只管 TopFix；`p_topHeight` 返 247.5 不是 header 高）；176 有条件成立（卡片 101 + 通话 146.5 都移除；只移卡片 → 322.5）；277 有条件批准（须通话已移除，如实标白块未完全消除）；pills 宿主自藏；限定 1（开关全关非全卸载）、限定 2（233841 日志窗口外）；漏洞 A–D | A（基线实测 + 辩论裁决，父侧整理） | §0.1、§1.2——**P0-1 按三态目标修；铁律 ⑤⑧⑩⑫ 同步修正** |

数字总表（REV18 真机，grep 实测，验收对照用）：日志总行数 2,115（22:54:34–22:54:43，重起会话）；崩溃会话存活 16.2 秒（22:54:15–22:54:32）；`nearby ch fallback` 4 行（sumH 全是 0.0，contentSize 67.0 ×3、77.0 ×1）；`nearby header fixed` 2 行（77→67 target 67、67→77 target 77，方向相反）；`nearby header persist` 6 行（+0.5s/+2s/+5s 各 2 行）；`nearby header rewrite` 3 行（77→67、277→67、277→67）；`p_topHeight` 3 行（exists + enc `d16@0:8` + ret=101.0）；`syncTopHeader` 2 行（probe enc `v24@0:8d16` + skip mismatch）；`y109` 24 行（probe 块 + 约束清单 + 坏 backtrace + constraintFIX）；`nearby header constraint` 8 行（含 `BDNearbyHeaderView` 高度约束 77.0 #5）；`reentrancy blocked` 0 行（cellForRow 的守卫本轮一次没拦住——内层抛异常前没走到 dataSource）；`visibleCells`（日志字面）0 行（崩溃那次调用是静默的，日志里没有痕迹；靠 .ips + 二进制才抓到）；`mine probe` 57 行；`walk purge` 64 行（全是 `= 0 (缓存为空)`）；`p_shouldShowCallModule` 39 行（M-4 正常）；`soulmate` 18 行；`P-A install` 0 行；`typeEncoding` 7 行（无 setAllSessions）；`setAllSessions` 1 行（只有 `:681 probe … exists`）；`BHSwitch` 83 行；`panel` / `present` / `ballTapped` 0 行；`BHChatKickHeaderRelayout` 12 行；`BHRemove] M-3` 17 行；`no_official_acct` 0 行；`no_session_call_card` 3 行；`heart` 9 行（全是 soulmate 安装行，无 heart hit）；`trail:` 6 行（3 次 tab 点按 + 1 次上滑 + 2 行安装/探针）；`refresh` / `pull` / `reloadData` 0 行（刷新次数无日志证据）；`removed ` 16 行；嵌套表 y 109.0 / 0.0 / 0.0（三份身边页 dump）；header 高 277 / 67 / 277（行网格推导）；首行头像真实顶边 ~77pt、导航栏底边 ~103pt、约 26pt（43%）被吞；pills 容器三份 dump 全 hidden=1；深圳入口 :20 hidden=0、:26/:41 hidden=1；REV18 代码侧：replacement 编译态 19 / 源码态 20 个、guard 编译态 26 / 源码态 27 个、`BHStoreOrig` 调用点 5 处、`reloadData` 真实调用 1 处（:765）、`cellForRowAtIndexPath:` 5 处、0 处真实调用。

REV19 代码基线（`3c3c73d`，本任务书起草分身实测，执行时先 grep 复核再改）：
- 11 个文件行数与 SHA-256 前 12（REV18 验收记录已逐个重算，与实测一致）：`BHOverlay.m` 2430 行 `d5bcbb7de444`；`BHOverlay.h` 9 行 `06e0f203522b`；`BHRemove.m` 408 行 `ebadeb8e27b2`；`BHRemove.h` 35 行 `89ff8f49cb8b`；`BHRemoveDelegatePatch.m` 890 行 `4e23c0170780`；`BHRemoveSweep.m` **1143 行** `6936ec977a79`；`BHRev14Soulmate.m` 209 行 `44a91b7f91b5`；`BHSettings.m` 49 行 `b285316e815c`；`BHSettingsKeys.h` 22 行 `a5b5306bf578`；`Tweak.xm` 912 行 `e657e9cf0e23`（tag 注释 :810，现为 `074R18`）；`Makefile` 28 行 `4fab7bec536e`（未改）。
- 只动 3 个文件（相对 `6f86694`）：`BHOverlay.m`（diff 2 行：tag :13 一行）、`BHRemoveSweep.m`（diff 163 行，992→1143）、`Tweak.xm`（diff 2 行：tag 注释 :810 一行）；其余 8 个文件与 `6f86694` 字节一致——**这 8 个文件的行号沿用 REV18 任务书 §0.5 的 `6f86694` 清单**，`BHRemoveSweep.m` 的行号一律按本清单的 `3c3c73d` 写。
- `BHRemoveSweep.m`（`3c3c73d`，REV18 验收记录 grep 实测）：`didAddSubview:` 钩子安装在 `+[BHRemoveSweep install]`（:523，hook block :530-536，调 orig 后调 `inspectSubtree:sub depth:0` + `sweepThrottled` 在 :534-535——**注意：REV18 分析 §1.3 写的“:131-135”是错的，:131-135 是 `BHR16BacktraceTag` 函数；本任务书起草时已对 `3c3c73d` 源码重 grep 纠正**）；sumH 求和（b 修法）:179-190（判据 :187 `if (hh > 1.0) sumH += hh;`）；ch 守卫 :193-200（日志 :197）、floor :201；约束修法 :251-272（LastWriteY 更新 :264-267）；frameH 守卫 :277-284（日志 :284）；header meta / 约束清单 probe :331-349（meta :338、清单 :344）；p_topHeight probe :350-367（enc :357、ret :359-360、skip :362、absent :365）；header persist/rewrite :405-424（persist :414、rewrite :421）；contentOffset 补偿 :426-436；`BH_ENABLE_PA_SAMPLER` :905（=0）；`r17_setAllSessions` :913（`static void`）；`BHInstallSetAllSessionsSampler` :930-966（返回码校验 :943-950、参数形状比对 :951-960、日志 :956）；`gInR17SetAllSessions` :909；r18 `synchronizeTopHeaderWithHeight:` 透传钩子 :851-891（独立守卫 `gInR18SyncTopHeader` :855、replacement :856-866、`@try/@finally` :861-865、`definesSelf` :875-878、**精确 `v@:d` 四字符检查 :882——本轮 P0-2 要改掉的缺陷**、已装检测 :887、安装函数 :868-891、接线 :575）；purge 0 明文 :702；`BHProbeShenzhenSource` 函数 :979、候选名 :982、调用 :1098；`BHSweepFixNearbyHeader` 内的 `-visibleCells` 调用点：REV18 分析 §9 指认 :176 求和循环与 :198/:313 计数——**以 grep 实测为准，执行时先全量静态搜索列出全部调用点再删，不许只删这三处就声称删完**；另 `BHRemove.m:189` 也有一处 `tv.visibleCells`（兜底行高求和处），静态搜索须覆盖它，若在 sweep 调用链上，一并改掉。
- `BHRemove.m`（与 `6f86694` 字节一致）：:187 有句注释「改走 visibleCells（不触发建 cell，绝不调 cellForRowAtIndexPath:）」——**这个前提是错的（REV18 .ips 实证），本轮必须改掉**（见 §1.1）；`BHGroupMask` 枚举 :15-21；`BHGroupForClass` :47；`BHGroupSwitchOn` :93-101；`purgeResidual` :289（逐项日志 :311、汇总日志 :314）。
- `BHRemoveDelegatePatch.m`（与 `6f86694` 字节一致）：`BHStoreOrig` :61（调用点 5 处：:243/:257/:436/:626/:643）；`bh_table_cellForRow` :122（cellForRow replacement，REV18 分析 §1.3 二进制映射证实）；`gIn_cellForRow` 守卫——**只盖 cellForRow replacement，不盖 sweep（REV18 分析 §1.4），本轮补独立的 sweepRunning 守卫，不许与它共用**；M-2 :468-532（类 vipCardHeight :476-488、实例 vipCardHeight :494-505、`r12_updateVipCardHidden` :510-520、`r12_updateVipCard` :522-532）；`p_baseHeaderHeight` 替换 :344、安装表 :421（**聊天列表头，不是身边页**）；M-3 reload 日志 `cv=%p` :764、`[target reloadData]` :765（全仓唯一真实调用）、生效检测 `effect(+1s/+5s)` :774；`r12_numberOfItems` :782（调度点 :808）；`r12_cellForItem` :819（cell class 日志 `t=%.3f` :844）；replacement 共 **编译态 19 / 源码态 20 个**（12 个 r12_ + 6 个 r14_ soulmate + 编译态 `r18_syncTopHeaderWithHeight` :856 + 源码态 `r17_setAllSessions` :913）；guard 共 **编译态 26 / 源码态 27 个**（DelegatePatch 19 个 + Soulmate 6 个 + 编译态 `gInR18SyncTopHeader` :855 + 源码态 `gInR17SetAllSessions` :909）；`cellForRowAtIndexPath:` 出现 **5 处**、0 处真实调用。
- `BHOverlay.m`：tag :13（`074R18-20261208`）；取证球宏 :15（=1）；去广 13 项注释 :580/:977；毫秒时间戳 ivar :1201-1205；`dumpBallTapped:` :1521；去广 item「官方号」:587。
- `BHRev14Soulmate.m`：6 个 getter 全 `static int`（UB :42/:54/:66、GS :80/:92/:104），flag 各独立；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次）。
- `BHSettingsKeys.h`（22 行）：`BHKeyNoOfficialAcct` :22（`BHSwitch_no_official_acct`）；`BHSettings.m` AllKeys :16。
- 全仓 grep `074R17` 为 0 处；`074R18-20261208` 2 处（`BHOverlay.m:13` `kBHBuildTag`、`Tweak.xm:810` 注释）；`triple` / `tap count` 为 0 处；`每 2 秒重试` 为 0 处。
- **基线位移提醒（6f86694 → 3c3c73d，REV18 结果文件 §5 表抄错的行号，本轮一律按 3c3c73d 写）**：`BHRemoveSweep.m` 992 → 1143 行；`r17_setAllSessions` :772 → :913；syncTopHeader 安装 :847-880 → :868-891；约束修法 :240-250 → :251-272；LastWriteY :246-249 → :264-267；sumH (b) :180-190 → :179-190；ch 守卫 :194-200 → :193-200；frameH 守卫 :279-284 → :277-284；p_topHeight :349-366 → :350-367；header persist/rewrite :405-425 → :405-424；contentOffset :427-437 → :426-436；参数形状比对 :948-960 → :951-960；header meta :334-346 → :331-349。

## §1 任务（必须逐条做，做完逐条自验；条目按优先级排，P0 在前；执行顺序 P0-0 → P0-1 → P0-2 → 集成验证，各自单独通过再组合测）

### 1.1 P0-0 断重入路——闪退根因修法（第一，不修好不谈别的）

- 病因（§0.1）：REV18 .ips 实证——`+[BHRemoveSweep install]` 装的 `didAddSubview:` 钩子（`BHRemoveSweep.m:523`，hook block :530-536，调 orig 后调 `inspectSubtree:sub depth:0` + `sweepThrottled` 在 :534-535）在建 cell 的中途（`_configureCellForDisplay` → `_addSubview`）同步跑 `inspectSubtree`；walk 走到 `BHSweepFixNearbyHeader` 时调了 `[nested visibleCells]`；`visibleCells` 在表正处更新中途会触发 `_updateVisibleCellsNow` → 内层 `_createPreparedCell`；UIKit 在重入建 cell 时抛内部一致性异常；异常穿过我们的 cellForRow replacement（`gIn_cellForRow` 守卫拦不住——内层抛点在 dataSource 之前）一路 unwind 到 runloop，无人接住 → `abort()`。触发条件是时序竞态：walk 必须正好撞在建 cell 的中途；REV18 的 persist 重写（+0.5s/+2s/+5s）与更勤的 sweep 把撞上的概率抬高了，16 秒即撞上。**REV17 的 `BHSweepFixNearbyHeader` 同样有 `nested.visibleCells` 迭代，所以这条路原则上 REV17 也有，只是触发频率低、没撞上；REV19 必须把路本身断掉，不能只降频率。** `BHRemove.m:187` 那句注释「改走 visibleCells（不触发建 cell，绝不调 cellForRowAtIndexPath:）」是错的——`visibleCells` 在表更新中途**会**触发建 cell。
- 做法（按 GPT 状态机写，六条全做，不许只做前三条）：
  1. **`didAddSubview:` 只标 dirty + 合并调度，不许同步跑 sweep**：钩子 block 体内只做两件事——置 `sweepDirty = YES`、安排一次延后到主线程下一轮的 sweep；绝不在 `_addSubview` 的调用栈里跑 `inspectSubtree`/`sweepThrottled`。**单纯 dispatch_async 不够**：异步只解决“当前调用栈同步重入”，Sweep 内部若再触发同步布局/表格更新，新的 didAddSubview: 又安排 Sweep，可能形成跨 RunLoop 的重入振荡——所以第 2–5 条必须一起做。
  2. **删 `BHSweepFixNearbyHeader` 及其调用链里一切 `-visibleCells` / `-indexPathsForVisibleRows`**：先全量静态搜索，列出全部调用点（REV18 分析指认 :176 求和循环与 :198/:313 计数，**以 grep 实测为准，不许只删这三处就声称删完**），逐个删掉。求和/计数改用不触发建 cell 的量（`numberOfRows` / `rowHeight` / `contentSize` 的只读快照，或直接用 contentSize 兜底——见 §1.2 的量测规则）。**`BHRemove.m:187` 那句错误的注释必须改掉**，并把这条写进 hook-discipline 铁律：**建 cell 调用栈里禁调一切会触发 `_updateVisibleCellsNow` 的 UITableView 访问器（`visibleCells`、`cellForRowAtIndexPath:`、`indexPathForRow...` 等）**。
  3. **独立 sweepRunning 守卫（不与 `gIn_cellForRow` 共用）**：Sweep 入口一个独立的 `sweepRunning` 状态变量。`gIn_cellForRow` 只盖 cellForRow replacement（`BHRemoveDelegatePatch.m:122`），Sweep 从 didAddSubview 进入，原守卫没覆盖完整路径；即使把守卫加在 Sweep 入口，Sweep 被调度时 cell 构建已结束（`gIn_cellForRow == NO`），Sweep 内部又触发新的 cell 构建——所以守卫必须配合独立的 Sweep 执行状态。另补一个 **cell 构建期守卫**：建 cell/算高回调（cellForRow、heightForRow、willDisplay）进行中时，sweep 直接跳过（只记一行 `sweep skipped: in cell creation`，不跑 walk、不写 frame）。
  4. **Sweep 只在主线程、延后到当前 UIKit 更新调用栈退出后执行**：deferred sweep 入口先判——若 sweep 已在跑（`sweepRunning == YES`），留 `dirty = YES` 返回；若 cell 构建/更新守卫 active，留 `dirty = YES`、**defer once** 到下一个 runloop 再试一次，不许变无限重试；否则置 `sweepRunning = YES`、清 dirty、执行、清 `sweepRunning = NO`，执行完若 dirty 仍为 YES 再安排一次。**defer once 不许演变为无限重试**：一次延后后仍遇守卫 active，本轮放弃、只记一行失败日志，dirty 留给下一次 didAddSubview 触发。
  5. **Sweep 内禁调会触发 cell 创建或布局更新的 API**：`reloadData` / `beginUpdates` / `endUpdates` / `layoutIfNeeded` 或其他未经验证会触发同步 cell 创建的 API，Sweep 内一律不许调。M-3 的 `reloadData` 例外（`BHRemoveDelegatePatch.m:765`，主队列 async、只在命中隐藏类 cell 后触发）**不在 Sweep 调用链里**，本轮不动它；若 Sweep 某处依赖它，先写明依赖关系再定去留，不许悄悄留着。
  6. **只读视图层级遍历定位嵌套表，认不出就安全跳过、不退回 visibleCells**：Sweep 改用只读视图层级遍历定位目标嵌套表及其 Header（从已知附近页根视图开始，按目标类型、父子关系和已验证的结构特征识别，对目标 Header 只读身份确认）。若无法唯一识别，Sweep 必须停止本次处理、保留宿主状态并记一次失败（格式：`[BHRemove] sweep skip: nested table not identified`），**不能退回 visibleCells**。异步后仍无法识别 Header，应保留宿主状态并记录一次失败，而不是强制修改。**异步漏帧是正常代价**：Header 净化的目标不是每次 cell 刚创建就立即修改，而是宿主完成当前布局更新后将 Header 收敛到确定状态；允许当前帧暂时保留宿主原生状态；不允许当前帧同步破坏构建过程；不允许无限重试追逐中间状态。
  7. **合并调度**：didAddSubview: 是高频回调，必须做合并调度——同一时刻最多存在一个待执行 Sweep；大量子视图添加只产生一个待执行任务，不许出现任务风暴（布局抖动、性能下降）。
  8. **幂等**：Sweep 重复执行不改变已经达到的目标状态；同一布局状态重复 Sweep，几何状态不变化。
- 执行模型（GPT 给的状态机，任务书可直接采用，纯文本——这是执行模型，不是要求原样写成代码）：
  ```
  didAddSubview:
  mark sweepDirty
  schedule one deferred main-thread sweep
  return without running sweep

  deferred sweep:
  if sweep already running:
  leave dirty = true
  return
  if cell construction/update guard is active:
  leave dirty = true
  defer once to a later runloop
  return
  set sweepRunning = true
  clear dirty
  locate nested table by read-only view-tree traversal
  do not call visibleCells
  apply only verified, idempotent changes
  set sweepRunning = false
  if dirty:
  schedule one later sweep
  ```
- 禁止：didAddSubview: 里同步跑 sweep（任何“先跑一次再说”的写法）；只删 visibleCells 就声称修好（不补守卫 + 合并调度 + 只读定位）；只用 `gIn_cellForRow` 守卫（它盖不住 sweep 这条路）；Sweep 内调 `reloadData` / `beginUpdates` / `endUpdates` / `layoutIfNeeded`；认不出嵌套表就退回 visibleCells；defer once 变成无限重试；把 `BHRemove.m:187` 的错误注释留着。
- 验收（一票否决，见 §4.0）：静态调用链闭合——全量静态搜索确认 `BHSweepFixNearbyHeader` 及其所有调用链中不存在 `-visibleCells`、`-indexPathsForVisibleRows` 等可能触发或依赖 cell 更新状态的枚举入口；didAddSubview: 不得直接调用 Sweep（只设置 dirty 状态并安排延后执行）；Sweep 具有独立的 sweepRunning 守卫，且不得与 `gIn_cellForRow` 共用一个状态变量；Sweep 必须在主线程执行，若检测到 cell 构建或本插件已知的宿主更新阶段仍在进行，必须放弃本轮修改并延后，不得同步执行；Sweep 内部不得调用 `reloadData`、`beginUpdates`、`endUpdates`、`layoutIfNeeded` 或其他未经验证会触发同步 cell 创建的 API；Sweep 必须通过只读视图层级遍历定位嵌套表，不得依赖 visibleCells；dirty 调度必须合并，同一时刻最多存在一个待执行 Sweep；Sweep 必须幂等。**真机压力场景（静态闭合 + 全部通过才算 P0-0 通过，不能仅凭连续刷新 5 次无崩溃就判定修复完成）**：连续刷新 5 次（最低门槛）；连续刷新 20 次（无崩溃、无无限调度）；刷新后立即滚动（无白屏、无 cell 重入崩溃）；刷新过程中快速进入/退出附近页（无崩溃、无残留 Sweep）；Header 子视图反复添加（Sweep 合并执行，不出现任务风暴）；Sweep 无法识别嵌套表（安全跳过，不执行错误修改）。

### 1.2 P0-1 白块——关插件基线已到手，按三态目标修，不许凭空选

- 基线已到手（§0.1）：关插件对照（Arue 23:38 上传：5 份 dump + 1 份日志 + 3 张截图；分析 `rev19-baseline-analysis.md`，215 行，23,836 B）：**宿主稳定恢复的 Header 几何基线 = 423.5pt**（三方勾稽：#5 active constraint 423.5、三份 dump 外层几何 423.5、日志三次改写前均为 423.5；分解 109+101+146.5+67=423.5，101+146.5+67=314.5=contentSize）。**注意：这是“开关全关”基线，不是全卸载基线**——插件 REV18 仍在加载，sweep 改 header 路动了 3 次手（但宿主每次 1 秒内推回 423.5，dump 全抓到 423.5）；233841 在日志窗口之外，只作独立几何快照，不做日志事件关联。**109 坐标连续性前置检查**：执行前只读确认 109 与 314.5 同一坐标系、109 是 Header 顶部到嵌套表内容起点的有效空间、314.5 是从嵌套表起点到内容终点的实际 extent、两者无重复计入。
- 病因（§0.1）：三层叠加——① 目标值不稳定：sweep 的 header 目标跟 contentSize 跑，contentSize 在 67（嵌套表内容高）与 77（`BDNearbyHeaderView` 的高度约束值）之间翻，target 就跟着在 67↔77 翻；② 写回粘不住：sweep 只写 frame，不动约束——`BDNearbyHeaderView` 高度约束 77.0 与宿主模型给的 277 各管一头，布局一跑就把 frame 拉回去（persist +2s/+5s 全是 277）；③ 没补 contentOffset：header 277→67 时内容整体上移 210pt，顶行滑进导航栏下约 26pt。白块（277 态）与吞一半（67 态）是同一根因的两种表现，sweep 在两者之间振荡。P0-1 的守卫修好了（ch 不再是 1.0），但量测本身仍是坏的（sumH 恒 0.0）。**GPT 第一轮裁决：现有证据足以证明原有量测链不可靠，但还不足以证明 77 pt 就是宿主原生 Header 的正确目标高度。GPT 第二轮裁决：77 只在 REV18 塌陷态出现过一次，原生分量里没有 77（101 / 146.5 / 67 / 109 / 247.5 / 314.5 / 423.5 全对不上），77 已排除出候选，不许再当目标；277 是宿主在通话行被拿掉时的重算值（423.5−146.5），不是原生。**
- 做法（按顺序，不许跳步；**目标高度按内容状态写死三态，不许硬编**）：
  1. **基线认定**：423.5 = 宿主稳定恢复的 Header 几何基线（不称绝对原生基线）。下次基线增加最小全卸载对照（四项：Header 外层高度、#5 constant/active、嵌套表 y 偏移和 content extent、pills hidden 状态；全卸载后仍为 423.5 则现有基线可升级为真正原生基线，否则重审插件仍加载时的 Header 写入路径）。233841 只作独立几何快照，不做日志事件关联。
  2. **唯一高度来源（#5 最小只读闭合，修法选 (2) 的前置）**：#5（`BDNearbyHeaderView` 高，const=423.5，active=1）是控制外层 Header 的约束，方案 2 的对象选择前置条件成立；#4（TopFix 高 247.5）只管 TopFix；`p_topHeight` 返 247.5 不是 Header 高。**修改 #5 前最小只读闭合**：确认 owner、firstItem、secondItem、当前控制的 dimension、宿主刷新后是否重新设置 constant、约束更新的正确时机、是否存在其他控制外层 Header 的 active constraint。不用大范围重查。**未确认真正控制外层高度的约束前，不得修改 constant。**
  3. **目标高度三态（按内容状态写死）**：
     - **目标态 176**：卡片行 101 已从数据层移除 + 通话行 146.5 已移除 + 顶部 109 保留 + 空行 67 保留（109+67=176）。176 不用 contentOffset 补偿（176+10=186，导航栏底边 103，保留约 83pt 间隔）。
     - **中间态 322.5**：只移除卡片行、通话行仍存在 → 目标 322.5（423.5−101），**不得写 176**。
     - **安全 fallback 277**：卡片路径找不到、但通话行已移除 → 277（109+101+67），不吞首行（277+10=287，远高于 103），但保留 101pt 卡片行空间，**如实标白块未完全消除，不得误报为“白块已修复”**。
     - **保守 fallback 423.5**：卡片或通话状态无法确认 → 保持 423.5，不强制写入不匹配的高度。
     - **67 不采用**：67+10=77，103−77=26，当前几何下必然吞约 26pt；67 留给下一轮，REV19 不采用。
  4. **第一步：找卡片行 SceneMatching 的数据层来源**（delegate 是 `BDNearbyTopFixView`，具体方法未知，不许猜；076 类表 + 真机 probe）。找不到则按第 3 步的三态 fallback（277 或 423.5），**不许硬编 176**。通话行移除走已有 M-4 数据层路径（`p_shouldDisplayCallModule` / `p_shouldShowCallModule` 返 NO），移除状态写进结果文件。**卡片行数据层来源未知仍是 P0-1 第一步。**
  5. **修法：改 #5 constant（方案 2，机制）**：目标值按第 3 步的三态写；**偏移保持 109，不动修法 (a)**——(a) 把偏移改 0 会把目标推到 67 的吞没区，且 (a) 的正确性本轮仍未证实，不许在 REV19 里默认它是对的。frame 写回不许当修法；**删 +0.5s/+2s/+5s 多组 persist 重写**（:395-424 的 persist 采样 + 补写块整段删掉；采样读数如需保留作测量，只读记日志，不许写回）。
  6. **sumH 量测修好（量测与写入分离）**：测量阶段只读取宿主已完成布局后的真实行几何；不允许使用 rowHeight 的自动尺寸哨兵值（rowHeight=-1.0 不得直接参与求和）；不允许在 cell 构建期间测量；sumH 必须有独立的有效性标记，不能仅以数值 0 或非 0 判断；测量结果必须为有限值，且符合目标视图的实际几何范围；同一布局状态重复测量，结果必须稳定；**sumH == 0 或测量失败时 fail-closed**：不写入 Header 高度、不补 contentOffset，只记一行测量失败日志。测量依据是宿主完成布局后的实际行矩形，或经过验证的实际内容区域几何；必须明确排除 Header、Footer、Insets 和自动尺寸估算值，避免把不同坐标系的数据混在一起。**visibleCells 删掉后 sumH 恒 0.0 的问题要换量法（或直接删掉 sumH 分支、只用基线目标值 + 约束值双源）；验收：fallback 行 `sumH=…` 不再是 0.0，或注明 sumH 已废弃。**
  7. **删所有由 contentSize / sumH / fallback 动态推导目标高度的逻辑**：`BHSweepFixNearbyHeader` 里 ch 的计算（:193-201 守卫 + :179-190 sumH 求和 + :277-284 frameH 守卫）不再产生目标高度；目标高度只从第 3 步的三态来，代码里写死为内容状态对应的常量（写明来源行），不许再跟 contentSize 跑。
  8. **pills**：REV19 P0-1 不修改分类 pills 的 hidden 状态；当前 hidden=1 归属于宿主状态，作为已确认的原生行为处理；**不得将 pills 可见性纳入 Header 修复验收**。后续产品需求要显示 pills，作独立功能需求，不混进 P0-1。
  9. **修法三选一（按 GPT 两轮裁决写）**：
     - (1) **数据层 Hook，让宿主不建 Header 行**：**暂不批准作为 REV19 首选，但它是 277 以下任何目标的前提**（目标值必须先说明内容状态）。可能成立，但必须先证明宿主 Header 的空白区域确实由某个数据模型或 Header 行产生。反例：Header 行不是数据源返回的，而是宿主控制器固定创建；Header 仍在，只是数据层返回空值；移除 Header 行后宿主布局仍保留 277pt 容器；分类 pills 或附近页其他内容依赖该 Header 的生命周期。若只让宿主“不创建某一行”却没同步处理外层容器，可能只把白块变成另一个空白区域。数据层方案必须有明确的宿主原生调用链证据（076 类表 + 真机 probe），不能根据“白块看起来像空行”直接实施。
     - (2) **修改高度约束的 constant**：**选它当机制**，归属已确认（第 2 步）。反例：内部约束只控制头像或某个子视图，外层仍由宿主模型设为 277，改内部 77pt 约束改不了外层高度，且宿主下一次布局又将其恢复。因此不得仅因发现一个 77pt constraint 就直接修改它——改的是 #5（外层 Header 高，const=423.5，active=1），不是 #4。**但目标值必须是内容状态对应的三态值，不许只移卡片就写 176。**
     - (3) **刷新后重写 Header + contentOffset 补偿**：**不批准作为 REV19 主修法**。最容易重新制造振荡（宿主设 277 → 插件改 67 → 补偿 contentOffset → 宿主恢复 77 → 插件再写 67 → 再补偿，结果 Header 高度与滚动位置同时振荡）。且 contentOffset 补偿只解决几何位置，不解决约束冲突，也不能解释分类 pills 为什么 hidden=1。若必须用刷新后重写，只能作为经过验证的最后一层兼容措施，且必须有明确的单次执行时机，不能保留 +0.5s/+2s/+5s 多组持久化重写。
- 禁止：目标高度不按内容状态写死三态；继续让目标高度跟随 contentSize；sumH == 0 时继续写入 Header 高度；用 contentSize 作为 Header 目标高度；frame-only 写回作为最终高度修复；未确认真正控制外层高度的约束就改 constant；把 (1) 数据层当首选（无宿主原生调用链证据）；把 (3) 刷新后重写 + contentOffset 当主修法；保留 +0.5s/+2s/+5s 多组 persist 重写；**在数据状态不匹配时强制修改 #5**；**只移除卡片行就写 176**；**把 277 fallback 误报为“白块已修复”**；**把 109 约束改 0**；**称 423.5 为绝对原生基线**；**把 pills 可见性纳入 Header 修复验收**。
- 验收（一票否决，见 §4.1）：基线已采集（宿主稳定恢复基线 423.5，三方勾稽）；#5 最小只读闭合齐全（owner/firstItem/secondItem/dimension/宿主是否重设 constant/更新时机/其他 active 约束）；目标高度按内容状态写死三态（176 仅卡片+通话均移除时允许；只移卡片、通话仍在 → 322.5；卡片路径找不到但通话已移除 → 277，如实标白块未完全消除；任一状态无法确认 → 423.5）；删除所有由 contentSize、sumH 或 fallback 值动态推导 Header 目标高度的逻辑；删除 +0.5s/+2s/+5s 多组 persist 重写；禁止 frame-only 写回作为最终高度修复；sumH 量测失败时必须 fail-closed：不修改 Header，不补偿 contentOffset；pills hidden 状态不纳入验收（hidden=1 是已确认的原生行为）。**真机验收（GPT 补正九条）**：连续刷新 3 次保持目标值；离开重进保持；刷新后 #5 不被宿主重新覆盖；嵌套表 y / 空行高度 / Header 实际底边与目标分解一致；首行头像顶边不低于 103pt；无 277→67→77 或 67↔77 振荡；无需多组 persist 维持；插件关闭后恢复宿主稳定几何；277 fallback 报告必须明确白块仍存在。**漏洞 A–D 检查**：A——写入 176 前确认两数据行都已从有效内容状态消失；B——刷新后仍为 176、再次进入附近页仍为 176、连续三次刷新后不恢复 423.5、无需多组 persist 维持，若宿主会重设 #5，必须在宿主完成数据更新后、约束最终布局前选正确时机，不靠延迟重写追逐；C——嵌套表 y 仍为 109、67pt 空行仍存在、实际 Header 底边为 176、首行头像位于 186pt 左右；D——剩余内容确实只包含预期的 109+67 两部分，没有误删其他宿主内容。**P0-1 通过标准：基线确认 + 唯一高度控制源 + 三态目标与内容状态一致 + 测量失效保护 + 真机几何稳定；仅凭截图“看起来不白了”不能通过。**

### 1.3 P0-2 编码归一化——类型结构比较，不许全局删数字

- 病因（§0.1）：r18 的 `synchronizeTopHeaderWithHeight:` 透传钩子没装上——不是方法不存在，是编码检查写死了精确字符串 `v@:d`（`BHRemoveSweep.m:882`），而真机 `method_getTypeEncoding` 返回的是带偏移量的 `v24@0:8d16`，被判 `enc shape mismatch` 跳过（日志 :670/:671）。但这行日志顺带把编码本身送出来了：`syncTopHeader` 是 void + 一个 double（归一化后 `v@:d`）；`p_topHeight` 是 `d16@0:8`（归一化后 `d@:`）、返回值 101.0（当时 headerH=77.0，两者不是同一个量——`p_topHeight` 不是 header 高，P0-2 里「p_topHeight 控制 header」的假说已被削弱，101.0 是什么量未证实，本轮不展开）。
- 做法（按 GPT 规则 A–E 写，六条全做）：
  1. **按 Objective-C type encoding 语法解析，不要直接用正则表达式删除所有数字**：解析时必须识别返回类型、隐式参数 self、隐式参数 _cmd、显式参数、类型限定符、指针、数组、结构体、联合体等嵌套类型。**不许用全局删除数字的正则表达式作为最终签名校验。**
  2. **规则 A：只移除顶层类型之间的 ABI 偏移**：例如 `v@:d` → `v@:d`；`v24@0:8d16` → `v@:d`；`v32@0:8d16d24` → `v@:dd`；`d16@0:8d16` → `d@:d`。只忽略方法返回类型前的 frame size 与参数类型后的 frame offset（`@0`、`:8`、`d16` 中用于表示参数偏移的数字）。
  3. **规则 B：嵌套类型内部的数字必须保留**：例如 `v@:[4d]` 与 `v@:[8d]` 不是相同类型（数组长度是类型的一部分）。结构体、联合体、bitfield 和指针编码必须按完整类型结构比较，不能只抽取其中的 d 或 f。
  4. **规则 C：类型限定符不能无条件丢弃**：例如 `r^v`（含 const 限定符）与 `^v` 不同；预期参数没有限定符、实际方法出现不兼容限定符时应判 mismatch，而不是自动忽略。
  5. **规则 D：对象和 block 必须区分**：`@`（普通对象）与 `@?`（block）不能统一归一化为 `@`。
  6. **规则 E：禁止把未知类型编码降级成通配符**：解析器遇到无法识别的类型编码时，不得跳过该类型，不得仅凭参数数量通过，必须返回 unsupported encoding，本次 Hook 安装安全跳过（fail-closed）。
  7. **必须比较参数数量与全部参数类型**：归一化结果必须包含返回类型、参数总数、每个参数的类型、必要的类型限定符；不能只比较返回类型和最后一个参数。
  8. **用 runtime API 做二次验证**：Hook 安装前用 Objective-C runtime 获取真实方法信息——`method_getNumberOfArguments`、`method_copyReturnType`、`method_copyArgumentType`，逐项与预期签名比较。这比单纯比较 `method_getTypeEncoding` 字符串更可靠，因为它能将“编码格式差异”和“真实 ABI 类型差异”分开处理。
  9. **签名不匹配必须安全跳过**：若任何一项不匹配，不得安装 Hook，不得强制转换 IMP，不得继续调用 orig，必须记录 expected / actual / mismatch reason。避免因“归一化太宽松”而将错误方法当成合法目标。
  10. **日志区分五种状态**（缺一种即视为没做）：`encoding normalized and matched` / `argument count mismatch` / `return type mismatch` / `argument type mismatch` / `unsupported encoding`。
  11. **r18 的 `synchronizeTopHeaderWithHeight:` 透传钩子按归一化后的检查重装**：把 :882 的精确 `v@:d` 四字符检查换成归一化 + runtime 二次验证，补齐 `nearby syncTopHeader h=…` 的 probe (b) 数据。已知的编码记下来，不用再探：`syncTopHeader` = `v@:d`（void + double），`p_topHeight` = `d@:`（double 返回、无参，返回值 101.0 ≠ header 高）。**注意：`p_topHeight` 的只读调用（:350-367）先核编码才调的做法保留，只把它的比较也换成归一化。**
- 禁止：全局删数字（`[0-9]` 全删再比字符串）；只比返回类型和最后一个参数；数组长度、bitfield 长度、结构体字段类型、指针层级、block 与普通对象的区别、类型限定符任一处丢掉；未知编码按兼容处理；不匹配还强行安装 Hook 或强制转换 IMP；日志只有一种“mismatch”不分五种状态。
- 验收（一票否决，见 §4.1 末）：将现有精确字符串比较改为类型结构比较；`v@:d` 与 `v24@0:8d16` 必须判定兼容；必须比较返回类型、参数总数、隐式参数和全部显式参数；必须保留类型限定符、指针层级、数组长度、结构体和 block 类型信息；不得使用全局删除数字的正则表达式作为最终签名校验；必须通过 runtime API 逐项验证真实方法参数类型；任一参数类型、参数数量或返回类型不匹配时，必须拒绝安装 Hook；未知类型编码必须 fail-closed，不得按兼容处理；日志必须区分五种状态；真机验证 `synchronizeTopHeaderWithHeight:` 在实际编码 `v24@0:8d16` 下通过签名检查，并确认 Hook 只安装一次。**最终验收矩阵（照抄 GPT 的，逐项真机或单元验证，写进结果文件）**：`v@:d` vs `v24@0:8d16` **通过**；vs `v@:f` **拒绝**（float 与 double 不同）；vs `v@:i` **拒绝**（int 与 double 不同）；vs `v@:dd` **拒绝**（参数数量不同）；vs `d@:d` **拒绝**（返回类型不同）；vs `v@:@@` **拒绝**（参数类型与数量不同）；vs 未知或无法解析编码 **安全跳过**。

### 1.4 P0-3 蓝卡复测（只复测，不修）

- 病因（§0.1）：REV18 分析 §4 已定性——日志（22:54:36 `removed BDMineVipPurchasePrivilegeCardView`）+ Arue 口头（「我的页蓝卡前几个版本就看不见了」）一致，**蓝卡移除本身在工作**；REV17 dump 里那次 hidden=0 更可能是 dump 抓在 sweep 动手之前（或列表重建后、还没来得及藏的瞬间），不是开关掉了、不是代码退化。**本条只复测盖章，不当故障修。**
- 做法：
  1. **我的页 dump ×2（间隔 5 秒）**：进我的页，点红色副球取证一次，等 5 秒，再取证一次。两份 dump 里蓝卡的 hidden 值逐项记进结果文件。
  2. **判定**：若两次蓝卡都是 hidden=1，**正式定性为时序，P0-3 关闭**——结果文件写明两份 dump 的 hidden 值 + 定性为时序 + 理由（REV18 分析 §4 的日志 + 口头证据链）。若两次都是 hidden=0，**定为退化**，查 `updateVipCardHidden:`（`BHRemoveDelegatePatch.m:510-520`，r12_updateVipCardHidden）在新实例上为什么没跑到——对照原版 M-2 行为目标（§0.3：`updateVipCardHidden:` 参数改写 `arg | 开关` 强制 hidden=YES；`updateVipCard` 藏 vipHeaderView），核对：(a) 新实例的 `updateVipCardHidden:` 是否被我们的 replacement 拦到（M-2 entry 日志 `arg=%d -> %d` 是否出现）；(b) 若没拦到，是安装时 `definesSelf` 跳过了新实例的类，还是新实例走的另一条路径（`updateVipCard` / `layoutSubviews`）；(c) 若拦到了但 hidden 仍是 0，是参数改写没生效，还是宿主随后又把它改回可见。**查清再修，不许凭空改。**
  3. **若一次 0、一次 1，定为时序**（页面刚加载未藏），结案——不修代码，结果文件写明两份 dump 的 hidden 值 + 定性为时序 + 理由。
- 禁止：只有一份 dump 就定性；凭空选退化或时序；没查 M-2 entry 日志就改藏匿代码；把蓝卡 hidden=0 当成“开关没开”写进结果文件（开关状态先核对日志）。
- 验收：我的页 dump ×2（间隔 5 秒）齐全；两次蓝卡 hidden 值逐项写进结果文件；退化/时序的判定 + 证据写进结果文件；若定为退化，根因 + 修法写进结果文件。**8 cell + 蓝卡「不存在」仍是 §1.6 的未闭合项，三假说照旧用日志区分，本条只定蓝卡 hidden 翻转的性质。**

### 1.5 P1 编码确认——076 类表已出，编码实证在手，恢复取样

- 病因已闭合（§0.1）：076 类表（TanTa `tables/objc_meta-7.50.3.txt`，15,486,647 B，SHA `85a51876…`，295,967 行，14,839 类 / 281,128 方法，TanTa 提交 `dddea8e`；本地副本 `hidden_files/tables/objc_meta-7.50.3.txt`，父侧已独立复核 SHA/行数/编码原文）第 5736 行：`BDSessionViewController setAllSessions: v24@0:8@16`，返回 `v`（void）。**REV16 闪退根因彻底证实**：真实 void，REV16 replacement 声明 `NSArray *` 并 `return orig`，ARC retain 残留垃圾 → EXC_BAD_ACCESS。REV17 的 void 签名 + `rc=='v'` 校验方向正确，现在有实证。REV18 真机日志里 `P-A install: typeEncoding=…` 依然没有——**不用再等日志出编码，表里已经有了**。
- 做法：
  1. **核对表里其余编码原文**（行号以表文件 grep 实测为准，结果文件逐行贴原文 + 表行号）：`p_topHeight` = `d16@0:8`（表 :23143，double，REV18 probe (c) 可安全直调）；`synchronizeTopHeaderWithHeight:` = `v24@0:8d16`（表 :29098，void + double，与 r18 四字符 `v@:d` 归一化后一致，钩子可以装）；`vipCardHeight` 类/实例均为 `d16@0:8`（表 :189803/:189854）；`updateVipCardHidden:` = `v20@0:8B16`；`updateVipCard` = `v16@0:8`；`p_sessionCallLiveHeaderIfNeeded` = `@16@0:8`（表 :5617，返回对象）。
  2. **`p_baseHeaderHeight` / `preferredHeight` / `p_contentHeight` 不在 `BDSessionViewController` 自己的方法表里——它们在 `BDSessionCallLiveHeader` 上**：`+preferredHeight` = `d16@0:8`（表 :8929）、`p_baseHeaderHeight` = `d16@0:8`（表 :8941）、`p_contentHeight` = `d16@0:8`（表 :8952）、`+preferredHeightForCallSection:liveSection:items:` = `d40@0:8@16@24@32`（表 :8930）。我们自己的 `p_baseHeaderHeight` 钩子在 `BHRemoveDelegatePatch.m:421`（聊天列表头）——**Minis 必须先核对它装在哪个类上**：若装在了 `BDSessionViewController` 上而方法实际在 `BDSessionCallLiveHeader`，先纠正归属再谈修法，不许在错的类上硬装。表未展开分类（`__objc_catlist`），分类里的方法可能缺，运行时 `class_getInstanceMethod` 再核一遍。
  3. **恢复取样**：把 `BH_ENABLE_PA_SAMPLER` 从 0 改 1（`BHRemoveSweep.m:905`），保留 `rc=='v'` 校验 + 参数形状比对（:951-960）；取样只读输入数组，不读返回值（铁律②）；完整启动日志里确认 `P-A install: typeEncoding=v24@0:8@16` 一行出现。**P-A 谓词数据仍为“待取样器稳定运行后定”，不许写已定；不许写 `sessionId==-1` 或任何未取样的谓词；不许写 M-1 过滤器。**
  4. **服务消息 / 小蓝情报局本版仍在**（谓词未定），结果文件 §6 安装指引如实写，别让 Arue 装完以为两行没了。
  5. 另记：`BDMineHeaderView3` 有个 `vipCardHeightConstraint @16@0:8`（表 :189922），REV19 若动 VIP 卡高度可留意（只记录，不据此改代码）。
- 禁止：编码没确认就把宏改 1（本轮已确认，可以改）；用原版 hooo 日志当编码实证（C 级说明，不是实证）；窗口内 0 行就写“编码不存在”或“方法不存在”（窗口内 0 行 = 未证实）；编码确认了却不写原文 + 来源 + 表行号。
- 验收：`BH_ENABLE_PA_SAMPLER` 是 1 且二进制取样串出现（父侧核）；结果文件贴编码原文 + 表行号 + 表 SHA；完整启动日志里 `P-A install: typeEncoding=v24@0:8@16` 一行出现；`p_baseHeaderHeight` 归属核对写进结果文件；服务消息 / 小蓝情报局本版仍在写进 §6 安装指引。

### 1.6 P1 我的页收尾（REV18 真机机制缺口；用已装的区分日志判三假说）

- 病因（§0.1）：我的页 dump 里 8 个服务 cell + 蓝卡仍在层级里 `hidden=1`——只藏未除。M-3 reload 效应（+5s 检查）：8 个 section 全部 `numberOfItems=0 visibleCells=1`（cv=`0x13abb4e00`）——numberOfItems 已是 0，但仍有 1 个可见 cell（非服务 cell 或 header 残留）。三假说仍未区分：(a) dump 的 collection 与 probe 的不是同一实例；(b) reload 后宿主又重建并重新建了 cell；(c) reload 未实际生效。**8 cell + 蓝卡「不存在」仍是未闭合项**（§1.4 只定蓝卡 hidden 翻转的性质，不替本条结案）。
- 做法（先判再修，**不许盲选**）：
  1. **用 REV17 已装的区分日志判**：(a) 实例指针——reload 日志 `cv=%p`（`BHRemoveDelegatePatch.m:764`）与 dump 里 2 个 UICollectionView 的指针核对，reload 的是不是 dump 里那个 collection；(b) 重建检测——`M-3 cell class` 日志的时间戳（:844，`t=%.3f`）核对 reload 之后是否又有同 indexPath 的 cellForItem 命中（有 = 宿主重建）；(c) 生效检测——reload 后 +1s/+5s 的 `M-3 reload effect`（:774，`numberOfItems` + `visibleCells` + `cv=%p`）核对仍返 0 且 visibleCells 为 0 = 生效、返 1 或 visibleCells 非 0 = 未生效。`other` 调用方用 `BHR12CallerTag`（:720）的栈展开（`caller other bt[%lu]` :736，走 `BHLog`，进文件日志）核对。三组日志的结果写进结果文件，写明三个假设各证实/证伪。**本轮必须用完整日志（§1.5）判，窗口内 0 行先写“窗口内 0 行，未证实”，不许外推。**
  2. **按证据修**：(a) 证实（实例不同）→ 把 reload 的目标改成 dump 里那个 collection 实例（登记时两个实例都记，reload 时两个都触发，或只触发 dump 里那个，写明选了哪个与理由）；(b) 证实（宿主重建）→ 在重建路径上补拦截（`cellForItem` 命中即藏 + 高度 0 已有，查重建后 `numberOfItems` 是否仍返 0，若重建后宿主绕过了我们的 `numberOfItems`，写明绕过点再定修法）；(c) 证实（reload 未生效）→ 查 `reloadData` 的调用方与调用时机（`gR12ScheduleOneShotReload` :752，`[target reloadData]` :765）。
  3. **wallet/other/live 三 cell 高度**：查它们在 `cellForItem` 时仍有高度的原因——是 `sizeForItem` 对这三类返了宿主尺寸，还是它们的尺寸根本不走 `sizeForItem`（走 flow layout 的 `itemSize` 或 estimatedSize）。**不许把目标项改成返 `CGSizeZero`**（铁律；原版 M-3 的做法是高度减缓存值，不是返 CGSizeZero，见 §0.3）；0 高靠 `numberOfItems` 返 0 + reload（M-3 原设计），查清尺寸来源后写进结果文件。
- 禁止：凭空选一个假设写进结论；不加区分日志就动手改 reload 逻辑（区分日志 REV17 已装，本轮是**读日志判**，不是重装）；把目标项改成返 `CGSizeZero`；在 height/cell 回调里调 `cellForRowAtIndexPath:`（REV10 闪退的根因）。
- 验收（一票否决，见 §4.2）：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代——REV15 §4.5 的同一要求，本轮必须做）。

### 1.7 P1 开关恢复全测（REV18 §4.2 未测；「我的服务」key 已修完，本轮只做真机实测）

- 病因（§0.1）：窗口内无 `switch off` / `restored` 行，REV18 §4.2 全项未测。代码侧已修完：新组位 `BHGroupMineService` = 1<<4（`BHRemove.m:21`）、8 个服务 cell 类改映（:66-74，`return BHGroupMineService` :74）、`BHGroupSwitchOn` 分支（:99）、扫藏路径对齐（`BHRemoveSweep.m` 扫藏函数 :490、return :502——REV18 验收核实）、数据层本来就是 `BHKeyNoMineService`（`BHRemoveDelegatePatch.m:696`，未改）；真机 mark 行 `mask=16`（REV16 分析 §1.5）证明高度路径已生效。
- 做法：**开关恢复逐项重进验证**（全开测完再做，逐项写进结果文件）：关「爱心」重进聊天窗口（两处心形 @378,100 与 @382,2.5 + 键盘心形按钮 @301.5,59 都恢复）；关「身边」重进身边页（三卡片恢复，扫藏恢复 + 高度恢复，两路都恢复）；关「会话卡」不影响三卡片（三卡片仍藏）；关「横幅」不影响三卡片（三卡片仍藏）且不影响爱心（横幅关、爱心开时，两处心形仍藏）；关「通话」看 M-4 嵌套调用恢复 orig（Display 与 Show 的 entry 日志里 orig 返回真值，Display orig=1 时返 1，不许被拦回 NO）；关「我的VIP」重进我的页（`+vipCardHeight` 实测回 147.4、蓝卡恢复显示、header 高度恢复约 324pt）；**关「我的服务」重进我的页（8 个服务 cell 恢复——本轮特别单测，REV16 修完 key 映射后首次实测）**；关新加的官方账号开关，看服务消息和小蓝情报局的开关门控是否已接线（本轮只采数据、过滤器未写，开关关时两会话应**不受影响**——若关开关反而藏了两行，写明是止血带误接线并修掉）；连续调用 3 次以上 `+vipCardHeight`，日志里 `reentrancy blocked M-2` 为 0 行。
- 禁止：只改高度路径不改扫藏路径（或反过来）——三路 key 已一致，本轮不许再动映射；把 8 个服务 cell 挂到「横幅」key 上当作修好（换一个错 key 不算修）；没测就写“恢复正常”。
- 验收（一票否决，见 §4.2）：上述 8 项逐项通过，开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:502` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。

### 1.8 P1 面板（REV18 §4.2 未测；只做真机测量，不改代码）

- 病因（§0.1）：REV18 §4.2 全项未测——窗口内无 `present` / `close` / `ballTapped` 日志（Arue 本轮没点主球，只点了 3 次副球取证）。代码侧已修（防抖三入口 + bounce 并行），本轮只做真机测量，**不改面板代码**。
- 做法：点球 4 次取毫秒时间戳（tap 日志 `BHOverlay.m:1620-1621`、present begin :1845、present ok :1900、closed ok :2005），每组只点一下、等 3 秒，记 `tap->open` / `begin->ok` / `tap->ok` 各 4 次；单点不闪关（只点一下、等 3 秒，面板稳定打开不闪关）；连点 3 次不闪关（连点 3 次，面板开一次且不自动关；三击已拿掉，第 3 下只是普通点按，不许出 dump、不许关面板）；收起响应 ≤0.5 秒（点空白/点球收起，0.5 秒内关）；去广 13 球逐个点名截图（「我的服务」与新增「官方号」:587 在列，逐个点名）。`close: debounced` 日志行存在（防抖真实触发过至少 1 次，或写明“复现中无重复关闭动作触发防抖”并给出复现过程）。
- 禁止：没测就改面板代码；凭猜改面板延迟（毫秒时间戳对比必须有）；动 watchdog、拖动手势、分类球、动效。
- 验收（一票否决，见 §4.2）：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。

### 1.9 P1 残留行 + 3 行 2 cell 定性 + 嵌套表空 cell

- 病因（§0.1）：残留行 purge 0 明文已通过（REV18 真机 64 行 `walk purge residual … = 0 (缓存为空)`，`BHRemoveSweep.m:702`），本轮只验收定性，不改 purge 逻辑。身边页 dump 里 3 个隐藏主表行（`BDNearbyListTableViewCell`，`hidden=1`，类与用户行相同，不在任何 sweep 目标表里，身份不明；本轮位置全变）；聊天列表第 12 行（y=860）+ 第 15 行（y=1085）隐藏 cell，身份均未知。嵌套表 2 plain `UITableViewCell`（@0.0,0.0，hidden=0）+ 1 个 SceneMatching（hidden=1）仍在，未归零（REV17 遗留的「3 空 cell 未归零」本轮仍是 2 空 cell 在）。
- 做法：
  1. **真机验收 purgeResidual**：跑通后按 REV15 §1.6 验收：残留行在缓存里 0 条（日志记 purge 次数：`purge residual total=… remain=…` `BHRemove.m:311/:314`）；`walk purge residual <cls> = N`（`BHRemoveSweep.m:702`）出现（purge 次数 > 0 或 `= 0 (缓存为空)` 的明文，二选一，写明是哪种）。
  2. **三行 + 两 cell 定性**：身边 3 个隐藏用户行与聊天列表第 12/15 行隐藏 cell，用 P-H 取样定性（`BHProbeAdsModel`，7 字段逐项记 `is_ads` / `sessionId` + 采样次数）；若是残留行（indexPath 已不在当前数据里），`purgeResidual` 剔除后 dump 里不再出现；若是宿主自藏的当前布局行，写明“宿主自藏，插件不动”并给出模型证据（P-H 取值）；**身份确认前不许扩大隐藏范围**（§3 铁律）。
  3. **嵌套表 2 plain cell 归零**：查清这两个 plain cell 的来源（是不是 `BHSweepFixNearbyHeader` 的高度收敛漏掉的空行，还是宿主自己的占位行）；若是插件漏掉的空行，归零（高度 0 或不建）；若是宿主自有占位，写明“宿主自有，插件不动”并给出模型证据。**不许把目标项改成返 `CGSizeZero`**（铁律）。
- 禁止：`purgeResidual` 接了线却不跑（调用点写了但触发条件永远不满足，等于还是死代码）；只数 `hidden=1` 的行数交差（不分残留与当前布局）；把残留行当成当前布局占位修（修错对象）；补日志时顺手改剔除条件。
- 验收：`walk purge residual` 明文日志出现（purge 次数 > 0 或 `= 0 (缓存为空)`）；3 行 + 2 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）；嵌套表 2 plain cell 归零或定性为宿主自有（写明是哪种）。

### 1.10 P1 F-1 回归（REV18 本轮未测）

- 病因（§0.1）：REV18 真机分析 §5——日志内 soulmate 只有 1 行（:1362）：`§1.7a GS -soulmate_enable orig=0 -> 0`——orig 本来就是 0，**没有一次非 0 值被压成 0**，不能证明压制生效。聊天窗口 dump 本轮没有，爱心视觉上在不在无从证实。REV15 的 F-1 通过结论**本轮未复测**，REV19 仍需一次进出灵魂伴侣聊天的实测。
- 做法：进「奔波尔灞_」聊天（有真实灵魂伴侣）连续进出 3 次不闪退；soulmate 日志已节流（`BHR16_LOG_SAMPLE` 宏 `BHRev14Soulmate.m:32`，每 100 次记第 1 次），`orig=1 -> 0` 行只在首 100 次内出现——**别当没压**，节流后的首 N 次内可查即为压制证据；开关关恢复行、类型校验跳过行、安装日志照常记（不节流），实测时一并核对。
- 禁止：没进灵魂伴侣聊天就写“F-1 通过”；把节流后的 0 行写成“没压”或“没跑”。
- 验收（一票否决，见 §4.2）：进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。

### 1.11 P1 深圳入口数据层去除（等 5 个候选 selector 存在性结果）

- 病因（§0.1）：深圳入口仍是 hidden 不是去除（身边页 dump 里第二个 `BDNewNavigationTitleView` @69.0：225420 hidden=0（可见）→ 225426 hidden=1 → 225441 hidden=1。**22:54:20 页面刚加载时入口可见，6 秒内被我们的 sweep 藏掉**——hidden=1 的兜底在工作，但数据层去除未做）。探测 `BHProbeShenzhenSource`（`BHRemoveSweep.m` 函数 :979，5 个候选 selector 在 :982：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，`BHProbeAll` 末尾调用 :1098）在 REV18 窗口内 0 行——先确认探测跑没跑，再做数据层去除。
- 做法：
  1. **先确认探测跑没跑**：以**完整日志**（从启动开始、首行不截断，见 §1.5）为准，核对 `§1.6 probe BDNewNavigationView -…: exists/absent` 5 行是否出现；若完整日志里仍无这 5 行，先查 `BHProbeAll` 的触发与 `BHProbeShenzhenSource` 的调用（:1098）是否真的走了，再做去除。**窗口内 0 行先写“窗口内 0 行，未证实”，不许写“探测没跑”或“方法不存在”。**
  2. **存在则数据层去掉该项**：5 个候选里存在的方法，核对方法性质（实例/类方法、`definesSelf`）后写替换（数据层去掉该标题项，sweep 的藏（分 key `BHSweepGatingKey`，navTitle → `BHKeyNoNearbyAd`）保留作兜底）；不存在写“不存在，不做”并继续 `hidden=1` 兜底。方法名不编，跑通了再写替换。
- 禁止：探测结果没出来就写替换；把 `hidden=1` 当去除写进结果文件；编方法名。
- 验收：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 1.12 P2 日志节流续做 + 结果文件计数/行号纠正（REV18 L-1，第八轮）

- 病因（§0.1）：REV18 结果文件计数错两处（replacement 写 18/19 实测 19/20、guard 写 25/26 实测 26/27）、行号错 4 行、范围起止不准 4 处、`cellForRowAtIndexPath:` 写 4 处实测 5 处、时间线与 TanTa 实测差约 1 分 17 秒。**本轮是第八轮重演同一类错误——计数与行号必须逐条实测列出，不许复用上轮算术；时间线用实测提交时间，不许写“约”数。**
- 做法：
  1. **计数重算（本轮基数，以 `3c3c73d` 实测为准，逐个列出，写明增减）**：replacement **编译态 19 / 源码态 20 个**（逐个列出：12 个 r12_ + 6 个 r14_ soulmate + 编译态 `r18_syncTopHeaderWithHeight` :856 + 源码态 `r17_setAllSessions` :913——若 §1.1–§1.3 改完计数有变，逐个重算列出，写明增减）；guard **编译态 26 / 源码态 27 个**（逐个列出，含编译态 `gInR18SyncTopHeader` :855 + 源码态 `gInR17SetAllSessions` :909——**本轮新增的独立 sweepRunning 守卫与 cell 构建期守卫必须当天重算加进去，不许沿用 26/27**）；`cellForRowAtIndexPath:` **5 处**（逐个列出，含 `BHRemoveDelegatePatch.m:118` 注释里的提及）；`BHStoreOrig` 调用点 5 处（:243/:257/:436/:626/:643）；`reloadData` 真实调用 1 处（:765，M-3 例外）。
  2. **行号纠正**：`r17_setAllSessions` :913（不是 :772）；syncTopHeader 安装 :868-891（不是 :847-880）；约束修法 :251-272、LastWriteY :264-267（不是 :240-250 / :246-249）；sumH (b) :179-190、ch 守卫 :193-200、frameH 守卫 :277-284、p_topHeight :350-367、header persist/rewrite :405-424、contentOffset :426-436、参数形状比对 :951-960、header meta :331-349（范围起止按注释头/空行实测，不许凭记忆写）；删「区」字样；§5 文件表补齐 11 个文件（每行写文件名 + 行数 + SHA-256 前 12 位，以新提交 grep 实测为准）。
  3. **时间线用实测提交时间**：执行起止、代码提交、TanTa 推送提交一律写 TanTa/GitHub API 核实的提交哈希 + UTC 时间，不许写“约”数；“执行结束”不得晚于文件自身的推送时间。
  4. **节流计数器 UB/GS 共用（L-7 续，已定不修）**：三个节流计数器按 getter 名分（enable/stage1/stage2），UB 与 GS 共用同一计数器——采样率是「两路合计每 100 次记 1 次」。对 1% 量级的节流目标无实质影响，本轮不修；结果文件写明“不修，理由”。
- 禁止：计数不重算就抄 19/26；行号抄 REV18 结果文件的错数；「区」字样再出现；U+FFFD 乱码再出现；注释与代码打架；时间线写“约”数。
- 验收（P2，非一票否决）：计数与行号逐项与 `3c3c73d`→新提交的 diff 一致；§5 文件表 11 个文件齐全；注释与代码一致；时间线与 API 核实一致。

## §2 保留 REV18 已做对的部分

REV18 验收属实的部分全部保留（只改 §1 写明的部分，其余不动；行号已按 `3c3c73d` 重 grep）：

- P-A 取样器本轮恢复：`BH_ENABLE_PA_SAMPLER` 从 0 改 1（`BHRemoveSweep.m:905`），编码已由 076 类表证实（`v24@0:8@16`，表 :5736）；`#if` 包住全部取样代码，`#else` 分支给一个只记一行日志的空实现；`r16_setAllSessions` / `gR16*` 全仓 0 处。**本轮按 §1.5 恢复取样 + 按 §1.3 改编码比较方式。**
- 降级版 `r17_setAllSessions`（:913）：`static void` 返回、只读输入数组、不读 orig 返回值、重入分支 bare `return;`、无返回值表达式；`@try/@finally` 成对（`gInR17SetAllSessions` :909）。**本轮不动签名。**
- 参数形状比对已落实：`definesSelf` + 返回码校验 + 参数形状比对（:951-960）全在；`enc[1]=='@'`、`enc[2]==':'`、`enc[3]=='@'`。**本轮只改比较方式（§1.3 的归一化 + runtime 二次验证），不重做比对本身。**
- (a) 约束修法：topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）constant 改 0（:251-272），定位按约束的类 + 属性 top + isActive，不用数组下标；frame 只作兜底。**(a) 已闭合，不用再碰。** 但注意 REV18 真机：约束修法生效滞后一个布局周期（:20 还是 109，:26/:41 才是 0）——§1.2 修法 (2) 里显式触发一次布局时参考这个滞后，不许当成 (a) 没修好。
- contentH 两处拆早返：Sweep 侧（ch 守卫 :193-200 + floor :201）；MineHeader 侧（记诊断后返回，不静默）。**本轮只按 §1.2 删 contentSize/sumH/fallback 推导目标高度的逻辑，不重做拆早返。**
- M-2 修好：`BHR16BacktraceTag` 两处 `NSLog` 全改 `BHLog`；注释改正为「调用点在 `BHSweepFixNearbyHeader` 内部」「前 12 帧各一行」。**本轮不动。**
- L-4 修好：`lastWriteYForThis = 0.0;` 覆写已删；哨兵 −1.0 如实保留（注释写明）。**本轮只补 §1.12 的计数。**
- F-1 soulmate 状态层：6 个 getter 全 `static int`（`BHRev14Soulmate.m` UB :42/:54/:66、GS :80/:92/:104），orig 以 `int (*)(id, SEL)` 调；安装循环真调 `definesSelf` + 类型编码校验，不通过记日志跳过；节流宏 `BHR16_LOG_SAMPLE` :32（每 100 次记第 1 次）。**本轮只做 F-1 回归验收（§1.10、§4.2），不重做状态层。**
- M-1 三卡片两路 key 对齐：扫藏 `BHSweepGatingKey`、高度组位 `BHRemove.m:19` / 映射 :66-74 / SwitchOn :97，两路 key 都是 `BHKeyNoNearbyAd`；真机 mark 行 `mask=4` 证明高度路径生效。本轮只验收、不重做。
- M-3 reloadData 断桥：调度点已移到 `r12_numberOfItems`（`BHRemoveDelegatePatch.m:782`，调度调用 :808）；`gR12ScheduleOneShotReload` :752（`[target reloadData]` :765，全仓唯一真实调用）；武装条件 `gR12ReloadedSections` :692；`BHR12CallerTag` :720 真读 `callStackSymbols` 前 11 帧；`numberOfItems` 回调内无同步 `reloadData`；`r12_cellForItem`（:819）里旧调度点已删。**本轮不重做代码，只做真机验收（见 §1.6 与 §4.2）。**
- M-4 双装同守卫拆分：两 replacement 各有独立 guard 与 `@finally`；安装只剩各一处；`BHStoreOrig` 仍 5 处，:61 NULL 不占槽逻辑正确。真机 39 行 `orig=1 -> 0`，门控正常。
- 三击仲裁与三击取证已删干净：`triple` / `tap count` 全仓 0 处；`ballTouchUpInside`（`BHOverlay.m:1613`）单击直通 `ballDoBounceAndOpen`（:1644）。
- present 提速：`logCandidates` 包在 `#if DEBUG` 里，release 不跑；+0.3s recheck 与 +0.5s log 两次 dispatch 合并为一次（只留 recheck）。
- 毫秒时间戳已就位：ivar :1202-1206；tap 日志 :1620-1621、present begin :1845、present ok :1900、close :2005。
- 13 球：去广 items :571-587（13 项，新增「官方号」:587）；`openGroupAtIndex` :943、for 循环 :977，无截断；半径 :977（`(n >= 7) ? 110.0 : 100.0`）。**§1.8 逐个点名 13 球。**
- 取证球：宏 `BH_ENABLE_DUMP_BALL` :15（=1），全部代码包在宏里；创建 :1488-1489、手势 :1511/:1513、tap :1521、pan :1526、位置 key :1516-1517（与主球分开）；dump 文件名复用 `viewDumpPath` :1524；frame 日志 :1349。
- M-1 爱心开关接管 (b) 路径：日志 :67（key=BHSwitch_no_chat_heart）；`BHSweepHeartView` :75、`BHSweepKeyboardHeart` :417；`BHSweepGatingKey` 按类分 key（heartHit → no_chat_heart）；walk 分 key：root :507、sub :629；walk 爱心独立判断/恢复 :611-613（开关关时恢复 hidden=NO）。
- M-2 面板计数纠正：`BHOverlay.m:580` 注释已改为 13 项（:977 注释仍写「13 项」，与代码一致）；`9 项` / `9 个开关` 全仓 0 处。
- P-J 旧探测行已删；pj[] 11 项、pk[] 10 项。
- Sweep 旧注释已改写；“每 2 秒重试”全仓 0 处。
- 干净检出可编 + 二进制一致：REV18 干净检出 0 error（`/root/clean18`，22:40:07–22:40:29，结果文件称；验收未独立复现，见 §0.1 L-3）；父侧二进制核查全过（见 §0.0）。
- watchdog、拖动 1:1 跟手、轨迹保留；**三击取证已拿掉**（主球三击仲裁与三击取证全部删除，取证只走副球）。
- **主球只做插件功能，取证测试都走副球（Arue 2026-12-08 17:20 立规，长期原则，不只针对本轮）**：主入口球只承载产品功能（开面板、拖动）；一切测试/取证/诊断触发（dump 导出，以及以后新增的任何取证类动作）一律挂副球，主球上不许再加任何测试入口。以后新增取证手段时先上副球，不要回主球上加。
- **probe (c) 的 `p_topHeight` 只读调用保留**（:350-367：先核编码才调，不符记 skip 不调用）：只把它的比较换成 §1.3 的归一化 + runtime 二次验证；返回值 101.0 ≠ header 高的结论保留，不展开。
- **残留行 purge 0 明文保留**（:702，`walk purge residual %@ = 0 (缓存为空)`）：REV18 真机 64 行全是 `= 0 (缓存为空)`，本轮只验收定性（§1.9），不改 purge 逻辑。

## §3 铁律（继承 REV8/REV9/REV10/REV11/REV12/REV13/REV14/REV15/REV16/REV17/REV18 全部禁令 + 本轮新增 4 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（REV10 闪退的根因）。
- **禁给不存在的方法补实现**：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。**两个方法不许共用同一 replacement / 同一 flag**（M-4 的教训）。**守卫不许擅自重构**（按实例/按表分 flag 只有真机证实误拦后才做）。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写。
- **行号一律以 grep 实测为准，禁止凭记忆写行号，禁止写“区”字样**（REV12/REV13/REV14/REV15/REV16/REV17/REV18 七轮前科；见 §0.0）。**写不确定的行号就写“以 grep 实测为准，禁止写死”**；结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做。**引用验收记录的行号先复核一遍再引用**（验收记录的行号仍可能随文件改动位移，不许盲抄）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV18 探头已证实存在的方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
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
- **写 replacement 前先查 076 类表**（TanTa `tables/objc_meta-7.50.3.txt`，SHA `85a51876…`；本地副本 `hidden_files/tables/objc_meta-7.50.3.txt`）：方法存在性、所属类、实例/类方法性质、类型编码原文先查表（贴表行号），再用真机运行时探测复核（表未展开分类，分类方法以运行时为准；`class_getInstanceMethod` / `definesSelf` / `method_getTypeEncoding`）。**不许以“表里有”写没核过的行号；不许凭记忆写“表里查过”。**
- **旧 tag 文案清零**：全仓库 grep `074R18` 应为 0 处（`kBHBuildTag` 与 Tweak.xm 注释一并改成 `074R19`；若有历史注释提及 074R18，列出并写明是历史引用）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R19 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 M-3 槽位回收这一处按护栏用（主队列异步 + 只在命中隐藏类 cell 后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。**不许再写“一次性”**（口径改为“同一时刻最多挂起一次，可反复触发”，或真正做到每 section/每次数据加载只触发一次）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.5 只采数据；证实后的轮次再写。**本轮 §1.5 恢复取样只采数据，过滤器仍不许写。**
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
- **y109 的 backtrace 行本身是坏的，以后别再拿它当定位证据**（REV18 真机：`y109 backtrace depth=41` 但 bt[0..11] 全是同一地址 `BHChatKickHeaderRelayout + 29288` 重复——backtrace 抓取本身是坏的；约束证据已够用）。
- **本轮新增 ①：replacement 返回类型必须与真实方法类型编码一致，安装前校验、不符拒装——只记不校验不许再出现**（REV16 闪退的直接放行者）：`method_getTypeEncoding` 的返回值必须比对（返回码 + 参数形状），只记日志不比对 = 没核对；校验缺失一律按致命处理，不许再定中危、不许再写“签错概率低”；“纯透传”不是免校验的理由——返回类型错配时，ARC 会对 void 调用后的 x0 垃圾做 retain，透传本身就是致崩路径。
- **本轮新增 ②：取样读输入数组，不读返回值**（M-1 原版从不用返回值）：任何取样器只读传入的 `sessions` 参数，不许调 orig 拿返回值再读；函数体内不许出现对 orig 返回值的赋值 / `.count` / 快速枚举 / retain。
- **本轮新增 ③：P-A 取样钩子在编码确认前默认下线**（REV16 闪退的教训）：编码未确认、两项校验未补齐之前，取样器不装；降级版（只记 entry 不做 KVC）也须先确认编码再装，不许先装后确认。**本轮编码已由 076 类表确认（`v24@0:8@16`，表 :5736），两项校验已补齐，按 §1.5 恢复取样。**
- **本轮新增 ④：contentH<=1 不许直接 return**（REV16 白块的截断点）：`BHSweepFixNearbyHeader` 与 `BHSweepFixMineHeader` 两处，算不出来时改为重试/后备 + 记诊断日志，不许静默放弃。
- **本轮新增 ⑤：(a) 约束问题用约束修法，不许再写 frame.y=0**（REV16 真机已证实 (a) 的写法）：topFix.constraint#1（MASLayoutConstraint，top，const=109.0，active=1）改 constant 或停用；frame 写 0 会被布局引擎推回来，再写就是同一修法第三轮（铁律：同一修法最多两轮）。**但本轮暂停 (a)：基线证实 109 是原生的（宿主自己的约束），176 目标保留顶部 109；(a) 把偏移改 0 会把目标推到 67 的吞没区，且 (a) 的正确性本轮仍未证实——REV19 不动 (a)，嵌套表 y 保持 109（见 §1.2 第 5 步）。**
- **本轮新增 ⑥：白块验收以 dump 为准**（REV13/REV15/REV16 三轮的教训）：嵌套表 y、header 高度、首行完整，一律以 dump 为准；`nearby header fixed` 日志只作辅助，不许单独作为“修好”的证据。
- **本轮新增 ⑦：崩溃验收第一关不过不许往下做**（REV16 闪退的教训）：启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做；结果文件不许把“白块修了”写在“启动不崩”前面。
- **本轮新增 ⑧：目标值算坏时用 contentSize 兜底**（REV17 真机已证实 (ii)）：ch < 1.0 时目标高必须取 contentSize，不许让目标值变成 1.0；sumH 求和时自动高度（rowHeight ≤ 0）不许直接取 −1.0 参与求和——−1.0 是 `UITableViewAutomaticDimension` 的哨兵值，不是高度；守卫写反（`beforeCS.height < ch`）不许再出现。**本轮升级为新铁律 ⑫（见 §1.2）：contentSize/sumH/fallback 一律不许再推导目标高度，目标只认内容状态对应的三态值（176/277/423.5，中间态 322.5）。**
- **本轮新增 ⑨：header 高度修法先定位再选，不许只写 frame 就声称修好**（REV17 真机已证实写回不粘住）：写回后 +0.5s/+2s/+5s 记 header 高、probe header 约束清单、probe 宿主方法返回值/调用时机，三选一按 probe 结果；frame 写回只作兜底，不许当主修法；凭空选 (1)/(2)/(3) 其中一个，视为没做。**本轮按 GPT 裁决改判：数据层暂不批准作首选、改约束 constant 最值得优先验证、刷新后重写 + contentOffset 不批准作主修法（见 §1.2）。**
- **本轮新增 ⑩：写回后 +5s 的 header 高必须仍是目标值，「粘了 1 秒」不算修好**（REV17 真机：刷新结束后写回只粘约 1 秒且无 dump 证实）：本轮验收必须有写回后 +5s 的 header 高仍是目标值的日志 + 3 份 dump，缺一不可；结果文件不许把“粘了 1 秒”写成“修好了”。**本轮升级：目标值本身改由内容状态对应的三态值定（176/277/423.5，中间态 322.5，见 §1.2 第 3 步），+5s 仍是该目标值才算修好；且多组 persist 重写已删，不许再用延迟重写追逐宿主状态。**
- **本轮新增 ⑪：Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行**（REV18 闪退的直接原因，见 §1.1）：`didAddSubview:` 只标 dirty + 合并调度异步 sweep，不许同步跑 `inspectSubtree`/`sweepThrottled`；删 sweep 调用链里一切 `-visibleCells` / `-indexPathsForVisibleRows`；独立 sweepRunning 守卫，不与 `gIn_cellForRow` 共用；Sweep 内禁调 `reloadData` / `beginUpdates` / `endUpdates` / `layoutIfNeeded` 等会触发同步 cell 创建的 API；只读视图层级遍历定位嵌套表，认不出就安全跳过、不退回 visibleCells；幂等；defer once 不许变无限重试。**`BHRemove.m:187` 那句「visibleCells 不触发建 cell」的错误注释必须改掉。**
- **本轮新增 ⑫：Header 高度必须有唯一、可验证的权威来源**（GPT 裁决，见 §1.2）：删所有由 contentSize / sumH / fallback 动态推导目标高度的逻辑；sumH 量测与写入分离，rowHeight=-1.0 哨兵不参与求和，sumH==0 或测量失败时 fail-closed（不写高度、不补 contentOffset）；目标连续 3 次刷新稳定、无 277→67→77 或 67↔77 振荡；67、77 均不得直接定为目标（77 已排除出候选；67 留给下一轮）；目标高度按内容状态写死三态（176/277/423.5，中间态 322.5）；**禁止在数据状态不匹配时强制修改 #5**；删 +0.5s/+2s/+5s 多组 persist 重写；frame-only 写回不许再当修法。
- **本轮新增 ⑬：类型编码检查必须比较真实 ABI 类型结构**（GPT 裁决，见 §1.3）：只剥顶层 ABI 偏移数字（`v24@0:8d16` → `v@:d`），嵌套类型内数字保留（`[4d]` vs `[8d]` 不同）、限定符保留（`r^v` vs `^v`）、对象与 block 区分（`@` vs `@?`）、未知编码 fail-closed；用 `method_getNumberOfArguments` / `method_copyReturnType` / `method_copyArgumentType` 做二次验证；不匹配安全跳过并记 expected / actual / mismatch reason；日志区分五种状态；**不许用全局删数字的正则表达式当最终校验。**
- **本轮新增 ⑭：第一关必须带刷新**（REV18 闪退的触发动作是身边页刷新）：启动 10 秒不崩 + 身边页连续刷新 5 次不崩（最低门槛）+ 进聊天列表 3 次不崩，先过，再谈白块与取样；第一关不过，后面的修法再好也视为没做；结果文件不许把“白块修了”写在“启动不崩”前面。

## §4 验收标准（一票否决项：4.0 → 4.1 → 4.2 → 4.3，任意一项不过即不可交付；P-A 谓词数据仍为“待取样器稳定运行后定”，不许写已定；执行顺序 P0-0 → P0-1 → P0-2 → 集成验证，各自单独通过再组合测）

### 4.0 启动不崩 + 刷新不崩 + 进聊天列表 3 次不崩（一票否决，**本轮第一关**）
- 启动 10 秒不崩（无 EXC_BAD_ACCESS / SIGSEGV / SIGABRT / 栈溢出 / 卡死）；**身边页连续刷新 5 次不崩（最低门槛）**；进聊天列表 3 次不崩（从首页点进聊天列表，再返回，再进，3 次循环）；**3 次都要有 dump 或明确的 tab 点按 + 日志佐证**（REV18 只有 tab 点按、无聊天列表 dump，本轮不许再缺）；`074R19` 启动日志行（`build=074R19-20261208`）出现；崩溃日志无新增。
- **P0-0 真机压力场景（静态闭合 + 全部通过才算 P0-0 通过）**：连续刷新 20 次（无崩溃、无无限调度）；刷新后立即滚动（无白屏、无 cell 重入崩溃）；刷新过程中快速进入/退出附近页（无崩溃、无残留 Sweep）；Header 子视图反复添加（Sweep 合并执行，不出现任务风暴）；Sweep 无法识别嵌套表（安全跳过，不执行错误修改）。
- **完整日志**：本轮真机测试必须导一份从启动开始不截断的完整日志（启动→进聊天列表 3 次→身边页连续刷新 5 次），起止时间、行数、首行是否截断写进结果文件；上两轮窗口外的启动段丢了，本轮不许再丢。
- **第一关不过不许往下做**（§3 新增铁律 ⑦⑭）；结果文件不许把“白块修了”写在“启动不崩”前面。

### 4.1 白块 + 编码归一化（一票否决）
- **白块（P0-1，按 GPT 第二轮补正九条 + 漏洞 A–D 逐项）**：基线已采集（宿主稳定恢复基线 423.5，三方勾稽）；#5 最小只读闭合齐全（owner/firstItem/secondItem/dimension/宿主是否重设 constant/更新时机/其他 active 约束）；目标高度按内容状态写死三态（176 仅卡片+通话均移除时允许；只移卡片、通话仍在 → 322.5；卡片路径找不到但通话已移除 → 277，如实标白块未完全消除；任一状态无法确认 → 423.5）；删除所有由 contentSize、sumH 或 fallback 值动态推导 Header 目标高度的逻辑；删除 +0.5s/+2s/+5s 多组 persist 重写；禁止 frame-only 写回作为最终高度修复；sumH 量测失败时必须 fail-closed：不修改 Header，不补偿 contentOffset；pills hidden 状态不纳入验收（hidden=1 是已确认的原生行为）。**真机验收（九条）**：连续刷新 3 次保持目标值；离开重进保持；刷新后 #5 不被宿主重新覆盖；嵌套表 y / 空行高度 / Header 实际底边与目标分解一致；首行头像顶边不低于 103pt；无 277→67→77 或 67↔77 振荡；无需多组 persist 维持；插件关闭后恢复宿主稳定几何；277 fallback 报告必须明确白块仍存在。**漏洞 A–D 检查**：A——写入 176 前确认两数据行都已从有效内容状态消失；B——刷新后仍为 176、再次进入附近页仍为 176、连续三次刷新后不恢复 423.5、无需多组 persist 维持；C——嵌套表 y 仍为 109、67pt 空行仍存在、实际 Header 底边为 176、首行头像位于 186pt 左右；D——剩余内容确实只包含预期的 109+67 两部分，没有误删其他宿主内容。**P0-1 通过标准：基线确认 + 唯一高度控制源 + 三态目标与内容状态一致 + 测量失效保护 + 真机几何稳定；仅凭截图“看起来不白了”不能通过。**
- **连续 3 份身边页 dump（间隔 5 秒、含一次刷新 + 一次滚动后）嵌套表 y 仍为 109、header 高稳定在三态目标值（176/277/423.5，按内容状态）、首行完整可见（头像顶边 ≥103pt，目标态约 186pt）**；`nearby header fixed` 日志 target=三态目标值；fallback 诊断行不再出现 `sumH=0.0`（或注明 sumH 已废弃）；`nearby y still 109` 行是期望状态（y=109 是原生，不许再当成要修掉的量）。
- **编码归一化（P0-2，按 GPT 矩阵逐项）**：将现有精确字符串比较改为类型结构比较；`v@:d` 与 `v24@0:8d16` 必须判定兼容；必须比较返回类型、参数总数、隐式参数和全部显式参数；必须保留类型限定符、指针层级、数组长度、结构体和 block 类型信息；不得使用全局删除数字的正则表达式作为最终签名校验；必须通过 runtime API 逐项验证真实方法参数类型；任一参数类型、参数数量或返回类型不匹配时，必须拒绝安装 Hook；未知类型编码必须 fail-closed，不得按兼容处理；日志必须区分五种状态（`encoding normalized and matched` / `argument count mismatch` / `return type mismatch` / `argument type mismatch` / `unsupported encoding`）；真机验证 `synchronizeTopHeaderWithHeight:` 在实际编码 `v24@0:8d16` 下通过签名检查，并确认 Hook 只安装一次。**最终验收矩阵**：`v@:d` vs `v24@0:8d16` **通过**；vs `v@:f` / `v@:i` / `v@:dd` / `d@:d` / `v@:@@` **拒绝**；vs 未知或无法解析编码 **安全跳过**。
- 验收以 dump 为准（§3 新增铁律 ⑥⑫）。

### 4.2 我的页 / 蓝卡 / 开关恢复 / 面板 / F-1 / 残留行 / 深圳入口（一票否决）
- 蓝卡：我的页 dump ×2（间隔 5 秒）齐全；两次蓝卡 hidden 值逐项写进结果文件；退化/时序的判定 + 证据写进结果文件；若定为退化，根因 + 修法写进结果文件。**REV18 分析已定为时序，本条只复测盖章，不当故障修。**
- 我的页：reload 后 5 秒 dump 里 8 个服务 cell + 蓝卡**不存在**（不是 hidden）；三个假设的证实/证伪写进结果文件；`other` 调用方的栈符号原样写进结果文件；wallet/other/live 的尺寸来源写进结果文件；**划到底实测**（Arue 滑到底并截图/录屏，静态 dump 不能代）。
- 开关恢复：关爱心/关身边/关会话卡/关横幅/关通话/关我的VIP/关我的服务逐项重进验证（见 §1.7）；开关关的日志证据行（`switch off` / `restored`）写进结果文件；三路 key 一致的 grep 证据（`BHRemove.m:74` / `BHRemoveSweep.m:502` / `BHRemoveDelegatePatch.m:696`，全部 `BHKeyNoMineService`）写进结果文件。
- 面板：点球到 present ≤0.5 秒、ring ≤1 秒（4 次点按全过，改前改后对比写进结果文件）；单点不闪关；连点 3 次不闪关；收起 ≤0.5 秒；去广 13 球逐个点名（截图为证）；`close: debounced` 日志行或复现过程写进结果文件。
- F-1：进「奔波尔灞_」聊天连续进出 3 次不闪退；`orig=1 -> 0` 在节流后的首 100 次内出现（写明出现了几次）；6 个 getter 仍全是 `static int`（UB :42/:54/:66、GS :80/:92/:104），`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处。
- 残留行：`walk purge residual` 明文日志出现（purge 次数 > 0 或 `= 0 (缓存为空)`）；3 行 + 2 cell 的定性结果（残留 / 宿主自藏 / 目标类）逐项写进结果文件；当前布局行无隐藏占位（dump 里当前布局的 List 行 hidden 全是 0、间距均匀、无白缝）；嵌套表 2 plain cell 归零或定性为宿主自有（写明是哪种）。
- 深圳入口：dump 里第二个 `BDNewNavigationTitleView` 不存在（去除）或 `hidden=1`（现状，未去除，写明是哪种）；5 个候选 selector 的存在性结果逐条写进结果文件。

### 4.3 干净检出 + 行号 grep（一票否决）
- 编译前 `git clone` 新目录，不用本地改过的树；编译完成 0 error；编出的 dylib 里 `strings` 能查到源码里引用的全部新 key 字面串；构建输入与推送提交的先后关系与 SHA 核对写进结果文件；提交口径按 §0.0 写清（三句话）。
- 结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号与 `3c3c73d`→新提交的 diff 一致；**行号错 1 处即不可交付**（REV12 的教训）。
- 计数口径（本轮基数，以 `3c3c73d` 实测为准）：replacement 编译态 19 / 源码态 20 个（逐个列出，写明增减——**本轮新增的独立 sweepRunning 守卫与 cell 构建期守卫必须当天重算加进去**）；guard 编译态 26 / 源码态 27 个（逐个列出，写明增减）；`cellForRowAtIndexPath:` 5 处；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）。
- 旧 tag 文案清零：全仓库 grep `074R18` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）。

### 4.4 P-A 谓词数据（不验收“已定”，只验收“已取样”）
- P-A 谓词数据仍为**“待取样器稳定运行后定”**，不许写已定；本轮**不验收谓词**（只采数据）；本轮验收 §1.5 的编码确认（已确认，表 :5736）+ `BH_ENABLE_PA_SAMPLER` 是 1 且二进制取样串出现 + 完整启动日志里 `P-A install: typeEncoding=v24@0:8@16` 一行出现。
- **不许写 `sessionId==-1` 或任何未取样的谓词。**

### 4.5 验收清单（按 §1 条目逐条打勾；未测写未测，不许写“通过”）
| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | 静态调用链闭合（`BHSweepFixNearbyHeader` 及其调用链无 `-visibleCells` / `-indexPathsForVisibleRows`）；didAddSubview: 只标 dirty + 合并调度；独立 sweepRunning 守卫；主线程延后执行；Sweep 内禁调触发 cell 创建的 API；只读视图层级遍历定位；幂等；真机压力场景全过（5 次 / 20 次刷新、刷新后立即滚动、快速进出附近页、子视图反复添加、认不出安全跳过） | |
| 1.2 | 关插件基线已采集（宿主稳定恢复 423.5，三方勾稽）；#5 最小只读闭合齐全；目标三态与内容状态一致（176/277/423.5，中间态 322.5）；contentSize/sumH/fallback 推导逻辑已删；多组 persist 重写已删；sumH 量测失败 fail-closed；真机验收九条 + 漏洞 A–D 检查全过；277 fallback 如实标白块未完全消除 | |
| 1.3 | 类型结构比较已落实（规则 A–E）；runtime API 二次验证；日志五种状态齐全；`synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过检查且只安装一次；验收矩阵逐项（1 通过、5 拒绝、未知安全跳过） | |
| 1.4 | 我的页 dump ×2（间隔 5 秒）；两次蓝卡 hidden 值；退化/时序判定 + 证据；若退化则根因 + 修法 | |
| 1.5 | `BH_ENABLE_PA_SAMPLER` 是 1 且二进制取样串出现；编码原文 + 表行号 + 表 SHA 写进结果文件；完整启动日志里 `P-A install: typeEncoding=v24@0:8@16` 一行出现；`p_baseHeaderHeight` 归属核对写进结果文件；服务消息 / 小蓝情报局本版仍在写进 §6 | |
| 1.6 | reload 后 5 秒 dump 里 8 cell + 蓝卡不存在；三假说判定；wallet/other/live 尺寸来源；划到底实测 | |
| 1.7 | 8 项开关恢复逐项通过；`switch off` / `restored` 日志；三路 key 一致 grep | |
| 1.8 | 点球到 present ≤0.5s、ring ≤1s（4 次全过）；单点不闪关；连点 3 次不闪关；收起 ≤0.5s；13 球逐个点名 | |
| 1.9 | `walk purge residual` 明文日志；3 行 + 2 cell 定性；当前布局行无隐藏占位；嵌套表 2 plain cell 归零或定性 | |
| 1.10 | 进出「奔波尔灞_」聊天 3 次不闪退；`orig=1 -> 0` 首 100 次内出现；6 getter 全 `static int` | |
| 1.11 | 深圳入口去除或 hidden=1（写明哪种）；5 个候选 selector 存在性逐条 | |
| 1.12 | 计数重算 + 行号纠正 + 时间线实测提交时间；§5 文件表 11 个文件齐全；注释与代码一致 | |

## §5 交付（结果文件写到 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev19.md`，Minis 执行完立即推 GitHub，不等审查；成品包等父侧验过再交付）

- **逐条回应 §1**：每条写「做了什么 / 代码位置（文件 + 行号，以新提交 grep 实测为准）/ 日志或 dump 证据 / 验收结果」；没做的写「没做」+ 原因，不许写“已完成”冒充。
- **执行顺序写进结果文件**：P0-0 → P0-1 → P0-2 → 集成验证，各自单独通过的证据（静态闭合 + 真机压力场景 / 基线 + 几何稳定 / 矩阵逐项）分别列出，不许只写一句“三个 P0 都做了”；不许用 P0-1 的布局结果掩盖 P0-0 的重入问题，不许用 P0-2 的 Hook 安装成功替代行为验证。
- **GPT 裁决逐条对账**：结果文件 §1 开头附一张对账表——第一轮裁决的三项关键修正（P0-0 独立 Sweep 状态 + 合并调度 + 只读视图层级定位；P0-1 宿主稳定恢复基线 + #5 最小只读闭合 + 三态目标与内容状态一致 + 67/77 不直接定目标；P0-2 类型结构解析 + runtime 二次验证 + 不全局删数字）与第二轮裁决的补正六节（基线认定、唯一高度来源、目标高度前置条件、禁止行为、几何安全条件、真机验收九条 + 漏洞 A–D 检查）逐项写“落实位置（文件 + 行号）/ 未落实原因”，缺一项即任务书不合格的回溯。
- **行号复核**：结果文件每条代码位置父侧逐项 grep 核对，与代码矛盾的句子一律视为未做；行号错 1 处即不可交付。
- **计数口径**：replacement 编译态 19 / 源码态 20 个、guard 编译态 26 / 源码态 27 个为本轮基数（逐个列出，写明口径与增减；**本轮新增的独立 sweepRunning 守卫与 cell 构建期守卫必须当天重算加进去**）；`BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（:765，M-3 例外）；计数不重算就抄 19/26，视为没做。
- **探测项五档**：存在性 + `definesSelf` + `typeEncoding` 原文 + **参数比对结论** + **归一化日志五种状态**（`encoding normalized and matched` / `argument count mismatch` / `return type mismatch` / `argument type mismatch` / `unsupported encoding`），逐条写（`§1.7a probe`、`§1.6 probe`、`§1.2 probe` 三类）；窗口内 0 行先写“窗口内 0 行，未证实”，不许外推为“没跑过”或“不存在”。
- **写法诚实**：没做的写「没做」+ 原因；未测的写「未测」+ 原因；不确定的写「未证实」+ 缺什么证据；**不许写“已完成”冒充、不许把日志的 y=0 当修好的证据、不许把 `hidden=1` 当去除写进结果文件、不许写 `sessionId==-1` 或任何未取样的谓词、不许把“粘了 1 秒”写成“修好了”、不许凭截图“看起来不白了”写 P0-1 通过。**
- **§5 文件表补齐 11 个文件**（REV16 漏了 `BHOverlay.h` 与 `BHRemove.h`，REV17 已补齐，本轮照旧）：`BHOverlay.m`、`BHOverlay.h`、`BHRemove.m`、`BHRemove.h`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHRev14Soulmate.m`、`BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`Makefile`——每行写文件名 + 行数 + SHA-256 前 12 位（以新提交 grep 实测为准）。
- **提交口径按 §0.0 写清**（三句话：代码提交是否含构建产物、树内产物 SHA、TanTa 干净检出产物 SHA；树 SHA 声称须写明计算方法或删除）。
- **本轮新增铁律 ⑪⑫⑬⑭ 的验收证据**：静态调用链闭合 + 真机压力场景（⑪）；宿主稳定恢复基线 + 三态目标与内容状态一致 + sumH fail-closed + 目标连续 3 次刷新稳定（⑫）；类型结构比较 + runtime 二次验证 + 验收矩阵逐项（⑬）；带刷新的第一关（连续刷新 5 次不崩为最低门槛、20 次压力场景单列）（⑭），逐项写进结果文件。
- **本轮新增的验收证据**：关插件基线已采集，引用 `rev19-baseline-analysis.md`（五项确认逐项写：Header 外层 423.5、#5 约束、导航栏底边 ~103、头像顶边 ~433.5、pills 宿主自藏）；约束只读归属确认结果（§1.2，owner/firstItem/secondItem/dimension/宿主是否重设 constant/更新时机/其他 active 约束逐项写）；目标三态与内容状态一致的证据（两数据行消失确认 + 176/277/423.5 写明走的哪态）；`synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过检查 + 只安装一次的证据（§1.3）；我的页 dump ×2 的蓝卡 hidden 值（§1.4）。

## §6 未闭合清单 + 安装指引（大白话）

### 未闭合清单（本轮结束后仍可能剩下的，写进结果文件 §6）
- P-A 谓词数据：取样器本轮恢复采数据，谓词未定；待取样器稳定运行后定（下轮再写过滤器）。
- 服务消息 / 小蓝情报局：本版仍在（本轮只采数据，谓词未定）；REV15 已定位行 5 / 行 8，P-H 取样后定谓词。
- 我的页：三假说判定结果（§1.6）若证实 (b) 宿主重建，重建路径拦截可能留到下轮。
- 深圳入口：5 个候选 selector 存在性结果（§1.11）若全不存在，写“不存在，不做”并继续 hidden=1 兜底。
- 同城活动 / 动态类名：仍无证据，待 dump。
- SuperCall：`BDSuperCallBannerView4` 仍 0 个 dump 实例，未验证。
- 3 个空 plain cell：未归零（REV15 遗留，见 §0.2；本轮 §1.9 只定性 2 plain cell，余下的留到下轮）。
- `estimatedHeightForRowAtIndexPath:`：未补（REV15 遗留）。
- `gridDataSources`：未用（REV15 遗留）。
- VC2 约束手术：未做（REV15 遗留）。
- 192104 官方账号文章页的 owner：未证实（REV15 遗留）。
- 聊天列表第 12 行（y=860）与第 15 行（y=1085）隐藏 cell：本轮 §1.9 定性后若身份仍不明，留到下轮。
- 身边 3 个隐藏用户行：本轮 §1.9 定性后若身份仍不明，留到下轮。
- soulmate 节流计数器 UB/GS 共用（L-7）：本轮不修，已写明理由。
- contentOffset 补偿钳制问题：随 §1.2 header 修法一并复核，若 header 修好后补偿仍被钳制挡住，留到下轮。
- `p_topHeight` 返回值是什么量：基线已证实它返的是 TopFix 高（247.5，headerH=423.5 时），不是 header 高；REV18 的 101.0 同样不是 header 高。`p_topHeight` 不许再当 header 高的目标值用。

### 安装指引（大白话，给 Arue 的话）
- 设备当前是 **REV17**（REV18 已禁装，别碰）→ **直接装 REV19（不要先回滚）**；REV19 若闪退回滚 **REV17**，再不行回 **REV15**；REV18/REV16/REV14/REV12/REV10/REV9 都禁装，别碰。
- **关插件基线已经拿到，不用再采**：Arue 23:38 已发 5 份 dump + 1 份日志 + 3 张截图，基线分析已出（宿主稳定恢复 423.5；#5 约束 const=423.5 active=1；导航栏底边 ~103；首行头像顶边 ~433.5；pills 宿主自藏）。**下次采基线要全卸载**（或给 sweep 加总开关）：这次是开关全关，改 header 路照样动了 3 次手，header 读数是靠三重印证才保住的；全卸载对照只确认四项：Header 外层高度、#5 constant/active、嵌套表 y 偏移和 content extent、pills hidden 状态。
- 先测**启动 10 秒不崩 + 身边页连续刷新 5 次不崩 + 进聊天列表 3 次不崩**，再测白块；取证改用**红色副球**（点一下就出 dump，别点主球三击——主球三击已拿掉）。**身边页别只刷一次就停**：本轮闪退就是刷新几次后出来的，连续刷新 5 次是最低门槛，能刷 20 次更好。
- **这次日志要从启动开始导**：打开 Blued 之前先把旧日志清掉，启动→进聊天列表 3 次→身边页连续刷新 5 次，一整份从头导回来，别只截尾巴——上三轮启动那段就是这么丢的。
- 白块这么测：进身边页看「在线」下面那块白还在不在；**刷新一次、滚一下**再看，**身边页 dump 要 3 份、间隔 5 秒**（刷新后 + 滚动后都要有）；我的页 dump 要 **2 份、间隔 5 秒**（看蓝卡那张卡到底藏没藏住）。
- 服务消息 / 小蓝情报局**本版仍在**（本轮只采数据，谓词未定），别指望这版去掉；白块修没修好以 dump 为准，眼睛看 + 副球 dump 一起发回来。
- 装完先别急着测别的：启动 10 秒不崩、连续刷新 5 次不崩、进聊天列表 3 次不崩，这三关过了再往下测；有一关不过就停手，把日志和 .ips 发回来，别硬测。
