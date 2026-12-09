# 任务 FLEX Stage 0 · 沙箱编通：把 FLEX 源码编成 arm64 的 libFLEX.dylib

- task_id: FLEX Stage 0 · build tag `FLEX-S0-20261209`
- 基线：FLEX 上游提交 `63a6f58`（2026-06-11，Fix umbrella header warning，master 最新提交；起草前已用 GitHub API 核对提交信息与提交时间——不要用 release 5.22.10，那是 2022-10-20 的旧版，太旧）
- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage0.md`
- 编译：沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Theos `/root/theos`，iPhoneOS16.5.sdk，clang 18.1.3），不走 GitHub Actions；产物归档 TanTa `bluedhush-exchange/builds-flex/`（Stage 0 专用目录，见 §0.4）
- **本轮目标只有一个：编出 dylib。** 不碰面板、不接球、不碰真机、不改 FLEX 源码、不动 BluedHush 主工程。**编不过就停**，把第一个错误写进结果文件，不要硬改源码绕过去。

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮的对照已做完，就是调研报告（见 §0.2），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄 Enhancer M-2~M-6 替换逻辑导致栈溢出闪退的教训仍有效）。**适用范围写清楚：FLEX 是第三方开源库（BSD 3-clause），不是原版 BluedHush 插件**——本轮不改 FLEX 源码、不抄原版插件的任何实现，只是把 FLEX 当作一个独立的库原样编译成 dylib；“不直接照抄”这条针对的是原版插件的手法，不是针对“用开源库”本身。以后接线进面板（Stage 2）时，FLEX 的调用方式（dlopen + `objc_getClass("FLEXManager")` + `showExplorer`）按我们自己的运行时机制写，不照搬 FLEXLoader 的 `%ctor` 自启逻辑。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- 行号铁律：任务书与结果文件里的行号、SHA、大小一律以实测为准，禁止凭记忆写。本任务书 §0.5 的 FLEX 文件清单是起草分身对调研报告逐项复核的（报告 SHA 见 §0.5）；凡写了行号、文件数的，都是实测过的；凡没写行号的，执行时先 grep / `find` 再动手。
- 提交口径：结果文件写清三句话——FLEX 源码取自哪个提交（hash + 时间）、沙箱里编出的 dylib 是哪个 SHA、TanTa 归档的 dylib 是哪个 SHA；两者必须一致，不一致写清原因。
- 同一修法最多两轮：**本轮是编译 spike，不是修法，不占修法轮次**；Stage 1 / Stage 2 是下一轮的事（见 §5）。

### 0.1 为什么要先跑 Stage 0（本轮的全部问题输入）

调研报告（`flex-integration-research.md`，358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`；结论“有条件能集成”，路线 A：FLEX 单独编 `libFLEX.dylib` + dlopen 按需加载，入口挂在面板「增强」分类球下新增的功能球上，默认不开）：

- **最大未知数是 C-1：沙箱能不能编过。** Altare 沙箱 Theos 用 iPhoneOS16.5.sdk，FLEX master 2026 年的提交面向 Xcode 26 / iOS 26 SDK（2026-04-20 "Support Xcode < 26"）。FLEX 若用了 iOS 17+ 才有的 API 且无 `@available` 守卫，在 16.5 SDK 下直接编不过。——这是 Stage 0 必须先验的项，**无法只看源码下定论**，必须实测。
- **第二未知数是自签环境 dlopen，但那是 Stage 1 的事。** 所有 loader 都写死 rootful 越狱路径 `/Library/Application Support/...`；自签环境下 dylib 放哪、怎么签名、amfi 放不放行 dlopen，搜遍 GitHub 没有答案。**本轮不验 dlopen、不碰真机**，只验“编不编得出来”。
- **本轮不回答的问题**：iOS 27 上 FLEX 能不能跑（无公开证据，Stage 1 真机验）；FLEX 窗口与我们的入口球窗口打不打架（报告 §5 已算过数字：球 2001 层压 FLEX 1999 层，Stage 2 接线时再验）；网络监听默认关（FLEX 自带，Stage 2 再加保险）。
- **Verdict**：Stage 0 只有两个结局——编出（往 Stage 1 走）或编不过（停，报告第一个错误）。没有第三种结局，不许写“差不多编过了”。

