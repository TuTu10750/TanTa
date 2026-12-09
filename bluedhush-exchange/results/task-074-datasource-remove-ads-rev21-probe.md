# 任务 074 REV21-P1 结果 · 只读探针：TopFix 的 heightForRow 到底问不问 +cellHeight

- task_id: 074 REV21-P1 · build tag `074R21P1-20261209`
- 基线：Ai-TuTu `c3851e2`（074 REV20）；本轮代码提交 **`10f275e`**
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：探针全部装好、干净检出 0 error 编过、二进制核过；真机未测 → P-1 判定「未证实（待真机日志）」**

---

## §0 先说一件必须交代的事（本轮走偏一次，已撤回）

接手时按未闭合清单，我先做了一个「身边三卡片行数据层去除」的改动并编了包（提交 `2b48400`）。**随后拉到 Arue 已推的 REV21-P1 任务书**，其中 §0.2 已用原版反汇编证明：原版去卡片行**不碰数据层**，走的是 `+cellHeight` 归零 + 藏配对；且任务书明令「本轮只写探针，不许顺手写修法」。

处置（如实记录）：

1. `2b48400` 已用 **revert 提交 `bbab637`** 撤回，代码树与 `c3851e2` 一致（`git diff --name-only c3851e2 HEAD -- *.m` 只剩 `BUILD-LOG.md`，那是 CI 机器人写的）。
2. TanTa 上那份不合规结果文件 `results/task-074-datasource-remove-ads-rev21.md` **已删除**，三件套已换成探针版。
3. 本轮实际交付 = 下面的 P-1 探针，不含任何修法。

---

## §1 逐条回应（7 条探针）

新文件 `BHProbeP1.h`（20 行）/ `BHProbeP1.m`（306 行），全部探针与安装函数都在里面；`Tweak.xm` 只在 `[BHOverlay install];` 后加一行 `BHProbeP1Install();`（:806）；`Makefile` 文件表加 `BHProbeP1.m`（:20）；`BHRemoveSweep.m` 只加 import（:14）与一行调用（:170）；`BHOverlay.m` 只改 build tag（:13）。

| 探针 | 实现 | 安装 | 只读性 |
|---|---|---|---|
| **P-1a** `+cellHeight` | `BHProbeP1.m:103` `p1a_cellHeight` | `:295`（`classMethod=YES` → `object_getClass` 元类） | 先调 `gOrigCellHeight`，`return r`；无 `return 0.0` |
| **P-1b** `heightForRow` | `:126` `p1b_heightForRow` | `:298` | 先调 orig，`return r`；体内无任何建 cell 调用 |
| **P-1c** `numberOfRows` | `:148` `p1c_numberOfRows` | `:300` | 先调 orig，`return r` |
| **P-1d** `synchronizeTopHeaderWithHeight:` | **复用 REV20 的 r18，无新增替换** | 既有 `BHRemoveSweep.m:1042` `BHInstallSyncTopHeaderProbe`，替换 `:1030`，调用日志 `:1037` | 未改动 |
| **P-1e** 约束清单 + contentSize + 切换器 | `:198` `BHProbeDumpConstraints`、`:228` `BHProbeP1OnNearbySweep` | 唯一调用点 `BHRemoveSweep.m:170` | 只读 `header.constraints` / 视图层级 |
| **P-2r** `p_shouldShowRecommendModule` | `:161` `p2r_shouldShowRecommendModule` | `:302` | 先调 orig，`return r`；无 `return NO` |
| **P-3r** `setNearbySceneMatchingModelArray:` | `:173` `p3r_setSceneMatchingModelArray` | `:304` | 原参数原样传给 orig；无 `@[]`、无 nil 替换 |

**P-1d 说明**：任务书写「r18 在 `BHRemoveDelegatePatch.m` 安装表」，实测它在 `BHRemoveSweep.m:1028-1064`（`gR18OrigSyncTopHeader` / `r18_syncTopHeaderWithHeight` / `BHInstallSyncTopHeaderProbe`）。方法存在、只有这一套钩子，故按任务书「不许再装一套」执行——本轮 0 新增。

