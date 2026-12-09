# FLEX Stage 2 第二轮修复任务书（FLEX-S2F2-20261209，修复轮）

## §0 证据锚点（真机首测为什么没通过）

### 0.1 阻塞缺陷：点球 19 次，`dlopen` 全败，菜单一次没出来

- 真机分析报告：`flex-stage2-device-analysis.md`（2026-12-09 19:51–19:52 CST，日志 `BHFlexTest-10152c57.log` 第 539–655 行、dump 两份、截图一张）。
- Arue 真机结果：白块还在（header 仍是 277，见 §0.2）；开关开后红色 FLEX 球出现，但点球后 FLEX 菜单未出现。
- 计数（19:51:40–19:52:20，24 秒内）：
  - `ball tap` **19 次**（首击 19:51:56，末击 19:52:20）——点击进了回调，不是触摸 / hit-test 问题。
  - `dlopen fail` **38 次**（19 击 × 2 条路径），每次都是 `no such file`：
    - 候选 A（19 次）：`dlopen try /private/var/containers/Bundle/Application/3C8D9B4B-1785-4516-9C7A-D66297AFDE6F/Blued.app/Frameworks/libFLEX.dylib` → `dlopen fail … (no such file)`（dlopen 内部还试了 `/private/preboot/Cryptexes/OS/…` 前缀，同样没有）。
    - 候选 B（19 次）：`dlopen try /Library/Application Support/FLEXLoader/libFLEX.dylib` → `dlopen fail … (no such file)`。
  - `FLEXManager nil` **19 次**（每击一次）——`BHFTShow` 在 `objc_getClass("FLEXManager")` 为空后直接 return。
  - `showExplorer called` **0 次**、`pre-show` 0 次、`skippedViewPredicate` 0 次、i18n 扫描 0 次——第 6 步的判定点（`skippedViewPredicate set (BH* excluded)`）一次没出现，不是因为谓词逻辑坏了，是因为流程在 dlopen 那步就断了，后面的代码一行都没跑到。
- 不是闪退 / 超时 / AMFI 拒签（失败原因是 `no such file`，签名那关还没走到），不是装错包（两份 dump 首行都是 `074R22-20261209`），不是窗口层级问题（代码根本没走到窗口那一步）。

### 0.2 根因：`dladdr()` 拼出的“同目录”根本不是 deb 的落盘目录

- 代码对照（`BHFlex.m`，rev22 `4f2d79d`，465 行）：
  - :217–226 `BHFTNeighborPath()`：`dladdr((void *)&BHFTTryDlopen, …)` 取**自身 dylib 被加载的路径**，去目录拼 `libFLEX.dylib`。日志里候选 A 是 `Frameworks/…`，说明真机上 `BluedHush.dylib` 自身就是从 `Blued.app/Frameworks/` 里加载的——自签注入流程把 tweak dylib 注进了 App 包内，不是运行时从 `DynamicLibraries/` 加载。
  - :237–250 `BHFTShow()`：先 dlopen（A 不成再试 B），再 `objc_getClass("FLEXManager")`，拿不到就记 `FLEXManager nil` return；`setSkippedViewPredicate` 在 :254–268，在 `FLEXManager got` 之后——本次一次没走到。
- REV22 的 deb 经独立核对确实含 `libFLEX.dylib`（1,571,988 B，SHA `ba7db9da…`），但只放在 `var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`，且 deb 无 postinst 脚本——没有任何一步把它拷进 `Frameworks/`；而代码的两条候选路径（`dladdr` 邻居、`FLEXLoader`）都不指 `DynamicLibraries/`。
- **S2 任务书的错误假设**：S2 任务书 §1① 写“把 `libFLEX.dylib` 拷进 deb 的 `Library/MobileSubstrate/DynamicLibraries/`（与 `BluedHush.dylib` 同目录，候选 A 的 `dladdr()` 拼路径才能找到它）”——这个“同目录”假设是错的：**deb 里同目录 ≠ 真机加载时同目录**。真机上 tweak dylib 的加载位置由自签注入流程决定（`Frameworks/`），不是 deb 的 layout 决定。
- Stage 1 对照：同一条候选 A 路径当时是通的——16:47:49 `dlopen try …/Blued.app/Frameworks/libFLEX.dylib` → `dlopen ok`；17:45:05 同样 ok。当时 `libFLEX.dylib` 确实在 App 包的 `Frameworks/` 里。
- App 容器变了：Stage 1 的 bundle 路径 UUID 是 `8EF9A377…`（15:12）、`D25DC76B…`（16:47）、`8B6E5236…`（17:45）；本次是 `3C8D9B4B-1785-4516-9C7A-D66297AFDE6F`——App 在两次测试之间重装 / 重签过，旧包 `Frameworks/` 里的 `libFLEX.dylib` 副本随旧包一起没了，新包里没人再放一份。
- 未闭合小项（不影响根因判定）：Stage 1 时 `libFLEX.dylib` 是怎么进 `Blued.app/Frameworks/` 的（安装工具自动把 deb 里全部 dylib 注进包内，还是 Arue 手动拷的），现有证据里没有记录。结果文件里如实写“未记录”，不许猜。

