# 任务 074 REV9 · 白块没收回来 + 卡片重建闪现 + 爱心藏晚了：高度归零、创建即藏、首帧即藏

- task_id: 074 REV9 · build tag `074R9-20261207`
- 基线：Ai-TuTu 提交 `0ef61d7f`（074 REV8）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev9.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV8

## §0 背景与证据锚点（先读完再动手）

### REV8 是什么

REV8（`074R8-20261207`，Ai-TuTu `0ef61d7f`）已交付真机测试。代码核查结论是“可交付，带一个中危保留（我的页诊断判据对真实层级不成立）”。真机测试证明：**藏动作基本都命中了，但藏住之后高度/位置没收回来，宿主重建 + sweep 事后藏留下了闪现窗口。**

### 测试与反馈

- 测试时间：**2026-12-07 23:40:12–23:41:26**（日志 REV8 段）
- Arue 反馈（2026-12-07 23:42:56），原话三句：

  > 白块还是有，卡片还是会闪现，聊天爱心没清干净

- 三句话全是真问题，根因各不相同（见 §0.1）。不要把这三句当成一句“没藏干净”来修——藏本身大多命中了，缺的是**高度回收、创建时拦截、首帧时机**。

### 证据（全部已核实，动手前先对一遍）

- 日志：`BHOverlay-00c6efb5.log`，REV8 段为第 1436–1804 行。父侧已核实：数据层 5 个方法存在、`is_filter_ads` 缺失、聊天 header 方法已 patch、header 外框缩到 77.0、removed 行清单、mine probe 30 秒放弃。
- 录屏：81.76 秒，t=0 ≈ 23:40:10（±1–2 秒）。视频实测白带：**身边顶端约 280–287pt、聊天列表静止约 241pt、我的页身约 550pt**。帧尺寸 720×1564 px = 440×956 pt，比例 1.636 px/pt。
- 根因分析：`~/workspace/goals/bluedhush/hidden_files/rev8-test-analysis.md`（全文必读，本任务书 §1 的 10 条修法全部出自该文件 §6，逐条对应，不许自行发挥或删减）。
- 10 份 dump：**已核实推送成功**。TanTa commit `83f1ae5b8988fd1392cd34b658adeac7300b8718`，提交信息 `Add REV8 device-test view dumps (2026-12-07 23:40)`，时间 2026-12-07 16:06:05 UTC（2026-12-08 00:06:05 CST），树内含 10 份 `bluedhush-exchange/dumps/BHViewDump-20261207-2340*.txt` 全部在列：234021、234026、234039、234044、234052、234057、234104、234110、234115、234124。交叉核对：其中 4 对文件 blob SHA 相同（内容逐字节一致：234021=234026、234052=234057、234039=234104、234110=234115），与分析表里的状态一致（例如 234039 与 234104 的两张 CardView 都是 hidden=0，234044 单独不同、hidden=1），可作为 dump 可信度的旁证。

### §0.1 三条根因（REV8 到底错在哪）

