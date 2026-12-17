# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 EXP37）

> **最高铁律（Arue 2026-12-17 13:24 CST 原话）**：「有原版对照，不要猜不要推理」。每个实现点必须标注证据出处（原版资料文件名+键名 / orig-log 行号 / 类表方法+encoding / 原版截图转录）；**没有证据的点不许写实现、不许推理补全，只能写「原版无此证据，本轮不做/只探针验证」**。
> **Arue 2026-12-17 13:54 CST 补发原版资料并强调**：「这是原版资料，而且现在我还在使用这个功能」。原版此刻仍在他手机上真跑寻找目标——原版链路在当前宿主版本真通，对照证据以这批资料为第一优先级。资料本体不推仓，任务书只写脱敏结构与键名（uid/昵称/内容一律不进任务书）。

## 给 Minis 的对接信息
- 本任务 EXP37「痒了么？」原版对照深挖轮，tag `076ALBUMCITY37`，基线 EXP36 真机包（分支 `albumcity36` 头 `3065f78`）。Arue 2026-12-17 13:53 CST 真机反馈原话：「功能未生效」，附日志、崩溃日志（ips）与两张截图。失败截图在 TanTa `bluedhush-exchange/reference/exp37-fail/`，转录与日志/崩溃根因见 §0。
- **范围**：只做原版已实现功能对照仿制；**自动点赞继续完全冻结**（不探、不接、不改；横卡保留、计数 0、不弹提醒）。翻牌子/在线按距离排序/抓特务不在本轮。面板本轮无重叠、浅色可读（Arue 未提面板问题），不主动大改；点击/高光验收硬项保留。
- 项目：自研 BluedHush，代码仓 `TuTu10750/Ai-TuTu` `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译：Ai-TuTu 改代码 → Altare 沙盒 Theos arm64（-j1/-j2，地址编译前查控制台现地址）→ 三件套只叫 `BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist` 同名覆盖推 TanTa `builds/`。结果 `results/album-city-37.md` 立即推、写明推送 commit；installed=0 不许交付。
- 红线（非回归）：白块 EXP12 定版栈（p_totalHeight 277→140、header 透明法、筛选钉初始位置，不重引入 contentInset/contentOffset，`bd_statusBar_H` 绝不碰）；悄悄看 EXP32（两开关 OR 耦合、traceless 仅悄悄看全部驱动）；虚拟定位 EXP30 现状（地球清零、地图选址放大悬浮卡、子卡宽 252、水波纹 EXP28 算法冻结不要动参数）；隐私相册 islock=1/isAccessOpen=0/锁标志 getter 恒返 1；聊天闪图 REV23F1 冻结；黄圆点是点击轨迹特效 touch_trail，正常功能不许动。
- 参考：定型面板 `reference/exp33-target/panel-open.svg`+`panel-run.svg`+`exp33-panel.html`、原版八图 `orig-1..8`；失败图 `reference/exp37-fail/fail-1-panel.svg`、`fail-2-waiting.svg`；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`；EXP33–36 任务书规格（入口状态机、筛选联动、跳过规则、分/时/天单位制）继续有效，冲突以本任务书与 §0 原版资料结论为准。

## 铁律
- **有原版对照，不要猜不要推理（最高）**：见文首。结果文件每个实现点后标注证据出处；无证据项逐项写「原版无此证据，本轮不做/只探针验证」。
- 原工程只作对照参考、不直接照抄代码（REV10 教训）；原版方法融进我们自己的结构、按运行时补丁机制重写。原版资料本体（本地文件）不推任何仓库。
- **功能四轮未生效（33 钩没装 / 34 捕获点零触发 / 35 实例方法当类方法 / 36 探针全零，见 §0）**：本轮不许再猜新捕获点，先按 §1 原版对照深挖证据链再定探针；探针一次性补齐、带开关可回滚、去除只做一次（真链定位接上功能后的下一轮统一删）。
- 同一方法只装一套钩子；新钩子首行入口日志（入口日志为 0 只查安装/链路、不改函数体）；写 replacement 前核类表 encoding 与类/实例方法属性；install ok 不算数，只有入口日志证明 replacement 在跑。
- 删文件先问 Arue；密钥不存不回显；任务书只写 Arue 让写的内容。日志/结果脱敏：不打 uid/昵称/内容，只打计数、键名、类名、类型。
- Arue 手机常态开减弱动态（reduceMotion=1），面板效果不得被它门控。

