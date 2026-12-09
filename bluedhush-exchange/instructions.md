# 探针版变基任务书（PROBE-BUNDLE-REBASE-20261210，探针 + 日志修法从 REV20 变基到 REV22）

- task_id: 探针版变基 · build tag `074R21P2-20261210`（不变，与 REV1 同一 tag）
- 基线：Ai-TuTu 提交 `a7102a2eafaecf884b633080772cf9ff2047cf5c`（074 REV22 代码提交，面板重组提交，父 `f22777a`，main 合并 `05992cf`；main HEAD `f95210e7`，起草时 2026-12-10 00:56 用 GitHub API 实测仍是该提交）
- 结果文件：TanTa `bluedhush-exchange/results/task-probe-bundle-rebase.md` + 构建日志 `bluedhush-exchange/results/task-probe-bundle-rebase-build.log`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套**覆盖** TanTa `bluedhush-exchange/probe-bundle/`（见 §2.3）
- **本轮只变基线，不重做探针、不重做日志修法、不写任何修法。** 探针代码与日志修法按 REV1 验收已认可，只错基线；变基后 21 条探针与日志修法原样跟到 REV22 上。**不许在本轮顺手把 P-1b（heightForRow 返 0.0）、P-2 试探（p_shouldShowRecommendModule 返 NO）、P-3 换数组（传 `@[]`）、同城方案 A/C、聊天卡片闪修法中的任何一条做了**——做一条即验收不过。

## §0 证据锚点（Minis 已交版只错基线）

### 0.1 Minis 已交探针版的实测数据（结果文件全文 `/tmp/task-probe-bundle.md`，TanTa `results/task-probe-bundle.md`）

- 工作分支 `probe`，提交 **`1b35671`**（父 **`c3851e2`**，REV20，GitHub API 2026-12-10 00:47:13 CST）。
- 三件套：deb **87,506 B** `b8ffd625f324ba924f2f6bce6815bca020385540b42da534cc4730f3c46c3fc1`；dylib **295,700 B** `60bebcd8dca65e7217136659e9b7bb5f2ece1c0965057fec3cd7291f969a4cb4`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。已归档 TanTa `bluedhush-exchange/probe-bundle/`。
- TanTa 推送提交 `fb370da`（2026-12-10 00:49:50 CST，含结果、构建日志、`probe-bundle/` 三件套），回填 `b0a186a`。
- 结果文件 §0 第 5 条如实报的偏差：探针版**未合并进 main**。Minis 的理由：探针版树基于 `c3851e2`（REV20，无 FLEX / 无面板重组），而当前 main `f95210e7` 已是 REV22（含 FLEX 融合 + 6 页面球）；把 REV20 树合进 main 会把这两个功能回退。
- 结果文件 §1（日志根因与修法）、§2（21 条逐条）、§5（交付）写清：日志三处根因（200KB 按字节轮转切头、无启动头、fallback 原子覆写）已定位并修好；P-1 的 7 条从 main 历史 `3c71d36` 原样取回（306 行）；新增 6 条（A9/A10/B4/C4/D1/D2）在新建 `BHProbeBundle.h/.m`（203 行）；B1–B3 是 FLEX 现场查（无代码），B5 只采基线；只读性逐项核对通过；编译 `0 error`、`EXIT=0`。

### 0.2 父侧二进制核对结果（REV20 基线，不符合 REV1）

父侧独立核对已交 dylib（`60bebcd8…`）证实：`base=c3851e2` 1 处、`a7102a2` **0 处**、`page-ball` **0 处**、`BHSwitch_flex_debug` **0 处**、`BHProbeBundle` 20 处。结论：**探针代码与日志修法都在，但基线是 REV20，没有 6 球面板和 FLEX 融合**，不符合 REV1 任务书（TanTa 推送 commit `d53ebd04`，267 行，SHA `5c024143…`，基线 REV22 `a7102a2`）。

### 0.3 Arue 拍板与 Minis 担心的处置

