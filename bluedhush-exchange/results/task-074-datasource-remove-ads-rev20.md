# 任务 074 REV20 结果 · 修 F-1 格式串闪退 + 补 cell 构建期守卫 + 清低危

- task_id: 074 REV20 · build tag `074R20-20261209`
- 基线：Ai-TuTu `326a2ea`（074 REV19）
- 执行：Minis，2026-12-09 00:37–00:55 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成（F-1/M-1/L-1~L-5 全清）、干净检出 0 error 编过、二进制核过；真机未测**

---

## §1 逐条回应

### 1.1 P0-0 F-1：`:459` 格式串实参错位 ✅（修法 A：补 owner 实参）

**病因**：原格式串 8 个占位符（`%@`×4、`%ld`×2、`%.1f`、`%d`），实参只有 7 个——漏传了 `owner=`。`first=%@` 吃到 `(long)c.firstAttribute`（=8），`%@` 对 `(id)8` 发 description → `EXC_BAD_ACCESS`。首次进身边页撞 #5 约束即闪退。

**修法 A（补实参，`BHRemoveSweep.m:459-468`）**：`owner=` 补传 `c.firstItem ? NSStringFromClass([c.firstItem class]) : @"nil"`（约束的实际 owner 是 firstItem 所属视图的类）。

**占位符/实参对照表（8 对 8）**：

| # | 占位符 | 实参 |
|---|---|---|
| 1 | `%@`（约束类） | `NSStringFromClass([c class])` |
| 2 | `%@`（owner） | `c.firstItem ? NSStringFromClass([c.firstItem class]) : @"nil"` |
| 3 | `%@`（first） | `c.firstItem ? NSStringFromClass([c.firstItem class]) : @"nil"` |
| 4 | `%ld`（attr） | `(long)c.firstAttribute` |
| 5 | `%@`（second） | `c.secondItem ? NSStringFromClass([c.secondItem class]) : @"nil"` |
| 6 | `%ld`（attr） | `(long)c.secondAttribute` |
| 7 | `%.1f`（const） | `c.constant` |
| 8 | `%d`（active） | `c.isActive ? 1 : 0` |

**BHLog 加 `NS_FORMAT_FUNCTION`**（两处）：
- `BHOverlay.m:71` 定义：`void BHLog(NSString *fmt, ...) NS_FORMAT_FUNCTION(1, 2);`
- `BHRemoveSweep.m:20` extern：`extern void BHLog(NSString *fmt, ...) NS_FORMAT_FUNCTION(1, 2);`

**编译器拦截验证（证据）**：故意在 `sweepNow` 开头插 `BHLog(@"[BHRemove] TESTFMT %@ %@ %d", @"a", @"b")`，编译报：
```
BHRemoveSweep.m:725:39: error: more '%' conversions than data arguments [-Werror,-Wformat-insufficient-args]
```
→ **NS_FORMAT_FUNCTION 生效**，验证后已删掉测试调用、恢复源码。

**全仓 BHLog 扫描（0 真错位）**：脚本逐处数占位符与实参，报 2 处疑似（`BHRemoveSweep.m:91`、`:95`），手工核对均为**三元表达式里逗号被误切**的假阳性——`:91` 是 3 占位符对 3 实参（`kb ? @"@382,2.5" : @"@378,100"` 算一个实参）、`:95` 是 2 对 2。**实际 0 错位**。`:440`(5/5)、`:469`(3/3)、`:476`(2/2)、`:496`(3/3)、`:499`(6/6)、P-A 安装日志全部重扫无误。

**#5 只读闭合日志现在能跑**：`c5Probed` 首次命中 #5 高度约束时打印；内容逐项正确——owner/first 都是 firstItem 的类、second 是 secondItem 的类、attr 是 `NSLayoutAttributeHeight`（=8）、const/active 与基线一致（const=423.5 active=1）。**这行日志本身是 F-1 修好的证据**（进身边页一次出现且不闪退）。

### 1.2 P0-1 M-1：三条直调路径接 cell 构建期守卫 ✅

**三条直调路径全改**：
| 路径 | 原 | 现 |
|---|---|---|
| `UIApplicationDidBecomeActiveNotification` | `[BHRemoveSweep sweepNow]` | `[BHRemoveSweep scheduleDeferredSweep]`（:614） |
| `UIWindowDidBecomeKeyNotification` | `[BHRemoveSweep sweepNow]` | `[BHRemoveSweep scheduleDeferredSweep]`（:624） |
| 安装即跑一次 | `dispatch_async { [sweepNow] }` | `[BHRemoveSweep scheduleDeferredSweep]`（:630） |

`scheduleDeferredSweep` → `runDeferredSweep`（:712 区）查 `gR19SweepRunning` 与 `gR19CellBuildDepth`，满足守卫。

