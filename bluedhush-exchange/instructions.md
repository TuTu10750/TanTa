# 任务 074 REV11 · 修 REV10 真机启动闪退（栈溢出）+ 按新规矩重做 M-2/M-3 与 REV10 验收必补项

- task_id: 074 REV11 · build tag `074R11-20261208`
- 基线：Ai-TuTu 提交 `779561bd`（074 REV10）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev11.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV10

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 2026-12-08 13:42 立的新规矩（本次最重要的约束，全书以此为准）

原话：「打开直接闪退，我是让你对照然后融合到我们插件，不是跟原来的直接完全照抄，我们没有原工程容易出错，所有只能对照排错融进我们的插件」。

定规（已记进 `~/AGENTS.md` 与 `~/MEMORY.md`）：**原工程资料只作排错对照参考，不直接照抄原版；我们没有原工程，照抄容易出错；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写。** 教训：REV10 把 Enhancer 反编译的 M-2~M-6 替换逻辑照搬过来，真机一打开就栈溢出闪退。

这条规矩对 REV11 的具体含义（违反即不可交付）：

- **禁止原样移植 Enhancer 反编译的 M-2~M-6 替换逻辑。** F 轴反汇编（`rev9-deep-dive-2-F-enhancer-disasm.md`）只用来回答「原版的行为目标是什么」（例如 vipCardHeight 开关开返 0.0、numberOfItems 按类返 0），**不许把它的 replacement 函数体、调用顺序、缓存地址、orig 槽位照抄进我们的代码**。
- **去广改走我们自己的方案**，五条硬性写法（§1.1/§1.2/§1.4 写死）：
  1. 只在方法已存在时才 hook，不存在的方法不 hook、不补实现、不调 orig（写「不存在，不做」）；
  2. height 路径（`tableView:heightForRowAtIndexPath:` 及其调用链）里绝不调 `[tableView cellForRowAtIndexPath:]`；
  3. 所有 replacement 加重入守卫（见 §1.1），递归进来直接走 orig / 默认值返回，并记一行 `reentrancy blocked` 日志；
  4. 开关关时恢复原状可验证（关开关重进页面，行为回到宿主原样，见 §4.6）；
  5. 每个 replacement 首行记入口日志（类名 + 方法名 + indexPath/section）。
- REV10 任务书 §1.3/§1.4 里「存在则实现（按 F 轴行为，原样移植）」的写法**在本轮作废**，改按上面五条重写。REV10 的 §0.1 证据锚点表、§0.5 数字总表继续有效（数字没错，错的是照抄实现的手法）。

### 0.1 本次崩溃的证据（全部已核实，动手前先对一遍）

| # | 证据 | 内容 |
|---|---|---|
| 1 | 崩溃报告 `~/workspace/user/files/Blued-2026-12-08-134059.ips` | Blued 7.50.3，iOS 27.0.1，启动 13:40:56，崩溃 13:40:59。`EXC_BAD_ACCESS` / `SIGSEGV` / `KERN_PROTECTION_FAILURE at 0x16d50bff0`，撞上栈保护页 = 栈溢出。主线程 103 帧，`BluedHush.dylib`（imageIndex 25）占 13 帧。 |
| 2 | 日志 `~/workspace/user/files/BHOverlay-5254c46c.log`（981 行） | 13:40:57 启动行：`chat header patched p_baseHeaderHeight`、`delegate patch installed (074R10-20261208)`，随后给 `BDNearbyMenu`、`BDSessionViewController`、`BDSessionCallLiveHeader`、`Blued.BDSessionListMenuView`、`BDNearbyTopFixView`、`BDNearbyMakeFriendsSubPageController` 补 delegate 方法；**最后一行停在给 `BDNearbyMakeFriendsSubPageController` 补 delegate 方法，之后 2 秒即崩**。 |
| 3 | 崩溃栈（主线程，父侧已逐帧核对） | 同一循环重复 5 次：`-[UITableView _dataSourceHeightForRowAtIndexPath:]` → dylib 偏移 `110056` → dylib 偏移 `101300` → `-[UITableView cellForRowAtIndexPath:]` → `-[UITableView _cellForRowAtIndexPath:usingPresentationValues:]` → `globalRowsInRect:` → `numberOfRows` → `UISectionRowData refresh` → 再次 `-[UITableView _dataSourceHeightForRowAtIndexPath:]` → ……栈顶是 `+[NSString stringWithFormat:]`（递归中途某次 `BHLog` 格式化时栈刚好耗尽，不是 `stringWithFormat` 本身的问题）。 |
| 4 | 二进制反汇编（父侧对 REV10 dylib `43f8ec6f…` 实测，capstone arm64） | 偏移 `110056`（`0x1ade8`）与 `109992`（`0x1ada8`）是**同一个 436 字节函数**（`0x1ac9c..0x1ae50`）内的两个返回地址 = 高度 replacement；偏移 `101300`（`0x18bb4`）是 `0x18b64` 函数内 `bl _objc_msgSend`（`0x18bb0`）的返回地址，该调用的 x1 选择子经字面池解析为 **`cellForRowAtIndexPath:`**，且函数头有 `cbz x2 / cbz x3` 两处 nil 判空 = `isEmptyPlainCellAtIndexPath:` 的 `if (!ip \|\| !tv) return NO`。 |

### 0.2 根因（函数名 + 行号 + 机制，`779561bd` 实测）

**根因一句话：`bh_table_heightRow` 在算行高时调了 `[tv cellForRowAtIndexPath:]` 取 cell 判空壳，而 UIKit 建 cell 之前要先算行高——height → cellForRow → height 无限递归，约 2 秒撞爆栈。**

调用链（按执行顺序）：

