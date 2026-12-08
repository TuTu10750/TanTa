# 任务 074 REV16 结果 · 修 REV15 验收 2 中危 + 真机白块根因 + 服务消息/小蓝情报局

- task_id: 074 REV16 · build tag `074R16-20261208`
- 基线：Ai-TuTu `6591c7b`（074 REV15）
- 执行：Minis，2026-12-08 19:47–20:05 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制 6 key + tag 已核；真机未测**（本轮没拿设备日志/dump）

---

## §5 交付

### 提交口径（三句话）

1. **代码提交 `4345955`（`434595526963e861c82f2c852d1ee879ccf5fd4e`）含 `.theos/*` 构建产物**。
2. **工作树产物**：dylib `9096e4f5d68f…`（261,752 B）、deb `f74022ee1c0b…`（78,524 B）。
3. **TanTa 归档的干净检出产物**：dylib `f8386a20f808…`（261,752 B）、deb `79665ba52470…`（78,524 B）。同一源码两次链接 SHA 不同（ld64 每次生成新 LC_UUID）。

**树 SHA**：本轮只断关系层（构建 19:58:54 → 推送 20:01，中间无改动，`git status` 干净），**不写无口径数字**。

### 源码

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | 2430 | `627dfa30b53b` |
| BHRemove.m | 408 | `ebadeb8e27b2` |
| BHRemoveDelegatePatch.m | 890 | `4e23c0170780` |
| BHRemoveSweep.m | 939 | `db57f168e998` |
| BHRev14Soulmate.m | 209 | `44a91b7f91b5` |
| BHSettings.m | 49 | `b285316e815c` |
| BHSettingsKeys.h | **22** | `a5b5306bf578` |
| Tweak.xm | 912 | `1fec6c49ca52` |
| Makefile | 28（未改） | — |

### 三件套（TanTa `builds/`，已覆盖 REV15）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **78,524 B** | `79665ba5247001f16dd9a2eefa2ad908d627d35448e7ec78aab8e3135b9ca00d` |
| BluedHush.dylib | **261,752 B** | `f8386a20f808c5159ef40e64ef0acf7621acc2dcdb83c7fe47b9890afc3aebf2` |
| BluedHush.plist | 76 B | `8c97ffce1adc…`（自 070 未变） |

### 干净检出

- 目录 `/root/clean16`（`git clone --depth 1 file:///root/base16`），提交 `4345955`
- 编译结束 **19:58:54**，**0 error**
- 干净 dylib `f8386a20f808` ≠ 工作树 `9096e4f5d68f` → 确为独立重编
- 推送 20:01

dylib 字符串：`no_mine_vip:1 / no_mine_service:1 / no_call_module:3 / no_session_call_card:2 / no_chat_heart:2 / **no_official_acct:1**`；tag `074R16-20261208` ×1（R10–R15 全 0）。

---

## §1 八条逐条回应

### 1.1 P0 白块根因 ✅（三处根因全修，真机待验）

**根因（任务书 §0.1 判定 + 我代码侧复核确认）**
1. `BHSweepFixNearbyHeader` 的 `contentH` 用**嵌套表当前 frame.maxY** 算 → 宿主恢复成 y=109/高168 后 `contentH = 277`，恰好等于 header 现高 → `|header−contentH| < 1` 静默返回，永远收不回来。
2. `BHR15CallerTag`（:115）在函数**内部**取栈 → 第 1 帧必是自己 → 永远返回 `sweep`，`hostLayout` 是死代码。
3. `yProbed` 静态集合永不清 → 同一实例终身只记一次。

**修法**

