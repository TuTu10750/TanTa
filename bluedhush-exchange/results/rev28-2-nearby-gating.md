# rev28-2-nearby-gating — REV28-2 附近页专属门控证据（REV28-2-REV2）

- task_revision: `REV28-2-REV2`　Tag: `REV28-2-NEARBY-GATING`
- 性质：**只读补证**。零修法、零修法落点、零行为修改。
- **执行结果为“部分交付”**：静态调用方归属已完成；**运行时矩阵未采集**——探针未能在指定环境编译（见 §0.1），按用户指令「若 Altare SSH 仍不可用先停下并在结果文件里报告，不换环境硬编」处理。
- 执行时间：2026-12-13 15:44–16:20 CST

## 推送与交付记录

| 项 | 值 |
|---|---|
| TanTa 推送 commit | `127e66c` |
| 附件目录 | `results/rev28-2-disasm/`（7 文件：A 全量扫描、B 四方法摘录、C 链说明） |
| 探针包 | **未编**（Altare SSH 不可用；`074R28G2` 未生成，`builds/` 未动） |
| 修法代码 / 修法落点 | 0 |

## §0 二进制身份与基线复核 + 环境阻塞

### 0.1 环境阻塞（必须先读）

**Altare 沙箱 SSH 全端口仍不可用**，本轮探针因此**未编译、未出包**，`builds/` 未动：

| 目标 | 结果 |
|---|---|
| `sg-sgp04.altare.global:25062` | `Connection closed by 198.18.34.187 port 25062`（kex_exchange_identification，TCP 可连、无 SSH banner） |
| `sg-sgp13.tryaltare.ai:25597` | 同上（`198.18.27.153`） |
| `sg-sgp13.tryaltare.ai:25660` | 同上 |

对照窗口：2026-12-13 14:19（REV28-5 轮）与 15:44（本轮）两次探测结果一致，跨约 1.5 小时持续不可用。

按本轮明确指令：**不换环境硬编**。因此 §3（运行时采样）与 §4（矩阵运行时格）**无数据**，逐格记“未采集（本轮 Altare 不可用）”。静态可做的 §2 已完成。

### 0.2 基线（与任务书逐字符一致）

| 项 | 值 |
|---|---|
| Ai-TuTu origin/main 实际 HEAD | **`57c2a467c691d406dbc0c6f624f46e23a2238f6a`** ✓ |
| `projects/bluedhush/` 最后提交 | **`6d4900933d210d8e9d444c49e6b4a54c9e841c90`**（2026-12-11 10:24:52 UTC）✓ |

### 0.3 二进制身份（四项全过）

