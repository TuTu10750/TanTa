# 深挖第二轮报告 rev9-deep-dive-2（2026-12-08 01:10 完成 F/G/H/I 四轴）

> 背景：REV9 已被拦下（不可交付，F1 双钩架空开关、F2 kick 无门控，见 `rev9-result-snapshot.md` 与父侧代码核查结论）。Arue 2026-12-08 00:57 立规：今晚不出编译成品，只深挖对照；REV10 任务书起草暂停，等本轮深挖做完再写。本报告是第一轮（`rev9-deep-dive.md`，2026-12-08 00:49）的续篇：F 轴把 M-2~M-6 从“仅登记”往上提了一级，G 轴把落单跳过插入的独立路径钉死到转场时序，H 轴把 GitHub 挖到 Blued 专属清单与 `is_ads` 跨平台实证，I 轴把第一轮的数字逐项复核——3 组通过，2 组有错。
>
> 证据等级标尺（沿用对照报告）：A = fkj 真实实现代码；B = 原版运行日志证实的行为；C = Enhancer 已反汇编行为；D = 注册表登记位点；E = 设计文档/候选推测。
>
> 本报告只做研究。REV10 任务书动笔前须按 Arue 2026-12-08 00:16 立规先完成对照并写进 §0——本报告 + 对照库 `future-features-comparison.md` 就是那第 ① 步的深化。

## §0 摘要：最重要的 3 个发现

1. **M-2~M-6 全部 15 个 replacement 已反汇编读出，行为全部证实，等级 D→C（不是 B）。** F 轴用 capstone 逐个读了 Enhancer 2.20.3 的 replacement，全部是“开关开才拦截、关则原样透传 orig”，没有一个只记日志。最值钱的细节在 M-3：`sizeForItemAtIndexPath:` 不是返回 `CGSizeZero`（而是 section 0 时高度减缓存值）；真正收槽位的是 `numberOfItemsInSection:` 按类返回 0（11 类名→6 开关 key 的映射已全解）+ `cellForItemAtIndexPath:` 按类藏 cell + 异步 `reloadData` + VC2 的约束手术（706 条指令）。M-5 五个高度/取头方法开关开全返 0.0/nil；M-2 `updateVipCardHidden:` 是“参数或开关”强制隐藏；M-6 V4+V3 的 `showNsnofyView` 开关开直接吞掉。`p_topHeight` / `synchronizeTopHeaderWithHeight:` 在 Enhancer 里 0 命中，仍是 D，无原版行为可抄。
2. **落单跳过插入是 4 条不是 3 条，独立路径被 4/4 的强相关钉死到转场时序。** G 轴重扫确认：4 次进入会话页转场（`BDSessionPageController`）↔ 4 条多余跳过 ↔ 4 次入口定位一一对应——转场开始后 614–1025ms 必出一条多余跳过，其后 20–26ms 必跟一条入口定位；正常配对跳过从不跟入口定位。第一轮漏了 hooo:7916（同轮第二条跳过），判据“与前一个 setAllSessions 相隔 12 行以上”是武断的，应改为区间计数法。方法名日志仍未点名，候选只剩 `p_insertRecommendUserModelsIfNeeded`（复数）与单数变体二选一——REV10 须把这两个与 `setAllSessions:` 同列为必探项。
3. **第一轮 5 组核心数字：3 组复核通过，2 组有错。** 通过：313 行三分法、[Purify] 4,497 行十模板分类（身边 78.5%）、过滤恒 1 项/保留恒 14844（103 次零例外）。算错：[FanPai] result 58/59 合计 232 条（76.1%）→ 实为 220 条（72.1%）；落单跳过 3 条 → 实际 4 条；另有 frame 角标自查 5+6→5+7、height“全部 AlbumSniff”→391+8+2、首条过滤行号等小错。结论方向（存在独立触发路径、三段过滤恒定）不受影响，但 REV10 引用数字时以本报告为准。

另：H 轴证实公开 GitHub 上 Blued 专属插件只有 5 仓 + 1 份 Android 反编译源码 + GKD 规则，iOS 去广告 0 个；`is_ads` 是真实跨平台字段（Android 7.7.4 源码 + EricMo 交叉印证），伴生字段 `adms_type` / `adms_mark` / `aid` / `uid` / `can_close` 已钉死，REV10 可做 KVC 字段试探。方法库新增 M-010（三阶段纵深拦截）、M-011（展示入口 BOOL 参数翻转）、M-012（Android 反编译源码反推 iOS 模型字段名）。

## §1 F 轴：Enhancer 反汇编——M-2~M-6 从 D 升到 C

完整原始反汇编报告：`rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B，15 个 replacement 逐条指令摘要 + 工具与命令记录）。本节是汇总，行号/地址以该文件为准。

### §1.0 等级纠正：D→C，不是 B

按对照报告的标尺，反汇编产生的是 **C 级 DIRECT 证据**，B 级是真机运行日志，本轮不产生。所以 M-2~M-6 是 **D→C**，不是任务书字面的“B”。行为证实的是“原版 Enhancer 2.20.3 时代这个 replacement 干什么”，不是“7.50.3 一定如此”；7.50.3 存在性仍需 REV10 先探。

### §1.1 地址含义（已用段表核对，不猜）

- dylib 在 `~/workspace/user/files/BluedEnhancer-2.20.3-arm64e.dylib`，SHA-256 `dad93955…5c83f6`，与材料 §0 基线一致。只读，未复制、未运行、未推仓库。
- `__TEXT` vmaddr = fileoff = 0，所以 **replacement 地址 = 虚拟地址 = 文件偏移**（如 `0x8763c`）；**orig_slot 地址全落在 `__DATA.__bss`**（`0x1730d0–0x174658`，文件内无内容），是 `_MSHookMessageEx` 运行时填写的指针变量。
- 每个 replacement 起始指令都是 `pacibsp`，前 4 字节是上一函数的收尾——地址就是函数起始，不是函数中间。
- 全部 15 个 orig 槽位都用原始反汇编的 `adrp x8, #0x173000` + `ldr xN, [x8, #off]` 逐条核对过，与 `enh-hooks.json` 的 `orig_slot` 一一对上。
- 工具：本机无 otool / llvm-objdump / radare2 / ghidra；GNU objdump 不支持 Mach-O/arm64e，未用。capstone 不在系统 Python 里，用 venv 隔离从 PyPI 装了官方包 capstone 5.0.7：`python3 -m venv /tmp/csvenv && /tmp/csvenv/bin/pip install capstone`。复用第一轮脚本（复制到 `/tmp/faxis/`，未改原目录、未覆盖原 `enh-funcs.json`），再加本次新写的原始反汇编复核脚本。
- 对照验证通过：同一流程复现了已知的三条 DIRECT 行为（`isNeedShowSplashAd`→NO、`vip_grade`→2、`isHavingThePrivilege:`→条件返回 1）。
- `analyze_funcs.py` 的 `icalls.value` 不可采信：它在读 `__bss` 槽位时读了文件内假象偏移，`braaz` 目标被解成垃圾值（如 `_deflate`）；本报告所有 orig 目标均以原始反汇编的 `adrp`+`ldr` 立即数核对。

### §1.2 通用模板：开关开才拦截、关则原样透传 orig

9 个 replacement 逐指令同构：保存 self/SEL → `bl <helper>` 读 `NSUserDefaults boolForKey:` → `tbz w0,#0` 关则尾调 orig（`braaz x2`），开则拦截返回。四个 helper 与 key（CFString 实测）：

| helper 地址 | 门控 key |
|---|---|
| `0xadab0` | `HeIsNoLiveRecommendEnabled` |
| `0xadbdc` | `HeIsNoCallHeaderEnabled` |
| `0xbb648` | `HeIsNoSuperCallBannerEnabled` |
| `0xc42d0` | `HeIsRemoveMineVipEntryEnabled` |

### §1.3 M-2 我的页（5 条，全 C）

| 方法 | replacement | orig_slot | 开关开时的行为 | 开关关 |
|---|---|---|---|---|
| `vipCardHeight` 类方法 | `0x8763c` | `0x173fd0` | 返回 `0.0`（`movi v0.2d, #0`） | 尾调 orig |
| `vipCardHeight` 实例方法 | `0x87698` | `0x173fd8` | 返回 `0.0` | 尾调 orig |
| `updateVipCardHidden:` | `0x876f4` | `0x173fe0` | 无分支，恒调 orig，但参数改写为 `orr w2, w19, w0`，即 `arg \| 开关`——开关开强制 hidden=YES，关则原参数透传 | 同左（参数即原参数） |
| `updateVipCard` | `0x8774c` | `0x173fe8` | 先调 orig，开关开 → `[self vipHeaderView] setHidden:YES`（stub `0xd3c60`/`0xcf580`） | 只调 orig |
| `layoutSubviews` | `0x877d0` | `0x173ff0` | 先调 orig，开关开 **且** `vipHeaderView.isHidden == NO` 时才置 YES | 只调 orig |

门控 key 均为 `HeIsRemoveMineVipEntryEnabled`（helper `0xc42d0`）。

### §1.4 M-4 身边（2 条，全 C）

| 方法 | replacement | orig_slot | 开关开 | 开关关 |
|---|---|---|---|---|
| `p_shouldDisplayCallModule` | `0x6a82c` | `0x173228` | 返回 `NO`（`mov w0, #0`） | 尾调 orig |
| `p_shouldShowCallModule` | `0x6a888` | `0x173230` | 返回 `NO` | 尾调 orig |