### 0.2 调研报告结论（本轮编译的全部依据）

1. **FLEX 本体事实（报告 §1，仓库文件树 API + `wc -l` 实测）**：纯 Objective-C/C/C++，Classes 下 .swift 文件 0 个；Classes 3.3 MB；.m 171 个、.h 261 个、.mm 3 个、.c 1 个；.m/.mm/.c 合计 44,504 行；podspec 版本 5.22.10（只作版本参考，**基线不用它**）；最低 iOS 9.0（`FLEX.podspec:34`）；ARC（`requires_arc = true`，`FLEX.podspec:39`）；依赖框架 Foundation、UIKit、CoreGraphics、ImageIO、QuartzCore、WebKit、Security、SceneKit（`FLEX.podspec:37`）；依赖库 z、sqlite3、stdc++（`FLEX.podspec:38、40`，C++ 标准库因 3 个 .mm）；编译选项 `-Wno-unsupported-availability-guard`、`-Wno-deprecated-declarations`、C++ 标准 gnu++11（`FLEX.podspec:41-44`；Package.swift cxxLanguageStandard）；图标全部以 hex 字节数组嵌在代码里（`FLEXResources.m`），无 .xib / .storyboard / 图片资源包要带；入口伞头 `#import "FLEX.h"`（`Classes/FLEX.h`）；Classes 下 `#if DEBUG` / `#ifdef DEBUG` **0 处**——不需要定义 DEBUG 就能编。
2. **不要扁平化复制（报告 §2 路线 C，失效分析）**：buginux `build_dylib.sh:17` 把 `FLEX/Classes` 下全部 .h/.m `cp` 到一个 `src/` 平目录再一次编完，**现版 FLEX 跑不通**，三个硬伤：① 同名文件冲突——现版 Classes 里有 60+ 组重名头文件（例如 `FLEX.h`、`FLEXManager.h`、`FLEXExplorerToolbar.h` 在 `Classes/` 和 `Classes/Headers/` 各有一份；`FLEXTableViewCell.h` 等在多个子目录重复），扁平复制会互相覆盖；② 漏文件——脚本只拷 `.h`/`.m`，漏了 3 个 `.mm`（FLEXSwiftInternal.mm、FLEXObjcInternal.mm、FLEXFirebaseTransaction.mm）和 1 个 `.c`（flex_fishhook.c），编出来缺符号；③ 缺框架——脚本没链 WebKit、Security、SceneKit。**本轮只参考它的 clang 参数形状**（`-dynamiclib -fobjc-arc -mios-version-min`），不许复用扁平化思路。
3. **头文件搜索路径 35 条（报告 §3.2，Package.swift:67-101 全表）**：保留目录结构编，`-I` 从 `Classes` 到 `Utility/Keyboard` 逐条加，一条不许漏；漏一条就可能出现“找不到头文件”的假失败，验收时分不清是真编不过还是路径没给全。
4. **已知的坑（报告 §3.3，带出处）**：
   - SDK 版本坑（最大）：见 §0.1。
   - fishhook：`Classes/Utility/Runtime/flex_fishhook.c` 是 Facebook fishhook 的改名版，全局符号 `rebind_symbols`；如果宿主 App 自己也静态链了 fishhook（Blued 未证实），链接期会报重复符号——Stage 0 编译时即能发现（本轮只编 dylib，不链接宿主，发现不了宿主侧重复符号；结果文件里写清这一点，不许声称“已排除 fishhook 冲突”）。
   - 私 API：`FLEXWindow.m:33-45` 的 `+initialize` 用 `class_addMethod` 给自己加 `_canAffectStatusBarAppearance` 与 `_canBecomeKeyWindow`（注释明说 "it is private API"）；`FLEXExplorerViewController.m:445-451` 的 `statusWindow` 在 iOS 16 以下用 `valueForKey:@"_statusBarWindow"` 取状态栏窗口。——本轮只编译，私 API 在 iOS 27 上是否还在是 Stage 1 真机验的事，不许在本轮下结论。
   - 无 DEBUG 宏依赖、资源零负担、符号冲突面小（FLEX 类/分类/函数基本都带 `FLEX` 前缀；我们的 BH* 符号与之无重叠）——都是好消息，写进结果文件当已确认项。
