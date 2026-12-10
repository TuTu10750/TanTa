# rev26-merged-build-manifest — 构建清单（074R26M1）

## 1. 构建环境与基线

| 项 | 值 |
|---|---|
| 任务 | `REV26-MERGED-PROBE-REV1` |
| build tag | `074R26M1` |
| 任务书基线 | `7e111ecf4def33cf7abbe83417a17dba6eac83cf`（2026-12-07 03:00:17 UTC，`bluedhush: build log [skip ci]`） |
| 实际构建基线 | `1d031a9d462ef4176707ba6c611b7eca450a6967`（origin/main，2026-12-10 05:39 UTC）——**任务书基线是它的祖先**，两者之间只有 BUILD-LOG 提交；CHAT-FIX-A1..A5 与 REV24 探针只存在于后者，故以实际 main 构建，未改写历史、未覆盖文件 |
| 代码分支 / 提交 | `rev26m1`：`38919f9d241ed1d07f25485eed5fad4988a7b57a`（父 `1d031a9`）→ `be12458e2618820bbdfaa4e3ea0f87a75d5de4c3`（fix） |
| main 合并 | `ea06f49` → `c59f71f`（`--no-ff`，已推 origin） |
| 干净检出 | `/root/clean26m1`（`git worktree add origin/main`，构建前工作区干净） |
| 工具链 | Theos `/root/theos`，SDK iPhoneOS16.5 |
| 构建命令 | `make -j1 DEBUG=0 PACKAGE_VERSION=1.0.0-1 MODULESFLAGS= ARCHS=arm64` + `make package …` |
| 结果 | EXIT=0，**0 error** |

说明：`MODULESFLAGS=`（关 -fmodules）与 `ARCHS=arm64`（SDK16.5 下 arm64e 会产出同名 arm64 切片导致 lipo 失败）是本沙箱既有构建约束，不是本轮新引入的代码改动。

## 2. 源码 SHA-256（最终版）

```
a58db097297bfa9a01c4e20693c689a90b0e496d945073fc759d35cdf5f856b3  BHProbeRev26M.h
0abae2239af1e6ae304b9e37079b715f3154493e3d0e589352f9524ef0ef1e0d  BHProbeRev26M.m
221932587701433e1dcd73d34b1ea43257f8afe5cecc39ee566d70db770cc8a2  BHProbeBundle.m
f3533300de8a8fe986fc9f50f40c085d35fb43d5aadb5aed41e4622123bd66d3  BHProbeP1.m
b7b399cff0ed52b994b5610e5389612c02fa34935771bc27a8b90fc890c69f0c  Tweak.xm
86c12e5a5f524c1a9e3973bffd7359c9523a7906772cb7cf451858a3e9e79392  Makefile
882d8f03d1432e0542d805471086ca19126dc3f5f02321f217a2baf13e76ede0  BHOverlay.m
c4c672bcf9bea765e8aff86ff8d2a93a42c6758316ea2174ece928a852e23386  BHChatLiveFix.m   （未改）
85a518768df1718326f9bf9545ade6c7f8ed970dbfd6902d0a5f6247d58fa1fd  tables/objc_meta-7.50.3.txt
```

## 3. 产物

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 617,322 B | `93bf8401e4137ffd0715bade0fb0dba8032ff673a0eabc86654af8026d9f223f` |
| BluedHush.dylib | 380,832 B | `bbfbeb8d641db1367f35959cea8934e61f8e604276b7b183d4078c90b743b3e6` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- dylib：`Mach-O 64-bit arm64 dynamically linked shared library`（单架构）。
- deb：Version `1.0.0-1`；包内 `var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` 与上表 dylib **逐字节相同**；另含 `libFLEX.dylib`（1,571,988 B，`ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`）与 7 份 LICENSE（APPLE_LICENSE / DatabaseBrowser / LICENSE / LLVM / OSCache / PonyDebugger / SSKeychain）。

## 4. 二进制字串核验（§16.2）

| 字串 | 次数 | 要求 |
|---|---|---|
| `074R26M1` | 2 | 出现 ✓ |
| `074R25-20261210` | 0 | 0 ✓ |
| `074R26-20261210` | 0 | 0 ✓ |
| `074R24-20261210` | 0 | 0 ✓ |
| `base=7e111ecf4def33cf7abbe83417a17dba6eac83cf` | 1 | 出现 ✓ |
| `BHProbeBundle` | 60 | ≥20 ✓ |
| `probe CITY-GATE` | 9 | ≥1 ✓ |
| `probe NEARBY-HEADER` | 26 | ≥1 ✓ |
| `A1.initWithFrame` / `A2.preferredHeight` / `A3.p_contentHeight` / `A4.p_baseHeaderHeight` / `A5.layoutSubviews` | 各 1 | CHAT-FIX-A1..A5 安装标签在 ✓ |
| `BHSwitch_flex_debug` | 1 | 在 ✓ |
| `BHSwitch_no_scene_match` | 0 | 0 ✓ |
| `page-ball` | 1 | 在 ✓ |
| 中文球标签（UTF-16LE） | 身边 1 / 聊天 2 / 我的 1 / 访客 1 / 开屏 2 / 底栏 1 | 各 ≥1 ✓ |

