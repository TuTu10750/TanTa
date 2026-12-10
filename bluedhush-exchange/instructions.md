# 任务书：REV27-P1 离线静态数据流闭合（REV27-P1-REV1）

Tag: `REV27-P1-STATIC-DATAFLOW-CLOSURE`
task_revision: `REV27-P1-REV1`
宿主：Blued 7.50.3（脱壳 Mach-O，见 §0.5 / §1）
基线：本轮不改源码、不编译、不产包，无代码基线。参考材料：P0 交付 `bluedhush-exchange/results/rev27-p0-symbol-map.md`（19,830 B，208 行）+ `bluedhush-exchange/results/rev27-p0-address-map.csv`（37 行，TanTa commit `0f982fb` + `349e3c0c`）；TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（076 方法表，295,968 行，只作交叉确认，见 §2.8）；真机日志 `BHOverlay-8aed854e.log`（6,111 行，2026-12-10 23:02:15–23:04:43 CST，O05/O06 真实 f1 地址见 §1.2）
归档：主报告 `bluedhush-exchange/results/rev27-p1-static-dataflow.md` + 反汇编摘录附件 `bluedhush-exchange/results/rev27-p1-disasm/`；Minis 执行完立即推 GitHub，不等 GPT 审过才推；`builds/` 本轮不动
任务性质：离线只读调查（Altare 沙箱内，不碰手机、不碰真机）；产物性质：反汇编证据 + 数据流结论；是否允许修法：禁止；是否允许编新探针：禁止；是否允许改变宿主业务行为：禁止

## §0 证据锚点（只读对照，不靠猜）