5. **预编译体积参考（报告 §1）**：buginux 仓库里旧版编出的 libFLEX.dylib 实测 1,648,412 B；现版只会更大。**本轮编出的实际大小以实测为准，不许拿 1.6 MB 当结论写。**

### 0.3 GitHub 先例（dlopen 模式是老路，源码编入无先例）

调研报告 §7（GitHub 实测，按新旧排序）：

- XueshiQiao/FLEXLoader（★230，2026-09-06 仍更新）：越狱插件，`%ctor` 读开关 → `dlopen(/Library/Application Support/FLEXLoader/FLEXDylib.dylib)`；另有 Xcode 工程 FLEXDynamicLibProject 编 dylib。
- buginux/FLEXLoader（★70，2025-12-01）：同上，另附 `build_dylib.sh`（见 §0.2 第 2 条的失效分析）；`%ctor` 里还监听 `UIApplicationDidBecomeActiveNotification` 自动 show。
- XueshiQiao/FLEXDynamicLibProject（★25，2026-06-11 更新）：Xcode 动态库工程，思路与路线 A 相同，但要求往 Xcode.app 里拷旧版 `.xctemplate` / `.xcspec`（Xcode 4.6 时代的做法），且需要 macOS + Xcode——我们的构建在 Altare 沙箱（Linux + Theos 交叉编译），没有 Xcode，**此路不通**，只能参考它的工程结构。
- **没有“源码编进 Theos tweak”的先例**：搜到的全部是“先编 dylib、再 dlopen”，没有人把 FLEX 171 个源文件直接塞进一个 Theos tweak 里编。**本轮就是第一个在 Theos 沙箱里编 FLEX 的人**，结果文件里如实写“无先例，本轮实测”，不许编一个“别人就是这么编的”对照。
- **没有 rootless / 自签环境的先例**：所有 loader 都写死 `/Library/Application Support/...`（rootful 越狱路径）。自签环境下 dylib 放哪、怎么签名、dlopen 能不能读到，是我们独有的坑，Stage 1 实测，本轮不碰。
- douxinchun/RootlessFLEXLoader（★1，2025-01-14）：名字带 Rootless，但仓库 README 取不到（404），无法核实做法——不许引用它当证据。

### 0.4 回滚与归档基线

