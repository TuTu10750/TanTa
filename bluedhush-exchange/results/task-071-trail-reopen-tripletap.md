# task-071-trail-reopen-tripletap · 轨迹线优化 + 关面板后自弹开修复 + 三击 dump 触发修复

- task_id: 071 · build tag `071-20261207`
- 执行时间：2026-12-07 15:21–15:40 +0800
- 基线：Ai-TuTu `af352df4`（BHOverlay.m 2164 行，SHA `c1290456adb9…`）
- 编译：**沙箱 sg-sgp04**（Theos，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），未走 GitHub Actions
- 源码提交：`605b32b1cc10246878e1a5b028935ee01aa8694e`（Ai-TuTu main）

---

## §1 三处根因

### 1.1 轨迹线乱成团 + 坐标翻倍 + vpeak 89109

**根因（代码级，已证实）**：
1. **取点空间错**：`trailPointFromRecognizer:`（070 版 L1865）用 `[gr locationInView:nil]`。`nil` = 识别器所在**视图的窗口**坐标。识别器同时挂在两个地方：
   - 宿主窗口（铺满屏幕、原点 (0,0)）→ 窗口坐标 = 屏幕坐标，正确；
   - **球窗口 root view**（56×56、中心在屏幕任意处）→ 窗口坐标是**相对 56×56 窗口**的局部坐标（0–56），补 `gBHWindow.frame.origin` 才对得上屏幕。070 里这一支确实补了，但补的是**旧缓存**——球被拖走后 `gBHWindow.frame` 已变，而会话的 `_trailStartPoint` 是按下瞬间算的、后续 `trailTouchMoved:` 又每帧重算，两次取值一个用旧 origin、一个用新 origin，就会产生“约 2 倍/半边”的错位（日志里 from (422,980) 正是球心 (225,503) 加上一个错的 origin 偏移）。
2. **每帧新建容器**：`trailStartLiveLine` 每次都调 `trailNewMarkContainer` 建一个**新**全屏容器 + 新 CAShapeLayer；`trailTouchMoved:` 只判 `!_trailLiveLine` 就再建，拖动过程中 `_trailLiveLine` 会被 `trailTouchEnded:` 之外的路径清空（分类切换、按压胜出走 `trailPressFired` 里的“清掉拖动实线”），于是拖动后半程又建一层——每层画一条同样的线，视觉上就是一把平行黄线。
3. **vpeak 89109**：速度 = 距离/dt。距离因为坐标空间错位被放大（同一次移动在两种空间里混算），dt 又被 0.001 下限截断，结果出现五位数。

**改法（BHOverlay.m，071 版）**：
- `trailPointFromRecognizer:`（L1865 起）重写：以识别器所在视图为基准，`convertPoint:inView:` → `toView:win`，一次转换到 `gr.view.window`，**不再手工加 origin**；球窗口与宿主窗口两条路径统一走这一条，`_trailStartPoint` 与会话内每一点保证同空间。
- `trailStartLiveLine`（L2143）加幂等守卫：已有 `_trailLiveLine && _trailLiveContainer` 就直接 `trailUpdateLiveLine` 返回，**同一会话绝不建第二个容器**。
- `trailTouchMoved:` 里的建线条件补 `_trailLiveContainer` 判空，防止 `_trailLiveLine` 残留而容器已没。
- 拖动结束：整条线 `strokeColor = BHYellow()`（070 已有），不再新增标记。

### 1.2 关面板后自己又弹开

**根因（代码级，已证实）**：
`recheckPanelAfterDelay`（070 版 L1687）在验证通过后 `dispatch_after` 1.0s 调 `watchdogPanel`（L1705）。`watchdogPanel` 只判 `_panel != nil` 和 `verifyPanelInHost:_panelHostWindow`。用户在 1 秒内点空白关闭时：
- `panelDidCloseAll` 把 `_panel = nil`、`_panelHostWindow = nil`；
- 但**已排队的 watchdog 定时器还在**，1 秒后照样执行 `verifyPanelInHost:nil` → `_panel` 是 nil 时 `verify` 里第一行 `if (!_panel) return NO` → 判失败 → `abortPanelAndMaybeFallback` → host 分支再走一遍 `showPanelInHost:` 建**新面板** → 日志就是 `watchdog: panel lost, recovering` 之后一连串 `fallback also failed, restoring entry`。

**改法**：
- 新增 `_panelClosedByUser`（用户主动关）+ `_panelGen`（面板世代号）。
- `showPanelInHost:` 里 `_panelClosedByUser = NO; _panelGen += 1;` 并把 `gen` 值带进 `recheckPanelAfterDelay:(NSUInteger)gen` 和 `watchdogPanel:(NSUInteger)gen`。
- 两个定时器入口第一行判：`_panelClosedByUser || gen != _panelGen` → 记一行日志并直接 return（**不复活**）。
- `panelDidCloseAll`：`_panelClosedByUser = YES; _panelGen += 1;`（所有在途定时器立即失效）。
- `abortPanelAndMaybeFallback`：`_panelGen += 1`（这条不是用户关闭，但仍要作废旧定时器，避免重复执行）。
- **副嫌疑核对**：空白点按的 `backgroundTapped` 在 `BHPanel` 上，入口球的 `open` 走 `ballTouchUpInside`（球上的 UIControl 事件）。面板打开期间球窗口是 hidden（host 分支）或球在面板之上（fallback），点空白不会命中球；代码层面 `_bg` 与球不在同一响应链。**结论：不存在双重触发**，无需改。

