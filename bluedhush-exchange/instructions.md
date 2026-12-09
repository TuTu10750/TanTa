# FLEX 全汉化补丁任务书（FLEX-S1L2-20261209，修复轮）

## §0 证据锚点（上一轮为什么没通过）

### 0.1 阻塞缺陷 M-1（中危）：菜单行翻不了

- 独立验收结论：**不通过**（0 致命、1 中危、5 低危），报告 `flex-stage1-i18n-verification-summary.md`（116 行，15,690 B，SHA `8bd32987…`）。
- 机制（源码级可证，真机只会复现）：Globals 菜单每一行的真实字符串都带 emoji 前缀，例如 `🔑  Key Window`、`🎟  App Delegate`、`📡  Network History`、`⚠️  System Log`，共 30+ 行；源头是 `FLEXObjectExplorerFactory.m:117-165` 等 10 处 `globalsEntryTitle:`，行文本经 `FLEXGlobalsSection.m:74` 原样放进 `cell.textLabel.text`。
- 词典里只有裸词（343 个 key 中含 emoji 的 0 个），且守卫遇双空格直接拒绝——精确匹配永远命中不了。同一标题还用作详情页标题，所以详情页标题也翻不了。
- 结果文件 §3.2 的“截图词 100% 覆盖”只验了词典成员，没验屏幕实际串，是错的。能翻的只有工具栏 5 词（裸词）、区头、View Hierarchy 标题、Filter、内页裸词。
- 结论：本包不交付真机。先补词典，再送真机。

### 0.2 上一轮已验证通过的部分（本轮不许改坏）

- 结果文件与本地逐字节一致（22,464 B，SHA `2db7a66e…`）；构建日志一致（10,552 B，137 行，`EXIT=0`，`error:` 0）。
- Ai-TuTu 提交 `25f9e75` + `eecf8de`，只改 `projects/flextest/`；词典 343 条，TSV↔`FLEXI18NDict.h` 逐条一致，生成脚本复跑逐字节复现。
- 替换机制与容错 ㊀–㊃ 代码逐行核对无误；修法 A/B 原样保留（diff 只有加法）；0 swizzle、0 FLEX 源码修改；libFLEX 三处 SHA 均为 `ba7db9da…`。
- 测试包 `FLEXTest-i18n.deb` 1.0.0-3，525,152 B，SHA `692cf64a…`，已验证但不交付（M-1 阻塞）。

### 0.3 本轮一并修的低危缺陷（验收报告原文为准）

- L-1：抽取统计复现不出——宣称唯一字面量 1242 条，独立重抽得 1299 / 1289 / 1276 条（口径不同）；未翻分类表七类求和 984 ≠ 宣称 983。
- L-2：结果文件 §1.1 行号 7 处全错（UILabel :64→:65、UIButton :75→:71、UITextField :90→:85、UISearchBar :97→:91、textLabel :104→:97、分段 :112→:106、导航栏 :120→:114）；§1.3 的引用全部精确。
- L-3：1 条死词典条目 `Adjust This Window's Level`（含 `'`，守卫永远拒绝）。
- L-4：守卫字符集比任务书少一个 `)`。
- L-5：transient 状态串（`Adding methods…`、`Save As…` 等）确实显示但未入词。

## §1 任务：补词典，不动匹配逻辑

### 1.1 M-1 修复（唯一修法）

- 从 FLEX 源码只读抽取全部 emoji 前缀菜单行：以 `FLEXObjectExplorerFactory.m` 的 `globalsEntryTitle:` 调用点（约 10 处）与 `FLEXGlobalsEntry` 定义为源头，列出 30+ 行完整原文（emoji + 双空格 + 英文，一个不少）。
- 词典追加这些串的**原样条目**：key 保留 emoji 与双空格，value 只翻英文部分、保留 emoji 与双空格，例如 `🔑  Key Window` → `🔑  主窗口`、`📡  Network History` → `📡  网络记录`、`⚠️  System Log` → `⚠️  系统日志`。
- 匹配逻辑一字不改：精确全串匹配、守卫规则、@try/@catch、0.5s 复扫全部原样。修法是补数据，不是改代码。
- 同一标题用作详情页标题的问题随之解决（详情页标题与菜单行是同一个串，翻一行等于翻两处）。

### 1.2 低危缺陷修复

- L-1：重抽统计，写明抽取口径（文件范围、去重规则），三组口径的数字都列出；未翻分类表七类重新求和，与总数对上；结果文件里的数字必须能按写明的方法复现。
- L-2：结果文件 §1.1 的 7 处行号按实测改正；全文行号引用逐条实测复核，不许再抄旧数。
- L-3：删掉死条目 `Adjust This Window's Level`（词典与 TSV 同步删），未翻清单里写明原因（守卫拒 `'`，按 ㊃ 保持英文）。
- L-4：守卫字符集补上 `)`，与任务书一致；补完后全词典重跑一遍匹配自检，确认无 key 被新守卫误拒。
- L-5：transient 状态串逐条处理：静态界面词进词典；动态拼接的写进未翻清单并注明理由。

