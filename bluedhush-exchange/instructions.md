# 探针安装编码修复任务书（PROBE-FIX-20261210，只修探针安装比对，不加探针、不写修法）

- task_id: 探针安装编码修复 · build tag `074R21P3-20261210`（新 tag，上一轮 P2 作废）
- 标签：`PROBE-FIX-20261210`
- 基线：Ai-TuTu main HEAD **`3a4abffefa378543198b0cd74ec36134f3373c21`**（探针版合入 main 的提交，起草时 2026-12-10 10:41 用 GitHub API 实测仍是该提交；其父为变基提交 `0253101`，再上为 REV22 `a7102a2`）。本轮**在此提交之上改，不许变基回 REV20，不许树替换、不许用旧树覆盖 main**。
- REV22 基线代码提交：`a7102a2eafaecf884b633080772cf9ff2047cf5c`（074 REV22，面板重组，父 `f22777a`，main 合并 `05992cf`）
- 结果文件：TanTa `bluedhush-exchange/results/task-probe-fix.md` + 构建日志 `bluedhush-exchange/results/task-probe-fix-build.log`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套**覆盖** TanTa `bluedhush-exchange/probe-bundle/`（见 §2.3）
- **本轮只修探针安装时的类型编码比对，不加新探针、不改任何 hook / 开关 / 面板 / FLEX / 行为、不写任何修法。** 21 条探针（`probe-bundle-requirements.md`，A 组 10 + B 组 5 + C 组 4 + D 组 2）原样保留，一条不少、一条不加。**不许在本轮顺手把 P-1b（heightForRow 返 0.0）、P-2 试探（p_shouldShowRecommendModule 返 NO）、P-3 换数组（传 `@[]`）、同城方案 A/C、聊天卡片闪修法中的任何一条做了**——做一条即验收不过。REV21 修法 `2b48400` 仍 shelve，不许顺手合入。

## §0 证据锚点（2026-12-10 10:30–10:33 真机证据，父侧已验）

### 0.1 日志修好了，但探针只装上 1/5

- 证据：`BHOverlay-0959d53d.log`（1,039,851 B，10,722 行，2026-12-10 10:29:29–10:33:09），15 个 `BHViewDump-20261210-103*.txt`（首行均为 `# BHViewDump 074R21P2-20261210`），6 张 FLEX 截图。分析报告 `~/workspace/goals/bluedhush/hidden_files/probe-bundle-device-analysis.md`（125 行，SHA `e50033d5b60205a87b8b809700662d32040a3b8940fbd8c0f1db471ac6468b71`）。
- 日志首行（L1）原样：`[2026-12-10 10:29:29] probe log boot build=074R21P2-20261210 base=a7102a2 injected=1`。全日志仅 1 条 boot 行，首行完整无截断——上轮“启动段丢失”的日志缺陷本轮已修复。末行 10:33:09 停在 entry 24 中途，属导出时截断，非轮转丢日志。
- **P-1 五条安装行只成 1 条**。日志 L696–L700 原样：

```
[2026-12-10 10:29:31] [BHProbeP1] probe cellHeight installed=0 reason=expected=d@: actual=d16@0:8
[2026-12-10 10:29:31] [BHProbeP1] probe heightForRow installed=0 reason=expected=d@:@@ actual=d32@0:8@16@24
[2026-12-10 10:29:31] [BHProbeP1] probe numberOfRows installed=0 reason=expected=q@:@q actual=q32@0:8@16q24
[2026-12-10 10:29:31] [BHProbeP1] probe recommendModule installed=0 reason=expected=B@: actual=B16@0:8
[2026-12-10 10:29:31] [BHProbeP1] probe sceneMatchArray installed=1 enc=v24@0:8@16
```

