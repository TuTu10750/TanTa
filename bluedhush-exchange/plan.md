# BluedHush 全功能复刻计划书 v2（GPT 审查修补版）

## 0. 目标与完成标准

- 目标：复刻 BluedHush 5.19.4 插件（宿主 Blued 7.50.3 脱壳版）的全部功能，自制工程，真机跑通。老师全权授权逆向（含授权码解锁破解），仅限课程作业，不得盈利、不得对外分享。
- 完成标准：原版每个功能都有；真机自签测试通过；Arue 本人审查通过。编译成功、静态分析完成、部分功能可用，都不算完成。
- 执行分工：沙盒 1（Altare）唯一执行地，`/root/bluedhush/project`；Minis 平时待机，只有 Arue 说「执行」/「继续」才拉指令执行；Arue 只做真机测试。

## 1. 现状（2026-12-02）

- 任务 001–026 完成，构建走到 -44。-24 全量 118 钩子真机稳定；-28 悬浮球；-36/-37 面板关闭与 sid。**-38 复测结果（2026-12-02 14:01–14:05，hush-f2d107da.log）**：卡死修好（58 次复检开始/完成，每 5 秒一次），快照正常（库 0→21 条，sid=100938367 真数字），但 56 次完成行是「无db实例 跳过」，比对 0、还原 0；测试里真撤回过一次，日志完全没显示——功能证实没生效。根因：复检拿数据库句柄走 `[GJIMDBService sharedInstance]`，返回 nil；原版不用单例，宿主数据库服务是自建实例。修法（GPT 审查通过，回复「方案可执行」）：改从已钩住的数据库方法缓存活实例，见任务 021。**-39 复测结果（2026-12-02 14:48:50–14:48:55，hush-3525be2e.log + Blued-2026-12-02-144857.ips）**：实例缓存修好了（层①②通过），但进聊天 5 秒就闪退——批量查库 `p_getAllMessagesWithToken:complete:` 刚发起就崩，`-[NSTaggedPointerString sessionId]`，宿主对 sid 字符串调了 sessionId；原版 dylib 里批量方法出现 0 次，原版只用逐条 `p_messageWithToken:msgId:`。修法（GPT 2026-12-02 14:54 有条件通过「方案可执行」）：先查证（types + 宿主反汇编 + 原版调用链 + 原版逐条线程/返回语义），批量方法契约证实才保留，否则退回原版逐条查询；「缓存 token 对象」只是待证假设，见任务 022。**任务 022 结果（Minis 2026-12-02 15:14 推回，commit 125093a0）**：反汇编实锤批量方法 block 内对 token 发 sessionId（崩溃点 0x1c69a78），逐条方法同样对 token 发 sessionId，两个方法的 token 都必须是会话对象；修法退回逐条查询 + 缓存宿主真实 token 对象（NSMapTable strongToWeak，sid→token，没 token 跳过不传字符串；逐条查询放 sDbQueue 串行）；编 -40（deb 144,604 字节、dylib 861,456 字节，批量方法 0 次、逐条 2 次，119 钩子）。**GPT 审查任务 022 结果（2026-12-02 15:17）判定「暂缓上机，补齐三项核查后放行」**：修复方向正确，原版 dylib 缺失可以接受；但须先补齐 completion 队列归属（排除 sDbQueue 等 completion 的死锁）、4 秒超时迟到回调处理、NSMapTable 锁与强引用三项核查；不要再用真机崩溃替代本应完成的静态核查。见任务 023。**任务 023 结果（Minis 2026-12-02 15:5x 推回）**：核查 1 通过（completion 在宿主 [self+8] 内部队列执行，sDbQueue 自建私有、宿主零引用，结构性无死锁）；核查 2 不通过已修（-40 还原在 4 秒兜底触发，查库超 4 秒会漏还原；-41 改为全部 sid 查完才还原，4 秒只告警）；核查 3 部分通过、格式已修（锁与强引用通过，sid 统一走 longLongValue→%lld）；编 -41（deb 144,260 字节 SHA fc6aa4b3…、dylib 860,976 字节 SHA 639ce63a…、plist 305 字节 SHA 4f552146…，本地 ~/workspace/bluedhush-exchange-fetch/BluedHush-41.*）。**GPT 审查任务 023 结果（2026-12-02 15:53）判定「暂不直接批准上机，补充一项代码核查后放行」**：三项核查基本通过，只剩 `sDoneSids >= sTotalSids` 完成计数的同步语义要确认（sTotalSids 入队前确定、每 sid 只计数一次、计数与还原触发状态同一锁/串行规则保护、无 token 跳过 sid 是否计入完成数），不要扩大任务范围。见任务 024。**任务 024 结果（Minis 2026-12-02 16:0x 推回）**：核查 1 通过（sTotalSids 入队前一次赋值，查询期间只读）；核查 2 有隐患已修（-41 完成时无条件 sDoneSids++，无去重；-42 统一到 HushSnapMarkSidDone，锁内 containsObject 检查后才移除并递增）；核查 3 通过（计数与还原触发状态同锁保护，-42 把算 allDone + 触发还原收进单点）；核查 4 有 bug 已修（-41 跳过分支计入完成数但不检查 allDone，最后一个 sid 走跳过分支会漏还原；-42 跳过分支也走统一完成函数，三条路径统一）；编 -42（deb 144,256 字节、dylib 861,136 字节）。**GPT 审查任务 024 结果（2026-12-02 16:03）回复「方案可执行，-42 可以进入真机复测」**：四项核查全过；批准仅代表静态核查通过，不代表防撤回最终功能已验收；真机观察 6 项运行时边界。**-42 真机复测结果（2026-12-02 16:04:46–16:05:36，hush-4fd69da6.log 8546 行）**：不闪退，10 轮复检全部完成，快照 13→19 条，实例缓存正常（层①② 10/10），但逐条查库发起 0 次、比对 0、发现撤回 0、还原 0——功能未生效。根因：每轮都在「逐条查库跳过 sid=100938367 无缓存token」停住，但宿主 50 秒内 3 次给这个 sid 传 token（class=GJIMSessionToken）；日志行号证明 16:05:11 写入（行 6174）先于同秒复检读取（行 7462），时序已排除。三候选：H1 弱引用失效（strongToWeak，宿主每次传不同 ptr，现造现丢）、H2 键类型不一致（打印相同、查表失败）、H3 缓存实例/生命周期不一致（GPT 补出：不同 map 实例、每轮重建/清空、写查 sid 不同源、他处清理）。**GPT 审查 -42 复测（2026-12-02 16:07–16:09）判定「方案有条件可执行」**：H1/H2 合理但未证实，H3 必须补查；不要未经验证直接改强引用，先诊断日志区分三者再定引用策略；统一键构造与诊断日志通过（补 map 指针）；-43 判据拆缓存/查询/比对三级；后备路线优先查 BDMessageViewController 的活对象，绝不自行构造 GJIMSessionToken；-42 稳定部分冻结。见任务 025。**任务 025 结果（Minis 2026-12-02 16:1x 推回）**：H2 静态排除（写侧 `[sidObj longLongValue]→%lld`，读侧快照 sid 同格式化路径，两侧键都是 NSString 十进制数字串；-43 统一成单一函数 HushSnapSidKey）；H3 静态排除（sTokenBySid 全局唯一 static 实例，声明 56 行，只在 HushInstallAntiRecallSnapshot 602 行初始化一次，复检只重建 sPendingSids/sToRestore 不碰它，无 removeObject/removeAll）；H1 静态无法证实（不同 ptr 不能证明对象已释放，判定留给 -43 诊断日志的「值nil=是/否」）；-43 只做 GPT 批准的两项（统一键函数 + 诊断日志链五处 + 跳过日志改真实状态，删「宿主未用该会话查过库」），未改强引用；编 -43（deb 144,958 字节、dylib 861,248 字节）。后备路线调查：路线 1 BDMessageViewController.currentSessionModel（GJIMChatSessionModel，getter @16@0:8）最贴近当前聊天，但与 token 真实类 GJIMSessionToken 类不同，需确认转换路径；路线 2 GJIMSessionService 会话表可拿列表、需定位当前会话 token；路线 3 byToken 方法族是操作类方法、非取活 token；绝不自行构造 GJIMSessionToken。**GPT 审查任务 025 结果（2026-12-02 16:21）回复「方案可执行，-43 可以进入真机复测」**：H2/H3 排除证据充分，H1 交给日志验证正确；-43 改动范围符合要求，日志链能区分六项；后备路线顺序合理，特别认可没把 currentSessionModel 直接当 GJIMSessionToken 用；本次许可是诊断版上机许可，不是最终验收；冻结要求继续保持。**-43 真机复测结果（2026-12-02 16:29:25–16:29:30，hush-4e5c7e37.log 2804 行，1 轮复检）**：不闪退，复检完成 1 轮（快照 20 条，层①②通过），但逐条查库 0 次、比对 0、发现撤回 0。诊断日志五处齐全，**H1 证实**：16:29:27 写入前 token 活（GJIMSessionToken，sessionId __NSCFNumber 100938367），同秒写入后 map=0x14265a680 条数=1；2 秒后 16:29:29 同一 map 同一键读取，命中=否 值nil=是 token指针=0x0 map条数=1——弱引用失效实锤；H2/H3 运行时也排除。**GPT 审查 -43 复测（2026-12-02 16:33–16:34）回复「方案可执行」**：H1 证实、证据链完整；强引用+清理机制方向正确，守 5 条边界（只留当前会话、按 sid 精确清理、查询期间局部强引用、清理不破坏在途查询、不碰冻结项），清理必须真实执行、用日志证明；原版挂载只读调查范围合理（不改挂载内任何文件，调查发现不直接用于本轮修改，有差异记录证据留待下轮；dylib 不存在或无法反汇编要明确报告限制，不用字符串搜索冒充调用链）；-44 判据三级分开，缓存恢复不等于功能修复，最终验收必须有真实撤回事件；上次只有 1 轮复检，不能据此判断所有切换和清理场景。**Arue 2026-12-02 16:32 补充：已把装了原版插件、功能全部正常的 app 沙盒文件夹挂载给 Minis（/var/minis/mounts/blued 原版插件，可写），Minis 可翻阅原版运行数据。**见任务 026。**任务 026 结果（Minis 2026-12-02 16:4x 推回）**：sTokenBySid 从 strongToWeak 改为 strongToStrong；新增 HushSnapPruneTokensExcept(keepSid) 按 sid 精确清理，会话切换时在 HushSnapSetCurrentSid 里 sid 变化时调用；清理日志记保留 sid、清理前条数、清理的 sid、剩余条数；五处诊断日志保留，冻结项未动；查询时取局部强引用再锁外执行；p_getAllMessagesWithToken=0；编 -44（deb 145,614 字节、dylib 861,728 字节、plist 305 字节）；119 钩子、快照独立安装 0。原版挂载只读调查：原版 dylib 不存在（沙盒只有运行时数据，dylib 在 app bundle 内未挂载），明确此限制、无法反汇编调用链；运行时证据：Documents/hush_recall_snapshot.plist（8.7MB，原版快照持久化，key=<sid>:<msgId>、value=完整消息 dict）、hush_recall_intercepted.plist（已拦截撤回 id 列表，几百条）、pending 空数组、scheduled 空 dict；四项差异留待下轮（持久化、完整消息、key 分隔符、原版是否实时查库证据不足）。**GPT 审查任务 026 结果（2026-12-02 16:44–16:45）判定「-44 暂不放行真机复测」**：修复方向正确，5 条边界中 4 条已落实，唯一缺口是旧会话延迟写入可能重新污染缓存（写入函数若不检查当前 sid，旧会话 A 的延迟回调会在切换到 B 并清理后把 A 重新放回 map）；只补一个最小核查，回答 4 个问题（写入时是否检查写入 sid 等于当前 sid；该检查与会话切换清理是否具有一致的同步保护；是否存在旧会话延迟写入在清理后重新进入 map 的路径；map 的读、写、清理是否全部由同一把锁保护），四项全有代码证据则批准 -44 上机，不成立则只修这个生命周期竞态；挂载调查证据区分清楚，四项差异留待下轮合理；另纠正：intercepted.plist 只能证明原版保存了撤回 ID 记录，不能证明每条消息都成功还原，需原版日志或消息状态补充证据。见任务 027。
- 静态：82 个 Hush 类、136 项开关默认值（静态分析口径）、613 条 hook 清单（465 可直接用，真正丢的只有 2 个自有类）、GJIMDBService 74 方法、HushLicense 校验链已摸清、工程骨架 36 文件。
- 运行时证据（TanTa 仓库 `bluedhush-sandbox-data/`）：模块数据 23 文件、宿主 12 个 SQLite 库、原版日志 hooo 19478 行、Preferences（宿主 plist 4224 键、**82 个 `switch_*` 运行时开关**、授权三键 `hush.license.code/activated_at/local`）。已验证：sid 取自 `BDMessageViewController.sessionId`（long long）；快照键 `sid:msgId`；原版复检是前台全量 + 后台队列比对、主线程零 I/O（180–210ms）；撤回通知 type=55，自撤放行；开关存宿主 NSUserDefaults 的 `switch_*` 键。
- **强制前置条件（不限于阶段 0）：本地工程同步沙盒 1 的 -38 改动，是下次打包前的强制前置条件**，不只附属于阶段 0；否则沙盒验证通过、本地构建仍用旧代码。

