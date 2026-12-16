# results/album-city-24.md — 076ALBUMCITY24 效果全实现

- 执行时间：2026-12-16 18:03–18:15（CST）
- 基线：Ai-TuTu main `0e85d4b`（EXP23 后）；分支 `albumcity24`
- 代码：`albumcity24` → main 合并 `2c9999c`
- 沙箱：`sg-sgp08.altare.global:32641`（开工前已核）

---

## 0. 先看照片

本轮失败图 `exp24-fail-panel-milky.png` 逐张看过：

| 看到什么 | 结论 |
|---|---|
| 面板**奶白发雾**、背后列表只剩头彩色块轮廓，昵称文字看不清 | 材质失败 |
| **无折射边**（边缘只有极淡的蓝紫，弱到看不清） | 自绘层缺失 |
| **无反射高光**（左上→右下没有对角亮带） | 缺失 |
| **无水**（静置也应有平静水面，点/拨开关应有波纹与水滴） | 缺失 |
| 分段指示器「坐标」白胶囊在 ✅、开关形态在 ✅、顶部文字在且居中 ✅ | 这三项是 EXP23 修好的，未回归 |

定版九图 + exp20-panel.html 参数（EXP20 已逐张读过，本轮复核规格未变）。

---

## 1. 两条根因（任务书 §1 已给，我按代码逐条核对）

### 1.1 `reduceMotion=1` 把效果全门控掉了 —— 前几轮把它当"预期降级"是错的

真机日志（`BHOverlay-40c86961.log`）：`v22 judge … reduceMotion=1`，
每次 `entrance reduceMotion=1`，而 `water frames / drop at switch / tap ripple / water stop /
exit / searchOpen / confirm check / haptic` **全部 0 行**。

代码实查：`playEnter` / `playExit` / `sweepHighlight` / `pressDown` / `pressUp` /
`splashOnSwitch` / `cardTapped` / `startIfNeeded` / `moveIndicatorTo` / `updateInfo` /
`toast` / `didAddAnnotationViews` **全都有 `if (bhv_reduceMotion()) return;` 分支**。

你的真机常开「减弱动态效果」，于是效果一个都没跑。**任务书明确：前几轮"降级属预期"作废，
效果必须在这个环境下照样实现（最多缩短时长）。**

**修法**：新增

```objc
static BOOL bhv_effectsEnabled(void) { return YES; }   // 本插件自有动效不受 Reduce Motion 限制
```

并把上面**全部 12 处门控判断删掉**；`bhv_reduceMotion()` 只用于打日志（环境值照打，但不做分支）。
验证：源码里 `if (bhv_reduceMotion())` **残留 0 处**。

### 1.2 材质奶白发雾 —— blur 本身就是奶白，tint 再低也透不出去

`glass route=fallback mode=blur-ultrathin-11 tint=0.06`。
`UIBlurEffectStyleSystemUltraThinMaterial*` 在浅色外观下就是**奶白磨砂**
（这是材质语义，不是参数问题）。定版 calm 图是真透明、靠边缘折射勾形 —— blur 路线达不到。

**修法**：fallback **完全弃用 `UIVisualEffectView` / 一切 blur**，改：

```objc
UIView *clear = [UIView new];
clear.backgroundColor = [UIColor whiteColor withAlpha:0.05];   // 上限 0.08
clear.layer.cornerRadius = 38; clear.layer.cornerCurve = continuous;
clear.clipsToBounds = YES;
日志: v24 glass route=fallback mode=clear-tint-0.05 alpha=0.05 (no blur at all, self-drawn refraction)
```

**判定标准（任务书写死）**：背后列表的头像、昵称文字**清晰可辨**，不是色块轮廓。

---

## 2. 自绘折射/色散/反射（§2.2）

清透层之上叠三层自绘（全部 `userInteractionEnabled = NO`，不拦截触摸）：

| 层 | 参数 | 实现 |
|---|---|---|
| 内描边高光 | 上/左亮、下/右淡 | 已有 `bhv_applyEdgeFringe` 的白色内环（0.6pt） |
| 色散 fringe | 红 1.6pt α0.42 + 蓝 3.2pt α0.32，沿圆角 38 内侧 | 已有（tag 9000/9001），跟随卡片尺寸 |
| 对角反射渐变 | 白 **0.18 → 0 → 0.10**，左上→右下 | 新增 `CAGradientLayer`（name=`bhvReflect`，`locations=[0,0.55,1]`），`layoutCardForce` 里跟随 `glassWrap.bounds` |

