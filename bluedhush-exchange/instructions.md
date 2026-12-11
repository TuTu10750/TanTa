# 任务书：REV27-P1-B 定点只读补证（REV27-P1-B-REV1）

Tag: `REV27-P1-B-TARGETED-RUNTIME-CLOSURE`
task_revision: `REV27-P1-B-REV1`
宿主：Blued 7.50.3（脱壳 Mach-O，见 §0.5 / §1）
基线：Ai-TuTu `projects/bluedhush/` **origin/main 实际 HEAD**——先读实际 HEAD 再写基线，见 §2.1；基线不符就停（R26M1 的 M1 教训：任务书写了 stale 基线 `7e111ecf` 却用 `1d031a9` 构建，字面违反停机指令）
新 build tag：`074R27P1B`
归档：主报告 `bluedhush-exchange/results/rev27-p1b-runtime-dataflow.md` + 反汇编摘录附件 `bluedhush-exchange/results/rev27-p1b-disasm/`；结果文件执行完立即推 GitHub，不等 GPT 审过才推；探针包若编出，三件套归档 `bluedhush-exchange/builds/`（覆盖式命名 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号）
任务性质：定点只读运行时补证（GPT 第六轮有条件批准，按本裁决收窄）；产物性质：同刻运行时数据 + 静态补证摘录；是否允许修法：禁止；是否允许改宿主或插件行为：禁止

## §0 证据锚点（只读对照，不靠猜）