| # | 改动 | 位置 |
|---|---|---|
| 1 | **早返分支全部留痕**：`nearby skip: no BDNearbyTopFixView` / `no nested UITableView` / `nested scrolling` / `contentH<=1` / `no outer UITableView...` / `outer scrolling` | `BHRemoveSweep.m:144 / :150 / :152 / :252 / :275 / :277` |
| 2 | **caller 取样改成 (ii) sweep 入口前后值 + backtrace**：`gR16LastY` / `gR16LastWriteY` 两张 per-instance 表（`BHRemoveSweep.m:120`），进函数先读「上次值」再读本次值，日志 `y109 probe: y-read=… last-write=… backtrace=…`（:222）；`BHR16BacktraceTag`（:125）每隔 12 帧打一行完整符号 | `:186-226` |
| 3 | **`yProbed` 删除**，改成「按上次 y 值去重」（y 值变化才记） | `:186-226` |
| 4 | **`contentH` 改用目标值**：嵌套表那一项按 `ch`（已按藏行求和+contentSize 取小）算，其余子视图仍按当前底边；取最大 = 目标 header 高 | `:242-256` |
| 5 | **静默返回改留痕**：高度已等于目标但 `nested.y≠0` 时记 `nearby y still 109 (header unchanged headerH=… target=… nested.y=…)` | `:284-290` |
| 6 | **`nearby header fixed` 日志补 before/after 四个数**：`headerH=%.1f->%.1f target=%.1f nested.y=%.1f->%.1f` | `:308` |
| 7 | **`BHR15CallerTag` 整段删除**（函数体 + 声明），grep 只剩注释提及 | — |

**(a)/(b) 选择：本轮未定**，理由：判定树以 caller 数据为主判据，而 caller 数据只有真机才有。**修好后的探针给出的数据**（`y-read/last-write/backtrace` + 约束清单 + `translatesMask`）一到即定：
- backtrace 里是 `hostLayout` 且 `nested.constraints` 有 top/height → (a) 约束级
- `hostLayout` 但无相关约束、`translatesMask=1` → (b) 布局回调重断言
- 仍是 `sweep` → y 写回本身没生效，先修 :206-208

**断点 ① 已补**：`bh_table_heightRow`（`BHRemoveDelegatePatch.m:150` 区）加 `gR16SceneHits`（:150）计数器，每次记 `heightRow probe: ip=… count=… target=… ret=… cached=…`（:165）；**只计数与返回值，不取 cell**（REV10 闪退根因）。

### 1.2 P0 服务消息 + 小蓝情报局 ✅（取样钩子已装，**过滤器未写**——按铁律等 P-�� 数据）

- **新 key**：`BHSettingsKeys.h:22` `BHKeyNoOfficialAcct` → `@"BHSwitch_no_official_acct"`；`BHSettings.m:16` 进 `BHAllKeys()`；面板 `BHOverlay.m:587`（去广 12→13 球，`@"官方号"`）。
- **P-A 取样钩子已装**（`BHRemoveSweep.m:715-768`）：
  - `r16_setAllSessions`（:733）：调 orig 拿原数组 → **原样返回**（本轮**不过滤**）→ 前 12 轮各记一行 `P-A setAllSessions entry: round=… count=… bt=<前 10 帧>`（:744）+ 逐项 24 条 `P-A sess[i] <类名 sessionId=… uid=… name=… nickName=… is_ads=… type=… sessionType=… officialType=… isOfficial=…>`（字段以「能不能 KVC 读出」为准，读不到记 absent，不编）
  - `BHInstallSetAllSessionsSampler`（:757-768）：类/方法存在性 → `typeEncoding` 原文 → 原 IMP 存 `gR16OrigSetAllSessions`（:766）→ 装
  - 重入守卫 `gInR16SetAllSessions`（:734），`@try/@finally` 成对
- **过滤器未写，理由（铁律）**：谓词必须由 P-A 取样定，`sessionId==-1` 与任何未取样谓词一律不许写。取样数据（sessionId/字段分布 + backtrace）要真机跑出来才有；本轮只把取样通道装好。
- 视图层藏 cell 的止血带：本轮**没加**（§3 禁「藏而不去」写去除；且止血带 key 必须与过滤器 key 同源，过滤器还没有，先不加）。
- 192104 定主 + 第 12 行隐藏 cell：需真机 dump，**未定**。

### 1.3 P1 我的页 ✅（三个假设的区分日志全部装上）

