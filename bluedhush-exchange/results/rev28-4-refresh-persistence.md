# rev28-4-refresh-persistence — REV28-4 刷新持久性证据（REV28-4-REV4）

- task_revision: `REV28-4-REV4`　build tag: **`074R28-4`**
- 性质：只读运行时补证；零修法、零修法落点、零行为修改。
- 执行时间：2026-12-14 01:02–01:25 CST
- **本轮成果：探针 `074R28-4` 已编出并归档；§1–§4 的运行时数据未采集（无设备）。**
  报告按任务书结构给出"探针具备的能力 + 判定口径"，真机回传后逐节回填。

## §0 基线与二进制身份

| 项 | 值 |
|---|---|
| Ai-TuTu `origin/main` 实际 HEAD（执行前） | **`d1320447b852ece8112d7bf138bb8336c5920cd7`** ✓ 与任务书一致，未触发停机 |
| 探针分支 | `rev28p4` → **`501826039d5041bd454388f9fc8f8295b9e8b086`** |
| IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（247,569,909 B）✓ |
| Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`（161,699,808 B）✓ |
| 版本 / 架构 / cryptid / UUID | 7.50.3 / arm64 / `LC_ENCRYPTION_INFO` cryptid=0 / `5011EF41-3065-3A51-9104-C30C54190D58` ✓ |

### 0.1 探针三件套

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 621,816 B | `7ac378ba34c69a763b8c46d858733feffc7bdc8f99761d9ca6d919878d5105ab` |
| BluedHush.dylib | 382,504 B | `5bd5ef0ea664cbe5986514a292c7d4506f530b81c5702c2847a78288af4523a7`（Mach-O arm64 单架构） |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

### 0.2 构建清单（trio 自验）

| 检查项 | 结果 |
|---|---|
| `074R28-4` 出现次数 | **7** ✓（boot 行、install begin/end、BHProbeP4 标识等） |
| 旧 tag `074R28C3` / `074R27P1B` / `074R26M1` | **0 / 0 / 0** ✓ |
| `109` 字面量 | **8 处**，全部既有 `[BHRemove] y109 …` 诊断串；P4 源码 `109` **0 处** |
| 架构 | arm64 单架构 |
| 构建 | Altare `sg-sgp04`：`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`，**EXIT=0 / 0 error**（`MODULESFLAGS=` 为沙箱既有约束） |
| 编译期踩坑（如实记录） | ① `-Werror,-Wunused-but-set-variable`（`g`/`wr2` 赋值未用）→ 删变量；② 同 `-Werror,-Wunused-variable`（`gP4LastXLogged`）→ 删；③ C3 未启用但 `074R28C3` 字面量仍在 → 把其 begin/end 改成 `C3-INACTIVE`，旧 tag 才清零 |

### 0.3 严格单 hook 状态（任务书要求）

| 入口 | 状态 |
|---|---|
| `BHProbeRev28P4Install()` | **唯一启用的新探针** |
| `BHProbeRev28C3Install()` | **停用**（`Tweak.xm` 注释，文件保留；begin/end 改 `C3-INACTIVE`） |
| `BHProbeRev28G2Install()` / `BHProbeRev28F1Install()` | 保持停用（上一轮已停） |
| `BHProbeRev26M` / `BHProbeRev27P1B` | `#if 0`，inactive 行 tag 已统一 `074R28-4(inactive)` |
| `BHProbeP1Install` / `BHProbeBundleInstall` | **仍启用**（既有行为，未改动；与 P4 的 4 个锁方法无交集） |
| `bd_setFrame:` / `synchronize` / `setHeight:` | **本轮不装**（不属 §3.1 范围） |

> 如实披露：`BHProbeP1`/`BHProbeBundle` 两组仍 active（10 个安装点）。它们与 P4 目标方法不重叠，但日志里会有它们的历史行；要绝对"只有一个探针"需另轮停这两组。

## §1 操作分段标记：触发映射与逐项核对

### 1.1 触发映射（§3.2 要求写进报告）