1. **GPT 第六轮裁决**（`gpt-debate-rev27-p1-verdict.md`，会话 https://chatgpt.com/c/6b1ad23a-0228-83ec-9bfe-7cc609cede90 ，2026-12-11 02:42）：**REV27-P1 阶段性通过；P1-B 有条件批准（按本裁决收窄）；减 109 修法不批准。** P1-B 只做定点只读补证，目标收敛为四项：(1) 确认 `p_totalHeight` 的运行时输入构成，尤其是 `bd_statusBar_H` 的实际取值与 50.0 项；(2) 确认 109 是否始终由相同输入构成，还是存在其他分支、其他对象状态；(3) 补齐 P-B / T-B 中仍需要运行时确认的 block / 回调边；(4) 对 8 的历史口径差进行同刻确认，不再把它作为独立的代码常量来源调查。**新探针不是默认前置**：先确定现有只读日志是否能提供同刻数据；确有缺项时，再做最小只读探针。探针只能采集，不得改变返回值、调用顺序或布局行为。
2. **P1 已验**（`rev27-p1-verification-summary.md`，2026-12-11 02:15–02:30）：**可交付，0 致命 / 4 中危 / 8 低危。** 核心结论 109 归因改写成立：`p_totalHeight = p_topHeight + p_footerHeight + bd_statusBar_H(59) + 50.0`，277 = 101+67+59+50，109 = 状态栏 59 + 50；REV24 的“109 = 卡片行 101 + 8”不成立（101 是 `+[BDNearbySceneMatchingTableViewCell cellHeight]` 的常量返回值，8 是口径差）。证据等级：公式骨架已证实（`p_totalHeight` 84 字节只含 3 条 `fadd`，唯一浮点立即数 50.0，方法体内无 109/101/8 常量），算术闭合已证实（101+67+59+50=277；59+50=109），运行时佐证强（R26M1 稳态 C 10/10 行 ret=total=277、top=101、footer=67；REV24 A/B 态 total=176 与 top=0 时公式吻合）；**59.0 的代码来源尚未直接证实**（10 个摘录里没有 `bd_statusBar_H` 的反汇编，44.0 分支条件未说明），不得把“109 = statusBar(59)+50”整体标为“已证实”，只能写“算术强制 + 运行时佐证，59.0 缺直接反汇编”。
3. **M2 修正读法（GPT 第六轮接受）**：`_switchTopHeight = p_topHeight()`（101）、`_totalHeight = p_totalHeight()`（277）。证据：`totalHeight` getter 与 refreshUI 第一次写共用槽 `#0x57c`，运行时 totalHeight=277 与 switchTopHeight=101 不同值，P1 报告把 `#0x57c` 归属 `_switchTopHeight` 不成立。第一次 0→101 与后续保持 101，是 `_switchTopHeight` 被写入 `p_topHeight()` 结果的自然表现；P1 报告“第一次 refreshUI 时 `p_totalHeight()` 返回 101”的解释已撤销。**本轮不再调查“refreshUI 第一次写 101 的原因”**，不追踪任何以 `#0x57c` 属于 `_switchTopHeight` 为前提的量，不重复采证已闭合的槽位归属。但不得把 refreshUI 的写入行为扩大解释成所有调用时机、所有对象状态下都必然保持 101——本轮接受的是当前已分析方法和样本中的归属及赋值关系。
4. **四项中危的本轮处理**：M1 CSV 第二轮修正未完成——8 行仍错（B11、B14、B21、S01、S04、S05、S06、O07），见 §1；M2 已按 §0.3 修正读法，不再追查；M3 §4/§5 降级为“已点名、未证实”——本轮 C 项只补运行时调用证据，不为闭合旁支无限扩大 P1-B；M4 P1 报告 §12.2 写“修法落点”违反任务书 §6.12，记录在案——**本任务书 §6 重申 §6.12，“供父侧参考”不是越过边界的理由**。
5. **H1 状态：仍为“未判别、搁置”**（GPT 第六轮）。允许补充描述为“静态证据倾向于 109 与卡片行 101 无关，待 P1-B 同刻数据终判”。不得直接记为“H1 死亡”：静态公式显示 `p_topHeight` 是 101 的输入项，109 的算术组成指向 `bd_statusBar_H + 50`，这强烈削弱了旧假设，但还不能证明卡片数据、刷新状态与 109 在所有运行场景中完全没有间接关系。P1-B 若证明 109 与卡片行 101 无直接或间接数据依赖，才可以将 H1 判为死亡；不得因为算术相等或不等就提前终判。
6. **原工程对照：本轮无新增原工程对照需求。** P1 已是静态闭合，P1-B 是运行时补证，不涉及原版对照的新工作；对照库存 `future-features-comparison.md`（悄悄看、定位、视奸、液态玻璃全应用）与本轮无关。老师原版 Hush 5.19.4 与第三方 BluedEnhancer 2.20.3 均无针对身边页白块 / 109 / totalHeight 的已知处理（见 `same-city-swipe-investigation.md` 与 `github-research-white109-samecity.md`）；后续修法必须融进我们自己的插件结构和运行时补丁机制，**REV10 直接照抄致栈溢出闪退是教训**。
7. **宿主二进制已定位（P0/P1 已验，本轮复核后复用）**：脱壳 IPA 在 Altare 沙箱 `/root/blued7503.ipa`（247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`），Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa` 是同一文件（Git LFS 存；来源：Arue 提供的脱壳包，2026-10-02）。解出 `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`，版本 7.50.3，arm64 单架构，`LC_ENCRYPTION_INFO_64` cryptid=0，UUID `5011EF41-3065-3A51-9104-C30C54190D58`，`__TEXT` vmaddr `0x100000000`、fileoff 0。本轮仍要求先复核二进制身份再动手（见 §2.1），不得假设沙箱里的文件没被换过。
8. **已闭合、不再补采的项**：TopFix 四边约束已闭合（4 条内层表贴边约束，无 constant、无 multiplier、无高度约束）；`setHeight:` 接收者已静态证实为 `self.emptyHeader`（`BDNearbyHeaderView`，寄存器流已验，GPT 第五轮触发条件 (c) 未触发）；P-A、P-C、T-A 主链已闭合，不重采；A/B/C 同一对象时间序列只在“区分 109 来源分支必要”时采，不为覆盖形式扩展采集；tab[1] 试键清单与 CG-1c 生命周期记录后置到修法安全门控审查，本轮不做；FLEX 手工点击与本轮数据流问题无关，不采。
9. **Arue 约束（2026-12-10 23:11–23:26 亲口确认，历轮重申）**：插件开着卡片一直被杀成白块，自然无卡片态碰不到（H1 对照记碰不到，不再试、不再等）；他都是直接覆盖安装，嫌换来换去麻烦（本轮探针包若编出，默认覆盖安装，**测完不要求他重装 REV22**，只闪退回滚时才提）；TopFix 在 FLEX 里他不会开（约束类手工活不再派给他）。每轮交付必须附一份详细步骤清单（大白话、点名具体 UI 元素），让他知道自己要做什么。

