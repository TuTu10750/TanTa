# 任务 074 REV19 结果 · 断重入路 + 白块原生基线 + 编码归一化 + 蓝卡复测

- task_id: 074 REV19 · build tag `074R19-20261208`
- 基线：Ai-TuTu `3c3c73d`（074 REV18）
- 执行：Minis，2026-12-09 00:06–00:25 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成（P0-0 / P0-1 / P0-2 全部落地）、干净检出 0 error 编过、二进制核过；真机未测**

---

## §1 开头：GPT 两轮裁决对账表

| 裁决项 | 落实位置（文件 + 行号，`326a2ea` 实测） | 状态 |
|---|---|---|
| **P0-0** 独立 Sweep 状态 + 合并调度 + 只读视图层级定位 | `BHRemoveSweep.m:45-49`（`gR19SweepRunning`/`gR19SweepDirty`/`gR19CellBuildDepth`/`gR19DeferOnceUsed`）、`:702` `scheduleDeferredSweep`（合并调度）、`:712` `runDeferredSweep`（defer once）、`:586-596` didAddSubview 只标 dirty | ✅ |
| **P0-1** 宿主稳定恢复基线 + #5 最小只读闭合 + 三态目标 + 67/77 不定目标 | `BHRemoveSweep.m:58-61`（三态常量 176/322.5/277/423.5）、`:440` target state 日志、`:459` #5 约束只读确认、`:469` #5 constantFIX | ✅ |
| **P0-2** 类型结构解析 + runtime 二次验证 + 不全局删数字 | `BHRemoveSweep.m:955` `R19EncNormalize`（规则 A–E）、`:1013` `R19EncMatches`（runtime API 二次验证）、`:1060` 安装处调用 | ✅ |
| 第二轮：删 +0.5s/+2s/+5s 多组 persist 重写 | 原 persist 块整段删除，全仓 `header persist`/`header rewrite` = **0 处** | ✅ |
| 第二轮：sumH 量测 fail-closed | `BHRemove.m:180-192`（`BHNestedTableContentHeight` 删 visibleCells、量不出返回 0）；`BHRemoveSweep.m` sumH 求和段已废弃（不再枚举 cell） | ✅ |
| 第二轮：67 不采用、77 排除 | 三态常量里没有 67/77；`:432-438` 只按 card/call 状态选 176/322.5/277/423.5 | ✅ |

---

## §5 交付

### 提交口径（三句话）

1. **代码提交 `326a2ea`（`326a2ea46a7fa53e57f28820f9f886c886150efe`）含 `.theos/*` 构建产物**。
2. **工作树产物**：dylib `9c5f55b04108…`（278,680 B）、deb `e8af617c4b95…`（80,942 B）。
3. **TanTa 归档的干净检出产物**：dylib `1ed916f9ef7d…`（278,680 B）、deb `7f51194744b1…`（80,942 B）。同一源码两次链接 SHA 不同（ld64 每次新 LC_UUID）。

**树 SHA**：只断关系层——构建 00:15:19 → 00:15:38 编完 → 推送 00:18，中间工作树无改动。不写无口径数字。

### 文件表（11 个文件，`326a2ea` 实测）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | 2430 | `f5fbc880298d` |
| BHOverlay.h | 9（未改） | `06e0f203522b` |
| BHRemove.m | 402 | `486ecdc2968f` |
| BHRemove.h | 35（未改） | `89ff8f49cb8b` |
| BHRemoveDelegatePatch.m | 896 | `c8f8772e3738` |
| BHRemoveSweep.m | **1338** | `a2111b155140` |
| BHRev14Soulmate.m | 209（未改） | `44a91b7f91b5` |
| BHSettings.m | 49（未改） | `b285316e815c` |
| BHSettingsKeys.h | 22（未改） | `a5b5306bf578` |
| Tweak.xm | 912 | `54c6fd7d1ac8` |
| Makefile | 28（未改） | `4fab7bec536e` |