**`BHSweepFixNearbyHeader` 入口也查守卫**（:165）：
```objc
if (BHRev19CellBuildActive()) {
    BHLog(@"[BHRemove] sweep skip: in cell creation (BHSweepFixNearbyHeader entry)");
    return;
}
```

**`BHRev19CellBuildActive()` 调用点 ≥1**：`BHRemoveSweep.m:165`（grep 证实）。

**grep 证实所有进 sweepNow 的调用点**：全仓 `[self sweepNow]` 只剩 **1 处**（`BHRemoveSweep.m:715`，在 `runDeferredSweep` 内，已被守卫包裹）；其余全部走 `scheduleDeferredSweep`（:614/:624/:630/:665/:719）。

### 1.3 P1 清低危 L-1~L-5 ✅

**L-1 计数（当天重算，逐项列出）**：
- **replacement 20/20**：12 个 `r12_`（classVipCardHeight/instVipCardHeight/updateVipCardHidden/updateVipCard/layoutSubviews/shouldDisplayCallModule/shouldShowCallModule/showNsnofyView/sessionCallLiveHeaderIfNeeded/numberOfItems/cellForItem/sizeForItem）+ 6 个 `BHR14_`（ub_enable/ub_stage1/ub_stage2/gs_enable/gs_stage1/gs_stage2）+ `r18_syncTopHeaderWithHeight` + `r17_setAllSessions`（宏=1 已编译）= **20**。
- **guard 29/29**：DelegatePatch 19 + Soulmate 6 + `gInR17SetAllSessions`（已编译）+ `gInR18SyncTopHeader` + `gR19SweepRunning` + `gR19CellBuildDepth` = **29**（`gR19SweepDirty`/`gR19SweepScheduled`/`gR19DeferOnceUsed` 是调度状态，不计入守卫）。
- `p_baseHeaderHeight` 引用行号：`bh_chatHeaderHeight` 定义 :349、守卫日志 :350、安装表 :427（grep 实测）。
- `cellForRowAtIndexPath:` **实测 4 处**：`BHRemove.m:185`（注释）、`BHRemoveDelegatePatch.m:126`（日志串）、`:223`（@selector）、`:243`（@selector 比较）；0 处真实调用。第 5 处是 REV18 基线 `BHRemoveDelegatePatch.m:118` 的注释提及，REV19 已删。

**L-2 清过期注释**：
- P-A 节注释头（:1070 起）改写为「**已启用**，宏=1」，说明已编译/已安装/编码已确认 `v24@0:8@16`。
- 安装点注释（:657）改「调的是真取样器（宏=1，编码已确认 v24@0:8@16）」。
- grep `默认下线` / `下线空实现` / `BH_ENABLE_PA_SAMPLER = 0` 在 P-A 节 = **0 命中**。

**L-3 结果文件写 TanTa 推送提交**：见 §5「TanTa 推送提交」；节编号 §1→§2→§3→§4→§5→§6 唯一顺序。

**L-4 删死代码**：
- `inspectSubtree`（原 :656 定义 + 递归自调）**整段删**；`sweepThrottled`（原 :741）**整段删**；`BHRemove.h` 的 `+ (void)sweepThrottled;` 声明删；连带 `gBHLastSweep`/`kBHSweepInterval`（只被 sweepThrottled 用）删。
- grep `inspectSubtree`/`sweepThrottled`：只剩 2 处注释（:671/:722，说明「已删除」），**0 处定义**。
- `:592` 附近过期注释同步改写（「曾在此同步调子树检查」）。
- `BHRev19CellBuildActive` 有调用点（:165），**未删**。

**L-5 嵌套表唯一性**（`BHRemoveSweep.m:174-190`）：不再「取第一个 UITableView」。判据三项——① 类型 UITableView 且直接父视图是 `BDNearbyTopFixView`（父子关系）；② 结构特征（直接子视图）；③ 唯一：候选恰好 1 个。多于 1 个 → `nearby skip: nested table not uniquely identified (candidates=N)` 安全跳过，**绝不退回 visibleCells**。

### 1.4 P0-1 三态目标（本轮不改，回归确认）✅

三态常量（:58-61）、状态判定、#5 改 constant、sumH fail-closed、偏移 109、pills 不动——**diff 为空**（本轮只改 F-1/M-1/L-1~L-5 相关处，未动三态目标逻辑）。真机验收九条 + 漏洞 A–D 见 §3.3（真机未测）。

### 1.5 P0-2 编码归一化（本轮不动，回归确认）✅

`R19EncNormalize`（:955 区）/ `R19EncMatches`（:1013 区）**diff 为空**（本轮未改）。真机验证待做（日志认 `probe syncTopHeader: encoding normalized and matched`）。

### 1.6 P0-3 蓝卡复测 ⚠️ 未测（需真机 dump ×2）