## §1 步骤 0——先修 CSV 第二轮（M1），再开工

1.1 CSV 第二轮修正（Minis 在 TanTa 仓库内修正并提交，保留可追溯的提交记录；**不得由本侧直接改文件**——原始报告、CSV、任务书、执行记录和提交历史属于同一交付链，本侧直接改会形成脱离 Minis 原始交付过程的第二版本，后续难以判断哪个文件是正式版本）：
- 只改验收指出的 **8 行 `frame_no`**，以 P0 任务书 §3.1（权威帧位表）为准：B11 补 T-C f4（现值 f5，漏 T-C f4）；B14 补 H-APPLY 栈行 f6（现值 f3，漏 f6）；B21 改 f4（现值 f3）；S01 改 f3（现值 f2）；S04 改 f3（现值 f2）；S05 改 f4（现值 f2）；S06 改 f5（现值 f2）；O07 改 f4（现值 f1）。
- **其余字段一字不改**：原始地址、image、UUID、偏移、IMP 区间、映射依据、`symbol_or_selector`、`class`、`unmapped_reason`、`seen_in`（O07 除外，见下）不得借修正帧号顺手改动。
- 检查 `frame_no` 与 `seen_in` 的一致性，特别是 O07：O07 的 `seen_in` 自写 `H-APPLY-stack-f4`，与现值 `frame_no` f1 自相矛盾——改 `frame_no` 为 f4 后须复核 `seen_in` 与之自洽，不得留下一处写 f4、另一处写 f1。
- 不再使用“29 行重填 / 6 行碰巧对”的口径（P1 验收已证实该口径本身错误：原始 frame_no 错 23 行 / 对 14 行）；报告里写修正的真实行数与逐行对照表，不得再写与逐行核对不符的总数宣称。
- 修正提交后重新核对：37 行、13 列、32 个样本全覆盖、Blued 24 / 系统 6 / 自家 7 分类计数；把修正后的 CSV commit、blob SHA、修正前后差异写进 P1-B 主报告 §0。
1.2 引用规则（修正完成前）：P1-B 可以先行，但引用映射时**只引用原始调用栈地址、样本 ID、对象 ID**，不引用错误的 `frame_no`；不以旧 CSV 的行号或 frame 编号作为证据定位；新 CSV 通过验收后，再更新正式交叉引用。M1 影响的是 CSV 对具体栈帧的索引能力——不影响已经独立重算的算术和方法体反汇编结论，但影响依赖该 CSV 进行逐帧追溯的证据链。

## §2 步骤 1——先审计现有只读日志，再决定要不要新探针（探针不是默认前置）

