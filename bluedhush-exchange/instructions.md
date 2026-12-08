# 任务 074 REV20 · 修 F-1 格式串闪退 + 补 cell 构建期守卫 + 清低危

- task_id: 074 REV20 · build tag `074R20-20261209`
- 基线：Ai-TuTu 提交 `326a2ea46a7fa53e57f28820f9f886c886150efe`（074 REV19 代码提交，父提交 `3c3c73d`，2026-12-08 16:15:18 UTC；起草前已核对父子关系，基线选对——326a2ea 是 3c3c73d 的直接子提交，含 REV19 的全部改动：P0-0 断重入路、P0-1 白块三态、P0-2 编码归一化、取样器恢复；REV20 修它的缺陷，不另起基线）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev20.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV19（REV19 已禁装，见 §0.4）
- 执行顺序（写死，不许调换）：**P0-0 → P0-1 → P1 → 集成验证**，各自单独通过再组合测；P0-2 本轮不动，只做回归确认；不许用 P0-1 的布局结果掩盖 P0-0 的问题

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮是修 REV19 自身的缺陷（F-1 格式串、M-1 守卫缺口、L-1～L-5 低危），不涉及原工程新对照**——写明这一点，不许硬编一个“原工程就是这么修的”对照。原工程资料只作排错对照参考，不直接照抄原版；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄栈溢出的教训）。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号。本轮起草分身已对 `326a2ea` 逐项 grep 实测（见 §0.5 末的基线清单）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手。**凡引用 REV19 验收记录的行号，先以 `326a2ea` 复核一遍再引用**——验收记录的 :495 行号本轮复核已证实差 1 行（contentOffset 日志实际在 :496，见 §0.5 末），不许盲抄。
- 提交口径：`326a2ea` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。树 SHA 的断言要么写清计算口径，要么删掉。
- 同一修法最多两轮：**F-1 是 REV19 新代码里的新缺陷（:459 那行日志是 REV19 新加的），不是同一修法的第三轮；M-1 是 P0-0 守卫覆盖的收尾，也不是重修同一处**——写明这一点，不算破例。

### 0.1 REV19 验收结论（本轮的全部缺陷输入）

REV19 验收记录（`rev19-verification-summary.md`，163 行，28,583 B，2026-12-09 00:28；Verdict：**不可交付，真机未测**）：1 致命、1 中危、5 低危。**REV19 禁装，回滚位仍是 REV17。**

