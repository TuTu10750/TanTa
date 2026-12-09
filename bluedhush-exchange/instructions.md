# FLEX Stage 2 修复任务书（FLEX-S2F1-20261209，修复轮）

## §0 证据锚点（上一轮为什么没通过）

### 0.1 阻塞缺陷 M-1（中危）：`setSkippedViewPredicate` 二进制里有、源码里没有

- 独立验收结论：**不通过**（0 致命、1 中危、6 低危），报告 `flex-stage2-verification-summary.md`（106 行，17,200 B，SHA `182fa88d…`）。
- 二进制侧：`BluedHush.dylib` 内含 `setSkippedViewPredicate:` 选择器串、`B16@?0@"UIView"8` 类型编码串，以及两行日志串 `[BHFlexTest] skippedViewPredicate set (BH* excluded)` 与 `[BHFlexTest] skippedViewPredicate absent`（偏移 0x302a6 / 0x302e0 / 0x30315；`strings` 计数 2 次）。构建时的源码里确有这处调用。
- 源码侧：已提交的 `BHFlex.m`（449 行，SHA `c6ba8389…`，rev22 与 main 分支逐字节一致）内 `predicate` / `setskipped` / `excluded` / `skippedview`（大小写不敏感）出现 **0 次**；`FLEXI18N.m`、`BHOverlay.m`、`Tweak.xm` 同样 0 次。
- 结果文件称“已接入（:255 区），只调一次”是错的——:255 附近是网络监听读值与 pre-show 窗口清单，与谓词无关。
- 后果：装机的二进制本身是对的（谓词在，FLEX 点选会排除 BH* 视图），但从 Ai-TuTu 重编会静默丢掉该能力，且结果文件还写着“已接入”，源码侧无人能发现。**提交的代码 ≠ 发货的代码。**
- 结论：本包不交付真机。先把谓词调用补进源码、重编、再验。

### 0.2 上一轮已验证通过的部分（本轮不许改坏）

- 默认关（第一关键）做对了：`BHKeyFlexDebug` 不在 `BHAllKeys()` 里，启动时单独注册 `@NO`（`BHSettings.m:31`），`BHFlexSwitchOn()` 取不到值也返回 NO。
- 零加载（第二关键）做对了：`%ctor` 与 `Tweak.xm` 里 0 处 dlopen / FLEXManager / 建球；dlopen 只在点球回调 `BHFTShow`（`BHFlex.m:237`）；建球只在 `BHFlexSetEnabled` / `BHFlexRestoreIfEnabled` 两条路径。
- 12 组 hook 与白块零改动：`BHRemove.m`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHRev14Soulmate.m`、`Tweak.xm` 与 REV20（`c3851e2`）逐字节一致；卡片行关键词全仓 0 命中；探针字符串二进制里 0 次。
- 三件套移植：修法 A（:267/:277，顺序正确）、修法 B（:146，立即 + 0.3s 各一次）、汉化（363 条，TSV↔Dict.h 顺序逐条一致，生成脚本复跑逐字节复现，14 条 emoji 行齐全，三个文件与 flextest 逐字节一致）、网络监听强制关（启动写 NO + 每次 show 前读一次记日志）。
- 三件套数字全对：TanTa `builds/` 与 `builds-flex/stage2/` 两处 deb 逐字节一致，598,142 B，SHA `604345eb593d9bbe1cbf38190ca592e8cc424426e736333a7ae88235a010914e`；dylib 313,628 B，SHA `d8218bf2de24eed1bb74296afdca695f497acd1e40d18c61cb17c61f83465742`；plist 76 B，SHA `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；包内 libFLEX `ba7db9da…`；control、filter、7 份 LICENSE、thin arm64、无 FLEX 动态依赖、二进制字符串抽查计数全部与结果文件一致。
- 提交核对：Ai-TuTu `eae7425a4734ef2f6d55ea6a22a97f3c56a0ec31`，父 `c3851e2`，committer 2026-12-09 18:08:39 CST，19 个文件全在 `projects/bluedhush/`；merge `6e06d788eb0f3037b4a456c9b4dd9a77c9895907`，18:08:40 CST；TanTa 推送 `c0ec86dcaf37…`，18:10:00 CST；构建日志 SHA `8caca5fc…` 与结果文件声称值一致，`EXIT=0`，构建 18:07:51 结束。
- 未覆盖项未变：stage1 三包与 `builds-flex/libFLEX.dylib` SHA 全部未变；`builds/` 探针三件套已被 REV22 覆盖（探针版下线已记录）。