**当前设备应为 REV20**（条件交付，0 致命 0 中危 2 低危；三件套 deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`，在 `~/workspace/your_files/` 有存档；探针版 P-1 三件套在 `~/workspace/your_files/probe-p1/`，只用于采数据）。**本轮不产 BluedHush 三件套，不碰设备，不用回滚。** Stage 0 的产物（若编出）归档到 TanTa `bluedhush-exchange/builds-flex/` 下的独立文件 `libFLEX.dylib`——**不许覆盖 `bluedhush-exchange/builds/` 里的 BluedHush 探针版三件套**（那是 P-1 探针正在用的，覆盖即事故）。`builds-flex/` 里目前是空的，第一次归档只放 `libFLEX.dylib` 一个文件。

沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Ubuntu 24.04，新加坡节点）：真实配额按 cgroup 算——1.65 核 CPU、约 4.4 GiB 内存（`memory.max` 4724461568）、15 GiB 盘；`nproc` / `free` / `df` 报的 16 核 / 约 125 GiB / 876 GiB 是宿主机整机数字，**别按它规划**。编译用 `-j1` / `-j2`，编前先看 `memory.current`。工具链：clang 18.1.3、Theos `/root/theos`、iPhoneOS16.5.sdk、JDK 17。Minis 的安装指令在 `/var/minis/skills/altare-run/scripts/altare-run.sh`，免密通道已通。

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | 调研报告 `flex-integration-research.md`（358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`） | §0 结论先行（路线 A + 三个前置条件）、§1 本体事实、§2 四条路线对比、§3 Theos 难点、§6 兼容性、§7 先例、§8 许可证、§10 Stage 0 计划 | A（GitHub API / raw 拉取 / 文件直读实测） | **本轮 §0 的核心证据锚点**；§1 全部编译步骤的依据；§3 验收标准 |
| 2 | FLEX 上游仓库 `https://github.com/FLEXTool/FLEX`（master，最新提交 `63a6f58`，2026-06-11） | `FLEX.podspec`（:2 版本、:34 平台、:37 框架、:38 库、:39 ARC、:41-44 编译选项）；`Package.swift`（:12-18 平台、:67-101 35 条 headerSearchPaths）；`Classes/FLEX.h`（伞头）；`Classes/Utility/FLEXResources.m`（图标嵌代码）；`FLEXWindow.m:33-45`（私 API）；`Classes/Utility/Runtime/flex_fishhook.c` | A（上游原文） | §1.1 拉取与核对；§1.3 编译参数；§3 验收 |
| 3 | buginux/FLEXLoader `build_dylib.sh`（clang 参数形状，:72-73） | `-dynamiclib -fobjc-arc -mios-version-min` 参数形状 | B（旧版脚本，现版已失效，见 §0.2 第 2 条） | 只参考参数形状，不许复用扁平化思路 |
| 4 | REV21-P1 探针验收记录 `rev21-probe-verification-summary.md`（条件交付，0 致命 0 中危 4 低危；提交 `10f275e`） | 探针版三件套 SHA（deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`）；干净检出未独立复现（同款保留项） | A（代码 + 二进制核对） | §0.4 归档基线（不许覆盖 builds/ 探针版）；§4 提交口径 |
| 5 | 探针任务书 `task-074-datasource-remove-ads-rev21-probe-taskbook.md`（261 行，45,206 B，SHA `88b19eb9d604f78941b48b38fd13141ea020da5b89820cddfeb8b50fca6be2e9`） | §0 格式与铁律体例、§2 铁律继承写法、§4 结果文件口径 | A（起草实测） | 本任务书的格式参考；§2 铁律继承 |

## §1 任务（只编 dylib，5 步，缺一不可）

**总原则：只编译，不改源码。** FLEX 源码取下来是什么样，编的时候就是什么样；任何一个编译错误都先记下来，不许动手改 FLEX 的 .m / .h / .mm / .c 去“修”它。

### 1.1 拉取 FLEX 仓库并 pin 提交

1. 在沙箱里 `git clone https://github.com/FLEXTool/FLEX.git`（目录名固定为 `/root/flex-src`，不要用带日期的随机目录名，结果文件里写清路径），然后 `git checkout 63a6f58`。
2. 核对：`git rev-parse HEAD` 必须是 `63a6f58` 开头的完整 hash（40 位，写进结果文件）；`git log -1 --format=%ci` 的提交时间必须是 2026-06-11（时区写清）；`git status` 必须是干净的（无未提交改动）。
3. 若 clone 失败（网络、代理），重试最多 2 次（每次间隔 30 秒以上），仍失败就停下写进结果文件（写清失败的命令与报错原文），不许改用 release 5.22.10 的 tarball 顶替——**基线只能是 63a6f58**。

### 1.2 清点文件（编之前先数数，编完再对一遍）