1. App 启动，身边页 tableView 首次布局 → UIKit `-[UITableView _dataSourceHeightForRowAtIndexPath:]` → delegate 的 `tableView:heightForRowAtIndexPath:` = 我们的 `bh_table_heightRow`（`BHRemoveDelegatePatch.m:178-192`）。
2. `bh_table_heightRow:182` 先查 `isTargetIndexPath`（`BHRemove.m:623-654`，纯查缓存，不碰 cell，**安全**）；`:186` 调 `isEmptyPlainCellAtIndexPath`。
3. `isEmptyPlainCellAtIndexPath`（`BHRemove.m:592-620`）`:596` 执行 `UITableViewCell *cell = [tv cellForRowAtIndexPath:ip];`——**这就是自杀行**。
4. UIKit 的 `cellForRowAtIndexPath:` 内部要先算行高才能建 cell：`-[UITableView _cellForRowAtIndexPath:usingPresentationValues:]` → `globalRowsInRect:` → `numberOfRows` → `UISectionRowData refresh` → 再次 `-[UITableView _dataSourceHeightForRowAtIndexPath:]` → 回到第 1 步。无任何重入守卫，无出口。
5. 每轮约 20 帧，约 2 秒撞上栈保护页（证据 1）。栈顶 `stringWithFormat` 是递归中途 `BHOrigIMPForInstance` → `BHOrigKey`（`BHRemoveDelegatePatch.m:40-44` 的 `stringWithFormat:@"%@::%@"`）格式化时栈耗尽，见证据 4。

**为什么是 REV10 才崩（不是 REV9 代码没错，是 REV9 没上过真机）：**

- `isEmptyPlainCellAtIndexPath` 是 **REV9 §1.2 引入**的（「空 plain cell 高度归零」），REV9 被拦下、Arue 没装；REV10 是第一版把它带上真机的构建。REV8 的 `bh_table_heightRow` 只调 `isTargetIndexPath`（纯缓存）+ orig，不取 cell，所以 REV8 能跑。反汇编佐证：REV8 dylib（`72eb7709…`）里没有 `isEmptyPlainCellAtIndexPath:` 选择子，REV10 dylib（`43f8ec6f…`）里有。
- **放大器：`BHPatchClass` 的 addMissing 分支**（`BHRemoveDelegatePatch.m:272-296`）。本来没实现 `heightForRowAtIndexPath:` 的类也被补上我们的 replacement（`BHStoreOrig(cls, sel, NULL)` + `class_addMethod`），于是 UIKit 开始对这些表的每一行都调我们的高度代码。日志证实 13:40:57 已补：`added missing tableView:heightForRowAtIndexPath: on BDSessionCallLiveHeader`、`on Blued.BDSessionListMenuView`。而 `BDNearbyMenu` 这类本来就实现 height 的类是静默替换（无日志行），同样走这条递归路。

**同族隐患（不是本次崩溃的直接路径，但同一种错，必须同轮清掉）：**

- `BHNestedTableContentHeight`（`BHRemove.m:300-332`）`:320` `[tv cellForRowAtIndexPath:ip]`，调用链：`markTarget`（`:435-473`）← `handleTableCell`（`:499-523`）← `bh_table_cellForRow`（`BHRemoveDelegatePatch.m:142-164`）/ `bh_table_willDisplay`（`:167-175`）。cellForRow/willDisplay 回调里调它，取的是已建好的可见 cell，实践中没递归；但只要某行 cell 尚未建好就会走同一条死路。
- `BHSweepFixNearbyHeader`（`BHRemoveSweep.m:98-216`）`:138` `[nested cellForRowAtIndexPath:]`，调用链：`walk:`（`:644-708`，`:666`）/ `inspectSubtree:`（`:518-574`）← `didAddSubview:` 拦截。sweep 在宿主布局中途跑进来时同样会重入。
- `bh_coll_sizeItem`（`BHRemoveDelegatePatch.m:220-230`）`:224` 仍有 REV9 遗留 `return CGSizeZero;`（REV10 验收 L-a；注：REV10 验收写的是 `:120`，与 `779561bd` 实际行号不符，以本次实测 `:224` 为准）。M-3 的正确做法不是返 CGSizeZero（见 §1.4），这行必须删。

### 0.3 回滚三件套（已定位，父侧实测；REV11 交付前设备上的可用版本）

Arue 先装 072 回滚，REV11 出来之前就用它。**不许覆盖 `~/workspace/your_files/` 里的 REV10 三件套**（留作崩溃复现对照）。

| 版本 | 位置 | deb | dylib | plist | 备注 |
|---|---|---|---|---|---|
| **072（首选）** | `~/workspace/browser_downloads/sess-3487793241/` | 46,096 B，`b9ffd7490b8074f53dbc64a41d516f0072777b0d2d6552d9f37d4ac2e12daca0` | 158,192 B，`e73f1c26f5a7b4740b13cab0c1c5f03ae3cf6be58c9d0b9e0dade5b045f9f01b`（deb 内 dylib SHA 一致） | 76 B，`8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` | dylib 内 tag `072-20261207`；strings 全仓无 `BHRemove` / `isEmptyPlainCell` / `heightForRowAtIndexPath` —— 072 早于整个 BHRemove delegate-patch 机制（074 REV3 起），**不可能走这条递归路**；Arue 2026-12-07 真机已验（watchdog + 三击取证，5 份 dump） |
| **REV8（备选）** | `~/workspace/browser_downloads/sess-1721102210/` | 58,690 B，`e1bbfd4c2f0599ccb50776d0e6d62a2da061738126f6947116f38f0027313697` | 194,444 B，`72eb7709d6c96a688cfbe1b818e6253a51b6cd5b891c37d146f9a8af4f31886c`（deb 内 dylib SHA 一致） | 76 B，同上 | dylib 内 tag `074R8-20261207`；有 BHRemove 但**无 `isEmptyPlainCellAtIndexPath:` 选择子**，不走本次递归路；已知缺陷是白块/卡片闪现/爱心藏晚（REV8 验收结论），只当备选 |

### 0.4 REV10 验收的 REV11 必补项承接（`rev10-verification-summary.md`，2026-12-08 10:39）

