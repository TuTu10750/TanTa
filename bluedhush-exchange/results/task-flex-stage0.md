# 任务 FLEX Stage 0 结果 · 沙箱编 arm64 libFLEX.dylib

- task_id: FLEX Stage 0 · build tag `FLEX-S0-20261209`
- 基线：FLEX 上游 `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`（2026-06-11 15:33:57 -0500，"Fix umbrella header warning"）
- 环境：Altare sg-sgp04（Ubuntu 24.04，clang 18.1.3，Theos `8167f59` 2026-11-07，iPhoneOS16.5.sdk）
- **Verdict：Stage 0 不通过（编不过）——编译阶段 100% 干净，唯一失败在链接：`ld64.lld: error: undefined symbol: ___isPlatformVersionAtLeast`**

---

## §0 结论先行

1. **175 个源文件（171 .m + 3 .mm + 1 .c）全部编译通过，0 编译错误**（编法 A、编法 B 各跑一遍，都是 175/175）。
2. **两种编法都倒在同一个链接符号上**：`___isPlatformVersionAtLeast`。这是 clang 为 `@available(...)` 生成的 compiler-rt 内建（FLEX 里有 12 处 `@available(iOS 26, *)`、23 处 iOS 13 等）。
3. **根因是沙箱工具链缺 Apple 平台的 compiler-rt builtins**，不是 FLEX 源码问题：
   - 全盘 `find / -name '*clang_rt*' | grep -i 'darwin\|ios'` → **0 命中**（只有 Linux 的 `libclang_rt.*-x86_64.a`）；
   - `iPhoneOS16.5.sdk/usr/lib/*.tbd` 里 `isPlatformVersionAtLeast` → **0 命中**（SDK 不导出它）；
   - clang 的 resource dir 只有 `lib/linux`，没有 `lib/darwin`。
4. **没有产出 dylib，因此 `builds-flex/` 保持空**（按 §1.5 只有编出才归档），也没有归档 LICENSE（同上）。
5. **FLEX 源码 0 改动**：`git status --porcelain` = 0 行（实测）。

---

## §1 逐条回应

### 1.1 拉取与 pin（完成）

- `git clone https://github.com/FLEXTool/FLEX.git /root/flex-src`（目录固定 `/root/flex-src`）
- `git checkout 63a6f58` → `git rev-parse HEAD` = **`63a6f588841e94e4c3adaa045ff16eb8163f0bb4`**
- `git log -1 --format=%ci` = **2026-06-11 15:33:57 -0500**
- `git status --porcelain` = **空**（0 行）

### 1.2 文件清点（实测，与调研值逐项对）

| 项 | 调研值 | 实测 | 说明 |
|---|---|---|---|
| `.m` | 171 | **171** | 一致 |
| `.h` | 261 | **Classes 下 254**；**全仓 261** | 差的 7 个在 `Example/`（6）与 `FLEXTests/`（1）：`Example/Realm/Dog.h`、`Example/Realm/Owner.h`、`Example/FLEXample/App/CommitListViewController.h`、`Example/FLEXample/App/Person.h`、`Example/FLEXample/MiscNetworkRequests.h`、`Example/FLEXample/Supporting Files/FLEXample-Bridging-Header.h`、`FLEXTests/Supporting Files/FLEXNewRootClass.h`。调研值应为全仓口径，**编译只用 Classes** |
| `.mm` | 3 | **3** | `Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm`、`Classes/Utility/Runtime/Objc/FLEXObjcInternal.mm`、`Classes/Network/FLEXFirebaseTransaction.mm` |
| `.c` | 1 | **1** | `Classes/Utility/Runtime/flex_fishhook.c` |
| 总行数 | 44,504 | **44,504** | `.m/.mm/.c` 合计，一致 |
| 同名头文件组数 | 60+ | **67** | 支持“不许扁平化”的结论 |

源文件清单已生成：`/root/flexbuild/flex-sources.txt`（175 行，`wc -l` 实测）。

### 1.3 编译

