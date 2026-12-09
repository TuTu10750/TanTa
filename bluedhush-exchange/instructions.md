# FLEX Stage 2 第三轮修复任务书（FLEX-S2F3-20261209，修复轮 · 修法 B 安装侧）

## §0 证据锚点（S2F2 真机为什么没通过 + Arue 20:57 的新确认）

### 0.1 阻塞缺陷：S2F2 新包确认装上了，候选 C 也报 `no such file`

- 真机分析报告：`flex-stage2-fix2-device-analysis.md`（2026-12-09 20:49–20:51 CST，日志 `BHFlexTest-29bf54f9.log`、dump 五份、截图两张）。
- Arue 真机结果：白块还在（header 仍是 277，见 §0.3）；开关开后红色 FLEX 球出现，但点球后 FLEX 工具栏还是打不开。
- 计数（20:50 会话，:682–731，50 行）：
  - `ball tap` **6 次**（20:50:45–20:50:49）——点击进了回调，不是触摸 / hit-test 问题。
  - 候选 A（6 次）：`dlopen try /private/var/containers/Bundle/Application/D7F849ED-039F-47BB-AE6C-F228E8B0641B/Blued.app/Frameworks/libFLEX.dylib` → `dlopen fail … (no such file)`。
  - 候选 C（6 次）：`dlopen try /var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib` → `dlopen fail … (no such file)`（`dlerror()` 原文逐字，三条变体路径全无；:688 首击原文）。
  - 候选 B（6 次）：`dlopen try /Library/Application Support/FLEXLoader/libFLEX.dylib` → `dlopen fail … (no such file)`。
  - `FLEXManager nil` **6 次**（每击一次）——`BHFTShow` 在 `objc_getClass("FLEXManager")` 为空后直接 return。
  - 五连断在第一步：`dlopen ok` **0 次** → `FLEXManager got` 0 次 → `skippedViewPredicate set (BH* excluded)` 0 次 → `showExplorer called` 0 次 → `fixA effective=1` 0 次。
- 不是装错包：候选 C 只存在于 S2F2 新二进制（S2F1 里该路径串 0 次），20:50 会话里候选 C 出现 6 次，本身就是新包的指纹；五份 dump 首行全是 `# BHViewDump 074R22-20261209`。20:49 会话（:656–681，4 击）候选 C 还是 0 次，是旧 S2F1 包；两次会话之间 App 重装 / 重签过（容器 UUID 从 `3C8D9B4B…` 换成 `D7F849ED-039F-47BB-AE6C-F228E8B0641B`）。
- 不是签名错误：全日志 grep 签名 / AMFI 类词 **0 命中**；三条候选的 `dlerror()` 原文逐字都是 `(no such file)`，没有一句提到签名、AMFI、校验、权限。S2F2 任务书 §1.2 的停报条件（候选 C 报签名类错误）**未触发**——但这不等于修法成功，见 §0.2。

### 0.2 根因：deb 从未以 deb 形式装到真机上，两个轮次犯了同一个错

- S2F2 任务书 §1.1 的前提是“候选 C：`/var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`（deb 实际落盘处）”。真机日志逐字证明：**这个文件在真机上不存在**。`dlopen` 把三条变体路径（原路径、`/private/preboot/Cryptexes/OS/` 前缀、原路径）都试了一遍，全是 `no such file`。
- 与 S2 的错误同构：S2 任务书写“deb 里与 `BluedHush.dylib` 同目录，候选 A 的 `dladdr()` 拼路径才能找到它”，真机证明 deb 里同目录 ≠ 加载时同目录（主 dylib 从 `Frameworks/` 加载）；S2F2 任务书写“deb 实际落盘处”，真机证明 **deb 根本没有“落盘”这一步**——自签注入流程只把主 dylib 注进 `Blued.app/Frameworks/`（`dladdr()` 落点为证），deb 里的其余文件（`libFLEX.dylib`、plist 除外）没有任何一步被拷到真机上的任何位置；deb 自身无 postinst 脚本（S2F1 验收已核实）。
- 唯一在真机上被观测到能加载 `libFLEX.dylib` 的位置，始终只有 **`Blued.app/Frameworks/`**：Stage 1 的 16:47:49 与 17:45:05，同一条候选 A 路径 `dlopen ok`。其余一切路径（`FLEXLoader`、`/var/jb/…`）在历次真机日志里从未成功过一次。
- **S2 与 S2F2 连错两次的教训**：两次都是拿 deb layout 推断真机落点。铁律再补一条（见 §2）：凡涉及“文件在真机上哪”的断言，必须以真机 `dlopen try` 路径或文件存在性探针为准，不许以 deb layout 为据。

