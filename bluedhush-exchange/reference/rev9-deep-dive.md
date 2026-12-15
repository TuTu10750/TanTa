# 074 REV9 深挖对照报告（REV9 执行中并行研究，不改 REV9）

- 研究时间：2026-12-08 00:42–00:47 CST
- 背景：REV9 任务书 TanTa commit `ad11f4d8` 正在 Minis 执行中；REV8 根因分析（`rev8-test-analysis.md`）与 REV9 原版对照（`rev9-vs-original-comparison.md`）已完成，结论是 REV9 没走偏，但漏了 6 个原版杠杆留给 REV10。Arue 2026-12-08 00:42 要求在 REV9 跑的同时继续深挖。
- 方法：五轴并行（A 六个杠杆行为分析、B 原版日志深挖、C fkj 完整度映射、D 宿主自有同步方法、E GitHub 类似项目），每轴独立分身执行，本报告为协调员汇总。
- 证据等级（沿用对照报告）：A fkj 真实实现代码；B 原版运行日志；C Enhancer 已反汇编行为（仅 DIRECT 条目）；D 注册表位点（replacement NULL 或“未分析（仅登记）”）；E 设计文档合同表（CANDIDATE）。
- 版本警告：Hush 注册表是 Blued 5.19.4 时代的；Enhancer 2.20.3 目标宿主版本未知；REV8/REV9 面对 Blued 7.50.3。5.19.4 注册表里的类名/方法名只是线索，7.50.3 存在性以 REV8 设备日志为准。

## 0. 结论先行

1. **只有 M-1 的行为在原版日志层面被证实（B 级），且判定谓词未证实。** M-2~M-6 全部停留在“仅登记”（D 级），replacement 实际干什么原版资料里没有任何一条已证实的记录。REV10 复刻其中任何一条，唯一可行的路是先探 7.50.3 存在性、再现测行为，没有现成答案可抄。
2. **日志计数纠正：对照报告说的“210 行”是误算。** 含“推荐”三类行两文件合计 313 行（移除 103 + setAllSessions 过滤 103 + 跳过插入 107）；210 = 后两类之和。过滤每轮恒滤 1 项、保留恒 14844，6 个爆发簇、簇内约 0.15 秒一次；跳过插入有 3 条落单行，说明存在不经过 setAllSessions 的独立触发路径——REV10 若只钩 setAllSessions，理论上会漏这一路。
3. **fkj 12 组在代码层面全部已移植，无一组缺失。** 但 C 轴挖出两个 P0 缺口：REV9 的 Hook 4/7 运行时接线没有任何 `BHSwitchEnabled` 检查（开关关了仍过滤/吞数组），且同一 5 个方法被 Logos `%hook` 与运行时 `method_setImplementation` 双钩叠加（两层都会跑，行为难预测）。这两个不改 REV9（执行中），列入 REV10 前两项。
4. **6 个宿主自有同步方法没有一个达到“可替代”**（替代 REV9 §1.1 frame 改写）。全部是“可能”档：有原版登记、无行为证据。§1.1 失败后的下一跳已排好序：`synchronizeTopHeaderWithHeight:` → `p_topHeight` → `vipCardHeight` → `updateVipCardHidden:` → `preferredHeight` → `p_contentHeight`。
5. **GitHub 共识与 REV9 路线 A 一致：别在视图层藏，要在数据源/模型层让广告行根本不被创建。** 5 个候选里 4 个用这招；SCInsta 的 list 过滤 + Facebook-Plus 的单点 init-nil 已记为方法库 M-007 / M-008，WechatNoAds 兜底模式记为 M-009。REV9 的数据层方向得到 4 份独立开源背书。

## 1. A 轴：六个原版杠杆的行为分析

核查范围：`rev9-vs-original-comparison.md`、`enhancer-key-materials.md` 全文、`enh-hooks.json`（498 条，逐条核对六个类）、`HushPurify.m` / `HushNearbym` / `HushAntiRecall.m`、`hooks_final.json`、`orig-log/hooo` + `hooo.1`、`BHOverlay-00c6efb5.log` 全文。`enh-objc.json` 无贡献：其 classes 表只有 HeIs* 自有类，selrefs/classrefs 里六个宿主方法名零命中。

### 1.1 总表

| 杠杆 | 行为是否证实 | 等级 | REV10 探测要点 |
|---|---|---|---|
| M-1 `BDSessionViewController setAllSessions:` 过滤 | 部分证实：每次滤 1 项推荐卡、保留 14844 项，高频持续；判定谓词与开关门控未证实 | B（日志）+ D（注册表；Hush 重建为透传 + TODO） | 探方法在 7.50.3 是否存在；存在则记日志采被滤项的 `sessionId`/类名/推荐标记，确认谓词后再写过滤 |
| M-2 `BDMineHeaderView3 vipCardHeight`（类+实例）+ `updateVipCardHidden:` | 未证实：仅登记，返回值/触发条件/时机全无记录 | D | 探两个方法存在性；存在则只记日志：`vipCardHeight` 返回值、`updateVipCardHidden:` 传入 BOOL 与卡片 hidden 变化 |
| M-3 `BDMineViewController2 sizeForItemAtIndexPath:` | 未证实：仅登记，不能说返回 `CGSizeZero`；VC2 在 7.50.3 是否在用也未证实 | D | VC2 与 VC3 都探；存在则记日志看各 indexPath 返回的 CGSize；确认后真机试目标项返回 `CGSizeZero`，以 dump 占位消失验收 |
| M-4 `BDNearbyTopFixView p_shouldDisplayCallModule` / `p_shouldShowCallModule` | 未证实：仅登记；两个近义方法分工未证实；Hush 走的是另一套高度杠杆 | D | 先探类名（`BDNearbyTopFixView` vs `BDNearbyTopFixView`）与方法存在性；记日志看正常返回值；确认后真机试强制 NO，以 dump 模块行消失验收 |
| M-5 `BDSessionCallLiveHeader preferredHeight` / `preferredHeightForCallSection:…` / `p_contentHeight` | 未证实：仅登记；与 `BDSessionListHeader1` 谁是真正高度入口未证实 | D | 探三个方法存在性；记日志对照两组 header 方法的返回值，定生效入口；确认后真机试 `preferredHeight` 返回 0 |
| M-6 `BDSuperCallBannerView4 showNsnofyView` | 未证实：仅登记；banner 在 7.50.3 是否存在未证实（REV8 全程未出现） | D | 探 View4 与 View3 两个类 + 方法存在性；若存在记日志看调用频率再试空实现拦截；若不存在，靠 dump 找 7.50.3 实际 banner 类名 |

### 1.2 M-1 细化

- 行为（B 级，部分证实）：原版真机每次调用 `setAllSessions:` 过滤掉 1 项推荐卡，其余原样保留并透传给 orig。日志原文（`hooo:6549` 起，61 次；`hooo.1` 42 次，共 103 次，每次间隔约 0.13 秒，持续发生而非一次性）：`[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`。每次过滤前一行必是 `[Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`，每次过滤后约 0.1 秒必跟 `[Purify] 跳过插入推荐会话（语音交友卡片）`。时机是赋值时（setter 收到完整会话数组时过滤后透传）；返回值无（void setter）。
- 注册表侧：`hooks_final.json` / `manifest.json` 各登记 1 条（imp `0x13df80`）；`HushAntiRecall.m` L1274 登记，L741–747 的重建 replacement 却是透传 + TODO（只记 `[Call]` 日志、原样调 orig），即重建代码丢失了过滤逻辑，不能当作原版行为的证据。
- Enhancer 完全没钩 `setAllSessions:`（`enh-hooks.json` 里 `BDSessionViewController` 只有 `p_sessionCallLiveHeaderIfNeeded` 一条），所以 M-1 没有 C 级旁证。
- 未证实：判定谓词是什么（`sessionId == -1`？模型类名加推荐标记？数组固定位置首项？——日志只并列出现 `sessionId=-1` 与“过滤 1 项”，两者是否因果未证实）；“跳过插入推荐会话”由哪个 hook 发出（候选 `p_insertRecommendUserModelsIfNeeded`，Hush 登记，`HushAntiRecall.m` L717–723 同样透传 + TODO，日志没写方法名，未证实）；是否受开关门控（`purify_session_card` 语义正对“语音交友卡片”，但开关到 hook 的映射是 CANDIDATE、无 key 级对应，E 级，不能证实）。
- REV10 探测：先探 `setAllSessions:` 在 7.50.3 是否存在（REV8 日志全文 grep 该方法名零命中，类本身存在：`BHOverlay-00c6efb5.log:763/1124/1393` 三次 `delegate patched: BDSessionViewController`）。存在则在 replacement 里逐项记日志：入参数组长度、被滤项的 `sessionId` / 类名 / 推荐标记字段，连续采 10 次以上，确认谓词后再写过滤（复刻“滤 1 项、其余透传”，不要凭 `sessionId=-1` 猜）。

### 1.3 M-2 细化

