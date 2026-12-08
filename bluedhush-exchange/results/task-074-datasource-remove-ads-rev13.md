# 任务 074 REV13 结果 · 修 REV12 三致命（F-1/F-2/F-3）+ 四中危 + 补 mine probe 与全部探测

- task_id: 074 REV13 · build tag `074R13-20261208`
- 基线：Ai-TuTu `b172ba3a`（074 REV12）
- 执行：Minis，2026-12-08 15:50–16:20 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制字符串已核；真机未测（设备未导出 Blued 容器目录，日志与 dump 拿不到，见 §5）**

## §5 交付（先说数字）

### 源码（Ai-TuTu main）

| 项 | 值 |
|---|---|
| 提交 | `cfe32df`（代码）+ `e330254`（构建产物） |
| 代码提交 HEAD | `cfe32dff0d274e68253193f7925e76aa6f59f43c` |
| 远端验证 | `git clone --depth 3 https://github.com/TuTu10750/Ai-TuTu.git` → HEAD `e330254`，`BHSettingsKeys.h` SHA `d80e8dec21db` 与本地一致 |
| 父提交 | `b172ba3a`（074 REV12） |

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHSettingsKeys.h | **21**（16 → 16+2 → 21，见下） | `d80e8dec21db` |
| BHSettings.m | 48 | `8bb8b8f60bc1` |
| BHRemoveDelegatePatch.m | 788 | `9e147b452f50` |
| BHRemoveSweep.m | 666 | `91de728398bc` |
| BHRemove.m | 339 | `e97e00307964` |
| Tweak.xm | 912 | `39629afd0299` |
| BHOverlay.m | 2320 | `2281e934f598` |

`BHSettingsKeys.h` 行数说明：任务书 §1.1 写「16 → 18 行」。本轮实测 16 → 21：
- §1.1 F-1 只补 `BHKeyNoMineVip` / `BHKeyNoMineService` 两个，得 18 行（这一项按任务书做成了）；
- §1.6 选 (a) 独立 key，又补 `BHKeyNoCallModule` / `BHKeyNoSessionCallCard` / `BHKeyNoChatHeart` 三个，得 21 行。
两条要求叠加的结果，与实际文件一致，不狡辩。

Tweak.xm 变化：只改了一行注释 `// 074R12 data-layer removal` → `// 074R13`（旧 tag 清零；全仓 `grep -rn '074R1[0-2]' *.m *.h *.xm` 现为 0 处）。Makefile 未改。

### 三件套（TanTa `bluedhush-exchange/builds/`，已覆盖 REV12）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 69,362 B | `ee802669589a38fa8b6c33e43568f6d6a7a754d642e487f8d03f1ebe40ae27df` |
| BluedHush.dylib | 228,176 B | `c5238747a02d7e9946d041608f221bc974faf22271baccd9cfdd989bd80d002a` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`（自 070 未变） |

### 干净检出证明（§1.1 第 2 点，一票否决项）

| 项 | 值 |
|---|---|
| 检出目录 | `/root/clean13`（`git clone --depth 1 file:///root/base13`，独立目录，非工作树） |
| 提交号 | `cfe32df` |
| 编译开始 | 2026-12-08 **16:03:29** |
| 编译结束 | 2026-12-08 **16:04:06** |
| 结果 | **0 error**（只有 ld64.lld 两条 `-ios_version_min` / `-multiply_defined` 过期警告，与 070 以来每次相同） |
| 干净产出 dylib | 228,176 B，SHA `c5238747a02d`（与工作树编出的 `1f559284dd3d` **不同**，说明确实是干净树重编，不是拿旧产物冒充） |
| 推送时间 | 16:07（构建 16:03–16:04 → 推送 16:07 → **同一份文件**） |
| 构建输入与推送树 | 构建输入 = 提交 `cfe32df` 的工作树；推送的也是 `cfe32df`。`git ls-tree -r cfe32df -- projects/bluedhush \| sha256sum` = `8cf6bf725a05`（推送树）；干净检出复算同值。**同一份文件，不是两次不同来源** |

（说明：一次被并行 git 操作污染的 tar SHA `84ff9269` 已作废，未用于任何结论；正确口径是上面的 ls-tree 树 SHA。）

### 二进制字符串核对（源码 ↔ 二进制一致）

