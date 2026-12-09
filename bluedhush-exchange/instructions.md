# 完整探针版任务书（PROBE-BUNDLE-20261210，探针一次性补齐轮）

- **REV1 修订（2026-12-10 00:32，Arue 拍板）：基线 REV20 `c3851e2` → REV22 `a7102a2`；恢复目标 REV20 → REV22；探针与插件共存一版，测完不用回退。其余 21 条探针内容不变。初版推送 commit `471e94df`（265 行，SHA `7ee40a75…`）作废，以本 REV1 为准。**
- task_id: 完整探针版 · build tag `074R21P2-20261210`
- 基线：Ai-TuTu 提交 `a7102a2eafaecf884b633080772cf9ff2047cf5c`（074 REV22 代码提交，面板重组提交，父 `f22777a`，main 合并 `05992cf`；REV1 修订时用 GitHub API 实测 rev22 分支 HEAD 为 `f95210e7`，其历史含该提交）
- 结果文件：TanTa `bluedhush-exchange/results/task-probe-bundle.md` + 构建日志 `bluedhush-exchange/results/task-probe-bundle-build.log`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/probe-bundle/`（探针版单独目录，见 §4）
- **本轮只写探针 + 日志可靠性修法，不写任何修法。** 21 条探针采完、判定写死之后，下一轮才写修法任务书。**不许在本轮顺手把 P-1b（heightForRow 返 0.0）、P-2 试探（p_shouldShowRecommendModule 返 NO）、P-3 换数组（传 `@[]`）、同城方案 A/C、聊天卡片闪修法中的任何一条做了**——做一条即验收不过。
- **探针只出这一个完整版。** 21 条一次全进一个探针版（一个 tag、一个三件套）；不许拆成多版陆续加。探针的去除也只做一次——等对应功能全做好完善之后，再出一个去除版统一删干净；本轮不删探针，中途不许一版加一版删。

## §0 证据锚点（Arue 亲口 + 三份已验报告）

### 0.1 Arue 立规与纠正（原文）

- 2026-12-09 23:03 立规：「探针什么什么的要一次性补齐，不要后面老是时不时补探针下一版本删探针，麻烦死，要做就做齐，功能全做好了完善了，再去去除这些乱七八糟的。」即：探针只出一个完整版，一次补齐所有待探问题；去除只做一次，等功能全做好完善之后。
- 2026-12-10 00:06 纠正（日志缺陷是我们的错）：Arue 发来的 BHOverlay 日志是整份文件原样发、不是复制粘贴——文件只有 15 秒内容、首行半截、启动行全缺，是我们插件日志没写好，不是他发少了。探针版开工前先修日志可靠性（见 §1）。
- 2026-12-10 00:08 Arue 亲口：「继续执行」——即本清单（21 条）开工。
- 2026-12-10 00:32 Arue 拍板（REV1 基线改 REV22）：「改成 REV22 基线，探针和插件一起。」理由：探针是编进插件里的（不是独立 dylib），REV20 基线没有 6 球面板和 FLEX 融合，测完还得回 REV20；改 REV22 后探针版 = 完整插件（6 球面板 + FLEX 都在）+ 21 条探针，测完不用回退。

### 0.2 P-1 未证实（A 组全部问题输入）

判定报告 `rev21-p1-verdict.md`（279 行，SHA `a0b61811…`）：P-1（TopFix 的 `heightForRow` 到底问不问 `+cellHeight`）终局**未证实**，不是通过也不是不通过。entry 10–13 五条方法探针调用数全是 0（`+cellHeight` 0 / `callerMatch` 0、`heightForRow` 0 / `ret101rows` 空、`numberOfRows` 哨兵 -1、`recommendModule` 0、`sceneMatchArray` 0），计数形态与 Fail ① 字面一致，但四条原因判不了 Fail：① 日志不是从启动开始（首行截断，只覆盖 15:13:18–15:13:45，entry 1–9 缺失）；② 5 条探针 `installed=1` 行本窗一行也没有；③ 下拉刷新 0 次、M-3 reloadData skipped ×24，嵌套表根本没重建；④ `heightForRow` 本身 0 次调用，UIKit 根本没问过任何行高。三角验证未闭合（只有 dump 一路：嵌套表 5 行、卡片行 row 2 视图顺序、hidden=1）。U-2 未解：101 不来自 contentSize（67）、不来自约束清单（8 条约束无 101）。U-6 可见（切换器可见性随滚动/数据态变化）。U-3：109 未在约束清单里定位；#5 = idx=4 HeaderView 高 const=277.0；TopFix 高 idx=3 const=67.0。

### 0.3 同城分页（B 组问题输入）

分析报告 `same-city-page-analysis.md`（167 行，SHA `3e4f7224…`）：同城页可见内容根本不在 `BDDiscoverySubCollectionView` 里（它是 hidden=1、内容为空的兄弟节点，藏它零影响），而在兄弟节点 `UITableView` 里。分页器是 `BDNearbyScrollView`，两页固定在 x=0（附近）与 x=440（同城），当前页由 `contentOffset.x` 决定。层级已钉死（225242）：第 2 页容器 `UIView @440,0` → `UITableView` → `BDDynamicADTopView` 三卡横幅（y=0–229）→ `BDNewPartSliderView` 同城动态栏（y=229）→ `BDDynamicImageCell / BDDynamicVideoCell` 动态行（y=283 起，内容高 7937.6）。内容懒加载。推荐走数据层摘页（方案 A），但分页器 owner 与建页方法在表内找不到（无 `BDNearbyViewController` 类；`BDNearbyScrollView` 只有 5 个方法，无建页方法），必须先探针再动手。

### 0.4 聊天卡片闪（C 组问题输入）

分析报告 `chat-card-flash-analysis.md`（177 行，SHA `825b7740…`）：闪的是聊天列表顶部通话直播卡 `BDSessionCallLiveHeader` 内两张 `BDSessionCallLiveCardView`（左 @15.0,12.0、右 @223.0,12.0）。根因最可能是候选 A（高置信度）：藏的时机晚于首帧——M-5（`p_sessionCallLiveHeaderIfNeeded` → nil）是惰性 getter 钩子，本批 5 次命中全在 22:41:22–24（抓 dump 的两秒），启动时刻 0 次；`BHChatKickHeaderRelayout` 走 libdispatch 主队列异步回调，藏的动作落在首帧之后；藏只藏在容器一级，卡内 PAG 动画、头像、两行文案全是 hidden=0。候选 B 无证据暂排除；候选 C 已排除，`BDSuperCallBannerView4` 在 5 份 dump + 2 份日志里 0 例。局限：BHOverlay 日志起于 22:40:41，启动最初 ~90 秒不在里面；5 份 dump 都是闪完之后的状态。旁支未闭合：`BDSessionCallLiveHeader` frame @0,35.0 与首行 cell y=35.0 重合的来源不明。

### 0.5 21 条清单出处与已闭合项

- 清单全文 `probe-bundle-requirements.md`（228 行，SHA `e4449dec…`）：21 条（A 组 10 条 + B 组 5 条 + C 组 4 条 + D 组 2 条），每条写清探什么、为什么、形式、判定标准、探完解锁哪个修法、证据现状。**本任务书 §2 以该清单为准，缺一条即验收不过。**
- §5 已闭合、不用新探针的 5 项（完整版只需复核，不必新立探针）：① 约束清单 109/101 均不在内；② dump 行网格（嵌套表 5 行、卡片行 row 2 视图顺序、hidden=1）；③ 我的页蓝卡 3/3 hidden=1、聊天卡片全 hidden=1、SuperCall 0 实例；④ 同城页完整层级已钉死、FLEX 四次点选逐项对上 dump；⑤ 白块 277 = 109+101+67，所谓“白块”实为 `BDNearbyHeaderView` 自身淡黄底，切换器可见性随滚动/数据态变化（U-6 已闭合）。
- 当前现状（2026-12-10 00:33，REV1 修订时）：面板重组已真机通过（去广 6 个页面球，无重叠，rev22 提交 `a7102a2`）；白块仍 277；同城仍在；恢复目标是 REV22 三件套（在 `~/workspace/your_files/`，deb `d5f0ca8d…`、dylib `793031ff…`），不再是 REV20；REV20 三件套磁盘上已无副本（见 §3.4）。

### 0.6 076 类表基线（写探针前先查表，行号以表原文为准）

表文件 TanTa `tables/objc_meta-7.50.3.txt`，本地 `~/workspace/goals/bluedhush/hidden_files/tables/objc_meta-7.50.3.txt`（295,967 行，SHA `85a51876…`）。本轮引用的行号与编码均已在 P-1 任务书起草时 grep 实测，执行时先复核再动手；类名拼写以表原文为准（表里 TopFix / SceneMatching 相关类写作 `BD` + `Nearby…`），安装前用 `NSClassFromString` 解析并记日志，解析失败记失败的拼写并停下，不许猜另一个拼写硬装。

| 探针 | 类 | 方法 | 076 表行号 | 类型编码（表原文） |
|---|---|---|---|---|
| P-1a / A3 | `BDNearbySceneMatchingTableViewCell`（元类方法） | `+cellHeight` | L17938 | `d16@0:8` |
| P-1b / A4 | `BDNearbyTopFixView` | `tableView:heightForRowAtIndexPath:` | L23155 | `d32@0:8@16@24` |
| P-1c / A5 | `BDNearbyTopFixView` | `tableView:numberOfRowsInSection:` | L23151 | `q32@0:8@16q24` |
| P-1d / A6 | `BDNearbyMakeFriendsSubPageController` | `synchronizeTopHeaderWithHeight:` | L29098 | `v24@0:8d16` |
| P-2r / A8 | `BDNearbyTopFixView` | `p_shouldShowRecommendModule` | L23122 | `B16@0:8` |
| P-3r / A8 | `BDNearbyTopFixView` | `setNearbySceneMatchingModelArray:` | L23183 | `v24@0:8@16` |
| P-3r 辅 | `BDNearbyTopFixView` | `nearbySceneMatchingModelArray`（读方法） | L23213 | `@16@0:8` |
| 行识别辅 / A10 | `BDNearbyTopFixView` | `p_rowForData:` | L23118 | `q24@0:8@16` |
| U-2 候选 / A9 | `BD nearbyTopFixView` | `p_totalHeight` / `switchTopHeight` / `p_footerHeight` / `p_topHeight` | L23142 / L23203 / L23141 / L23143 | `d16@0:8`（四者皆同） |
| U-2 候选 / A9 | `BD nearbyTopFixView` | `heightForHeaderInSection:` / `heightForFooterInSection:` | L23156 / L23157 | （执行时 grep 表原文再装） |
| B3 / C 钳制参考 | `BDDiscoveryViewController` | `scrollViewWillEndDragging:withVelocity:targetContentOffset:` / `scrollViewDidEndDecelerating:` / `tableView:numberOfRowsInSection:` | L52745 / L52741 / L52761 | （执行时 grep 表原文；本轮只读，不钳制、不返 0） |
| B 组分页器 | `BDNearbyScrollView` | 仅 5 个方法（`dealloc` / `awakeFromNib` / `hitTest:withEvent:` / `gestureRecognizerShouldBegin:` / `onIn:`） | L10112–10116 | — |

注意：同名方法 `BDNearybyMakeFriendsManager setNearbySceneMatchingModelArray:`（076 表 L7632，类名拼写 `Nearyby` 为表原文）是 Manager 类上的同名 setter，**不是** TopFix 身上的卡片行数据源方法；P-3r 只探 TopFix L23183 那一处，不许探错类。`BD>SelectedUsersController synchronizeTopHeaderWithHeight:`（L47766）也不是本轮目标，只探 L29098 的 Controller。

## §1 先修日志（探针采数的前提，随探针版一起做，不单独开轮）

### 1.1 缺陷实证（Arue 00:06 纠正，三份日志同一毛病）

- `BHOverlay-378cedd3.log`（2026-12-10 00:03:34–00:03:49，1,144 行）：只有 15 秒内容，首行就是半截行（`obe: ip=0/9 count=16 target=0 ret=-1.0 cached=0`，前半句已被截掉），启动行、版本号行、安装确认行全缺。
- `BHOverlay-43f3d965.log`（2026-12-09 22:40:41–22:41:36，1,291 行）：起于 Arue 报闪之后 8 秒，启动最初 ~90 秒不在里面；第 1 行就是半截回溯（无时间戳）。
- `BHOverlay-be8560be.log`（P-1 轮，1,225 行）：只覆盖 15:13:18–15:13:45（27 秒尾巴），启动（15:12:20）+ entry 1–9 缺失。
- Arue 发来的都是整份文件原样发、不是复制粘贴。缺头是插件日志本身没写好：要么写盘时截断/轮转掉了头，要么导出只导了尾巴切片，要么启动时根本没写启动行。**本轮先定位根因再修，不许只换个文件名了事。**

### 1.2 修法要求（只动日志写盘与导出路径）

1. 先读 REV22 代码里的日志实现（`BHLog` 定义与声明、日志文件路径、写盘方式、取证球导出路径），定位三处缺陷各自的根因并写进结果文件：① 文件为什么只剩十几秒内容（轮转？截断重建？只导出尾巴？）；② 首行为什么是半截行；③ 启动时为什么没有启动行。根因没定位就动手，等于再猜一次。
2. 启动时写启动头（`%ctor` 或首次日志写入时，写一次，不许每行重复）：至少含 `probe log boot build=074R21P2-20261210 base=a7102a2` + 注入成功标记 + 启动时间戳。启动头必须是导出文件的第 1 行。
3. 日志文件不截断、不丢头：写盘用追加模式，不许每次启动截断重建、不许轮转丢头；每行一次写完（单次 `fwrite` + `fflush`，不许一行分两次写）；取证球导出必须从文件第 1 字节起整份导出，按行边界切分，不许只导尾巴切片、不许从中间截断。
4. 每条探针的 `installed=1` 行必须在同一次启动的日志里出现（见 §2 各条）；安装失败记 `installed=0 reason=…`，同样不许丢。
5. 修完先自验（沙箱侧，见 §5）：模拟一次启动，导出日志，首行必须是启动头、末行必须是完整行、无半截行、5 条方法探针 `installed=1` 行齐全。自验不过不许交真机。

### 1.3 修法边界

- 只动日志写盘与导出路径（`BHLog` 写入、日志文件管理、取证球导出）。**不动** sweep 判定、目标值、三态机、#5 改写、y109 修法、M-4 / M-3 / 任何 hook 的行为；不动开关注册与默认值；不动面板结构。
- 日志修法本身不许引入新探针、不许改任何业务返回值。修完 header 仍是 277（见 §4 铁律）。
- 若定位发现缺陷在取证球导出（不是写盘），只修导出；若缺陷在写盘，只修写盘。结果文件写清改了哪一处、为什么是这一处。

## §2 任务：21 条探针，一次全进（缺一条即验收不过）

**总原则：只记录，不改值。** 每个探针替换的语义都是：先调原实现（保存的 orig IMP，不调方法名），取到原返回值后记一行日志，再把原返回值原样返回（void 方法调完原实现再记日志）。**开关全关状态也跑**——探针不读任何开关（本轮不新建 `BHSwitch_no_scene_match`，不许读一个不存在的开关），开关状态不影响探针记录。

**探针代码组织（定死）：** P-1 的 7 条探针（A3–A8）从 main 历史原样取回 `BHProbeP1.h/.m`（删除提交 `00922291` / `8253183e` 的父提交 `3c71d36` 上存在；执行时用 git 核对该提交上两文件存在、内容与 P-1 验收报告一致——7 条探针全在、日志格式逐字一致；取回失败就停下来报，**不许凭记忆重写探针代码**）。新增探针（A9、A10、B4、C4、D1、D2）新建隔离文件 `BHProbeBundle.h/.m`，Tweak.xm 安装表接线。**REV22 的 sweep / 三态目标 / #5 改写 / y109 修法 / M-4 / M-3 / P-A 取样器，一字不动**，唯一允许的既有代码改动是 P-1e 约束清单的那一行只读调用点（沿用 P-1 任务书 §1.5.2，已在取回的代码里；不许再加第二处）。

### 2.1 A 组：白块 P-1（10 条，A1–A10）

**A1：从启动开始的完整 BHOverlay 日志 + 5 条方法探针 `installed=1` 行。** 探什么：全窗日志首行不截断，含 P-1a、P-1b、P-1c、P-2r、P-3r 的 `installed=1` 行（行号以 P-1 验收报告 §3.5 为准，执行时 grep 实测）+ r18（P-1d）安装行 `probe syncTopHeader: encoding normalized and matched`。为什么：P-1 任务书 §3.9 完成门控（7 条探针安装确认行齐全、全窗日志完整方可算探针完成）；没有安装行，零调用永远分不清“装了没调”与“没装”。形式：日志补采（Arue 真机操作，日志从启动开始记；依赖 §1 日志修法）。判定标准：5 行齐全 + 全窗日志完整 = 探针完成；缺任一 = 仍未证实，不判通过 / 不通过。探完解锁：P-1 通过 / 不通过判定。证据现状：必须新采（旧日志首行截断、启动 + entry 1–9 缺失）。

**A2：按取证脚本的 4 次身边页进入 + 5 次下拉刷新。** 探什么：每次进入后等 3 秒、离开后停 3 秒以上再进（`BHProbeP1OnNearbySweep` 用 3 秒间隔判定新进入）；5 次下拉刷新（刷新次数自己数，录屏或口头报数）。为什么：给探针触发机会。本轮 0 次刷新、reloadData skipped ×24、嵌套表没重建，`heightForRow` 本身 0 次调用——UIKit 根本没问过任何行高，`+cellHeight` 的 0 次不具备证明力。形式：Arue 真机操作（取证脚本，见 §5）。判定标准：进入 4 次（第 4 次把第 3 次的汇总行冲出来）+ 刷新 ≥5 次；缺一项即取证脚本未执行完。探完解锁：同 A1；若补测复现零调用**且安装行齐全、刷新已触发**，则判 Fail，走 P-1b。证据现状：必须新采（本轮进入节奏是 FLEX 测试中快速切页，刷新 0 次）。

**A3：P-1a `+cellHeight` 只记（主探针，取回代码已有）。** 探什么：`BD nearbySceneMatchingTableViewCell +cellHeight`（076 L17938，`d16@0:8`，装在元类上）每次调用记 `ret` + `caller0/1/2`（`[NSThread callStackSymbols]` 第 1、2、3 帧）+ `callerMatch`（任一帧含 `tableView:heightForRowAtIndexPath:` 且含 `TopFixView` 即为 1）；每次进入记汇总行 `calls / matchTopFix / ret101 / retOther`。判定标准（P-1 任务书 §3.3）：通过 ① 3 次进入每次 ≥1 次调用 + ② ≥1 次 `callerMatch=1` + ③ 卡片行 `heightForRow ret==101.0` + ④ `+cellHeight ret` 同为 101.0；不通过 ① 3 次进入 0 次被调；其余情形未证实。探完解锁：通过 → 下一轮 REV21 修法主路（`+cellHeight` 归零 + 藏配对，预期 E-176）；不通过 → P-1b。证据现状：探针代码已有，需随完整版重装重采（旧计数全 0 但安装未证实，不可复用为结论）。

**A4：P-1b TopFix `heightForRowAtIndexPath:` 只记（主探针，取回代码已有）。** 探什么：`BD nearbyTopFixView tableView:heightForRowAtIndexPath:`（076 L23155，`d32@0:8@16@24`）每次调用记 `sec / row / ret / modelCount`（`modelCount` = `nearbySceneMatchingModelArray.count` 只读计数，nil 记 -1）；每次进入记汇总行 `calls / ret101rows / retOtherRows`（`ret101rows` = ret == 101.0 的行号列表）。判定标准：`ret101rows` 非空且行号与 dump 卡片行、A5 行数三者一致 = 三角闭合；`ret101rows` 为空 = 该腿缺失。探完解锁：同 A3；若 `heightForRow` 返回 101.0 的行、栈里没有 `+cellHeight`，判不通过（Fail ③），同样走 P-1b。证据现状：探针代码已有，需随完整版重装重采（旧汇总 4 份全是 `ret101rows=` 空）。

**A5：P-1c TopFix `numberOfRowsInSection:` 只记（辅探针，取回代码已有）。** 探什么：每次调用记 `sec / ret`；每次进入记汇总行 `sec0 / sec1`（只记 section 0 / 1 的最后一次返回值）。为什么：行数总数是三角验证的第三腿；若宿主真的重建了嵌套表，`numberOfRows` 不可能 0 次。判定标准：汇总行 `sec0 / sec1` 为真实行数（非哨兵 -1）= 该腿闭合；仍为 -1 = 缺失。探完解锁：同 A3 / A4。证据现状：探针代码已有，需随完整版重装重采（旧汇总 4 份全是 `sec0=-1 sec1=-1`）。

**A6：P-1d `synchronizeTopHeaderWithHeight:` 复用 r18（无新增替换）。** 探什么：只做两件事——① 确认安装时那行 `probe syncTopHeader: encoding normalized and matched` 在全窗日志里出现；② 确认每次调用那行 `nearby syncTopHeader h=%.1f` 在日志里出现（宿主传 277.0）。为什么：同步高度链的复核；若 r18 替换在基线里缺失（grep 不到），记 `probe syncTopHeader missing=1` 并停下——不许顺手补装一个替换（那是修法，不是探针）。判定标准：安装行 + 调用行齐全 = 复用链正常。探完解锁：P-1 判定辅助证据。证据现状：复用已有替换，需全窗日志核对（旧窗内安装行 0 行、调用行 2 行 `h=277.0`）。

**A7：P-1e 约束清单 + contentSize + 切换器 frame 只读（取回代码已有）。** 探什么：每次进入记 8 条约束（`probe constraint idx / cls / first / attr / const / active`）+ 一行 `probe contentSize h / headerH`（与判定行同一 sweep 周期内，数值一一对应）+ 一行 `probe tabSwitch found / frame / hidden / parentChain`。为什么：U-3（109 定位）与 U-2（101 机理）的排除证据；切换器可见性（U-6）的复核。判定标准：约束清单与旧 4 份一致（常量只有 0.0 / 440.0 / 67.0 / 277.0，无 109、无 101；#5 = idx=4 HeaderView 高 const=277.0；TopFix 高 idx=3 const=67.0）= 排除证据复现。探完解锁：U-2 / U-3 判定辅助证据。证据现状：探针代码已有，旧证据已足够强，随完整版复核即可（4 次进入的清单完全一致，109 / 101 均不在清单内）。

**A8：P-2r `p_shouldShowRecommendModule` + P-3r `setNearbySceneMatchingModelArray:` 只记（取回代码已有）。** 探什么：P-2r 每次调用记 `ret`（原实现返回值，**不许试返回 NO**）+ 汇总行 `calls / ret1 / ret0`；P-3r 每次调用记 `inCount / storedCount`（传入 nil 记 -1、非数组记 -2；先调原实现，再读 `nearbySceneMatchingModelArray.count`）+ 汇总行 `calls`。**不许把传入数组换成空数组**（那是下一轮 P-3 的内容）。注意 Manager 类上同名 setter（076 L7632，`BDNearybyMakeFriendsManager`）不是目标，安装前先核对类名（TopFix L23183）。判定标准：P-2r `calls>0` 且 ret 分布写实 = 该方法确被宿主调用（再谈因果）；P-3r `inCount / storedCount` 写实 = 数组流转可见。探完解锁：P-2 试探（`p_shouldShowRecommendModule` 试返回 NO）与 P-3（传空数组 `@[]`）能否开轮；`2b48400` 是否重评。证据现状：探针代码已有，需随完整版重装重采（旧汇总 4 份全是 0 调用；原版零先例，名字不代表管卡片行，不要望文生义）。

**A9：U-2 机理探针——101 来源候选方法逐个只读探（新探针）。** 探什么：`p_totalHeight`（076 L23142）、`switchTopHeight`（L23203）、`p_footerHeight`（L23141）、`heightForHeaderInSection:`（L23156）、`heightForFooterInSection:`（L23157）——逐个只记返回值与调用栈（装前先查表核编码，`p_totalHeight` / `switchTopHeight` / `p_footerHeight` / `p_topHeight` 皆 `d16@0:8`；另两个执行时 grep 表原文再装，编码对不上拒绝安装并记日志）。为什么：101 不来自 contentSize（67.0）与约束清单（8 条约束无 101），已排除两条路；宿主的 101 来自 TopFix 内部方法或模型层的哪一条，仍不知道。判定标准：任一方法返回值 / 调用栈含 101 即锁定来源；全部无 101 则继续排除，U-2 仍未解。探完解锁：U-2 闭合；白块修法的高度口径（176 / 277 / 322.5 / 423.5 的取舍依据）。证据现状：必须新探针（旧窗内 `+cellHeight` / `heightForRow` 均 0 调用，只能写“本窗未见调用”，不能写“已排除”）。

**A10：行号三角定位——`nearbySceneMatchingModelArray` 计数 + `p_rowForData:`（新探针）。** 探什么：行识别用 `nearbySceneMatchingModelArray.count`（只读计数）+ `p_rowForData:`（076 L23118，`q24@0:8@16`，**先核存在性与语义**），行号映射对不上就停下。为什么：dump 的 row 2 只是视图顺序，不能当数据层行号；没有数据层行号，三角验证永远闭合不了。判定标准：数据层行号与 dump 卡片行、A4 `ret101rows` 三者一致 = 三角闭合；对不上就停，不猜 row=2。探完解锁：P-1 通过 / 不通过的第 ③④ 条判定。证据现状：必须新探针（dump 一路已有：嵌套表 5 行、卡片行 row 2 视图顺序、hidden=1，三份一致；缺数据层两腿）。

### 2.2 B 组：同城分页（5 条，B1–B5）

**B1：分页器 owner——`BDNearbyScrollView` 的 `delegate` 是谁、父 VC 是哪一个类（FLEX 现场查，不进探针版代码）。** 探什么：`BDNearbyScrollView.delegate` 的类名 + 持有该 scroll view 的父 VC 类名。为什么：方案 A 的 hook 点未定。表内没有 `BD nearbyViewController` 类；`BD nearbyScrollView` 本身只有 5 个方法（L10112–10116），无建页、`setContentSize:`、`setPagingEnabled:`。形式：FLEX 现场查（只读探针）——点选 `BD nearbyScrollView` 后看对象详情（delegate 属性、所属 VC）；或 FLEX 视图层级树里找持有该 scroll view 的 VC 类名。**直接在探针版上做（探针版已含 FLEX 融合），见 §3.2 与 §5 取证脚本第一段。** 判定标准：delegate 类名 + 父 VC 类名明确写出；写不出 = 方案 A 仍不能动手。探完解锁：方案 A 数据层摘页（让分页器只有 1 页）的 hook 点。证据现状：必须新探针（FLEX 现场查，Arue 真机操作）。表内找不到，不要猜。

**B2：建页方法——第二页容器由哪个方法创建并加入（FLEX 现场查，不进探针版代码）。** 探什么：第二页容器（`UIView @440,0`）由哪个方法创建并加入分页内容容器；建页调用栈。为什么：方案 A 要在建页处拦住；建页方法不明，hook 点就是猜的。形式：FLEX 现场查（只读探针）+ 调用栈记录。**同样直接在探针版上做，见 §5 第一段。** 判定标准：方法名 + 所属类明确写出。探完解锁：同 B1。证据现状：必须新探针。表内无建页方法。

**B3：`BDDiscoveryViewController` 的双重身份验证（FLEX 现场查，不进探针版代码）。** 探什么：它既是同城表数据源，又是分页 delegate 吗？为什么：表内方法全对得上（`tableView:numberOfRowsInSection:` L52761、`tableView:cellForRowAtIndexPath:`、`tableView:heightForRowAtIndexPath:`、`p_updateAdvertisementBannerWithCompletion:`、`loadDynamicIfNeed` / `p_fetchDynamicWithCompletion:`、`insertExtraDynamic`；分页相关 `scrollViewWillEndDragging:withVelocity:targetContentOffset:` L52745、`scrollViewDidEndDecelerating:` L52741、`scrollStop`、`didScrollToIndex:`），但“数据源 = 该 VC”尚未经运行时验证；且它是数据源兼分页 delegate 还是仅同城表 VC，表里无法区分。形式：FLEX 对象检查（只读探针）——核对 `BD nearbyScrollView.delegate` 的类；或运行时看 `scrollViewWillEndDragging:` 被调时 `scrollView` 参数是不是 `BD nearbyScrollView`。**同样直接在探针版上做，见 §5 第一段。** 判定标准：是 / 否写死。探完解锁：方案 C 钳制逻辑的过滤条件（必须先判 `scrollView` 是不是 `BD nearbyScrollView` 再钳制，否则会把同城表上下滑也锁死）。证据现状：必须新探针。表内方法全对得上 ≠ 运行时身份证实。

**B4：建页是否走 xib（新代码探针，进探针版）。** 探什么：`BD nearbyScrollView` / `BDDynamicADTopView` / `BDNewPartSliderView` 都有 `awakeFromNib`——页是否由 xib 拼出。为什么：若走 xib，方法级 hook 可能根本拦不住建页，方案 A 要换手段。形式：只读代码探针——对三个类 hook `initWithCoder:` 只记调用（先调原实现、记一行 `probe nibInit cls=%@ called=1`，装前先查 076 表核编码；`awakeFromNib` 只记不钩）。判定标准：任一类 `initWithCoder:` 被调 = 该类走 xib（`awakeFromNib` 只作旁证）；三类全程 0 次 = 不走 xib，方法级 hook 可行。探完解锁：方案 A 的实现手段选择。证据现状：必须新探针。三个关键类都有 `awakeFromNib` 只是嫌疑，不是证据。

**B5：方案 C 空表副作用——本轮只采基线，空表副作用等 C 过渡版再验。** 探什么：本轮只记正常状态下 `p_updateAdvertisementBannerWithCompletion:`（`BDDiscoveryViewController`，刷 `BDDynamicADTopView` 横幅）的调用行（`probe bannerRefresh calls` 汇总）+ 同城表正常行数基线。为什么：方案 C（过渡：钳制切页 + 掏空同城表内容）能否当作过渡方案，取决于横幅不冒头、无闪白；但空表副作用**必须等 C 过渡版实现后才能观测**，本轮不写 C、不掏空表，空表时横幅还刷不刷、有无闪白**本轮答不出，也不许猜**。判定标准：本轮只交基线（横幅刷新调用行 + 正常行数）；空表副作用写「待 C 过渡版实测」。探完解锁：方案 C 能否先上（过渡）的判定输入之一。证据现状：必须真机新采（尚未做过 C）。

### 2.3 C 组：聊天卡片闪（4 条，C1–C4）

**C1：启动时刻起的完整 BHOverlay 日志（含安装行与 M-5 / M-4 首次命中时间戳）。** 探什么：从启动开始的完整日志，看首帧呈现与 M-5 / M-4 首次命中谁先谁后。为什么：区分候选 A（首帧漏藏）与候选 B 的残余可能（启动瞬间有一次宿主重建）。旧日志起于 22:40:41（首行半截回溯），启动最初 ~90 秒不在里面。形式：日志补采（Arue 真机操作，从启动开始记；依赖 §1 日志修法）。判定标准：首帧呈现与首次命中先后写死；M-5 首次命中晚于首帧 = A 证实。探完解锁：闪的修法方向（三条：① M-5 命中时同步藏已存在的 header 实例；② hook header 创建点，首帧前就置 hidden / 高度 0；③ 聊天页首次出现前同步复查一次。注意铁律：不在 cell 构建栈里同步扫，不调 `visibleCells`）。证据现状：必须新采（旧日志起于 22:40:41，启动时刻 M-5 / M-4 / 踢头重排的首次命中时间戳全不在里面）。

**C2：启动后 1 秒内连续 2–3 份聊天页 dump（或录屏）。** 探什么：看 header 是否有一份是 hidden=0。为什么：dump 只能证明“藏住了”，证明不了“闪的那一帧长什么样”；旧 5 份 dump 均在 22:41:23–31，抓的都是闪完之后的状态。形式：Arue 真机操作（启动后 1 秒内连续抓 dump，或录屏）。判定标准：任一份 hidden=0 = A 证实；全 hidden=1 = A 存疑，另找原因。探完解锁：同 C1。证据现状：必须新采（旧 dump 全是闪完后状态，卡片区逐字相同、稳定 hidden=1）。

**C3：闪的瞬间的截图。** 探什么：确认卡片文案 / 颜色，与 dump 里的双卡结构对上。为什么：dump 里不带文本，无法从本批确认 Arue 眼见的卡片写的是什么；但位置 + 双卡形态 + 唯一候选已足够锁定类名，截图只作对账。形式：Arue 真机截图。判定标准：截图卡片与 dump 双卡结构（左 @15,12、右 @223,12）对上。探完解锁：同 C1（对账项）。证据现状：必须新采（旧批无闪的瞬间截图）。

**C4（旁支）：`BDSessionCallLiveHeader` frame @0,35.0 与首行 cell y=35.0 重合的来源（新代码探针，进探针版）。** 探什么：这个 y=35.0 是宿主自己的布局，还是插件 `BHChatKickHeaderRelayout` 移的。为什么：hidden=1 时不影响显示，但将来修法改动 hidden / frame 时需注意它会与首行 cell 重叠。形式：只读代码探针——在 `BHChatKickHeaderRelayout` 执行前后各记一行 header frame（`probe chatHeaderFrame before/after={{%.1f, %.1f}, {%.1f, %.1f}}`），只读不改值。判定标准：来源写死（宿主 / 插件二选一；kick 前后 frame 不变 = 宿主布局，kick 改了 = 插件移的）。探完解锁：将来修法改动 hidden / frame 时的注意事项。证据现状：必须新探针（本批证据无法判定）。

### 2.4 D 组：其他未闭合（2 条，D1–D2）

**D1：服务消息 / 小蓝情报局——聊天列表里这两行的身份与去法（新代码探针，进探针版）。** 探什么：这两行的类名 + 开关谓词（P-1 原任务书 §0 证据缺口：服务消息 / 小蓝情报局谓词全是 0 行未测）。为什么：聊天页去广未闭合项之一；不探就不知道归哪个开关管。形式：只读代码探针——在聊天列表 cell 装配点记每行 cell 的类名与数据源谓词返回值（`probe sessionRow cls=%@ kind=%@`），定位服务消息 / 小蓝情报局两行；**方法点执行时先查 076 表核存在性与编码，查不到就记 `probe sessionRow missing=1` 并停下该条，不许猜方法名硬装**。判定标准：类名 + 开关谓词写出。探完解锁：聊天页去广收尾修法。证据现状：必须新探针（0 行未测）。

**D2：开关恢复、面板、爱心谓词（日志补采 + 新代码探针，进探针版）。** 探什么：各开关开 / 关状态恢复、面板相关谓词、爱心谓词（聊天窗口粉色心形：右上 `BDPagView @378,100` + 输入栏第 4 个按钮 `UIButton @301.5,59`，点它弹“对话爱心进度”弹窗）。P-1 原任务书 §0 证据缺口：开关恢复、面板、爱心、服务消息 / 小蓝情报局谓词全是 0 行未测。为什么：去广开关体系未闭合项；不探不知道开关恢复与爱心卡片的实际行为。形式：只读日志补采 + 代码探针（爱心按钮响应点只记调用，**方法点执行时先查 076 表核存在性与编码，查不到就记 missing 并停下该条，不许猜**）。判定标准：各谓词调用行写实。探完解锁：去广开关体系收尾。证据现状：必须新采 / 新探针（0 行未测）。

## §3 基线与组织（定死，不许留给 Minis 猜）

### 3.1 代码基线：REV22 `a7102a2`（REV1 修订）

- 代码基线：rev22 提交 **`a7102a2`**（完整 hash `a7102a2eafaecf884b633080772cf9ff2047cf5c`，面板重组提交，父 `f22777a`，main 合并 `05992cf`；REV1 修订时用 GitHub API 实测 rev22 分支 HEAD 为 `f95210e7`，其历史含该提交）。diff 相对 `a7102a2`，只改本任务书要求改的部分（§1 日志修法 + §2 探针），其余文件逐字节一致。
- P-1 的 7 条探针代码仍从 main 历史原样取回（见 §2 开头，提交 `3c71d36`）；取回后对照 REV22 代码适配：REV20→REV22 之间，去广逻辑、白块相关代码未动，变的只有 FLEX 融合（`BHFlex.m` 等，随 `f22777a` 进来）与面板重组（`BHOverlay.m` +30/−18、仓库内 DESIGN.md 摘要版，随 `a7102a2` 进来）。**适配只许动探针接线，不许动 REV22 业务逻辑；取回失败或适配对不上就停下来报，不许凭记忆重写探针代码。**新增探针进新建的 `BHProbeBundle.h/.m`。**REV22 的 sweep / 三态目标 / #5 改写 / y109 修法 / M-4 / M-3 / P-A 取样器，一字不动。**
- 面板重组（去广 6 个页面球）与 FLEX 融合**在本探针版里**——探针版 = REV22 完整插件 + 21 条探针 + 日志修法。探针与插件共存一版，测完不用回退（见 §3.4）。

### 3.2 FLEX 现场查直接在探针版上做（REV1 修订，初版决策 (a) 作废）

- 初版决策 (a)（FLEX 现场查在当前已装的 REV22 上另做、探针版只跑代码探针）**作废**，作废原因：Arue 2026-12-10 00:32 拍板基线改 REV22，探针版已含 FLEX 融合，B1–B3 不再需要另找一台 REV22。
- **新决策（写死）：FLEX 现场查（B1–B3）直接在探针版上做。** 探针版 = REV22 完整插件（含 FLEX 融合，开关默认关、点选可用）+ 21 条探针；FLEX 现场查的结果（delegate 类名、父 VC、建页方法）与代码探针写进同一份结果文件。
- 顺序写死（见 §5）：**装探针版 → FLEX 现场查 + 代码探针取证 → 闪取证，一版走完**——不再分“先 FLEX 后装探针版”两段。
- 探针版里的 FLEX 开关状态：默认关（`BHSwitch_flex_debug` 默认关，沿用 REV22 行为）；现场查时由 Arue 手动打开，查完关掉。开关行为不许改。

### 3.3 main 同步基线（开工前先核对，基线不对就停）

- main 同步基线：**必须是当前 main HEAD `f95210e7`**（完整 hash `f95210e771ae47a6408bd4265f635abf036c496a`，`bluedhush: build log [skip ci]`，2026-12-09 15:20:25Z；REV1 修订时（2026-12-10 00:33）用 GitHub API 实测，rev22 分支 HEAD 同为该提交）。
  - 同步前先核对：main HEAD 仍是 `f95210e7`；`BHProbeP1.h/.m` 在 main 上不存在（404，REV1 修订时已核对）。
  - 基线不对（main HEAD 已变、或两个死文件又回来了）就**停下来报**，不许用旧提交当同步父提交，不许树替换式提交把旧树写回 main。
  - 同步方式：以当前 main HEAD 为父提交做正常合并 / 追加提交，禁止单父提交的树替换；同步描述须把真正的同步合并（含冲突）写全。
- 探针版分支：沿用 rev22 分支工作流（探针版提交先上工作分支再合并进 main，合并基线以 `f95210e7` 核实）；结果文件里写清工作分支名、提交 hash、合并提交 hash。

### 3.4 探针版三件套与恢复（见 §4）

- 探针版三件套归档 TanTa `bluedhush-exchange/probe-bundle/`（单独目录，`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，覆盖式不带版本号），**不覆盖** `builds/` 里的 REV22 面板重组三件套（deb `d5f0ca8d…`、dylib `793031ff…`），也不覆盖 `~/workspace/your_files/` 里的基线三件套。
- 测完重装 REV22 恢复。**后果写明**：恢复 REV22 后，面板重组（6 页面球）与 FLEX 融合都在机上，探针版与插件共存一版，测完不用回退。恢复用 REV22 三件套（`~/workspace/your_files/` 里的面板重组三件套，deb `d5f0ca8d…`、dylib `793031ff…`；装探针版前父侧已备份当前三件套，见 §6 安装指引），不许只写“重装 REV22”四个字，须写清三件套 SHA。
- 探针版若闪退，立即回滚 REV22（当前面板三件套，deb `d5f0ca8d…`、dylib `793031ff…`）；REV22 若也有问题，再回滚 REV17。**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