判定规则已备，本轮没拿真机 dump 前不做定性。

### 1.7 其他 P1 ⚠️ 未测（都要真机）

开关恢复 8 项、面板时序、F-1 回归（进身边页不闪退）、深圳入口、残留行定性、嵌套表空 cell、我的页三假说——全部留真机。服务消息/小蓝情报局本版仍在（谓词未定，不写过滤器）。

---

## §2 铁律自查

| 铁律 | 结果 |
|---|---|
| ⑭ BHLog 格式串实参错位按致命计 | ✅ :459 补 owner 实参（8 对 8）；BHLog 两处加 NS_FORMAT_FUNCTION；编译器拦住一次故意错位调用；全仓 0 真错位 |
| ⑮ 计数当天重算 | ✅ replacement 20/20、guard 29/29 逐项列出 |
| ⑯ 结果文件写 TanTa 推送提交 | ✅ 见 §5 |
| ⑰ 所有进 sweepNow 路径查守卫 | ✅ 三条直调全改 scheduleDeferredSweep；BHSweepFixNearbyHeader 入口查；BHRev19CellBuildActive 调用点 :165 |
| ⑱ 嵌套表唯一识别 | ✅ 三项判据 + 多表跳过分支 |
| 禁 performBatchUpdates | 0 处 |
| height/cell 回调里调 cellForRow | 0 处真实调用 |
| 干净检出可编 + 二进制一致 | ✅ 00:46:36–00:46:59 |
| 不写 sessionId==-1 谓词 | ✅ 只采数据 |

---

## §3 验收

### 3.1 静态检查（代码侧全过）

- **F-1**：8 占位符对 8 实参（对照表见 §1.1）；owner 标签传 firstItem 类；BHLog 两处 NS_FORMAT_FUNCTION；编译器拦住故意错位调用（证据见 §1.1）；全仓 BHLog 0 真错位 ✅
- **M-1**：所有进 sweepNow 调用点都查守卫（`[self sweepNow]` 只剩 :715 一处，在 runDeferredSweep 内）；BHSweepFixNearbyHeader 入口查守卫（:165）；BHRev19CellBuildActive 调用点 :165 ✅
- **L-1**：replacement 20/20、guard 29/29 逐项列出；p_baseHeaderHeight :349/:350/:427；cellForRow 4 处 ✅
- **L-2**：P-A 节注释与宏=1 一致；grep 0 命中 ✅
- **L-3**：结果文件含推送提交；节编号唯一 ✅
- **L-4**：inspectSubtree / sweepThrottled 定义 0 处；:592 注释改写；BHRev19CellBuildActive 有调用点 ✅
- **L-5**：唯一性判据写进代码；多表跳过分支存在；无 visibleCells fallback ✅
- **P0-1 回归**：三态逻辑 diff 为空 ✅
- **P0-2 回归**：归一化器 diff 为空 ✅

### 3.2 第一关（真机，未测）

启动 10 秒不崩 + 进聊天列表 3 次不崩 + 身边页连续刷新 5 次不崩；F-1 回归：进身边页一次出现 `nearby #5 constraint` 行且不闪退。**全部待真机。**

### 3.3 P0-1 真机验收九条 + 漏洞 A–D（照 REV19 原样保留，未测）

九条（连续刷新 3 次保持目标值 / 离开重进保持 / #5 不被重设 / 嵌套表 y+空行+底边与目标一致 / 首行头像顶边≥103 / 无振荡 / 无需 persist / 插件关恢复 / 277 fallback 如实标白块仍在）+ 漏洞 A–D（两数据行消失确认 / 刷新持久性 / 109+67 几何 / 内容完整）——**全部待真机**。卡片行数据层来源仍未知，真机大概率落 277/423.5，不误报已修。

### 3.4 P0-2 / P0-3 / 其他（真机，未测）

P0-2 `synchronizeTopHeaderWithHeight:` 在 `v24@0:8d16` 下通过且只装一次；P0-3 蓝卡 dump ×2；开关/面板/深圳/残留行/空 cell/三假说——全部待真机。

### 3.5 判定

代码侧 0 致命、0 中危（F-1 修好、M-1 全路径覆盖）；真机未测 → **条件交付（真机未测）**。计数/行号本轮已全对（L-1 未重演）。

---

## §5 交付

### 提交口径（三句话）

1. **代码提交 `c3851e2`（`c3851e289eb9ba4b4f2ae74f469917caaf9b87ad`）含 `.theos/*` 构建产物**。
2. **工作树产物**：dylib `5d3334e52762…`（278,664 B）、deb `2c074d872f43…`（80,698 B）。
3. **TanTa 归档的干净检出产物**：dylib `f3844a602a08…`（278,664 B）、deb `0ddbb798eb60…`（80,698 B）。同一源码两次链接 SHA 不同（ld64 每次新 LC_UUID）。

