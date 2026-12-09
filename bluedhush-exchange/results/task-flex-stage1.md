# 任务 FLEX Stage 1 结果 · 最小测试 tweak（沙箱侧完成，C-2 待真机）

- task_id: FLEX Stage 1 · build tag `FLEX-S1-20261209`
- 基线：`builds-flex/libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（原样使用，未重编）
- 环境：Altare sg-sgp04（Ubuntu 24.04，clang 18.1.3，Theos `8167f59`，iPhoneOS16.5.sdk）
- **状态：沙箱侧交付完成（0 error 编过、包内容逐项核过）；C-2 三项未知必须真机回答，本文件全部标「待真机」**

---

## §1 逐条回应

### 1.1 最小测试 tweak（独立工程）

- 工程：沙箱 `/root/flextest`；仓库 **Ai-TuTu `projects/flextest/`**（独立目录，未碰 `projects/bluedhush/` 任何文件）。
- 文件：`Tweak.xm`（Objective-C++，Logos `%ctor`）、`Makefile`、`control`、**`FLEXTest.plist`**（Theos 的 filter 描述，任务书没列但必须有，否则无法限定 `com.danlan.xiaolan`）、`vendor/libFLEX.dylib`、`vendor/licenses/`（7 份）。
- **只做四件事**（实测代码）：
  1. `%ctor` 里只有两行：`BHFTLog(@"[BHFlexTest] ctor")` + `dispatch_after(1.0s)` 建球；**没有** dlopen、**没有** showExplorer。
  2. 球点按回调才 `dlopen`（A→B），再 `objc_getClass("FLEXManager")`、`sharedManager`、`showExplorer`。
  3. 点按是 toggle：`gFTShown` 为假走 show，为真走 hide。
  4. 每个关键动作一行日志（见 1.6）。
- 测试球：40pt 红色圆形，白字 `FLEX`，默认右下角，可拖动，单击 toggle；窗口 `windowLevel = UIWindowLevelAlert + 1.0`（2001），窗口 frame 就是 40×40（只收自己矩形内触摸）；未用三击主球；**未监听 `UIApplicationDidBecomeActiveNotification`**。
- 主线程：`showExplorer` / `hideExplorer` 都包在 `dispatch_async(dispatch_get_main_queue(), ...)` 里。
- 与 FLEX 零链接依赖：只声明最小 `@interface FLEXManager`，用 `objc_getClass` 动态取类。实测 `llvm-objdump` 依赖里 **`FLEX.dylib` 出现 0 次**。

### 1.2 dlopen 两条候选路径（代码都写了，顺序 A→B）

| 候选 | 路径来源 | 运行时完整路径 |
|---|---|---|
| **A（首选）** | `dladdr((void*)&BHFTTryDlopen, &info)` 取自身 dylib 路径 → 同目录 `libFLEX.dylib` | `/var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib` |
| **B（备选）** | 写死 FLEXLoader 老路 | `/Library/Application Support/FLEXLoader/libFLEX.dylib` |

- 顺序写死：先 A，A 成功置 `gFTLoaded` 就不再试 B；A 失败记 `dlerror()` 原文再试 B；两条的 `dlerror()` 各自单独一行（不混）。
- 落盘路径（deb 内实测）：
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/FLEXTest.dylib`（测试 tweak）
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`（FLEX 副本，与 A 同目录）
- install name `/usr/lib/FLEX.dylib` **未改**（它是 dylib 自己的 LC_ID_DYLIB，dlopen 用文件路径）。
- 签名：**Theos 打包默认不签名**，与 REV20 完全同一流程由 Arue 自签安装；Minis 未做 `ldid -S`、未改 entitlements、未用任何证书重签。

### 1.3 测试 deb

- `Package: com.aitu.bluedhush.flextest` / `Name: FLEXTest` / `Version: 1.0.0-1` / `Architecture: iphoneos-arm64` / `Depends: mobilesubstrate (>= 0.9.5000)`
  - 注：`control` 里写 `Version: 1.0.0`，Theos 打包自动追加 `-1`，实测 deb 版本正是 **1.0.0-1**（与任务书一致）。
- filter：`FLEXTest.plist` = `{ Filter = { Bundles = ( "com.danlan.xiaolan" ); }; }`（**只写这一个**，包内已核）。
- 包内容（实测 12 个条目）：
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/FLEXTest.dylib`（53,268 B）
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/FLEXTest.plist`
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`（1,571,988 B，**包内 SHA 实测 `ba7db9da…`，与 `builds-flex/libFLEX.dylib` 一致**）
  - `var/jb/usr/share/doc/com.aitu.bluedhush.flextest/` 下 **7 份 LICENSE**