- 行为：未证实，只有登记。Enhancer 登记 5 条（`enh-hooks.json`）：`vipCardHeight` 类方法（replacement `0x8763c`，orig slot `0x173fd0`）、实例方法（`0x87698` / `0x173fd8`）、`updateVipCardHidden:`（`0x876f4` / `0x173fe0`）、`updateVipCard`（`0x8774c`）、`layoutSubviews`（`0x877d0`）；材料文档 L247–249 三条核心方法明确标注“未分析（仅登记）”，§5 第 2 条确认除约 25 条外其余约 460 条行为 UNKNOWN。返回值、触发条件、时机三问全无答案。唯一能从方法名读出的、且必须标为推测的是：`vipCardHeight` 应返回 CGFloat 高度，`updateVipCardHidden:` 应接受一个 BOOL——方法名推测，未证实。
- Hush 5.19.4 注册表里完全没有 `BDMineHeaderView3`（当时 header 还是 View2，只登记了 `layoutSubviews`），这是 Enhancer 一侧独有的、比 Hush 注册表新的杠杆。原版运行日志：`[Purify]` 行与“我的/mine/VIP”交集为 0 条（B 级“无”——`hooo` 全文 `mine|vip` 仅 1 行无关 URL 参数 `is_vip_page=0`）。fkj：无我的页 hook。开关侧：`HeIsRemoveMineVipEntryEnabled` / `HeIsRemoveMineBannerEnabled` / `HeIsRemoveMineServiceCardEnabled` 三个 key 只证实存在于字符串表（DIRECT 存在性），key 到 hook 的映射 UNKNOWN（材料 §5 第 12 条），不能把其中任何一个绑到 `vipCardHeight` 上。
- REV10 探测：探存在性（类在 7.50.3 已证实存在，dump 234052；两个方法未探）：`class_copyMethodList` / `respondsToSelector` 核 `vipCardHeight`（类方法 + 实例方法）、`updateVipCardHidden:`、`updateVipCard`；存在则先只记日志——`vipCardHeight` 每次返回值、调用时 VIP 卡的 hidden 状态、`updateVipCardHidden:` 传入的 BOOL 与调用后卡片 hidden 的变化——只看日志就能定行为，不必先真机看效果。

### 1.4 M-3 细化

- 行为：未证实，只有登记。Enhancer 登记 3 条：`sizeForItemAtIndexPath:`（`0x8788c` / `0x173ff8`）、`numberOfItemsInSection:`（`0x8798c`）、`cellForItemAtIndexPath:`（`0x87a54`）；同一三件套在 `BDMineViewController3` 上也登记了一份（`0x8855c` / `0x8865c` / `0x88724`），在 `BDMineViewController` 上登记了后两条（无 `sizeForItem`）。材料文档 L254 只登记该条，未做行为分析。不能说它返回 `CGSizeZero`——“返回 0”是 REV9 §1.5 自己的措辞，原版从未写过返回值。
- Hush 只登记了 VC2 的后两条（`HushPurify.m` L112–113），未登记 `sizeForItemAtIndexPath:`——Enhancer 比 Hush 多这一条。原版运行日志：我的页零痕迹。fkj：无。
- 7.50.3 专属未知数：REV8 日志证明 7.50.3 我的页活着的是 `BDMineViewController3`（23:40:48 `delegate patched: BDMineViewController3`），`BDMineViewController2` 在 7.50.3 是否还在用未证实，Enhancer 的 VC2 杠杆可能钩了个已不存在的类。
- REV10 探测：VC2 与 VC3 两个类都探 `sizeForItemAtIndexPath:` 存在性；存在则记日志——每次调用的 indexPath 与返回的 CGSize，区分服务 cell 与其他 cell 的返回值；确认存在且返回值有区分度后，再真机试“目标 indexPath 返回 `CGSizeZero`”，以 dump 里 cell 占位消失为准验收（只看日志不够）。

### 1.5 M-4 细化

- 行为：未证实，只有登记。Enhancer 登记 2 条：`p_shouldDisplayCallModule`（`0x6a82c` / `0x173228`）、`p_shouldShowCallModule`（`0x6a888` / `0x173230`），材料文档 L324–325 标注“未分析（仅登记）”。方法名形如 BOOL 谓词（`p_should…`），按命名惯例推测返回 BOOL、门控“通话模块显不显示”——命名推测，未证实，不能写成“返回 NO”。两个近乎同义的方法各管什么（总开关与子模块？新旧版本各留一个？）、触发条件、时机——全部未证实。不要把 Enhancer 另一处已证实的 BOOL 返回（`isNeedShowSplashAd → NO`、`amIJailBroken → NO`，C 级）挪用到这两条上，那是不同方法的行为。
- Hush 登记的 TopFixView 杠杆是另一套：`p_topHeight`（`HushNearbym` L64，`0x1392b4`）+ `tableView:heightForRowAtIndexPath:` / `numberOfRowsInSection:`——Hush 走高度/数量，Enhancer 走布尔门控，两处注册表在此分叉，没有谁印证谁。原版运行日志：`TopFix` / `CallModule` 零命中。fkj：无身边 header hook。开关侧：没有名为 TopFix/CallModule 的 HeIs key；`HeIsNoCallHeaderEnabled` 按材料 §3.8 归在聊天 header 组，不要误绑到这里。
- 7.50.3 结构未知数：REV8 dump 里身边顶部是 `BDNearbyHeaderView → BDNearbyTopFixView → 嵌套表`，且 REV8 移除了 `BDNearbyTopFixAtTheMomentView_V2` 与 `BDNearbyTopFixCallTableViewCell`；7.50.3 的类到底叫 `BDNearbyTopFixView` 还是 `BDNearbyTopFixView`、这两个谓词方法是否存在，未探。
- REV10 探测：先探类名与方法存在性（`BDNearbyTopFixView` 与 `BDNearbyTopFixView` 两个候选类名都探）；存在则记日志——身边页打开时两个方法的返回值（正常应为 YES 还是 NO）；返回值确认后再真机试强制返回 NO，以 dump 里通话模块行消失为准验收。

### 1.6 M-5 细化

- 行为：未证实，只有登记。Enhancer 登记 6 条：`preferredHeight` 类方法（`0x6b27c` / `0x1732d0`）、`preferredHeightForCallSection:liveSection:items:` 类方法（`0x6b2d8` / `0x1732d8`）、`initWithFrame:`（`0x6b3b0`）、`layoutSubviews`（`0x6b474`）、`p_baseHeaderHeight`（`0x6b4e4`）、`p_contentHeight`（`0x6b540`）；材料文档 L384–386 标注“未分析（仅登记）”。同组另有 `BDSessionViewController p_sessionCallLiveHeaderIfNeeded`（`0x6b21c`，材料 L400 附近“未分析”）——按名字像是“按需创建/取 header”的入口，行为同样未分析。不能说其中任何一个返回 0；`preferredHeight` 是总高度入口、`p_contentHeight` 是内容高度分量——方法名推测，未证实，两个类方法与 `p_contentHeight` 之间的调用关系也未证实。
- Hush 注册表里完全没有 `BDSessionCallLiveHeader`（`hooks_final.json` 0 条）；Hush 的聊天 header 杠杆只有 `BDSessionListHeader1` 六条（`HushPurify.m` L139–144）。原版运行日志：聊天 header 高度零记录。fkj：无。REV8 已证实：类 `BDSessionCallLiveHeader` 在 7.50.3 存在（dump 有，23:40:30 BHRemove 还移除了它）；但三个高度方法未探（REV8 探测段 L1379–1382 只探了 `BDSessionListHeader1` 的 `p_updateHeaderHeight` / `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`，全部 exists）。
- REV10 探测：探三个高度方法存在性；存在则记日志——聊天列表打开时各自返回值，与 `BDSessionListHeader1` 的返回值对照，看谁是实际生效的高度入口；确认后再真机试 `preferredHeight` 返回 0，以聊天列表白带消失为准验收。

### 1.7 M-6 细化