### 三件套（TanTa `builds/`，已覆盖 REV18）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **80,942 B** | `7f51194744b1986b2316dc6f213177d67440a30fcd7b798a6796daf7e385eb16` |
| BluedHush.dylib | **278,680 B** | `1ed916f9ef7d7c4f917da65dc66f47b965815d6bacfad57f9172f03e5179bd18` |
| BluedHush.plist | 76 B | `8c97ffce1adc…` |

### 干净检出

- `/root/clean19`（`git clone --depth 1 file:///root/base19`），提交 `326a2ea`
- 编译 **00:15:19 → 00:15:38**，**0 error**
- 干净 dylib `1ed916f9ef7d` ≠ 工作树 `9c5f55b04108` → 确为独立重编
- dylib 字符串：6 个 key（1/1/3/2/2/1）；tag `074R19-20261208` ×1（R10–R18 全 0）；**`P-A entry` 取样串 1 处**（宏=1 已恢复）

---

## §1 逐条回应

### 1.1 P0-0 断重入路 ✅（代码侧，真机未测）

**① didAddSubview: 只标 dirty + 合并调度**（`BHRemoveSweep.m:586-596`）：
```objc
((void (*)(id, SEL, UIView *))orig)(self, @selector(didAddSubview:), sub);
gR19SweepDirty = YES;
[BHRemoveSweep scheduleDeferredSweep];
```
**不再同步跑 `inspectSubtree` / `sweepThrottled`**（原 :534-535 两行已删）。

**② 删 sweep 调用链里一切 visibleCells / indexPathsForVisibleRows**：
- `BHRemoveSweep.m` 的 sumH 求和循环（原 :176 `for (UITableViewCell *vc in nested.visibleCells)`）整段废弃——只保留 `numberOfRows` 只读计数，不取 cell。
- 两处日志里的 `nested.visibleCells.count`（原 :198/:313）已删。
- `BHRemove.m` 的 `BHNestedTableContentHeight`（:180-192）：`for (UITableViewCell *vc in tv.visibleCells)` 整段删，量不出时 fail-closed 返回 0。
- **`BHRemove.m:185` 的错误注释已改**：「visibleCells 不触发建 cell」→ 改成「建 cell 调用栈里禁调一切会触发 _updateVisibleCellsNow 的 UITableView 访问器」。
- 全仓 grep `visibleCells`：只剩注释 + M-3 的 `reload effect` 生效检测（`BHRemoveDelegatePatch.m:780`，**不在 sweep 调用链**，是 reload 后 +1s/+5s 的异步测量，本轮不动）。

**③ 独立 sweepRunning 守卫 + cell 构建期守卫**：
- `gR19SweepRunning`（:45）独立，不与 `gIn_cellForRow` 共用。
- `gR19CellBuildDepth`（:48）+ `BHRev19CellBuildEnter/Exit`（:64-65）；`BHRemoveDelegatePatch.m` 的 cellForRow(:128/:138)、heightRow、willDisplay 进出时调（extern :18-19）。

**④ 主线程延后 + defer once**（`runDeferredSweep` :712-734）：`sweepRunning` 已在跑→留 dirty；`gR19CellBuildDepth>0`→defer once（`gR19DeferOnceUsed` 只允许一次，第二次记 `sweep skip: in cell creation (defer once used, 本轮放弃)`）；否则置 running、跑 `sweepNow`、清 running，dirty 仍真则再合并调度一次。

**⑤ Sweep 内禁调 reloadData/beginUpdates/endUpdates/layoutIfNeeded**：`sweepNow` 只做 `walk` + `routeProbesOn`（只读遍历 + 幂等写回），无这些调用。M-3 的 `reloadData`（`BHRemoveDelegatePatch.m:771`）不在 sweep 调用链。

**⑥ 只读视图层级遍历定位**：`walk` 本身就是只读 subviews 遍历；认不出嵌套表时 `BHSweepFixNearbyHeader` 的早返分支（无 TopFix / 无嵌套表 / 无外层表）记日志后安全返回，**不退回 visibleCells**。

**⑦ 合并调度**（`scheduleDeferredSweep` :702-709）：`gR19SweepScheduled` 保证同一时刻最多一个待执行任务。