---

# EXP37「痒了么？」原版对照深挖轮（点赞冻结）

Tag：076ALBUMCITY37。基线 EXP36。

## §0 失败证据锚点（截图转录 + 日志/崩溃根因 + 原版资料结论，脱敏）

### 两张失败截图（`reference/exp37-fail/`，逐张核对转录）
- `fail-1-panel.svg`（13:52 面板态）：入口「痒了么？」居中排序栏行；面板浅色、无重叠、横卡与取消/开始分开、文字可读（本轮面板保持，不大改）；跳过已访「24」、仅在线「30」输入与副文案不重叠；自动点赞「已点赞 0 · 冷却中 0」。黄圆点是点击轨迹，正常、不许动。
- `fail-2-waiting.svg`（13:51 暂停态）：入口「好痒啊！（暂停）」居中，下方小字「等待身边列表捕获」——**第四轮仍未捕获**，一个用户都没访问；身边列表本身正常有人（在线排序）。

### 真机日志（BHOverlay-05c05884.log，4177 行；uid 脱敏，日志不推仓）
- L397 `v36 install build=076ALBUMCITY36`；L398–408 十一个 probe 全 `exists=1`（含两条 `ng_getUserData...` 实例方法 enc `v84@0:8@16q24Q32@40i48@52@60@?68@?76` / `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108`、类方法参数构造 enc `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`、cell `setUser:`、点赞/block）；L409–415 七条 hook 全 `ok=1`（list request instance/long、nearby appear、listArray、feed template、like probe、block）；L416 install done。**类方法参数构造只探未装钩**（EXP36 验收已记缺口）。
- **探针命中表（全零）**：L1011 `start limit=100000 rows=0 list=0 tpl=0 probeCounts list=0 long=0 near=0 setList=0 feed=0`；全日志 `request chain hit`=0、`capture request response`=0、`template captured`=0、`silent visit`=0。唯一捕获行 L3095 `capture nearby hit=1`（13:51:46 离开再回来时 viewDidAppear 命中一次）。L1579/2488/3119 三次 `refreshed rows=0`；L3199/3998 `capture missing table=0 list=0 tpl=0`；L3985 resume、L4011/4013 cleared。**刷新身边列表也不触发任何请求/数据钩**。
- 入口/面板/特效日志：L952 起 `entry frame={172,106,96,32} sort={15,108,50,27} reason=sortbar`（位置对）；L984/4015 `panel open frame={81,294,278,320} material=ultraThin+white0.45 tint=0.45 alpha=0.95`；L985/4016 `panel fx open dur=550ms`、L986/4017 `fan go`、L4046 `press card begin`、L4048 `card sweep on=0`、L1008–1010/4121–4123 `panel fx close/fan back/panel close`。日志有，Arue 本轮未判特效可见性，验收硬项保留。

### 崩溃日志（Blued-2026-12-17-135127.ips，脱敏结论，ips 本体不推仓）
- 时间线：该进程启动 13:51:14、崩溃捕获 13:51:26；上面真机日志是**下一次启动**（13:51:28 boot），崩溃不在该日志会话内，面板/开始操作都在崩溃之后的新进程里。
- 异常：`EXC_BAD_ACCESS` / `SIGKILL`，`KERN_PROTECTION_FAILURE`，termination namespace `CODESIGNING`、indicator `Invalid Page`；崩溃线程主线程，栈顶帧在未知镜像（无符号），其下两帧在宿主主程序，再下是 dispatch 主队列/runloop 常规帧。**栈里没有我们 dylib 的帧**；但我们 dylib 与 libsubstrate/libFLEX 当时均已加载，故障地址不在任何已知镜像内——**不能据此断言与注入/钩子无关，也没有证据指向 BHTarget 某个钩子**（崩溃发生在启动后约 12 秒、且下一次启动同批钩子装载与面板操作未再崩）。
- 定性：证据不足以归因。§2 第一优先级做钩子签名审计与可回滚开关，不许写「与我们无关」了事，也不许猜某个钩子是元凶。