1. **白块：藏住了，高度/位置没收回来——三页三个机制。** 身边嵌套表仍在 y=109（234021 L1806、234124 L1681），REV8 声称的“嵌套表 y 109→0”在活实例上没有生效；嵌套表内 2 个已藏目标 cell + 3 个空 plain cell 仍占行高；日志 header 外框虽从 186 缩到 77.0，但那只是外框，视频实测顶端白带仍约 280pt。聊天列表 header hidden=1，但高度方法仍返回原值，表按原高预留约 241pt，且高度一旦定下就粘住——234044 卡片已 hidden=1，首行仍在 351pt。我的页 5 张 VIP 卡全在 `BDMineHeaderView3` 内藏掉，但 header 高 324pt 一分没缩；8 个服务 cell 藏掉但 layout 槽位（y 405.3/505.3/594.3）不动；页身约 550pt 空白是藏掉的卡片 + 服务 cell 的位置，不是内容。**一句话：REV8 把目标都藏起来了，但没有一处真正把高度收回来。**
2. **卡片闪现：宿主重建，sweep 事后藏。** 铁证是 dump 翻转：两张 `BDSessionCallLiveCardView` 在 23:40:39 hidden=0 → 23:40:44 hidden=1 → 23:41:04 hidden=0。同一实例不可能自己翻 hidden，宿主在两次 sweep 之间重建了卡片（新实例 hidden=0）；sweep 只在 `didAddSubview` 时触发（0.5 秒节流），重建后到下次 sweep 之间就是闪现窗口。身边同理（SceneMatching 三个 `BDPagView` 两处 hidden=0、一处 hidden=1，重建与隐藏交错）。诚实说明：视频 1fps 与 10fps 抽查没有直接拍到卡片闪现帧，闪现的结论以 dump 翻转为据，不以视频目击为据；0.5 秒内的闪现本就可能漏过 1fps 采样。Arue 在真机 60fps 下看到的，与 dump 翻转一致。
3. **爱心没清干净：进窗首帧爱心还亮着约 1 秒。** 视频铁证：进窗后约 1 秒（t≈59.0，即 23:41:09）右上粉色爱心清晰可见，位置约 pt(381–420, 98–128)，与 dump 的 `BDPagView @378,100` 一致；dump 234110（23:41:10）里该 `BDPagView` 是 hidden=1——**sweep 在进窗后才把它藏掉，首帧与推入动画期间它一直亮着。** 日志里 `removed BDPagView` 只有 23:40:34 一条（进窗之前，命中的是别的实例）；聊天窗口这个实例的隐藏没有留下独立日志行（REV6 的日志去重只去重日志、不去重隐藏动作所致，属预期内）。**纠正一处旧误记：聊天窗口输入栏爱心按钮 `UIButton @301.5,59` 在 dump 234110 L330 明确为 hidden=1（已藏），不是 hidden=0；按钮这处 REV8 是干净的，视频输入栏也只有 4 个按钮。爱心残留的证据是右上 `BDPagView @378,100` 进窗首帧可见，不是输入栏按钮。**

### §0.2 附带事实（修法时别踩）

- **身边有 6 处 `BDPagView`，都不是爱心。** 234124 里除聊天窗口外另有 6 处，全在身边页已藏广告 cell 内部的装饰动画（`BDNearbyGuideButton` 内 1 处、速配入口 cell 内 2 处、SceneMatching 三个 item 内 3 处）。绝不能用“藏掉所有 BDPagView”修爱心。REV8 的位置 + 父链谓词方向是对的，问题在时机与覆盖，不在范围。
- **聊天窗口录屏白屏 9 秒（t=59.4–67）不是 REV8 缺陷。** 根因是宿主自己的防截屏：`BDSecurityView` 包着整个聊天内容（234110 L12–13）。REV5 的聊天窗口 dump 里同样各有 1 处 `BDSecurityView`，身边/聊天列表/我的 dump 里 0 处。白屏是宿主行为，REV8 之前就有，与本次修改无关；Arue 真机上看聊天窗口是正常的，只有录屏拍不到。**这 9 秒白屏不进 REV9；以后聊天窗口的证据只能看 dump，不能看录屏。**
- **深圳冷启动仍闪现约 2 秒**（录屏 t=2–4，「交友 深圳」），晚于日志去除时间——安装时 sweep 与首帧渲染的竞态。本轮顺带收紧（首帧前藏），不单独立项（见 §1.1 末）。
- **`BDSuperCallBannerView4` 在全部 dump 与视频里一次都没出现，仍未验证。** 同城活动 / 同城动态仍无 dump，类名未知。
- **我的页另有两张 VIP 卡不在 REV8 目标清单内却也是 hidden=1**：`BDMineVipPendingPayCardView`（待支付卡）、`BDMineVipCarouselCardView`（轮播卡）。被藏的原因不明（宿主默认隐藏，或 sweep 通配规则藏的），REV9 须核实是谁藏的（见 §1.5）。
- **第三处 `BDPagView @382,2.5`**（`HPGrowingTextView` 输入框内）两份 dump 都是 hidden=0，但视频输入框右端 0 个粉色像素——它不是爱心证据，渲染内容不明，REV9 须查清（见 §1.8）。
- **日志 `removed BDPagView`（23:40:34）与 `removed UIButton`（23:40:33）均在进聊天窗口（23:41:08）之前**，命中是其他实例，不能作为聊天窗口爱心已藏的证据；聊天窗口实例的隐藏以 dump 234110/234115（hidden=1）为准。
- 我的页诊断判据问题（REV8 已知中危保留）仍在：日志 23:40:42 `mine probe: gave up after 30s`，与交付前预测一致。本轮修（见 §1.6）。