门控 key 是 `HeIsNoLiveRecommendEnabled`（去直播推荐），两条共用同一 helper，宿主侧分工在 dylib 内无法区分。

### §1.5 M-5 聊天 header（5 条，全 C）

| 方法 | replacement | orig_slot | 开关开 | 开关关 |
|---|---|---|---|---|
| `preferredHeight` | `0x6b27c` | `0x1732d0` | 返回 `0.0` | 尾调 orig |
| `p_contentHeight` | `0x6b540` | `0x1732f8` | 返回 `0.0` | 尾调 orig |
| `p_baseHeaderHeight` | `0x6b4e4` | `0x1732f0` | 返回 `0.0` | 尾调 orig |
| `preferredHeightForCallSection:liveSection:items:` | `0x6b2d8` | `0x1732d8` | 返回 `0.0` 不调 orig | 调 orig 原样返回其值（`mov v8.16b, v0.16b`） |
| `p_sessionCallLiveHeaderIfNeeded` | `0x6b21c` | `0x1732c8` | 返回 `nil`（`mov x0, #0`） | 调 orig 返回其结果 |

门控 key 均为 `HeIsNoCallHeaderEnabled`。

### §1.6 M-6 SuperCall（2 条，全 C）

| 方法 | replacement | orig_slot | 开关开 | 开关关 |
|---|---|---|---|---|
| V4 `showNsnofyView` | `0x7810c` | `0x173920` | 直接 `retab` 吞掉（void，不调 orig） | 尾调 orig |
| V3 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView` | `0x780b4` | `0x173918` | 直接 `retab` 吞掉 | 尾调 orig |

门控 key `HeIsNoSuperCallBannerEnabled`。注意 V3 是 Swift 编改名（`_TtC5Blued22…`），REV10 探存在性时 V4 与 V3 都要探。

### §1.7 M-3 服务 cell（6 条，全 C；VC2 与 VC3 三件套逐指令相同，仅 orig 槽位不同）

**`sizeForItemAtIndexPath:`（VC2 `0x8788c` / slot `0x173ff8`；VC3 `0x8855c` / slot `0x174010`）：不是返回 `CGSizeZero`。** 先调 orig 取 CGSize；仅 section 0、开关（`HeIsRemoveMineVipEntryEnabled`）开、且缓存 double `0x174600 > 0` 时，高度减缓存值（`fsub d0, d9, d0` + `fcsel`），宽度不变；其余情况原样返回。**REV10 任务书不许把 M-3 写成“目标项返回 CGSizeZero”——那是错的，原版做法是减缓存值。**

**`numberOfItemsInSection:`（VC2 `0x8798c` / slot `0x174000`；VC3 `0x8865c` / slot `0x174018`）：** 查 section→类名表（helper `0xc4334`），命中且该类对应的隐藏开关开 → 返回 `0` 不调 orig；否则调 orig。分发器 `0xc43e8` 的 11 类名→6 key 映射已全解：

| 类名 | 隐藏开关 key |
|---|---|
| `BDMineServiceCollectionCell` / `…/3`（疑似变体） | `HeIsRemoveMineServiceCardEnabled` |
| `BDHealthServiceCollectionCell` / `BDMenHealthCareCenterCollectionViewCell` | `HeIsRemoveHealthServiceCardEnabled` |
| `BDOtherServiceCollectionCell` | `HeIsRemoveOtherServiceCardEnabled` |
| `BDLiveServiceCollectionCell` / `…/3` | `HeIsRemoveLiveServiceCardEnabled` |
| `BDMineBannerCell` / `BDMineBannerTwoImageCollectionViewCell` | `HeIsRemoveMineBannerEnabled` |
| `BDMineWalletCollectionCell` / `…/3` | `HeIsRemoveMineWalletEnabled` |

**`cellForItemAtIndexPath:` VC2 `0x87a54`（706 条指令，slot `0x174008`）：** 先调 orig 取 cell → 登记 `dict[@(section)] = NSStringFromClass(cell)`（这就是 numberOfItems 查的表）→ 命中隐藏类则 `[cell setHidden:YES]` + 一次性异步 `reloadData`（helper `0xc46f0`，关联标志 `0x174618`，block `0xc4814` 调 `reloadData` 后清标志）→ section 0 + VIP 开关开 + cell 是 `BDMineHeaderView2` + 未处理过（关联标志 `0x174619`）+ 三视图齐全 + header 未隐藏 + middleStackView 高度 ≥ 1.0 时做约束手术：停用 `bottomViewTopToVipViewBottomConstraint`、启用 `bottomViewTopToMiddleStackViewBottomConstraint` 并 `setConstant:0.0`、藏 headerViewNew、重布局，省下的高度取整到 0.5pt 写进 `0x174600`（`0x88234: str d8, [x8, #0x600]`），再异步 `[[collectionView collectionViewLayout] invalidateLayout]`（block `0xc4814`），最后返回 orig 的 cell。

**VC3 `cellForItemAtIndexPath:` `0x88724`（106 条，slot `0x174020`）是短版：** orig + 登记 + 按类隐藏 + 异步 reload；section 0 处只调一次开关 helper、**结果丢弃（无 `tbz`/`cbz` 测试），是死代码**，不做约束手术、不写 `0x174600`。VC3 的 `sizeForItem` 读的缓存只能由 VC2 的 cell 路径写入——这说明原版设计里 VC2 是主路径，VC3 是跟随路径。

### §1.8 `p_topHeight` / `synchronizeTopHeaderWithHeight:`：仍 D

`enh-hooks.json` 与 `enh-objc.json` 中均为 0 命中——Enhancer 里根本没有这两个方法的 replacement，无代码可反汇编；它们只在 Hush 5.19.4 注册表里（replacement NULL）。REV10 只能先探 7.50.3 存在性，无原版行为可抄。第一轮深挖 §4 给它们的“可能”档与优先级（synchronize→p_topHeight）不变。

### §1.9 未读出 3 项（F 轴报告 §11）

1. 共享字典创建点 `0xc46b0` 的类指针槽 `0x170848` 静态解码为 bind ordinal `0x23`（`_objc_opt_class`，函数符号而非类符号），与期望的字典类不符——字典行为不受影响。
2. VC2 `cellForItem` 约束枚举的调试字典（`%p`/`%p_a`/`%p_c` key）的逐条存法未全核对。
3. 各开关默认值、`0x174600` 实际数值、orig 返回值基线只能由 REV10 在 7.50.3 上探。

## §2 G 轴：落单跳过插入取证——独立路径钉死到转场时序

### §2.0 全量复核：落单行是 4 条不是 3 条

重扫两文件（`grep -c` + 逐行算每条跳过与最近 setAllSessions 的行距）：

| 行种 | hooo | hooo.1 | 合计 |
|---|---|---|---|
| 移除推荐入口卡 | 61 | 42 | 103 |
| setAllSessions 过滤 | 61 | 42 | 103 |
| 跳过插入推荐会话 | 63 | 44 | 107 |

逐轮审计（每条 setAllSessions 之后、下条之前有几次跳过）：每文件恰好 2 个区间出现 2 次跳过，其余每轮恰好 1 次。多出的 4 条跳过：

| 多余跳过 | 性质 | 距上一条 setAllSessions | 距上一条配对跳过 |
|---|---|---|---|
| hooo:7075 | 落单（>12 行） | 14 行 / 422ms | 303ms |
| hooo:7916 | 同轮第 2 次跳过 | 8 行 / 188ms | 73ms |
| hooo.1:10969 | 落单（>12 行） | 16 行 / 519ms | 385ms |
| hooo.1:11835 | 落单（>12 行） | 17 行 / 563ms | 432ms |

对照：正常配对跳过只比它的 setAllSessions 晚约 110–140ms（如 hooo:7062 比 7061 晚 119ms、hooo.1:10954 比 10953 晚 134ms）。4 条多余跳过全部明显偏离这个时滞。**第一轮的“3 条落单”核实无误，没有漏掉的第 5 条；hooo:7916 是第 4 条多余行，按“>12 行”规则不算落单，但同样没有自己的 rm/sa 轮次。**

### §2.1 落单行一：hooo:7075（17:51:12.682）

上下文（±100 行，hooo:6975–7175）：上一轮正常三步：移除 17:51:12.249 → setAllSessions 17:51:12.260 → 配对跳过 17:51:12.379；然后角标三联、12.461 `[Chat][强推] 复位（推送已恢复）`、12.603 角标，12.682 出现本条，**前后 14 行内无 setAllSessions、无移除行**。紧邻后一条 12.707（hooo:7076，仅 25ms 后）就是 `[Vanished] 入口定位：标题=BDNewNavigationTitleViewLabel 右缘=62.3 底=83.7 → 锚点(140.3,57.7)`。更大场景：12.038–12.051 身边页 MakeFriends row=0–8 正在渲染；12.036/12.058 `ChatVC.receiveNewMessage type=358`；12.220 `SessionService.addMessages`；12.225 `ChatVC.updateMessages updateType=1`；13.902 `[Gallery] 照片墙悬浮球已注入聊天页`。

触发链（日志能给出的）：11.958（hooo:6977）`[Vanished] 转场开始即注入入口（BDSessionPageController）` → 724ms 后本条跳过 → 25ms 后 `[Vanished] 入口定位`。**触发方法名：日志未写。** 当时场景：一次进入会话页（BDSessionPageController）的转场进行中，消息正在同步（receiveNewMessage / addMessages / updateMessages），身边页同时在渲染。

### §2.2 落单行二：hooo.1:10969（17:43:10.948）

上下文（±100 行，hooo.1:10869–11069）：上一轮正常三步：移除 10.418 → setAllSessions 10.429 → 配对跳过 10.563；然后角标、10.713 FindTarget 第 427 轮、10.870 角标，10.948 出现本条，**前后 16 行内无 setAllSessions、无移除行**。紧邻后一条 10.974（hooo.1:10970，仅 26ms 后）就是 `[Vanished] 入口定位`（与 §2.1 同一文本）。场景：08.454 `[Chat][补拉]（来源=NSTimer）推送已静默 200 秒 → 主动同步一次` + `SessionService.p_fetchSyncMessages` + 08.662 `addMessages NSArray(0)`；10.334 转场开始；下一轮正常三步在 11.829/11.844/11.981 恢复。

触发链：10.334（hooo.1:10950）`转场开始即注入入口（BDSessionPageController）` → 614ms 后本条跳过 → 26ms 后 `入口定位`。**触发方法名：日志未写。** 当时场景：NSTimer 补拉同步后进入会话页的转场。

### §2.3 落单行三：hooo.1:11835（17:43:35.862）

上下文（±100 行，hooo.1:11735–11935）：上一轮正常三步：移除 35.287 → setAllSessions 35.299 → 配对跳过 35.430；然后角标、35.590 `[Purify][标签净化] 拦住推广红点提示的重新显示（开关开着）`、35.735 FindTarget 第 433 轮、35.794 角标，35.862 出现本条，**前后 17 行内无 setAllSessions、无移除行，且它是本文件的最后一条 setAllSessions 相关行（之后再无 setAllSessions）**。紧邻后一条 35.886（hooo.1:11836，仅 24ms 后）就是 `[Vanished] 入口定位`。场景：34.224 `[Purify] ◀◀ showCoverWithType:3 isColdLaunch=0`；34.454 `[Chat][补拉]（来源=NSTimer）推送已静默 15 秒 → 主动同步一次`；35.211 转场开始。

触发链：35.211（hooo.1:11816）`转场开始即注入入口（BDSessionPageController）` → 651ms 后本条跳过 → 24ms 后 `入口定位`。**触发方法名：日志未写。** 当时场景：补拉同步 + showCover 后进入会话页的转场；本条是 hooo.1 最后一个簇的收尾。

### §2.4 第 4 条多余行：hooo:7916（17:51:30.763，同轮双跳）

同轮：移除 30.566 → setAllSessions 30.575（hooo:7908）→ 配对跳过 30.690（hooo:7909）→ **本条 30.763，仅比配对跳过晚 73ms、比 setAllSessions 晚 188ms**。紧邻后一条 30.783（hooo:7917，仅 20ms 后）就是 `[Vanished] 入口定位`。前 1025ms（29.738，hooo:7852）是 `[Vanished] 转场开始即注入入口（BDSessionPageController）`。

### §2.5 决定性相关：4 次转场 ↔ 4 条多余跳过 ↔ 4 次入口定位

| 行种 | hooo | hooo.1 | 合计 |
|---|---|---|---|
| 转场开始即注入入口（BDSessionPageController） | 2（hooo:6977、7852） | 2（hooo.1:10950、11816） | 4 |
| 多余跳过（无自己 rm/sa 轮次） | 2（7075、7916） | 2（10969、11835） | 4 |
| 入口定位 | 2（hooo:7076、7917） | 2（hooo.1:10970、11836） | 4 |

- **每一次转场开始之后 614–1025ms，必出现一条多余跳过**（724 / 1025 / 614 / 651ms）。
- **每一条多余跳过之后 20–26ms，必出现一条入口定位**（25 / 20 / 26 / 24ms）。
- 反向也成立：全日志只有这 4 条入口定位，且每条之前 20–26ms 都是一条多余跳过；正常配对跳过之后从不跟入口定位。

这说明多余跳过不是随机延迟——它是转场序列里的一个固定步骤，发生在“转场开始注入入口”与“入口定位”之间。结合 REV8 分析 §3.2（宿主重建 + sweep 事后藏），最合理的解释是：进入会话页时宿主重建会话列表并再次触发推荐插入（不经过 setAllSessions 的整表赋值），原版的插入 hook 于是多拦一次；随后 Vanished 模块完成入口定位。但这只是时序推断，**日志本身没有写调用链，方法名仍未点名**。

### §2.6 爆发簇时序表（按 >2 秒间隔切分，复核与第一轮一致）

簇内间隔以 0.13–0.16 秒为主，但不完全稳定，存在 0.43–1.25 秒的子间隙；hooo.1 簇 3 整体稀疏（0.59–1.42 秒）。

hooo.1（17:42:58–17:43:35，42 次，6 簇 10/11/6/12/2/1）：簇间间隔 4.145 / 4.694 / 3.205 / 2.963 / 11.935 秒。簇首触发：簇 1 `ChatVC.updateMessages updateType=4`（18ms 前）+ `addMessages(0)`；簇 2 `updateMessages updateType=1`（21ms 前）；簇 3 转场开始（95ms 前），落单行 10969 在簇内；簇 4 PushPackage messageType=22 + PrivateChatReceive msgId=82；簇 5 `updateMessages updateType=7`（86ms 前）；簇 6 转场开始（88ms 前）+ 补拉同步 + showCoverWithType:3，落单行 11835 在簇尾。

hooo（17:51:02–17:51:43，61 次，6 簇 13/30/5/11/1/1）：簇间间隔 6.318 / 2.345 / 7.294 / 6.796 / 5.755 秒。簇首触发：簇 1 `updateMessages updateType=4`（19ms 前）+ `addMessages(0)`；簇 2 补拉同步 + `updateMessages updateType=1`（45ms 前），转场开始发生在簇内（11.958），落单行 7075 在簇内；簇 3 补拉同步 + `addMessages(0)` + 聊天页补扫；簇 4 `updateMessages updateType=1`（47ms 前），多余行 7916 在簇尾（转场开始 29.738 在簇内）；簇 5 PushPackage msgId=6 + `DBService.p_updateMessage`；簇 6 PushPackage msgId=7 + `receiveNewMessage` ×3。

**簇与事件的对应关系总结：** 簇首几乎总是紧跟一次消息同步——`ChatVC.updateMessages`（updateType=1/4/7，簇首前 18–86ms）、`SessionService.addMessages`、新消息 PushPackage（msgId=82/6/7），或一次进入会话页的转场（hooo.1 簇 3、簇 6 的簇首就是转场后 88–95ms）。簇内 0.15 秒节律只在密集段成立，子间隙 0.43–1.25 秒与消息到达的间歇对应，不是严格定时器。

### §2.7 总结论：方法名没找到——日志未点名，需另探

- **找到没有：没有。** 107 条“跳过插入推荐会话（语音交友卡片）”文本完全一致，不带类名、方法名、调用方。日志能证明的只有：存在一条不经过 setAllSessions 的独立触发路径，它每次在进入会话页（BDSessionPageController 转场）后 0.6–1.0 秒触发一次，且 4 次转场 4 次命中。
- **候选方法（注册表侧，仅作线索，不可当定论）：** `BDSessionViewController` 上有两个同名变体——`p_insertRecommendUserModelsIfNeeded`（复数；`hooks_final.json:5187`，`HushAntiRecall.m:717–723` 透传 + TODO、`L1271` 登记、`L1465–1466` 安装）与 `p_insertRecommendUserModelIfNeeded`（单数；`hooks_final.json` 约 L5199–5206 登记，Hush 未装 replacement）。注意 Hush 的复数版 replacement 只记 `[Call] BDSessionViewController_p_insertRecommendUserModelsIfNeeded`，与“跳过插入推荐会话”的日志文本不同——**“跳过插入”行不是 Hush 重建代码打的**，注册表只能证明这两个方法存在且被钩过，不能证明落单行就是其中某一个发的；单数/复数二选一，日志也无法区分。
- **下一步探什么（真机 7.50.3，只读探测，不改行为）：**
  1. 先探存在性：`BDSessionViewController` 的 `p_insertRecommendUserModelsIfNeeded` 与 `p_insertRecommendUserModelIfNeeded` 在 7.50.3 是否存在（`class_getInstanceMethod` / `respondsToSelector`，只记日志）。
  2. 两个方法都只装入口日志（透传原样调 orig），复现进会话页转场：看转场后 0.6–1.0 秒内哪个入口日志出现、且不伴随 `setAllSessions:` 调用——命中即定名。
  3. 入口日志带调用栈（backtrace），区分“setAllSessions 轮内调用”与“转场路径调用”的调用方；同时在 `setAllSessions:` 入口记日志，核对“每轮 rm→sa→sk + 转场后多一次 sk”在 7.50.3 是否复现。
  4. 若 7.50.3 已无此二方法，改从符号表/dump 找 7.50.3 的推荐插入入口，不要凭名字硬钩。
- **给 REV10 的影响（维持第一轮结论）：** 只钩 `setAllSessions:` 会漏这一路——每进一次会话页漏 1 次，17 分钟日志里漏 4 次；量不大，但它是转场时序里固定的一步，REV10 若要全覆盖须把这条插入入口与 `setAllSessions:` 同列为必探项。

## §3 H 轴：GitHub 再深挖——Blued 专属清单、ThreadsPulse 三段、is_ads 跨平台实证

### §3.1 Blued 专属清单（完整，GitHub 代码搜索 + 仓库搜索双通道核过）

结论先行：**公开 GitHub 上 Blued 专属插件一共只有 5 个仓库 + 1 份 Android 反编译源码 + 若干 GKD 规则文件；其中 iOS 的只有 2 个（HotWordland 与老师 fkj 本人），且没有一个做 iOS 去广告。** `BDNearbyDataAdapter`、`BDNearbyInsertFloor` 全网只在 fkj 出现；`BDSessionViewController setAllSessions:`、`BDMineHeaderView3` 代码搜索 0 命中——REV10 的 M-1/M-2 在公开渠道无任何旁证，只能靠真机探。

| 仓库 | stars | 最近更新 | 平台 / 语言 | 解决什么 | 证据等级 |
|---|---|---|---|---|---|
| [577fkj/BluedHook](https://github.com/577fkj/BluedHook) | 7 | 2026-03-02 | iOS / Logos | 老师起步源码本身：去广告、闪照破解、本地 VIP、强制保存（12 组，BluedHush v1 的底子） | A（就是底本；无 LICENSE） |
| [HotWordland/bluedhook](https://github.com/HotWordland/bluedhook) | 17 | 2024-05-31 | iOS / CaptainHook dylib | 只做防撤回 + 闪照转普通图 + 9pt 灰字标签（`GJIMSessionService p_handlePushPackage:` type 55/24、`UITableViewCell contentView` tag 1069）；**无任何去广告代码**。fkj Hook 1/2 与它逐行同源（同一 tag 1069、同一文案），是 fkj 1/2 的上游 | A（已读 `bluedhook.mm` 全文 373 行；无 LICENSE） |
| [EricMo/BluedHook](https://github.com/EricMo/BluedHook) | 35 | 2019-09-25 | Android / Kotlin Xposed，Apache-2.0 | 最早的 Blued 去广告 Xposed（2017）：欢迎广告、附近广告、广场轮播、VIP 门、游戏中心、来访广告。但当前版 `removeAds()` 里只有欢迎广告启用，其余 6 个方法全被注释掉；commit 史有“fix nearby ads can't be removed”（2017-12-31）、“Fix AdsModule”（2017-12-28）。其 `AdsModule.kt` 是本轮最大收获，见 §3.3 | A（已读 `AdsModule.kt` 全文 307 行） |
| [CaiNiao0/BluedHook](https://github.com/CaiNiao0/BluedHook) | 1 | 2021-11-07 | Android / Xposed | 只做闪照转普通图，支持 Blued 7.7.4 / 极速版 7.7.2；无去广告 | B（README 全文 17 行；源码未细读） |
| [Familyye/bluedhook](https://github.com/Familyye/bluedhook) | 1 | 未核实 | Android / Java Xposed | 简介只写“Xposed 模块:BluedHook”，疑似 EricMo/CaiNiao0 系 fork | E（仅仓库搜索命中，未细读） |
| [lack21115/blued-7.7.4-src](https://github.com/lack21115/blued-7.7.4-src) | 1 | 2022-07-02 | Android 反编译 Java 源码，无 LICENSE | Blued 7.7.4 完整反编译源码；`is_ads` 30 处命中，关键是 `VisitorListAdapter.java`（见 §3.3） | A（已读关键文件；**只取字段名对照，不抄代码**） |
| GKD 规则 `com.danlan.xiaolan.ts`（多 fork：[ganlinte/GKD-subscription](https://github.com/ganlinte/GKD-subscription)、afret0/GKD、Lin-arm 等） | — | 规则文件 | Android 无障碍自动点击 | 附近的人广告卡片（`HomeActivity`，`id/ad_container` 内 `img_close`）与来访广告卡片（`TerminalActivity`）两步点掉：先点关闭 → 再点“不感兴趣”。证实广告卡自带关闭入口 + 反馈入口 | B（已读 ganlinte 版全文 93 行；iOS 无 GKD、无对应 id，**无直接落点**，只作产品行为佐证） |

负结果（同样是结论）：网页搜索“Blued tweak / BluedHush / Blued adblock”基本只命中无关的 Hush 浏览器插件与蓝牙 `blued` 守护进程；`com.danlan.xiaolan` 代码搜索 45 命中全是 GKD 规则文件，无 tweak。iosre 帖子“初入 iOSRE - 逆向全国最大同性交友 App”（HotWordland README 所链，`iosre.com/t/topic/20694`）本次未打开验证，不列为证据。

### §3.2 ThreadsPulse 三段拆解 + Blued 三页对应表

源码：[mumuisdog/ThreadsPulse](https://github.com/mumuisdog/ThreadsPulse)（251 stars，v1.34.0，2026-12-05 push，**无 LICENSE，只学思路不抄代码**），`Tweak.x` L178–308 `%group Ads` 已通读（文件共 12906 行）。文件头 L178–182 原话：“广告在三阶段拦截：广告请求、回来的赞助项、插入 feed；任一阶段够用，其余是兜底。”另两个可复用点：每口拦截都记数（`TPCountAds` / `recordBlockedAds:`，设置页“今日已拦 N 条”卡片——拦截生效与否靠计数判定，不靠肉眼）；类名来自 class-dump，宿主改名后 hook 静默失效不崩溃，配“哪些 hook 还在触发”的调试提示。

| 阶段 | ThreadsPulse 做法（层 / 方法 / 时机） | 拦什么 |
|---|---|---|
| 1 请求 | `IGBCNAdsManager startNewAdDeliveryWithSurfaceDelegate:sessionId:analyticsModule:` 直接 return；回复页另有独立入口 `BCNPermalinkAdsSynchronousInsertionInterceptor fetchSponsoredItemsForHostUnitItemId:hostPosition:adRequestType:` 同样 return。开关一开即 return，否则 `%orig` | 广告请求根本不发；注意主 feed 与回复页是**两条不同请求路径**，都要堵 |
| 2 回包 | `IGBCNAdsManager processSponsoredItems:projectedItems:analyticsModule:` return（并计数）；`BCNMainFeedAdsInsertionSurfaceHandler receivedSponsoredItems:intentAwareData:` / `adPlatformDidDeliverSponsoredItem:atAdRequestIndex:` return；permalink interceptor 上同名两方法 return；`IGAdFetcherManager adFetcher:didReturnAdsResponse:paginationInfo:requestMetadata:isFromCache:adRequestExtraInfo:` return | 已回来的赞助项数据被丢弃，不进入任何列表 |
| 3 插入 | `BCNMainFeedAdsInsertionSurfaceHandler adInsertionHandler:shouldTryToInsertSponsoredItem:atInsertionIndex:focusedIndex:insertionContext:` return（计数 1）；permalink interceptor 上同名方法 return | 赞助项在插入 feed 的最后一刻被拦下 |

Blued 三页对应表（映射关系是推理，方法名除已证实的外都要先探存在性）：

| Blued 页 | 第 1 段：请求 | 第 2 段：回包 | 第 3 段：插入 | 现状 |
|---|---|---|---|---|
| 身边 | `BDNearbyDataAdapter insertBigMapAndOperationWithModel:` 传 nil、`setAdmsArray:` / `setOriginUserAdsArray:` 空实现（fkj Hook 4，REV8 日志证实 5 方法 exists，REV9 已接线） | M-007：`BDNearbyMakeFriendsSubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 后过滤 `listDataSources`（fkj Hook 7，REV9 已接线） | 同左（Hook 7 的后过滤本身就是插入层拦截） | **三段齐全**，唯一三段齐的页 |
| 聊天列表 | 无对应方法（聊天推荐卡不是广告请求拉来的，是会话数组里混入的推荐项） | 无 | M-1：`BDSessionViewController setAllSessions:` 过滤（原版日志 B 级证实每轮滤 1 项、保留 14844，`sessionId=-1`；7.50.3 方法未探）+ 另探“跳过插入”的独立触发路径（原版日志 4 条落单行） | 只有第 3 段候选，且未探 |
| 我的页 | 无（VIP 卡是本地配置 + 会员状态驱动，不是广告请求） | 无 | M-2 `vipCardHeight` 返回 0 / M-3 `sizeForItemAtIndexPath:` 返回 `CGSizeZero`（均 D 级仅登记，未探）；另 M-011 式“展示入口 BOOL 翻转”待探对应方法 | **三段全缺**，只能走高度/尺寸杠杆 |

三段映射的直接启示：聊天页不要只赌 `setAllSessions:` 这一口——原版日志已证实“跳过插入”有不经过 `setAllSessions` 的独立触发路径（4 条落单行），正好是 ThreadsPulse 说的“不同页面走不同路径，都要堵”；我的页三段全缺说明它根本不在广告三阶段模型里，REV10 别硬套三段，按 M-2/M-3 的高度路线走。

**纠正：** 上表我的页第 3 段写“`sizeForItemAtIndexPath:` 返回 `CGSizeZero`”是 H 轴沿用第一轮的旧写法，F 轴已证实原版做法不是返 CGSizeZero（见 §1.7：高度减缓存值）。REV10 任务书以 F 轴为准。

### §3.3 SCInsta / Facebook-Plus 在 Blued 侧的落点线索表

本轮新证据（E 轴没有的）：Android 侧两处独立实证互相印证，**`is_ads` 是真实跨平台字段**，且字段伴生关系已钉死。

| 线索 | 来源与证据 | Blued iOS 落点（只给线索，不编方法名） | 证据等级 |
|---|---|---|---|
| `is_ads`（int，1=广告）+ 伴生字段 `adms_type` / `adms_mark` / `aid` / `uid` / `can_close` | [lack21115/blued-7.7.4-src `VisitorListAdapter.java`](https://github.com/lack21115/blued-7.7.4-src/blob/c891eb96fdbfc02ee7f084c9c86983ca278d849d/com/soft/blued/ui/find/adapter/VisitorListAdapter.java)：模型 `BluedMyVisitorList` 带这 6 个字段；`getItemViewType`（L281–329）按 `is_ads==1` 再按 `adms_type`（`"4"`/`"user"`）与 `adms_mark`（`"user"`）分流到 6 种广告 ViewHolder；`a(List,int)`（L144–223）是列表数据入口；`can_close=1`（L213，穿山甲原生广告项可关闭）。`is_ads` 在该仓共 30 处命中 | iOS 侧对 7.50.3 列表项模型逐个 KVC 试探 `is_ads` / `adms_type` / `adms_mark` / `aid`（M-012）；存在且 `is_ads==1` 的项即广告候选。注意：Android 类名与 iOS 类名完全不同，只对照字段名；Android 源码是 7.7.4（2022），iOS 目标 7.50.3（2026），字段可能已改，KVC 失败只代表该版本没有 | A（Android 源码）→ iOS 侧待探 |
| 来访列表入口过滤：`getIntField(item,"is_ads")==1` 即删 | [EricMo/BluedHook `AdsModule.kt` `removeVisitor()` L275–305](https://raw.githubusercontent.com/EricMo/BluedHook/master/app/src/main/java/com/conch/bluedhook/module/AdsModule.kt)：在 adapter 的 `a(List, int)` 入口迭代删 `is_ads==1` 项——Android 版 M-007，与 fkj Hook 10（`visitorArray` 删 `uid==0`）同族但判据不同（`is_ads==1` vs `uid==0`，REV10 真机采数时两个判据都记） | iOS 来访页若走 M-007，判据候选从一个（`uid==0`）变成两个（`uid==0` 或 `is_ads==1`），以真机采样定 | A（Android 代码）→ iOS 侧待探 |
| 附近列表逐项绑定拦截：adapter 绑定方法里判类型直接 return | 同上 `removeNearbyAds()` L92–118：Hook `PeopleGridQuickAdapter.c(baseViewHolder, userEntity)`，before 里 `param.result = null`（注释“type 11 不需要执行此方法”）；`removeSquareAds()` L128–142：广场顶部 viewpager 入口把参数置 null | iOS 身边页若 Hook 7 后过滤漏网，备选是在 cell 绑定层按类型拦截；但“type 11”是 Android 侧类型码，iOS 侧无对应值，需真机采 `BDNearbyInsertFloor` / `is_ads` 之外的类型字段 | B（代码真实但该仓当前版已注释停用，见 M-011 备注） |
| 展示入口 BOOL 参数翻转 | 同上 `removeWelcomeAds()` L59–78：Hook `welcomeUI.a(Context, boolean, boolean)`，`args[1]=false` 即不展示广告 | iOS 候选：`BDIndexPageCoversManager showSplashAd:...isColdLaunch:finished:` 的参数语义待探（fkj Hook 3 已钩它但只调 finished 兜底，未动参数）；无参展示入口（如 `showNsnofyView`）不适用 | B（代码真实且启用中）→ iOS 侧待探 |
| SCInsta `objectsForListAdapter:` 多入口全拦 | E 轴已记 M-007；本轮补充：Blued 侧 5 个 REV8 已证实方法里，`p_constructWithModel:` / `insertNewUerListWithModel:` 是“建模型/插新列表”入口（对应“取列表”），`insertBigMap...` / `setAdmsArray:` / `setOriginUserAdsArray:` 是“广告数组”入口（对应“广告源头”）——身边页的 M-007 落点已齐，不用再找新方法名 | 身边页：已齐。聊天/我的页：无对应取列表方法，M-007 无法直接落地，改走 M-1（聊天）与高度杠杆（我的） | A（Blued 侧 5 方法 REV8 日志证实） |
| Facebook-Plus 单点 init-nil | E 轴已记 M-008；本轮补充：Blued 侧**没有发现**广告模型基类 + 构造方法的公开线索——`BDNearbyDataAdapter` / `BDNearbyInsertFloor` 只在 fkj 出现，`GJIMChatSessionModel` 只在原版日志里以被滤项身份出现一次（`sessionId=-1`），没有任何一处公开资料给出 Blued 广告模型的基类名或 `init` 方法名 | M-008 在 Blued 侧目前无落点：先做 M-012 的 KVC 字段试探，拿到列表项的实际模型类名后，才能谈“在它 init 里判 `is_ads` 返回 nil”；不要凭空猜基类名 | E（无落点，待 KVC 试探后才有） |

另：聊天侧 `is_ads` 在 Android 源码里查过（`MsgCommonUtils.java`），唯一命中是 `bluedIngSelfFeed.is_ads = 0`（feed 模型赋值），与会话推荐卡无关——聊天推荐卡的判定谓词仍只有原版日志的 `sessionId=-1` 一条线索，M-1 探测时不要拿 `is_ads` 当聊天判据。

### §3.4 方法库新增（已写入 `~/workspace/learning/methods.md`，grep 核对）

- **M-010 三阶段纵深拦截**（ThreadsPulse，无 LICENSE 只学思路）：请求/回包/插入三口全堵 + 拦截计数验收 + hook 静默失效配调试提示；Blued 落点：身边三段齐、聊天只有第 3 段候选、我的三段全缺。
- **M-011 展示入口 BOOL 参数翻转为 NO**（EricMo `AdsModule.kt removeWelcomeAds`，Apache-2.0）：调用点改参，与 M-009 改 getter 不同；iOS 候选 `showSplashAd:...isColdLaunch:finished:` 参数语义待探。
- **M-012 Android 反编译源码反推 iOS 模型字段名**（lack21115 7.7.4-src + EricMo 交叉印证）：字段 `is_ads/adms_type/adms_mark/aid/uid/can_close` 只对照字段名、不对照类名，iOS 侧 KVC 逐个试探；已写明 7.7.4→7.50.3 版本差风险。

M-007/008/009 未动、无重复。未记入方法库的：GKD 自动点击（Android 无障碍，iOS 无对应机制）、HotWordland（无去广告内容）、CaiNiao0/Familyye（闪照或未细读）、iosre 帖子（未验证）。

### §3.5 遗留与提醒

- GitHub 未登录 API（`api.github.com`）本轮一度 403 限流（`X-RateLimit-Remaining: 0`），EricMo 的 pushed 日期是改走浏览器读 commits 页拿到的（2019-09-25）；后续再批量查仓库元数据建议走已接的 GitHub 连接器（MCP `search_repositories`，本轮代码搜索即走它，未限流）。
- REV10 任务书若引用本轮结论：§1 的“5 个仓库 + 1 源码 + GKD”是完整清单（两个独立通道：仓库搜索 `BluedHook` 5 命中 + 代码搜索关键类名交叉核对）；§3 的 `is_ads` 字段线索是 REV10 真机 KVC 试探的输入，不是已证实的 iOS 事实。

## §4 I 轴：第一轮自查复核——5 组核心数字 3 通过 2 有错

复核方法：全部计数用下方所列命令在 `~/workspace/bluedhush-work/orig-log/hooo`（8,915 行）与 `hooo.1`（14,986 行）上重算，零变体处均已去重核对。

### §4.1 复核表

**任务 1 — 313 行三分法：复核通过；“210 行”成因已钉死。**

| 检查项 | 命令 | 计数 | 第一轮 | 结论 |
|---|---|---|---|---|
| 总行数 | `wc -l hooo hooo.1` | 8,915 + 14,986 = 23,901 | 23,901 | 通过 |
| 含“推荐”行 | `grep -c "推荐" hooo hooo.1` | hooo 185，hooo.1 128，合计 **313** | 313 | 通过 |
| 移除推荐入口卡 | `grep -c "移除推荐入口卡"` | 61 + 42 = **103** | 103 | 通过 |
| setAllSessions 过滤 | `grep -c "setAllSessions: 过滤"` | 61 + 42 = **103** | 103 | 通过 |
| 跳过插入推荐会话 | `grep -c "跳过插入推荐会话"` | 63 + 44 = **107** | 107 | 通过 |
| 三类文本变体 | `grep -h … \| sort \| uniq -c`（三类各去重） | 每类只有 1 种固定文本 | 零变体 | 通过 |

**“210 行”是怎么算出来的：** `grep -c "setAllSessions"` = 103，`grep -c "推荐会话"` = 107，103 + 107 = **210**。对照报告（`rev9-vs-original-comparison.md` L88/L140/L196 三处写 210）用的就是这两个词的计数。漏掉的是移除行——它含的是“推荐入口卡”，不含“推荐卡”子串，所以 `grep "推荐卡"`（=103，与 setAllSessions 行完全重合）扫不到它。第一轮“210 = 后两类之和”的纠正正确。附带：对照报告 §7.2 把 210 说成“210 行 `setAllSessions:` 过滤为证”也是错的，setAllSessions 行实际只有 103 行。

**任务 2 — [FanPai] source 恒 60 占 95.4%、滤 1–2 项占 72%：两处算错，其余通过。**

命令：`grep -h -o "source=[0-9]* → result=[0-9]*" hooo hooo.1 | sort | uniq -c`（及 source/result 单独分布、awk 差值分布）。

| 检查项 | 计数 | 第一轮 | 结论 |
|---|---|---|---|
| [FanPai] 过滤总行 | 106 + 199 = **305** | 305 | 通过 |
| source→result 全表 | 60→59: 97；59→58: 14；60→58: 109；60→57: 44；60→56: 37；60→55: 4 | 六档数字与占比（31.8/4.6/35.7/14.4/12.1/1.3%）全同 | 通过 |
| source=60 占比 | 291/305 = **95.4%**；source=59 为 14 次 | 95.4% | 通过 |
| 滤 1–2 项占比 | 滤 1 项 111 条（97+14）+ 滤 2 项 109 条 = 220/305 = **72.1%** | 72% | 通过 |
| **result 58/59 合计** | result=58 是 **123** 条（109+14），result=59 是 97 条，合计 **220 条（72.1%）** | **232 条（76.1%）** | **算错，多出 12 条无对应计数** |
| **source=59 分布** | hooo 内 13 条，行号 7621、8053、8117、8197、8258、8332、8403、8468、8536、8605、8666、8729、8797（17:51:23.412 起）；另有 1 条在 hooo.1:4345（17:38:20.917） | “全部集中在 hooo 尾部（17:51:53 之后，hooo:8536 起）” | **算错**：8536 只是 13 条里的第 9 条，起点是 7621（17:51:23）；hooo.1 还有 1 条孤例。后期集中的方向大致对，精确表述错 |
| 4 项档分文件 | hooo.1 37/199 = 18.6%，hooo 0/106 | 18.6% / 0 | 通过 |
| 中位间隔 | python 时间戳差分：hooo.1 2.661 秒、hooo 2.805 秒 | 2.7 / 2.8 秒 | 通过 |
| 首末行 / 非过滤行 | hooo.1:8 首条、hooo:8797 末条；hooo:7477 `[FanPai] 已记录主页访问 uid=<len=8,h=830>, total=525` | 均一致 | 通过 |

**任务 3 — [Purify] 4,497 行、身边页 78.5%、我的/访客页为零：复核通过（附标签澄清）。**

分类方法：**按固定文本模板归类**（不是按字段）——用 python 将 [Purify] 行去时间戳、将 `row=N` / `unread=N` / `值=N` 归一化后去重，恰好得到 **10 种模板**，加总正好 4,497，无剩余、无重叠。

| 类别 | hooo | hooo.1 | 合计 | 占比 | 第一轮 |
|---|---|---|---|---|---|
| 身边页 row=N cell=BDNearbyListTableViewCell | 1,270 | 2,259 | 3,529 | 78.5% | 一致 |
| 角标三联（见下） | 378 | 264 | 642 | 14.3% | 一致 |
| 移除推荐入口卡 | 61 | 42 | 103 | 2.3% | 一致 |
| setAllSessions 过滤 | 61 | 42 | 103 | 2.3% | 一致 |
| 跳过插入推荐会话 | 63 | 44 | 107 | 2.4% | 一致 |
| showCoverWithType:3 | 1 | 5 | 6 | 0.1% | 一致 |
| [标签净化] 拦住推广红点提示 | 1 | 5 | 6 | 0.1% | 一致 |
| [Tab补全] p_changeItemStateAtIndex:0 | 1 | 0 | 1 | <0.1% | 一致 |
| **合计** | 1,836 | 2,661 | **4,497** | 100% | 一致 |

**澄清（不是算错，是标签歧义）：**“角标三联 642” = `[Purify][角标] updateMessagesUnreadCount…（强制 NO）` 214 条 + `[Purify][角标] SessionPage updateMessagesUnreadCount…` 214 条 + `[Purify][Tab角标] setBadgeValue…` 214 条。单取字面 `[Purify][角标]` 只有 428 条（252+176），必须注明是三联合计；分文件 378 = 252+126、264 = 176+88，第一轮的分文件数字是对的。

我的/访客页：`grep -h "\[Purify\]" hooo hooo.1 | grep -c -e "我的" -e "访客" -e "mine" -e "VIP"` = **0**，通过。全日志 `vip`（大小写不敏感）仅 2 行，都是 URL 参数 `is_vip_page=0`，与第一轮一致。

**任务 4 — header 高度/视图重建/首帧扩大词表零命中：实质通过，2 处措辞小错。**

扩大词表（每词均为 `grep -c` 分文件计数，大小写不敏感另注）：header 0/0、height 145/256、frame 6/7、layout 0/0、reload 0/0、rebuild 0/0、first 0/0、首帧 0/0、高度 0/0、cellHeight 0/0、p_topHeight 0/0、preferredHeight 0/0、p_contentHeight 0/0、vipCardHeight 0/0、重建 1/3、cellForRow 0/0、reloadData 0/0、UITableView 0/0、numberOfRows 0/0、didAddSubview 0/0、sweep 0/0、定时 0/0、轮询 0/0、p_updateHeaderHeight 0/0、p_baseHeaderHeight 0/0、synchronizeTopHeader 0/0、topHeight 0/0、is_filter_ads 0/0、soulmate 0/0、BDPagView 0/0（大小写敏感；大小写不敏感的 "pag" 会误命中 `page` 530 行）、SuperCall 0/0、TopFix 0/0、CallModule 0/0、BDMine 0/0、SessionListHeader 0/0、Header/Height/Frame/Layout/Reload（首字母大写）全 0/0、heart 3/5（全是 `checkConnectOrHeart` 看门狗）、视图 1/0（见下）。

- **height 实质分类（python 按标签分）：** AlbumSniff URL 391 条 + ProfileIntel 用户身高（`height=179 weight=87` 之类）8 条 + RiskNet GET URL 2 条 = 401 条。第一轮“全部是 AlbumSniff URL 里的查询参数”**不精确**（10 行不是 AlbumSniff），但“无一处是视图高度”的结论成立。
- **frame：** badge frame 实际是 **5 + 7 = 12 条**，第一轮写“5+6 条”——hooo.1 的角标自查数少算了 1 条；加 hooo:7484 `[Track] 按钮已同级注入` 1 条，总数 13 条与第一轮一致。
- **重建 4 条**全是 `[Chat][强推] 已重建 socket 链路（p_reconnectSocket）`（hooo:5930；hooo.1:3071、7916、13445），与第一轮一致。
- 补充命中（均与 header/首帧无关）：`视图` 1 条是 hooo:7481 `[Card] 玻璃内部子视图…`；`插入`另有 4 条是 ProfileIntel“聊天页资料行已插入 root=UIView”，与跳过插入无关。
- 失败类词复核通过：失败/异常/错误/error/Exception/crash/闪退/未生效/过滤 0 项/保留 0/漏 全 0；重试 93+168 = 261 行，同一模板仅 `stalled=N` 不同；开关在 [Purify] 行里 6 条（hooo 1 + hooo.1 5），全是标签净化句。

**任务 5 — 过滤恒 1 项、保留恒 14844：恒定性通过；落单跳过行数算错。**

命令：python 正则提取 `过滤 (\d+) 项` / `保留 (\d+) 项` / `sessionId=(-?\d+)` 去重；时间戳差分算簇（>2 秒切分）；逐条跳过行算与最近 setAllSessions 的前后距离；按相邻 setAllSessions 区间统计每区间跳过数。

- **恒定性：过滤数 Counter 只有 `{'1': 61}` / `{'1': 42}`；保留数只有 `{'14844': 61}` / `{'14844': 42}`；sessionId 只有 `-1`。103 次零例外，通过。**
- **簇：** 每文件 6 簇，大小 hooo 13/30/5/11/1/1、hooo.1 10/11/6/12/2/1；中位间隔 0.149 / 0.151 秒；最小 0.130 / 0.129 秒；最大间隔 7.294 / 11.935 秒；跨度 40.8 / 37.0 秒。全部与第一轮一致。前 30 个事件确为 `rmsask`×10。
- **落单跳过——第一轮说 3 条，实际是 4 条：** 按“相邻 setAllSessions 区间内跳过数”统计，每文件各有 2 个区间出现 2 次跳过（其余区间 1 次，另有首个 setAllSessions 之前 1 个 0 次区间——第一轮“其余区间各 1 次”不严谨）。4 条多余跳过是：**hooo:7075、hooo:7916、hooo.1:10969、hooo.1:11835**，且 4 条之后紧跟的都是 `[Vanished] 入口定位` 行。第一轮漏了 **hooo:7916**——它距前一个 setAllSessions 仅 8 行，但其 setAllSessions 已有跳过 7909 在先，7916 是该区间第二条跳过；第一轮用的“与前一个 setAllSessions 相隔 12 行以上”判据是武断的，筛掉了它。hooo.1:10969 距下一个 setAllSessions 仅 5 行，但它在下一三元组的移除行（10973）之前，不能归属下一轮，仍算多余。**结论方向（存在不经过 setAllSessions 的独立触发路径）反而被 4 条加强，但数字 3 错、判据应改为区间计数法。**
- 附带行号小错：首条过滤应以 setAllSessions 行计，为 hooo:6549 / hooo.1:10376，第一轮写 6548 / 10375（那是移除行）；“hooo.1:10371 照片墙悬浮球已注入聊天页”实际在 **hooo.1:10366**，相差 5 行；`ChatVC.updateMessages` 紧邻行 hooo.1:10374、hooo:6547 核对无误。

### §4.2 第一轮算错清单（汇总，不护短）

1. **FanPai result 58/59 合计 232 条（76.1%）→ 实为 220 条（72.1%）**（§4.1 任务 2）。
2. **source=59“全部集中在 hooo 尾部（17:51:53 之后，hooo:8536 起）”→ 实际 13 条在 hooo 7621–8797（17:51:23 起），另有 1 条在 hooo.1:4345**（§4.1 任务 2）。
3. **落单跳过 3 条 → 实际 4 条，漏了 hooo:7916**；判据“与前一个 setAllSessions 相隔 12 行以上”武断，应改为区间计数法（§2 / §4.1 任务 5；第一轮 §2.2/§2.5/§2.8/§6 候选 1 均受影响，REV10 另探时以 4 条为准）。
4. **frame 角标自查“5+6 条”→ 实际 5+7=12 条**（§4.1 任务 4，总数 13 不变）。
5. **height“全部是 AlbumSniff URL”→ 实际 391 条 AlbumSniff + 8 条 ProfileIntel 身高 + 2 条 RiskNet URL**（§4.1 任务 4，结论“无视图高度”不受影响）。
6. **行号引用小错：** 首条过滤应为 setAllSessions 行 hooo:6549 / hooo.1:10376，第一轮写 6548 / 10375（移除行）；“hooo.1:10371 照片墙悬浮球”实际在 10366；“其余区间各 1 次”不严谨（首个 setAllSessions 前有 1 个 0 次区间）。

**其余全部复核通过：** 313 三分法、Purify 4497 十模板分类、FanPai 全表六档、过滤恒 1/保留恒 14844、6 簇划分与中位间隔、失败词/重试/开关零/全同模板、header 扩大词表零命中实质、时间跨度 17:34:56–17:52:10 与 Vanished 四行行号。

### §4.3 未分析点状态清单（第一轮全文 grep：“未证实”17 行、“未分析”9 行、“未探”17 行、“需另探”1 行）

| # | 未分析点（出处） | 状态（本轮后） | 需探什么 |
|---|---|---|---|
| U-1 | M-1 判定谓词：`sessionId==-1` 是因果还是并列？或类名+推荐标记？或数组首项？（第一轮 §0/§1.2/§2.1） | 仍开放 | 真机探测：replacement 里逐项记入参数组长度、被滤项 sessionId/类名/推荐标记，连续采 10 次以上再定谓词 |
| U-2 | M-1“跳过插入”由哪个 hook 发出（候选 `p_insertRecommendUserModelsIfNeeded`，日志没写方法名）（§1.2） | 部分推进（G 轴） | 真机探测：方法名；**以本轮修正后的 4 条落单行（7075、7916、10969、11835）为准另探**；候选只剩复数/单数二选一 |
| U-3 | M-1 是否受开关 `purify_session_card` 门控（E 级 CANDIDATE，无 key 级对应）（§1.2） | 仍开放 | 真机探测：开关开/关对照 |
| U-4 | M-2 `vipCardHeight` 返回值/触发条件/时机；`updateVipCardHidden:` 传入 BOOL 与卡片 hidden 变化；`updateVipCard`（§1.3/§4.5/§4.6） | 行为已证实 C 级（F 轴 §1.3），7.50.3 仍开放 | 真机探测：类方法+实例方法存在性，只记日志（返回值、传入 BOOL、hidden 变化） |
| U-5 | M-3 `sizeForItemAtIndexPath:` 是否返回 CGSizeZero；VC2 在 7.50.3 是否还在用（VC3 已证实活着）；各 indexPath 返回值有无区分度（§1.4） | 行为已证实 C 级（F 轴 §1.7），7.50.3 仍开放；**“是否返回 CGSizeZero”已证否** | 真机探测：VC2 与 VC3 都探存在性并记各 indexPath 的 CGSize；确认后再试目标项，验收以 dump 占位消失为准，不以 CGSizeZero 为准 |
| U-6 | M-4 两近义方法分工（总开关/子模块？新旧版本各留一个？）、是否返回 BOOL、触发/时机（§1.5） | 行为已证实 C 级（F 轴 §1.4），分工仍开放 | 真机探测：两个方法存在性，记正常返回值，确认后试强制 NO，以 dump 模块行消失验收 |
| U-7 | M-5 `preferredHeight` 是否总高度入口、与 `p_contentHeight` 的调用关系、与 `BDSessionListHeader1` 谁是真正高度入口；同组 `p_sessionCallLiveHeaderIfNeeded` 行为（§1.6） | 行为已证实 C 级（F 轴 §1.5），入口归属仍开放 | 真机探测：五个方法存在性，记返回值并与 ListHeader1 组对照定生效入口，再试 `preferredHeight` 返 0 |
| U-8 | M-6 `showNsnofyView` replacement 形态（空实现/条件 return/调 orig 后藏）；View4 / View3 / 改名后的存在性（§1.7） | 行为已证实 C 级（F 轴 §1.6：开关开直接吞掉），7.50.3 仍开放 | 真机探测：View4 与 View3 两类+方法存在性；不存在则靠 dump 找 7.50.3 实际 banner 类名 |
| U-9 | M-2 开关映射：`HeIsRemoveMineVipEntryEnabled` / `HeIsRemoveMineBannerEnabled` / `HeIsRemoveMineServiceCardEnabled` 三 key 到 hook 的映射 UNKNOWN（§1.3） | 部分推进（F 轴） | F 轴已证实 `HeIsRemoveMineVipEntryEnabled` 门控 M-2 五条与 M-3 的 sizeForItem；其余两 key 到 `numberOfItems` 的映射见 §1.7 表；真机探测时以 7.50.3 开关名为准，不许把 5.19.4 key 名直接当 7.50.3 的写 |
| U-10 | M-6 开关映射：`HeIsNoSuperCallBannerEnabled` key 到 hook 的映射 UNKNOWN（§1.7） | 行为已证实 C 级（F 轴 §1.6） | 真机探测时以 7.50.3 开关名为准 |
| U-11 | 保留数 14844 是否为快照常量而非实时会话总数（§2.5） | 仍开放 | 真机探测：不同会话总数下看保留数变不变；原版日志内无反证，日志本身解不了 |
| U-12 | 过滤与 UI 构建的时序（cell/header 创建先后）（§2.4） | 仍开放 | 真机探测：原版日志无任何 cell/header 行，须在 REV10 探测日志里另加 cell/header 创建日志 |
| U-13 | D 轴 6 方法“可能”档的全部行为：`p_topHeight` 是否决定嵌套表 y=109；`synchronizeTopHeaderWithHeight:` 参数/调用者/调后 y 跟变；`preferredHeight`/`p_contentHeight`；`vipCardHeight` 类 vs 实例；`updateVipCardHidden:` 传 YES 的语义与是否联动重算高度（§4.1–§4.8，优先级 synchronize→p_topHeight→vipCardHeight→updateVipCardHidden:→preferredHeight→p_contentHeight） | 部分推进（F 轴） | `preferredHeight`/`p_contentHeight`/`vipCardHeight`/`updateVipCardHidden:` 行为已证实 C 级；`p_topHeight` 与 `synchronizeTopHeaderWithHeight:` 仍 D（Enhancer 0 命中），真机探测：存在性 + orig 返回值基线 + 调用后布局跟变，三步缺一不可 |
| U-14 | C 轴 P0-1：REV9 §1.1/§1.2/§1.3/§1.4/§1.5/§1.7 执行中未验收（§3.2） | 已闭合（REV9 已回未交付） | REV9 代码核查结论不可交付（F1/F2 致命）；REV9 的 §1.1–1.7 代码层完成情况见结果文件，真机验收未做 |
| U-15 | C 轴 P0-4/P0-5：Hook 4/7 运行时接线无 `BHSwitchEnabled` 检查、与 Logos 双钩叠加（§3.2） | 已闭合（父侧代码核查证实） | 父侧 REV9 代码核查已独立证实：F1 双钩架空开关、F2 kick 无门控；REV10 修法见 §5 |
| U-16 | C 轴 P1-4：爱心 soulmate 状态层（`setSoulmate_enable:…` / `UserBasic soulmate_enable` / `heartSwitchClick:`）缺失（§3.2） | 仍开放 | 真机探测：方法存在性；§1.7 失败后才启用 |
| U-17 | C 轴 P1-5：除 Hook 4/7 外其余 10 组 fkj 方法在 7.50.3 的存在性无运行时探测（§3.2） | 仍开放 | 真机探测：只读探测日志，不改行为 |
| U-18 | C 轴 P1-6：我的页服务 cell 验收细化（机制已有，`BHRemoveDelegatePatch.m` L118–122 返 CGSizeZero）（§3.2） | 无需探 | REV10 验收写明即可（注：F 轴已证实原版 M-3 不是返 CGSizeZero，验收口径以 §1.7 为准） |
| U-19 | C 轴 P2-1：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用；P2-2：`bh_setAdmsArray` 转调 `orig(nil)` 而非 fkj 纯空实现；P2-3：Hook 8 类名精确匹配（§3.2） | 更后/条件开放 | P2-1 待 7.50.3 走 grid 路径才补；P2-2 更后统一；P2-3 更后加存在性日志 |
| U-20 | E 轴 M-007/M-008 落地：Blued 的取列表方法（对应 `objectsForListAdapter:`）或广告模型基类构造方法（对应 `initWithFBPandoTree:`）是否存在；找不到则退 M-009（§5.3/§6） | 部分推进（H 轴） | H 轴 §3.3：身边页落点已齐；聊天/我的页无对应取列表方法；M-008 仍无落点，待 M-012 KVC 试探拿到模型类名后才有 |
| U-21 | header 高度/首帧/视图重建在原版日志零证据；REV9 §1.1 frame 改写与 §1.4/§1.7 创建时隐藏维持“新发明”定性（§2.6/§2.8） | **结论成立，非开放点** | 本轮扩大词表后仍零命中；无需再探原版日志 |

**抽查附记（I 轴，非任务 1–5 数字，但与 U-4/U-7/U-8 的“仅登记”前提有关）：** `enh-extract/enh-hooks.json` 中 `vipCardHeight` 4 命中、`BDMineHeaderView3` 12 命中、`preferredHeight` 4 命中、`showNsnofyView` 4 命中、`p_shouldDisplayCallModule` 2 命中，登记存在属实；`hooks_final.json` 中 `setAllSessions` 2 命中（1 条登记）、`BDMineHeaderView3` 0 命中，与对照报告一致。“仅登记、无行为证据”的定性在 F 轴之前未被动摇；F 轴之后，M-2~M-6 的行为证据已补到 C 级（见 §1）。

## §5 对 REV10 的影响（探测清单要改什么）

第一轮 §6 的 REV10 候选清单 12 条仍然有效，本轮做以下修正与补充（按优先级）：

1. **M-1（仍第 1 位）：** 探 `BDSessionViewController setAllSessions:` 存在性 + 采被滤项的 `sessionId`/类名/推荐标记确认谓词（`sessionId==-1` 未证实因果，不许当已证实条件写进任务书）；**新增必探项：`p_insertRecommendUserModelsIfNeeded`（复数）与 `p_insertRecommendUserModelIfNeeded`（单数）**，只装入口日志透传 orig，复现进会话页转场，看转场后 0.6–1.0 秒内哪个入口出现且不伴随 `setAllSessions:`；入口日志带 backtrace；以修正后的 4 条落单行（hooo:7075、7916、hooo.1:10969、11835）为准。验收对照“每轮三行、过滤恒 1、保留恒 14844”。
2. **F1 修（REV10 前两项，与第一轮一致，父侧代码核查已证实）：** 删掉 REV9 的运行时数据层接线（Logos 层已按 fkj 忠实实现 Hook 4/7 含开关），同一方法只留一套 hook；删完 grep `bh_insertBigMap` / `bh_setAdmsArray` / `bh_setOriginUserAdsArray` / `bh_constructWithModel` / `bh_insertNewUerList` / `BHDataLayerInstall` 全仓 0 处。
3. **F2 修：** `BHChatKickHeaderRelayout` 的两个调用点都加 `BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()` 才调，或删掉 kick 只靠高度方法；二选一写明，不许两个都留。验收加回归：只关 `no_dating_banner` 重进页面，聊天 header 高度恢复。
4. **M-2（行为已证实 C 级，写法跟着改）：** `vipCardHeight`（类+实例）开关开返 0.0、`updateVipCardHidden:` 参数或开关强制隐藏、`updateVipCard` 藏 vipHeaderView、`layoutSubviews` 藏未隐藏的 vipHeaderView。REV10 先探 7.50.3 存在性 + orig 返回值基线 + hidden 变化，只记日志；存在则按 F 轴行为写过滤，**不许再写“我的页 header 收缩按最深可见内容算高”当唯一修法**——原版正解是 vipCardHeight 返 0 + updateVipCardHidden 强制隐藏。
5. **M-3（行为已证实 C 级，写法大改）：** `sizeForItemAtIndexPath:` 不是返 CGSizeZero，而是 section 0 时高度减缓存值（缓存由 VC2 的 `cellForItemAtIndexPath:` 约束手术写入 `0x174600`）；真正收槽位的是 `numberOfItemsInSection:` 按类返 0（11 类→6 key 映射见 §1.7）+ `cellForItemAtIndexPath:` 按类藏 cell + 异步 reload。REV10 先探 VC2 与 VC3 哪个在 7.50.3 活着（VC3 活着已证实、VC2 是否在用未证实），记各 indexPath 的 CGSize；**任务书不许写“目标项返回 CGSizeZero”。**
6. **M-4（行为已证实 C 级）：** 两方法开关开返 NO，门控 key 是 `HeIsNoLiveRecommendEnabled`（去直播推荐）——REV10 探存在性 + 记正常返回值，确认后试强制 NO，以 dump 模块行消失验收；注意 key 名与方法名的字面不符，不要按 key 名反推方法分工。
7. **M-5（行为已证实 C 级）：** 五个方法开关开返 0.0/nil（`p_sessionCallLiveHeaderIfNeeded` 返 nil 是最强的一口）；探存在性 + 记返回值并与 ListHeader1 组对照定生效入口，再试 `preferredHeight` 返 0。
8. **M-6（行为已证实 C 级）：** V4+V3 的 `showNsnofyView` 开关开直接吞掉；探 V4 与 V3 两类+方法存在性；不存在则靠 dump 找 7.50.3 实际 banner 类名。
9. **§1.1 备选（仍 D，无原版行为可抄）：** `synchronizeTopHeaderWithHeight:` → `p_topHeight` 只探存在性 + orig 返回值基线 + 调用后嵌套表 y 是否跟变；探不到就维持 REV9 §1.1 的 sweep 校验方案，不许再编第三种。
10. **新增 KVC 字段试探（M-012）：** 对 7.50.3 列表项模型逐个 KVC 试探 `is_ads` / `adms_type` / `adms_mark` / `aid`；存在且 `is_ads==1` 的项即广告候选。来访页判据候选从一个（`uid==0`）变成两个（`uid==0` 或 `is_ads==1`），以真机采样定。**聊天推荐卡不要拿 `is_ads` 当判据**（Android 侧唯一命中与会话推荐卡无关）。
11. **三阶段模型（M-010）只作验收框架，不硬套：** 身边三段齐、聊天只有第 3 段候选、我的三段全缺——我的页按 M-2/M-3 高度路线走，聊天页不要只赌 `setAllSessions:` 这一口（4 条落单行就是第二口）。
12. **第一轮数字引用修正：** 落单跳过以 4 条为准（hooo:7075、7916、hooo.1:10969、11835）；[FanPai] result 58/59 合计以 220 条（72.1%）为准；首条过滤行号以 setAllSessions 行 hooo:6549 / hooo.1:10376 为准；照片墙悬浮球行号以 hooo.1:10366 为准。

## §6 明天“对照→编译”的检查清单（写任务书前必须已对照的项）

Arue 2026-12-08 00:57 立规：以后做功能有关联时，先做好对照再编译功能。2026-12-08 01:08 立规：以后要做的功能也可以提前挖对照，但不要一直通知他、不要催他用；等他说要做某个功能时，手里要有非常详细的对照数据，结合对照直接做出来。对照库存 `future-features-comparison.md`（悄悄看、定位、视奸、液态玻璃全应用四节），备用，他不提不催。

任何一本任务书（REV10 及以后）动笔前，逐项打勾，缺一项不许推 instructions.md：

- [ ] **① 原工程资料已查：** 本报告（`rev9-deep-dive-2.md`）+ 第一轮（`rev9-deep-dive.md`）+ 原版对照（`rev9-vs-original-comparison.md`）的相关章节已读；任务书 §0 证据锚点写明引用章节与证据等级（A–E）。
- [ ] **② GitHub 类似项目已查：** 本报告 §3 + 方法库（`~/workspace/learning/methods.md`，M-001~M-012）相关条目已读；任务书 §0 写明采用的模式与落点（或写明“无可用模式”）。
- [ ] **③ 未来功能先查对照库：** 若任务涉及悄悄看/定位/视奸/液态玻璃全应用，先读 `future-features-comparison.md` 对应节；他点名要做某功能时，直接拿对照库开工，不许从零现挖。
- [ ] **④ 每个杠杆都有 7.50.3 存在性状态：** 已证实 / 未探 / 不存在三档写清；未探的先写探测、不写实现；不存在的写“不存在，不做”。
- [ ] **⑤ 没有编造的类名/方法名/接口：** 任务书里出现的每个类名、方法名、字段名都能指到证据出处（日志行号 / 反汇编地址 / fkj 行号 / GitHub 链接）；找不到的写“未找到/未探”，不许凭空写进修法。
- [ ] **⑥ 开关门控与单钩子铁律：** 同一方法只装一套 hook；每个 replacement 首行记入口日志；运行时接线必须有 `BHSwitchEnabled` 检查；`BHChatKickHeaderRelayout` 类“绕过高度方法”的捷径必须带开关 + 内容判空。
- [ ] **⑦ 验收口径诚实：** 数据层写“5 条 exists + `is_filter_ads` 1 条 absent”（absent 是正确结果）；“未验证”写“未验证”，不写“已修”；结果文件行号与实际代码逐项核对（REV9 L1 的教训）。
- [ ] **⑧ 二进制核查通过才交付：** 尺寸 + SHA-256 + arm64 + tag + `074R8`/`reloadData` 0 处 + deb 内 dylib 一致，缺一项不发 Arue 测。
- [ ] **⑨ 数字引用以本报告为准：** 落单跳过 4 条、FanPai 220 条、首条过滤 hooo:6549 / hooo.1:10376；不许再引第一轮已被纠正的数字。
- [ ] **⑩ 对照库功能不催：** 悄悄看/定位/视奸/液态玻璃全应用是备用的，他不提不催；他一提，直接拿对照库开工。

---

*附：F 轴原始反汇编全文见 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B）；G/H/I 三轴的完整取证细节见本报告 §2–§4；对照库（悄悄看/定位/视奸/液态玻璃全应用）见 `future-features-comparison.md`。*