1. **GPT 第五轮裁决**（`gpt-debate-rev27-p0-verdict.md`，新会话 https://chatgpt.com/c/6b1ad23a-0228-83ec-9bfe-7cc609cede90 ，2026-12-11 00:27；原会话 28 已达上下文上限无法发送，按 ChatGPT 续聊方式带摘要开的新会话）：**P0 可交付，P1 需补证，修法不批准。** 下轮身份定为 `REV27-P1-STATIC-DATAFLOW-CLOSURE`：本轮只做离线静态分析，不构建新包，不装机，不修改任何行为。裁决原文三点校正：selector 身份与方法编码有较强交叉证据（18/18 命中），但调用边只能写“Minis 已报、待运行时确认”，不得写成本侧独立验证；`bd_setFrame:` 的 thunk 定性不成立（只有 4 行汇编草图），完成前统一写作“末端写 frame 的候选入口，thunk 性质未确认”；P-B/T-B 的 3 处 NO 只解释 2 处、T-C 2/3 未指明哪条边，不推翻 P-A/P-C/T-A 的主链，但不得把 P-B/T-B/T-C 写成完整闭合路径。第四轮审批门槛与停止条件原样保留，目标 168pt（277−109），不是 176。
2. **P0 已验**（`rev27-p0-verification-summary.md`，2026-12-11 00:13）：**可交付，0 致命 / 2 中危 / 4 低危。** 24 个 Blued 帧的地址→selector 映射经本侧多项独立重算核对无误（基址 24/24、IMP 区间包含 24/24、objc_meta 18/18、任务书地址逐字一致 24/24）；生产链与应用链的 selector 身份已确认。两处中危：M1 CSV 的 `frame_no` 列 29 行填错、O05/O06 是重叠占位符（见 §1）；M2 全部调用边的反汇编佐证无法在本侧复核（本地无宿主二进制），链边结论按“Minis 已报、待运行时确认”对待。P1 可直接用的已确认 selector：生产侧 `-[BDNearbyTopFixView p_totalHeight]`（`d16@0:8`）、直接调用者 `refresh_ad_midway_UI` / `p_reloadCallModuleDisplay`（同类）、`-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]`（`v16@0:8`，读 `totalHeight` 并调应用方法）；应用侧 `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`（`v24@0:8d16`）；switchTop 发起方法 `-[BDNearbyTopFixView refreshUI]`（`v16@0:8`）。P1 仍缺的：101/8 在 `p_totalHeight` 内部的加法位置、`setHeight:` 的接收者类、T-C 未确认的那条边、P-B/T-B 3 处 NO 的逐条归属、`BHProbeAdsModel +1396` 所 hook 的宿主方法名、`bd_setFrame:` thunk 的完整反汇编。
3. **两条链的现状（P0 报告 + 本侧复核，证据等级分开写）**：
   - 生产链：`-[BDNearbyTopFixView p_totalHeight]`（IMP `0x10003013c`，`d16@0:8`），直接调用者是同类的 `refresh_ad_midway_UI`（IMP `0x100054f88`）与 `p_reloadCallModuleDisplay`（IMP `0x100570cf4`）。三条候选生产链：P-A（`p_headerRefreshWithCallbackApi` → `subViewControllerHeaderRefresh:` → `p_fetchTopData` → `refresh_ad_midway_UI` → `p_totalHeight`，3/3 逐对成立）、P-B（回调/block 帧 → `addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:` → `p_reloadCallModuleDisplay` → `p_totalHeight`，3 处 NO 只解释 2 处）、P-C（`p_refreshUIIfNeed` → `subViewRefreshHeaderController:isFirstLoadData:` → `reapplyCallChatModelFilterIfNeeded` → `p_reloadCallModuleDisplay` → `p_totalHeight`，3/3 逐对成立）。**“谁把 101/8 加进 totalHeight”仍未定位**——P0 只写了“需 P1 运行时数据流”，没交代是否已反汇编 `p_totalHeight` 找加法指令 / 101 常量 / 求和循环，本轮从零开始补。
   - 应用链：业务应用方法是 `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`（IMP `0x100030530–0x1000309b8`，`v24@0:8d16`），它在 +0x64 处 `bl setHeight:`（selector 桩实读 = `setHeight:`，桩地址 `0x106622540`），`setHeight:` 再尾调用 `bd_setFrame:`。应用链：`p_fixTopHeaderOfSubTabs` → `synchronizeTopHeaderWithHeight:` → `setHeight:` → `bd_setFrame:` → header.frame。桥接点 `-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]`（IMP `0x1000304c8–0x100030520`，`v16@0:8`）同时做两件事——读 `totalHeight`（B12 反汇编里直接可见 `totalHeight` 调用）并调用 `synchronizeTopHeaderWithHeight:`。totalHeight 读链：T-A 3/3 逐对成立；T-B 3 处 NO 只解释 2 处；T-C 2/3，**没指明是哪一条边未确认**。`setHeight:` 的接收者类未确认（`synchronize` 里接收者由前一条消息取回，P0 没做寄存器级回溯）。宿主/插件分离已做：宿主发起 V2/V4（caller1 = `UIKitCore +7823544`，caller2 = `synchronizeTopHeaderWithHeight:+0xa0`，UIKit 布局驱动），经过我方插件 V1/V3（caller2 = `BHProbeAdsModel +1396`），但 `+1396` 所 hook 的宿主方法名未指明。
   - `bd_setFrame:` 的“实现”是一个 76 字节派发 thunk（`0x100007300–0x10000734c`）：P0 称反汇编确认是 objc_msgSend 转发，含 CGRect 四个分量 NaN→0 的规范化与尾调用另一条 selector，但证据只有 4 行汇编草图，尾调用的 selector 没点名，接收者没确认；CSV 里 B19 的 `class` 列是空的（未解析），报告正文却写分类 `BDAdAutoTrackExposure`（`cls` 槽未解析）——分类名从何而来没交代。**本轮完成前，`bd_setFrame:` 一律写作“末端写 frame 的候选入口，thunk 性质未确认”；即使最后确认它是 thunk，也不因此获得修法审批资格。**
   - H-SWITCH-WRITE：`-[BDNearbyTopFixView refreshUI]`（IMP `0x10002eba0`，`v16@0:8`）是 0→101 那次写入的发起方法；`layoutSubviews` / `p_setupDisplayData` 两处 changed=0。写入仍是 ivar `_switchTopHeight` 直写（076 无 setter），refreshUI 内部具体指令未定位。
   - H1 状态不变：**仍为“未判别、搁置”**。场景匹配链路（`checkAndRequestToFetchSceneMatching` → `fetchSceneMatchingWithCompletionHandler:` → `setNearbySceneMatchingModelArray:`）只证明卡片数据存在并被刷新，未证明 101 被加进 totalHeight。