### 1.1 编码核对（安装前结构化比对，不符拒装）

`BHProbeEncOK`（`BHProbeP1.m:32`）做三件事：① 归一化后整串比对（只剥 ABI 偏移数字与空格）；② `method_getNumberOfArguments` 必须等于 `:` 数 + 2；③ `method_copyReturnType` 首字符必须与期望返回类型一致。另 `BHProbeDefinesSelf`（`:20`）用 `class_copyMethodList` 判「是否自己定义」，继承来的只探不钩。

| 探针 | 期望（归一化） | 076 表原文 | 表行号 |
|---|---|---|---|
| P-1a | `d@:` | `d16@0:8` | L17938 |
| P-1b | `d@:@@` | `d32@0:8@16@24` | L23155 |
| P-1c | `q@:@q` | `q32@0:8@16q24` | L23151 |
| P-2r | `B@:` | `B16@0:8` | L23122 |
| P-3r | `v@:@` | `v24@0:8@16` | L23183 |

### 1.2 日志行格式（与任务书逐字对齐）

- `probe cellHeight ret=%.1f caller0=%@ caller1=%@ caller2=%@` + 每调一行 `probe cellHeight callerMatch=%d`
- 汇总：`probe cellHeight summary entry=%d calls=%d matchTopFix=%d ret101=%d retOther=%d`
- `probe heightForRow sec=%ld row=%ld ret=%.1f modelCount=%ld`；汇总 `probe heightForRow summary entry=%d calls=%d ret101rows=%@ retOtherRows=%@`
- `probe numberOfRows sec=%ld ret=%ld`；汇总 `probe numberOfRows summary entry=%d sec0=%ld sec1=%ld`
- `probe recommendModule ret=%d`；汇总 `probe recommendModule summary entry=%d calls=%d ret1=%d ret0=%d`
- `probe sceneMatchArray inCount=%ld storedCount=%ld`；汇总 `probe sceneMatchArray summary entry=%d calls=%d`
- `probe constraint installed=1` / `probe constraint idx=%d cls=%@ first=%@ attr=%ld second=%@ attr=%ld const=%.1f active=%d`
- `probe tabSwitch found=1 frame={{%.1f, %.1f}, {%.1f, %.1f}} hidden=%d parentChain=%@` / `found=0 … hidden=-1 parentChain=nil`
- `probe contentSize h=%.1f headerH=%.1f`（每次 sweep 判定一行）
- `probe entry begin=%d`（按 3 秒间隔判定新一次进入；进入时先打上一次的汇总，再重置计数）

### 1.3 调用次数统计

**真机未测，全部计数为 0（代码侧已就绪）。** 判定所需的三次进入、调用次数、`ret101rows`、`cardHook` 等一律等真机日志，本文件不编数字。

---

## §2 静态验收（代码侧）

| 项 | 结果 |
|---|---|
| 7 条探针全在 | ✅ P-1a/b/c/e、P-2r、P-3r 均在本轮新文件；P-1d 复用 r18（0 新增） |
| 只读性 | ✅ `grep -n 'return 0.0\|return NO\|@\[\]' BHProbeP1.m` 只命中 `BHProbeEncOK` 的判空分支（`:26/40/45/51/53/56`），探针替换体内 0 命中 |
| 红线 | ✅ `grep -c 'cellForRowAtIndexPath\|visibleCells' BHProbeP1.m` = **0**（连注释都清干净了） |
| 开关 | ✅ `BHSwitch_no_scene_match` 全仓 **0** 命中 |
| 编码核对 | ✅ 5 条安装全部走 `BHProbeEncOK`，不匹配走 `installed=0 reason=expected=… actual=…` 分支 |
| 安装唯一性 | ✅ `+cellHeight` 装在元类；`synchronizeTopHeaderWithHeight:` 只有 r18 一套 |
| 既有文件改动 | ✅ 只有 4 处：`BHRemoveSweep.m` import + 1 行调用、`Tweak.xm` import + 1 行安装、`Makefile` 文件表、`BHOverlay.m` build tag。`BHRemoveSweep.m` 其余 diff 为空（`git diff` 已核） |
| 编译 | ✅ 工作树 10:29:16→10:29:37、干净检出 10:31:2x→10:31:39，**0 error 0 warning**（仅 ld64 两条历史 warning） |