- 四条失败全是**类型编码预期与实际不符**：expected 写的是无 self / _cmd 偏移的短编码，actual 带 `16@0:8`、`32@0:8@16@24` 类偏移。这是探针安装代码的编码比对缺陷，**不是宿主方法不存在**。
- 后果：4 条未装上的探针的 `calls=0`（entry 1–23 全 0）**无证明力**——分不清“方法没被调”还是“探针没装上”。唯一装上的 sceneMatchArray 反而有调用（6 个 entry 各 3 次，`inCount=3 storedCount=3`，数组真实存在且恒为 3 条）。
- 判 Fail 前置条件对照：首行 ✅；日志自启动完整 ✅；5 条安装行 ❌（仅 1/5）；4 次进页 ⚠️（`probe entry begin=` 24 次，但 entry 是探针周期计数，日志未标注人工进页动作）；5 次下拉刷新 ❌（全文 `refresh` 0 命中，`UIRefreshControl` / `MJRefresh` / `refreshControl` / `scrollView` 0 命中）。**P-1 仍是未证实，不能判 Fail。**

### 0.2 其余安装行原样（L703–L713，逐条抄原因，不许只写 4 条）

```
[2026-12-10 10:29:31] [BHProbeBundle] probe A9.p_totalHeight installed=0 reason=expected=d@: actual=d16@0:8
[2026-12-10 10:29:31] [BHProbeBundle] probe A9.switchTopHeight installed=0 reason=expected=d@: actual=d16@0:8
[2026-12-10 10:29:31] [BHProbeBundle] probe A9.p_footerHeight installed=0 reason=expected=d@: actual=d16@0:8
[2026-12-10 10:29:31] [BHProbeBundle] probe A9.heightForHeader installed=0 reason=not defined by self
[2026-12-10 10:29:31] [BHProbeBundle] probe A9.heightForFooter installed=0 reason=not defined by self
[2026-12-10 10:29:31] [BHProbeBundle] probe A10.p_rowForData installed=1 enc=q24@0:8@16
[2026-12-10 10:29:31] [BHProbeBundle] probe A10 modelArrayGetter present=0
[2026-12-10 10:29:31] [BHProbeBundle] probe B4.BDNearbyScrollView.initWithCoder installed=0 reason=not defined by self
[2026-12-10 10:29:31] [BHProbeBundle] probe B4.BDDynamicADTopView.initWithCoder installed=0 reason=not defined by self
[2026-12-10 10:29:31] [BHProbeBundle] probe B4.BDNewPartSliderView.initWithCoder installed=0 reason=not defined by self
[2026-12-10 10:29:31] [BHProbeBundle] probe D1.BDSessionViewController.cellForRow installed=0 reason=expected=@@:@@ actual=@32@0:8@16@24
```

- A9 前三项与 P-1 四条是**同一类编码预期错**，同法修。
- A9 后两项与 B4 三项的 `not defined by self` 是**另一类原因**：方法不是该类自身定义的（可能由父类继承、或只是协议方法、或根本不存在）。本轮必须逐条查清、逐条说明（见 §1.3），不许含糊带过，更不许把“装不上”都推给编码。
- D1 是**编码预期错**：`expected=@@:@@`，`actual=@32@0:8@16@24`，同法修。
- A10 p_rowForData 已装上（installed=1），但 `modelArrayGetter present=0`，且 7 次调用全部 `ret=9223372036854775807`（NSNotFound）——行号三角仍未闭合（见 §1.4）。
- 其余已装上的：syncTopHeader 已 patch（log-only passthrough，30 次调用全 `h=277.0`）；constraint installed=1 共 24 次；switchState 13 个 key 全 on=1；heartProbe `missing=1`（076 表无方法，符合任务书预期）。

### 0.3 其他真机结论（本轮不修，只作锚点，不许顺手改）

- 白块仍 277：`headerH=277.0` 出现 664 次、唯一值；`p_topHeight ret=101.0` 仅 1 次；`card=1 call=0 -> safe(277)` 150 次、唯一组合；9 份身边 dump 首行 cell y 最小值均为 277.0；卡片行 `BDNearbySceneMatchingTableViewCell` 9/9 仍在层级里、仅 hidden=1。
- 同城页完整存在，未去除；`BDDiscoverySubCollectionView` hidden=1、内容为空，9/9 再次证实它是藏错的目标。
- 聊天卡片稳态仍 hidden=1（header `@0,35` + 双卡 hidden=1，4/4），闪的时序无证据；`BDSuperCallBannerView4` 0 实例。
- B1–B3 全未证实：FLEX 没点 ⓘ 详情页，同城页搜 `BDDiscoveryViewController` 为空无否定力（当时在身边页、同城懒加载未实例化）。
- D1 服务消息 / 小蓝情报局未闭合；D2 心形两处静态均 hidden=1、方法未验证；我的页蓝卡仍藏住。
- 崩溃：`crash` / `exception` / `abort` 全文 0 命中。

