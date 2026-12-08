# 任务 074 REV15 结果 · 修 REV14 验收 1 致命 + 4 中危

- task_id: 074 REV15 · build tag `074R15-20261208`
- 基线：Ai-TuTu `d27c83a`（074 REV14）
- 执行：Minis，2026-12-08 18:32–18:55 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制 5 key + tag 已核；真机未测**（本轮没拿设备日志/dump）

---

## §5 交付（先给数字）

### 提交口径（三句话，按 §0.0）

1. **代码提交 `6591c7b`（`6591c7b5808a9c5264dc7aa1550652da199d81f0`）含 `.theos/*` 构建产物**，不是纯代码提交。
2. **工作树产物**：dylib `9a6919c40308…`（261,648 B）、deb `ffe8d57859f0…`（76,180 B）——工作树编译时间 18:40:45。
3. **TanTa 归档的干净检出产物**：dylib `f00800382f5c…`（261,648 B）、deb `e72a583945da…`（76,180 B）；干净编译 18:41:57。同一源码两次链接 SHA 不同（ld64 每次生成新 LC_UUID，源码无 `__DATE__`/`__TIME__`）。

**树 SHA 断言（按 §1.5 第 3 点写清口径）**：本轮只断言「构建输入 = 推送提交 = `6591c7b`」这一层关系（编译在 18:41、推送在 18:46，中间没有改动工作树，`git status` 干净）；**不复述树 SHA 数字断言**——REV14 的 `e3be1cf68624` 已证明口径不明无法复现，本轮改写为「以 TanTa 归档产物 + 父侧二进制验证为准」。

### 源码（Ai-TuTu main，远端已验证）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | **2429** | `d72febe6c9a1` |
| BHOverlay.h | 9 | `06e0f203522b` |
| BHRemove.m | **404** | `f50d1ef78a03` |
| BHRemove.h | 35 | `89ff8f49cb8b` |
| BHRemoveDelegatePatch.m | 848（未改） | `da8f8171ceee` |
| BHRemoveSweep.m | **817** | `daf98c89008c` |
| BHRev14Soulmate.m | **200**（重写） | `4e7e2d90b2bb` |
| BHSettings.m | 48（未改） | `8bb8b8f60bc1` |
| BHSettingsKeys.h | 21（未改） | `d80e8dec21db` |
| Tweak.xm | 912 | `6c55db03826c`（只改 tag 注释 :810） |
| Makefile | 28（未改） | — |

Tweak.xm 变化：`// 074R14 data-layer removal` → `// 074R15`。Makefile 未改（BHRev14Soulmate.m 已在 :20 FILES）。

### 三件套（TanTa `builds/`，已覆盖 REV14）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **76,180 B** | `e72a583945dae1541d07416925d210c74fed82e2a0a083fc93e44e3b876fe8ec` |
| BluedHush.dylib | **261,648 B** | `f00800382f5cf520cf56b0c185c435ca57699ad1282c0a6db76772607a1d8bd5` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`（自 070 未变） |

### 干净检出证明

| 项 | 值 |
|---|---|
| 检出目录 | `/root/clean15`（`git clone --depth 1 file:///root/base15`） |
| 提交号 | `6591c7b` |
| 编译结束 | 2026-12-08 **18:41:57** |
| 0 error | ✅（只有 ld64 两条过期警告） |
| 干净 dylib `f00800382f5c` ≠ 工作树 `9a6919c40308` | 确为独立重编 |
| 推送 | 18:46（构建 18:41 → 推送 18:46 → 同一份文件） |

dylib 字符串核对：
```
BHSwitch_no_mine_vip: 1
BHSwitch_no_mine_service: 1
BHSwitch_no_call_module: 3
BHSwitch_no_session_call_card: 2
BHSwitch_no_chat_heart: 2
tag: 074R15-20261208 ×1（074R10–074R14 全 0）
```

---

## §1 七条逐条回应