- **F-1（致命）**：`BHRemoveSweep.m:459` #5 约束日志格式串 8 个占位符（`%@` ×4、`%ld` ×2、`%.1f`、`%d`）、实参只有 7 个——作者漏传了一个（"owner=" 与 "first=" 各要一个 `NSString *`，只传了一个 `[firstItem class]`）。`first=%@` 吃到 `(long)c.firstAttribute`（高度约束的 `NSLayoutAttributeHeight = 8`），`second=%@` 吃到 `(long)c.secondAttribute`。`BHLog`（`BHOverlay.m:71`）直接 `[[NSString alloc] initWithFormat:fmt arguments:args]`，无 `@try` 包裹；`%@` 对 `(id)8` 发 `description` → `EXC_BAD_ACCESS`。`BHLog` 声明为 `extern void BHLog(NSString *fmt, ...)`，无 `NS_FORMAT_FUNCTION`，编译器不做格式检查，"0 error" 拦不住它。全仓 BHLog 扫描：只有这一处错位。触发路径：进身边页 → didAddSubview 只标 dirty → 延后 sweep → sweepNow → walk 认出 `BDNearbyHeaderView` 调 `BHSweepFixNearbyHeader` → 找到 #5 高度约束 → `c5Probed` 首次命中 → `BHLog` :459 → 闪退。#5 约束在真机身边页真实存在（基线：const=423.5 active=1），首次进身边页撞上是确定的。比 REV18 更早：REV18 是刷新 16 秒后撞上，REV19 是首次进身边页就撞上。附带后果：GPT 第二轮要求的 "#5 只读闭合"（owner/firstItem/secondItem/dimension）永远完不成——负责记录的那行日志本身就是闪退点；"owner=" 标签本身也是错的（传的是 firstItem 的类，不是 owner）。→ §1.1。
- **M-1（中危）**：`runDeferredSweep`（:712）查了 `gR19SweepRunning` 与 `gR19CellBuildDepth`，这条路是对的。但 `sweepNow` 还有三条直调路径，全都不查守卫：`UIApplicationDidBecomeActiveNotification`（:604）、`UIWindowDidBecomeKeyNotification`（:610）、安装即跑一次（:646）。`BHSweepFixNearbyHeader`（:164）自身也不查守卫；`BHRev19CellBuildActive()`（:66）定义了却一次没被调。GPT 第一轮验收要求"cell 构建/宿主更新进行中时，延后而不是同步执行"——直调路径不满足这一条的字面要求。残余风险低于 REV18（`visibleCells` 已删），但守卫不是全路径覆盖，算中危。→ §1.2。
- **L-1（低危，第八轮重演）**：计数两处都错——replacement 写 19/20，实测 **20/20**（宏=1 后 `r17_setAllSessions` 已编译，二进制 `P-A entry` ASCII 1 处就是铁证）；guard 写 26/27，实测任务书口径 **29/29**（26 + `gInR17SetAllSessions` 现已编译 +1 + `gR19SweepRunning` +1 + `gR19CellBuildDepth` +1）。另两处引用行号过期：`p_baseHeaderHeight` 写 :344/:421，实测 :350/:427；`cellForRowAtIndexPath:` 第 5 处归属说错（被删的是 `BHRemoveDelegatePatch.m:118` 注释，不是 `BHRemove.m` 的——后者还在 :185）。→ §1.3。
- **L-2（低危，过期注释）**：P-A 节注释头（:1087–1099）仍写"默认下线"、"BH_ENABLE_PA_SAMPLER = 0"、"不许把下面的宏改成 1"——宏已是 1；安装点注释（:635）仍写"调的是下线空实现（宏=0，不装取样）"。→ §1.3。
- **L-3（低危，结果文件潦草）**：时间线写"TanTa 推送提交见下（§6 之后）"但 §6 里根本没有；实测推送提交是 `30ed3825`（00:18:07 CST）；节编号重复乱序（§1 ×2、§5 ×2、§6 ×2）。→ §1.3、§4。
- **L-4（低危，死代码）**：`inspectSubtree`（:652）只有递归自调（:686），无外部调用点；`sweepThrottled`（:737）一次没被调；`BHRev19CellBuildActive()`（:66）定义了却一次没被调。→ §1.3。
- **L-5（低危，嵌套表未做唯一性确认）**：`BHSweepFixNearbyHeader` 取 TopFix 下第一个 `UITableView` 当嵌套表（:175–179），没有"唯一性"校验。GPT 第一轮要求"认不出唯一嵌套表时安全跳过，绝不退回 visibleCells"。基线显示身边页只有一个嵌套表，暂为潜在缺口。→ §1.3。
- **代码侧已证实没问题的部分（本轮不动）**：提交 `326a2ea` 父提交确为 `3c3c73d`；11 个文件行数 + SHA 前 12 全部与结果文件一致；P0-0 静态闭合基本完成（didAddSubview 只标 dirty :586–596、`visibleCells` 已从 sweep 链删净、独立 `gR19SweepRunning`、cell 构建期守卫三处接线成对、合并调度、defer once、sweep 内无禁调 API、幂等、fail-closed）；P0-1 三态常量与状态判定、#5 定位、删 persist、sumH fail-closed、偏移 109、contentOffset 单次复核、pills 不动——代码侧全做（除 :459 本身）；P0-2 `R19EncNormalize`/`R19EncMatches` 规则 A–E 与验收矩阵代码逻辑全对（真机待验）；P1 编码引用与 076 类表一致；取样器宏=1、`rc=='v'` + 参数形状校验保留；`p_baseHeaderHeight` 钩子本轮未动。三件套 SHA 全对：deb 80,942 B `7f511947…`、dylib 278,680 B `1ed916f9…`、plist 76 B `8c97ffce…`。→ §1.4、§1.5。

### 0.2 REV20 缺陷承接表

| 缺陷 | 等级 | 落点 |
|---|---|---|
| F-1：:459 格式串 8 占位符、7 实参，首次进身边页即闪退 | P0-0（本轮第一） | §1.1 |
| M-1：三条直调路径绕开 cell 构建期守卫 | P0-1（本轮第二） | §1.2 |
| L-1：计数两处错 + 两处引用行号过期 + 第 5 处归属说错 | P1 | §1.3 |
| L-2：过期注释两处（与宏=1 矛盾） | P1 | §1.3 |
| L-3：结果文件漏写推送提交 + 节编号重复乱序 | P1 | §1.3、§4 |
| L-4：死代码三处 | P1 | §1.3 |
| L-5：嵌套表未做唯一性确认 | P1 | §1.3 |
| P0-1 三态目标 + 验收九条 + 漏洞 A–D（REV19 已定，本轮不改目标值） | 回归确认 | §1.4、§3.3 |
| P0-2 编码归一化（代码逻辑已证实全对，真机待验） | 回归确认 | §1.5、§3.4 |
| P0-3 蓝卡复测（dump ×2，只复测，不修） | 真机 | §1.6、§3.4 |
| 开关恢复 8 项、面板时序、深圳入口、残留行定性 | 真机 | §1.7、§3.4 |

### 0.3 原工程对照（本轮无新对照，写明原因）