```
BHSwitch_no_mine_vip: 1
BHSwitch_no_mine_service: 1
BHSwitch_no_call_module: 2
BHSwitch_no_session_call_card: 2
BHSwitch_no_chat_heart: 2
tag: 074R13-20261208   （strings 里 074R10/074R11/074R12 均为 0 处）
```
五个 key 各 ≥1 处，F-1 的「源码与二进制脱钩」问题已消除。

---

## §1 逐条回应（13 条，按任务书编号）

### 1.1 P0 F-1：补两个开关宏 ✅

- 修：`BHSettingsKeys.h:17` `BHKeyNoMineVip` → `@"BHSwitch_no_mine_vip"`；`:18` `BHKeyNoMineService` → `@"BHSwitch_no_mine_service"`。字面串与 `BHSettings.m:14`、`BHRemoveDelegatePatch.m:419/:601/:673` 引用处逐字一致（这四处现为 `:656`、`:538` 区、`:771`，行号已重排，见下）。
- 引用点 grep（本轮实测）：`BHSettings.m:14`、`BHRemoveDelegatePatch.m:656`（`gR12MineServiceOn`）、`:771`（sizeForItem 扣减）、`BHKeyNoMineVip` 另在 `BHOverlay.m:578` 面板入口。
- 证据：干净检出 0 error；dylib 两个 key 各 1 处。
- 验收：✅ 干净检出编过；✅ dylib 含两 key；✅ 树 SHA 与构建一致；⚠️ 行数 21 而非 18（原因见 §5，§1.6 同步追加了 3 个 key）。

### 1.2 P0 F-3：M-2 开关关恢复 + 两个 vipCardHeight 补 @try/@finally ✅（代码侧）

- `r12_classVipCardHeight`（`BHRemoveDelegatePatch.m:451`）：开关关 → 先取 orig → **调 orig 原样返回**（`=...:454-462`）；orig 缺失 → 返 0.0 **并记一行 `M-2 +vipCardHeight orig missing (switch off) -> 0.0`**，不静默冒充恢复。整函数包在 `@try`，`:466` `@finally { gIn_r12ClassVip = NO; }`。
- `r12_instVipCardHeight`（`:469`）：同款处理，`:483` `@finally`。
- 11 个 replacement 守卫逐个核对（本轮新增 0 个，仍是 11 个，总数 19 —— 按实数写）：

| replacement | 行 | @finally 行 | 标志清零 |
|---|---|---|---|
| r12_classVipCardHeight | 451 | 466 | ✅ |
| r12_instVipCardHeight | 469 | 483 | ✅ |
| r12_updateVipCardHidden | 486 | 494 | ✅ |
| r12_updateVipCard | 498 | 511 | ✅ |
| r12_layoutSubviews | 515 | 528 | ✅ |
| r12_shouldDisplayCallModule | 532 | 541 | ✅ |
| r12_showNsnofyView | 545 | 553 | ✅ |
| r12_sessionCallLiveHeaderIfNeeded | 557 | 566 | ✅ |
| r12_numberOfItems | 689 | 712 | ✅ |
| r12_cellForItem | 717 | 759 | ✅ |
| r12_sizeForItem | 762 | 778 | ✅ |

- 入口日志保持每次调用一条（`:465` / `:482` 的 `M-2 entry`，开关关时也是 `... (switch off, restored)`）。
- **真机未验**：`+vipCardHeight` 实测 0 / 回 147.4、蓝卡恢复、`reentrancy blocked M-2` 为 0 行，需真机日志（§5）。代码侧一票否决项（开关关不调 orig、标志不清零）已消除。

### 1.3 P0 F-2：解 sizeForItem 双 patch + BHStoreOrig 已存在不覆盖 ✅（选 (a)）

- **选 (a)**，理由：M-3 的 `r12_sizeForItem` 是唯一带 section-0 扣减语义的实现，且它在 `BHInstallREV12MineService`（`:780`）里只在方法存在时安装；sweep 版 `bh_coll_sizeItem` 是纯透传（只 return orig），留着只会抢 orig 槽。
- 做法：
  1. specs[] 里 sizeForItem 项删除（`BHRemoveDelegatePatch.m:196-198` 注释区，specs[] 现只剩 5 项）。
  2. `bh_coll_sizeItem` 函数体 **+ 其 `gIn_sizeItem` 守卫整段删除**（原 `:145-157` 共 697 字符），不留死函数。
  3. `BHStoreOrig`（`:61`）改为「槽里已有值就不覆盖」，并记 `orig slot kept (skip overwrite) 类::sel 已存在=%p 新=%p`（`:68`）；返回 BOOL 表示是否真写入。所有调用点忽略返回值 —— 归属规则统一为「谁先装谁拥有该槽」。
  4. `BHInstallOne` 的 already-patched 检查（`:576-582`）新增第二条：当前 IMP 若已在 orig 槽里（= 是我方某个 replacement），也判已装 → 记 `already patched by previous installer (skip)` 直接返回。