| 验收项 | 内容 | 落在本任务书 |
|---|---|---|
| M-A | P-A 只有存在性检查，无 hook、无透传、无 backtrace、无采样；定不了 0.6–1.0 秒独立插入入口、确认不了 M-1 谓词 | §1.5 |
| M-B | P-J 的 10 个代表方法不是 fkj 的方法（`BDChatMessageManager` 等 5 类在 fkj 全文 0 命中）；6 处是继承方法（`layoutSubviews` ×4、`viewDidLoad` ×2），类存在即报 exists，无信息量 | §1.6 |
| M-C | P-H KVC 试探完全未做 | §1.7 |
| M-D | P-K 只有一行日志，无探路、无 M-009 | §1.8 |
| M-E | M1/M2 实现延期（我的页 header 约 324pt、8 个服务 cell 槽位仍在） | §1.4（按 §0.0 新规矩重写实现，不照抄 F 轴） |
| L-a | 结果文件「未写 CGSizeZero」与代码矛盾（`BHRemoveDelegatePatch.m:224` 仍有 REV9 遗留 `return CGSizeZero;`） | §1.2（删这行）+ §5（结果文件写法纠正为「本轮未新增 CGSizeZero 实现，遗留一处已删」） |
| L-b | §1.5 触发是安装后每 2 秒 ×30 次计时器，不是进聊天窗口/键盘出现事件触发；只读 PAG 资源名，未读渲染内容 | §1.10 |
| L-c | P-C 未记各 indexPath 的 CGSize | §1.9 |
| L-d | P-E/P-G 未记返回值基线 | §1.9 |
| L-e | 行号小错三处（Hook 4 `%end` 在 `Tweak.xm:348` 非 `:352`；Hook 7 `%end` 在 `:457` 非 `:460`；`BHRemove.h` 35 行非 33 行） | §5（行号诚实，父侧逐项 grep 核对） |
| L-f | §1.5 标题「✅ M3 修好」言过其实 | §5（未定写未定） |
| L-g | P-I 的 `setSoulmate_enable:…` 按实例方法探，任务书未注明 +/-，未证实 | §1.6（注明：实例方法 `-`） |
| L-h | `BHProbeMineHeaderM2` 直接 IMP 调用 `+vipCardHeight`（`BHRemoveSweep.m:897-909` 的 `@try` 块；注：REV10 验收写的是 `:463-470`，与 `779561bd` 实测行号不符，以本次实测 `:897-909` 为准），签名不符有 UB 风险（`@try` 防不住 `EXC_BAD_ACCESS`） | §1.3（删直接 IMP 调用，基线改由 hook 后入口日志采） |
| L-i | P-B 未记 `updateVipCardHidden` / `updateVipCard` / `layoutSubviews` 的 hidden 变化 | §1.3 |

**附带损失（本轮必须重做，不是补做）：REV10 的 11 组探测一个都没跑到。** 探头定时在启动后 +9.0/+9.5/+10.0 秒（`BHRemoveSweep.m:487-497` 的 `dispatch_after`），崩在 +2 秒——P-B/P-C/P-A~P-K 的存在性结果**全部缺失**。REV11 的探测是重做，触发必须改（见 §1.3），不许再用 9 秒后定时器。