**⑧ 幂等**：目标高度由三态常量定，重复 sweep 同状态不改变几何（`fabs(...)>=1.0` 才写）。

**真机未验**：连续刷新 5/20 次、刷新后滚动、快速进出附近页、子视图反复添加、认不出安全跳过——全部待真机。

### 1.2 P0-1 白块 ✅（三态目标 + 改 #5 约束 + 删 persist，真机未测）

**基线认定**：423.5 = 宿主稳定恢复 Header 几何基线（引用 `rev19-baseline-analysis.md`：109+101+146.5+67=423.5；#5 约束 const=423.5 active=1；导航栏底边 ~103；首行头像顶边 ~433.5；pills 宿主自藏）。

**三态目标常量**（`BHRemoveSweep.m:58-61`）：
```objc
#define kR19HeaderTargetFull  423.5   // 保守 fallback
#define kR19HeaderTargetSafe  277.0   // 安全 fallback（卡片仍在、通话已移除）
#define kR19HeaderTargetMid   322.5   // 中间态（只移卡片）
#define kR19HeaderTargetFinal 176.0   // 目标态（卡片+通话均移除）
```
**状态判定**（:418-438）：`cardRowPresent`（本轮数据层来源未知，保守按存在）+ `callRowPresent`（`!BHSwitchEnabled(BHKeyNoCallModule)`）；四态选值 + 记 `nearby target state: card=… call=… -> …`。

**修法 (2)：改 #5 约束 constant**（:450-475）：
- 按「约束的类 + firstItem/secondItem 涉及 header + 属性 height + active」定位，**不用数组下标**。
- 首次只读确认归属记 `nearby #5 constraint: <类> owner=… first=… attr=… second=… attr=… const=… active=…`（:459）。
- 改 constant 记 `nearby #5 constantFIX: old -> new (target=…)`（:469）。
- 找不到 #5 时 frame 兜底并记 `nearby frameFallback`（:476）。

**删 persist 重写**：原 +0.5s/+2s/+5s 三组 dispatch_after 块整段删；全仓 `header persist`/`header rewrite` = **0 处**。

**sumH fail-closed**：`BHRemove.m` 的 `BHNestedTableContentHeight` 量不出返回 0；`BHRemoveSweep.m` 的 sumH 求和段已废弃（不再枚举 cell，恒 0.0），目标高度不再由它推导。

**偏移保持 109**：不动 (a)，嵌套表 y 保持 109（三态目标 176 = 109+67 已含 109）。

**contentOffset**：只做单次复核（:490-497），不追逐；header 修好后若仍被钳制挡住，留 §6。

**真机未验**：3 份 dump y=0/header 67/首行完整、+5s 仍 67、无振荡、漏洞 A–D——全部待真机。**本轮如实标：白块代码侧按三态修，但卡片行数据层来源未知，真机大概率落在 277（安全 fallback，白块未完全消除）或 423.5（保守），不是 176——结果文件不会误报「白块已修复」。**

### 1.3 P0-2 编码归一化 ✅（代码侧）