- Arue 2026-12-10 00:32 拍板：「改成 REV22 基线，探针和插件一起。」探针版 = 完整插件（6 球面板 + FLEX 都在）+ 21 条探针，测完不用回退。
- Minis 称未合并 main 是因为 REV20 树合进 main 会回退 FLEX + 面板——**这个担心在 REV22 基线的前提下不存在**：本轮变基到 `a7102a2` 之后再合进 main，FLEX 融合与面板重组都在基线里，合并不回退任何功能。本轮必须完成 main 合并（见 §1.4），不许再以“怕回退”为由不合。
- **结论：只错基线，探针代码与日志修法认可、不重做。** 本轮唯一工作是把 `1b35671` 上的探针提交变基到 REV22、重编、重核、重归档。

### 0.4 REV1 任务书仍为准（本轮不再重抄 21 条）

- 21 条探针的探什么 / 为什么 / 形式 / 判定标准 / 解锁修法，以 REV1 任务书 §2（`task-probe-bundle-taskbook.md`，267 行，SHA `5c024143…`）为准；本任务书不再逐条重抄，缺一条即验收不过。
- 日志修法要求以 REV1 §1 为准（启动头第 1 行、追加写、单次写 + fsync、不轮转、旧文件整份改名保留）；唯一改动：启动头里的基线字串由 `base=c3851e2` 改为 **`base=a7102a2`**（见 §1.3）。
- P-1 判定、U-2 / U-6 / U-3 回答标准、取证脚本，以 REV1 §5 / §6 为准，基线一律改 `a7102a2`。

## §1 变基（把 `1b35671` 上的探针提交挪到 REV22）

### 1.1 变基对象（9 个文件，一个提交）

- 源提交：Ai-TuTu `probe` 分支 **`1b35671`**（父 `c3851e2`），9 个文件：`BHProbeP1.h/.m`、`BHProbeBundle.h/.m`、`BHOverlay.m`（日志修法 + tag）、`BHRemoveDelegatePatch.m`（C4 两行）、`BHRemoveSweep.m`（一行只读调用）、`Makefile`、`Tweak.xm`。
- 目标基线：REV22 代码提交 **`a7102a2`**（完整 hash `a7102a2eafaecf884b633080772cf9ff2047cf5c`，父 `f22777a`，main 合并 `05992cf`）。
- 方法：**cherry-pick `1b35671` 到 `a7102a2` 上**（工作分支沿用 `probe` 分支或新建分支，结果文件写清分支名；不许用树替换、不用旧树覆盖 main）。

### 1.2 冲突只许在探针接线处解，业务代码一字不动

- REV20 → REV22 之间变的只有 FLEX 融合（`BHFlex.m` 等，随 `f22777a` 进来）与面板重组（`BHOverlay.m` +30/−18、仓库内 DESIGN.md 摘要版，随 `a7102a2` 进来）；去广逻辑、白块相关代码、12 组 hook 未动。
- cherry-pick 时 `BHOverlay.m` 的日志修法 hunk 可能与面板重组的 hunk 冲突：**只许把两边都保留**（面板重组行 + 日志修法行并存），解完用 diff 逐行核对，两边的行都在。
- **REV22 业务逻辑（面板重组、FLEX 融合、去广、12 组 hook、sweep / 三态目标 / #5 改写 / y109 修法 / M-4 / M-3 / P-A 取样器）一字不动。** 除 §1.3 的启动头基线字串外，REV22 既有文件与 `a7102a2` 的 diff 必须为空（`BHOverlay.m` 除外，其 diff 只能是日志修法 + 面板重组两部分）。
- **若冲突落在业务代码上，或探针代码对不上 REV22（接线点在 REV22 里不存在、签名变了、开关 key 对不上），就停手报父侧，不许擅自改业务代码凑合，不许凭记忆重写探针代码。**

### 1.3 启动头基线字串改 `a7102a2`

- `1b35671` 里日志修法写的启动头是 `probe log boot build=074R21P2-20261210 base=c3851e2 injected=1`。变基后改为 **`probe log boot build=074R21P2-20261210 base=a7102a2 injected=1`**，启动头仍是导出文件的第 1 行。
- 这是本轮唯一允许改的探针代码内字串（基线标识）；其余探针日志格式、安装行、汇总行逐字不变。
- 结果文件 §6 取证脚本里的启动头行、REV1 §1 / §5 / §6 里的 `base=a7102a2` 写法已经是对的，照抄即可；**旧结果文件 `task-probe-bundle.md` §6 第三段“测完重装 REV20 恢复”与 §6 第一段“FLEX 现场查在 REV22 上做、装探针版之前做完”两处写法已作废**，本轮结果文件必须按 REV1 写（恢复 REV22；FLEX 现场查与代码探针取证都在探针版上做，一版走完），不许把旧写法抄进来。