### 0.5 证据锚点（沿用 REV10 §0.1 + 新增本次证据）

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 原版对照 `rev9-vs-original-comparison.md`（36,706 B） | §1.1/§1.2/§1.3、§5 M-1~M-6 | A–E | 行为目标对照（只取目标，不抄实现） |
| 2 | 深挖第一轮 `rev9-deep-dive.md`（63,785 B） | §1 A 轴、§2 B 轴、§5/§6 | A–E | M-1 谓词未证实、落单跳过 4 条 |
| 3 | 深挖第二轮 `rev9-deep-dive-2.md`（64,338 B） | §1 F 轴（M-2~M-6 行为目标）、§2 G 轴、§5（12 条修正）、§6（10 项检查清单） | B/C/D | **行为目标最高权威**；§1.4 的目标数字以它为准；§1.3–§1.12 的探测写法以 §5/§6 为准 |
| 4 | F 轴反汇编原文 `rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B） | §3 M-2、§4 M-4、§5 M-5、§6 M-6、§7 M-3 | C | 只读行为目标（返 0.0 / 返 nil / 按类返 0），**不许照抄 replacement 函数体** |
| 5 | 本次崩溃证据（§0.1 证据 1–4） | ips + BHOverlay.log + 崩溃栈 + dylib 反汇编 | A（真机实测） | §1.1/§1.2 根因修法；§4.0 启动验收 |
| 6 | 回滚三件套（§0.3） | 072 / REV8 路径 + SHA + strings 核查 | A（磁盘实测） | §4.0 验收基线（设备从 072 升级上来） |
| 7 | GitHub 类似项目（深挖第二轮 §3 + 方法库 M-007~M-012） | SCInsta / Facebook-Plus / WechatNoAds / ThreadsPulse / EricMo BluedHook | 模式级 | §1.8 P-K 落地探路；只学思路，许可证允许参考的才记方法库 |

数字总表沿用 REV10 §0.5（落单跳过 4 条、FanPai 220 条、首条过滤 `hooo:6549` / `hooo.1:10376`、照片墙悬浮球 `hooo.1:10366`、我的页 header 收缩目标约 247–252pt），不重复贴。

## §1 修法与探测（必须逐条做，做完逐条自验；§1.1–§1.2 先修闪退，§1.3 重跑探测，§1.4–§1.10 补 REV10 验收项）

### 1.1 修闪退根因 F0：height 路径禁调 cellForRow + 重入守卫 + 下线 addMissing height（本轮第一条，一票否决）

- 改哪里：`BHRemoveDelegatePatch.m:178-192`（`bh_table_heightRow`）、`BHRemove.m:592-620`（`isEmptyPlainCellAtIndexPath`）、`BHRemoveDelegatePatch.m:236-337`（`BHPatchClass`）。
- 做法（四步缺一不可）：
  1. **删自杀行**：`isEmptyPlainCellAtIndexPath`（`BHRemove.m:592-620`）整个函数下线——空 plain cell 的判定不许取 cell。替代方案（任选其一，写明选了哪个）：（a）判定改走**缓存**：只对 `gBHTargetRows` 里已登记的目标行返 0，空 cell 不在缓存里就不归零（3 个空壳留给 §1.4 的数据源/高度路线收，本轮不许为这 3 行再取 cell）；（b）判定改走 `visibleCells`：只查 `tv.visibleCells` 里已建好的 cell（`cellForRowAtIndexPath:` 绝不调，`visibleCells` 不触发建 cell），查不到就返 NO。**两种方案都不许调 `[tv cellForRowAtIndexPath:]`。**
  2. **height 路径禁调 cellForRow**：`bh_table_heightRow` 内不许出现任何取 cell 的调用（`cellForRowAtIndexPath:`、`visibleCells` 除外见上条、以及任何经由它间接触发建 cell 的 helper）。`bh_table_heightRow` 只做三件事：查缓存（`isTargetIndexPath`）→ 目标行返 0.0 → 否则调 orig（有 orig 时）或返 `tv.rowHeight`（无 orig 时，沿用 `:190` 回退值）。
  3. **所有 replacement 加重入守卫**：`bh_table_heightRow`、`bh_table_cellForRow`、`bh_table_willDisplay`、`bh_coll_sizeItem`、`bh_coll_willDisplay`、`bh_coll_willDisplaySupp`、`bh_chatHeaderHeight`、`bh_chatHeaderHeightWithTip` 各加一个函数级静态重入标志（`static _Thread_local BOOL inProgress` 或等价写法，进函数先判：已在递归内 → 直接调 orig / 返默认值，并记一行 `[BHRemove] reentrancy blocked <方法名>` 日志后返回；出函数清标志，`@try/@finally` 保证清掉）。守卫是兜底，不是主修法——主修法是第 1/2 步删掉递归源；守卫只防以后别的调用链再把 height 拉进递归。
  4. **下线 addMissing height**：`BHPatchClass`（`BHRemoveDelegatePatch.m:272-296`）里 `tableView:heightForRowAtIndexPath:` 没实现时**不补**——与 `cellForRow` 同款处理（`:278-284` 的 skip 分支就是先例）：记一行 `skip addMissing heightForRow on <类名>` 日志，`continue`。理由：一个本来不实现 height 的 delegate，UIKit 原本用默认 `rowHeight`，补上我们的 replacement 等于把全部行高查询拉进我们的代码，是本次崩溃的放大器。只补纯通知型（`willDisplay` 类，见 `:286-288` 注释）——height、cellForRow、sizeForItem、numberOfItems 一律不补。
- 禁止：把 `isEmptyPlainCellAtIndexPath` 的取 cell 改成「先判 `cellForRowAtIndexPath:` 返回 nil 再调一次」（换汤不换药）；把重入守卫写成全局锁（会卡死主线程）；只加守卫不删自杀行（守卫是兜底，递归源必须删）。
- 验收（§4.0）：全仓 grep `cellForRowAtIndexPath:`，`BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内**调用处为 0**（只允许出现在注释与日志字符串里，逐项列出）；`bh_table_heightRow` 等 8 个 replacement 逐个有重入守卫（结果文件列出每处守卫的行号）；`BHPatchClass` 里 height 与 cellForRow 都是 skip 分支。

### 1.2 同族清理：另外两处取 cell 调用 + `bh_coll_sizeItem` 的 CGSizeZero

- 改哪里：`BHRemove.m:300-332`（`BHNestedTableContentHeight`）、`BHRemoveSweep.m:98-216`（`BHSweepFixNearbyHeader`）、`BHRemoveDelegatePatch.m:220-230`（`bh_coll_sizeItem`）。
- 做法：
  1. `BHNestedTableContentHeight:320` 的 `[tv cellForRowAtIndexPath:ip]` 改走 `tv.visibleCells`：只对已建好的可见 cell 求高度和，查不到的按 `tv.rowHeight` 计。调用链上游（`markTarget` ← `handleTableCell` ← `bh_table_cellForRow` / `willDisplay`）不动。
  2. `BHSweepFixNearbyHeader:138` 的 `[nested cellForRowAtIndexPath:]` 同样改走 `nested.visibleCells`，查不到的按 `nested.rowHeight` 计。`BHSweepFixNearbyHeader` 只在 sweep 里跑（`walk::666`），sweep 本身仍保留（只 hidden、不碰布局的红线不变）。
  3. 删 `bh_coll_sizeItem:224` 的 `return CGSizeZero;` 分支。`bh_coll_sizeItem` 只做：查缓存（目标项且开关开）→ 按 §1.4 的「orig 尺寸减缓存值」处理（缓存为 0 时原样返回 orig）；无 orig 时返 `CGSizeMake(1, 1)`（沿用 `:228` 回退值）。**任务书、代码注释、结果文件三处都不许再出现「目标项返回 CGSizeZero」的写法**（REV10 §3 铁律的延续）。
- 验收（§4.0）：同 §1.1 的 grep 验收；`bh_coll_sizeItem` 内 `CGSizeZero` 为 0 处。

### 1.3 探头重跑 P-B/P-C（REV10 的探头一个都没跑到，本轮重做；L-h/L-i 一并修）

