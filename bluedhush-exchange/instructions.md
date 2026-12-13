# 任务书：REV28-2 补采版——运行时矩阵补采 + 静态勘误（GitHub Actions 编译探针版）

Tag: `REV28-2-NEARBY-GATING-RUNTIME`
task_revision: `REV28-2-RUNTIME-ACTIONS-REV1`
修订依据：REV28-2 静态部分已交付并独立验收（0 致命 / 3 中等 / 7 低，`rev28-2-static-verification-summary.md`，TanTa commit `127e66c`）；运行时 44 格矩阵未采集，探针 `074R28G2` 未编，原因是 Altare 沙箱节点 sg-sgp04 磁盘满（95%–99%，超 90% 上限），排队 90 分钟一轮、已作废两轮。Arue 2026-12-13 21:21 CST 决定：**Altare 排队与 GitHub Actions 编译并行**——本轮探针临时改走 GitHub Actions 编译，沙箱排队不取消，沙箱恢复后后续构建切回 Altare。本任务书是原任务书（`task-rev28-2-nearby-gating-taskbook.md`，REV28-2-REV2）的补采修订版：静态部分已验收采信，**只补运行时 + 静态勘误，不重做静态扫描，不扩围**。
宿主：Blued 7.50.3（脱壳 Mach-O，身份锚点见 §0.6）
基线：Ai-TuTu **origin/main 实际 HEAD `57c2a467c691d406dbc0c6f624f46e23a2238f6a`**（“vid2voice: create output dir”，2026-12-12T11:45:19Z，其他项目提交）；`projects/bluedhush/` 最后一次提交 `6d4900933d210d8e9d444c49e6b4a54c9e841c90`（“bluedhush: build log [skip ci]”，2026-12-11T10:24:52Z）。**2026-12-13 21:21 CST 后父侧经 GitHub 连接器复核：main HEAD 与 bluedhush 目录最后提交均与原任务书基线一致，未变化。** 执行前再核对一次实际 HEAD 与 `projects/bluedhush/` 最后提交；基线不符即停并报告（注意：Actions 构建后 workflow 会自动追加 build-log 提交 `[skip ci]`，那是本轮构建的正常产物，不算基线漂移，但须在结果文件里写明构建前后 HEAD）。
新 build tag：`074R28G2`（与原任务书一致，未启用过，本轮首次启用）
归档：主报告 `bluedhush-exchange/results/rev28-2-runtime-gating.md`（新文件名，不覆盖静态结果 `rev28-2-nearby-gating.md`）+ 勘误/摘录附件 `bluedhush-exchange/results/rev28-2-runtime-disasm/`；探针三件套归档 `bluedhush-exchange/builds/`（覆盖式命名 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号）；结果文件执行完立即推 GitHub，不等 GPT 审过才推
任务性质：附近页专属门控运行时补证 + 静态勘误（GPT 第八轮裁决 (a) 第 2 项批准范围内的剩余部分）；是否允许修法：禁止；是否允许改宿主或插件行为：禁止（探针只采集）

## §0 证据锚点与本轮范围（只读对照，不靠猜）