### 0.3 Arue 20:57 的确认原文：§7 未闭合小项由此闭合

- Arue 2026-12-09 20:57 亲口确认：**“安装工具自动帮我选择路径注入的，且之前没有出错过”**。
- 即：Stage 1 时 `libFLEX.dylib` 是经安装工具注进 `Blued.app/Frameworks/` 的，**不是手动拷的**。S2F2 真机分析 §7 的未闭合小项（工具自动注，还是 Arue 手动拷）**由此闭合**。
- 由此得出的**推断**（是推断，不是既成事实，须由 §1 的调查核实，任务书里不许当事实写）：Stage 2 的问题出在安装步骤——工具只被给了主 dylib，没被给 `libFLEX.dylib`。但工具到底接受什么输入（整个 deb？单个 dylib 文件？）、Stage 1 时它到底注了哪几个文件、Stage 2 时为什么只注了主 dylib，**现有证据里都没有直接记录**，必须由 §1 的调查逐项核对证据后写清；调查不清就停下来报，不许跳过调查直接动手。

### 0.4 上两轮已验证通过的部分（本轮不许改坏）

- S2F2 验收结论：**沙箱侧通过**（0 致命、0 中危、4 低危），报告 `flex-stage2-fix2-verification-summary.md`（122 行，23,259 B，SHA `89be5aed…`）。
- 候选 C 三点复核通过：源码 `BHFTJBPath()` 在 `BHFlex.m:229-232`，调用在 `:247`，顺序 A→C→B；`BHFTTryDlopen`（:206-215）每条候选单独记 `dlopen try` + `ok` / `fail <dlerror() 原文>`；二进制里候选 C 路径串 1 次、FLEXLoader 路径 1 次、`libFLEX.dylib` 合计 3 次。
- M-1 未复发：`setSkippedViewPredicate` 源码仍 1 处，现 `:263`（谓词块 :260-274），在 `BHFTShow` 内、`FLEXManager got` 之后、第一次 show 之前；二进制选择器 1 次、类型编码 `B16@?0@"UIView"8` 1 次、两行日志串合计 2 次，与 S2F1 一致。
- M-2 未复发：main 同步为两步正常合并（`782520b` 父 `8253183e` + `f22777a`，`BHFlex.m` 有冲突但解决正确；`90bd1f9` 父 `782520b` + `18091f4`）；merge_base 核实为 `8253183e`，behind_by 0；`BHProbeP1.h/.m` 在 `90bd1f9` 与当前 main HEAD `12ff3cde` 上均为 404。
- 默认关、零加载、12 组 hook 与白块零改动、三件套移植、包结构与 SHA 全部通过；任务书 §1.3 三项实测值齐全（libFLEX 真机落盘与真机签名方式如实标「待真机」/「未观测」，不猜）。
- 现有三件套（本轮默认不重编，见 §2）：deb 598,336 B，SHA `3e50937f444c53a36317657a9929753c07743d20bfd33fe5fea96967ba3874ce`；dylib 313,628 B，SHA `92c2ed6c45aa7b404fb37ffa2168f837c098511de384ffd7eb985daff0f338a6`；plist 76 B，SHA `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；包内 libFLEX 1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`。
- 白块现状（已知，不当新问题）：header 仍是 277（`BHOverlay-f617e5f0.log` :1689–1746：`nearby header fixed: headerH=277.0->277.0 target=277.0 state=safe(277) nested.y=0.0 contentSize={440, 67.0}`；dump 205054 首行 cell 顶 277.0）。REV21 修法 shelve 中，本轮不碰。
- 同城新发现（只记录，不定修法）：同城分页只是被隐藏，往左滑仍能进入；dump 205054:1737 显示第二个页面容器 `hidden=0`、内 `Blued.BDDiscoverySubCollectionView hidden=1`，位置没收回，与 073/074 教训一致；五份 dump 里没有在同城页上取的，下次在同城页上取一份 dump 再定去法。**本轮不给它定修法。**

## §1 任务：先调查、后动手（修法 B，安装侧，不改代码）

### 1.1 先调查：Stage 1 到底注了哪几个文件，Stage 2 为什么只注了主 dylib