### 0.4 原工程对照原则（Arue 立规，写死）

- 新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照（减少大量排错与兼容工作量）；② 再查 GitHub 类似项目；③ 然后才行动。不是靠猜靠想。
- **原工程资料只作排错对照参考，不直接照抄原版**；原版能做到、布局也完美的方法就拿过来用，融进我们自己的插件结构，按我们自己的运行时补丁机制重写（REV10 把 Enhancer 反编译的替换逻辑照搬过来、真机一打开就栈溢出闪退，是教训）。
- 本轮是修我们自己探针代码里的编码比对 bug，不涉及原版方法照搬；查对照时只核对“类型编码里 self / _cmd 偏移怎么写”这一件事（076 类表是第一对照源），不许以“原版就是这么写的”为由把别处代码抄进来。

## §1 修法（只修安装比对，范围写死）

### 1.1 修法核心：归一化比对，或按 actual 逐条修正 expected

- 根因：安装时拿“无偏移短编码”去比“带 self / _cmd 偏移的实际编码”，`d@:` 永远对不上 `d16@0:8`，于是误判为未安装。
- 二选一（任选其一，全仓统一，不许两种混用；结果文件写清选了哪一种）：
  - **（甲）归一化比对**：新增一个归一化函数，比对时只比返回值类型 + 参数个数 + 每个参数的基础类型，忽略数字偏移（`16@0:8`、`32@0:8@16@24` 这类偏移段一律忽略）。归一化必须保证：返回值不同、参数个数不同、任一参数基础类型不同时仍判为不匹配——不许为了装上而把比对放宽到“只要返回值对就装”。
  - **（乙）按 actual 逐条修正 expected**：把每条探针的 expected 改成日志里 actual 的完整编码（见 §1.2、§1.3 的对照表），逐条改、逐条在结果文件里列出改前改后。
- 无论选甲还是乙，**所有探针安装点（`BHProbeP1.h/.m` 与 `BHProbeBundle.h/.m` 内每一处安装比对）必须同法处理**，不许只修 P-1 四条、漏掉 A9 / D1。
- 只许改安装比对逻辑与 expected 字串；探针的 hook 体、日志格式、汇总行、调用计数逻辑**一字不动**。

### 1.2 四条必修（P-1 主探针）

| 探针 | expected 改前 | actual（日志实测） | 修后必须 |
|---|---|---|---|
| cellHeight | `d@:` | `d16@0:8` | installed=1 |
| heightForRow | `d@:@@` | `d32@0:8@16@24` | installed=1 |
| numberOfRows | `q@:@q` | `q32@0:8@16q24` | installed=1 |
| recommendModule | `B@:` | `B16@0:8` | installed=1 |

- 修前先核 076 类表（`objc_meta-7.50.3.txt`）：cellHeight L17938 `d16@0:8`、heightForRow L23155 `d32@0:8@16@24`，与日志 actual 一致方可改；表里编码与日志 actual 不一致就停下报父侧，不许凭记忆写编码。
- sceneMatchArray 已是 installed=1（`enc=v24@0:8@16`），**不动**，只在沙箱验收里复核它仍是 1。

### 1.3 A9、A10、B4、D1 逐条处理（能装的装上，确实装不上的写清原因）

- **A9 p_totalHeight / switchTopHeight / p_footerHeight**：与 §1.2 同类编码错，`expected=d@:` → actual `d16@0:8`，修后必须 installed=1。先核 076 类表（p_totalHeight L23142、switchTopHeight L23203、p_footerHeight L23141），表里编码与日志 actual 不一致就停下报父侧。
- **A9 heightForHeader / heightForFooter**（`not defined by self`）：逐条查清——先在 076 类表里核 L23156 / L23157 的方法归属，再查父类（`BDNearbyTopFixView` 的父类链）是否定义了该方法。
  - 若父类定义了：只许在父类方法上装只读探针（只记返回值与调用栈，不改值），安装行写清装在了哪个父类上；不许在子类上硬装一个不存在的方法。
  - 若父类也没有、只是 UITableViewDelegate 协议方法且宿主未实现：记 `installed=0 reason=not defined by self, no superclass implementation`，并在结果文件里写清查过哪几级父类、表里哪几行——这是结论，不是失败，不许为了凑数硬装。
  - 不许猜、不许在 `NSObject` / `UIView` 这类根类上装通用探针（会全仓误触发）。
