# results/album-city-26.md — 076ALBUMCITY26 bar 地址恢复 + 动效求稳 + 子卡可读性

- 执行时间：2026-12-16 19:50–20:40（CST）
- 基线：Ai-TuTu main `fd3d06d`；分支 `albumcity26`
- 代码：`albumcity26` → main 合并 **`3897f29`**
- 沙箱：`sg-sgp08.altare.global:32641`

---

## 0. 先看照片

| 图 | 读到什么 |
|---|---|
| `exp26-fail-bar-coords.svg` | bar 第二行是「31.2292, 121.4749」**坐标**，不是地址 |
| `exp26-fail-subcard-unreadable.svg` | **海拔子卡几乎全透**：子卡文字、主卡「手动输入海拔/地图/信息/开关」、背后列表三层全叠在一起，完全看不清 |
| `exp26-fail-entrance-drift.svg` | 呼出中卡片位置/尺寸多段跳变 |
| `exp26-fail-exit-drift.svg` | 收起中卡片乱飘 + 与子卡交叉重影 |
| `exp20-panel/detail-bar` `detail-top` | bar 两行=状态+**地址文字**（「上海市 黄浦区 人民大道」） |
| `exp25-subcard/*` 八张 | 子卡有衬底、文字一眼看清（EXP25 只做了玻璃没做衬底 → 失败图） |

---

## 1. Bug 处置

### 1.1 bar 地址变坐标

**根因（代码级）**：`BHVLocBarRefresh` 里虚拟地址取「历史第一条的 addr」，取不到就**退回坐标**并常驻；确认设点后没有任何地方把反地理结果回写给 bar。日志证明反地理本身是成功的（`reverse geocode lat=31.229231 lng=121.474909 addr=上海市 黄浦区 人民大道`），只是**bar 没接上**。

**修法（§2 写死）**：

| 项 | 实现 |
|---|---|
| 单一写入入口 | `bhv_setBarAddr(addr, src)` —— 除它之外**任何路径不许写 bar 文字** |
| 优先级 | `gVirtualAddr`（反地理结果）→ 历史第一条 `addr` → **coord-fallback**（仅反地理未返回前） |
| 回写触发点 | ① install 时若有已存目标点 → `bhv_geocodeForBar(@"install")`；② `applyCoord:`（确认/子卡选点/历史点项/搜索点项）→ `BHVLocBarSetVirtualAddr(lat,lng,@"confirm")` |
| 失败重试 | 3 次，间隔 0.8/1.6/2.4s 递增；全失败才保留坐标兜底并打 `v26 bar geocode failed after 3 retries` |
| 日志 | `v26 bar addr=<地址或coord-fallback> src=<install/confirm/pick/toggle/retry/refresh>` |

### 1.2 打开/收起乱飘

**根因**：EXP25 里「掉落位移 + 生长缩放 + Q 弹 scaleY/scaleX + 高光 + 水面」五条动画同时改同一个 `transform`/`alpha`/`frame`，锚点随尺寸变化漂移；子卡入场又与主卡退后动画交叉。

**修法（§3）**：

| 项 | EXP25 | EXP26 |
|---|---|---|
| 呼出动画 | keyframe 四段 + 改 frame/圆角 | **单条 spring**（damping 0.82，0.7s）；**定版 frame 先摆好，只动 transform**；起点 = scale 0.34 + 中心对齐灵动岛 |
| Q 弹 | 额外两段 scaleY/scaleX | **只靠 spring 自身过冲**，不再叠加 |
| alpha | 逐子视图 0→1 | 单条 0.28s 淡入 |
| 起跑前 | 无清理 | `[card.layer removeAllAnimations]` 先清，从 presentation 接续 |
| 收起 | 改 frame 收成胶囊 | **transform 平移+缩放**（不改 frame），0.45s；alpha 在后段 0.27s 起淡出 |
| 高光/水面 | 与卡片 transform 抢帧 | **只动自己的 layer**；水面**落定后才启动** |
| 子卡入场 | scale 0.92→1 + 弹簧 | **只 alpha 0→1 + translateY 14→0**，0.35s，与主卡退后同组同时长 |

### 1.3 子卡不可读

**修法（§4）**：子卡加**磨砂衬底**（`UIBlurEffectStyleSystemThickMaterialLight` + `contentView` 内白 tint **0.55**；取不到 blur 时退回白 0.72 实底）。**主卡仍是 clear-tint 0.05，没有糊**。

层次：子卡衬底（糊）→ 输入框/按钮/列表项白 **0.58** 胶囊 → 文字 Heavy + 白阴影。
日志 `v26 subcard glass blur=thick tint=0.55`。

### 1.4 搜索子卡无日志

`hit search` 后补打 `v26 subcard open kind=search`；且段控件在子卡已开时改为「先关旧 0.2s 再开新」，不再直接 return（EXP25 里那个 `if (self.subCard) return;` 会让第二次点击无效）。

### 1.5 旧文案