4. **原工程对照已做，本轮不新增对照需求**：老师原版 Hush 5.19.4 与第三方 BluedEnhancer 2.20.3 均无针对身边页白块 / 109 / totalHeight 的已知处理（见 `same-city-swipe-investigation.md` 与 `github-research-white109-samecity.md`）；GitHub 公开检索亦无任何仓库 hook 过第三方 App 的计算型 header 高度 getter。本轮是离线反汇编，不涉及原版对照的新工作；后续修法必须融进我们自己的插件结构和运行时补丁机制，**REV10 直接照抄致栈溢出闪退是教训**。
5. **宿主二进制已定位（P0 已验，本轮复核后复用）**：脱壳 IPA 在 Altare 沙箱 `/root/blued7503.ipa`（247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`），Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa` 是同一文件（Git LFS 存，2026-12-10 23:30 入库；来源：Arue 提供的脱壳包，2026-10-02）。解出 `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`，版本 7.50.3，arm64 单架构，`LC_ENCRYPTION_INFO_64` cryptid=0，UUID `5011EF41-3065-3A51-9104-C30C54190D58`，`__TEXT` vmaddr `0x100000000`、fileoff 0。偏移口径已确认：`打印地址 − 打印偏移 = 0x100E18000`（24/24 全同），`vmaddr = 0x100000000 + 打印偏移`（即文件偏移）。本轮仍要求先复核二进制身份再动手（见 §1.3），不得假设沙箱里的文件没被换过。
6. **TopFix 四边约束已闭合，不再补采**（GPT 第四轮第二次回复 + 第五轮重申）：TopFix `0x1297d6400` 约束数组共 4 条，全是内层 UITableView `0x11fbb9c00` 的四条边贴 TopFix 四条边，无 constant、无 multiplier、无高度约束；TopFix 的 67pt 不是由这组约束算出来的，内部没有通过这组约束隐藏额外的 109pt。**本轮不重复采 TopFix 约束，不采 TopFix 全部后代约束树，不要求 Arue 再开 FLEX 详情页。**
7. **Arue 约束（2026-12-10 23:11–23:26 亲口确认，第五轮重申）**：插件开着卡片一直被杀成白块，自然无卡片态碰不到（H1 对照记碰不到，不再试、不再等）；他都是直接覆盖安装，嫌换来换去麻烦（本轮是离线任务，**不需要他装包、不需要他重装 REV22**，只闪退回滚时才提）；TopFix 在 FLEX 里他不会开（约束类手工活不再派给他）。

## §1 步骤 0——先修 CSV（M1）+ 复核二进制身份（先修先验，再开工）