- 行为：未证实，只有登记。Enhancer 登记 1 条：`BDSuperCallBannerView4 showNsnofyView`（`0x7810c` / `0x173920`），材料文档 L404 标注“未分析（仅登记）”；另有一条 Swift 混淆名同行方法 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView`（`0x780b4` / `0x173918`）。“拦截展示入口、空实现不展示”是按方法名（show…View）的合理推测，未证实——replacement 是空实现、条件 return 还是调 orig 后再藏，原版资料里没有任何反汇编。
- Hush 注册表里没有 `BDSuperCallBannerView4`（`hooks_final.json` 0 条），但 Hush 有两处可作方法名模式的旁证（不是行为旁证）：`BDGlobalBannerView showNsnofyView`（`HushPurify.m` L47，`0x13b08c`）——“`showNsnofyView` 是 banner 类展示入口”这一模式在 Hush 侧另有登记；以及 SuperCall 卡片类的 `layoutSubviews`（`HushPurify.m` L155–158）。原版运行日志：`SuperCall` 零命中。fkj：无。开关侧：`HeIsNoSuperCallBannerEnabled` 只证实存在于字符串表，key 到 hook 的映射 UNKNOWN，不能绑到这条方法上。REV8：SuperCall banner 在全部 dump 与视频里一次都没出现，7.50.3 存在性未探（View4 还是 View3、还是已改名，都未知）。
- REV10 探测：探存在性（`BDSuperCallBannerView4` 与 `BDSuperCallBannerView3` 两个类 + `showNsnofyView` 都探）；若存在，记日志看调用频率，再真机试空实现拦截，以 dump 里 banner 永不出现为准验收；若不存在，先靠 dump 找 7.50.3 里实际出现的 banner 类名，不要凭空钩 View4。

## 2. B 轴：原版运行日志深挖

日志：`~/workspace/bluedhush-work/orig-log/hooo`（8,915 行）与 `hooo.1`（14,986 行），共 23,901 行。时间跨度：hooo.1（较早的一段）17:34:56.386 → 17:45:53.628；hooo 17:45:53.972 → 17:52:10.368；两段首尾相接（间隔 0.34 秒），合计 17:34:56–17:52:10，约 17 分 14 秒。注意 hooo.1 是时间上更早的轮转段，hooo 是后续段。

### 2.1 计数纠正：对照报告的“210 行”是误算

- 含“推荐”字样的行两文件合计 **313 行**（hooo 185 = 61+61+63；hooo.1 128 = 42+42+44），不是 210 行。210 = setAllSessions 过滤 103 行 + 跳过插入 107 行；“移除推荐入口卡”是第三种独立行，共 103 行。
- 三种行在两文件里各自只有一种固定文本，零变体：

| 行种 | hooo | hooo.1 | 合计 |
|---|---|---|---|
| 移除推荐入口卡 | 61 | 42 | 103 |
| setAllSessions 过滤 | 61 | 42 | 103 |
| 跳过插入推荐会话 | 63 | 44 | 107 |

- 代表性原样摘录（行号已用 `grep -n` 核对）：hooo:6548 `17:51:02.280 [BLUEDHUSH] [I] [Purify] 移除推荐入口卡（sessionId=-1）：GJIMChatSessionModel`；hooo:6549 `17:51:02.290 [BLUEDHUSH] [I] [Purify] setAllSessions: 过滤 1 项推荐卡（保留 14844 项）`；hooo:6553 `17:51:02.417 [BLUEDHUSH] [I] [Purify] 跳过插入推荐会话（语音交友卡片）`；hooo.1:10375–10378 同样三行（17:42:58）。
- 保留/过滤数：每次都是“过滤 1 项、保留 14844 项”，103 次分毫不差（`保留 [0-9]* 项`去重后只有 `保留 14844 项`×103；`过滤 [0-9]* 项`只有 `过滤 1 项`×103）。`sessionId=` 去重后只有 `-1`×103。
- 结论：日志能证明的过滤条件只有：sessionId 等于 -1 的 `GJIMChatSessionModel` 被移除；以及名为“语音交友卡片”的推荐会话被跳过插入。日志里没有出现任何会话类型字段、没有第二种 sessionId、没有推荐卡的其他字段名——过滤到底还看什么字段，日志没写，这是日志本身的盲区，不是结论。

### 2.2 过滤的时机与频率

- 不是启动时一次，而是每次 `setAllSessions` 调用都过滤，集中在 6 个短爆发簇里、簇内约每 0.15 秒一次。首次出现不在启动时：hooo.1 从 17:34:56 开始，首条聊天过滤在 hooo.1:10375（17:42:58，约 8 分钟后）；hooo 首条在 hooo:6548（17:51:02）。两次爆发前紧邻的都是聊天页活动行（`ChatVC.updateMessages`，hooo.1:10374、hooo:6547），且 hooo.1:10371 有“照片墙悬浮球已注入聊天页”——推测：过滤随聊天列表页的进入/刷新触发，而非启动时跑一次。
- 频率（时间戳差分统计）：hooo 的 61 次跨 40.8 秒（17:51:02.290→17:51:43.126），hooo.1 的 42 次跨 37.0 秒（17:42:58.345→17:43:35.299）；簇内中位间隔 0.149 秒（hooo）/ 0.151 秒（hooo.1），最小 0.129 秒；簇间间隔 7.3 秒（hooo 最大）/ 11.9 秒（hooo.1 最大）。按 >2 秒间隔切分，两文件各 6 个爆发簇（hooo 簇大小 13/30/5/11/1/1；hooo.1 簇大小 10/11/6/12/2/1）。
- 固定三步循环：事件序列从头到尾是 `rm → sa → sk` 重复（hooo 前 30 个事件即 `rmsask`×10）。典型一轮（hooo:6548–6553）：移除 17:51:02.280 → setAllSessions 17:51:02.290（+10ms）→ 跳过插入 17:51:02.417（+127ms）。“移除”是 setAllSessions 这一跳里的动作，“跳过插入”是另一处插入入口的动作——两者不同时、同轮先后发生。
- 例外：每文件有 2 个区间出现 2 次跳过（其余区间各 1 次），即跳过比 setAllSessions 各多 2 条；其中 3 条跳过与最近的 setAllSessions 相隔 12 行以上（hooo:7075、hooo.1:10969、hooo.1:11835），且这 3 条之后紧跟的都是 `[Vanished] 入口定位` 行——推测：跳过插入还有一条不经过 setAllSessions 的独立触发路径，但日志没点名是哪个方法。

### 2.3 [FanPai] 过滤 source→result 的比例与波动

- 305 条 `[FanPai] 过滤` 行全量统计：source 几乎恒为 60（95.4%），每次只滤掉 1–5 项，其中滤 1 项和滤 2 项合计占 72%，“source=60 → result=58/59”是常态而非偶然。

| source → result | 滤掉 | 条数 | 占比 |
|---|---|---|---|
| 60 → 59 | 1 | 97 | 31.8% |
| 59 → 58 | 1 | 14 | 4.6% |
| 60 → 58 | 2 | 109 | 35.7% |
| 60 → 57 | 3 | 44 | 14.4% |
| 60 → 56 | 4 | 37 | 12.1% |
| 60 → 55 | 5 | 4 | 1.3% |

- source 分布：60 出现 291 次（95.4%），59 出现 14 次（4.6%），且 14 次 source=59 全部集中在 hooo 尾部（17:51:53 之后，hooo:8536 起），结果恒为 58（仍滤 1 项）。
- 波动：result 在 55–59 间波动，但 58/59 两档合计 232 条（76.1%）；滤 5 项（→55）只出现 4 次，是小概率尾部。分文件看 hooo.1 的 4 项档占 37/199（18.6%），hooo 只有 0/106——早期波动略大，后期收敛到 1–3 项。
- 节奏：中位间隔约 2.7 秒（hooo 2.8 秒、hooo.1 2.7 秒），贯穿整段日志（hooo.1:8 首条 17:34:57.545，hooo:8797 末条 17:52:07.308），是持续发生的后台过滤，不是只在聊天页爆发时出现。另有 1 条非过滤行 hooo:7477 `[FanPai] 已记录主页访问 uid=<len=8,h=830>, total=525`。

### 2.4 过滤动作与 UI 构建的时序关系

- 日志里辨认不出过滤与 UI 构建的先后顺序——因为聊天列表的 cell 创建、header、layout、reload 行在两份日志里根本不存在；过滤行在时序上只紧贴消息同步行（`ChatVC.updateMessages` / `addMessages`）和角标行。
- `cellForRow` / `reloadData` / `UITableView` / `numberOfRows`：两文件均为 0 命中。`header`（大小写不敏感）：0；`layout`：0；`reload`：0。
- 过滤簇内夹杂的行只有这几类（以 hooo:6540–6605 为例）：`[Purify][角标]` 三联（`updateMessagesUnreadCount` / `setBadgeValue 索引 3 → 1`）、`[AlbumSniff]`、`[ProfileIntel]`、`[Chat][自动选图]`、`[FindTarget]`，以及簇首的 `ChatVC.updateMessages updateType=4`（hooo:6547，过滤前 9ms）和 `SessionService.addMessages`。过滤发生在消息同步完成之后、角标刷新之间，这是日志能给出的唯一时序锚点。
- 唯一能沾上 UI 边的是 `[Vanished] 转场开始即注入入口（BDSessionPageController）`（hooo:6977、7852；hooo.1:10950、11816），但它只出现在簇与簇之间，不在过滤行紧邻处，且与 cell/header 构建无关。
- 身边页的 cell 行（`[Purify] 身边页(MakeFriends) row=N cell=BDNearbyListTableViewCell`）确实存在，但它们与聊天过滤簇处于不同时间段，无交错，不能用来推断聊天卡的 UI 时序。

### 2.5 失败 / 漏网 / 边界情况的痕迹

- 零失败痕迹——“失败/异常/错误/error/exception/crash/未生效/过滤 0 项”全部零命中，过滤数恒为 1、保留数恒为 14844；唯一的边界信号是第 2.2 节那 3 条落单的“跳过插入”，以及“重试”261 行但全与净化无关。
- 失败类关键词 grep（两文件合计）：`失败` 0、`异常` 0、`错误` 0、`error`/`Error` 0、`exception` 0、`crash`/`闪退` 0、`未生效` 0、`过滤 0 项` 0、`保留 0` 0、`漏` 0。
- `重试`：hooo 93 + hooo.1 168 = 261 行，但去重后全是同一句 `[FindTarget] 静默API分页未推进(stalled=N)，已回退宿主补页，稍后重试`，是 FindTarget 静默拉页的重试，与 Purify/FanPai 过滤无关。
- 开关类：`[Purify]` 行里含“开关”的只有 6 行，全是 `[Purify][标签净化] 拦住推广红点提示的重新显示（开关开着）`（hooo.1:5、hooo:1），无“开关关着/未生效”表述。
- 边界信号（仅有的两处不规则）：① 跳过插入比 setAllSessions 各多 2 条，其中 3 条（hooo:7075、hooo.1:10969、hooo.1:11835）前后 12 行内无 setAllSessions——推测为另一条插入路径的独立跳过，日志未证实漏网，只证实触发路径不唯一；② 保留数 14844 在 103 次里纹丝不动——推测该数字可能是快照常量而非实时会话总数，但日志内无反证，不能断定它是错的。

### 2.6 header 高度、视图重建、首帧相关日志

- 与 REV9 三条根因直接相关的词基本零命中；仅有的 `height` / `frame` / `重建` 命中全部是无关内容（URL 查询参数、角标自查、socket 重建）。

| 词 | hooo | hooo.1 | 命中内容实质 |
|---|---|---|---|
| header | 0 | 0 | 零命中 |
| height | 145 | 256 | 全部是 AlbumSniff URL 里的查询参数 `height=0-500`（身高筛选条件），无一处是视图高度 |
| frame | 6 | 7 | 5+6 条是 `[Chat][角标自查] badge frame={{70, 56}, {36, 16}}…`，1 条是 hooo:7484 `[Track] 按钮已同级注入 UIView（关注左侧，frame 方式）`；无 header/嵌套表 frame |
| layout | 0 | 0 | 零命中 |
| reload / rebuild / first | 0 / 0 / 0 | 0 / 0 / 0 | 零命中 |
| 首帧 / 高度 / cellHeight / p_topHeight / preferredHeight / p_contentHeight / vipCardHeight | 0 | 0 | 零命中 |
| 重建 | 1 | 3 | 全部是 `[Chat][强推] 三级：已重建 socket 链路（p_reconnectSocket）`（hooo:5930；hooo.1:3071、7916、13445），是网络链路重建，不是视图重建 |

- 结论：原版日志没有任何 header 高度归零、视图重建、首帧、frame 改写、reload 的记录——与对照报告 §1.1/§1.2“运行日志零条高度归零、零条 frame 改写”的结论一致，且本轮扩大词表后仍成立。

### 2.7 [Purify] 各类动作总数分布

[Purify] 共 4,497 行，其中身边页逐行日志占 78.5%，聊天推荐过滤三类占 7.0%，角标占 14.3%，我的页与访客页为零。

| 类别 | hooo | hooo.1 | 合计 | 占比 |
|---|---|---|---|---|
| 身边页 row=N cell=BDNearbyListTableViewCell | 1,270 | 2,259 | 3,529 | 78.5% |
| [角标] unread/badge 三联 | 378 | 264 | 642 | 14.3% |
| 移除推荐入口卡 | 61 | 42 | 103 | 2.3% |
| setAllSessions 过滤 | 61 | 42 | 103 | 2.3% |
| 跳过插入推荐会话 | 63 | 44 | 107 | 2.4% |
| showCoverWithType:3 | 1 | 5 | 6 | 0.1% |
| [标签净化] 拦住推广红点提示 | 1 | 5 | 6 | 0.1% |
| [Tab补全] p_changeItemStateAtIndex:0 | 1 | 0 | 1 | <0.1% |
| 合计 | 1,836 | 2,661 | 4,497 | 100% |

- 我的页 / 访客页：[Purify] 行里含“我的”“访客”“mine”“VIP”的为 0 行——与对照报告“`hooo` 里 [Purify] 与我的/mine/VIP 交集 0 条”一致，本轮在两文件都复核为 0。聊天类除推荐三类（313 行）外，只有角标三联（642 行）与标签净化（6 行）与会话页相关。

### 2.8 给 REV10 的可用结论（只基于日志）

1. M-1 的日志形态已钉死：每轮 `移除（sessionId=-1）→ setAllSessions 过滤 1 项 → 跳过插入（语音交友卡片）`，簇内约 0.15 秒一次；REV10 复现时应以“每轮三行、过滤恒 1、保留恒 14844”为验收对照，而非只验单行。
2. 跳过插入存在不经过 setAllSessions 的触发（3 条落单行），REV10 若只钩 setAllSessions，理论上会漏这一路——但日志没点名那条路的方法名，需另探。
3. 日志对 header 高度 / 首帧 / 视图重建零证据：REV9 §1.1 的 frame 改写与 §1.4/§1.7 的创建时隐藏在原版日志里依然找不到任何背书或反证，维持对照报告的“新发明”定性。

## 3. C 轴：fkj 完整度映射

fkj 以 `~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm` 全文为准；当前实现以 raw 拉取的 Ai-TuTu `main` 分支为准（`Tweak.xm` 1024 行 / 38,565 B，blob `3d37c5bc`；目录经 GitHub API 确认，含新增的 `BHSettings.h/.m`、`BHSettingsKeys.h`；`~/workspace/aitu-tu-069` 旧克隆未用）。完整映射报告：`~/workspace/goals/bluedhush/hidden_files/fkj-12-mapping-2026-12-08.md`。

结论先行：**fkj 12 组在代码层面全部已移植，无一组缺失**——当前 `Tweak.xm` 就是 fkj 原文逐行移植 + 每组包一层 `BHSwitchEnabled` 开关门控，12 个开关默认全开（`BHSettings.m` 全 `@YES`）。缺口不在组数，而在接线方式与验收。fkj 的 `%ctor` 弹窗在 fkj 原文里就是注释掉的，当前改用悬浮球入口，不算缺口。

### 3.1 12 行总表

| 组 | fkj 做法 | 当前状态 | 缺口 |
|---|---|---|---|
| 1 撤回/闪照拦截 | `GJIMSessionService p_handlePushPackage:`：type 55 拦截撤回打标记，type 24 闪照解密转普通图 | 已做（`Tweak.xm` L105–184） | 仅缺 7.50.3 存在性探测 |
| 2 撤回/闪照标签 | `UITableViewCell contentView`：`PrivateOther` cell 加 9pt 灰字标签（tag 1069） | 已做（L187–） | 仅缺存在性探测 |
| 3 开屏广告 | `AppDelegateModel showSplashAd:` + `BDIndexPageCoversManager showSplashAd:...finished:`（调 finished 兜底） | 已做（L275、L295–310） | 仅缺存在性探测 |
| 4 附近 ADX/原生广告 | `BDNearbyDataAdapter`：`insertBigMap...` 传 nil、`setAdmsArray:` / `setOriginUserAdsArray:` 空实现 | 已做（Logos 版 L318–348）＋执行中（REV9）：运行时接线（L921–937、L1004–1012） | P0-4、P0-5、P2-2 |
| 5 交友页 Banner | `_TtC5Blued22BDDatingListHeaderView`：`setBannerContainerView:` 藏 + `setBannerContainerViewHeightCons:` 归零（配对） | 已做（L354–380） | 仅缺存在性探测 |
| 6 广告轮播 | `_TtC5Blued24BDAdPicturesCarouselView setAdDataArray:` 空实现 | 已做（L386–396） | 仅缺存在性探测 |
| 7 附近列表过滤 | `BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 后过滤 `listDataSources`（删 `BDNearbyInsertFloor` 与 `is_ads != 0`） | 已做（Logos 版 L406–458）＋执行中（REV9）：运行时接线（L940–994、L1014–1021） | P0-4、P0-5 |
| 8 底栏净化 | `BDTabBarConfig` 三数组只留索引 0,3,4；`UITabBarController setViewControllers:animated:` 过滤直播/发现；`BluedTabBar` 两气泡空实现 + 徽章索引 3→1、4→2 | 已做（L666–758） | 仅缺存在性探测；类名精确匹配（P2-3） |
| 9 强制 SVIP | `LoginData vip_grade`→2、`is_vip_annual`→YES、`vip_exp_lvl`→5、`expire_type`→0；`BDGlobalConfig vip_type`→3 | 已做（L482–514） | 仅缺存在性探测 |
| 10 来访广告过滤 | `RecentlyVisitorViewController` 三入口后过滤 `visitorArray`（删 `uid == 0`） | 已做（L600–652） | 仅缺存在性探测 |
| 11 来访 VIP 权限 | `BDPrivilegeService +isHavingThePrivilege:` 恒返 YES | 已做（L529–536） | 仅缺存在性探测 |
| 12 相册保护绕过 | `BDGlobalConfig is_open_pic_ban_save`→NO；`BDPhotoBrowserBasicCell album_ban_save` / `feed_pic_ban_save`→0 | 已做（L562–586） | 仅缺存在性探测 |

