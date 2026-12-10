# 任务书：REV23 修复一轮——A1 安装编码 + B2 归属核查（REV23F1）

Tag: `CHAT-FLASH-FIX1-20261210`
新 build tag: `074R23F1-20261210`
基线：Ai-TuTu main 合并点 `564a28f`（REV23 合并），base=`a7102a2`（REV22）不变
归档：三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）；结果文件 `bluedhush-exchange/results/task-chat-flash-fix1.md` + `task-chat-flash-fix1-build.log`，Minis 执行完立即推 GitHub

## §0 证据锚点（REV23 验收结论，不靠猜）

1. **REV23 验收：不可交付（1 致命、1 中危、5 低危）**，见 `chat-flash-fix-verification-summary.md`（2026-12-10 12:10）。三件套已验证落盘 `~/workspace/your_files/chat-flash-fix-r23/`（deb 607,388 B `8ed98e7c…`、dylib 347,288 B `9e5cbb1b…`、plist 76 B），**不许发给 Arue 上真机**。
2. **致命 F-1：A1 `initWithFrame:` 注定装不上。** `BHCFInstall` 比对的是归一化后的实际编码 vs 原样 expect。A1 传入的 expect 是未归一化的 `"@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16"`（二进制里原样存在，已核实 1 处），按同算法模拟复算归一化后为 `"@@:{CGRect={CGPoint=dd}{CGSize=dd}}"`，≠ expect → 永远 `installed=0`，且日志里 expected 与 actual 看起来一字相同。**与 P3 的 B4 中危 M-1 完全同型 bug**，同一轮里犯了两次。A2–A5 的 expect 已是归一化形（`"d@:"`、`"v@:"`），模拟复算全部 MATCH，不受影响。A1 是本轮核心（“创建时藏”），它不装，首帧隐藏这一层完全缺失，只剩 A2–A4 高度归零 + A5 layout 重藏；A2–A4 能否单独压住 0.1 秒闪，沙箱无法证实。结果文件 §0.1“Part A 五条全部落地”不成立。
3. **中危 M-1：B2（A9 纠正）本轮零改动，任务书 §0.6 前提失实，特此纠正。** 上轮任务书称“P3 探针按裸选择子查返回 NULL”。实测：P3 提交 `a652928` 的 `BHProbeBundle.m`（blob `df31cff…`，与 `a8c14d5` 同 blob）早已是 `heightForHeaderInSection:` / `heightForFooterInSection:` + expect `d@:@q`，无任何裸选择子安装行；P3 真机日志正是这两条以 `actual=(null)` 失败。REV23 的 diff 里 B2 零行改动，真机预期与 P3 完全相同。**真正待查的是 `class_getInstanceMethod(BDNearbyTopFixView, …)` 为何返回 NULL**（076 表归属类有误，或方法实际定义在另一类/父类，或 delegate 根本不是 TopFix）。下轮须先查归属再动手，不许再写“选择子改为……”这种没发生的改动。
4. **其余已验过、没问题的不用重做**：文件一致性（结果/日志逐字节一致）、构建 EXIT=0、三件套大小 SHA 与架构、字串全对、提交链完整（45a73fa 父 a8c14d5；734526c；564a28f）、diff 恰好 6 个文件、A2–A5 与 B1/B3 实现与任务书一致、sweep 与 `BHChatKickHeaderRelayout()` 未动。
5. **低危携带项**：B1 缺失 getter 记 `-1.0` 而非 `null`（`%.1f` 格式所限，可见哨兵）；B4 kind 键表无出处、未附查过的属性清单；B4 initWithCoder 携带 P3 的 M-1（预期 installed=0，已知）；构建日志 `du`/`mv` 两行是 `make -n` 干跑 cosmetic。

## §1 本轮范围（只做以下三件）

### F1 — 修 A1 安装编码（系统性修法，不只改字面）

F1-1. **系统性修法（必做）**：在 `BHCFInstall` 里对 expect 同样做归一化，再与归一化后的 actual 比对。只改一处比较逻辑，全仓所有用 `BHCFInstall` 的安装点一次性受益。修完后 A1 的 expect 无论写归一化形还是原形都能装上。
F1-2. **字面纠正（必做，双保险）**：把 A1 传入的 expect 改成归一化形 `"@@:{CGRect={CGPoint=dd}{CGSize=dd}}"`。改完后二进制里不许再出现未归一化的 `"@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16"` 字串。
F1-3. **同型 bug 顺手清掉**：B4 `initWithCoder` 的 expect 同样没归一化（P3 M-1 携带项，预期 installed=0 是错的口径）——把它的 expect 也改成归一化形 `"@:@"`（或在 `BHPBEncOK` 里对 expect 同样归一化，取与 F1-1 同款系统性修法）。修完后 B4 真机预期改为 installed=1（filtered），结果文件不许再写 installed=0 是预期。
F1-4. 验收时必须附模拟复算：对 A1 与 B4 的 expect/actual 各跑一次归一化比对，MATCH 才算修好；只写“已修复”不附复算结果不算数。