### 2.1 本轮新增 BHLog 占位符/实参对照（铁律 ⑭）

| # | 位置 | 占位符 | 实参 |
|---|---|---|---|
| 1 | `:110` cellHeight 逐次 | 4 | 4（r / c0 / c1 / c2） |
| 2 | `:119` callerMatch | 1 | 1 |
| 3 | `:89` cellHeight 汇总 | 5 | 5 |
| 4 | `:91` heightForRow 汇总 | 4 | 4 |
| 5 | `:94` numberOfRows 汇总 | 3 | 3 |
| 6 | `:96` recommendModule 汇总 | 4 | 4 |
| 7 | `:98` sceneMatchArray 汇总 | 2 | 2 |
| 8 | `:138` heightForRow 逐次 | 4 | 4 |
| 9 | `:151` numberOfRows 逐次 | 2 | 2 |
| 10 | `:164` recommendModule 逐次 | 1 | 1 |
| 11 | `:182` sceneMatchArray 逐次 | 2 | 2 |
| 12 | `:200` constraint installed | 0 | 0 |
| 13 | `:204` constraint 逐条 | **8** | **8**（idx/cls/first/attr/second/attr/const/active） |
| 14 | `:219` tabSwitch found=1 | 7 | 7 |
| 15 | `:223` tabSwitch found=0 | 0 | 0 |
| 16 | `:243` contentSize | 2 | 2 |
| 17 | `:254` entry begin | 1 | 1 |
| 18 | `:290` install begin | 2 | 2 |
| 19-23 | `:262`/`:266`/`:273`/`:278`/`:281`/`:305` 安装与拒装分支 | 0/0/2/1/1/0 | 同左 |

编译器已带 `NS_FORMAT_FUNCTION`，0 warning 即无错位。

### 2.2 二进制核对（`strings -a .theos/obj/BluedHush.dylib`）

`probe cellHeight ret=` 1、`probe cellHeight callerMatch=` 1、`probe cellHeight summary` 1、`probe heightForRow sec=` 1、`probe heightForRow summary` 1、`probe numberOfRows sec=` 1、`probe numberOfRows summary` 1、`probe recommendModule ret=` 1、`probe recommendModule summary` 1、`probe sceneMatchArray inCount=` 1、`probe sceneMatchArray summary` 1、`probe constraint idx=` 1、`probe tabSwitch found=` 2、`probe contentSize h=` 1、`probe entry begin=` 1、`probe install begin` 1、`074R21P1-20261209` 1、`074R20-20261209` **0**。

---

## §3 文件指纹（`10f275e` 实测）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHProbeP1.m（新） | 306 | `8b652167a12b` |
| BHProbeP1.h（新） | 20 | `bb8ee37ccb34` |
| BHRemoveSweep.m | 1318 | `984af8bfdbd9` |
| Tweak.xm | 914 | `71da6aa23265` |
| Makefile | 28 | `abb241b307d4` |
| BHOverlay.m | 2431 | `bd8f9ab62b68` |

## §4 交付口径（三句话）

1. 代码提交 **`10f275e`** 含 `.theos/*` 构建产物（与 REV19/20 同口径）。
2. 工作树产物：dylib `b219c64660c0…`（279,048 B）、deb `2dca8c4f716f…`（84,812 B）。
3. TanTa 归档的干净检出产物：dylib `85d5582db4ea…`（279,048 B）、deb `59cbd433a90c…`（84,808 B）——同一源码两次链接 SHA 不同（ld64 每次新 LC_UUID）。

## §5 时间线

| 时刻（CST） | 事件 |
|---|---|
| 10:22–10:24 | 误做数据层改动 `2b48400`（已撤回） |
| 10:28 | 读到 REV21-P1 任务书；revert → `bbab637` |
| 10:29:16–10:29:37 | 工作树编译（0 error） |
| 10:31:0x | 提交 `446f349` → rebase 到远端 tip → **`10f275e`** |
| 10:31:2x–10:31:39 | 干净检出 `/root/clean21p1` 编译（0 error） |
| 10:32 | 三件套归档 TanTa `builds/` |

