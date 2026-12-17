# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 EXP43）

> **最高铁律（Arue 2026-12-17 13:24 + 15:09 + 15:15 CST）**：「有原版对照，不要猜不要推理」；「先补齐证据再动，不要再做无用功」。逐项对照原版完美实现；无证据不写修法、只写探针；不许把推理写成结论。每实现点标证据出处（原版资料键名/orig-log/类表 encoding/原版录屏转录/本轮真机日志行号/ips 字段）。需要 Arue 补的证据 §8 单列。
> 原版资料本体不推仓；任务书/结果脱敏（uid/昵称/内容/精确坐标不进）。

## 给 Minis 的对接信息
- 本任务 EXP43，tag `076ALBUMCITY43`，基线 EXP42（分支 `albumcity42` 头 `c1e4b99`，结果 `results/album-city-42.md`）。Arue 2026-12-17 17:12 CST 真机反馈原话：「点击我的页还是闪退，查看他人主页未退回」。无截图，本轮无附图，证据转录见 §0；日志/ips/sqlite 本体不推仓。
- 范围：原版已实现功能对照仿制 + 已定版面板/虚拟定位规格。**自动点赞继续完全冻结**（横卡禁用、计数 0、单位保持「天」、不弹提醒、不探动态 ID）。翻牌子/在线按距离排序/抓特务不在本轮。
- 项目：Ai-TuTu `projects/bluedhush/`；交换仓 TanTa `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入。
- 编译：Altare Theos arm64（-j1/-j2，地址编译前查控制台，结果写地址/命令/EXIT）→ 三件套只叫 `BluedHush.deb/.dylib/.plist` 同名覆盖推 `builds/`；结果 `results/album-city-43.md` 立即推写明 commit；installed=0 不许交付。
- 红线：白块 EXP12 定版栈（277→140、header 透明、筛选钉位、不重引入 contentInset/contentOffset、`bd_statusBar_H` 不碰）；悄悄看 EXP32 逻辑不改（二分关停验证后恢复原样）；虚拟定位 EXP30 形态/水波纹 EXP28 冻结（只动启动注入时序）；隐私相册 islock=1/isAccessOpen=0；聊天闪图 REV23F1 冻结；黄圆点 touch_trail 不动。
- 参考：`reference/exp33-target/` 定型面板与原版八图、`reference/exp40-original/` 原版冷启动四帧、`reference/exp41-fail/`、类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`、EXP33–42 规格，冲突以本任务书 §0 证据为准。

## 铁律
- 有原版对照，不要猜不要推理；无证据项写「原版无此证据，本轮不做/只探针验证」；结论与推测分开。
- 原工程只对照不照抄（REV10 教训），融进自有结构重写。
- 同一方法一套钩；新钩首行入口日志；写 replacement 前核类表 encoding 与类/实例属性；install ok 不算数，入口日志才算。
- 探针一次性补齐、带开关可回滚、去除只做一次。
- 删文件先问 Arue；密钥不存不回显；日志脱敏只打计数/键名/类名/布尔/距离量级。
- 减弱动态常开，面板效果不得被它门控。

---

# EXP43 我的页闪退根治轮（计数保持、点赞冻结）

Tag：076ALBUMCITY43。优先级：①我的页闪退根治（延迟回调逐处审计+带开关二分）②离开身边页 UI 全停补全 ③启动定位宿主层 ④面板细节。计数每开始从 0 已真机成立，本轮保持不回归。

## §0 失败证据锚点（脱敏）

### Arue 反馈转录（17:12 CST，无截图）
点击我的页还是闪退；查看他人主页未退回。

### 真机日志（BHOverlay-a579c67a.log，3988 行，17:10:55–17:12:01；不推仓）
- 基线：L869 `v42 install build=076ALBUMCITY42`；L890 `hooksw setUser=1 list=0 insert=0 setList=0 feed=0 nearby=1 like=1 block=1 actual=00100011` 安全态（actual 位序结果仍须标注）。
- **计数 1 起成立**：三次开始 L1698/L3062/L3228 均 `v42 start done=0 skipVisited=102/104/104 limit=100000`；首 success 分别 done=1（L1717/L3078/L3245），本轮 success 共 26 次、failure 0，末次 L3988 done=16。EXP42 计数归零真机通过，保持。
- 主页未退回（Arue）；但 nav 探针 L1576/L1740/L2274/L3133/L3263/L3619/L3725/L3831 共 8 次 `v42 nav pop hit=N ourFrames=1 topBefore=BDHomeViewController`——ourFrames=1 与 Arue「未退回」并存，归因方法仍未标注（手动返回栈含我们帧不能判定是我们触发），探针须打完整调用栈我们帧 offset+topVC 前后，不许只打布尔/计数。`no auto-pop silent visit` 25 次。
- **离开身边 UI 未全停成立**：`v42 sweep skip not-nearby` 仅 5 次且全在启动期 top=(null)（L966–L1149，17:10:56）；其后 topVC 多次 BDHomeViewController（L1563 起共 17 条 bar show/hide）期间 `walk purge` 仍 953 条持续到 L3953（17:11:48）——sweep 门控只挡了一条路径，walk purge 在非身边页照常高频动作。因果未证，但「UI 全停未做」是事实。
- 启动定位：首 builder L1959（17:11:07）`latMatch=0 lngMatch=0 hasTarget=1`，L2694（17:11:15）起 =1——首请求仍真实坐标，约 8 秒后对齐，宿主层未修成立。
- 我的页：全日志无 BDMine topVC 转换、无底栏点按记录，末行 L3988（17:12:01）visit success done=16 后戛然而止。Arue 报点我的页闪退；日志进程那次崩溃的同进程 ips 未随附（见下），触发点未证实。

