# EXP48 事件驱动恢复轮：虚拟定位/同城/去广告/白块照抄作业，不回周期巡检（tag 076ALBUMCITY48）

## §0 证据锚点与定调（先读完再动手）

Arue 2026-12-17 20:30 真机 EXP47 结论（原话）：**功能正常可用、不闪退、无页面回退打不开；但虚拟定位没了、同城页又出来、部分广告也出来。** 切页闪退这一关过了，本轮只恢复被拆巡检误伤的三件事，**不许把周期 sweep/walk/timer 加回来**。定调不变：原版够完美对照抄作业，不推理不猜；原版有照做、没有不做；事件驱动，原版 hooo 全文无巡检机器。

EXP47 日志证据（`BHOverlay-80ab1d83.log`，4904 行，20:28:18–20:29:54，父侧逐项核）：

- **不崩成立**：`v47 periodic sweep removed` 1 行；walk 行 0；crash 行 0；全程无进程中断。寻找目标 start done=0 skipVisited=121，visit success 29 次 done 1→29 连续，计数 1 起保持，主页/来访 nav pop 探针命中但无回退（Arue 真机确认）。
- **事件 sweep 仍被旧开关门控关着（广告/同城/白块露头的直接证据）**：`v46 sweep disabled by switch` 5 行（20:28:33/36、20:29:01/13/41，正是回身边页事件时点）。EXP47 自述「sweepNow 仅 viewDidAppear 事件调用」，但事件调用仍判 `BHSwitch_sweep_ui` 默认关直接 return——周期是停了，事件清理也没跑。去广告开关状态行全 on=1（no_nearby_ad/no_dating_banner/no_carousel/no_nearby_list_ad/no_visitor_ad/clean_tabbar），数据钩 setAdmsArray/setOriginUserAdsArray 只有 exists 探针行、无运行时拦截行。开关开着、钩装着、清理不跑，广告露头与此一致。
- **同城**：BHCityRemove/BHCityAlbum 钩全 installed=1（early remove/p_removeSameCityFromLocalIndexTab/refreshUI hide-view/switchToSubpage guard），cityad 过滤行 3 行（collect/extra/flush 各 1，20:28:49）；但运行时 remove/hide 命中行 0，`BHSwitch_no_samecity_ad` 状态行日志里没有（开关状态行只打了 13 个去广告开关，不含同城/虚拟定位/悄悄看全量）。钩在、开关态无据、运行时零命中，同城页回来与此一致，不许猜开关被关。
- **虚拟定位**：钩全 installed（latitude/longitude/saveLocation），hasTarget=1，prime host write=1，builder latMatch=1 三次，定位数据层是通的；定位条 `v30 bar state=on` 只在 install/refresh/active/background 四个时点打，installed frame 一次，**回身边页事件无 bar 重挂/可见性行**。EXP47 删了定位条 timer 周期重排，宿主重建/切页后定位条无人重挂——数据在、条不见，与 Arue「虚拟定位没了」一致。真实地址行 2 行（深圳）只作对照，不写进结果原文坐标。
- **heightRow 没删净**：2822 行占日志 58%，20:28:19–20:29:38 全程高频。EXP47 验收要求 heightRow 行 0，未达成；本轮必须真删（见 §5）。
- adapter list=63/64 grid=21/22 equal=0 仍不等，候选响应层双份未达成（EXP47 自认），本轮不塞，维持现状不回退。

原工程只作对照参考，做法融进我们自己的插件结构按运行时补丁机制重写，不直接照抄原版二进制逻辑（REV10 教训）。每项改动结果标注原版/日志证据出处；无证据不许写已恢复。

沙盒挂载识别（只读比对，Arue 2026-12-17 19:39 定）：每次覆盖安装文件设备号变、每次重新挂载、名称每次不同，**不许靠挂载名/旧路径猜**。先 `ls /var/minis/mounts/` 列全部挂载，逐个看内容标记认领——我们插件沙盒含 `BHOverlay-*.log`/BluedHush 相关文件；原版沙盒含 `hooo.bin`/`hush_local_store_v1.json`/`hush_*` 文件。认领后结果写明实际路径与标记证据（命中标记文件名，不写原文）；认不出如实报「挂载识别失败+各挂载标记清单」，不许猜、不许停工。掉只读正常，只读照样比对；两挂载不改不删不覆盖不移动不写临时文件。原版含 uid 只在沙盒内比对，结果只写脱敏结论，禁止推 GitHub/仓库/结果原文。

