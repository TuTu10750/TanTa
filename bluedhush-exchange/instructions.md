# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 EXP36）

> **最高铁律（Arue 2026-12-17 13:24 CST 原话）**：「有原版对照，不要猜不要推理」。每个实现点必须标注原版证据出处（orig-log 行号 / hushkeys 键 / 类表方法+encoding / 原版截图转录，面板材质布局对照我们虚拟定位定版与定型预览图）；**没有原版证据的点不许写实现、不许推理补全，只能写「原版无此证据，本轮不做/只探针验证」**。探针清单也必须从原版对照推出（原版用了什么请求就探什么），不许凭猜测罗列方法。面板材质/布局同样不猜参数。

## 给 Minis 的对接信息
- 本任务 EXP36「痒了么？」探针补齐+原版对照轮，tag `076ALBUMCITY36`，基线 EXP35 真机包（分支 `albumcity35` 头 `05e351e`）。Arue 2026-12-17 13:24 真机反馈原话：「功能还是未生效，面板还是奇怪，面板卡片还重叠了」。两张失败截图在 TanTa `bluedhush-exchange/reference/exp36-fail/`，转录见 §0。
- **范围**：只做原版已实现功能对照仿制；**自动点赞继续完全冻结**（不探、不接、不改；横卡保留、计数 0、不弹提醒）。翻牌子/在线按距离排序/抓特务不在本轮。
- 项目：自研 BluedHush，代码仓 `TuTu10750/Ai-TuTu` `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译：Ai-TuTu 改代码 → Altare 沙盒 Theos arm64（-j1/-j2，地址编译前查控制台现地址）→ 三件套只叫 `BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist` 同名覆盖推 TanTa `builds/`。结果 `results/album-city-36.md` 立即推、写明推送 commit；installed=0 不许交付。
- 红线（非回归）：白块 EXP12 定版栈（p_totalHeight 277→140、header 透明法、筛选钉初始位置，不重引入 contentInset/contentOffset，`bd_statusBar_H` 绝不碰）；悄悄看 EXP32（两开关 OR 耦合、traceless 仅悄悄看全部驱动）；虚拟定位 EXP30 现状（地球清零、地图选址放大悬浮卡、子卡宽 252、水波纹 EXP28 算法冻结不要动参数）；隐私相册 islock=1/isAccessOpen=0/锁标志 getter 恒返 1；聊天闪图 REV23F1 冻结；黄圆点是点击轨迹特效 touch_trail，正常功能不许动。
- 参考：定型面板 `reference/exp33-target/panel-open.svg`+`panel-run.svg`+`exp33-panel.html`、原版八图 `orig-1..8`；失败图 `reference/exp36-fail/fail-1-waiting.svg`、`fail-2-panel-overlap.svg`；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`；EXP33/34/35 任务书规格（入口状态机、筛选联动、跳过规则、分/时/天单位制）继续有效，冲突以本任务书为准。

## 铁律
- **有原版对照，不要猜不要推理（最高）**：见文首。结果文件每个实现点后标注证据出处；无证据项逐项写「原版无此证据，本轮不做/只探针验证」，不许用「应该/大概/推测」补全。
- 原工程只作对照参考、不直接照抄代码（REV10 教训）；原版方法融进我们自己的结构、按运行时补丁机制重写。
- **功能三轮未生效（33 钩没装 / 34 捕获点零触发 / 35 见 §0），两轮无进展换思路**：本轮不许再猜单个捕获点，按 §1 一次性探针补齐（Arue 探针规矩：一个完整版补齐所有待探、去除只做一次）。
- 同一方法只装一套钩子；新钩子首行入口日志（入口日志为 0 只查安装/链路、不改函数体）；写 replacement 前核类表 encoding 与类/实例方法属性；install ok 不算数，只有入口日志证明 replacement 在跑。
- 删文件先问 Arue；密钥不存不回显；任务书只写 Arue 让写的内容。
- Arue 手机常态开减弱动态（reduceMotion=1），面板效果不得被它门控。

---

# EXP36「痒了么？」探针补齐+原版对照轮（点赞冻结）

Tag：076ALBUMCITY36。基线 EXP35。

## §0 失败证据锚点（截图转录 + 真机日志根因，脱敏）

### 两张失败截图（`reference/exp36-fail/`，逐张核对转录）
- `fail-1-waiting.svg`（13:23 暂停态）：入口「好痒啊！（暂停）」居中在排序栏「距离/在线」同一行（位置对，保持）；下方小字「等待身边列表捕获」——**第三轮仍未捕获**，一个用户都没访问；身边列表本身正常有人（在线排序）。
- `fail-2-panel-overlap.svg`（13:23 面板态）：入口「痒了么？」居中；面板又变浅色透底，宿主列表文字（昵称/年龄/标签）透进来与卡片文字重叠、看不清；**自动点赞横卡与取消/开始按钮重叠**（取消压横卡下沿、开始压横卡右部）；跳过已访输入「24 时」、仅在线「30 分」仍与副文案贴叠；面板整体奇怪。图上黄圆点是点击轨迹特效，正常、不许动。

