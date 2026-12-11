# rev28-1-fix2-probe — REV28-1 探针小修正轮（REV28-1-FIX2）

- task_revision: `REV28-1-FIX2`　build tag: `074R28A1F2`（boot 行 `build=074R28A1F2`）
- 性质：**只修 M1（slide 归一化）与 M2（active 清单口径）两处**，其余保持 FIX1 现状。零修法、零修法落点、零行为修改。
- 执行时间：2026-12-11 17:41–17:50 CST（Altare 沙箱）

## §0 基线与二进制身份复核

| 项 | 值 | 核对 |
|---|---|---|
| 代码基线 | Ai-TuTu `origin/main` 实际 HEAD **`bf505962bcc806f89c84baf1f04edc8db610a52a`** | **与任务书一致 ✓（未触发停机）** |
| 工作树 | `/root/clean28f2`（`git worktree add -f origin/main`） | 干净检出 |
| 宿主二进制 | 161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；7.50.3 / arm64 单架构 / cryptid=0 / UUID `5011EF41-3065-3A51-9104-C30C54190D58` | ✓ |

## §1 修正一：slide 归一化改正确（修 M1）

### 1.1 用了哪种方式取得 slide

- `_dyld_get_image_vmaddr_slide(0)` —— 取 dyld 映像列表**第 0 项**（主可执行文件）的 vmaddr slide。
- **如何确认是主镜像**：同时取 `_dyld_get_image_name(0)` 的路径字符串，检查其中是否包含 `"Blued"`；只有命中才认为主镜像确认成功（`slide_ok=1`）。
- 归一化地址 `norm_addr = imp - slide`；`static_imp_match = (norm_addr == 0x10192cfac)`。
- **取不到或主镜像确认不了** → `norm_ok=0`、`norm_addr=0`、`static_imp_match=0` 并如实报告，**不用旧算法兜底、不猜**（源码：`P2F1MainImageSlide()` / `P2F1NormIMP()`）。

### 1.2 日志字段定义（同一行）

安装行（`install <label> ...`）与 SETHEIGHT 解析行（`probe SETHEIGHT resolve ...`）都同时打：

| 字段 | 含义 |
|---|---|
| `resolved_imp` | 运行时解析到的 IMP（`class_getMethodImplementation` / `method_getImplementation`） |
| `slide` | 主镜像 vmaddr slide（十六进制） |
| `main_image` | `_dyld_get_image_name(0)` 的路径原文 |
| `slide_ok` | 1 = 主镜像确认成功（路径含 "Blued"）；0 = 未确认 |
| `norm_addr` | 归一化地址 = `resolved_imp − slide`；未确认时为 0 |
| `norm_ok` | 1 = 归一化有效 |
| `static_imp_match` | 1 = `norm_addr == 0x10192cfac`（ImageCorner 的静态 IMP） |

另有一行 `probe SETHEIGHT static_imp_match_note norm_ok=… norm_addr=… vs_static=0x10192cfac result=…`，把比对结果单独再打一次，便于 grep。

### 1.3 FIX1 字段作废说明

FIX1 报告的 `slide_offset=imp − 0x100000000` **不是 slide 归一化**；由此推出的 `static_imp_match` 在 ASLR 下恒为假，**旧值一律作废，不得再引用为对照证据**。本轮起统一使用 §1.2 的字段；FIX1 报告该字段的解释一并失效。

### 1.4 只改了换算与日志字段

解析（`class_getInstanceMethod`）、编码比对（归一化 `v@:d`）、安装方式（`class_addMethod` / 本类 Method 替换）**一律未动**（见 §3.1）。

## §2 修正二：active hook 清单如实列全（修 M2）

### 2.1 全清单（计数以源码实际为准）

核对方式：`grep -n "BHProbeInstallOne(" projects/bluedhush/BHProbeP1.m`（排除函数定义行）、`grep -n "BHPBInstallOne(\|BHPBInstallFiltered(" projects/bluedhush/BHProbeBundle.m`（排除工具函数定义行）。

