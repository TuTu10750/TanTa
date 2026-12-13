# rev28-2-runtime-gating — REV28-2 运行时补采 + 静态勘误（REV28-2-RUNTIME-ACTIONS-REV1）

- task_revision: `REV28-2-RUNTIME-ACTIONS-REV1`　Tag: `REV28-2-NEARBY-GATING-RUNTIME`　build tag: `074R28G2`
- 性质：只读探针（零修法、零行为修改）；**探针已编出**（GitHub Actions），**运行时 44 格未采集**（无设备，需 Arue 跑一轮）。
- 执行时间：2026-12-13 21:26–22:40 CST

## §0 基线与构建记录

| 项 | 值 |
|---|---|
| 执行前 main HEAD | `57c2a467c691d406dbc0c6f624f46e23a2238f6a` ✓（与卷首一致） |
| 执行前 `projects/bluedhush/` 最后提交 | `6d4900933d210d8e9d444c49e6b4a54c9e841c90` ✓ |
| workflow blob SHA | `1da3101006275d2b6176b0ff9d0d2f38d8d38803`（3,035 B，与任务书一致） |
| **探针代码提交** | `3cb24c675b287c6215bc47b08b4e0e750c1a5aac`（新建 BHProbeRev28G2.h/.m + Makefile/Tweak.xm/BHOverlay.m 最小挂接） |
| 代码修正提交 | `7d208ba0e6687a6dd3871de7ae4ba4a7669b8f8d`（补 `G2NewPage` 声明） |
| workflow 修正提交 | `aef97d1`（round1）、`9fde378`（round2）、`9277662`（round3，无效）、`038fa5b`（Theos 补丁，有效） |
| **成功构建 run** | [run #133](https://github.com/TuTu10750/Ai-TuTu/actions/runs/49121257349)（`3209d7c` 之后的 `7d208ba`） |
| artifact | `bluedhush-beta`（id 16679026887，873,170 B，2026-12-20 到期） |
| build-log 自动提交 | `dee48f9`、`fd33500`、`b628257` 等（`[skip ci]`，属正常产物） |
| 编译路线 | **GitHub Actions**（本任务书临时路线）；未触碰 Altare 排队 |

### 0.1 之前四轮失败与修正（任务书 §1.4 要求写明改了什么、为什么）

| 轮 | 结果 | 失败点 | 处置 |
|---|---|---|---|
| 127 | failure | `make: LEGACYFLAGS: No such file or directory`（Theos `before-all` 阶段） | 尝试 `export LEGACYFLAGS=`（无效，已回滚） |
| 128 | failure | 同上 | 尝试 `make ... LEGACYFLAGS=`（无效） |
| 129 | failure | 同上 | 尝试 `make ... "LEGACYFLAGS="`（make 4.4 语法，仍无效） |
| 130/131 | failure | 131 起 Our sed 补丁：`sed -i 's/…/…/ file'` 在 runner 的 BSD sed 上报 `invalid command code m` | 改用 `python3` 精确改行 |
| 132 | failure | Theos 修补成功，但 C 代码报 `call to undeclared function 'G2NewPage'` | 补前向声明 |
| **133** | **success** | — | 产出 `bluedhush-beta` |

**根因（已定位并本地复现）**：Theos master `49752d39`（2026-12-13 02:50Z）的 `makefiles/targets/_common/iphone.mk` 第 117 行是
`\tLEGACYFLAGS := $(LEGACYFLAGS) -Xlinker -no_data_const`（**前导 TAB**）。该行位于 `before-all::` 规则之后、`ifeq` 条件块内，make 把它当成 `before-all` 的 **recipe** 执行（本地 GNU make 4.4.1 复现：先 echo `LEGACYFLAGS :=  -Xlinker -no_data_const`，再 `make: LEGACYFLAGS: No such file or directory`）。修正：在 CI 里把该行前导 TAB 去掉（普通变量赋值），随后构建通过。**该文件属 .github/workflows/bluedhush.yml 的构建准备步骤，未改 Theos 仓库本身、未改其他项目、未改仓库根配置。**

### 0.2 trio 验证（全部通过）

| 检查项 | 结果 |
|---|---|
| dylib 内 `074R28G2` | **6** 次（≥1 ✓） |
| 旧 tag `074R28A1F3` | **8** 次（**非 0**：来自 BHProbeRev28F1 与 P1-B/R26M 的 inactive 行字面量；这些探针在本 build **入口未启用**，不打 boot 日志，见 §1.3） |
| 旧 tag `074R28A1F2` / `074R28A1F1` / `074R27P1B` / `074R26M1` | 0 / 0 / 0 / 0 |
| dylib 内 `109` 字面量 | **16** 处，全部为既有 `[BHRemove] y109 …` 诊断串（逐条上下文已核，见 §1.4）；新探针源码 `109` 0 处 |
| 架构 | `Mach-O universal binary`：**arm64 + arm64e**（`lipo -info` 原文见下） |
| plist | 113 B，bplist 含 `com.danlan.xiaolan` 与 `com.bluecity.blued`（现行 `BluedHush.plist` 76 B 为文本格式；本轮 CI 产出的 plist 是二进制 bplist，内容等价，**格式差异需父侧确认是否可接受**） |
| deb 内嵌 dylib/plist | 与单独交付的 dylib/plist **SHA-256 逐字节一致**（`8ed05be2…` / `5f408673…`） |

`lipo -info` 原文：`Architectures in the fat file: BluedHush.dylib are: arm64 arm64e`。

三件套：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 614,684 B | `9d4278d398cd241b29216c744426641effc3b4c367295dd745786c0f22a0ae0d` |
| BluedHush.dylib | 742,624 B | `8ed05be2766c2f76f64564ee36a060e0a7adc4dc683a06316c74e26eaf9475db` |
| BluedHush.plist | 113 B | `5f408673e0225fd3fe4acd291405905b9a3ebd6dd2f9f6f86066d6824e264e8e` |

### 0.3 引用口径

按 §0.3：48/48 公式、59.0 双通道、d2（46/46 + 2/2）、TC6 5/5、ivar 456/464、白块 277、H1 拆分冻结；目标高度只写 168pt；公式核心本轮**不重采**。

## §1 探针设计与安装清单

### 1.1 文件与挂接

- 新增 `projects/bluedhush/BHProbeRev28G2.h` / `.m`（仿 BHProbeRev28F1 组织方式）。
- `Makefile` 的 `BluedHush_FILES` 末尾追加 `BHProbeRev28G2.m`（1 行改动）。
- `Tweak.xm`：`#import "BHProbeRev28G2.h"`（1 行）+ `BHProbeRev28G2Install();`（1 行）。
- `BHOverlay.m`：`kBHBuildTag` 改为 `074R28G2`（1 行）。
- 冻结文件 `BHChatLiveFix.m`、`BHFlex.m`、`BHRemove*.m`、`BHSettings*` **零改动**；旧探针文件**一个未删**。

### 1.2 安装清单（10 个 hook 方法 + 1 个 refreshUI 写入行）

| # | 方法 | 标记 | 编码（期望 → 实际来自 076 表/运行时） | 结论 |
|---|---|---|---|---|
| 1 | `-[BDNearbyTopFixView p_totalHeight]` | `R28G2.PROD.p_totalHeight` | `d@:` → `d16@0:8` | 装 |
| 2 | `-[BDNearbyTopFixView p_topHeight]` | `R28G2.PROD.p_topHeight` | `d@:` → `d16@0:8` | 装 |
| 3 | `-[BDNearbyTopFixView p_footerHeight]` | `R28G2.PROD.p_footerHeight` | `d@:` → `d16@0:8` | 装 |
| 4 | `+[BDUIDefine bd_statusBar_H]`（类方法） | `R28G2.PROD.bd_statusBar_H` | `d@:` → `d16@0:8` | 装；矩阵记 Class 身份 |
| 5 | `-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]` | `R28G2.APP.p_fixTopHeaderOfSubTabs` | `v@:` → `v16@0:8` | 装 |
| 6 | `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | `R28G2.APP.synchronizeTopHeaderWithHeight` | `v@:d` → `v24@0:8d16` | 装；记录 h 与 curH |
| 7 | `-[BDNearbyHeaderView setHeight:]` | `R28G2.SETHEIGHT` | `v@:d` → 运行时解析（ImageCorner `v24@0:8d16`） | 装：`class_addMethod` 只在本类，orig=解析到的 IMP |
| 8 | `bd_setFrame:` | — | — | **停装**（理由见 §1.5） |
| 9 | `-[BDNearbyMakeFriendsController p_refreshUIWithFetchingCallChatUsers:]`（RELAY） | `R28G2.RELAY` | `v@:B` → `v20@0:8B16` | 装；带调用者归属 |
| 10 | `-[BDNearbyMakeFriendsController subViewRefreshHeaderController:isFirstLoadData:]` | `R28G2.ENTRY.subViewRefreshHeader` | `v@:@B` → `v28@0:8@16B24` | 装 |
| W | `-[BDNearbyTopFixView refreshUI]` 的 `_switchTopHeight` **写入行** | `R28G2.WRITE.refreshUI` | `v@:` → `v16@0:8` | 装；只确认写后值 == `p_topHeight()` |

**额外安装（不在 10 个 hook 计数内、矩阵也不计入）**：`UIViewController -viewDidAppear:` / `-viewDidDisappear:` 两个**页面阶段自动标记**点（`R28G2.PAGE.*`），只用类名过滤到 5 个被跟踪页面控制器，用于 §4.2 的操作标记行。**请父侧注意：这与“矩阵 11 行 / 10 个 hook”口径不冲突（它们是标记器不是被采集方法），但确实是额外 2 个 hook 点，如实披露。**

### 1.3 旧探针在本 build 的状态（关键披露）

- `BHProbeRev28F1`（SYNC / SETHEIGHT 及其它）：**仍参与编译且在 `%ctor` 中调用**（本轮未改其代码），因此 dylib 内 `074R28A1F3` 字面量出现 8 次。
- `BHProbeRev27P1B`、`BHProbeRev26M`：`#if 0` 停用，入口只打 inactive 行。
- **风险披露**：`BHProbeRev28F1` 与 `BHProbeRev28G2` **同时安装 `synchronizeTopHeaderWithHeight:` 与 `setHeight:` 两套 hook**，这违反任务书 §4.5“同一宿主方法无两套 hook”。两套 hook 都是只读、都原样转发 orig，但**同一方法的日志会出现两份**（`[BHProbeR28]` 与 `[BHProbeG2]`），复核时须以 `[BHProbeG2]` 行为准，`[BHProbeR28]` 视为噪声。**本轮未修改 F1（不在本轮授权范围，删除/停用旧探针需 Arue 批准），故如实报告该冲突。** 若父侧要求严格单 hook，需另轮授权停用 F1。

### 1.4 `109` 字面量来源

16 处，全部属于既有 `[BHRemove] y109 …` 诊断串（`y109 probe: nested.*`、`nearby y109 constraintFIX`、`y109 frameFallback`、`y109 backtrace`、`y109 bt[%lu]`）。新探针 `BHProbeRev28G2.m` 内 `109` **0 处**。

### 1.5 `bd_setFrame:` 停装决定

- 依据：REV28-1 已裁定该 selector 的 owner 为**通用类方向**（`BDAdAutoTrackExposure` 分类 `cls` 槽 NULL、影响面不可控），REV28-1 探针因此停装；本轮 §3.2 明确“拿不准就停装并报告”。
- 本轮**未做** owner 探测（不运行、不记录“推测”）。
- 矩阵对应行标 **未采集（停装）**，理由写明，不是漏采。

## §2 静态勘误（逐项）

| # | 原报告（`127e66c`） | 勘误 | 依据 |
|---|---|---|---|
| 1 | `p_fixTopHeaderOfSubTabs` 调用者 **12** 处 | **13** 处（p_fetchTopData 1 + p_deselectPlaceMarkLogic 1 + p_fetchLocalCallState: 1 + canPerformClickCallAction 6 + p_syncTopMenuWithCurrentSortIfNeeded 4；“全在本类”成立 13/13） | `results/rev28-2-disasm/A-static-callers.txt` 的 `## p_fixTopHeaderOfSubTabs  IMP=0x1000304c8` 段 |
| 2 | `setHeight:` 调用点 **296** | **295** 个唯一地址 / 162 个 caller 类 | `A-static-callers.txt` 的 `## setHeight:` 段（按行去重后 295） |
| 3 | p_fix 方法体内 `totalHeight` 的 bl 地址 `0x100030500` | **`0x1000304fc`**（`0x100030500` 实为 `mov x0,x20`；synchronize 的 bl 仍在 `0x100030504`） | `B-BDNearbyMakeFriendsController-p_fixTopHeaderOfSubTabs-0x1000304c8.txt` |
| 4 | “静态上是单一路径”“全部是/全部来自” | 降级为 **bl-to-stub 扫描范围内**；未排除：尾调用 `b` 到桩、`blr` 间接调用、直接 `bl _objc_msgSend`、`performSelector:`/NSInvocation/动态构造 selector、block 内经上述路径 | 扫描方法本身（只统计 `bl`） |
| 4b | synchronize 表述 | “bl-to-stub 扫描只命中 1 处（`0x100030504`）；尾调用/间接/动态派发未排除。” | 同上 |
| 5 | “宿主其他模块走 objc_msgSend，静态 bl 不可见” | **删除该理由**（stub bl 正是 objc_msgSend 常规编译形态）。改写为：静态 bl-to-stub 扫描仅命中分类自身 1 处（`0x100007334`），入口不在该 selector 的直接发送上（如经 setFrame: 交换进入，属 REV28-1 范围），静态无法穷举其调用方，派发/递归结论不在本项 | `A-static-callers.txt` `## bd_setFrame:` 段 |
| 6 | 摘录完整性 | **选择“补摘录”**：`refresh_ad_midway_UI` / `p_reloadCallModuleDisplay` 的调用上下文 + synchronize 被调用者汇总，存 `results/rev28-2-runtime-disasm/`（3 个文件） | 见附件目录 |
| 7a | `static-callers.txt` 与 `A-static-callers.txt` 重复 | 承认重复（`static-callers.txt` 为生成中间件）；本轮附件只保留 A/B/C 三类，未再复制 | 目录清单 |
| 7b | TanTa commit 短哈希 | 全哈希：静态结果 `127e66c…`（见 TanTa git log）、回填 `21ff946…`；本轮 commit 见下方推送记录 | — |
| 7c | p_reload 上游描述 | 直接上游是 `BDNearbyTopFixView` 三个方法（`p_requestCallChatUsersWithMomentStatus:`×2、`reapplyCallChatModelFilterIfNeeded`），**非控制器直接触发** | `A-static-callers.txt` |
| 7d | 矩阵行 4 `bd_statusBar_H` 静态列 | 标 **“本轮未全扫，引 REV28-5”**（REV28-5 L3 摘录：调用者 `p_totalHeight` `0x10003016c`） | `rev28-5-disasm/L3-*.txt` |
| 7e | `LC_ENCRYPTION_INFO_64` 命名 | 本机解析结果为 `LC_ENCRYPTION_INFO`（cmd 0x2c，cryptoff 16384、cryptsize 128303104、cryptid 0）；REV28-5 报告写作 `_64`，按本次实测勘误命名 | 本轮 Mach-O 头解析 |

## §3 运行时采样

**未采集（无设备）**。操作标记行、调用有无、对象身份、RELAY / p_fix 归属、同高守卫区分 —— 全部待 Arue 执行后回填。

探针已就绪的能力（供回填时核对）：

| 能力 | 对应日志字段 |
|---|---|
| 页面阶段自动标记 | `[BHProbeG2] PAGE enter/exit seq=… role=nearby|city|chat|mine|nearbyBVC vc=… cls=…` |
| 生产链同刻成组 | `G2-PROD` 行含 `top/footer/statusBar/inputs/formula`，`inputs<3` 即未凑齐 |
| 同高守卫区分 | `G2-HIT method=synchronizeTopHeaderWithHeight … h=… curH=… guard_skip=0/1` |
| RELAY / p_fix 调用者归属 | `caller=` 字段（跳过 BluedHush 帧后的前 3 个宿主帧；无宿主帧记 `(caller-unconfirmed)`） |
| 写入行 | `G2-WRITE … before/after/topNow/writeMatchesTop` |

## §4 「方法 × 页面」矩阵（44 格）

**全部 44 格 = 未采集**（无设备，探针已编好待跑）。列语义：同城页列只记覆盖窗内观测到/未观测到，不作 REV28-3 证据。

| # | 方法 | 身边页 | 聊天页 | 我的页 | 同城页 | 静态归属（勘误后口径） |
|---|---|---|---|---|---|---|
| 1 | p_totalHeight | 未采集 | 未采集 | 未采集 | 未采集 | 7 处调用者，全在 `BDNearbyTopFixView`（bl-to-stub 范围内） |
| 2 | p_topHeight | 未采集 | 未采集 | 未采集 | 未采集 | 9 处（refreshUI×1、p_totalHeight×1、refresh_ad_midway_UI×1、p_associatedFreeViewOnFixView:×3、refresh_tableView_UI×1、refresh_recommend_UI×1、p_reloadCallModuleDisplay×1） |
| 3 | p_footerHeight | 未采集 | 未采集 | 未采集 | 未采集 | 3 处（refreshUI×2、p_totalHeight×1） |
| 4 | +[BDUIDefine bd_statusBar_H] | 未采集 | 未采集 | 未采集 | 未采集 | **本轮未全扫，引 REV28-5**：调用者 `p_totalHeight`（`0x10003016c`） |
| 5 | p_fixTopHeaderOfSubTabs | 未采集 | 未采集 | 未采集 | 未采集 | **13 处**，全在本类（勘误 1） |
| 6 | synchronizeTopHeaderWithHeight: | 未采集 | 未采集 | 未采集 | 未采集 | 1 处（`0x100030504`），尾调/间接/动态未排除（勘误 4b） |
| 7 | setHeight: | 未采集 | 未采集 | 未采集 | 未采集 | **295** 处 / 162 类（勘误 2）；相关发送仅 synchronize 1 处 + TopFixView 4 处 |
| 8 | bd_setFrame: | 未采集（**停装**） | 同左 | 同左 | 同左 | 静态仅分类自身 1 处（`0x100007334`） |
| 9 | p_refreshUIWithFetchingCallChatUsers:（RELAY） | 未采集 | 未采集 | 未采集 | 未采集 | 5 处；跨模块 1 处 `BDGlobalConfig / liveHideEffectTab`（`0x10004f16c`），其余 4 处在附近页控制器 |
| 10 | subViewRefreshHeaderController:isFirstLoadData: | 未采集 | 未采集 | 未采集 | 未采集 | 2 处（`p_refreshUIIfNeed`、`p_syncTopMenuWithCurrentSortIfNeeded`） |
| 11 | refreshUI `_switchTopHeight` 写入行（**不是 hook 方法**） | 未采集 | 未采集 | 未采集 | 未采集 | 写值 = `p_topHeight()`（REV27-P1-B 15/15 已闭合） |

### 4.1 对象关系链

无运行时数据 → 无链可建，全部“未确认”。

## §5 聊天回归覆盖表引用

- 唯一表：`~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`
- SHA-256：`bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`（任务书给定；**本机不可达该路径，未能本地复核**）
- 不复制表体、不新增“本轮未闪”、不写“已完整覆盖”；A4/A5 已验证起效、A1/A2 零调用为覆盖缺口等口径以唯一表为准。

## §6 结论证据来源

| 结论 | 来源 |
|---|---|
| 基线与 workflow blob | **本侧复核** |
| 127–133 各轮失败点与根因 | **Actions 运行日志**（API 取 job log）+ **本地 make 4.4.1 复现** |
| 三件套 SHA / tag 计数 / 架构 / plist / deb 内嵌一致 | **本侧复核**（sha256sum、字节扫描、lipo、ar+tar） |
| 静态勘误 1–7 | **Minis 静态分析**（A/B/C 附件 + REV28-5 摘录 + 本轮 Mach-O 解析） |
| 44 格矩阵运行时值 | **未采集** |

## §7 下一步（只写证据缺口）

1. **Arue 执行九步采样**（清单见 §8），回传 `BHOverlay.log` 后回填 §3/§4。
2. **单 hook 冲突**：`BHProbeRev28F1` 与 `BHProbeRev28G2` 同时 hook `synchronize`/`setHeight`，需父侧裁决是否授权停用 F1 后再采样（当前状态可采，但日志双份）。
3. plist 格式（bplist 113 B vs 现行 76 B 文本）需父侧确认是否影响侧载流程。

**本报告不含修法落点、不含修法建议。**

## §8 Arue 执行清单（大白话）

1. 覆盖安装 `BluedHush.deb`（不卸 FLEXTest）。
2. 打开 Blued，确认悬浮球出现。
3. 进「身边」页，**等 3 秒**。
4. 在「身边」列表**下拉刷新 2 次**。
5. 点进**聊天页**（任一会话），停 2 秒，返回「身边」。
6. 点进**我的页**，停 2 秒，返回「身边」。
7. 从右往左**左滑切到同城页**，停 2 秒，再切回「身边」。
8. 在「身边」做一次 **dump**。
9. 文件 → 我的 iPhone → Blued → `BHOverlay.log` → **全量导出**发回。

测完不要求重装 REV22（闪退才回滚）。日志查找：首行 `build=074R28G2`、`[BHProbeG2] PAGE`、`[BHProbeG2] G2-PROD`、`G2-HIT`、`G2-WRITE`。

## §9 推送记录

| 项 | 值 |
|---|---|
| TanTa 推送 commit（结果+三件套） | `b647ba836dc1987f2d8a4c6c60fd26ca78b0bb0f` |
| 探针代码 commit | `3cb24c675b287c6215bc47b08b4e0e750c1a5aac` |
| 代码修正 commit | `7d208ba0e6687a6dd3871de7ae4ba4a7669b8f8d` |
| Theos 补丁 commit | `038fa5b56eb76bfe2780254cb57edf1fca671a45` |
| Actions run（成功） | https://github.com/TuTu10750/Ai-TuTu/actions/runs/49121257349 （run #133） |
| artifact | `bluedhush-beta` / id 16679026887 |