## §4 铁律（P-1 探针铁律继承 + 本轮新增）

继承（P-1 任务书 §2 逐条仍有效，执行时先读一遍再动手）：
- 同一方法只装一套钩子；两个方法不许共用同一 replacement / 同一 flag；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮（本轮是探针，不占轮次）；**写 replacement / 探针前先查 076 类表**（存在性、所属类、实例/类方法性质、类型编码原文先查表，贴表行号，再用真机运行时探测复核；表未展开分类，分类方法以运行时为准）。
- **新 replacement / 探针写之前先核类型编码**：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志；编码比较必须比真实 ABI 类型结构，不许全局删数字（P0-2 规则 A–E；二次核 `method_getNumberOfArguments` / `method_copyReturnType` / `method_copyArgumentType`）。
- **继承来的方法不许钩**：安装前查 `definesSelf`，继承来的方法只探不钩。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外，其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现。
- 不许藏所有 BDPagView；不许在身份确认前扩大隐藏范围；不许动 072 与面板结构；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**；**防抖必须覆盖全部关闭入口**；**y=109 不许只改 frame 就声称修好**；**白块验收以 dump 为准**；**崩溃验收第一关不过不许往下做**；**目标值算坏时用 contentSize 兜底**（升级版：contentSize/sumH/fallback 一律不许再推导目标高度，目标只认内容状态对应的三态值）；**header 高度修法先定位再选**；**写回后 +5s 的 header 高必须仍是目标值**；**Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行**（didAddSubview 只标 dirty + 合并调度异步 sweep；删 sweep 调用链里一切 `-visibleCells`；独立 sweepRunning 守卫；Sweep 内禁调会触发同步 cell 创建的 API；只读视图层级遍历定位嵌套表，认不出就安全跳过；幂等；defer once 不许变无限重试）；**Header 高度必须有唯一、可验证的权威来源**；**类型编码检查必须比较真实 ABI 类型结构**。
- **新铁律 ⑭：BHLog 格式串实参错位按致命计**（本轮新增的每一处 `BHLog` 调用都要在结果文件里列占位符/实参对照表）。
- **新铁律 ⑮：计数必须当天重算，不许沿用旧算式。**
- **新铁律 ⑯：结果文件必须写 TanTa 推送提交。**
- **新铁律 ⑰：所有进 sweepNow 的路径必须查 cell 构建期守卫。**
- **新铁律 ⑱：嵌套表必须唯一识别。**

