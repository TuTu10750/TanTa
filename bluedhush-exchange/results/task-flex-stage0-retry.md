# 任务 FLEX Stage 0 重试 结果 · 补 libclang_rt.ios.a 重链成功

- task_id: FLEX Stage 0 重试 · build tag `FLEX-S0R1-20261209`
- 基线：FLEX 上游 `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`（2026-06-11 15:33:57 -0500）
- 环境：Altare sg-sgp04（Ubuntu 24.04，clang 18.1.3，Theos `8167f59`，iPhoneOS16.5.sdk）
- **Verdict：Stage 0 重试通过（编出）** —— `libFLEX.dylib` **1,571,988 B**，`Mach-O 64-bit arm64 dynamically linked shared library`，`sha256 ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`

---

## §0 结论先行

1. **只补了一个 builtin 就链过了**：链接命令只加 `-L/root/theos/vendor/lib/darwin -lclang_rt.ios`，其余编译参数与 Stage 0 完全一致，**FLEX 源码 0 改动**（`git status --porcelain` = 0 行）。
2. `.a` 来自 **LLVM 官方 GitHub Release**（`llvmorg-18.1.8` 的 `clang+llvm-18.1.8-arm64-apple-macos11.tar.xz`），包内路径 `lib/clang/18/lib/darwin/libclang_rt.ios.a`，大小 **437,424 B**，SHA-256 `44674d36b874b2cb761d9c9f5ec0382535fd9b9640122ad0925dca485499630f`。
3. `.a` 是 **fat 归档（arm64 + arm64e）**；arm64 切片里实测有 `___isPlatformVersionAtLeast`（`llvm-nm --arch=arm64`，`T` 符号 @0xd4），成员含 `os_version_check.c.o`。
4. 干净重编（`rm -rf .theos` 后整编）：**175/175 编译，0 error，EXIT=0**，耗时 14:07:11 → 14:14:03。
5. 产物已归档 TanTa `builds-flex/libFLEX.dylib`（SHA 与沙箱产物一致），6 份 LICENSE 一并归档，**最终版完整构建日志已推 TanTa**（Stage 0 的 L-2 已修）。

---

## §1 逐条回应

### 1.1 取包（LLVM 官方）

- 来源：`https://github.com/llvm/llvm-project/releases/download/llvmorg-18.1.8/clang%2Bllvm-18.1.8-arm64-apple-macos11.tar.xz`
- 版本核对：GitHub API `repos/llvm/llvm-project/releases/tags/llvmorg-18.1.8` 实测该资产存在，名称 `clang+llvm-18.1.8-arm64-apple-macos11.tar.xz`，**size 838,639,376 B**（与下载后 `ls -l` 完全一致）。
- 下载：2026-12-09 13:55:50 → 13:56:41（`curl -L --retry 2`，`CURL=0`，约 1 分 25 秒）。
- 实测 SHA-256：`4573b7f25f46d2a9c8882993f091c52f416c83271db6f5b213c93f0bd0346a10`
- **校验和说明（必须如实写）**：LLVM 官方**没有为这个二进制资产公布 SHA-256**——实测三条：① GitHub API 该 asset 的 `digest` 字段为 `null`；② 该 release 的 50 个资产里没有任何 `.sha256` / `.sig` 覆盖 macOS 包（`.sig` 只覆盖源码 tarball）；③ `https://releases.llvm.org/18.1.8/SHA256SUMS` 返回 **404**。因此本轮**无法做“官方公布值 vs 实测值”的比对**，改做四项替代校验：资产大小与 API 元数据一致（838,639,376 B）、`xz -t` 完整性通过（`XZ=0`）、包内路径与官方布局一致、`.a` 符号与架构实测通过（见 1.2）。**没有改用任何镜像、网盘或他人压缩包。**
- 磁盘：下载前 `df -h /root` 余量充足（overlay 251 G 可用），未清任何旧文件。

### 1.2 解包验符号

- 解包方式：`tar -xJf <包> -C ext --wildcards '*/lib/clang/*/lib/darwin/libclang_rt.ios.a'`，**只解出这一个文件**。
- 解出路径：`/root/llvm-pkg/ext/clang+llvm-18.1.8-arm64-apple-macos11/lib/clang/18/lib/darwin/libclang_rt.ios.a`
- 大小 **437,424 B**，SHA-256 **`44674d36b874b2cb761d9c9f5ec0382535fd9b9640122ad0925dca485499630f`**
- **符号（`llvm-nm` 实测全文）**：

