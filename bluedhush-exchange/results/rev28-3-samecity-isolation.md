# rev28-3-samecity-isolation — REV28-3 同城隔离证据（REV28-3-REV1）

- task_revision: `REV28-3-REV1`　Tag: `REV28-3-SAMECITY-ISOLATION`　build tag: `074R28C3`
- 性质：只读探针 + 静态调用有无 + 高度读数，三项**分开记录**；零修法、零修法落点、零行为修改。
- 执行时间：2026-12-13 23:09 – 2026-12-14 00:25 CST
- **结论：隔离判定 = 「证据未闭合」**（依据 §5(7)：静态栏 A 有 10/12 项判“接收者类未判定”，运行时栏 B/C 尚未采集）。**不是「隔离成立」，也不是「隔离不成立」。**

## §0 基线与二进制身份

| 项 | 值 |
|---|---|
| Ai-TuTu `origin/main` 实际 HEAD（执行前） | **`b628257225c2138b7a363940681e7d911501643f`** ✓ 与任务书一致，未触发停机 |
| 代码基线（探针提交前） | 同上 `b628257` |
| 探针分支提交 | `rev28c3` → **`c159ca565dedeaee3e2be45509b2a348e4e9f790`** |
| 合并 main 后 HEAD | **`c8b94d9f77a4b4737005ff4a235bd77d412c6cf6`** |
| IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（247,569,909 B）✓ |
| Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`（161,699,808 B）✓ |
| 版本 / 架构 / cryptid / UUID | 7.50.3 / arm64 / `LC_ENCRYPTION_INFO` cryptid=0 / `5011EF41-3065-3A51-9104-C30C54190D58` ✓ |

### 0.1 沙箱与磁盘（按 Arue 2026-12-13 口述口径记录）

- 唯一沙箱：`sg-sgp04.altare.global:25062`（hostname `2a4d052e6228`），控制台状态“运行中，配额 15.06/16 GiB”。
- `df -h /` 显示的 `overlay 876G 96-97%` 是**宿主整机盘，不反映沙箱配额**，本报告不作为空间判定依据。
- **清理 `.theos` 腾出：69,424 KB ≈ 67.8 MiB**（可用 42,972,716 KB → 43,042,140 KB；`/root/*/projects/bluedhush/.theos` 与 `/root/*/.theos` 全部清除，清后 0 字节残留）。
- `sgp13` 两个旧入口已删除，本轮未探测；Altare 管理 API 被 Cloudflare 拦，未使用。

## §1 步骤 0 审计结论

| 审计项（§1.2） | 旧日志能否提供 | 缺项 |
|---|---|---|
| R26M1 同城页停留段（x=440）是否有生产链/应用链调用记录 | **否**：H-PROD 只记身边页稳态 C，H-APPLY 4 行全 `page=nearby(x=0.0)` | 缺运行时同城页采样 |
| P1-B 身边↔同城切换时是否有同城页侧调用/高度读数 | **否**：只有 1 条 `trail: type=滑动` 与 116 秒静默窗 | 缺页面分段标记 + 心跳 |
| P1-B 的 8 对 RELAY 外 `p_fixTopHeader` 是否落在同城页 | **否**：无页面分段，无法归属 | 缺 MARK 行 |
| `BDNearbyDynamicPageViewController` 是否作为高度链属主出现 | **否**：P0 符号化只说明地址→selector，不能证明调用 | 缺静态调用扫描 |

→ 四项全缺，探针授权成立（§3）。

## §2 三栏记录表

### 栏 A：静态调用有无（**本轮核心交付，已完成**）

扫描器：`/root/r3s.py`（沙箱内，可复核）
- 解析 `__objc_classlist`（**14,839 类**）的 `class_ro_t.baseMethods` 与 metaclass 方法表 → **全局 IMP 表 281,128 条**；
- 方法区间 = `[IMP, 全局 IMP 表中下一个更大 IMP)`；
- 区间内 4 字节步进，匹配 `(w & 0xFC000000) == 0x94000000`（`bl imm26`）；
- 目标若是 `__objc_stubs` 的 selector 桩（`adrp x1,page` + `ldr x1,[x1,#imm]` → selref → `__objc_methname`），解出 selector 名；
- 只保留 selector ∈ §2.1 清单的命中。

**扫描覆盖与限制（必须一并读）**：
- 覆盖：`BDNearbyDynamicPageViewController` 自身 **164 个方法**的全部区间（`__TEXT,__text`，vmaddr `0x100000000`，size `0x7a64000`）。
- **未覆盖**：`objc_msgSend` 动态派发、`performSelector:`、`NSInvocation`、函数指针/间接跳转、**尾调用 `b` 到桩**（只统计 `bl`）；继承方法（父类实现不在本类区间内）。
- 该类**自身方法名命中清单的个数 = 0**（同城页控制器自己没有定义任何 §2.1 方法名）。

**命中总数 = 11**，逐条：

| # | 调用点 | 所在方法 | selector | 桩 | x0 来源（追到的指令） | **接收者类判定** |
|---|---|---|---|---|---|---|
| 1 | `0x10003126c` | `viewDidLoad` | `bd_statusBar_H` | `0x10646a800` | `0x100031268 ldr x0,[x8,#0xd18]`，`x8←adrp 0x108c8c000` → 全局槽 **`0x108c8cd18`** = `0x108e088f8` | **`BDCoreUtil`**（已判定） |
| 2 | `0x100e21db4` | `dealWithHeaderView` | `bd_statusBar_H` | `0x10646a800` | `0x100e21db0 ldr x0,[x8,#0x3c0]` → 全局槽 **`0x108c8d3c0`** = `0x108e259a8` | **`BDUIDefine`**（已判定） |
| 3 | `0x100e22184` | `dealWithHeaderView` | `bd_statusBar_H` | 同上 | `0x100e22180 ldr x0,[x20,#0x3c0]`（x20 为同一全局类对象的副本） | **`BDUIDefine`** |
| 4 | `0x100e22208` | `dealWithHeaderView` | `bd_statusBar_H` | 同上 | `0x100e22204 ldr x0,[x20,#0x3c0]` | **`BDUIDefine`** |
| 5 | `0x100e222ac` | `dealWithHeaderView` | `bd_statusBar_H` | 同上 | `0x100e222a8 ldr x0,[x8,#0x3c0]` | **`BDUIDefine`** |
| 6 | `0x100e22a08` | `p_menuSuspendTop` | `bd_statusBar_H` | 同上 | `0x100e22a04 ldr x0,[x8,#0x3c0]` | **`BDUIDefine`** |
| 7 | `0x100e23070` | `p_showBackToRefreshView` | `bd_statusBar_H` | 同上 | `0x100e2306c ldr x0,[x8,#0xd18]` → 槽 `0x108c8cd18` | **`BDCoreUtil`** |
| 8 | `0x100e249d4` | `p_refreshLiveHeader` | `refreshUI` | `0x1065b94e0` | `0x100e249d0 ldr x0,[x19,x22]`；x19 在 `0x100e248cc` 由 `bl 0x106540e40`（桩=`liveUsersArray`）的返回 `mov x20,x0`→`mov x0,x19` 链传递，x19 是 `liveUsersArray` 的数组对象 | **`NSMutableArray`（非 TopFix）**：该 `refreshUI` 是数组元素的消息发送，**不是 `BDNearbyTopFixView -refreshUI`** |
| 9 | `0x100e2911c` | `p_updateMenuSuspendWithOffsetY:` | `bd_statusBar_H` | 同上 | `0x100e29118 ldr x0,[x20,#0x3c0]` | **`BDUIDefine`** |
| 10 | `0x100e29138` | `p_updateMenuSuspendWithOffsetY:` | `bd_statusBar_H` | 同上 | `0x100e29134 ldr x0,[x20,#0x3c0]` | **`BDUIDefine`** |
| 11 | `0x100e2a0b0` | `searchBarView` | `bd_statusBar_H` | 同上 | `0x100e2a0ac ldr x0,[x8,#0xd18]` → 槽 `0x108c8cd18` | **`BDCoreUtil`** |

**关键澄清（这也是上一轮我停下来的原因）**：
- `bd_statusBar_H` 是**类方法**，桩只说明“发这条 selector”；接收者（x0）来自**全局类对象槽**，已逐条追到：`0x108c8d3c0 → BDUIDefine`（7 条）、`0x108c8cd18 → BDCoreUtil`（3 条）。
- **`BDNearbyTopFixView` 的 `bd_statusBar_H` 调用只有 `p_totalHeight` 一处（`0x10003016c`，来自 REV28-5 L3 摘录）**，同城页控制器从不以 TopFix 为接收者调用它。
- 命中 #8 的 `refreshUI` 是**同名不同实现**（宿主有 23 个不同 IMP 的 `refreshUI`），已判定接收者为数组对象，**不是** `BDNearbyTopFixView -refreshUI`。

**逐方法结论（§2.1 清单 12 项）**：

| # | 目标方法 | 同城页控制器静态调用 | 判定措辞 |
|---|---|---|---|
| 1 | `-[BDNearbyTopFixView p_totalHeight]` | 0 | **直接调用扫描未命中；间接派发未完全排除** |
| 2 | `-[BDNearbyTopFixView p_topHeight]` | 0 | 同上 |
| 3 | `-[BDNearbyTopFixView p_footerHeight]` | 0 | 同上 |
| 4 | `+[BDUIDefine bd_statusBar_H]` | **7**（接收者 `BDUIDefine`）＋ 3 条 `BDCoreUtil` 同名 | **已判定：走的是同类方法，但接收者不是 TopFix**；3 条 `BDCoreUtil` 版属另一实现（REV28-5 已证实两者独立 IMP） |
| 5 | `-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]` | 0 | 直接扫描未命中；间接未排除 |
| 6 | `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | 0 | 同上 |
| 7 | `setHeight:` | 见下注 | **未判定**（同名 selector 在宿主有 143 个 IMP，grep 到 9 处命中均落在**早期错版扫描的伪区间**，不在修正版结果里；修正版为 0） |
| 8 | `bd_setFrame:` | 0（`bl` 只命中分类自身 `0x100007334`，不在本类） | 直接扫描未命中；**运行时由 `objc_msgSend` 进入，静态不可穷举** |
| 9 | `-[BDNearbyTopFixView refreshUI]` | 1 条同 selector（#8） | **已判定为同名不同实现**（接收者 = `liveUsersArray` 数组对象） |
| 10 | `p_refreshUIWithFetchingCallChatUsers:` | 0 | 直接扫描未命中；间接未排除 |
| 11 | `p_reloadCallModuleDisplay` | 0 | 同上 |
| 12 | `refresh_ad_midway_UI` | 0 | 同上 |

注：`setHeight:` 在修正版扫描里命中 0；早期错版曾误报 802 条（区间上界用“本类下一个 IMP”，`cutOutString:` 区间跨 14 MB），**已废弃，不作证据**。

**栏 A 结论：12 项中 2 项已判定（#4 接收者非 TopFix、#9 同名不同实现），1 项部分判定（#7 未判定），其余 9 项“直接调用扫描未命中、间接派发未完全排除”——不能写“静态无调用”。**

### 栏 B：运行时调用有无（**未采集**）

`074R28C3` 已编出（§3），无设备未跑。探针字段（回填时逐格核对）：

| 方法 | 同城页停留段调用次数 | 采样窗口与覆盖操作 | 证据来源 |
|---|---|---|---|
| p_totalHeight / p_topHeight / p_footerHeight / bd_statusBar_H | 未采集 | — | — |
| p_fixTopHeaderOfSubTabs / synchronize / setHeight / bd_setFrame | 未采集 | — | — |
| p_refreshUIWithFetchingCallChatUsers / subViewRefreshHeader | 未采集 | — | — |
| refreshUI 写入行 | 未采集 | — | — |

### 栏 C：高度读数（**未采集**）

探针具备的读数：`C3-HDR why=on-role-change key=liveHeader|marqueeItemView|sectionHeaderView obj=… headerH=… x=…`（切页前后各一次 + 角色变化时）。

**静态侧已知的同城页 header 事实**（不属于读数栏，列此仅供回填对照）：
- 同城页 header 相关属性：`liveHeader` = `T@"BDNearbyRecommendLiveHeader"`、`marqueeItemView` = `T@"BDCityTopRecommendHeaderView"`、`sectionHeaderView` = `T@"UIView"`；
- `BDNearbyRecommendLiveHeader` / `BDCityTopRecommendHeaderView` / `BDNearbySearchBarView` **类内均无自己的 `setFrame:` / `setHeight:`**（继承实现）；
- 同城页表格的 `myTableView:heightForHeaderInSection:`（IMP `0x1000337d8`）返回 **`section==0 ? 54.0 : 0.0`**（常量 `0x404b000000000000` = 54.0，`fcsel` 按 `x3` 是否为 0 选择）——**与身边页的 277 / 101 / 67 / 59 / 50 公式无任何共用输入**。

## §3 探针 `074R28C3` 设计与安装清单

### 3.1 严格单 hook（本轮改动）

| 入口 | 本轮状态 |
|---|---|
| `BHProbeRev28G2Install()` | **停用**（`Tweak.xm` 注释掉，文件保留；其内部 begin/end 字面量改为 `G2-INACTIVE`，避免旧 tag 计数） |
| `BHProbeRev28F1Install()` | **停用**（同上，改为 `F1-INACTIVE`） |
| `BHProbeRev28C3Install()` | **唯一启用的新探针** |
| `BHProbeRev26M / Rev27P1B` | 保持 `#if 0`，inactive 行 tag 统一为 `074R28C3(inactive)` |
| `BHProbeP1Install()` / `BHProbeBundleInstall()` | **仍启用**（既有行为，未改动；与 C3 目标方法无交集——P1 装 `+cellHeight`/`heightForRow`/`numberOfRows`/`p_shouldShowRecommendModule`/`setNearbySceneMatchingModelArray:`，Bundle 装 `heightForHeader`/`heightForFooter`/`initWithCoder:`/`beginRefreshing`/`cellForRow`） |

> **如实披露**：`BHProbeP1`/`BHProbeBundle` 两组仍 active（10 个安装点），与 C3 的 10 个 hook 不重叠，但**日志里会有它们的历史行**。若要绝对“只有 C3 一个探针”，需要再停这两组——不在本轮授权范围，等父侧指示。

### 3.2 C3 安装清单（10 hook + 1 写入行 + 2 标记）

| # | 方法 | 标记 | 编码 | 装法 |
|---|---|---|---|---|
| 1 | `-[BDNearbyTopFixView p_totalHeight]` | C3.PROD.p_totalHeight | `d@:` | Method 替换 |
| 2 | `-[BDNearbyTopFixView p_topHeight]` | C3.PROD.p_topHeight | `d@:` | Method 替换 |
| 3 | `-[BDNearbyTopFixView p_footerHeight]` | C3.PROD.p_footerHeight | `d@:` | Method 替换 |
| 4 | `+[BDUIDefine bd_statusBar_H]` | C3.PROD.bd_statusBar_H | `d@:` | 类方法替换，记 Class 身份 |
| 5 | `-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]` | C3.APP.p_fixTopHeaderOfSubTabs | `v@:` | Method 替换 |
| 6 | `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | C3.APP.synchronize | `v@:d` | Method 替换 |
| 7 | `-[BDNearbyHeaderView setHeight:]` | C3.APP.setHeight | `v@:d` | `class_addMethod` 只在本类（同 REV28-1 已验装法） |
| 8 | `bd_setFrame:` | C3.APP.bd_setFrame | `v@:{CGRect=…}` | 装在 `UIView`，**函数体内只对类名以 `HeaderView` 结尾的对象记录**，其余对象不记不改 |
| 9 | `-[BDNearbyMakeFriendsController p_refreshUIWithFetchingCallChatUsers:]` | C3.RELAY | `v@:B` | Method 替换 |
| 10 | `-[BDNearbyMakeFriendsController subViewRefreshHeaderController:isFirstLoadData:]` | C3.ENTRY.subViewRefresh | `v@:@B` | Method 替换 |
| W | `-[BDNearbyTopFixView refreshUI]` 的 `_switchTopHeight` 写入行 | C3.WRITE | `v@:` | 只确认写值 = `p_topHeight()` |
| M1/M2 | `-[BDNearbyBViewController viewDidAppear:/viewDidDisappear:]` | C3.PAGE | `v@:B` | 页面标记（**不计入 10 hook**），打 `MARK n= op=enter-pager/begin-sample/leave-pager` |
| HB | 心跳 | HEARTBEAT | — | 5 秒一行，含 `x / role / callsInCity`，解决 P1-B 116 秒静默窗 |

字段：每条记录带 `win=窗口序号 x=分页偏移 role=nearby|city self= cls= t= thread=`；`setHeight`/`bd_setFrame` 额外带 `recv= cls=`。

### 3.3 构建与 trio

| 项 | 值 |
|---|---|
| 构建 | Altare 沙箱 `sg-sgp04`，`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`，**EXIT=0 / 0 error** |
| deb | 618,270 B，SHA-256 `044e2b307e7316b7a9c43c1971b82635bfe5428e457cb7de643c6f481debf4b3` |
| dylib | 381,864 B，SHA-256 `e3e0707878ca76380556ae2327959c4862aae8eb40d5803758edd0158f3eda60`（Mach-O arm64） |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |
| `074R28C3` 出现 | **5** |
| `074R28G2` / `074R28A1F3` / `074R27P1B` / `074R26M1` | **0 / 0 / 0 / 0** |
| `109` 字面量 | **8**，全部既有 `[BHRemove] y109 …` 诊断串；C3 源码 `109` **0 处** |
| deb 内嵌 | 与单发 dylib/plist 一致（同轮同源复制） |

## §4 隔离判定

按 §5(7) 三选一：成立 / 隔离不成立 / **证据未闭合**。本轮判 **「证据未闭合」**，理由：

1. **静态栏 A 未闭合**：12 项中 9 项为“直接调用扫描未命中、**间接派发未完全排除**”（`objc_msgSend` 动态来源、尾调用 `b` 到桩、继承实现均未覆盖）；`setHeight:` 未判定；只有 `bd_statusBar_H`（#4）与 `refreshUI`（#9）两处判清了接收者。
2. **运行时栏 B 未采集**：探针已编出，未跑真机。0 次调用不能写“永不调用”，更不能用“未采集”当“未观测到”。
3. **高度读数栏 C 未采集**。
4. 因 1–3，按 §5(7) 不得强行二选一；**「证据未闭合」是独立状态，不是“隔离不成立”的委婉说法**。

**可以确定的静态事实（不含判定）**：
- 同城页控制器自己**没有定义**任何 §2.1 方法名（0/164）；
- 同城页控制器对 `+[BDUIDefine bd_statusBar_H]` 有 7 处调用（接收者 `BDUIDefine`），但**从不用 `BDNearbyTopFixView` 作接收者**；
- 同城页表格 header 高度（`heightForHeaderInSection:` 返回 54/0）与身边页公式（277=101+67+59+50）**无共用输入**。

## §5 与 REV28-2 的关系

- 本轮与 REV28-2 **不共用采样批次**（REV28-2 探针 `074R28G2` 本轮**停用**，C3 是独立 build、独立日志），因此不涉及“两轮日志描述成同一批次”的问题。
- 本报告的“同城页列”结论仅限本轮 C3 采样窗口；**未引用** REV28-2 的同城列结论，也不作为其证据。

## §6 结论证据来源

| 结论 | 来源 |
|---|---|
| 基线 / 二进制身份 | **本侧复核** |
| 同城页控制器 164 方法、自身 0 个目标方法名 | **Minis 静态分析**（`/root/r3s.py` 输出） |
| 11 条命中与逐条 x0 反查（`BDUIDefine` 7 / `BDCoreUtil` 3 / 数组对象 1） | **Minis 静态分析**（`recv.py`、`recv3.py`、`recv4.py`、`recv5.py`，附件） |
| `heightForHeaderInSection:` 返回 54/0 | **Minis 静态分析**（`0x1000337d8` 反汇编，`0x404b000000000000`=54.0） |
| 同城页 header 类无自有 setFrame:/setHeight: | **Minis 静态分析**（类方法表） |
| 栏 B / 栏 C | **未采集** |

## §7 下一步（只写证据缺口）

1. **Arue 执行九步采样**（清单见 §8），回填栏 B/C。
2. 静态可选补强：`setHeight:` / `bd_setFrame:` 的 `objc_msgSend` 动态来源（需运行时对象类，静态不可穷举）。
3. `BHProbeP1` / `BHProbeBundle` 两组是否也停用，待父侧指示。

## §8 Arue 执行清单（大白话）

1. 覆盖安装 `BluedHush.deb`（不卸 FLEXTest）。
2. 打开 Blued，确认悬浮球出现。
3. 进「身边」页，**等 3 秒**。
4. 点底部「**同城**」标签（或用已知左滑动作切过去），**停 3 秒**。
5. 在**同城页左滑 3 次**（每次停 1 秒，只作页面切换，不调查手势）。
6. 回「身边」页，**停 3 秒**。
7. 文件 → 我的 iPhone → Blued → `BHOverlay.log` → **全量导出**。

日志查找：首行 `build=074R28C3`、`[BHProbeC3] MARK`（enter-pager / begin-sample / leave-pager）、`HEARTBEAT`（每 5 秒）、`C3-PAGE`（角色变化）、`C3-HDR`（同城页 header 高度）、`C3-PROD` / `C3-HIT` / `C3-WRITE`、`C3.APP.bd_setFrame` 只有 `*HeaderView` 类名。测完不要求重装 REV22（闪退才回滚）。

## §9 推送记录

| 项 | 值 |
|---|---|
| 探针代码提交 | `c159ca565dedeaee3e2be45509b2a348e4e9f790`（分支 `rev28c3`） |
| 合并 main | `c8b94d9f77a4b4737005ff4a235bd77d412c6cf6` |
| TanTa 推送 commit | `dec3933244cf84a05ae9c675010142201e3dd0fb` |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e2…`；161,699,808 B |
| 代码基线 | `b628257225c2138b7a363940681e7d911501643f` |