本轮探针铁律（继承 P-1 任务书新铁律 ⑲–㉒ + 本轮新增 2 条，违反即不可交付）：
- **新铁律 ⑲：探针只记录，不改值。** 每个探针替换必须先调原实现、原样返回原返回值（void 方法调完原实现再记日志）；`+cellHeight` 不许返回 0.0、`heightForRow` 不许返回 0.0、`p_shouldShowRecommendModule` 不许返回 NO、`setNearbySceneMatchingModelArray:` 不许换空数组、`#5` 不许改 constant、嵌套表 y 不许动、开关不许新建不许读写。**探针版 header 必须仍是 277**（与 REV22 一致）；若探针版 header 变成 176 / 67 / 其他值，说明探针改了行为——立即停下，先查哪条探针改了行为，不许庆祝“白块没了”。
- **新铁律 ⑳：heightForRow 探针体内禁止调 `cellForRowAtIndexPath:` / `visibleCells` / 任何建 cell 的方法。** 这是 REV10（`heightForRow` 调 `cellForRow` → 无限递归栈溢出）与 REV18（`visibleCells` 在建 cell 栈里重入建 cell → SIGABRT）两条闪退根因的红线。行识别只许用方法自带的 `indexPath` 参数 + `nearbySceneMatchingModelArray.count`（只读计数），不许用 `p_rowForData:` 以外的方法猜行号；行号与卡片行的对应关系事后用 dump 行网格三角定位，**不要猜 row=2**。
- **新铁律 ㉑：调用栈只读前三帧，不许为“确认调用者”调任何 UIKit 方法。** 调用者判定只许用 `[NSThread callStackSymbols]` 返回的字符串做子串匹配（`tableView:heightForRowAtIndexPath:` + `TopFixView`）；栈里没有就记 `callerMatch=0`，不许补调其他方法去追调用者。
- **新铁律 ㉒：P-1b / P-2 试探 / P-3 换数组 / 同城方案 A/C / 聊天卡片闪修法不在本轮。** P-1 不通过时的 fallback（直接钩 TopFix `heightForRow` 返 0.0）、P-2 试返回 NO、P-3 传空数组、同城数据层摘页与钳制掏空、聊天卡片闪的三条修法方向，全部留给下一轮；本轮结果文件只写“下一步建议”，不许在本轮代码里出现这些替换的影子（连注释掉的代码也不许留）。
- **新铁律 ㉓：日志修法只动写盘与导出，不动行为。** §1 的修法只许改日志写盘与导出路径；改完 header 仍是 277、sweep 判定与目标值不变、任何 hook 的返回值不变。修日志修出行为变化，按探针污染处理，停下查原因。
- **新铁律 ㉔：本轮是探针一次性补齐的第 1 轮；真机仍不通过就停手报父侧，不许自开第 2 轮。** 探针的去除只做一次，等功能全做好完善之后再统一删；本轮不删探针。