#### 1.3.1 编法 A（Theos `library` 目标）——已跑到只剩 1 个链接错误

工程目录 `/root/flexbuild`（独立于 FLEX 源码树与 BluedHush 工程），`Makefile` 关键内容：

```make
TARGET := iphone:clang:latest:7.0
ARCHS = arm64
include $(THEOS)/makefiles/common.mk
LIBRARY_NAME = FLEX
FLEX_FILES = <175 个绝对路径源文件，清单见 flex-sources.txt>
FLEX_CFLAGS = -fobjc-arc -Wno-unsupported-availability-guard -Wno-deprecated-declarations -Wno-error -I<搜索路径>
FLEX_OBJCCFLAGS = -std=gnu++11
FLEX_FRAMEWORKS = Foundation UIKit CoreGraphics ImageIO QuartzCore WebKit Security SceneKit UserNotifications AVFoundation
FLEX_LIBRARIES = z sqlite3 stdc++
FLEX_INSTALL_PATH = /usr/lib
include $(THEOS_MAKE_PATH)/library.mk
```

执行：`make -j1 DEBUG=0 MODULESFLAGS= ARCHS=arm64`（`THEOS=/root/theos`）

**过程中三个坑（都不是 FLEX 源码问题，全部用编译参数解决，未改一行源码）：**

1. **Theos 强制 `-Werror`**（`/root/theos/makefiles/common.mk:240` `_THEOS_INTERNAL_CFLAGS += -Werror`）→ 第一个错误是 `FLEXWindowManagerController.m:168:15: error: variable 'subtitle' set but not used [-Werror,-Wunused-but-set-variable]`。加 `-Wno-error`（**不是 `-w`**，警告照样打印，只是不中断构建）。
2. **Theos 默认开 `-fmodules`**（`targets/_common/darwin_tail.mk:22`）→ ObjC++ 文件 `FLEXFirebaseTransaction.mm` 在 SDK 16.5 的 libc++ 头上报一串 `error: reference to unresolved using declaration`（`__iterator/iterator.h:22` 等，`using_if_exists` 与模块的已知冲突）。用 `MODULESFLAGS=` 关掉（与 BluedHush 主工程同口径）。
3. **podspec 的 8 个框架不够**（Xcode 靠模块 autolink，我们关了 modules 就必须显式链）：
   - `_OBJC_CLASS_$_UNUserNotificationCenter` → 加 `-framework UserNotifications`
   - `_OBJC_CLASS_$_AVAggregateAssetDownloadTask` → 加 `-framework AVFoundation`
   加完这两个，链接错误从 3 个降到 **1 个**。

**最终错误（编法 A，`/root/flexbuild/build-A4.log` 尾）：**

```
ld64.lld: error: undefined symbol: ___isPlatformVersionAtLeast
>>> referenced by FLEXNavigationController.m:51 (/root/flex-src/Classes/Core/Controllers/FLEXNavigationController.m:51)
>>>               ...FLEXNavigationController.m.2b789f89.o:(symbol -[FLEXNavigationController viewDidLoad]+0xcc)
>>> referenced by FLEXTableViewController.m:53 (/root/flex-src/Classes/Core/Controllers/FLEXTableViewController.m:53)
>>>               ...FLEXTableViewController.m.2b789f89.o:(symbol -[FLEXTableViewController init]+0x20)
>>> referenced 131 more times
clang++: error: linker command failed with exit code 1 (use -v to see invocation)
```

编译计数：`grep -c 'Compiling'` = **175**，`grep -c 'error:'`（编译阶段）= **0**；只有 1 条编译警告（`FLEXHierarchyTableViewController.m:140` 的 `-Wincompatible-pointer-types`，FLEX 自身代码，未改）。

#### 1.3.2 编法 B（直接 clang）——同样只剩这一个符号

完整 argv 见 `/root/flexbuild/build-B3.log` 第 2 行（`+ clang ...`），关键参数：