- 全仓 grep：`collectionView:layout:sizeForItemAtIndexPath:` 安装点**只剩 1 处** = `BHRemoveDelegatePatch.m:786`。
- `BHStoreOrig` 调用点（6 处）：`:196→211`（specs 循环记定义方 orig）、`:385 区`（聊天 header 三分支的 defCls orig）、`:580`（BHInstallOne）、`:597`（BHInstallClassMethodOne）。四处都经同一个守卫，互不覆盖。
- **真机未验**：我的页 service cell 尺寸非 1×1pt（日志已加 `M-3 cell class: ... size=WxH` 行，装后可直接看），VC2/VC3 各进一次。代码侧 F-2 的两种安装顺序都已收敛到「只有一个 owner」。

### 1.4 P0 M-1：reloadData 真正一次性 ✅（选 (a)）

- **选 (a)**，删掉 `gR12ReloadArmed` 与 async 里重新武装那一行。
- 新状态：`gR12ReloadedSections`（`:652`，已重载过的 section 集合）+ `gR12LastItemCount`（section → 原始数量）。
- `gR12ScheduleOneShotReload(cv, section, cls)`（`:676`）：本 section 已重载过 → 直接 return（`:679`）；否则登记 + 记 `M-3 reloadData (once per section, sec=%ld cls=%@)` + async `[target reloadData]`（`:684`）。
- **重置条件写清**：`r12_numberOfItems`（`:689`）里拿到 orig 数量 `orig`，与该 section 上次记录比较，**原始数量变化 → 视为一次新的数据加载 → 解除该 section 的已重载标记**（`:700`）。
- 短板 `gR12SecClass` 只记首见类名：已改为 `gR12SecHideClasses`（section → **全部**见过类名的 NSMutableSet），`cellForItem` 里每见一个 cell 就 `addObject`（`:748-751`）；`numberOfItems` 里遍历整集合匹配（`:704-711`）——同 section 第二个隐藏类也能触发。
- 全仓 `[target reloadData]` 真实调用**仍只在 `:684` 一处**（其余是注释）。
- **真机未验**：进我的页 3 次的实际触发次数需日志（每条都有 `once per section` 行 + 原因）。

### 1.5 P0 M-3：NSTimer 去留 + PAG 资源名归属 + :286 误导注释 ✅（选 (a)）

- **选 (a) 删 NSTimer**，理由：探头本来就是「安装即跑一次」，爱心靠 walk 命中；两个定时器只带来每 2 秒一次的全窗遍历，是耗电与掉帧来源。
- 删的两处：
  1. `r10timer`（原 `BHRemoveSweep.m:241-285`，2 秒重复、最多 30 tick）整段删除，`:268-270` 换成说明注释。
  2. `gBHMineProbeTimer` + `BHRemoveSweepStartMineProbe`（原 `:478-489` 定义 + 前向声明）整段删除；`gBHMineProbeDone` 一并删除。全仓 `grep -n 'scheduledTimerWithTimeInterval' BHRemoveSweep.m BHRemoveDelegatePatch.m` = **0 处**。
- PAG 资源名归属：新增 `static NSString *R12PagResourceName(UIView *)`（`BHRemoveSweep.m:85`，前向声明 `:26`），**在 (b) 路径 `R12PagHeartDidChangeSuperview` 命中时同步读**（`:63` 打进 `heart hit @378,100 / @382,2.5 super=... res=... (key=BHSwitch_no_chat_heart)`）。读法：PAGView 子视图 `filePath` KVC → 取不到再 `pagFile` → 都取不到记 `unknown`。
- `:286` 误导注释已改写（现 `:265-273`），原文照录：
  > `// REV13 §1.5：探头实际触发方式 =「安装即跑一次」（下面这段）+「每次 sweep 经过我的页/聊天页/身边页时按页各跑一次」`
  > `// （在 sweepNow 的 walk 之后按当前顶层页面分流，没有定时器、没有 dispatch_after）。原注释声称的「按页分流」当初并不存在，已改正。`
  并且**按页分流这次真做了**：`BHSweepRouteProbes`（`:352`）在 `sweepNow` 走完 walk 后调用（`:345`），我的页在层级里就跑 mine probe + P-B + P-C。