1. **原工程对照规矩（Arue 立规，任务书 §0 必须写明）**：新增/完善功能执行顺序固定——①先查原工程数据作对照（减少排错与兼容工作量）；②再查 GitHub 类似项目；③然后才行动，不靠猜靠想。原工程资料只作排错对照参考，**不直接照抄原版**：我们没有原工程，照抄容易出错；原版能做到、布局也完美的方法可以拿过来用，但必须融进我们自己的插件结构、按我们自己的运行时补丁机制重写。**REV10 把 Enhancer 反编译逻辑照搬致栈溢出闪退是教训。** 本项是对照 P1/P1-B/REV28-1/REV28-5 已有证据链的补证，不是新功能：老师原版 Hush 5.19.4 与第三方 BluedEnhancer 2.20.3 均无针对身边页白块 / 109 / totalHeight 的已知处理；对照库存 `future-features-comparison.md` 与本项无关。
2. **本轮范围（写死，不扩围）**：只做三件事——(a) 编 `074R28G2` 只读探针并完成运行时采样，交付 44 格“方法 × 页面”矩阵 + 对象身份一致性；(b) 静态勘误随附（§2 清单逐项）；(c) 三件套与结果文件归档推送。**不重做静态扫描**（静态结论已验收采信，带勘误）；不做静态可选补强（refreshUI 上游、liveHideEffectTab 上游等未并入本轮，父侧另行决定）；不回答同城隔离（REV28-3 范围）；不写修法落点；不改正式成品路线。
3. **已冻结结论（引用口径以修正附录为准）**：生产公式同一对象同一周期 48/48，`p_totalHeight = p_topHeight + p_footerHeight + bd_statusBar_H + 50.0`，277 = 101 + 67 + 59 + 50，109 = 59 + 50，目标高度只写 168pt（277−109），永不写 176；`bd_statusBar_H` 本场景 59.0 双通道 48/48，不代表恒为 59；d2 口径（`_switchTopHeight`=101 时 d2=8，46/46；首次写入前 =0 时 d2=109，2/2；总计 48）；TC6 已确认 5/5；H1 旧直接归因已否定、广义间接关联未判定；ivar offset 以运行时 456/464 为准，0x30/0x38 作废永不引用；白块仍 277，减 109 未批准。**公式核心不重采。**
4. **REV28-1 / REV28-5 已闭合项（本轮引用，不重做）**：应用链 `synchronizeTopHeaderWithHeight:` → `setHeight:`（ImageCorner 分类，接收者 `BDNearbyHeaderView`）运行时闭合；**同高守卫**：synchronize 开头比较当前 header 高度与入参，相等时跳过 `setHeight:`——门控设计不得假设每次 synchronize 都调 setHeight:，本轮采样记录须能区分“守卫跳过”与“探针漏采”（见 §4.4）；`bd_setFrame:` 步仍静态证据、递归未排除，本轮只记调用事实不下派发结论。L4 常量 101.0 已闭合；L3 稳态分支归属部分闭合——**不得以“稳态只有分支③”为前提**。
5. **静态部分已验收结论（本轮引用口径，计数以勘误后为准）**：`p_totalHeight` 7 调用者全在 `BDNearbyTopFixView`；`p_topHeight` 9、`p_footerHeight` 3、RELAY 5、`subViewRefreshHeaderController:isFirstLoadData:` 2、synchronize 1、`bd_setFrame:` 1，均与附件重数一致；`p_fixTopHeaderOfSubTabs` **13** 处全在本类（勘误，见 §2）；`setHeight:` **295** 处 / 162 类（勘误，见 §2），是 selector 级发送点计数，与 REV28-1 接收者限定不冲突（相关发送仅 synchronize 1 处 + TopFixView 4 处）；RELAY 跨模块调用者为 `BDGlobalConfig / liveHideEffectTab`（调用点 `0x10004f16c`），其余 4 处在附近页控制器——RELAY 不是附近页专属入口，为 P1-B 不明样本提供静态候选，**不证明运行时来源**，本轮 RELAY 补采必须带调用者归属（§4.3）。
6. **宿主二进制身份锚点**：脱壳 IPA 247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa`，Git LFS）；Mach-O 161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`，版本 7.50.3，arm64，cryptid=0，UUID `5011EF41-3065-3A51-9104-C30C54190D58`，`__TEXT` vmaddr `0x100000000`。本轮不做静态扫描，无需解包复核；但探针 hook 的类名/selector/编码必须与静态附件及 `objc_meta` 表交叉确认后再写（编码不符拒绝安装，见 §4.2）。**不得把宿主二进制推上 TanTa 或 Ai-TuTu 公开路径**（assets 里已有的 LFS 文件不动，不新增副本）。
7. **页面与控制器身份**：附近页 `BDNearbyMakeFriendsController`（x=0），同城页 `BDNearbyDynamicPageViewController`（x=440），分页器属主/代理 `BDNearbyBViewController`。页面归属不能只依赖控制器类名或 x 坐标，须对象地址 + 属主控制器实例 + 切换阶段三者关联（§5.2）。
8. **P1-B 未归属样本（本轮必须归属或标未确认）**：RELAY 15 对中 10 对调用者不明；`p_fixTopHeader` 23 对中 8 对在 RELAY 窗口外（P1-B 日志行 1609、2323、2480、3585、4574、6262、9542、9885），静态侧已给 13 个候选调用点，本轮运行时须把 RELAY 外 p_fix 调用的调用者归属写清或明确标“未确认”，不得只报 RELAY 内的。
9. **Arue 约束**：覆盖安装，测完不要求重装 REV22（只闪退回滚时才提）；FLEX 手工活不派给他；交付附详细步骤清单（大白话、点名具体 UI 元素）。
10. **与 REV28-3 的结论隔离**：可共用采样批次（须统一探针设计另批，本轮不共用），但静态分析、运行时证据表、对象关系判断、验收结论分别独立，**不得互相引用对方结论作为闭合依据**；本轮同城页列只写覆盖窗内观测到/未观测到，不作 REV28-3 证据。

