# 任务 074 REV10 · 修 REV9 拦下的 F1/F2/M1/M2/M3 + 11 组只读探测

- task_id: 074 REV10 · build tag `074R10-20261208`
- 基线：Ai-TuTu 提交 `ad09ae15`（074 REV9）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev10.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV9

## §0 背景与证据锚点（先读完再动手）

### 0.0 本任务书是怎么来的（Arue 选 B：推倒重写）

- 2026-12-08 07:02 父侧给 Arue 两个选项：A 在旧草稿上改，B 推倒重写。Arue 2026-12-08 10:09 选 **B**。
- 旧草稿 `task-074-datasource-remove-ads-rev10-taskbook.md`（12,695 B，2026-12-08 00:58 存）只有 §0、§1–§6 全缺，且 §0 有 3 处过期内容（见 §0.2 对账表）。旧草稿只作 §0 素材，不作底子；本任务书按深挖第二轮 §5（12 条修正）+ §6（10 项检查清单）从零重写。旧草稿不动、不推 GitHub、不碰 TanTa `instructions.md`。
- 本任务书动笔前，第 ① 步对照已完成（深挖第二轮 01:20 交付 + 对照库 `future-features-comparison.md`），第 ② 步 GitHub 已查过，不是先写书后补对照（REV9 的教训；Arue 2026-12-08 00:16 立规：新增/完善功能先查原工程资料、再查 GitHub 类似项目、然后再行动）。

### REV9 为什么被拦下（代码核查结论：不可交付）

REV9（`074R9-20261207`，Ai-TuTu `ad09ae15`）Minis 2026-12-08 00:10–00:50 执行完，十条都说做完了。父侧核查结论是**不可交付**——拦下它的是代码缺陷，不是二进制问题：

- **二进制核查全过**：deb 63,054 B、dylib 210,984 B、plist 76 B，SHA-256 与结果文件逐项一致；dylib 为 Mach-O 64-bit arm64；tag `074R9-20261207` 在 dylib 内 1 处；全仓 `074R8` 为 0；`reloadData` 为 0；deb 内 dylib SHA 与单体 dylib 一致。构建管线没问题，**不要动构建方式**。
- **代码核查抓出 2 个致命 + 3 个中危 + 2 个低危**（见下）。两个致命都是“开关关了恢复不了”——REV7 就是因为这一类问题被拦下的。REV10 的头等任务是修掉这两个致命缺陷，不是再加新功能。

### 两个致命缺陷（本轮必须修掉，修法写死在 §1.1/§1.2，不许自行发挥）

**F1 — 数据层双钩，两个开关被架空（`Tweak.xm`）。** 同 5 个方法装了两套钩子，违反铁律“同一方法只装一套钩子”：Logos `%hook`（`Tweak.xm:315–352` Hook 4、`437–460` Hook 7，fkj 原样，带 `BHSwitchEnabled` 检查）+ 新运行时 `method_setImplementation`（`Tweak.xm:916–1021`，`bh_*`，无开关检查）。安装顺序决定了外层是新钩子：`%hook` 在加载时装，`BHDataLayerInstall` 在 +1.2 秒才跑，`orig_*` 抓到的是 Logos 跳板，调用链是 `bh_*` → Logos 替换 → 原实现。`bh_insertBigMap`（`:923`）、`bh_setAdmsArray`（`:929`）、`bh_setOriginUserAdsArray`（`:935`）无条件把广告参数传 nil，`bh_constructWithModel`（`:942`）、`bh_insertNewUerList`（`:971`）无条件过滤 `listDataSources`——开关关了原实现收到的还是 nil / 照样被过滤，广告回不来。更根本：Logos 层本来就已经按 fkj 忠实实现了 Hook 4/7（含开关），运行时这层是纯重复。**修法：删掉运行时接线（§1.1 写死），不许“补开关检查留两套”。**

**F2 — `BHChatKickHeaderRelayout` 无开关、无内容判空，架空了修好的高度方法（`BHRemoveDelegatePatch.m:261–288`）。** 该函数找到 `tableHeaderView` 是 `BDSessionCallLiveHeader` 的表就直接把 header 帧高置 0 并重设，不查 `BHSwitchEnabled`，也不查 `BHChatHeaderContentEmpty()`。调用点在开关门控之外：`BHRemoveSweep.m:259`（`inspectSubtree:`）和 `:311`（`walk:`），只要见到 `BDSessionCallLiveCardView` 就调。高度方法本身是对的（`bh_chatHeaderHeight` / `WithTip`，三分支齐全，开关关→orig），但 kick 绕过了它们：开关关了，卡片会被 `walk:` 恢复可见，header 帧高却保持 0，且宿主每次重建 header 后下次 sweep 又会被 kick 归零。直接违反验收 §4.6“只关 `no_dating_banner` 重进页面聊天 header 高度恢复”。**修法：两个调用点都加双条件门（§1.2 写死，方案已选定，不许换方案）。**

### 三个中危缺陷（本轮必须修掉，修法写死在 §1.3/§1.4/§1.5）

**M1 — §1.5 我的页 header 收缩在真实层级上几乎一定是空操作（`BHRemoveSweep.m:115–130`）。** `BHSweepFixMineHeader` 只取 `BDMineHeaderView3` 直接子视图里可见的最大底边。但 5 张 VIP 卡不是直接子视图——它们全在 `BDMineNewHeaderView3`（@15,252，hidden=0，dump 234052 L195）里面，那个容器本身就是可见的直接子视图，底边约 324pt，`contentH` 算出来就是 324，1pt 容差直接 return，什么都不改。函数既不缩容器本身，也不往深处看。结合结果文件 §5.7 自己承认的（服务 cell 槽位没塌），我的页 ~550pt 空白基本还在。**修法：按 F 轴反汇编的 M-2 杠杆先探后实现（§1.3 写死）。禁止把“按最深可见内容算高”写成唯一修法。**

**M2 — §1.5 后半段没做：8 个服务 cell 藏后 layout 未重算。** 任务书要求“行高 0 或数据源剔除”，结果文件 §5.7 如实承认只缩了 header、槽位（y 405.3/505.3/594.3）留给宿主。§1.5 只做了一半，诚实但未达标。**修法：按 F 轴反汇编的 M-3 杠杆先探 VC2/VC3 再实现（§1.4 写死）。绝对禁止写“目标项返回 CGSizeZero”。**

**M3 — §1.8 探测探不到东西（`BHRemoveSweep.m:198–226`）。** 探测只在安装后 8 秒跑一次（`dispatch_after` 8.0s），那时 Arue 几乎肯定还在身边页，聊天窗口的键盘根本不存在，探不到就永远没日志。即使跑到了，它只记 super/super2/hidden/size，从不读 PAG 资源名与渲染内容——任务书 §1.8 验收要的“资源名 + 渲染内容 + 判定依据”这个探头永远给不出来。结果文件里“不是爱心”的结论靠的是 dump+视频（成立），不是这个探头。**修法：触发改进入聊天窗口/键盘出现时，读 PAG 资源名 + 渲染内容（§1.5 写死）。**