- **A10 p_rowForData**：已 installed=1，不动。`modelArrayGetter present=0` 必须查清：getter 方法名在 076 类表里到底叫什么、有没有这个 getter（`nearbySceneMatchingModelArray` 的 getter 名、归属类、类表行号写清）。若 getter 存在但名字不同，改用正确的 getter 名只读计数；若确实没有 getter，记 `present=0 reason=<查到的真实原因>`，不许猜一个方法名硬装。行号三角仍未闭合是预期内的事，本轮不判、不猜 row=2。
- **B4 三条 initWithCoder**（`BDNearbyScrollView` / `BDDynamicADTopView` / `BDNewPartSliderView`，均为 `not defined by self`）：逐条查父类（`UIScrollView` / `UIView`）是否定义 `initWithCoder:`。
  - 若父类定义了：只许在父类方法上装只读探针，**且必须加类名过滤**（只记这三个类的实例，别的类走过时直接放行、不记日志），否则全仓每个视图初始化都记日志即验收不过。
  - 若查完仍无法区分实例归属、或父类探针会误触发：记 `installed=0 reason=not defined by self, superclass probe would over-trigger`，写清查证过程——B4 本来就是“建页是否走 xib”的旁证项，装不上不 блокирует P-1，**不许为了 B4 去动 UIView 的通用方法**。
- **D1 `BDSessionViewController.cellForRow`**：编码错，`expected=@@:@@` → actual `@32@0:8@16@24`，修后必须 installed=1。先核 076 类表对应行，表里编码与日志 actual 不一致就停下报父侧。
- 结果文件必须有一张**安装行对照表**：每一项（P-1 五条、A9 五项、A10 两项、B4 三项、D1 一项、syncTopHeader、constraint）修前 installed 值 + 修后 installed 值 + 修法（归一化 / 改 expected / 父类安装 / 确认装不上及原因），缺一项即验收不过。

### 1.4 基线与合并（只改探针文件，不动业务）

- 工作分支：从 main HEAD `3a4abff` 拉新分支（分支名写进结果文件）；提交只含探针安装比对的改动。
- 允许改的文件：`BHProbeP1.h/.m`、`BHProbeBundle.h/.m`，以及启动头基线字串所在的 `BHOverlay.m` 那一行（只改 tag，见 §1.5）。**其余文件与 `3a4abff` 的 diff 必须为空**——`BHOverlay.m` 除启动头那一行外、`BHFlex.m`、`BHSettings.m/.h`、`FLEXI18N.m`、`BHRemove*.m`、`BHRev14Soulmate.m`、`Tweak.xm`、`Makefile` 一字不动。业务代码 diff 非空即验收不过。
- 若归一化函数需要新文件，放进 `BHProbeBundle.h/.m` 里，不许新建与探针无关的文件。
- 合并进 main：核对无误后按正常合并进 main（禁止单父提交的树替换）；结果文件写清工作分支名、修复提交 hash、合并提交 hash、新 main HEAD。

### 1.5 启动头 tag 改 P3

- 启动头改为 **`probe log boot build=074R21P3-20261210 base=a7102a2 injected=1`**，仍是导出文件的第 1 行；`base=a7102a2` 不变。
- 这是本轮唯一允许改的启动头字串；其余探针日志格式、安装行、汇总行逐字不变。
- 日志修法（启动头第 1 行、追加写、单次写 + fsync、不轮转、旧文件整份改名保留）沿用上一轮，不动。

## §2 重编与核对（缺一项即不可交付）

### 2.1 二进制核对（下载 dylib 实测）