```
clang -target arm64-apple-ios16.5 -fuse-ld=/usr/lib/llvm-18/bin/ld64.lld \
  -Wl,-platform_version,ios,16.5,16.5 -Wl,-arch,arm64 \
  -dynamiclib -fobjc-arc -arch arm64 -isysroot /root/theos/sdks/iPhoneOS16.5.sdk \
  -I<40 条搜索路径> -Wno-unsupported-availability-guard -Wno-deprecated-declarations \
  <175 个源文件> \
  -framework Foundation -framework UIKit -framework CoreGraphics -framework ImageIO \
  -framework QuartzCore -framework WebKit -framework Security -framework SceneKit \
  -framework UserNotifications -framework AVFoundation \
  -lz -lsqlite3 -lstdc++ -o /root/flexbuild/libFLEX-B.dylib
```

B 的两个前置调整（同样是构建参数，不是源码）：
- 默认 clang 调 GNU ld（`/usr/bin/ld: unrecognised emulation mode: llvm`）→ 显式 `-fuse-ld=/usr/lib/llvm-18/bin/ld64.lld`；
- ld64.lld 要求 `-platform_version` 与 `-arch`（Theos 平时替我们包了这层）→ 显式 `-Wl,-platform_version,ios,16.5,16.5 -Wl,-arch,arm64`。

**最终错误（`build-B3.log`）：**

```
ld64.lld: error: undefined symbol: ___isPlatformVersionAtLeast
>>> referenced by /tmp/FLEXExplorerViewController-aedbbc.o:(symbol _FLEXIsDefaultSkippedView+0x40)
>>> referenced by /tmp/FLEXExplorerToolbar-46c33b.o:(symbol -[FLEXExplorerToolbar initWithFrame:]+0xf88)
>>> referenced 9 more times
clang: error: linker command failed with exit code 1 (use -v to see invocation)
```

→ **两种编法、两条完全不同的链接路径，倒在同一个符号上**，根因与构建系统无关。

### 1.4 产物核验

**跳过**（未编出 dylib，按任务书 §1.4 前置条件）。

### 1.5 归档

**跳过**（未编出 dylib）。**实测 `bluedhush-exchange/builds-flex/` 目录并不存在**（任务书 §0.4 写「目前是空的」，实测 `ls -d` 报不存在；因空目录不入 git，本轮按 §1.5「编出才归档」未创建）；FLEX LICENSE 与 5 个第三方 LICENSE 未归档（§1.5 只在编出时执行），但已实测存在，下一轮可直接取：

- `LICENSE`（仓库根，BSD 3-clause）
- `Classes/Network/PonyDebugger/LICENSE`
- `Classes/Network/OSCache/LICENSE.md`
- `Classes/GlobalStateExplorers/DatabaseBrowser/LICENSE`
- `Classes/GlobalStateExplorers/Keychain/SSKeychain_LICENSE`
- `Classes/GlobalStateExplorers/SystemLog/LLVM_LICENSE.TXT`

### 1.6 失败路径（按任务书要求写全）

**① 第一个错误原文 + 上下文（编法 A 最终版）**