## §1 去广告事件拦截恢复（Purify 形态，不靠 sweep）

1. **拆门控**：删 `BHSwitch_sweep_ui` 对事件清理的门控（开关随机器一并删，strings 无残留）；`v46 sweep disabled by switch` 行本轮必须 0。事件清理不许再判任何安全态开关。
2. **事件形态照原版 Purify**：didAddSubview/willDisplayCell/data 层 setter（setAdmsArray/setOriginUserAdsArray 已有 exists 证据，核类表编码后钩）时点判定拦截，不遍历全树、不周期巡检、不 walk。身边列表广告/访客广告/横幅/轮播/约会横幅既有开关语义不变，只换触发形态。
3. 每次拦截打一行事件日志（类名+开关名+动作），低频；无拦截时不打。验收：真机广告不露头，日志有拦截事件行、无 sweep disabled 行、非身边时段 UI 动作 0 行。

## §2 同城拦截恢复（事件驱动）

1. 既有钩（early remove/p_removeSameCityFromLocalIndexTab/refreshUI hide-view/switchToSubpage guard/setContentOffset clamp）逐个核运行时命中：每钩入口打一行命中日志（低频，首次+计数汇总），查清 EXP47 零命中是没触发还是开关态问题，证据写结果，不许猜。
2. `BHSwitch_no_samecity_ad` 纳入每开关启动状态行（§5）；开关 on 时同城入口/页不出现、滑动不进同城，照 EXP10–12 定版形态；cityad 数据过滤保持。
3. 验收：真机同城页不出来，日志有同城钩命中行+开关状态行。

## §3 虚拟定位入口/定位条恢复（事件重挂，不回 timer）

1. 数据层保持：latitude/longitude/saveLocation 钩、prime host、builder latMatch 不回退；EXP30 面板接受现状不打磨，水波 EXP28 冻结不动。
2. **定位条事件重挂**：身边页 viewDidAppear/viewDidLayoutSubviews 事件时校验定位条在位（superview/hidden/frame/层级），不在位即重挂并打一行 `bar reattach` 日志（src=appear/layout）；在位不打。删 timer 后靠事件，不许加回 NSTimer 周期重排。定位条只身边页、居中、无背景、不过宽，开关/地址单数据源。
3. 虚拟定位入口（悬浮球分类/面板）可达性核一遍：入口点击能开面板、开关状态与定位条 state 一致，日志打入口命中行。
4. 验收：冷启动首屏定位条可见 state=on、切页回来定位条还在、首 builder latMatch=1；日志 bar 行含 appear 重挂或在位证据，不再只有 install/active。

## §4 白块事件校验（定版链不回退）

- 照定版链：p_totalHeight 277→140、header 透明、筛选重挂 {15,108,425,27}、白 backing；校验改身边页 viewDidAppear/下拉刷新事件触发一次，离开身边页不跑，不常驻 displaylink 巡检（校验用 displaylink 若保留须事件启停、结果写明）。
- **不许回 contentInset/contentOffset 改动**（EXP11 教训），不许动 `bd_statusBar_H`。白块校验不许再被 sweep 开关门控。
- 验收：身边页白块不回来、筛选钉死初始位置；日志 pin 行在、sweep disabled 行 0。

## §5 符号化补齐 + heightRow 真删（EXP47 欠账）

1. **heightRow 真删**：探针钩与日志全删，strings 无 heightRow 残留，真机日志 heightRow 行 0。白块高度走既有 p_totalHeight 链。
2. **崩溃栈写 BHOverlay**：信号（SIGSEGV/SIGABRT/SIGBUS）+ NSException 栈帧（函数名+偏移）写进 BHOverlay 日志落盘 flush，不许只写 /tmp；处理完恢复默认不吞崩溃；信号上下文只用 async-signal-safe 写法/预分配缓冲。
3. **未 strip 符号留存**：本轮 release 保留符号不 strip，或未 strip 副本沙盒存档并在结果写明路径（不推仓）；offset→函数名+delta 映射表随结果交。
4. **每开关启动状态行全量**：启动逐开关一行（开关名=0/1），含去广告 13 开关+同城/虚拟定位/悄悄看/隐私相册/保存无水印/截图/照片等既有开关全量，不许只打子集。hooksw actual 行保持。
5. **切页类名行**：我的/消息/来访/主页/聊天/身边 viewDidAppear 类名行（先核类表真实入口再钩），只打日志不做 UI 动作。pop/dismiss 探针格式如实（hit/ourFrames/topBefore），结果自述与 strings 一致。
6. 全代码复搜表补交：sweep/walk/displaylink/timer/performSelector/dispatch_after/heightRow 逐处文件/行号/触发方式/是否事件驱动；`BHSwitch_sweep_ui`/`BHSwitch_loc_bar_timer`/`BHSwitch_loc_panel_fx` 三开关名 strings 无残留。