- **调查在先，动手在后。** Minis 先读以下证据，逐项核对，不许跳过调查直接动手：
  1. Stage 1 任务书 `task-flex-stage1-taskbook.md`（§1.3 打包：`FLEXTest.deb` 含测试 tweak dylib + 随包带的 `libFLEX.dylib` 副本；§1.4 真机步骤：按装 REV20 的同一流程自签安装）与 Stage 1 修复任务书、结果文件（`results/task-flex-stage1.md`、`results/task-flex-stage1-fix.md`）——安装步骤里工具到底被给了什么输入（整个 deb？单个 dylib？）、注了哪几个文件。
  2. Stage 1 修复真机分析 `flex-stage1-fix-device-analysis.md`（16:47:49 候选 A `dlopen ok` → `FLEXManager got` → `pre-show` → `fixA effective=1` → 工具栏满宽）——当时 `libFLEX.dylib` 在 `Frameworks/` 里是实测结论，工具行为本身有没有文字记录。
  3. Stage 2 任务书、S2F1 / S2F2 任务书与结果文件——Stage 2 的安装步骤与 Stage 1 有何不同（包结构、交付给 Arue 的文件清单、安装说明里有没有提到 `libFLEX.dylib`）。
  4. TanTa `builds-flex/stage1/` 的 `FLEXTest-fix.deb`（518,078 B，SHA `4bea5a2c…`）与 `builds-flex/stage2/` 的 REV22 deb（598,336 B，SHA `3e50937f…`）——解包比对两包的 layout：各含哪几个 dylib、各放在 deb 里的哪个路径、有无 postinst 脚本。
- **只列证据里有的，不许猜工具行为。** 调查结论写进结果文件 §1，逐项写清：Stage 1 工具注了哪几个文件（证据出处：任务书行号 / 结果文件行号 / deb 解包实测）；Stage 2 工具只注了主 dylib 的原因（证据出处同上）；§0.3 的推断（工具只被给了主 dylib）是否被证据证实、证伪、还是仍无法判定——三选一，写清是哪一种。
- **调查不清就停下来报。** 若证据不足以回答“Stage 1 注了哪几个文件”或“Stage 2 为什么只注了主 dylib”，不许凭推断动手，不许跳过调查直接发文件了事；把缺哪项证据写进结果文件，停下来报上来，等父侧决定。

### 1.2 修法 B（安装侧，不改代码）：把 `libFLEX.dylib` 随主插件一起注进 `Frameworks/`