1.1 CSV 修正（Minis 在 TanTa 仓库内修正并提交，保留可追溯的提交记录；**不得由本侧直接改文件**——原始报告、CSV、任务书、执行记录和提交历史属于同一交付链，本侧直接改会形成脱离 Minis 原始交付过程的第二版本，后续难以判断哪个文件是正式版本）：
- 按 P0 任务书 §3.1 逐样本重建真实帧位，修正 `results/rev27-p0-address-map.csv` 里 **29 行错误的 `frame_no`**：全部 30 个 Blued/系统行不得再统一填 `f2`、全部 7 个自家行不得再统一填 `f1`；同一地址在一个样本中出现多个帧位的，必须全部注明；只有 6 行碰巧是对的（B01、B02、B07、B16、B19、O07），其余 29 行逐行重填。
- O05/O06 删除“(未打印)”占位符，改成日志里真实的两行 f1：totalHeight 栈 f1 = `0x000000010b0cfa48 BHProbeRev26MInstall + 6936`；p_totalHeight 栈 f1 = `0x000000010b0cf4d8 BHProbeRev26MInstall + 5544`（均取自 `BHOverlay-8aed854e.log` 原文，偏移分别填 6936 / 5544，不得填 0）。
- 顺手修正同源低危 L2：B19 的 `seen_in` 删末尾 `,f2` 残留，B20 的 `seen_in` 删末尾 `,f3` 残留。
- **除上述字段外，其他字段一字不改**：原始地址、image、UUID、偏移、IMP 区间、映射依据、`symbol_or_selector`、`class`、`unmapped_reason` 不得借修正帧号顺手改动。
- 修正提交后重新核对：37 行、13 列、32 个样本全覆盖、Blued 24 / 系统 6 / 自家 7 分类计数；把修正后的 CSV commit 写进 P1 主报告 §0。
1.2 引用规则（修正完成前）：P1 可以提前开展，但引用映射时**只引用原始地址和报告中的样本 ID**，不得把当前错误的 `frame_no` 当作可靠定位依据；`rev27-p0-symbol-map.md` 可作为当前符号化结论的引用来源，但须注明其中调用边的反汇编依据尚未本侧独立复核；`rev27-p0-address-map.csv` 在 M1 修正提交前只能作为临时地址映射表。O05/O06 占位符问题不推翻“32 个样本均覆盖”的结论（本侧已逐样本重建帧位，确认日志中存在对应的两个 f1 地址），但正式 CSV 修正完成前，不得把现有 `frame_no` 当成正确的帧位索引。
1.3 二进制身份复核（P1-A 动手前必做）：核对沙箱 `/root/blued7503.ipa` 的 SHA-256 与 §0.5 给定值一致，解出 `Payload/Blued.app/Blued` 后逐项核对版本 7.50.3、arm64 单架构、cryptid=0、UUID `5011EF41-3065-3A51-9104-C30C54190D58`、SHA-256 `fa5d65e2…`、大小 161,699,808 B；任一项对不上即按 §5 停止并报告，不得用另一份二进制硬查。复核结果写进 P1 主报告 §1。
1.4 不得把宿主二进制推上 TanTa（公开仓库）：只记录 UUID / SHA-256 / 大小 / 偏移映射结果，**绝不上传二进制本身**；也不得把二进制拷出沙箱到本地工作区。

## §2 P1-A 离线静态闭合（七项清单，每项都要反汇编摘录原文，不给证据的结论算不通过）

通用交付要求（七项都适用）：每项交付必须含**反汇编摘录原文**（逐条关键指令 + 指令地址）、**寄存器数据流**（关键寄存器的赋值来源与流向）、**方法编码与 076 表交叉核对结果**（类、selector、编码逐项 grep 核对）；每条结论标明证据来源：**本侧复核 / Minis 静态分析 / 运行时日志 / 尚未确认**，不得混写。只给结论文字、不给关键指令和数据流的项，验收时按不通过处理。所有反汇编摘录存进 `results/rev27-p1-disasm/`（按方法分文件，文件名含 selector 与 IMP 地址），主报告里引用摘录的文件名与行号，不得只贴结论。