2.1 前置复核（动手前必做）：核对沙箱 `/root/blued7503.ipa` 的 SHA-256 与 §0.7 给定值一致，解出 `Payload/Blued.app/Blued` 后逐项核对版本 7.50.3、arm64 单架构、cryptid=0、UUID `5011EF41-3065-3A51-9104-C30C54190D58`、SHA-256 `fa5d65e2…`、大小 161,699,808 B；任一项对不上即按 §7 停止并报告，不得用另一份二进制硬查。读 Ai-TuTu `projects/bluedhush/` **origin/main 实际 HEAD**，把实际 HEAD commit 写进任务执行记录与主报告，作为本轮代码基线；基线与实际 HEAD 不符即停（见卷首）。不得把宿主二进制推上 TanTa（公开仓库）：只记录 UUID / SHA-256 / 大小 / 偏移映射结果，绝不上传二进制本身；也不得把二进制拷出沙箱到本地工作区。
2.2 审计对象：R26M1 只读日志（`BHOverlay-8aed854e.log`，6,111 行，2026-12-10 23:02:15–23:04:43 CST）与 REV24 日志（`BHOverlay-5e024f82.log`），以及 P0 符号化后的栈帧映射（`results/rev27-p0-address-map.csv` 修正版 + `results/rev27-p0-symbol-map.md`）。
2.3 审计要回答（逐项写进主报告 §1，缺哪项写哪项，不得笼统写“旧日志不够”）：
- R26M1 的 H-PROD 行（p_totalHeight 10 行 C 态、totalHeight 21 行、p_topHeight 11 行、switchTopHeight 346 行）是否记录了**同一对象**（TopFix 对象地址）与**同一调用周期**（同一次 p_totalHeight 调用内的输入读取）？预期：没有——H-PROD 行只记返回值与状态，没有 TopFix 对象地址，没有把 p_topHeight / p_footerHeight / bd_statusBar_H 的返回值与某一次 p_totalHeight 调用成组绑定。
- `bd_statusBar_H` 是否在任何一轮旧日志里被采样过？预期：没有——R26M1 的 H-PROD 7 个 getter 里没有 `bd_statusBar_H`；p_footerHeight / atTheMomentTop / atTheMomentLeft 三个 hook 本轮运行时调用 0 次。
- A 态 / B 态（启动过渡）的同刻输入是否采到？预期：没有——R26M1 首条 H-PROD 采样已是 C 态，A/B 态 0 行；REV24 有 A 态 2 行、B 态 2 行，但同样没有 bd_statusBar_H 与对象成组。
- P-B / T-B 未确认边（见 §4）是否有运行时调用证据？预期：没有——旧日志的调用栈当时是裸地址，P0 符号化后可回查，但回查只能说明地址对应哪个 selector，不能证明 block / 回调边在运行时真的走通。
2.4 审计结论决定下一步：**只有审计确认的缺项才造探针**；审计若证明某项旧日志已能提供同刻数据，该项不得再造探针重采。审计结论与缺项清单写进主报告 §1，作为步骤 2 的授权依据。

## §3 步骤 2——最小只读探针（仅在步骤 1 确认缺项后；只采不修）

3.1 探针范围（只 hook 以下方法，超出即越界）：
- `-[BDNearbyTopFixView p_totalHeight]`、`-[BDNearbyTopFixView p_topHeight]`、`-[BDNearbyTopFixView p_footerHeight]`、`+[BDUIDefine bd_statusBar_H]`：入口 + 返回双点记录。每条记录必须含：TopFix 对象地址（self）、调用时刻、返回值；**同一调用周期内成组记录**——一次 `p_totalHeight` 调用的输入读取（p_topHeight、p_footerHeight、bd_statusBar_H 的返回值）必须与该次调用的返回值绑定在同一组里，禁止把不同对象、不同时间点的数据拼成一条公式。
- `-[BDNearbyTopFixView refreshUI]` 的 `_switchTopHeight` 写入行：只确认写值 = `p_topHeight()` 的返回值（与 §0.3 修正读法一致），记录写前写后值与调用时刻；**不追查“第一次写 101 的原因”**（已静态闭合），不以 `#0x57c` 属于 `_switchTopHeight` 为前提做任何追踪。
- P-B / T-B 未确认边（只补这 6 条边，每条边分别记录调用前后栈、对象身份和对应方法；已确认的直接 `bl` 边不重采）：
  - P-B：`addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:`（静态称经 `p_refreshUIWithFetchingCallChatUsers:` → `fetchCallChatUsers` 中转，需运行时证实）；`fetchDataWithPage:…` → `addFirstPageData:`（静态称完成 block 回调触发，需运行时证实）。
  - T-B：`fetchSceneMatchingWithCompletionHandler:` → `checkAndRequestToFetchSceneMatching`（静态称完成 block 回调，需运行时证实）；`requestDidSucceedWithRequest:` → `fetchSceneMatchingWithCompletionHandler:`（静态称网络框架回调派发，需运行时证实）；`checkAndRequestToFetchSceneMatching` → `p_fixTopHeaderOfSubTabs`（静态称经 `p_refreshUIWithFetchingCallChatUsers:` 中转，需运行时证实；该边同时是 T-C 的未确认边，两条链共用同一条运行时证据，不得重复记成两条）。
  - T-C：`subViewRefreshHeaderController:isFirstLoadData:` → `p_fixTopHeaderOfSubTabs`（静态称经 `p_refreshUIWithFetchingCallChatUsers:` 中转，需运行时证实；与上一条同属一条边）。
  - 对已解释为 block / 回调的边，必须给出实际运行时调用证据，不能只重复 P1 报告里的机制说明。P-A、P-C、T-A 主链已闭合，不重采。