### 3.2 缺口清单

**P0（直接影响当前验收：去广三页 + 心形）**
- **P0-1** REV9 §1.1/§1.2/§1.3/§1.4/§1.5/§1.7 执行中未验收（代码在 `BHRemove*.m` 里已写，真机未过即 v1 去广未闭合）——等 REV9 结果，不另开轮次。
- **P0-2** 聊天卡数据层 `BDSessionViewController setAllSessions:` 过滤推荐卡会话缺失（代码 grep 0 命中）——REV10 第一项，先探 7.50.3 存在性。
- **P0-3** 我的页 VIP 卡宿主杠杆 `BDMineHeaderView3 vipCardHeight`（类方法 + 实例方法）/ `updateVipCardHidden:` 缺失（代码 0 命中）——REV10，先探存在性。
- **P0-4** Hook 4/7 的 REV9 运行时接线（`bh_*`，`Tweak.xm` L921–994）没有任何 `BHSwitchEnabled` 检查——开关关了仍过滤/吞数组，与 Logos 版门控口径冲突——REV10 修（REV9 执行中，不改任务书）。
- **P0-5** Hook 4/7 同一 5 个方法被 Logos `%hook` 与运行时 `method_setImplementation` 双钩叠加——两层都会跑，行为难预测——REV10 定只留一套。
- **P0-4/P0-5 补充说明（协调员标注）：** 这两个是 REV9 正在写的运行时接线自身的缺陷，不是原版漏掉的杠杆。按“不改执行中 REV9”的既定决策列入 REV10；但双钩叠加涉及同一方法的两层实现都会跑，行为难预测，父侧可酌情判断是否值得打断 REV9。任务书层面 REV9 §1.9 只要求“先验后钩、真正接线”，未规定与 Logos 版的关系——这是任务书的口径缺口，REV10 任务书应写明“同一方法只留一套 hook”的执行方式。