### 0.3 上一轮已验证通过的部分（本轮不许改坏）

- S2F1 验收结论：**沙箱侧通过**（0 致命、1 中危、3 低危），报告 `flex-stage2-fix-verification-summary.md`（109 行，17,846 B，SHA `8a9384d6…`）。
- M-1 已闭合：源码里 `setSkippedViewPredicate` 出现 1 次（`BHFlex.m:257`），在 `BHFTShow` 内、dlopen 成功与 `FLEXManager got` 之后、第一次 show 之前，静态 `gFTSkippedSet` 守卫只调一次，谓词为类名以 `BH` 开头即跳过；二进制选择器 1 次、类型编码 `B16@?0@"UIView"8` 1 次、两行日志串合计 2 次，与上一轮一致。
- 默认关做对了：`BHKeyFlexDebug` 不在 `BHAllKeys()` 里，启动时单独注册 `@NO`（`BHSettings.m:31`），`BHFlexSwitchOn()` 取不到值也返回 NO。真机复核：19:51:40 `restore enabled=0`，19:51:52 `switch=on` → `ball created level=2001`，开关开 → 球出现正常；dlopen 只在点球时发生，开关开时没 dlopen，零加载守住了。
- 零加载做对了：`%ctor` 与 `Tweak.xm` 里 0 处 dlopen / FLEXManager / 建球；dlopen 只在点球回调 `BHFTShow`；建球只在 `BHFlexSetEnabled` / `BHFlexRestoreIfEnabled` 两条路径。
- 12 组 hook 与白块零改动：`BHRemove.m`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHRev14Soulmate.m`、`Tweak.xm` 与 REV20（`c3851e2`）逐字节一致；卡片行关键词全仓 0 命中；探针字符串二进制里 0 次。
- 三件套移植：修法 A（:267/:277，顺序正确）、修法 B（:146，立即 + 0.3s 各一次，只做 blur 替换）、汉化（363 条）、网络监听强制关（启动写 NO + 每次 show 前读一次记日志）。
- 三件套数字全对：TanTa `builds/` 与 `builds-flex/stage2/` 两处 deb 逐字节一致，598,140 B，SHA `4ed571199f882ffc3373a648a2baf537182e37a50dec67b144fa5cf0ee04f11f`；dylib 313,628 B，SHA `d8218bf2de24eed1bb74296afdca695f497acd1e40d18c61cb17c61f83465742`；plist 76 B，SHA `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；包内 libFLEX `ba7db9da…`；control、filter、7 份 LICENSE、thin arm64、无 FLEX 动态依赖、二进制字符串抽查计数全部与结果文件一致。
- 白块现状（已知，不当新问题）：header 仍是 277（`BHOverlay-29c9dd0e.log` :9–11：`nearby target state: card=1 call=0 -> safe(277) target=277.0 (headerH=277.0)`；两份 dump 首行 cell 顶都在 277.0；截图导航栏下空白仍在）。REV21 修法 shelve 中，本轮不碰。
- 真机上修法 A / B 本次未观测：`BHFTShow` 在 `FLEXManager nil` 处提前 return，修法 A（key 恢复 + 强制帧）和修法 B（换玻璃）的代码都没跑到；Stage 1 的“小球窗抢 keyWindow”问题本次既没复发也没被证实，是**未观测**，不是“已修好”也不是“又坏了”。
- S2F1 的 M-2（中危，不阻塞真机）：Minis 的 main 同步（`7d04f8b`）基线陈旧（父 `60f3c32e3`），把父侧 18:42 已删的两个探针死文件又带回了 main HEAD（`3c71d36`）。父侧已于 19:41 在当前 main HEAD 上重新删过一次——删除提交 `00922291`（.h，19:40:49 CST，父 `3c71d36`）+ `8253183e`（.m，19:41:05 CST），当前 main HEAD `8253183e`，两路径已验不存在。**本轮同步基线必须是 `8253183e`，见 §1.4。**

## §1 任务：加候选 C，重编，再验

