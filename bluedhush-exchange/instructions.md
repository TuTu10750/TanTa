# EXP49 首屏即挂轮：定位条/同城/寻找目标入口冷启动首屏事件到位，不回周期巡检（tag 076ALBUMCITY49）

## §0 证据锚点与定调（先读完再动手）

Arue 2026-12-17 21:26 真机 EXP48 结论（原话要点）：**一切正常不闪、功能生效、广告没了；虚拟定位顶部不出现（球里面板可用）；同城进去还在、等一会才消失；寻找目标刚进去顶部没有、同城没了之后显示顶部；定位仍不显示。** 本轮只治「首屏迟到/不到」三件，**不许把周期 sweep/walk/timer 加回来**（EXP47 拆巡检才止崩，红线）。定调：原版够完美对照抄作业，不推理不猜；原版有照做、没有不做；事件驱动多事件点首屏到位。

失败帧已推 `bluedhush-exchange/reference/exp49-fail/` 两帧，逐字转录：

- 帧1（21:25 身边页运行中）：顶部排序行中央「好痒啊！/ 访问 … 成功-2.96 km（4…」，距离/在线在左；**顶部无定位条**（无城市/地址行）。
- 帧2（21:23 球内定位面板）：「选择位置/坐标 海拔 历史 收藏」、地图黄浦区、上海地址、位置模拟/海拔模拟开关、确认位置，面板可用；标题旁「上海」。即数据层与面板通，缺的只是顶部定位条常显。

EXP48 日志证据（`BHOverlay-0e350e6b.log`，3120 行，21:22:38–21:24:52，父侧逐项核）：

- **不崩/计数保持**：crash 行 0；`v47 periodic sweep removed` 1 行；sweep disabled 0 行；heightRow 0 行；walk purge 0 行。start 21:23:46 done=0 skipVisited=146，success done 1→32 连续。广告没了与拆门控一致（Arue 真机确认）。
- **定位条装了但从不重挂、首屏不见**：21:22:40 `v30 bar installed frame=({131},{70},{178},{34})`、`bar state=on src=refresh/install`，21:23:00 src=refresh，21:24:43 src=active，21:24:46 src=background；prime host write=1，builder latMatch=1 多次。**`bar reattach` 全程 0 行**，而 `v48 nav appear Nearby` 有 7 次（21:22:50、21:23:39/41/58、21:24:05/20/21）。EXP48 验收已指出 reattach 只有 appear 一处、无 layout；真机证明 appear 校验要么没跑、要么误判「在位」直接 return（superview 还在但不在可见层级/被宿主 header 盖住/hidden/alpha/frame 失效未查全）。不许猜哪一种，本轮多事件+可见性全查+日志判读（§1）。
- **寻找目标入口首屏迟到约 59 秒**：21:22:50 首次 nav appear Nearby 后只有 `v48 entry hide reason=not-nearby-or-off`；首个 `v48 entry frame={172,106,96,32} sort={15,108,50,27} reason=sortbar` 在 **21:23:39**，距 install（21:22:40）59 秒、与第二次 nav appear 同秒。此后 appear 均有 entry frame 行。与 Arue「刚进去顶部没有、过一会才显示」一致：入口注入只挂在后续 appear/排序条就绪事件，冷启动首屏那次被 hide 判定挡掉或排序条未就绪就放弃、无重试事件。
- **同城运行时零命中、延迟消失无据**：同城钩全 installed=1（collectCityAdsFromExtra/flushPendingCityAds/insertExtraDynamic/willDisplayCell、viewDidLoad/p_initUI/p_initData early remove、p_removeSameCityFromLocalIndexTab、refreshUI hide-view、switchToSubpage guard、setContentOffset clamp），`BHSwitch_no_samecity_ad=1`（v48 switches 行）；但 **install 之外运行时命中行 0**（无 remove/hide/filter 行）。Arue 看到同城等一会才消失，日志里没有任何一行能对应那次消失——消失是宿主刷新还是我们钩子，证据缺失，不许猜。本轮首屏即拦+逐钩命中日志（§2）。
- 开关状态行仍子集 5 项（v48 switches 一行），全量未交（EXP48 欠账，本轮补，§4）。

原工程只作对照参考，做法融进我们自己的插件结构按运行时补丁机制重写，不直接照抄原版二进制逻辑（REV10 教训）。每项改动结果标注证据出处；无证据不许写已恢复。

