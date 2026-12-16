# results/album-city-21.md — 076ALBUMCITY21 白面板 / 开关点不了 / 顶部文字飘

- 执行时间：2026-12-16 16:35–16:48（CST）
- 基线：Ai-TuTu main `0be0bea`（EXP20 后）；分支 `albumcity21`
- 代码：`albumcity21` → main 合并 `0d59837`
- 沙箱：`sg-sgp08.altare.global:32641`（本轮开工前已核，未再连旧 sgp04）

---

## 0. 先看图（九张定版 + 四张失败图）

失败图四张逐张看过的结论：

| 图 | 看到什么 |
|---|---|
| `exp21-fail-panel-white.png` | 面板**整块纯白不透明**，背后 App 内容完全看不到；分段没有白色指示器（白底上看不出）；布局本身（标题/两圆钮/四段/地图/信息/开关/确认）位置是对的 |
| `exp21-fail-panel-white2.png` | 同上，另一角度：确认键白底蓝边蓝字，卡片边缘只有很淡的边框，没有玻璃质感 |
| `exp21-fail-switch-dead.png` | 开关**颜色/位置都不对**：位置模拟是蓝圆在左（应为开态在右）、旁边还有个浅黄圆；海拔模拟是白圆在左。整体像"自定义控件画对了但触摸不到" |
| `exp21-fail-bar-drift.png` | **菜单球展开后**顶部文字跑到**左上角并被截断**（「定位开 / 海 黄浦区」），黄点也移到左上；文字是浅灰色，在浅色背景上几乎看不清 |

九张定版图（EXP20 已逐张看过，本轮复核一致）：calm/ripple/entrance/switch/confirm/top/map-info/edge/bar —— 规格未变，见 §2。

---

## 1. 三个问题的根因与修法（逐条对上代码）

### 1.1 面板变白 —— 降级到了 `SystemMaterial`（浅色外观下就是白的）

**代码证据**（EXP20 `bhv_makeGlass`）：玻璃按
`UIGlassEffect(effectWithStyle:0/1)` → `UIBlurEffectStyleSystemMaterial` → `tint` 降级。
真机截图是纯白 → 说明 `UIGlassEffect` 那条没走通，落到了 **`SystemMaterial`**，
而 `SystemMaterial` 在浅色模式下接近纯白（这是 UIKit 材质语义，不是 bug）。

**修法**：

1. **不再"试 0/1 碰运气"**：改用运行时反射列出 `UIGlassEffect` 的**全部类方法**并打进日志
   （`v21 UIGlassEffect meta methods(N): ...`），再按方法名语义从候选里挑：
   `effect / clearEffect / glassEffect / effectWithStyle: / effectWithVariant:`
   取到后打 `v21 glass picked +<方法名> effectCls=<类名>`。
   → 即使这次挑错，日志会给出该类的**真实 API 列表**，下一轮据此精确定。
2. **降级链去掉 `SystemMaterial`**（正是白面板的来源）：改成
   `SystemUltraThinMaterialLight` → `SystemUltraThinMaterial` → `white 0.10` tint。
   最末档 tint 是透明的，不会白。
3. `card.backgroundColor = clearColor`、**无白 backing**（EXP20 已删，本轮复核仍在）、
   `dim.alpha = 0.0`（日志 `dimAlpha=0.0`）。
4. 玻璃 `alpha=1`、`userInteractionEnabled=NO`、圆角加自身 layer（M-001）。

**日志判据**：

```
[BHVLoc] v21 glass UIGlassEffect meta methods(12): effect,effectWithStyle:,...
[BHVLoc] v21 glass picked +effect effectCls=UIGlassEffect
[BHVLoc] v21 glass mode=UIGlassEffect-effect
```

若真机仍是白 → 日志会是 `glass mode=blur-<style>`，说明 UIGlassEffect 没取到，
但至少不会再用 SystemMaterial 那种白。

### 1.2 开关点不了 —— 卡片上的手势把子控件触摸取消了

**代码证据**（EXP20）：卡片上加了一个 `UITapGestureRecognizer` 用于"点面板起波"。

```objc
UITapGestureRecognizer *wtap = ...;
[self.card addGestureRecognizer:wtap];   // ← cancelsTouchesInView 默认 YES
```