### 1.4 变基后探针代码进 main（本次必须完成，不许再留分支）

- 变基提交先上工作分支，核对无误后合并进 main。合并基线：开工前先核对 main HEAD 仍是 **`f95210e7`**（完整 hash `f95210e771ae47a6408bd4265f635abf036c496a`，2026-12-09 15:20:25Z；起草时 2026-12-10 00:56 用 GitHub API 实测）。
  - 基线不对（main HEAD 已变）就**停下来报**，不许用旧提交当同步父提交，不许树替换式提交把旧树写回 main。
  - 同步方式：以当前 main HEAD 为父提交做正常合并 / 追加提交，禁止单父提交的树替换；同步描述须把真正的同步合并（含冲突）写全。
- 结果文件写清：工作分支名、变基提交 hash、合并提交 hash、新 main HEAD。合并后 `BHProbeP1.h/.m` 与 `BHProbeBundle.h/.m` 在 main 上存在（与上一轮“main 上 404”是不同的状态，写清变化原因：上一轮基线错未合，本轮基线对了才合）。

## §2 重编与核对（变基后的探针版必须同时满足两组条件）

### 2.1 二进制核对（下载 dylib 实测，缺一项即不可交付）

- `base=a7102a2` **1 处**、`074R21P2-20261210` 1 处、`BHProbeBundle` **≥20 处**。
- 6 个页面球标签各 1 处（UTF-16LE 字节级比对，`strings` 抓不到中文是正常的）：身边 / 聊天 / 我的 / 访客 / 开屏 / 底栏。
- `BHSwitch_flex_debug` 1 处；`page-ball` 1 处；`setSkippedViewPredicate` 1 处；`libFLEX` / `FLEXManager` 在。
- 21 条探针安装行全在（A1 的 5 条 `installed=1` 行 + r18 安装行 + A9/A10/B4/C4/D1/D2 各自的安装确认行，逐项列出 grep 结果）。
- `base=c3851e2` **0 处**（旧基线字串必须清零）；旧 13 球标签已清零（会话卡 / 官方号 / 我的VIP / 横幅 / 轮播）；`BHSwitch_no_scene_match` 0 处；`+cellHeight` 替换体内无 `return 0.0`、`heightForRow` 替换体内无 `return 0.0`、`p_shouldShowRecommendModule` 替换体内无 `return NO`、`setNearbySceneMatchingModelArray:` 替换体内无 `@[]` / `nil` 替换传入参数；`heightForRow` 探针体内 `cellForRowAtIndexPath:` / `visibleCells` 0 命中（`BHProbeP1.m` 与 `BHProbeBundle.m` 内亦 0；D1 的选择器字符串是 hook 目标不是调用，见上一轮结果 §2 注，写清区分）。
- header 277：探针版 header 必须仍是 277（与 REV22 一致）；变成 176 / 67 / 其他值即探针污染，停下查原因。
- 日志自验：模拟一次启动，导出日志，首行必须是启动头（`probe log boot build=074R21P2-20261210 base=a7102a2`）、末行必须是完整行、无半截行、5 条方法探针 `installed=1` 行齐全。自验不过不许交真机。

### 2.2 构建

- 干净检出，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error；三件套 SHA 重核并记录；构建日志全文归档。
- 三句话提交口径（结果文件必须写）：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。

### 2.3 三件套归档（覆盖旧的 REV20 探针版）

- 新三件套**覆盖** TanTa `bluedhush-exchange/probe-bundle/`（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，覆盖式不带版本号），**不覆盖** `builds/` 里的 REV22 面板重组三件套（deb `d5f0ca8d…`、dylib `793031ff…`），也不覆盖 `~/workspace/your_files/` 里的基线三件套。
- **旧的 REV20 探针版三件套（deb `b8ffd625…`、dylib `60bebcd8…`）作废，不许交付、不许装机**；结果文件写清旧三件套已作废、新三件套 SHA 是哪三个。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间；同步基线 `f95210e7`（见 §1.4）。

