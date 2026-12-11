# rev28-1-fix1-probe — REV28-1 探针修正轮（REV28-1-FIX1）

- task_revision: `REV28-1-FIX1`　Tag: `REV28-1-FIX1`
- 性质：**只修探针实现**，使其符合已批准的原任务书 §3.1。零修法、零修法落点、零行为修改。不重做静态调查（§3 三处表述更正除外）。
- 执行时间：2026-12-11 17:16–17:26 CST（Altare 沙箱）
- 产物：本报告 + `results/rev28-1-disasm/setHeight-and-frame-stubs-selref.txt`（本轮新增补证）+ 三件套 `builds/`

## §0 基线与二进制身份复核

| 项 | 值 | 核对 |
|---|---|---|
| 代码基线 | Ai-TuTu `origin/main` 实际 HEAD **`b31dd517bf88f4ebf501a551dbcf8ffc7330524f`** | **与任务书一致 ✓（未触发停机）** |
| 工作树 | `/root/clean28f1`（`git worktree add -f origin/main`） | 干净检出 |
| IPA | `/root/blued7503.ipa`，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | ✓ |
| 二进制 | 161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | ✓ |
| 版本 / 架构 / 解密 / UUID | 7.50.3 / arm64 单架构 / cryptid=0 / `5011EF41-3065-3A51-9104-C30C54190D58` | ✓ |

## §1 setHeight: 解析与安装证据（修 F1）

### 1.1 实现方式

新增**独立安装入口** `BHProbeRev28F1Install()`（文件 `BHProbeRev28F1.h/.m`），不挂在 P1-B 安装路径上（§4.1）。安装流程：

1. 运行时解析：`Method resolved = class_getInstanceMethod(BDNearbyHeaderView, setHeight:)`；`IMP imp = class_getMethodImplementation(...)`；`enc = method_getTypeEncoding(resolved)`。
2. 归属核实：`class_copyMethodList(BDNearbyHeaderView)` 判断本类是否**自己**定义 `setHeight:`（`definesSelf`）。
3. 编码结构比对：归一化（只剥 ABI 数字与空格、不精确串比、不全局删数字）后比对 `v@:d`，`sim_match` 通过才装。
4. 安装方式：
   - `definesSelf=0`（继承/分类来的）→ **`class_addMethod(BDNearbyHeaderView, setHeight:, repl, enc)`**，orig 保存解析到的 IMP；**只影响 `BDNearbyHeaderView` 及其子类实例**。
   - `definesSelf=1`（本类已有自己的 Method）→ 只对本类那条 Method 做 `method_setImplementation`，orig 保存。
   - **严禁装 `UIView` 或任何通用类；严禁对继承来的 Method 对象做 `method_setImplementation`**（源码里这两条路径都不存在，安装函数只接受 `BDNearbyHeaderView`）。

### 1.2 §1.4 必写项

| 项 | 值 |
|---|---|
| 解析到的 IMP（运行时地址） | **运行时才有值**（本轮无设备）；安装行会打印 `resolved_imp=%p slide_offset=0x%llx` |
| 静态对照 | 若解析到 `0x10192cfac`，安装行会额外打印 `static_imp_match=1 (resolved IMP == ImageCorner 的 0x10192cfac)` |
| 编码原文 | 安装行打印 `enc=string(...)` 原文 + `expect=v@:d actual=... sim_match=1/0` |
| `installed=1/0` | 逐条打印（含失败原因） |
| 安装方式 | `class_addMethod` 或 `method_setImplementation(own Method)`，安装行明写 |
| 影响面可控理由 | 只覆盖 `BDNearbyHeaderView` 及其子类；父类/分类方法表**完全未动**（`class_addMethod` 在本类方法表新增一条，不触碰父类） |

**静态侧可确认**：`setHeight:` 的静态 IMP 是 `0x10192cfac`（ImageCorner 分类 `[458]`，编码 `v24@0:8d16`，归一化 `v@:d`），且 `BDNearbyHeaderView` 自身方法表里**没有** `setHeight:`（其 objc_meta 只有 `hitTest:withEvent:` 一条），因此运行时 `definesSelf` 预期为 0 → 走 `class_addMethod` 路径。

### 1.3 停止条件 §6(7) 预留

若真机解析不到 IMP 或编码不符，安装行会写 `installed=0 reason=resolve/encoding failed -> STOPPED (no fallback class)`，**不装其他类兜底**。