**启动头**：源码为 `probe log boot build=%@ base=7e111ecf… injected=1`（build 由 `kBHBuildTag` 拼接），因此整串不以单一字面量出现在二进制；真机首行必须是 `probe log boot build=074R26M1 base=7e111ecf4def33cf7abbe83417a17dba6eac83cf injected=1`，否则按 §17.1 停。

## 5. 禁改代码扫描（§16.2 末段）

- 新模块 `BHProbeRev26M.m`：`109` **0 处**；`contentInset` 仅注释 1 处；无任何 `frame =` 赋值；无 `_disableScroll =`；无 `return NO` 落在手势路径（唯一 `return NO` 在限流函数 `R26AllowStack`）。
- `BHProbeBundle.m`：`109` 0 处。
- 二进制里 `109` 共 8 处，**全部是 REV19/REV16 既有诊断字串**（`[BHRemove] y109 probe: …`、`y109 backtrace`、`y109 constraintFIX`），本轮未新增、未修改；不属于“改返回值代码”。
- 未出现：`orig - 109` / `ret - 109` / `totalHeight - 109` 式返回值修改；手势返 NO；x 钳 0；`_disableScroll` 写值；`allowsHeaderViewsToFloat` 写值。

## 6. diff 范围（相对 `1d031a9`）

```
BHOverlay.m        +2  -2     （tag 一行 + boot base 一行）
BHProbeBundle.m    +7  -81    （REV24 A9/A1/A10 钩子迁出）
BHProbeP1.m        +3  -1     （P-1c 日志补 caller0）
BHProbeRev26M.h   +12  -0     （新增）
BHProbeRev26M.m  +686  -0     （新增）
Makefile           +1  -1     （文件表加 BHProbeRev26M.m）
Tweak.xm           +2  -0     （import + 安装调用）
rootless/…deb     Bin          （构建产物，仓库既有跟踪路径）
```

未动：`BHFlex.m`、`FLEXI18N.*`、`BHSettings*`、`BHRemove*.m`、`BHChatLiveFix.m`、`BHRev14Soulmate.m`（diff 均为空）。

## 7. 探针方法清单（新增安装）

CITY-GATE 5 条：`gestureRecognizerShouldBegin:`、`setContentOffset:`、`setContentOffset:animated:`、`viewDidAppear:`、`viewDidDisappear:`。
NEARBY-HEADER 17 条：`p_totalHeight`、`totalHeight`、`p_topHeight`、`p_footerHeight`、`switchTopHeight`、`getAtTheMomentViewTopToSuper`、`getAtTheMomentViewLeftToSuper`、`bd_setFrame:`、`setTabSwitchView:`、`setNowTabSwitchView:`、`layoutSubviews`、`refreshUI`、`p_setupDisplayData`、`p_processFooterPoisition`、`nearbySceneMatchingModelArray`、`p_rowForData:`、`tableView:cellForRowAtIndexPath:`、`tableView:willDisplayCell:forRowAtIndexPath:`。
（`numberOfRows` 复用 P-1c 单钩子，不重复安装。）

## 8. 冻结方法/文件清单

- CHAT-FIX-A1..A5：`initWithFrame:` / `preferredHeight` / `p_contentHeight` / `p_baseHeaderHeight` / `layoutSubviews`（`BDSessionCallLiveHeader`）——文件 diff 为空，安装标签在。
- D1 sessionName 区分键：未改。
- FLEX 融合（`BHFlex.m`、`FLEXI18N.*`、`vendor/libFLEX.dylib`）：未改。
- `+cellHeight`（P-1a 钩子）：未改。

## 9. 预期日志样例

见 `rev26-merged-city-gate.log`、`rev26-merged-nearby-header.log`（均为格式模板，真机未跑）。

## 10. 禁止行为清单（本 build 自检）

不改返回值 / 不改参数 / 不写 ivar / 不设 frame / 不设 contentOffset / 不设 contentInset / 不改 allowsHeaderViewsToFloat / 不写 switchTop / 不改门控分支 / 不改 tab 数据 / 不改 cell hidden / 不加定时器 / 不全局 hook UIView setFrame: / 不批量装 UIKit 私有方法 / 不加修法代码。