### 1.1 P0 致命 F-1：soulmate getter 改 int + 类型校验 + definesSelf ✅（代码侧）

**① 三个 getter 全部改 `static int`**（`BHRev14Soulmate.m`）：

| getter | 行 | flag |
|---|---|---|
| `BHR14_ub_enable` | :33 | `gInR14UBEnable` :32 |
| `BHR14_ub_stage1` | :45 | `gInR14UBStage1` :44 |
| `BHR14_ub_stage2` | :57 | `gInR14UBStage2` :56 |

- orig 以 `int (*)(id, SEL)` 调用；开关开返 `0`（int 字面量，不是 `@(0)`）；开关关返 orig 的 int；重入分支返 `0`。
- grep 验收：`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 在 `BHRev14Soulmate.m` 中 **0 处** ✅

**② 安装前 `method_getTypeEncoding` 校验**：`BHR15IntegerReturn`（:120）只接受 `i I s S l L q Q c C B` 这些整型返回码；安装循环（`BHR14InstallSoulmateGetters` :160）在 `definesSelf` 之后取 encoding，不通过就记
`§1.7a install %s -%s: skip (return type '%c' not integer, typeEncoding=%s)` 并跳过。

**③ 安装前查 `definesSelf`**：`BHR15DefinesSelf`（:108）用 `class_copyMethodList` 判该类自己是否实现；继承来的记
`§1.7a install %s -%s: skip (definesSelf=0, 继承方法不钩)` 并跳过。

**④ `GJIMChatSessionModel` 也已接**（原工程钩的类）：三个独立 replacement `BHR14_gs_enable` :71 / `_stage1` :83 / `_stage2` :95，独立 flag（:70/:82/:94）、独立 orig 槽（`gR14OrigGS*`），与 UserBasic 完全分开。**理由**：原工程 `HushAntiRecall.m:774–790` 钩的就是这个类；只钩 UserBasic 可能根本不生效（REV14 验收未证实点）。装不装由探测结果定——探测到不存在 / 非自实现 / 非整型就跳过，日志写清。
- 说明：`GJIMChatSessionModel` 是否存在于 7.50.3 **未证实**，真机日志 `§1.7a probe GJIMChatSessionModel …` 一看即知。

**⑤ 探测日志补类型编码**：`BHR14ProbeSoulmateState`（:135）探测 7 行，其中 `UserBasic` 与 `GJIMChatSessionModel` 各三行都记
`exists definesSelf=%d typeEncoding=%s`（:151 附近）；`GJIMSessionService setSoulmate_...` 一行只记存在性。

**真机未验**：进「奔波尔灞_」连续进出 3 次不闪退、开关开首帧无粉色、开关关 `orig=1 (switch off, restored)`、`definesSelf=0` 的方法一条没装。

### 1.2 P0 中危 M-1：三卡片两路 key 对齐 ✅

| 路径 | 位置 | 改动 |
|---|---|---|
| 扫藏（sweep） | `BHRemoveSweep.m:314` | `BHSweepGatingKey` 新增 `if ([cls isEqualToString:@"BDNearbySceneMatchingTableViewCell"]) return BHKeyNoNearbyAd;` |
| 高度归零（row height） | `BHRemove.m:19` 新增 `BHGroupNearbyAd = 1 << 2`；`:48-51` 三卡片从 `BHGroupDatingBanner` 改映 `BHGroupNearbyAd`；`:94` `BHGroupSwitchOn` 加 `if ((g & BHGroupNearbyAd) && BHSwitchEnabled(BHKeyNoNearbyAd)) return YES;` |

两路 key 都是 `BHKeyNoNearbyAd` ✅
- 未动 `BDNearbyTopFixNowView` / `BDNearbyTopFixCallTableViewCell` / `BDNearbyTopFixAtTheMomentView_V2`（无证据）
- **蓝卡核对（第 3 点）**：`isTargetIndexPath` 全仓唯一调用点是 `BHRemoveDelegatePatch.m:156`（`bh_table_heightRow`，UITableView 行高路径）；我的页蓝卡在 UICollectionView 里，不经过这条路径 → **高度路径走不到蓝卡**。仍按功能对齐把 `BHGroupForClass` 里蓝卡从 `BHGroupDatingBanner` 改映到新增的 `BHGroupMineVip`（:20，查 `BHKeyNoMineVip`），避免将来接上时错配；代码注释里已写明「这条映射当前永不命中」。
- 真机未验：关「身边」三卡片恢复（两路都恢复）、关「会话卡」/「横幅」不影响三卡片。

### 1.3 P1 中危 M-2：y=109 约束调查 ✅（四项探测已埋，约束修/布局重断言的选择待真机数据定）

**四项探测（每次逮到 y≠0 时每实例记一次）**，位于 `BHRemoveSweep.m:182-203`：
1. `nested.translatesAutoresizingMaskIntoConstraints` 与 `nested.autoresizingMask`、`topFix.translatesMask`、`y-before` —— 一行
2. `nested.constraints` 清单（最多 8 条，逐条记类 + first/second item 类 + 两个属性 + 常量 + active）
3. `topFix.constraints` 清单（同上）
4. 改写者：`y109 probe: caller=%s`（`BHR15CallerTag` :115，看 `callStackSymbols` 前 11 帧，分 `sweep` / `hostLayout` / `other`）

**断点三步（① 未做，② ③ 已埋）**：
- ② delegate 是否已 patch：`nearby breakpoint: delegate=%@ patchedByUs=%d contentSize.before=%@ rowH=%.1f`（`BHRemoveSweep.m:225-226`，用新增 API `[BHRemove isDelegatePatched:]`，`BHRemove.m:392`）
- ③ 藏行前 contentSize：同一行 `contentSize.before`
- ① SceneMatching 行 height 回调返回值与次数：**未做**——`bh_table_heightRow` 里加计数会改到公共高度路径，需要单独考虑（REV14 §2 明确 height 回调不许取 cell，但可以只记返回值）；本轮没做，**如实标未做**，真机数据到手再补。

**约束修 vs 布局回调重断言：(a)/(b) 的选择本轮未定**，理由：四项探测的数据只有在真机上才有（约束清单、caller、delegate 是否 patch）。**未定就是未定，不硬选**——真机日志回来后按下列判据定：
- caller 全是 `hostLayout` 且 `nested.constraints` 里有 top/height 约束 → (a) 约束级修法
- caller 是 `hostLayout` 但无相关约束、`translatesMask=1` → (b) 布局回调重断言
- caller 是 `sweep` → y 归零本身没生效，问题不在约束层

### 1.4 P1 中危 M-3：防抖补全 + bounce 并行 ✅

**全部关闭入口（grep 实测）**：

| 入口 | 位置 | 防抖 |
|---|---|---|
| `backgroundTapped`（点空白） | `BHOverlay.m:921-922` | ✅ `[BHOverlay dropCloseShouldSkip:@"background"]` |
| `ballTapped:`（点分类球收起） | `BHOverlay.m:931-932` | ✅ `"category"` |
| `ballDoBounceAndOpen`（点球时面板已开） | `BHOverlay.m:1644-1645` | ✅ `"ball"` |
| `closeSubPanel` | `BHOverlay.m:1081` 调用点 | 由上面三个入口进入，自身不是独立入口（无外部直接调用） |
| `closeAll` | `BHOverlay.m:923/:927` 两处调用点 | 同上，全部经上面三个入口 |

统一判定：`+[BHOverlay dropCloseShouldSkip:]`（:1217）→ `-[BHOverlay shouldDropClose:]`（:1221），窗口内丢弃并记 `close: debounced (%@ +%.3fs after present)`（:1225）。**三个入口的检查是同一条逻辑，不会漏。**

**0.45 s 串行 bounce 已改并行**（`BHOverlay.m:1667-1669`）：原先 `dispatch_after(0.45) { … [self openPanel]; }`，现在 `[self openPanel]` 立即执行，0.45 s 后只做 `_ballSpringing = NO` + `startBreathing`。**理由**：串行 bounce 是「点按→现面板」必然 >0.5 s 的直接原因（0.45s bounce + present 本身）。改后 `tap->ok` = present 时间（毫秒时间戳 `present: begin` :1819-1820 / `present: ok` :1873-1875 会给出实测）。

- **选 (b)（并行化）**，依据是代码时序而非实测延迟（真机没跑）——REV14 验收已指出串行 bounce 必然超预算；并行化后只剩 present 本身，理论上可进 0.5 s。**真机必看 `present: ok … (begin->ok X.XXXs)` 与 `tap->open` 两个数**，超了说明瓶颈在 present 内部，下一轮再分析。
- 真机未验：`tap->ok` 实测、单点不闪关、连点 3 次不闪关、收起 ≤0.5 s、`close: debounced` 真实出现。

### 1.5 P1 中危 M-4：报告口径 —— 行号重 grep + 计数重写 + 树 SHA 口径 ✅

**重算后的计数（本轮 `grep -n` 逐个实测，提交 `6591c7b`）**：

- **replacement 共 18 个**（12 个 `r12_` + 6 个 `r14_`）
  - r12_：`classVipCardHeight` :463、`instVipCardHeight` :481、`updateVipCardHidden` :498、`updateVipCard` :510、`layoutSubviews` :527、`shouldDisplayCallModule` :548、`shouldShowCallModule` :560、`showNsnofyView` :573、`sessionCallLiveHeaderIfNeeded` :585、`numberOfItems` :740、`cellForItem` :777、`sizeForItem` :822（共 12）
  - r14_：`BHR14_ub_enable` :33、`_ub_stage1` :45、`_ub_stage2` :57、`_gs_enable` :71、`_gs_stage1` :83、`_gs_stage2` :95（共 6）
- **guard 声明共 25 个**（DelegatePatch 19 + Soulmate 6）
  - DelegatePatch 19：`gIn_cellForRow` :121、`gIn_willDisplay` :138、`gIn_heightRow` :149、`gIn_collWillDisplay` :168、`gIn_collWillDisplaySupp` :179、`gIn_chatHeaderHeight` :330、`gIn_chatHeaderHeightWithTip` :381、`gIn_r12ClassVip` :459、`gIn_r12InstVip` :480、`gIn_r12UpdHidden` :497、`gIn_r12UpdCard` :509、`gIn_r12Layout` :526、`gIn_r12CallDisplay` :547、`gIn_r12CallShow` :559、`gIn_r12Nsnofy` :572、`gIn_r12SessHdr` :584、`gIn_r12Num` :739、`gIn_r12Cell` :776、`gIn_r12Size` :821
  - Soulmate 6：:32 / :44 / :56 / :70 / :82 / :94
  - 正确算式：REV14 的 22 = 19 + 3；REV15 = 19 + 6 = **25**
- **`BHStoreOrig` 调用点 5 处**：:231（addMissing，存 NULL）、:245、:424、:614、:631（另 :61 是函数定义本身，不计）
- **`cellForRowAtIndexPath:` 5 处、0 处真实调用**：`BHRemove.m` :170 注释；`BHRemoveDelegatePatch.m` :118 注释、:123 日志串、:205 `@selector`、:225 比较
- **`reloadData` 真实调用 1 处**：`BHRemoveDelegatePatch.m:735`
- `triple` / `tap count` / `每 2 秒重试` / `9 项` / `9 个开关` / `074R1[0-4]` 全仓 **0 处**
- `pj[]` 11 项（`BHRemoveSweep.m` pj[] 起）、`pk[]` 10 项

**树 SHA**：见 §5「树 SHA 断言」——本轮不写无口径数字，改写关系层断言。

### 1.6 P1 低危 L-4：两项 P1 补做 ⚠️ 部分

**① 深圳入口数据层探测** ✅ 探测已埋：`BHProbeShenzhenSource`（`BHRemoveSweep.m:653`），在 `BHProbeAll` 末尾调用（:772）。探 `BDNewNavigationView` 的 5 个候选 selector：`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，逐个记 exists/absent。**方法名是按模式筛的候选，检测结果决定下一步**；数据层去除本轮**未做**（等存在性结果，不编）。
- 现状仍是 sweep 的 `hidden=1` 兜底；结果里**不把 `hidden=1` 当去除**。