## §1 修法（必须逐条做，做完逐条自验；共 10 条，编号与分析文件 §6 一一对应）

### 1.1 身边嵌套表 y 归零必须对活实例生效

- 改哪里：`BHRemove.m` / `BHRemoveSweep.m` 的 header 收缩路径。
- 做法：sweep 每次经过身边 header 时校验嵌套表 y，不为 0 就重写并重设 `tableHeaderView`；先排查 REV8 的 y→0 为何没写到活实例上——写错实例，还是写完被宿主重建顶回。结果文件里写明查到的原因（二选一，不许含糊），再写修法。
- 禁止：只在安装时写一次 y=0 就算完；只改外框高度不改嵌套表 y；动 `BDTabSwitchView`（距离/在线，必须保留）。
- 验收：三份身边 dump 里嵌套 `UITableView` frame y=0；视频列表顶端白带 ≤10pt。
- 顺带（不单独立项）：深圳冷启动闪现约 2 秒是安装时 sweep 与首帧渲染的竞态，收紧为首帧前藏；验收：视频冷启动首帧导航栏只有“交友”，无“深圳”。

### 1.2 3 个空 plain cell 高度归零

- 改哪里：`BHRemoveDelegatePatch.m` 的 delegate 高度方法。
- 做法：按 indexPath + 内容判空（cell 内无子视图 / 无文本）返回 0。判空依据是 234021 L1807/1947/1952 的三行空 plain `UITableViewCell`（hidden=0，无任何内容）。
- 禁止：按类名一刀切——普通用户 cell 也是 `UITableViewCell`，按类名藏会误伤正常内容；禁止 `reloadData` / `performBatchUpdates`。
- 验收：身边 dump 里 3 个空 cell 所在行高为 0 或不再出现；视频顶端白带相应缩小（与 §1.1 合并看，总白带 ≤10pt）。

### 1.3 聊天列表 header 高度与卡片 hidden 解耦