1. 清点并记进结果文件（`find Classes -name '*.m' -o -name '*.mm' -o -name '*.c' | sort`，逐项计数）：
   - `.m` 文件数（调研值 171 个）、`.h` 文件数（调研值 261 个）、`.mm` 文件数（调研值 3 个：FLEXSwiftInternal.mm、FLEXObjcInternal.mm、FLEXFirebaseTransaction.mm，逐个写清路径）、`.c` 文件数（调研值 1 个：`Classes/Utility/Runtime/flex_fishhook.c`）。
   - 总行数（调研值 .m/.mm/.c 合计 44,504 行；`wc -l` 实测，写清实测值）。
   - 同名头文件组数（调研值 60+ 组；`find Classes -name '*.h' | xargs -n1 basename | sort | uniq -d | wc -l` 实测，写清实测值——这个数字是“不许扁平化”的证据）。
2. 数字与调研值对不上（例如 .m 不是 171 个），先查原因（是不是 checkout 错了提交、是不是 clone 不完整），写进结果文件；**不许在文件数没对上的情况下直接开编**——数不对说明基线不对。

### 1.3 编译（保留目录结构，只许这一种编法）

1. **编法**：保留 `Classes/` 原目录结构编，头文件搜索路径按 Package.swift:67-101 的 35 条逐条加（从 `Classes` 到 `Utility/Keyboard`，一条不许漏）；**禁止**把 `Classes` 下的 .h/.m 复制到一个平目录再编（报告 §0.2 第 2 条的失效分析，60+ 组重名头文件会互相覆盖）。
2. **编译器与目标**：沙箱 clang（18.1.3），`-dynamiclib`，`-fobjc-arc`，`-arch arm64`（**只编 arm64 单架构**，不要 armv7、不要 arm64e），`-mios-version-min` 按沙箱 SDK 来（iPhoneOS16.5.sdk；具体值写进结果文件，执行时以 `xcrun --sdk iphoneos --show-sdk-version` 或 Theos 的 SDK 路径实测为准，不要凭记忆写 16.5）。
3. **源文件**：全部 171 个 .m + 3 个 .mm + 1 个 .c（flex_fishhook.c），一个不许漏；漏一个就是缺符号，验收时分不清是真编不过还是文件没给全。源文件清单用 `find` 生成，存进结果文件附录（或单独文件 `flex-sources.txt`，随结果文件一起说明路径）。
4. **框架**：Foundation、UIKit、CoreGraphics、ImageIO、QuartzCore、WebKit、Security、SceneKit（8 个，`FLEX.podspec:37`，一个不许少——buginux 旧脚本漏了 WebKit / Security / SceneKit，本轮不许重蹈）。
5. **库**：z、sqlite3、stdc++（`FLEX.podspec:38、40`；C++ 标准 gnu++11，3 个 .mm 走 ObjC++）。
6. **编译选项**：`-Wno-unsupported-availability-guard`、`-Wno-deprecated-declarations`（`FLEX.podspec:41-44`）；不要加 `-w`（全关警告会把真正有用的警告也藏起来）；不要定义 DEBUG（Classes 下 0 处 `#if DEBUG`，不需要）。
7. **两种编法，二选一，先试 A 再试 B（都记进结果文件，写清走了哪条）**：
   - **A（首选）**：Theos 的 `iphone/library` 模板另起一个库目标（目标名 `FLEX`，产物 `libFLEX.dylib`），`FLEX_FILES` / `FLEX_CFLAGS` / `FLEX_FRAMEWORKS` / `FLEX_LIBRARIES` 按上面 5 条填；`ARCHS=arm64`，`TARGET := iphone:clang:latest:7.0`（与 BluedHush 主工程同口径）。
   - **B（备选）**：沙箱里直接用 clang 编（参数照抄 `build_dylib.sh:72-73` 的形状再补齐框架与 .mm/.c：`-dynamiclib -fobjc-arc -arch arm64 -mios-version-min=… -isysroot <iPhoneOS16.5.sdk 路径> -I<35 条路径> <全部源文件> -framework <8 个框架> -lz -lsqlite3 -lstdc++ -o libFLEX.dylib`）。
   - A 编不过再试 B，B 也编不过就停（见 §1.6）；**不许在 A 没跑完的情况下直接跳 B**，两种编法的完整命令与完整输出都要记下来。