### M1 — B2 归属核查（先查归属，再动手装）

M1-1. 先查后装：核对 076 表里 `tableView:heightForHeaderInSection:` / `tableView:heightForFooterInSection:` 的归属类到底是哪一个（表内 L23156/57 登记在 `BDNearbyTopFixView` 名下，但真机 `class_getInstanceMethod(BDNearbyTopFixView, …)` 返回 NULL）。查：该方法是否定义在 TopFix 的父类、是否定义在另一类（如 delegate 实际是另一个对象）、076 表归属是否登记错类。把查到的归属类、选择子、编码逐项写进结果文件。
M1-2. 只在找到真实归属类后，才在该类上装只读探针（带类名过滤），记录各 section 返回值（重点：header 是不是 109、footer 是不是 67）。找不到归属就不装，如实写明查过哪些类与结论，不许强行安装、不许编造。
M1-3. 结果文件必须如实写：B2 上轮零改动的原因（前提失实），以及本轮的归属核查结论。

### L1 — 低危顺手项（本轮一起清，不另开任务书）

L1-1. B1：缺失 getter 的哨兵 `-1.0` 在结果文件里注明含义（`%.1f` 格式所限），或改记 `null` 字串；二选一，写明选了哪个。
L1-2. B4 kind：附上查过的会话模型属性清单（查过哪几个属性、哪个是 kind 来源、或哪个都不是），没有清单不算修好。

## §2 铁律

- 只动 F1/M1/L1 点名的比较逻辑、字面与探针安装点；不许动 Part A 的修法逻辑、不许动 `+cellHeight`、不许合入 REV21 修法 `2b48400`、不许回滚、不许删文件。
- 同一方法只装一套钩子；写 replacement 前先核对编码（076 表 + 运行时复核）。
- 结果文件必须写明：TanTa 推送 commit、Ai-TuTu 提交（含分支与合并 commit）、实际基线 HEAD、F1-1/F1-2/F1-3 的模拟复算结果、M1-1 的归属核查结论、每条安装确认。
- **不许再写没发生的改动**：结果文件里每一条“已改/已修”都必须有 diff 行号或二进制证据对应；验收会逐条核对。

## §3 沙箱验收（Minis 自验，写进结果文件）

1. 构建 EXIT=0，0 error；三件套大小与 SHA-256 全列；dylib 为 arm64 单架构。
2. 二进制字串：`074R23F1-20261210` 出现、`074R23-20261210` 为 0、`base=a7102a2` 出现；`BHProbeBundle` ≥20；六个页面球标签与 `BHSwitch_flex_debug` 在；`"@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16"` 为 0；`BHSwitch_no_scene_match` 为 0。
3. diff 范围：相对 `564a28f` 只动 F1/M1/L1 涉及的文件；`BHFlex.m`、`BHSettings*`、面板文件、`BHRemove*.m`（除探针文件外）diff 为空。
4. 启动头字串为 `probe log boot build=074R23F1-20261210 base=a7102a2 injected=1`。

## §4 真机复测脚本（Arue 执行，Minis 不写代码）

1. 从当前 REV22/P3 上直接覆盖装，不卸 FLEXTest。装好先导日志，首行必须是 `probe log boot build=074R23F1-20261210 base=a7102a2 injected=1`，不是就停；安装块里 A1 必须是 installed=1，B4 必须是 installed=1。
2. **聊天闪（主验收）**：冷启动，立刻进聊天列表，全程录屏（60fps）。验收：前 2 秒内任何一帧都不许出现两张卡；另在冷启动 1 秒内连抓 2–3 份聊天 dump。
3. 身边：进身边页 4 次（每次等 3 秒），**下拉刷新 5 次**（日志里应有 5 条 refresh event），身边 dump×3、我的×2、聊天×2。
4. FLEX B1–B3：进同城页（等加载完）再搜 `BDDiscoveryViewController`；ⓘ 详情页往下翻找 delegate 行；点选同城元素看其 VC。截图发回。
5. 导出从启动开始的完整日志（不要 8 秒就导）。
6. 测完重装干净 REV22；闪退回滚 REV22，REV22 有问题再回 REV17；禁装 REV19/18/16/14/12/10/9。
