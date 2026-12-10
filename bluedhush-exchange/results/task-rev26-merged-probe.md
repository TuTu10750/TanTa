# task-rev26-merged-probe — REV26-MERGED-PROBE-REV1 执行结果（沙箱侧）

- task_revision: `REV26-MERGED-PROBE-REV1`
- 新 build tag: `074R26M1`（二进制 `074R26M1` 出现 2 次；`074R25-20261210` / `074R26-20261210` / `074R24-20261210` 各 0 次）
- 宿主: Blued 7.50.3（076 方法表 `objc_meta-7.50.3.txt`，SHA-256 `85a518768df1718326f9bf9545ade6c7f8ed970dbfd6902d0a5f6247d58fa1fd`）
- 本轮性质：**只读探针**；修法代码 0 行；宿主业务行为 0 改动；真机未跑（真机由 Arue 按 §17 执行）
- 执行时间：2026-12-10 20:06–20:35 CST

## 0. 一句话结论

沙箱侧已产出唯一一个探针候选 build `074R26M1`（CITY-GATE 5 个采样点 + NEARBY-HEADER 17 个采样点，全部只读、全部按 076 编码归一化比对安装），代码已进 Ai-TuTu main（`c59f71f`），三件套已进 TanTa `builds/`；**H-PROD / H-APPLY / H-SWITCH-WRITE / H1 / CITY-GATE 的判定全部等真机日志**，本轮不写任何“已定位”。静态层面已确认：`totalHeight` 无 setter、`switchTopHeight` 无 setter 且写入只能走 `_switchTopHeight` ivar、`bd_setFrame:` 在宿主二进制里存在、五个 UIKit 私有候选只能运行时判定。

## 1. 接手与基线核验（§1）

- 已读 TanTa `bluedhush-exchange/HANDOFF.md` §1（2026-12-10 19:56 版）与 `instructions.md`（208 行，REV26-MERGED-PROBE-REV1）。
- **基线偏差（已核验，未自动切换）**：任务书写的基线 `7e111ecf4def33cf7abbe83417a17dba6eac83cf` 是 `2026-12-07 03:00:17 UTC` 的 `bluedhush: build log [skip ci]`，实测它是当前 main 的**祖先**（`git merge-base --is-ancestor 7e111ecf 1d031a9` 为真，两者之间只有 BUILD-LOG 一类提交）。当前 `origin/main` 实际 HEAD = `1d031a9d462ef4176707ba6c611b7eca450a6967`（2026-12-10 05:39 UTC，含 REV23F1 聊天闪修法 CHAT-FIX-A1..A5 与 REV24 探针）。
- 处置：**构建基线取 main 实际 HEAD `1d031a9`**。原因：任务书要求冻结且不得修改的 CHAT-FIX-A1..A5、D1 sessionName、FLEX 融合都只存在于 `7e111ecf` 之后的提交里，用 `7e111ecf` 会直接缺件。未覆盖、未回滚、未改写任何历史。启动头字串按 §16.4 固定写 `base=7e111ecf4def33cf7abbe83417a17dba6eac83cf`（该串是任务书指定的锚点，不是实际构建 commit；二进制里该串出现 1 次）。
- 相关文件 SHA-256（本轮最终版）：

| 文件 | SHA-256 | 说明 |
|---|---|---|
| BHProbeRev26M.h | `a58db097297bfa9a01c4e20693c689a90b0e496d945073fc759d35cdf5f856b3` | 新增，12 行 |
| BHProbeRev26M.m | `0abae2239af1e6ae304b9e37079b715f3154493e3d0e589352f9524ef0ef1e0d` | 新增，686 行 |
| BHProbeBundle.m | `221932587701433e1dcd73d34b1ea43257f8afe5cecc39ee566d70db770cc8a2` | 改（REV24 的 A9/A1/A10 钩子迁出） |
| BHProbeP1.m | `f3533300de8a8fe986fc9f50f40c085d35fb43d5aadb5aed41e4622123bd66d3` | 改（P-1c 日志补 caller0） |
| Tweak.xm | `b7b399cff0ed52b994b5610e5389612c02fa34935771bc27a8b90fc890c69f0c` | 改（+2 行：import + 安装调用） |
| Makefile | `86c12e5a5f524c1a9e3973bffd7359c9523a7906772cb7cf451858a3e9e79392` | 改（文件表 +1） |
| BHOverlay.m | `882d8f03d1432e0542d805471086ca19126dc3f5f02321f217a2baf13e76ede0` | 改（tag + base 两行） |
| BHChatLiveFix.m | `c4c672bcf9bea765e8aff86ff8d2a93a42c6758316ea2174ece928a852e23386` | **未改**（CHAT-FIX-A1..A5 冻结） |