8. **完整记录**：编译命令原文 + 全部 stdout/stderr 原文（不许只截尾巴 20 行），存进结果文件附录或单独日志文件（路径写进结果文件）；编译耗时、沙箱编前 `memory.current` 各记一行。

### 1.4 核验产物（编出来才验，编不出跳过本节、走 §1.6）

1. `file libFLEX.dylib` 必须显示 `Mach-O 64-bit dynamically linked shared library arm64`（只含 arm64，不许含 armv7 / arm64e / x86_64）。
2. `nm -gU libFLEX.dylib | grep -i FLEXManager` 必须能看到 `FLEXManager` 相关符号（至少 `_OBJC_CLASS_$_FLEXManager` 与 `_OBJC_METACLASS_$_FLEXManager`；符号名以实测为准，写进结果文件）。
3. `otool -L libFLEX.dylib` 列出的依赖框架必须与 §1.3 第 4 条的 8 个框架一致（多一个、少一个都要写清并说明原因；系统库 `libSystem` / `libc++` / `libobjc` 是 clang 默认带的，不计在内）。
4. 大小与 SHA：`ls -l` 字节数 + `sha256sum` 完整 hash 写进结果文件（调研参考值 1,648,412 B 是旧版编出的，**现版实测值以本轮为准**，不许拿旧值当结论写）。
5. `otool -l libFLEX.dylib | grep -A2 LC_ID_DYLIB` 记 install name（写进结果文件；Stage 1 的 dlopen 路径要用到它）。

### 1.5 归档（编出来才归档，编不出跳过本节）

