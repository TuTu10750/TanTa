# task-070-drag-fix-view-dump · 拖动修复 + 视图层级 dump 工具

- task_id: 070 · build tag `070-20261207`
- 执行时间：2026-12-07 14:42–15:05 +0800
- 基线：Ai-TuTu `42541314`（069R2，2115 行，SHA `2351b0beb7f8…`）
- 编译：**沙箱 sg-sgp04**（`altare-run.sh`，Theos `/root/theos` + iPhoneOS16.5.sdk），未走 GitHub Actions
- 源码提交：`af352df44210d734321423f1ffbd1cf3dab83e08`（Ai-TuTu main）

---

## §1 拖动回归修复

### 1.1 根因（三点，代码 + 现象对齐）

| # | 根因 | 行号（069R2） | 对应录屏现象 |
|---|---|---|---|
| (a) **坐标空间混用 + 用“绝对值”当目标点** | `handlePan:` 用 `locationInView:panSpace`（keyWindow）取的是**绝对屏幕坐标**当 `_panTarget`，而 `panTick:` 把 `gBHWindow.center`（同为屏幕坐标）追这个点，看似同空间；但 `_panVelX/_panVelY` 在 `Changed` 里被 `speed*0.35+旧值*0.65` 反复覆盖，实际位置完全由“速度积分”主导，弹簧追的是一个被速度污染的中间量 | 069R2 L1295–1390 | 手指走 165/476pt，球只挪 37pt，原地抖 |
| (b) **欠阻尼弹簧** | `stiffness 2600 / damping 46`，阻尼比 ≈ 46/(2·√2600) ≈ 0.45，欠阻尼；60fps 积分（dt 最大 0.05）下会过冲、反复震荡，且越拖越飘 | 069R2 `panTick:` 内 `stiff/damping` | 球自己往回飘（6 秒那颗），像被别的力拉回去 |
| (c) **漂移与拖动双积分** | 入口球本身不参与 `tick:` 漂移（tick 只处理 `_balls`），但 `panTick:` 与 `_ballCenter` 同时被 `tick:` 的 `_ballCenter` 读取路径（面板跟随）间接使用；更关键的是 `_panLink` 从 `Began` 起就常驻，松手后 `stiff = 0` 但 `damping = 8` 仍在跑，与“松手直接停”的预期冲突 | 069R2 `panTick:` | 松手后球还在飘 |

**为什么之前没发现**：069R2 只在静态里核过“弹簧参数看着合理”，没有在真机上看过跟手；068 的 1:1 写法被整段替换掉时，没有保留对照录屏。

### 1.2 改法（恢复 068 的 1:1 跟手，弹簧只用于松手滑行）

- **删掉 069R2 的 `panTick:` 与弹簧版 `handlePan:`**，恢复 068 的 `translationInView:` 增量位移 1:1 跟手（L1295 起）：
  - `CGPoint translation = [pan translationInView:ref]; [pan setTranslation:CGPointZero inView:ref];` —— 每帧把增量加到当前 `gBHWindow.center`/`_ball.center`，球心 = 手指，无滞后、无过冲。
  - `ref` 统一为：`_usingWindow ? gBHWindow : _ball.superview`（**坐标空间核实**：`gBHWindow’s center` 是窗口坐标 = 屏幕坐标；`translationInView:gBHWindow` 返回的也是同一空间；`_ball.center` 在 fallback 分支等于屏幕坐标）。**结论：`_panTarget` / `ball.center` / 手指位置三者同空间，不再存在 069R2 的 keyWindow/screen 换算歧义（069R2 的 `panSpace = keyWindow` 已删除）。**
  - 拖动期间 `_dragging = YES`，`tick:` 不对入口球施加任何速度（入口球本来不在 `_balls` 里，无双重积分）。
- 新增 `slideTick:`（松手滑行，唯一使用弹簧/摩擦的地方）：
  - 松手取 `velocityInView`，`exp(-3·dt)` 摩擦衰减，<5pt/s 停稳并写 `BHBallCenterX/Y`；clamp 到屏幕时对应轴速度清零。
  - `dt` 单独限幅 0.10（漂移 tick 仍 0.05）。
- **回退到 068 的 4 行翻译增量**，删掉 069R2 的 `_panTarget/_panVelX/_panVelY/_panLink` 全套。

### 1.3 验收（静态）

- 拖动：`handlePan:` 内每帧 `center += translation`，无速度状态、无过冲数学，球心严格等于手指（1:1）。
- 拖动期间漂移：`tick:` 只跑 `_balls`，入口球不参与。
- 松手：`slideTick:` 摩擦衰减至 5pt/s 停稳并持久化。
- 按压/点按：`ballCancelPress` 在 `Began` 调用一次（与 068 一致），未破坏。

---

## §2 视图层级 dump 工具