3.2 探针铁律（沿用历轮探针铁律，违反即验收不通过）：新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一方法只装一套 hook；探针只采集，**不改返回值、不改调用顺序、不改布局行为、不改任何宿主或插件方法行为**；不得把探针改成修法（Minis 不得私自把任务书里的探针改成修法）；`BHLog` 格式 / 参数不匹配即致命；采样读输入数组，绝不把返回值当样本；不得在 UIKit cell 构建 / 更新路径内同步跑扫表，不得用 `visibleCells`；`heightForRow` 探针代码不得调用 `cellForRowAtIndexPath:`、`visibleCells` 或 cell 构建路径。
3.3 构建与交付：代码在 Ai-TuTu `projects/bluedhush/`（基线见卷首实际 HEAD）；Minis 在 Altare 沙箱编译（`-j1` / `-j2`，按 cgroup 真配额防 OOM，clang 18.1.3）；聊天闪修法 CHAT-FIX-A1..A5 不动，冻结文件（`BHChatLiveFix.m`、`BHFlex.m`、`BHRemove*.m`、`BHSettings*`）不动；三件套归档 TanTa `bluedhush-exchange/builds/`（覆盖式命名，不带版本号），本地存档保留带版本号的原文件；构建清单写明 dylib 内新 build tag `074R27P1B` 出现次数、旧 tag 出现 0 次、dylib 内 `109` 字面量出现 0 次（探针不得写死 109）；交付 Arue 时附详细步骤清单（大白话、点名具体 UI 元素：进身边页、等 3 秒、下拉刷新 2 次、进同城再回身边、左滑 3 次、身边 dump、导完整日志），**测完不要求他重装 REV22**（只闪退回滚时才提）。
3.4 探针不是默认前置的重申：若步骤 1 审计证明全部缺项都不存在（即旧日志已能提供同刻数据），**本步骤整体跳过**，不编包、不装机，直接进入 §4/§5 的静态与口径确认；跳过决定与审计依据写进主报告 §1。

## §4 步骤 3——`bd_statusBar_H` 静态补证（离线做，可与探针并行；优先级高于一般旁支）