| 项 | 值 |
|---|---|
| IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（247,569,909 B） |
| Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`（161,699,808 B） |
| 版本 / 架构 / cryptid | 7.50.3 / arm64 单架构 / `LC_ENCRYPTION_INFO` cryptid=0 |
| UUID | `5011EF41-3065-3A51-9104-C30C54190D58` |

与 REV28-5 轮所用二进制 `cmp` 逐字节相同（同源、未被替换）。

### 0.4 引用口径

按 §0.2 修正附录：48/48 公式、59.0 双通道 48/48、d2（46/46 为 8.0 + 2/2 为 109.0）、refreshUI 15/15、TC6 5/5；ivar 456/464；白块 277；H1 拆分冻结。本轮**不重采**公式核心。

## §1 步骤 0 审计（§1.3 逐项）

| 审计项 | 旧日志能否提供 | 结论 |
|---|---|---|
| P1-B 的 48 组 PROD-GROUP 是否带页面归属 | **否** | 48 行同一对象 `0x125fda400`，无其他页面采样、无页面分段 |
| R26M1 CITY-GATE 线是否回答“同一方法在其他页是否也发生” | **否** | 只覆盖身边页手势/分页状态，无高度生产链跨页调用有无 |
| P1-B 中 RELAY 之外的 8 对 `p_fixTopHeader` 能否归属 | **否** | EDGE 行只含探针帧，无宿主调用者 |
| 静态侧是否有两个属主类的调用图摘录 | **否**（本轮前） | 只有类归属点名 → **本轮 §2 已补** |

**缺项清单**：① 跨页面运行时调用有无（必须运行时）；② 对象关系链（控制器 ↔ 调用对象 ↔ header ↔ setHeight 接收者）；③ 属主类调用图（本轮静态已补）。

**探针授权**：②③ 成立，但 ① 的采集环境不可用 → 探针未编出（§0.1）。

## §2 静态调用方归属（已完成）

附件：`A-static-callers.txt`（全量扫描结果，371 行）、`C-caller-chains.txt`（链式说明）、`B-*.txt`（4 个关键方法反汇编）。

### 2.1 扫描方法（可复核）

- 目标：`__objc_stubs`（段基 `0x106428b20`）逐条解码 `adrp x1,page` + `ldr x1,[x1,#imm]` → selref slot → selector 字符串；另建 `IMP → (类, selector)` 表（classlist + metaclass + catlist 合并，共约 20 万条）。
- 扫描：`__TEXT,__text` 全段（vmsize `0x7a64000`），4 字节步进，取 `(w & 0xFC000000) == 0x94000000` 的 `bl`，按 `imm` 符号扩展算目标；命中桩或直接 IMP 即记一条。
- 调用者归属：bl 地址落在 `[IMP_i, IMP_{i+1})` 区间。

### 2.2 `p_totalHeight` 与两个调用者

| 方法 | IMP | 直接调用者（bl 数） |
|---|---|---|
| `p_totalHeight` | `0x10003013c` | **7 处**：`refreshUI`×2（`0x10002f4a8`、`0x10002f56c`）、`refresh_ad_midway_UI`（`0x100054fc4`）、`refresh_tableView_UI`（`0x100570364`）、`refresh_recommend_UI`×2（`0x1005706d0`、`0x100570794`）、`p_reloadCallModuleDisplay`（`0x100570d40`） |
| `refresh_ad_midway_UI` | `0x100054f88` | **3 处**：`BDNearbyMakeFriendsController / p_fetchTopData`（`0x100054cd8`）、`/ canPerformClickCallAction`×2（`0x100b25a3c`、`0x100b25b70`） |
| `p_reloadCallModuleDisplay` | `0x100570cf4` | **3 处**：`p_requestCallChatUsersWithMomentStatus:`×2（`0x1005702ec`、`0x10057033c`）、`reapplyCallChatModelFilterIfNeeded`（`0x100570698`） |

**关键观察（静态）**：`p_totalHeight` 的 7 个调用者**全部是 `BDNearbyTopFixView` 自身方法**（`refreshUI` / `refresh_ad_midway_UI` / `refresh_tableView_UI` / `refresh_recommend_UI` / `p_reloadCallModuleDisplay`）；而其中只有 `refresh_ad_midway_UI`、`p_reloadCallModuleDisplay` 的上游由 `BDNearbyMakeFriendsController` 触发。`refreshUI` / `refresh_tableView_UI` / `refresh_recommend_UI` 的上游**本轮未追**（它们被谁调用不在 §3.1 范围内，本轮不扩）。

### 2.3 应用链两个属主类调用图

**`p_fixTopHeaderOfSubTabs`（IMP `0x1000304c8`，属主 `BDNearbyMakeFriendsController`）**——直接调用者 **12 处，全部来自本类自身方法**：

```
0x100054cf8  p_fetchTopData
0x100b23d5c  p_deselectPlaceMarkLogic
0x100b2587c  p_fetchLocalCallState:
0x100b25934 / 0x100b25a5c / 0x100b25b90 / 0x100b25c34 / 0x100b25cd4 / 0x100b25ea8   canPerformClickCallAction（6 处）
0x100b2b358 / 0x100b2b810 / 0x100b2ba44 / 0x100b2bb28   p_syncTopMenuWithCurrentSortIfNeeded（4 处）
```

被调用者（同方法体，`B-BDNearbyMakeFriendsController-p_fixTopHeaderOfSubTabs-0x1000304c8.txt`）：
`subPageVC` → `topView` → `bl totalHeight`（`0x100030500`）→ `bl synchronizeTopHeaderWithHeight:`（`0x100030504`）。

**`synchronizeTopHeaderWithHeight:`（IMP `0x100030530`，属主 `BDNearbyMakeFriendsSubPageController`）**——直接调用者 **1 处**：`0x100030504`，即 `p_fixTopHeaderOfSubTabs` 内。**静态上是单一路径**。

### 2.4 `setHeight:` 与 `bd_setFrame:` 的调用方归属（只记归属，不下派发结论）

- **`setHeight:`**（ImageCorner 分类，静态 IMP `0x10192cfac`）：静态 `bl` 到该 selector 桩的调用点 **296 处**，跨 `BDHomeViewController`、`BDVipPayPageViewController`、`BDGroupStatusView`、`BDMessageViewController`、`PrivateChatViewController`、`BDNearbyTopFixView`、`BDNearbyMakeFriendsSubPageController`、`BDEmojiKeyBoardView` 等数十个类。全表见 `A-static-callers.txt` 的 `## setHeight:` 段。
  → **结论（静态）**：`setHeight:` 是**全局通用高度入口**，调用方遍布多模块。
  与本项目相关的两处：`0x100030594`（`synchronizeTopHeaderWithHeight:`）、`0x10002f4c8`/`0x10002f4f0`/`0x100054fe4`/`0x100054ff8`（`refreshUI`、`refresh_ad_midway_UI`）。
- **`bd_setFrame:`**（`BDAdAutoTrackExposure` 分类，IMP `0x100007300`，cls 槽 NULL）：静态 `bl` 命中 **仅 1 处**——`0x100007334`，即该分类实现自身（thunk 内部）。**宿主其他模块走 objc_msgSend，静态 bl 不可见 → 静态无法穷举其调用方**。

### 2.5 §2.3 限定

- 静态归属**只证明“谁在代码里写了对该 selector 的调用”**，不证明运行时会走到，也不证明该调用发生在哪一页。
- 未逐条反汇编复核的调用点：`refresh_ad_midway_UI`、`p_fixTopHeaderOfSubTabs` 的调用点只来自扫描（`A-static-callers.txt`），**未全部附上下文摘录**；已核对的是 `refresh_ad_midway_UI` 与 `p_reloadCallModuleDisplay` 两处方法体（`B-*` 文件）。

## §3 运行时页面归属采样

**未执行**（§0.1）。无操作标记行、无调用有无记录、无对象身份链。

## §4 “方法 × 页面”矩阵

**列定义**：身边页 / 聊天页 / 我的页 / 同城页（同城页列只记本轮覆盖窗口内观测有无，**不回答同城隔离**）。

| # | 方法（§3.1 的 10 个 hook + 1 写入行） | 身边页 | 聊天页 | 我的页 | 同城页 | 静态可得的调用方归属 |
|---|---|---|---|---|---|---|
| 1 | `-[BDNearbyTopFixView p_totalHeight]` | 未采集 | 未采集 | 未采集 | 未采集 | 7 个调用者全在 `BDNearbyTopFixView` 内（§2.2） |
| 2 | `-[BDNearbyTopFixView p_topHeight]` | 未采集 | 未采集 | 未采集 | 未采集 | 调用者 = `refreshUI`×1、`p_totalHeight`×1、`refresh_ad_midway_UI`×1、`p_associatedFreeViewOnFixView:`×3、`refresh_tableView_UI`×1、`refresh_recommend_UI`×1、`p_reloadCallModuleDisplay`×1 |
| 3 | `-[BDNearbyTopFixView p_footerHeight]` | 未采集 | 未采集 | 未采集 | 未采集 | `refreshUI`×2、`p_totalHeight`×1 |
| 4 | `+[BDUIDefine bd_statusBar_H]`（类方法，记类身份） | 未采集 | 未采集 | 未采集 | 未采集 | 调用方 = `p_totalHeight`（`0x10003016c`，来自 REV28-5 L3 摘录） |
| 5 | `-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]` | 未采集 | 未采集 | 未采集 | 未采集 | 12 处，全在本类（§2.3） |
| 6 | `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | 未采集 | 未采集 | 未采集 | 未采集 | **1 处**：`p_fixTopHeaderOfSubTabs`（§2.3） |
| 7 | `setHeight:` | 未采集 | 未采集 | 未采集 | 未采集 | **296 处跨模块**（§2.4） |
| 8 | `bd_setFrame:` | 未采集 | 未采集 | 未采集 | 未采集 | 静态仅分类自身 1 处（§2.4） |
| 9 | `p_refreshUIWithFetchingCallChatUsers:`（RELAY） | 未采集 | 未采集 | 未采集 | 未采集 | 5 处，其中 **1 处跨模块**：`BDGlobalConfig / liveHideEffectTab`（`0x10004f16c`） |
| 10 | `subViewRefreshHeaderController:isFirstLoadData:` | 未采集 | 未采集 | 未采集 | 未采集 | 2 处：`BDNearbyMakeFriendsSubPageController / p_refreshUIIfNeed`、`BDNearbyMakeFriendsController / p_syncTopMenuWithCurrentSortIfNeeded` |
| 11 | `refreshUI` 的 `_switchTopHeight` 写入行（**不是 hook 方法**） | 未采集 | 未采集 | 未采集 | 未采集 | 写入源 = `p_topHeight()`（REV27-P1-B 已闭合 15/15） |

**矩阵状态：11 行 × 4 列 = 44 格全部为“未采集”。** 无任何格子可标“已调用”或“本次窗口内未观测到”。

### 4.1 对象身份一致性

无运行时数据 → 无对象关系链（控制器实例 → 调用对象 → header → `setHeight:` 接收者）可建。**全部“未确认”。**

### 4.2 §4.2 门控要求的状态

按 §4.2，页面归属须以“对象地址 + 属主控制器实例 + 切换阶段”三者关联判定——三者均为运行时量，本轮一项未采。

## §5 聊天回归覆盖表引用

- 唯一表：`~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`
- SHA-256：`bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`（任务书给定值；该文件在本地工作区不可达，**未能本地复核**，按任务书写入）
- 不复制表体、不新增“本轮未闪”结论、不写“聊天回归已完整覆盖”；A4/A5 已验证起效、A1/A2 零调用为覆盖缺口等口径以唯一表为准。

## §6 每条结论的证据来源

| 结论 | 来源 |
|---|---|
| 基线与二进制身份 | **本侧复核** |
| `p_totalHeight` 7 个调用者、两个上游链 | **Minis 静态分析**（bl 扫描 `A`，两处方法体摘录 `B`） |
| `p_fixTopHeaderOfSubTabs` 12 调用者全在本类 | **Minis 静态分析**（扫描 `A`） |
| `synchronizeTopHeaderWithHeight:` 静态单一路径 | **Minis 静态分析**（扫描 `A` + `B` 摘录核对） |
| `setHeight:` 296 处跨模块调用 | **Minis 静态分析**（扫描 `A`） |
| `bd_setFrame:` 静态仅 1 处 | **Minis 静态分析**（扫描 `A`） |
| RELAY 含 1 处跨模块调用者 | **Minis 静态分析**（扫描 `A`） |
| 矩阵 44 格 / 对象关系链 | **未采集**（Altare 不可用） |

## §7 下一步（只写证据缺口）

1. **Altare SSH 恢复后**才能编 `074R28G2` 探针并采运行时（本轮阻塞项，非证据缺口）。
2. 静态侧可选补强（本轮未做，不属阻塞）：`refreshUI` / `refresh_tableView_UI` / `refresh_recommend_UI` 的上游调用者（本轮未追，避免越界）。
3. `p_fixTopHeaderOfSubTabs` 12 个调用点中除 `p_fetchTopData` 外均未附上下文摘录，若父侧要求逐条，可另轮补。

**本报告不含修法落点、不含修法建议。**
