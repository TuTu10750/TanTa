# results/album-city-18.md — 076ALBUMCITY18 中等悬浮卡 + 顶部无底色

- 执行时间：2026-12-16 02:26–02:34（CST）
- 基线：Ai-TuTu main `7949350`；分支 `albumcity18`
- 代码：`albumcity18` → main 合并 `a3f5de3`
- 沙箱：`sg-sgp04.altare.global:25062`

---

## 0. 上轮真机日志已经把根因钉死了

`BHOverlay_7.log`（EXP17 实测）：

```
[02:22:22] [BHVLoc] bar installed build=076ALBUMCITY17 frame=({96},{70},{248},{36})
[02:22:23] [BHVLoc] bar v17 frame=({96},{70},{248},{36}) nearby=1 win=440
[02:22:39] [BHVLoc] v17 card=({10},{8},{420},{934}) map=({130},{682}) style=5
```

| 观察 | 判定 |
|---|---|
| `bar v17 frame=({96},{70},{248},{36})`、`nearby=1` | **EXP17 已生效**（x=96、高 36、两行都在），浮条机制没问题 |
| `style=5` | `UIModalPresentationStyle` 5 = **OverFullScreen** ✅ 正确 |
| `card=({10},{8},{420},{934})` | **问题在这**：卡片 y=8（顶到状态栏）、高 934（几乎满屏），不是"中等悬浮卡" |

**卡片 y=8 / h=934 的算法溯源**：

```objc
CGFloat topInset = 20;                      // 默认值
if (...safeAreaInsets 可用) topInset = self.view.safeAreaInsets.top;
CGFloat cardY = topInset + 8;               // 20 + 8 = 28？
```

但实测 y=8 → 说明 `cardY = topInset + 8` 里 `topInset = 0`：
**`viewDidLoad` 阶段 `self.view.safeAreaInsets` 恒为 0**（视图还没进入 window/布局）。
同理 `cardH = H - cardY - botInset - 14 = 956 - 8 - 0 - 14 = 934`。

→ **根因：在 viewDidLoad 里读 safeAreaInsets，读到的是 0**。

---

## 1. 本轮修法

### 1.1 面板：排版挪到布局阶段 + 收成中等卡

| 项 | 改前 | 改后 |
|---|---|---|
| 排版时机 | `viewDidLoad`（safeArea=0） | `viewDidLayoutSubviews` → `layoutCardForce:`（尺寸变化才重排） |
| topInset 兜底 | 仅 `self.view.safeAreaInsets` | 若 <20，再取 `keyWindow.safeAreaInsets`；仍 <20 用 20 |
| 卡片宽 | `W - 20` | `W - 40`（左右各留 20） |
| 卡片高 | `H - ...`（≈934） | `min(H - top - bot - 60, 620)`，且 ≥460 |
| 卡片 Y | `topInset + 8` | `topInset + 24`，并做越界钳制，**不顶状态栏** |
| 子视图 frame | viewDidLoad 里写死 | 全部由 `layoutCardForce:` 统一重算 |
| 海拔模拟文字 | 与开关重叠（l2 宽 78、switch 起点 `cw-65`） | l2 宽 74、起点 `cw-14-51-6-74`（与开关留 6pt 间隙），**完整显示** |

### 1.2 顶部浮条：无底色 + 收窄

| 项 | 改前 | 改后 |
|---|---|---|
| 背景 | `labelColor 6%`（有灰底） | **完全透明** `clearColor` |
| 可读性保障 | 靠底框 | **双向文字阴影**（shadowOpacity 0.55、radius 1.2）+ 圆点也加阴影 |
| 宽度 | `W - 96 - 96` = 248（压到「深圳」二字） | **178**（并按屏宽钳制，最小 140） |
| 高度 | 36 | 34 |
| 字号 | 10.5 | 10 |

内容不变：两行 —— 第一行「虚拟定位开」/「虚拟定位关」，第二行完整地址。

---

## 2. 校验

```
deb    667,506 B  sha256 7f49a59281eab1c3dbaf45c2484b236d2e147ea37509bcf5674952f9bec89c61
dylib  536,784 B  sha256 a58312302beb7d304b4276584e4e3893890df41c8825a007099ae6e3663ed166
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：arm64 单架构
```

新增日志行 `v18 card=(...)` 在 dylib 内 1 处。

---

## 3. 真机判据（这次日志会直接告诉你卡片尺寸）

```
[BHVLoc] v18 card=({20},{83},{400},{620}) map=({...},{...}) top=59 bot=34 style=5
```

- `card` 的 y 应 ≈ **83**（= topInset 59 + 24），高度应 **≤620**
- 若 y 仍是 8、高仍是 934 → 说明 `viewDidLayoutSubviews` 没跑或 safeArea 仍为 0
- `top=59 bot=34` 说明安全区读到了

浮条：`bar v17 frame=(...)` 现在应是 `w=178`、`h=34`，且**界面上无灰底**。

---

## 4. 沙箱清理

| 时点 | `df -h /` |
|---|---|
| 开工（02:26） | `876G 769G 82G 91%` |
| 收尾（02:34） | `876G 769G 81G 91%` |

`df` 是宿主整机盘。`/root` 可清候选未删：`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M。

---

## 5. 交付

TanTa `builds/`：deb `bffe5297…` / dylib `74636673…` / plist `5a7ce141…`
代码 main `a3f5de3`

---

## 6. 仍未闭合

1. 卡片没有「点遮罩关闭」（截图无此交互，未加）。
2. 「自动刷新」仍只发通知 + 日志。
3. 列表页仍是全屏 modal（截图即全屏）。

---

## 7. 铁律自查

- [x] 用上一轮真机日志定位根因（`card y=8 h=934` → safeArea 在 viewDidLoad 为 0），没有猜
- [x] 面板收成中等卡，Y 不顶状态栏，四周留边
- [x] 海拔模拟文字不再与开关重叠（间距 6pt）
- [x] 顶部文字无底色（改用文字阴影保证可读），宽度 248→178
- [x] 已通功能一行没动
- [x] 结果立即推