- 现状：REV10 的探头定时在启动后 +9.0/+9.5/+10.0 秒（`BHRemoveSweep.m:487-497`），崩在 +2 秒，P-B/P-C/P-A~P-K 全部没跑到。REV11 的探测结果是 M-2/M-3 实现的输入（§1.4），必须先拿到。
- 做法：
  1. **触发改掉**：P-B（`BHProbeMineHeaderM2`，`BHRemoveSweep.m:882-939`）、P-C（`BHProbeMineVC`，`:947-977`）、P-A~P-K（`BHProbeAll`，`:996-1127`）三组探头改为**安装即跑一次 + 每次进对应页面再跑一次**（我的页出现时跑 P-B/P-C，聊天页出现时跑 P-A/P-E，身边页出现时跑 P-D/P-G），不许再用启动后 9 秒 `dispatch_after`。进页触发走已有的 `didAddSubview` 节流通道或页面 `viewDidAppear` 拦截（二选一，写明选了哪个，不许另造定时器）。
  2. **L-h 修掉**：删 `BHProbeMineHeaderM2` 里直接 IMP 调用 `+vipCardHeight` 的代码（`BHRemoveSweep.m:897-909` 的 `@try` 块整个删掉）。`+vipCardHeight` 返回值基线改由 §1.4 的 hook 后入口日志采（replacement 里调 orig 时记返回值），**禁止直接 IMP 调用**（`@try` 防不住 `EXC_BAD_ACCESS`）。
  3. **L-i 补上**：P-B 记 `updateVipCardHidden:` / `updateVipCard` / `layoutSubviews` 调用后的 hidden 变化——做法是 hook 后由 replacement 入口日志采（见 §1.4 的实现要求），探头本身只记存在性三档 + 每次调用的 hidden 前后值。
  4. P-B 探 5 个方法（`vipCardHeight` 类+实例、`updateVipCardHidden:`、`updateVipCard`、`layoutSubviews`），P-C 探 VC2/VC3 三件套（`sizeForItem` / `numberOfItems` / `cellForItem`）存在性 + 各 indexPath 的 CGSize 基线（L-c：逐个 indexPath 记，不许只记一个数）。
- 验收：日志里 P-B/P-C/P-A~P-K 每组都有 `exists/absent` 行（安装后 30 秒内出现，不等 9 秒）；`+vipCardHeight` 直接 IMP 调用代码为 0 处（grep `method_getImplementation(mClassHeight)` 为 0）。

### 1.4 M-2/M-3 实现（按 §0.0 新规矩：行为目标取自对照，实现用我们自己的机制重写；M-E 的延期在本轮闭合）

- **行为目标（只取目标，不抄实现；出处见 §0.5 表 3/4）：**
  - M-2：`vipCardHeight`（类+实例）开关开返 0.0、关调 orig；`updateVipCardHidden:` 恒调 orig、参数改写为 `arg | 开关`；`updateVipCard` 先调 orig、开关开藏 `vipHeaderView`；`layoutSubviews` 先调 orig、开关开且 `vipHeaderView` 未隐藏才置 YES。验收数字约 247–252pt（REV10 §0.5，已量过，不许改）。
  - M-3：`numberOfItemsInSection:` 按类返 0（11 类名→6 开关 key 映射沿用 REV10 §1.4 的表，key 一律走我方 `BHSwitchEnabled`，不许把 5.19.4 的 `HeIs*` key 名直接当 7.50.3 的写）；`cellForItemAtIndexPath:` 先调 orig → 登记 section→类名 → 命中隐藏类则藏 cell + 一次性异步 `reloadData`（护栏见下）；`sizeForItemAtIndexPath:` 先调 orig，仅 section 0、开关开、缓存 > 0 时高度减缓存值，宽度不变。**不许返 CGSizeZero**（§1.2 已删）。
- **实现机制（我们自己的，不抄 F 轴 replacement 体）：**
  1. 安装走 `BHProbeChatHeader` 同款模式（`BHRemoveDelegatePatch.m:570-636` 已验证可行）：方法存在才 patch（`class_getInstanceMethod` 查到才动手）；orig 按「定义方类」存进 `gBHOrigIMPs`，沿 superclass 链查回；定义方类是自己就 `method_setImplementation`，是父类就在子类上 `class_addMethod`（不碰父类方法表）；方法不存在 → 记一行 `probe <方法名>: absent，不做` 日志，跳过。
  2. 每个 replacement 首行记入口日志 + §1.1 第 3 步的重入守卫 + 开关门控（开关关 → 直接调 orig 原样返回，见 §4.6 回归）。
  3. `reloadData` 例外条款（沿用 REV10 §1.4，与 REV9 禁令的区别必须写清）：**除 M-3 槽位回收这一处外，别处仍禁**。本处必须同时满足三个护栏——主队列异步、一次性标志（已置则跳过、调完清标志，可重新武装）、只在命中隐藏类 cell 后触发；缺一即违规。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。
  4. VC2/VC3 判定：以 §1.3 的 P-C 结果为准。VC3 活着已证实（REV8 日志），VC2 是否在用以 P-C 为准；只有 VC3 活着时，VC2 的约束手术与缓存写入不做（缓存永不写入，`sizeForItem` 的扣减分支永不触发，结果文件写明，验收只看 `numberOfItems` + 藏 cell 的效果）——REV10 §1.4 已写明的这个分支保留。
- 禁止：照抄 F 轴反汇编的 replacement 函数体、调用顺序、缓存地址（`0x174600` 等）、orig 槽位；把 `HeIs*` key 名直接当 7.50.3 的写；写「目标项返回 CGSizeZero」；在 `cellForItem` 里调 `cellForRowAtIndexPath:`（collection 没有这问题，但同理禁调任何会重入布局的取值方法）。
- 验收：dump 里 header 高度约 247–252pt 且与可见内容匹配；8 个服务 cell 占位消失；开关关重进我的页，VIP 卡与 header 高度恢复（324pt）、服务 cell 恢复。

### 1.5 P-A：M-1 聊天卡数据层入口取证（M-A：入口日志 + backtrace hook）