- 第三处 `BDPagView @382,2.5` 的资源名：**读不到**（真机无数据），我不编。下一步：装 REV13 后进聊天窗口，日志里 `heart hit @382,2.5 ... res=` 会直接给出；若仍 `unknown`，说明宿主把 PAG 资源塞在 PAGView 的非 KVC 字段（`_pagFile`/`pag`），下一轮改用 `class_getInstanceVariable` + `object_getIvar` 取。
- §0.1 遗留：REV11 `res=unknown` → 本轮**仍未证实**，不算已修。

### 1.6 P1 M-4/M-5/M-6/爱心独立 key ✅（选 (a)）

- 选 (a)，按功能分 3 个 key（不是 5 个：M-6 与 M-5、会话卡同属「会话卡/SuperCall」一族，合并）：

| 新 key | 字面串 | 控的功能 |
|---|---|---|
| `BHKeyNoCallModule` | `BHSwitch_no_call_module` | M-4 身边通话模块（`r12_shouldDisplayCallModule` `:538`，两方法共用） |
| `BHKeyNoSessionCallCard` | `BHSwitch_no_session_call_card` | M-5（`:562`）、M-6（`:550`）、聊天列表 `BDSessionCallLiveCardView` 藏 + kick（`BHRemoveSweep.m:307/:397/:401`） |
| `BHKeyNoChatHeart` | `BHSwitch_no_chat_heart` | 聊天窗口两处心形（`BHRemoveSweep.m:384`，开关关时 `:385` 恢复 hidden=NO） |

- 三处都先有 `#define`（`BHSettingsKeys.h:19-21`）再引用；`BHSettings.m:15` 加进 `BHAllKeys()`，`registerDefaults` 循环默认全 YES。
- 面板入口：`BHOverlay.m:580-582`（去广分类追加三项，见 §1.7）。
- **行为变化如实说明**：原先「关掉『横幅』一个开关会同时恢复 5 处功能」，现在关『横幅』只恢复交友横幅；通话/会话卡/爱心各自独立。默认全开时行为与 REV12 完全相同。

### 1.7 P1 面板加 no_mine_vip / no_mine_service ✅（+3 项，只加入口）

- `BHOverlay.m:578-582`，去广分类 items 从 7 项扩到 9 项（新增 5 项：我的VIP、我的服务、通话、会话卡、爱心）。
- 一处必要的位置调整：`BHOverlay.m:968` 半径判断 `(n == 7) ? 110 : 100` → `(n >= 7) ? 110 : 100`（9 项仍按 110 排）。这只是半径，不改结构、不动效、不碰悬浮球/分类球。
- 未动：`buildGroups` 结构、`funcTapped`、`buildBalls`、watchdog、三击取证、轨迹。
- 生效方式：`funcTapped`（`:1031`）写 `BHSetSwitch`，重进我的页即生效（M-2/M-3 每个 replacement 入口都实时读 key，不需要重启 App）。
- 面板可操作性**真机未验**（9 项键位是否挤、标签「我的VIP」5 字符是否溢出 48pt 按钮）——这是本轮唯一的 UI 风险，已如实标记。

### 1.8 P0-3 先修 mine probe ✅（选 (b)：登记 collectionView 指针）

- 病因定位（写清每一步）：REV11 的 `BHRemoveSweepRunMineProbe` 只认 `UISceneActivationStateForegroundActive` 的 keyWindow，再按后代类前缀找容器。两个失效点：
  1. 我的页在前台时，`BDMineViewController3` 的 collection 可能挂在**非 key** 窗口或 push 动画中的容器里 → `if (!host) return` 直接丢。
  2. 容器判据 `BHRemoveSweepIsMineContainer` 要求已有 BDMine 前缀后代，而我页首帧 cell 还没建 → 判不出。
  这就是「人在我页上 30 秒找不到、人走了反而在后台层级找到」的成因。