2.1 **① 反汇编 `p_totalHeight`，定位 101/8 的生产位置（P1 第一优先级）**
- 目标：`-[BDNearbyTopFixView p_totalHeight]`，IMP `0x10003013c`，编码 `d16@0:8`。
- 必须分析：IMP 的完整方法体；所有返回路径和条件分支；读取的 ivar、属性、getter、外部方法返回值；101 是否作为常量、变量或其他方法返回值进入计算；8 是否作为独立常量、间距、padding，或多个输入的差值进入计算；totalHeight 是否通过多个分支、缓存值或其他方法间接形成；是否存在编译器常量折叠、内联或算术重排，导致源代码层面的“加法”不表现为简单 add 指令。
- 交付不能只写“找到/没找到 add 指令”：必须给出逐条关键指令、寄存器数据流、分支路径和最终返回值的对应关系，画出输入—计算—返回数据流图（文字版即可，但每个输入必须有指令地址对应）。
- 三种可能结果，各自写清下一步（三种都可能，都要写，不得只写其中一种）：
  (a) 找到明确的 101/8 来源：给出常量/输入的指令地址与数据流，进入运行时数据流确认（留给 P1-B 裁决）；
  (b) 没找到字面量 109，但找到多个输入组合：逐个追踪每个输入及其运行时值，说明 101 和 8 是否进入同一条 totalHeight 数据流；
  (c) 方法体中没有足够证据说明 109 的来源：沿实际调用的方法、getter、缓存和外部输入继续追到真实上游，**不得直接宣布 109 是布局间距**。
- 顺序确认：离线反汇编是低成本且不可跳过的第一步，不得跳过只做运行时；当前 IMP 已经定位，若不先分析方法体、直接再装探针，容易重复采集同样的 getter 值，却仍然不知道应该观察哪条输入链。

2.2 **② 确认 `setHeight:` 的接收者类（优先级低于 2.1）**
- 目标：`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`（IMP `0x100030530–0x1000309b8`，`v24@0:8d16`）内 +0x64 处 `bl setHeight:` 的消息接收者。
- 必须做：从消息发送点开始，给出调用点前后的寄存器状态；回溯接收者寄存器的赋值来源；确认接收者的静态类型、运行时类或两者；如果接收者是属性返回对象，继续追到对应 getter。
- **不得根据 selector 名猜测接收者是 UIView、HeaderView 或某个私有类**；猜的不算。
- 如果离线寄存器回溯仍不能确认，才安排一次针对该消息发送点的运行时只读记录（留给 P1-B 裁决，本轮不预装探针）。

2.3 **③ 点名 T-C 未确认的那条边（必须点名，未必需要新采集）**
- T-C 读链三条边（三选一，Minis 必须在报告中明确指出是哪一条）：`setADAlreadDismiss:` → `p_refreshUIIfNeed`；`p_refreshUIIfNeed` → `subViewRefreshHeaderController:isFirstLoadData:`；`subViewRefreshHeaderController:isFirstLoadData:` → `p_fixTopHeaderOfSubTabs`。
- 如果静态反汇编已经能回答，就只需补报告证据，不需要新探针；回答不了的，写明缺哪条静态证据、留给 P1-B。

2.4 **④ 逐条解释 P-B/T-B 的 3 处 NO（每条边必须有自己的依据）**
- P-B 的三个 NO 与 T-B 的三个 NO，各自逐条列出：起点 selector、终点 selector、是否存在直接 `bl`、若没有直接 `bl` 是否经过 block、回调、函数指针或间接跳转、对应的静态指令或运行时栈证据。
- **不能再使用“可能是 block”作为三处 NO 的统一解释**；不能把第 3 处遗漏继续留在“block/回调”这一类笼统说明里；每条 NO 都要单独成行、有自己的依据。

2.5 **⑤ 查明 `BHProbeAdsModel +1396` 所 hook 的宿主方法名（P1 需要确认，P2 才可能用到）**
- 必须确认：插件 hook 的宿主类和 selector；hook 的方法编码（与 076 表交叉核对）；`BHProbeAdsModel +1396` 在这条调用链中的位置；它是否改变了 `synchronizeTopHeaderWithHeight:` 的参数、接收者或调用时序。
- 这项不是 109 生产来源的首要问题，可在 P1 静态调查中顺手完成；若需要运行时才可确认，则放入后续定点探针（留给 P1-B 裁决）。

