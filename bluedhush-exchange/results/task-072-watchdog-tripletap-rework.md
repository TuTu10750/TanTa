# task-072-watchdog-tripletap-rework · watchdog 开着面板也复活 + 三击结构性不可达（再修）

- task_id: 072 · build tag `072-20261207`
- 执行时间：2026-12-07 15:55–16:05 +0800
- 基线：Ai-TuTu `605b32b1`（071，BHOverlay.m **2226 行**，SHA `503486dcc591…`，与任务书核对一致）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`，0 error / 2 warning
- 源码提交：`830f50260ae16f6e68f11cb9bf2e5d61d31a56e1`（Ai-TuTu main）

---

## §1 watchdog：开着面板也复活 —— 根因与修法

### 1.1 verify 谓词逐项结论（071 版）

| 谓词 | 判断 | 会不会在面板开着时翻成失败 |
|---|---|---|
| `_panel == nil` | 面板对象为空 | 不会（开着就有对象） |
| `_panel.superview == nil` | 面板已从宿主编移除 | 不会（宿主不会无故移） |
| `_panel.window != host` | 面板归属窗口变了 | 不会（宿主窗口稳定） |
| `_panel.hidden \|\| alpha < 0.01` | 面板自身隐/透明 | 不会（面板 alpha=1） |
| `frame < 100×100` | 面板尺寸异常 | 不会（全屏） |
| **`[_panel bhIsRenderable]`** | **见下** | **会！这就是 071 的坑** |

`bhIsRenderable`（BHPanel 内）逐项：
- `!self.superview || !self.window` → 不会
- `self.hidden || self.alpha < 0.01` → 不会
- `frame < 100×100` → 不会
- `_balls.count < 5` → 不会（固定 5 颗）
- **`_balls[0].hidden \|\| _balls[0].alpha < 0.01` → 会！**

**结论**：`bhIsRenderable` 把“第 1 颗分类球是否可见”当成了面板是否正常渲染的硬条件。用户关掉子面板、或点空白开始 `closeAll` 时，分类球要飞回入口球并把 alpha 打到 0；恰好在那个动画窗口里 watchdog 到点，就会看到 `_balls[0].alpha = 0` → `verify: not renderable` → 判“面板丢了” → `abortPanelAndMaybeFallback` → `showPanelInHost` 再 present 一遍（肉眼：面板自己又打开一次，fallback 分支还只剩 tint 没有玻璃）。日志里 `watchdog: skipped (closed by user)` 0 次 —— 因为那时用户还没关，`_panelClosedByUser` 是 NO，071 那道闸根本没机会拦到。

### 1.2 修法（选了 (a) 与 (b) 组合）

1. **新谓词 `panelOnScreen`**（只看“在不在屏上”）：`_panel != nil && superview != nil && window != nil && !hidden && alpha ≥ 0.01 && frame ≥ 100×100`。**不再看分类球状态**。
2. **`verifyPanelInHost:` 先判 `panelOnScreen`**：在屏上就直接 `verify: ok` 返回 YES，后面那串细分判只作为“不在屏上的分类原因”日志。
3. **watchdog 加二次确认**：第一轮 `panelOnScreen` 失败不恢复，记 `watchdog: first miss, will re-check in 0.6s`；0.6 秒后再判一次，两次都不在屏上才 `watchdog: panel really gone, recovering`。任一次说在，记 `watchdog: ok (panel on screen)` / `ok on recheck` 并直接返回。
4. **铁律落实**：watchdog 不再对“开着的面板”做任何 re-present；不会在用户没关面板时切 fallback。

---

## §2 三击 dump：结构性不可达 —— 证明与改法

### 2.1 为什么 071 的计数永远到不了 3

- 入口球的打开路径是 UIControl `TouchUpInside → ballTouchUpInside:`；
- 第 1 下抬起就回弹 → `openPanel` → `recheckPanelAfterDelay` 0.3s 后 `hideEntry`（host 分支 `gBHWindow.hidden = YES`，球窗被藏）；
- 第 2、3 下落在**面板/屏幕**上，不会命中球 → `ballTouchUpInside` 不再被调用；
- 于是计数永远停在 1（071 日志里 `ball tap count=1` ×5，`count=2` 0 次）。

071 把计数搬进 `ballTouchUpInside`、dump 前先收面板都没用，因为**第 2、3 下根本没到球上**。这就是“结构性不可达”。

### 2.2 改法（首选方案：延迟开面板做仲裁）

- `ballTouchUpInside:` 不再立刻 `ballDoBounceAndOpen`，改为：
  1. 立刻播**回弹**（`ballPlayBounce:`，手感与原来一致，只是不回弹后马上开面板）；
  2. `_ballTapCount += 1`，记 `ball tap count=N panel=…`；
  3. `count >= 3` → 清计数、`_ballOpenPending = NO`、记 `ball triple tap -> dump`、**直接 `dumpViewHierarchy`（面板一次都不开）**；
  4. 否则若没有排队，就排队 0.35s 后开面板：0.35s 到点时若落在 tap 窗口内还可能有第 2/3 下，则顺延到窗口结束再判定；窗口结束后确认 `count < 3` 才真正 `ballDoBounceAndOpen`。
- 参数：`_ballTapWindow = 1.5`（1.5 秒内累计 3 下都算），`_ballOpenDelay = 0.35`。
- `dumpViewHierarchy` 首行 `_ballOpenPending = NO`（取消任何排队）；若面板已经开着（单下先开、再点两下），会先 `closeAll` + `panelDidCloseAll` 再 dump，保证出文件。
- 单下手感：回弹立即播，**开面板晚 0.35 秒**（任务书明确接受的代价）。

---

## §3 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 打开后 10 秒内无 `watchdog: panel lost, recovering` | ⚠️ 静态已证实 / 真机待测 | `panelOnScreen` 先判 + 0.6s 二次确认；分类球状态不再参与判定 |
| `closed: ok` 之后无 watchdog 行 | ⚠️ 静态已证实 | 071 的 `_panelClosedByUser` + `_panelGen` 保留，与 072 的二次确认叠加 |
| 2. 1.5 秒内连点三下出 `BHViewDump-*.txt` | ⚠️ 静态已证实 / 真机待测 | 第 1 下不会再开面板（延迟 0.35s 仲裁），2、3 下能落到球上；计数可到 2、3 |
| 3.1 面板/按压/收起/展开未破坏 | ⚠️ 静态已证实 | 只改了 verify 谓词、watchdog 确认流程、tap 仲裁；`closeAll`/`closeSubPanel`/`openGroupAtIndex` 未动 |
| 3.2 拖动 1:1、滑行、轨迹单线未破坏 | ✅ 未改动 | 071 的拖动与轨迹代码一行未碰 |
| 3.3 build tag `072-20261207` | ✅ 已写入 | dylib 内可查 |

---

## §4 沙箱构建

沿用 070 配好的沙箱环境（工具链软链 / `ld` 包装 `-platform_version ios 7.0 7.0` / `ldid` no-op shim）。

**编译过程**：一次通过，0 error / 2 warning（LLD 对 Theos 旧参数 `-ios_version_min`、`-multiply_defined` 的提示）。

一处自查修掉的隐患：补丁把 `_panelClosedByUser/_ballTapCount/...` 一组 ivar 重复插进了 `BHPanel` 的 ivar 块（BHPanel 不使用这些），已删除重复、补上 `_ballOpenDelay`，再编。

---

## §5 交付

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 46,096 B | `b9ffd7490b8074f53dbc64a41d516f0072777b0d2d6552d9f37d4ac2e12daca0` |
| `BluedHush.dylib` | 158,192 B | `e73f1c26f5a7b4740b13cab0c1c5f03ae3cf6be58c9d0b9e0dade5b045f9f01b` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`830f50260ae16f6e68f11cb9bf2e5d61d31a56e1`
- 源码 `BHOverlay.m`：约 2310 行，SHA-256 前 12 `34d573026718`
- 三件套归档 TanTa `bluedhush-exchange/builds/`（覆盖 071）。
- arm64 单架构 + ldid-shim 未签名（沙箱口径）。

---

## §6 未闭合项

1. **真机未测**：watchdog 不复活、三击出 dump 都要 Arue 复测。
2. **单下开面板多 0.35 秒延迟**：任务书接受，若 Arue 觉得慢可降到 0.25s。
3. **三击与“点两下”**：点两下会被当单下处理（第 1 下排队、第 2 下计入后顺延到 1.5s 窗口结束才开面板），不影响使用但会稍慢。
4. **去广三页**：仍等 `BHViewDump-*.txt`。
5. 若真机上 watchdog 仍报 `panel really gone`，日志会打出两次确认时间点，可直接定位是宿主移除了面板还是坐标系错乱。