- `R19EncNormalize`（`BHRemoveSweep.m:955`）：按 ObjC type encoding 语法逐字符解析；只剥顶层 ABI 偏移数字（规则 A）；数组/结构体/联合体整段保留（规则 B）；限定符 `r/n/N/o/O/R/V` 保留（规则 C）；`@` 与 `@?` 区分（规则 D）；未知编码返回 nil（规则 E）。
- `R19EncMatches`（:1013）：`method_getNumberOfArguments`（==3）+ `method_copyReturnType`（=='v'）+ `method_copyArgumentType` 逐参数（@ : d）+ 归一化字符串双保险；日志区分五种状态（`encoding normalized and matched` / `argument count mismatch` / `return type mismatch` / `argument type mismatch` / `unsupported encoding`）。
- 安装处（:1060）：精确四字符检查换成 `R19EncMatches(m, "v@:d", &reason)`，不符记 `skip (<reason>)`。
- **验收矩阵**（代码逻辑）：`v@:d` vs `v24@0:8d16` 归一化后都是 `v@:d` → 通过；`v@:f`/`v@:i`（参数类型 d≠f/i）→ argument type mismatch 拒绝；`v@:dd`（参数数 4≠3）→ argument count mismatch 拒绝；`d@:d`（返回 d≠v）→ return type mismatch 拒绝；`v@:@@`（参数数 4≠3，且第三参数 @≠d）→ 拒绝；未知编码 → unsupported encoding 安全跳过。**真机未验**：需真机确认 `synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过且只装一次。

### 1.4 P0-3 蓝卡复测 ⚠️ 未测（需真机两份 dump）

- 判定规则已备：两次都 hidden=1 → 时序结案；都 hidden=0 → 退化查 `updateVipCardHidden:`；一次 0 一次 1 → 时序。
- **本轮没拿到真机 dump，不做定性**（只有一份 dump 就定性是禁令）。

### 1.5 P1 编码确认 + 恢复取样 ✅（代码侧）

- **编码已由 076 类表证实**：`BDSessionViewController setAllSessions: v24@0:8@16`（表 :5736，返回 `v` void）。REV16 闪退根因彻底证实。
- 表里其余编码（行号以表文件 grep 实测为准，见 076 结果文件）：`p_topHeight` = `d16@0:8`（表 :23143）；`synchronizeTopHeaderWithHeight:` = `v24@0:8d16`（表 :29098）；`vipCardHeight` 类/实例均 `d16@0:8`（表 :189803/:189854）；`updateVipCardHidden:` = `v20@0:8B16`；`updateVipCard` = `v16@0:8`；`p_sessionCallLiveHeaderIfNeeded` = `@16@0:8`（表 :5617）。
- **`p_baseHeaderHeight`/`preferredHeight`/`p_contentHeight` 在 `BDSessionCallLiveHeader` 上**（表 :8941/:8929/:8952），不在 `BDSessionViewController` 自己表里。**我们自己的 `p_baseHeaderHeight` 钩子在 `BHRemoveDelegatePatch.m:344`（安装表 :421）——本轮未改它，归属核对留给下一轮**（本轮 P0 是重入/白块/编码，不动聊天 header 钩子）。
- **恢复取样**：`BH_ENABLE_PA_SAMPLER` 从 0 改 1（`BHRemoveSweep.m:1100`），保留 `rc=='v'` 校验 + 参数形状比对（:1125 安装函数内）；二进制 `P-A entry` 取样串 1 处（已核）。**P-A 谓词未定，不写过滤器，不写 sessionId==-1。**
- 服务消息 / 小蓝情报局**本版仍在**（谓词未定），§6 安装指引如实写。

### 1.6–1.11 P1 各项 ⚠️ 未测（都要真机）

| 条目 | 状态 |
|---|---|
| §1.6 我的页三假说 | **未判**（区分日志在，缺完整日志） |
| §1.7 开关恢复 8 项 | **未测**（三路 key 证据：`BHRemove.m:74` / `BHRemoveSweep.m` 扫藏 case / `BHRemoveDelegatePatch.m:696` 全 `BHKeyNoMineService`） |
| §1.8 面板 | **未测**（按要求不改代码） |
| §1.9 残留行 + 3 行 2 cell + 嵌套表空 cell | purge 0 明文日志保留（:702 区）；定性**未做** |
| §1.10 F-1 回归 | **未测**（没进灵魂伴侣聊天） |
| §1.11 深圳入口 | **未做**（5 个 selector 存在性要完整日志） |

### 1.12 P2 计数 / 行号 / 时间线 ✅

**计数（`326a2ea` 实测）**：
- **replacement：编译态 19 / 源码态 20**（12 个 r12_ + 6 个 r14_ soulmate + 编译态 `r18_syncTopHeaderWithHeight` :1060 区 + 源码态 `r17_setAllSessions` :1108）
- **guard：编译态 26 / 源码态 27**（DelegatePatch 19 + Soulmate 6 + 编译态 `gInR18SyncTopHeader` + 源码态 `gInR17SetAllSessions`）；**本轮新增的 `gR19SweepRunning`/`gR19SweepDirty`/`gR19SweepScheduled`/`gR19CellBuildDepth`/`gR19DeferOnceUsed` 是 Sweep 状态变量，不是 replacement 守卫，不计入 guard 计数**（写明口径）
- `cellForRowAtIndexPath:` **实测 4 处**（`BHRemove.m:185` 注释、`BHRemoveDelegatePatch.m:126` 日志串、`:223` @selector、`:243` @selector 比较）——**任务书写 5 处，实测 4 处**（原第 5 处是 `BHRemove.m` 里一句随 REV19 删 visibleCells 一起改掉的注释提及，已不存在）；0 处真实调用
- `BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（`BHRemoveDelegatePatch.m:771`，M-3 例外）