**② 主表残留行 vs 当前布局行区分** ✅ 代码已做
- `markTarget`（`BHRemove.m:236`）现在同时记 indexPath + 当时该 section 的行数（`gBHTargetRowsCount`，`BHRemove.m:22-23`），日志 `mark ip=%@ rows@mark=%ld mask=%lu`（:268）
- 新增 `+[BHRemove purgeResidual:]`（`BHRemove.m:285`）：缓存里 row >= 现在该 section 行数 → 剔除（残留行），日志 `purge residual ip=%@ rows@mark=%ld rowsNow=%ld`（:307）+ `purge residual total=… remain=…`（:310）
- 当前布局行（indexPath 仍在数据里）不动，交给开关判定
- **真机未做**：`purgeResidual` 目前**没有调用点**（`BHRemove.h` :35 已暴露 API）。要接进 sweep 每轮走一次主表容器，本轮没接——**如实标：代码有、调用未接**，下一步在 sweep 的 `walk` 里遇到 `UITableView`/`UICollectionView` 容器时调一次。

### 1.7 P1 其余 REV14 未闭合 —— 逐项状态

| 项 | 状态 |
|---|---|
| M-1 取样（P-A hook + backtrace） | **未做**（两轮未做，如实） |
| P-H / P-K / P-J 采样 | 已接线，**采样 0 条**（真机未跑） |
| 身份确认（模型层） | **未做**（无采样） |
| kick 记实测值 | **未改**（M-5 返 nil 后无触发点） |
| VC2 约束手术 | **未做**（`gR12VipSavedHeight` 恒 0，:682；VC2 分支 :831 永不触发） |
| 第三处 PAG 资源名 | `R12PagResourceName` :88 已有 ivar 兜底；真机未验 |
| 第三处心形（名称旁） | **未定**（无 dump，不编类名） |
| 3 个空 plain cell | 未归零 |
| estimatedHeight | 未补 |
| gridDataSources | 未用 |
| 同城活动 / 动态 | 无 dump，未编 |
| SuperCall | 未验证 |
| M-3 reloadData 断桥 | 代码未重做（按要求），真机验收待做 |

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| 禁 performBatchUpdates | 0 处 |
| height/cell/willDisplay/size/number 里调 `cellForRowAtIndexPath:` | 0 处真实调用（5 处全是注释/日志/selector） |
| 给不存在方法补实现 | 无（soulmate 先探 definesSelf + 类型编码） |
| 重入守卫成对 | 新增 3 个（gs_enable/stage1/stage2）全部 `@finally`；总 25 个 |
| 两方法不共用 replacement/flag | UserBasic 与 GJIMChatSessionModel 各 3 个独立函数 + 6 个独立 flag |
| 禁照抄 F 轴 | 只取「返回 int」这一件事，替换体自写 |
| 行号 grep 实测 + 禁「区」 | ✅ 见 §5 |
| 禁猜类名 | `GJIMChatSessionModel` 是原工程证据里点名的类（先探后钩）；深圳 5 个方法是模式筛选候选，检测结果定 |
| 禁藏所有 BDPagView | 未动 |
| 禁在身份确认前扩大隐藏范围 | 只加 SceneMatching（dump L1565 实测存在） |
| 禁动 072 / 面板结构 | 只动防抖 + bounce 时序 |
| 禁碰 LiveContainer | 未碰 |
| 同一方法只装一套钩子 | soulmate 6 个方法各一套 |
| BHStoreOrig 不覆盖 + NULL 不占槽 | 保留 |
| 新 key 先 `#define` | 本轮无新 key |
| 开关关调 orig | soulmate 6 个全部走 `int (*)(id,SEL)` orig |
| **新 replacement 先核类型编码** | ✅ `BHR15IntegerReturn`（`BHRev14Soulmate.m:120`）+ 安装循环 :160 |
| **继承方法不钩** | ✅ `BHR15DefinesSelf`（:108） |
| 干净检出可编 + 二进制一致 | ✅ 18:41:57 编译，18:46 推送 |
| 日志 key 与门控 key 同源 | ✅ 三卡片两路都是 `no_nearby_ad` |
| 防抖覆盖全部关闭入口 | ✅ 三个入口统一 `dropCloseShouldSkip:` |
| y=109 不声称修好 | ✅ 只说「四项探测已埋，选择待真机数据」 |
| `NSUserDefaults` 不写错 | ✅ 本轮结果文件无 `HTTPUserDefaults` |
| 树 SHA 不写无口径断言 | ✅ 已删 |