本轮是修 REV19 自身的缺陷：F-1 是我们自己新加的日志行格式串错位，M-1 是我们自己新加的守卫接线缺口，L-1～L-5 是我们自己的计数/注释/死代码/唯一性问题——**没有一条缺陷的根因在原工程资料里**，原工程里也没有 BHLog 格式串、没有我们的 sweep 调度、没有我们的 guard 计数。因此本轮不做新的原工程对照挖掘，只沿用 REV19 已定的对照结论（M-5 聊天 header 高度方法、M-2 我的页 VIP 卡、M-3 服务 cell 尺寸方法、M-1 聊天卡数据层——行为目标不变）。**不许硬编一个“原版就是这么修格式串”的对照。** 原工程资料只作排错对照参考，不直接照抄原版；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。

### 0.4 回滚与升级基线

**REV19 禁装**，加入 REV18/REV16/REV14/REV12/REV10/REV9 的禁装之列。**设备当前应为 REV17**（若设备上仍是 REV19，立即降级装 REV17 三件套，不要在 REV19 上重试——首次进身边页就闪退）。REV17 三件套（deb `c0e7c734684d…` 78,034 B、dylib `f9a78313d776…` 261,696 B、plist `8c97ffce…` 76 B）在 `~/workspace/browser_downloads/sess-rev17-20261208/` 有存档。**REV20 从 REV17 升级安装**。**REV20 若闪退，回滚 REV17，不回滚 REV15**——REV17 是最近一个在真机上过第一关的版本（56 秒、多页、0 崩溃）。**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | REV19 验收记录 `rev19-verification-summary.md`（163 行，28,583 B，2026-12-09 00:28） | 结论（不可交付）、F-1、M-1、L-1～L-5、§1 代码核对、§2 二进制核对、§3 计数核对、§4 未闭合与真机验收清单、§5 交付物清单与 SHA | A（代码实测 + 二进制核对） | **本轮 §0 的核心证据锚点**；§1.1–§1.7 的全部缺陷输入 |
| 2 | REV19 结果文件 `bluedhush-exchange/results/task-074-datasource-remove-ads-rev19.md`（19,849 B，259 行，SHA `cf86ddd7…`；代码提交 `326a2ea`；TanTa 推送 `30ed3825`） | §1 逐条回应、§5 行号复核表（20 行全对）、§6 未闭合清单 | B（计数 2 处错、引用行号 2 处过期、归属 1 处说错、漏写推送提交；其余属实） | 只取属实部分；计数、行号、归属一律不采信，以 §0.5 末基线清单为准 |
| 3 | REV19 任务书 `task-074-datasource-remove-ads-rev19-taskbook.md`（495 行，148,867 B，SHA `f000ca50…`，TanTa commit `186ab1ce`，tag `074R19-20261208`） | §0.5 证据表、§1.1–§1.12、§3 铁律、§4 验收 | A（起草实测） | §1.4、§1.5 的 P0-1/P0-2 原文保留；§2 铁律继承；§0.3 的 `3c3c73d` 行号已按 §0.5 末的位移表修正为 `326a2ea` |
| 4 | GPT 第二轮裁决 `gpt-rev19-round2-verdict.md`（11,942 B，2026-12-08 23:51）+ 关插件基线分析 `rev19-baseline-analysis.md`（215 行，23,836 B，2026-12-08 23:48） | 423.5 宿主稳定恢复基线；#5 归属确认；176 有条件成立（卡片 101 + 通话 146.5 都移除；只移卡片 → 322.5）；277 有条件批准；pills 宿主自藏；限定 1/2；漏洞 A–D | A（基线实测 + 辩论裁决） | §1.4、§3.3——**P0-1 三态目标与验收九条照 REV19 原样保留** |
| 5 | 076 类表任务结果 `task-076-class-dump.md`（202 行，11,065 B；表 `tables/objc_meta-7.50.3.txt` 15,486,647 B，SHA `85a51876…`，295,967 行，14,839 类 / 281,128 方法，TanTa 提交 `dddea8e`） | `setAllSessions:` = `v24@0:8@16`（void，表 :5736）；`p_topHeight` = `d16@0:8`（:23143）；`synchronizeTopHeaderWithHeight:` = `v24@0:8d16`（:29098）；`p_baseHeaderHeight` / `preferredHeight` / `p_contentHeight` 在 `BDSessionCallLiveHeader` 上（:8929/:8941/:8952） | A（dump 实测 + 父侧独立复核） | §1.5——**写 replacement 前先查表，再用真机运行时探测复核** |