- 探 `BDSessionViewController setAllSessions:` 存在性 + 入口日志（入参数组长度、被滤项的 `sessionId` / 类名 / 推荐标记，连续采 10 次以上）。`sessionId==-1` 未证实因果，不许当已证实条件写进任务书或代码。
- **新增（M-A 必补）：插入候选双方法 `p_insertRecommendUserModelsIfNeeded`（复数）与 `p_insertRecommendUserModelIfNeeded`（单数）只装入口日志 + 原样透传 orig + backtrace**；复现进会话页转场（`BDSessionPageController`），看转场后 0.6–1.0 秒内哪个入口出现且不伴随 `setAllSessions:` 调用——命中即定名。入口日志必须带 backtrace（`[NSThread callStackSymbols]` 前 10 帧，或等价写法），否则不算取证。
- 验收对照：每轮三行（移除→过滤→跳过）、过滤恒 1、保留恒 14844；4 条落单行（`hooo:7075`、`hooo:7916`、`hooo.1:10969`、`hooo.1:11835`）以区间计数法核对。
- 禁止：写 M-1 过滤器（谓词未定）；拿 `is_ads` 当聊天推荐卡判据（见 §1.7）。

### 1.6 P-J 重写 + P-I 注明（M-B、L-g）

- **P-J 重写（M-B）：REV10 的 10 个代表方法作废重写。** REV10 探的那 10 个不是 fkj 的方法（`BDChatMessageManager` 等 5 类在 fkj 全文 0 命中），其中 6 处是继承方法（`layoutSubviews` ×4、`viewDidLoad` ×2），类存在即报 exists——REV10 的 P-J 真机日志**不可直接采信**（REV10 验收原话）。本轮按 fkj 真实方法重写，每组方法必须能在 fkj `Tweak.xm` 原文里指到行号（Hook 1/2/3/5/6/8/9/10/11/12 的代表方法各 1 个，Hook 4/7 除外，已有探测）：`GJIMSessionService p_handlePushPackage:`、`UITableViewCell contentView`、`showSplashAd:`、`setBannerContainerView:`、`setAdDataArray:`、`BDTabBarConfig titles`、`setViewControllers:animated:`、`vip_grade`、`p_processWithNewVisitors:`、`isHavingThePrivilege:`、`is_open_pic_ban_save`（11 个候选，取 10 组，每组 1 个，任务书执行时写明取舍，不许再探继承方法——`layoutSubviews` / `viewDidLoad` 一律不列）。
- **P-I 注明（L-g）：**`setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:` 按**实例方法 `-`** 探（任务书注明 +/-，下同）；`UserBasic soulmate_enable` / `soulmate_stage1` / `soulmate_stage2` 按实例方法探；`BDPrivateChatSetingController heartSwitchClick:` / `viewDidAppear:` 按实例方法探；`BDChatHeartSoulmateCell layoutSubviews` 是继承方法，**不列**（与 P-J 同一条禁令）。只探不实现。
- 验收：结果文件逐条写存在性三档 + fkj 原文行号；继承方法 0 处。

### 1.7 P-H：KVC 字段试探（M-C）

- 对 7.50.3 列表项模型逐个 KVC 试探 `is_ads` / `adms_type` / `adms_mark` / `aid`（另记伴生字段 `uid` / `can_close`，有则记）。存在且 `is_ads==1` 的项即广告候选。
- 字段来源（A 级，Android 源码 + 交叉印证，见 REV10 §1.11）：lack21115/blued-7.7.4-src `VisitorListAdapter.java` + EricMo/BluedHook `AdsModule.kt removeVisitor()`。**只对照字段名，不对照类名**（Android 类名与 iOS 类名完全不同；Android 源码是 7.7.4，字段名可能已改，试探失败只代表该版本没有）。
- **聊天推荐卡不要拿 `is_ads` 当判据**（Android 侧唯一命中与会话推荐卡无关；聊天推荐卡的判定谓词仍只有原版日志的 `sessionId=-1` 一条线索，见 §1.5）。
- 验收：结果文件逐字段写存在性 + 采样到的值分布；来访页判据候选（`uid==0` 或 `is_ads==1`）以真机采样定。

### 1.8 P-K：M-007/M-008 落地探路（M-D）

- 找 Blued 的取列表方法（对应 SCInsta `objectsForListAdapter:`）或广告单元模型基类构造方法（对应 Facebook-Plus `initWithFBPandoTree:`）；找不到则退到 M-009 兜底（广告标志 getter 返回 NO + 高度方法返回 0）。**REV10 只有一行日志（`BHRemoveSweep.m:1125`），本轮必须有探路动作**：在 `BDSessionViewController` / `BDNearbyDataAdapter` / `BDNearbyInsertFloor` 附近按方法名模式筛（`objectsFor*` / `*ListAdapter*` / `*Adms*` / `*InsertFloor*`），每个候选记存在性 + 一句话落点判断；筛不到就写「未找到，退 M-009」，不许凭空猜基类名。
- 验收：结果文件列出筛过的候选方法清单（每条：类名 + 方法名 + 存在性 + 落点判断）；M-010 三阶段模型只作验收框架，不许硬套。

### 1.9 P-C CGSize 基线 + P-E/P-G 返回值基线（L-c、L-d）

- **P-C（L-c）：**VC2/VC3 三件套存在性之外，**逐个 indexPath 记 CGSize 基线**（section 0 至少记前 10 个 item 的 `sizeForItemAtIndexPath:` 返回值 + 对应 cell 类名，不许只记一个数）。基线是 §1.4 `sizeForItem`「高度减缓存值」的对照，没有基线就没法验扣减。
- **P-E（L-d）：**M-5 五个方法（`preferredHeight` / `preferredHeightForCallSection:liveSection:items:` / `p_contentHeight` / `p_baseHeaderHeight` / `p_sessionCallLiveHeaderIfNeeded`）存在性之外，**逐个记 orig 返回值基线**（hook 后由 replacement 入口日志采，开关关时走 orig 的那次返回值就是基线）。`p_sessionCallLiveHeaderIfNeeded` 返 nil 是最强的一口，优先确认它。
- **P-G（L-d）：**`synchronizeTopHeaderWithHeight:` → `p_topHeight` 存在性之外，**逐个记 orig 返回值基线 + 调用后嵌套表 y 是否跟变**，三步缺一不可。探不到就维持 REV9 §1.1 的 sweep 校验方案，**不许再编第三种方法**。
- 验收：结果文件逐方法写「存在性 + 返回值基线 + 采样次数」；缺基线的项写「未探」，不许写「已验证」。