| 操作 | 标记触发点（宿主可观测事件） | 标记行 kind | phase |
|---|---|---|---|
| 下拉刷新开始 | `MJRefreshComponent -beginRefreshing` | `pull-refresh` | `before` |
| 下拉刷新结束 | `MJRefreshComponent -endRefreshing` | `pull-refresh` | `after` |
| 切页（入） | `BDNearbyMakeFriendsController` / `BDNearbyDynamicPageViewController` / `BDNearbyBViewController` 的 `-viewDidAppear:` | `page-switch` | `before` |
| 切页（出） | 同上 `-viewDidDisappear:` | `page-switch` | `after` |
| 左滑（跨页边界） | `BDNearbyScrollView -setContentOffset:` 且 x 跨越 220 阈值（0↔440 之间） | `swipe` | `after` |

标记行格式：
```
[P4] MARK gen=<全局单调序号> phase=<before|after> kind=<...> obj=<addr> cls=<类名> objId=<十六进制> tmono=<单调毫秒> depth=<嵌套深度> extra=<事件说明>
```
- 序号 `gen` 全局单调递增，**只证明该标记已生成**（见 §5 三序号口径）。
- 触发全程**只写日志**，不触发、不延迟、不拦截任何宿主行为；写入失败只记一次 `MARK-WRITE-FAIL`，不重试成死循环。

### 1.2 三次左滑的起止页与标记序号（回填表）

| 次数 | 起始页 | 结束页 | 操作前标记行序号 | 操作后标记行序号 |
|---|---|---|---|---|
| 第 1 次 | 身边页 | 同城页 | 待填（`swipe` crossed, from≈0 to≈440） | 待填 |
| 第 2 次 | 同城页 | 身边页 | 待填（from≈440 to≈0） | 待填 |
| 第 3 次 | 身边页 | 同城页 | 待填（from≈0 to≈440） | 待填 |

**本轮未采集**，序号以真机日志实际值为准（任务书要求不预填）。

### 1.3 逐项核对（回填清单）

- [ ] 下拉刷新 ×2 各有 before/after 两行（共 4 行）
- [ ] 切同城/回身边各一次，page-switch 前后成对
- [ ] 左滑 3 次各有 crossed 标记（from/to 与 §1.2 一致）
- [ ] 所有 `MARK` 的 `gen` 连续无断号

## §2 每次操作后的高度读数与写值（回填表）

`PROD-GROUP` 行字段（同一对象、同一调用周期）：

```
[P4] PROD-GROUP cycle=<单调递增周期号> self=<TopFix地址> ret=<p_totalHeight> total=<_totalHeight> top=<p_topHeight>
     footer=<p_footerHeight> sb=<bd_statusBar_H> swTop=<_switchTopHeight> headerH=<header.frame.height>
     formula=<top+footer+sb+50> match=<0|1> cycleSame=1 tmono=<单调毫秒> <宿主调用栈 h1..h4>
```

| 操作 | cycle | ret | total | swTop | headerH | formula | match | 同对象 |
|---|---|---|---|---|---|---|---|---|
| 进身边页（基线） | 待填 | 待填 | 待填 | 待填 | 待填 | 待填 | 待填 | — |
| 刷新 1 后 | 待填 | … | … | … | … | … | … | — |
| 刷新 2 后 | 待填 | … | … | … | … | … | … | — |
| 进同城 / 回身边后 | 待填 | … | … | … | … | … | … | — |
| 左滑 1 / 2 / 3 后 | 待填 | … | … | … | … | … | … | — |

期望（引用冻结口径，不是本轮数据）：`ret=277 / total=277 / top=101 / footer=67 / sb=59 / swTop=101 / headerH=277 / formula=277 / match=1`。

**同对象同周期**：四值全部在同一次 `p_totalHeight` 调用内读取（`PROD-GROUP` 行），`self` 与 `cycle` 同时打印；对象地址变化时须记录为新 `self`（不与旧 `self` 拼接）。

## §3 每次刷新的 refreshUI 写入记录（回填表）