### 原版资料结论（2026-12-17 13:54 Arue 补发，本地只读分析；第一优先级证据）
原版此刻仍在 Arue 手机上真跑寻找目标。以下只写结构/键名/计数，内容脱敏：
- **运行日志 `hooo.bin`**（11042 行，12:44:50–13:53:56，即今天中午到刚才）：`[FindTarget]` 3947 行。其中「用户详情请求」1822 次、「访问结束」1823 次——**原版访问动作是逐个发用户详情请求**，节奏与配置间隔 1500ms 量级一致；「本次收集到 N 名新用户(候选=A+B，跳过=N)，队列=N」80 次，其中 41 次收集到新人、单次最多 105 人、队列最多 105，候选两数恒相等（如 264+264、243+243、314+314、368+368）——**候选来自宿主身边数据的两份等量集合**（具体是哪两份集合，资料未直接命名，须按 §1 类表数据流核实，不许猜名）；「静默API请求 page/start/sort_by=online/next_min_dist/next_skip_uid」39 次、响应 39 次且 `code=200 data=0 hasmore=-1`、分页未推进回退宿主补页——**静默 API 在原版也只是兜底且当前返回 0 条，主候选不靠它**；「已触发宿主页脚刷新补页」62 次；「入口已注入 UIView（排序栏右侧，对齐安卓 sortTabBar）」3 次——原版入口是注入排序栏的 UIView。
- **本地存储 `hush_local_store_v1.json`**（11 个顶层键）：`runtime_nt_find_target_config` 为 dict 9 键，当前实值形态：`last_target_count=100000`、`visit_interval_ms=1500`、`silent_run=true`、`skip_recently=true`、`skip_time_value=1`、`skip_time_unit="hour"`、`skip_shadow=false`、`skip_manual_visited=false`、`visit_online_only=false`。`runtime_skip_list` 为 list，元素 dict 三键 `internal_uid`/`avatar_url`/`nickname`（当前 1 条）。`runtime_nt_auto_visit_times` 为 dict 86383 条、值毫秒时间戳、最新一条就在今天 13:53（与日志尾部访问同刻）、近 24 小时 13324 条——**自动访问记录独立存储且持续写入**。`runtime_nt_visit_times` 为 dict 661 条、值毫秒时间戳、最新今天 13:20——与自动访问分开的另一份访问时间表（手动访候选来源，命名对应关系须在结果文件标注证据等级，不许当已证实）。`runtime_nt_relation_states` dict 9013 条、值 int 1–5；`runtime_nt_relation_online` dict 3000 条、值毫秒时间戳。`runtime_nt_fanpai_config` dict 26 键（翻牌子配置，本轮不做，仅证明原版配置形态）。
- **关系事件 `hush_rel_events.json`**：dict 5979 条，值 dict 仅 `in`/`out` 两类 int 键（in 5251、out 1866）——关系进出事件计数结构，非寻找目标主链。
- **图库 KV `hush_gallery_kv_v1.json`**：4 键 `runtime_nt_gallery_show_ids`（402）/`runtime_nt_gallery_names`（2000）/`runtime_nt_gallery_chat_names`（15853）/`runtime_nt_gallery_user_names`（402），值均为字符串——图库/昵称缓存，非寻找目标主链。
- **撤回快照 `hush_recall_snapshot.plist`**：聊天撤回消息快照（content/ts/sid 等键），与寻找目标无关，本轮不引用。
- **与此前推测冲突、已纠正**：①此前把静默 API 当主候选链——原版资料证明它当前 data=0 只是兜底，主候选来自宿主身边数据两份等量集合的收集；②此前猜宿主列表请求走 `UserHTTPRequest.ng_getUserData...`——EXP36 探针真机全零且刷新也不触发，该方法不是当前身边列表的真实调用链（或不在此页面路径），不许再当主链；③访问动作原版是「用户详情请求」逐个发，与我们 `getUserInformationWithUID` 方向一致，但是否同一宿主方法仍须类表+探针证据，不许直接认定。

### 根因定性
1. 功能：四轮候选恒 0。EXP36 证明所选宿主请求/数据钩在真机刷新身边列表时全部零触发；原版资料证明原版主候选来自宿主身边数据集合收集、访问靠用户详情请求、静默 API 仅兜底。**我们错在捕获链选错层**，本轮按 §1 从原版证据链重定位，不许再猜单个点。
2. 崩溃：Invalid Page（CODESIGNING），栈无我们帧但注入镜像在场，证据不足归因；§2 审计+开关先行。
3. 面板：本轮无重叠可读，保持；特效日志有、可见性未判，硬项保留。