4.1 目标：`+[BDUIDefine bd_statusBar_H]`（IMP `0x101b12a04`，编码 `d16@0:8`）与 `+[BDCoreUtil bd_statusBar_H]`（编码同为 `d16@0:8`，IMP 另查）。两者编码相同**不代表它们是同一实现或同一业务用途**，不得仅凭同名 selector 或相同编码推断调用者、业务归属和影响范围相同。
4.2 必须交付（每项都要反汇编摘录原文，只给结论文字、不给关键指令和数据流的项，验收时按不通过处理）：
- 两个类各自的完整方法范围、逐条指令原文（含指令地址）、59.0 与 44.0 两个分支的条件判断、控制流、返回路径；
- 两个类各自的实际 IMP、实现地址和方法体身份（是否同一实现、是否共享实现体）；
- 44.0 分支的触发条件（什么条件下走 44.0、什么条件下走 59.0），以及 `p_totalHeight` 实际调用的是哪一个类的 `bd_statusBar_H`（桩地址与 selref 实读）；
- `p_footerHeight` 稳态分支分析（P1 低危 L2 遗留：基值 + 13.0 路径与 +44.0/+40.0/+46.0 条件加法，稳态走哪条分支）；
- ivar 表原文：`_switchTopHeight` / `_totalHeight` 的 offset 与槽位对应（P1 验收遗留：确认 `#0x57c` = `_totalHeight`、`#0x580` = `_switchTopHeight` 的表内依据）。
4.3 若取不到完整摘录：明确标记“静态分支未闭合”，不得用运行时 59.0 替代方法级静态证明；最终报告必须保留“运行时实际取值已确认、完整静态分支未闭合”的限定，**不得把“当前样本中始终为 59”写成“该方法恒为 59”**。
4.4 摘录存进 `results/rev27-p1b-disasm/`（按方法分文件，文件名含 selector、类名与 IMP 地址），主报告引用摘录的文件名与行号。`objc_meta` 表只作交叉确认（selector 存在与编码），该表无 IMP 地址、无文件偏移，不得用它反查偏移或反查 IMP。

## §5 步骤 4——8 的同刻口径确认（与步骤 2 同一批数据，不得另起大采样）

5.1 在同一对象、同一调用周期采集 total、top、footer、statusBar（与 §3.1 同一组记录，不得另采一批数据再拼）：
- 验证 `total − (top + footer + 50) = 实际 statusBar`（预期 59.0）；
- 验证 `total − (top + footer + switchTop) = 8`（旧口径：switchTop=101；预期 8.0）与 `total − (top + footer + statusBar + 50) = 0`（新口径；预期 0.0）；
- 验证 `109 − 101 = 8`（statusBar+50=109 与 switchTop=101 之差）。
5.2 **注意（GPT 第六轮 Q3-B 原文笔误纠正）**：GPT 原文写法“total−(top+footer+50) 与 total−(top+footer+109) 的差值是否为 8”按算术得 59，不是 8——`total−(top+footer+50)=59`，`total−(top+footer+109)=0`，两者相减是 59。**本任务书按 §5.1 的修正口径执行**，不得照抄 GPT 原文的错误算式交差；修正依据（277−269=8、109−101=8）写进主报告 §5。
5.3 报告中明确：8 是两种口径的差值，不是已定位的代码常量；8 的算术关系可以确认，但不等于确认所有历史调用场景都使用同一组输入。

## §6 禁止事项