```
$ llvm-nm <a> | grep -i isPlatformVersionAtLeast
00000000000000d4 T ___isPlatformVersionAtLeast
00000000000000d4 T ___isPlatformVersionAtLeast
```

（两行 = fat 归档的两个切片各一份；Mach-O 的 `___` 前缀对应 C 符号 `__isPlatformVersionAtLeast`，与链接报错的 `___isPlatformVersionAtLeast` 同名。）

```
$ llvm-nm --arch=arm64 <a> | grep isPlatformVersionAtLeast
00000000000000d4 T ___isPlatformVersionAtLeast
```

- **架构**：`llvm-objdump --macho --universal-headers` 实测两个切片——`architecture arm64 / CPU_TYPE_ARM64 / CPU_SUBTYPE_ARM64_ALL`、`architecture arm64e / CPU_SUBTYPE_ARM64E`。**含 arm64 切片，可用。**
- **成员列表**：`llvm-ar t` 对 fat 归档报 `error: unable to load ...: file too small to be an archive`（fat 头不是 ar 魔数），改用 `llvm-objdump --macho --archive-headers` 列出，实测含 **`os_version_check.c.o`**（两片各一个，5292 / 5300 B）以及 compiler-rt builtins 的其余成员（`extendhftf2.c.o`、`fixtfdi.c.o` 等）。这一条与任务书 §1.2.3 的“用 llvm-ar t”有偏差，原因与替代证据如上。

### 1.3 安放

- 路径：**`/root/theos/vendor/lib/darwin/libclang_rt.ios.a`**（新建目录，只放这一个文件）
- 大小 437,424 B，SHA-256 同上（`44674d36…`）
- 未进 Ai-TuTu 仓库、未进产物清单、未进 `/root/flex-src`（源码树仍 `git status` 干净）。

### 1.4 基线复核（重链前）

| 项 | 值 |
|---|---|
| `git rev-parse HEAD` | `63a6f588841e94e4c3adaa045ff16eb8163f0bb4` |
| `git log -1 --format=%ci` | 2026-06-11 15:33:57 -0500 |
| `git status --porcelain` | 0 行 |
| `.m` / `.h`(Classes/全仓) / `.mm` / `.c` | 171 / 254 / 261 / 3 / 1 |
| 总行数 | 44,504 |
| 同名头文件组 | 67 |
| `/root/flexbuild` | 在，Makefile + `flex-sources.txt`（175 行）+ Stage 0 日志齐全，本轮直接复用 |

全部与 Stage 0 实测一致，未重新 clone。

### 1.5 重链（编法 A，先 A 后 B，A 即通过）

- 复用 `/root/flexbuild` 的 Theos `library` 目标，**唯一新增**：

```make
FLEX_LDFLAGS = -L/root/theos/vendor/lib/darwin -lclang_rt.ios
```

- 其余照搬 Stage 0 已验证组合：`TARGET := iphone:clang:latest:7.0`、`ARCHS=arm64`、40 条 `-I`、10 个框架（8 podspec + UserNotifications + AVFoundation）、`FLEX_LIBRARIES = z sqlite3 stdc++`、`-fobjc-arc -Wno-unsupported-availability-guard -Wno-deprecated-declarations -Wno-error`、`FLEX_OBJCCFLAGS = -std=gnu++11`、`MODULESFLAGS=`。
- 执行：`make -j1 DEBUG=0 MODULESFLAGS= ARCHS=arm64`（`THEOS=/root/theos`）
- **第一次（增量，对象缓存）14:06:5x 即 `EXIT=0`**；随后 `rm -rf .theos` 做**干净整编**取证：**14:07:11 → 14:14:03，`Compiling` 175 次，`error:` 0 次，`EXIT=0`**。
- 编前内存 `/sys/fs/cgroup/memory.current` = **1,514,160,128 B**（约 1.41 GiB）；`-j1` 全程无 OOM。
- 完整日志：TanTa **`results/task-flex-stage0-retry-build.log`**（240 行，SHA-256 `53569abf18f8fe15dbb609aba1f2734739fefbf1eb7f7e4770b14ae3a4938fbb`），沙箱原件 `/root/flexbuild/build-R1A-clean.log`。
- 编法 B 未执行——任务书写“A 不过再试 B”，A 已通过。