### 2.4 结果文件

- 结果文件：TanTa `bluedhush-exchange/results/task-probe-bundle-rebase.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 变基逐条回应（cherry-pick 提交、冲突处理、启动头字串改动、main 合并提交与新 HEAD）；§2 二进制核对表（逐项 grep 实测数字，不许凭记忆）；三句话提交口径；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（执行/提交/干净编译/推送四段时间自洽）；BHLog 全仓扫描表（本轮新增的每一处调用的占位符/实参数——变基未改探针代码的，写“沿用上一轮结果 §4，逐项复核无变化”并附复核 grep）；21 条探针逐条回应（安装、编码核对、日志行格式；B1–B3 写 FLEX 现场查结论——待真机；B5 写基线 + 「空表副作用待 C 过渡版实测」）；文件 SHA + 行号复核表（行号一律 grep 实测）；取证脚本（照 REV1 §6，基线 `a7102a2`，恢复 REV22，FLEX 现场查与代码探针取证都在探针版上做，一版走完）；节编号唯一且顺序正确。
- 构建日志：TanTa `bluedhush-exchange/results/task-probe-bundle-rebase-build.log`（全文，含 `EXIT=0`）。

## §3 其余照 REV1（铁律、恢复、取证，一字不改）

- **只采数据不改行为**：探针只记录、不改值（REV1 新铁律 ⑲–㉔全部继承，执行前先读一遍 REV1 §4 再动手）；header 必须仍是 277；本轮不写任何修法（P-1b / P-2 / P-3 / 同城方案 A/C / 聊天卡片闪修法全部不在本轮，连注释掉的代码也不许留）。
- **恢复与回滚**：测完重装 **REV22** 恢复（恢复用三件套 SHA 写清：deb `d5f0ca8d…`、dylib `793031ff…`，`~/workspace/your_files/` 里的面板重组三件套；装探针版前父侧已备份当前三件套）；探针版若闪退，立即回滚 REV22（当前面板三件套），REV22 若也有问题，再回滚 REV17。**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**
- **FLEX 现场查 B1–B3 直接在探针版上做**（REV1 §3.2 新决策，初版决策 (a) 已作废）：探针版 = REV22 完整插件（含 FLEX 融合，开关默认关）+ 21 条探针；顺序写死：**装探针版 → FLEX 现场查 + 代码探针取证 → 闪取证，一版走完**。
- **取证脚本照 REV1 §6**（基线改 `a7102a2`）：第一段装探针版 + FLEX 现场查 B1–B3（FLEX 步骤按 Arue 屏幕中文词写：菜单 / 视图 / 点选 / 移动 / 关闭，英文首次出现括号备注中文；Select = 点选）；第二段代码探针取证（启动起完整日志，首行 = 启动头；4 次进入 + ≥5 次下拉刷新；身边页 dump ×3、我的页 dump ×2、聊天列表 dump ×2、身边页截图 ×2）；第三段聊天卡片闪取证 C1–C3（与第二段同一次启动；冷启动后 1 秒内连抓 2–3 份聊天页 dump；闪的瞬间截图一张）。
- **第一关（真机，崩溃门控）**：启动 10 秒不崩 + 进聊天列表 3 次不崩 + **身边页连续刷新 5 次不崩**；不过不许往下做。
- **P-1 判定照 REV1 §5.3**：通过 / 不通过 / 未证实只取其一；本轮补测后若 4 个 entry 仍全 0 调用且安装行齐全、刷新已触发，则判 Fail，走 P-1b。

## §4 止损

- 本轮是变基，不是新探针轮；变基对不上、冲突落在业务代码、重编二进制核对缺项、日志自验不过，任一发生就停手报父侧，不许自开下一轮、不许擅自改业务代码凑合。
- 真机仍不通过就停手报父侧，不许自开第 2 轮。
- 探针版与白块修法、同城修法、聊天卡片闪修法是四条独立线：本轮只验收变基 + 探针与日志，不许顺手合入任何修法；发现其他线的问题只记录进结果文件，不动手。
- 探针的去除只做一次，等功能全做好完善之后再统一删；本轮不删探针，不许以“探针已采完”为由顺手删探针代码。