### 1.3 新增验收项：屏幕串覆盖表（针对 M-1 的教训）

- 结果文件必须附一张“屏幕串覆盖表”：以真机截图与源码抽取为准，列出每一个屏幕上实际出现的串（工具栏 5 词、menu 全部行、区头、内页标题、按钮、占位文案），逐条写“词典命中 / 未命中”，并对每一条未命中写理由。
- 不许再写“词典成员覆盖率”当“屏幕覆盖率”。覆盖率按屏幕串算：屏幕串命中数 / 屏幕串总数。

## §2 铁律（沿用 S1L1 全部铁律）

- FLEX 源码 0 改动；`libFLEX.dylib` 不重编，三处 SHA 仍是 `ba7db9da…`。
- 只改 `projects/flextest/`；不碰 `projects/bluedhush/`、主插件、`builds/`。
- 修法 A/B 原样保留；0 swizzle；0 处 FLEX 类/方法修改。
- 包名仍 `com.aitu.bluedhush.flextest`，版本升到 **1.0.0-4**；成品归档 `builds-flex/stage1/FLEXTest-i18n-fix.{deb,dylib}`；不许覆盖 `FLEXTest.deb`、`FLEXTest-fix.deb`、`FLEXTest-i18n.deb`、`libFLEX.dylib`。
- 本轮是 M-1 的第 1 轮修复；同一修法最多两轮，两轮修不好就停下来报父侧，不要自开第三轮。

## §3 沙箱验收

- 编译 0 error；`EXIT=0`；构建日志全文归档。
- Ai-TuTu 提交只改 `projects/flextest/`；diff 逐项对 §1.1/§1.2：新增 emoji 条目数与源码抽取数对得上（30+ 行，一条不少）；L-1–L-5 逐条有对应改动。
- 屏幕串覆盖表逐条抽查：随机抽 10 条 emoji 行，在源码与词典里双向核对（源码有 → 词典有；词典有 → 源码有）。
- deb 解开核对：control（包名、版本 1.0.0-4、arm64、依赖 mobilesubstrate）、filter 只含 `com.danlan.xiaolan`、dylib arm64 单架构、无 FLEX 链接依赖、二进制字符串里新增 emoji 条目中英文齐全。
- 未覆盖项 SHA 复核：`FLEXTest.deb`（`c8e53c1e…`）、`FLEXTest-fix.deb`（`4bea5a2c…`）、`FLEXTest-i18n.deb`（`692cf64a…`）、`libFLEX.dylib`（`ba7db9da…`）、`builds/` 探针三件套全部未变。
- 结果文件数字逐项实测复核，错的记下来。

## §4 交付

- 结果文件：`bluedhush-exchange/results/task-flex-stage1-i18n-fix.md`（全文，含 §3 全部核对值、屏幕串覆盖表、已翻对照表、未翻清单）。
- 构建日志：`bluedhush-exchange/results/task-flex-stage1-i18n-fix-build.log`（全文，含 `EXIT=0`）。
- 代码推 Ai-TuTu `projects/flextest/`，记提交 hash 与时间。
- 成品归档 TanTa `builds-flex/stage1/FLEXTest-i18n-fix.deb` + `FLEXTest-i18n-fix.dylib`，记大小与 SHA-256。
- 汉化效果与 C-2① 全部待真机：结果文件一律写“待真机”，不许提前写“汉化完成/能用了”。

## §5 真机步骤（给 Arue，沿用 S1L1 §5，8 步，重点看 menu 行）

1. 杀掉 Blued 进程重进；点红色 FLEX 球打开。
2. 看工具栏 5 个词是否中文。
3. 点 menu：Globals 区每一行（带 emoji 的行）是否中文；往下翻 MISCELLANEOUS、PROCESS AND EVENTS、APP SHORTCUTS，各截一张。
4. 点 views：标题是否“视图层级树”、搜索框是否“筛选”。
5. 点一行 Globals（例如 Key Window）进详情页，看标题是否中文，返回是否正常。
6. 开关 3 次，每次都看工具栏是否仍是中文、有无闪退。
7. 导出完整 `BHFlexTest.log`（从启动开始，含 `i18n scan` 行），连同截图发回。
8. 若闪退或功能打不开：立即重装 `FLEXTest-fix.deb` 1.0.0-2 恢复，把日志发回，不要反复重装新包。