### 两个低危问题（写进 §5 交付要求，不许再犯）

**L1 — 结果文件多处行号与实际不符**（代码本身没错，但 §5 要求代码位置准确，REV6/REV7 的教训就是错行号会掩盖假修）：`BHStoreOrig` 称 `BHProbeChatHeader` L268，实际 `BHRemoveDelegatePatch.m:326`；`BHRemoveSweepIsMineContainer` 称 L155，实际 `BHRemoveSweep.m:340`；`walk:` 里 `BHSweepFixNearbyHeader` 调用称 L256，实际 `:309`；心形同步日志称 L235，实际 `:257`；§1.8 探头称 L190，实际 `:198`（`dispatch_after`）/`:220`（日志行）；`inspectSubtree:` 里 kick 调用称 L208，实际 `:259`。对的也有：`isEmptyPlainCellAtIndexPath` `BHRemove.m:313` ✓、`bh_table_heightRow` `:99` ✓、`BHSweepFixMineHeader` `:115` ✓、`walk:` 我的页调用 `:310` ✓。**REV10 结果文件每条代码位置必须写文件 + 真实行号，父侧逐项 grep 核对（见 §5）。**

**L2 — 结果文件 §1.9 称“`is_filter_ads` 不再探测”，与代码不符。** `BHRemoveSweep.m:184–197` 仍有 REV8 留下的只读探测，安装时一定会记 `probe is_filter_ads: absent`。行为本身无害且诚实（只读），但 §1.9 这句话是错的，且与 §2“只读探测保留”自相矛盾。**REV10 结果文件不许写与代码矛盾的句子；只读探测保留，如实写“保留，只读”（见 §5）。**

### 一个数字纠正（M1 验收目标，读完再动手）

父侧简报里给 M1 的验收写的是“我的页 header 实测高度 < 100pt”。这个数字是**错的**，任务书里不许再写——起草时已按 dump 234052 重新量过：

- 5 张 VIP 卡全在 `BDMineNewHeaderView3`（@15,252）内，该容器底边约 324pt；
- 卡片之上最深的可见内容是 stats 行 `UIStackView @15,192`（两行 label，底边约 247pt），再往上是头像按钮 @14,109、名字行 @99,109、UIControl @379,135——这些都是正常内容，不是广告；
- 所以正确收缩目标是**约 247–252pt（dump 实测最深可见底边，±5pt）**，也就是把 72pt 的卡片区收回来。压到 100pt 以下会把头像/名字/统计区一起压掉，那是正常内容，不是修法。

§1.3 的验收按这个纠正后的数字写。以后任务书里的任何数字都必须能从 dump/日志里量出来，不许拍脑袋。

### §0.1 证据锚点（四类来源，等级 A–E）

证据等级标尺（沿用对照报告）：**A** = fkj 真实实现代码；**B** = 原版运行日志证实的行为；**C** = Enhancer 已反汇编行为；**D** = 注册表登记位点；**E** = 设计文档/合同表/模式推测。

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B，2026-12-08 00:21） | §1.1/§1.2/§1.3（白块三页）、§2（闪现）、§3（爱心）、§4（§1.9 与 fkj 逐项一致）、§5 M-1~M-6、§7.4 REV10 清单 8 条 | A–E | §1.1/§1.2/§1.3/§1.6–§1.10 的杠杆来源；REV9 没走偏的定性 |
| 2 | 深挖第一轮 `rev9-deep-dive.md`（63,785 B，2026-12-08 00:49） | §1 A 轴（六杠杆行为分析）、§2 B 轴（日志深挖）、§3 C 轴（fkj 完整度映射）、§4 D 轴（6 个宿主同步方法）、§5 E 轴（GitHub）、§6 REV10 候选清单 12 条 | A–E | §1.6–§1.12 探测项的证据依据；M-1 谓词未证实、落单跳过独立路径的原始发现 |
| 3 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B，2026-12-08 01:20） | §1 F 轴（M-2~M-6 反汇编汇总）、§2 G 轴（落单跳过取证）、§3 H 轴（GitHub 再深挖）、§4 I 轴（第一轮数字复核）、§5（12 条修正）、§6（10 项检查清单） | B/C/D | **最高权威**：§1 全部修法与探测的写法以 §5/§6 为准 |
| 4 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §0 总表、§2 通用模板、§3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3、§8 共享 helper 与状态 | C | §1.3（M-2 五方法）、§1.4（M-3 三件套）、§1.7（M-4）、§1.8（M-5）、§1.9（M-6）的逐条行为依据（地址 + orig 槽位 + 开关 key） |
| 5 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / Infinitok / WechatNoAds / ThreadsPulse / EricMo BluedHook / lack21115 blued-7.7.4-src / HotWordland bluedhook | 模式级（A：已读源码；E：Blued 侧落点待探） | §1.12 P-K 落地探路；§0.1 下表 |

GitHub 采用的模式与落点（只学思路，许可证允许参考的才记方法库；无 LICENSE 的只学思路、不抄代码）：

| 模式 | 来源 | 方法库 | Blued 落点 |
|---|---|---|---|
| 数据源层过滤，不建行 | SoCuul/SCInsta（889 stars，GPL-3.0），`objectsForListAdapter:` 返回前过滤 | M-007 | 身边页已齐（fkj Hook 4/7）；聊天/我的页无对应取列表方法，改走 M-1（聊天）与高度杠杆（我的） |
| 模型 init 返回 nil，单点拦截 | shajon-dev/Facebook-Plus（89 stars，GPL-3.0）+ SideloadLabs/Infinitok-public（31 stars，GPL-3.0） | M-008 | Blued 侧目前无落点：先做 §1.11 KVC 试探拿到模型类名后才有；不许凭空猜基类名 |
| 兜底：广告标志 getter 返回 NO + 高度方法返回 0 | pwnless/WechatNoAds（MIT，19 stars） | M-009 | 数据源方法找不到时的兜底；优先还是 M-007/M-008 |
| 三阶段纵深拦截（请求/回包/插入） | mumuisdog/ThreadsPulse（251 stars，v1.34.0，**无 LICENSE，只学思路不抄代码**，未记方法库） | M-010 | 只作验收框架：身边三段齐、聊天只有第 3 段候选、我的三段全缺 |
| 展示入口 BOOL 参数翻转为 NO | EricMo/BluedHook（Apache-2.0，35 stars）`AdsModule.kt removeWelcomeAds()` | M-011 | iOS 候选 `showSplashAd:...isColdLaunch:finished:` 参数语义待探；无参入口（如 `showNsnofyView`）不适用 |
| Android 反编译源码反推 iOS 模型字段名 | lack21115/blued-7.7.4-src（无 LICENSE，只取字段名对照，不抄代码）+ EricMo 交叉印证 | M-012 | §1.11 KVC 试探：`is_ads/adms_type/adms_mark/aid/uid/can_close` |