`WRITE` 行字段：
```
[P4] WRITE m=refreshUI_switchTop self=<addr> before=<写前 swTop> after=<写后 swTop> changed=<0|1>
     totalBefore=<写前 _totalHeight> totalAfter=<写后 _totalHeight> totalChanged=<0|1>
     topNow=<p_topHeight()> writeMatchesTop=<0|1> tmono=<…> <宿主栈>
```
- **每次下拉刷新后须有一条 WRITE 行**；若该次刷新未触发 refreshUI 写入，须在核对表中明确记 **"本次刷新未触发 refreshUI 写入"**（探针无法主动产生该行时，由"该次刷新窗口内无 WRITE 行"如实记录，不得默认按触发放行）。

| 刷新 | 是否触发 | before | after | changed | writeMatchesTop |
|---|---|---|---|---|---|
| 第 1 次 | 待填 | 待填 | 待填 | 待填 | 待填 |
| 第 2 次 | 待填 | 待填 | 待填 | 待填 | 待填 |

## §4 宿主侧调用栈（回填）

`PROD-GROUP` / `PROD-ENTRY` / `WRITE` 行均带 `h1..h4` 宿主帧（跳过 `BluedHush` 帧），解决 P1-B 的 L7-R（EDGE 行只有探针内帧）。

样例格式（本轮未采集）：
```
h1=-[BDNearbyTopFixView refreshUI] h2=-[BDNearbyMakeFriendsController p_refreshUIWithFetchingCallChatUsers:] h3=... h4=...
```

## §5 静默窗复核（§3.6 口径，逐段判定）

### 5.1 心跳机制（已实装）

- 每 **10 秒**一条 `[P4] HB` 行，不自增 hook：
```
[P4] HB gen=<生成序号> written_seq_before=<写入确认序号（写本条之前的累计成功行数）> tmono=<单调毫秒> state=<sampling|in-prod-call> depth=<> bytes=<累计字节>
```
- **单调时间戳**：`mach_absolute_time` + `mach_timebase_info` 换算成毫秒（不受墙钟回拨影响）。
- **日志通道独立**：本探针不走 `BHLog` 内存缓冲，直接 `NSFileHandle` 追加写 `Documents/BHProbeP4.log`，每条 `writeData` 后 **`synchronizeFile`（fsync）**，写入成功才 ++`gP4LinesWritten`。

### 5.2 三个序号分开定义（GPT 第十一轮裁决 (b)）

| 序号 | 来源 | 证明能力 |
|---|---|---|
| **生成序号** `HB gen=` | 心跳产生时 `++gP4HBGen` | 只证明该心跳已生成，不证明已写入、更不证明已落盘 |
| **写入确认序号** `HB written_seq_before=` | `gP4LinesWritten`（**只在该条 `writeData` 成功后自增**），即"写本条之前的累计成功写行数" | **这是本探针唯一可提供的写入确认机制**：`NSFileHandle writeData:` 返回成功 + `synchronizeFile`（fsync）未抛异常。**如实声明**：它仍由探针自己的写路径给出，不是内核级独立确认；若日志系统整体失效（例如进程被杀、句柄被回收），本序号无法反映。因此该格在报告中的状态是 **"可确认到 writeData+fsync 成功"**，不是"已证明持久化到磁盘"。导出后仍需 §5.3 的文件核对。**不得用导出文件末尾序号冒充。** |
| **导出文件末尾序号** | 真机导出的 `BHProbeP4.log` 最后一条完整 `HB` 行解析出的 `gen` | 只证明该记录存在于导出文件，**不证明此前所有生成的心跳均已持久化** |

三者不一致时必须记录差异与缺失区间，**不得自行推断缺失记录是没生成还是写入失败**。

### 5.3 导出后核对清单（回填）

- [ ] 从导出文件解析全部 `HB` 行，列出 `gen` 序列，标出缺失区间
- [ ] 校验 `tmono` 严格单调（后一条 > 前一条）
- [ ] 每一行的 `written_seq_before` 是否等于"该行在文件中从 BOOT 起的行序号 − 1"（相等 = 写入确认与文件一致；不等则记录差异）
- [ ] 文件末尾是否截断（最后一行是否完整、是否以 `\n` 结尾）
- [ ] 与 `MARK` / `PROD-GROUP` / `WRITE` 行的 `tmono` 交叉：无心跳覆盖时段不得断言"无目标方法调用"

### 5.4 三种情况的判定口径（§3.6 原文）

