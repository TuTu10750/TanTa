# 任务 FLEX Stage 1 修复结果 · 沙箱侧完成（候选 A 与修法 A/B 待一次真机复测）

- task_id: FLEX Stage 1 修复 · build tag `FLEX-S1F1-20261209`
- 基线：`builds-flex/libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（原样用，未重编）；FLEX 上游 `63a6f58`（2026-06-11 15:33:57 -0500）；测试 tweak 基线 Ai-TuTu `projects/flextest/` `12541bb`
- 环境：Altare sg-sgp04（clang 18.1.3，Theos `8167f59`，iPhoneOS16.5.sdk）
- **状态：沙箱侧全部完成（0 error、包内容逐项核过）。真机证据未回，所以候选 A 判定与修法 A/B 效果一律写「待真机」，本文件不写“真机已验”。**

---

## §0 结论先行

1. 修复测试 tweak 只加了任务书允许的两件：**验证日志**（§1.1）与**两处调用侧修法**（A：窗口全屏；B：玻璃降级）。**0 个 replacement、0 次 swizzle、0 处 FLEX 类修改、0 处 `FLEXExplorerToolbar` frame 赋值。**
2. **修法 A 的时机问题已在代码里处理**：`pre-show explorerWindow created=` 这行日志**只扫 `UIApplication.windows` 里已有的 `FLEXWindow`**，不调 KVC getter——否则那一次访问就会触发懒加载，等于替 A1 提前把窗口建出来（会把验证本身污染掉）。
3. 修复测试包：**`1.0.0-2`**，`FLEXTest-fix.deb` **518,078 B**，SHA-256 `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478`；dylib **70,828 B**，SHA `6b214905a6d6cd074fc4e1f56b6b3da26abeeecb2cf7ef2364a7f503504979c2`（比 Stage 1 的 53,268 B 大，多出来的是验证日志与修法代码）。
4. 包内 `libFLEX.dylib` 实测 `ba7db9da…`（与归档一致）；7 份 LICENSE；filter 只有 `com.danlan.xiaolan`；`*BluedHush*` 命中 0。
5. 完整构建日志（含 `make -n` 展开的真实 clang argv）已推 TanTa。

---

## §1 逐条回应

### 1.1 验证日志（钉死候选 A）

代码位置（`Tweak.xm`，409 行，实测行号）：

| 日志组 | 位置 | 内容 |
|---|---|---|
| show 前窗口清单 | `:63` `BHFTDumpWindows` / 调用 `:246` | `windowCount=` + 每窗一行 `win cls=… frame=… level=… hidden=… key=…` + 单列 `appKeyWindow cls=… frame=…` |
| show 前 explorerWindow 是否已建 | `:254` | `pre-show explorerWindow created=0/1 frame=…`（**只扫 windows 里的 FLEXWindow，不触发懒加载**） |
| 修法 A1 | `:258`–`:264` | `key restored to host window=… bounds=…` 或 `key restore failed: no fullscreen host window` |
| 修法 A2 | `:268`–`:281` | `explorerWindow frame set to <…> from scene/screen (before=<…>)` |
| show 后 explorerWindow / 工具条 | `:152` `BHFTDumpExplorer`，调用 `:296` | `explorerWindow.frame=`、`explorerVC.view.bounds=… safeArea=…`、`toolbar cls=… frame=…`、`toolbar item[i] cls=… frame=…`（逐个）、`dragHandle frame=…` |
| 修法 A 生效 | `:292` | `fixA effective=1/0 frame=<…>` |
| 修法 B | `:137`/`:145` | `glass replaced count=<n> before=<…> after=UIBlurEffect(SystemMaterial)`，0 也写 0 |
| 二次快照 | `:298` 起 0.3s | `post-show+0.3s` 再打一组 explorer/toolbar + 再跑一次修法 B |

### 1.2 修法 A（调用侧，未碰 FLEX 源码）

- **A1**（`:258`）：遍历 `UIApplication.windows` 找「未隐藏 + bounds 等于全屏 + rootViewController 类名含 `Blued` 或 `Tabbar`」的窗口，`makeKeyWindow`，日志记类名与 bounds。
- **A2**（`:268`）：先 KVC 取 `explorerWindow`（触发懒加载），拿到 before frame；用「主窗的 windowScene → foregroundActive scene → `UIScreen.bounds`」三级回退取目标 bounds，把 frame 设成全屏；若 `windowScene` 为空，`@try` KVC 补上；日志记 target/来源/before。
- 顺序写死：`pre-show` 扫描 → A1 → A2 → `showExplorer`。**A1 之前没有对 explorerWindow 的任何访问**（见 §0 第 2 条）。
- 无 swizzle：`grep -c 'MSHookMessage|MSHookFunction|method_exchangeImplementations|class_addMethod'` = **0**；无 FLEX 类修改。

### 1.3 修法 B（show 之后，只遍历 explorerWindow）

- 位置 `:137` `BHFTFixGlass`，`showExplorer` 后立即一次（`:297`）、下一 runloop +0.3s 再一次（`:298`，工具条晚建时兜底），两次各记一行。
- 做法：递归遍历 explorerWindow 的视图层级，只对 `UIVisualEffectView` 且 `effect` 类名含 `Glass` 的，换成 `[UIBlurEffect effectWithStyle:UIBlurEffectStyleSystemMaterial]`；不改 FLEX 类、不动 toolbar 的 frame/约束（`grep 'FLEXExplorerToolbar.*frame *='` = 0）；没找到就记 `count=0 (no UIGlassEffect found)`，不写“已处理”。

### 1.4 修复测试包

- `Package: com.aitu.bluedhush.flextest` / `Name: FLEXTest` / **`Version: 1.0.0-2`** / `iphoneos-arm64`
- 版本号实现：`Makefile` 里固化 `PACKAGE_VERSION = 1.0.0-2`（Theos 默认会在 control 的版本后追加 `-1`，直接写 `1.0.0-2` 会变成 `1.0.0-2-1`，实测确认后改用这个写法；deb 内实测 `Version: 1.0.0-2`）
- 描述已按任务书写明「修法 A 窗口全屏 + 修法 B 玻璃降级」
- 包内容（实测）：`FLEXTest.dylib` 70,828 B、`FLEXTest.plist`（filter 只有 `com.danlan.xiaolan`）、`libFLEX.dylib` 1,571,988 B（包内 SHA `ba7db9da…`）、`usr/share/doc/com.aitu.bluedhush.flextest/` 下 **7 份 LICENSE**；`*BluedHush*` 命中 **0**
- 安装布局与 Stage 1 完全一致：`var/jb/Library/MobileSubstrate/DynamicLibraries/`

### 1.5 真机步骤（给 Arue，8 步）

1. **先杀 Blued 进程再重进**（explorerWindow 懒加载只建一次，不杀进程测不到 A 的前后差别）
2. 卸载 Stage 1 的 `FLEXTest 1.0.0-1` → 装 `FLEXTest-fix 1.0.0-2`（不卸 REV20）
3. 进身边页看红球 + `ctor`
4. 点球 → 截图（工具条）+ 日志：`dlopen ok` / `FLEXManager got` / `showExplorer called` / `networkObserverEnabled=0` / **§1.1 三组验证日志**
5. 看工具条 5 按钮是否全宽 → 点 Views 开层级页 → 看状态栏
6. FLEX 开着时球应还在上面；再点球 → `hideExplorer called`、FLEX 关
7. 下拉刷新 + 进聊天列表，看崩不崩
8. 卸载修复包，重进确认球消失

### 1.6 失败路径（字段已备好，等真机日志填）

- 修法 A 未生效：窗口清单逐行原文 + A1 行 + A2 的 before/after + toolbar/5 item 的 frame
- 修法 B 未生效：`glass replaced count=` 行 + 全宽但全黑的截图 + 是没找到还是换了仍黑
- 一弹就闪退：`.ips` 全文 + 闪退前最后 20 行日志 + 网络监控状态
- 三种都要求「证据写齐」；本轮不叠加第三种修法

### 1.7 构建日志

- TanTa `results/task-flex-stage1-fix-build.log`（134 行，SHA-256 `8935dba749da6d11fcf24b0e923d75a49075b241cb1fd1de3c0eed8e6a10c83f`）
- 三块：① 构建命令；② 实际输出（Preprocessing/Compiling/Linking/Signing/打包，`error:` 0 行，2 条 ld64 历史 warning）；③ `make -n` 展开的真实 clang++ 编译与链接 argv（112 行）

---

## §2 铁律自查

| 项 | 结果 |
|---|---|
| 不改 FLEX 源码 | ✅ `/root/flex-src` `git status` 0 行 |
| 不碰 BluedHush 主工程 | ✅ `projects/bluedhush/` 0 改动；`builds/` 未动；未产 BH 三件套 |
| 只写 results + builds-flex/stage1 | ✅ 只新增 `results/task-flex-stage1-fix.md`、`results/task-flex-stage1-fix-build.log`、`builds-flex/stage1/FLEXTest-fix.{deb,dylib}`；**未覆盖 `FLEXTest.deb`**（实测仍在，512,868 B `c8e53c1e…`） |
| 0 replacement / 0 swizzle | ✅ 4 类 hook API 命中 0；`replace` 3 次全是自己函数名 `BHFTReplaceGlass` 与日志串 `glass replaced` |
| 不 hook BD* 类 | ✅ `BD[A-Z]` 命中 0 |
| 不含 FLEX 源文件 | ✅ 工程内 `.m`/`.mm`/`.c` 0 个（只有 `Tweak.xm`） |
| show 前不碰 explorerWindow（A1 前提） | ✅ pre-show 只扫 windows |
| 主线程 | ✅ `dispatch_get_main_queue` 4 处覆盖 show/hide/A/B |
| 网络监控不写 | ✅ `setNetworkDebuggingEnabled` 0；`flex_networkObserverEnabled` 只读 |
| toggle 以实际状态为准 | ✅ 只有 `fixA effective=1` 才置 `gFTShown`，否则下次点按重试 show |

## §3 验收

### 3.1 静态检查

基线 / 测试 tweak 独立目录 / 两处修法位置 / toggle 语义 / 主线程 / 网络监控 / 包信息 / 日志上 TanTa / 五句话口径 —— **全部满足**（逐项见 §1、§2）。

### 3.2 结局

**待真机（三种结局尚未定型）**。沙箱侧条件全齐；§3.2 的九条真机证据未回传，故不写“修复通过 / 部分通过 / 不通过”中的任何一个。

### 3.3 候选 A 判定

| 项 | 结论 |
|---|---|
| 候选 A（keyWindow 是小球窗口 → explorerWindow 被建成小球大小） | **待真机（未判定）** |

**判据（真机日志回来后照此表勾，只取其一）**：
- `pre-show appKeyWindow` 是 40×40 球窗（level 2001）且 bounds 同尺寸 → **A 证实**；修法 A（A1 把主窗设回 key + A2 全屏 frame）之后 `explorerWindow.frame` 应为 440×956。
- `pre-show appKeyWindow` 就是主窗 440×956 → **A 证伪**；那就只看修法 B，结果文件写清“A 证伪、B 生效/未生效”。
- 修法 A 生效但点 Views 后列表才堆 → **C 浮现**，下一轮按根因报告 §5.3 加 tableView.frame/contentSize/cell frame 日志。

### 3.4 C-2① 回答状态

**待真机**（需要工具条全宽截图 + 层级页截图 + 状态栏截图三件套）。

## §4 交付（五句话）

1. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（包内实测一致）。
2. **修复测试 tweak 提交**：Ai-TuTu `projects/flextest/`，**`a21a45c`**（GitHub API 提交时间 **2026-12-09 15:55:23 CST**，UTC 07:55:23）。
3. **沙箱修复测试包**：`/root/flextest/rootless/com.aitu.bluedhush.flextest_1.0.0-2_iphoneos-arm64.deb`，**518,078 B**，SHA-256 `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478`；dylib **70,828 B**，SHA-256 `6b214905a6d6cd074fc4e1f56b6b3da26abeeecb2cf7ef2364a7f503504979c2`。
4. **TanTa 归档**：`builds-flex/stage1/FLEXTest-fix.deb` 518,078 B，SHA-256 **`4bea5a2c…`（与第 3 条一致）**；`builds-flex/stage1/FLEXTest-fix.dylib` SHA-256 **`6b214905…`（一致）**。
5. **Stage 1 测试包对照**：`builds-flex/stage1/FLEXTest.deb` 512,868 B，SHA-256 `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f`（本轮未覆盖）。

## §5 时间线（沙箱侧，CST）

| 时刻 | 事件 |
|---|---|
| 15:52 | 改代码（验证日志 + 修法 A/B + toggle 语义） |
| 15:53–15:54 | 版本号试算与首轮编译（0 error） |
| 15:54–15:55 | 最终构建 + `make -n` 日志合成 |
| 15:55:23 | 代码推送 `a21a45c`（GitHub API 时间） |
| 15:55 | 三件套归档 TanTa |

真机两段（安装、8 步验证）待 Arue，收到证据后补进本文件。

## §6 未闭合

1. 候选 A 判定、修法 A/B 效果、C-2① 回答：全部待真机。
2. 真机 `.ips` / 截图 / 日志未收到；失败路径字段已备好但为空。
3. Stage 2（面板「调试」球 + `BHSwitch_flex_debug`）/ Stage 3（层级联动）/ Stage 4（验收收尾）：本轮 0 行相关代码。
4. fishhook 与宿主重复符号：只 dlopen 已编 dylib，仍不涉及。
5. 沙箱 `dpkg-deb -x` / `tar -x` 在本环境会报 `Cannot mkdir`（proot 已知怪象，Stage 1 也踩过），本轮改用 `ar x` + `xz --format=lzma -dc` + `tar -xOf` 逐文件核验，未影响任何结论。

## §7 TanTa 推送提交

- 首次推送：**`bf01270`**（TanTa `main`，GitHub API 实测提交时间 **2026-12-09 15:56:54 CST**（UTC 07:56:54）；含 `results/task-flex-stage1-fix.md`、`results/task-flex-stage1-fix-build.log`、`builds-flex/stage1/FLEXTest-fix.{deb,dylib}`）
- 回填：`__PUSH2__`（内容：本段推送信息）