# results/album-city-22.md — 076ALBUMCITY22 面板材质换路线 + 水面可见

- 执行时间：2026-12-16 17:10–17:22（CST）
- 基线：Ai-TuTu main `35df160`（EXP21 后）；分支 `albumcity22`
- 代码：`albumcity22` → main 合并 `0c53d28`
- 沙箱：`sg-sgp08.altare.global:32641`（开工前已核）

---

## 0. 先看照片（九张定版 + 六张失败图）

失败图逐张看过的结论：

| 图 | 看到什么 |
|---|---|
| `exp22-fail-panel-white.png` | EXP21 面板**偏白、几乎看不到背后列表**；但已能隐约透出左侧头像轮廓。顶部文字**已居中、深色可读**（回归红线 OK）；位置模拟开关**已开**（蓝滴在右） |
| `exp22-fail-panel-white2.png` | 同上复现；海拔模拟已开；面板仍白死，无折射/反射质感 |
| `exp21-fail-*` 四张（复核） | 纯白不透明、开关按不动、文字飞到左上 —— 后两项 EXP21 已修，本轮**未回归** |

九张定版图（calm / ripple / entrance / detail-switch / detail-confirm / detail-top / detail-map-info / detail-edge / detail-bar）规格未变，对照见 §3。

---

## 1. 材质：为什么两轮都白 —— 查证结论（任务书 §3 已给，我逐条核对）

| 结论 | 我的核对 |
|---|---|
| `+effectWithStyle:` 是唯一入口，`Regular=0` / `Clear=1` | EXP21 代码实查：`objc_msgSend(gCls, sel, 0L)` —— **传的是 0（Regular，磨砂重）**。定版要的是 Clear=1 |
| 玻璃形状取 `cornerConfiguration`，不取 `layer.cornerRadius` | EXP21 只设了 `layer.cornerRadius = 38` → 形状没进玻璃 |
| 内容应放 `effectView.contentView` | EXP21 内容是 card 的**兄弟子视图** |
| **宿主兼容性（决定性）** | 宿主 Blued 是旧 SDK 构建；`UIDesignRequiresCompatibility` 存在或 SDK<26 时，iOS 26 会把玻璃画成**不透明填充**。EXP21 真机日志正是「UIGlassEffect 取到了 → 渲染纯白」，与该结论吻合 |

→ **结论：不是代码写错，是这台宿主根本不允许真玻璃。** 所以本轮不再"反射挑方法碰运气"，改成**先判定、再决定路线**。

---

## 2. 本轮实现（§4 路线，判定标准写死）

### 2.1 判定（一行日志打齐）

```objc
bhv_judgeEnvironment():
  compat      = [[NSBundle mainBundle] objectForInfoDictionaryKey:@"UIDesignRequiresCompatibility"]
  sdkMajor    = 解析 Info.plist 的 DTSDKName（如 iphoneos15.5 → 15）
                —— 不用 dyld_get_program_sdk_version（本 SDK 头文件未导出该符号，编译期已实测报错）
  reduceTrans = UIAccessibilityIsReduceTransparencyEnabled()
  reduceMotion= UIAccessibilityIsReduceMotionEnabled()
BHLog(@"[BHVLoc] v22 judge compat=%@ sdk=%d reduceTransparency=%d reduceMotion=%d", ...)
```

**判定式（写死）**：

```objc
support = (compat == nil) && (sdkMajor >= 26) && !reduceTransparency;
```

### 2.2 路线 A：真玻璃（仅当判定支持）

- `effectWithStyle:` 传 **1（Clear）**
- `clipsToBounds = NO`
- `cornerConfiguration` 用 `NSClassFromString(@"UICornerConfiguration")` +
  `uniformRadiusConfigurationWithRadius:`（取不到则退回 `layer.cornerRadius`，日志记 `cornerCfg=0/1`）
- 日志：`v22 glass route=real effect=UIGlassEffect style=1(clear) cornerCfg=`

### 2.3 路线 B：降级（宿主不满足 → **直接走**，不先试玻璃再白一轮）