1. 把编出的 `libFLEX.dylib` 归档到 TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib`（**新目录 builds-flex/，不要放进 builds/**——builds/ 里是 BluedHush 探针版三件套，覆盖即事故）。
2. 归档前核对：归档文件的 SHA 必须与 §1.4 第 4 条的 SHA 一致（不一致就停下，先查是不是传错了文件）。
3. 同时把 FLEX 的 LICENSE 文本（仓库根 LICENSE，BSD 3-clause）与仓库里夹带的第三方 LICENSE（`Classes/Network/PonyDebugger/LICENSE`、OSCache、DatabaseBrowser、Keychain 的 SSKeychain、SystemLog 的 LLVM——以实测为准，逐个列出路径）一并归档到 `bluedhush-exchange/builds-flex/`（文件名与原路径对应，写进结果文件；Stage 4 打包 deb 时要附这些 LICENSE，本轮先归档备着）。

### 1.6 编不过的失败路径（编不过就走这条，不要硬改源码绕过去）

1. **立即停下**，不要试第三种编法、不要改 FLEX 源码、不要降 SDK 版本、不要删文件、不要加 `-w` 掩盖警告、不要把报错的文件从源文件清单里踢出去。
2. 结果文件里写清：① 第一个编不过的错误原文（完整一行 + 上下各 5 行上下文）；② 触发文件（完整路径）+ 行号；③ 完整的编译命令原文；④ 沙箱环境（clang 版本、`xcrun --sdk iphoneos --show-sdk-version` 实测值、Theos 版本）；⑤ 已排除的可能原因（例如“已确认 35 条 -I 全给了”、“已确认 3 个 .mm + 1 个 .c 全在清单里”——每条排除都要有实测依据，不许写“应该不是这个问题”）。
3. **改源码等于分叉，以后没法跟上游**——这是调研报告 §10 Stage 0 的失败出口原话，本轮照搬：哪怕改一行 FLEX 源码就能编过，也**不许改**，写进结果文件等父侧定夺。

## §2 铁律（REV19/REV20 铁律继承 + 本轮新增 4 条）

继承（REV20 任务书 §2 逐条仍有效，执行时先读一遍再动手；与本轮无关的条目——例如 BHLog 格式串、sweep 守卫、height 回调禁调 `cellForRowAtIndexPath:`——本轮不写 BluedHush 代码，不触发，但铁律本身仍有效）：
- 原工程资料只作排错对照，不直接照抄；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规）。**本轮适用范围见 §0.0**：FLEX 是第三方开源库，不是原版插件；本轮不改 FLEX 源码、不抄原版插件实现。
- 同一修法最多两轮（本轮是编译 spike，不占轮次）；写 replacement 前先查 076 表（本轮不写 replacement，不触发）；计数必须当天重算，不许沿用旧算式；**结果文件必须写 TanTa 推送提交**。
- 不许碰 LiveContainer（Ai-TuTu `projects/livecontainer-autopip/`，Arue 2026-12-05 说过不汇报也不碰）；不许碰 Ai-TuTu 里其他项目的文件夹与仓库根目录外的配置；Minis 结果文件执行完立即推，不等审过。

本轮新增（4 条，违反即不可交付）：
- **新铁律 ㉓：不改 FLEX 源码。** 任何一个 .m / .h / .mm / .c 都不许改（改一行即分叉，以后没法跟上游）；编译错误只记不改；需要改源码才能编过时，停下写进结果文件等父侧定夺。
- **新铁律 ㉔：不碰 BluedHush 主工程。** Ai-TuTu `projects/bluedhush/` 下的任何文件（`Tweak.xm`、`BHOverlay.m`、`Makefile`、开关定义、面板代码）一律不动；本轮不产生 BluedHush 代码提交、不产生 BluedHush 三件套；`builds/` 里的探针版三件套不许覆盖。
- **新铁律 ㉕：不碰 instructions.md 以外的 TanTa 路径。** 本轮只写两处：结果文件 `bluedhush-exchange/results/task-flex-stage0.md` 与产物目录 `bluedhush-exchange/builds-flex/`；`instructions.md`、`README.md`、其他 `results/` 文件、`builds/` 一律不碰。
- **新铁律 ㉖：行号、SHA、大小全部实测。** 结果文件里的每一个数字（文件数、行数、字节数、SHA-256、SDK 版本、clang 版本、编译耗时）都要有实测命令与输出作依据；凭记忆写的数字一律按错算。

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **基线对**：`git rev-parse HEAD` 是 `63a6f58` 开头的 40 位 hash，提交时间 2026-06-11，`git status` 干净（§1.1）。
- **文件数对**：.m / .h / .mm / .c 的实测数与 §1.2 的清单一致；3 个 .mm 与 1 个 .c 的路径逐个写清；同名头文件组数实测值已写（§1.2）。
- **编法对**：保留目录结构编（§1.3 第 1 条）；35 条 `-I` 全给了（编译命令里逐条可见）；8 个框架 + 3 个库全给了；只编 arm64 单架构；源文件清单与 §1.2 的清点一致（171 + 3 + 1，一个不许漏）。
- **源码未改**：`git status` 干净 + `git diff HEAD` 为空（编译产物不算——产物放构建目录，不许进源码树；若构建产物进了源码树，先清掉再验）。
- **结果文件口径**：三句话提交口径齐全（FLEX 提交 hash + 时间、沙箱产物 SHA、TanTa 归档 SHA，三者一致或写清差异原因）；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；节编号唯一且顺序正确。

### 3.2 两种结局（只取其一，写死）

| 结局 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **Stage 0 通过（编出）** | ① dylib 编出；② `file` 显示 arm64 单架构；③ `nm` 能看到 `FLEXManager` 符号；④ `otool -L` 依赖框架与 §1.3 第 4 条一致；⑤ 归档 SHA 与沙箱产物 SHA 一致；⑥ LICENSE 已归档 | 沙箱能编过 2026 年的 FLEX 源码，前置条件 C-1 满足；下一轮 Stage 1 最小 tweak 真机跑通 | 下一轮写 Stage 1 任务书（最小 tweak + dlopen + showExplorer 真机验，iOS 27、私 API、amfi 三项未证实留给 Stage 1） |
| **Stage 0 不通过（编不过）** | ① 两种编法（A 与 B）都跑过，完整命令与完整输出都记了；② 第一个错误原文 + 触发文件 + 行号已写进结果文件（§1.6）；③ FLEX 源码 0 改动（`git status` 干净） | 沙箱 SDK 太旧编不过 2026 年的 FLEX，或有其他硬伤；前置条件 C-1 不满足，集成降级为「不建议集成」，除非父侧另定方案（例如换旧版 FLEX 提交、或升级沙箱 SDK——**本轮不许擅自换基线、擅自升级 SDK**） | 停，不要往面板接线；结果文件写清第一个错误，等父侧定夺 |

### 3.3 判定

Stage 0 两种结局（通过 / 不通过）只取其一，§3.1 的静态检查齐全，方可算 Stage 0 完成。**编不过不是失败，是结论**——把第一个错误写清楚就是本轮的交付物，不许为了“编过”去改源码、删文件、降 SDK。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage0.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（拉取核对、文件清点、编译命令与完整输出、产物核验、归档 SHA、或失败路径的第一个错误）；文件 SHA + 字节数复核表（实测，不许凭记忆）；三句话提交口径（FLEX 提交 hash + 时间、沙箱产物 SHA、TanTa 归档 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写）**；时间线（拉取/编译/归档/推送四段时间自洽）；节编号唯一且顺序正确。
- 编译：沙箱 Altare sg-sgp04（`make` 或 clang 直编，见 §1.3 第 7 条），`-j1` / `-j2`（编前先看 `memory.current`；沙箱真实配额 1.65 核 / 约 4.4 GiB，别按 `nproc` 的 16 核规划）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
- 产物归档：编出则归档 TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib` + LICENSE 文本（§1.5）；编不出则不归档，结果文件里写清失败路径（§1.6）。
- **不产 BluedHush 三件套，不碰设备，不用回滚。** 结果文件里如实写：本轮不涉及 BluedHush 主工程，不涉及真机安装。