Blued 专属清单（深挖第二轮 §3.1，完整）：公开 GitHub 上 Blued 专属插件只有 5 仓 + 1 份 Android 反编译源码 + GKD 规则；其中 iOS 的只有 2 个（HotWordland 与老师 fkj 本人），且**没有一个做 iOS 去广告**。`BDNearbyDataAdapter`、`BDNearbyInsertFloor` 全网只在 fkj 出现；`BDSessionViewController setAllSessions:`、`BDMineHeaderView3` 代码搜索 0 命中——REV10 的 M-1/M-2 在公开渠道无任何旁证，只能靠真机探。

### §0.2 旧草稿 3 处过期项对账（已按第二轮修正）

| # | 旧草稿写法 | 第二轮纠正（出处） | 本任务书写法 |
|---|---|---|---|
| 1 | 落单跳过插入 3 条（`hooo:7075`、`hooo.1:10969`、`hooo.1:11835`） | **4 条**，第一轮漏了 `hooo:7916`（同区间第二条跳过；第一轮“与前一个 setAllSessions 相隔 12 行以上”的判据武断，应改为区间计数法）。第二轮 §2 / §4.1 任务 5 / §5 第 12 条 | §1.6：以 4 条为准，新增必探项 `p_insertRecommendUserModelsIfNeeded`（复数）与 `p_insertRecommendUserModelIfNeeded`（单数），只装入口日志透传 orig，看转场后 0.6–1.0 秒内哪个入口出现且不伴随 `setAllSessions:`，入口日志带 backtrace |
| 2 | M1 修法“按最深可见内容算高”当唯一修法 | **不许再写**（第二轮 §5 第 4 条）。原版正解是 `vipCardHeight`（类+实例）开关开返 0.0 + `updateVipCardHidden:` 参数或开关强制隐藏 | §1.3：先探 7.50.3 存在性 + orig 返回值基线 + hidden 变化（只记日志），存在再按 F 轴行为写过滤；验收数字约 247–252pt 不变，变的是实现机制 |
| 3 | M2 修法“先查明现有 `sizeForItem` 路径为什么没生效，再按原因选一条” | **方向已改**（第二轮 §5 第 5 条 + §4.3 U-5/U-18）。原版 M-3 **不是** `sizeForItemAtIndexPath:` 返回 `CGSizeZero`（section 0 时是高度减缓存值）；真正收槽位的是 `numberOfItemsInSection:` 按类返 0（11 类名→6 开关 key）+ `cellForItemAtIndexPath:` 按类藏 cell + 异步 `reloadData` + VC2 约束手术 | §1.4：先探 VC2 与 VC3 哪个在 7.50.3 活着（VC3 活着已证实、VC2 是否在用未证实），记各 indexPath 的 CGSize；**任务书不许写“目标项返回 CGSizeZero”**；验收以 dump 占位消失为准，不以 CGSizeZero 为准 |

其余第二轮已纠正的数字，§1 写到时一律以第二轮为准（见 §0.5 数字总表）。旧草稿标题“7 项只读探测”也是过期的：重数后本任务书是 **11 组只读探测**（P-A~P-K，见 §1.6–§1.12 + §1.3/§1.4 内的 P-B/P-C），不沿用 7 这个数。

注（诚实纠正）：第二轮报告 §0 称“M-2~M-6 全部 15 个 replacement”，与其 F 轴总表实际列出的目标数不符——F 轴总表是 M-2 五条、M-3 六条（VC2/VC3 各三件套）、M-4 两条、M-5 五条、M-6 两条，**合计 20 个 replacement 目标**（F 轴批量分析命令也是 20 个目标）。本任务书以 F 轴总表的 20 条为准，逐条列出地址与 orig 槽位，不沿用“15 个”这个数。

### §0.3 本任务书与第二轮 §6 十项检查清单的对应

| 清单项 | 落在本任务书哪一节 |
|---|---|
| ① 原工程资料已查：三份报告相关章节 + 证据等级（A–E）写进 §0 | §0.1 证据锚点表 + §0.2 对账表 + §0.5 数字总表 |
| ② GitHub 类似项目已查：§3 + 方法库 M-001~M-012；§0 写明采用的模式与落点（或“无可用模式”） | §0.1 GitHub 模式表 + §1.12 P-K |
| ③ 未来功能先查对照库：悄悄看/定位/视奸/液态玻璃全应用不属本轮，他不提不做 | §6（明确排除） |
| ④ 每个杠杆都有 7.50.3 存在性状态：已证实 / 未探 / 不存在三档写清；未探的先写探测、不写实现；不存在的写“不存在，不做” | §1.3–§1.12 每条的“探什么 / 存在则实现 / 不存在则”三段写法 |
| ⑤ 没有编造的类名/方法名/接口：每个名字都能指到证据出处（日志行号 / 反汇编地址 / fkj 行号 / GitHub 链接） | §1 各条均注出处；§1.10 明确“不许再编第三种”；§3 铁律 |
| ⑥ 开关门控与单钩子铁律：同一方法只装一套 hook；每个 replacement 首行记入口日志；运行时接线必须有 `BHSwitchEnabled` 检查；kick 类捷径必须带开关 + 内容判空 | §1.1（删双钩）、§1.2（kick 加门）、§3 铁律 |
| ⑦ 验收口径诚实：数据层写“5 条 exists + `is_filter_ads` 1 条 absent”；“未验证”写“未验证”；结果文件行号与实际代码逐项核对 | §4.5、§4.6、§5（L1/L2） |
| ⑧ 二进制核查通过才交付：尺寸 + SHA-256 + arm64 + tag + `074R9` 为 0 + `reloadData` 除 §1.4 例外一处外为 0 + deb 内 dylib 一致 | §4.7、§5 |
| ⑨ 数字引用以第二轮为准：落单跳过 4 条、FanPai 220 条、首条过滤 hooo:6549 / hooo.1:10376 | §0.5 数字总表；§1 各条引用处 |
| ⑩ 对照库功能不催：悄悄看/定位/视奸/液态玻璃全应用是备用的，他不提不催 | §6（明确排除） |

### REV8 三条根因（一句话各一条，REV10 仍在解同一组问题）

1. **白块：藏住了，高度/位置没收回来**——身边嵌套表仍 y=109、聊天 header 高度仍原值、我的 header 324pt 没缩（详见 `rev8-test-analysis.md` §0.1）。
2. **卡片闪现：宿主重建，sweep 事后藏**——两张 `BDSessionCallLiveCardView` 在 dump 里 hidden=0 → 1 → 0 翻转。
3. **聊天爱心没清干净：藏晚了**——进窗首帧右上粉色爱心还亮约 1 秒（`BDPagView @378,100`）。

### §0.4 附带事实（修法时别踩）