### 0.3 本轮一并修的低危缺陷（验收报告原文为准）

- L-1：结果文件行号 2 处错：`BHFlexSetEnabled` / `BHFlexRestoreIfEnabled` 称 :426/:443，实测 :428/:445（各差 2 行）；其余抽查的行号引用全部属实。
- L-2：结果文件“探针已清：`BHProbeP1.h/.m` 不存在”只对 rev22 分支成立；**main 分支 `projects/bluedhush/` 里仍有这两个文件**（HTTP 200），是 merge 从 main 历史带过来的死文件。`Makefile` 未包含、`Tweak.xm` 未 import、二进制 0 次，不进包、无功能影响。**本轮不许删**——删文件须先问 Arue，见 §2。
- L-3：结果文件“`class_addMethod` = 0”未限定范围——`BHFlex.m` 内确为 0，但 `BHRemoveDelegatePatch.m`（REV20 原样）内有 5 处调用，是 REV20 已有机制，不是新增 swizzle。
- L-4：`6e06d78` 被称为“merge 提交”，实际只有一个父提交（`60f3c32e3`），是树替换式提交；其 message“bluedhush tree takes rev22”也不准确（main 仍保留 `BHProbeP1.h/.m`，见 L-2）。源码内容本身已逐个比对一致。
- L-5：修法 B 的二选一分支未写清（任务书要求说明走 blur 替换还是 nil + 不透明底色）；实测代码与 flextest 完全一致（只做 blur 替换），无功能影响。
- L-6：构建日志 `error:` 出现 1 次未解释——是第 65 行 Makefile 回显模板里的 `Error: File $i does not exist.`，不是真实编译错误；`EXIT=0` 属实。

## §1 任务：把谓词调用补进源码，重编，再验

### 1.1 M-1 修复（唯一代码修法）

- 在 `BHFlex.m` 的 `BHFTShow` 里，dlopen 成功后、第一次 show 之前，加一次 `setSkippedViewPredicate:` 调用（只调一次，谓词为“类名以 `BH` 开头即跳过”）。
- 调不到时记日志 `skippedViewPredicate absent`，与二进制日志口径一致；调到了记 `skippedViewPredicate set (BH* excluded)`。
- 不许只改结果文件文字冒充修好；不许改动 §0.2 已验证通过的任何部分（默认关、零加载、12 组 hook、白块、修法 A/B、汉化、网络监听强制关全部原样）。

### 1.2 低危缺陷修复（只改文字说明，不动代码）

- L-1：结果文件里的 2 处行号按实测改正（:428/:445）；全文行号引用逐条实测复核。
- L-3：`class_addMethod` = 0 限定范围为 `BHFlex.m`；写明 `BHRemoveDelegatePatch.m` 的 5 处是 REV20 已有机制。
- L-4：`6e06d78` 的描述改正：单父提交的树替换式提交，message 措辞不准确；源码内容已逐个比对一致。
- L-5：修法 B 的分支写清：只做 blur 替换，不走 nil + 不透明底色。
- L-6：构建日志里 `error:` 出现 1 次的原因写清（Makefile 回显模板第 65 行，非真实编译错误）。

### 1.3 L-2 死文件：本轮不动

- main 分支 `projects/bluedhush/` 里的 `BHProbeP1.h` / `BHProbeP1.m` 是死文件（不进包、无功能影响），但**删文件须先问 Arue**，本轮不许擅自删除。
- 结果文件里写清：死文件仍在 main 分支、rev22 分支没有、等 Arue 批准后再处理。

### 1.4 重编后复核三点（M-1 闭合条件）

- 源码里 `setSkippedViewPredicate` 出现 1 次（grep 可查）；
- 二进制里 `setSkippedViewPredicate:` 选择器串与两行日志串计数与上一轮一致（2 次）；
- 三件套 SHA 更新（与上一轮 `604345eb…` / `d8218bf2…` 不同是正常的，记新值）。