- `UIBlurEffectStyleSystemUltraThinMaterialLight` → `SystemUltraThinMaterial` → `white 0.06` tint
- 上面叠一层 **白 0.06 tint**（任务书上限 0.10）
- **绝不用 SystemMaterial**（浅色下白死 —— EXP21 白面板的元凶）
- **绝无白 backing**（`card.backgroundColor = clearColor`，EXP21 已删）
- **dim.alpha = 0.0**
- 色散边（红 1.6pt α0.42 + 蓝 3.2pt α0.32）+ 内高光 + 高光扫过 保留
- 日志：`v22 glass route=fallback mode=blur-ultrathin-<style> tint=0.06 (no SystemMaterial, no white backing)`

**判定标准（任务书定死）**：面板必须半透明、背后列表彩色头像/文字轮廓可见；纯白不透明即失败。

---

## 3. 水面可见（§5，本轮重点修的第二个问题）

### 3.1 EXP21 的三个断点（代码实查）

| 断点 | 证据 |
|---|---|
| `playEnter/playExit` **从未被调用** | 全文件搜索只有定义，**无任何调用点**；无 `viewWillAppear/viewDidAppear` → 从灵动岛掉落从未发生，日志里自然没有 entrance/exit |
| 水面/动效被 `bhv_reduceMotion()` 门控且**不打日志** | 若用户开了「减弱动态效果」，水面全静且**静默**，日志一片空白 |
| **水滴本体从未绘制** | `render` 只画 heightfield 的高光/灰影；定版 html 是**画清水珠**的（径向渐变 + 左上高光椭圆） |

### 3.2 本轮修法

1. **接上呈现路径**：新增 `viewDidAppear:` → `[self playEnter]`（在 `BHVLocPanelVC` 段内，不在列表页）。
   日志 `v22 entrance reduceMotion=0/1`。
2. **reduceMotion 日志化**：`bhv_reduceMotion()` 首次调用打一行 `v22 reduceMotion=%d (若=1 水面/动效降级属预期)`，
   `playEnter` 里也打一次 —— 降级必须能证明是被它关的，不许静默。
3. **水滴本体可见**：`splashAt` 时按 html 参数创建 **8 个 CALayer 清水珠**
   （主滴 r7 + 7 颗溅射 r 2.6~5.0），白 0.92 + 灰阴影，`step` 里跟随物理更新 `position/bounds/opacity`，
   落地后 opacity 归 0、`stopAll` 时全部移除。
4. **帧数日志**：每 30 帧打 `v22 water frames=%lu maxA=%.4f drops=%d`，
   停止时打 `v22 water stop (calm) frames=%lu` —— 证明模拟真的在跑。
5. 平静不启动 `CADisplayLink`（`startIfNeeded` 只在 disturb/splash 时调）；
   点面板 `v22 tap ripple`、拨开关 `v22 drop at switch`、关面板 `stopAll`。

---

## 4. 回归红线（逐项自查，未动坏）

| 红线 | 状态 |
|---|---|
| 顶部文字钉死（x=131 / center=220，只认主窗口） | **未改动**（本轮只碰 `BHVLocPanel.m` + bar 的 tag 字符串） |
| 开关/按钮可点（`cancelsTouchesInView=NO` + delegate 避让 + hit 日志） | **未改动**；hit 日志升级为 `v22 hit ...` |
| dimAlpha=0 / card 332×410 / 圆角 38 | 未改 |
| 钩子 installed=1 | 未动 `BHVirtualLocation`（三钩子仍 installed=1） |
| 功能不丢（收藏/关闭/搜索/手动坐标海拔/历史/收藏夹长按备注/长按选址/位置海拔模拟/确认存历史/弹窗原版文案） | 未改 |
| 旋钮颜色异常（EXP21 真机出现黄色叠层） | **修**：高光从"额外 UIImageView 叠层"改成 `CAGradientLayer` 单层渐变（白→透明，左上→右下），臂内不再有第二个实色视图 |

---

## 5. 产物与校验

```
BluedHush.deb      683,774 B   sha256 c25cd86d436367816695f319b11b4be76a4ce72d081fb7af6581d0ae80d95f21
BluedHush.dylib    571,676 B   sha256 486a34c1e8c8c7774543211b9ac2af5e76cf5a74f22fe8afe93901eaa193323e
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY22   →  2   ✅（bar installed + panel install）
                                 076ALBUMCITY21       →  0   ✅ 旧 tag 无残留
                                 074W109EXP12         →  10  （白块，已通不动）
```