## 2. 阶段划分（按顺序，一阶段一任务号，编号见第 3 节）

- **阶段 0 — 门（任务 027，GPT 暂缓 -44：核对 token 缓存生命周期竞态）**：Minis 按任务 027 只读核对 GPT 的 4 个问题（HushSnapCacheToken 写入时是否检查写入 sid 等于当前 sid；该检查与会话切换清理是否具有一致的同步保护；是否存在旧会话延迟写入在清理之后重新进入 map 的路径；map 的读、写、清理是否全部由同一把锁保护），逐项贴代码证据。四项全成立则 -44 直接放行，不改代码；任一不成立则只修这个生命周期竞态（写入侧加当前 sid 校验 + 统一锁保护），不动其他冻结项，编 -45。判据分三级：缓存恢复级（写入后读取命中、token 非 nil、map 指针与 sid 一致、清理日志齐全）→ 查询恢复级（逐条查库实际执行、成功数增加、结果合理）→ 比对恢复级（有效比对记录、识别快照有库中无的消息、还原写库成功）；最终功能级（现发新消息、现撤回 → 发现撤回>0 → 消息还原）。缓存恢复不等于功能已修复；没有真实撤回事件不能宣称最终验收。通过进阶段 1；不通过则 Minis 按复测日志修（同一修法最多两轮），修好重测。复测必须包含一次新的真实撤回事件。原版 dylib 缺失已被 GPT 接受，不必为此停工；不要再用真机崩溃替代本应完成的静态核查。
- **阶段 1 — UI 收尾（任务 028）**：面板中文标签；快滚行数翻倍。验收：面板全部中文显示；**相同屏幕尺寸、相同内容下记录原版与复刻版可见行数**（防字体/间距/适配歧义）；「不丢行」含快速滚动、连续加载、边界位置检查，不只静态显示。
- **阶段 2 — HushLicense（任务 029）**：授权校验链复刻；`hush.license.*` 三键读写；`switch_license_bypass`、`switch_local_vip`、`switch_bypass_jailbreak`。验收：未激活态受限功能关闭（与原版 hush.log 一致）；激活态功能放开；绕过开关行为与原版一致；**对照用相同宿主状态；三键的读取、写入、状态转换分别核对，不只看最终功能开没开；授权持久化异常与功能钩子异常分开归类**。
- **阶段 3 — Gallery（任务 030）**：相册四件套格式复刻（`hush_gallery_kv/index`、`hush_album_badge/pics`）；钩 `Blued.BDSCallPhotoBrowserController` 左右按钮；闪照抢救 `hush_flash_converted.plist`（`photo` 键，`sid:msgId`）。验收：角标三数（actual/locked/declared）**相互关系**与原版 JSON 一致；闪照区分**记录生成、记录读取、实际显示**三段行为分别验收。
- **阶段 4 — Location（任务 031）**：`switch_virtual_location`、`switch_ip_location`、`switch_location_sim`、`switch_real_location_mask`、`switch_fold_coord`；高德偏好对照。验收四项：虚拟坐标是否生效；IP 定位与模拟定位是否相互影响；附近列表距离是否与坐标变化一致；**关闭开关后是否恢复宿主原始行为（回退）**。
- **阶段 5 — Stalk+Spy（任务 032）**：访客侦测（`hush_spy_visitors.json`）、消失追踪（`hush_vanished.json`、`runtime_vanished_observed`）、关系事件（`hush_rel_events.json`）、签名变更追踪（`runtime_stalk_changes`）。验收：四种文件格式与原版一致；**区分「原版确实产生了该事件」与「复刻版正确记录了该事件」**，以后者为准。
- **阶段 6 — Nearby（任务 033）**：附近签名缓存（`hush_nearby_sig_cache_v1.json`）、追踪请求模板（`hush_track_template.txt`、请求头 `hush_track_headers.plist`）、ProfileIntel、FindTarget、FanPai。**三个子模块保留独立身份、分别验收，不合并成一个整体验收。** ProfileIntel 验收：明确输入、输出、允许误差（日志 10410 行是体量，不是复杂度）；资料栏体型/角色锚点计算按输入输出对照核对。
- **阶段 7 — Purify（任务 034）**：净化。验收：**先从 hooo 日志 Purify 3043 行里逐项建立净化行为清单**（每项对应原版日志证据位置、相关开关、复刻结果），区分成功执行 / 条件不满足 / 执行失败；所有已确认的净化行为均有对应验证结果。3043 行是证据规模，不是验收清单本身。
- **阶段 8 — Unlock（任务 035）**：解锁类开关逐项复刻，以原版 82 个 `switch_*` 运行时键名为最终依据，不自行推断或创造键名：`switch_follow_unlock`、`switch_visitor_unlock`、`switch_blacklist_unlock`、`switch_blacklist_jump`、`switch_secret_view_all`、`switch_exchange_peek`、`switch_exchange_unlock`（两个独立键）、`switch_fair_exchange`、`switch_privacy_unlock`。验收：每项开关开/关行为与原版一致。
- **阶段 9 — Privacy（任务 036）**：隐私类开关，按原版 Preferences 核对的三个独立键分别列入：`switch_screenshot`、`switch_block_device_upload`、`switch_no_data_collect`、`switch_bugly_off`、`switch_device_fake`、`switch_device_intercept`、`switch_device_empty`（三个独立键，各有含义）、`switch_chat_watermark`。验收：逐项核对原版开关行为。
- **阶段 10 — Backup（任务 037）**：备份。验收结构清单：`uid_昵称` 目录命名、目录层级、`msg_backup_info` 文件结构、文件名、字段、记录关系、与原版备份元数据对照。边界保留：照片本身不入库、不验证内容、不增加照片内容验证任务。
- **阶段 11 — Risk（任务 038）**：风险名单（`hush_risk_users.json`，source=诈骗）；RiskDevice / RiskEnv / RiskNet 各建原版日志对照项（分别对应设备 / 环境 / 网络风险行为），区分风险数据记录、风险判断、开关行为；`switch_risk_user_block`、`switch_risk_login_bypass` 分别验收，不以名单 JSON 格式正确代替功能验收。
- **阶段 12 — 全量回归（任务 039）**：(a) 119 钩子逐项核对安装；(b) **613 条原版 hook 覆盖归档**：每条标明已直接复刻 / 已通过替代实现覆盖 / 原版已失效或不再使用 / 确认缺失及原因——不要求 613 条全装，也不改已确认的替代方案，证明的是功能覆盖率，不只是钩子安装数；(c) **82 个运行时 `switch_*` 开关逐项真机核对开/关**（136 项静态默认值只作参考，不相加、不当作新增实现量），并建立开关与各阶段的对应关系，防遗漏、防重复验收；(d) 各模块对照原版沙盒数据复核，出汇总报告。全部通过才算完成。

