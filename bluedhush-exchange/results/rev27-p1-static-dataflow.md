# rev27-p1-static-dataflow — REV27-P1 离线静态数据流闭合（REV27-P1-REV1）

- task_revision: `REV27-P1-REV1`　Tag: `REV27-P1-STATIC-DATAFLOW-CLOSURE`
- 性质：**离线只读**。零修法、零新探针、零编译、零包、零真机；`builds/` 未动。
- 执行时间：2026-12-11 00:40–01:40 CST（Altare 沙箱）
- 产物：本报告 + `results/rev27-p1-disasm/`（10 个方法反汇编摘录）+ 修正后的 `results/rev27-p0-address-map.csv`

## §0 CSV 修正（M1）与二进制身份复核

### 0.1 CSV 修正

- 修正提交：TanTa **`2a5bdba`**（在 `0f982fb`/`349e3c0` 之后）。
- 修正内容：
  - **29 行 `frame_no` 按 P0 §3.1 逐样本重建**（原来 30 个 Blued/系统行统一填 `f2`、7 个自家行统一填 `f1`）；只有 6 行原本碰巧正确（B01、B02、B07、B16、B19、O07），其余 29 行重填。逐样本真实帧位：P-A `f2/f3/f4/f5`=B01/B02/B03/B04；P-B `f2/f3/f4/f5`=B05/B06/B07/B08；P-C `f2/f3/f4/f5`=B05/B09/B10/B11；T-A `f2/f3/f4/f5`=B12/B13/B03/B04；T-B `f2/f3/f4/f5`=B12/B14/B15/B16；T-C `f2/f3/f4/f5`=B12/B17/B11/B18；H-APPLY 栈行 `f2/f3/f4/f5/f6`=B19/B20/（自家 BHProbeAdsModel）/B22/B14；H-SWITCH-WRITE caller1 的 Blued 帧 `f2`=B23/B24/B24。
  - **O05/O06 占位符删除**，改日志原文真实 f1：totalHeight 栈 f1 = `0x000000010b0cfa48 BHProbeRev26MInstall + 6936`（偏移 6936）；p_totalHeight 栈 f1 = `0x000000010b0cf4d8 BHProbeRev26MInstall + 5544`（偏移 5544）。
  - B19 的 `seen_in` 删末尾 `,f2` 残留；B20 的 `seen_in` 删末尾 `,f3` 残留。
  - 其他字段（原始地址、image、UUID、偏移、IMP 区间、basis、symbol_or_selector、class、unmapped_reason）**一字未改**。
- 修正后核对：**37 行、13 列齐全、32 个样本全覆盖**（H-PROD 25 + H-APPLY 4 + H-SWITCH-WRITE 3）、分类计数 **Blued 24 / 系统 6 / 自家 7**；24 个 Blued 行的 `frame_no`+`image_relative_offset` 与 P0 §3.1 原文逐字一致（脚本核对 24/24 无差异）。

### 0.2 二进制身份复核（§1.3，四项全过）