| 组 | 处数 | 方法（逐项） | 装在哪 |
|---|---|---|---|
| `BHProbeP1Install` | **5** | `+cellHeight`（类方法）、`-tableView:heightForRowAtIndexPath:`、`-tableView:numberOfRowsInSection:`、`-p_shouldShowRecommendModule`、`-setNearbySceneMatchingModelArray:` | `BDNearbySceneMatchingTableViewCell` / `BDNearbyTopFixView` |
| `BHProbeBundleInstall` | **5** | `-tableView:heightForHeaderInSection:`、`-tableView:heightForFooterInSection:`、`-initWithCoder:`（**定义类方法表上替换，靠类名 `BDNearbyScrollView|BDDynamicADTopView|BDNewPartSliderView` 过滤记录，属既有通用面 hook**）、`-beginRefreshing`、`-tableView:cellForRowAtIndexPath:`（`BDSessionViewController`） | 见左列 |
| `BHProbeRev28F1Install`（本轮新增两处） | **2** | `-synchronizeTopHeaderWithHeight:`（`R28.SYNC`）、`-setHeight:`（`R28.SETHEIGHT`，`class_addMethod` 在 `BDNearbyHeaderView`） | 见左列 |
| `BHProbeRev27P1BInstall` | **0（停用）** | 14 个 hook 全部 `#if 0`（入口只打 inactive 行） | — |
| `BHProbeRev26MInstall` | **0（停用）** | 17 个 hook 全部 `#if 0` | — |
| `bd_setFrame:` | **0（停装）** | 日志只有 `BDSETFRAME installed=0 reason=STOPPED…` | 未装 |

**探针 active 合计 = 5 + 5 + 2 = 12 处**。**「探针 active 只有两处」的表述在本报告中已删除**（§2.2）。

既有插件功能 hook（与探针分开列）：CHAT-FIX-A1..A5（`BHChatLiveFixInstall`）、`BHOverlay` 面板等业务功能 hook —— **本轮未改动**（冻结文件 diff 为空，§3.5）。

### 2.2 已删除的旧表述

- 删除 FIX1 报告 §4.1 的标题式「探针 active 只有 SYNC + SETHEIGHT 两处」。
- 删除 FIX1 报告 §8 自查表中「探针 active 只有两处」一行，改为与 §2.1 清单逐项一致。
- FIX1 报告里的计数「P1 6 处 / Bundle 7 处」**更正为 5 / 5**（源码实际；旧计数把工具函数定义行也算进去了）。

### 2.3 P1/Bundle 两组性质说明

- **既有行为**：本轮未新增、未扩大，两模块源码**未改动**（本轮 diff 为空，见 §3.5）。
- **与 SYNC/SETHEIGHT 无同方法重叠**：两组方法与 `synchronizeTopHeaderWithHeight:` / `setHeight:` 无交集。
- `initWithCoder:` 是**通用面 hook**（装在定义类方法表上，靠类名过滤记录），本报告点名披露。

### 2.4 只改报告口径

本轮**未停用、未改动** P1/Bundle 两模块源码（只改 `BHProbeRev28F1.m` 的换算/日志与 tag 字串）。

## §3 其余保持 FIX1 现状（核对结果）

| 项 | 状态 |
|---|---|
| §3.1 `setHeight:` 装 `BDNearbyHeaderView`、解析+编码门禁、`class_addMethod`、严禁通用类/继承 Method | **未动**（只改换算与日志字段） |
| §3.2 insideChain 窗口逻辑（最外层 exit 清零、pthread TLS、窗口外 `seq=0`/`insideChain=0`） | **未动** |
| §3.3 synchronize 安装不变、`bd_setFrame:` 继续停装、`owner_probe` 未跑就写未跑 | **未动**；`BDSETFRAME` 无数据行属**停装的预期结果，不是漏采**；`owner_probe` 本轮**未运行** |
| §3.4 P1-B 继续 `#if 0`、入口只记 inactive、源码保留 | **保持**；inactive 行 tag 已同步为 `074R28A1F2` |
| §3.5 冻结文件 diff | **空**（`BHChatLiveFix.m`、`BHFlex.m/.h`、`BHRemove.m/.h`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHSettings.m/.h`、`BHSettingsKeys.h` 相对 `bf505962` 全部未改） |
| §3.5 新源码 `109` | `BHProbeRev28F1.m` **0 处**；dylib 内 `109` 共 **8 处**，全部为既有 `[BHRemove] y109 …` 诊断串（如实披露） |
| §3.6 聊天回归 | 只引用唯一表 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`（SHA-256 `bdea0583…d5fc1`）；不复制、不写「本轮未闪」、不写「已完整覆盖」；A1/A2 零调用 = 覆盖缺口的口径保留 |

## §4 构建与三件套