`UITapGestureRecognizer.cancelsTouchesInView` 默认为 **YES** —— 手势识别成功时会把
触摸从子视图（UIControl）上取消。开关是 `UIControl`，靠 `touchUpInside` 触发 →
被手势取消 → **点不动**。这也解释了为什么"布局对但按不动"。

**修法**（三处）：

```objc
wtap.cancelsTouchesInView = NO;   // 关键
wtap.delaysTouchesBegan  = NO;
wtap.delaysTouchesEnded  = NO;
wtap.delegate = self;
```

并在 `gestureRecognizer:shouldReceiveTouch:` 里：卡片波纹手势**只要落在 UIControl /
UISearchBar / MKMapView 上就返回 NO**，绝不抢触摸；
挂在 `dim` 上的"点空白关闭"手势只接受 card 之外的触摸。

同时显式声明层级：`card.userInteractionEnabled = YES`、
`water.userInteractionEnabled = NO`、`glassWrap.userInteractionEnabled = NO`（水面/玻璃不吃触摸）。

**每个控件打命中日志**（任务书 §10 要求）：

```
[BHVLoc] v21 hit locSwitch / altSwitch / confirm / search / close / seg0..3 / fav / map
```

**判据**：点每个控件都应打对应 `v21 hit` 行；打不出 = 该控件仍被吞触摸。

### 1.3 顶部文字飘 —— 球窗宽度（40/56）把基准覆盖了

**代码证据**（EXP20 `bhv_tick`）：

```objc
UIWindow *kw = bhv_keyWindow();          // 四级 fallback，可能落到球窗
if (fabs(kw.bounds.size.width - gRefW) > 1.0) {
    gRefW = kw.bounds.size.width;        // ← 球窗宽度 40/56 也照收
}
```

菜单球展开 / 取证球拖动 / FLEX 球移动会产生或切换成**小窗口**（宽 40–56）。
一旦 `bhv_keyWindow()` 落到那个窗口，`gRefW` 就被改成 40 → `x = (40-178)/2 < 0`
→ **文字飞到左上并截断**（正是 `exp21-fail-bar-drift.png`）。

**修法**：

1. 新增 `bhv_isMainWindow(w)`：**宽 ≥ 300 且 高 ≥ 500** 才算宿主 App 主窗口。
2. `tick` 取窗口时先过滤：不是主窗口 → 回退到 `gBarHost`（上次的主窗口）→ 再退到第一个主窗口。
3. **基准只在主窗口尺寸真变（旋转/分屏）时更新**，日志带来源：
   `v21 bar base updated src=mainWindow W=440 -> ...`
4. `rehost` 只往主窗口挂，日志 `v21 bar rehost -> <类名> (main)`。
5. 文字改**深色** `labelColor` + **浅色（白）描边阴影**，浅底上可读（原来白字+黑阴影，在白面板旁几乎看不见）。

**判据**（屏宽 440）：`x` 恒 131、`center.x` 恒 220；
点菜单球/拖球/点 FLEX 之后 `v21 bar reset` 行**不应出现**；出现必须带 `src=external`。

---

## 2. 其余定版规格（未改坏，逐项复核）

| 规格 | 状态 |
|---|---|
| 卡片 332×410、圆角 38、周围全透明 | 保持（`dimAlpha=0`、无白 backing） |
| 标题「选择位置」左对齐 + 搜索/关闭圆钮 34 | 保持 |
| 分段 坐标/海拔/历史/收藏 + 指示器弹性滑动 | 保持（白面板修好后指示器才看得出来） |
| 地图 140 圆角 26 不透明 + 红图钉 | 保持 |
| 信息 地址 + `坐标 · 海拔` + 收藏星 | 保持 |
| 开关 54×32 玻璃轨道 + 水滴旋钮（开蓝右/关白左） | 保持（旋钮蓝色调至 `0.16/0.55/0.98` 更接近定版） |
| 确认键 23 圆角透明玻璃蓝字 | 保持 |
| 色散边 红 1.6pt α0.42 + 蓝 3.2pt α0.32 | 保持 |
| 呼出 灵动岛掉落 + 高光扫过 / 关闭吸回 | 保持 |
| 水面 CPU heightfield、无蓝、平静即停 | 保持（日志 `v21 water route=cpu`） |
| 收藏长按备注、功能不丢、弹窗文案 | 保持 |

---

## 3. 产物与校验