## §5 验收

### 5.1 沙箱验收（代码侧，不上真机也能验；缺一项即不可交付）

- **探针 21 条全在**：A1–A10 / B4 / B5（基线）/ C4 / D1 / D2 各自的安装函数、替换函数、安装确认行、汇总行全部存在（grep 证实，逐项列出行号）；B1–B3 是 FLEX 现场查、无代码，见 §5.3。
- **只读性**：每个探针替换体内先调 orig、原样返回原返回值（逐项读代码核对，写进结果文件）；`+cellHeight` 替换体内无 `return 0.0`、`heightForRow` 替换体内无 `return 0.0`、`p_shouldShowRecommendModule` 替换体内无 `return NO`、`setNearbySceneMatchingModelArray:` 替换体内无 `@[]` / `nil` 替换传入参数；`BHSwitch_no_scene_match` 全仓 0 命中（本轮不新建开关）；`#5` 改写逻辑与 REV22 diff 为空（除取回代码里已有的那一行只读调用点外，`BHRemoveSweep.m` 其余 diff 为空）。
- **红线**：`heightForRow` 探针体内 `cellForRowAtIndexPath:` / `visibleCells` 0 命中（grep 证实，注释提及也不许有）；`BHProbeP1.m` 与 `BHProbeBundle.m` 内 `cellForRowAtIndexPath:` 0 命中。
- **编码**：全部探针的安装前编码核对全部在代码里（结构化比对 + 运行时二次核），不匹配拒绝安装并记日志（代码里有拒绝分支，grep 证实）。
- **BHLog**：本轮新增的每一处 `BHLog` 调用占位符数 == 实参数（逐项列出对照表，含约束清单行——8 对 8）；编译 0 warning（`NS_FORMAT_FUNCTION` 已启用）。
- **安装唯一性**：每个方法只装一套钩子（`synchronizeTopHeaderWithHeight:` 只有 r18 一套，grep 证实无第二套）；`+cellHeight` 装在元类上（`class_getClassMethod` / `object_getClass`，代码里写明）。
- **日志修法自验**：模拟一次启动，导出日志，首行必须是启动头（`probe log boot build=074R21P2-20261210 base=a7102a2`）、末行必须是完整行、无半截行、5 条方法探针 `installed=1` 行齐全。自验不过不许交真机。
- 构建：干净检出，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error；三件套 SHA 重核并记录；构建日志全文归档。
- main 同步核对：同步提交的父提交链须以 `f95210e7` 为基线（merge_base 核实）；同步后 `BHProbeP1.h/.m` 在 main 上的状态写清（探针版分支上有、新 main HEAD 上仍不存在——探针代码只进探针版分支，不许借同步把探针文件带进 main）；main 与工作分支的树比对（排除 `.theos` 与 `BUILD-LOG.md`）除同步提交本身外全部一致。
- 结果文件数字逐项实测复核，错的记下来；行号须按新文件实测重算。