```
==> Linking library FLEX (arm64)…
ld64.lld: warning: Option `-ios_version_min' is not yet implemented. Stay tuned...
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
ld64.lld: error: undefined symbol: ___isPlatformVersionAtLeast
>>> referenced by FLEXNavigationController.m:51 (/root/flex-src/Classes/Core/Controllers/FLEXNavigationController.m:51)
>>>               ...:(symbol -[FLEXNavigationController viewDidLoad]+0xcc)
>>> referenced by FLEXNavigationController.m:70 (.../FLEXNavigationController.m:70)
>>>               ...:(symbol -[FLEXNavigationController viewWillAppear:]+0x60)
>>> referenced by FLEXTableViewController.m:53 (.../FLEXTableViewController.m:53)
>>>               ...:(symbol -[FLEXTableViewController init]+0x20)
>>> referenced 131 more times
clang++: error: linker command failed with exit code 1 (use -v to see invocation)
```

**② 触发文件 + 行号**：`/root/flex-src/Classes/Core/Controllers/FLEXNavigationController.m:51`（首个引用点）；共 134 处引用（`referenced 131 more times` + 3 处明列）。

**③ 完整编译命令**：见 §1.3.1 的 Makefile 变量与 `make -j1 DEBUG=0 MODULESFLAGS= ARCHS=arm64`；B 的完整 argv 见 `/root/flexbuild/build-B3.log` 第 2 行。

**④ 沙箱环境（实测）**
- clang：`Ubuntu clang version 18.1.3 (1ubuntu1)`，`Target: x86_64-pc-linux-gnu`
- SDK：`/root/theos/sdks/iPhoneOS16.5.sdk`（路径名 16.5；沙箱没有 `xcrun`，无法执行 `xcrun --sdk iphoneos --show-sdk-version`，以 SDK 目录与 `-target arm64-apple-ios16.5` 为准）
- Theos：`/root/theos`，HEAD `8167f59`（2026-11-07 06:00:32 +0000）
- 编前内存：`/sys/fs/cgroup/memory.current` = **593,309,696 B**（约 566 MiB）；编译用 `-j1`

**⑤ 已排除的可能原因（每条都有实测依据）**
- **不是文件漏了**：175 个源文件全部在清单里（`.m` 171 + `.mm` 3 + `.c` 1），A 与 B 的 `Compiling` 计数都是 175；
- **不是 `-I` 少了**：Package.swift 当前实测是 **40 条** `headerSearchPath`（任务书写的 35 条是旧值/误记），40 条全部给出，且无“找不到头文件”错误；
- **不是框架少了**：8 个 podspec 框架 + 补的 UserNotifications / AVFoundation 全部链接后，只剩 1 个符号错误；
- **不是 modules 问题**：A3 关掉 modules 后 libc++ 报错消失，编译 175/175 全过；
- **不是 `-Werror` 问题**：加 `-Wno-error` 后编译全过；
- **不是 SDK 不导出**：`grep -rl isPlatformVersionAtLeast /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/*.tbd` = 0；
- **不是 FLEX 源码**：`git status --porcelain` = 0 行，源码与上游 `63a6f58` 逐字节一致。

**⑥ 结论**：沙箱缺 Apple 平台 compiler-rt builtins（`libclang_rt.ios.a`），而 FLEX 的 `@available` 需要它。**没有改源码、没有降 SDK、没有加 `-w`、没有删文件。**

---

## §2 铁律自查

| 铁律 | 结果 |
|---|---|
| ㉓ 不改 FLEX 源码 | ✅ `git status --porcelain` = 0；未改任何 .m/.h/.mm/.c |
| ㉔ 不碰 BluedHush 主工程 | ✅ 未改 `projects/bluedhush/` 任何文件；未产三件套；`builds/` 未覆盖 |
| ㉕ 只写结果文件与 builds-flex | ✅ 本轮只新增 `results/task-flex-stage0.md`；`builds-flex/` 未写入（无产物） |
| ㉖ 数字全部实测 | ✅ 每个数字附命令口径（见 §1.2、§1.3、§1.6） |
| 两种编法都跑过 | ✅ A（Theos library）+ B（直接 clang），完整日志都在 `/root/flexbuild/` |
| 不许第三种编法 | ✅ 未尝试 |

日志指纹（sha256）：

| 日志 | SHA-256 |
|---|---|
| build-A.log（首次，`package` 目标错） | `8a54aab8017325da4bb406ea1e204f31e8d662a8a1e4864c44915bc985716aaa` |
| build-A2.log（加 -Wno-error 后，modules 冲突） | `645c4e15d190a67ff6fdcf607ab8df6435a99c248945fe57961bbb7730f6d8b5` |
| build-A3.log（关 modules，3 个链接错误） | `46887daf890f6750c42181b384bec1980337920462e1ba820f0a25bbfe1c74fb` |
| build-A4.log（补 2 框架，1 个链接错误） | `0e63a021d05858522d3edee2c667aa1f958db8b31e9b33c5d9ee7da1cc161fa7` |
| build-B.log（默认 ld，emulation 错） | `7f99d6d97738b7c6c6dc4eef5b5d9efabe6952a71fc542f9c41edd53f9df433b` |
| build-B2.log（ld64.lld，缺 platform_version） | `c934fd16b6bef8b3500c7a7764bc23cc17577b10d583fbcd7320ff85ed37f1d4` |
| build-B3.log（最终，同一符号错） | `8b792737f04be0d7ac39ace76c42cf1917b7247de74cf159f4f6048d284665e3` |

## §3 验收

### 3.1 静态检查

- FLEX 源码 0 改动 ✅
- BluedHush 工程 0 改动 ✅
- 175 源文件清单存在且完整 ✅
- 两种编法命令 + 完整输出都在 ✅
- 第一个错误、触发文件行号、环境、排除项齐全 ✅
- 无产物、无归档、无 LICENSE（按 §1.5 条件）✅

### 3.2 判定

**Stage 0 不通过（编不过）** —— 触发条件全部满足：两种编法都跑过、第一个错误原文+文件+行号已写、FLEX 源码 0 改动。

含义：沙箱工具链（Linux clang 18.1.3 + Theos）**缺 Apple compiler-rt builtins**，无法直接产出 Mach-O dylib。这与 FLEX 源码质量无关——编译阶段 175/175 全过。

### 3.3 给父侧的三条路（本轮不擅自执行）

1. **补 compiler-rt（推荐）**：从 Xcode 取 `libclang_rt.ios.a`（`Toolchains/XcodeDefault.xctoolchain/usr/lib/clang/<ver>/lib/darwin/`）放进沙箱，链接加 `-lclang_rt.ios`。这是 Xcode 正常编译时隐式做的事，补上即等价于官方构建。
2. **升级/更换工具链**：换一个自带 darwin builtins 的交叉工具链（如 theos 官方 macOS 环境或 cctools-port 全套）。
3. **允许 shim（不推荐）**：自己实现 `__isPlatformVersionAtLeast`。能编过，但会把 `@available` 的判定改成我们自己的语义，属于改变运行时行为，**本轮按铁律没做**。

> 注意：换旧版 FLEX 提交也不能解决——`@available` 是这个工具链缺 builtin 导致的，只要源码里有 `@available(iOS X, *)` 且部署目标低于 X，就会生成该符号。

## §4 交付

- 结果文件：本文件 `bluedhush-exchange/results/task-flex-stage0.md`
- 产物：**无**（`builds-flex/` 未写入）
- 代码提交：无（本轮不产生 Ai-TuTu 代码提交）
- 沙箱现场：`/root/flex-src`（FLEX，clean）、`/root/flexbuild`（Makefile、flex-sources.txt、7 份日志）

## §5 未闭合 / 留给下一轮

1. Stage 0 结论为「不通过」，Stage 1（最小 tweak + dlopen + showExplorer）**不具备前置条件**，等父侧定工具链方案。
2. 本轮未验证：`otool -L` 依赖、`LC_ID_DYLIB` install name、FLEXManager 符号、体积——都依赖产物，无产物即无数据，不编造。
3. fishhook 冲突：本轮只编 dylib、不链接宿主，**发现不了宿主侧 `rebind_symbols` 重复符号**（任务书 §0.2 已注明，此处照录，不声称已排除）。
4. 私 API（`FLEXWindow.m:33-45`、`FLEXExplorerViewController.m:445-451`）在 iOS 27 上是否还在：Stage 1 真机验，本轮不下结论。
5. 沙箱配额实测：编前 `memory.current` 593 MB；`-j1` 下峰值未超限（构建全程无 OOM）。

## §6 TanTa 推送提交

- 首次推送：**`f6ea82c`**（TanTa `main`，推送时间 2026-12-09 13:22 CST，含本文件）。
- 回填/修正：见本条之后的 `backfill` 提交（内容：本段提交号 + §1.5 目录事实修正）。