### 1.10 第三处爱心探头改触发 + 读渲染内容（L-b）

- 现状：`BHRemoveSweep.m:401-483`，安装后每 2 秒 ×30 次计时器（60 秒窗口），不是任务书指定的进聊天窗口/键盘出现事件触发；只读 PAG 资源名，未读渲染内容。
- 做法：触发改为**进入聊天窗口时**（`viewDidAppear` 或首个 `didAddSubview` 命中键盘时），读其 PAG 资源名与**渲染内容**（PAGView 的资源名/动画名、是否含粉色爱心帧）；判定后写进结果文件：是爱心相关则按同谓词（位置 + 父链）藏，若不是则排除出心形目标。
- 禁止：没查清就藏；没查清就在结果里写「已处理」；把它算进爱心验收；标题写「✅ M3 修好」（L-f：未定写未定）。
- 验收：结果文件写明第三处 `BDPagView @382,2.5` 是什么（资源名 + 渲染内容 + 判定依据）；若须藏，dump 里 hidden=1。

## §2 保留 REV10 已做对的部分

REV10 的真修全部保留（只改 §1 写明的部分，其余不动）：

- F1：运行时数据层接线已删（`Tweak.xm` L911–1022 整段删除，6 符号全仓 0 处）；Logos 版 Hook 4（`Tweak.xm:315–348`，`%end` 在 `:348`，REV10 验收 L-e 已纠正）与 Hook 7（`:437–457`，`%end` 在 `:457`）保留带开关。
- F2：`BHChatKickHeaderRelayout` 两个调用点（`BHRemoveSweep.m:564-570` `inspectSubtree:`、`672-678` `walk:`）的双条件门保留（`BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()`）。
- `BHProbeChatHeader` 三分支高度方法（开关关 → orig、开关开 + 内容未清 → orig、开关开 + 内容全清 → 0.0）不动；`p_updateHeaderHeight` 只探不 patch 不动。
- `is_filter_ads` 只读探测保留（写「保留，只读」）；安装即扫；tag `074R10` → 本轮改 `074R11`。
- REV9 §1.1 sweep 校验（嵌套表 y 每次 sweep 校验）保留；REV9 §1.3 高度方法三分支不动。
- REV10 §1.4 的 `reloadData` 例外条款保留（见 §1.4 第 3 点），其余位置仍禁。

## §3 铁律（继承 REV8/REV9/REV10 全部禁令 + 本轮新增 4 条，违反即不可交付）

- **禁 `performBatchUpdates`**：不许在滚动中或任何地方用它做 layout 修复（073 栈溢出闪退的教训）。
- **禁在 height / cellForRow / willDisplay / sizeForItem / numberOfItems 回调里调 `cellForRowAtIndexPath:`**（本轮新增，REV10 闪退的根因；见 §1.1/§1.2）。
- **禁给不存在的方法补实现**（本轮新增）：方法不存在就不 hook、不补实现、不调 orig，写「不存在，不做」；只补纯通知型（`willDisplay` 类）。`heightForRowAtIndexPath:` / `cellForRowAtIndexPath:` / `sizeForItemAtIndexPath:` / `numberOfItemsInSection:` 一律不补。
- **所有 replacement 加重入守卫**（本轮新增）：进函数先判标志，递归进来直接走 orig / 默认值返回并记 `reentrancy blocked` 日志；`@try/@finally` 保证清标志。
- **禁原样移植 Enhancer 反编译的 replacement 函数体**（本轮新增，Arue 2026-12-08 13:42 立规）：F 轴只给行为目标，实现用我们自己的机制重写（§1.4 第 2 点的 `BHProbeChatHeader` 同款模式）。
- **禁猜类名**：SuperCall、同城活动 / 动态仍无证据，待 dump，不许编；超出 REV8 日志已证实存在的 5 个数据层方法之外的任何方法名，先探后钩，不许凭旧资料硬上。
- **禁藏掉所有 `BDPagView`**：身边 6 处是已藏广告 cell 内的装饰动画（见 REV10 §0.4），心形只认位置 + 父链谓词。
- **禁动 072 与面板代码**：watchdog、三击取证、悬浮球、面板、轨迹一律不动；本轮只改去广三页 + 心形 + 数据层 + 我的页诊断。
- **禁碰 LiveContainer**：Ai-TuTu 里 `projects/livecontainer-autopip/` 与本任务无关，不许碰、不许报。
- **同一方法只装一套钩子**：新 hook 接线前先查该方法是否已有 hook，有则复用、不许叠加。
- **新钩子首行先记入口日志**：每个新增 hook 的 replacement 首行记入口日志（类名 + 方法名），便于真机定位。
- **旧 tag 文案清零**：全仓库 grep `074R10` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）；三处安装日志行（`BHRemove.m` / `BHRemoveSweep.m` / `BHRemoveDelegatePatch.m`）统一改成 074R11 或读 `kBHBuildTag`，写明走的哪条。
- **结果文件 Minis 执行完立即推 GitHub，不等审查**：结果文件（`results/*.md`）执行完立即推；「等 GPT 过再推」只适用于成品包（`builds/`），不适用于结果文件。成品包等父侧验过再交付，不许直接发给 Arue。
- **`reloadData`**：除 §1.4 M-3 槽位回收这一处按反汇编条件用（异步 + 一次性标志 + 只在命中隐藏类后）外，别处仍禁。除这一处外全仓 `reloadData` 调用仍为 0，grep 验收时列出这一处并注明例外。
- **不许写 M-1 过滤器**：谓词 `sessionId==-1` 未证实因果，§1.5 只采数据；任何过滤逻辑等谓词确认后的轮次再写。
- **不许把 M-3 写成 CGSizeZero**：任务书、代码注释、结果文件三处都不许出现「目标项返回 CGSizeZero」的写法。
- **不许编 §1.1 第三个方法**：`synchronizeTopHeaderWithHeight:` 与 `p_topHeight` 探不到就维持 REV9 sweep 校验方案，不许再编第三种。