2.6 **⑥ 完整反汇编 `bd_setFrame:`（补齐技术定性，非 109 来源主阻塞，不得抢占 2.1 的优先级）**
- 目标范围：`0x100007300–0x10000734c`（76 字节派发实现）。
- 至少交付：完整方法范围及全部指令（逐条列出，不得只给 4 行草图）；尾调用的 selector（必须点名）；尾调用接收者来源；CGRect 四个分量规范化（NaN→0）的完整逻辑；是否经过 objc_msgSend、直接调用或其他派发机制；该方法是否在宿主方法表中有独立归属，或属于运行时扩展实现（`bd_setFrame` 在 076 表内 0 行，这一事实要写进报告并解释）。
- 完成前统一写作“`bd_setFrame:` 末端写 frame 的候选入口，thunk 性质未确认”；即使最后确认它是 thunk，**也不因此获得修法审批资格**。

2.7 **⑦ 反汇编 `refreshUI`，定位 `_switchTopHeight` 的直写指令（可与 2.1 并行做，同一轮离线完成）**
- 目标：`-[BDNearbyTopFixView refreshUI]`，IMP `0x10002eba0`，编码 `v16@0:8`。
- 必须确认：`_switchTopHeight` 的 ivar offset；写入指令地址和具体指令（`str` 指令原文）；写入前的值来源；写入的 101 是常量还是计算结果；refreshUI 的调用条件；为什么启动后第一次调用从 0 变为 101、后续调用保持 101。
- **写明界限**：switchTopHeight 的 0→101 写入是辅助证据，不等于它就是 totalHeight 中 109 的来源；**不能因为两者都出现 101，就把它们合并成同一条数据流**。

2.8 `objc_meta` 交叉确认（只作确认，不作反查）：本轮涉及的每个 selector（`p_totalHeight`、`refresh_ad_midway_UI`、`p_reloadCallModuleDisplay`、`p_fixTopHeaderOfSubTabs`、`synchronizeTopHeaderWithHeight:`、`setHeight:`、`refreshUI`、2.5 查明的 hook 方法、2.6 的尾调用 selector）都要到 TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（076 方法表）核对该 selector 是否在对应类上存在、类型编码是否一致。**该表只有 selector 名与类型编码、没有 IMP 地址、没有文件偏移，不能用它把偏移反查成 selector**——这一点写进主报告，凡是只凭该表“找到”selector 的结论一律无效。

## §3 P1-B 说明（只有静态证据不足时才做定点运行时补证，本轮不预装探针）

3.1 P1-B 的触发条件（出现任一才考虑，出现多项也只补触发的那几项）：(a) `p_totalHeight` 的输入依赖运行时状态，静态分析不能确认实际取值；(b) 101/8 经缓存、属性或回调间接传入，静态路径无法确定实际来源；(c) `setHeight:` 接收者无法从寄存器回溯确认；(d) 需要证明特定宿主方法确实在真机运行时调用了目标业务方法。
3.2 P1-B 是否需要、采什么，由 P1-A 交付后另行裁决（父侧 + GPT）：**本轮任务书不预装探针、不编包、不装机、不要求 Arue 做任何真机操作**。P1-B 不得为了“采得更全”重新安装一组大而全探针；若 P1-B 确实需要新探针，届时另写任务书，按以下约束：默认覆盖安装新包，不安排每轮测完重装 REV22（只在闪退回滚时讨论回滚）；探针自动采集目标对象、参数、输入值和调用链；不把 FLEX 手工点击作为默认交付方式；不改变高度、不修改返回值、不修改页面状态；不重新采集已闭合的 TopFix 四边约束。
3.3 第四轮 P4/P6 的其他要求**不是 P1-A 必须**，不得并入本轮：A/B/C 同一对象时间序列（只有 P1-A 找到依赖状态分支，P1-B 才采对应状态，不得为补齐快照强行重做全部状态）；tab[1] 试键清单（CITY-GATE 已有门控证据，字符串身份问题留给最终页面隔离边界确认）；CG-1c 生命周期记录（只有后续修法依赖页面生命周期时才补充）。

## §4 步骤 4——交付（结果文件立即推 GitHub，不等审查）