## §2 insideChain 窗口逻辑与字段定义（修 F2）

### 2.1 清零逻辑所在源码位置

- 文件：`projects/bluedhush/BHProbeRev28F1.m`
- 函数：`f1_sync`（SYNC 的 replacement）
- 具体位置：函数末尾

```objc
gF1TL()->depth--;
if (gF1TL()->depth <= 0) {      // 只有最外层 exit 才清零（F2）
    gF1TL()->depth = 0;
    gF1TL()->seq   = 0;
    gF1TL()->ctrl  = nil;
    gF1SyncDepth   = 0;
    gF1WinSeq      = 0;
}
```

- enter 时：`depth++`；`depth==1`（最外层）才绑定 `seq` 与 `ctrl`、置 `gF1SyncDepth=1`、`gF1WinSeq=seq`。
- exit 时：`depth--`；**只有 `depth<=0`（最外层）才清零**，嵌套内层 exit 不清。
- 线程隔离：`depth/seq/ctrl` 存于 **pthread 线程局部**（`pthread_key` + `pthread_once`，因为 iOS 目标不支持 `__thread`），所以 `setHeight:` 的 `insideChain` **只对与 SYNC enter 同一线程有效**。
- `gF1SyncDepth` / `gF1WinSeq` 是全局镜像（用于外部观察），清零同样只在最外层 exit。

### 2.2 字段定义

`R28.SYNC`：

| 字段 | 含义 |
|---|---|
| `enter/exit` | 进入/退出日志（入口首行先记，铁律） |
| `seq` | 本次调用序号（全局自增，每次 enter 一个新值） |
| `self` | 控制器实例地址 |
| `h` | 传入高度（d0） |
| `thread` | `main` / `bg` |
| `depth` | 该线程当前 SYNC 嵌套深度（1 = 最外层） |

`R28.SETHEIGHT`：

| 字段 | 含义 |
|---|---|
| `seq` | 窗口内 = 绑定的 SYNC seq；**窗口外 = 0**（§2.2 二选一，本轮取“记 0”） |
| `recv` | 实际接收者地址 |
| `cls` | 接收者类名（应为 `BDNearbyHeaderView`） |
| `h` | 传入高度 |
| `insideChain` | 1 = 处于 SYNC enter..最外层 exit 窗口内且同线程；0 = 窗口外 |
| `thread` | `main` / `bg` |

### 2.3 成组判读规则（原任务书 §3.3 口径）

`insideChain=1` **且** `h` 与该次 `synchronize` 传入高度相等 → 成组。
异常样本（时序对不上、对象对不上、`h` 不等、窗口外样本）**单列、不过滤、不得拼进链里**。

## §3 三处表述更正（对应原报告 `rev28-1-appchain.md`）

### 3.1 原报告 §2.2「闭合」→ 本轮补证后**维持闭合**（选“补 selref 原文”这一路）

补证文件：`results/rev28-1-disasm/setHeight-and-frame-stubs-selref.txt`

| 桩 | 指令 | slot | selref 槽内容 | selector 原文 |
|---|---|---|---|---|
| `0x106622540` | `adrp x1,0x108c4f000` + `ldr x1,[x1,#0x161]` | `0x108c4fb08` | `0x1071e4d9a` | `"setHeight:"`（首字节 0x73） |
| `0x1064da6c0` | `adrp x1,0x108bed000` + `ldr x1,[x1,#0x79]` | `0x108bed3c8` | `0x1070a2a93` | `"frame"`（首字节 0x66） |

交叉核对：`0x1071e4d9a` 在 ImageCorner 分类 `[458] entry=0x108d22f70` 上是 `setHeight:`、编码 `v24@0:8d16`、IMP `0x10192cfac` —— 与调用点一致。**原报告 §2.2 的“闭合”维持成立，不再降级。**

### 3.2 原报告 §3.1 `owner_probe` 表述 → 更正

原句「`owner_probe` 显示 `UIView responds=YES`」**无运行时证据**（原轮次并未真正运行该探测，属把预期写成实测）。本轮**未运行** `owner_probe`，也**未安装** `bd_setFrame:`。正确表述：`bd_setFrame:` 停装的理由是“owner 方向为通用类、影响面不可控”（静态判断，见原报告 §2.3 分类 `cls` 槽 NULL），**不是**基于任何 owner 探测输出。