- 运行时补丁机制入口（沿用现状，未改）：`%ctor` → 1.5s 后主队列 → `[BHOverlay install]` → `BHProbeP1Install()` → `BHProbeBundleInstall()` → `BHProbeRev26MInstall()`（本轮新增）→ `BHChatLiveFixInstall()`。全部走 `method_setImplementation` + 归一化编码比对，与既有探针同一套机制。
- 当前 REV24 build 身份：`074R24-20261210`（上一轮真机包），本轮 build 为 `074R26M1`，独立标记、未覆盖任何已冻结版本。

## 2. 交付物

- 代码：Ai-TuTu 分支 `rev26m1`
  - `38919f9d241ed1d07f25485eed5fad4988a7b57a`（父 `1d031a9`，2026-12-10 20:24:32 CST）主提交
  - `be12458e2618820bbdfaa4e3ea0f87a75d5de4c3`（2026-12-10 20:30:25 CST）修：去掉与 P-1c 重复的 numberOfRows 钩子、P-1c 日志补 caller0、重编
  - main 合并：`ea06f49`（第一次合并）→ `c59f71f`（第二次合并，含 fix），已推 origin。
- 三件套（TanTa `bluedhush-exchange/builds/`，只叫 BluedHush）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 617,322 B | `93bf8401e4137ffd0715bade0fb0dba8032ff673a0eabc86654af8026d9f223f` |
| BluedHush.dylib | 380,832 B | `bbfbeb8d641db1367f35959cea8934e61f8e604276b7b183d4078c90b743b3e6` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- dylib 为 arm64 单架构（`Mach-O 64-bit arm64 dynamically linked shared library`）；deb 内 `BluedHush.dylib` 与构建产物逐字节相同；包内另含 `libFLEX.dylib`（1,571,988 B，`ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`）与 7 份 LICENSE；deb Version `1.0.0-1`。

## 3. 探针清单（全部只读）

CITY-GATE（前缀 `probe CITY-GATE`，9 处字串）：

| 标签 | 类 / selector | 编码（076 → 期望） | 说明 |
|---|---|---|---|
| CG-1a | `BDNearbyScrollView -gestureRecognizerShouldBegin:` | `B24@0:8@16` → `B@:@` | 记 isPan、门控 ①–③、_disableScroll、**orig 原值返回** |
| CG-1b | `UIScrollView -setContentOffset:`（按类名过滤 BDNearbyScrollView） | `v24@0:8{CGPoint=dd}16` → `v@:{CGPoint=dd}` | 只记 x/y，原样调 orig |
| CG-1b | `UIScrollView -setContentOffset:animated:`（同上过滤） | `v28@0:8{CGPoint=dd}16B24` → `v@:{CGPoint=dd}B` | 只记 x/y/animated |
| CG-1c | `BDNearbyBViewController -viewDidAppear:` | `v20@0:8B16` → `v@:B` | 进页生命周期 + 门控链全貌 |
| CG-1c | `BDNearbyBViewController -viewDidDisappear:` | `v20@0:8B16` → `v@:B` | 离页节点 |

NEARBY-HEADER（前缀 `probe NEARBY-HEADER`，26 处字串）：