**P1（v1 该有，REV9 没覆盖）**
- **P1-1** 身边 TopFixCall 门控 `BDNearbyTopFixView p_shouldDisplayCallModule` / `p_shouldShowCallModule` 缺失——REV10 探。
- **P1-2** 聊天 header 第二杠杆 `BDSessionCallLiveHeader preferredHeight` / `preferredHeightForCallSection:liveSection:items:` / `p_contentHeight` 缺失（代码只 patch 了 `BDSessionListHeader1` 两方法）——REV10 备选。
- **P1-3** SuperCall 展示入口 `BDSuperCallBannerView4 showNsnofyView` 缺失（代码只有 sweep 藏视图）——REV10 探。
- **P1-4** 爱心 soulmate 状态层（`setSoulmate_enable:...` / `UserBasic soulmate_enable` / `heartSwitchClick:`）缺失（代码只有 `BDPagView` 视图藏）——REV10 备选。
- **P1-5** 除 Hook 4/7 外其余 10 组 fkj 方法在 7.50.3 的存在性无运行时探测（只有 Hook 4/7 的 5 个方法有 `class_getInstanceMethod` 探测日志）——REV10 补只读探测日志。
- **P1-6** 我的页服务 cell 尺寸杠杆未点名验收——机制已有（`BHRemoveDelegatePatch.m` L118–122 `bh_coll_sizeItem` 返 `CGSizeZero`），REV10 验收细化即可，不用新写代码。

**P2（可延后）**
- **P2-1** Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——更后，7.50.3 走 grid 路径才补。
- **P2-2** `bh_setAdmsArray` 转调 `orig(nil)` 而非 fkj 纯空实现（效果等价）——更后统一。
- **P2-3** Hook 8 只认类名精确等于 `BluedBaseTabbarController`，改名则静默失效——更后加存在性日志。

## 4. D 轴：宿主自有同步方法——能不能替代 REV9 §1.1 的 frame 改写

先说结论：**6 个方法没有一个达到“可替代”。** 全部是“可能”档——都有原版登记（Hush 或 Enhancer），但行为证据全是零：没有任何一处资料写过它们返回什么、干什么；`hooo` / `hooo.1` 两份原版运行日志里 6 个方法名 0 命中；合同表 `task-048-054-design.md`（410 行）里 6 个方法名也是 0 命中。唯一能确认的 7.50.3 事实是三个类的存在：`BDNearbyTopFixView`、`BDSessionCallLiveHeader`、`BDMineHeaderView3` 都在 REV8 dump 里出现过；`BDNearbyMakeFriendsSubPageController` 是视图控制器，dump（纯视图层级）里看不到是正常的，不能算不存在。

另外两个核查点：① 任务书说的 10 份 `BHViewDump-20261207-2340*.txt` 实际都在（234021/234026/234039/234044/234052/234057/234104/234110/234115/234124），后 4 份补查——`BDSessionCallLiveHeader` 在 234104:503、`BDNearbyTopFixView` 在 234124:1680 有出现，方法名依然 0 命中。② REV9 任务书（TanTa commit ad11f4d8）没碰，只读。

### 4.1 `BDNearbyTopFixView p_topHeight`

- Hush 注册（D 档，有 origImp）：`HushNearby.m` L64：`{ "BDNearbyTopFixView", "p_topHeight", 0x1392b4 }`。`hooks_final.json` L4318–4325：site 1262700，imp 1282740，orig 2723352，x2_raw `0x1392b4`；`manifest.json` L1838–1842；`mshook_sites.json` L3219–3225。文件头 L1–4 说明 replacement 全部为 NULL（“安装时只登记不 hook”），所以原版只占了位，没写过返回值逻辑。
- Enhancer：无登记。`enh-hooks.json` 里 `BDNearbyTopFixView` 只有 6 条（`p_shouldDisplayCallModule`、`p_shouldShowCallModule`、`suspendMenuInView:`、`cancelSuspendMenu`、`tabSwitchView:…`、`layoutSubviews`），没有 `p_topHeight`；`enh-objc.json` 里该类只有类名字符串（L19443、L22851），无此方法；材料文档无此行。
- 合同表：无。`task-048-054-design.md` 全文 0 命中；该表对 hook 行的定级就是“除签名外 UNKNOWN”。
- 运行日志（B 档）：0 命中。`hooo`（8915 行）、`hooo.1`（14986 行）里 `topHeight` / `BDNearbyTopFixView` 均为 0 条；身边页只有逐行 Purify 日志。
- REV8 设备证据：类存在，方法未现。dump 234021:1805、234026:1805、234124:1680 都有 `BDNearbyTopFixView frame=@0.0,0.0 hidden=0`，其下紧贴 `UITableView frame=@0.0,109.0`（234021:1806）——y=109 结构属实。Overlay REV8 段（L1436–1804）方法名 0 命中；类只出现在 delegate patch 行。
- 语义：名字读作“顶部高度”，推测是返回顶部固定区高度的 CGFloat getter。返回类型、返回值：原版无此证据。
- 替代可行性：可能。Hush 登记 + 非零 origImp + 类在 7.50.3 已证实，是 §1.1 的候选杠杆之一；但无任何行为证据，且 7.50.3 的身边 header 是三层结构（`BDNearbyHeaderView → BDNearbyTopFixView → 嵌套表 @0,109`），5.19.4 注册表里没有“嵌套表 y=109”这个概念——`p_topHeight` 在 7.50.3 是否还决定这个 109 偏移，完全未证实。
- 替代做法（若探通）：先探存在性（`respondsToSelector` / `class_getInstanceMethod` + 入口日志打印 orig 返回值，看基线是不是约 109 或 header 高）；若存在且返回值与嵌套表 y 联动，则 hook 后在“顶部模块已藏”时返回缩减后的值（具体减多少以探到的基线为准，不要先猜 0），让宿主自己的布局把嵌套表顶上去，替代 sweep 的 frame 重写。

### 4.2 `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:`

- Hush 注册（D 档，有 origImp）：`HushNearby.m` L44：`{ "BDNearbyMakeFriendsSubPageController", "synchronizeTopHeaderWithHeight:", 0x1399f4 }`。`hooks_final.json` L4402–4408；`manifest.json` L1642–1646；`mshook_sites.json` L3282–3288（`cls_via_call: null`）。同类相邻登记：`tableView:heightForRowAtIndexPath:`（L46，`0x139e9c`）、`viewDidLayoutSubviews`（L49，`0x1399e8`，与本方法地址仅差 12 字节，说明是同一片小方法区，但这只是地址邻近，不证明调用关系）。
- Enhancer：无登记。`enh-hooks.json` / `enh-objc.json` / 材料文档 0 命中。合同表：无，全文 0 命中（连 `MakeFriends` 都是 0 命中）。运行日志：0 命中。
- REV8 设备证据：无法验证。该类是视图控制器，10 份 dump（纯视图层级）里 0 出现是正常的；Overlay REV8 段 0 命中。7.50.3 存在性未探。
- 语义：“按给定高度同步顶部 header”——带一个高度参数的动作方法（推测 void），不是取值器。参数类型、调用时机、调用者：原版无此证据。
- 替代可行性：可能，且是 6 个里最贴合 §1.1 目标的一个。名字与 §1.1 的目标（“让 header 高度同步收回来”）字面吻合，又是 Hush 登记的非零 origImp 方法；但同样零行为证据，且连类在 7.50.3 是否还在用都没探过。
- 替代做法（若探通）：两条路二选一：① 拦截宿主对它的调用，把传入的高度参数改写为缩减后的值（藏了哪些模块就减多少）；② 藏模块后主动调它一次，传入缩减后的高度，让宿主自己的同步路径去重排嵌套表。无论哪条，都必须先探到“它确实被调用、且调用后嵌套表 y 跟着变”，否则不能替代 §1.1。