### 真机日志（BHOverlay-4cb5f9b7.log，4401 行；uid 脱敏，日志不推仓）
- L836 `v35 install build=076ALBUMCITY35`；L837–845 九个 probe；**L841 决定性一行**：`probe UserHTTPRequest.ng_getUserDataWithSortType:offset:batchSize:excludeId:scrollType:source:condition:success:failure: class=1 exists=0 enc=-`——EXP35 声称的新请求链按**类方法**探，结果不存在。
- 类表对照（`objc_meta-7.50.3.txt` L72869）：该方法是**实例方法**（无 `+` 前缀）`UserHTTPRequest ng_getUserDataWithSortType:offset:batchSize:excludeId:scrollType:source:condition:success:failure: v84@0:8@16q24Q32@40i48@52@60@?68@?76`。类表同区还有实例方法长版 L72870 `ng_getUserDataWithSortType:style:offset:...:success:failure: v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108`、类方法 L72847 `+ng_getUserParametersBySorttype:offset:batchSize:excludeId:scrollType:source:condition:special:selectedLat:selectedLon:req_id: @96@0:8@16q24Q32@40i48@52@60B68@72@80@88`、L72848 `+sharedInstance @16@0:8`。
- L846–850 实际装上的只有五条旧钩（nearby appear/listArray/feed template/like probe/block），**没有 list request 钩**；L851 install done。
- 全日志 `request chain entry`=0、`capture request`=0、`template captured`=0、`silent visit`=0。唯一捕获行 L4300 `capture nearby viewDidAppear=1`。
- 功能零推进：L2158 `start limit=100000 rows=0 list=0 tpl=0`；L2171–2175、2545、2573、3100 共八次 `refreshed rows=0`；L3102 `capture missing table=0 list=0 tpl=0`。
- 入口位置对：L1388 起 `entry frame={172,106,96,32} sort={15,108,50,27} reason=sortbar`，保持不回归。
- 面板/特效日志：L1994 `panel open frame={81,304,278,300} material=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20`（浅色透底，与截图透字一致）；L1995 `panel fx open dur=550ms`、L1996 `fan go`、L2072/2105 `press card begin`、L2074/2107 `card sweep on=1/0`、L2155–2157 `panel fx close/fan back/panel close`。日志有、Arue 判面板奇怪+卡片重叠——布局与材质不合格，见 §3。

### 原版证据锚点（对照仿制与探针清单的唯一来源）
- orig-log/hooo `[FindTarget]` 共 609 行：L7 候选收集（候选=4000+4000、跳过、队列）；L8 拉取第 469 轮（宿主补页无新人，改接口兜底）；L9 静默 API 请求 `page/start/sort_by=online/next_min_dist/next_skip_uid`；L10 触发宿主页脚刷新补页；L12 静默 API 响应 `code=200 data/hasmore/累计/next_min_dist/next_skip_uid`；L13 分页未推进（stalled）回退宿主补页稍后重试。后续轮次同构（L117–123、L177–180 等）。
- keys（hushkeys.json）：`switch_auto_visit`（HushKeyAutoVisit）、`runtime_skip_list`（HushKeySkipList）、`switch_skip_list`、`runtime_nt_find_target_config`（HushKeyNTFindTargetConfig）、`runtime_nt_skip_enabled`、`runtime_nt_skip_mode`、`runtime_nt_visit_times`（HushKeyNTVisitTimes）、`runtime_nt_auto_visit_times`、`runtime_nt_relation_states`。原版默认 switch_auto_visit=0、switch_skip_list=0。
- 类表已核（本任务书 §0 上引 L72847/72848/72869/72870）：身边列表请求在 `UserHTTPRequest`，参数构造是类方法、数据请求是实例方法（经 `+sharedInstance` 取实例——此点类表有据，调用形态仍须探针日志证明，不许推理当事实）。
- 原版八图转录见 EXP33 任务书与 `reference/exp33-target/orig-1..8`（设置/名单/运行/入口形态）。