落定后**高光扫过一次**（0.72s 斜向渐变平移），完成打 `v24 spec sweep done`。

---

## 3. 水面真可见（§2.3）

| 项 | 状态 |
|---|---|
| 不被 reduceMotion 门控 | ✅（`startIfNeeded` 里的门控已删） |
| heightfield 双通道（白高光 + 灰影） | 保持（166×190 / 0.985 / shade 公式照 html） |
| **水滴本体** | 保持（`splashAt` 建 8 个 CALayer 清水珠：主滴 r7 + 7 溅射，白 0.92 + 灰阴影，随物理更新、落地隐去） |
| 平静不启动 | 保持（`CADisplayLink` 只在 disturb/splash 时起） |
| 帧数日志 | 每 30 帧 `v24 water frames=<n> maxA=<v> drops=<n>`；停止 `v24 water stop (calm) frames=<n>` |

---

## 4. 呼出/关闭/Q弹（§2.4，同样不门控）

- 呼出：`translateY(-260)·scale(0.36)` → spring(damping 0.72, v 0.85) **0.62s** → **identity**（不拉长）→ `sweepHighlight` → `v24 spec sweep done`
- 关闭/确认：反向 `translateY(-260)·scale(0.36)` **0.42s** `CurveEaseIn` → completion 打 `v24 exit suck-to-island done`
- 日志：`v24 entrance start reduceMotion=… effects=1` / `v24 exit suck-to-island done`

---

## 5. 搜索展开 / 确认对勾 / 触感（§2.5）

| 项 | 实现 | 日志 |
|---|---|---|
| 搜索图标展开 | 高度 0→42 + alpha 0→1 弹簧，`becomeFirstResponder`，再点收起 | `v24 searchOpen=0/1` |
| 确认 | 水面起波（disturb 9/7.0）+ 文字变 ✓ + 0.32s 后吸回 | `v24 confirm check (btn -> ✓)` |
| 触感 | 落滴 `Light` / 开关 `Medium` / 确认 `Heavy` | `v24 haptic switch …` / `… haptic=light` |

---

## 6. 回归红线（逐项自查）

| 红线 | 状态 |
|---|---|
| bar 只在身边页（`top-is-nearby` / `top-is-other` / `our-overlay-on-nearby`） | **判定逻辑未改**（只把日志 tag 从 v23→v24） |
| bar 居中不飘（x=131 / center=220，只认主窗口） | 未改动 |
| 开关/按钮全可点（`cancelsTouchesInView=NO` + delegate 避让 + hit 日志） | **未改动**（hit 日志 tag 升级为 v24） |
| 水面/自绘层不拦截触摸 | ✅（清透层、色散环、反射渐变、水面全部 `userInteractionEnabled=NO` / 纯 CALayer） |
| card 332×410、圆角 38、dimAlpha=0 | 未改 |
| 钩子 installed=1 | 未动 `BHVVirtualLocation`（三钩子仍 installed=1） |
| 功能不丢 | 未改（收藏/关闭/手动坐标海拔/历史/收藏夹长按备注/长按选址/位置海拔模拟/确认存历史/弹窗原版文案） |

---

## 7. 产物与校验

```
BluedHush.deb      683,740 B   sha256 763ff35af95e74f3c1d9073675f0169a8734648c791d73c7ffd4f3fe2ac485f9
BluedHush.dylib    571,676 B   sha256 eb89d44fb9a7fe68bac174058152b8c4c31495135f7174d7e088edfe2bdec3b9
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY24   →  2   ✅（bar installed + panel install）
                                 076ALBUMCITY23       →  0   ✅
                                 074W109EXP12         →  10  （白块，已通不动）
```

**v24 效果日志串（全部在位）**

```
v24 entrance start                      1
v24 spec sweep done                     1
v24 exit suck-to-island done            1
v24 drop at switch                      1
v24 water frames=                       1
v24 water stop                          2
v24 searchOpen=                         1
v24 confirm check                       1
v24 haptic                              1
v24 glass route=fallback mode=%@ alpha=0.05   1
clear-tint-0.05                         1
```