### 4.3 `BDSessionCallLiveHeader preferredHeight`（类方法）

- Enhancer 注册（D 档，有 replacement）：`enh-hooks.json` L481–493：site `0x64f60`，`class_kind: metaclass`，replacement `0x6b27c`，orig_slot `0x1732d0`。同组另有 `preferredHeightForCallSection:liveSection:items:`（类方法，`0x6b2d8`）、`initWithFrame:`（`0x6b3b0`）、`layoutSubviews`（`0x6b474`）、`p_baseHeaderHeight`（`0x6b4e4`）、`p_contentHeight`（`0x6b540`）。`enh-objc.json` L8558–8562。材料文档 L385（row 243）标注“未分析（仅登记）”。
- Hush：无登记。`BDSessionCallLiveHeader` 在 `hooks_final.json` / `manifest.json` 里 0 条；`HushPurify.m` 只有 `BDSessionListHeader1` 的 6 条。合同表、运行日志：0 命中。
- REV8 设备证据：类存在。dump 234039:503、234044:503、234104:503：`BDSessionCallLiveHeader frame=@0.0,0.0 hidden=1`，其下 `BDTipViewContainer hidden=1` 但 `BDSessionCallLiveCardView hidden=0`——正是 REV8 “header 藏了但高度仍返回原值、白带 ~241pt”的现场。方法本身在 dump/日志里 0 出现。
- 语义：类方法读作“期望总高度”，推测是聊天 header 总高度的入口（对照报告 M-5 同样判断“尤其可能是总高度入口”）。返回类型、返回值：原版无此证据。
- 替代可行性：可能——但只针对 REV9 §1.3（聊天 header），不能替代 §1.1。身边页和聊天页是两个类、两处 header，此方法与 §1.1 无关。作为 §1.3 的第二杠杆是合理的：Enhancer 登记 + 类在 7.50.3 已证实；但方法未探、无行为证据，且 §1.3 已有在 7.50.3 证实可用的 `BDSessionListHeader1 p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`，这组只能当备选。
- 替代做法（若探通 §1.3 失败后）：探存在性并记 orig 返回值基线；若存在，hook 类方法在“通话/live 区已藏”时返回 0（或只剩菜单/提示时的高度），预期聊天列表 header 高度随之塌掉；若类方法不被宿主咨询，再看实例方法 `p_contentHeight`。

### 4.4 `BDSessionCallLiveHeader p_contentHeight`（实例方法）

- Enhancer 注册（D 档，有 replacement）：`enh-hooks.json` L541–549：site `0x6501c`，`class_kind: class`，replacement `0x6b540`，orig_slot `0x1732f8`。`enh-objc.json` L8566。材料文档 L384（row 242）标注“未分析（仅登记）”。
- Hush、合同表、运行日志：与上条相同，全部 0 命中。REV8 设备证据：与上条共享同一处类存在证据；方法本身 0 出现。
- 语义：读作“内容高度”，推测是 header 内部内容区的高度分量（与 `p_baseHeaderHeight` 并列的另一分量）。返回类型、返回值、与 `preferredHeight` 的换算关系：原版无此证据。
- 替代可行性：可能——同样只针对 §1.3，不能替代 §1.1。地位低于 `preferredHeight`：若 `preferredHeight` 是总高度入口，`p_contentHeight` 只是其中一个分量，单改它未必能让总高度塌掉。
- 替代做法（若探通）：与 `preferredHeight` 同轮探测，先记 orig 基线；若 `preferredHeight` 不可用或改后无效，再试 hook `p_contentHeight` 返回 0，观察 header 总高度是否跟随变化；若两者都不驱动总高度，则此路放弃，回 `BDSessionListHeader1` 那组。

### 4.5 `BDMineHeaderView3 vipCardHeight`（类方法 + 实例方法）

- Enhancer 注册（D 档，有 replacement，双登记）：`enh-hooks.json` L5569–5581：类方法 site `0x69774`，replacement `0x8763c`，orig_slot `0x173fd0`；实例方法 site `0x69798`，replacement `0x87698`，orig_slot `0x173fd8`。`enh-objc.json` L9566。材料文档 L248–249（rows 106–107）均标注“未分析（仅登记）”。类方法与实例方法同时被登记，暗示两者都被宿主咨询（一个可能是定值，一个是实例实际值），但这只是登记形态的推测，无行为证据。
- Hush：无登记。`BDMineHeaderView3` 在 `hooks_final.json` / `manifest.json` / `mshook_sites.json` 里均为 0 条；`HushPurify.m` L109 只有 `BDMineHeaderView2 layoutSubviews`（5.19.4 时 header 还是 View2）。`BDMineVipPurchasePrivilegeCardView` 同样 0 条。合同表：0 命中。运行日志：0 命中（`hooo` 里 `[Purify]` 与“我的/mine/VIP”交集为 0 条）。
- REV8 设备证据：类存在，缺口精确对应。dump 234052:148、234057:148：`BDMineHeaderView3 frame=@0.0,0.0 hidden=0`；其下 `BDMineVipPurchasePrivilegeCardView frame=@0.0,0.0 hidden=1`（234052:234）——卡已藏、header 高度 324pt 一分没缩，正是 REV9 §1.5 要补的缺口。Overlay REV8 段方法名 0 命中。
- 语义：“VIP 卡高度”，推测类方法返回标准卡高、实例方法返回本 header 的实际卡高。返回类型、具体数值：原版无此证据。
- 替代可行性：可能——针对 REV9 §1.5（我的页），不能替代 §1.1。它是 6 个里与 REV9 缺口对得最准的一个（324pt 不缩 ↔ 高度方法），且 Enhancer 双登记 + 类在 7.50.3 已证实；但方法未探、无行为证据。
- 替代做法（若探通）：先探两个方法是否存在并记 orig 返回值（类方法基线 vs 实例方法，看实例方法是不是约等于卡高）；若存在，hook 实例方法（类方法视探测结果决定是否同改）在“VIP 卡已藏”时返回 0，预期 `BDMineHeaderView3` 高度相应缩减、页身 ~550pt 空白随之收掉；若只改类方法无效，说明宿主只咨询实例方法，反之亦然——以实测为准。

### 4.6 `BDMineHeaderView3 updateVipCardHidden:`

- Enhancer 注册（D 档，有 replacement）：`enh-hooks.json` L5593–5601：site `0x697c0`，replacement `0x876f4`，orig_slot `0x173fe0`。`enh-objc.json` L9570。材料文档 L247（row 105）标注“未分析（仅登记）”。相邻登记 `updateVipCard`（site `0x697e8`，replacement `0x8774c`）。
- Hush、合同表、运行日志、REV8 dump/日志：与上条相同，方法名全部 0 命中。
- 语义：“更新 VIP 卡 hidden 状态：”，推测接受一个 BOOL，设置卡片显隐并可能触发重布局。参数语义（YES=藏还是 YES=显示）、是否触发高度重算：原版无此证据。
- 替代可行性：可能——针对 §1.5 的显隐侧，不能替代 §1.1。且边际价值低于 `vipCardHeight`：REV8 的 dump 已证明卡片 `hidden=1` 靠 sweep 已经做到了，缺的是高度不是显隐；此方法的价值只在“走宿主自己的显隐入口更干净、防重建闪现”，且只有当它内部联动重算高度时才能顺带补高度缺口——这一点无证据。
- 替代做法（若探通）：探存在性；hook 后强制传 YES（或在藏卡后主动调一次传 YES），观察两点：① 卡片是否稳定保持 hidden、不再被宿主重建翻回；② header 高度是否随之缩减。若只有①、没有②，则它只能当显隐加固，高度仍需 `vipCardHeight` 返回 0 来收。

### 4.7 §1.1 失败后的下一跳（优先级排序）

| 优先级 | 方法 | 探什么（一句） |
|---|---|---|
| 1 | `synchronizeTopHeaderWithHeight:` | 它在 7.50.3 存在吗、宿主调它时传什么高度、调完嵌套表 y 跟不跟变 |
| 2 | `p_topHeight` | orig 返回值基线是多少（是不是约 109）、改返回值后嵌套表 y 跟不跟变 |
| 3 | `vipCardHeight`（类 + 实例） | 两个方法在 7.50.3 存在吗、orig 返回值各是多少（实例方法是否约等于卡高） |
| 4 | `updateVipCardHidden:` | 传 YES 后卡片稳不稳定 hidden、header 高度会不会自己缩 |
| 5 | `preferredHeight`（类方法） | 在 7.50.3 存在吗、orig 返回值是不是聊天 header 总高度 |
| 6 | `p_contentHeight` | 存在吗、改它能否带动 `preferredHeight`/总高度变化 |