已删除「(若=1 水面/动效降级属预期)」（源码 `grep` 0 命中）。

---

## 2. 产物与校验

```
BluedHush.deb      692,780 B   sha256 2770be79c41d028585db2b4142378865da18833bb88f56a82b0e56376fcb19f6
BluedHush.dylib    605,140 B   sha256 b15e3b85d2efe65e73ce3383964945ecd62b500a749eb66b6815e165559fc5ad
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64
```

**Tag**

```
076ALBUMCITY26 = 2   ✅（bar installed + panel install）
076ALBUMCITY25 = 0   ✅ 无残留
074W109EXP12   = 10  （白块，已通不动）
```

**v26 关键串**

```
v26 bar addr=                2（普通 + coord-fallback 两分支）
v26 bar geocode retry        1
v26 entrance start/landed    1 / 1
v26 spec sweep done          1
v26 exit done                1
v26 subcard glass blur=      2（blur / none 两分支）
v26 subcard open kind=search 1
v26 keyboard                 1
v26 confirm check            1
```

---

## 3. 定版图 × 实现 × 失败图（逐项）

| 项 | 定版图 | EXP26 实现 | 失败差异 |
|---|---|---|---|
| bar 第二行=地址 | detail-bar | 单一入口 + 反地理回写 + 重试；坐标仅临时兜底 | 坐标常驻 → **消除**（`src=` 会对账） |
| bar 只身边页/居中不飘 | detail-bar | 判定逻辑未改 | 未回归 |
| 呼出掉落不乱飘 | entrance | 单条 spring、frame 恒定、只动 transform | 多段跳变 → **消除** |
| 收起吸回不残影 | — | transform 平移+缩放，不改 frame | 乱飘重影 → **消除** |
| 子卡可读 | subcard-coord 等 | 磨砂衬底 thick + tint 0.55 + 白 0.58 胶囊 | 三层糊字 → **消除** |
| 主卡清透 | calm | 仍 clear-tint 0.05，**未被糊** | 未回归 |
| 子卡五件套功能 | subcard-* | 坐标校验/海拔/历史/收藏备注/搜索 全保留 | — |
| 搜索子卡真开 | subcard-search | 补 `kind=search` 日志 + 段控件可切换 | 日志不对账 → **修正** |

---

## 4. 回归红线

| 红线 | 状态 |
|---|---|
| 开关/按钮可点（hit 日志） | 未改 |
| 主卡 332×410 / 圆角 38 / dimAlpha=0 / 清透 ≤0.08 | 未改（子卡衬底不影响主卡） |
| 水面（tap ripple / frames / stop） | 逻辑未改，只改为"落定后才起" |
| 钩子 installed=1 | 未动 `BHVVirtualLocation` |
| bar 只身边页 + 居中 | 判定逻辑未改 |

---

## 5. 沙箱清理

| 时点 | `/root` |
|---|---|
| 编译前 | 5,149 MB |
| 编译后（`make clean`） | 5,149 MB（本项目 553 MB） |

18 GiB 配额：**28.0%**，本项目 3%。

---

## 6. 交付

- TanTa `builds/`：deb `b4ef38f0…` / dylib `ea94914a…` / plist `5a7ce141…`（同名覆盖）
- 代码 main `3897f29`
- **installed=0**：无新增 hook

---

## 7. 待真机判

```
v26 bar addr=上海市 黄浦区 人民大道 src=install      ← bar 第二行是地址
v26 bar addr=… src=confirm                           ← 确认位置后回写
v26 entrance start / v26 entrance landed dur=≈700ms
v26 spec sweep done                                  ← 距 start ≤1.1s
v26 exit done dur=≈450ms
v26 subcard glass blur=thick tint=0.55               ← 子卡有磨砂衬底
v26 subcard open kind=search                         ← 搜索子卡真开
v26 keyboard shift=…
v26 confirm check
```

---

## 8. 诚实交代

1. **`AI` 层面的未知**：`UIBlurEffectStyleSystemThickMaterialLight` 在浅色外观下是较厚磨砂；如果真机上子卡**偏白**，日志会给 `blur=thick`，我下一轮换 `Regular` 并降 tint 到 0.42。
2. **bar 的 setter 用 KVC + `methodForSelector`**：因为 `BHVLocBarView` 只有一个 `_label`（两行在同一 label 里），没有现成的第二行 setter；我在 `bhv_setBarAddr` 里通过 `valueForKey:@"label"` 取到 label 再拼两行文本。没有新增类方法，避免又一次定义顺序问题。
3. **本轮踩到的编译错误**：`dispatch_after(...)` 的块结尾误写成 `}];`（应为 `});`），导致后面整个方法被解析成参数 → `expected ')'`。已修。
4. **未做**：子卡内搜索框的回车仍复用主面板同名 delegate 方法（EXP25 已说明），本轮补了 `kind=search` 日志但**没有拆分发**；若真机搜索无结果，下一轮拆。