### 5.2 第一关（真机，崩溃门控；不过不许往下做）

启动 10 秒不崩 + 进聊天列表 3 次不崩 + **身边页连续刷新 5 次不崩**（REV22 同款最低门槛；刷新次数以 §5.3 的取证脚本计数为准，不许只写口头「没闪退」）。第一关不过，后面的项都不用再算「通过」。探针版 header 必须仍是 277（新铁律 ⑲）；变成其他值即探针污染，停下查原因。

### 5.3 P-1 判定（写死，三种结果只取其一）

沿用 P-1 任务书 §3.3 的表（通过 / 不通过 / 未证实只取其一），判定条件逐字不变：通过 ① 3 次进入 `+cellHeight` 每次 ≥1 次调用 + ② ≥1 次 `callerMatch=1` + ③ 卡片行 `heightForRow ret==101.0` + ④ `+cellHeight ret` 同为 101.0；不通过 ① 3 次进入 0 次被调，或 ② 有调用但 `callerMatch=1` 0 次，或 ③ `heightForRow` 返回 101.0 的行、栈里没有 `+cellHeight`；其余情形未证实（全窗日志缺失 / 不完整、栈字符串读不到、dump 不足 3 份无法三角定位、口径不一致）。**本轮补测后若 4 个 entry 仍全 0 调用且安装行齐全、刷新已触发，则判 Fail，走 P-1b。**