| 项 | 值 |
|---|---|
| 构建命令 | `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` —— **额外参数 `MODULESFLAGS=`**（关闭 -fmodules）：本沙箱 SDK16.5 libc++ 在开启 modules 时对 `<mach-o/dyld.h>` 等头报 `unresolved using declaration`，属沙箱既有约束，非代码改动，在此披露 |
| 结果 | **EXIT=0，0 error** |
| deb | 609,400 B，SHA-256 `6750dc16760e5b3e249ff0b0a654871abc565e6d99a1a5abb2a106c1973935ea` |
| dylib | 348,344 B，SHA-256 `f03c5084f1ef64259c3f2707ad7bd95e80938d8f73572f6a68197eb2091abb6b` |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

### 4.1 dylib 内 tag 计数（逐串精确计数，避免子串重复计）

| 串 | 次数 | 来源 |
|---|---|---|
| `074R28A1F2` | **5** | `kBHBuildTag`、boot 行格式串、`install begin`、`install end`、REV26M inactive 行 |
| `074R28A1F1` | **0** | — |
| `074R28A1`（**不含 F 后缀的裸串**） | **0** | 按字节核对：每次命中 `074R28A1` 后第 9 字节均为 `F`，无裸串 |
| `074R27P1B` | **0** | P1-B inactive 行已改用新 tag |
| `074R26M1` | **0** | — |

> 计数方法说明：`grep -a -o "074R28A1"` 会把 `074R28A1F2` 也算进去（5≥5 的假象）；本报告用 Python 逐字节扫描并检查后续字符，确认**裸 `074R28A1` 为 0**。

## §5 推送与提交

| 项 | 值 |
|---|---|
| Ai-TuTu 分支提交 | `rev28f2` → `fb6f428` |
| 合并 main 前 HEAD | `bf505962bcc806f89c84baf1f04edc8db610a52a` |
| 合并 main 后 HEAD | `99d92e10d20ce3df4dbbcda39b257a70bedb9501` |
| TanTa 推送 commit | 见下方（推送后回填） |

## §6 真机清单（Arue 执行，沿用九步，tag 更新）

1. 覆盖安装三件套；2. 打开 Blued 确认悬浮球；3. 进「身边」等 3 秒；4. 下拉刷新 2 次；5. 进同城等 3 秒；6. 回身边等 3 秒；7. 身边左滑 3 次（每次等 1 秒）；8. 身边 dump 一次；9. 导出完整日志。

**日志查找项**：boot 行 `build=074R28A1F2`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 `cls=BDNearbyHeaderView`；安装行的 `resolved_imp / slide / norm_addr / static_imp_match`（`static_imp_match=1` 即证明解析到的就是 ImageCorner 那条 `0x10192cfac`）；`insideChain` 窗口内 1 带 seq、窗口外 0 且 `seq=0`；`BDSETFRAME` **无数据行属预期**（停装）；旧 tag `074R27P1B` 行数应为 0（boot/inactive 行用新 tag）。白块仍 277 属正常；测完不要求重装 REV22。

## §7 自查表（与 §2.1 清单逐项一致）

| 检查项 | 结果 |
|---|---|
| active 探针合计 | **12 处**（P1 5 + Bundle 5 + SYNC/SETHEIGHT 2） |
| 是否有「探针 active 只有两处」类表述 | **已删除**（§2.2） |
| P1 / Bundle 计数 | 5 / 5（源码核对，非旧口径 6 / 7） |
| P1/Bundle 源码 diff | 空（本轮未改） |
| `initWithCoder:` 点名披露 | 是（§2.1 表、§2.3） |
| setHeight: 安装方式 | `class_addMethod`（本类），未动 |
| slide 归一化 | `_dyld_get_image_vmaddr_slide(0)` + 主镜像名含 "Blued" 确认；旧算法已删 |
| `owner_probe` | **未运行**，无原始日志行 |
| 冻结文件 diff | 空（10 个文件） |
| 新源码 `109` | 0 |
| dylib 旧 tag（`074R27P1B`/`074R26M1`/`074R28A1F1`/裸 `074R28A1`） | 0 / 0 / 0 / 0 |
| 零修法/零落点/零行为修改 | 是 |

## §8 证据缺口（不写修法落点）

1. 真机 `resolved_imp / slide / norm_addr / static_imp_match` 实际值（本轮无设备）。
2. 三步同周期成组数据（`insideChain=1` 且 `h` 相等的样本组）。
3. `bd_setFrame:` 的 owner 探测（本轮按裁决**未运行**，也未安装）。