- **不含任何 BluedHush 文件**：包内 `*BluedHush*` 命中 0。

### 1.4 真机步骤（给 Arue，照 §1.4 七步做）

1. 按装 REV20 的同一流程自签安装 `FLEXTest.deb`（不卸 REV20）。
2. 进 Blued 身边页，看右下角红色 `FLEX` 球；确认日志有 `[BHFlexTest] ctor`。
3. 点球 → 期望 `dlopen try …` → `dlopen ok …` → `FLEXManager got` → `networkObserverEnabled=0` → `showExplorer called`，FLEX 工具条弹出。
4. 私 API 两半：看状态栏是否正常；点工具条 Views 打开层级页。
5. 层级不冲突：FLEX 开着时球应仍可见（2001 > FLEX 的 1999）；再点球 → `hideExplorer called`，FLEX 关。
6. Blued 是否正常：下拉刷新一次 + 进聊天列表一次，看有没有闪退。
7. 卸载测试包（只卸它），重进 Blued 确认球消失、一切正常。

### 1.5 失败路径（模板已备，等真机日志填）

- dlopen 失败：A/B 两条 `dlerror()` 原文、两条完整路径、两个 dylib 的落盘路径与签名方式、沙箱环境——**结果文件里已备好字段，真机回来直接填，不编造**。
- 弹不出：看 `showExplorer called` 之后有无异常行、是否卡 `NSAssert(NSThread.isMainThread)`、状态栏变化、系统日志。
- 一弹就闪退：要 `.ips` 全文 + 闪退前最后 20 行 `BHFlexTest.log` + 网络监控必须是 0（代码里每次 show 前都读 `flex_networkObserverEnabled` 并打日志）。

### 1.6 日志（独立文件，格式逐条对齐）

写入 `Documents/BHFlexTest.log`（与主插件 `BHOverlay.log` 分开），每行 `[yyyy-MM-dd HH:mm:ss] [进程名] 内容`：

`[BHFlexTest] ctor` / `ball created level=…` / `ball tap` / `dlopen try <路径>` / `dlopen ok <handle>` / `dlopen fail <dlerror 原文>` / `FLEXManager got` / `FLEXManager nil` / `networkObserverEnabled=<0/1>` / `showExplorer called` / `hideExplorer called`。

二进制串实测（`strings -a FLEXTest.dylib`，各 1 处）：`BHFlexTest] ctor`、`ball tap`、`dlopen try`、`dlopen ok`、`dlopen fail`、`FLEXManager got`、`FLEXManager nil`、`showExplorer called`、`hideExplorer called`、`networkObserverEnabled`（2 处，含读 key）。

### 1.7 构建日志