### 崩溃 ips（Blued-2026-12-17-171023.ips；不推仓）
- **仍是上一进程**：procLaunch 17:10:17、captureTime 17:10:21；日志进程 17:10:55 才 boot。两进程不能混算；同进程 ips 连续两轮缺失，是当前最大证据缺口（§8）。
- 上一进程：EXC_BAD_ACCESS/SIGSEGV、KERN_INVALID_ADDRESS at 0x2、主线程；栈 objc_retain ← BluedHush.dylib offset 432264 ← 宿主三帧（497512/495156/493792）← __NSFireDelayedPerform ← CFRunLoop timer 回调。offset 与 EXP42 上一进程 431272、EXP39 SIGABRT 431396 同量级——延迟 perform 回调里 retain 无效地址、我们帧在栈，嫌疑区域一致成立；无符号不能定性到函数，不写无关、不猜元凶。§1 须符号化该 offset（本地 dylib 符号表/atos 等价手段）并逐处审计。
- sqlite：Statistics（Client 0/Event 0/Apm 2）、gciopdb（applife 5/eventtrack 1388 埋点）——无我的页/导航/计数证据，不推理、本体不推仓。

### 原版对照（exp40-evidence-original.md + 冷启动录屏）
- 冷启动状态行 0.78 秒虚拟定位生效、首批 58 人定位后量级、宿主坐标层生效；可离开列表页自动访问（运行中进主页/来访不被返回不闪退）；计数每开始从 1 推进、跳过人数另显（本轮已对齐）；详情请求产生访客记录；收集时跳过判定、宿主页脚补页、静默 API data=0 兜底、队列顺序访问（无由近到远）。

### 根因定性（只写证据成立的）
1. 计数 1 起、主页未退回：Arue+日志成立，保持。
2. 我的页闪退：Arue 报告成立；上一进程 ips 延迟 perform+objc_retain 0x2+我们帧成立；日志进程同进程 ips 缺，触发点未证实。逐处审计+带开关二分定位，不许再只加门控交差。
3. 离开身边 UI 未全停成立（walk purge 953 条非身边页持续）；与闪退因果未证。
4. 启动定位首请求 latMatch=0 成立，宿主层时序未修。

## §1 我的页闪退根治（第一优先级，逐处审计带开关二分）
- 符号化：用本轮/EXP42 dylib 符号定位 offset 432264/431272/431396 对应函数，结果写函数名+证据；符号化不了写明手段与失败原因，不许跳过。
- 逐处审计表进结果：全代码搜 performSelector:afterDelay:、NSTimer、CADisplayLink、dispatch_after、延迟 block——每处列：位置/触发条件/捕获对象强弱（weak/strong/assign）/目标释放后行为/开关名。我的页相关钩（BDMineViewController2/3、BDMineHeaderView3 collection/header/layout，日志 L679–691 安装清单）逐处 encoding 核对。结论与探针分开。
- 带开关二分补齐（默认全开=现行态，各可单独关、关停打日志）：寻找目标组 / BHRemove walk 组 / 白块组 / 虚拟定位条组（含 bar timer）/ 面板 displaylink 组 / 悄悄看组 / no_mine_vip+no_mine_service 组 / nav 探针组。真机逐组关点我的页定位到组修到组；不许全关交差；悄悄看二分后恢复原样。
- 延迟回调修复原则（证据驱动）：目标/捕获对象改 weak 并判空、离开页面取消未触发延迟任务（cancelPreviousPerformRequests/invalidate）、回调先判 topVC 与对象存活；每处改动标审计表行号，不许无审计批量改。
- nav 探针补全：pop/dismiss/tabselect 打调用栈我们帧 offset+topVC 前后类名，替代 ourFrames 计数归因。
- 验证点：运行中与未运行各点我的页停留 10 秒、来访 10 秒、主页 10 秒、聊天 10 秒不闪退不被返回；刷新十次不崩；崩了 ips 与日志同进程且定位到组已修（证据说话）。