- `base=a7102a2` 1 处、`074R21P3-20261210` 1 处、`BHProbeBundle` **≥20 处**；`base=c3851e2` **0 处**；`074R21P2-20261210` **0 处**（旧 tag 字串必须清零）。
- 6 个页面球标签各 1 处（UTF-16LE 字节级比对，`strings` 抓不到中文是正常的）：身边 / 聊天 / 我的 / 访客 / 开屏 / 底栏。
- `BHSwitch_flex_debug` 1 处；`page-ball` 1 处；`setSkippedViewPredicate` 1 处；`libFLEX` / `FLEXManager` 在。
- `BHSwitch_no_scene_match` 0 处；`+cellHeight` 替换体内无 `return 0.0`、`heightForRow` 替换体内无 `return 0.0`、`p_shouldShowRecommendModule` 替换体内无 `return NO`、`setNearbySceneMatchingModelArray:` 替换体内无 `@[]` / `nil` 替换传入参数；`heightForRow` 探针体内 `cellForRowAtIndexPath:` / `visibleCells` 0 命中（`BHProbeP1.m` 与 `BHProbeBundle.m` 内亦 0）。
- header 277：探针版 header 必须仍是 277（与 REV22 一致）；变成 176 / 67 / 其他值即探针污染，停下查原因。
- 21 条探针安装行全在（二进制 / 源码 grep 逐项列出，不许凭记忆）：P-1 五条 `installed=1` 行、A9 / A10 / B4 / C4 / D1 / D2 各自的安装确认行。

### 2.2 沙箱验收（写死、可核对）

- 模拟一次启动，导出日志，首行必须是启动头（`probe log boot build=074R21P3-20261210 base=a7102a2`）、末行必须是完整行、无半截行。
- **5 条 P-1 安装行全齐**：cellHeight / heightForRow / numberOfRows / recommendModule / sceneMatchArray 全部 `installed=1`（日志里逐条核对，写清行号）。缺一条即自验不过，不许交真机。
- A9 三条编码项、D1 一条全部 `installed=1`；A9 后两项、B4 三项按 §1.3 的结论逐条核对（installed=1 或有查证过程的 installed=0，二者必居其一，不许含糊）。
- A10 p_rowForData 仍 installed=1；modelArrayGetter 按 §1.3 结论核对。
- `BHLog` 全仓扫描：本轮新增 / 改动的每一处调用，占位符与实参一一对应；格式错即致命。

### 2.3 构建

- 干净检出，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error；三件套 SHA 重核并记录；构建日志全文归档。
- 三句话提交口径（结果文件必须写）：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。

### 2.4 三件套归档（覆盖旧的 P2 探针版）

- 新三件套**覆盖** TanTa `bluedhush-exchange/probe-bundle/`（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，覆盖式不带版本号），**不覆盖** `builds/` 里的 REV22 面板重组三件套（deb `d5f0ca8d…`、dylib `793031ff…`），也不覆盖 `~/workspace/your_files/` 里的基线三件套。
- **旧的 P2 探针版三件套（deb 605,740 B，SHA `3b4ebce18d8c495421c89b41d94383635c6bf78906c7c0bf362dbdaf09caa183`；dylib 347,056 B，SHA `689bc00d77182d3506bf9a3aca0186ad3d93a96761a7240fcf9b016a5702ad60`）作废，不许交付、不许装机**；结果文件写清旧三件套已作废、新三件套 SHA 是哪三个。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间；同步基线 `3a4abff`（见 §1.4）。

### 2.5 结果文件

- 结果文件：TanTa `bluedhush-exchange/results/task-probe-fix.md`，**Minis 执行完立即推（不等父侧审查；审不过就补新文件）**。
- 内容必须有：§1 修法逐条回应（选甲还是选乙、每条改前改后、076 类表核对行号、A9 后两项 / B4 / A10 的查证过程与结论）；§2 二进制核对表（逐项 grep 实测数字，不许凭记忆）；安装行对照表（§1.3 末段，一项不缺）；三句话提交口径；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（执行/提交/干净编译/推送四段时间自洽）；BHLog 全仓扫描表；21 条探针逐条回应（安装、编码核对、日志行格式；B1–B3 写 FLEX 现场查结论——待真机；B5 写基线 + 「空表副作用待 C 过渡版实测」）；文件 SHA + 行号复核表（行号一律 grep 实测）；取证脚本（照 §3.2，基线 `a7102a2`，恢复 REV22）；节编号唯一且顺序正确。
- 构建日志：TanTa `bluedhush-exchange/results/task-probe-fix-build.log`（全文，含 `EXIT=0`）。