**时间线（实测）**：执行 00:06–00:25 CST；代码提交 `326a2ea`；干净编译 00:15:19–00:15:38；TanTa 推送提交见下（§6 之后）。

**节流计数器 UB/GS 共用：不修**（1% 量级节流，影响 <0.5%，理由同前轮）。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| ⑪ Sweep 不在 cell 构建/更新栈中执行 | ✅ didAddSubview 只标 dirty；独立 sweepRunning；cell 构建期守卫；删 visibleCells；只读遍历；合并调度；幂等 |
| ⑫ Header 唯一权威来源 | ✅ 三态常量；删 contentSize/sumH 推导；删 persist；sumH fail-closed；67/77 不定目标 |
| ⑬ 类型编码比较真实 ABI 结构 | ✅ 规则 A–E + runtime 二次验证 + 五状态日志；不全局删数字 |
| ⑭ 第一关带刷新 | 验收项已列（真机未测） |
| ① 返回类型必须校验 | ✅ 保留 + P0-2 强化 |
| ② 取样读输入不读返回值 | ✅ `r17_setAllSessions` 未改 |
| ③ 编码确认前取样下线 | ✅ 编码已确认（表 :5736），本轮按 §1.5 恢复 |
| 禁 performBatchUpdates | 0 处 |
| height/cell 回调里调 `cellForRowAtIndexPath:` | 0 处真实调用 |
| 行号 grep 实测 + 禁「区」 | ✅ |
| 干净检出可编 + 二进制一致 | ✅ 00:15:19–00:15:38 |
| 不写 sessionId==-1 谓词 | ✅ 只恢复取样，未写过滤器 |
| 不谎报已删 | ✅ persist/visibleCells 全仓 grep 核对（visibleCells 只剩注释 + M-3 异步测量） |

---

## §5 行号复核（全部 `grep -n` 实测，提交 `326a2ea`）

| 位置 | 行号 |
|---|---|
| Sweep 状态变量 | BHRemoveSweep.m:45-49 |
| 三态常量 | BHRemoveSweep.m:58-61 |
| cell 构建期守卫函数 | BHRemoveSweep.m:64-65 |
| didAddSubview 钩子 | BHRemoveSweep.m:586-596 |
| scheduleDeferredSweep | BHRemoveSweep.m:702 |
| runDeferredSweep | BHRemoveSweep.m:712 |
| target state 日志 | BHRemoveSweep.m:440 |
| #5 约束只读确认 | BHRemoveSweep.m:459 |
| #5 constantFIX | BHRemoveSweep.m:469 |
| frameFallback | BHRemoveSweep.m:476 |
| nearby header fixed | BHRemoveSweep.m:499 |
| R19EncNormalize | BHRemoveSweep.m:955 |
| R19EncMatches | BHRemoveSweep.m:1013 |
| syncTopHeader 安装 | BHRemoveSweep.m:1060 |
| BH_ENABLE_PA_SAMPLER | BHRemoveSweep.m:1100 |
| r17_setAllSessions | BHRemoveSweep.m:1108 |
| BHInstallSetAllSessionsSampler | BHRemoveSweep.m:1125 |
| BHNestedTableContentHeight（删 visibleCells） | BHRemove.m:180-192 |
| cell 构建期守卫接线 | BHRemoveDelegatePatch.m:128/:138 |
| reloadData | BHRemoveDelegatePatch.m:771 |
| tag | BHOverlay.m:13 |