## §1 编译路线——GitHub Actions（本轮临时，Altare 并行）

1.1 **workflow 现状（父侧 2026-12-13 查证，执行前 Minis 再核一遍原文）**：`.github/workflows/bluedhush.yml` 存在且完整（3,035 B，blob SHA `1da3101006275d2b6176b0ff9d0d2f38d8d38803`）。触发：`push` 到 main 且 paths 命中 `projects/bluedhush/**` 或 workflow 自身；另有 `workflow_dispatch`（`release` 布尔输入，默认 false）。Runner `macos-26`，选 Xcode_27（回退 Xcode.app），`brew install dpkg ldid`，clone theos（--recursive），sparse 取 iPhoneOS16.5.sdk，`cd projects/bluedhush && make package FINALPACKAGE=1`，收集 deb 并解包抽 dylib/plist 到 `dist/`（覆盖式命名 `BluedHush.deb/.dylib/.plist`），artifact 名：push 或非 release 为 `bluedhush-beta`，workflow_dispatch 且 release=true 为 `bluedhush`，retention 7 天。构建后 workflow 自动追加 `projects/bluedhush/BUILD-LOG.md` 并 commit `[skip ci]` 推回 main。
1.2 **本轮用法**：探针代码提交到 Ai-TuTu `projects/bluedhush/` 并推 main，push 自动触发构建，取 `bluedhush-beta` artifact 三件套。**只编探针，不编 release**（不触发 release=true，不动正式成品代号）。结果文件写明 Actions run 链接、构建 commit、artifact 名。
1.3 **workflow 边界**：原则上不改 workflow。若构建失败确需修 workflow，只允许改 `.github/workflows/bluedhush.yml` 这一个文件，paths 仍只监听 `projects/bluedhush/**` 与其自身；**不碰其他项目的 workflow（vid2voice.yml 等）、不碰仓库根目录其他配置、不碰其他项目文件夹**。修 workflow 最多两轮（§1.4），每轮改动在结果文件里写明改了什么、为什么。
1.4 **失败处理（不无限重试）**：Actions 编译失败，先看失败日志要点（哪一步、什么错），在结果文件里报告；修 workflow/代码后重试，**最多两轮**；两轮仍失败即停，报告失败日志要点与已排除项，等父侧裁决（等 Altare 恢复或另议），不得连环空推触发构建刷 run。
1.5 **Altare 并行说明**：沙箱排队由父侧监控，Minis 本轮不等待、不探测 Altare SSH；沙箱恢复后后续构建（REV28-3/4 探针、正式成品）切回 Altare 编译，本轮 Actions 仅编 REV28-2 探针，不改变正式成品路线与代号规矩（测试版 `bluedhush-beta`、正式版 `bluedhush`，覆盖式不带版本号）。
1.6 **基线与构建 commit 记录**：执行前核对 main HEAD = `57c2a467…`、bluedhush 目录最后提交 = `6d490093…`，不符即停报告。探针代码提交后记录该 commit；构建完成后记录 workflow 自动追加的 build-log commit；三者都写进结果文件 §0。

## §2 静态勘误（随补采报告一并交，逐项落实）