基线清单（起草分身对 `326a2ea` 逐项 grep 实测，行号以此为准）：
- `BHRemoveSweep.m` 1338 行：F-1 :459（格式串 8 占位符、实参 7 个）；状态变量 :45–49；三态常量 :58–61（423.5/277.0/322.5/176.0）；`BHRev19CellBuildActive` 定义 :66；`BHSweepFixNearbyHeader` :164（嵌套表取 TopFix 下第一个 UITableView，:175–179）；通知直调 :604（`UIApplicationDidBecomeActiveNotification`）、:610（`UIWindowDidBecomeKeyNotification`）；安装即跑 :646（`dispatch_async` 块里直调 `sweepNow`）；`inspectSubtree` 定义 :652（只递归自调 :686）；`sweepThrottled` 定义 :737（0 调用点）；`scheduleDeferredSweep` :702、`runDeferredSweep` :712（查 `gR19SweepRunning` 与 `gR19CellBuildDepth`）；`didAddSubview` :586–596（只标 dirty + 合并调度）；`R19EncNormalize` :955、`R19EncMatches` :1013；P-A 节注释头 :1087–1099、宏 :1100（=1）、`r17_setAllSessions` :1108、安装函数 :1125；安装点注释 :635；`BHLog` 外部声明 :20；其余 BHLog 调用点复核：:440 5/5、:469 3/3、:476 2/2、:496 3/3、:499 6/6（**注意：REV19 验收记录写的 ":495 3/3" 差 1 行，contentOffset 日志实际在 :496，本轮已纠正**）。
- `BHOverlay.m` 2430 行：`BHLog` 定义 :71（`initWithFormat:arguments:`，无 `@try`，无 `NS_FORMAT_FUNCTION`）。
- `BHRemoveDelegatePatch.m` 896 行：`bh_chatHeaderHeight` :350、安装表 :427（`p_baseHeaderHeight`）；`cellForRowAtIndexPath:` 实测 4 处（:126 日志串、`BHRemove.m:185` 注释、:223 @selector、:243 @selector 比较），0 处真实调用；第 5 处是 REV18 基线里 `BHRemoveDelegatePatch.m:118` 的注释提及，REV19 已删。
- `Tweak.xm` 912 行：tag 注释 :810。
- 三件套（TanTa `builds/`，REV19 归档，禁装证据）：deb 80,942 B `7f511947…`、dylib 278,680 B `1ed916f9…`、plist 76 B `8c97ffce…`。

## §1 任务

### 1.1 P0-0 修 F-1：:459 格式串实参错位（致命，必修，第一）

1. **补传缺失的实参或修正格式串**（二选一，写清选了哪个）：格式串 `@"[BHRemove] nearby #5 constraint: %@ owner=%@ first=%@ attr=%ld second=%@ attr=%ld const=%.1f active=%d"` 有 8 个占位符（`%@` ×4、`%ld` ×2、`%.1f`、`%d`），实参只有 7 个。修法 A：补传缺失的实参——`owner=` 传真正的 owner 类名（当前传的是 firstItem 的类，标签本身就是错的），`first=` 传 `NSStringFromClass([c.firstItem class])`，使 8 个占位符与 8 个实参逐项对齐；修法 B：把格式串改成 7 个占位符（删掉多余的一个 `%@`，并改掉错位的 "owner=" 标签）。**不许只改格式串不改标签，也不许只补实参不核对每一项的对应关系**——修完后在结果文件里逐项列出占位符与实参的对照表（8 行或 7 行，一一对应）。
2. **`BHLog` 声明加 `NS_FORMAT_FUNCTION`**：`BHOverlay.m:71` 的定义与 `BHRemoveSweep.m:20` 的 `extern` 声明两处都要加（声明处加才起编译检查作用），让编译器以后拦住这类错。加完后故意写一个错位调用、确认编译器报 warning，再删掉——把这次验证写进结果文件（不许只写“已加”，要写“编译器已拦住一次错位调用”的证据）。
3. **全仓再扫一遍所有 BHLog 格式串**：三改动文件（`BHRemoveSweep.m`、`BHRemove.m`、`BHRemoveDelegatePatch.m`）全部调用点，逐项数占位符与实参（REV19 验收已扫过一遍：只有 :459 这一处错位，其余 :440 5/5、:469 3/3、:476 2/2、:496 3/3、:499 6/6 全对——本轮重扫一遍，不许沿用验收的数字当自己的）。扫描结果逐项列进结果文件，0 错位才算过。
4. **#5 只读闭合的日志必须能跑**：GPT 第二轮要求的 #5 只读闭合（owner/firstItem/secondItem/dimension）靠这行日志记录——修好 :459 之前，闭合永远完不成。修完后在结果文件里写清：这行日志在什么条件下会打印（`c5Probed` 首次命中 #5 高度约束时），打印内容是否逐项正确（owner 是真正的 owner 类、firstItem/secondItem 是约束两端的类、attr 是 `NSLayoutAttributeHeight` 的数值、const 与 active 与基线一致）。

### 1.2 P0-1 补 M-1：三条直调路径接上 cell 构建期守卫（中危，必修，第二）