| 标签 | 类 / selector | 编码（076 → 期望） | 说明 |
|---|---|---|---|
| H-PROD.p_totalHeight | `BDNearbyTopFixView -p_totalHeight` | `d16@0:8` → `d@:` | ret + 12 项同刻输入 + sum/verdict + 调用栈（250ms 限流） |
| H-PROD.totalHeight | `-totalHeight` | `d16@0:8` → `d@:` | ret + p_totalHeight + 调用栈 |
| H-PROD.p_topHeight | `-p_topHeight` | `d16@0:8` → `d@:` | ret + caller0/1 |
| H-PROD.p_footerHeight | `-p_footerHeight` | `d16@0:8` → `d@:` | ret + caller0/1 |
| H-PROD.switchTopHeight | `-switchTopHeight` | `d16@0:8` → `d@:` | ret + caller0/1（H-SWITCH-WRITE 的读取侧） |
| H-PROD.atTheMomentTop/Left | `-getAtTheMomentViewTopToSuper` / `-…LeftToSuper` | `d16@0:8` → `d@:` | ret + caller0/1 |
| H-APPLY.bd_setFrame | `UIView -bd_setFrame:`（运行时发现；**只记 BDNearbyHeaderView 实例**） | 期望 `v@:{CGRect={CGPoint=dd}{CGSize=dd}}` | old/incoming/after frame + caller0..2 + 调用栈 |
| H-SWITCH-WRITE.writer.* | `-setTabSwitchView:` `-setNowTabSwitchView:` `-layoutSubviews` `-refreshUI` `-p_setupDisplayData` `-p_processFooterPoisition` | `v@:@` / `v@:` | 读 `_switchTopHeight` ivar 前后值，**仅值变化或首次**打一行 |
| H1-CARD.sceneMatchingArray | `-nearbySceneMatchingModelArray` | `@16@0:8` → `@` | count + caller0 |
| H1-CARD.p_rowForData | `-p_rowForData:` | `q24@0:8@16` → `q@:@` | ret + dataCls + caller0/1 |
| H1-CARD.cellForRow | `-tableView:cellForRowAtIndexPath:` | `@32@0:8@16@24` → `@@:@:@`（归一化 `@@:@@`） | 只记 SceneMatching 类 cell |
| H1-CARD.willDisplayCell | `-tableView:willDisplayCell:forRowAtIndexPath:` | `v40@0:8@16@24@32` → `v@:@@@` | 记 cls/hidden/frame/reuse（前 3 条 + SceneMatching） |
| （复用）P-1c.numberOfRows | `BHProbeP1` 已有单钩子 | `q32@0:8@16q24` | 本轮只补 caller0，**不重复安装** |

未安装（按 §5.3/§6.2 只记存在性）：`setTotalHeight:`（076 无、运行时无）、`setSwitchTopHeight:`（076 无、运行时无）、`_rectForTableHeaderView` / `heightForAutohidingTableHeaderView` / `_setHeightForTableHeaderViewHiding:` / `_pinsTableHeaderView` / `_isTableHeaderViewHidden`（安装时只打存在性，未装）。

## 4. 已证实（静态，本轮核验）

1. `BDNearbyTopFixView` 的 `totalHeight` **只有 getter**（076 L23202 `d16@0:8`），无 `setTotalHeight:` —— 高度是计算型，不是存储型；H-PROD 不存在“写入路径”，只有“计算路径”。
2. `switchTopHeight` 只有 getter（076 L23203），**无 `setSwitchTopHeight:`**；宿主二进制存在 ivar 名 `_switchTopHeight`（`strings Blued` 精确匹配 1 次）→ H-SWITCH-WRITE 的真实写入方式只能是 **ivar 直写**，ObjC 消息层无法 hook 到写入点。
3. `bd_setFrame:` 在宿主二进制里存在（`strings Blued` 精确匹配 1 次），可作为 H-APPLY 的运行时发现入口；本轮安装时按 `class_getInstanceMethod(UIView, sel)` 现查编码，查不到即 `installed=0` 并停手。
4. `BDNearbyHeaderView` 自身只实现 `hitTest:withEvent:`（076 L29021），不实现 `setFrame:` → 其 frame 写入走父类/宿主扩展方法，不能用“类自己的 setter”当探针点。
5. `BDNearbyScrollView` 自己实现 `gestureRecognizerShouldBegin:`（076 L10115，`B24@0:8@16`）；`setContentOffset:` 不在其方法表 → 必须挂 `UIScrollView` 再按类名过滤（本轮就是这么做的，函数体内先判类名再决定是否记日志）。
6. CHAT-FIX-A1..A5 五条安装标签在二进制里各 1 次（`A1.initWithFrame` / `A2.preferredHeight` / `A3.p_contentHeight` / `A4.p_baseHeaderHeight` / `A5.layoutSubviews`），`BHChatLiveFix.m` 相对基线 diff 为空。
7. 六个页面球中文标签在二进制里按 UTF-16LE 各 ≥1（身边 1 / 聊天 2 / 我的 1 / 访客 1 / 开屏 2 / 底栏 1）；`BHSwitch_flex_debug` 1；`BHSwitch_no_scene_match` 0。

