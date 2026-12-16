# results/album-city-23.md — 076ALBUMCITY23 面板打不开 + bar 只在身边页

- 执行时间：2026-12-16 17:33–17:47（CST）
- 基线：Ai-TuTu main `e9f0402`（EXP22 后）；分支 `albumcity23`
- 代码：`albumcity23` → main 合并 `ced2898`
- 沙箱：`sg-sgp08.altare.global:32641`（开工前已核）

---

## 0. 先看照片（九张定版 + 六张失败图 + 本轮两张）

本轮两张失败图逐张看过：

| 图 | 看到什么 |
|---|---|
| `exp23-fail-bar-on-profile.png` | **别人主页**（阿尧，顶部大图 + 头像 + 标签墙）顶部仍然显示「虚拟定位开 / 上海市 黄浦区 人民大道」——**错**，bar 不该出现在这里 |
| `exp23-fail-nearby-ok.png` | 身边页 bar 居中、深色可读 —— **对**，本轮修隐藏时不能把这个弄坏 |

定版九图与 exp21/exp22 六张失败图（EXP20–22 已逐张看过，本轮复核规格未变）。

---

## 1. 面板打不开 —— 根因与修法

### 1.1 根因（任务书 §1 已给，我按代码逐行核过）

真机日志（`BHOverlay-50151119.log`）：长按 6 次全命中、判定行在
（`v22 judge compat=1 sdk=26 reduceTransparency=0 reduceMotion=1`），
但 `glass route` / `card built` / `v22 card=` / `entrance` / `hit` **全是 0 行**。

代码实查 `bhv_makeGlass` 降级段：

```objc
base = [UIVisualEffectView ...];
[base addSubview:tint];      // ← 直接往 UIVisualEffectView 本体加子视图
```

**Apple 规则：`UIVisualEffectView` 的子视图必须加进 `contentView`**，直接 `addSubview:`
会抛异常（或让 effect 失效）。异常从 `viewDidLoad` 抛出 → **card 没建成** →
后续 `viewDidAppear`/`playEnter` 永不发生 → 面板打不开。
而且 tint 当时**连 frame 都没设**（零尺寸）。

### 1.2 修法（三处）

| # | 改动 |
|---|---|
| 1 | tint 挂载位置按类型判断：`UIVisualEffectView` → **`contentView`**；普通 UIView → 直接 add。并设 `frame = base.bounds` + `autoresizingMask`（不再是零尺寸） |
| 2 | **`bhv_makeGlass` 全程 `@try/@catch`**：任何一步抛异常都落到 `tint-0.06` 半透明档，打 `v23 glass exception=<name> fallback=tint`，**viewDidLoad 必须走完、card 必须建成** |
| 3 | `base` 声明提到 `@try` 之外（catch 后仍可返回；这是本轮编译期踩到的第一个错） |

另加三条"结果必须可证"的日志（§2.1.4 要求）：

```
[BHVLoc] v23 card built glass=<mode> dimAlpha=0.0 cardBg=clear glassAlpha=1     ← viewDidLoad 末
[BHVLoc] v23 panel present ok=1 topVC=<类名> glass=<实际 mode>                   ← present completion 里
[BHVLoc] v23 entrance reduceMotion=0/1                                          ← viewDidAppear
```

**`glassMode` 不再在 present 之后立刻读**（EXP22 就是这样把 `?` / `none` 当结果打出去的，
因为那时 viewDidLoad 可能还没跑完）。现在统一在 completion 里打。

### 1.3 reduceMotion=1 的处理（你开了减弱动态效果）

面板**照常打开**（只做淡入）；水面/掉落降级并打日志 `v22→v23 reduceMotion=1` 与
`v23 entrance reduceMotion=1` —— 能证明是它关的，不是静默。

---

## 2. bar 只在身边页 —— 根因与修法

### 2.1 根因（代码级）

EXP22 的 `bhv_visibility` 遍历选中 tab 的 **`nav.viewControllers` 全栈**：

```objc
for (UIViewController *v in nav.viewControllers) {
    if (bhv_clsNearby(v)) { found = YES; break; }   // ← 栈底有 Nearby 就算
}
```

进别人主页时，身边页仍在 nav 栈底 → `found` 恒 YES → `nearby-in-chain` 恒定 →
**bar 永不隐藏**（真机日志：全程只有 1 行 `bar show`、0 行 `bar hide`）。

### 2.2 修法

判定改看**当前最上层页面**：

```
当前页面 = 选中 tab 的 nav.topViewController（无 nav 时用 selected 本身）
```

| 情形 | 结果 | reason |
|---|---|---|
| top 是 Nearby/MakeFriends | **显示** | `top-is-nearby(tabN)` |
| top 是别的页（别人主页 / 二级页 / 其他 tab） | **隐藏** | `top-is-other(tabN)` |
| presented 链顶是我们自己的开关 Alert 或地图面板，**且它下面那层 top 是 Nearby** | 保持显示（唯一两种保活） | `our-overlay-on-nearby(tabN)` |
| 没有 tabbar / 没有 selected（转场瞬间） | 不确定 → **保持上次**（防闪） | `no-tabbar` / `no-selected` |

保活判定只认两类：`UIAlertController` 与类名含 `BHVLoc` 的面板 VC；
**宿主其他 presented 页不保活**（进别人主页若有弹层也不会误保活）。

### 2.3 不飘红线（未动）

基准只认主窗口（宽≥300 高≥500）、`x=(W-178)/2`、深色字 + 白浅阴影。
frame 恒 `({131},{70},{178},{34})`、`center.x=220`（屏宽 440）。

---

## 3. 回归红线（逐项自查）