行号三角定位（卡片行是嵌套表第几行，不许猜 row=2）：① A4 的 `heightForRow` 汇总行给出 `ret==101.0` 的行号集合；② 同一次进入的身边页 dump 行网格给出卡片 cell（`BD nearbySceneMatchingTableViewCell`，hidden=1，3 个 ItemView）在嵌套表里的行号；③ A5 的 `numberOfRows` 给出总行数；三者一致（同一行号）才算定位成功；不一致写「行映射未闭合」，并把三份证据的行号并列写进结果文件，不许挑其中一份当结论。

### 5.4 U-2 / U-6 / U-3 回答标准

- U-2：宿主算 header 的那个 101 来自哪条路——① 若 P-1 通过：来自 `+cellHeight`（TopFix `heightForRow` 问它），写清调用链并附日志行号；② 若 P-1 不通过：写清 101 不来自 `+cellHeight`，并列出 A9 逐个探过的候选方法及结果；③ 若答不出：写「U-2 未解」，列出已排除的路（附日志行号）与未排除的路，不许编一个机理。
- U-6：切换器 `BDTabSwitchView` 可见性的三路证据（dump hidden 状态与父链 + 截图可见性与屏幕 y + 屏幕 y 计算过程）缺一不可，缺一件写「未证实」；结论只取其一：可见 / 被挡住 / 未证实。
- U-3：约束清单（A7）里指明 277 状态下 109 对应哪一条约束（`idx=N`，constant 值、active 状态），或写明「109 未在约束清单里定位」（附完整清单）。**不许直接拿旧的 092540（109+101+67）去套新状态的几何。**