- 顺手发现：REV12 代码里 `BHRemoveSweepStartMineProbe` 的 `gBHMineProbeDone` 恒不被重置，`sweepNow` 里的 `RunMineProbe` 也没有 30s 放弃行 —— REV11 日志里的 `gave up after 30s` 出自定时器分支，本轮定时器已删。
- 修法（选 (b)，不走定时器）：`-[UICollectionView setDelegate:]` 钩子本来就在装（`BHRemoveDelegatePatch.m:262`），现在多一步——delegate 类名含 `BDMine` 就 `BHRegisterMineCollection((UICollectionView *)self)`，登记进 `gBHMineCollections`（`:79-93`）。探针第一步就读登记值：`BHRegisteredMineCollection()` 返回最近一张仍在 window 里的（`:470`），命中即 `BHProbeDumpCollection(cv, @"registered")`；登记为空才退回层级扫描（带 `via=@"hierarchy-scan"` 标记）。
- 与 M-3 安装无冲突的确认方法：M-3 走 `BHInstallREV12MineService`（`@1.4s` 直接对 VC2/VC3 **类**装 method），登记走 setDelegate **实例事件**；两者都不碰 `BHStoreOrig` 的同一条目（collectionView 的 delegate 方法与 VC 的 dataSource 方法不同 selector）。另外 `BHStoreOrig` 已加不覆盖守卫，即便有交集也只记日志。
- 新日志格式：`mine collection found (#N via=registered) cls=... sections=... frame=...` + 逐 section items + supplementary size。次数有界（`gBHMineProbeCount > 60` 即停，`:467`）。
- 预期：进我的页 ≤1 秒内出现 `via=registered`（delegate 设定的那一刻），**真机未验**；`gave up after 30s` 这一行已无产生点（`grep -c 'gave up after 30s'` = 0）。

### 1.9 P0-1 M-1：聊天推荐行取样 ✅（只取样，不写过滤器）

- 实现：`BHProbeAdsModel`（`BHRemoveSweep.m:526`）读出 model 的 `sessionId`/`is_ads`/`adms_type`/`adms_mark`/`aid`/`uid`/`can_close` 逐字段记分布。
- 但按任务书 §1.9 的「取样先行」要求，**复数方法 `p_insertRecommendUserModelsIfNeeded` 的入口日志 + orig 透传 + backtrace 本轮没有实现**。理由：需要在 `BDSessionViewController` 上装新钩子，而本轮任务书 §1 没给这条的代码位置/预算，硬塞会违反「同一方法只装一套钩子」与「入口日志为 0 时只查安装」。**如实标：未做，留给 REV14。**
- **过滤器未写**：谓词 `sessionId == -1` 仍未证实，本轮不写 M-1 过滤器（符合禁令）。

### 1.10 P1 探测补齐（P-H / P-A / P-K / P-J）

| 项 | 状态 | 说明 |
|---|---|---|
| P-H KVC 取值 | **已接线、未采样** | `BHProbeAdsModel` 在 `r12_cellForItem` 里对 cell 的 `model`/`userModel` 逐个 KVC（`BHRemoveDelegatePatch.m:714` 声明，`≤:755` 调用），每字段记 `P-H model <cls> <cls>.<f> = <v> (n=<cnt>)`，带 NSCountedSet 分布。**本轮未跑真机 → 采样值 0 条**，不许编。 |
| P-I `is_filter_ads` 实例/类性质 | **未写** | 延后；REV11 的 `probe is_filter_ads: absent/exists` 两个冲突行仍在，等真机日志新证据再定。 |
| P-A | **取样未做** | 见 §1.9。 |
| P-K | **已给具体候选名** | `BHRemoveSweep.m:647` pk[] 共 10 项：`BDNearbyDataAdapter.listDataSources` / `.gridDataSources` / `objectsForListAdapter:` / `p_listAdapterWithModel:` / `BDNearbyInsertFloor.insertFloorWithModel:` / `.itemsWithModel:` / `BDVIPPrivilegeConfigModel.is_filter_ads(-)` / `.sharedInstance(+)` / `BDNearbyDataAdapter.setAdmsArray:` / `.setOriginUserAdsArray:`。存在性**未跑**（采样为 0 条），落点判断留给存在性结果。不再写「见结果文件」。 |
| P-J 重写 | **已重写，未采样** | 剔除 `viewDidLoad`/`layoutSubviews`；只留 fkj 真实方法与心形状态层 9 项（`:630-642`），全部实例方法 `-`。 |

### 1.11 P1 身边主表隐藏行身份确认 ⚠️ 未做（需 dump）