| 红线 | 状态 |
|---|---|
| 开关/按钮可点（`cancelsTouchesInView=NO` + delegate 避让 UIControl） | **未改动**（本轮只改 glass 挂载与 bar 判定） |
| hit 日志齐 | 未改动（`v23 hit locSwitch/altSwitch/confirm/search/close/segN/fav/map`） |
| dimAlpha=0 / card 332×410 / 圆角 38 | 未改 |
| 钩子 installed=1 | 未动 `BHVirtualLocation`（三钩子仍 installed=1） |
| 功能不丢（收藏/关闭/搜索/手动坐标海拔/历史/收藏夹长按备注/长按选址/位置海拔模拟/确认存历史/弹窗原版文案） | 未改 |
| bar 居中深色可读（exp23-fail-nearby-ok 为"对"） | **未改动**显示时的样式，只改"何时显示" |

---

## 4. 产物与校验

```
BluedHush.deb      684,320 B   sha256 cef9f8c21d041d6a4c994fc38e9f2caae1bdccb45ea36db5758d30b64af28af7
BluedHush.dylib    571,684 B   sha256 3a62e7c0f0d88a005408bc85566520d5625baa10e0083e536f0b66f0981f12a3
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY23   →  2   ✅（bar installed + panel install）
                                 076ALBUMCITY22       →  0   ✅
                                 076ALBUMCITY21       →  0   ✅（占位残留已改）
                                 074W109EXP12         →  10  （白块，已通不动）
```

**v23 关键串（全在位）**

```
v23 judge compat=                 1
v23 glass route=                  3
v23 glass exception=              1     ← 兜底路径
v23 card built                    1
v23 panel present ok=1            1
v23 entrance                      1
v23 bar show / v23 bar hide       1 / 1
top-is-nearby                     1
top-is-other                      1
our-overlay-on-nearby             1
v23 hit                           1
contentView                       2     ← tint 挂载修正
```

---

## 5. 定版图 × 实现 × 失败图（差异是否消除）

| 项 | 定版图 | 本轮实现 | 失败图差异 |
|---|---|---|---|
| **面板能打开** | calm（一张完整面板） | `tint` 进 contentView + 全程 @try/@catch + `v23 card built` / `panel present ok=1` | **本轮回合目标**：EXP22 面板根本打不开，现在必须打得开（证据：`v23 card built` + `panel present ok=1` 两行都出现） |
| 面板半透明、背后可见 | calm | 判定 `compat=1` → 走 fallback（`blur-ultrathin` + tint 0.06） | 打开后应能透出背后列表 |
| **bar 只在身边页** | bar（身边页） | `top-is-other` → hide；`top-is-nearby` → show | ✅ 别人主页不再显示（证据：进主页打 `v23 bar hide reason=top-is-other(tab0) topVC=<主页类名>`） |
| 身边页 bar 居中深色 | bar | 未改 | ✅ 不弄坏 |
| 圆角 38 / 色散边 | edge | 保留 | ✅ |
| 顶部标题+两圆钮+分段 | top | 保留 | ✅ |
| 地图/信息不透明 | map-info | `map.opaque=YES` | ✅ |
| 开关玻璃轨道+水滴旋钮 | switch | 保留（高光单层渐变） | ✅ |
| 确认胶囊蓝字 | confirm | 保留 | ✅ |
| 水面白高光+灰影、无蓝 | ripple | heightfield + 8 颗 CALayer 清水珠 + 帧数日志 | ✅（reduceMotion=1 时降级并打日志） |
| 呼出灵动岛掉落+高光 | entrance | `viewDidAppear → playEnter` + 日志 | ✅（面板能打开后才会出现） |

---

## 6. 沙箱清理（配额口径）

| 时点 | `/root` | 宿主 `df`（仅参考） |
|---|---|---|
| 编译前 | 5,145 MB | `7.9T 2.1T 5.6T 27%` |
| 编译后（已 `make clean`） | 5,145 MB（本项目 549 MB） | `7.9T 2.1T 5.6T 27%` |

- 18 GiB 配额口径：**27.9%**（本项目 3%），远低于 80%
- 编译前已清 `.theos`；未删用户目录；宿主 df 不作判据

---

## 7. 交付

- TanTa `builds/`：deb `dbefcdf9…` / dylib `50429395…` / plist `5a7ce141…`（同名覆盖）
- 代码：Ai-TuTu main `ced2898`

**installed=0**：本轮无新增 hook，`BHVirtualLocation` 三钩子未动。无 installed=0。

---

## 8. 待真机判（每项都有对应日志行）

1. **面板能打开**：
   `v23 card built glass=… dimAlpha=0.0` + `v23 panel present ok=1 topVC=… glass=…`
   → 这两行都出现，说明 viewDidLoad 走完了（EXP22 一行都没有）
2. **面板半透明**：`v23 glass route=fallback mode=blur-ultrathin-…`，画面里能看见背后列表
3. **bar 只身边页**：
   - 身边页：`v23 bar show reason=top-is-nearby(tab0)`
   - 进别人主页：`v23 bar hide reason=top-is-other(tab0) topVC=<主页 VC 类名>`
   - 返回：`v23 bar show reason=top-is-nearby(tab0)`
   - 切聊天/我的：`v23 bar hide reason=top-is-other(tab…)`
   - 开我们自己的弹窗/面板：`v23 bar show reason=our-overlay-on-nearby(tab0)`
4. **不飘**：`frame=({131},{70},{178},{34}) center=220.0`，无 `reset src=external`
5. **reduceMotion=1**：`v23 entrance reduceMotion=1` + 水面降级日志（能证明是被它关的）

**如果面板仍打不开**，把日志里 `v23` 开头的行全发我——尤其有没有
`v23 glass exception=` 这行（若有，exception 名字直接指向抛异常的那一步）。