## §3 其余照 REV1 / 变基轮（铁律、恢复、取证，一字不改）

- **只采数据不改行为**：探针只记录、不改值；header 必须仍是 277；本轮不写任何修法（P-1b / P-2 / P-3 / 同城方案 A/C / 聊天卡片闪修法全部不在本轮，连注释掉的代码也不许留）。
- **21 条探针一字不增不减**：以 `probe-bundle-requirements.md`（21 条）为准；缺一条、加一条即验收不过。探针的去除只做一次，等功能全做好完善之后再统一删；本轮不删探针，不许以“修好了”为由顺手删探针代码。
- **恢复与回滚**：测完重装 **REV22** 恢复（恢复用三件套 SHA 写清：deb `d5f0ca8d…`、dylib `793031ff…`，`~/workspace/your_files/` 里的面板重组三件套）；探针版若闪退，立即回滚 REV22，REV22 若也有问题，再回滚 REV17。**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。** REV20 探针版（deb `b8ffd625…`）与 P2 探针版（deb `3b4ebce1…`）均已作废，不许装机。
- **第一关（真机，崩溃门控）**：启动 10 秒不崩 + 进聊天列表 3 次不崩 + **身边页连续刷新 5 次不崩**；不过不许往下做。
- **P-1 判定照 REV1 §5.3**：通过 / 不通过 / 未证实只取其一；本轮补测后若 4 个 entry 仍全 0 调用**且安装行齐全、刷新已触发**，则判 Fail，走 P-1b；安装行不齐或刷新未触发，仍是未证实，不许判 Fail。

### 3.2 取证脚本（供父侧转述给 Arue，本轮重测必须补齐上轮缺的两项）

1. 直接覆盖装探针版（从当前 REV22 上覆盖，不卸 FLEXTest）。装好先导日志：首行必须是 `probe log boot build=074R21P3-20261210 base=a7102a2`，不是就停下报上来。
2. 冷启动。进身边页 4 次，每次等 3 秒再离开。**下拉刷新 5 次（上轮证据 0 次，这次必须有，自己数，录屏或口头报数）**。
3. 身边页 dump ×3、我的页 dump ×2、聊天列表 dump ×2、身边页截图 ×2；导出从启动开始的完整日志。
4. 聊天卡片闪 C1–C3 与第 2–3 步同一次启动：**冷启动后 1 秒内连抓 2–3 份聊天页 dump**，闪的瞬间截图一张；不要用启动几分钟后的静态 dump 顶。
5. 测完重装干净 REV22（`~/workspace/your_files/` 根目录三件套）；探针版闪退回滚 REV22，REV22 有问题再回 REV17。

### 3.3 FLEX 补两张图（Arue 手工操作，不属于 Minis 代码任务，写清分工）

- **Minis 不做、Arue 手工做**：① FLEX 视图层级树里搜 `BDNearbyScrollView`，点该行右侧 ⓘ，截图详情页（要看 delegate、父 VC、contentSize、pagingEnabled、子视图列表）——这是 B1 最关键的一张图；② **滑到同城页后再搜 `BDDiscoveryViewController`**，看是否出现，同时用点选点一下同城动态里的一条动态或顶部三卡，截图结果条 + 该元素的 ⓘ（看它属于哪个 VC / 数据源）。
- FLEX 步骤按 Arue 屏幕中文词写：菜单 / 视图 / 点选 / 移动 / 关闭，英文首次出现括号备注中文；Select = 点选。
- B2（建页方法 / 调用栈）截图本身给不出，需走探针日志里的代码探针行，截图路线到此为止。

## §4 止损

- 本轮是安装比对修复，不是新探针轮、不写修法；编码对不上 076 类表、归一化放宽到返回值相同就装、冲突落在业务代码、重编二进制核对缺项、日志自验不过，任一发生就停手报父侧，不许自开下一轮、不许擅自改业务代码凑合。
- 真机仍不通过就停手报父侧，不许自开第 2 轮。
- 探针版与白块修法、同城修法、聊天卡片闪修法是四条独立线：本轮只验收安装比对修复 + 探针与日志，不许顺手合入任何修法；发现其他线的问题只记录进结果文件，不动手。
