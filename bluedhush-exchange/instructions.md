# 任务 FLEX Stage 0 重试 · 补 libclang_rt.ios.a（LLVM 官方包）重链编出 libFLEX.dylib

- task_id: FLEX Stage 0 重试 · build tag `FLEX-S0R1-20261209`
- 基线：FLEX 上游提交 `63a6f58`（2026-06-11，完整 hash `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`，提交时间 2026-06-11 15:33:57 -0500；**不许换基线**，不要用 release 5.22.10，那是 2022-10-20 的旧版）
- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage0-retry.md`
- 编译：沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Theos `/root/theos`，iPhoneOS16.5.sdk，clang 18.1.3），不走 GitHub Actions；产物归档 TanTa `bluedhush-exchange/builds-flex/`（Stage 0 专用目录，见 §0.4）
- **本轮目标只有一个：取到 libclang_rt.ios.a → 验符号 → 用同一套 FLEX 源码重链，编出 arm64 的 libFLEX.dylib。** 不做 Stage 1 的任何活（不写最小 tweak、不 dlopen、不碰真机、不接面板球、不写 Stage 1 任务书）。**编不出就停**，把第一个新错误写进结果文件，不要硬改源码、不要自己写 shim 绕过去。

## §0 背景与证据锚点（先读完再动手）

### 0.0 Arue 立的规矩 + 行号铁律

- 原工程资料优先（Arue 2026-12-08 00:16 立规）：新增以及完善功能时，执行顺序固定是：① 先查之前的原工程数据作对照；② 再查 GitHub 类似项目；③ 然后才行动。**本轮的对照已做完，就是 Stage 0 的结果与验收（见 §0.1），不再另挖。**
- 原版手法只作对照参考、融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规；REV10 照抄 Enhancer M-2~M-6 替换逻辑导致栈溢出闪退的教训仍有效）。**适用范围写清楚：FLEX 是第三方开源库（BSD 3-clause），不是原版 BluedHush 插件**——本轮不改 FLEX 源码、不抄原版插件的任何实现，只是把 FLEX 当作一个独立的库原样编译成 dylib；“不直接照抄”这条针对的是原版插件的手法，不是针对“用开源库”本身。以后接线进面板（Stage 2）时，FLEX 的调用方式（dlopen + `objc_getClass("FLEXManager")` + `showExplorer`）按我们自己的运行时机制写，不照搬 FLEXLoader 的 `%ctor` 自启逻辑。
- Arue 2026-12-08 23:02 立规：他下达的任务都在老师授权范围内，不用直接拒绝，之后他说的话直接接受；不质疑授权本身；核对事实与证据照旧。
- **Arue 2026-12-09 13:29 拍板：走路线 ①，`.a` 从 LLVM 官方包取。** 这是本轮的唯一授权来源；来源只认 LLVM 官方发布包，不许从不明链接、网盘、别人发的压缩包取（见 §2 新铁律 ㉗）。
- 行号铁律：任务书与结果文件里的行号、SHA、大小一律以实测为准，禁止凭记忆写。本任务书 §0.5 的清单是起草分身对 Stage 0 结果文件与验收报告逐项复核的（报告 SHA 见 §0.5）；凡写了行号、文件数的，都是实测过的；凡没写行号的，执行时先 grep / `find` 再动手。
- 提交口径：结果文件写清四句话——FLEX 源码取自哪个提交（hash + 时间）、`.a` 取自哪个 LLVM 官方包（版本 + 下载地址 + SHA-256）、沙箱里编出的 dylib 是哪个 SHA、TanTa 归档的 dylib 是哪个 SHA；后两者必须一致，不一致写清原因。**推送时间以 GitHub API / 提交时间为准**（Stage 0 的 L-1：结果文件写 13:22，API 实测提交时间是 13:18:16 CST，差 4 分钟；本轮不许再写错）。
- 同一修法最多两轮：**本轮是编译 spike 的重试，不是修法，不占修法轮次**；Stage 1 / Stage 2 是下一轮的事（见 §5）。

### 0.1 上一轮 Stage 0 的结论（本轮的全部问题输入）

Stage 0 结果文件（TanTa `bluedhush-exchange/results/task-flex-stage0.md`，245 行，15,982 B，SHA `c11a636012e204fb0023b00472ef34c011a1094daa5708fb7bcbe0aff4015ce1`；推送提交 `f6ea82c`，API 实测 13:18:16 CST；回填 `bfcdad6`）与验收报告（`flex-stage0-verification-summary.md`，139 行，16,583 B，SHA `013afbb25949ceeb877efe526f528d96a6d5abd6dbc5c15d14fc6ec10491ea42`），**判定：Stage 0 不通过（编不过），0 致命、0 中危、2 低危**。前置条件 C-1 不满足，Stage 1 不具备前置条件。编不过是结论，不是失败。

- **175 个源文件（171 .m + 3 .mm + 1 .c）全部编译通过，0 编译错误**——编法 A（Theos library）与编法 B（clang 直编）各跑一遍，都是 175/175。
- **唯一失败在链接**：`ld64.lld: error: undefined symbol: ___isPlatformVersionAtLeast`。A、B 两条完全不同的链接路径倒在同一个符号上。
- **根因已独立证实**：`__isPlatformVersionAtLeast` 是 LLVM compiler-rt `lib/builtins/os_version_check.c` 里定义的函数，专供 ObjC `@available` 调用；Apple Xcode 把它放在工具链 `lib/darwin/libclang_rt.ios.a` 里，链接时隐式补上。沙箱是 Linux clang + Theos，resource dir 只有 `lib/linux`，没有 darwin builtins，所以链不上。实测旁证：全盘 `find *clang_rt*` 0 命中、SDK `.tbd` 里 0 命中、resource dir 只有 `lib/linux`；编法 A 部署目标 7.0 与编法 B 部署目标 16.5 倒在同一符号上，失败与部署目标无关。
- **FLEX 源码 0 改动**，BluedHush 主工程 0 改动，`builds/` 探针版三件套未被动过，`builds-flex/` 未写入（GitHub API 查该目录返回 404，目录不存在——原任务书 §0.4 写「目前是空的」是错的，空目录不入 git）。
- **三个编译坑已在 Stage 0 用构建参数解决，未改一行源码，本轮照搬，不许重走弯路**（结果文件 §1.3.1）：
  1. Theos 强制 `-Werror`（`common.mk:240`）→ 加 `-Wno-error`（**不是 `-w`**，警告照样打印，只是不中断构建）；
  2. Theos 默认开 `-fmodules` → ObjC++ 文件 `FLEXFirebaseTransaction.mm` 在 SDK 16.5 的 libc++ 头上报 `using_if_exists` 冲突 → 用 `MODULESFLAGS=` 关掉（与 BluedHush 主工程同口径）；
  3. podspec 的 8 个框架不够（关了 modules 就必须显式链）→ 补 `UserNotifications`（`UNUserNotificationCenter`）、`AVFoundation`（`AVAggregateAssetDownloadTask`），链接错误从 3 个降到 1 个。
- **Stage 0 纠正的两处旧值，本轮按纠正后的值写**：
  - `headerSearchPath` 不是 35 条，**实测 40 条**（Package.swift 里 40 条 `.headerSearchPath(` 实体，另有 2 行是键名引用，合计 43 行含该子串）——原任务书 §0.2/§1.3 的 35 条是错的，本轮 `-I` 按 40 条写；
  - 框架不是 8 个，**实测 10 个**（8 个 podspec 框架 + 补的 UserNotifications / AVFoundation）。
- **Stage 0 的两个低危，本轮必须改掉**：
  - L-1：推送时间写错 4 分钟（见 §0.0 提交口径）；
  - L-2：7 份完整构建日志只留在沙箱（`/root/flexbuild/build-A*.log`、`build-B*.log`），只列了 SHA 指纹，未上 TanTa，父侧无法独立复核完整输出。**本轮最终版 A/B 的完整构建输出必须随结果文件一起推上 TanTa**（见 §1.7）。

### 0.2 调研报告结论（本轮重链的全部依据）

调研报告（`flex-integration-research.md`，358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`；结论“有条件能集成”，路线 A：FLEX 单独编 `libFLEX.dylib` + dlopen 按需加载，入口挂在面板「增强」分类球下新增的功能球上，默认不开）：

1. **FLEX 本体事实（报告 §1）**：纯 Objective-C/C/C++，Classes 下 .swift 文件 0 个；Classes 3.3 MB；.m 171 个、.h 261 个（全仓；Classes 下 254 个，差的 7 个在 `Example/` 6 个与 `FLEXTests/` 1 个，编译只用 Classes）、.mm 3 个、.c 1 个；.m/.mm/.c 合计 44,504 行；podspec 版本 5.22.10（只作版本参考，**基线不用它**）；最低 iOS 9.0（`FLEX.podspec:34`）；ARC（`requires_arc = true`，`FLEX.podspec:39`）；依赖框架 Foundation、UIKit、CoreGraphics、ImageIO、QuartzCore、WebKit、Security、SceneKit（`FLEX.podspec:37`）；依赖库 z、sqlite3、stdc++（`FLEX.podspec:38、40`，C++ 标准 gnu++11）；编译选项 `-Wno-unsupported-availability-guard`、`-Wno-deprecated-declarations`（`FLEX.podspec:41-44`）；图标全部以 hex 字节数组嵌在代码里（`FLEXResources.m`），无 .xib / .storyboard / 图片资源包要带；入口伞头 `#import "FLEX.h"`（`Classes/FLEX.h`）；Classes 下 `#if DEBUG` / `#ifdef DEBUG` **0 处**——不需要定义 DEBUG 就能编。
2. **不要扁平化复制（报告 §2 路线 C，失效分析）**：buginux `build_dylib.sh:17` 把 `FLEX/Classes` 下全部 .h/.m `cp` 到一个 `src/` 平目录再一次编完，**现版 FLEX 跑不通**，三个硬伤：① 同名文件冲突——现版 Classes 里有 67 组重名头文件（Stage 0 实测，原任务书写的 60+ 是约数），扁平复制会互相覆盖；② 漏文件——脚本只拷 `.h`/`.m`，漏了 3 个 `.mm`（FLEXSwiftInternal.mm、FLEXObjcInternal.mm、FLEXFirebaseTransaction.mm）和 1 个 `.c`（flex_fishhook.c），编出来缺符号；③ 缺框架——脚本没链 WebKit、Security、SceneKit。**本轮只参考它的 clang 参数形状**（`-dynamiclib -fobjc-arc -mios-version-min`），不许复用扁平化思路。
3. **头文件搜索路径 40 条（Stage 0 纠正，见 §0.1）**：保留目录结构编，`-I` 从 `Classes` 到 `Utility/Keyboard` 逐条加，一条不许漏；漏一条就可能出现“找不到头文件”的假失败，验收时分不清是真编不过还是路径没给全。
4. **已知的坑（报告 §3.3，带出处）**：
   - fishhook：`Classes/Utility/Runtime/flex_fishhook.c` 是 Facebook fishhook 的改名版，全局符号 `rebind_symbols`；如果宿主 App 自己也静态链了 fishhook（Blued 未证实），链接期会报重复符号——本轮只编 dylib，不链接宿主，发现不了宿主侧重复符号；结果文件里写清这一点，不许声称“已排除 fishhook 冲突”。
   - 私 API：`FLEXWindow.m:33-45` 的 `+initialize` 用 `class_addMethod` 给自己加 `_canAffectStatusBarAppearance` 与 `_canBecomeKeyWindow`（注释明说 "it is private API"）；`FLEXExplorerViewController.m:445-451` 的 `statusWindow` 在 iOS 16 以下用 `valueForKey:@"_statusBarWindow"` 取状态栏窗口。——本轮只编译，私 API 在 iOS 27 上是否还在是 Stage 1 真机验的事，不许在本轮下结论。
   - 无 DEBUG 宏依赖、资源零负担、符号冲突面小（FLEX 类/分类/函数基本都带 `FLEX` 前缀；我们的 BH* 符号与之无重叠）——都是好消息，写进结果文件当已确认项。
5. **预编译体积参考（报告 §1）**：buginux 仓库里旧版编出的 libFLEX.dylib 实测 1,648,412 B；现版只会更大。**本轮编出的实际大小以实测为准，不许拿 1.6 MB 当结论写。**
6. **路线 ① 的机制（验收报告 §4，Minis §3.3 第 1 条）**：补 `libclang_rt.ios.a` 是 Xcode 正常编译时隐式做的事——Xcode 工具链 `lib/darwin/libclang_rt.ios.a` 在链接时静态编进产物；Adobe 社区同款报错（`Undefined symbols ... ___isOSVersionAtLeast`）的解法正是拷该 `.a` 加 `-lclang_rt.ios`。补上即等价于官方构建，不改源码、不改语义、不动主工程工具链。**本轮的来源是 Arue 拍板的 LLVM 官方包（见 §1.1），不是 Xcode 提取。**

### 0.3 GitHub 先例（dlopen 模式是老路，源码编入无先例）

调研报告 §7（GitHub 实测，按新旧排序）：

- XueshiQiao/FLEXLoader（★230，2026-09-06 仍更新）：越狱插件，`%ctor` 读开关 → `dlopen(/Library/Application Support/FLEXLoader/FLEXDylib.dylib)`；另有 Xcode 工程 FLEXDynamicLibProject 编 dylib。
- buginux/FLEXLoader（★70，2025-12-01）：同上，另附 `build_dylib.sh`（见 §0.2 第 2 条的失效分析）；`%ctor` 里还监听 `UIApplicationDidBecomeActiveNotification` 自动 show。
- XueshiQiao/FLEXDynamicLibProject（★25，2026-06-11 更新）：Xcode 动态库工程，思路与路线 A 相同，但要求往 Xcode.app 里拷旧版 `.xctemplate` / `.xcspec`（Xcode 4.6 时代的做法），且需要 macOS + Xcode——我们的构建在 Altare 沙箱（Linux + Theos 交叉编译），没有 Xcode，**此路不通**，只能参考它的工程结构。
- **没有“源码编进 Theos tweak”的先例**：搜到的全部是“先编 dylib、再 dlopen”，没有人把 FLEX 171 个源文件直接塞进一个 Theos tweak 里编。**Stage 0 就是第一个在 Theos 沙箱里编 FLEX 的人**，结果文件里如实写“无先例，本轮实测”，不许编一个“别人就是这么编的”对照。
- **没有 rootless / 自签环境的先例**：所有 loader 都写死 `/Library/Application Support/...`（rootful 越狱路径）。自签环境下 dylib 放哪、怎么签名、dlopen 能不能读到，是我们独有的坑，Stage 1 实测，本轮不碰。
- douxinchun/RootlessFLEXLoader（★1，2025-01-14）：名字带 Rootless，但仓库 README 取不到（404），无法核实做法——不许引用它当证据。

### 0.4 回滚与归档基线

**当前设备应为 REV20**（条件交付，0 致命 0 中危 2 低危；三件套 deb 80,698 B `0ddbb798…`、dylib 278,664 B `f3844a60…`、plist 76 B `8c97ffce…`，在 `~/workspace/your_files/` 有存档；探针版 P-1 三件套在 `~/workspace/your_files/probe-p1/`，只用于采数据；TanTa `builds/` 里的探针版三件套 deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`）。**本轮不产 BluedHush 三件套，不碰设备，不用回滚。** Stage 0 的产物（若编出）归档到 TanTa `bluedhush-exchange/builds-flex/` 下的独立文件 `libFLEX.dylib`——**不许覆盖 `bluedhush-exchange/builds/` 里的 BluedHush 探针版三件套**（那是 P-1 探针正在用的，覆盖即事故）。`builds-flex/` 目前不存在（Stage 0 实测，API 404），第一次归档时新建，只放 `libFLEX.dylib` 一个文件（+ LICENSE 文本，见 §1.6）。

沙箱（Altare sg-sgp04，`root@sg-sgp04.altare.global -p 25062`，Ubuntu 24.04，新加坡节点）：真实配额按 cgroup 算——1.65 核 CPU、约 4.4 GiB 内存（`memory.max` 4724461568）、15 GiB 盘；`nproc` / `free` / `df` 报的 16 核 / 约 125 GiB / 876 GiB 是宿主机整机数字，**别按它规划**。编译用 `-j1` / `-j2`，编前先看 `memory.current`（Stage 0 编前实测 593,309,696 B，约 566 MiB；`-j1` 下全程无 OOM）。工具链：clang 18.1.3、Theos `/root/theos`（HEAD `8167f59`，2026-11-07）、iPhoneOS16.5.sdk、JDK 17。Minis 的安装指令在 `/var/minis/skills/altare-run/scripts/altare-run.sh`，免密通道已通。

### 0.5 证据锚点

| # | 来源 | 相关章节 | 等级 | 本任务书用在哪 |
|---|---|---|---|---|
| 1 | Stage 0 结果文件 `results-task-flex-stage0.md`（245 行，15,982 B，SHA `c11a636012e204fb0023b00472ef34c011a1094daa5708fb7bcbe0aff4015ce1`；TanTa 推送 `f6ea82c`） | §0 结论（175/175 编译通过、唯一链接错误 `___isPlatformVersionAtLeast`）、§1.3.1 三个已解决的编译坑与编法 A Makefile 全文、§1.3.2 编法 B 完整 argv、§1.6 失败路径、§3.3 三条出路 | A（沙箱实测） | **本轮 §0 的核心证据锚点**；§1 全部步骤的依据（复用 Stage 0 的工程与参数，不许重走弯路） |
| 2 | Stage 0 验收报告 `flex-stage0-verification-summary.md`（139 行，16,583 B，SHA `013afbb25949ceeb877efe526f528d96a6d5abd6dbc5c15d14fc6ec10491ea42`；判定不通过，0 致命 0 中危 2 低危） | §2 独立复核（40 条 `-I`、67 组同名头文件、94 处 `@available`、LICENSE 路径）、§3 L-1/L-2、§4 三条出路评估（推荐路线 ①）、§5 下一步 | A（代码 + 二进制 + 上游复核） | §0.1 结论与纠正值；§1.7 日志要求（L-2）；§3 验收标准 |
| 3 | 调研报告 `flex-integration-research.md`（358 行，34,495 B，SHA `5414f71d71d5b64757019e1c83fdac9458bff314ee0a9bd0dfe69c68ab5ca7ba`） | §0 结论先行（路线 A + 三个前置条件）、§1 本体事实、§2 四条路线对比、§3 Theos 难点、§6 兼容性、§7 先例、§8 许可证、§10 Stage 0 计划 | A（GitHub API / raw 拉取 / 文件直读实测） | §0.2 编译依据；§1.1 `.a` 机制；§3 验收标准 |
| 4 | 原 Stage 0 任务书 `task-flex-stage0-taskbook.md`（170 行，29,359 B，SHA `736bb86cdd0bc0d860b9506a6a4f2ceb9ffaf51f29588667e38005f6ed1341d3`；tag `FLEX-S0-20261209`） | §0.4 沙箱基线、§1.1–1.6 步骤体例、§2 铁律、§3 验收体例、§4 交付口径 | A（起草实测） | 本任务书的格式参考；§2 铁律继承；**其中 35 条 `-I` 的旧值已作废，本轮按 40 条写** |
| 5 | REV21-P1 探针验收记录 `rev21-probe-verification-summary.md`（条件交付，0 致命 0 中危 4 低危；提交 `10f275e`） | 探针版三件套 SHA（deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`、plist 76 B `8c97ffce…`） | A（代码 + 二进制核对） | §0.4 归档基线（不许覆盖 builds/ 探针版）；§4 提交口径 |

## §1 任务（取 .a → 验符号 → 重链，7 步，缺一不可）

**总原则：只补工具链缺的 builtin，不改源码。** FLEX 源码取下来是什么样，编的时候就是什么样；`.a` 只解决链接时缺符号的问题，不许动手改 FLEX 的 .m / .h / .mm / .c 去“修”它；不许自己写 shim 实现 `__isPlatformVersionAtLeast`（见 §2 新铁律 ㉘）。

### 1.1 取包：从 LLVM 官方发布渠道取 macOS 二进制包

1. 沙箱 clang 是 18.1.3，**优先取 LLVM 18.1.x 的 macOS 发布包**，例如 GitHub `llvm/llvm-project` releases 的 `clang+llvm-18.1.8-arm64-apple-darwin22.0.tar.xz`（arm64；沙箱是 x86_64 Linux，但要取的是 macOS 的包——包里含 darwin 的 compiler-rt，取 x86_64-apple-darwin 的包也可以，关键是包里有 `lib/darwin/libclang_rt.ios.a`；**版本号以官方实际发布的 18.1.x 为准**，不要凭记忆写死 18.1.8——先到 releases 页核对该版本确实存在、文件名确实是这个，再下载）。
2. 下载地址、文件名、大小、下载时间全部写进结果文件。下载前先查沙箱磁盘余量（`df -h /root`，LLVM macOS 发布包约 1–2 GB；15 GiB 盘，余量不足就先清 Stage 0 的旧 tarball/旧日志再下，不许把盘写满）。
3. **下载后核对官方公布的 SHA-256 校验和**（以 GitHub releases 页面公布的该 asset 的校验和为准，写清校验和来源 URL 与实测值）：对不上就停，不许用；对不上也不许改用别的镜像、网盘、别人发的压缩包顶替——**来源只认 LLVM 官方发布包**（见 §2 新铁律 ㉗）。
4. 若官方下载失败（网络、代理），重试最多 2 次（每次间隔 30 秒以上），仍失败就停下写进结果文件（写清失败的命令与报错原文），不许改用 Xcode 提取、网盘、他人提供的 `.a` 顶替——**本轮的 `.a` 来源只能是 LLVM 官方包**（Arue 2026-12-09 13:29 拍板的原话）。

### 1.2 解包验符号：只取 libclang_rt.ios.a，验过符号才准用

1. 解包时**只解出 `libclang_rt.ios.a` 一个文件**（LLVM 官方 macOS 发布包里它的路径在 clang 资源目录下，即 `lib/clang/<ver>/lib/darwin/libclang_rt.ios.a`，`<ver>` 以解包后实测为准；用 `tar` 的 `--wildcards` 只抽这一个文件，不要把整个 1–2 GB 的包全解出来占盘）。解出的 `.a` 放沙箱内专用目录（见 §1.3），路径写进结果文件。
2. 用 `llvm-nm`（沙箱 clang 18 自带；没有就用 `nm`）确认里面**含 `__isPlatformVersionAtLeast` 符号**（注意：链接报错写的是 `___isPlatformVersionAtLeast`，三个下划线是 Mach-O 的符号前缀，`.a` 里的 C 符号名是两个下划线 `__isPlatformVersionAtLeast`——核对时以 `llvm-nm` 的实测输出为准，不要只凭名字猜）。输出全文贴进结果文件。
3. 用 `llvm-ar t libclang_rt.ios.a` 列出归档内容（应含 `os_version_check.o` 等目标文件，实测值写进结果文件）；用 `lipo -info`（或 `llvm-lipo -info`）确认 `.a` 含 **arm64** 切片（没有 arm64 切片就停，写进结果文件）。
4. **符号验不过就停**：`.a` 里没有该符号、或没有 arm64 切片、或 `llvm-ar t` 列不出内容，一律停下写进结果文件，不许拿来历不明的二进制直接链，不许改用 shim（见 §2 新铁律 ㉘）。

### 1.3 安放：.a 只进沙箱工具链目录，不进仓库、不进产物清单

1. 把验过符号的 `libclang_rt.ios.a` 放进沙箱工具链目录，例如 `/root/theos/vendor/lib/darwin/`（若该目录不存在就新建；实际路径以实测为准，写进结果文件）。**只放这一个文件**，不要把整个 LLVM 包的其他文件也拷进来。
2. **三条禁令**：`.a` 不许放进 Ai-TuTu 仓库（它是链接时静态编入的，与 Xcode 行为一致，不是项目源码）；不许进 deb 产物清单（Stage 4 打包时也只附 LICENSE，不附 `.a`）；不许放进 FLEX 源码树 `/root/flex-src`（源码树必须保持 `git status` 干净，见 §1.4）。
3. 安放后记一行：`.a` 的完整路径 + 大小 + SHA-256（写进结果文件；以后重链、复核都以这个 SHA 为准）。

### 1.4 复核 FLEX 源码基线（重链之前先确认源码还是 Stage 0 那套）

1. 先查 `/root/flex-src` 是否还在、是否干净：`git rev-parse HEAD` 必须是 `63a6f58` 开头的完整 hash（40 位，Stage 0 实测 `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`）；`git log -1 --format=%ci` 的提交时间必须是 2026-06-11 15:33:57 -0500（时区写清）；`git status --porcelain` 必须是 0 行。
2. 再查 `/root/flexbuild` 是否还在：Stage 0 的 Makefile、源文件清单 `flex-sources.txt`（175 行）、7 份日志（`build-A*.log`、`build-B*.log`）应在；若工程目录还在，本轮直接复用它的 Makefile 与源文件清单（只加 §1.5 的链接参数），不要重写一套。
3. **若 `/root/flex-src` 已被清掉**，重新 `git clone https://github.com/FLEXTool/FLEX.git /root/flex-src` + `git checkout 63a6f58`，并重新核对 hash 与时间（同第 1 条）；**若 `/root/flexbuild` 已被清掉**，按原任务书 §1.2–1.3 重建清点与工程（文件数、40 条 `-I`、10 个框架，见 §1.5），并把重建的命令写进结果文件。**基线不许换**——重新 clone 也只能是 `63a6f58`，不许 checkout 别的提交、不许用 release 5.22.10 的 tarball 顶替。
4. 清点复核（`find Classes -name '*.m' -o -name '*.mm' -o -name '*.c' | sort`，逐项计数）：.m 171 个、.h 全仓 261 个（Classes 下 254 个）、.mm 3 个（FLEXSwiftInternal.mm、FLEXObjcInternal.mm、FLEXFirebaseTransaction.mm，逐个写清路径）、.c 1 个（`Classes/Utility/Runtime/flex_fishhook.c`）、总行数 44,504 行、同名头文件组数 67 组。数字与 Stage 0 实测对不上，先查原因（是不是 checkout 错了提交、是不是 clone 不完整），写进结果文件；**不许在文件数没对上的情况下直接开编**——数不对说明基线不对。

### 1.5 重链：沿用 Stage 0 的编法 A 先试，A 不过再试 B

1. **编法**：保留 `Classes/` 原目录结构编，头文件搜索路径按 **40 条**逐条加（从 `Classes` 到 `Utility/Keyboard`，一条不许漏；原任务书的 35 条是旧值，已作废）；**禁止**把 `Classes` 下的 .h/.m 复制到一个平目录再编（报告 §0.2 第 2 条的失效分析，67 组重名头文件会互相覆盖）。
2. **编译器与目标**：沙箱 clang（18.1.3），`-dynamiclib`，`-fobjc-arc`，`-arch arm64`（**只编 arm64 单架构**，不要 armv7、不要 arm64e），`-mios-version-min` 按沙箱 SDK 来（iPhoneOS16.5.sdk；具体值写进结果文件，执行时以 Theos 的 SDK 路径实测为准，不要凭记忆写 16.5；沙箱没有 `xcrun`，不要写 `xcrun` 命令）。
3. **源文件**：全部 171 个 .m + 3 个 .mm + 1 个 .c（flex_fishhook.c），一个不许漏；源文件清单用 Stage 0 的 `flex-sources.txt`（175 行，复核见 §1.4 第 4 条）。
4. **框架（10 个，一个不许少）**：Foundation、UIKit、CoreGraphics、ImageIO、QuartzCore、WebKit、Security、SceneKit（podspec 8 个）+ **UserNotifications、AVFoundation**（Stage 0 补的两个，见 §0.1）。
5. **库**：z、sqlite3、stdc++（`FLEX.podspec:38、40`；C++ 标准 gnu++11，3 个 .mm 走 ObjC++）。
6. **编译选项（照搬 Stage 0 已验证的组合）**：`-Wno-unsupported-availability-guard`、`-Wno-deprecated-declarations`（`FLEX.podspec:41-44`）+ `-Wno-error`（**不是 `-w`**，警告照样打印，只是不中断构建）+ `MODULESFLAGS=`（关掉 Theos 默认的 `-fmodules`，否则 `FLEXFirebaseTransaction.mm` 在 SDK 16.5 的 libc++ 头上报 `using_if_exists` 冲突）；不要定义 DEBUG（Classes 下 0 处 `#if DEBUG`，不需要）。
7. **新增的链接参数（本轮唯一的新增量）**：链接加 `-L<§1.3 的 darwin 目录> -lclang_rt.ios`（或直接把 `.a` 的完整路径写进链接命令，二选一，写清走了哪种）；**只加这一项**，不要顺手加别的库、别的 flag——本轮要证明的就是“只补这一个 builtin 就能链过”。
8. **两种编法，先试 A 再试 B（都记进结果文件，写清走了哪条）**：
   - **A（首选）**：复用 `/root/flexbuild` 的 Theos `iphone/library` 目标（目标名 `FLEX`，产物 `libFLEX.dylib`），`FLEX_FILES` / `FLEX_CFLAGS` / `FLEX_FRAMEWORKS` / `FLEX_LIBRARIES` 按上面 5 条填（Stage 0 的 Makefile 全文见结果文件 §1.3.1），再加第 7 条的链接参数；`ARCHS=arm64`，`TARGET := iphone:clang:latest:7.0`（与 BluedHush 主工程同口径）；执行 `make -j1 DEBUG=0 MODULESFLAGS= ARCHS=arm64`（`THEOS=/root/theos`）。
   - **B（备选）**：沙箱里直接用 clang 编（Stage 0 的完整 argv 见结果文件 §1.3.2：`clang -target arm64-apple-ios16.5 -fuse-ld=/usr/lib/llvm-18/bin/ld64.lld -Wl,-platform_version,ios,16.5,16.5 -Wl,-arch,arm64 -dynamiclib -fobjc-arc -arch arm64 -isysroot <iPhoneOS16.5.sdk 路径> -I<40 条路径> <全部源文件> -framework <10 个框架> -lz -lsqlite3 -lstdc++ -o libFLEX.dylib`），再加第 7 条的链接参数。
   - A 编不过再试 B，B 也编不过就停（见 §1.8）；**不许在 A 没跑完的情况下直接跳 B**，两种编法的完整命令与完整输出都要记下来。
9. **完整记录**：编译命令原文 + 全部 stdout/stderr 原文（不许只截尾巴 20 行），存进结果文件附录或随结果文件一起推上 TanTa 的日志文件（见 §1.7）；编译耗时、沙箱编前 `memory.current` 各记一行。

### 1.6 核验产物（编出来才验，编不出跳过本节、走 §1.8）

1. `file libFLEX.dylib` 必须显示 `Mach-O 64-bit dynamically linked shared library arm64`（只含 arm64，不许含 armv7 / arm64e / x86_64）。
2. `nm -gU libFLEX.dylib | grep -i FLEXManager` 必须能看到 `FLEXManager` 相关符号（至少 `_OBJC_CLASS_$_FLEXManager` 与 `_OBJC_METACLASS_$_FLEXManager`；符号名以实测为准，写进结果文件）。
3. `otool -L libFLEX.dylib` 列出的依赖框架必须与 §1.5 第 4 条的 10 个框架一致（多一个、少一个都要写清并说明原因；系统库 `libSystem` / `libc++` / `libobjc` 是 clang 默认带的，不计在内）。另加一条：`otool -L` 里不应出现对 `libclang_rt.ios.a` 的动态依赖（它是静态编入的，Xcode 行为一致；若出现了，写清原因再定夺）。
4. 大小与 SHA：`ls -l` 字节数 + `sha256sum` 完整 hash 写进结果文件（调研参考值 1,648,412 B 是旧版编出的，**现版实测值以本轮为准**，不许拿旧值当结论写）。
5. `otool -l libFLEX.dylib | grep -A2 LC_ID_DYLIB` 记 install name（写进结果文件；Stage 1 的 dlopen 路径要用到它）。

### 1.7 归档与日志（编出来才归档；日志无论编出编不出都要推）

1. 把编出的 `libFLEX.dylib` 归档到 TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib`（**新目录 builds-flex/，不要放进 builds/**——builds/ 里是 BluedHush 探针版三件套，覆盖即事故）。
2. 归档前核对：归档文件的 SHA 必须与 §1.6 第 4 条的 SHA 一致（不一致就停下，先查是不是传错了文件）。
3. 同时把 FLEX 的 LICENSE 文本（仓库根 LICENSE，BSD 3-clause）与仓库里夹带的第三方 LICENSE（Stage 0 已实测存在，逐个列出路径：`Classes/Network/PonyDebugger/LICENSE`、`Classes/Network/OSCache/LICENSE.md`、`Classes/GlobalStateExplorers/DatabaseBrowser/LICENSE`、`Classes/GlobalStateExplorers/Keychain/SSKeychain_LICENSE`、`Classes/GlobalStateExplorers/SystemLog/LLVM_LICENSE.TXT`）一并归档到 `bluedhush-exchange/builds-flex/`（文件名与原路径对应，写进结果文件；Stage 4 打包 deb 时要附这些 LICENSE，本轮先归档备着）。
4. **日志（吸取 Stage 0 的 L-2 教训）**：最终版 A（或 B）的完整构建输出必须随结果文件一起推上 TanTa——放在结果文件附录里，或单独推 `bluedhush-exchange/results/task-flex-stage0-retry-build.log`（路径写进结果文件）；**不许只留沙箱 SHA 指纹**。中间迭代的日志（A2/A3/B2 等）至少列 SHA 指纹与沙箱路径，最终版的完整输出必须上 TanTa。
5. 编不出则不归档（§1.6、§1.7 第 1–3 条跳过），但日志照第 4 条推（最终版 A/B 的完整输出同样要上 TanTa，免得下次又要信指纹）。

### 1.8 编不过的失败路径（编不出就走这条，不要硬改源码、不要写 shim）

1. **立即停下**，不要试第三种编法、不要改 FLEX 源码、不要降 SDK 版本、不要删文件、不要加 `-w` 掩盖警告、不要把报错的文件从源文件清单里踢出去、**不要自己写 shim 实现 `__isPlatformVersionAtLeast`**（见 §2 新铁律 ㉘）。
2. 结果文件里写清：① 第一个编不过的错误原文（完整一行 + 上下各 5 行上下文）；② 触发文件（完整路径）+ 行号；③ 完整的编译命令原文（含第 7 条的新增链接参数）；④ 沙箱环境（clang 版本、Theos 版本、SDK 路径、`.a` 的路径 + 大小 + SHA-256）；⑤ 已排除的可能原因（例如“已确认 40 条 `-I` 全给了”、“已确认 3 个 .mm + 1 个 .c 全在清单里”、“已确认 `.a` 里含 `__isPlatformVersionAtLeast` 且有 arm64 切片”——每条排除都要有实测依据，不许写“应该不是这个问题”）。
3. **改源码等于分叉，以后没法跟上游**——这是调研报告 §10 Stage 0 的失败出口原话，本轮照搬：哪怕改一行 FLEX 源码就能编过，也**不许改**，写进结果文件等父侧定夺。**shim 同理**：自己实现 `__isPlatformVersionAtLeast` 会把 `@available` 的判定语义变成我们自己的实现，94 处版本分支可能走错路，本轮不许做。

## §2 铁律（REV19/REV20 铁律继承 + Stage 0 的 4 条 + 本轮新增 2 条）

继承（REV20 任务书 §2 逐条仍有效，执行时先读一遍再动手；与本轮无关的条目——例如 BHLog 格式串、sweep 守卫、height 回调禁调 `cellForRowAtIndexPath:`——本轮不写 BluedHush 代码，不触发，但铁律本身仍有效）：
- 原工程资料只作排错对照，不直接照抄；所有做法必须融进我们自己的插件结构，按我们自己的运行时补丁机制重写（Arue 2026-12-08 13:42 立规）。**本轮适用范围见 §0.0**：FLEX 是第三方开源库，不是原版插件；本轮不改 FLEX 源码、不抄原版插件实现。
- 同一修法最多两轮（本轮是编译 spike 的重试，不占轮次）；写 replacement 前先查 076 表（本轮不写 replacement，不触发）；计数必须当天重算，不许沿用旧算式；**结果文件必须写 TanTa 推送提交**（推送时间以 GitHub API / 提交时间为准，见 §0.0）。
- 不许碰 LiveContainer（Ai-TuTu `projects/livecontainer-autopip/`，Arue 2026-12-05 说过不汇报也不碰）；不许碰 Ai-TuTu 里其他项目的文件夹与仓库根目录外的配置；Minis 结果文件执行完立即推，不等审过。

Stage 0 新增（4 条，继续有效，违反即不可交付）：
- **新铁律 ㉓：不改 FLEX 源码。** 任何一个 .m / .h / .mm / .c 都不许改（改一行即分叉，以后没法跟上游）；编译错误只记不改；需要改源码才能编过时，停下写进结果文件等父侧定夺。
- **新铁律 ㉔：不碰 BluedHush 主工程。** Ai-TuTu `projects/bluedhush/` 下的任何文件（`Tweak.xm`、`BHOverlay.m`、`Makefile`、开关定义、面板代码）一律不动；本轮不产生 BluedHush 代码提交、不产生 BluedHush 三件套；`builds/` 里的探针版三件套不许覆盖。
- **新铁律 ㉕：不碰 instructions.md 以外的 TanTa 路径。** 本轮只写三处：结果文件 `bluedhush-exchange/results/task-flex-stage0-retry.md`、产物目录 `bluedhush-exchange/builds-flex/`、构建日志 `bluedhush-exchange/results/task-flex-stage0-retry-build.log`（见 §1.7 第 4 条）；`instructions.md`、`README.md`、其他 `results/` 文件、`builds/` 一律不碰。
- **新铁律 ㉖：行号、SHA、大小全部实测。** 结果文件里的每一个数字（文件数、行数、字节数、SHA-256、SDK 版本、clang 版本、编译耗时、推送时间）都要有实测命令与输出作依据；凭记忆写的数字一律按错算。

本轮新增（2 条，违反即不可交付）：
- **新铁律 ㉗：`.a` 来源只认 LLVM 官方发布包。** 只从 GitHub `llvm/llvm-project` releases 的官方 macOS 二进制包取 `libclang_rt.ios.a`，并核对官方公布的 SHA-256；不许从不明链接、网盘、别人发的压缩包、Xcode 提取取（Arue 2026-12-09 13:29 拍板原话：`.a` 从 LLVM 官方包取）。SHA 校验不过就停，不许用。
- **新铁律 ㉘：不许写 shim。** 不许自己实现 `__isPlatformVersionAtLeast`（或任何同名符号）去顶链接错误；`@available` 的判定语义只能由官方 compiler-rt 提供，自己实现会改 94 处版本分支的运行时行为，且 shim 要随产品发货、多一处审计面。编不过就停，写进结果文件等父侧定夺。

## §3 验收

### 3.1 静态检查（代码侧，不上真机也能验；缺一项即不可交付）

- **基线对**：`git rev-parse HEAD` 是 `63a6f58` 开头的 40 位 hash，提交时间 2026-06-11 15:33:57 -0500，`git status` 干净（§1.4）。
- **`.a` 来源对**：下载地址是 GitHub `llvm/llvm-project` releases 的官方 macOS 包（版本以实测为准，写清文件名）；官方 SHA-256 校验通过（写清来源 URL 与实测值）；`llvm-nm` 见 `__isPlatformVersionAtLeast`；`llvm-ar t` 内容已列；`lipo -info` 见 arm64 切片（§1.1–1.2）。
- **`.a` 安放对**：只在沙箱工具链目录（§1.3），未进 Ai-TuTu、未进 deb 产物清单、未进 FLEX 源码树；路径 + 大小 + SHA-256 已写（§1.3）。
- **文件数对**：.m / .h / .mm / .c 的实测数与 §1.4 第 4 条的清单一致；3 个 .mm 与 1 个 .c 的路径逐个写清；同名头文件组数实测值已写（§1.4）。
- **编法对**：保留目录结构编（§1.5 第 1 条）；**40 条** `-I` 全给了（编译命令里逐条可见，原任务书的 35 条已作废）；**10 个框架** + 3 个库全给了；只编 arm64 单架构；源文件清单与 §1.4 的清点一致（171 + 3 + 1，一个不许漏）；Stage 0 已验证的编译选项（`-Wno-error`、`MODULESFLAGS=`）都在（§1.5 第 6 条）；新增链接参数只有 `-lclang_rt.ios`（或 `.a` 路径）这一项（§1.5 第 7 条）。
- **源码未改**：`git status` 干净 + `git diff HEAD` 为空（编译产物不算——产物放构建目录，不许进源码树；若构建产物进了源码树，先清掉再验）。
- **日志已上 TanTa**：最终版 A（或 B）的完整构建输出已随结果文件推上 TanTa（附录或单独日志文件，见 §1.7 第 4 条），不许只留沙箱 SHA 指纹（Stage 0 的 L-2 本轮不许重犯）。
- **结果文件口径**：四句话提交口径齐全（FLEX 提交 hash + 时间、`.a` 的 LLVM 包版本 + 地址 + SHA-256、沙箱产物 SHA、TanTa 归档 SHA，产物不存在的写清“无”）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；节编号唯一且顺序正确。

### 3.2 两种结局（只取其一，写死）

| 结局 | 条件（全部满足才算） | 含义 | 下一步 |
|---|---|---|---|
| **Stage 0 重试通过（编出）** | ① dylib 编出；② `file` 显示 arm64 单架构；③ `nm` 能看到 `FLEXManager` 符号；④ `otool -L` 依赖框架与 §1.5 第 4 条的 10 个框架一致；⑤ 归档 SHA 与沙箱产物 SHA 一致；⑥ LICENSE 已归档；⑦ 最终版构建日志已上 TanTa | 沙箱补上 compiler-rt builtin 后能编过 2026 年的 FLEX 源码，前置条件 C-1 满足；下一轮 Stage 1 最小 tweak 真机跑通 | 下一轮写 Stage 1 任务书（最小 tweak + dlopen + showExplorer 真机验，iOS 27、私 API、amfi 三项未证实留给 Stage 1） |
| **Stage 0 重试不通过（编不出）** | ① 两种编法（A 与 B）都跑过，完整命令与完整输出都记了（最终版完整输出已上 TanTa，见 §1.7 第 4 条）；② 第一个新错误原文 + 触发文件 + 行号已写进结果文件（§1.8）；③ FLEX 源码 0 改动（`git status` 干净）；④ `.a` 未被 shim 顶替（无自写符号实现） | 补 builtin 后仍链不过，或出现新错误；前置条件 C-1 仍不满足，集成降级为「不建议集成」，除非父侧另定方案（例如换工具链——**本轮不许擅自换工具链、擅自换基线、擅自写 shim**） | 停，不要往面板接线；结果文件写清第一个新错误，等父侧定夺 |

### 3.3 判定

Stage 0 重试两种结局（通过 / 不通过）只取其一，§3.1 的静态检查齐全，方可算本轮完成。**编不出不是失败，是结论**——把第一个新错误写清楚就是本轮的交付物，不许为了“编出”去改源码、写 shim、换基线、换工具链。

## §4 结果文件与交付

- 结果文件：TanTa `bluedhush-exchange/results/task-flex-stage0-retry.md`，Minis 执行完立即推（不等父侧审查；审不过就补新文件）。
- 内容必须有：§1 逐条回应（取包核对、验符号、安放、基线复核、重链命令与完整输出、产物核验、归档 SHA、或失败路径的第一个新错误）；文件 SHA + 字节数复核表（实测，不许凭记忆）；四句话提交口径（FLEX 提交 hash + 时间、`.a` 的 LLVM 包版本 + 地址 + SHA-256、沙箱产物 SHA、TanTa 归档 SHA）；**TanTa 推送提交（完整 hash + 推送时间，必须写，时间以 API/提交时间为准）**；时间线（取包/验符号/重链/归档/推送五段时间自洽）；节编号唯一且顺序正确。
- 编译：沙箱 Altare sg-sgp04（`make` 或 clang 直编，见 §1.5 第 8 条），`-j1` / `-j2`（编前先看 `memory.current`；沙箱真实配额 1.65 核 / 约 4.4 GiB，别按 `nproc` 的 16 核规划；下载 LLVM 包前先查磁盘余量，见 §1.1 第 2 条）；0 error 方为通过（warning 逐条列出，不许用 `-w` 藏起来）。
- 产物归档：编出则归档 TanTa `bluedhush-exchange/builds-flex/libFLEX.dylib` + LICENSE 文本（§1.7）；编不出则不归档，结果文件里写清失败路径（§1.8），但最终版构建日志照推（§1.7 第 4 条）。
- **不产 BluedHush 三件套，不碰设备，不用回滚。** 结果文件里如实写：本轮不涉及 BluedHush 主工程，不涉及真机安装。

## §5 未闭合（本轮不做，留给下一轮）

- **Stage 1**：最小 tweak 真机跑通（`%ctor` + `dlopen` + `showExplorer`，照抄 buginux Tweak.xm:55-104 的结构，路径改成 rootless 可读位置；自签装上，进 Blued 后触发一次 FLEX；验收：工具条出现、Views 打开视图层级、关闭恢复正常、全程无闪退）。未证实项：iOS 27 私 API 是否还在、自签环境 dlopen 非系统路径 dylib 是否被 amfi 放行、FLEX 窗口与 Blued 场景的交互。**本轮不做。**
- **Stage 2**：接面板「增强」球 + 开关（增强分类球下加第 2 个功能球「调试」，2 字；独立开关 `BHSwitch_flex_debug` 默认关；`setSkippedViewPredicate` 排除 BH* 视图；启动时强制 `networkDebuggingEnabled = NO`；入口日志按 hook-discipline 规则 1）。**本轮不做。**
- **Stage 3**：直达视图层级 + 取证联动（`presentEmbeddedTool:[FLEXHierarchyViewController delegate:...]`；选中的 view 类名/frame 回写 BHOverlay.log）。**本轮不做。**
- **Stage 4**：验收与收尾（完整回归、deb 里附 FLEX LICENSE 与第三方 LICENSE、安装包体积增量写进报告）。**本轮不做。**
- fishhook 与宿主 App 的重复符号问题（Blued 是否静态链了 fishhook 未证实）：本轮只编 dylib，发现不了宿主侧重复符号，Stage 1 链接/加载时再验。
- FLEX 现版编出的 dylib 实际大小：以本轮实测为准（调研参考值 1,648,412 B 是旧版）。
- 任务书版本：FLEX-S0R1 起草 2026-12-09，基线 FLEX 上游 `63a6f58`，tag `FLEX-S0R1-20261209`。**Stage 0 重试跑完之前不写 Stage 1 任务书。**