- **身边有 6 处 `BDPagView`，都不是爱心。** 234124 里除聊天窗口外另有 6 处，全在身边页已藏广告 cell 内部的装饰动画（`BDNearbyGuideButton` 内 1 处、速配入口 cell 内 2 处、SceneMatching 三个 item 内 3 处）。绝不能用“藏掉所有 BDPagView”修爱心。REV8 的位置 + 父链谓词方向是对的，问题在时机与覆盖，不在范围。
- **聊天窗口录屏白屏 9 秒（t=59.4–67）不是 REV8 缺陷。** 根因是宿主自己的防截屏：`BDSecurityView` 包着整个聊天内容（234110 L12–13）。白屏是宿主行为，REV8 之前就有，与本次修改无关；Arue 真机上看聊天窗口是正常的，只有录屏拍不到。**这 9 秒白屏不进 REV10；以后聊天窗口的证据只能看 dump，不能看录屏。**
- **深圳冷启动仍闪现约 2 秒**（录屏 t=2–4，「交友 深圳」），晚于日志去除时间——安装时 sweep 与首帧渲染的竞态。REV9 §1.1 已顺带收紧（首帧前藏），本轮不单独立项，验收时复查。
- **`BDSuperCallBannerView4` 在全部 dump 与视频里一次都没出现，仍未验证。** 同城活动 / 同城动态仍无 dump，类名未知。
- **我的页另有两张 VIP 卡不在 REV8 目标清单内却也是 hidden=1**：`BDMineVipPendingPayCardView`（待支付卡）、`BDMineVipCarouselCardView`（轮播卡）。REV9 §1.5 已核实：`BDMineVipCarouselCardView` 在 `BHGroupForClass` 里（`no_carousel`），是 sweep 藏的，属预期；`BDMineVipPendingPayCardView` 不在任何目标表里，是**宿主默认隐藏**（待支付卡无待支付时宿主自己藏）。结论：无需排除。
- **第三处 `BDPagView @382,2.5`**（`HPGrowingTextView` 输入框内）两份 dump 都是 hidden=0，但视频输入框右端 0 个粉色像素——它不是爱心证据，渲染内容不明，REV10 须查清（见 §1.5）。
- **日志 `removed BDPagView`（23:40:34）与 `removed UIButton`（23:40:33）均在进聊天窗口（23:41:08）之前**，命中是其他实例，不能作为聊天窗口爱心已藏的证据；聊天窗口实例的隐藏以 dump 234110/234115（hidden=1）为准。
- 我的页诊断判据问题（REV8 已知中危保留）REV9 §1.6 已修（按后代 cell/header 类前缀识别），本轮验收复查，不再单独立项。

### §0.5 数字总表（第二轮纠正后，一律以此为准；不许再引第一轮已被纠正的数字）

| 数字 | 值（第二轮） | 第一轮错写 | 出处 |
|---|---|---|---|
| 推荐三类行合计 | **313 行**（移除 103 + setAllSessions 过滤 103 + 跳过插入 107） | 对照报告写 210 行（漏了移除行） | 深挖第二轮 §4.1 任务 1 |
| 落单跳过插入 | **4 条**：`hooo:7075`、`hooo:7916`、`hooo.1:10969`、`hooo.1:11835` | 第一轮写 3 条（漏了 hooo:7916） | 深挖第二轮 §2 / §4.1 任务 5 |
| [FanPai] result 58/59 合计 | **220 条（72.1%）** | 第一轮写 232 条（76.1%），多出 12 条无对应计数 | 深挖第二轮 §4.1 任务 2 |
| 过滤 / 保留 | 过滤恒 **1 项**、保留恒 **14844 项**，103 次零例外；sessionId 只有 `-1` | —（复核通过） | 深挖第二轮 §4.1 任务 5 |
| 首条过滤行号（以 setAllSessions 行计） | `hooo:6549` / `hooo.1:10376` | 第一轮写 6548 / 10375（那是移除行） | 深挖第二轮 §4.1 任务 5 |
| 照片墙悬浮球行号 | `hooo.1:10366` | 第一轮写 10371，相差 5 行 | 深挖第二轮 §4.1 任务 5 |
| [Purify] 总行 / 身边占比 | 4,497 行，身边 78.5%（3,529 行） | —（复核通过） | 深挖第二轮 §4.1 任务 3 |
| 转场→落单跳过 / 落单→入口定位 | 614–1025ms / 20–26ms，**4/4 强相关** | —（G 轴新证） | 深挖第二轮 §2.5 |
| 正常配对跳过时滞 | 比它的 setAllSessions 晚约 110–140ms | — | 深挖第二轮 §2.0 |
| frame 角标自查 | 5+7=12 条（总数 13 条不变） | 第一轮写 5+6 条 | 深挖第二轮 §4.1 任务 4 |
| height 分类 | AlbumSniff URL 391 条 + ProfileIntel 身高 8 条 + RiskNet URL 2 条 = 401 条 | 第一轮写“全部是 AlbumSniff URL” | 深挖第二轮 §4.1 任务 4 |

### 证据（全部已核实，动手前先对一遍）

- REV9 结果全文：`~/workspace/goals/bluedhush/hidden_files/rev9-result-snapshot.md`（TanTa `results/task-074-datasource-remove-ads-rev9.md`，11,798 B）。结果文件本身是诚实的——F1/F2/M1/M2/M3 的缺陷是代码核查从代码里抓出来的，不是结果文件撒谎；§5 未闭合项（`estimatedHeight` 未补、SuperCall、同城、服务 cell 槽位）如实写了。
- REV9 任务书：`~/workspace/goals/bluedhush/hidden_files/task-074-datasource-remove-ads-rev9-taskbook.md`（TanTa commit `ad11f4d8`）。本任务书沿用它的结构（§0/§1/§2/§3/§4/§5/§6）。
- 根因分析：`~/workspace/goals/bluedhush/hidden_files/rev8-test-analysis.md`（§0.1 三条根因、§6 验收口径；注意 §6.9 仍有错的“6 条全 exists”写法，正确口径是 §1.9 的 5 exists + 1 absent，absent 是正确结果）。
- 10 份 REV8 dump（TanTa commit `83f1ae5b`）与日志 `BHOverlay-00c6efb5.log`（REV8 段 1436–1804 行）。本任务书引用的 dump 行号全部出自这 10 份。
- fkj 原文：Ai-TuTu `projects/bluedhush/reference/starter-sources/` 内 fkj `Tweak.xm`（Hook 4 L296–313、Hook 5 L323–331、Hook 6 L347、Hook 7 L356–401）。§1.1 的删除以 fkj 原文为准绳：Logos 层就是 fkj 原文逐行移植 + 每组包一层 `BHSwitchEnabled` 门控。
- 钩子纪律：`~/workspace/custom-skills/bluedhush-hook-discipline/SKILL.md`（铁律来源，尤其规则 1 入口日志先行、规则 3 同一方法只装一套钩子、规则 5 写 replacement 前先核 `objc_meta.txt`、规则 6 装完验 IMP 链、规则 12 先验证假设再动手）。

## §1 修法与探测（必须逐条做，做完逐条自验；共 12 条：§1.1–§1.5 修缺陷，§1.6–§1.12 是 11 组只读探测 P-A~P-K，其中 P-B 在 §1.3 内、P-C 在 §1.4 内）