4.1 主报告 `results/rev27-p1-static-dataflow.md`，必须包含：§0 修正后的 CSV commit 与二进制身份复核结果；§1 `p_totalHeight` 完整反汇编与输入—计算—返回数据流图；§2 101、8、109 的来源判断，明确区分**已证实 / 已排除 / 未知**三类（每类都要有指令或数据流证据，不得只写“可能”）；§3 `setHeight:` 接收者回溯结果；§4 P-B/T-B 三处 NO 的逐条解释；§5 T-C 未确认边的具体位置；§6 `BHProbeAdsModel +1396` 对应宿主 hook 方法名；§7 `bd_setFrame:` 完整反汇编与 thunk 定性；§8 refreshUI 中 `_switchTopHeight` 的写入指令及输入来源；§9 所有涉及的方法编码与 076 表交叉核对结果；§10 每条结论的证据来源标注（本侧复核 / Minis 静态分析 / 运行时日志 / 尚未确认）；§11 P1-B 是否需要的判断（逐项对 §3.1 的四条触发条件写“触发 / 未触发 + 理由”，未触发的写“本轮不做 P1-B”）；§12 下一步建议。
4.2 反汇编摘录附件 `results/rev27-p1-disasm/`：按方法分文件，文件名含 selector 与 IMP 地址（例如 `p_totalHeight-0x10003013c.txt`）；每个文件含完整方法范围、逐条指令原文（含指令地址）、关键寄存器数据流注释；主报告引用摘录时写文件名与行号。
4.3 主报告与附件的数字必须自洽：引用的每个 IMP 地址、指令地址、偏移都必须与 §0 / §2 原文逐字一致，不得转抄错；101/8/109 的来源判断不得把“数值巧合”（例如某 constant 恰好等于 109）写成已定位的来源。
4.4 执行完结果文件立即推 GitHub（主报告 + `rev27-p1-disasm/` 全部附件），不等 GPT 审过才推。结果文件必须写明 TanTa 推送 commit、二进制 UUID / SHA-256 / 大小、CSV 修正 commit。
4.5 `builds/` 本轮不动：不编译、不产包、不覆盖三件套。

## §5 停止条件（出现任一情况立即停止，不得自行改写任务范围）

(1) 沙箱里找不到 Blued 7.50.3 宿主 Mach-O，或 IPA SHA 与 §0.5 对不上；(2) 解出的二进制版本不是 7.50.3；(3) 不是 arm64 单架构；(4) cryptid != 0（仍加密）；(5) `p_totalHeight` 的 IMP `0x10003013c` 在二进制里找不到对应的方法实现（地址落在方法范围之外）；(6) 反汇编工具在沙箱内不可用且无替代方案（先试 `llvm-objdump` / `otool` / `Hopper` / `Ghidra` / `radare2` 中已有的，再报阻塞，不得直接跳过反汇编只写结论）；(7) CSV 修正所依据的日志原文在 TanTa / 本地找不着（O05/O06 的两行 f1 地址无出处可核）。停止后只报告已取得的证据和具体阻塞项，不得猜一个来源交差，不得把“附近的方法”写进数据流结论。

## §6 禁止事项