## §2 铁律（沿用 Stage 2 全部铁律）

- FLEX 源码 0 改动；`libFLEX.dylib` 不重编（`ba7db9da…`）。
- 只改 `projects/bluedhush/`；不碰 `projects/flextest/`、主插件 REV20 基线文件、`builds-flex/libFLEX.dylib`、`stage1/`。
- 0 swizzle；开关默认关；网络监听强制关。
- 基线仍是 REV20 `c3851e2`；本轮成品仍为 REV22（新三件套覆盖旧 REV22，不许另起 REV23 编号）；不许碰卡片行。
- **不许删任何文件**（L-2 死文件等 Arue 批准）。
- 本轮是 FLEX 融合的第 1 轮修复；修一轮后仍不行就停手等父侧决策，不许自开第三轮。

## §3 沙箱验收

- 编译 0 error；`EXIT=0`；构建日志全文归档。
- Ai-TuTu 提交只改 `projects/bluedhush/`；父提交必须是 `c3851e2`；diff 逐项对 §1.1：谓词调用只加一处，其余代码零改动。
- M-1 三点复核（§1.4）逐项实测，缺一不可。
- deb 解开核对：control、filter、deb 内 libFLEX SHA=`ba7db9da…`、dylib 架构与依赖、二进制字符串抽查，全部与上一轮口径一致。
- 未覆盖项 SHA 复核：stage1 三包、`builds-flex/libFLEX.dylib`、`builds-flex/stage2/` 旧 REV22 三件套（将被覆盖，记覆盖前值）全部未变。
- 结果文件数字逐项实测复核，错的记下来。

## §4 交付

- 结果文件：`bluedhush-exchange/results/task-flex-stage2-fix.md`（全文，含 §3 全部核对值、M-1 三点复核结果、已翻对照表、未翻清单）。
- 构建日志：`bluedhush-exchange/results/task-flex-stage2-fix-build.log`（全文，含 `EXIT=0`）。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间。
- 成品归档 TanTa `builds-flex/stage2/` 与 `builds/`（覆盖旧 REV22 三件套），记大小与 SHA-256（两处一致）。
- Stage 2 通过/不通过待真机：结果文件一律写“待真机”，不许提前写“融合完成/能用了”。

## §5 真机步骤（给 Arue，沿用 Stage 2 §5 十步，重点看谓词）

1. 先卸载 `FLEXTest` 测试包（1.0.0-4）；再按装 REV20 的流程自签安装 REV22 新三件套（覆盖安装）。
2. 杀进程重进 → 主入口球 →「增强」→ 应有两个开关球「轨迹」「调试」，「调试」必须是**关**。证据：截图 + `BHOverlay.log`（首行 `074R22-20261209`）。
3. 关面板回身边页 → **不应有红色 FLEX 球**（只有主球与取证球）。证据：截图 + `BHFlexTest.log` 无 `dlopen` 行。
4. 点「调试」开 → FLEX 红球立即出现在右下角（与取证球不重叠）。证据：截图 + `ball created level=2001`。
5. 点「调试」关 → FLEX 球立即消失。证据：截图 + 日志。
6. 再开 → 点 FLEX 球 → 工具条全宽且 5 个词中文。证据：截图 + `dlopen ok` / `FLEXManager got` / `showExplorer called` / `networkObserverEnabled=0` / `fixA effective=1` / `skippedViewPredicate set (BH* excluded)`。
7. 点「菜单」看 Globals 行中文；点「视图层级」看“视图层级树”“筛选”；点「点选」点 header 应选中 `BDNearbyHeaderView {(0,0),(440,277)}`，**点选时 BH* 视图（面板球、取证球）不应被选中**。证据：三张截图。
8. 开关 3 次无闪退；身边页下拉刷新正常；「轨迹」开关仍可用。证据：截图 + 日志无闪退。
9. 取证球 dump 一张 + 同刻截图：header 应仍 **277**（=109+101+67），首行头像顶 ≈287pt。**变了即污染，停下查。**
10. 发回 `BHFlexTest.log` + `BHOverlay.log`（启动起完整）+ 第 2–9 步截图与 dump。**出问题立即重装 REV20 三件套（`~/workspace/your_files/`）并附 `.ips`（没有就写“未提供”）。**