### 1.1 修 F1：删运行时数据层接线，每方法只留 Logos 一套

- 改哪里：`Tweak.xm` 末尾 `074R9 data-layer wiring` 段（约 L916–1021）。
- 做法：整个删掉——`BHDataLayerInstall` + 5 个 `bh_*` replacement（`bh_insertBigMap` `:923`、`bh_setAdmsArray` `:929`、`bh_setOriginUserAdsArray` `:935`、`bh_constructWithModel` `:942`、`bh_insertNewUerList` `:971`）+ 只被运行时接线用的 `orig_*` IMP 变量。Logos `%hook` 自有的 orig  trampoline 别动。
- 留下 Logos 版 Hook 4（`Tweak.xm:315–352`）与 Hook 7（`:437–460`），逐项核对仍有 `BHSwitchEnabled` 检查（Hook 4 门控 `no_nearby_ad`、Hook 7 门控 `no_nearby_list_ad`；Minis 以代码实测为准，结果文件写明每处门控的 key）。Logos 版与 fkj 原文逐项一致（对照报告 §4 表）：`insertBigMapAndOperationWithModel:` 传 nil（originalAd / adBanner）、`setAdmsArray:` / `setOriginUserAdsArray:` 空实现、两入口后过滤 `listDataSources`（删 `BDNearbyInsertFloor` 与 `is_ads != 0`）。
- 删完验收：grep 六个符号全仓 **0 处**：`bh_insertBigMap` / `bh_setAdmsArray` / `bh_setOriginUserAdsArray` / `bh_constructWithModel` / `bh_insertNewUerList` / `BHDataLayerInstall`。
- 禁止：补开关检查留两套（第二轮 §5 第 2 条明令删，不许“补开关留两套”）；只删调用不删函数（死代码留着等于没修）；动 Logos 版实现。
- 验收（回归，§4.6）：只关 `no_nearby_ad` 重进身边页，广告数组恢复（身边 dump 里广告 cell 重新出现）；只关 `no_nearby_list_ad` 重进身边列表，列表广告恢复。开关开时行为与 REV9 的 Logos 版一致（数据层 5 exists + `is_filter_ads` absent，见 §4.5）。

### 1.2 修 F2：kick 两个调用点加双条件门（方案已选定：加门，不删 kick）

- 改哪里：`BHRemoveSweep.m:259`（`inspectSubtree:`）和 `:311`（`walk:`）两处 `BHChatKickHeaderRelayout` 调用点。（注：REV9 结果文件把两处行号写反了，实际以此为准；见 L1。）
- 做法：两处调用点各加双条件门，两个条件都满足才调 kick：`BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()`。`BHChatHeaderContentEmpty()` 是 REV9 §1.3 已有的判据（遍历 header 全部后代，排除菜单 `*MenuView` / 提示 `BDTipViewContainer` / 目标卡 `BDSessionCallLiveCardView|ItemCell` / 容器类后，若没有其它可见内容才判“内容为空”）——不许另造判据。
- 为什么选加门不删 kick：REV9 §1.3“藏卡后主动重算 header 高”依赖 kick 这一重排触发；删 kick 则藏卡后 header 高度不再主动重算，§1.3 验收（首行回约 110pt）会丢。加门后：开关关 → 不调 kick；开关开 + 内容未清 → 不调 kick；开关开 + 内容全清 → 调 kick。三分支与 `bh_chatHeaderHeight` / `WithTip` 的三分支口径一致。
- 禁止：只加一处、漏一处；只查开关不查内容（开关开但内容还在时 header 也会被压 0）；把门写进函数内部却不改调用点（调用点是两处，函数内加门不等价于两处都受门控——除非结果文件逐项证明两处调用都经过该门）。
- 验收（回归，§4.6）：只关 `no_dating_banner` 重进页面（不重启 App），聊天 header 高度恢复；开关开且内容全清时高度归零；开关开且内容未清时高度不归零。

### 1.3 修 M1：我的页 header（M-2：先探后实现）

- 现状：`BHSweepFixMineHeader`（`BHRemoveSweep.m:115–130`）是空操作——5 张 VIP 卡全在 `BDMineNewHeaderView3`（@15,252，hidden=0，dump 234052 L195）里面，那个容器本身就是可见的直接子视图，底边约 324pt，算出的高还是 324pt，1pt 容差直接 return。
- **探测 P-B（只记日志，不改行为）**：`BDMineHeaderView3` 的 5 个方法在 7.50.3 是否存在 + orig 返回值基线 + hidden 状态变化。原版行为（F 轴反汇编，C 级；地址与 orig 槽位以 F 轴原文为准）：

| 方法 | Enhancer replacement / orig 槽位 | 原版行为（开关开） | 探什么 |
|---|---|---|---|
| `vipCardHeight`（类方法） | `0x8763c` / `0x173fd0` | 返回 `0.0`（`movi v0.2d, #0`）；关 → 尾调 orig | 每次调用记返回值 |
| `vipCardHeight`（实例方法） | `0x87698` / `0x173fd8` | 同上 | 每次调用记返回值 |
| `updateVipCardHidden:` | `0x876f4` / `0x173fe0` | 无分支，恒调 orig，但参数改写为 `arg \| 开关`——开关开强制 hidden=YES，关则原参数透传 | 记传入 BOOL 与调用后卡片 hidden 变化 |
| `updateVipCard` | `0x8774c` / `0x173fe8` | 先调 orig，开关开 → `[self vipHeaderView] setHidden:YES` | 记调用后 vipHeaderView hidden 变化 |
| `layoutSubviews` | `0x877d0` / `0x173ff0` | 先调 orig，开关开 **且** `vipHeaderView.isHidden == NO` 时才置 YES | 记调用后 vipHeaderView hidden 变化 |

- 门控 key（原版）：`HeIsRemoveMineVipEntryEnabled`（helper `0xc42d0`）。我方侧一律用 `BHSwitchEnabled`，key 按 REV9 sweep 藏同类卡时用的开关（Minis grep `BHGroupForClass` 核定，结果文件写明每方法用的 key）；**不许把 5.19.4 的 HeIs\* key 名直接当 7.50.3 的写**（第二轮 §4.3 U-9）。
- **存在则实现（按 F 轴行为，原样移植）**：`vipCardHeight`（类+实例）开关开返 0.0、关调 orig；`updateVipCardHidden:` 恒调 orig、参数改写为 `arg | 开关`；`updateVipCard` 先调 orig、开关开藏 vipHeaderView；`layoutSubviews` 先调 orig、开关开且 vipHeaderView 未隐藏才置 YES。每个 replacement 首行记入口日志；同一方法只一套 hook。
- **不存在则**：写“不存在，不做”，我的页维持 REV9 §1.5 现状（藏卡 + sweep 收缩），缺口进 §6。
- 禁止：把“按最深可见内容算高”写成唯一修法（第二轮 §5 第 4 条明令）——原版正解是 vipCardHeight 返 0 + updateVipCardHidden 强制隐藏。REV9 的 `BHSweepFixMineHeader` 保留不动（它对“容器本身就是最深可见子视图”的层级算不出收缩，但作为兜底校验仍可记日志；主修法是 M-2）。
- 验收：dump 里 header 高度约 **247–252pt**（dump 实测最深可见底边，±5pt）；视频我的页空白 ≤30pt；开关关重进我的页，VIP 卡与 header 高度恢复（324pt）。

