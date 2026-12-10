# 任务书：聊天闪修复 + 101 调用链探针（REV23）

Tag: `CHAT-FLASH-FIX-20261210`
新 build tag: `074R23-20261210`
基线：Ai-TuTu main 合并点 `a8c14d5`（P3 探针修复版已合入），base=`a7102a2`（REV22）不变
归档：三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）；结果文件 `bluedhush-exchange/results/task-chat-flash-fix.md` + `task-chat-flash-fix-build.log`，Minis 执行完立即推 GitHub

## §0 证据锚点（动笔前已对照原工程资料，不靠猜）

1. **P-1 已判 Fail**（`probe-bundle-p3-device-analysis.md`，2026-12-10 11:29–11:32 真机证据，9,044 行日志 + 8 份 dump 逐字节核对过）：
   - heightForRow 不问 `+cellHeight`（entry 3 七次行高查询里 `+cellHeight` 零次；全日志 110 次 `+cellHeight` 调用 callerMatch 全 0）。
   - 行 2 的 101 来自行高自身（标记前仅 2 次全 101.0）；行高压到 0 后 header 仍 277（398 次唯一值）。
   - **REV21 的 `+cellHeight` 门控修法前提已死，禁止再投；本轮不许动 `+cellHeight` 相关代码与探针。**
2. **聊天闪根因（Arue 2026-12-10 11:43 亲口确认：闪约 0.1 秒，根本反应不过来）**：
   - REV8/REV9 已证实：宿主重建新卡片实例（dump 翻转 hidden 0→1→0），我们的 sweep 只在 `didAddSubview` 后加 0.5 秒节流才藏，第一帧已经露出来了。0.1 秒就是这个窗口。
   - 我们现在是**事后藏**，这是错的层。必须改成**创建时藏 + 高度源头归零**，sweep 只当兜底。
3. **原版参考方法（已逐条核对 `enh-extract/enh-hooks.json`，不是凭记忆）**：
   - Enhancer 给 `BDSessionCallLiveHeader` 登记了 6 条 hook（`_MSHookMessageEx`）：
     - `preferredHeight`（类方法，replacement `0x6b27c`）、`preferredHeightForCallSection:liveSection:items:`（类方法，`0x6b2d8`）、`initWithFrame:`（`0x6b3b0`）、`layoutSubviews`（`0x6b474`）、`p_baseHeaderHeight`（`0x6b4e4`）、`p_contentHeight`（`0x6b540`）。
   - 另给 `BDSessionListHeader1` 登记 6 条：`initWithFrame:`、`layoutSubviews`、`p_baseHeaderHeight`、`p_callListHeaderHeightWithTip:`、`p_callNewGuestHeaderHeightWithTip:`、`p_updateHeaderHeight`。
   - **只作对照参考，不直接照抄**：原版是 Enhancer 整套子系统的注册表，我们没有原工程；做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（REV10 照抄致栈溢出是教训）。