| 假设 | 日志 | 位置 |
|---|---|---|
| (a) 实例不同 | reload 日志加 `cv=%p` | `BHRemoveDelegatePatch.m:764` |
| (b) 宿主重建 | `M-3 cell class: … t=%.3f size=…`（加毫秒时间戳，可对比 reload 前后同 indexPath 是否再现） | `:844` |
| (c) reload 未生效 | reload 后 **+1s / +5s** 各记 `M-3 reload effect(+Ns): sec=… numberOfItems=… visibleCells=… cv=%p` | `:774` |
| `other` 展开 | `BHR12CallerTag` 命中不了已知模式时把**前 11 帧原样打出来**（`caller other bt[i] …`） | `:708` 区 |

- 三个假设的证实/证伪：**待真机**。按数据修的那一步本轮未做（不许凭空选）。
- wallet/other/live 尺寸来源：待真机 `sizeForItem` 日志。**没改成返 CGSizeZero**。

### 1.4 P1 开关恢复 ✅（key 修复完成，恢复**逐项待真机**）

**病**：我的页 8 个服务 cell 类挂在 `BHGroupDatingBanner`（mask=1，查「横幅」key），不是「我的服务」key。

**修**（`BHRemove.m` + `BHRemoveSweep.m` 两侧同步）：
- 新组位 `BHGroupMineService = 1 << 4`（`BHRemove.m:21`）
- `BHGroupForClass` 8 个服务 cell 类改映（:63-74，`return BHGroupMineService` :74）
- `BHGroupSwitchOn` 加分支 `BHSwitchEnabled(BHKeyNoMineService)`（:99）
- **扫藏路径对齐**：`BHSweepGatingKey` 同样 8 个类加 case → `BHKeyNoMineService`（`BHRemoveSweep.m:361-366`）
- **数据层本来就是** `gR12MineServiceOn()` → `BHKeyNoMineService`（`BHRemoveDelegatePatch.m:696`，未改）

**三路 key 一致 grep 证据**：`BHRemove.m:74`(高度) / `BHRemoveSweep.m:366`(扫藏) / `BHRemoveDelegatePatch.m:696`(数据层) 全部 `BHKeyNoMineService` ✅

8 项开关恢复实测：**待真机**。

### 1.5 P1 面板 ⚠️ 未测（按要求不改代码）

任务书明确「只做真机测量，不改面板代码」。本轮没拿真机 → `tap->ok` 等**未测**。代码侧 REV15 的防抖三入口 + bounce 并行**保留未动**（`BHOverlay.m:923 / :933 / :1646` 三处 `dropCloseShouldSkip`）。
面板新增第 13 个球（`BHOverlay.m:587`）：半径公式 `(n>=7)?110` 未改，13 球时 27.7° 间隔弦长 ≈ 52.8pt > 48pt，几何不重叠（代码算的，**真机未截图确认**）。

### 1.6 P1 残留行 ✅（`purgeResidual` 已接线）

- **接线落点：sweep 的 `walk`**（`BHRemoveSweep.m:562`），遇到 `UITableView`/`UICollectionView` 容器时调 `[BHRemove purgeResidual:sub]`，purge>0 记 `walk purge residual <cls> = N`（:563）。
- **选 walk 而不选 markTarget 的理由**：`markTarget` 只处理「现在是目标」的行；残留行恰恰是「已经不是目标、缓存里还记着」那些，只有每轮遍历才看得到。
- 身边 3 隐藏行 + 聊天第 12 行隐藏 cell 定性：需 P-H 真机取值，**未定**。身份确认前**未扩大隐藏范围**。

### 1.7 P2 日志节流 ✅

- 选**采样记**：每 100 次记第 1 次（`BHR16_LOG_SAMPLE` 宏，`BHRev14Soulmate.m:32`）。
- 只节流「开关开 → 0」那条入口行（`:49/:61/:73` UB、`:87/:99/:111` GS）。
- **不节流**：`(switch off, restored)` 行、类型校验跳过行、安装日志 —— 诊断关键行照常。
- 功能逻辑（返回值/orig/守卫/安装）**一行未动**。
- 实测占比：**待真机**（理论从 55% 降到约 0.5%）。

### 1.8 P1 深圳入口 ⚠️ 未做（等完整日志）

