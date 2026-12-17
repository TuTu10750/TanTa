# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 12:58 修订版，以本版为准）

> **修订说明（Arue 2026-12-17 12:58 CST 纠正）**：原话「黄圆点是我们的点击轨迹特效，别搞混了，面板太深了，做成虚拟定位那样的材质颜色就很好了，点击的效果没有，高光扫过也没有」。本版据此修订三处：①黄圆点是我们自己的点击轨迹特效（touch_trail），正常功能，不许动、不许当缺陷修；②面板不用 EXP34 深色实底，改虚拟定位面板同款材质颜色；③点击效果+高光扫过列为验收硬项，真机必须肉眼可见。Minis 若已按旧版开工，以本修订版为准调整。

## 给 Minis 的对接信息
- 本任务 EXP35「痒了么？」原版对照轮，tag `076ALBUMCITY35`，基线 EXP34 真机包（`albumcity34` 分支 `6205ee2`）。EXP34 Arue 2026-12-17 12:55 真机反馈原话：「面板特效还是没有，文字还错位了，功能还是未生效，别猜，先对照原版把原版实现的功能都做好了再去探点赞，一起做容易搞混」。三张失败截图在 TanTa `bluedhush-exchange/reference/exp35-fail/`，转录见 §0。
- **范围收窄（Arue 明确）**：本轮只做原版已实现功能的对照仿制。**自动点赞本轮完全冻结**：不探、不接新逻辑、不改点赞代码；面板自动点赞横卡保留显示、计数保持 0、不弹任何提醒即可。点赞下一轮单独做。翻牌子/在线按距离排序/抓特务仍不在本轮。
- 项目：自研 BluedHush，代码仓 `TuTu10750/Ai-TuTu` `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译：Ai-TuTu 改代码 → Altare 沙盒 Theos arm64（-j1/-j2，地址编译前查控制台现地址）→ 三件套只叫 `BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist` 同名覆盖推 TanTa `builds/`。结果 `results/album-city-35.md` 立即推、写明推送 commit；installed=0 不许交付。
- 红线（非回归）：白块 EXP12 定版栈（p_totalHeight 277→140、header 透明法、筛选钉初始位置，不重引入 contentInset/contentOffset，`bd_statusBar_H` 绝不碰）；悄悄看 EXP32（两开关 OR 耦合、traceless 仅悄悄看全部驱动）；虚拟定位 EXP30 现状（地球清零、地图选址放大悬浮卡、子卡宽 252、水波纹 EXP28 算法冻结不要动参数）；隐私相册 islock=1/isAccessOpen=0/锁标志 getter 恒返 1；聊天闪图 REV23F1 冻结。
- 参考：定型面板 `reference/exp33-target/panel-open.svg`+`panel-run.svg`+`exp33-panel.html`；原版八图同目录 `orig-1..8`；失败图 `reference/exp35-fail/fail-1..3`；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`；EXP33/34 任务书规格（入口状态机、筛选联动、跳过规则、分/时/天单位制）继续有效，与本任务书冲突以本任务书为准。

## 铁律
- **别猜**：每个实现点必须有原版证据锚点（orig-log 行号 / hushkeys key / 类表类名方法 encoding）。没有证据的不许写实现，只能写带日志的验证步骤，结果文件标注「未证实」。
- 原工程只作对照参考、不直接照抄代码（REV10 教训）；原版方法融进我们自己的结构、按运行时补丁机制重写。
- 顺序：①对照原版/fkj ②最小实验版真机 A/B（带开关可回滚）③失败才定向探针。不许先铺探针矩阵。
- **EXP33/34 两轮功能未生效，本轮不许第三次同路试**：先按 §0 日志+原版对照定位本质原因再写修法。同一方法只装一套钩子；新钩子首行入口日志（入口日志为 0 只查安装/链路、不改函数体）；写 replacement 前核类表 encoding；install ok 不算数，只有入口日志证明 replacement 在跑。
- 删文件先问 Arue；密钥不存不回显；任务书只写 Arue 让写的内容。
- Arue 手机常态开减弱动态（reduceMotion=1），面板效果不得被它门控。