## §6 本轮不做（明确排除，不许塞）

- 面板约束重写/逐卡核字/开关闭态/扇形水波：单独一轮，本轮面板维持现状。
- 自动点赞冻结：横卡禁用、单位「天」、计数 0、不弹提醒，不探不做。
- 黄圆点点击轨迹特效：正常功能，不动。
- 候选响应层双份/静默 API/划线隐藏/每 100 提示/名单完整页：后续轮，本轮维持 EXP47 现状不回退，结果如实列未做。

## §7 非回归

不闪退/无页面回退（EXP47 已过，本轮不许回退）、计数 1 起/跳过另显/暂停不清零、主页来访不被返回、悄悄看 OR 耦合、隐私相册 islock=1/isAccessOpen=0、保存无水印、角标单枚居中、相册翻页全屏底栏、聊天闪退修复冻结项，全部不回归。双账号访客出现。原版 dylib/老师源码/原版运行时数据不推仓。

## §8 编译交付

- Altare 编译（节点以控制台实查为准），Theos arm64，-j1/-j2，编前看内存；磁盘超 85% 先清 .theos 缓存和旧产物并报清理前后实测数字，不许复用旧清理数字。
- 三件套同名覆盖推 TanTa `bluedhush-exchange/builds/`：`BluedHush.deb`/`BluedHush.dylib`/`BluedHush.plist`，不带版本号。tag `076ALBUMCITY48` 在位、旧 tag 47 不残留，父侧 strings 独立核。
- 结果 `bluedhush-exchange/results/album-city-48.md` 执行完**立即推**；写明：分支/commit、编译环境 EXIT、清理前后、两挂载按内容标记认领的实际路径与标记证据、§1–§5 逐项证据（拦截事件形态/同城命中/定位条重挂/白块校验/符号化/复搜表）、§6 未做清单、§9 证据状态、三件套 size/SHA256 与推送 commit（回填可后补一版）。
- 交接刷新：结果开头写当前状态（EXP48 事件恢复、面板待单独一轮、点赞冻结），不带过期状态。

## §9 证据状态（如实写，不许圆）

- 缺 EXP48 真机日志（冷启动身边页→切我的/消息各停 10 秒→回身边看定位条/同城/广告→开始计数→来访/主页/聊天→回身边，全程导出）。再崩只发日志+崩前操作，ips 不再索要，靠 §5 符号化栈定位。
- EXP47 不崩已真机确认；本轮恢复三件事是否成立真机判，结果不许报已修。
- 广告拦截事件行、同城命中行、定位条 appear 重挂行、heightRow 0 行、开关状态行全量，全部待真机日志填数。

## 验收矩阵（一次过，不过只查日志不换方案）

1. 冷启动身边页：定位条可见 state=on、同城页不出来、广告不露头、白块不回来筛选钉死；日志无 sweep disabled/heightRow/walk 行，开关状态行全量。
2. 切我的/消息/来访/主页/聊天各停 10 秒（未运行+运行中）不崩不返回；切页类名行在，非身边 UI 动作 0 行；回身边定位条还在。
3. 开始计数 1 起，跳过不归零，暂停不清零；离开身边访问继续、主页来访不被返回。
4. 日志有广告拦截事件行、同城钩命中行、bar appear 重挂/在位行、首 builder latMatch=1。
5. 悄悄看/隐私相册/黄圆点不回归；双账号访客出现；面板维持现状拍照，点赞卡禁用保持天计数 0 不弹提醒。
6. 全程日志导出；再崩日志带符号化栈+崩前操作一句话，不找 ips。