## §1 原版对照深挖：证据链 → 探针一次性补齐（第一优先级）
先深挖、后探针，结果文件先交证据链再交命中表：
1. **类表数据流核实**（`objc_meta-7.50.3.txt`，逐个核 encoding 与类/实例属性，结果文件列类名/方法/行号/encoding）：`UserHTTPRequest` 全部方法（确认 `ng_getUserData...` 两版与参数构造类方法在当前页面为何零触发——是页面不走此链还是调用方在别处，只写类表证据能证明的）；`BDNearbyBViewController`、`BDNearbyDataAdapter`、`BDNearbyMakeFriendsSubPageManager`、`BDNearbyMakeFriendsSubPageController`、`URPNearbyFeedService`、`BDNearbyListTableViewCell` 的数据持有与赋值方法（数组属性 getter/setter、`insertNewUerListWithModel:` 已知存在、`setUser:` 已知存在、`setListArray:`/`setAdmsArray:`/`setOriginUserAdsArray:` 已知存在）。目标是定位原版「候选=A+B」两份等量集合在宿主的对应物——**定位不到就写「原版资料未命名、类表未定位」，不许猜集合名**。
2. **探针 v2 清单只从证据推**，每条标注出处：类方法参数构造 `+ng_getUserParametersBySorttype:...`（类表 L72847，EXP36 只探未装钩，本轮装钩打返回键名）；cell 赋值 `BDNearbyListTableViewCell.setUser:`（日志 L405 已探 exists=1 enc `v24@0:8@16`，只打模型类名+计数）；数据适配器赋值组（`setListArray:`/`setAdmsArray:`/`setOriginUserAdsArray:`/`insertNewUerListWithModel:`，只打数组 count+首元素类名）；身边页生命周期（`viewDidAppear:` 已证命中 1 次，保留计数）；用户详情请求候选方法（类表核实后列出，探针只打计数，不打 uid）。旧零触发钩（两条 `ng_getUserData...`、`handleUrl:`）保留计数证明死活，不许再当主链。探针带开关可关、日志节流（首命中+计数汇总）、坏了可回滚。
3. **收集路径**：若探针证明某数据集合真触发且 count 与身边列表人数同量级，同版把候选收集接上（去重、队列、跳过过滤见 §3）；接不上如实报命中表与证据链断点，等下一轮，**不许假装功能完成**。直接读宿主数据集合时只读不写、主线程外不碰 UIKit、禁止同步扫 cell 构建路径与 `visibleCells`。
4. 原版静默 API（page/start/sort_by/next_min_dist/next_skip_uid）只作兜底对照：原版当前 data=0，我们不许把实现押在它上面；要做兜底先在结果文件写清请求构造的原版证据，证据不足写「原版无此证据，本轮不做」。

## §2 崩溃审计（与 §1 并行，第一优先级）
- 逐个核 BHTarget 全部钩子 replacement 签名与日志 L398–408 probe encoding 是否逐字一致（参数个数/类型/block 位置/返回值），长版 13 参方法与 success/failure block 包装重点核；不一致的当场修正并在结果文件逐条报。
- 每个探针/钩子组带独立开关（默认开本轮验证），崩溃可逐组关停定位；install 日志逐组打 ok 与开关状态。
- 结果文件写清 ips 结论边界：Invalid Page、主线程、栈无我们帧、注入镜像在场、崩溃在上一进程启动后约 12 秒。**不许写「与我们无关」，不许猜元凶**；本轮真机若再崩，Arue 发新 ips 后按开关二分。