静态报告（`results/rev28-2-nearby-gating.md`，commit `127e66c`）原文不改写，勘误在补采主报告 §2 逐项列明“原值 → 勘误值 → 依据（附件文件名+行号）”：
1. `p_fixTopHeaderOfSubTabs` 调用者计数：12 → **13**（构成 p_fetchTopData 1 + p_deselectPlaceMarkLogic 1 + p_fetchLocalCallState: 1 + canPerformClickCallAction 6 + p_syncTopMenuWithCurrentSortIfNeeded 4；“全在本类”成立，13/13 同类）。
2. `setHeight:` 调用点计数：296 → **295**（295 个唯一地址、162 个 caller 类；跨模块结论成立）。
3. p_fix 方法体内 totalHeight 的 bl 地址：`0x100030500` → **`0x1000304fc`**（`0x100030500` 实为 `mov x0, x20`；synchronize 的 bl 在 `0x100030504` 不变）。
4. 措辞降级（逐结论，不许笼统限定代替）：“静态上是单一路径”“全部是/全部来自”降级为 **bl-to-stub 扫描范围内**表述，写明未排除的派发形态——尾调用 `b` 到桩、`blr` 间接调用、直接 `bl _objc_msgSend`、`performSelector:`/NSInvocation/动态构造 selector、block 内经上述路径的调用。synchronize 正确表述：“bl-to-stub 扫描只命中 1 处（`0x100030504`）；尾调用/间接/动态派发未排除。”
5. `bd_setFrame:` 机制句改写：删除“宿主其他模块走 objc_msgSend，静态 bl 不可见”的错误理由（stub bl 正是 objc_msgSend 常规编译形态，setHeight: 295 处即如此扫到）；改写为：静态 bl-to-stub 扫描仅命中分类自身 1 处（`0x100007334`），入口不在该 selector 的直接发送上（如经 setFrame: 交换进入，属 REV28-1 范围），静态无法穷举其调用方，派发/递归结论不在本项。
6. 摘录完整性二选一：补 §2.2 要求的参数寄存器/数据流注释（refresh_ad_midway_UI、p_reloadCallModuleDisplay 的 `p_totalHeight` 调用前后数据流）与 synchronize 被调用者汇总，附件存 `results/rev28-2-runtime-disasm/`；**或**明确标“静态归属部分未闭合”并写清缺哪几项。不得两者都不做。
7. 附带低项一并勘误（不单独成轮）：`static-callers.txt` 与 `A-static-callers.txt` 重复附件说明；TanTa commit 给全哈希；p_reload 直接上游是 `BDNearbyTopFixView` 三个方法（非控制器直接触发）；矩阵行 4 `bd_statusBar_H` 静态列标“本轮未全扫、引 REV28-5”；`LC_ENCRYPTION_INFO_64` 命名。

## §3 探针代码落点与结构

3.1 落点：Ai-TuTu `projects/bluedhush/`，沿用现有插件结构与运行时补丁机制。新建探针文件 `BHProbeRev28G2.h` / `BHProbeRev28G2.m`（仿 `BHProbeRev28F1` 的组织方式），在 `Makefile` 的 `BluedHush_FILES` 列表末尾追加 `BHProbeRev28G2.m`；入口挂接沿用现有探针的启用方式，boot 日志打 build tag `074R28G2`。**冻结文件不动**：`BHChatLiveFix.m`、`BHFlex.m`、`BHRemove*.m`、`BHSettings*`、`Tweak.xm` 的既有功能逻辑不动（仅允许探针入口挂接所需的最小改动，改动逐行写进结果文件）；聊天闪修法 CHAT-FIX-A1..A5 不动；旧探针文件（BHProbeP1/BHProbeBundle/BHProbeRev26M/BHProbeRev27P1B/BHProbeRev28F1）不删除、不改函数体（删除需 Arue 批准，探针去除统一在功能完善后一次做）。
3.2 探针范围（只 hook 以下方法，超出即越界）：
- 生产链（入口+返回双点，记录返回值与调用时刻；只作页面归属上下文，不重做公式验证）：`-[BDNearbyTopFixView p_totalHeight]`、`-[BDNearbyTopFixView p_topHeight]`、`-[BDNearbyTopFixView p_footerHeight]`、`+[BDUIDefine bd_statusBar_H]`。
- 应用链（入口+返回双点，记录调用有无、对象身份、传入高度值/frame 值；派发机制证明属 REV28-1，本项只记调用事实）：`-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]`、`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`、`setHeight:`（接收者限定 `BDNearbyHeaderView`，沿用 REV28-1 已验装法，不装全局）、`bd_setFrame:`（装法须先核编码与接收者，核不了就只记未安装及原因，不得硬装——REV28-1 该 hook 因裁决停装，本轮若装须写明与 REV28-1 裁决的关系，拿不准就停装并报告，矩阵该行标未采集+原因）。
- 中继与入口（只记调用有无与嵌套关系，沿用 P1-B 已验口径）：`p_refreshUIWithFetchingCallChatUsers`（RELAY）、`subViewRefreshHeaderController:isFirstLoadData:`。
- `-[BDNearbyTopFixView refreshUI]` 的 `_switchTopHeight` 写入行：只确认写值 = `p_topHeight()` 返回值，记录写前写后值与调用时刻；不追查首次写 101 的原因。
- **计数口径**：共 **10 个 hook 方法 + 1 个 refreshUI 写入行**，矩阵 11 行；refreshUI 写入行不是 hook 方法，不存在第 11 个 hook 方法。构建安装清单、矩阵行数、探针代码三者口径一致，不一致即停。
3.3 每条记录必须含：调用对象地址（self）、属主控制器实例地址、相关 header 对象地址、调用时刻、线程、调用深度或可关联的调用 ID；同一调用周期内成组记录，禁止把不同对象、不同时间点的数据拼成一条链。RELAY 与 p_fix 记录额外含调用者归属字段（§4.3）。
3.4 探针铁律：新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一方法只装一套 hook；只采集，不改返回值、不改调用顺序、不改布局行为、不改任何宿主或插件方法行为；不得把探针改成修法；`BHLog` 格式/参数不匹配即致命；采样读输入数组，绝不把返回值当样本；不得在 UIKit cell 构建/更新路径内同步跑扫表，不得用 `visibleCells`；`heightForRow` 相关代码不得调用 `cellForRowAtIndexPath:`、`visibleCells` 或 cell 构建路径；replacement 返回类型与真实编码一致，安装前核编码、不符拒绝安装并记录（结构化编码比较，不用精确字符串/全局删数字）。
3.5 `bd_statusBar_H` 硬约束：只记录验证 `+[BDUIDefine bd_statusBar_H]`，不修改、不替换、不改变调用范围或返回值；不得拿 `+[BDCoreUtil bd_statusBar_H]` 同名实现作替代证据；矩阵该行接收者记 Class 身份，不许把 Class 指针误当控制器实例地址。