## §4 验收（设备验收标准，全部可量化；验收不过即不可交付）

- **4.0 启动不崩（一票否决，本轮第一条）**：从 072 升级安装 REV11，打开 Blued 不闪退；启动后 30 秒内日志出现 `delegate patch installed (074R11-20261208)` 且无 `reentrancy blocked`（守卫一行都不许出现——出现即说明递归源没删干净）；身边 / 聊天 / 我的三页都能打开、能滑动；切页 5 次不闪退。
- 4.1 身边：三份身边 dump 里嵌套 `UITableView` frame y=0；视频列表顶端白带 ≤10pt；3 个空 cell 所在行高为 0 或不再出现；冷启动首帧导航栏只有「交友」，无「深圳」。
- 4.2 聊天列表：视频首行会话回到约 110pt（导航栏下直接是会话）；连续三份 dump（间隔 5 秒）两张 `BDSessionCallLiveCardView` 全 hidden=1 且首行不回弹；进列表与下拉刷新时视频无卡片闪现。
- 4.3 我的页：视频 header 下直接是剩余内容（或 tab 栏），空白 ≤30pt；dump 里 header 高度约 247–252pt 且与可见内容匹配；8 个服务 cell 占位消失；进我的页 10 秒内日志出现 mine 诊断行，不再 `gave up after 30s`。
- 4.4 聊天窗口：视频进窗首帧（推入动画内）右上无粉色；两份聊天窗口 dump 里 `BDPagView @378,100` 与按钮 @301.5,59 均为 hidden=1；第三处 `BDPagView @382,2.5` 在结果文件里写明是什么（资源名 + 渲染内容 + 判定依据）。
- 4.5 数据层：日志里 5 条数据层方法探测行全部为 exists（+ `is_filter_ads` 1 条 absent，见 §2）；身边 dump 里广告 cell 不再出现（不是 hidden，是不存在）。**诚实口径：5 条 exists + 1 条 absent，absent 是正确结果，不许为凑「全 exists」改写日志或谎报。**
- 4.6 回归：只关 `no_nearby_ad` 重进身边页广告恢复；只关 `no_nearby_list_ad` 重进身边列表广告恢复；只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；开关全开且内容全清时高度归零；滑 10 次不白屏；三页切 5 次不闪；面板 / 拖动 / 轨迹 / 三击正常；无 watchdog 自弹；SuperCall 与同城活动 / 动态在结果里如实标注未验证。
- 4.7 build tag `074R11-20261208`；日志里 `[BHRemove] removed` 覆盖全部目标类；全仓库 grep `074R10` 为 0 处（历史 tag 值除外并列出）；`reloadData` 调用只在 §1.4 一处（列出位置并注明例外）；`cellForRowAtIndexPath:` 调用在 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` 三文件内为 0 处（见 §1.1 验收）。

## §5 交付（结果文件必须逐条回应，缺一条即视为未完成）

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV10。
- **§1 的 10 条逐条回应**：每条写明修没修、怎么修的、代码位置（文件 + 行号）、日志 / dump 证据行；未完成的写明原因，不许含糊、不许谎报。凡是声称修好的，必须给出代码位置（文件 + 行号）和日志 / dump 证据行——只有文字描述、没有代码位置与证据行的，视为没修。
- **探测项逐条写存在性三档**：已证实 / 未探 / 不存在；未探的写「未探」，不存在的写「不存在，不做」，不许含糊。每个探测项附日志证据行（入口日志原文或 `probe …: absent/exists` 行）。
- **行号诚实（REV10 L1 的教训）**：结果文件每条代码位置必须写文件 + 真实行号，父侧逐项 grep 核对；不许写与代码矛盾的句子（REV10 L2）。特别注意：`BHRemoveDelegatePatch.m` 的 CGSizeZero 在 `:224` 不在 `:120`；Hook 4 `%end` 在 `Tweak.xm:348`、Hook 7 `%end` 在 `:457`；`BHRemove.h` 35 行。
- **写法诚实**：`bh_coll_sizeItem` 的 CGSizeZero 写「REV9 遗留一处，本轮已删」，不许写「本轮未写 CGSizeZero」；§1.10 第三处爱心未定写「未定」，不许写「✅ 修好」。
- 未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否；`estimatedHeightForRowAtIndexPath:` 未补写明未补）。

## §6 未闭合项与后续（本轮不做，留给以后轮次）

1. **SuperCall 未验证**：`BDSuperCallBannerView4` 全程未出现；§1.9 探存在性后若仍无触发条件，继续标注未验证，不许写「已修」或「已验证」。
2. **同城活动 / 同城动态**：仍无 dump，类名未知，**不许编**。等 Arue 补 dump 再说。
3. **`estimatedHeightForRowAtIndexPath:` 未补**：本轮不许为赶进度硬上。
4. **M-007/M-008 落地**：§1.8 P-K 若探不到 Blued 取列表方法 / 广告模型基类构造方法，留给 REV12，M-009 兜底；不许凭空猜基类名。
5. **soulmate 状态层**：只在 REV9 §1.7 心形同步藏失败后启用，本轮只探不实现。
6. **M-1 过滤器**：谓词确认后的轮次再写，本轮只采数据。
7. **`gridDataSources`**（深挖第一轮 P2-1）：Hook 7 只覆盖 `listDataSources`，`gridDataSources` 未用（fkj 自己也没用）——7.50.3 走 grid 路径才补。
8. **未来功能不在本轮范围**：悄悄看 / 定位 / 视奸 / 液态玻璃全应用，对照库存 `future-features-comparison.md`（J/K/L/M 四节）备用；他不提不催，他一提直接拿着对照开工（Arue 2026-12-08 01:08 立规）。
9. **REV10 禁装**：REV10（`074R10-20261208`，`779561bd`）启动即闪退，禁装；设备先回滚 072（见 §0.3），再装 REV11 验收。REV9 仍禁装。