### 5.5 判定

P-1 三种结果（通过 / 不通过 / 未证实）只取其一，U-2 / U-6 / U-3 各有回答，21 条探针安装确认行齐全，全窗日志完整（首行 = 启动头），dump 与截图齐全，方可算探针完成。探针版 header 仍是 277（新铁律 ⑲）是前置条件——header 变了，本轮结论全部作废，先查污染。B1–B3（FLEX 现场查）与 C2 / C3（dump / 截图）各有结论写进结果文件同一章，不许只写代码探针的结论。

## §6 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-probe-bundle.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 日志修法逐条回应（根因定位、改了哪一处、为什么是这一处、自验结果）；§2 逐条回应（21 条探针各自的安装、编码核对、日志行格式、调用次数统计；B1–B3 写 FLEX 现场查结论；B5 写基线 + 「空表副作用待 C 过渡版实测」）；文件 SHA + 行号复核表（行号一律 grep 实测，不许凭记忆）；三句话提交口径（代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（执行/提交/干净编译/推送四段时间自洽）；BHLog 全仓扫描表（本轮新增的每一处调用的占位符/实参数）；P-1 判定表（§5.3 三种结果只取其一，附 grep 计数）；U-2 / U-6 / U-3 回答（各按 §5.4 的标准写）；B 组结论（方案 A 的 hook 点定没定、方案 C 过渡能否先上）；C 组结论（候选 A 证实 / 存疑 + 修法方向）；D 组结论（服务消息 / 小蓝情报局类名与谓词、开关恢复与爱心谓词调用行）；节编号唯一且顺序正确。
- 构建日志：TanTa `bluedhush-exchange/results/task-probe-bundle-build.log`（全文，含 `EXIT=0`）。
- 三件套：TanTa `bluedhush-exchange/probe-bundle/`（探针版单独目录，不覆盖 `builds/` 里的 REV22 三件套）。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间；同步基线 `f95210e7`（见 §3.3）。
- 安装指引：**装探针版（从当前 REV22 覆盖安装；装前父侧备份当前三件套）；FLEX 现场查与代码探针取证都在探针版上做，一版走完；测完重装 REV22 恢复（恢复用三件套 SHA 写清，见 §3.4）；闪退回滚 REV22（再往下 REV17）；REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。** 安装指引里如实写：探针版不修白块，header 仍是 277，不许写“白块已修复”；恢复 REV22 后面板重组与 FLEX 融合都在机上，探针版与插件共存一版，测完不用回退。