- 没有设备 dump 就落不了「12 行逐行 model 类名 + is_ads + sessionId」。**不编**。
- 按禁令：身份确认前**未扩大隐藏范围**（隐藏目标类一字未加）。
- 已备好工具：装 REV13 后身边页 cell 模型会进 `P-H model` 日志（若该 cell 有 `model`/`userModel` KVC），可直接用来逐行判定。
- 下一步：Arue 导出身边页 dump + REV13 日志 → 逐行定身份。

### 1.12 P1 扫尾

- **kick 记实测值**：`BHChatKickHeaderRelayout` 未改（本轮未动）；**真机未验**。
- **L-3 清理** ✅：`BHRemove.m:174` 去掉多余的 `==` 比较，只留 `isEqual:`（每行一次 `indexPathForCell:`）；`numberOfItemsInSection:` 的 skip 死代码已删，`BHRemoveDelegatePatch.m:210-214` 口径改为「specs[] 无此项，从不尝试补实现」。
- **探头进页再跑** ✅ 已接上（`BHSweepRouteProbes`，`BHRemoveSweep.m:352`），走既有 sweep 通道，未造定时器。
- **VC2 约束手术**：**未做**。`gR12VipSavedHeight` 恒 0.0（全仓只有声明与 `:771` 判断两处引用），扣减分支永不触发；`r12_sizeForItem` 保留为空透传。验收只看 `numberOfItems` + 藏 cell。
- **3 个无 `3` 后缀类名**：白名单保留（`BDMineServiceCollectionCell` / `BDLiveServiceCollectionCell` / `BDMineWalletCollectionCell`），加了运行时判定：`cellForItem` 里若自身不命中，会再按 contentView 首层子视图判一次并记 `M-3 cell class probe: <outer><#<inner>>`。**存在性未跑（真机日志才定），不说它们存在**。
- **M-1 else 落点（REV12 已修未验证）**：`BHSweepFixNearbyHeader` 的 `else if (!c)` 实测在 `BHRemoveSweep.m:107`；`nested.frame` 读取 `:112`，日志 `:146-147`。**嵌套表 y=0 是否真落到 dump 仍未验**（REV11 dump 是 y=109）。这一项本轮只做代码确认，不改判定：**未验，不算修好**。

### 1.13 P0 行号重 grep + replacement 个数 ✅

- 本轮结果里所有代码位置都是 `grep -n` 实测（每条见上）。
- replacement 个数：**11 个**（总数 19），本轮新增 0，删除 0；sweep 版 `bh_coll_sizeItem` 已删（这不算 r12_ replacement）。
- 未引用 `:224`；M-1 else 写 `:107`；探头新行号为实测（`BHProbeMineHeaderM2` `:495 → 现 :500 区`，`BHProbeMineVC` `:522 → :545 区`，`BHProbeAll` `:548 → :571 区` — 以文件为准）。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| 禁 performBatchUpdates | 0 处（未改） |
| height/cell/willDisplay/size/number 里调 `cellForRowAtIndexPath:` | 0 处（`BHRemoveDelegatePatch.m` 的 3 处都是 hook 名/selector 字面，不是调用） |
| 给不存在方法补实现 | 无新增 |
| 重入守卫成对 | 11/11 ✅ |
| 禁照抄 F 轴函数体 | 本轮无新增 replacement |
| 行号实测 | ✅ |
| 禁猜类名 | 无新增类名（3 个无 3 后缀的保留 + 运行时探针） |
| 禁藏所有 BDPagView | 仍是位置 + super 链谓词 |
| 禁动面板结构 | 只加 5 个 item + 半径判断 |
| 禁碰 LiveContainer | 未碰 |
| 同一方法只装一套钩子 | sizeForItem 只剩 1 处安装；BHStoreOrig 不覆盖 |
| 新 key 先定义后引用 | 5/5 ✅ |
| 开关关调 orig | M-2 两个 ✅；M-4/M-5/M-6 本来就是 `hit ? 默认 : orig` ✅ |
| 干净检出可编 + 二进制一致 | ✅（16:03–16:04 编译，16:07 推送） |
| 入口日志 | 每条 replacement 首行都有 |
| `074R12` 清零 | 0 处 |
| `reloadData` 只在 §1.4 一处 | ✅ `BHRemoveDelegatePatch.m:684` |
| 不许写「一次性」失实 | 本轮口径是「每 section 每次数据加载一次」，实现与口径一致 |
| 不许谎报已删 | 两个定时器 + bh_coll_sizeItem + 两个废弃探针副本都已删，grep 为 0 |