## §2 离开身边页 UI 全停补全
- topVC 非身边时全部停：sweep、walk purge、入口/定位条重排、面板 displaylink、白块校验、列表刷新/footer 补页；只留访问请求、计数、持久化。回身边恢复。UI 动作先判 topVC 并打 skip 日志（类名+计数，不刷屏：同类每秒至多一条汇总）。
- 验证点：进主页/我的/聊天期间 walk purge/sweep 日志为 0（或只有 skip 汇总），访问计数继续推进；回身边入口定位条正常、白块不回归。

## §3 启动定位宿主坐标层（多轮未修，本轮必须动）
- 对照原版时序：查虚拟定位启动写入/触发宿主重新定位刷新与首屏请求先后，启动即写入并触发，冷启动首 builder latMatch=1、首批定位后量级；参数 builder 只读探针保留不改入参（默认态结果写明）。
- 四时刻日志：install 完成/宿主重新定位刷新/首 builder/首 setUser 顺序+布尔。切址/关开清旧队列重收集打清除数。队列收集/访问序号对应日志；字段表与九键-八卡表补给。

## §4 面板细节（多轮欠账，本轮交表）
- 逐卡核字表（定型文案逐字）：100000；1500 毫秒；跳过已访 24 时「该时段内已访 N人」；🚫「标记的人 · N人」；手动访「手动访问过 · N人」；静默「关则每100人弹窗」；影子「分身定位」；仅在线 30 分「内上线过才访问」；点赞横卡 1 天「已点赞 0 · 冷却中 0」冻结禁用；取消/开始。零截断零重叠。
- 约束/栈布局废手算 frame；开/关态+持久化+重开一致；材质虚拟定位定版实参写出处；特效硬项点击可见/卡内高光/扇形高光+水波 1.9s 开左上→右下关反向纯透明无蓝/展开 0.55 收起 0.38，逐次日志，看不见=未实现，减弱动态不门控，黄圆点不动。
- 缺口同轮：静默关每 100 人提示、划线/隐藏、名单完整形态（总数/移除/导入导出/清空/关闭、三键含 avatar_url），无原版证据标注。

## §5 非回归与验收
- 基线保持：计数 1 起、刷新不崩、能访问、success 才计数、hooksw 安全态（actual 位序写明）、主页未退回。
- 回归：白块/筛选、悄悄看、虚拟定位条/面板/水波、隐私相册/角标/无水印、聊天闪图、黄圆点；双账号 B 访客出现 A。无逐项证据不报通过。
- Arue 验收：①我的/来访/主页/聊天各停 10 秒不崩不返回（运行中+未运行）；②开始计数仍 1 起、跳过人数不归零；③冷启动首屏定位后、首 builder latMatch=1；④刷新十次不崩；⑤面板核字/开闭/特效可见、点赞卡点不动天；⑥回归四项。

## §6 沙盒清理与交付
编译前清 .theos/旧产物/临时/旧日志，目标 <18GiB 的 80%，前后数字本轮实测不沿用旧数，超 85% 先清。Altare 查现地址，结果写地址/命令/EXIT。结果 `results/album-city-43.md` 立即推写 commit；三件套同名覆盖；tag 076ALBUMCITY43 在位、42 不残留；offset 符号化结果、延迟回调审计表、二分逐组表、UI 全停日志证据、四时刻表、字段表、九键表、逐卡核字表、每点证据标注、§8 状态进结果；未证实不报全功能完成。

## §7 交接刷新
HANDOFF 以 §0 为准：EXP42 计数 1 起/主页未退回成立，我的页仍闪退（上一进程 ips 延迟 perform 我们帧、同进程 ips 连续两轮缺）、离开身边 walk purge 未停、启动定位首请求未对齐、面板欠账。旧状态不带入。

## §8 需要 Arue 补充的证据
已拿到：EXP42 日志+上一进程 ips+sqlite。仍缺：
1. **EXP43 真机日志**（冷启动→开始计数 1 起→我的停 10 秒→来访→主页→聊天）：判二分/UI 全停/四时刻只能看日志。
2. 若我的页再闪退：**该次崩溃 ips**（注意时间与日志同进程）+崩前操作一句话——连续两轮 ips 都是上一进程，这是当前最大证据缺口；导出时请确认 ips 时间在日志时段内。
其余暂不需要；Minis 不许以缺证据停工，缺口结果逐项标注。
