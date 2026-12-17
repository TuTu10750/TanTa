# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 EXP40）

> **最高铁律（Arue 2026-12-17 13:24 + 15:09 CST 原话）**：「有原版对照，不要猜不要推理」；「不要推理不要猜，对照原版，查看原版如何完美实现，需要我补充什么证据直接说」。逐项对照原版完美实现（原版日志/资料/类表证据锚点）；**无证据不写修法、只写探针；不许把推理写成结论**。每个实现点标注证据出处（原版资料文件名+键名 / orig-log 行号 / 类表方法+encoding+行号 / 原版截图或定型预览转录 / 本轮真机日志行号 / ips 字段）；没有证据的点只能写「原版无此证据，本轮不做/只探针验证」。
> **需要 Arue 补充的证据**：任务书 §8 单列清单（具体文件/操作/截图，每项说清为什么、怎么取）；结果文件必须原样保留该清单并逐项标注「已拿到/仍缺」；没有缺口就明说暂不需要。不许用推理代替缺失证据。
> **Arue 2026-12-17 13:54 CST 原版资料**：「这是原版资料，而且现在我还在使用这个功能」。原版此刻仍在他手机上真跑寻找目标；资料本体不推仓，任务书只写脱敏结构与键名（uid/昵称/内容/精确坐标一律不进任务书、不进结果文件）。

## 给 Minis 的对接信息
- 本任务 EXP40「痒了么？」回滚式修复轮（恢复 EXP38 不崩+能访问基线，逐项二分 EXP39 新增），tag `076ALBUMCITY40`，基线 EXP38 真机包（分支 `albumcity38` 头 `f50b975`；EXP39 分支 `albumcity39` 头 `438c37a` 只作对照/二分对象，不作基线）。Arue 2026-12-17 15:08 CST 真机反馈原话：「功能失效，刷新闪退，启动还是真实定位」，附截图、真机日志与崩溃 ips。失败截图在 TanTa `bluedhush-exchange/reference/exp40-fail/`，转录与日志/ips 根因见 §0；日志/ips/截图本体不推仓。
- **范围**：只做原版已实现功能对照仿制 + 我们已定版面板/虚拟定位规格补齐；**自动点赞继续完全冻结**（不探、不接、不改逻辑；横卡保留、计数 0、不弹提醒，冻结卡禁用交互、单位保持「天」）。翻牌子/在线按距离排序/抓特务不在本轮。
- 项目：自研 BluedHush，代码仓 `TuTu10750/Ai-TuTu` `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译：Ai-TuTu 改代码 → Altare 沙盒 Theos arm64（-j1/-j2，地址编译前查控制台现地址，结果文件写明地址/命令/EXIT 码）→ 三件套只叫 `BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist` 同名覆盖推 TanTa `builds/`。结果 `results/album-city-40.md` 立即推、写明推送 commit；installed=0 不许交付。
- 红线（非回归）：白块 EXP12 定版栈（p_totalHeight 277→140、header 透明法、筛选钉初始位置，不重引入 contentInset/contentOffset，`bd_statusBar_H` 绝不碰）；悄悄看 EXP32（两开关 OR 耦合、traceless 仅悄悄看全部驱动，不许改悄悄看逻辑）；虚拟定位 EXP30 现状（地球清零、地图选址放大悬浮卡、子卡宽 252、水波纹 EXP28 算法冻结不要动参数；本轮只动启动注入时序证据链，不动面板形态）；隐私相册 islock=1/isAccessOpen=0/锁标志 getter 恒返 1；聊天闪图 REV23F1 冻结；黄圆点是点击轨迹特效 touch_trail，正常功能不许动。
- 参考：定型面板 `reference/exp33-target/panel-open.svg`+`panel-run.svg`+`exp33-panel.html`、原版八图 `orig-1..8`；失败图 `reference/exp40-fail/`；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`；EXP33–39 任务书规格（入口状态机、筛选联动、跳过规则、分/时/天单位制）继续有效，冲突以本任务书与 §0 证据为准。