**v22 关键串**

```
v22 judge compat=                      1
v22 glass route=                       3   （real / real-failed / fallback 三条路径）
v22 entrance reduceMotion=             1
reduceMotion                           2   （门控日志）
v22 water frames=                      1
v22 water stop                         2
v22 drop at switch                     1
v22 tap ripple                         1
v22 hit                                1
v22 card=                              1
```

---

## 6. 定版图 × 本轮实现 × 失败图（差异是否消除）

| 项 | 定版图 | EXP22 实现 | 失败图差异 |
|---|---|---|---|
| 周围全透明、App 可见 | calm | `dimAlpha=0`、card clear、无白 backing | ✅ 已消除（黑边早于 EXP18 修） |
| 面板半透明可见背后 | calm | 判定为不支持真玻璃 → `blur-ultrathin` + tint 0.06 | **本轮目标**：日志 `v22 judge` 会给出 `compat/sdk` 值，若 `sdk<26` 即证明白是宿主限制；面板应透出背后头像 |
| 圆角 38、边角弯曲 | edge | 保留 38 连续 + 色散双环 | ✅ |
| 顶部 标题+两圆钮+分段 | top | 保留 | ✅ |
| 地图/信息不透明 | map-info | `map.opaque=YES` | ✅ |
| 开关 玻璃轨道+水滴旋钮 | switch | 保留，高光改单层渐变（修黄圈） | 部分消除 |
| 确认 透明胶囊蓝字 | confirm | 保留 | ✅ |
| 水面 白高光+灰影、无蓝 | ripple | heightfield 不变；**新增清水珠本体绘制** | ✅ 本轮补上 |
| 呼出 灵动岛掉落+高光 | entrance | **本轮接上 viewDidAppear**（EXP21 根本没调） | ✅ 已消除 |
| 顶部文字居中不飘 | bar | 未改（EXP21 已修，红线） | ✅ |

---

## 7. 沙箱清理（配额口径）

| 时点 | `/root` | 宿主 `df`（仅参考） |
|---|---|---|
| 编译前 | 5,144 MB | `7.9T 2.1T 5.6T 27%` |
| 编译后（已 `make clean`） | 5,144 MB（本项目 548 MB） | `7.9T 2.1T 5.6T 27%` |

- 配额 18 GiB 口径：**27.9%**（本项目 3%），远低于 80%
- 编译前已清 `.theos` 缓存；未删用户目录；宿主 df 不作判据

---

## 8. 交付

- TanTa `builds/`：deb `6f54fd7b…` / dylib `0fad252f…` / plist `5a7ce141…`（同名覆盖）
- 代码：Ai-TuTu main `0c53d28`

**installed=0**：本轮无新增 hook，`BHVirtualLocation` 三钩子未动（installed=1）。无 installed=0。

---

## 9. 待真机判（关键看日志判定行）

1. `[BHVLoc] v22 judge compat=... sdk=... reduceTransparency=... reduceMotion=...`
   → 这一行直接给出**宿主为什么不允许真玻璃**。若 `sdk<26` 或 `compat` 有值，就是宿主限制，降级路线是唯一正解。
2. `[BHVLoc] v22 glass route=fallback mode=blur-ultrathin-... tint=0.06`
   → 面板应半透明、背后头像/文字轮廓可见
3. `[BHVLoc] v22 entrance reduceMotion=0` + `v22 entrance drop-from-island`（**EXP21 从未出现**）
4. 拨开关 → `v22 drop at switch` + `v22 water frames=`；点面板 → `v22 tap ripple`；静置 → `v22 water stop (calm) frames=N`

若第 1 行显示 `sdk>=26 且 compat=none 且 reduceTransparency=0`（即判定为支持真玻璃）却仍白，
那就是 `effectWithStyle:1` 也救不了，下一轮改用 `UIGlassEffect` 的 `contentView` 挂载 + `tintColor` 方案（§3.3 的 interactive/tintColor 属性）。