`BHProbeShenzhenSource`（`BHRemoveSweep.m` 内，5 个候选 selector）代码保留，本轮**未改**。存在性结果要完整日志才可信。**窗口内 0 行 = 未证实**，不写「不存在」。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| 禁 performBatchUpdates | 0 处 |
| height/cell/willDisplay/size/number 里调 `cellForRowAtIndexPath:` | 0 处真实调用（5 处注释/日志/selector） |
| 给不存在方法补实现 | 无（P-A 先探后钩，absent 记「不做」） |
| 重入守卫成对 | 新增 `gInR16SetAllSessions`（:734）带 `@finally`；总 25 个不变 |
| 两方法不共用 replacement/flag | ✅ |
| 禁照抄 F 轴 | P-A 只取「会话数组层过滤」行为目标；本轮只取样 |
| 行号 grep 实测 + 禁「区」 | ✅ |
| 禁猜类名 / 字段名 | P-A 字段按 KVC 可读性决定，读不到记 absent |
| 禁藏所有 BDPagView | 未动 |
| 禁在身份确认前扩大隐藏范围 | ✅ 未加新隐藏目标 |
| 禁动 072 / 面板结构 | 只加 1 个面板 item（§1.2 允许） |
| 同一方法只装一套钩子 | `setAllSessions:` 首次装，先探后钩 |
| BHStoreOrig 不覆盖 + NULL 不占槽 | 保留 |
| 新 key 先 `#define` | ✅ `BHSettingsKeys.h:22` |
| 开关关调 orig | soulmate 6 个保留 |
| 新 replacement 先核类型编码 | ✅ P-A 记 `typeEncoding` 原文；soulmate 保留 |
| 继承方法不钩 | ✅ `definesSelf` 保留 |
| 干净检出可编 + 二进制一致 | ✅ 19:58:54 编译，20:01 推送 |
| 两路/三路同 key | ✅ 服务 cell 三路都 `BHKeyNoMineService` |
| 防抖覆盖全部关闭入口 | ✅ 三入口保留（REV15） |
| y=109 不声称修好 | ✅ 只说「三处根因修了，判定树待真机数据」 |
| **服务消息/小蓝情报局谓词由取样定** | ✅ **过滤器未写**，只装取样 |
| 白块验收以 dump 为准 | ✅ 结果里未用日志 y=0 当证据 |
| 我的页三假设不凭空选 | ✅ 只装日志，未选 |
| soulmate 节流不动功能 | ✅ 只改日志调用 |
| `NSUserDefaults` 不写错 | ✅ 本轮无此字样 |
| 树 SHA 不写无口径 | ✅ |

---

## §4 验收对照（真机项全未测）

| 项 | 状态 |
|---|---|
| 4.0 启动不崩 + M-4 归零 + 灵魂伴侣进出 | **未测** |
| 4.1 白块（dump y=0 / header 67 / 首行完整） | **未测**（三处根因已修 + 早返留痕 + 目标基准） |
| 4.2 服务消息 / 小蓝情报局 | **未测**（取样钩子已装，过滤器待谓词） |
| 4.3 开关恢复 8 项 | **未测**（key 已修） |
| 4.4 面板 | **未测**（按要求未改代码） |
| 4.5 我的页 | **未测**（三假设日志已装） |
| 4.6 干净检出 + 二进制 | ✅ **已验** |
| 4.7 行号 grep 实测 | ✅ **已验** |
| 4.8 日志节流 | 代码已改，占比**待真机** |
| 4.9 / 4.10 / 4.11 | **未测** |

---

## §5 行号复核（全部 `grep -n` 实测，提交 `4345955`）