## 3. 执行格式（每阶段固定）

- 一阶段 = 一个任务号：**阶段 0=027、1=028、2=029、3=030、4=031、5=032、6=033、7=034、8=035、9=036、10=037、11=038、12=039**（任务 020、021、022、023、024、025、026 保留为阶段 0 历史记录，不覆盖、不删除）。任务书沿用 019 的格式（背景 / 做 / 回 / 项目规则），只写当前阶段，覆盖重写 `instructions.md`；**每次覆盖时必须保留 019 中的项目规则及本计划的铁规则，只替换当前阶段的任务内容**，不丢全局规则。
- 每阶段交付：全量 `.deb` + 解出的 `BluedHush.dylib`、`BluedHush.plist` 到 `bluedhush-exchange/builds/`（只留最新一个）；结果写 `bluedhush-exchange/results/<任务名>.md`。
- 每阶段 Arue 真机测，通过才进下一阶段；不通过按日志修，同一修法最多两轮。
- 构建产物统一只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式，不带版本号）；本地存档保留带版本号的原文件。

## 4. 铁规则（每阶段任务书逐条确认）

1. 写替换函数前先核 `objc_meta.txt` 的 types 行，禁止默认 `void(id,SEL,id)` 模板；读字段用 KVC 直取，禁止 performSelector。
2. 同一方法只装一套钩子；快照抓取合并进已有替换函数，不独立安装。
3. 新钩子首行先记入口日志；入口日志为 0 时只查安装、不改函数体。
4. 复检/查库不许同步阻塞主线程；还原写库走专用串行队列。
5. 同一修法最多两轮，两轮不行换思路。
6. 开关值读写宿主 NSUserDefaults 的 `switch_*` 键（82 个），不用自建 suite、不用 HushKey 键名。
7. 编译 -j1（沙盒 2G 内存）；release 打包加 `DEBUG=0`；沙盒改动同步回本地工程。
8. 验收以原版沙盒数据/日志为对照，缺对照的先补证据再动手，不猜。
9. 真机测试两轮毫无进展，就换思路：从第一性原理出发，找到最本质的原因，修复那个，不要在原路子上继续补。
10. 不要只考虑改动的直接效果，继续推演它的二阶、三阶影响，尤其关注对其他模块、用户行为、系统复杂度和长期维护成本的潜在影响。
11. 跨领域思考：其他领域里有没有类似的方案，用跨领域的方式全面思考，找到最优解。
12. 先假设当前认为最合理的方案是错误的。站在最强反对者的角度，寻找能够推翻它的证据、反例和边界情况，然后重新评估方案，看看有没有更好的解法。

## 5. 资料清单（对照用）

- 静态：`~/workspace/bluedhush-work/`（classes/funcs/hooks/defaults/objc_meta 相关 json、orig-log）。
- 运行时：TanTa 仓库 `bluedhush-sandbox-data/`（01 模块数据、02 宿主 DB、03 hooo 日志、04 SDK、06 杂项、Preferences）。
- 阅读笔记：`~/workspace/bluedhush-work/sandbox-data-notes.md`。
- 规则：`~/workspace/custom-skills/bluedhush-hook-discipline/SKILL.md`。