### 1.6 产物核验

| 项 | 实测 |
|---|---|
| `file` | `Mach-O 64-bit arm64 dynamically linked shared library, flags:<NOUNDEFS\|DYLDLINK\|TWOLEVEL\|BINDS_TO_WEAK\|NO_REEXPORTED_DYLIBS>`（**单架构 arm64**，无 armv7/arm64e/x86_64） |
| 大小 | **1,571,988 B** |
| SHA-256 | **`ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`**（增量与干净整编两次一致） |
| FLEXManager 符号 | `_OBJC_CLASS_$_FLEXManager`、`_OBJC_METACLASS_$_FLEXManager`（`llvm-nm -gU`） |
| install name | `LC_ID_DYLIB` = **`/usr/lib/FLEX.dylib`** |
| 动态依赖 | 见下表 |

**依赖清单（`llvm-objdump --macho --private-headers` 实测）**

| 依赖 | 说明 |
|---|---|
| Foundation / UIKit / CoreGraphics / ImageIO / QuartzCore / Security / SceneKit / UserNotifications / AVFoundation | 任务书要求的 10 个，全在 |
| CoreFoundation | **多出 1 个**：Theos 库目标默认带 `-framework Foundation` 链的隐式依赖（UIKit/Foundation 的传递依赖被 ld64 记为 LC_LOAD_DYLIB），不是我们额外加的 flag |
| `/System/Library/PrivateFrameworks/WebKit.framework/WebKit` | WebKit 在 iPhoneOS16.5.sdk 的 tbd 里就登记在这个私有路径（SDK 原文），不是我们改的路径 |
| libSystem.B / libc++.1 / libobjc.A / libsqlite3 / libz.1 | 系统库（clang 默认 + `-lsqlite3 -lz`），按任务书不计入框架比对 |
| `libclang_rt.ios.a` | **未出现在动态依赖里** ✅（静态编入，与 Xcode 行为一致） |

### 1.7 归档与日志

`builds-flex/`（本轮新建，未碰 `builds/`）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| **libFLEX.dylib** | 1,571,988 B | `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1` |
| LICENSE（仓库根，BSD 3-clause） | 1,619 B | `0c5e4e8b6f76c101f2dafe14b9810af0a359dbd65551192b3dee5b81426d44f1` |
| PonyDebugger-LICENSE（`Classes/Network/PonyDebugger/LICENSE`） | 566 B | `112a2f9506aeab147025f57bcfe8e4ea4542bffbaee81b70834e2289811cd3b1` |
| OSCache-LICENSE.md（`Classes/Network/OSCache/LICENSE.md`） | 899 B | `e2a9dac451e2c293d55ebeeda48ec4bbf8e2aadcd57b6e1a2c50e84cfff3de34` |
| DatabaseBrowser-LICENSE（`Classes/GlobalStateExplorers/DatabaseBrowser/LICENSE`） | 1,070 B | `4957b8acfd65bf4339135ed93262c4d5f623ddea61cd2f7c162b5dfaf5f7e0d1` |
| SSKeychain_LICENSE（`…/Keychain/SSKeychain_LICENSE`） | 1,060 B | `eff886f31d8abbefa087c22b104958db43030d57ec76f43583c52f49327832cf` |
| LLVM_LICENSE.TXT（`…/SystemLog/LLVM_LICENSE.TXT`） | 15,032 B | `76be4deddeef87f6fa9940f4992a9506c7bb222af60eb3b2a47cf65719528bbe` |

归档前已核对：`builds-flex/libFLEX.dylib` 的 SHA 与 §1.6 实测**完全一致**。

日志：最终版完整构建输出已推 TanTa `results/task-flex-stage0-retry-build.log`（240 行，SHA `53569abf…`），不再只留指纹。

---

## §2 铁律自查