1. **三条直调路径全部接上守卫**：`UIApplicationDidBecomeActiveNotification`（:604）、`UIWindowDidBecomeKeyNotification`（:610）、安装即跑（:646，`dispatch_async` 块里直调 `sweepNow`）——三条路改成走 `runDeferredSweep`（它查 `gR19SweepRunning` 与 `gR19CellBuildDepth`），或在调 `sweepNow` 之前查 `BHRev19CellBuildActive()`（cell 构建期返回，不许同步执行）。**不许只改其中一条**，三条全改，缺一条即验收不过。
2. **`BHSweepFixNearbyHeader`（:164）自身也查守卫**：函数入口查 `BHRev19CellBuildActive()`（或 `gR19CellBuildDepth > 0`），构建期直接返回（记一行 `sweep skip` 日志，不许静默）。`BHSweepFixNearbyHeader` 是 `sweepNow` 调的最终执行点，只在入口守不住、执行点不守，等于没守。
3. **`BHRev19CellBuildActive()`（:66）必须被实际调用**：定义了却一次没被调是本轮缺陷——M-1 修完后，grep 必须数出 ≥1 处调用点（通知路径或 `BHSweepFixNearbyHeader` 入口，二选一以上）。调用点行号写进结果文件。
4. **验收用 grep 证实**：结果文件里列出所有进 `sweepNow` 的调用点（`runDeferredSweep`、:604、:610、:646，以及其他任何新增的调用点），逐项写清每条路查不查守卫；或论证为何某条直调安全——论证必须有证据（例如该通知只在 cell 构建期之外触发，且有日志/文档支撑），不许只写“直调安全”四个字当结论。

### 1.3 P1 清低危 L-1～L-5（必清，第三）

1. **L-1 重算计数（任务书口径，写死）**：replacement **20/20**、guard **29/29**（算式：replacement 12 个 `r12_` + 6 个 `BHR14_` + `r18_syncTopHeaderWithHeight` + `r17_setAllSessions`——宏=1 后 r17 已编译；guard 26（REV18 基数）+ `gInR17SetAllSessions` 现已编译（+1）+ `gR19SweepRunning`（+1）+ `gR19CellBuildDepth`（+1）= 29；`gR19SweepDirty`/`gR19SweepScheduled`/`gR19DeferOnceUsed` 是调度状态，不计入守卫）。**计数必须当天重算加进去，不许沿用 26/27**——沿用 REV18 的 19/20、26/27 是第八轮重演。结果文件里逐项列出 20 个 replacement 与 29 个 guard（每个写清名字与行号），不许只写总数。`p_baseHeaderHeight` 引用行号按新基线重写（`bh_chatHeaderHeight` :350、安装表 :427）；`cellForRowAtIndexPath:` 第 5 处归属改成"REV18 基线里 `BHRemoveDelegatePatch.m:118` 的注释提及，REV19 已删；当前实测 4 处（:126 日志串、BHRemove.m:185 注释、:223 @selector、:243 @selector 比较），0 处真实调用"。
2. **L-2 清过期注释**：P-A 节注释头（:1087–1099）里的"默认下线"、"BH_ENABLE_PA_SAMPLER = 0"、"取样器稳定运行之前不许把下面的宏改成 1"全部改写成与宏=1 一致的表述（取样器已编译、已安装，编码已确认 `v24@0:8@16`）；安装点注释（:635）"调的是下线空实现（宏=0，不装取样）"改写成"调的是真取样器（宏=1）"。改完后 grep "默认下线" / "宏=0" / "下线空实现" 在 P-A 节 0 命中。
3. **L-3 结果文件必须写 TanTa 推送提交**：时间线里写"推送提交见下"就必须真的写在下面（写清完整提交 hash 与推送时间）；节编号不许重复乱序（§1、§5、§6 各只出现一次，全篇顺序 1→2→3→4→5→6）。提交含 `.theos/*` 构建产物要明说（与 REV18/REV19 同款，不是纯代码提交）。
4. **L-4 删死代码**：`inspectSubtree`（:652，定义 + 递归自调 :686，无外部调用点）与 `sweepThrottled`（:737，0 调用点）删掉（REV18 的旧入口函数，不许留着）；`BHRev19CellBuildActive`（:66）在 M-1 接线后被调用，**不再是死代码，不许删**。删完后 grep 两函数名 0 定义（注释提及除外，但注释里提及也要改写，不许留"这里同步调 inspectSubtree"的过期注释——:592 的注释说的是 REV18 闪退根因，删函数时同步改写注释）。
5. **L-5 嵌套表唯一性确认**：`BHSweepFixNearbyHeader`（:164）里取 TopFix 下第一个 `UITableView` 当嵌套表（:175–179）改成按类型 + 父子关系 + 结构特征唯一识别（参考 GPT 第一轮：按类型、父子关系、已验证的结构特征定位嵌套表/Header）；认不出唯一嵌套表时安全跳过并记日志，**绝不退回 visibleCells**。验收：代码里写清唯一性判据（是哪几项结构特征），结果文件里写清"多表时跳过"的分支是否真实存在（grep 证实）。