1. **§6.12 重申（M4 教训，逐条写死）**：只允许报告观测事实、公式和证据缺口；**禁止提出、比较、推荐具体修法落点**；禁止把“供父侧参考”作为越过任务边界的理由；修法审批必须由父侧单独裁决。P1 报告 §12.2 写“修法落点（供父侧参考，本轮不实现）”已记录为违规——本轮报告再出现同类表述即验收不通过。
2. 不编超出 §3.1 范围的探针；不扩成大而全快照；不重采 TopFix 四边约束，不采 TopFix 全部后代约束树。
3. 不采 FLEX 手工点击；不要求 Arue 手工打开 FLEX 查约束；不把 FLEX 手工点击作为默认交付方式。
4. 不要求每轮测完重装 REV22（只在闪退回滚时讨论回滚）。
5. 不重新调查已闭合的槽位归属（`_switchTopHeight` / `_totalHeight`，见 §0.3）；不追查“refreshUI 第一次写 101 的原因”。
6. 不改 getter 返回值，不加减高度，不改任何宿主或插件方法行为；不减 109，不将 277 改为 168，不直接把 totalHeight getter 返回值改成 168；不把 P1-B 变成修法前置试改轮；不以 `bd_setFrame:` 或 `synchronizeTopHeaderWithHeight:` 为名义做提前高度门控实验。
7. A/B/C 同一对象时间序列只在“区分 109 来源分支必要”时采，不为覆盖形式扩展采集；tab[1] 试键清单与 CG-1c 生命周期记录后置到修法安全门控审查，本轮不做。
8. 不把 H1 无卡片态对照重新列为待办（H1 仍为“未判别、搁置”，无卡片态碰不到，不再试）。
9. 不把 selector 身份确认写成 109 已定位；不把数值巧合写成已定位的 109 来源；不把“109 在计算关系里成立”写成“已定位到代码”；不得把“当前样本中始终为 59”写成“该方法恒为 59”。
10. 不得凭 `objc_meta` 表反查偏移或反查 IMP（该表无 IMP 地址、无文件偏移，见 §4.4）。
11. 不得把未确认的调用边写成已确认；不得把“可能是 block”作为未闭合调用边的统一解释；对缺少摘录的方法，不得在后续报告中继续写成“静态反汇编已证实”。
12. 不碰 `instructions.md`、`HANDOFF.md`、`results/rev27-p1b-*`、`results/rev27-p0-address-map.csv`（CSV 第二轮修正除外，见 §1.1）以外的 TanTa 路径；不碰 `plan.md`；不把宿主二进制本身推上 TanTa（公开仓库）；不把二进制拷出沙箱；结果文件里只写 UUID / SHA-256 / 大小 / 指令摘录，不得贴二进制内容。
13. 不把 H1 判死（见 §0.5）；不把 `bd_statusBar_H` 的共享方法修改当作已批准方向——将来任何方案若拟修改它，必须先完成独立隔离分析（两个类的 IMP 与实现身份、全部调用者及调用场景、身边页与非身边页覆盖、59.0/44.0 分支触发条件、其他页面/组件/插件依赖、能否用具体业务 selector 或目标对象门控避免全局影响），无法证明影响范围可控即停止该方向。

## §7 停止条件（GPT 第六轮裁决原文，出现任一情况立即停止，不得自行改写任务范围）

1. 同一对象同一调用周期无法取得公式各输入项；
2. `p_totalHeight` 的运行时值无法与静态公式对应；
3. `bd_statusBar_H` 的实际分支与报告推断不一致；
4. 发现存在未纳入的额外输入项或其他生产路径；
5. 为取得证据必须修改宿主行为或改变方法返回值；
6. 需要扩大到通用 UIKit 方法、全局布局 hook 或其他无关业务页面。

停止后只报告已取得的证据和具体阻塞项，不得猜一个来源交差，不得把“附近的方法”写进数据流结论。

## §8 完成标准

只有同时满足以下条件才算 P1-B 完成：(1) CSV 第二轮修正已提交（8 行 `frame_no` 全改、O07 的 `frame_no` 与 `seen_in` 已自洽、其他字段未动、37 行 / 13 列 / 32 个样本 / 24/6/7 复核通过、新 blob SHA 与 commit 已记录）；(2) 二进制身份复核全过且 UUID / SHA-256 / 大小已记录，代码基线为 Ai-TuTu origin/main 实际 HEAD；(3) 步骤 1 审计已交付（逐项回答 §2.3，缺项清单明确，探针授权有据）；(4) 同对象同周期公式逐样本验证已交付（每条样本验证 `p_totalHeight = p_topHeight + p_footerHeight + bd_statusBar_H + 50.0`，**异常样本不得过滤，必须列出**）；(5) `bd_statusBar_H` 实际取值 59.0 已同刻确认（或 44.0 分支触发条件已讲清），且报告保留“运行时实际取值已确认、完整静态分支未闭合”的限定（如适用）；(6) P-B/T-B 未确认边每条已有运行时调用证据（调用前后栈、对象身份、对应方法），或已写明哪条边仍缺证据、降级为“Minis 已报、待运行时确认”；(7) 8 的口径差已同刻确认（§5.1 三式全验），报告写明 8 是口径差、不是代码常量；(8) `bd_statusBar_H` 静态摘录已补齐（59.0/44.0 分支、条件、控制流、返回路径）或已明确标“静态分支未闭合”；(9) refreshUI 写值 = `p_topHeight()` 已确认（不含“第一次写 101 的原因”）；(10) 每条结论的证据来源已标注（本侧复核 / Minis 静态分析 / 运行时日志 / 尚未确认）；(11) 结果文件已推 GitHub 并写明推送 commit；(12) 零修法代码、零修法落点表述、零行为修改。
本任务不授权修法，不授权超出 §3.1 的探针，不授权生成最终产品版。