1. 不编新探针、不改任何探针源码、不编译、不产包、不真机测试、不碰 Arue 的手机、不要求 Arue 装包或重装 REV22。
2. 不修改任何高度或布局值；不修改 `p_totalHeight` 或 `synchronizeTopHeaderWithHeight:` 的返回值、参数或调用时序；不在 `bd_setFrame:` 上加减高度；不减 109，不将 277 改为 168，不直接把 totalHeight getter 返回值改成 168。
3. 不重新采集 TopFix 四边约束，不采 TopFix 全部后代约束树。
4. 不要求 Arue 手工打开 FLEX 查约束；不把 FLEX 手工点击作为默认交付方式。
5. 不要求每轮测完重装 REV22（只在闪退回滚时讨论回滚）。
6. 不把 H1 无卡片态对照重新列为待办（H1 仍为“未判别、搁置”，无卡片态碰不到，不再试）。
7. 不把 selector 身份确认写成 109 已定位；不把数值巧合写成已定位的 109 来源；不把“109 在计算关系里成立”写成“已定位到代码”。
8. 不得凭 `objc_meta` 表反查偏移或反查 IMP（该表无 IMP 地址、无文件偏移，见 §2.8）。
9. 不得把未确认的调用边写成已确认；不得把“可能是 block”作为未闭合调用边的统一解释；不得把 `bd_setFrame:` 的 thunk 定性当成已证事实。
10. 不碰 `instructions.md`、`HANDOFF.md`、`results/rev27-p1-*`、`results/rev27-p0-address-map.csv`（CSV 修正除外，见 §1.1）以外的 TanTa 路径；不碰 `builds/`；不碰 `plan.md`。
11. 不把宿主二进制本身推上 TanTa（公开仓库）；不把二进制拷出沙箱；结果文件里只写 UUID / SHA-256 / 大小 / 指令摘录，不得贴二进制内容。
12. 不提修法方案，不写“可以减 109”“修法落点”之类的结论；本任务不授权修法。

## §7 完成标准

只有同时满足以下条件才算 P1-A 完成：(1) CSV 修正已提交（29 行 `frame_no` 全改、O05/O06 已换成真实 f1 地址、L2 残留已删、其他字段未动、37 行 / 13 列 / 32 个样本 / 24/6/7 复核通过）；(2) 二进制身份复核全过且 UUID / SHA-256 / 大小已记录；(3) `p_totalHeight` 完整反汇编已交付（含全部返回路径与分支、逐条关键指令、寄存器数据流、输入—计算—返回数据流图）；(4) 101/8/109 的来源判断已按“已证实 / 已排除 / 未知”三类写清（三种可能结果的下一步都已写）；(5) `setHeight:` 接收者回溯已完成或已写明离线回溯确认不了、留给 P1-B 的理由；(6) T-C 未确认边已点名是哪一对；(7) P-B/T-B 的 3 处 NO 已逐条解释，每条有自己的依据；(8) `BHProbeAdsModel +1396` 的宿主 hook 方法名已查明（或已写明需运行时确认、留给 P1-B）；(9) `bd_setFrame:` 完整反汇编已交付（全部指令、尾调用 selector 已点名、接收者来源已交代、thunk 定性已按证据写）；(10) refreshUI 的 `_switchTopHeight` 直写指令已定位（ivar offset、写入指令地址与原文、值来源、101 是常量还是计算结果、调用条件、0→101 再保持 101 的原因）；(11) 所有涉及的方法编码已与 076 表交叉核对；(12) 每条结论的证据来源已标注；(13) P1-B 是否需要的判断已逐项写清；(14) 结果文件已推 GitHub 并写明推送 commit；(15) 零修法代码、零新探针、零真机测试。
本任务不授权修法，不授权编新探针，不授权生成最终产品版。

## §8 下一步

P1-A 结果交父侧审查 + GPT 第六轮裁决。父侧根据数据流结论决定 P1-B（定点运行时补证）是否需要、采什么，还是可以直接进入 P2（H-APPLY 应用路径）/ P3（H-SWITCH-WRITE 写入点）与修法审批。不得自行进入 P1-B、P2、P3 或修法实现轮。

## §9 铁律

- 只读离线：不改源码、不编译、不产包、不真机、不猜来源、不猜接收者。
- 反汇编只认三样东西：完整方法体逐条指令、寄存器数据流、076 表交叉核对；三样缺一的结论，一律按“尚未确认”写。
- 原始地址永不丢：主报告与附件里引用的每个地址、偏移、IMP 都保留原始值，不得只留下推测出的结论。
- 证据等级分开写：selector 身份已确认 ≠ 调用边已确认 ≠ 109 已定位；三种状态不得混写。
- 目标高度只写 168pt（277−109）；A 态与 B 态的实测数值不许写成目标高度。