**门控残留检查**：源码 `if (bhv_reduceMotion())` 出现 **0 次**（全部改为只打日志）。

---

## 8. 定版图 × 实现 × 失败图（逐项对照）

| 项 | 定版图 | 本轮实现 | 失败差异 |
|---|---|---|---|
| 更透（背后清晰可辨） | calm：背后文字头像清晰 | **弃 blur**，清透层 white 0.05 + 自绘折射 | 奶白 → 应消除（判据：能看到昵称文字，不止色块） |
| 边缘折射/色散 | detail-edge | 红环 1.6pt + 蓝环 3.2pt 沿圆角内侧 | 无 → 有（日志无对应行，视觉判） |
| 反射高光（对角） | calm / entrance | 新增 `CAGradientLayer` 白 0.18→0→0.10 | 无 → 有 |
| 落定高光扫过 | entrance | 0.72s 斜向扫光 | 无 → 有（`v24 spec sweep done`） |
| 水面平静 | calm | 静止无波 | 无 → 有（画面有极淡水膜质感） |
| 水面波纹+水滴 | ripple | heightfield + 8 颗清水珠 | 无 → 有（`v24 water frames>0` + `v24 drop at switch`） |
| 呼出掉落+反弹 | entrance | spring 0.62s + 高光 | 无 → 有（`v24 entrance start`） |
| 关闭吸回 | — | 0.42s 反向 | 无 → 有（`v24 exit suck-to-island done`） |
| 搜索展开 | detail-top | 展开/收起弹簧 | 无 → 有（`v24 searchOpen=1`） |
| 确认对勾 | detail-confirm | ✓ + 起波 + 吸回 | 无 → 有（`v24 confirm check`） |
| 触感 | — | Light/Medium/Heavy | 无 → 有（`v24 haptic`） |
| 分段指示器 / 开关 / 顶部文字 | top / switch / bar | 保持（EXP23 已好） | ✅ 未回归 |

---

## 9. 沙箱清理（配额口径）

| 时点 | `/root` | 宿主 `df`（仅参考） |
|---|---|---|
| 编译前 | 5,146 MB | `7.9T 2.1T 5.6T 27%` |
| 编译后（已 `make clean`） | 5,146 MB（本项目 550 MB） | `7.9T 2.1T 5.6T 27%` |

18 GiB 配额口径：**27.9%**（本项目 3%），远低于 80%；编译前已清 `.theos`；未删用户目录。

---

## 10. 交付

- TanTa `builds/`：deb `e3ae3c21…` / dylib `03efee54…` / plist `5a7ce141…`（同名覆盖）
- 代码：Ai-TuTu main `2c9999c`

**installed=0**：本轮无新增 hook（只删门控 + 换材质 + 加自绘层），`BHVVirtualLocation` 三钩子未动。

---

## 11. 待真机判（每项一条日志）

| 效果 | 日志 |
|---|---|
| 面板打开 | `v24 card built glass=clear-tint-0.05 dimAlpha=0.0` + `v24 panel present ok=1` |
| 材质更透 | `v24 glass route=fallback mode=clear-tint-0.05 alpha=0.05 (no blur at all, self-drawn refraction)` |
| 呼出掉落 | `v24 entrance start reduceMotion=1 effects=1` + `v24 spec sweep done` |
| 水面在跑 | `v24 water frames=<n>`（n>0）+ 拨开关 `v24 drop at switch … haptic=light` + 静置 `v24 water stop (calm) frames=n` |
| 关闭吸回 | `v24 exit suck-to-island done` |
| 搜索展开 | `v24 searchOpen=1` / `=0` |
| 确认对勾 | `v24 confirm check (btn -> ✓)` |
| 触感 | `v24 haptic switch locSwitch=1` 等 |
| bar 未回归 | `v24 bar show reason=top-is-nearby(tab0)` / `v24 bar hide reason=top-is-other(tab0)` |

**关键：`reduceMotion=1` 时上面这些行必须照样出现**——这就是本轮的核心修复。若还有哪一行是 0，
说明那个效果仍有残留门控或没被调用，把日志发我，我按行号定点。