排序理由：§1.1 的直接替代品只能是身边页的两个方法，`synchronize` 是执行器（调高度）、`p_topHeight` 是取值器（读高度），先探执行器再探取值器；我的页两个方法是 §1.5 的缺口，其中高度（`vipCardHeight`）比显隐（`updateVipCardHidden:`）更缺——卡已经藏住了（dump 234052:234），高度还没收；聊天两个方法是 §1.3 的备胎，且 §1.3 已有证实可用的 `BDSessionListHeader1` 杠杆，所以排最后，总高度入口（`preferredHeight`）先于分量（`p_contentHeight`）。

### 4.8 6 行总表

| 方法 | 证据等级 | 可否替代 §1.1 | REV10 探测优先级 |
|---|---|---|---|
| `BDNearbyTopFixView p_topHeight` | D 档：Hush 登记（origImp `0x1392b4`），replacement NULL；Enhancer/合同表/日志 0 命中；类在 7.50.3 dump 已证实 | 可能（§1.1 候选，需先探） | 2 |
| `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:` | D 档：Hush 登记（origImp `0x1399f4`），replacement NULL；其余全部 0 命中；类在 dump 里不可见（VC），7.50.3 存在性未探 | 可能（§1.1 最贴合候选，需先探） | 1 |
| `BDSessionCallLiveHeader preferredHeight`（类方法） | D 档：Enhancer 登记（replacement `0x6b27c`）；Hush/合同表/日志 0 命中；类在 7.50.3 dump 已证实 | 不可（属 §1.3，不是 §1.1）；§1.3 备选=可能 | 5 |
| `BDSessionCallLiveHeader p_contentHeight` | D 档：Enhancer 登记（replacement `0x6b540`）；其余 0 命中；类在 7.50.3 dump 已证实 | 不可（属 §1.3）；§1.3 备选=可能，分量级 | 6 |
| `BDMineHeaderView3 vipCardHeight`（类 + 实例） | D 档：Enhancer 双登记（`0x8763c` / `0x87698`）；Hush（View2 时代）/合同表/日志 0 命中；类在 7.50.3 dump 已证实 | 不可（属 §1.5）；§1.5 替代=可能 | 3 |
| `BDMineHeaderView3 updateVipCardHidden:` | D 档：Enhancer 登记（replacement `0x876f4`）；其余 0 命中；类在 7.50.3 dump 已证实 | 不可（属 §1.5 显隐侧）；§1.5 补充=可能 | 4 |

分档说明：6 个方法无一落入“不可判断”档（都有至少一处原版登记），也无一达到“可替代”档（行为证据全零——无返回值、无调用记录、无反编译分析）。“可能”的含义统一是：有登记、无线索之外的行为证据，必须先探 7.50.3 存在性 + orig 返回值/调用行为，探通了才能写进 REV10 任务书；探之前，任何“返回 0 / 传 0”的具体数值都是猜测，不应写进任务书。

## 5. E 轴：GitHub 类似项目

先说结论：同类项目的主流共识只有一个——**别在视图层藏，要在数据源/模型层让广告行根本不被创建**。5 个候选里 4 个都用这招，只是拦截点不同。REV9 正在走的路线 A（数据源）方向是对的，这轮搜索等于给它找到了 4 份独立的开源背书。

执行说明：按 active-learning 规矩先查了方法库，M-001～M-006 无一覆盖去广告/高度/重建/首帧，才开始搜。搜索轮次：第 1 轮 3 组并行（theos 去广告 / Instagram·微信·微博去广告 / `heightForRowAtIndexPath` 返回 0），第 2 轮补 3 组（uYouPlus / SCInsta 源码 / instagram-no-ads），共 2 轮即找到对题候选，未到 3 轮上限。坦白一个偏离：技能要求 `stars:>500 + 近一年更新`，本领域满足的只有 SCInsta（889）和已归档/闭源的 uYouPlus。去广告 tweak 这个 niche 里 stars 普遍偏低，放宽了 stars 门槛，但坚持了“必须读到真实代码、模式能对应三个问题之一、许可证允许参考”三条硬标准，5 个候选的代码段都亲眼验过。

### 5.1 候选清单

1. **SoCuul/SCInsta** / 889 stars / 解决①② / 模式：`objectsForListAdapter:` 返回前过滤数组，广告模型直接剔除、行不建 / https://github.com/SoCuul/SCInsta
2. **shajon-dev/Facebook-Plus** / 89 stars / 解决①②③ / 模式：单点拦截，模型基类 `FBMemModelObject initWithFBPandoTree:` 里判 `SPONSORED/sponsoredData` 后返回 nil，全仓只 hook 一次 / https://github.com/shajon-dev/Facebook-Plus
3. **mumuisdog/ThreadsPulse** / 251 stars / 解决②③ / 模式：三阶段拦截——广告请求、赞助项回包、插入 feed 三个口全堵，任一口堵住都行 / https://github.com/mumuisdog/ThreadsPulse
4. **SideloadLabs/Infinitok-public** / 31 stars / 解决①②③ / 模式：模型 `initWithDictionary:/init` 里扫 5 个广告标志（`isAds/isAd/isAdItem/isAdsOrPseudoAds/isPromoted`）后返回 nil，各 `*AdController adModel` 返回 nil / https://github.com/SideloadLabs/Infinitok-public
5. **pwnless/WechatNoAds** / 19 stars / 解决①（②部分） / 模式：`isAd/isVideoAd` getter 返回 NO + 广告数据入口空实现 + 广告 cell 高度方法返回 0 / https://github.com/pwnless/WechatNoAds

补充说明（没进清单的）：`haoict/instagram-no-ads`（138 stars，GPLv3）是 SCInsta 该模式的祖先，同款 `removeAdsItemsInList` 反向枚举删除，不重复计数；`efibalogh/sparkle-ig`（319 stars）是 SCInsta 的 fork，同模式，略过；`qnblackcat/uYouPlus`（7,561 stars）符合 stars 门槛但已归档且核心 uYou 闭源，看不到去广告实现，没采用；DYKiller 按任务要求没重找。

### 5.2 逐个核实的证据（30 秒筛查 + 读源码，不是只看 README）

- **SCInsta**：GPL-3.0，v1.1.1 / IG 418.2.0，474 commits；已读 `src/Features/Feed/HideFeedItems.xm` 全文——`removeItemsInList(list, isFeed)` 正向建过滤数组，判据 `IGFeedItem.isSponsored/isSponsoredApp` 或 `IGAdItem`，5 个 `objectsForListAdapter:` 入口（主 feed / reels / 上下文 / 视频 / chaining）全拦，故事广告池 `IGStoryAdPool/IGStoryAdsManager/IGStoryAdsFetcher` 的 init 直接返回 nil。
- **Facebook-Plus**：GPL-3.0，2026-12-07 仍在推，89 stars；本地浅克隆核对 `src/Features/Feed/FBPFeedHooks.xm` 与 `src/Features/Ads/FBPAdsHooks.xm`——`FBPShouldFilterModel`（`category==SPONSORED` 或 `sponsoredData!=nil`，另加类名 infix）+ `%hook FBMemModelObject initWithFBPandoTree:` 返回 nil；文件头明确写了“同一模型类只 hook 一次、安装前判 `instancesRespondToSelector:`、once latch 防重复安装”，正好对上我们的“同一方法只装一套钩子”铁律；另有 `FBVideoFeedAdsPool insertedItems` 返回 `@[]`、故事广告 fetch 空实现、Marketplace 在 GraphQL 层过滤。
- **ThreadsPulse**：251 stars，v1.34.0，2026-12-05 push；已读 `Tweak.x` L95–163——文件头自述“三阶段：广告请求、回来的赞助项、插入 feed，任一阶段够用，其余是兜底”，`%group Ads` 里 `IGBCNAdsManager startNewAdDeliveryWithSurfaceDelegate:/processSponsoredItems:`、`BCNMainFeedAdsInsertionSurfaceHandler adInsertionHandler:/receivedSponsoredItems:`、`IGAdFetcherManager adFetcher:didReturnAdsResponse:` 全是开关一开就 `return`。注意：该仓无 LICENSE 文件，只学思路、不抄代码，所以没记进方法库。
- **Infinitok**：GPL-3.0，31 stars，2026-12-05 更新；已读 `Tweak.x` L1946–2047——`InfinitokModelLooksLikeAd` 用 NSInvocation 逐个调 5 个 BOOL 广告标志并校验返回类型，`AWEAwemeModel initWithDictionary:error:/init` 判广告后返回 nil，5 个 `*AdController` 的 `adModel` 返回 nil。
- **WechatNoAds**：MIT，19 stars，但最后 push 是 2023-12-18（旧版微信接口，只取模式不抄类名）；已读 `Tweak.x` 全文——`WCDataItem/WCMediaItem isAd/isVideoAd` 返回 NO，`WCAdvertiseStorage setOAdvertiseData:` 与 `WCAdvertiseLogicMgr updateAdvertiseDataList:` 空实现，`getappmsgad` 请求改写到 204 地址，`BTCanvasItemCellView canvasViewHeight` 与 `BTCanvasItemCellViewModel viewHeight` 返回 0。

### 5.3 推荐采用的一个

**SCInsta 的 list 过滤 + Facebook-Plus 的单点 init-nil，合起来当一个模式用（即方法库 M-007 + M-008）。**