## §9 交付（结果文件立即推 GitHub，不等审查）

9.1 主报告 `results/rev27-p1b-runtime-dataflow.md`，必须包含：§0 CSV 第二轮修正 commit 与二进制身份复核结果（含代码基线实际 HEAD）；§1 步骤 1 审计结论与缺项清单；§2 同对象同周期公式验证（逐样本表，异常样本全列）；§3 `bd_statusBar_H` 实际取值与分支确认；§4 P-B/T-B 未确认边的逐条运行时证据；§5 8 的口径差同刻确认（含 §5.2 笔误纠正的算术）；§6 `bd_statusBar_H` 静态补证（59.0/44.0 分支、两类实现身份、44.0 触发条件）；§7 refreshUI 写值确认；§8 H1 状态（仍未判别，或 P1-B 同刻数据已终判的依据）；§9 每条结论的证据来源标注；§10 下一步建议（只写证据缺口与后续调查方向，不得写修法落点）。
9.2 反汇编摘录附件 `results/rev27-p1b-disasm/`：按方法分文件，文件名含类名、selector 与 IMP 地址（例如 `BDUIDefine-bd_statusBar_H-0x101b12a04.txt`）；每个文件含完整方法范围、逐条指令原文（含指令地址）、关键寄存器数据流注释；主报告引用摘录时写文件名与行号。
9.3 主报告与附件的数字必须自洽：引用的每个 IMP 地址、指令地址、偏移都必须与 §0 / §4 原文逐字一致，不得转抄错；不得把“数值巧合”写成已定位的来源。
9.4 执行完结果文件立即推 GitHub（主报告 + `rev27-p1b-disasm/` 全部附件），不等 GPT 审过才推。结果文件必须写明 TanTa 推送 commit、二进制 UUID / SHA-256 / 大小、CSV 第二轮修正 commit、代码基线实际 HEAD。
9.5 探针包若编出：三件套归档 `bluedhush-exchange/builds/`（覆盖式命名，不带版本号）；构建清单写明 dylib 内新 build tag `074R27P1B` 出现次数、旧 tag 出现 0 次、dylib 内 `109` 字面量出现 0 次。

## §10 下一步

P1-B 结果交父侧审查 + GPT 第七轮裁决。父侧根据同刻数据结论决定 H1 是否终判、是否进入 P2（H-APPLY 应用路径）/ P3（H-SWITCH-WRITE 写入点）与修法审批。不得自行进入 P2、P3 或修法实现轮。

## §11 铁律

- 只读定点：只采 §3.1 的量，不改返回值、不改调用顺序、不改布局、不猜来源、不猜接收者。
- 同刻成组：同一对象、同一调用周期的数据才能拼成一条公式；不同对象、不同时间点的数据拼公式即验收不通过。
- 异常样本不过滤：公式不成立的样本必须列出，不得只报通过样本。
- 证据等级分开写：公式骨架已证实 ≠ 59.0 代码来源已证实 ≠ 调用边已证实 ≠ 109 已定位；四种状态不得混写。
- 目标高度只写 168pt（277−109）；A 态与 B 态的实测数值不许写成目标高度。