沙盒挂载识别（只读比对，Arue 2026-12-17 19:39 定）：每次覆盖安装文件设备号变、每次重新挂载、名称每次不同，**不许靠挂载名/旧路径猜**。先 `ls /var/minis/mounts/` 列全部挂载，逐个看内容标记认领——我们插件沙盒含 `BHOverlay-*.log`/BluedHush 相关文件；原版沙盒含 `hooo.bin`/`hush_local_store_v1.json`/`hush_*` 文件。认领后结果写明实际路径与标记证据；认不出如实报「挂载识别失败+各挂载标记清单」，不许猜、不许停工。掉只读正常；两挂载不改不删不覆盖不移动不写临时文件。原版含 uid 只在沙盒内比对，结果只写脱敏结论，禁止推 GitHub/仓库/结果原文。

## §1 定位条冷启动首屏即挂（多事件+可见性全查）

1. 数据层保持：prime host、builder latMatch、面板（EXP30 接受现状不打磨、水波 EXP28 冻结）不回退；球内面板可用形态不动。
2. **多事件挂载**：身边页 viewDidLoad、viewWillAppear、viewDidAppear、viewDidLayoutSubviews 四事件都跑定位条校验（先核类表真实入口编码再钩，入口日志首行）；冷启动首屏第一次 layout/appear 就必须挂上，不许等第二次 appear。事件校验是幂等的：在位且可见不重复挂、不打扰。
3. **可见性全查，不许只查 superview**：校验项 superview 链到 window、hidden、alpha、frame 在顶部可见区、层级不被宿主 header/排序行盖住（bringSubviewToFront 或挂到正确宿主层）。任一不满足即重挂/重建并打一行 `v49 bar reattach src=load/willAppear/appear/layout reason=<superview-nil/hidden/alpha/frame/covered/rebuild>`；全满足打一行低频在位证据 `v49 bar visible src=… frame=…`（每次 appear 一行即可，不许高频刷屏）。EXP48 reattach 0 行的洞本轮必须堵上：真机日志要么有 reattach 行、要么有 visible 行，二者皆无判未做。
4. 定位条形态定版不变：只身边页、居中、无背景、不过宽，开关/地址单数据源，state 与面板一致；离开身边页隐藏、回身边页首帧即在。
5. 验收：冷启动首屏定位条可见 state=on（不等、不切页）；切页回来首帧还在；日志 reattach/visible 行与 nav appear 时序对得上，首 builder latMatch=1。

## §2 同城首屏即拦（不延迟）

1. 既有钩逐个加运行时命中日志：每钩入口一行（钩名+开关态+动作 remove/hide/block/pass，低频首次+计数汇总），查清 EXP48 零命中是没触发、触发了没打日志、还是开关判定问题，证据写结果。
2. **首屏即拦**：同城入口/tab/页在身边页 viewDidLoad/首帧 layout 前就判定拦截（数据层 collect/flush/insert 过滤 + UI 层 early remove/hide 双路），不许等宿主刷新后才消失；滑动不进同城（gesture/clamp 保持）。开关 `BHSwitch_no_samecity_ad` on 时冷启动首屏就无同城，off 时不拦（开关语义不变）。
3. 验收：冷启动首屏同城不出现（不等一会）；日志有同城钩命中行+开关状态行，消失时点有日志对应，不再无据。

## §3 寻找目标入口首屏即注入

1. 入口注入改多事件：身边页 viewDidLoad/viewWillAppear/viewDidAppear/viewDidLayoutSubviews + 排序条（BDTabSwitchView）就绪事件，任一事件排序条在位即注入；冷启动首屏排序条未就绪时不放弃，后续 layout 事件补注入（事件驱动重试，不许 timer 轮询）。
2. `entry hide reason=not-nearby-or-off` 判定收紧：真在身边页且开关 on 时不许误 hide；hide 必须打明判定依据（topVC 类名/开关态），日志可判读。入口形态定版不变：排序行中央、闲置「痒了么？」、运行「好痒啊！」+进度副文、运行点按暂停、长按清任务。
3. 验收：冷启动首屏入口即在顶部（与同城消失无关、不等 59 秒）；日志首个 entry frame 行时点距 install 在首屏事件内（秒级），hide 行有依据或为 0。

## §4 欠账补齐（EXP48 未交项）