### 1.4 P0-1 三态目标（REV19 已定，本轮不改目标值，只做回归确认）

三态常量（:58–61：`kR19HeaderTargetFull 423.5`、`kR19HeaderTargetSafe 277.0`、`kR19HeaderTargetMid 322.5`、`kR19HeaderTargetFinal 176.0`）、状态判定（:418–438，`cardRowPresent` 保守按存在——卡片行数据层来源未知）、改 #5 约束 constant（:447–475，:469 `constantFIX`、:476 `frameFallback`）、删 persist 重写（0 处）、sumH fail-closed、偏移保持 109（不动修法 (a)）、contentOffset 单次复核（:490–497）、pills 不动——**本轮一个字不改**，只做回归确认（diff 为空，见 §3.1）。目标高度按内容状态写死三态：目标态 176（卡片行 101 已移除 + 通话行 146.5 已移除 + 顶部 109 保留 + 空行 67 保留）；中间态 322.5（只移除卡片行、通话行仍存在）；安全 fallback 277（卡片路径找不到、但通话行已移除，如实标白块未完全消除）；保守 fallback 423.5（卡片或通话状态无法确认，不强制写入不匹配的高度）；67 不采用（67+10=77，103−77=26，当前几何下必然吞约 26pt）。卡片行 SceneMatching 数据层来源仍未知——真机大概率落 277/423.5，以 dump 为准，不误报已修。

### 1.5 P0-2 编码归一化（本轮不动，只做回归确认）