- 改哪里：聊天 header 高度方法（`BHProbeChatHeader` 探到的 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`，定义类 `BDSessionListHeader1`）。
- 做法：归零判据改为“开关开且 header 内除菜单/提示外只剩目标内容”，**不依赖卡片瞬时 hidden 状态**（卡片会被宿主重建，hidden 会翻转，判据绑 hidden 就是 REV8 的病根）。藏卡后主动让表重算 header 高（重设 `tableHeaderView` 或触发高度重查）。
- 禁止：`reloadData`、`performBatchUpdates`；把菜单（`Blued.BDSessionListMenuView`）或提示视图（`BDTipViewContainer`）算进“内容为空”的反例之外误压掉——菜单/提示不是广告，但判据里要明确排除它们，不是不分青红皂白压掉 header。
- 验收：视频聊天列表首行回到约 110pt（导航栏下直接是会话）；连续三份 dump 卡片 hidden=1 且首行不回弹。

### 1.4 卡片防重建闪现：创建时即藏

- 改哪里：`BHRemoveSweep.m` 的 `didAddSubview` 路径。
- 做法：新加的卡片子树在 `didAddSubview` 回调里**同步藏**，不走 0.5 秒节流；sweep 去重只去重日志、不去重隐藏动作（REV6 已有，保留并验证它还在）。
- 禁止：把同步藏做成全量遍历（只处理新加的子树）；把节流从 0.5 秒改成更长；用定时器轮询代替 `didAddSubview`。
- 验收：连续三份聊天列表 dump（间隔 5 秒）卡片全 hidden=1；视频进聊天列表与下拉刷新时无卡片闪现。

### 1.5 我的页 header 收缩

- 改哪里：`BHRemove.m` / `BHRemoveDelegatePatch.m` 我的页路径。
- 做法：5 张 VIP 卡隐藏后 `BDMineHeaderView3` 高度相应缩减；8 个服务 cell 隐藏后 collection 重算 layout（行高 0 或数据源剔除）。
- 禁止：`reloadData`；只藏卡不缩 header（那就是 REV8 的原样）；猜测 `BDMineHeaderView3` 之外的 header 类名。
- 验收：视频我的页 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度与可见内容匹配。
- 附带核实：`BDMineVipPendingPayCardView` 与 `BDMineVipCarouselCardView` 两张卡是谁藏的（宿主默认隐藏，还是 sweep 通配规则藏的）——结果文件里写明结论与证据行；若是 sweep 通配误藏，写明是否应排除。

### 1.6 我的页诊断判据修（REV8 已知中危保留，本轮必须修掉）

- 改哪里：mine 诊断方法（`BHRemoveSweepIsMineContainer` 及其调用处）。
- 做法：按**后代 cell/header 类前缀**识别（`BDMine*`、`BDOtherService*`、`BDLiveService*`、`BDHealthService*`、`BDMenHealthCare*`）+ REV8 重试时序（每 2 秒重试、命中即停）。REV8 的祖先链判据是错的：REV3 dump 已证明我的页主 collection 及其全部祖先都是通用 UIKit 容器，`BDMineHeaderView3` 是后代 supplementary view、不是祖先——祖先判据永远命中不了。
- 禁止：继续用“collection 自身类名或 20 层内祖先含 `BDMine`”做判据；诊断跑一次就停；诊断失败时谎称“代码层面已保证”。
- 验收：进我的页 10 秒内日志出现 mine 诊断行，不再 `gave up after 30s`。

### 1.7 聊天窗口爱心首帧即藏

- 改哪里：`BHRemoveSweep.m` 心形谓词触发时机。
- 做法：右上 `BDPagView @378,100` 在聊天窗口 `viewDidAppear` / 首个 `didAddSubview` 同步藏，不走节流；输入栏按钮 @301.5,59 保持现有位置 + 父链谓词（它已经是干净的，别动范围，别扩大）。
- 禁止：藏掉所有 `BDPagView`（身边 6 处无辜装饰动画，见 §0.2）；只在 sweep 节流里藏（那就是 REV8 的“藏晚了”）；改动输入栏其余 4 个按钮。
- 验收：视频进聊天窗口首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1。（注：聊天窗口录屏会白屏——宿主防截屏，见 §0.2——首帧验收以 dump + 真机目视为准，录屏白屏不算失败。）

### 1.8 查清第三处 `BDPagView @382,2.5`（只读探测，不许先藏了再说）

- 改哪里：探测 / 日志（不改隐藏逻辑，除非查清后判定须藏）。
- 做法：读其 PAG 资源名与渲染内容，判定是否爱心相关；若是则按同谓词（位置 + 父链）藏，若不是则排除出心形目标。
- 禁止：没查清就藏；没查清就在结果里写“已处理”；把它算进爱心验收。
- 验收：结果文件写明它是什么（资源名 + 渲染内容 + 判定依据）；若须藏，dump 里 hidden=1。

### 1.9 数据层收尾（REV8 探测已证实 5 个方法存在，本轮真正接线）

- 改哪里：数据层 hook 接线（`BHRemove.m` / 数据层 hook 所在文件）。
- 做法：按 fkj Hook 4/7 把身边数据层广告真正接线——`BDNearbyDataAdapter insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` 传 nil（originalAd / adBanner）；`setAdmsArray:` / `setOriginUserAdsArray:` 空实现；`BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 之后从 listDataSources 过滤 `BDNearbyInsertFloor` 与 `is_ads != 0` 的条目。接线前仍先验后钩：运行时核对每个方法在 7.50.3 里存在才钩。
- 禁止：编方法名（这 5 个名字是 REV8 设备日志已证实存在的，超出这 5 个的一律先探后钩，不许凭旧资料硬上）；把 `is_filter_ads` 当成可用开关——REV8 日志已证实 7.50.3 里**没有**这个方法（`probe is_filter_ads: absent`），不许再探了当没看见、更不许试图拨它。
- 验收：日志里 5 条数据层方法探测行全部为 exists；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。
- 诚实说明：父侧验收口径是“6 条探测行”——5 条数据层方法 + 1 条 `is_filter_ads` 探测行。`is_filter_ads` 的正确结果是 absent（7.50.3 无此方法），**absent 是正确结果，不许为凑“全 exists”改写日志或谎报**。结果文件里 6 条逐条列出：5 条 exists + 1 条 absent（附原因）。