---

# EXP35「痒了么？」原版对照轮（点赞冻结）

Tag：076ALBUMCITY35。基线 EXP34。

## §0 失败证据锚点（截图转录 + 真机日志根因，脱敏）

### 三张失败截图（`reference/exp35-fail/`，逐张核对转录）
- `fail-1-paused.svg`（12:53 暂停态）：入口「好痒啊！（暂停）」已居中在排序栏「距离/在线」同一行（位置本轮对了，保持）；下方小字「等待身边列表捕获」——仍未捕获，一个用户都没访问。身边列表本身正常有人。
- `fail-2-running.svg`（12:53 运行态）：入口「好痒啊！」居中，但下方无进度小字推进，无访问发生。
- `fail-3-panel.svg`（12:53 面板态）：深色面板可读了，但**文字错位**——跳过已访的输入「24 时」压在副文案「该时段内已访0人」上；仅在线「30 分」压「内上线过才访问」；自动点赞「1 天」压「已点赞0·冷却中0」；输入框与副文案重叠。面板右上角黄色圆点是我们自己的点击轨迹特效（touch_trail，Arue 2026-12-17 12:58 纠正），正常功能、不是残留缺陷，不许动。面板太深（EXP34 深灰实底），且点击效果没有、高光扫过也没有。

### 真机日志（BHOverlay-ab636f55.log，4697 行，BHTarget 共 43 行；uid 脱敏，日志不推仓）
- 安装与探针：L763 `v34 install build=076ALBUMCITY34`；L764–771 八个 probe 全 exists=1（BDNearbyBViewController.viewDidAppear: enc=v20@0:8B16、BDNearbyDataAdapter.setListArray: enc=v24@0:8@16、URPNearbyFeedService.handleUrl:params:otherInfo:sender:callback: enc=@56@0:8@16@24@32@40@?48、UserHTTPRequest.getUserInformationWithUID:success:failure: enc=v40@0:8@16@?24@?32 等）；L772–776 五条 `hook ... ok=1`（nearby appear/listArray/feed template/like probe/block）；L777 install done。
- **捕获链路全程零入口日志**：全日志无 `capture listArray count=`、无 `template captured`、无 `silent visit`。唯一一条捕获相关是 L4186（12:53:50，start 之后）`capture nearby viewDidAppear=1`。即：钩子「装上了」，但 setListArray:/handleUrl: 两个捕获方法在整个会话里从未被宿主调用（或 replacement 没真正挂上）——这与 EXP33「钩没装」是不同失败形态，本轮不许再用同一套捕获点重试。
- 功能零推进：L2365 `start limit=100000 rows=0 list=0 tpl=0`；L2688、L2821–2826 六次 `refreshed rows=0`；L2950/L4654 `capture missing table=0 list=0 tpl=0`；L4640 resume 后仍 missing。候选恒 0，访问从未发生。
- 入口位置已对：L1590 起 `entry frame={172,106,96,32} sort={15,108,50,27} reason=sortbar`，与截图居中一致，保持不回归。
- 动效有日志但真机看不到：L2088 `panel open frame={81,287,278,334} material=dark tint=0.62 alpha=0.92`；L2089 `panel fx open dur=550ms`；L2090 `fan go`；L2136–2278 多次 `card sweep on=1/0`；L2362–2364 `panel fx close/fan back/panel close`。日志在打、Arue 看不到——特效要么太弱/被遮挡/层级不对，本轮按 §3 做真机可见并逐项报证据，不许只报日志。
- 面板 frame 高 334（定型 278 宽近方略高约 295），偏高，与文字错位一并按 §2 修。