1. 每开关启动状态行全量：启动逐开关一行（开关名=0/1），含去广告 13 开关+同城/虚拟定位/悄悄看/隐私相册/保存无水印/截图/照片/寻找目标等既有开关全量，不许子集 5 项。
2. 切页类名行补全：我的/消息/来访/主页/聊天/身边 viewDidAppear 类名行（核类表真实入口），只打日志不做 UI 动作。
3. 信号崩溃栈写 BHOverlay 落盘 flush（SIGSEGV/SIGABRT/SIGBUS+NSException，函数名+偏移），不许只写 /tmp；未 strip 符号留存路径写结果（不推仓）。
4. 完整 Purify 逐点拦截+拦截事件日志：广告已没了（Arue 确认），本轮补事件日志行（类名+开关名+动作，低频）证明拦截点，不许为补日志改动已生效拦截形态；改动了就如实写。
5. 复搜表保持：sweep/walk/displaylink/timer/performSelector/dispatch_after/heightRow 逐处触发方式；本轮新增事件钩逐处列明，无周期巡检新增。

## §5 本轮不做（明确排除，不许塞）

- 面板约束重写/逐卡核字/开关闭态/扇形水波：单独一轮，面板维持现状。
- 自动点赞冻结：横卡禁用、单位「天」、计数 0、不弹提醒，不探不做（日志 like unconfirmed 行维持现状即可）。
- 黄圆点点击轨迹特效：正常功能，不动。
- 候选响应层双份/静默 API/划线隐藏/每 100 提示/名单完整页：后续轮，维持现状不回退，结果如实列未做。
- 不回 contentInset/contentOffset、不动 `bd_statusBar_H`、白块定版链不回退。

## §6 非回归

不闪退/无页面回退（EXP47/48 已过）、广告不露头、计数 1 起/跳过另显/暂停不清零、主页来访不被返回、悄悄看 OR 耦合、隐私相册 islock=1/isAccessOpen=0、保存无水印、角标单枚居中、相册翻页全屏底栏、聊天闪退修复冻结项，全部不回归。双账号访客出现。原版 dylib/老师源码/原版运行时数据不推仓。

## §7 编译交付

- Altare 编译（节点以控制台实查为准），Theos arm64，-j1/-j2，编前看内存；磁盘超 85% 先清 .theos 缓存和旧产物并报清理前后实测数字，不许复用旧清理数字。
- 三件套同名覆盖推 TanTa `bluedhush-exchange/builds/`：`BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist`，不带版本号。tag `076ALBUMCITY49` 在位、旧 tag 48 不残留，父侧 strings 独立核。
- 结果 `bluedhush-exchange/results/album-city-49.md` 执行完**立即推**；写明：分支/commit、编译环境 EXIT、清理前后、两挂载按内容标记认领的实际路径与标记证据、§1–§4 逐项证据（定位条多事件/reattach-visible 行、同城命中、入口首屏时点、开关全量/切页类名/符号化）、§5 未做清单、§8 证据状态、三件套 size/SHA256 与推送 commit（回填可后补一版）。
- 交接刷新：结果开头写当前状态（EXP49 首屏即挂、面板待单独一轮、点赞冻结），不带过期状态。

## §8 证据状态（如实写，不许圆）

- 缺 EXP49 真机日志（冷启动首屏截图+日志：install→首屏定位条/入口/同城状态→切我的/消息各停 10 秒→回身边→开始计数→来访/主页/聊天→回身边，全程导出）。再崩只发日志+崩前操作，ips 不再索要。
- EXP48 不闪/功能生效/广告没了已真机确认；本轮三件首屏是否成立真机判，结果不许报已修。
- bar reattach/visible 行、同城命中行、entry 首帧时点、开关全量行，全部待真机日志填数。

## 验收矩阵（一次过，不过只查日志不换方案）

1. 冷启动首屏（不等不切页）：定位条顶部可见 state=on、寻找目标入口顶部在、同城不出现、广告不露头、白块不回来筛选钉死；日志首个 entry frame 与 bar visible/reattach 在首屏事件内，开关状态行全量。
2. 切我的/消息/来访/主页/聊天各停 10 秒（未运行+运行中）不崩不返回；切页类名行在，非身边 UI 动作 0 行；回身边首帧定位条+入口都在。
3. 开始计数 1 起，跳过不归零，暂停不清零；离开身边访问继续、主页来访不被返回。
4. 日志有同城钩命中行、广告拦截事件行、首 builder latMatch=1、heightRow/sweep disabled/walk 行 0。
5. 悄悄看/隐私相册/黄圆点不回归；双账号访客出现；面板维持现状拍照，点赞卡禁用保持天计数 0 不弹提醒。
6. 全程日志导出；再崩日志带符号化栈+崩前操作一句话，不找 ips。