- **交付一个独立的 `libFLEX.dylib` 文件**，供安装工具直接取用：
  1. 从已验的 REV22 deb（TanTa `builds/BluedHush.deb`，598,336 B，SHA `3e50937f…`）里解出 `libFLEX.dylib`，逐字节核对：大小 1,571,988 B，SHA-256 必须仍为 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`；对不上就停下，先查是不是解错了文件，不许拿别的 dylib 顶替。
  2. 推到 TanTa `builds-flex/stage2/libFLEX.dylib`。**先核对该路径上是否已有同名文件**：S2F2 验收 §9 记录该路径上已有 `libFLEX.dylib`（1,571,988 B，`ba7db9da…`）——若已存在且 SHA 一致，**不许谎称新推了一份**，结果文件里如实写“已存在、SHA 一致、无需重推”；若不存在或 SHA 不一致，再推，并写清推前推后的 SHA。
  3. 不许重编 `libFLEX.dylib`（只认 Stage 0 重试验收过的那一个，SHA `ba7db9da…`）；不许改 FLEX 源码；不许改 deb 的安装流程（不加 postinst、不改 control、不改 filter、不动 deb layout）。
- **真机安装步骤（写进结果文件 §5，给 Arue）**：用安装工具把 **`BluedHush.dylib` 与 `libFLEX.dylib` 两个文件一起**注进 `Blued.app/Frameworks/`，复现 Stage 1 能跑的条件（16:47:49 与 17:45:05 同路径 `dlopen ok`）。步骤里写清：两个文件分别从哪取（主 dylib 从 REV22 三件套取，`libFLEX.dylib` 从 TanTa `builds-flex/stage2/libFLEX.dylib` 取，附 SHA 供 Arue 核对）；工具里若需逐个指定注入文件，两个都要指定，不许只指定主 dylib；注完后按 §5 十步测试。
- **默认不改 `BHFlex.m`**（A→C→B 链、谓词调用 :263、修法 A/B、汉化 363 条、网络监听强制关、默认关、零加载、12 组 hook、白块现状全部原样保留）；三件套默认不重编。

### 1.3 只有调查证明必须改代码或改包时才改，改了就写清改了什么、为什么

- 若 §1.1 的调查证明：光靠安装侧给文件不够，必须改代码（例如候选 A 的 `dladdr()` 路径在 Stage 2 的注入方式下拼不到 `Frameworks/`）或改包（例如 deb 里还缺别的落盘步骤），才允许改；改动范围写进结果文件：改了哪个文件、哪几行、为什么必须改、为什么安装侧做不到。
- 改了就按 S2F2 的验收口径走：Ai-TuTu 提交只改 `projects/bluedhush/`、rev22 父提交必须是 `f22777a`、diff 逐项对改动说明、三件套 SHA 重核、构建日志全文归档。
- 调查没证明必须改，就不改；**不许为了“看起来做了点什么”去改代码**。

### 1.4 基线核对（开工前先核对，基线不对就停）

- 代码基线：rev22 分支 HEAD **`f22777a`**（S2F2 结果，完整 hash `f22777a2812f766494973aeae4ddb3a9a7c22739`，`BHFlex.m` 471 行）。本轮默认不改代码；若按 §1.3 改了代码，diff 相对 `f22777a`，只改调查证明必须改的部分，其余文件逐字节一致。
- main 同步基线：**必须是当前 main HEAD `12ff3cde`**（完整 hash `12ff3cde9de957e4dacfb01371b0f60e0dccc8f4`，S2F2 同步后 `BUILD-LOG.md` +1 的状态）。
  - 同步前先核对：main HEAD 仍是 `12ff3cde`；`BHProbeP1.h/.m` 在 main 上不存在（404）。
  - 基线不对（main HEAD 已变、或两个死文件又回来了）就**停下来报**，不许用旧提交当同步父提交，不许树替换式提交把旧树写回 main。
  - 同步方式：以当前 main HEAD 为父提交做正常合并 / 追加提交，禁止单父提交的树替换；同步描述须把真正的同步合并（含冲突）写全，不只写最后一次合并（S2F2 的 L-2 教训）。

## §2 铁律（沿用 Stage 2 全部铁律 + 本轮新增）

- FLEX 源码 0 改动；`libFLEX.dylib` 不重编（`ba7db9da…`）。
- 只动 `projects/bluedhush/`（仅 §1.3 证明必须改时）与 TanTa `builds-flex/stage2/libFLEX.dylib`；不碰 `projects/flextest/`、主插件 REV20 基线文件、`builds-flex/libFLEX.dylib`、`stage1/`、`builds/` 里的三件套（本轮不重编、不覆盖）。
- 0 swizzle；开关默认关；网络监听强制关。
- 基线：代码基线 rev22 `f22777a`；main 同步基线当前 main HEAD `12ff3cde`（§1.4）；本轮成品仍为 REV22（不重编即沿用现有三件套，不许另起 REV23 编号）；不许碰卡片行。
- **不许删任何文件**（`.theos` 构建产物仍在 main 树里，单独清理，删前仍按规矩先问 Arue）。
- 结果文件必须写清 §1.3 式三项实测值（见下），缺一项验收不通过。
- **凡涉及“文件在真机上哪”的断言，必须以真机 `dlopen try` 路径或文件存在性探针为准，不许以 deb layout 为据**（S2 与 S2F2 连错两次，都是同一个假设）。
- **本轮是 FLEX 融合的第 3 轮修复；真机仍不通过就停手报父侧，不许自开 S2F4。**

## §3 沙箱验收

- 调查核对：结果文件 §1 的调查结论逐项有证据出处（任务书 / 结果文件行号 / deb 解包实测）；§0.3 推断的证实 / 证伪 / 无法判定三选一写清了；调查不清时是否按要求停下来报了。
- 独立 `libFLEX.dylib` 核对：从 REV22 deb 解出的文件大小 1,571,988 B、SHA `ba7db9da…`；`builds-flex/stage2/libFLEX.dylib` 的 SHA 与之逐字节一致（已存在即核对已存在的文件，不许谎称新推）。
- 未重编声明核对：三件套未重编时，结果文件写明“未重编”，并重核现有三件套 SHA（deb `3e50937f…`、dylib `92c2ed6c…`、plist `8c97ffce…`，与 TanTa `builds/` 与 `builds-flex/stage2/` 两处实测一致）；若按 §1.3 改了代码并重编，走 S2F2 的验收口径（diff、SHA 更新、构建日志 `EXIT=0`）。
- 三项实测值齐全（沿用 S2F2 §1.3 铁律）：tweak dylib 的 `dladdr()` 实际落点、libFLEX.dylib 的实际落盘路径、签名方式；真机侧如实标「待真机」/「未观测」，不猜；缺一项验收不通过。
- main 同步核对：同步提交的父提交链须以 `12ff3cde` 为基线（merge_base 核实）；同步后 `BHProbeP1.h/.m` 在 main 上仍不存在；main 与 rev22 的树比对（排除 `.theos` 与 `BUILD-LOG.md`）除同步提交本身外全部一致。
- 未覆盖项 SHA 复核：stage1 三包、`builds-flex/libFLEX.dylib`、REV22 三件套（未重编即未变）全部未变。
- 结果文件数字逐项实测复核，错的记下来；行号须按新文件实测重算（S2F2 的 L-1 是 S2F1 同类错误的重演：+6 行后谓词块行号未更新）。

## §4 交付

- 结果文件：`bluedhush-exchange/results/task-flex-stage2-fix3.md`（全文，含 §1 调查结论与证据出处、独立 libFLEX 核对值、未重编声明与三件套重核 SHA、三项实测值、Ai-TuTu 提交（如有）与 TanTa 推送 commit）。
- 构建日志：如有重编，推 `bluedhush-exchange/results/task-flex-stage2-fix3-build.log`（全文，含 `EXIT=0`）；未重编则不推构建日志，结果文件里写明“本轮未重编、无构建日志”。
- 独立 `libFLEX.dylib`：TanTa `builds-flex/stage2/libFLEX.dylib`（§1.2 核对口径）。
- 代码（如按 §1.3 改了）推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间。
- Stage 2 通过/不通过待真机：结果文件一律写“待真机”，不许提前写“融合完成/能用了”。

## §5 真机步骤（给 Arue，沿用 Stage 2 §5 十步，安装步骤改走修法 B）

1. 先卸载 `FLEXTest` 测试包（1.0.0-4）；再用安装工具把 **REV22 的 `BluedHush.dylib` 与独立的 `libFLEX.dylib` 两个文件一起**注进 `Blued.app/Frameworks/`（覆盖安装）。两个文件的取用与 SHA：主 dylib 从 REV22 三件套取（dylib 313,628 B，SHA `92c2ed6c…`）；`libFLEX.dylib` 从 TanTa `builds-flex/stage2/libFLEX.dylib` 取（1,571,988 B，SHA `ba7db9da…`）。工具里若需逐个指定注入文件，两个都要指定，不许只指定主 dylib。
2. 杀进程重进 → 主入口球 →「增强」→ 应有两个开关球「轨迹」「调试」，「调试」必须是**关**。证据：截图 + `BHOverlay.log`（首行 `074R22-20261209`）。
3. 关面板回身边页 → **不应有红色 FLEX 球**（只有主球与取证球）。证据：截图 + `BHFlexTest.log` 无 `dlopen` 行。
4. 点「调试」开 → FLEX 红球立即出现在右下角（与取证球不重叠）。证据：截图 + `ball created level=2001`。
5. 点「调试」关 → FLEX 球立即消失。证据：截图 + 日志。
6. 再开 → 点 FLEX 球 → 工具条全宽且 5 个词中文。**复测标准：点球后日志须依次出现 `dlopen ok` → `FLEXManager got` → `skippedViewPredicate set (BH* excluded)` → `showExplorer called` → `fixA effective=1`，并记下 `libFLEX.dylib` 在真机上的实际存在位置（走修法 B 应为 `Frameworks/` 里的副本）。** 缺任何一步即未通过，记下缺在哪一步、以及 `dlopen try` 的实际路径与 `dlerror()` 原文。证据：截图 + 日志。
7. 点「菜单」看 Globals 行中文；点「视图层级」看“视图层级树”“筛选”；点「点选」点 header 应选中 `BDNearbyHeaderView {(0,0),(440,277)}`，**点选时 BH* 视图（面板球、取证球）不应被选中**。证据：三张截图。
8. 开关 3 次无闪退；身边页下拉刷新正常；「轨迹」开关仍可用。证据：截图 + 日志无闪退。
9. 取证球 dump 一张 + 同刻截图：header 应仍 **277**（=109+101+67），首行头像顶 ≈287pt。**变了即污染，停下查。** 另：在同城页上取一份 dump（取证球点一下即可），把同城活动卡片与同城动态列表的类名先拿到手（不定修法，只拿证据）。
10. 发回 `BHFlexTest.log` + `BHOverlay.log`（启动起完整）+ 第 2–9 步截图与 dump。**出问题立即重装 REV20 三件套（`~/workspace/your_files/`）并附 `.ips`（没有就写“未提供”）。**