### 真机取证脚本（给 Arue 的步骤，Minis 写进结果文件 §6，不许只写“请测试”）

**第一段：装探针版 + FLEX 现场查 B1–B3（都在探针版上做，一版走完）。**

FLEX 操作步骤一律用 Arue 屏幕上的中文词写（菜单 / 视图 / 点选 / 移动 / 关闭），英文术语第一次出现时括号备注中文；Select = 点选（点屏幕上的东西选中它看类名）。

1. 先装探针版（从当前 REV22 覆盖安装；装前父侧备份当前三件套）。进身边页，点增强球里的调试开关，打开 FLEX（点选 = 点屏幕上的东西选中它看类名）。点工具栏「视图」，打开视图层级树，找到 `BD nearbyScrollView`。
2. 点选 `BD nearbyScrollView`，看对象详情：记下 `delegate` 的类名、持有它的父 VC 类名（B1）。在层级树里看第二页容器（`UIView @440,0`）是由哪个方法创建并加入的、建页调用栈（B2）。核对 `BD nearbyScrollView.delegate` 的类是不是 `BDDiscoveryViewController`（B3：它既是同城表数据源，又是分页 delegate 吗？是 / 否写死）。
3. 发回：B1–B3 结论 + FLEX 对象详情截图 + 层级树截图。

**第二段：代码探针取证（装探针版之后，启动起完整日志）。**

1. **先导出日志再操作**：BHOverlay 日志必须从启动那一刻开始导，首行必须是启动头（`probe log boot build=074R21P2-20261210 base=a7102a2`），不要只导尾巴——旧的 12 秒尾巴日志与 P-1 轮的 27 秒尾巴日志就是反面教材（安装行、启动行全在窗外）。
2. 进身边页 4 次（每次进入后等 3 秒、离开后停 3 秒以上再进；第 4 次把第 3 次的汇总行冲出来）：4 次进入里至少做 5 次下拉刷新（刷新次数自己数，录屏或口头报数——P-1 轮 0 次刷新的教训）。
3. 取证（每份 dump 都要配同一时刻的截图，截图要拍到白区 + 距离/在线切换器位置）：
   - 身边页 dump ×3（每次进入各 1 份；用副球「取证」单点导出，不要用主球三击）；
   - 我的页 dump ×2（间隔 5 秒；蓝卡 hidden 状态两次都要记）；
   - 聊天列表 dump ×2；
   - 身边页截图 ×2（白区 + 切换器位置各 1 张以上，状态栏时间可见）。
4. 导出完整日志（从启动到最后一次 dump，全窗，首行 = 启动头，不要截断），连同 dump + 截图一起上传。日志首行不是启动头、只有尾巴、dump 不足数，验收一律写「未证实」，不补测不判。

**第三段：聊天卡片闪取证（C1–C3，与第二段同一次启动里做）。**

1. 杀进程重进（冷启动），立刻进聊天列表页：启动后 1 秒内连续抓 2–3 份聊天页 dump（或录屏），看 header 是否有一份是 hidden=0（C2）。
2. 闪的瞬间截图一张（C3）：卡片文案 / 颜色，与 dump 里的双卡结构（左 @15,12、右 @223,12）对上。
3. C1 的日志就是第二段那份启动起完整日志——看首帧呈现与 M-5 / M-4 首次命中谁先谁后；M-5 首次命中晚于首帧 = 候选 A 证实。
4. 测完**重装 REV22 恢复**（探针版只用于采数据；回滚仍是 REV22，再往下 REV17）。

## §7 止损

- 本轮是探针一次性补齐的第 1 轮；真机仍不通过就停手报父侧，不许自开第 2 轮。
- 探针版与白块修法、同城修法、聊天卡片闪修法是四条独立线：本轮只验收探针与日志，不许顺手合入任何修法；发现其他线的问题只记录进结果文件，不动手。
- 探针的去除只做一次，等功能全做好完善之后再统一删；本轮不删探针，不许以“探针已采完”为由顺手删探针代码。