### 1.10 SuperCall 与同城活动/动态仍无证据（本条不是代码修法，是纪律）

- `BDSuperCallBannerView4` 从未出现，REV9 若仍无触发条件则继续标注未验证，不许写“已修”或“已验证”。
- 同城活动 / 同城动态仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
- 本条验收：结果文件未闭合项清单里如实写这两项“未验证 / 等 dump”，不许消失、不许含糊。

## §2 保留 REV8 已做对的部分

REV8 的真修全部保留：`BHStoreOrig(defCls, sel, cur)` 在 `BHProbeChatHeader` L268（开关关 → orig、开关开 + 内容未清 → orig、开关开 + 内容全清 → 0.0，三条分支）；`p_updateHeaderHeight` 探测已恢复；REV6 nil-cell 修法未被 revert；遍历无条件重藏；两处心形谓词（位置 + 父链双限定）；`is_filter_ads` 只读探测；安装即扫；tag `074R8` → 本轮改 `074R9`；`reloadData` 为 0；072 与面板代码不动。REV8 未闭合项除 §1 的 10 条外继续留着（3 个空 cell 本轮修、我的页尾空白本轮随 §1.5 修、`estimatedHeightForRowAtIndexPath:` 未补——本轮不许为赶进度硬上，只修 §1 的 10 条）。

## §3 铁律（继承 REV8 及之前全部禁令，重申一遍，违反即不可交付）

- **禁 `reloadData`**：全仓库实际 `reloadData` 调用为 0。任何“重算高度 / 重排 layout”的修法都不许走 `reloadData`。
- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV8 日志已证实存在的 5 个数据层方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画（见 §0.2），心形只认位置 + 父链谓词。
- **禁动 072 与面板代码**：watchdog、三击取证、悬浮球、面板、轨迹一律不动；本轮只改去广三页 + 心形 + 数据层 + 我的页诊断。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。
- **旧 tag 文案清零**：全仓库 grep `074R8` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R9 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；“等 GPT 过再推”只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。

## §4 验收（设备验收标准，全部可量化；验收不过即不可交付）

- 4.1 身边：三份身边 dump 里嵌套 `UITableView` frame y=0；视频列表顶端白带 ≤10pt；3 个空 cell 所在行高为 0 或不再出现；冷启动首帧导航栏只有“交友”，无“深圳”。
- 4.2 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现。
- 4.3 我的页：视频 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度与可见内容匹配；进我的页 10 秒内日志出现 mine 诊断行，不再 `gave up after 30s`。
- 4.4 聊天窗口：视频进窗首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1；第三处 `BDPagView @382,2.5` 在结果文件里写明是什么。
- 4.5 数据层：日志里 5 条数据层方法探测行全部为 exists（+ `is_filter_ads` 1 条 absent，见 §1.9）；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。
- 4.6 回归：只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹 / 三击正常；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。
- 4.7 build tag `074R9-20261207`；日志里 `[BHRemove] removed` 覆盖全部目标类；全仓库 grep `074R8` 为 0 处（历史 tag 值除外并列出）。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV8。
- **§1 的 10 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补）。