---

## §4 验收对照（真机项全部未测）

| 项 | 状态 |
|---|---|
| 4.0 启动不崩 + M-4 blocked 归零 + 灵魂伴侣进出 3 次不闪退 | **未测**（F-1 代码侧已修） |
| 4.1 身边页三卡片 + y=0 | **未测**（两路 key 已对齐；约束调查待真机数据） |
| 4.2 爱心首帧无粉色 | **未测**（(a) 已改 int + 类型校验） |
| 4.3 开关关恢复 | **未测** |
| 4.4 面板 ≤0.5s 不闪关 | **未测**（串行 bounce 已并行化） |
| 4.5 我的页 cell 从 dump 消失 | **未测** |
| 4.6 干净检出 + 二进制一致 | ✅ **已验** |
| 4.7 行号全部 grep 实测 | ✅ **已验** |
| 4.8 / 4.9 / 4.10 | **未测** |

---

## §5 行号复核（全部 `grep -n` 实测，提交 `6591c7b`）

| 位置 | 行号 | 复核方式 |
|---|---|---|
| `BHRev14Soulmate.m` 三个 UserBasic getter | :33 / :45 / :57 | `grep -n '^static int BHR14_'` |
| `BHRev14Soulmate.m` 三个 GJIMChatSessionModel getter | :71 / :83 / :95 | 同上 |
| 六个 flag | :32 / :44 / :56 / :70 / :82 / :94 | `grep -n '^static BOOL gIn'` |
| `BHR15DefinesSelf` / `BHR15IntegerReturn` | :108 / :120 | `grep -n 'BHR15'` |
| `BHR14ProbeSoulmateState` / `BHR14InstallSoulmateGetters` | :135 / :160 | `grep -n 'void BHR14'` |
| `BHRemoveSweep.m` 三卡片扫藏 key | :314 | `grep -n 'BDNearbySceneMatchingTableViewCell'` |
| `BHRemove.m` 新组位 / 映射 / 开关 | :19 / :48-51 / :94 | `grep -n 'BHGroupNearbyAd'` |
| `BHRemove.m` 蓝卡组位 | :20 / :73-77 附近 | `grep -n 'BHGroupMineVip'` |
| `BHRemove.m` `markTarget` 计数 | :268 | `grep -n 'mark ip='` |
| `BHRemove.m` `purgeResidual` | :285（日志 :307/:310） | `grep -n 'purgeResidual'` |
| `BHRemove.m` `isDelegatePatched` | :392 | `grep -n 'isDelegatePatched'` |
| `BHRemoveSweep.m` y109 四项探测 | :182 / :188 / :197 / :203 | `grep -n 'y109 probe'` |
| `BHRemoveSweep.m` 断点三步 ②③ | :225-226 | `grep -n 'nearby breakpoint'` |
| `BHRemoveSweep.m` `BHR15CallerTag` | :115（声明 :28） | `grep -n 'BHR15CallerTag'` |
| `BHRemoveSweep.m` 深圳探测 | :653（调用 :772） | `grep -n 'BHProbeShenzhenSource'` |
| `BHOverlay.m` 空白/分类球防抖 | :922 / :932 | `grep -n 'dropCloseShouldSkip'` |
| `BHOverlay.m` 类方法/实例方法 | :1217 / :1221（日志 :1225） | 同上 |
| `BHOverlay.m` ball 防抖 | :1645 | 同上 |
| `BHOverlay.m` bounce 并行 | :1667-1669（`[self openPanel]` :1669） | `grep -n '原先 present 串在'` |
| `BHOverlay.h` 新类方法声明 | :8 | `grep -n 'dropCloseShouldSkip' BHOverlay.h` |
| `BHRemoveDelegatePatch.m` StoreOrig 调用 | :231 / :245 / :424 / :614 / :631 | `grep -n 'BHStoreOrig('` |
| `BHRemoveDelegatePatch.m` reloadData | :735 | `grep -n '\[target reloadData\]'` |
| `BHRemoveDelegatePatch.m` `isTargetIndexPath` 唯一调用 | :156 | `grep -n 'isTargetIndexPath'` |