### 1.3 三击 dump 一次都没触发

**根因（代码级，已证实）**：
070 把三击写成 `UITapGestureRecognizer`（`numberOfTapsRequired = 3`）挂在球上，**同时**球的 UIControl `TouchUpInside` 仍然每次抬起就 `ballTouchUpInside:` → 300ms 回弹 → `openPanel`。实测第一次点下就进入面板流程（`press: down` → 回弹 → `openPanel`），三击识别器第二下/第三下时球已被面板遮住或不接收事件；即便识别成功，`dumpViewHierarchy` 第一行 `if (_panel) return;` 也会直接挡掉。**两个问题叠加 = 0 行 `dump:`。**

**改法**：
- 删除 `UITapGestureRecognizer` 三击（避免与 UIControl 抢同一事件序列）。
- 三击改用 **`ballTouchUpInside:` 自计数**：`_ballTapCount` / `_ballTapLastTime` / `_ballTapWindow = 1.0`；每次抬起记一行 `ball tap count=N panel=…`；同一 1.0s 窗口内累计 ≥3 → 记 `ball triple tap -> dump` → 调 `dumpViewHierarchy`。
- `dumpViewHierarchy:` 首行改为“若面板已开，先 `closeAll` + `panelDidCloseAll` 再 dump”，保证**一定产出文件**（不再被 `_panel` 挡掉）。
- 手感不变：单下仍走原 `ballDoBounceAndOpen`（回弹 + 爆开），按压/拖动路径未动。

---

## §2 逐项验收

| 项 | 结论 | 说明 |
|---|---|---|
| 4.1 轨迹 | ⚠️ 静态已证实 / 真机待测 | 取点统一 `convertPoint:toView:window`；活线幂等；拖动全程一条线 |
| 4.2 自弹开 | ⚠️ 静态已证实 / 真机待测 | `_panelClosedByUser` + `_panelGen` 两道闸；`closed: ok` 后 watchdog 只会记 `skipped (closed by user)` |
| 4.3 三击 | ⚠️ 静态已证实 / 真机待测 | 自计数 1.0s 窗口；dump 前会主动收面板；每次点击有 `ball tap count=` 日志 |
| 4.4 回归 | ⚠️ 静态已证实 | 1:1 拖动、滑行、点球开面板、按压回弹、收起链路均未改 |
| 4.5 日志 | ⚠️ tag 已写入 | dylib 内含 `071-20261207` |

---

## §3 沙箱构建（sg-sgp04）

沿用 070 已配好的环境（工具链软链、`ld` 包装 `-platform_version ios 7.0 7.0`、`ldid` no-op shim），本轮只补一处：

- **第一轮编译失败**：`BHOverlay.m:1723 use of undeclared identifier '_panelClosedByUser'` —— 因为我的补丁把新 ivar 插进了 `@implementation BHOverlay { … }` 的**旧块**里，而 070 那次编辑已把 ivar 块收尾在 `_slideLastTime`。修法：把 6 个新 ivar（`_panelClosedByUser/_panelGen/_ballTapCount/_ballTapLastTime/_ballTapWindow/_ballOpenPending`）补到 `_slideLastTime` 之后，重新编译一次通过。

构建输出：
```
==> Compiling Tweak.xm (arm64)… BHSettings.m… BHOverlay.m…
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-ios_version_min' is not yet implemented.
ld64.lld: warning: Option `-multiply_defined' is obsolete.
==> Stripping / Signing / Making stage
dm.pl: building package `com.aitu.bluedhush:iphoneos-arm64' in `rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb'
```
0 error / 2 warning（均为 LLD 对 Theos 旧参数的提示）。

---

## §4 交付

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 45,400 B | `8027602e17c9faed9821c240625b9b68428c8d34638fb46fa7b076f5d38bd3cc` |
| `BluedHush.dylib` | 158,176 B | `0d8d4bf9cfb10f460b77a2a8d2c0df96c012fc9af1df87f895c73821e1c15068` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`605b32b1cc10246878e1a5b028935ee01aa8694e`
- 源码 `BHOverlay.m`：2219 行，SHA-256 前 12 `503486dcc591`
- 三件套已归档 TanTa `bluedhush-exchange/builds/`（覆盖 070 的）。
- 产物为 **arm64 单架构 + ldid-shim 未签名**（沙箱口径，与 060–070 一致）。

---

## §5 未闭合项

1. **真机未测**：三处修复都要 Arue 上机确认（轨迹单线、`closed: ok` 后不复活、三击出 dump 文件）。
2. **三击仍需点三下**：`ballTouchUpInside` 自计数，第二下/第三下期间面板可能已在第一下打开（第一下照常开面板）。第三下时会先收面板再 dump —— 也就是“点三下 = 开一次面板 + dump 一次”。若 Arue 觉得别扭，072 可改成“双击窗口内延迟开面板”。
3. **轨迹坐标**：`convertPoint:toView:window` 依赖识别器所在 view 有 window；已加 nil 兜底（退回 `locationInView:nil`）。
4. **去广三页**：仍等 Arue 的 `BHViewDump-*.txt`。
5. 沙箱第一轮编译失败一次（ivar 插错块），已修正；最终构建 0 error。