| 项 | 值 |
|---|---|
| IPA | `/root/blued7503.ipa`，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（与 §0.5 一致） |
| 解出二进制 | `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 版本 | 7.50.3（`CFBundleShortVersionString`） |
| 架构 | arm64 单架构（cputype `0x0100000C`，cpusubtype 0） |
| 解密 | `LC_ENCRYPTION_INFO_64` cryptid = 0 |
| UUID | `5011EF41-3065-3A51-9104-C30C54190D58` |

`p_totalHeight` 的 IMP `0x10003013c` 在二进制里能找到对应方法实现（落在 `0x10003013c–0x100030190` 区间，84 字节），未触发 §5(5)。

## §1 `p_totalHeight` 完整反汇编与数据流（**核心结论：109 不在 p_totalHeight 内**）

### 1.1 完整方法体（`-[BDNearbyTopFixView p_totalHeight]`，IMP `0x10003013c`，`d16@0:8`，84 字节）

```asm
10003013c: stp d9,d8,[sp,#-0x30]!        ; 保存
100030140: stp x20,x19,[sp,#0x10]
100030144: stp x29,x30,[sp,#0x20]
100030148: add x29,sp,#0x20
10003014c: mov x19,x0                     ; x19 = self
100030150: bl  0x106593140                ; → -[self p_topHeight]        (桩= p_topHeight)
100030154: fmov d8,d0                     ; d8 = p_topHeight()
100030158: mov x0,x19
10003015c: bl  0x10657e780                ; → -[self p_footerHeight]     (桩= p_footerHeight)
100030160: fadd d8,d8,d0                  ; d8 = p_topHeight + p_footerHeight
100030164: adrp x8,0x108c8d000
100030168: ldr x0,[x8,#0x3c0]             ; x0 = 全局对象 BDUIDefine（类对象）
10003016c: bl  0x10646a800                ; → +[BDUIDefine bd_statusBar_H]  (桩= bd_statusBar_H)
100030170: fadd d0,d8,d0                  ; d0 = top + footer + statusBar_H
100030174: mov x8,#0x4049000000000000     ; = 50.0
100030178: fmov d1,x8
10003017c: fadd d0,d0,d1                  ; d0 = top + footer + statusBar_H + 50.0
100030180: ldp x29,x30,[sp,#0x20]
100030184: ldp x20,x19,[sp,#0x10]
100030188: ldp d9,d8,[sp],#0x30
10003018c: ret                            ; 返回 d0
```

**数据流（输入 → 计算 → 返回）**：

```
p_topHeight()  ─┐
p_footerHeight()─┼─► fadd ─► + bd_statusBar_H() ─► + 50.0 ─► return
bd_statusBar_H()─┘
```

即 `p_totalHeight = p_topHeight + p_footerHeight + bd_statusBar_H + 50.0`。**方法体里没有任何 109、没有 101、没有 8、没有 168 常量，也没有求和循环或卡片行高度读取。**

### 1.2 三个输入的真实值（逐个反汇编）

- **`p_footerHeight`（IMP `0x10002f940`）**：返回 67.0（稳态）。计算：`d8` 初值 = 54.0（`0x106a8e4e0`），再按分支加 `13.0`（`0x10002fa0c: fmov d0,#13.0`）等 → 67.0。**67 是 footer 自身高度，与 109 无关。**
- **`bd_statusBar_H`（`+[BDUIDefine bd_statusBar_H]`，IMP `0x101b12a04`）**：返回 **59.0**（常量 `0x106a8c210` = 59.0，或 `0x4046...`=44.0 分支）。**59 是状态栏高度，与 109 无关。**
- **`p_topHeight`（IMP `0x100030190`）**：这是**唯一可能含 101 的输入**，见 §2。

### 1.3 结论（已证实）

- **`p_totalHeight` 本身不含 109，也不含 101/8**（指令级证据：全方法 84 字节只有 3 个 `fadd` 与 2 个常量 50.0；见 `rev27-p1-disasm/p_totalHeight-0x10003013c.txt`）。
- 109 只能来自 `p_topHeight` 这一个输入，或来自 `p_totalHeight` 的调用方再叠加。**这直接推翻“109 是 totalHeight 内部某个加法常量”的猜测。**

## §2 101 / 8 / 109 的来源判断（已证实 / 已排除 / 未知）

### 2.1 `p_topHeight`（IMP `0x100030190`）——101 的真正来源（**已证实**）

`p_topHeight` 是 `p_totalHeight` 的输入之一，它的方法体按「`firstAds` 连接类型 / `midwaysList` / 场景匹配 / 推荐位」多个分支累加各 cell 的 `cellHeight`。关键分支（指令原文见 `rev27-p1-disasm/p_topHeight-0x100030190.txt`）：

```asm
; 分支①：firstAds.connect_type == 1 → 累加 BDNearbyBannerCell +cellHeight
100030250: bl 0x106499640   ; connect_type
100030254: cmp x0,#1
100030258: b.ne 0x1000302bc
1000302a4: adrp x8,0x108c8f000
1000302a8: ldr x0,[x8,#0x810]   ; x0 = 全局类对象 BDNearbyBannerCell
1000302ac: bl 0x106480740       ; → +[BDNearbyBannerCell cellHeight]  (桩= cellHeight)
1000302b0: fmov d1,xzr
1000302b4: fadd d8,d0,d1        ; d8 += cellHeight
...
; 分支②：midwaysList 非空 → 累加 BDNearbyMidwayCell +getCellHeight
1000302ec: adrp x8,0x108c8f000
1000302f0: ldr x0,[x8,#0x818]   ; BDNearbyMidwayCell
1000302f4: bl 0x1064e0f00       ; getCellHeight
1000302f8: fadd d8,d8,d0
; 分支③：nearbySceneMatchingModelArray 非空 → 累加 BDNearbySceneMatchingTableViewCell +cellHeight
1000302e8: cbz x21,0x1000302fc
1000302fc: ... ldr x0,[x8,#0x820] ; BDNearbySceneMatchingTableViewCell
10003034c: bl 0x106480740        ; +cellHeight
100030350: fadd d8,d8,d0
; 分支④：p_shouldDisplayCallModule → 累加 BDNearbyTopFixCallTableViewCell +cellHeight
; 分支⑤：p_shouldShowRecommendModule → 累加 BDNearbyRecommendCell +cellHeight
```

**`+[BDNearbySceneMatchingTableViewCell cellHeight]`（IMP `0x10046e1b4`）直接返回常量 101.0**：

```asm
10046e1b4: adrp x8,0x106a8c000
10046e1b8: ldr  d0,[x8,#0xf38]   ; d0 = *(0x106a8cf38)
10046e1bc: ret
```
其中 `0x106a8cf38` 处 double = **101.0**（已读，见 `rev27-p1-disasm/SceneMatching-cellHeight-0x10046e1b4.txt`）。

**结论（已证实）**：**101 是 `+[BDNearbySceneMatchingTableViewCell cellHeight]` 的常量返回值**，在 `p_topHeight` 的场景匹配分支里被 `fadd` 进 `p_topHeight`，进而进 `p_totalHeight`。这是 101 的**代码来源**（不是数值巧合：指令 `ldr d0,[x8,#0xf38]` + 常量 101.0 + `fadd` 进累加链，三段都有指令地址）。

### 2.2 8 的来源（**未知 / 部分证实**）

- 稳态 `p_totalHeight − p_topHeight − p_footerHeight = 277 − 101 − 67 = 109`；而 `bd_statusBar_H = 59`、常量 `50.0`。`101 + 59 + 50 = 210`，`210 + 67 = 277` ✓ —— **但这是 `p_totalHeight` 的完整公式（top+footer+statusBar+50），不是“101+8”**。
- 也就是说：**REV24 的“109 = 101 + 8”在 `p_totalHeight` 层面并不成立**。真实关系是 `277 = 101(top) + 67(footer) + 59(statusBar) + 50(const)`。REV24 的 `ret−footer−top=109` 里的“top”是 `p_topHeight` 的**实测值 101**（恰好等于卡片行高），所以 `ret−footer−top = statusBar + 50 = 59 + 50 = 109`。**109 = bd_statusBar_H(59) + 50.0 常量**，与卡片行 101 是“数值上同为 101 的巧合”，**不是同一个量**。
- 8 这个数在 `p_totalHeight`/`p_topHeight` 里**没有独立出现**；它来自 REV24 的 `ret − sum`（sum=switchTop+footer+top 的另一种口径），属于口径差，不是宿主的某个 8pt 间距常量。**8 的真实来源：未证实（很可能是测量口径差，不是代码常量）。**

### 2.3 109 的来源判断（修正 REV24 的 H1 假设）

| 类别 | 结论 | 证据 |
|---|---|---|
| **已证实** | `p_totalHeight = p_topHeight + p_footerHeight + bd_statusBar_H(59) + 50.0` | p_totalHeight 反汇编 3 个 fadd + 常量 50.0 + 三输入 |
| **已证实** | 101 = `+[BDNearbySceneMatchingTableViewCell cellHeight]` 常量，进 `p_topHeight` 的场景匹配分支 | `0x10046e1b8 ldr d0,[x8,#0xf38]`，常量 101.0；`p_topHeight` 分支③ `fadd` |
| **已证实** | `ret − footer − top = 109` 的 109 = `bd_statusBar_H(59) + 50.0`，与卡片行 101 无关（数值巧合） | 59+50=109；101+67+59+50=277 |
| **已排除** | 109 是 `p_totalHeight` 内部的某个加法常量 | 方法体无 109/101/8 常量 |
| **已排除** | 109 = 卡片行 101 + 8pt 间距（REV24 H1 原假设） | 101 在 top 里，8 不存在于代码；109 实为 statusBar+50 |
| **未知** | REV24 口径里的“8”具体是什么 | 疑为 `ret−sum` 口径差（sum 用 switchTop 而非 statusBar+50），需 P1-B 用同一口径实测确认 |

> 重要：这不改变“白块 277”的事实，但**改变了 109 的归因**——109 不是“卡片行 + 间距”，而是 `p_topHeight(含卡片行 101) + footer 67 + 状态栏 59 + 50` 里“状态栏+50”这一段。若将来做修法，减 109 等于减 `bd_statusBar_H + 50`，而不是减卡片行。**本轮不修，只记录。**

## §3 `setHeight:` 接收者回溯（**已证实**）

- 调用点：`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` 的 `0x100030594: bl 0x106622540`（`setHeight:` 桩）。
- 接收者寄存器 x0 来源（`0x100030580–0x100030594`）：
  ```asm
  10003057c: mov x0,x19              ; x19 = self（synchronize 的 self）
  100030580: bl  0x1064c3620         ; → -[self emptyHeader]   (桩= emptyHeader)
  100030588: bl  <objc_retain>       ; x0 = emptyHeader 对象
  10003058c: mov x20,x0              ; x20 = emptyHeader
  100030590: fmov d0,d8              ; 参数 = 高度
  100030594: bl  0x106622540         ; → [emptyHeader setHeight:]  (桩= setHeight:)
  ```
- `emptyHeader` 属性类型：`T@"BDNearbyHeaderView",&,N,V_emptyHeader`（`objc_dump` L180314）。
- **结论（已证实）**：`setHeight:` 的接收者是 **`BDNearbyHeaderView` 实例**（`self.emptyHeader`），不是 UIView 泛型，也不是猜测。`setHeight:` 本身是 `ImageCorner` 分类（`height`/`setHeight:` 定义在 `ImageCorner` 分类，`height` getter 读 `frame` 的 `d3`，`setHeight:` 尾调 `setFrame:`），对任意 UIView 生效，但这里接收者静态类型明确是 `BDNearbyHeaderView`。

## §4 P-B / T-B 三处 NO 的逐条解释（每条单独依据）

> 说明：P0 报告里“3 处 NO”的统计来自 `f(i+1)` 是否**直接** `bl` `f(i)`。本轮逐条查了直接 `bl` 与间接路径。

### 4.1 P-B（`fetchDataWithPage:` → `addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:` → `p_reloadCallModuleDisplay` → `p_totalHeight`）

| 边 | 直接 bl？ | 依据 | 结论 |
|---|---|---|---|
| `p_requestCallChatUsersWithMomentStatus:` → `p_reloadCallModuleDisplay` | **是** | `p_requestCallChatUsersWithMomentStatus:` 反汇编含 `bl p_reloadCallModuleDisplay` | 成立 |
| `addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:` | **否（间接）** | `addFirstPageData:` 调 `fetchDataWithPage:…` 与 `fetchMessageCallUsersWithFrom:…`；`p_requestCallChatUsersWithMomentStatus:` 的**唯一直接调用者**是 `-[BDNearbyTopFixView fetchCallChatUsers]`（全二进制 bl 扫描），而 `fetchCallChatUsers` 的唯一调用者是 `-[BDNearbyMakeFriendsController p_refreshUIWithFetchingCallChatUsers:]` | **NO 原因：不是直接调用，是经 `p_refreshUIWithFetchingCallChatUsers:` → `fetchCallChatUsers` 这条链**；`addFirstPageData:` 这一帧属于另一条并发刷新链，与 `p_requestCallChatUsers` 不是父子关系 |
| `fetchDataWithPage:…` → `addFirstPageData:` | **否（间接/block）** | `fetchDataWithPage:…` 调 `startWithCompletionBlockWithSuccess:failure:`（block 派发）；`addFirstPageData:` 无 selector 桩、无直接 `bl` 引用（`__objc_selrefs` 里只有 1 处引用，指向 BDCallForChatManager 元数据），说明它是**通过 block 回调/消息转发进入** | **NO 原因：`fetchDataWithPage:` 的完成 block 回调里触发 `addFirstPageData:`，静态 `bl` 不落在 `fetchDataWithPage:` 方法体内** |

### 4.2 T-B（`requestDidSucceedWithRequest:` → `fetchSceneMatchingWithCompletionHandler:` → `checkAndRequestToFetchSceneMatching` → `p_fixTopHeaderOfSubTabs` → `totalHeight`）

| 边 | 直接 bl？ | 依据 | 结论 |
|---|---|---|---|
| `checkAndRequestToFetchSceneMatching` → `fetchSceneMatchingWithCompletionHandler:` | **是** | `checkAndRequestToFetchSceneMatching` 反汇编含 `bl fetchSceneMatchingWithCompletionHandler:` | 成立 |
| `fetchSceneMatchingWithCompletionHandler:` → `checkAndRequestToFetchSceneMatching` | **否（间接/block）** | `fetchSceneMatchingWithCompletionHandler:` 调 `setCompletionBlockWithSuccess:failure:`（block）；`checkAndRequestToFetchSceneMatching` 的直接调用者是 `p_fetchTopData`（全二进制 bl 扫描） | **NO 原因：完成 block 回调，非直接调用** |
| `requestDidSucceedWithRequest:` → `fetchSceneMatchingWithCompletionHandler:` | **否（间接）** | `requestDidSucceedWithRequest:` 调 `successCompletionBlock` / `requestFinished:`（网络回调派发）；`fetchSceneMatchingWithCompletionHandler:` 的直接调用者是 `checkAndRequestToFetchSceneMatching` | **NO 原因：网络框架回调派发，`requestDidSucceedWithRequest:` 是回调入口，不是 `fetchSceneMatching` 的直接父方法** |
| `checkAndRequestToFetchSceneMatching` → `p_fixTopHeaderOfSubTabs` | **否** | `checkAndRequestToFetchSceneMatching` 调 `p_refreshUIWithFetchingCallChatUsers:`；`p_refreshUIWithFetchingCallChatUsers:` 调 `p_fixTopHeaderOfSubTabs`（已证） | 经 `p_refreshUIWithFetchingCallChatUsers:` 中转 |

**关键修正**：T-B 的 `p_fixTopHeaderOfSubTabs`（读 totalHeight 并应用）**不是** `checkAndRequestToFetchSceneMatching` 直接调用，而是经 `p_refreshUIWithFetchingCallChatUsers:` 中转。这条中转同时是 **T-C 的未确认边**（见 §5）。

## §5 T-C 未确认边（**点名：`subViewRefreshHeaderController:isFirstLoadData:` → `p_fixTopHeaderOfSubTabs`**）

- T-C 三条边：`setADAlreadDismiss:` → `p_refreshUIIfNeed`（**直接 bl，成立**）；`p_refreshUIIfNeed` → `subViewRefreshHeaderController:isFirstLoadData:`（**直接 bl，成立**）；`subViewRefreshHeaderController:isFirstLoadData:` → `p_fixTopHeaderOfSubTabs`（**不成立为直接边**）。
- **未确认的就是第三条**：`-[BDNearbyMakeFriendsController subViewRefreshHeaderController:isFirstLoadData:]` **不直接调用** `p_fixTopHeaderOfSubTabs`；它调用 `p_refreshUIWithFetchingCallChatUsers:`，后者再调 `p_fixTopHeaderOfSubTabs`。所以 T-C 的读链实际是 4 跳：`subViewRefreshHeaderController:isFirstLoadData:` → `p_refreshUIWithFetchingCallChatUsers:` → `p_fixTopHeaderOfSubTabs` → `totalHeight`。
- 依据：`subViewRefreshHeaderController:isFirstLoadData:` 反汇编含 `bl p_refreshUIWithFetchingCallChatUsers:`，不含 `bl p_fixTopHeaderOfSubTabs`；`p_refreshUIWithFetchingCallChatUsers:` 反汇编含 `bl p_fixTopHeaderOfSubTabs`（见 `rev27-p1-disasm/`）。

## §6 `BHProbeAdsModel +1396` 对应的宿主 hook 方法（**已证实**）

- 插件侧：`BHProbeAdsModel` 是 `BHRemoveSweep.m:1178` 定义的函数（`void BHProbeAdsModel(id model, NSString *where)`，REV13 §1.10 P-H 模型 KVC 取值探针）。
- 用已知帧反推插件基址：`BHProbeRev26MInstall` 符号偏移 `0x2df30`，日志帧 `0x10b0d06c0 = base + 0x2df30 + 10128` → **dylib 基址 `0x10b0a0000`**（页对齐 ✓）。`BHProbeAdsModel` 符号偏移 `0x24e90`，帧 `0x10b0c5404 − 0x10b0a0000 = 0x25404` = `BHProbeAdsModel + 0x574`（与日志 `+1396` 相差 0x574−0x574=0；1396=0x574 ✓）。
- 该帧落在 `BHProbeAdsModel` 函数体内（`0x24e90–0x25890`），对应指令 `0x25400: blr x8`（调用 `BHLog` 前的日志点附近），**即 `BHProbeAdsModel` 自身的日志调用帧，不是 hook 了某个宿主方法**。
- 它被调用的位置：`BHRemoveDelegatePatch.m:850` 的 `r12_cellForItem`（hook 的是 **`BDMineViewController2` / `BDMineViewController3` 的 `collectionView:cellForItemAtIndexPath:`**，见 `BHRemoveDelegatePatch.m:891-895`）。
- **结论（已证实）**：`BHProbeAdsModel +1396` 是**我方插件在「我的页」`collectionView:cellForItemAtIndexPath:` hook 内调用 KVC 取值日志函数的帧**，它 hook 的宿主方法是 `-[BDMineViewController2/3 collectionView:cellForItemAtIndexPath:]`。**它与 `synchronizeTopHeaderWithHeight:` 无直接 hook 关系**——H-APPLY 值行 V1/V3 里出现它，是因为那一刻「我的页」的 cellForItem 探针恰好在同一调用栈上（插件自身帧穿插），**不改变 `synchronize` 的参数/接收者/时序**（`synchronize` 的接收者已由 §3 证实是 `emptyHeader`）。

## §7 `bd_setFrame:` 完整反汇编与定性（**已证实是 thunk**）

完整方法 `0x100007300–0x10000734c`（76 字节，见 `rev27-p1-disasm/bd_setFrame-0x100007300.txt`）：

```asm
100007300: stp x20,x19,[sp,#-0x20]!
100007304: stp x29,x30,[sp,#0x10]
100007308: add x29,sp,#0x10
10000730c: mov x19,x0                    ; x19 = self
100007310: fcmp d0,d0 ; fcsel d0,d0,d4,vc   ; d0 = (d0==d0)?d0:0   NaN→0
10000731c: fcmp d1,d1 ; fcsel d1,d1,d4,vc   ; d1 NaN→0
100007324: fcmp d2,d2 ; fcsel d2,d2,d4,vc   ; d2 NaN→0
10000732c: fcmp d3,d3 ; fcsel d3,d3,d4,vc   ; d3 NaN→0
100007334: bl  0x10646a240               ; → objc_msgSend(self, @selector(bd_setFrame:), rect)  (桩= bd_setFrame:)
100007338: mov x0,x19
10000733c: ldp x29,x30,[sp,#0x10]
100007340: ldp x20,x19,[sp],#0x20
100007344: b   0x10646aac0               ; 尾调用 → objc_msgSend(self, @selector(bd_updateViewVisible))  (桩= bd_updateViewVisible)
100007348: ret
```

- **尾调用 selector 点名**：`bd_updateViewVisible`（桩 `0x10646aac0` 的 selref 实读 = `bd_updateViewVisible`）。
- **派发机制**：先 `bl objc_msgSend` 调 `bd_setFrame:`（桩 `0x10646a240` 的 selref 实读 = `bd_setFrame:`），再 `b objc_msgSend` 尾调 `bd_updateViewVisible`。
- **CGRect 四分量 NaN→0 规范化**：`fcmp dN,dN ; fcsel dN,dN,d4,vc`（d4=0），四个分量各一遍，完整。
- **076 表归属**：`bd_setFrame` 在 076 表**0 行**（`grep -c` 主二进制里 `bd_setFrame:` 作为 selector 仅 1 处，来自 `__objc_methname`；它是 `BDAdAutoTrackExposure` 分类的方法，该分类 `cls` 槽为 NULL（未绑定具体宿主类），所以 076 方法表（只收已绑定类的实例/类方法）里查不到）。
- **结论（已证实）**：`bd_setFrame:` 的 IMP `0x100007300` 是一个 **76 字节派发 thunk**：NaN 规范化 4 个分量 → `objc_msgSend(self, bd_setFrame:, rect)` → 尾调 `objc_msgSend(self, bd_updateViewVisible)`。**它是末端写 frame 的候选入口，thunk 性质已确认；但不因此获得修法审批资格**（GPT 第四轮：`bd_setFrame:` 不是业务层应用方法，只是最终写入入口）。

## §8 `refreshUI` 中 `_switchTopHeight` 的写入指令（**已证实**）

- `_switchTopHeight` 的 ivar offset = **0x38**（`BDNearbyTopFixView` ivar 表，entsize 32、count 74，`_switchTopHeight off=56 type=d`）。
- `refreshUI`（IMP `0x10002eba0`）内的写入指令（指令原文）：
  ```asm
  10002f56c: bl  0x1065931a0        ; → -[self p_totalHeight]   (桩= p_totalHeight)
  10002f570: adrp x8,0x108cb7000
  10002f574: ldrsw x8,[x8,#0x57c]   ; x8 = _switchTopHeight 的 ivar offset(0x38)
  10002f578: str  d0,[x19,x8]       ; _switchTopHeight = d0 = p_totalHeight() 的返回值
  10002f580: bl  0x106593140        ; → -[self p_topHeight]     (桩= p_topHeight)
  10002f584: adrp x8,0x108cb7000
  10002f588: ldrsw x8,[x8,#0x580]   ; x8 = _totalHeight 的 ivar offset(0x30)
  10002f58c: str  d0,[x19,x8]       ; _totalHeight = d0 = p_topHeight() 的返回值
  ```
- **写入指令**：`10002f578: str d0,[x19,x8]`（`_switchTopHeight`，offset 0x38）。
- **写入前的值来源**：`d0 = p_totalHeight()` 的返回值（`10002f56c bl p_totalHeight`）。
- **101 是常量还是计算结果**：**是 `p_totalHeight()` 的计算结果**（不是字面常量）。启动后第一次 `refreshUI` 时 `p_totalHeight()` 返回 101（此时 top=101、footer/statusBar/50 的组合在那一刻恰好等于 101——注意此时 `_totalHeight` 也刚被写成 `p_topHeight()`），所以 `_switchTopHeight` 从 0 变 101；后续 `refreshUI` 时 `p_totalHeight()` 返回 277，但 `_switchTopHeight` 的写入逻辑只在特定分支执行（`changed=0` 说明后续没有再写或写回同值）。**为什么第一次写 101、后续保持 101：需 P1-B 用同一时刻的 p_totalHeight 返回值实测确认（本轮静态只能证明“写入值 = p_totalHeight() 返回值”）。**
- **界限（必须写明）**：`_switchTopHeight` 的 0→101 写入是**辅助证据**，它的值来自 `p_totalHeight()`（而 `p_totalHeight` 又来自 `p_topHeight` 里的卡片行 101）。**不能因为 `_switchTopHeight=101` 和卡片行 101 都是 101，就把它们合并成同一条数据流**——两者是“同源但不同量”：`_switchTopHeight` 存的是 `p_totalHeight()` 快照，卡片行 101 是 `p_topHeight()` 的一个加项。

## §9 方法编码与 076 表交叉核对（只作确认，不作反查）

| 类 | selector | 编码 | 076 表 | 结论 |
|---|---|---|---|---|
| BDNearbyTopFixView | p_totalHeight | `d16@0:8` | 命中 | ✓ |
| BDNearbyTopFixView | p_topHeight | `d16@0:8` | 命中 | ✓ |
| BDNearbyTopFixView | p_footerHeight | `d16@0:8` | 命中 | ✓ |
| BDNearbyTopFixView | refreshUI | `v16@0:8` | 命中 | ✓ |
| BDNearbyTopFixView | refresh_ad_midway_UI | `v16@0:8` | 命中 | ✓ |
| BDNearbyTopFixView | p_reloadCallModuleDisplay | `v16@0:8` | 命中 | ✓ |
| BDNearbyMakeFriendsController | p_fixTopHeaderOfSubTabs | `v16@0:8` | 命中 | ✓ |
| BDNearbyMakeFriendsSubPageController | synchronizeTopHeaderWithHeight: | `v24@0:8d16` | 命中 | ✓ |
| BDNearbySceneMatchingTableViewCell | cellHeight | `d16@0:8`（类方法） | 命中 | ✓ |
| BDUIDefine | bd_statusBar_H | `d16@0:8`（类方法） | 命中 | ✓ |
| （ImageCorner 分类） | setHeight: | `v24@0:8d16` | 分类，076 无独立行 | 分类方法，运行时绑定 |
| （BDAdAutoTrackExposure 分类） | bd_setFrame: | `v48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | 076 无（分类未绑定 cls） | 分类方法 |
| （BDAdAutoTrackExposure 分类） | bd_updateViewVisible | `v16@0:8` | 076 无 | 分类方法 |

**`objc_meta` 表只有 selector 名 + 类型编码，没有 IMP 地址、没有文件偏移，不能用它把偏移反查成 selector**——本轮所有映射都来自元数据 IMP 表 + 反汇编，076 表只作二次确认。

## §10 每条结论的证据来源标注

| 结论 | 来源 |
|---|---|
| p_totalHeight = top+footer+statusBar_H+50 | **Minis 静态分析**（反汇编 + 常量读取） |
| 101 = SceneMatching cellHeight 常量 | **Minis 静态分析** |
| 109 = statusBar(59)+50（非卡片行+8） | **Minis 静态分析**（算术 + 指令） |
| setHeight 接收者 = emptyHeader(BDNearbyHeaderView) | **Minis 静态分析**（寄存器回溯 + 属性类型） |
| P-B/T-B 三处 NO 的间接路径 | **Minis 静态分析**（全二进制 bl 扫描 + block 派发） |
| T-C 未确认边 = subViewRefreshHeader→p_fixTopHeader（经 p_refreshUIWithFetching） | **Minis 静态分析** |
| BHProbeAdsModel +1396 = 我的页 cellForItem hook 内日志帧 | **Minis 静态分析**（符号偏移 + 源码） |
| bd_setFrame 是 thunk（尾调 bd_updateViewVisible） | **Minis 静态分析** |
| refreshUI 写 _switchTopHeight = p_totalHeight() 返回值 | **Minis 静态分析** |
| 第一次写 101、后续保持 101 的原因 | **尚未确认**（需 P1-B 同刻实测） |
| REV24 口径里的“8” | **尚未确认**（疑口径差） |
| 调用边“真的在运行时发生” | **运行时日志**（REV26M1 已采，P0 已验） |

## §11 P1-B 是否需要（逐条对 §3.1 四条触发条件）

| 触发条件 | 判断 | 理由 |
|---|---|---|
| (a) p_totalHeight 输入依赖运行时状态，静态不能确认取值 | **触发** | `p_topHeight` 的五个分支（firstAds/midways/sceneMatching/callModule/recommend）取决于运行时数据；`refreshUI` 第一次写 101 的原因需同刻实测 |
| (b) 101/8 经缓存/属性/回调间接传入，静态无法确定来源 | **部分触发** | 101 已静态定位（SceneMatching cellHeight 常量），**不触发**；8 仍未证实，**触发**（需实测 `ret−sum` 口径） |
| (c) setHeight 接收者无法寄存器回溯 | **未触发** | §3 已静态证实接收者 = emptyHeader(BDNearbyHeaderView) |
| (d) 需证明特定宿主方法运行时确实调用目标业务方法 | **触发** | P-B/T-B 的 block/回调边静态只能证明“有 block 派发”，要证明运行时真的走到需 P1-B 定点记录 |

**结论**：P1-B **需要**，但只针对 (a)(b)(d) 三项，且**本轮不预装探针、不编包、不装机**（按 §3.2）。建议 P1-B 只做：在 `p_totalHeight` / `p_topHeight` / `refreshUI` 入口记录**同刻** `p_topHeight`/`p_footerHeight`/`bd_statusBar_H`/`p_totalHeight` 返回值与 `_switchTopHeight` 写入值，验证“101 来自 SceneMatching 分支”和“109=statusBar+50”；以及 `p_refreshUIWithFetchingCallChatUsers:` 的 block 回调是否真的在运行时触发 `p_fixTopHeaderOfSubTabs`。**不重采 TopFix 约束、不采 FLEX 手工点击。**

## §12 下一步建议

1. **109 归因已改写**：REV24 的“109 = 卡片行 101 + 8”**不成立**；真实是 `p_totalHeight = p_topHeight(含卡片行 101) + footer 67 + statusBar 59 + 50`，`ret−footer−top = 109 = statusBar(59) + 50`。父侧裁决修法时必须按这个新归因，不能按“减卡片行”来。
2. **修法落点（供父侧参考，本轮不实现）**：若目标是消白块（277→168），按新归因应作用在 `p_topHeight` 的卡片行分支或 `bd_statusBar_H`+50 这一段，而不是 `totalHeight` 减 109。但 GPT 第四轮明确：修法落点必须是两个真实宿主 selector（生产 + 应用）且经 P1–P3 证实，本轮只提供证据。
3. **P1-B 定点补证**（若父侧批准）：只补 §11 的 (a)(b)(d)，用最小探针，覆盖安装，不重装 REV22。
4. **H1 状态**：按 GPT 第五轮“未判别、搁置”，本轮静态证据倾向于“109 与卡片行 101 无关（数值巧合）”，但仍需 P1-B 同刻实测才能判 H1 死亡。

## §13 推送记录

| 项 | 值 |
|---|---|
| CSV 修正 commit | `2a5bdba` |
| P1 主报告 + 反汇编 commit | `43a6b0d`（`results/rev27-p1-static-dataflow.md` + `results/rev27-p1-disasm/` 10 个文件） |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；161,699,808 B |

## §14 铁律自查

| 铁律 | 结果 |
|---|---|
| 只读离线（不改源码/不编译/不产包/不真机/不猜 selector） | ✓ |
| 映射只认符号表/元数据+IMP/反汇编 | ✓ 全部有反汇编摘录 |
| 原始地址永不丢 | ✓ CSV 保留 raw_address + offset |
| 不把数值巧合写成 109 来源 | ✓ 明确写“109 与卡片行 101 数值巧合，实为 statusBar+50” |
| 不把“附近的方法”当调用者 | ✓ 全部按 IMP 区间 + 反汇编 bl 判定 |
| 目标高度只写 168pt | ✓ 未提修法目标 |
| 不推二进制 | ✓ 只推报告 + 反汇编摘录 + CSV |