### 1.1 候选 C 修法（唯一代码修法，首选）

- 在 `BHFlex.m` 的 `BHFTShow` 里，dlopen 候选在 A、B 之外加候选 C：`/var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`（deb 实际落盘处）。
- 尝试顺序：**A → C → B**。每条候选单独记日志：`dlopen try <路径>` 与结果（`dlopen ok` 或 `dlopen fail <dlerror() 原文>`），每条候选的 `dlerror()` 原文必须逐字记进日志与结果文件，不许只写“失败”。
- 其余代码零改动：谓词调用（`BHFlex.m:257`，:254–268 块）、修法 A、修法 B、汉化 363 条、网络监听强制关、默认关、零加载、12 组 hook、白块现状全部原样保留，不动。
- 不许只改结果文件文字冒充修好；不许改 deb 的安装流程（不加 postinst、不改 control、不改 filter、不动 deb layout）；不许改 `libFLEX.dylib` 本身。

### 1.2 若候选 C 报签名错误：停下来，不许自发明修法

- 若候选 C 的失败不是 `no such file` 而是签名类错误（例如 AMFI / 代码签名校验失败，以 `dlerror()` 原文为准）：**不许擅自改安装流程、不许自己发明修法 B**（不许把 libFLEX 拷进 `Frameworks/`、不许改注入方式、不许换加载手段）。
- 把 `dlerror()` 原文逐字写进结果文件，停下来报上来，等父侧决定。结果文件里写清：候选 A / C / B 各自的 `dlerror()` 原文、三条路径的尝试结果、以及“候选 C 签名失败”这一结论。
- 备选修法 B（改安装：把 `libFLEX.dylib` 与 `BluedHush.dylib` 一起注进 `Blued.app/Frameworks/`，复现 Stage 1 能跑的条件）**不在本轮范围内**——做之前须先弄清 §0.2 的未闭合小项（Stage 1 它是怎么进去的），否则下次重装 App 还会掉；是否走修法 B 由父侧定。

### 1.3 铁律新增：结果文件必须写清三项实测值，不许按 deb layout 推断

- 以下三项必须写进结果文件，且必须是**实测值**，不许按 deb layout 或代码推断：
  1. tweak dylib（`BluedHush.dylib`）的 `dladdr()` 实际落点（真机日志里的 `dlopen try` 路径为准）；
  2. `libFLEX.dylib` 的实际落盘路径（deb 内路径 + 真机上实际存在的位置，逐项核对）；
  3. 签名方式（两个 dylib 各自是怎么签的、随谁的签名走的，实测为准）。
- S1 任务书 §1.2 第 4–5 条本来要求写这三项，但从来没人写进结果文件，S2 才会在错误假设上继续盖楼。本轮起这是铁律：缺一项，验收不通过。

### 1.4 基线核对（开工前先核对，基线不对就停）

- 代码基线：rev22 分支 HEAD **`4f2d79d`**（S2F1 结果，`BHFlex.m` 465 行，SHA `d230844f…`）。本轮 diff 相对 `4f2d79d`：只改 `BHFlex.m`（加候选 C），其余文件逐字节一致。
- main 同步基线：**必须是当前 main HEAD `8253183e`**（19:41 重新删过探针死文件之后的状态）。
  - 同步前先核对：main HEAD 仍是 `8253183e`；`BHProbeP1.h/.m` 在 main 上不存在（404）。
  - 基线不对（main HEAD 已变、或两个死文件又回来了）就**停下来报**，不许用旧提交当同步父提交，不许树替换式提交把旧树写回 main。
  - 同步方式：以当前 main HEAD 为父提交做正常合并 / 追加提交，禁止单父提交的树替换。

## §2 铁律（沿用 Stage 2 全部铁律 + 本轮新增）

- FLEX 源码 0 改动；`libFLEX.dylib` 不重编（`ba7db9da…`）。
- 只改 `projects/bluedhush/`；不碰 `projects/flextest/`、主插件 REV20 基线文件、`builds-flex/libFLEX.dylib`、`stage1/`。
- 0 swizzle；开关默认关；网络监听强制关。
- 基线：代码基线 rev22 `4f2d79d`；main 同步基线当前 main HEAD `8253183e`（§1.4）；本轮成品仍为 REV22（新三件套覆盖旧 REV22，不许另起 REV23 编号）；不许碰卡片行。
- **不许删任何文件**（`.theos` 构建产物 51 项仍在 main 树里，单独清理，删前仍按规矩先问 Arue）。
- 结果文件必须写清 §1.3 的三项实测值，缺一项验收不通过。
- 候选 C 签名失败时不许自发明修法（§1.2）。
- 本轮是 FLEX 融合的第 2 轮修复；修一轮后仍不行就停手等父侧决策，不许自开第三轮。