## 铁律
- **有原版对照，不要猜不要推理（最高）**：见文首。结果文件每个实现点后标注证据出处；无证据项逐项写「原版无此证据，本轮不做/只探针验证」；结论与推测分开写，推测不许写成结论。
- 原工程只作对照参考、不直接照抄代码（REV10 教训）；原版方法融进我们自己的结构、按运行时补丁机制重写。原版资料本体（本地文件）不推任何仓库。
- 同一方法只装一套钩子；新钩子首行入口日志（入口日志为 0 只查安装/链路、不改函数体）；写 replacement 前核类表 encoding 与类/实例方法属性；install ok 不算数，只有入口日志证明 replacement 在跑。
- 探针一次性补齐、带开关可回滚、去除只做一次（功能真通后的下一轮统一删）；新增探针必须从 §0/原版证据推出。
- 删文件先问 Arue；密钥不存不回显；任务书只写 Arue 让写的内容。日志/结果脱敏：不打 uid/昵称/内容/精确坐标，只打计数、键名、类名、类型、距离量级、坐标是否等于虚拟 target 的布尔。
- Arue 手机常态开减弱动态（reduceMotion=1），面板效果不得被它门控。

---

# EXP40「痒了么？」回滚式修复轮：恢复 EXP38 基线 + EXP39 新增逐项二分（点赞冻结）

Tag：076ALBUMCITY40。基线 EXP38（不崩+能访问）；EXP39 三项新增（强制坐标 / 候选门控 / 主页来访探针+开关补齐）逐项二分，未过二分不许全量合入。

## §0 失败证据锚点（截图转录 + 日志/ips 根因 + 原版对照，脱敏）

### 截图转录（`reference/exp40-fail/fail-1-real-location.svg`，15:07）
- 顶部「虚拟定位开 / 上海市 黄浦区 中山东二路585号」；入口「好痒啊！（暂停）/ 等待身边列表捕获」——运行态但无候选、无进度推进（功能失效形态）。
- 排序栏「距离 / 在线（选中）」；列表距离 1.57–11.90km 量级、在线状态多为刚刚/绿点。**仅凭截图距离量级不能判定坐标来源**（上海量级与深圳量级在此区间重叠），来源判定只认日志 latMatch 布尔；Arue 原话「启动还是真实定位」为真机陈述，证据权重高于截图量级推测，不许反推。
- FLEX 红球与小灯悬浮球在场（正常）；黄圆点为点击轨迹特效，不动。

### 真机日志（BHOverlay-86902e98.log，3782 行，15:07:04–15:08:06；脱敏，日志不推仓）
- 会话：L777 `v39 install build=076ALBUMCITY39`、L798 install done；BHVLoc L721 install begin hasTarget=1、L722–724 latitude/longitude/saveLocation installed=1、L727 定位条上海黄浦；L873 起 `real addr=深圳市 龙岗区 …`（真实定位深圳，与 EXP38 日志同形态）。
- **开关状态与 EXP38/39 声称相反（关键差异）**：L797 `v39 hooksw setUser=1 list=1 insert=1 setList=1 feed=0 nearby=0 like=0 block=0`。EXP38 日志为 `setUser=1 list=0 insert=0 setList=0 feed=0 nearby=1`（刷新路径组关、刷新不崩）；本轮刷新路径三组（list/insert/setList）为 **1**、nearby/like/block 为 **0**。且 L790–796 nearby/visitor/home/paramBuilder/like/block 六钩全部 `ok=1` 已装——**开关值与实际装钩不一致**（nearby=0 仍装钩）。开关是持久化残留、默认值写反还是日志打反，日志本身不能判定，§1 逐项二分查清，不许推理定性。
- **参数构造钩装了但全程零命中**：L784 probe 参数构造类方法 exists=1 enc `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`（类表 L72847 同方法同 encoding，类方法）；L794 `hook paramBuilder ok=1`；但全日志 `locate builder`/`latMatch`/`forced` **0 行**。对照 EXP38 日志 builder 在刷新时命中、EXP39 任务书 §0 记录首 builder latMatch=0 后转 1——本轮 builder replacement 入口日志为 0，按铁律只查安装/链路：是宿主本进程未调用该类方法、replacement 未真装上、还是入口日志未打，须探针区分，不许猜。
- **门控把功能饿死（功能失效直接证据）**：L973 起 setUser hit 推进到 46（L1850 `setUser=46`，modelCls=SearchUsersData），但 L974/977/980/983/986 `queue skip prealign`、L1849 `queue clear prealign users=0`、L1850 `start limit=100000 rows=0 … users=0`；全日志 visit/silent 访问 **0 次**。即 gLatAligned 因 builder 零命中永不置 1，候选全被门控丢弃——与截图「等待身边列表捕获」一致。EXP38 无门控时 users=27、visit 50 次 success（EXP39 任务书 §0），差异点即 EXP39 新增门控。
- 刷新：L1918/2283/2776 `refreshed rows=0` 三次，本进程内未崩（日志续到 15:08:06）；L3688 `capture nearby hit=1`（15:07:32）为 nearby 唯一命中。Arue 原话「刷新闪退」对应崩溃见下 ips（上一进程），本日志进程刷新未复现崩溃——两个进程分开记，不混算。
- 主页/来访探针：L792/793 visitor/home 钩 ok=1；L2835 `visitor appear hit=1`；home load 全程 **0 命中**。探针结论：来访页生命周期钩能命中，主页钩本进程未命中（未进主页或钩未生效，日志不能区分）；无修复结论，不许推理。
- 面板：L1829 点赞冻结卡 `frozen=1 unit=day interaction=disabled`（此项成立）；L1830 panel open 278×320、fx/fan 日志在场；逐卡核字/约束布局本轮仍无证据（EXP39 验收已记未做）。