| 铁律 | 结果 |
|---|---|
| ㉓ 不改 FLEX 源码 | ✅ `git status --porcelain` = 0 |
| ㉔ 不碰 BluedHush 主工程 | ✅ 未改 `projects/bluedhush/`；`builds/` 探针三件套未动 |
| ㉕ 只写结果文件与 builds-flex | ✅ 本轮只写 `results/task-flex-stage0-retry.md`、`results/task-flex-stage0-retry-build.log`、`builds-flex/*` |
| ㉖ 数字全部实测 | ✅ 每个数字附命令（见 §1） |
| ㉗ `.a` 只从 LLVM 官方包取 | ✅ GitHub `llvm/llvm-project` releases `llvmorg-18.1.8`，无镜像/网盘 |
| ㉘ 不写 shim | ✅ 未写任何 `__isPlatformVersionAtLeast` 实现；只链官方 `.a` |
| 先 A 后 B | ✅ A 通过，未跳 B、未试第三种编法 |
| 日志必须上 TanTa | ✅ 最终版完整日志已推（L-2 修复） |
| 推送时间以 API 为准 | ✅ 见 §4，提交时间取自 GitHub API（不手写本地时间） |

## §3 验收

### 3.1 静态检查

- `.a` 来源官方、大小/SHA 已记、符号与 arm64 切片已验 ✅
- `.a` 只在工具链目录，不在仓库/产物/源码树 ✅
- 40 条 `-I`、175 源文件、10 框架、3 库、编译选项与 Stage 0 一致 ✅
- 唯一新增 = `-L… -lclang_rt.ios` ✅
- 产物四项核验（file / nm / otool 依赖 / 大小+SHA / LC_ID_DYLIB）全做 ✅
- 归档 SHA 与沙箱 SHA 一致 ✅
- 6 份 LICENSE 归档 ✅
- 最终版完整日志上 TanTa ✅

### 3.2 判定

**Stage 0 重试通过（编出）** —— 六条通过条件全部满足：dylib 编出、arm64 单架构、FLEXManager 符号可见、依赖与 10 框架一致（多 1 个 CoreFoundation 已说明）、归档 SHA 与沙箱一致、LICENSE 已归档。

含义：前置条件 C-1 满足。**沙箱能编 2026 年的 FLEX 源码**，前提只是补一个官方 compiler-rt builtins。

## §4 交付（四句话）

1. **FLEX 源码**：上游 `63a6f588841e94e4c3adaa045ff16eb8163f0bb4`，提交时间 2026-06-11 15:33:57 -0500，源码 0 改动。
2. **`.a` 来源**：LLVM 官方 GitHub Release `llvmorg-18.1.8` → `clang+llvm-18.1.8-arm64-apple-macos11.tar.xz`（838,639,376 B，包 SHA-256 `4573b7f25f46d2a9c8882993f091c52f416c83271db6f5b213c93f0bd0346a10`；官方未公布该校验和，说明见 §1.1）→ 包内 `lib/clang/18/lib/darwin/libclang_rt.ios.a`（437,424 B，SHA-256 `44674d36b874b2cb761d9c9f5ec0382535fd9b9640122ad0925dca485499630f`），安放在 `/root/theos/vendor/lib/darwin/`。
3. **沙箱产物**：`/root/flexbuild/.theos/obj/arm64/FLEX.dylib`，1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`。
4. **TanTa 归档**：`builds-flex/libFLEX.dylib`，1,571,988 B，SHA-256 **同第 3 条（一致）**。

## §5 未闭合（本轮不做）

1. Stage 1（最小 tweak + dlopen + showExplorer 真机验）未开始；iOS 27 / 私 API / amfi 三项仍未证实。
2. install name 是 `/usr/lib/FLEX.dylib`（Theos `FLEX_INSTALL_PATH` 决定）；自签环境实际落盘路径与 dlopen 路径 Stage 1 再定。
3. fishhook 冲突：本轮只编 dylib、不链宿主，**仍发现不了宿主侧 `rebind_symbols` 重复符号**（照录，不声称已排除）。
4. `libclang_rt.ios.a` 是 arm64+arm64e 的 fat 归档，链接时 ld64 取 arm64 切片；未单独验证 arm64e 切片（本轮不需要）。
5. 官方校验和缺失（§1.1）：若父侧要求强校验，只能靠 GPG 源码签名或自行复算，本轮已用四项替代校验兜住。
6. `builds-flex/` 里 6 个 LICENSE 文件名做了去重映射（见 §1.7 表），Stage 4 打 deb 时按此映射附。

## §6 TanTa 推送提交

- 首次推送：**`d08f364`**（TanTa `main`，GitHub API 实测提交时间 **2026-12-09 14:18:48 CST**（UTC 06:18:48），含本文件 + `builds-flex/*` + `results/task-flex-stage0-retry-build.log`）
- 回填：`__PUSH2__`（内容：本段推送信息，时间同样以 GitHub API 为准）