### 3.3 原报告 §4 第 2 项 / §5 编码一致性表述 → 更正

原写「`bd_setFrame:` 编码与 objc_meta 一致」→ **更正为**「与 P1 §9 断言一致（objc_meta 实测 **0 行**）」。理由：`BDAdAutoTrackExposure` 分类 `cls` 槽为 NULL（未绑定具体类），objc_meta 只收录已绑定类的实例/类方法，故该 selector 在表内 0 行；本轮的“一致”指的是编码字符串与 P1 §9 表内记录的逐项比对，不是与 objc_meta 的比对。

## §4 active hook 全清单与计数

### 4.1 本 build 全部 hook 清单（探针 vs 既有功能，分开列）

**探针 active（只两处）**：

| # | 方法 | 标记 | 安装方式 | 影响面 |
|---|---|---|---|---|
| 1 | `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | `R28.SYNC` | 本类 Method 替换（`definesSelf` 核实） | 该类实例 |
| 2 | `-[BDNearbyHeaderView setHeight:]` | `R28.SETHEIGHT` | `class_addMethod`（本类，orig=解析到的 IMP） | **仅 BDNearbyHeaderView 及其子类** |

**停装（1 处）**：`bd_setFrame:` —— `installed=0`，日志行 `[BHProbeR28] probe BDSETFRAME installed=0 reason=STOPPED per task 3.1(a)/6(6) - owner would be a generic class; owner_probe NOT run this round, no raw log line exists`。**日志中 `BDSETFRAME` 无数据行属停装的预期结果，不是漏采**（§3.2）。

**P1-B 旧探针（14 个 hook）——本轮整体 inactive**：`BHProbeRev27P1B.m` 的实现体用 `#if 0 // REV28A1F1` 包住（源码保留不删），入口只打一行 `[BHProbeP1B] probe inactive build=074R28A1F1 (all P1-B hooks disabled; superseded by BHProbeRev28F1)`。原 14 个 hook 逐条（代码内清单，本轮均未安装）：H-PROD.p_totalHeight / p_topHeight / p_footerHeight / `+[BDUIDefine bd_statusBar_H]`、W.refreshUI、EDGE.PB1.addFirstPageData、EDGE.PB1.p_requestCallChatUsers、EDGE.PB2.fetchDataWithPage、EDGE.TB3.fetchSceneMatching、EDGE.TB3/TB5/TC6.checkAndRequest、EDGE.TB4.requestDidSucceed、EDGE.TB5/TC6.p_fixTopHeader、EDGE.TC6.subViewRefreshHeader、EDGE.RELAY.p_refreshUIWithFetching。

**R26M1 探针（17 个 hook）——继续 inactive**（`#if 0 // REV27P1B`，由上一轮停用，本轮未恢复）。

**其它探针模块仍未停用（如实披露）**：`BHProbeP1Install()`（6 处安装：cellHeight / heightForRow / numberOfRows / recommendModule / sceneMatchArray + 约束清单）与 `BHProbeBundleInstall()`（7 处安装）在 `%ctor` 里仍被调用，本轮**未改动**。原报告 §11「只装两个」的说法**属不实表述**，本报告以本清单为准。

**既有插件功能 hook（与探针分开，未改动）**：CHAT-FIX-A1..A5（`BHChatLiveFixInstall`）等业务功能 hook；冻结文件 diff 为空（§4.4）。

### 4.2 旧 tag 计数（给出计数方法）

| 项 | 计数方法 | 结果 |
|---|---|---|
| dylib 内 `074R28A1F1` | `grep -a -o` 计数（二进制字串） | **4** |
| dylib 内 `074R27P1B` | 同上 | **0** |
| dylib 内 `074R26M1` | 同上 | **0** |
| 日志中旧 tag 行数 | 真机日志待采；本报告**不预填 0** | 待真机 |
| boot 行 | `build=074R28A1F1`（`kBHBuildTag` 已改） | 已核 |
| 含旧 tag 字样的行 | `inactive` 行含 `074R28A1F1`（新 tag），**不含** `074R27P1B` 字样 | 计数需单独注明，不得混报 |

dylib 内 `074R28A1F1` 的 4 处来源：`kBHBuildTag` 常量、boot 行格式串、安装 begin 行、安装 end 行（+ P1B inactive 行各一处计数在内）。