### 崩溃 ips（Blued-2026-12-17-150656.ips，上一进程）
- procLaunch 15:06:44、captureTime 15:06:54（启动后约 10 秒）；本日志进程 boot 15:07:04，**ips 与日志不是同一进程**，时序分开。
- exception `EXC_CRASH/SIGABRT`，exceptionReason 原文：`-[__NSCFNumber isValid]: unrecognized selector sent to instance …`（NSInvalidArgumentException）——有人向 NSNumber 实例发了 `isValid`。
- 栈：主线程；forwarding 之下依次为宿主 Blued 帧（imageIndex 0，offset 403592）、**BluedHush.dylib 帧（imageIndex 26，offset 431396）**、其下宿主帧（402880/402356/400896/400200/26855924）至 dispatch 主队列。**我们 dylib 在调用链中**，不许写「与我们无关」。
- 类表核查：`isValid` 无参方法在类表仅见 BDVipCenterV2SettingSliderCell（L25070 `B16@0:8`）、BDSortConditionSliderCell（L32553）、GJIMTask（L116423）、LynxError（L122559）等，与寻找目标/定位链无已证关系；参数构造类方法 selectedLat/selectedLon 为对象参数（enc `@72@80`，类表 L72847）。**谁把 NSNumber 当带 isValid 的对象用、是否 EXP39 强制坐标代码所为，ips 本身不能判定**——§1 二分+类型探针定位，不许推理定性。EXP37/38 崩溃为 EXC_BAD_ACCESS/Invalid Page，与本轮 SIGABRT/未识别选择器形态不同，不混为一谈。

### 原版对照（完美实现证据，沿用 EXP37–39 §0，逐项锚点）
- 访问链：原版日志 `hooo.bin` `[FindTarget]` 3947 行，「用户详情请求」1822 次/「访问结束」1823 次——逐个详情请求；收集 80 次/41 次有新人/单次最多 105/候选两数恒相等——主候选来自宿主身边数据两份等量集合（集合未命名，不许猜名）；静默 API 39 次全 `code=200 data=0` 只是兜底；宿主页脚补页 62 次；入口注入排序栏 UIView。
- 配置/存储：`hush_local_store_v1.json` `runtime_nt_find_target_config` 九键（last_target_count=100000、visit_interval_ms=1500、silent_run=true、skip_recently=true、skip_time_value=1、skip_time_unit="hour"、skip_shadow=false、skip_manual_visited=false、visit_online_only=false）；`runtime_skip_list` 三键（internal_uid/avatar_url/nickname）；`runtime_nt_auto_visit_times` 86383 条与 `runtime_nt_visit_times` 661 条分开持久化。
- 启动定位：原版一启动即定位后位置为 Arue 真机陈述（EXP39 原话）；**原版资料未命名其注入时序方法**——无证据处只探针，不推理原版内部实现。
- 面板规格：原版八图（`reference/exp33-target/orig-1..8`）+ 定型预览 panel-open/panel-run/exp33-panel.html 转录（EXP39 §4 逐卡文案），冲突以定型预览为准。

### 根因定性（只写证据成立的）
1. 功能失效：门控饿死成立——builder 零命中→gLatAligned 永假→setUser 46 候选全丢→users=0、visit 0（日志行号见上）。builder 为何零命中未证实，§1 查链路。
2. 刷新闪退：上一进程 SIGABRT `-[__NSCFNumber isValid]`，我们 dylib 在栈中；与 EXP39 哪项新增相关未证实，§1 二分。开关状态与 EXP38 相反（刷新组开）同为待查差异，不预设因果。
3. 启动真实定位：本轮 builder 零命中，无 latMatch 证据可判坐标来源；Arue 陈述为真机事实，修法须先拿到 builder 命中证据再谈对齐，不许在无命中时写强制坐标结论。