4. **我们现在的缺口（`rev9-vs-original-comparison.md` P1-2 / `fkj-12-mapping-2026-12-08.md`）**：
   - 代码只 patch 了 `BDSessionListHeader1` 的 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`（`BHRemoveDelegatePatch.m` L250–336，`BHProbeChatHeader`）。
   - LiveHeader 的 `preferredHeight` / `preferredHeightForCallSection:liveSection:items:` / `p_contentHeight` **0 命中**，是 REV9 对照里就记下的 M-5 第二杠杆，一直没做。就是这三条缺口导致 0.1 秒闪。
5. **101 候选（P3 日志实测）**：`switchTopHeight ret=101.0` 共 476 次、恒为 101；`p_footerHeight ret=67.0` 共 116 次、恒为 67；176+101=277；`p_totalHeight` 启动第一秒 176（×2）、数组加载后翻 277（×66），且翻 277 发生在行 2 首次返 101 之前——header 里的 101 不是从卡片行来的。**只有调用链能证实 switchTopHeight 是不是被 p_totalHeight 加进去的，目前只是最强候选，不许在任务书或结果里写成已证实。**
6. **A9 discrepancy 已解决（父侧 2026-12-10 11:44 直接查表核实，不用再探）**：
   - 076 表 L23156/57 是 `BDNearbyTopFixView tableView:heightForHeaderInSection:` / `tableView:heightForFooterInSection:`，编码 `d32@0:8@16q24`——是 UITableViewDelegate 方法，**不是**裸 `heightForHeader` / `heightForFooter`。P3 探针按裸选择子查返回 NULL 是探针的选择子错了，不是方法不存在。
   - P3 验收报告 §5 称“076 表 L23156/57 为 TopFix 自身定义、预期 installed=1”是表述不准，特此纠正。
   - 这两个 delegate 方法的返回值正是 U-3（109 来源）的候选，本轮探针必须改查这两个选择子并记录各 section 的返回值。
7. **其他待修（P3 分析 §5）**：D1 sessionRow 201 行 kind 全 nil（kind 取值逻辑没取到会话类型）；下拉刷新在日志里 0 命中且探针无刷新埋点（该数用现有探针永远数不出来）；A10 p_rowForData 本轮 0 调用；B1–B3 未证实（contentSize 880=两页已坐实，delegate 未见；BDDiscoveryViewController 搜空白是在同城页做的，有一定否定力但仍非定论）。

## §1 本轮范围（只做以下两件，不许多、不许少）

### Part A — 修理：聊天闪（创建时藏 + 高度源头归零）

目标：冷启动进聊天列表，前 2 秒内卡片在任何一帧都不出现。0.1 秒闪必须消失，不是变短。

A1. Hook `BDSessionCallLiveHeader initWithFrame:`：orig 调用后，立即把 self 设 `hidden=YES`（创建时就藏，不等 layout、不等 sweep）。只在开关 `BHSwitch_no_call_module` 开时生效；开关关时原样放行。
A2. Hook `BDSessionCallLiveHeader preferredHeight`（类方法）：开关开时返回 `0.0`；开关关时调 orig。先核对 7.50.3 类表里该方法存在且编码是 `d16@0:8`（类方法无参数），编码不符不许装，写进结果。
A3. Hook `BDSessionCallLiveHeader p_contentHeight`：开关开时返回 `0.0`；开关关时调 orig。先核对编码（表内 `d16@0:8`），编码不符不许装。
A4. Hook `BDSessionCallLiveHeader p_baseHeaderHeight`：开关开时返回 `0.0`；开关关时调 orig。先核对编码，编码不符不许装。
A5. Hook `BDSessionCallLiveHeader layoutSubviews`：orig 调用后，若两个 `BDSessionCallLiveCardView` 子视图任一 `hidden=0`，立即重设为 `hidden=1`（重建后的二次兜底，不依赖 sweep 节流）。
A6. 保留现有 sweep 与 `BHChatKickHeaderRelayout()` 不动，只当兜底；不许删、不许改节流。
A7. 不许碰 `BDSessionListHeader1` 已有的 patch、不许碰身边页任何代码、不许碰 `+cellHeight`、不许碰面板/开关注册/FLEX。开关 key 不动，不新增开关。

### Part B — 探针：101 调用链 + A9 纠正 + D1 kind + 刷新事件（只记录，不改行为）

B1. **101 调用链**：在已装的 `p_totalHeight` 探针里，每次调用时同刻采样 `switchTopHeight`、`p_footerHeight`、`p_topHeight` 三者的返回值并记一行（`p_totalHeight ret=X switchTop=Y footer=Z top=W sum=Y+Z+W?` 形式，只读调用三者 getter，不许改返回值）。目标是回答：p_totalHeight 的返回值是不是等于这三者之和（或其中某几项之和）。采样只读，若任一 getter 不存在记 `null`，不许强行调用。
B2. **A9 纠正**：按 §0.6 的正确选择子装探针——`BDNearbyTopFixView tableView:heightForHeaderInSection:` 与 `tableView:heightForFooterInSection:`，编码 `d32@0:8@16q24`，记录每个 section 的返回值（重点：header 是不是 109、footer 是不是 67）。裸 `heightForHeader` / `heightForFooter` 不许再装。
B3. **刷新事件行**：加一条只读探针行，记录下拉刷新触发（MJRefresh 或 UIRefreshControl 的 beginRefreshing，或等价事件），格式 `refresh event=1`，让“5 次下拉刷新”以后能数出来。只记数，不拦截、不改刷新行为。
B4. **D1 kind**：读代码找出 sessionRow 的 kind 到底该从会话模型的哪个属性取（不许猜属性名，找不到就写明查过的属性清单与结论），修好 kind 取值逻辑，让服务消息 / 小蓝情报局能按名识别；修不好就如实写明，不许编 kind。
B5. A10 `p_rowForData` 探针保持原样，不动。

## §2 铁律

- 探针只记录、不改行为；修法只动 Part A 的 5 个方法；header 目标仍是 277（本轮不改白块高度）。
- 不许合入 REV21 修法 `2b48400`；不许回滚 REV20；不许动 `.theos` 残留；不许删任何文件。
- 同一方法只装一套钩子；新钩子首行先记入口日志；写 replacement 前先核对编码（076 表 + 运行时复核）。
- 结果文件必须写明：TanTa 推送 commit、Ai-TuTu 提交（含分支与合并 commit）、实际基线 HEAD、每条 Part A 方法的安装确认（installed=1/0 与编码）、B1–B4 的探针安装确认。

## §3 沙箱验收（Minis 自验，写进结果文件）

1. 构建 EXIT=0，0 error；三件套（deb/dylib/plist）大小与 SHA-256 全列；dylib 为 arm64 单架构。
2. 二进制字串：`base=a7102a2` 出现、`074R23-20261210` 出现、`074R21P3-20261210` 为 0；`BHProbeBundle` ≥20；六个页面球标签与 `BHSwitch_flex_debug` 在；`BHSwitch_no_scene_match` 为 0。
3. Part A 五个方法在二进制/符号层面可验证已 hook（方法名逐项列）；Part B 四项探针安装行逐项列。
4. diff 范围：只动 Part A/B 涉及的文件；`BHRemove*` 之外的去广逻辑、`BHFlex.m`、`Tweak.xm`、`BHSettings*`、面板文件 diff 为空（除非任务书点名）。
5. 启动冒烟：沙箱内能跑的只做静态 + 启动日志首行检查（`probe log boot build=074R23-20261210 base=a7102a2`）；真机行为由 Arue 验收。

## §4 真机复测脚本（Arue 执行，Minis 不写代码）

1. 从当前 REV22/P3 上直接覆盖装，不卸 FLEXTest。装好先导日志，首行必须是 `probe log boot build=074R23-20261210 base=a7102a2`，不是就停。
2. **聊天闪（本轮主验收）**：冷启动（杀掉重开），立刻进聊天列表，全程录屏（60fps）。验收：前 2 秒内任何一帧都不许出现两张卡；另在冷启动 1 秒内连抓 2–3 份聊天 dump。闪还在就把录屏发回来，不要只发 dump。
3. 身边：进身边页 4 次（每次等 3 秒），**下拉刷新 5 次**（数着做，日志里 B3 应有 5 条 refresh event），身边 dump×3、我的×2、聊天×2。
4. FLEX B1–B3：进同城页（等加载完）再搜 `BDDiscoveryViewController`；ⓘ 详情页往下翻找 delegate 行；点选同城元素看其 VC。截图发回。
5. 导出从启动开始的完整日志（不要 8 秒就导）。
6. 测完重装干净 REV22；闪退回滚 REV22，REV22 有问题再回 REV17；禁装 REV19/18/16/14/12/10/9。