`R19EncNormalize`（:955）与 `R19EncMatches`（:1013）规则 A–E 与验收矩阵代码逻辑已证实全对（REV19 验收 §1.3 逐行读过），**本轮不动**，只做回归确认（diff 为空）。真机验证仍待做：`synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过且只装一次（日志认 `probe syncTopHeader: encoding normalized and matched`），见 §3.4。

### 1.6 P0-3 蓝卡复测（只复测，不修）

判定规则已备（两次都 hidden=1 → 时序结案；都 hidden=0 → 退化；一次 0 一次 1 → 时序）；本轮没拿到真机 dump 之前不做定性。真机复测见 §3.4。

### 1.7 其他 P1（真机验证项，本轮不改代码）

开关恢复 8 项、面板时序（只做真机测量、不改代码）、F-1 回归（进身边页不闪退）、深圳入口、残留行定性、嵌套表空 cell、我的页三假说——全部留给真机，见 §3.4。服务消息 / 小蓝情报局本版仍在（谓词未定，不写过滤器）。

## §2 铁律（REV19 铁律继承 + 本轮新增 5 条）

继承（REV19 铁律逐条仍有效，执行时先读一遍再动手）：
- 同一方法只装一套钩子；两个方法不许共用同一 replacement / 同一 flag；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮（F-1/M-1 是新缺陷的首次修，不算破例，见 §0.0）；**写 replacement 前先查 076 类表**（TanTa `tables/objc_meta-7.50.3.txt`，SHA `85a51876…`，295,967 行；本地副本 `hidden_files/tables/objc_meta-7.50.3.txt`）：存在性、所属类、实例/类方法性质、类型编码原文先查表（贴表行号），再用真机运行时探测复核（表未展开分类，分类方法以运行时为准）。
- **新 replacement 写之前先核类型编码**：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志；编码比较必须比真实 ABI 类型结构，不许全局删数字。
- **继承来的方法不许钩**：安装前查 `definesSelf`，继承来的方法只探不钩。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外（一处、主队列 async、只在命中隐藏类 cell 后触发），其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现（只补纯通知型 willDisplay）。
- 不许藏所有 BDPagView；不许在身份确认前扩大隐藏范围；不许动 072 与面板结构；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**；**防抖必须覆盖全部关闭入口**；**y=109 不许只改 frame 就声称修好**；**白块验收以 dump 为准**；**崩溃验收第一关不过不许往下做**（启动 10 秒不崩 + 进聊天列表 3 次不崩先过，再谈白块与取样；**本轮第一关加刷新：身边页连续刷新 5 次不崩为最低门槛**）；**目标值算坏时用 contentSize 兜底**（本轮升级：contentSize/sumH/fallback 一律不许再推导目标高度，目标只认内容状态对应的三态值）；**header 高度修法先定位再选**；**写回后 +5s 的 header 高必须仍是目标值**；**Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行**（didAddSubview 只标 dirty + 合并调度异步 sweep；删 sweep 调用链里一切 `-visibleCells`；独立 sweepRunning 守卫；Sweep 内禁调会触发同步 cell 创建的 API；只读视图层级遍历定位嵌套表，认不出就安全跳过；幂等；defer once 不许变无限重试）；**Header 高度必须有唯一、可验证的权威来源**（删所有由 contentSize / sumH / fallback 动态推导目标高度的逻辑；sumH 量测与写入分离，sumH==0 或测量失败时 fail-closed；目标连续 3 次刷新稳定、无振荡；目标高度按内容状态写死三态；禁止在数据状态不匹配时强制修改 #5；删多组 persist 重写；frame-only 写回不许再当修法）；**类型编码检查必须比较真实 ABI 类型结构**（只剥顶层 ABI 偏移数字，嵌套类型内数字保留、限定符保留、对象与 block 区分、未知编码 fail-closed；用 `method_getNumberOfArguments` / `method_copyReturnType` / `method_copyArgumentType` 做二次验证；不匹配安全跳过并记 expected / actual / mismatch reason；日志区分五种状态）。

本轮新增（5 条，违反即不可交付）：
- **新铁律 ⑭：BHLog 格式串实参错位按致命计。** `BHLog` 无 `NS_FORMAT_FUNCTION`，编译器不做格式检查，"0 error" 拦不住；每处 BHLog 调用必须逐项对占位符数与实参数；新 BHLog 调用加入时必须在结果文件里列出占位符/实参对照表；`BHLog` 声明（`BHOverlay.m:71` 定义与 `BHRemoveSweep.m:20` 外部声明）必须带 `NS_FORMAT_FUNCTION`。
- **新铁律 ⑮：计数必须当天重算，不许沿用旧算式。** replacement/guard 计数以当天基线 grep 实测为准，逐项列出名字与行号；沿用 REV18 的 19/20、26/27 是第八轮重演，本轮再犯即不可交付。
- **新铁律 ⑯：结果文件必须写 TanTa 推送提交。** 时间线里写"推送提交见下"就必须真的写在下面（完整提交 hash 与推送时间）；节编号不许重复乱序。
- **新铁律 ⑰：所有进 sweepNow 的路径必须查 cell 构建期守卫。** 通知、安装即跑、延后调度三条路全覆盖；`BHSweepFixNearbyHeader` 自身也查；`BHRev19CellBuildActive()` 必须有调用点。
- **新铁律 ⑱：嵌套表必须唯一识别。** 取 TopFix 下第一个 `UITableView` 当嵌套表不许再当定位方法；按类型 + 父子关系 + 结构特征唯一识别；认不出唯一嵌套表时安全跳过，绝不退回 `visibleCells`。

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **F-1**：:459 格式串占位符数 == 实参数（逐项列出对照表，8 对 8 或 7 对 7）；"owner=" 标签传的是真正的 owner 类名（或标签已改名）；`BHLog` 声明带 `NS_FORMAT_FUNCTION`（定义与外部声明两处）；编译器已拦住一次故意写错的错位调用（证据写进结果文件）；全仓 BHLog 扫描 0 错位（逐项列出每处调用的占位符/实参数，:440、:469、:476、:496、:499 及 P-A 安装日志全部重扫，不许沿用 REV19 验收的数字当自己的）。
- **M-1**：grep 证实所有进 `sweepNow` 的调用点都查守卫（`runDeferredSweep`、:604、:610、:646，以及其他任何新增的调用点，逐项列出）；`BHSweepFixNearbyHeader` 入口查守卫；`BHRev19CellBuildActive()` 调用点 ≥1 处（写清行号）。
- **L-1**：replacement 20/20、guard 29/29，逐项列出名字与行号（不许只写总数）；`p_baseHeaderHeight` 引用行号与新基线一致（:350/:427）；`cellForRowAtIndexPath:` 第 5 处归属已更正（REV18 基线 `BHRemoveDelegatePatch.m:118` 注释，REV19 已删；当前 4 处）。
- **L-2**：P-A 节注释与宏=1 一致；grep "默认下线" / "宏=0" / "下线空实现" 在 P-A 节 0 命中。
- **L-3**：结果文件含 TanTa 推送提交（完整 hash + 推送时间）；节编号唯一且顺序 1→2→3→4→5→6。
- **L-4**：`inspectSubtree` / `sweepThrottled` 定义 0 处（grep 证实）；:592 的过期注释已同步改写；`BHRev19CellBuildActive` 有调用点，不许删。
- **L-5**：嵌套表唯一性判据写进代码（是哪几项结构特征）；"多表时跳过"的分支真实存在（grep 证实）；识别路径里无 `visibleCells` fallback。
- **P0-1 回归**：三态常量、状态判定、#5 改 constant、sumH fail-closed、偏移 109、pills 不动——diff 为空（`326a2ea` 对照，只改 §1.1–§1.3 相关处）。
- **P0-2 回归**：`R19EncNormalize` / `R19EncMatches` diff 为空。

### 3.2 第一关（真机，崩溃门控；不过不许往下做）

启动 10 秒不崩 + 进聊天列表 3 次不崩 + **身边页连续刷新 5 次不崩**（REV19 的闪退触发动作是身边页刷新，5 次是最低门槛）。第一关不过，后面的项都不用再算「通过」。F-1 回归：进身边页一次，日志里出现 `nearby #5 constraint` 行且不闪退（这行日志本身就是修好的证据）。