### 1.4 修 M2/M3：服务 cell 槽位回收（M-3：先探 VC2/VC3，再按反汇编实现）

- 现状：8 个服务 cell 藏后 layout 槽位没塌（y 405.3/505.3/594.3，REV9 结果 §5.7 自认）。
- **探测 P-C（只记日志，不改行为）**：`BDMineViewController2` 与 `BDMineViewController3`（VC2/VC3）哪个在 7.50.3 活着——VC3 活着已证实（REV8 日志 23:40:48 `delegate patched: BDMineViewController3`），VC2 是否在用未证实。两类三件套都探存在性，存在则记各 indexPath 的 CGSize。原版行为（F 轴反汇编，C 级）：

| 方法 | VC2 replacement / 槽位 | VC3 replacement / 槽位 | 原版行为 |
|---|---|---|---|
| `sizeForItemAtIndexPath:` | `0x8788c` / `0x173ff8` | `0x8855c` / `0x174010` | **不是返 CGSizeZero**：先调 orig 取 CGSize；仅 section 0、开关开、且缓存 `0x174600 > 0` 时高度减缓存值，宽度不变；其余原样返回 |
| `numberOfItemsInSection:` | `0x8798c` / `0x174000` | `0x8865c` / `0x174018` | 查 section→类名表（由 cellForItem 登记），命中且该类对应的隐藏开关开 → 返回 `0` 不调 orig；否则调 orig |
| `cellForItemAtIndexPath:` | `0x87a54` / `0x174008`（706 条指令） | `0x88724` / `0x174020`（106 条指令，短版） | 先调 orig 取 cell → 登记 `dict[@(section)] = 类名` → 命中隐藏类则 `[cell setHidden:YES]` + 一次性异步 `reloadData` → 仅 VC2 有约束手术（见下） |

- **存在则实现（按 F 轴行为）**：
  1. `numberOfItemsInSection:`：按上表查表命中且开关开 → 返 0；否则调 orig。11 类名→6 开关 key 映射（原版 HeIs\* key；我方侧按 `BHSwitchEnabled` 核定，结果文件写明映射；不许把 5.19.4 key 名直接当 7.50.3 的写）：

  | 类名 | 原版隐藏开关 key |
  |---|---|
  | `BDMineServiceCollectionCell` / `BDMineServiceCollectionCell3` | `HeIsRemoveMineServiceCardEnabled` |
  | `BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` | `HeIsRemoveHealthServiceCardEnabled` |
  | `BDOtherServiceCollectionCell` | `HeIsRemoveOtherServiceCardEnabled` |
  | `BDLiveServiceCollectionCell` / `BDLiveServiceCollectionCell3` | `HeIsRemoveLiveServiceCardEnabled` |
  | `BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell` | `HeIsRemoveMineBannerEnabled` |
  | `BDMineWalletCollectionCell` / `BDMineWalletCollectionCell3` | `HeIsRemoveMineWalletEnabled` |

  2. `cellForItemAtIndexPath:`：先调 orig → 登记 section→类名 → 命中隐藏类则藏 cell + 一次性异步 `reloadData`（见 reloadData 例外条款）→ 仅 VC2 做约束手术：section 0 + VIP 开关开 + cell 是 `BDMineHeaderView2` + 未处理过（关联标志）+ 三视图（headerViewNew / bottomView / middleStackView）齐全 + header 未隐藏 + middleStackView 高度 ≥ 1.0 时，停用 `bottomViewTopToVipViewBottomConstraint`、启用 `bottomViewTopToMiddleStackViewBottomConstraint` 并 `setConstant:0.0`、藏 headerViewNew、重布局，省下的高度取整到 0.5pt 写缓存，再异步 `[[collectionView collectionViewLayout] invalidateLayout]`。VC3 是短版：无约束手术、不写缓存；section 0 处调一次开关 helper、结果丢弃，是死代码，**不抄**。
  3. `sizeForItemAtIndexPath:`：先调 orig；仅 section 0、开关开、缓存 > 0 时高度减缓存值，宽度不变；其余原样返回。注意 VC2/VC3 共用同一缓存地址，VC3 的 `sizeForItem` 读的缓存只能由 VC2 的 cell 路径写入——**若 7.50.3 只有 VC3 活着，缓存永不写入，扣减分支永不触发；此情况结果文件写明，验收只看 numberOfItems + 藏 cell 的效果**。
- **reloadData 例外条款（与 REV9 禁令的区别，必须写清）**：REV9 禁令是“禁 reloadData，全仓库 0 处”。本轮改为：**除 M-3 槽位回收这一处外，别处仍禁**。理由：F 轴反汇编证实原版 M-3 的 `cellForItem` 里确实用了一次性异步 `reloadData`（helper `0xc46f0`，关联标志 `0x174618`：已置则跳过、未置则置位后 `dispatch_async` 主队列调 `reloadData`、调完清标志，可重新武装）。与 073 栈溢出的区别：073 是滚动中同步 `performBatchUpdates` 反复调 layout；此处是主队列异步、一次性、有标志护栏、只在藏了隐藏类 cell 后触发。Minis 实现时必须原样保留这三个护栏（异步、一次性标志、只在命中隐藏类后），缺一即违规；除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。
- **绝对禁止：写“目标项返回 CGSizeZero”**（第二轮 §5 第 5 条；F 轴证实原版是高度减缓存值，不是返 CGSizeZero）。§1.4 的验收以 dump 占位消失为准，不以 CGSizeZero 为准。
- 验收：dump 里 8 个服务 cell 占位消失（不再出现，或 `numberOfItems` 返 0 后 section 内无 cell）；视频我的页服务区空白收掉；开关关重进我的页，服务 cell 恢复。

### 1.5 修 M3：第三处爱心探头改触发 + 读 PAG 资源名

- 现状：`BHRemoveSweep.m:198–226`，`dispatch_after` 8.0s 跑一次；只记 super/super2/hidden/size；不读 PAG 资源名。
- 改哪里：探测触发与读取内容（不改隐藏逻辑，除非查清后判定须藏）。
- 做法：触发改为**进入聊天窗口时**（`viewDidAppear` 或首个 `didAddSubview` 命中键盘时），读其 PAG 资源名与渲染内容（PAGView 的资源名/动画名、是否含粉色爱心帧）；判定后写进结果文件：是爱心相关则按同谓词（位置 + 父链）藏，若不是则排除出心形目标。
- 禁止：没查清就藏；没查清就在结果里写“已处理”；把它算进爱心验收。
- 验收：结果文件写明第三处 `BDPagView @382,2.5` 是什么（资源名 + 渲染内容 + 判定依据）；若须藏，dump 里 hidden=1。