为什么是它：
- 一次性解三个问题：行没建出来，就没有高度要收（①）、没有视图可重建闪现（②）、首帧也没有东西可亮（③）。视图层“藏+收高度”是事后补救，这招是事前不让它出生。
- 与 REV9 路线 A 和 fkj Hook 4/7（`insertBigMapAndOperationWithModel:` 传 nil、`setAdmsArray:` 空实现、后过滤 `is_ads != 0`）是同一族做法，不是另起炉灶；REV9 原版对照里漏掉的 6 个杠杆（M-1 聊天卡 `setAllSessions:` 过滤等）也全是这个族的。
- 落地提醒（已写进方法条目）：Blued 7.50.3 的数据源方法表目前在 `objc_meta.txt` 里不存在，所以第一步是探方法名——先找 Blued 的取列表方法（对应 `objectsForListAdapter:`）或广告单元模型基类的构造方法（对应 `initWithFBPandoTree:`），找不到就退到 M-009 兜底。ThreadsPulse 的三阶段（请求 + 回包 + 插入全堵）建议只当纵深防御的设计思路参考，不抄代码。

### 5.4 记进方法库的情况

`~/workspace/learning/methods.md` 新增 3 条，已 grep 核对编号连续（M-007 / M-008 / M-009，全是 0 次、待首用）：
- **M-007** 去广告：数据源层过滤，不建行（SCInsta，GPL-3.0）——解①②
- **M-008** 去广告：模型 init 返回 nil，单点拦截（Facebook-Plus + Infinitok，GPL-3.0）——解②③
- **M-009** 去广告兜底：广告标志 getter 返回 NO + 高度方法返回 0（WechatNoAds，MIT）——数据源方法找不到时用，解①

ThreadsPulse 的三阶段模式因无 LICENSE，没记进方法库，只在候选清单与推荐里写明思路。执行记录：E 轴执行结果里有一条子进程 SIGTERM（浅克隆清理时），报告完整交付，未见影响。

## 6. 汇总：REV10 候选清单（按优先级）

每条写明：证据等级、7.50.3 存在性状态、是否需真机先探再写任务书。全部条目都需先探再写任务书——没有一条可以直接开工写代码。

| # | 候选 | 证据等级 | 7.50.3 存在性 | 先探内容 |
|---|---|---|---|---|
| 1 | M-1：聊天卡数据层 `BDSessionViewController setAllSessions:` 过滤（REV10 第一项） | B（日志部分证实：每轮滤 1 项、保留 14844）+ D | 类存在；方法未探 | 方法存在性；存在则记日志采被滤项 `sessionId`/类名/推荐标记，确认谓词后再写过滤；验收对照“每轮三行、过滤恒 1、保留恒 14844”；另探跳过插入的独立触发路径（3 条落单行的方法名） |
| 2 | Hook 4/7 双钩去重 + 开关门控补齐（C P0-4/P0-5） | 代码已证实（Ai-TuTu `Tweak.xm` L921–994 vs Logos L318–458） | 已证实（REV9 在写） | 无需探存在性，需定执行方式：同一方法只留一套 hook；运行时接线补 `BHSwitchEnabled` 检查 |
| 3 | M-2：我的页 `BDMineHeaderView3 vipCardHeight`（类+实例）+ `updateVipCardHidden:` | D（仅登记） | 类存在；方法未探 | 方法存在性；存在则只记日志：`vipCardHeight` 返回值、`updateVipCardHidden:` 传入 BOOL 与卡片 hidden 变化 |
| 4 | M-3：服务 cell `sizeForItemAtIndexPath:`（VC2 + VC3 都探） | D（仅登记） | VC3 活着已证实；VC2 是否在用未证实 | 两类都探存在性；存在则记日志看各 indexPath 返回的 CGSize；确认后真机试目标项返回 `CGSizeZero`，以 dump 占位消失验收 |
| 5 | §1.1 失败后下一跳：`synchronizeTopHeaderWithHeight:` → `p_topHeight` | D（仅登记） | 类 VC 未探；`BDNearbyTopFixView` 类存在，方法未探 | 存在性 + orig 返回值基线 + 调用后嵌套表 y 是否跟变；先探执行器（synchronize）再探取值器（p_topHeight） |
| 6 | M-4：身边 `p_shouldDisplayCallModule` / `p_shouldShowCallModule` 布尔门控 | D（仅登记） | 类名与方法均未探 | 先探类名（`BDNearbyTopFixView` vs `BDNearbyTopFixView`）与方法存在性；记日志看正常返回值；确认后真机试强制 NO |
| 7 | M-5：聊天 header `preferredHeight` / `p_contentHeight` 第二杠杆 | D（仅登记） | 类存在；方法未探 | 方法存在性；记日志对照两组 header 方法返回值，定生效入口；确认后真机试 `preferredHeight` 返回 0 |
| 8 | M-6：SuperCall `showNsnofyView` 展示入口拦截 | D（仅登记） | 未探（banner 全程未出现） | 探 View4 与 View3 两个类 + 方法存在性；若不存在，靠 dump 找 7.50.3 实际 banner 类名，不要凭空钩 View4 |
| 9 | 爱心 soulmate 状态层备选（`setSoulmate_enable:…` / `UserBasic soulmate_enable` / `heartSwitchClick:`） | D（仅登记） | 未探 | 方法存在性；§1.7 失败后才启用 |
| 10 | 其余 10 组 fkj 方法 7.50.3 存在性只读探测日志（C P1-5） | A（fkj 实现）+ 未探 | 未探 | 只读探测：每组方法存在与否记日志，不改行为 |
| 11 | 数据层纵深：M-007/M-008 落地——找 Blued 列表取方法或广告模型基类构造方法 | GitHub 模式（SCInsta GPL-3.0、Facebook-Plus GPL-3.0） | 未探 | 先找 Blued 的取列表方法（对应 `objectsForListAdapter:`）或广告单元模型基类构造方法（对应 `initWithFBPandoTree:`）；找不到则退到 M-009 兜底；ThreadsPulse 三阶段只作设计参考 |
| 12 | 我的页验收细化：点名 `sizeForItemAtIndexPath:` 返回 0 为 8 个服务 cell 首选杠杆（C P1-6） | 机制已有（`BHRemoveDelegatePatch.m` L118–122） | 已证实 | 无需探，REV10 验收写明即可 |

REV10 任务书动笔前的流程（Arue 2026-12-08 00:16 立规）：① 先完成本报告式对照并写进 §0；② 再查 GitHub 类似项目；③ 然后才行动。本报告就是第 ① 步的深化；第 ② 步见 §5。

## 7. 对 REV9 的影响判定

**没有任何一项发现要求改执行中的 REV9。** 全部发现只记给 REV10。理由与对照报告 §7.3 一致：REV9 已在 Minis 执行中，中途改书风险大于收益；漏掉的杠杆全部需要先探 7.50.3 存在性，探完才能写进任务书，现在改等于让 Minis 猜；REV9 的 §1.4/§1.5 已能先止血，漏掉的杠杆是“更优解”不是“唯一解”。

唯一需要父侧酌情判断的一点：C 轴 P0-4/P0-5 是 REV9 正在写的运行时接线自身的缺陷（无开关检查 + Logos 与运行时双钩叠加），不是原版漏掉的杠杆。按既定决策列入 REV10；但双钩叠加涉及同一方法的两层实现都会跑，行为难预测，若 REV9 真机出现开关失灵或重复过滤的怪现象，第一怀疑对象就是这两处。

## 附录：证据索引与分工文件

- A 轴：六个杠杆行为分析（本报告 §1）
- B 轴：原版日志深挖（本报告 §2）；日志 `~/workspace/bluedhush-work/orig-log/hooo`（8,915 行，17:45:53–17:52:10）、`hooo.1`（14,986 行，17:34:56–17:45:53）
- C 轴：fkj 完整度映射（本报告 §3）；完整映射报告 `~/workspace/goals/bluedhush/hidden_files/fkj-12-mapping-2026-12-08.md`；fkj 源码 `~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`；当前实现 Ai-TuTu `main` 分支 `projects/bluedhush/`（raw 拉取，`Tweak.xm` blob `3d37c5bc`）
- D 轴：宿主自有同步方法（本报告 §4）
- E 轴：GitHub 类似项目（本报告 §5）；方法库新增 M-007/M-008/M-009（`~/workspace/learning/methods.md`）
- 上游报告：`rev8-test-analysis.md`（REV8 根因）、`rev9-vs-original-comparison.md`（REV9 原版对照，含 §5 M-1~M-6、§6 方法论分歧、§7.4 REV10 清单 8 条）、`task-074-datasource-remove-ads-rev9-taskbook.md`（REV9 任务书，TanTa commit `ad11f4d8`，执行中，未碰）
- 纠正记录：对照报告“210 行”误算→本报告 §2.1 纠正为 313 行（移除 103 + 过滤 103 + 跳过 107）；分析文件 §6 第 9 条“日志 6 条全 exists”已由 REV9 任务书 §1.9 纠正为 5 exists + 1 absent（absent 是正确结果）。