### 3.3 P0-1 真机验收九条 + 漏洞 A–D（照 REV19 原样保留）

1. 连续刷新 3 次，Header 高度保持目标值；
2. 离开并重新进入附近页，目标高度保持；
3. 刷新后 #5 不被宿主重新覆盖；
4. 嵌套表 y、空行高度和 Header 实际底边与目标分解一致（嵌套表 y 仍为 109、67pt 空行仍存在、Header 实际底边为目标值）；
5. 首行头像顶边不低于 103pt（目标 176 时约 186pt）；
6. 不出现 277→67→77 或 67↔77 振荡；
7. 无需多组 persist 重写维持目标；
8. 插件关闭后恢复宿主稳定几何；
9. 若采用 277 fallback，报告必须明确白块仍存在，不得标记为完全修复。
- 漏洞 A：写入 176 前确认两数据行都已从有效内容状态消失；
- 漏洞 B：刷新持久性——刷新后仍为 176、再次进入附近页仍为 176、连续三次刷新后不恢复 423.5、无需多组 persist 维持；若宿主会重设 #5，必须在宿主完成数据更新后、约束最终布局前选正确时机，不靠延迟重写追逐；
- 漏洞 C：嵌套表 y 仍为 109、67pt 空行仍存在、实际 Header 底边为 176、首行头像位于 186pt 左右；
- 漏洞 D：剩余内容确实只包含预期的 109 + 67 两部分，没有误删其他宿主内容。
- 卡片行数据层来源仍未知——真机大概率落 277/423.5，以 dump 为准，不误报已修。

### 3.4 P0-2 / P0-3 / 其他真机验收

- P0-2：`synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过且只装一次（日志认 `probe syncTopHeader: encoding normalized and matched`）。
- P0-3：蓝卡 dump ×2（两次都 hidden=1 → 时序结案；都 hidden=0 → 退化；一次 0 一次 1 → 时序）。
- 其余：开关恢复 8 项、面板时序、深圳入口、残留行定性、嵌套表空 cell、我的页三假说。
- P0-0 补充：连续刷新 20 次、刷新后立即滚动、刷新中快速进出身边页、子视图反复添加不爆任务、认不出嵌套表安全跳过；`sweep skip: in cell creation` 日志出现即证明 defer once 生效。

### 3.5 判定

0 致命、0 中危方可条件交付（真机未测）或交付；F-1 回归（进身边页闪退）或 M-1 未全路径覆盖即不可交付。计数/行号错（L-1 重演）按低危计，但"行号全对"这一否决项仍未达成时，结果文件必须如实写，不许谎报全对。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev20.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（F-1/M-1/L-1～L-5 各自的修法、行号、验证方法）；文件 SHA + 行号复核表（行号一律 grep 实测，不许凭记忆）；三句话提交口径（代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（执行/提交/干净编译/推送四段时间自洽）；计数逐项列出（replacement 20/20、guard 29/29 的算式与清单）；BHLog 全仓扫描表（每处调用的占位符/实参数）；节编号唯一且顺序正确。
- 编译：干净检出 `/root/clean20`（`git clone --depth 1 file:///root/base20`），`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV19。
- 安装指引：从 REV17 升级装 REV20；闪退回滚 REV17；**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装**。安装指引里如实写白块落点（大概率 277/423.5，不是 176），不误报"白块已修复"。

## §5 未闭合

- 卡片行 SceneMatching 数据层来源仍未知（P0-1 第一步；delegate 是 `BDNearbyTopFixView`，具体方法未知，不许猜；真机大概率落 277/423.5）。
- 全卸载最小对照仍待做（四项：Header 外层高度、#5 constant/active、嵌套表 y 偏移和 content extent、pills hidden 状态；全卸载后仍为 423.5 则现有基线可升级为真正原生基线）。
- 233841 是日志窗口外的独立 view dump，不参与日志事件关联。
- 干净检出未独立复现（与 REV16/REV17/REV18/REV19 同款，记一笔）。
- `p_baseHeaderHeight` 归属核对（076 表显示它在 `BDSessionCallLiveHeader`，我们钩子在 `BHRemoveDelegatePatch.m:350`）。
- 服务消息 / 小蓝情报局仍在（谓词未定，不写过滤器）。
- GPT 对账：第一轮三条原则（Sweep 不得出在 UIKit 调用栈、Header 唯一权威来源、编码比真实 ABI 结构）与第二轮补正（176 三态、#5 只读闭合、验收九条、漏洞 A–D）本轮逐条保留，对账见 §1.4、§3.3；F-1/M-1 修完后不需再辩论，下一轮再议。
- 任务书版本：REV20 起草 2026-12-09，基线 `326a2ea`，tag `074R20-20261209`。