### 根因定性
1. 功能：EXP35 新链从未装上——把实例方法当类方法探（exists=0）后没有纠正、没有装钩，结果文件却按「新链已换」交付。加上 34 两捕获点（setListArray:/handleUrl:）真机零触发，三轮候选恒 0。本轮按 §1 探针补齐定位真触发链，不许再猜单个点。
2. 面板：手算 frame 堆叠导致横卡与按钮行重叠、输入与副文案贴叠；材质 ultraThin 0.62 浅透、宿主文字透入抢字。按 §3 约束布局+虚拟定位定版材质根治。
3. 特效：日志有、视觉判奇怪——与布局/材质一并按 §3/§4 做可见并逐项报证据。

## §1 捕获链一次性探针补齐（第一优先级，从原版对照推出）
探针清单只从原版证据推：orig-log L9 静默 API 请求参数形态（page/start/sort_by/next_min_dist/next_skip_uid）对应宿主列表请求；类表 L72847/72848/72869/72870 给出该请求的参数构造（类方法）与数据请求（实例方法两版）。本轮探针只探这一条原版请求链的全部环节，不罗列无关方法：
- `UserHTTPRequest +ng_getUserParametersBySorttype:offset:batchSize:excludeId:scrollType:source:condition:special:selectedLat:selectedLon:req_id:`（类表 L72847，enc `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`）：入口日志只打参数类型与返回字典的键名（不打值、不打 uid）。
- `UserHTTPRequest ng_getUserDataWithSortType:offset:batchSize:excludeId:scrollType:source:condition:success:failure:`（类表 L72869，**实例方法**，enc `v84@0:8@16q24Q32@40i48@52@60@?68@?76`）：按实例方法装钩，入口日志打参数类型；success 回调包装后只打响应顶层键名+数组 count+首元素类名（不打内容/uid），再原样转交原回调。
- `UserHTTPRequest ng_getUserDataWithSortType:style:offset:batchSize:excludeId:scrollType:source:condition:selectedLat:selectedLon:req_id:success:failure:`（类表 L72870，实例方法，enc `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108`）：同上。
- 旧两捕获点 `BDNearbyDataAdapter.setListArray:`（enc `v24@0:8@16`）/`URPNearbyFeedService.handleUrl:params:otherInfo:sender:callback:`（类表 L51434，enc `@56@0:8@16@24@32@40@?48`）保留探针计数，用命中次数证明其死活，不许再当唯一链路。
- 每个探针：装前核类表 encoding 与类/实例属性并在日志打 `probe <类>.<方法> class=<0/1> exists=<0/1> enc=<...>`；exists=0 必须当场纠正（查类表是类还是实例方法）或在结果文件标注，不许带 exists=0 交付还声称链已换。
- 探针带开关可关（默认开本轮验证）、坏了可回滚；日志节流（同方法命中计数汇总，首命中+每 N 次打一行，避免刷屏拖慢宿主）；探针去除只做一次——真触发链定位并接上功能后的下一轮统一删，本轮不删。
- **结果文件必须报每个探针命中次数表**（方法/装钩 ok/命中次数/响应 count 采样），定位真正触发的那条。能在同版把功能接在真触发链上就接（§2）；接不上就如实报探针结果等下一轮，**不许假装功能完成**。
- 原版对照证据链写清：orig-log L7–L13 的请求/响应/补页形态与上述宿主方法的对应关系逐条标注；对应不上或原版无证据的环节写「原版无此证据，只探针验证」，不许推理补全。

## §2 功能：原版对照仿制（自动点赞冻结）
每点标注证据出处，无证据不做：
- 候选与分页（orig-log L7–L13）：候选收集去重、队列、静默 API 请求（page/start/sort_by/next_min_dist/next_skip_uid，带当前筛选条件）、响应解析（code/data/hasmore/累计）、分页未推进回退宿主 footer 补页、宿主补页无新人改接口兜底。筛选联动、由近到远、候选耗尽自动翻页不手动刷新（EXP33 规格+原版截图转录）。
- 静默访问方式对照原版判定：原版怎么访问就怎么访问。`getUserInformationWithUID:success:failure:`（类表 UserHTTPRequest 区，enc `v40@0:8@16@?24@?32`）是否在对方侧产生访客记录，须对照原版证据判定；原版无此证据则标注「原版无此证据，只探针验证」并给双账号验证法（B 访客列表出现 A=访问成立），不许假设。
- 跳过规则全套（原版截图 orig-1..8 转录+keys `runtime_nt_skip_enabled/runtime_nt_skip_mode/runtime_skip_list/runtime_nt_visit_times`）：跳过已访（分/时/天、时段内已访实时人数、改时长立刻重算）、跳过 🚫（永不主动访问）、跳过手动访（实时人数）、跳过影子人、仅在线（分/时/天、时段内上线过才访问、关=都访问）。字段 uid/距离/在线/影子逐个对照类表核实并列核实表（类名/属性/encoding）；类表无对应字段的写「原版无此证据，本轮不做/只探针验证」（探针只打模型键名采样脱敏），不许猜字段名冒充实现。
- 静默（原版截图转录）：开=不弹窗；关=每 100 人不打扰自动消失提示，触发打日志。
- 跳过显示方式（orig-1 转录）：「仅显示划线标记」/「在用户列表中隐藏该用户」二选一，切换立即生效。
- 名单管理完整形态（orig-2 转录）：总数、逐行移除（不限行数）、导入/导出、清空、关闭；行显示昵称+ID。废弃 ActionSheet 8 行形态。
- 失败定位：任一步失败日志+进度小字标明卡在哪一步（探针未触发/请求 code/解析/字段缺失哪一个），不许只写「等待捕获」。
- 进度小字：访问 昵称 成功-X.XX km（n/上限）；暂停/继续/长按清除状态机与入口位置保持不回归。
- 自动点赞冻结：横卡保留、计数 0、不弹提醒、不接逻辑、不改点赞代码。