## §1 回滚基线 + EXP39 新增逐项二分（第一优先级）
- 基线恢复：以 EXP38（`f50b975`）为功能基线——刷新路径组默认关、setUser 收集、success 才计数+重启续上、无门控。EXP40 默认态必须等价 EXP38 真机行为（刷新不崩、能访问），再逐项打开 EXP39 新增，每项带独立开关、默认关、入口日志：
  - A 强制坐标（paramBuilder replacement 改 selectedLat/selectedLon）：开关默认关；打开前先证明 builder 入口日志能命中（只打布尔/类型：入参类名、latMatch/lngMatch、forced），命中为 0 时不许启用强制逻辑、结果如实报链路未通。
  - B 候选门控（prealign skip/clear）：开关默认关；**门控不许饿死功能**——builder 未命中/未对齐时降级为 EXP38 收集行为并标示来源未判，不许 users=0 干等。门控只在 builder 已命中且 latMatch 有结论时才可丢弃候选，且丢弃数/原因打日志。
  - C 主页/来访探针+开关补齐：探针保留带开关；开关表与实际装钩必须一致（hooksw 日志逐组打「开关值+是否装钩」，nearby=0 却装钩的矛盾本轮查清：持久化残留/默认值/日志错误三选一以代码+日志证据定性）；刷新路径组默认关与 EXP38 一致，持久化旧值不许覆盖默认安全态（升级时重置寻找目标组开关或校验合法组合，做法写明）。
- isValid 崩溃定位：对照 ips 栈 offset 与我们 dylib 符号（结果文件写 offset 对应函数名/文件行，无符号就如实写无法定位）；全代码搜 `isValid` 发送点与 NSNumber/坐标对象混用点（selectedLat/selectedLon 入参类型探针只打类名）；逐项二分 A/B/C 哪项打开后复现 SIGABRT，复现即关该项并报证据，不许猜元凶、不许写无关。
- 验证点：默认态冷启动刷新十次+运行中刷新十次不崩、开始后进度推进（success 计数）；A/B/C 逐项单独打开各刷新十次，结果逐项报。installed=0、入口日志为 0 不许交付对应项。

## §2 启动定位证据链（首请求前就绪，不靠门控）
- 先拿证据再修：四时刻探针（BHVLoc install 完成 / 首 builder 命中 / 首 latMatch=1 / 首 setUser 收集）相对顺序+布尔，只打布尔/计数/类名不打坐标；builder 零命中先查链路（类方法钩装法对照类表 L72847 enc `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`、同方法只装一套、replacement 首行入口日志）。
- builder 命中成立后才谈对齐：虚拟定位开且 hasTarget 时首 builder latMatch 必须=1（强制坐标 A 项打开且二分通过后）；未对齐时按 §1B 降级收集+来源标示，不饿死、不假装定位后。原版注入时序无命名证据，不推理原版做法；我们时序以四时刻日志为准。
- 候选来源标示：每批候选记收集时刻 latMatch 状态（定位后/未判/真实定位）入队列元数据，进度小字或日志可判；切址/关开虚拟定位清旧队列重收集并打清除数。筛选联动/由近到远/耗尽宿主页脚补页再收集（原版补页 62 次）同轮交代；字段核实表（uid/距离/在线类名/行号/encoding）与配置九键-八卡对应表补给（EXP37–39 缺口）。

## §3 主页/来访探针结论落地
- 已有证据：visitor appear 命中 1 次（日志 L2835）、home load 0 命中；`p_reloadVistorList: absent`（EXP38/39 日志）不许按它实现。主页钩未命中原因（未进主页/钩未生效）本轮探针区分：主页 VC 生命周期四点计数+详情请求发起/成功/失败计数（只打计数类名），类表核类名/encoding 后装钩。
- 逐组二分：关寻找目标组主页/来访恢复=我们钩子问题定位到组修；全关仍异常如实报证据。no_visitor_ad、setUser 持模型、详情并发、悄悄看 gate 逐项排查给结论或标未证实；**不改悄悄看 EXP32 逻辑**。双账号验证保留：A 访问 B，B 访客列表出现 A 才算访问成立。