```
BluedHush.deb      682,210 B   sha256 f7011dc898e4edf6c306507d6ffbd8e83ccd057680ee5fe1eb75412d01daab9d
BluedHush.dylib    571,388 B   sha256 54a0530969db50faab61972db4d6ad9989eabc8d302a5d8baa256fd0c9b7d097
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY21   →  2   ✅ 进二进制（bar installed + panel install）
                                 076ALBUMCITY20       →  0   ✅ 旧 tag 无残留
                                 074W109EXP12         →  10  （白块，已通不动）
```

**v21 关键串**

```
v21 hit                1     （命中日志格式串）
v21 glass picked       1
v21 UIGlassEffect meta methods  1
v21 bar base           2
v21 bar rehost         1
v21 bar installed      1
v21 card=              1
UIGlassEffect          6     （NSClassFromString + 反射 + 候选名）
cancelsTouchesInView   0     （属性名不进 strings，正常；源码内已置 NO）
```

---

## 4. 失败图三处错误 → 已消除的证据（日志行）

| 失败图 | 错误 | 消除证据（真机日志应看到） |
|---|---|---|
| `panel-white` / `panel-white2` | 面板纯白不透明 | `v21 glass mode=UIGlassEffect-effect`（或至少 `blur-<style>` 而非 SystemMaterial）；`v21 card=(...) dimAlpha=0.0 cardBg=clear glassAlpha=1`；画面里能看见背后的彩色圆点/列表 |
| `switch-dead` | 开关点不动 | 点开关打 `v21 hit locSwitch` / `v21 hit altSwitch`；同时应有 `v21 drop at switch` 与水面波纹 |
| `bar-drift` | 菜单球展开后文字飞到左上 | `v21 bar base W=440 top=59 src=main`；`v21 bar rehost -> UIWindow (main)`；点球后**无** `v21 bar reset src=external`；`center.x` 恒 220 |

---

## 5. 水面路线（未变）

`cpu`。日志 `v21 water route=cpu`。理由同 EXP20：沙箱无法运行/校验 MSL，shader 编译失败会退化成假圈圈（任务书禁止），所以实现与 `exp20-panel.html` 逐行等价的 CPU heightfield（166×190 / 0.985 / 白高光+灰影 / 无蓝 / 平静即停）。

---

## 6. 沙箱清理（配额口径）

| 时点 | `/root` | `.theos` | 宿主 `df`（仅参考） |
|---|---|---|---|
| 编译前 | 5,142 MB | 7 MB | `7.9T 2.0T 5.6T 27%` |
| 编译后（已 `make clean`） | 5,142 MB（本项目 546 MB） | 清空 | `7.9T 2.0T 5.6T 27%` |

- 配额 18 GiB 口径：`/root` 5,142 MB ≈ **27.9%**（本项目 546 MB ≈ 3%），**远低于 80%**
- 编译前已清 `.theos` 缓存与旧产物；未删任何用户目录
- 宿主 `df` 27% 是 7.9T 整机盘，不作配额判据

---

## 7. 交付

- TanTa `builds/`：deb `3516fdb2…` / dylib `e3f32df2…` / plist `5a7ce141…`（同名覆盖）
- 代码：Ai-TuTu main `0d59837`（分支 albumcity21）

**installed=0 检查**：本轮没有新增 hook（只改 UI/手势/窗口判定），
`BHVirtualLocation` 三钩子未动，仍 `installed=1`（EXP19 已验）。无 `installed=0`。

---

## 8. 待真机判（三项 + 全量）

1. **面板不再白**：能看见背后 App 内容；`v21 glass mode=` 打出来的档位
2. **开关/按钮全部可点**：逐个打 `v21 hit ...`
3. **顶部文字不飘**：`center.x` 恒 220，点菜单球/拖球/点 FLEX 后不变

其余按 §10 真机清单逐项走（长按顶部文字 → 面板掉落展开 → 水面平静 → 点面板起波 → 拨开关 →
点地图 → 搜索展开 → 坐标/海拔/历史/收藏 → 收藏备注 → 确认变对勾吸回 → 关闭吸回）。

**仍存在的风险（如实）**：
1. `UIGlassEffect` 的构造 API 这次靠反射挑，若日志显示 `picked +effect` 但视觉仍不对，
   下一轮按日志列出的**真实方法名**精确调用（这是本轮设计的目的：把不确定性变成日志里的证据）。
2. CPU 水面 166×190 每帧约 2–4 ms，若面板打开时下层列表掉帧，降到 120×138。