---

## §4 验收清单（按 §1 逐条）

| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | 静态闭合 + 真机压力场景 | 静态闭合 ✅（代码侧）；真机**未测** |
| 1.2 | 基线 + 三态 + 删 persist + fail-closed + 真机九条 | 代码侧 ✅；真机**未测**（白块大概率落 277/423.5，不误报已修） |
| 1.3 | 类型结构比较 + runtime 验证 + 矩阵 | 代码侧 ✅；真机**未测** |
| 1.4 | 蓝卡 dump ×2 | **未测** |
| 1.5 | 宏=1 + 取样串 + 编码原文 | ✅ 代码侧（宏 1、取样串 1 处、编码表 :5736） |
| 1.6–1.11 | 三假说 / 开关 / 面板 / 残留行 / F-1 / 深圳 | **未测** |
| 1.12 | 计数 / 行号 / 时间线 | ✅ |

---

## §6 未闭合清单

1. **真机全项未测**（设备容器未导出，日志/dump/ips 都拿不到）。
2. **P0-1 白块**：代码侧按三态修，但**卡片行数据层来源未知**（P0-1 第 4 步未做），真机大概率落 277（安全 fallback，**白块未完全消除**）或 423.5（保守），**不是 176**——不误报已修。
3. **P0-1 #5 约束**：只读归属确认代码已埋，但「宿主刷新后是否重设 constant」「更新时机」「是否有其他 active 约束」需真机日志确认。
4. **P0-2**：验收矩阵代码逻辑已实现，真机需确认 `synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过且只装一次。
5. **P0-3 蓝卡**：需两份真机 dump 定性。
6. **§1.5 `p_baseHeaderHeight` 归属**：076 表显示它在 `BDSessionCallLiveHeader`，我们钩子在 `BHRemoveDelegatePatch.m:344`（安装表 :421）——**本轮未核对/未改**，留下一轮。
7. 我的页三假说、开关 8 项、面板、F-1、深圳、残留行定性、嵌套表空 cell——全部要真机。
8. 服务消息 / 小蓝情报局：取样器已恢复（宏=1）但谓词未定，本版仍在。
9. 同城活动 / SuperCall / 3 个空 plain cell / estimatedHeight / gridDataSources / VC2——沿用前轮未闭合。
10. **REV18 / REV16 / REV14 / REV12 / REV10 / REV9 禁装**；设备从 **REV17** 升级装 REV19；闪退回滚 **REV17**（再不行回 REV15）。

---

## §6 安装指引（大白话）

1. 设备现在是 REV17（REV18 已禁装）→ **直接装 REV19**。闪退就回滚 REV17，再不行回 REV15。
2. **第一关先测启动 + 刷新**：打开 Blued 等 10 秒不崩；**进身边页连续刷新 5 次不崩**（这是 REV18 闪退的触发动作，本轮重点修的就是它）；进聊天列表 3 次不崩。这三关过了再往下。
3. **白块**：这版把 header 目标高度改成按「内容状态」定（176/277/423.5），不再跟 contentSize 乱跑，也不再延迟重写。但**卡片行的数据层还没找到**，所以真机大概率停在 277（白块缩小但没完全消失）——**别指望这版白块全没**，以 dump 为准。
4. **服务消息 / 小蓝情报局本版仍在**（取样器恢复了，但谓词还没定，不写过滤器）。
5. 日志认这几行：`build=074R19-20261208`、`nearby target state: card=… call=… -> …`、`nearby #5 constantFIX:`、`nearby #5 constraint:`、`sweep skip: in cell creation`、`probe syncTopHeader: encoding normalized and matched`、`P-A entry`。
6. 导 dump：身边页 ×3（间隔 5 秒、含刷新和滚动）、我的页 ×2（间隔 5 秒，看蓝卡）。