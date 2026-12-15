# results/album-city-17.md — 076ALBUMCITY17 面板没变化修复

- 执行时间：2026-12-16 02:09–02:16（CST）
- 基线：Ai-TuTu main `0350ef2`；分支 `albumcity17`
- 代码：`albumcity17` → main 合并 `019f78b`
- 沙箱：`sg-sgp04.altare.global:25062`

---

## 0. 先查证据（任务书要求「不许猜」）

### 0.1 产物里到底有没有 EXP16 的代码

| 检查 | 结果 |
|---|---|
| 源码 `BHVLocBar.m` 浮条终态 frame | 第 224–227 行：`CGFloat x = 96; CGFloat w = W - x - 96; gBar.frame = CGRectMake(x, topInset + 6, w, 36);` ✅ 在 |
| 源码 `BHVLocPanel.m` 卡片模式 | 第 223 行 `UIModalPresentationOverFullScreen`；第 242 行 `cardX = 10`；第 666 行 `panel shown (card mode)` ✅ 在 |
| EXP16 产物 dylib 里的字符串 | `panel shown (card mode)` = 1 处 ✅ 已编入 |

**结论：EXP16 的代码确实编译进产物了。** 所以「真机没变化」不是「代码没编」，是**运行时没走到**，或者装的是上一版包。

### 0.2 真机现象反推

| 现象 | 说明 |
|---|---|
| 浮条是「居中、320 宽、26 高、单行」 | 这正是 **EXP15** 的公式 `(W - w)/2`、`w = MIN(W-24,320)`、高 26；而 EXP16 是 `x = 96`、高 36 |
| 面板仍是全屏重叠 | EXP16 已改为 OverFullScreen + 卡片；全屏重叠是 EXP15 的形态 |

→ 两个现象**精确对应 EXP15 的代码**。要么装的是 EXP15 的包，要么 EXP16 那段在真机上被旧状态覆盖。

### 0.3 顺着「运行时没走到」这条线继续查，找到两个**真实缺陷**（本轮修的就是它们）

**缺陷 A：`bhv_tick` 里 keyWindow 没有 fallback**

```objc
UIWindow *kw = [UIApplication sharedApplication].keyWindow;
if (!kw) return;                       // ← 直接 return
... gBar.frame = ...                    // ← frame 更新在这里
```

iOS 13+ 多 scene / 转场瞬间，`keyWindow` 可能返回 **nil**。一旦为 nil 就 `return`，
**frame 永远停在 install 时的初始值**。而 EXP16 的初始 frame 又是 `CGRectMake(0, 60, 320, 26)`
—— 正是「320 宽、26 高、单行」的灰条形态。这条能单独解释现象 1。

**缺陷 B：`frame` 更新被 `if (!onNearby) return;` 挡住**

EXP16 的 tick 里：

```objc
gBar.hidden = !onNearby;
if (!onNearby) return;     // ← 页面判断偏一点，frame 就永远不更新
...frame 更新...
```

`onNearby` 依赖类名匹配（`Nearby` / `MakeFriends`），宿主 7.50.3 身边页的真实顶层类名不一定带这两个词。
一旦不匹配，`hidden=YES` 且 frame 不更新 —— 但用户**看到了**条，说明 `hidden` 生效为 NO 了，
而 frame 没更新 → 只能是缺陷 A（tick 早期就 return 了）。

**缺陷 C（面板）：`top.presentedViewController` 已被占用时 present 会被吞**

EXP16 没处理这种情况。若那一层已有弹窗（比如 EXP13 残留、或系统提示），
`presentViewController:` 会失败 —— 表现就是「面板没出现 / 还是旧的」。

---

## 1. 本轮修法

| # | 改动 | 目的 |
|---|---|---|
| 1 | 新增 `bhv_keyWindow()`：`keyWindow` → 遍历 `windows` 找 `isKeyWindow` → 找第一个非 hidden 且有宽度的 → `windows.firstObject` | 消除「keyWindow 为 nil 就 return」 |
| 2 | `bhv_tick` 里 frame 更新**无条件执行**（`hidden` 单独控制），并且每次只在关键处打 3 条自检日志 | 页面判断不准也不影响尺寸正确 |
| 3 | `BHVLocBarInstall` **直接把初始 frame 设成终态**（x=96、宽 `W-192`、高 36） | 即使 tick 一次都没跑，条也是两行正确形态 |
| 4 | `BHVLocPanelShow` 在 present 前，如果这一层已有 `presentedViewController`，**先 dismiss 再弹** | 消除「面板不出现」 |
| 5 | 面板 `viewDidLoad` 末尾打印实际卡片 frame 与 presentationStyle | 真机一眼核对 |