- TanTa **`results/task-flex-stage1-build.log`**（128 行，SHA-256 `58fae0618823342c08e5c93122ca5cb58243f74a15ce1f4f06434478b4aecf2a`）
- 内容三块：① 构建命令 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`；② 实际构建输出（Preprocessing/Compiling/Linking/Signing/打包，2 条 ld64 历史 warning，0 error）；③ **`make -n` 展开的真实命令原文**（111 行，含完整 clang++ 编译与链接 argv），补上 Stage 0 系列“只有一行 Linking”的缺口。

---

## §2 铁律自查

| 铁律 | 结果 |
|---|---|
| 不改 FLEX 源码 | ✅ `/root/flex-src` 未动（`git status` 0 行，本轮只读它取第 7 份 LICENSE） |
| 不碰 BluedHush 主工程 | ✅ `projects/bluedhush/` 0 改动；`builds/` 未动；未产 BluedHush 三件套 |
| 只写 results 与 builds-flex/stage1 | ✅ 只新增 `results/task-flex-stage1.md`、`results/task-flex-stage1-build.log`、`builds-flex/stage1/*` |
| 数字全部实测 | ✅ 每个数字附命令（§1、§4） |
| 最小闭环 | ✅ 无 replacement、无 BD* hook、无网络、无面板、无开关；只有 `%ctor`+球+dlopen+show/hide |
| `%ctor` 不 dlopen / 不 show | ✅ 只有一行日志 + 延迟建球 |
| 主线程 | ✅ show/hide 都 `dispatch_async(main)` |
| 不自动 show | ✅ 无 DidBecomeActive 监听 |
| 测试包与主插件不冲突 | ✅ 包名/版本/tweak 名全不同，可单独卸载 |

## §3 验收

### 3.1 静态检查（全过）

- 3 个必需文件 + filter plist 齐 ✅
- 四件事、无越界 ✅
- 球 40pt、红色、`FLEX` 白字、右下、可拖、单击 toggle、level 2001 ✅
- dlopen A/B 都在代码里、顺序写死、失败分支分记 ✅
- 包名/版本/描述/依赖/目标 bundle 全对 ✅
- 包内 7 份 LICENSE、libFLEX SHA 与归档一致、无 BluedHush 文件 ✅
- 编译 0 error；2 条 warning 均为 ld64 历史选项提示（非源码） ✅
- 完整日志（含 `make -n` 展开命令）已上 TanTa ✅

### 3.2 结局

**沙箱侧完成，真机未测** —— 测试包已就绪，C-2 三项等 Arue 真机日志。

### 3.3 C-2 三项未知（每项只取一个结论）

| 项 | 结论 | 判据（真机后填） |
|---|---|---|
| C-2① FLEX 能不能跑 | **待真机** | 工具条弹出 + 状态栏正常 + 层级页能开 = 能跑；弹不出/闪退 = 不能，按 §1.5 记录 |
| C-2② 私 API 在不在（iOS 27） | **待真机** | 状态栏无错位/消失 + Views 层级页正常 = 未见故障；错位/闪退 = 疑似不在 |
| C-2③ 自签 dlopen 过不过 amfi | **待真机** | 日志 `dlopen ok` = 过（记 A 还是 B）；两条都 `dlopen fail` = 不过，贴两条 `dlerror()` 原文 |

## §4 交付（四句话）

1. **libFLEX.dylib 来源**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（包内实测一致，未重编）。
2. **测试 tweak 代码提交**：Ai-TuTu `projects/flextest/`，**`12541bb`**（首版，GitHub API 时间 2026-12-09 14:55:20 CST）+ **`d6b23c4`**（control 版本修正，API 时间 2026-12-09 14:56:18 CST）。
3. **沙箱产物**：`/root/flextest/rootless/com.aitu.bluedhush.flextest_1.0.0-1_iphoneos-arm64.deb`，**512,868 B**，SHA-256 `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f`；`FLEXTest.dylib` 53,268 B，SHA-256 `7ca86fce3ecbcfaa785febb9084fa7ea8a95cf3dfee51bbca3c4ceb67a3e6b61`。
4. **TanTa 归档**：`builds-flex/stage1/FLEXTest.deb` 512,868 B，SHA-256 **`c8e53c1e…`（与第 3 条一致）**；`builds-flex/stage1/FLEXTest.dylib` SHA-256 **`7ca86fce…`（一致）**。

## §5 本轮发现的两处口径差（如实记录）

1. **LICENSE 不是 6 份而是 7 份**：`builds-flex/` 里 Stage 0 只归档了 6 个（根 `LICENSE` + PonyDebugger / OSCache / DatabaseBrowser / SSKeychain / LLVM），**漏了 `Classes/Utility/APPLE_LICENSE`**（APPLE PUBLIC SOURCE LICENSE 2.0，19,833 B）。本轮测试包按任务书“7 份”补齐（从 FLEX 源码树只读复制），并已核包内 7 个。**建议父侧把 APPLE_LICENSE 补进 `builds-flex/`**（本轮按铁律没动 `builds-flex/` 根目录）。
2. **filter 必须单独一个 plist**：任务书 §1.1 说工程“只有 3 个文件”，但 Theos 的 bundle filter 必须由 `FLEXTest.plist` 提供，否则会全 App 注入。本轮加了第 4 个文件，已写进交付清单。

## §6 未闭合（本轮不做）

1. C-2 三项未知全部待真机（本文件不写结论）。
2. 真机 `.ips` / 截图 / dump 未收到，失败路径的字段已备好但为空。
3. 增强分类球、`BHSwitch_flex_debug` 开关、面板集成 = Stage 2，本轮 0 行相关代码。
4. 网络监控开关：代码只读 `flex_networkObserverEnabled` 并记日志，**不写**该 key；若真机日志显示 =1，说明 FLEX 默认开了，需要 Stage 2 在 show 前强制关（本轮只记录）。
5. 候选 B 的 `/Library/Application Support/FLEXLoader/` 在自签环境是否可写未验（真机 A 若通就不会试 B）。

## §7 TanTa 推送提交

- 首次推送：**`dd9595a`**（TanTa `main`，GitHub API 实测提交时间 **2026-12-09 14:57:55 CST**（UTC 06:57:55）；含 `results/task-flex-stage1.md`、`results/task-flex-stage1-build.log`、`builds-flex/stage1/*`）
- 回填：`__PUSH2__`（内容：本段推送信息）