## §3 功能：原版对照仿制（自动点赞冻结）
每点标注证据出处，无证据不做：
- 配置形态照原版资料：`runtime_nt_find_target_config` 九键（last_target_count/visit_interval_ms/silent_run/skip_recently/skip_time_value/skip_time_unit/skip_shadow/skip_manual_visited/visit_online_only）与面板八卡对应关系逐项标注；单位制分/时/天与原版 `skip_time_unit="hour"` 形态对照（EXP33 规格继续有效）。
- 存储结构照原版资料：自动访问记录与另一份访问时间表分开存（毫秒时间戳 dict）、跳过名单 list of dict（internal_uid/avatar_url/nickname 三键）。我们自己的键名/文件可不同，结构形态对照并在结果文件标注。
- 候选与队列（hooo.bin 收集行）：宿主集合收集→去重→跳过过滤→队列→逐个用户详情请求访问→访问结束推进；候选耗尽触发宿主页脚刷新补页（原版 62 次证据），补页后重新收集；静默 API 仅兜底（§1.4）。
- 筛选联动、由近到远（EXP33 规格+原版截图转录）：只访当前筛选结果；进度小字「访问 昵称 成功-X.XX km（n/上限）」形态对照原版访问结束行（昵称|距离 km|访问结束，脱敏只写形态）。
- 跳过规则全套（原版截图 orig-1..8 转录+配置九键+keys）：跳过已访（分/时/天、实时人数重算）、跳过 🚫（名单结构见上、永不主动访问）、跳过手动访、跳过影子人、仅在线。字段 uid/距离/在线/影子逐个类表核实列核实表；无对应字段写「原版无此证据，本轮不做/只探针验证」，不许猜字段名（is_shadow/is_stealth 已证类表无此属性，不许再用）。
- 静默（配置 `silent_run`+原版截图）：开=不弹窗；关=每 100 人不打扰自动消失提示，触发打日志。
- 跳过显示方式（orig-1 转录）：「仅显示划线标记」/「在用户列表中隐藏该用户」二选一，切换立即生效。
- 名单管理完整形态（orig-2 转录）：总数、逐行移除（不限行数）、导入/导出、清空、关闭；行显示昵称+ID。废弃 ActionSheet 8 行形态。
- 失败定位：任一步失败日志+进度小字标明卡在哪一步（探针未触发哪条/收集 count/解析/字段缺失哪一个），不许只写「等待身边列表捕获」。
- 入口：位置保持排序栏行居中（原版为注入排序栏 UIView，形态对照）；暂停/继续/长按清除状态机保持。
- 自动点赞冻结：横卡保留、计数 0、不弹提醒、不接逻辑、不改点赞代码。

## §4 面板与特效（保持 + 硬项）
- 面板本轮无重叠、浅色可读，保持现状不大改；278 宽近方、八卡等高两列+横卡+取消/开始不压卡；黄圆点点击轨迹不许动。
- 特效验收硬项保留：点击效果即时可见、卡内高光扫过、整面板扇形高光+扇形水波慢推约 1.9s（开左上→右下、关反向、水波纯透明无蓝、EXP28 算法冻结）、展开弹性约 0.55s/收起缩回约 0.38s；每种打日志、结果逐项报可见性自检；日志有但看不见=未实现。减弱动态不门控。

## §5 验收（Arue 测，结果文件附清单）
1. 不崩：冷启动进身边页、刷列表、开面板、开始/暂停/清除全程不闪退；崩了发新 ips。
2. 入口居中排序栏行、不压筛选图标/虚拟定位条；离开身边页隐藏；黄圆点轨迹照常。
3. 面板无重叠可读保持；特效肉眼可见（硬项）：点击反馈、高光扫过、扇形方向对，减弱动态开仍可见。
4. 功能：日志有证据链+探针命中表；接上收集的，筛任一条件开始→只访筛选内、由近到远、进度逐人推进、不跳主页、耗尽补页再收集；接不上的，结果如实报断点，不报生效。
5. 双账号访客：A 开寻找目标访问 B，B 访客列表出现 A=访问成立；没有=详情请求不算访问。
6. 跳过已访/仅在线分/时/天实时重算；🚫 名单完整形态+划线/隐藏；静默关每100人提示、开不弹（功能接上时验）。
7. 自动点赞冻结：计数 0、不弹提醒。
8. 回归：白块、悄悄看两开关、虚拟定位/水波纹、隐私相册/角标/无水印照旧。

## §6 沙盒清理与交付
编译前清 .theos 缓存/旧产物/临时/旧日志，目标低于 18GiB 的 80%，清理前后数字本轮实测（不许沿用旧数）；超 85% 先清。Altare 查控制台现地址。结果 `results/album-city-37.md` 立即推写明 commit；三件套同名覆盖 builds/；tag 核对 076ALBUMCITY37 在位、36 不残留；证据链、探针命中表、钩子签名审计表、字段核实表、每实现点证据标注写进结果文件；无原版证据项逐项标注「原版无此证据，本轮不做/只探针验证」；未证实不报全功能完成。原版资料本体与 ips/日志不推仓。