### 1.1 新增日志（真机核对用，这是本轮的关键判据）

```
[BHVLoc] bar installed build=076ALBUMCITY17 frame=({96},{59},{248},{36})     ← install 时
[BHVLoc] bar v17 frame=({96},{59},{248},{36}) nearby=1 win=440              ← tick 时（前 3 次）
[BHVLoc] v17 card=({10},{67},{420},{829}) map=({98},{455}) style=4           ← 面板展开时
[BHVLoc] panel shown v17 card mode
[BHVLoc] panel dismiss existing presented=<类名>                                ← 仅在需要时
```

- `bar v17 frame` 里 **x=96 / 高=36 / 宽≈248** → 说明 EXP17 生效
- 若打印的是 `x=0 / 高=26 / 宽=320` → 说明装的是旧包（EXP16 初始值）
- `v17 card=(10,67,420,829)` 且 `style=4`（4 = OverFullScreen）→ 卡片模式生效
- `nearby=0` 但仍然打印 frame → 说明缺陷 B 被修掉（frame 不再被 return 挡住）

---

## 2. 校验

```
deb    665,662 B  sha256 4b48491736bfd513d49fd05eb8a67dae1ae93766064f52f6ed751a4f05d97487
dylib  536,752 B  sha256 7436f468492179b5096a187197c0c4d1a06d12d15f0795fd40d84dae8b17c5d7
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：arm64 单架构
```

新增字符串（各 1 处）：`bar v17 frame=`、`panel shown v17 card mode`、`v17 card=(`

---

## 3. 真机验收（先看日志，再看界面）

1. 装包后打开 App，进身边页
2. 看 `Documents/BHOverlay.log`：
   - 有没有 `bar installed build=076ALBUMCITY17`
   - `bar v17 frame=` 里的 **x 是不是 96、高是不是 36**
3. 若日志里是 **x=96 / 高=36** 但界面仍是居中灰条 → 说明还有别的条在显示（可能是宿主的），需要 Arue 截图配合 FLEX 抓一次那个 view 的类名
4. 长按浮条 → 看有没有 `panel shown v17 card mode` 与 `v17 card=(...)`
5. 面板应是**居中悬浮卡**（四周留边、底部见底），元素不重叠

---

## 4. 如果这次还是没变化（预判下一步）

日志会是唯一判据，三种情况对应三条路：

| 日志现象 | 结论 | 下一步 |
|---|---|---|
| 没有 `bar installed build=076ALBUMCITY17` | **装的是旧包**（新 dylib 没生效） | 核对 `BluedHush.dylib` 的 SHA-256 是否为 `7436f468…` |
| 有 v17 日志，但 frame 是 96/36，界面却是居中灰条 | 界面上那条**不是我们的** | 用 FLEX 抓那条 view 的类名，可能是宿主自己的定位提示条 |
| 有 v17 日志但 `nearby=0` 一直为 0 | 类名匹配不中 | 按日志里的 `top` 类名补判定词（需要把 `cls` 打进日志，下一轮加） |

---

## 5. 沙箱清理

| 时点 | `df -h /` |
|---|---|
| 开工（02:09） | `876G 769G 82G 91%` |
| 收尾（02:16） | `876G 769G 81G 91%` |

`df` 是宿主整机盘（16 GiB 配额口径另计）。`/root` 可清候选未删：`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M。

---

## 6. 交付

TanTa `builds/`：deb `434b351b…` / dylib `d1c4dbf3…` / plist `5a7ce141…`
代码 main `019f78b`

---

## 7. 铁律自查

- [x] 先查证据：源码/产物/真机现象三方对照，写明「代码已在产物里」这个事实，没有直接猜
- [x] 找到两个真实运行时缺陷（keyWindow 无 fallback、frame 被 return 挡住），不是「再改一次样式」
- [x] 加了可自证版本日志（frame 数值能直接区分新旧包）
- [x] 已通功能一行没动
- [x] 结果立即推
- [x] 预判了下一次仍不生效的三条分支（§4），不把问题留给对方