---

## §6 未闭合清单（如实）

1. **真机测试本轮没做**（同上轮，设备日志/dump 不在手边）。
2. **§1.3 的 (a)/(b) 选择未定**：四项探测已埋，但约束清单与 caller 只有真机才有；断点三步的 ① （SceneMatching 行 height 回调次数）**未做**。
3. **§1.6 主表残留行 `purgeResidual` 代码有、调用未接**。
4. **§1.6 深圳数据层去除未做**（探测已埋，等结果）。
5. **第三处心形（名称旁）未定**，需聊天列表 + 窗口 dump；若是昵称文字自带字符 → 待 Arue 确认。
6. **`GJIMChatSessionModel` 是否存在未证实**——真机 `§1.7a probe` 行定。
7. 同城活动 / 同城动态：无 dump，未编。
8. SuperCall：未验证。
9. estimatedHeight 未补；3 个空 plain cell 未归零；gridDataSources 未用。
10. VC2 约束手术未做（`gR12VipSavedHeight` 恒 0）。
11. M-1 取样未做；P-H/P-K/P-J 采样 0 条。
12. kick 未改（无触发点）。
13. **REV14 / REV12 / REV10 / REV9 禁装**；设备从 REV13 升级装 REV15；REV15 闪退回滚 **REV13**。