## 5. 已排除（本轮无新增排除项）

本轮为探针构建，不做排除性结论。REV26-PRE 甲类的排除项（TopFix 67 / HeaderView 唯一子视图 / contentInset / 安全区 / 导航栏）按 §7.4 未重复验证，直接引用。

## 6. 未证实（等真机日志）

| 项 | 现状 | 判据（真机） |
|---|---|---|
| CITY-GATE ①–③ | 未采集 | `probe CITY-GATE gate` 行的 bvc/nav/tabs/tab1/gate 五值 |
| CITY-OFFSET | 未采集 | `probe CITY-GATE 1b` 的 x 序列（0 → 目标值） |
| H-PROD 109 来源 | 未定位 | `p_totalHeight` 调用栈 + 各输入 getter 的 caller0 是否指向 `p_totalHeight` |
| H-APPLY 应用方法 | 未定位 | `bd_setFrame` 行的 caller0..2 是否出现 `BDNearbyBViewController` 的具体 selector |
| H-SWITCH-WRITE 具体写入点 | 只能到“ivar 直写”这一层 | 六个 writer 探针的 `before/after changed=1` 行 |
| H1-CARD-101+8 | 未判别 | `+cellHeight`(P-1a) 的 callerMatch、`p_rowForData`/`numberOfRows` 的 caller0、无卡片态对照 |

## 7. 无法采集

- 真机运行时日志、FLEX 现场值（`allowsHeaderViewsToFloat` 等）、无卡片自然状态：本轮无设备，全部留待 §17 复测。**未把任何“预期”写成“已观测”。**

## 8. 停止条件命中

- 沙箱侧命中 0 项。
- 需真机留意：若 `probe NEARBY-HEADER` 入口行出现后突然中断，先查 `H-SWITCH-WRITE.writer.layoutSubviews` 是否刷爆（本轮已做“仅值变化才打”的限流）；若 `bd_setFrame` 行 caller 出现非宿主帧或日志量异常，按 §9(10) 停该条。

## 9. A/B/C 三态对照表（模板，真机填写）

> 表内“REV24 引用”列是上一轮真机日志的既有观测，**不是本轮数据**；本轮三列留空待填。

| 态 | REV24 引用（p_totalHeight/totalHeight/top/footer） | 本轮 H-PROD（ret/total/top/footer/switchTop/atTop） | 本轮 H-APPLY（header frame 前后） | 本轮几何 |
|---|---|---|---|---|
| A 启动初 | totalHeight=176（A1 行），同刻 p_totalHeight=277 | 待填 | 待填 | 待填 |
| B 过渡 | 277 / 176 / 101 / 67 | 待填 | 待填 | 待填 |
| C 稳态 | 277 / 277 / 101 / 67 | 待填 | 待填 | 待填 |

注：§0.4 要求“A 态 top/switchTop 必须实测，不许从 B/C 反推”，本轮探针已在 `p_totalHeight` 行同时打印 top/switchTop/atTop，满足该要求；目标高度只写 168pt，不把 A/B 实测值当目标。

## 10. C 项读值表（模板）

| 读值 | 来源 | A | B | C |
|---|---|---|---|---|
| tableHeaderView.frame.height | 本轮 `C-READS` 行 | 待填 | 待填 | 待填 |
| allowsHeaderViewsToFloat | 本轮 `C-READS` 行（FLEX 不可见时记 UNAVAILABLE_IN_FLEX） | 待填 | 待填 | 待填 |
| sectionHeaderTopPadding | 同上 | 待填 | 待填 | 待填 |
| estimatedSectionHeaderHeight | 同上 | 待填 | 待填 | 待填 |
| estimatedSectionFooterHeight | 同上 | 待填 | 待填 | 待填 |

`C-READS` 只在 `p_totalHeight` 返回值或状态发生变化时打一行，避免重复刷屏（§7.2）。

## 11. 与上一轮（REV24）的差异