## §6 真机取证脚本（照做即可，别只导尾巴）

1. **装探针版**（从 REV20 升级）。**先开日志再操作**：`BHOverlay.log` 必须从启动那一刻开始，安装行在启动后 1.5–2 秒。
2. 进身边页 **3 次**（每次离开再进），每次进入后等 3 秒（等 sweep 跑完、约束清单打完），再做下一步。
3. 3 次进入里至少 **5 次下拉刷新**（自己数，录屏或口头报数）。
4. 取证（每份 dump 配同一时刻截图）：
   - 身边页 dump ×3（每次进入 1 份，副球「取证」单点导出）
   - 我的页 dump ×2（间隔 5 秒）
   - 聊天列表 dump ×2
   - 身边页截图 ×2（白区 + 距离/在线切换器位置，状态栏时间可见）
5. 导出**完整日志**（启动→最后一次 dump，不许截断首行），连同 7 份 dump + 截图一起上传。
6. 测完**重装 REV20** 恢复（探针版只用于采数据）。

## §7 P-1 判定（真机后照此表勾，不许猜）

| 判定 | 条件 | 判定行 |
|---|---|---|
| 通过 | 3 次进入 `+cellHeight` 每次≥1 次调用；≥1 次 `callerMatch=1`；卡片行 `heightForRow ret==101.0`；`+cellHeight ret` 同为 101.0 | `probe cellHeight summary entry=N calls=… matchTopFix=… ret101=…` |
| 不通过 | 3 次进入 0 次调用；或有调用但 `matchTopFix=0`；或 `ret101rows` 非空而 `callerMatch` 全 0 | 同上 + `probe heightForRow summary … ret101rows=…` |
| 未证实 | 全窗日志缺失/不完整；或栈字符串读不到；或 dump 不足 3 份 | — |

行号三角定位：`ret101rows`（P-1b）↔ dump 行网格里卡片 cell 的行号 ↔ `numberOfRows` 总数，三者一致才算定位成功；不一致写「行映射未闭合」。

## §8 U-2 / U-6 / U-3 的回答状态

- **U-2（67 与 277 差 101）**：未证实。本轮只备好证据链：`probe heightForRow … ret=101.0` + `probe cellHeight … callerMatch=1` 同时出现 ⇒ 101 来自 `+cellHeight`；`ret101rows` 有而 `callerMatch` 全 0 ⇒ 不来自它，下一轮按 P-4 顺序只读探 `p_totalHeight`(L23142) / `switchTopHeight`(L23203) / `p_footerHeight`(L23141) / `heightForFooterInSection:`(L23157) / `heightForHeaderInSection:`(L23156)。
- **U-6（切换器被挡）**：未证实。需要 `probe tabSwitch` 行（hidden + parentChain）+ 截图量测（@3x 除 3，中心列复核）两路；缺一路就写未证实。
- **U-3（109 还在不在）**：本轮只交底数——`probe constraint idx=N` 清单里找 `first=BDNearbyHeaderView attr=8 const≈109` 的那一条，指明 `idx`、constant、active；清单里没有就写「109 未在 header 约束里定位」。

## §9 未闭合

1. 真机全项未测（本轮只交探针）。
2. 探针版**不修白块**，header 仍应是 **277**；若变 176/67 即探针污染，停下查。
3. `sumH` 仍是死的（REV20：59 次 fallback 全 0.0），本轮不依赖它。
4. P-1b / P-2 试返 NO / P-3 换空数组：**本轮一行都没写**（连注释都没有），留待下一轮任务书。
5. 禁装名单不变：REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9。设备从 **REV20** 升级装探针版；闪退回滚 REV20，再往下 REV17。

## §10 TanTa 推送提交

- 结果文件 + 三件套首次推送提交：**`82e5168`**（TanTa `main`，推送时间 2026-12-09 10:34 CST）。
- 回填提交（本段）：`__PUSH2__`。