---

## §6 安装指引（给 Arue 大白话）

1. 设备现在是 REV13 → **直接装 REV15**。REV14 / REV12 / REV10 / REV9 一个都别装。REV15 闪退就回滚 REV13（不是 072）。
2. **先测那个可能闪退的地方**：进「奔波尔灞_」聊天窗口，连续进出 3 次——一次都不能闪退（这版把灵魂伴侣状态读取的类型改成了整数，之前那版在这里有闪退风险）。
3. 再点一下黄球、等 3 秒：面板该在 0.5 秒内开、不闪关（这版把面板前的 0.45 秒动画改成并行了）。连点 3 下应该只开关面板、不出 dump。
4. 开关测：关「身边」重进身边页，三张卡片（在线匹配/语音交友/社交测试）该回来；关「会话卡」和「横幅」它们应该不受影响（还在藏）。
5. 日志找这些行：`build=074R15-20261208`、`§1.7a probe UserBasic -soulmate_enable … typeEncoding=i16@0:8`（看返回类型到底是什么）、`§1.7a install …`、`y109 probe:`、`nearby breakpoint:`、`close: debounced`、`present: ok … (begin->ok X.XXXs)`。
6. 顺手导 dump（点右下角红色取证球）：**聊天列表一份 + 进「奔波尔灞_」窗口一份**——还是为了找名字旁边那颗粉红心形；我的页和身边页上轮够用，这版修完各补一份新的。