## §4 运行时采样

4.1 交付 Arue 的步骤清单（大白话、点名具体 UI 元素，随三件套一并交付）：覆盖安装探针包 → 打开 Blued 进身边页（附近页）等 3 秒 → 下拉刷新 2 次 → 进聊天页停留再回身边页 → 进我的页停留再回身边页 → 左滑切同城页再回身边页 → 导出完整日志发回。测完不要求重装 REV22，只闪退回滚时才提。左滑仅作页面切换路径，不得借此重新调查手势或重开同城左滑线。
4.2 操作标记：每次操作前后各记一行带序号的标记行，使清单操作与日志行精确对应（P1-B 116 秒静默窗教训）；每条采样行记对象地址、线程、时间、调用深度或可关联调用 ID。标记行由探针自动记录页面切换阶段（控制器出现/消失或等价宿主可观测事件），不要求 Arue 手工打点；若自动标记不可行，在结果文件写明替代对应方法与误差范围。
4.3 RELAY 与 p_fix 调用者归属：RELAY 每条记录带调用者归属（调用栈宿主帧符号化到业务方法层，或等价归属证据；只有探针内帧的标“调用者未确认”）；重点回答 `BDGlobalConfig / liveHideEffectTab` 候选是否在运行时出现、在哪一页执行。p_fix 记录带是否在 RELAY 窗口内标记，RELAY 外的 p_fix 逐条归属或标未确认（对照 §0.8 的 8 对历史样本口径）。
4.4 同高守卫区分：synchronize 记录含入参高度与当前 header 高度（可读时），使“同高守卫跳过 setHeight:”与“探针漏采”可区分；读不到当前高度时在结果文件写明，相关格子降级标注。
4.5 不同 REV28 build 不得同时安装/运行；采样前确认当前运行探针版本为 `074R28G2`（boot 日志 tag 核对），同一宿主方法无两套 hook。

## §5 矩阵与对象身份一致性（核心交付）