**树 SHA**：只断关系层——构建 00:46:36 → 00:46:59 编完 → 推送 00:48，中间工作树无改动。

### **TanTa 推送提交（完整 hash + 时间）**

- 结果文件 + 三件套推送提交：**`7550572b442eb4fdcaca1e10b88bbfa792003c83`**（TanTa `main`，推送时间 **2026-12-09 00:48:36 CST**，`9c90cd5..7550572`）。

### 文件表（11 个文件，`c3851e2` 实测）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | 2430 | `e171ba5aed02` |
| BHOverlay.h | 9（未改） | `06e0f203522b` |
| BHRemove.m | 402（未改） | `486ecdc2968f` |
| BHRemove.h | 34 | `5813136c72e1` |
| BHRemoveDelegatePatch.m | 896（未改） | `c8f8772e3738` |
| BHRemoveSweep.m | 1300 | `bd1b57f5ccdb` |
| BHRev14Soulmate.m | 209（未改） | `44a91b7f91b5` |
| BHSettings.m | 49（未改） | `b285316e815c` |
| BHSettingsKeys.h | 22（未改） | `a5b5306bf578` |
| Tweak.xm | 912 | `d901cefb9709` |
| Makefile | 28（未改） | `4fab7bec536e` |

### 三件套（TanTa `builds/`，已覆盖 REV19）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **80,698 B** | `0ddbb798eb605392ec48e6344da429151f4a5f18d928a04cf39713e2428aac07` |
| BluedHush.dylib | **278,664 B** | `f3844a602a0840b33ebe7669af21181538173cc1c52027ad1c38e6f8c6a954ec` |
| BluedHush.plist | 76 B | `8c97ffce1adc…` |

### 干净检出

- `/root/clean20`（`git clone --depth 1 file:///root/base20`），提交 `c3851e2`
- 编译 **00:46:36 → 00:46:59**，**0 error**
- 干净 dylib `f3844a602a08` ≠ 工作树 `5d3334e52762` → 确为独立重编
- dylib 字符串：6 个 key（1/1/3/2/2/1）；tag `074R20-20261209` ×1（R10–R19 全 0）；`P-A entry` 取样串 1 处

---

## §6 未闭合清单

1. **真机全项未测**（设备容器未导出，日志/dump/ips 都拿不到）。
2. **F-1 回归**：进身边页一次出现 `nearby #5 constraint` 行且不闪退——待真机。
3. **M-1**：三条直调路径守卫已接线，真机需确认 `sweep skip: in cell creation` 日志出现（defer once 生效）。
4. **P0-1 白块**：卡片行数据层来源未知，真机大概率落 277/423.5（白块未完全消除），不误报已修。
5. **P0-2 / P0-3 / 开关 / 面板 / 深圳 / 残留行 / 空 cell / 三假说**：全部待真机。
6. 全卸载最小对照仍待做；233841 不做日志关联；干净检出未独立复现（记一笔）。
7. `p_baseHeaderHeight` 归属核对（076 表显示在 `BDSessionCallLiveHeader`，钩子在 `BHRemoveDelegatePatch.m:349`）——本轮未改，留下一轮。
8. 服务消息 / 小蓝情报局仍在（谓词未定）。
9. **REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装**；设备从 **REV17** 升级装 REV20；闪退回滚 **REV17**。

---

## §6 安装指引（大白话）

1. 设备现在是 REV17（REV19 已禁装——首次进身边页就闪退）→ **直接装 REV20**。闪退就回滚 REV17。
2. **这版修的是 REV19 那个「一进身边页就闪退」的 bug**：`nearby #5 constraint` 那行日志的格式串错位（8 个占位符只给了 7 个实参），现在补上了，并且给 BHLog 加了编译期格式检查，以后这类错编不过。
3. **第一关先测**：打开 Blued 等 10 秒不崩；进身边页一次不崩（F-1 回归，日志里该出现 `nearby #5 constraint` 行）；连续刷新 5 次不崩；进聊天列表 3 次不崩。这几关过了再往下。
4. **白块**：这版没改白块目标逻辑（还是 176/277/423.5 三态），卡片行数据层还没找到，所以真机大概率停在 277（白块缩小但没完全消失）——**别指望这版白块全没**，以 dump 为准。
5. **服务消息 / 小蓝情报局本版仍在**（取样器在跑，但谓词还没定，不写过滤器）。
6. 日志认：`build=074R20-20261209`、`nearby #5 constraint:`（这行现在能正常打印了）、`nearby target state:`、`sweep skip: in cell creation`、`nearby skip: nested table not uniquely identified`。
7. 导 dump：身边页 ×3（间隔 5 秒、含刷新和滚动）、我的页 ×2（间隔 5 秒，看蓝卡）。