## §5 未闭合（本轮不做，留给下一轮）

- **Stage 1**：最小 tweak 真机跑通（`%ctor` + `dlopen` + `showExplorer`，照抄 buginux Tweak.xm:55-104 的结构，路径改成 rootless 可读位置；自签装上，进 Blued 后触发一次 FLEX；验收：工具条出现、Views 打开视图层级、关闭恢复正常、全程无闪退）。未证实项：iOS 27 私 API 是否还在、自签环境 dlopen 非系统路径 dylib 是否被 amfi 放行、FLEX 窗口与 Blued 场景的交互。**本轮不做。**
- **Stage 2**：接面板「增强」球 + 开关（增强分类球下加第 2 个功能球「调试」，2 字；独立开关 `BHSwitch_flex_debug` 默认关；`setSkippedViewPredicate` 排除 BH* 视图；启动时强制 `networkDebuggingEnabled = NO`；入口日志按 hook-discipline 规则 1）。**本轮不做。**
- **Stage 3**：直达视图层级 + 取证联动（`presentEmbeddedTool:[FLEXHierarchyViewController delegate:...]`；选中的 view 类名/frame 回写 BHOverlay.log）。**本轮不做。**
- **Stage 4**：验收与收尾（完整回归、deb 里附 FLEX LICENSE 与第三方 LICENSE、安装包体积增量写进报告）。**本轮不做。**
- fishhook 与宿主 App 的重复符号问题（Blued 是否静态链了 fishhook 未证实）：本轮只编 dylib，发现不了宿主侧重复符号，Stage 1 链接/加载时再验。
- FLEX 现版编出的 dylib 实际大小：以本轮实测为准（调研参考值 1,648,412 B 是旧版）。
- 任务书版本：FLEX-S0 起草 2026-12-09，基线 FLEX 上游 `63a6f58`，tag `FLEX-S0-20261209`。**Stage 0 跑完之前不写 Stage 1 任务书。**