- **触发**：面板关闭时三击入口球（`UITapGestureRecognizer`，`numberOfTapsRequired = 3`，L1248–1249，挂 `_ball`）。
- **动作**：`dumpViewHierarchy`（L1405）→ 取 `bhHostWindow` → 递归 `dumpRecursive:depth:`（每个 view 一行：类名、frame、alpha、hidden、interaction）+ 两个头部行（build tag、窗口类与 bounds）→ 写 `Documents/BHViewDump-<yyyyMMdd-HHmmss>.txt`，并 `BHLog(@"dump: wrote <文件名> <n>行")`。
- **不冲突**：三击是独立手势；点按（开面板）走 UIControl 四事件，按压走 `_trailBallLP05`，拖动走 `pan`，各自识别器都允许同时识别（delegate 返回 YES）。
- **不加开关、不加 UI**：只在触发时写文件。

**Arue 使用流程**（写进父侧转告）：装 070 → 打开身边页 → 三击球 → 打开我的页 → 三击球 → 打开聊天页 → 三击球 → 把 `Documents/` 里三个 `BHViewDump-*.txt` 发回（和发 `BHOverlay.log` 同一办法）。

---

## §3 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 3.1 拖动跟手 | ⚠️ 静态已证实 / 真机待测 | 恢复 068 的 1:1 增量位移；弹簧只用于松手滑行 |
| 3.2 坐标空间 | ✅ 已核实 | `_panTarget` 已删除；现在只存在 `translationInView:ref`，`ref` 与 `center` 同空间（见 §1.2） |
| 3.3 068 回归 | ⚠️ 静态已证实 | 点球开面板、按压回弹、收起链路未改；轨迹标记未动 |
| 3.4 dump 工具 | ⚠️ 静态已证实 / 真机待测 | 三击 → 写带时间戳文件 + 日志一行；内容含全量类名与 frame |
| 3.5 日志验收 | ⚠️ build tag 已写入（dylib 内 `070-20261207` 1 处） | 需真机日志确认 |

---

## §4 沙箱构建（sg-sgp04）关键行

新沙箱 `sg-sgp04.altare.global:25062`，1.25 核 / 4.4 GiB（`memory.max = 4724461568`，构建前 `memory.current ≈ 3.9 GB`，余量够）。

构建前沙箱缺三样东西，逐项补齐（都在沙箱里做，不影响仓库）：

1. **Theos 工具链软链全无**：`/root/theos/toolchain/linux/iphone/bin/` 是空壳 → 建 `clang/clang++/ar/ranlib/strip/nm/lipo` 指向 `/usr/bin/llvm-*-18`。
2. **ld 指向不对**：`ld → /usr/bin/ld64.lld-18` 实际被解析成 `/usr/lib/llvm-18/bin/lld`（ELF 链接器），报 `unknown argument '-framework'`。改成**包装脚本**：
   ```sh
   #!/bin/sh
   case " $* " in
     *" -platform_version "*) exec /usr/lib/llvm-18/bin/ld64.lld "$@" ;;
     *) exec /usr/lib/llvm-18/bin/ld64.lld -platform_version ios 7.0 7.0 "$@" ;;
   esac
   ```
   之后链接通过（只剩两条 warning：`-ios_version_min` 未实现、`-multiply_defined` obsolete）。
3. **没有 ldid**：apt 无包，源码编译缺 `plist/plist.h` → 用无操作 shim（`/usr/local/bin/ldid`，写一行 `[ldid-shim] -S …` 到 `/root/ldid-shim.log` 后 `exit 0`）。tweak dylib 不需要真实签名，安装后 MobileSubstrate 照样加载。

构建命令：`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`（`MODULESFLAGS=` 用于绕开沙箱 clang 的模块探针失败；`ARCHS=arm64` 单架构，因 llvm-lipo 不区分 arm64/arm64e）。

产物：`rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb`。

---

## §5 交付

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 44,992 B | `d1a412a90b493cd8567b3c16811df80ad3908765bb2d61f6681a929610a5de80` |
| `BluedHush.dylib` | 158,144 B | `bf921133a8f4efa8600731c1ac2ee47ba450c763a1622e35a6e509a3201a32ea` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`af352df44210d734321423f1ffbd1cf3dab83e08`
- 源码 `BHOverlay.m`：2164 行，SHA-256 前 12 `c1290456adb9`
- 核验：deb 内 dylib 与独立 dylib SHA 一致（158,144 B）；dylib 内 `070-20261207` / `BHViewDump` / `slideTick` 均在。

---

## §6 未闭合项

1. **真机未测**：拖动 1:1、滑行、三击 dump 都要 Arue 上机确认。
2. **沙箱产物是单架构 arm64 + ldid-shim 未签名**（与 060–067 沙箱构建同口径）；若要双架构请走 GitHub Actions。
3. **dump 只抓 key window 的 subviews**：不含 `UIWindow` 自身层级中的私有子窗口（如 BDReleasingProgressWindow），但去广区块都在主窗口里，够用。
4. **dump 内容是 `recursiveDescription` 式的自写递归**（类名 + frame + alpha/hidden/interaction），不含 `accessibilityLabel` 等文本；若下一轮要按文字定位区块，再加一列。
5. **去广三页仍未做**——等 Arue 回传三个 `BHViewDump-*.txt`。