### 1.6 探测 P-A：M-1 聊天卡数据层（`setAllSessions:` + 插入候选双方法）

- 探 `BDSessionViewController setAllSessions:` 存在性（类在 7.50.3 已证实存在：REV8 日志三次 `delegate patched: BDSessionViewController`；方法未探）。原版行为（B 级，日志证实）：每次调用过滤 1 项推荐卡、保留 14844 项；判定谓词未证实。
- 存在则**只采数据，不许写过滤**：replacement 里逐项记日志——入参数组长度、被滤项的 `sessionId` / 类名 / 推荐标记，连续采 10 次以上，确认谓词后再写过滤。**`sessionId==-1` 未证实因果，不许当已证实条件写进任务书或代码**（日志只并列出现 `sessionId=-1` 与“过滤 1 项”，两者是否因果未证实；也可能是类名+推荐标记，或数组首项）。
- **新增必探项：插入候选双方法都探**——`p_insertRecommendUserModelsIfNeeded`（复数；`hooks_final.json:5187`，`HushAntiRecall.m:717–723` 透传 + TODO）与 `p_insertRecommendUserModelIfNeeded`（单数；`hooks_final.json` 约 L5199–5206 登记）。只装入口日志 + 原样透传 orig + backtrace；复现进会话页转场（`BDSessionPageController`），看转场后 **0.6–1.0 秒**内哪个入口出现且不伴随 `setAllSessions:` 调用——命中即定名。若 7.50.3 已无此二方法，改从符号表/dump 找 7.50.3 的推荐插入入口，不要凭名字硬钩。
- 验收对照：每轮三行（移除→过滤→跳过）、过滤恒 1、保留恒 14844；4 条落单行（`hooo:7075`、`hooo:7916`、`hooo.1:10969`、`hooo.1:11835`）以**区间计数法**核对（不许再用“与前一个 setAllSessions 相隔 12 行以上”的武断判据）。
- 禁止：写 M-1 过滤器（谓词未定，见 §3）；拿 `is_ads` 当聊天推荐卡判据（见 §1.11）。

### 1.7 探测 P-D：M-4 身边 TopFixCall 门控

- 探 `BDNearbyTopFixView p_shouldDisplayCallModule`（Enhancer replacement `0x6a82c` / orig 槽位 `0x173228`）与 `p_shouldShowCallModule`（`0x6a888` / `0x173230`）存在性；记正常返回值；确认后试强制 NO，以 dump 模块行消失验收。
- 原版行为（F 轴反汇编，C 级）：两方法开关开返 NO（`mov w0, #0`），关尾调 orig。门控 key 是 `HeIsNoLiveRecommendEnabled`（去直播推荐，helper `0xadab0`），两条共用同一 helper。**注意 key 名与方法名字面不符，不要按 key 名反推方法分工**（宿主侧分工在 dylib 内无法区分）。
- 若类名/方法不存在：写“不存在，不做”，身边维持 REV9 §1.1/§1.2。

### 1.8 探测 P-E：M-5 聊天 header 第二组

- 探 5 个方法存在性 + 记返回值，并与 `BDSessionListHeader1` 组（`p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:`，REV8 已 patch）对照定生效入口；再试 `preferredHeight` 返 0。原版行为（F 轴反汇编，C 级；门控 key 均为 `HeIsNoCallHeaderEnabled`，helper `0xadbdc`）：

| 方法 | Enhancer replacement / orig 槽位 | 原版行为（开关开） |
|---|---|---|
| `preferredHeight`（类方法） | `0x6b27c` / `0x1732d0` | 返回 `0.0`；关 → 尾调 orig |
| `preferredHeightForCallSection:liveSection:items:`（类方法） | `0x6b2d8` / `0x1732d8` | 返回 `0.0` 不调 orig；关 → 调 orig 原样返回其值 |
| `p_contentHeight` | `0x6b540` / `0x1732f8` | 返回 `0.0`；关 → 尾调 orig |
| `p_baseHeaderHeight` | `0x6b4e4` / `0x1732f0` | 返回 `0.0`；关 → 尾调 orig |
| `p_sessionCallLiveHeaderIfNeeded`（`BDSessionViewController`） | `0x6b21c` / `0x1732c8` | 返回 `nil`（`mov x0, #0`）；关 → 调 orig 返回其结果 |

- **`p_sessionCallLiveHeaderIfNeeded` 返 nil 是最强的一口**（header 不创建/不返回）；探存在性时优先确认它。
- 若不存在：维持 `BDSessionListHeader1` 组为唯一杠杆。

### 1.9 探测 P-F：M-6 SuperCall 展示入口