## §3 面板布局根治重叠 + 材质对照定版（不猜参数）
- **废手算 frame 堆叠**，改约束/栈布局（UIStackView 或 AutoLayout 约束）：标题行 → 八卡两列等高（四行）→ 自动点赞横卡 → 取消/开始按钮行，顺序排布、间距固定、面板高度由内容撑开；任何两行不得重叠（对照 fail-2 反例逐行核：横卡与按钮行、输入与副文案）。
- 卡内布局照定型 `panel-open.svg`：标签一行、副文案独立一行；跳过已访/仅在线/自动点赞输入小框与单位贴标签右侧同行，不得与副文案贴叠。
- **材质直接复用虚拟定位面板定版的真实材质代码/参数**：从 Ai-TuTu `projects/bluedhush/` 虚拟定位面板源码（BHVLoc 相关文件）取材质实现（EXP28/30 定版：微透折射、纯透明玻璃反射、白高光淡灰阴影、无蓝、EXP28 水波冻结；子卡宽 252 同套质感），结果文件写明出处文件与参数实值。**不许再声称「同款」却不引出处，不许猜参数**；源码里没有的参数写「定版无此参数」并说明取舍。白底可读、宿主文字不透进来抢字；不深灰实底（EXP34）、不浅透（EXP33/35）。
- 278 宽近方略高；八卡等高两列+横卡+取消/开始小胶囊不压卡；黄圆点点击轨迹不许动。

## §4 特效真机可见（验收硬项，逐项报证据）
- 点击效果：点卡片/取消·开始即时可见反馈（按下态/高光/缩放，肉眼明确感知）。
- 高光扫过：卡内高光扫过+整面板扇形高光+扇形水波慢推约 1.9s，开左上→右下、关反向；水波纯透明反射无蓝，EXP28 算法冻结。
- 展开弹性约 0.55s/收起缩回约 0.38s。
- 每种特效打日志（fx open/close、fan go/back、card sweep、点击反馈），结果文件逐项报可见性自检（层级、透明度/时长/幅度数值）；日志有但看不见=未实现。减弱动态不门控。

## §5 验收（Arue 测，结果文件附清单）
1. 入口居中排序栏行、不压筛选图标/虚拟定位条；离开身边页隐藏。
2. 面板虚拟定位定版材质（出处可查）、白底可读、宿主文字不透入、**零重叠**（横卡/按钮行/输入/副文案逐处核）；黄圆点轨迹照常。
3. 特效肉眼可见（硬项）：点击反馈、高光扫过（卡内+扇形）、展开/收起、扇形水波方向对，减弱动态开仍可见。
4. 功能：日志有探针命中次数表+真触发链证据；接上功能的，筛任一条件开始→只访筛选内、由近到远、进度逐人推进、不跳主页、耗尽自动翻页；接不上的，结果文件如实报探针结果，不报生效。
5. 跳过已访/仅在线分/时/天实时重算；🚫 名单完整形态+划线/隐藏；静默关每100人提示、开不弹（功能接上时验）。
6. 自动点赞冻结：计数 0、不弹提醒。
7. 回归：白块、悄悄看两开关、虚拟定位/水波纹、隐私相册/角标/无水印照旧。

## §6 沙盒清理与交付
编译前清 .theos 缓存/旧产物/临时/旧日志，目标低于 18GiB 的 80%，清理前后数字本轮实测；超 85% 先清。Altare 查控制台现地址。结果 `results/album-city-36.md` 立即推写明 commit；三件套同名覆盖 builds/；tag 核对 076ALBUMCITY36 在位、35 不残留；探针命中次数表、字段核实表、材质出处与参数、特效可见性自检、每实现点证据标注写进结果文件；无原版证据项逐项标注「原版无此证据，本轮不做/只探针验证」；未证实不报全功能完成。