5.1 矩阵：11 行（10 hook + 1 写入行）× 4 列（身边页/聊天页/我的页/同城页）= 44 格。同城页列只记覆盖窗内观测到/未观测到，不回答隔离问题。每格七字段：页面及控制器身份；方法是否进入、是否退出；接收者类型/身份语义（类方法记 Class）；调用对象地址；相关 header 对象地址；证据来源（静态摘录/运行时 enter-exit/未确认）；无调用时的采样窗口及覆盖操作。只能形成有证据支持的矩阵，不得预设附近页专属；不能区分的格标“未确认”并写清缺什么；0 次调用只写“本次覆盖窗口内未观测到调用”，不得写永不调用；报告不得出现“附近页专属已证明”的概括结论。
5.2 对象关系链：每个“已调用”格附链（控制器实例地址 → 调用对象地址 → header 对象地址 → `setHeight:` 接收者地址），每条关系注明关联证据来源（参数传递/属性读取/调用栈/对象字段读取/其他写清）；仅同时间窗出现几个地址不足以证明同链，无关联证据降级“未确认”；缺任一环节降级“部分确认”并写清缺哪环。对象地址变化记录生命周期或新旧关系，不得把不同实例日志拼成同一条链。
5.3 静态列引用：矩阵静态归属列引用已验收静态结果 + §2 勘误后口径（p_fix 13、setHeight 295、bl 地址 0x1000304fc、降级措辞），不重扫、不把静态归属写成运行时确认。

## §6 聊天回归覆盖表（引用唯一表）