### 原版证据锚点（对照仿制依据，逐条引用）
- orig-log/hooo `[FindTarget]` 共 609 行：L7 候选收集（候选=4000+4000、跳过、队列）；L8 拉取第 469 轮（宿主补页无新人，改接口兜底）；L9 静默 API 请求 `page/start/sort_by=online/next_min_dist/next_skip_uid`；L10 触发宿主页脚刷新补页；L12 静默 API 响应 `code=200 data/hasmore/累计/next_min_dist/next_skip_uid`；L13 分页未推进（stalled）回退宿主补页稍后重试。后续轮次同构（L117–123、L177–180 等）。
- keys（hushkeys.json）：`switch_auto_visit`、`runtime_skip_list`、`switch_skip_list`、`runtime_nt_find_target_config`、`runtime_nt_skip_enabled`、`runtime_nt_skip_mode`、`runtime_nt_visit_times`、`runtime_nt_auto_visit_times`、`runtime_nt_relation_states`。原版默认 switch_auto_visit=0、switch_skip_list=0。
- 类表 `objc_meta-7.50.3.txt`：实现前逐个核类名/方法/encoding，结果文件列核实表。

### 根因定性
1. 功能：EXP34 选的捕获点（BDNearbyDataAdapter.setListArray: / URPNearbyFeedService.handleUrl:...）真机从未触发。原版不是靠等宿主 setListArray，而是自己维护候选队列+静默 API 分页请求（带 sort_by/筛选参数）+宿主补页兜底。本轮换原版路：先对照原版请求形态与宿主真实列表请求（类表+日志验证哪条请求链真在跑），再实现分页重放；捕获点必须先用入口日志证明真触发，才许在其上建功能。
2. 面板：输入框 frame 与副文案 frame 重叠（布局写死坐标错位）；面板偏高；EXP34 深色实底太深，改虚拟定位同款材质（§2）。（黄色圆点是点击轨迹特效 touch_trail，非缺陷，不许动。）
3. 特效：日志有、视觉无——层级/透明度/时长不达可见标准。

## §1 功能根治：原版全链路对照仿制（第一优先级）
- 候选与分页：对照 orig-log L7–L13 全链路——候选收集去重、队列、静默 API 请求（page/start/sort_by/next_min_dist/next_skip_uid，带当前筛选条件）、响应解析（code/data/hasmore/累计）、分页未推进回退宿主 footer 补页、宿主补页无新人改接口兜底。筛选联动：只访问当前筛选结果内的人、由近到远、候选耗尽自动翻页不手动刷新。
- 捕获/请求链先验证后实现：结果文件必须先报「哪条宿主请求链真触发」——候选捕获点逐个打入口日志，真机日志证明触发后才许依赖它；EXP34 的 setListArray:/handleUrl: 两点本轮要么证明触发、要么明确废弃并换对照原版/类表找到的真实链路，不许原样重试。
- 静默访问方式对照原版判定：原版怎么访问就怎么访问。`getUserInformationWithUID:success:failure:` 是否在对方侧产生访客记录，必须对照原版证据（orig-log 访问相关行/原版 keys/类表）判定，不许假设；判定不了的标注未证实并给出双账号验证法，进度小字如实标注。
- 跳过规则全套：跳过已访（分/时/天、时段内已访实时人数、改时长立刻重算）、跳过 🚫（永不主动访问）、跳过手动访（实时人数）、跳过影子人、仅在线（分/时/天、时段内上线过才访问、关=都访问）。字段 uid/距离/在线/影子逐个对照类表/原版核实并列核实表；影子字段核实不了就标注未证实+日志验证法（打模型 keys 采样脱敏），不许用猜的字段名冒充实现。
- 静默：开=不弹窗；关=每 100 人不打扰自动消失提示，触发打日志。
- 跳过显示方式：二选一「仅显示划线标记」/「在用户列表中隐藏该用户」，切换立即生效（对照 orig-1）。
- 名单管理完整形态：总数、逐行移除（不限行数）、导入/导出、清空、关闭；行显示昵称+ID（对照 orig-2）。废弃 ActionSheet 8 行形态。
- 失败定位：任一步失败日志+进度小字标明卡在哪一步（请求链未触发/模板未抓/请求 code/解析/字段缺失哪一个），不许只写「等待捕获」。
- 进度小字格式：访问 昵称 成功-X.XX km（n/上限）；暂停/继续/长按清除状态机保持（入口位置已对，不回归）。