- REV24 的 `A9.p_totalHeight` / `A9.switchTopHeight` / `A9.p_footerHeight`、`A1.totalHeight` / `A1.atTheMomentTop` / `A1.atTheMomentLeft`、`A10.p_rowForData` 全部**迁出** `BHProbeBundle.m`，由 `BHProbeRev26M.m` 以单一钩子重装（同一方法只允许一套 hook）。`BHProbeBundle.m` diff：+7 / −81。
- 迁移后 `BHProbeBundle.m` 保留：`A9.heightForHeader/Footer`（两轮 0 调用，保留对照）、`B3.beginRefreshing`、`B4.initWithCoder`、`D1.cellForRow`、开关状态 dump。
- 新增：CITY-GATE 5 点、H-APPLY 1 点、H-SWITCH-WRITE 6 点 + ivar 事实、H1 4 点、C 项读值、H-PROD 三个输入 getter 的 caller 记录。
- `numberOfRows` 因与 P-1c 冲突，**没有**在 `BHProbeRev26M.m` 里再装一套，只给 P-1c 补了 `caller0`（BHProbeP1.m +3/−1）。

## 12. 铁律自查（§15）

| 铁律 | 结果 |
|---|---|
| 不改高度返回值 / 不改 frame / 不改 contentInset / 不改 allowsHeaderViewsToFloat 返回 | 通过：`BHProbeRev26M.m` 里 `109` 0 处、`contentInset` 仅注释 1 处、无任何 frame 赋值；`bd_setFrame:` 探针只读后原样调 orig |
| 不写 switchTop | 通过：只读 `_switchTopHeight` ivar，无写操作 |
| 不动 CHAT-FIX-A1..A5 / FLEX 融合 / `+cellHeight` / REV21 `2b48400` | 通过：`BHChatLiveFix.m`、`BHFlex.m`、`FLEXI18N.*`、`BHProbeP1.m` 的 `cellHeight` 段 diff 为空（P1 仅 numberOfRows 日志 +1 行） |
| 同一方法一套钩子 | 通过：`numberOfRows` 冲突已发现并撤掉我方重复安装 |
| 入口日志为 0 只查安装 | 通过：每个探针入口先打 `entry` 行（CITY-GATE 1a/1b、H-PROD 全项、H-APPLY） |
| 写 replacement 前核编码（076 + 运行时 + 模拟复算） | 通过：见 `rev26-merged-method-encoding.md`，每条含 expect/actual/归一化/sim_match |
| 不全局 hook UIView setFrame: / 不无条件记全局 bd_setFrame 栈 | 通过：只挂 `bd_setFrame:`（非 `setFrame:`），且函数体第一判 `isKindOfClass:BDNearbyHeaderView`，非目标直接原样返回、不记栈 |

## 13. 安装确认（每条）

- 编译期：23 条安装点全部带 `expect / actual / 归一化 / sim_match=1`，逐条见 `rev26-merged-method-encoding.md`。
- 运行时：每条安装会在真机日志打 `probe <module> install <label> ... installed=1 enc=<真实编码> owner=<类>`；**本文件不预填任何 installed=1**，真机回传后按行核对（§17.1）。

## 14. 推送记录

| 项 | 值 |
|---|---|
| Ai-TuTu 分支提交 | `38919f9d241ed1d07f25485eed5fad4988a7b57a`（父 `1d031a9`）、fix `be12458e2618820bbdfaa4e3ea0f87a75d5de4c3` |
| Ai-TuTu main 合并 | `ea06f49`（首次）、`c59f71f`（含 fix） |
| 实际构建基线 HEAD | `1d031a9d462ef4176707ba6c611b7eca450a6967`（origin/main） |
| TanTa 推送 commit | `1f3209a`（结果 + 附件 + SHA256SUMS + builds/ 覆盖 + HANDOFF §1 更新） |
| 附件 SHA-256 清单 | `results/rev26-merged-SHA256SUMS.txt` |

## 15. 下一步

真机复测按 instructions.md §17 执行（Minis 不写代码）。回传日志后，本轮结果文件按实际数据回填第 6/9/10 节，再交父侧裁决 H-PROD / H-APPLY / H-SWITCH-WRITE / H1 / CITY-GATE。