引用唯一表 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`，SHA-256 `bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`，不复制表体、不另存副本。口径：A4/A5 已验证起效；A1/A2 零调用是覆盖缺口，不是已证实失效，也不是安全无影响；P1-B 无法判定聊天闪是否发生；不得新增“本轮未闪”；不得写“聊天回归已完整覆盖”。本轮只引用既有证据，不采新数据，不重做聊天调查。

## §7 禁止事项

1. 只报告观测事实、公式与证据缺口；**禁止提出、比较、推荐具体修法落点**，禁止以“供父侧参考”越界（P1 §12.2 违规教训）。
2. 不编超出 §3.2 范围的探针；不扩成大而全快照；不重采 TopFix 约束树；不重做静态扫描。
3. 不采 FLEX 手工点击，不要求 Arue 手工开 FLEX；不要求测完重装 REV22（闪退回滚除外）。
4. 不重新调查已闭合槽位归属；不追查 refreshUI 首次写 101 原因；不重采 48 组公式。
5. 不改 getter 返回值、不加减高度、不减 109、不把 277 改 168、不以 bd_setFrame:/synchronize 名义做提前高度门控实验。
6. 不把 H1 无卡片态对照重新列为待办；不把 selector 身份确认写成 109 已定位；不把“样本中始终 59”写成恒为 59。
7. 不凭 `objc_meta` 表反查偏移/IMP（只作 selector/编码交叉确认）。
8. 不把未确认格写成已确认；不把未确认写成已证伪/边不存在；不把本轮未触发等同边不存在。
9. 不碰 TanTa 中 `instructions.md`、`HANDOFF.md`、`plan.md` 及 `results/rev28-2-*`、`builds/` 以外路径；不把宿主二进制推上公开仓库；结果文件只写 UUID/SHA/大小/指令摘录。
10. 不碰 `bd_statusBar_H` 共享实现（§3.5）；不回答同城隔离，不合并 REV28-2/3 验收。
11. 编译边界：只动 `projects/bluedhush/` 与（确需时）`.github/workflows/bluedhush.yml`；不碰其他项目与仓库根配置；不触发 release 构建；Actions 失败最多修两轮（§1.4）。
12. 不删除旧探针文件与 `.theos` 残留（删除须 Arue 批准）；不擅自改 Altare 排队状态（父侧监控）。

## §8 停止条件（P1-B 六条继承，出现任一立即停止并报告）

1. 同一对象同一调用周期无法取得公式各输入项；
2. `p_totalHeight` 运行时值无法与静态公式对应；
3. `bd_statusBar_H` 实际分支与报告推断不一致；
4. 发现未纳入的额外输入项或其他生产路径；
5. 为取得证据必须修改宿主行为或改变方法返回值；
6. 需要扩大到通用 UIKit 方法、全局布局 hook 或其他无关业务页面。

另加本轮编译停止条件：Actions 两轮修复仍失败（§1.4）；基线 HEAD 与卷首不符（§1.6，build-log 自动提交除外）。停止后只报告已取得证据与具体阻塞项，不得猜来源交差。

## §9 完成标准与 trio 验收口径

同时满足才算 REV28-2 完成：(1) 基线核对记录齐全（构建前 HEAD、探针 commit、build-log commit、Actions run 链接）；(2) 探针三件套编出并归档 `builds/`，trio 验证全过（下条）；(3) 44 格矩阵交付（每格七字段，或标未确认/部分确认并写清缺什么）；(4) 对象关系链交付（关联证据来源齐全，缺环已降级）；(5) RELAY 调用者归属与 RELAY 外 p_fix 归属交付或标未确认；(6) §2 静态勘误逐项交付；(7) 聊天唯一表已引用（路径+SHA 核对，口径合规）；(8) 每条结论标注证据来源；(9) 结果文件已推 GitHub 并写明推送 commit 全哈希；(10) 零修法代码、零修法落点、零行为修改。
**trio 验证口径**（Minis 自验写进构建清单，父侧复验）：dylib 内新 tag `074R28G2` 出现次数 ≥1 且 boot 日志 tag 为它；旧 tag（074R28A1F3 等历轮 tag）逐个计数——目标 0，若旧探针代码仍编入导致非零，逐项列明来源并确认其入口未启用、不打 boot 日志，由父侧判定，不得为凑 0 删除旧探针文件；dylib 内 `109` 字面量出现 0 次（探针不得写死 109）；架构含 arm64（`lipo -info` 原文记录，Makefile ARCHS 为 arm64 arm64e，如实记录实际架构）；plist filter 与现行 `BluedHush.plist` 一致（76 B，filter 含 `com.danlan.xiaolan` 与 `com.bluecity.blued`）；deb 内嵌 dylib/plist 与单独交付的 dylib/plist SHA-256 一致；三件套大小与 SHA-256 全记录。任一项不过，三件套不交付 Arue，先报告。

## §10 交付

10.1 主报告 `results/rev28-2-runtime-gating.md` 必须包含：§0 基线与构建记录（HEAD 三段、Actions run 链接、artifact 名、trio 验证结果）与引用口径；§1 探针设计与安装清单（10 hook + 1 写入行、编码核对结果、bd_setFrame: 装/停装决定及理由）；§2 静态勘误逐项表；§3 运行时采样（操作标记、调用有无、对象身份、RELAY/p_fix 归属、同高守卫区分）；§4 44 格矩阵与对象关系链；§5 聊天唯一表引用；§6 结论证据来源标注；§7 下一步建议（只写证据缺口与后续调查方向，不得写修法落点）。数字自洽：IMP/指令地址/偏移与静态附件原文逐字一致。
10.2 附件 `results/rev28-2-runtime-disasm/`：§2 第 6 项若选补摘录，寄存器/数据流注释与 synchronize 被调用者汇总存此；文件名含类名、selector、IMP 地址；主报告引用写文件名与行号。
10.3 执行完结果文件 + 附件 + 三件套立即推 GitHub（TanTa），不等审查；写明 TanTa 推送 commit 全哈希。探针代码提交 Ai-TuTu 的 commit 与 Actions run 链接一并写明。
10.4 交付 Arue 时附 §4.1 步骤清单；本地存档保留带版本号原文件，交付命名覆盖式不带版本号。

## §11 下一步

结果交父侧审查 + GPT 裁决；父侧根据矩阵决定附近页门控是否成立、是否进入修法设计起草（须另满足第八轮裁决 (c) 全部前置，并携带同高守卫与 L3 部分闭合两条约束）。不得自行进入修法设计或实现。Altare 恢复后构建切回沙箱，REV28-3/4 按原队列（3 后 4，一次一份）推进。

## §12 铁律

- 只读定点：只采 §3.2 的量，不改返回值/顺序/布局，不猜来源/接收者。
- 同刻成组：同一对象同一周期才能拼链；不同对象/时间拼链即验收不通过。
- 对象身份一致：地址 + 属主控制器实例 + 切换阶段三者关联判定。
- 异常样本不过滤：调用缺失、对象不一致、矩阵空格必须列出。
- 证据等级分开写：静态归属 ≠ 运行时调用 ≠ 矩阵闭合 ≠ 门控证明，不得混写。
- 目标高度只写 168pt；A/B 态实测值不写成目标高度。
- 跨任务纪律：不同 REV28 build 不同时安装运行；每轮先确认探针版本；同一方法一套 hook；共用采样须统一探针设计另批，否则分开采样、独立证据表与结论。