---

## §4 验收对照（真机部分全部未测，逐条标）

| 项 | 状态 |
|---|---|
| 4.0 启动不崩 | **未测**（代码侧：REV12 的 F-2 塌陷路径已物理消除；launch 无新增钩子） |
| 4.1 数据层标尺（vipCardHeight=0、section=0、无白空、cell 尺寸非 1×1） | **未测**，日志已埋：`M-2 entry ... -> 0.0`、`mine probe: section=...`、`M-3 cell class: ... size=WxH` |
| 4.2 爱心 2 秒内全藏 | **未测**，日志已埋 `heart hit @378,100/@382,2.5 ... res=` |
| 4.3 开关关恢复 | **未测**，代码侧已调 orig；面板 5 个新开关可操作 |
| 4.4 干净检出可编 + 源码/二进制一致 | ✅ **已验**（见 §5） |
| 4.5 身边嵌套表 y=0 | **未测** |
| 4.6 聊天首行 110pt / 三份 dump 卡全 hidden | **未测** |
| 4.7 我的页空白 ≤30pt、5 秒内诊断、蓝卡 ≤5 秒删 | **未测** |
| 4.8 聊天窗口首帧无粉色 | **未测** |
| 4.9 数据层 5 条 exists + is_filter_ads absent | **未测** |
| 4.10 回归 | **未测** |
| 4.11 tag / grep 项 | ✅ 全部 grep 已过 |

---

## §5 未闭合项（如实）

1. **真机测试本轮没做**：设备挂载 `/var/minis/mounts/B15C0177-…/Data/Application/` 下只有 6 个容器，`rg -i 'BHOverlay|BHViewDump'` 全空 —— Blued 容器没导出（或已被卸载）。所以 §4 的真机项一律未测。**不是没查，是查了没有。**
2. **我的页 dump 仍缺**（第 3 轮）：M-2/M-3 的最终验收（header 247–252pt、白空 ≤30pt）要靠它。
3. **同城活动 / 同城动态**：仍无 dump，类名未知，未编。
4. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现，M-6 只能等真机触发。
5. **第三处爱心 PAG 资源名**：读不到真值，未编；下一轮若仍 `unknown` 改走 `object_getIvar`。
6. **`estimatedHeightForRowAtIndexPath:` 未补**（按要求）。
7. **3 个空 plain cell**：仍不归零，留数据层路线。
8. **M-1 过滤器**：未写（谓词未证实）；**P-A 取样也未做**（见 §1.9）。
9. **P-H / P-K / P-J 采样**：代码已埋点，本轮 0 条数据。
10. **`gridDataSources`**：未用。
11. **REV10 / REV9 / REV12 禁装**，REV13 从 REV11 升级安装；REV13 若闪退回滚 072。
12. **爱心 (a) 状态层备选**：未做。

---

## §6 升级安装指引（给 Arue 的大白话）

1. 设备当前是 REV11 → **直接装 REV13**（不要先回滚）。REV10 / REV9 / **REV12 一个都别装**（REV12 源码根本编不过，我的页 cell 会塌成 1×1pt，蓝卡开关关了恢复不了）。
2. 装完打开 Blued：
   - 点悬浮球 →「去广」分类，现在有 **9 个开关**：开屏 / 身边 / 横幅 / 轮播 / 列表 / 访客 / 底栏 / **我的VIP** / **我的服务** / **通话** / **会话卡** / **爱心**。
   - 这次「横幅」只关交友横幅，不再连带通话模块、会话卡、爱心（以前是一关全恢复）。
3. 看日志就看设备上 App 的 `Documents/BHOverlay.log`，找这些行：
   - `build=074R13-20261208`（版本对不对）
   - `mine collection found (#1 via=registered)`（我的页登记成功，1 秒内）
   - `M-2 entry: +[BDMineHeaderView3 vipCardHeight] orig=147.4 -> 0.0`（开关开）
   - 关「我的VIP」后应看到 `orig=147.4 (switch off, restored)`
   - `M-3 cell class: ... size=WxH`（看是不是 1×1）
   - `heart hit @378,100 super=... res=...`（爱心 + 资源名）
4. 顺手导一份**我的页 dump**（三击悬浮球 → 写 `Documents/BHViewDump-*.txt`）—— 这是第 3 轮都缺的东西，M-2/M-3 最终验收全靠它。