- 探 V4 `BDSuperCallBannerView4 showNsnofyView`（Enhancer replacement `0x7810c` / orig 槽位 `0x173920`）与 V3 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView`（`0x780b4` / `0x173918`）两类+方法存在性。原版行为（F 轴反汇编，C 级）：开关开直接 `retab` 吞掉（void，不调 orig）；关尾调 orig。门控 key `HeIsNoSuperCallBannerEnabled`（helper `0xbb648`）。注意 V3 是 Swift 编改名，探存在性时 V4 与 V3 都要探。
- 不存在则靠 dump 找 7.50.3 实际 banner 类名，不许凭空钩 View4；banner 全程未出现则写“未验证”。

### 1.10 探测 P-G：§1.1 备选（`synchronizeTopHeaderWithHeight:` → `p_topHeight`）

- 先探 `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:`（Hush `HushNearby.m` L44，origImp `0x1399f4`），再探 `BDNearbyTopFixView p_topHeight`（Hush `HushNearby.m` L64，origImp `0x1392b4`）。顺序不许颠倒（D 轴优先级：执行器先于取值器）。
- 探存在性 + orig 返回值基线 + 调用后嵌套表 y 是否跟变，三步缺一不可。
- **等级仍 D，无原版行为可抄**（Enhancer 里 0 命中；只在 Hush 5.19.4 注册表里，replacement NULL）。
- 探不到就维持 REV9 §1.1 的 sweep 校验方案，**不许再编第三种方法**。

### 1.11 探测 P-H：KVC 字段试探（M-012）

- 对 7.50.3 列表项模型逐个 KVC 试探 `is_ads` / `adms_type` / `adms_mark` / `aid`（另记伴生字段 `uid` / `can_close`，有则记）。存在且 `is_ads==1` 的项即广告候选。
- 字段来源（A 级，Android 源码 + 交叉印证）：lack21115/blued-7.7.4-src `VisitorListAdapter.java`（模型 `BluedMyVisitorList` 带 `is_ads/adms_type/adms_mark/aid/uid/can_close` 六字段；`getItemViewType` L281–329 按 `is_ads==1` 再按 `adms_type` / `adms_mark` 分流到 6 种广告 ViewHolder；`a(List,int)` L144–223 是列表数据入口）+ EricMo/BluedHook `AdsModule.kt removeVisitor()` L275–305（`getIntField(item,"is_ads")==1` 即删，Android 侧 M-007 的独立实证）。两处互相印证 `is_ads` 是真实跨平台字段。
- 来访页判据候选从一个（`uid==0`）变成两个（`uid==0` 或 `is_ads==1`），以真机采样定。
- **聊天推荐卡不要拿 `is_ads` 当判据**（Android 侧唯一命中 `bluedIngSelfFeed.is_ads = 0` 与会话推荐卡无关；聊天推荐卡的判定谓词仍只有原版日志的 `sessionId=-1` 一条线索，见 §1.6）。
- 版本差风险：Android 源码是 7.7.4（2022），iOS 目标是 7.50.3（2026），字段名可能已改——KVC 试探失败只代表该版本没有；且 Android 类名与 iOS 类名完全不同，**只对照字段名，不对照类名**。

### 1.12 探测 P-I/J/K：soulmate 备选 + 其余 10 组 fkj 存在性 + M-007/M-008 落地探路

- **P-I soulmate 状态层（只探不实现）**：探 `GJIMSessionService setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:`、`UserBasic soulmate_enable` / `soulmate_stage1` / `soulmate_stage2`、`BDPrivateChatSetingController heartSwitchClick:` / `viewDidAppear:`、`BDChatHeartSoulmateCell layoutSubviews` 在 7.50.3 存在性。**REV9 §1.7 心形同步藏失败后才启用**，本轮不写实现。开关 key `HeIsNoHeartProgressEnabled` 只证实存在于字符串表，key 到 hook 的映射 UNKNOWN，不许绑到任一方法上。
- **P-J 其余 10 组 fkj 方法 7.50.3 存在性只读探测**：除 Hook 4/7 外其余 10 组 fkj 方法（Hook 1/2/3/5/6/8/9/10/11/12）在 7.50.3 的存在性，每组方法存在与否记日志，不改行为（Hook 4/7 的 5 个方法已有探测日志，不重复）。
- **P-K M-007/M-008 落地探路**：找 Blued 的取列表方法（对应 SCInsta `objectsForListAdapter:`）或广告单元模型基类构造方法（对应 Facebook-Plus `initWithFBPandoTree:`）；找不到则退到 M-009 兜底（广告标志 getter 返回 NO + 高度方法返回 0）。**M-010 三阶段模型只作验收框架，不许硬套**：身边三段齐（Hook 4 + Hook 7）、聊天只有第 3 段候选（M-1，未探）、我的三段全缺——我的页按 M-2/M-3 高度路线走，聊天页不要只赌 `setAllSessions:` 这一口（4 条落单行就是第二口）。

## §2 保留 REV9 已做对的部分

REV9 的真修全部保留（只改 §1.1/§1.2/§1.3/§1.4/§1.5 写明的部分，其余不动）：

- Logos 版 Hook 4/7（带开关）——本轮 F1 修法的保留侧；删的是运行时那套，不是 Logos 这套。
- `BHStoreOrig(defCls, sel, cur)` 在 `BHProbeChatHeader`（开关关 → orig、开关开 + 内容未清 → orig、开关开 + 内容全清 → 0.0，三条分支）。
- `p_updateHeaderHeight` 探测已恢复；REV6 nil-cell 修法未被 revert；遍历无条件重藏；两处心形谓词（位置 + 父链双限定）；`is_filter_ads` 只读探测保留（写“保留，只读”）；安装即扫；tag `074R9` → 本轮改 `074R10`。
- REV9 §1.1 sweep 校验（嵌套表 y 每次 sweep 校验）、§1.2 空 cell 归零、§1.4 同步藏、§1.7 首帧藏（除 kick 加门外不动）；REV9 §1.3 高度方法三分支不动，只给 kick 加门。
- REV9 §1.9 的数据层验收口径：5 exists + `is_filter_ads` 1 absent（absent 是正确结果）。
- REV9 未闭合项除 §1 的 12 条外继续留着（`estimatedHeightForRowAtIndexPath:` 未补——本轮不许为赶进度硬上，只修 §1 的 12 条）。

## §3 铁律（继承 REV8/REV9 全部禁令，重申一遍，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV8 日志已证实存在的 5 个数据层方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画（见 §0.4），心形只认位置 + 父链谓词。
- **禁动 072 与面板代码**：watchdog、三击取证、悬浮球、面板、轨迹一律不动；本轮只改去广三页 + 心形 + 数据层 + 我的页诊断。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。
- **旧 tag 文案清零**：全仓库 grep `074R9` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R10 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；“等 GPT 过再推”只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`（与 REV9 禁令的区别，必须写清）**：REV9 是“禁 reloadData，全仓库 0 处”。本轮：**除 §1.4 M-3 槽位回收这一处按反汇编条件用（异步 + 一次性标志 + 只在命中隐藏类后）外，别处仍禁**。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外（见 §1.4、§4.7）。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.6 只采数据；任何过滤逻辑等谓词确认后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：F 轴证实原版是高度减缓存值（§1.4），任务书、代码注释、结果文件三处都不许出现“目标项返回 CGSizeZero”的写法。
- **不许编 §1.1 第三个方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。

## §4 验收（设备验收标准，全部可量化；验收不过即不可交付）

- 4.1 身边：三份身边 dump 里嵌套 `UITableView` frame y=0；视频列表顶端白带 ≤10pt；3 个空 cell 所在行高为 0 或不再出现；冷启动首帧导航栏只有“交友”，无“深圳”。
- 4.2 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现。
- 4.3 我的页：视频 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度约 247–252pt 且与可见内容匹配；8 个服务 cell 占位消失；进我的页 10 秒内日志出现 mine 诊断行，不再 `gave up after 30s`。
- 4.4 聊天窗口：视频进窗首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1；第三处 `BDPagView @382,2.5` 在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- 4.5 数据层：日志里 5 条数据层方法探测行全部为 exists（+ `is_filter_ads` 1 条 absent，见 §1.1）；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。**诚实口径：5 条 exists + 1 条 absent，absent 是正确结果，不许为凑“全 exists”改写日志或谎报。**
- 4.6 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹 / 三击正常；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。
- 4.7 build tag `074R10-20261208`；日志里 `[BHRemove] removed` 覆盖全部目标类；全仓库 grep `074R9` 为 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 §1.4 一处（列出位置并注明例外）。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV9。
- **§1 的 12 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写“未探”，不存在的写“不存在，不做”，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。
- **行号诚实（L1）**：结果文件每条代码位置必须写文件 + 真实行号，父侧逐项 grep 核对；不许写与代码矛盾的句子（L2）。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；§1.9 探存在性后若仍无触发条件，继续标注未验证，不许写“已修”或“已验证”。
2. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
3. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
4. **M-007/M-008 落地**：§1.12 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV11，M-009 兜底；不许凭空猜基类名。
5. **soulmate 状态层**：只在 REV9 §1.7 心形同步藏失败后启用，本轮只探不实现。
6. **M-1 过滤器**：谓词确认后的轮次再写，本轮只采数据。
7. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
8. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
