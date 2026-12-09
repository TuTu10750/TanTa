# 任务 074 REV21-P1 · 只跑 P-1 探针：TopFix 的 heightForRow 到底问不问 +cellHeight

- task_id: 074 REV21-P1 · build tag `074R21P1-20261209`
- 基线：Ai-TuTu 提交 `c3851e289eb9ba4b4f2ae74f469917caaf9b87ad`（074 REV20 代码提交，父提交 `326a2ea46a7fa53e57f28820f9f886c886150efe`；起草前已用 GitHub API 核对父子关系与提交信息——提交信息 `bluedhush: 074R20 修 F-1 …`、提交时间 2026-12-08T16:46:36Z 与 REV20 验收记录一致，基线选对）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev21-probe.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/`（探针版，见 §0.4）
- **本轮只写探针，不写修法。** P-1 跑完、判定写死之后，下一轮才写 REV21 修法任务书。**不许在本轮顺手把 `+cellHeight` 归零修法做了**——做一条即验收不过。

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮的原工程对照已做完，就是深挖报告（见 §0.2），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄 Enhancer M-2~M-6 替换逻辑导致栈溢出闪退的教训仍有效）。**同时按 Arue 2026-12-09 变通规矩：原版能做到、布局也完美的方法就拿过来用，不要认死理非要自己创造**——两条规矩并行：能用的原版手法拿过来，但必须按我们的运行时补丁机制重写，不直接照抄原版实现。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号一律以 grep 实测为准，禁止凭记忆写行号。本任务书 §0.5 的 076 表行号是起草分身对表文件逐项 grep 实测的（表文件 SHA 见 §0.5）；凡写了行号的，都是实测过的；凡没写行号的，执行时先 grep 再动手。**探针安装点的行号本任务书不预写**——REV20 源码行号见 REV20 验收记录（`BHRemoveSweep.m` 1316 行、`BHOverlay.m` 2431 行），执行时以 `c3851e2` 源码 grep 为准。
- 提交口径：`c3851e2` 本身含 `.theos/*` 构建产物，不是纯“代码”提交；结果文件写清三句话：代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA。树 SHA 的断言要么写清计算口径，要么删掉。
- 同一修法最多两轮：**本轮是探针，不是修法，不占修法轮次**；P-1b / P-2 试探 / P-3 换数组都是下一轮的事（见 §5）。

### 0.1 REV20 真机结论（本轮的全部问题输入）

REV20 真机测试分析（`rev20-test-analysis.md`，364 行，SHA `e6d20ba1e330bde32f3be792c42434afe0dae06128ba438b4356fa64327b38e4`；Arue 2026-12-09 09:27 原话「没有闪退，但白块还在」）：

- **不崩是真的**（6 份 dump + 截图 + 12 秒日志 + 口头，四路 0 闪退痕迹），但「连续刷新 5 次」数不出来——日志 `refresh` / `pull` 0 行，只能证明至少 2 次身边页重建。
- **白块还在，header 稳在 277pt，三份身边页 dump 全是 277，无振荡**：277 = 109（偏移）+ 101（卡片行占位，藏了但空间还在）+ 67（空行）。导航栏底 ~103pt，首行头像顶 287pt，导航栏下白 174pt，其中 101pt 是卡片行占位、73pt 是 176 目标本身也会留下的可见白（176−103）。
- **277 不是写回失败，是当前内容状态的正确值**：呼唤行已从数据层拿掉（call=0），卡片行没拿掉（card=1）；三态机 13 次全是 `card=1 call=0 -> safe(277)`；宿主自己调 `synchronizeTopHeaderWithHeight:` 传的也是 277.0；`header fixed` 13 次全是 277→277 no-change，persist/rewrite 0 次。
- **反常（U-2，本轮必答）**：嵌套表 contentSize 只有 67（59 次 fallback 里 56 次是 67.0、3 次是 77.0），header 却是 277——两者差正好 101。宿主算 header 的那个 101 不是从嵌套表 contentSize 里来的。`sumH` 量测还是死的（59 次 fallback 全是 `sumH=0.0`，346 次 `heightRow probe` 全是 `ret=-1.0`），探针不许依赖 sumH。
- **新嫌疑（U-6，本轮必答）**：距离/在线两 tab 切换器 `BDTabSwitchView` 在三份身边页 dump 里全是 hidden=0，却在截图白区里完全看不见（y=96–266pt 像素扫描全空）。最可能的解释是嵌套表 y=0 把它顶到了导航栏底下（约 13pt 处）。**这只是推断，不是实证**——dump 不记它的屏幕坐标。
- **证据缺口（本轮必须补）**：日志只有 12 秒（09:26:31–09:26:43），安装行、F-1 的 `nearby #5 constraint` 行、P0-2 安装探针行全在窗外；我的页 dump 只有 1 份（092606，蓝卡 hidden=1），P0-3 要 ×2 还欠 1 份；开关恢复、面板、爱心、服务消息/小蓝情报局谓词全是 0 行未测。
- **Verdict**：REV20 不禁装（没引入新闪退），但也不算修好白块；回滚目标仍是 REV17；禁装名单不变（REV19/18/16/14/12/10/9）。

### 0.2 原版去卡片手法深挖结论（本轮探针的全部依据）

深挖报告（`rev20-original-removal-deep-dive.md`，632 行，70,503 B，SHA `242768e84ff3a957641d0c4a33a8534765f44297d0fa1c6ddc4329e0c7abb8a`；Enhancer 身边页簇 29 个替换逐条反汇编 24 个，orig slot 与 `enh-hooks.json` 26/26 对过，开关 key 全部从 `__CFString` 实读，076 表行号 + 编码逐条 grep，原版日志 23,901 行全扫）：

1. **原版去三卡片只有一句话：行高归零 + cell 藏起来，数据层一行都没动过卡片行。** 四个 cell 类的 `+cellHeight`（类方法，`d16@0:8`）全是同一个 23 条指令开关门控模板——开关开返 `0.0`，关尾调原 IMP。卡片行对应 `BDSceneMatchingTableViewCell +cellHeight`，开关 key 是本轮新解出的 **`HeIsNoSceneMatchEnabled`**（`0x156be0` 实读）。配对 `awakeFromNib` / `initWithStyle:` 先调原实现、再 `setHidden:YES` + `setFrame:CGRectZero`。header 是宿主自己算小的——Enhancer 身边页 29 个替换里没有任何约束改写、frame 改写、`p_topHeight` / `synchronizeTopHeaderWithHeight:` 替换（这两个 Hush 只有 NULL 登记）。
2. **卡片行的数据源是 TopFix 自己身上的 `nearbySceneMatchingModelArray`**，由它自己的嵌套表 delegate 产出，不走外层 `listDataSources` / `BD>DataAdapter`。`setNearbySceneMatchingModelArray:` / `nearbySceneMatchingModelArray` 在 Hush、Enhancer、fkj 三处资料里全是 0 命中；`BD>TopFixView tableView:numberOfRowsInSection:` 在 Enhancer 里没有替换，在 Hush 里只有 NULL 登记。
3. **外层用户列表广告行，原版才是真从数据层删的**（三层：DataAdapter 截数组、Manager 过滤 `BD>InsertFloor` + `is_ads != 0`、Controller 滤 `NearAdsModel`；另有外层表两阶段机制 cellForRow 记 indexPath → heightForRow 返 0.0 + 换空白 cell）。**注意：两阶段机制管的是外层表，不是卡片行；卡片行不在那条管线上，不许搬。**
4. **能拿来用的（下一轮 REV21 修法主路，不是本轮）**：`+cellHeight` 开关门控归零（7.50.3 方法存在，编码 `d16@0:8` 对得上，纯函数、不调 `cellForRow`、不碰 `visibleCells`，无 REV10 自递归风险），配对 `awakeFromNib` / `initWithStyle:` 藏 + 框归零，新开关 key `BHSwitch_no_scene_match` 默认开。**预期 header：277 − 101 = 176**（算术值；109 保留与否要重钉）。
5. **最大的一颗待验证（P-1，本轮唯一主任务）**：`+cellHeight → 0.0` 能不能让 header 从 277 走到 176，取决于 7.50.3 的 `BD>TopFixView tableView:heightForRowAtIndexPath:` 是不是真的去问 `+cellHeight`。如果宿主算 header 的那条路不经过 `+cellHeight`，只归零 `+cellHeight` 可能动不了 header。
6. **三种结局（深挖 §7.3，P-1 没跑之前不要只押 176）**：E-176（预期：header → 176，嵌套 contentSize 67 不变，宿主传 176.0）；E-277（未动：header 仍是 277，宿主仍传 277.0）；E-67（过头：header → 67，首行顶进导航栏，先查被吞、不要庆祝）。三种结局都要有日志 + dump + 截图三件套才算数，缺一件写「未证实」。
7. **本轮纠正的两个旧说法（深挖 §9.3，不许再犯）**：①「原版登记数据层钩子：TopFix 的 numberOfRows / cellForRow / heightForRow / p_topHeight……」——那是 Hush 的 NULL 登记（只有位点、没有行为），不是 Enhancer 的替换；Enhancer 真正动手的是 A 层 `+cellHeight` 与 B 层 `awakeFromNib` / `initWithStyle:`，TopFix 的三个表方法 Enhancer 一个都没碰。**Hush 登记 ≠ Enhancer 动手。** ②「frame 改写是原版没有的新发明」——维持并收窄：身边页 frame 改写零先例（唯一的 `setFrame:` 是 cell 自身归零）；但 fkj Hook 5 交友页 Banner 有 `constant=0` 的约束写操作——那是交友页，不是身边页。以后说「原版没改过约束」要加定语「身边页 header」。
8. **原版没处理过 y=109 / contentOffset / 首行被吞**——5.19.4 没有这些概念；原版日志里 `SceneMatching` / `TopFix` / `header` / `contentSize` 全是 0 命中。切换器被挡的嫌疑是我们自己的 y=0 修法（REV20 §7.4 推断），不是原版的问题。

### 0.3 GitHub（无新增信息，写明结论来源）

沿用 rev9-deep-dive-2 §3 H 轴结论（本轮未重复跑 GitHub 搜索——H 轴结论已覆盖卡片行问题）：公开 GitHub 上 Blued 专属插件只有 5 仓 + 1 份 Android 反编译源码 + GKD 规则；iOS 只有 2 个（HotWordland 与老师 fkj 本人），没有一个做 iOS 去广告；`BD>DataAdapter` / `BD>InsertFloor` 全网只在 fkj 出现。**GitHub 对卡片行问题没有新增信息，本轮结论全部来自原工程资料本身。** 不许硬编一个“GitHub 某项目就是这么探的”对照。

### 0.4 回滚与升级基线

**当前设备应为 REV20**（条件交付，0 致命 0 中危 2 低危；三件套 deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`，见 REV20 验收记录 §5）。**探针版从 REV20 升级安装，只用于采数据，不含任何修法；测完立即重装 REV20 三件套恢复**（REV20 三件套在 `~/workspace/your_files/` 有存档）。**探针版若闪退，立即回滚 REV20；REV20 若也有问题，再回滚 REV17。REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装。**

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 深挖报告 `rev20-original-removal-deep-dive.md`（632 行，70,503 B，SHA `242768e8…`） | §0 结论先行、§2.1 A 层 +cellHeight、§2.2 B 层藏、§3 卡片行数据源、§4 header 宿主自算、§6 能用/不能用判定表、§7.1–§7.3 主路与三种结局、§8 探针 P-1/P-1b/P-2/P-3/P-4、§9 未解项 U-1～U-11 | A（反汇编实测 + 表 grep + 日志全扫） | **本轮 §0 的核心证据锚点**；§1 全部探针的依据；§3 判定标准 |
| 2 | REV20 真机测试分析 `rev20-test-analysis.md`（364 行，SHA `e6d20ba1…`） | §2 白块五档（277 档）、§3 截图量测、§4 日志（12 秒窗）、§5 验收对照、§6 根因、§7 原版日志高度对照、§8 下一步要什么证据 | A（dump/log/截图实测） | §0.1 的问题输入；§3.3 三种结局的证据清单；§4 真机取证脚本 |
| 3 | REV20 验收记录 `rev20-verification-summary.md`（147 行，21,509 B，SHA `5b5cda75…`） | 条件交付、F-1 已修（8 对 8）、M-1 全路径覆盖、L-1/L-3 低危、§2 三件套 SHA、§4 真机验收清单 | A（代码 + 二进制核对） | §0.4 回滚基线；§1.3 的复用项（r18 同步钩子、contentSize 量测链）；§2 铁律继承 |
| 4 | REV20 任务书 `task-074-datasource-remove-ads-rev20-taskbook.md`（193 行，37,246 B，SHA `8e380d3a…`，tag `074R20-20261209`） | §0 规矩与铁律、§2 新增铁律 ⑭–⑱、§3 验收、§4 交付 | A（起草实测） | 本任务书的格式参考；§2 铁律继承 |
| 5 | 076 类表 `tables/objc_meta-7.50.3.txt`（295,967 行，15,486,647 B，SHA `85a518768df1718326f9bf9545ade6c7f8ed970dbfd6902d0a5f6247d58fa1fd`） | 见下方基线清单 | A（dump 实测 + 本轮起草复核） | **写 replacement / 探针前先查表**，再用运行时探测复核（表未展开分类，分类方法以运行时为准） |
| 6 | REV19 基线分析 `rev19-baseline-analysis.md`（215 行，23,836 B） | 原生 header 423.5 = 109 + 101 + 146.5 + 67；#5 const=423.5 active=1；导航栏底 ~103；首行头像顶 ~423.5+10；`p_topHeight` 返回 247.5 是 TopFix 高 | A（插件全关基线实测） | §3 五档判定（423.5 / 322.5 / 277 / 176 / 67） |

基线清单（起草分身对 076 表逐项 grep 实测，行号与编码以此为准；**类名拼写以表原文为准**——表里 TopFix / SceneMatching 相关类写作 `BD` + `Nearby…`，执行时从表行复制原文，不要凭记忆拼写；安装前用 `NSClassFromString` 解析并记日志，解析失败记失败的拼写并停下，不许猜另一个拼写硬装；解析不到时可用 `objc_getClassList` 按后缀 `NearbyTopFixView` / `NearbySceneMatchingTableViewCell` 扫描并记日志）：

| 探针 | 类 | 方法 | 076 表行号 | 类型编码（表原文） |
|---|---|---|---|---|
| P-1a | `BDNearbySceneMatchingTableViewCell`（元类方法，L17937 CLASS 行） | `+cellHeight` | L17938 | `d16@0:8` |
| P-1b | `BDNearbyTopFixView`（L23087 CLASS 行） | `tableView:heightForRowAtIndexPath:` | L23155 | `d32@0:8@16@24` |
| P-1c | `BDNearbyTopFixView` | `tableView:numberOfRowsInSection:` | L23151 | `q32@0:8@16q24` |
| P-1d | `BDNearbyMakeFriendsSubPageController` | `synchronizeTopHeaderWithHeight:` | L29098 | `v24@0:8d16` |
| P-1e | —（复用 REV20 sweep 读数链 + 新约束清单） | `nearby header constraint#1–#8` / contentSize / headerH | —（约束清单无表行号，以运行时为准） | — |
| P-2r | `BDNearbyTopFixView` | `p_shouldShowRecommendModule` | L23122 | `B16@0:8` |
| P-3r | `BD nearbyTopFixView` | `setNearbySceneMatchingModelArray:` | L23183 | `v24@0:8@16` |
| P-3r 辅 | `BD nearbyTopFixView` | `nearbySceneMatchingModelArray`（读方法） | L23213 | `@16@0:8` |
| 行识别辅 | `BD nearbyTopFixView` | `p_rowForData:` | L23118 | `q24@0:8@16` |
| U-2 候选 | `BD nearbyTopFixView` | `p_totalHeight` / `switchTopHeight` / `p_footerHeight` / `p_topHeight` | L23142 / L23203 / L23141 / L23143 | `d16@0:8`（四者皆同） |

注：另有一处同名方法 `BDNearybyMakeFriendsManager setNearbySceneMatchingModelArray:`（076 表 L7632，`v24@0:8@16`，注意类名拼写 `Nearyby` 为表原文）——那是 Manager 类上的同名 setter，**不是** TopFix 身上的卡片行数据源方法；P-3r 只探 TopFix L23183 那一处，不许探错类。`BD>SelectedUsersController synchronizeTopHeaderWithHeight:`（L47766）也不是本轮目标，只探 L29098 的 Controller。

## §1 任务（只做探针，7 条，缺一不可）

**总原则：只记录，不改值。** 每个探针替换的语义都是：先调原实现（保存的 orig IMP，不调方法名），取到原返回值后记一行日志，再把原返回值原样返回（void 方法调完原实现再记日志）。**开关全关状态也跑**——探针不读任何开关（本轮不新建 `BHSwitch_no_scene_match`，不许读一个不存在的开关），开关状态不影响探针记录。

### 1.1 P-1a（主探针）：`+cellHeight` 只记录不改值

1. 装在 `BD nearbySceneMatchingTableViewCell` 的**元类**上（类方法，`+cellHeight`，076 L17938，`d16@0:8`）。装前核编码：结构化比对（P0-2 规则：只剥顶层 ABI 偏移数字，返回类型 double、参数个数 0、无显式参数要逐项对上；未知编码拒绝安装并记日志，禁止强制转换 IMP）。
2. 每次调用记一行，格式（前缀固定，可 grep）：
   `probe cellHeight ret=%.1f caller0=%@ caller1=%@ caller2=%@`
   - `ret`：原实现返回的高度值（**不许改成 0.0**，原样记录）。
   - `caller0/1/2`：`[NSThread callStackSymbols]` 的第 1、2、3 帧（跳过探针自身第 0 帧），原样记字符串；不许再往深取（3 帧够判定调用者），不许调任何会建 cell 的方法去“确认”调用者。
   - 另记一行判定：`probe cellHeight callerMatch=%d`（`caller0/1/2` 任一帧含子串 `tableView:heightForRowAtIndexPath:` 且含 `TopFixView` 即为 1，否则为 0；判定规则写死在代码里，结果文件里只数 1/0，不许事后改口径）。
3. 每进一次身边页、退出时记一行汇总：`probe cellHeight summary entry=%d calls=%d matchTopFix=%d ret101=%d retOther=%d`（`ret101` = ret == 101.0 的次数；`retOther` = 其余次数）。汇总行是判定 P-1 的主证据，缺汇总行即验收不过。
4. 安装确认行（只在安装时记一次）：`probe cellHeight installed=1 enc=d16@0:8`；编码不匹配则记 `probe cellHeight installed=0 reason=<expected=%@ actual=%@>` 并拒绝安装。

### 1.2 P-1b（主探针）：TopFix `heightForRowAtIndexPath:` 只记录不改值

1. 装在 `BD nearbyTopFixView` 上（实例方法，076 L23155，`d32@0:8@16@24`）。装前核编码（同 P-1a 的结构化比对规则）。
2. 每次调用记一行，格式：
   `probe heightForRow sec=%ld row=%ld ret=%.1f modelCount=%ld`
   - `sec` / `row`：方法自带 `indexPath` 参数的 section / row（**行识别只用这个 indexPath，不许调 `cellForRowAtIndexPath:`，不许调 `visibleCells`，不许猜 row=2**——REV20 dump 里卡片行是 row 2，但不同数据状态下行号会变，行号与卡片行的对应关系事后用 dump 行网格 + modelCount 三角定位，见 §3.2）。
   - `ret`：原实现返回的行高（原样记录，不许改）。
   - `modelCount`：`self.nearbySceneMatchingModelArray.count`（读方法 076 L23213，`@16@0:8`；先判 `respondsToSelector`，数组为 nil 记 -1；**只读计数，不读元素、不改数组**）。
3. 每进一次身边页、退出时记一行汇总：`probe heightForRow summary entry=%d calls=%d ret101rows=%@ retOtherRows=%@`（`ret101rows` = ret == 101.0 的行号列表，如 `2` 或 `2,5`；`retOtherRows` = 其余行号与 ret 值的列表，如 `0:0.0,1:0.0,3:67.0`——格式写死，缺汇总行即验收不过）。
4. 安装确认行（一次）：`probe heightForRow installed=1 enc=d32@0:8@16@24`；不匹配记 `installed=0 reason=…` 并拒绝安装。

### 1.3 P-1c（辅探针）：TopFix `numberOfRowsInSection:` 只记录不改值

1. 装在 `BD nearbyTopFixView` 上（实例方法，076 L23151，`q32@0:8@16q24`）。装前核编码（同上）。
2. 每次调用记一行：`probe numberOfRows sec=%ld ret=%ld`（`ret` 为原实现返回的行数，原样记录）。
3. 汇总行（每进一次身边页、退出时）：`probe numberOfRows summary entry=%d sec0=%ld sec1=%ld`（只记 section 0 / 1 的最后一次返回值；其余 section 有调用也逐行记在 §1.3.2 的行里，汇总行不展开）。
4. 安装确认行（一次）：`probe numberOfRows installed=1 enc=q32@0:8@16q24`；不匹配拒绝安装并记原因。

### 1.4 P-1d（复用项）：`synchronizeTopHeaderWithHeight:` 透传探针——不新增替换

1. **不许再装一套钩子。** REV20 的 `r18_syncTopHeaderWithHeight` 替换已在（`BHRemoveDelegatePatch.m`，安装表见 REV20 验收记录 §1.9；同一方法只装一套钩子，违反即不可交付）。本轮只做两件事：① 确认安装时那行 `probe syncTopHeader: encoding normalized and matched` 在**全窗日志**里出现（REV20 验收 §4 的判定行）；② 确认每次调用那行 `nearby syncTopHeader h=%.1f` 在日志里出现（REV20 真机 6 行，宿主传 277.0）。
2. 结果文件里数三项：安装行出现次数（应为 1）、调用行总次数、h 值的直方图（277.0 几次、其他值几次、各是多少）。安装行 0 次或调用行 0 次，写「本轮未见」，不写「没装」。
3. 若 REV20 的 r18 替换在 `c3851e2` 里缺失（grep 不到），记 `probe syncTopHeader missing=1` 并停下——不许在本轮顺手补装一个替换（那是修法，不是探针）。

### 1.5 P-1e（读数链）：contentSize + headerH + 约束清单 + 切换器 frame——只读

1. **contentSize / headerH 复用 REV20 量测链**，不新增测量方法：sweep 每次判定时已记 `headerH` 与 contentSize（REV20 真机 39 次 `headerH=277.0`、59 次 `nearby ch fallback` 里 contentSize 67.0 ×56、77.0 ×3）。本轮要求：每次判定另记一行 `probe contentSize h=%.1f headerH=%.1f`（与判定行同一 sweep 周期内，数值一一对应，事后可逐行对账）。
2. **约束清单（新代码，只读）**：每次进入身边页时（进入事件触发一次，不是每次 sweep），把 `BD nearbyHeaderView` 的全部约束逐条记下来，格式每条一行：
   `probe constraint idx=%d cls=%@ first=%@ attr=%ld second=%@ attr=%ld const=%.1f active=%d`
   - 字段含义与 REV19 F-1 修好的那行日志一致（`%@` 皆 `NSString *` 或 `@"nil"`，`%ld` 皆 long，`%.1f` 为 constant，`%d` 为 active——**占位符与实参逐项对齐，8 对 8 的铁律（新铁律 ⑭）同样适用；写错一处即不可交付**）。
   - 约束来源只许用 `header.constraints`（读属性，不建对象）；条数不限，`idx` 从 0 起按数组顺序编号；`#5` 是其中高度约束的那一条（firstItem 是 header 本身、attr 是 `NSLayoutAttributeHeight`），结果文件里指明 `#5` 是 `idx=N`。
   - 约束清单的入口：新函数 `BHProbeP1 dumpNearbyHeaderConstraints`（只读），由 `BHSweepFixNearbyHeader` 在每次身边页进入时调一次——**只许加这一行调用点**，不许改 sweep 的任何判定、目标值、写回逻辑。调用点行号执行时 grep 实测，写进结果文件。
3. **切换器 frame（同一次约束清单调用里顺带记，只读）**：用 REV20 sweep 同款只读视图层级遍历（**不许调 `visibleCells`**）找到 `BDTabSwitchView`，记一行：
   `probe tabSwitch found=%d frame={{%.1f, %.1f}, {%.1f, %.1f}} hidden=%d parentChain=%@`
   - `frame` 是切换器自身的 frame；`parentChain` 是从 header 到切换器的父链类名（用 `>` 连接，如 `BD nearbyHeaderView>BD nearbyTopFixView>…`），供事后算屏幕 y（切换器 frame 原点 y + 父链各原点 y 之和）。
   - 找不到记 `found=0 frame={{0,0},{0,0}} hidden=-1 parentChain=nil`——**找不到就写找不到，不许编一个 y**；父链算不出屏幕 y 时记 `switcherY=unknown`，不许猜 13pt。
4. 安装确认行（一次）：`probe constraint installed=1`（函数存在且被调用点调到）；若进入身边页 3 次、约束清单 0 行，记 `probe constraint missing=1` 并写明调用点是否真的被执行到。

### 1.6 P-2r（附带只读）：`p_shouldShowRecommendModule` 只记返回值

1. 装在 `BD nearbyTopFixView` 上（实例方法，076 L23122，`B16@0:8`）。装前核编码（结构化比对；BOOL 返回、无显式参数）。
2. 每次调用记一行：`probe recommendModule ret=%d`（原实现返回值，原样记录，**不许试返回 NO**——试返回 NO 是下一轮 P-2 试探的内容，本轮只读）。
3. 汇总行（每进一次身边页、退出时）：`probe recommendModule summary entry=%d calls=%d ret1=%d ret0=%d`。
4. 安装确认行（一次）：`probe recommendModule installed=1 enc=B16@0:8`；不匹配拒绝安装并记原因。
5. **原版零先例，写明出处**：`p_shouldShowRecommendModule` 在 Hush、Enhancer、fkj 三处原版资料里全是 0 命中（深挖 §6 #15）——它是**我们自己的新探针，不是「拿来用」的原版手法**。名字像管「推荐模块」而不像管卡片行，不要望文生义，探针结果说了算。

### 1.7 P-3r（附带只读）：`setNearbySceneMatchingModelArray:` 只记不换

1. 装在 `BD nearbyTopFixView` 上（实例方法，076 L23183，`v24@0:8@16`）。装前核编码（结构化比对；void 返回、一个对象参数）。
2. 每次调用记一行：`probe sceneMatchArray inCount=%ld storedCount=%ld`（`inCount` = 传入数组的 count，传入 nil 记 -1，传入非数组对象记 -2；先调原实现，再读 `nearbySceneMatchingModelArray.count` 记 `storedCount`，读不到记 -1）。**不许把传入数组换成空数组**——换成 `@[]` 是下一轮 P-3 试探的内容，本轮只读；传入 nil 也不要拦截，照原样传给原实现。
3. 汇总行（每进一次身边页、退出时）：`probe sceneMatchArray summary entry=%d calls=%d`。
4. 安装确认行（一次）：`probe sceneMatchArray installed=1 enc=v24@0:8@16`；不匹配拒绝安装并记原因。
5. 注意：Manager 类上同名 setter（076 L7632，`BDNearybyMakeFriendsManager setNearbySceneMatchingModelArray:`）**不是**本轮目标，不许探错类；探针安装前先核对类名（TopFix L23183），类名对不上就停下。

### 1.8 探针代码组织（新文件隔离，REV20 逻辑一字不动）

1. 新建 `BHProbeP1.h` / `BHProbeP1.m`（探针专用文件；P-1a/P-1b/P-1c/P-1e 约束清单/P-2r/P-3r 的替换与安装函数全放这里面），在 Tweak.xm 安装表里接线（安装函数位置执行时 grep 实测，写进结果文件）。
2. **REV20 的 sweep / 三态目标 / #5 改写 / y109 修法 / M-4 / M-3 / P-A 取样器，一字不动。** 唯一允许的既有代码改动是 §1.5.2 的那一行约束清单调用点（`BHSweepFixNearbyHeader` 内，加一行只读调用，不改任何判定与写回）。其余任何对既有文件的改动（哪怕一行注释）都要在结果文件里逐项列出并说明理由；无理由的改动即验收不过。
3. 新 `BHLog` 调用全部要过格式检查：`BHLog` 已带 `NS_FORMAT_FUNCTION`（REV20 F-1 修法，`BHOverlay.m:71` 定义、`BHRemoveSweep.m:20` 声明），编译器会拦错位调用；结果文件里逐项列出本轮新增的每一处 `BHLog` 调用的占位符/实参对照表（7 条探针 + 汇总行 + 安装行，缺一处即不可交付）。

## §2 铁律（REV19/REV20 铁律继承 + 本轮探针新增 4 条）

继承（REV20 任务书 §2 逐条仍有效，执行时先读一遍再动手）：
- 同一方法只装一套钩子；两个方法不许共用同一 replacement / 同一 flag；`BHStoreOrig` 已存在不覆盖 + NULL 不占槽；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮（本轮是探针，不占轮次）；**写 replacement / 探针前先查 076 类表**（存在性、所属类、实例/类方法性质、类型编码原文先查表，贴表行号，再用真机运行时探测复核；表未展开分类，分类方法以运行时为准）。
- **新 replacement / 探针写之前先核类型编码**：用 `method_getTypeEncoding` 核对原方法返回类型与参数类型，替换签名必须与之一致；类型对不上就不装并记日志；编码比较必须比真实 ABI 类型结构，不许全局删数字（P0-2 规则 A–E；二次核 `method_getNumberOfArguments` / `method_copyReturnType` / `method_copyArgumentType`）。
- **继承来的方法不许钩**：安装前查 `definesSelf`，继承来的方法只探不钩。
- 新 key 必须先有 `#define` 再引用；开关关必须调 orig 恢复；`@try/@finally` 必须成对，置标志的函数必须清标志；推送源码树必须从干净检出可编译，二进制字符串必须与源码一致。
- M-3 的 `reloadData` 是唯一例外，其余任何地方不许写 reloadData；不许返 CGSizeZero；height/cell/willDisplay/size/number 回调里不许调 `cellForRowAtIndexPath:`；不存在的方法不许补实现。
- 不许藏所有 BDPagView；不许在身份确认前扩大隐藏范围；不许动 072 与面板结构；不许碰 LiveContainer。
- **两条藏匿路径必须用同一个开关 key**；**防抖必须覆盖全部关闭入口**；**y=109 不许只改 frame 就声称修好**；**白块验收以 dump 为准**；**崩溃验收第一关不过不许往下做**；**目标值算坏时用 contentSize 兜底**（升级版：contentSize/sumH/fallback 一律不许再推导目标高度，目标只认内容状态对应的三态值）；**header 高度修法先定位再选**；**写回后 +5s 的 header 高必须仍是目标值**；**Sweep 不得在 UIKit 的 cell 构建或更新调用栈中执行**（didAddSubview 只标 dirty + 合并调度异步 sweep；删 sweep 调用链里一切 `-visibleCells`；独立 sweepRunning 守卫；Sweep 内禁调会触发同步 cell 创建的 API；只读视图层级遍历定位嵌套表，认不出就安全跳过；幂等；defer once 不许变无限重试）；**Header 高度必须有唯一、可验证的权威来源**；**类型编码检查必须比较真实 ABI 类型结构**。
- **新铁律 ⑭：BHLog 格式串实参错位按致命计**（REV20 新增；本轮新增的每一处 `BHLog` 调用都要在结果文件里列占位符/实参对照表）。
- **新铁律 ⑮：计数必须当天重算，不许沿用旧算式。**
- **新铁律 ⑯：结果文件必须写 TanTa 推送提交。**
- **新铁律 ⑰：所有进 sweepNow 的路径必须查 cell 构建期守卫。**
- **新铁律 ⑱：嵌套表必须唯一识别。**

本轮探针新增（4 条，违反即不可交付）：
- **新铁律 ⑲：探针只记录，不改值。** 每个探针替换必须先调原实现、原样返回原返回值（void 方法调完原实现再记日志）；`+cellHeight` 不许返回 0.0、`heightForRow` 不许返回 0.0、`p_shouldShowRecommendModule` 不许返回 NO、`setNearbySceneMatchingModelArray:` 不许换空数组、`#5` 不许改 constant、嵌套表 y 不许动、开关不许新建不许读写。**探针版 header 必须仍是 277**（与 REV20 一致）；若探针版 header 变成 176 / 67 / 其他值，说明探针改了行为——立即停下，先查哪条探针改了行为，不许庆祝“白块没了”。
- **新铁律 ⑳：heightForRow 探针体内禁止调 `cellForRowAtIndexPath:` / `visibleCells` / 任何建 cell 的方法。** 这是 REV10（`heightForRow` 调 `cellForRow` → 无限递归栈溢出，`Blued-2026-12-08-134059.ips`）与 REV18（`visibleCells` 在建 cell 栈里重入建 cell → SIGABRT，`Blued-2026-12-08-225432.ips`）两条闪退根因的红线。行识别只许用方法自带的 `indexPath` 参数 + `nearbySceneMatchingModelArray.count`（只读计数），不许用 `p_rowForData:` 以外的方法猜行号；行号与卡片行的对应关系事后用 dump 行网格三角定位，**不要猜 row=2**。
- **新铁律 ㉑：调用栈只读前三帧，不许为“确认调用者”调任何 UIKit 方法。** 调用者判定只许用 `[NSThread callStackSymbols]` 返回的字符串做子串匹配（`tableView:heightForRowAtIndexPath:` + `TopFixView`）；栈里没有就记 `callerMatch=0`，不许补调其他方法去追调用者。
- **新铁律 ㉒：P-1b / P-2 试探 / P-3 换数组不在本轮。** P-1 不通过时的 fallback（直接钩 TopFix `heightForRow` 返 0.0）、P-2 试返回 NO、P-3 传空数组，全部留给下一轮；本轮结果文件只写“下一步建议”，不许在本轮代码里出现这些替换的影子（连注释掉的代码也不许留）。

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **探针 7 条全在**：P-1a / P-1b / P-1c / P-1d（复用 r18，无新增替换）/ P-1e / P-2r / P-3r 各自的安装函数、替换函数、安装确认行、汇总行全部存在（grep 证实，逐项列出行号）。
- **只读性**：每个探针替换体内先调 orig、原样返回原返回值（逐项读代码核对，写进结果文件）；`+cellHeight` 替换体内无 `return 0.0`、`heightForRow` 替换体内无 `return 0.0`、`p_shouldShowRecommendModule` 替换体内无 `return NO`、`setNearbySceneMatchingModelArray:` 替换体内无 `@[]` / `nil` 替换传入参数；`BHSwitch_no_scene_match` 全仓 0 命中（本轮不新建开关）；`#5` 改写逻辑与 REV20 diff 为空（除 §1.5.2 的一行只读调用点外，`BHRemoveSweep.m` 其余 diff 为空）。
- **红线**：`heightForRow` 探针体内 `cellForRowAtIndexPath:` / `visibleCells` 0 命中（grep 证实，注释提及也不许有）；`BHProbeP1.m` 内 `cellForRowAtIndexPath:` 0 命中。
- **编码**：7 条探针的安装前编码核对全部在代码里（结构化比对 + 运行时二次核），不匹配拒绝安装并记日志（代码里有拒绝分支，grep 证实）。
- **BHLog**：本轮新增的每一处 `BHLog` 调用占位符数 == 实参数（逐项列出对照表，含 §1.5.2 的约束清单行——8 对 8）；编译 0 warning（`NS_FORMAT_FUNCTION` 已启用）。
- **安装唯一性**：每个方法只装一套钩子（`synchronizeTopHeaderWithHeight:` 只有 REV20 的 r18 一套，grep 证实无第二套）；`+cellHeight` 装在元类上（`class_getClassMethod` / `object_getClass`，代码里写明）。

### 3.2 第一关（真机，崩溃门控；不过不许往下做）

启动 10 秒不崩 + 进聊天列表 3 次不崩 + **身边页连续刷新 5 次不崩**（REV20 同款最低门槛；刷新次数以 §4 的取证脚本计数为准，不许只写口头「没闪退」）。第一关不过，后面的项都不用再算「通过」。探针版 header 必须仍是 277（新铁律 ⑲）；变成其他值即探针污染，停下查原因。

### 3.3 P-1 判定（写死，三种结果只取其一）

| 判定 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **P-1 通过（主路成立）** | ① 3 次身边页进入里，`+cellHeight` 每次进入至少被调 1 次；② 至少 1 次 `callerMatch=1`（栈里有 TopFix `heightForRow`）；③ 该次对应的 `heightForRow` 调用里，卡片行（行号由 §3.2 下款三角定位确定）`ret == 101.0`；④ `+cellHeight` 的 `ret` 与该行 `ret` 一致（同为 101.0） | TopFix 的 `heightForRow` 问 `+cellHeight`，宿主跟着算小；下一轮 REV21 修法主路（`+cellHeight` 归零 + 藏配对）成立，预期 E-176 | 下一轮写 REV21 修法任务书（主路 §7.1），探针结论原样引用 |
| **P-1 不通过（主路不成立）** | ① 3 次进入里 `+cellHeight` 0 次被调；**或** ② 有调用但 `callerMatch=1` 0 次；**或** ③ `heightForRow` 返回 101.0 的行，其调用栈里没有 `+cellHeight`（`callerMatch=0` 且 `heightForRow` 仍返 101.0） | 宿主算 header 的 101 不经过 `+cellHeight`；只归零 `+cellHeight` 动不了 header | 下一轮先做 P-1b（直接钩 TopFix `heightForRow` 返 0.0，行识别用模型数组，禁调建 cell 方法）或 P-3（传空数组试探）；结果文件写清建议，不许在本轮实现 |
| **P-1 未证实** | 全窗日志缺失 / 不完整（不是从启动开始）；或 `+cellHeight` 调用存在但栈字符串读不到（`caller0/1/2` 全是空或不可解析）；或身边页 dump 不足 3 份、无法三角定位行号；或 `callerMatch` 口径与 §1.1.2 不一致 | 证据不够判 | 重跑探针（补全窗日志 + 3 份 dump），不许猜一个结论交差 |

行号三角定位（卡片行是嵌套表第几行，不许猜 row=2）：① P-1b 的 `heightForRow` 汇总行给出 `ret==101.0` 的行号集合；② 同一次进入的身边页 dump 行网格给出卡片 cell（`BD nearbySceneMatchingTableViewCell`，hidden=1，3 个 ItemView）在嵌套表里的行号；③ P-1c 的 `numberOfRows` 给出总行数；三者一致（同一行号）才算定位成功；不一致写「行映射未闭合」，并把三份证据的行号并列写进结果文件，不许挑其中一份当结论。

### 3.4 U-2 回答标准（67 与 277 差 101 的机理）

结果文件必须写明：宿主算 header 的那个 101 来自哪条路——① 若 P-1 通过：来自 `+cellHeight`（TopFix `heightForRow` 问它），写清调用链（`+cellHeight` → `heightForRow` → 嵌套 contentSize / 宿主 `synchronizeTopHeaderWithHeight:` 传值），并附日志行号；② 若 P-1 不通过：写清 101 不来自 `+cellHeight`，并列出仍待查的候选方法（`p_totalHeight` L23142 / `switchTopHeight` L23203 / `p_footerHeight` L23141 / `heightForFooterInSection:` L23157 / `heightForHeaderInSection:` L23156，按 P-4 顺序逐个只读探）；③ 若答不出：写「U-2 未解」，列出已排除的路（附日志行号）与未排除的路，不许编一个机理。

### 3.5 U-6 回答标准（切换器 BDTabSwitchView 是不是被挡住）

结果文件必须写明（三者缺一不可，缺一件写「未证实」）：① dump 里切换器的 hidden 状态与父链（P-1e 的 `probe tabSwitch` 行）；② 截图里切换器是否可见、屏幕 y 是多少（像素量测，REV20 §3 同款方法：@3x 除以 3，中心列复核）；③ 切换器屏幕 y 的计算过程（自身 frame 原点 y + 父链各原点 y 之和，或写 `switcherY=unknown` + 原因）。结论只取其一：**可见**（y = ___pt，附截图量测方法）/ **被挡住**（y 约 ___pt、在导航栏底 ~103pt 之上或之下，附 dump + 截图两路证据）/ **未证实**（写清缺哪一路证据）。

### 3.6 U-3 回答标准（109 在卡片行拿掉后还在不在——本轮只能答一半）

本轮不拿掉卡片行，所以 109 的最终答案要等下一轮；但本轮必须交出重钉的底数：约束清单（P-1e）里指明 277 状态下 109 对应哪一条约束（`idx=N`，constant 值、active 状态），或写明「109 未在约束清单里定位」（附完整清单，说明 109 可能长在 TopFix 内部布局而非 header 约束上）。**不许直接拿 REV20 的 092540（109+101+67）去套新状态的几何。**

### 3.7 P-2r / P-3r 回答标准（只读，不许下因果结论）

- P-2r：`p_shouldShowRecommendModule` 的 ret 直方图（`ret1` / `ret0` 次数，3 次进入分别列出）；只写“返回值是什么”，**不许写“它管不管卡片行”**（只读探针看不出因果关系）。
- P-3r：`setNearbySceneMatchingModelArray:` 的调用次数、每次 `inCount` / `storedCount`；若 3 次进入里 0 次调用，写「本轮未见调用」，不写「宿主不用这个方法」。
- P-1c：`numberOfRows` 各 section 行数（3 次进入分别列出）；卡片行在不在行数里，由 §3.3 的三角定位回答，不许只看总数下结论。

### 3.8 三种结局的证据清单（供下一轮修法验收用，本轮只交输入）

| 结局 | 下一轮验收要的证据（本轮探针必须把输入采齐） |
|---|---|
| E-176（预期） | P-1 通过（§3.3）+ U-2 机理已答（§3.4）+ 约束清单已定位 109（§3.6）+ 切换器可见或已定位（§3.5） |
| E-277（未动） | P-1 不通过（§3.3）+ U-2 机理已答（101 不经过 `+cellHeight`，§3.4）+ P-1b 或 P-3 的下一步建议（§5） |
| E-67（过头） | 首行头像顶 y（dump 行网格 + 截图量测）+ 切换器位置（§3.5）+ 约束清单（109 是否被丢，§3.6）；**不要庆祝，先按深挖 §5.3 查切换器与首行位置** |

### 3.9 判定

P-1 三种结果（通过 / 不通过 / 未证实）只取其一，U-2 / U-6 / U-3 各有回答，7 条探针安装确认行齐全，全窗日志完整，dump 与截图齐全，方可算探针完成。探针版 header 仍是 277（新铁律 ⑲）是前置条件——header 变了，本轮结论全部作废，先查污染。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev21-probe.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（7 条探针各自的安装、编码核对、日志行格式、调用次数统计）；文件 SHA + 行号复核表（行号一律 grep 实测，不许凭记忆）；三句话提交口径（代码提交含不含构建产物、工作树产物 deb/dylib 是哪个 SHA、TanTa 归档的干净产物是哪个 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（执行/提交/干净编译/推送四段时间自洽）；BHLog 全仓扫描表（本轮新增的每一处调用的占位符/实参数）；P-1 判定表（§3.3 三种结果只取其一，附 grep 计数）；U-2 / U-6 / U-3 回答（各按 §3.4–§3.6 的标准写）；节编号唯一且顺序正确。
- 编译：干净检出 `/root/clean21p1`（`git clone --depth 1 file:///root/base21p1`），`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error；三件套归档 TanTa `bluedhush-exchange/builds/`（探针版，覆盖 REV20——**覆盖前在结果文件里写清：这是探针版，只用于采数据，测完重装 REV20**）。
- 安装指引：从 REV20 升级装探针版；闪退回滚 REV20（再往下 REV17）；**REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 全部禁装**。安装指引里如实写：探针版不修白块，header 仍是 277，不许写“白块已修复”。

### 真机取证脚本（给 Arue 的步骤，Minis 写进结果文件 §6，不许只写“请测试”）

1. 装探针版（从 REV20 升级）。**先导出日志再操作**：BHOverlay 日志必须从启动那一刻开始导，不要只导尾巴——REV20 的 12 秒尾巴日志就是反面教材（安装行、F-1 行、P0-2 安装行全在窗外）。
2. 进身边页 3 次（每次离开再进，算 3 次进入）：每次进入后等 3 秒（等 sweep 跑完、约束清单打完），再做下一步；3 次进入里至少做 5 次下拉刷新（刷新次数自己数，录屏或口头报数——REV20 数不出刷新次数的教训）。
3. 取证（每份 dump 都要配同一时刻的截图，截图要拍到白区 + 距离/在线切换器位置）：
   - 身边页 dump ×3（每次进入各 1 份；用副球「取证」单点导出，不要用主球三击）；
   - 我的页 dump ×2（间隔 5 秒——补 P0-3 欠的那份；蓝卡 hidden 状态两次都要记）；
   - 聊天列表 dump ×2；
   - 身边页截图 ×2（白区 + 切换器位置各 1 张以上，状态栏时间可见）。
4. 导出完整日志（从启动到最后一次 dump，全窗，不要截断首行），连同 7 份 dump + 截图一起上传。日志首行截断、只有尾巴 12 秒、dump 不足数，验收一律写「未证实」，不补测不判。

## §5 未闭合（本轮不做，留给下一轮）

- **P-1b**：P-1 不通过时的 fallback——直接钩 TopFix `heightForRowAtIndexPath:` 返 0.0（行识别用模型数组，禁调建 cell 方法；`p_rowForData:` L23118 需先核存在性与语义；行号映射对不上就停下，不要猜 row=2）。**本轮不许实现。**
- **P-2 试探**：`p_shouldShowRecommendModule` 试返回 NO，看卡片行消不消失、嵌套表行数变不变、header 变不变、开关恢复后回不回来。**本轮只读，不许试。**
- **P-3 换数组**：`setNearbySceneMatchingModelArray:` 传空数组（`@[]`，不是 nil）再调原实现，看行数、卡片 cell、开关恢复。**本轮只读，不许换。**
- **P-4**：若 P-1 / P-1b / P-2 / P-3 全不通过——承认卡片行在 7.50.3 的 header 计算链路上没有干净的落点；下一步读 TopFix 完整方法表（076 表 L23100–23220 一带）找行高来源方法（`p_rowForData:` / `switchTopHeight` / `refresh_recommend_UI` / `refresh_ad_midway_UI` 逐个只读探）；#5 约束改写继续当「跟随器」（REV20 已证实能稳住 277），但目标值要从实测重钉，不能硬写 176。**不要硬说能做。**
- U-3 最终答案（109 在卡片行拿掉后还在不在）等下一轮修法实测；U-7（RC / BC `initWithStyle:` 未逐条反汇编）与 U-11（Manager `updateExcludedCallUIDSet:` 未逐条反汇编）与本轮无关，不影响结论。
- `sumH` 量测还是死的（REV20：59 次 fallback 全是 `sumH=0.0`）——探针不依赖它，修法轮再议。
- 全卸载最小对照仍待做（四项：Header 外层高度、#5 constant/active、嵌套表 y 偏移和 content extent、pills hidden 状态）。
- 干净检出未独立复现（与 REV16/REV17/REV18/REV19/REV20 同款，记一笔）。
- 任务书版本：REV21-P1 起草 2026-12-09，基线 `c3851e2`，tag `074R21P1-20261209`。**P-1 跑完之前不写 REV21 任务书的修法部分。**