## §4 面板细节补齐
- 对照定型预览逐卡核字表必须给（EXP39 §4 文案逐字）：人数上限 100000；间隔毫秒 1500；跳过已访+24+时+「该时段内已访 N人」；跳过 🚫+「标记的人 · N人」；跳过手动访+「手动访问过 · N人」；静默运行+「关则每100人弹窗」；跳过影子人+「分身定位」；仅在线+30+分+「内上线过才访问」；自动点赞横卡+1+**天**+「已点赞 0 · 冷却中 0」；取消/开始。零截断零重叠；点赞冻结卡禁用保持天（本轮日志 L1829 已成立，保持）。
- 约束/栈布局废手算 frame（八卡等高两列+横卡+按钮行、278 宽近方、面板高内容撑开）；开/关态区分+持久化+重开一致；材质复用虚拟定位定版实参并写出处；白底可读。特效硬项：点击即时可见、卡内高光扫过、扇形高光+扇形水波约 1.9s（开左上→右下、关反向、纯透明无蓝、EXP28 冻结）、展开约 0.55s/收起约 0.38s，逐次日志；日志有看不见=未实现；减弱动态不门控；黄圆点不动。
- 功能缺口同轮补齐（原版对照，无证据标注）：跳过实时人数、静默关每 100 人提示、划线/隐藏、名单完整形态（总数/逐行移除/导入导出/清空/关闭、三键含 avatar_url）。

## §5 非回归与验证
- 默认态等价 EXP38：刷新不崩、能访问、success 计数重启续上；A/B/C 逐项二分结果逐项报，未过项默认关交付并明说。
- 回归：白块/筛选钉位、悄悄看两开关、虚拟定位条/面板/水波纹、隐私相册/角标/无水印、聊天闪图、黄圆点照旧；无逐项证据不报通过。

## §6 验收（Arue 测，结果文件附清单）
1. 默认态：冷启动→身边页刷新十次不崩→开始进度推进（不再「等待身边列表捕获」干等）；日志 hooksw 与 EXP38 安全态一致、setUser/users/visit 三数推进。
2. 启动定位：四时刻日志顺序；builder 首命中 latMatch 布尔；候选来源可判；未对齐不饿死且标示。
3. 二分项：A/B/C 各自开关打开后刷新十次不崩（Arue 按结果文件说明逐项开，或默认全关只验基线，以结果文件标注为准）。
4. 主页/来访正常；悄悄看照旧；双账号 B 访客出现 A。
5. 面板逐卡核字、开/关态、点赞卡点不动保持天、特效肉眼可见、黄圆点照常。
6. 回归四项照旧。

## §7 沙盒清理与交付
编译前清 .theos 缓存/旧产物/临时/旧日志，目标低于 18GiB 的 80%，清理前后数字本轮实测（不许沿用旧数，EXP38/39 数字相同已打折）；超 85% 先清。Altare 查控制台现地址，结果写明地址/命令/EXIT。结果 `results/album-city-40.md` 立即推写明 commit；三件套同名覆盖 builds/；tag 核对 076ALBUMCITY40 在位、39 不残留；二分逐项表（A/B/C 开关/入口日志/刷新结果）、四时刻表、hooksw 对照表、isValid 定位结论、字段表、九键表、逐卡核字表、每实现点证据标注、§8 清单逐项状态写进结果文件；无原版证据项标注「原版无此证据，本轮不做/只探针验证」；未证实不报全功能完成。原版资料本体与日志/ips/截图不推仓。

## §8 需要 Arue 补充的证据（直接说清，不推理代替）
1. **EXP40 真机日志一份**（覆盖安装后冷启动→身边页刷新→开始访问→暂停全程的 BHOverlay 日志）：为什么——判默认态是否恢复 EXP38、builder 是否命中、四时刻顺序只能看日志；怎么取——照旧导出日志文件发来即可。
2. **若再闪退：新 ips + 崩前操作一句话**（刷新第几次/是否刚打开某二分开关/是否运行中）：为什么——区分 SIGABRT 是否复现、与哪项二分相关；怎么取——系统崩溃文件照旧发，操作一句话说明。
3. **原版启动定位对照（可选但关键）**：原版插件在场时冷启动首屏身边列表截图一张（定位条+列表距离同框）：为什么——原版「一启动即定位后」目前只有陈述、无时序证据，截图可锚定首屏形态；怎么取——切回原版冷启动进身边页直接截图，不用操作其他。
4. **主页进不去复现录屏或截图**（EXP40 默认态下点任意用户主页）：为什么——home load 探针 0 命中原因未判，需确认默认态是否仍异常；怎么取——点主页后停留 3 秒截图或短录屏。
以上之外暂不需要其他证据；Minis 不许以缺证据为由停工——§1 基线恢复与二分不依赖上述证据先行，缺口在结果文件逐项标注。