| 情况 | 判定依据 | 允许的结论 |
|---|---|---|
| (a) 操作期间正常无目标调用 | 心跳连续、`state=sampling`、该段目标方法行确实为 0 | 可写"该段无目标方法调用" |
| (b) 采样窗口没有目标事件 | 心跳连续、页面身份正常、目标行 0 | 同上，但需标注覆盖的操作 |
| (c) 日志系统停止/丢失 | 心跳断号、`tmono` 不单调、心跳缺失 | **只能写"日志完整性缺口"**；未证实时段**不得**写成"无事件" |

**本轮尚无真机数据**，故 §5 的判定全部留待回填；**不预填"无静默窗"结论**。

## §6 闭合标准逐项对照（§5 的 7 条）

| # | 标准 | 本轮状态 |
|---|---|---|
| 1 | 每段操作有前后标记行 | **未达成（待真机）**——机制已实装（§1.1） |
| 2 | 每次刷新有写值前后记录 | **未达成（待真机）**——行格式已定（§3） |
| 3 | 四值同对象同周期 | **未达成（待真机）**——`PROD-GROUP` 带 `self`+`cycle` |
| 4 | 静默窗问题已解决 | **未达成（待真机）**——心跳+fsync 已实装，判定口径见 §5 |
| 5 | EDGE/PROD-GROUP 有宿主栈 | **部分达成**：P4 起已给 `h1..h4` 宿主帧（`PROD-GROUP`/`WRITE`/`ENTRY`） |
| 6 | 每次操作后读数无断档 | **未达成（待真机）** |
| 7 | 公式核心不重采 | **达成**：本轮未重做 48 组；引用口径为 46/46+2/2、总计 48 |

## §7 每条结论的证据来源

| 结论 | 来源 |
|---|---|
| 基线 / 二进制身份 | **本侧复核** |
| 探针安装点与编码核对 | **本侧复核**（构建日志 install 行 + 反汇编/元数据交叉） |
| trio 计数、`109` 来源 | **本侧复核**（字节扫描） |
| 标记触发映射 | **Minis 静态分析 + 探针设计** |
| 运行时分段数据 / 心跳连续性 / 三序号核对 | **未采集** |

## §8 下一步（只写证据缺口）

1. **Arue 执行 §8 清单**，导出 `Documents/BHProbeP4.log`（注意：本轮日志是**新文件** `BHProbeP4.log`，不是 `BHOverlay.log`）。
2. 回填 §1–§5，按 §5.2 三序号口径做导出后核对。
3. `BHProbeP1`/`BHProbeBundle` 两组是否也停用，待父侧指示。

## §9 Arue 执行清单（大白话）

1. 覆盖安装 `BluedHush.deb`（**不用卸载** Blued、**不用卸载** FLEXTest）。
2. 打开 Blued，进**身边页**，等 3 秒。
3. 在名单最上面**往下拉一下松手**触发刷新，等刷新完；**再下拉一次**（共 2 次）。
4. 点**同城**标签进同城页，等 3 秒，再点回**身边**标签。
5. 在身边页**向左滑**（第 1 次：身边→同城）。
6. 同城页**向左滑**（第 2 次：同城→身边）。
7. 身边页**向左滑**（第 3 次：身边→同城）。
8. 点回**身边**标签，等 3 秒。
9. 文件 → 我的 iPhone → Blued → **`BHProbeP4.log`**（新文件，不是 BHOverlay.log）→ 全量导出。

白块仍是 277 是正常现象；探针只采集不改任何东西；测完不用重装 REV22（闪退才回滚）。

## §10 推送记录

| 项 | 值 |
|---|---|
| 探针代码提交 | `501826039d5041bd454388f9fc8f8295b9e8b086`（分支 `rev28p4`） |
| main 合并 | `616885d683303e2197d959ce810736534a8ba6f1` |
| TanTa 推送 commit | `6b767c5ca5cedeb35bf62e56656be66359112b4c` |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e2…`；161,699,808 B |
| 代码基线 | `d1320447b852ece8112d7bf138bb8336c5920cd7` |
| 静态摘录附件 | **本轮无静态摘录需求**（§9.2 允许，以运行时证据为主） |