### 4.3 冻结文件 diff 核对

```
git diff --stat b31dd517 -- projects/bluedhush/{BHChatLiveFix.m,BHFlex.m,BHRemove.m,BHRemoveDelegatePatch.m,BHRemoveSweep.m,BHSettings.m}
```
**结果：空**（六文件全部未改）。

### 4.4 `109` 字面量

- 新写/改动源码：`BHProbeRev28F1.m` **`109` 出现 0 处**（初版注释里写过一次，已删除并重编）。
- dylib 内 `109` 共 **8 处**，全部为既有 `[BHRemove] y109 …` 诊断串（逐字节核对上下文），**本轮未新增**。

## §5 构建与三件套

| 项 | 值 |
|---|---|
| 构建命令 | `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`（`MODULESFLAGS=` 为本沙箱 SDK16.5 既有约束，非代码改动） |
| 结果 | **EXIT=0，0 error** |
| deb | 609,020 B，SHA-256 `6abdbf7ea2ecd673120be7301c6780fa50aa2d724ebae8e0354b06a739850dad` |
| dylib | 347,952 B，SHA-256 `fa8b4578c8b5a8feee5ae82bcd5f01c988c5765395ceeea560a26db8fea56782` |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |
| boot 行 | `build=074R28A1F1` |

## §6 聊天回归

- 只引用唯一表：`~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`，SHA-256 `bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`。
- 不复制内容、**不写“本轮未闪”**、**不写“聊天回归已完整覆盖”**；A1/A2 零调用是覆盖缺口的口径保留。
- `BHChatLiveFix.m` diff 为空（§4.3）。

## §7 真机清单（Arue 执行）

1. 覆盖安装三件套（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`），不卸 Blued、不卸 FLEXTest。
2. 打开 Blued，确认悬浮球出现。
3. 进「身边」页，等 3 秒。
4. 下拉刷新 2 次。
5. 点进同城页，等 3 秒。
6. 回身边页，等 3 秒。
7. 在身边页左滑 3 次（每次滑完等 1 秒）。
8. 做一次身边 dump。
9. 导出完整日志发回。

**日志查找项**：boot 行 `build=074R28A1F1`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 `cls=BDNearbyHeaderView`；`insideChain`（窗口内 1 带 seq、窗口外 0 带 seq=0）；`BDSETFRAME` 无行属预期（停装）；旧 tag `074R27P1B` 行数应为 0（inactive 行用新 tag，不混报）。白块仍 277 属正常；测完不要求重装 REV22。

## §8 自查表（与 §4.1 清单一致）

| 检查项 | 结果 |
|---|---|
| 探针 active 只有 SYNC + SETHEIGHT | ✓ 两处（§4.1） |
| `bd_setFrame:` 停装且无数据行 | ✓ 仅一行 `installed=0 reason=STOPPED…` |
| P1-B 14 个 hook inactive | ✓ `#if 0` + 入口 inactive 行 |
| R26M1 17 个 hook inactive | ✓ 保持上一轮处置 |
| setHeight: 只在本类（class_addMethod） | ✓ 无 `UIView` 安装路径 |
| insideChain 最外层 exit 清零 | ✓ `f1_sync` 末尾（§2.1） |
| 线程隔离 | ✓ pthread TLS |
| 冻结文件 diff 为空 | ✓ 六文件 |
| 新源码 `109` = 0 | ✓ |
| dylib 内旧 tag = 0 | ✓ `074R27P1B` / `074R26M1` |
| 无修法/无落点/无行为修改 | ✓ |

## §9 推送与提交

| 项 | 值 |
|---|---|
| Ai-TuTu 分支提交 | `rev28f1` → `c08a6e4` |
| 合并 main 前 HEAD | `b31dd517bf88f4ebf501a551dbcf8ffc7330524f` |
| 合并 main 后 HEAD | `e3d89ecf3e772e21470e3085d9e4b1355a25bfdf` |
| TanTa 推送 commit | `0052d47` |

## §10 证据缺口（不写修法落点）

1. 运行时 `resolved_imp` / `slide_offset` / `definesSelf` 真实值（需真机首屏安装行）。
2. 三步同周期成组数据（`insideChain=1` 且 `h` 相等的样本组）。
3. `bd_setFrame:` 的 owner 探测（本轮按裁决**未运行**，也未安装）。