| 位置 | 行号 |
|---|---|
| tag | BHOverlay.m:13 |
| 面板新 item | BHOverlay.m:587 |
| 防抖三入口 | BHOverlay.m:923 / :933 / :1646（类方法 :1218） |
| 新 key 定义 | BHSettingsKeys.h:22 |
| AllKeys | BHSettings.m:16 |
| 服务 cell 组位 / 映射 / 开关 | BHRemove.m:21 / :63-74 / :99 |
| purgeResidual 定义 / 头 / 接线 | BHRemove.m:289 / BHRemove.h:32 / BHRemoveSweep.m:562 |
| purge 日志 | BHRemove.m:311 / :314 / BHRemoveSweep.m:563 |
| 扫藏服务 cell case | BHRemoveSweep.m:361-366 |
| 早返留痕 | BHRemoveSweep.m:144 / :150 / :152 / :252 / :275 / :277 |
| y 前后值表 | BHRemoveSweep.m:120（gR16LastY）/ :186-226 |
| backtrace 取样 | BHRemoveSweep.m:125 / :222 |
| contentH 目标基准 | BHRemoveSweep.m:242-256 |
| y still 109 留痕 | BHRemoveSweep.m:286 |
| header fixed 四数 | BHRemoveSweep.m:308 |
| P-A 取样 | BHRemoveSweep.m:715（orig 槽）/ :733（replacement）/ :744（entry）/ :757-768（安装） |
| 断点① | BHRemoveDelegatePatch.m:150（gR16SceneHits）/ :165（日志） |
| reload cv 指针 | BHRemoveDelegatePatch.m:764 |
| reload 生效检测 | BHRemoveDelegatePatch.m:774 |
| cell class 时间戳 | BHRemoveDelegatePatch.m:844 |
| 节流宏 | BHRev14Soulmate.m:32 |
| 节流点 | BHRev14Soulmate.m:49 / :61 / :73 |

**计数**：replacement 18 个（12 `r12_` + 6 `BHR14_`，逐个见 REV15 表，本轮无增删）；guard 25（19+6，新增 `gInR16SetAllSessions` 不计入 replacement 守卫）；StoreOrig 调用 5 处；`reloadData` 真实调用 1 处（`BHRemoveDelegatePatch.m:765`）；`cellForRowAtIndexPath:` 5 处 0 调用。

---

## §6 未闭合清单

1. **真机全项未测**（设备日志/dump 不在手边）。
2. **§1.2 过滤器未写**——等 P-A 取样定谓词（铁律）。
3. **§1.3 三假设**、**§1.5 面板**、**§1.8 深圳** 均等真机。
4. **§1.1 (a)/(b) 未选**，等修好后的 caller/约束数据。
5. 192104 定主 + 第 12 行隐藏 cell + 身边 3 隐藏行：需 dump/P-H。
6. 同城活动 / 动态：无 dump 未编；SuperCall 未验证。
7. estimatedHeight 未补；3 个空 plain cell 未归零；gridDataSources 未用。
8. VC2 约束手术未做（`gR12VipSavedHeight` 恒 0）。
9. **REV14 / REV12 / REV10 / REV9 禁装**；设备从 REV15 升级装 REV16；闪退回滚 **REV15**。

---

## §6 安装指引（大白话）

1. 设备现在是 REV15 → **直接装 REV16**。REV14 / REV12 / REV10 / REV9 别装。闪退就回滚 REV15。
2. **先看白块**：进身边页，看顶上「在线」那行下面、第一个人上面那块白还在不在。**刷新一次、再滚一下**——这块白没了就对了。
3. **再看两个官方号**：「服务消息」「小蓝情报局」这两行**这版还在**（我只装了取样，没写过滤器——谓词得先采样认清它们的特征，不许拍脑袋）。日志里会出现 `P-A sess[i] …` 一堆行，把那段发我。
4. 点一下黄球等 3 秒：面板该 0.5 秒内开、不闪关；去广现在 13 个球（多了「官方号」）。
5. 开关测：关「我的服务」重进我的页，8 个服务 cell 该回来（这版修了它们的 key，重点测）。
6. 日志认：`build=074R16-20261208`、`nearby header fixed: headerH=X->Y target=Z nested.y=A->B`、`nearby skip: …`（早返现在有痕了）、`nearby y still 109`、`P-A setAllSessions entry`、`M-3 reload effect(+1s/+5s)`、`heightRow probe:`。
7. 导 dump：**身边页 + 聊天列表 + 我的页各一份**；我的页要**滑到底截图**。