## §3 沙箱验收

- 编译 0 error；`EXIT=0`；构建日志全文归档。
- Ai-TuTu 提交只改 `projects/bluedhush/`；rev22 分支父提交必须是 `4f2d79d`；diff 逐项对 §1.1：只加候选 C，其余代码零改动。
- 候选 C 三点复核：
  - 源码里候选 C 路径字符串出现 1 次，位置在 `BHFTShow` 内、候选 A 之后、候选 B 之前；
  - 二进制里候选 C 路径串与 `dlopen try` / `dlopen fail` 日志串计数与源码一致；
  - 三件套 SHA 更新（与上一轮 `4ed57119…` / `d8218bf2…` 不同是正常的，记新值；dylib 若逐字节相同须写明原因）。
- main 同步核对：同步提交的父提交必须是 `8253183e`；同步后 `BHProbeP1.h/.m` 在 main 上仍不存在；main 与 rev22 的树比对（排除 `.theos` 与 `BUILD-LOG.md`）除同步提交本身外全部一致。
- deb 解开核对：control、filter、deb 内 libFLEX SHA=`ba7db9da…`、dylib 架构与依赖、二进制字符串抽查，全部与上一轮口径一致。
- 未覆盖项 SHA 复核：stage1 三包、`builds-flex/libFLEX.dylib`、`builds-flex/stage2/` 旧 REV22 三件套（将被覆盖，记覆盖前值）全部未变。
- 结果文件数字逐项实测复核，错的记下来；§1.3 三项实测值缺一不可。

## §4 交付

- 结果文件：`bluedhush-exchange/results/task-flex-stage2-fix2.md`（全文，含 §3 全部核对值、候选 C 三点复核结果、§1.3 三项实测值、已翻对照表、未翻清单）。
- 构建日志：`bluedhush-exchange/results/task-flex-stage2-fix2-build.log`（全文，含 `EXIT=0`）。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间。
- 成品归档 TanTa `builds-flex/stage2/` 与 `builds/`（覆盖旧 REV22 三件套），记大小与 SHA-256（两处一致）。
- Stage 2 通过/不通过待真机：结果文件一律写“待真机”，不许提前写“融合完成/能用了”。

## §5 真机步骤（给 Arue，沿用 Stage 2 §5 十步，重点看候选 C 与复测标准）

1. 先卸载 `FLEXTest` 测试包（1.0.0-4）；再按装 REV20 的流程自签安装 REV22 新三件套（覆盖安装）。
2. 杀进程重进 → 主入口球 →「增强」→ 应有两个开关球「轨迹」「调试」，「调试」必须是**关**。证据：截图 + `BHOverlay.log`（首行 `074R22-20261209`）。
3. 关面板回身边页 → **不应有红色 FLEX 球**（只有主球与取证球）。证据：截图 + `BHFlexTest.log` 无 `dlopen` 行。
4. 点「调试」开 → FLEX 红球立即出现在右下角（与取证球不重叠）。证据：截图 + `ball created level=2001`。
5. 点「调试」关 → FLEX 球立即消失。证据：截图 + 日志。
6. 再开 → 点 FLEX 球 → 工具条全宽且 5 个词中文。**复测标准：点球后日志须依次出现 `dlopen ok` → `FLEXManager got` → `skippedViewPredicate set (BH* excluded)` → `showExplorer called` → `fixA effective=1`。** 缺任何一步即未通过，记下缺在哪一步、以及 `dlopen try` 的实际路径与 `dlerror()` 原文。证据：截图 + 日志。
7. 点「菜单」看 Globals 行中文；点「视图层级」看“视图层级树”“筛选”；点「点选」点 header 应选中 `BDNearbyHeaderView {(0,0),(440,277)}`，**点选时 BH* 视图（面板球、取证球）不应被选中**。证据：三张截图。
8. 开关 3 次无闪退；身边页下拉刷新正常；「轨迹」开关仍可用。证据：截图 + 日志无闪退。
9. 取证球 dump 一张 + 同刻截图：header 应仍 **277**（=109+101+67），首行头像顶 ≈287pt。**变了即污染，停下查。**
10. 发回 `BHFlexTest.log` + `BHOverlay.log`（启动起完整）+ 第 2–9 步截图与 dump。**出问题立即重装 REV20 三件套（`~/workspace/your_files/`）并附 `.ips`（没有就写“未提供”）。**