## §2 面板文字错位修复
- 布局照定型 `panel-open.svg`：每张卡标签一行、副文案独立一行；跳过已访/仅在线/自动点赞的输入小框与单位贴标签右侧同行，**不得与副文案重叠**（对照 fail-3 反例逐卡核）。
- 黄色圆点是点击轨迹特效（touch_trail），正常功能，不许动、不许当缺陷修。
- **面板材质改虚拟定位同款**：对照虚拟定位面板实现（EXP28/30 定版）取材质参数融进寻找目标面板——纯透明玻璃反射、白高光淡灰阴影、无蓝，EXP28 水波算法冻结；虚拟定位子卡宽 252 那套材质质感。**不许 EXP34 深灰实底（太深），也不许回到 EXP33 淡到看不见**：身边页白底上文字必须读得清，靠材质本身+文字对比解决（卡片开态白底蓝字/关态与文字对比足够），结果文件写明取自虚拟定位的材质参数。278 宽近方略高（高约 295，不要 334）；八卡等高两列+自动点赞横卡+取消/开始小胶囊不压卡。
- 自动点赞横卡本轮只保留显示：计数 0、不弹提醒、不接逻辑（冻结，见交接）。

## §3 特效真机可见（验收硬项，逐项报证据）
- **点击效果**：点卡片/点取消·开始按钮必须有即时可见反馈（按下态/高光/缩放等，幅度做到肉眼明确感知，不许只有日志）。
- **高光扫过**：卡片开启时卡内高光扫过、整面板扇形高光+扇形水波慢推约 1.9s，开左上→右下、关反向；幅度/时长做到真机肉眼可见，水波纯透明反射无蓝，EXP28 算法冻结。
- 展开弹性约 0.55s/收起缩回约 0.38s 保持。
- EXP34 有日志但 Arue 看不到=不合格。每种特效打日志（fx open/close、fan go/back、card sweep、点击反馈），结果文件逐项报可见性自检（层级在卡片之上、透明度/时长/幅度数值）；日志有但看不见视为未实现。减弱动态不门控。

## §4 验收（Arue 测，结果文件附清单）
1. 入口居中排序栏行、不压筛选图标/虚拟定位条；离开身边页隐藏。
2. 面板为虚拟定位同款材质颜色（不深灰实底、不淡到看不见）、白底上文字可读、文字零重叠、尺寸近方略高；黄色圆点点击轨迹照常（不许动）。
3. 特效肉眼可见（硬项）：点击卡片/按钮有即时反馈、高光扫过（卡内+整面板扇形）明确可见、展开/收起、扇形水波开/关方向对，减弱动态开仍可见；只有日志看不见=不合格。
4. 功能：筛任一条件开始→只访筛选内的人、由近到远、进度小字逐人推进、不跳主页；候选耗尽自动翻页；日志有请求链触发+分页推进证据；失败能看出卡哪步。
5. 跳过已访/仅在线分/时/天实时重算；🚫 名单完整形态+划线/隐藏；静默关每100人自动消失提示、开不弹。
6. 自动点赞冻结：计数 0、不弹提醒（本轮不验点赞）。
7. 回归：白块、悄悄看两开关、虚拟定位/水波纹、隐私相册/角标/无水印照旧。

## §5 沙盒清理与交付
编译前清 .theos 缓存/旧产物/临时/旧日志，目标低于 18GiB 的 80%，**清理前后数字必须本轮实测**（EXP34 数字与 EXP33 一字不差，疑沿用，本轮不许再沿用）；超 85% 先清。Altare 查控制台现地址。结果 `results/album-city-35.md` 立即推写明 commit；三件套同名覆盖 builds/；tag 核对 076ALBUMCITY35 在位、34 不残留；字段核实表、请求链触发证据、特效可见性自检写进结果文件；未证实项如实标注，不报全功能完成。
