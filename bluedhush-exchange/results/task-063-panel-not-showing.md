# task-063-panel-not-showing · 面板点了没反应（062 回归）+ 防死局

- task_id: 063 · task_revision: 063-PANEL-NOT-SHOWING
- 执行时间：2026-12-06 19:58–20:10 +0800
- 结论：只改 `BHOverlay.m`；加入窗口筛选、验证后隐藏、置顶/监听、防呆、独立窗口 tint 退路、1s 看门狗和 `[BHOverlay]` 日志；沙盒编译 0 error / 0 warning；源码提交 `4036352088c9b0f77615f1ef40bc65987129d50f`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `1485a5b`（062 `8fbe639` 之后仅 build log）；`BHOverlay.m` 1108 行 / SHA `b323f48ce68d…`；`Tweak.xm` SHA `5393c47c8f78…`、31 处门控，均与任务书一致 |
| 4. 设计稿 | ✅ | `reference/panel-design/panel-balls.html`（`55bfb3d`）在 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动：仅 `projects/bluedhush/BHOverlay.m`（+252 / −23 行，1334 行）。
- `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处门控未动。

---

## §1 修法

### 1.1 §1.1 五条嫌疑逐条结论

| # | 嫌疑 | 结论 | 代码证据（062 版） |
|---|---|---|---|
| ① | `bhHostWindow` 解析错（含返回自己的球窗口） | **可能，未证实**（无日志，无法确认当时是否真返回 gBHWindow；但代码路径存在且与录屏完全吻合） | 062 `bhHostWindow`（L1054–1067）只按 `isKeyWindow` 返回，**没有排除 gBHWindow**；若返回自己，`_fieldSide = MIN(56−32,340) = 24`，随后 L1091 无条件 `gBHWindow.hidden = YES`，球和面板一起消失——正是“点一下就没了”。本轮已显式排除并只认 key + 屏幕尺寸 + level normal |
| ② | 面板被宿主后加视图盖住 | **可能**（解释不了“点按瞬间没出现”，只能解释后续被盖） | 062 只有 `addSubview` 一次，无 `bringSubviewToFront`、无 key window 监听。本轮加置顶 + 通知监听 + 0.3s 复查 |
| ③ | 先藏球、无验证、无恢复（死局） | **已证实** | 062 L1091 无条件 `gBHWindow.hidden = YES`；`handleTap` 开头 `if (_panel) return;`（L1049）——`_panel` 非空后所有点按被吞，面板不可见时用户无法恢复。本轮验证后隐藏 + 防呆清理 + 退路 + 看门狗 |
| ④ | frame / hidden / alpha / superview 异常 | **部分可能** | 062 `present` 的 `_fieldSide = MIN(宽−32, 340)` 无下限，panel 只有 56 宽时会得到 24（甚至负数）；本轮加 `_fieldSide >= 160` 下限 + `bhIsRenderable` + panel frame ≥ 100 检查 |
| ⑤ | 无 key window 兜底分支走到死路 | **部分可能** | 062 fallback 直接复用 `gBHWindow`，若 `_usingWindow == NO` 则 `gBHWindow` 为 nil，`if (!hostWindow) return;` 直接返回；`gBHGlassPlainFallback` 全局状态只在 `panelDidClose` 清零。本轮 abort 路径清 flag、恢复球，fallback 失败也恢复球 |

### 1.2 日志格式（前缀 `[BHOverlay]`）

点按到关闭的完整链路都会打日志（`BHLog` → `NSLog(@"[BHOverlay] %@")`）：

| 日志 | 字段 | 读法 |
|---|---|---|
| `tap: ballCenter=… overlayHidden=… panel=…` | 球心、遮罩窗口是否已藏、当前是否有面板 | 判断点按瞬间状态 |
| `tap candidates: [class lvl=… f=… key=… hid=… root=…] {app:…}` | 前台 scene 每个 window 的类、level、frame、isKeyWindow、hidden、rootVC 类；再列 `UIApplication.windows` | 看有没有 56×56 的小窗口、键盘窗口、level 非 0 的窗口 |
| `host chosen: … isSelf=0 bounds=… hidden=… key=…` 或 `host chosen: nil` | 最终 host 的类、bounds、hidden、key | 若 nil → 直接走 tint 退路 |
| `after addSubview …` / `after present …` | panel 的 frame / superview / window / alpha / hidden / topIndex / field frame / renderable | 看 panel 是否真的挂上、尺寸是否正常、是否最上层 |
| `verify: top=…` / `verify: …` | 置顶结果或失败原因（no superview / window mismatch / hidden/alpha / frame too small / not renderable） | 失败原因直接对应下一轮修点 |
| `ball window hidden (panel verified)` | 两项验证都通过后才藏球 | 若没这行，球不该消失 |
| `+0.3s ok …` / `+0.5s …` | 0.3s 复查、0.5s 状态 | 看面板是否在动画后仍在 |
| `watchdog: panel lost, recovering` | 1s 看门狗发现面板丢失 | 随后自动退路/恢复球 |
| `fallback to overlay window with plain tint` / `fallback also failed, restoring ball` | 退路分支 | 终态：面板可见或球回来 |

**给 Arue 的抓取方式**：真机连电脑用 Console.app 过滤 `BHOverlay`，或 `idevicesyslog | grep BHOverlay`，复现一次点按后把日志贴回即可。

### 1.3 各项修法（文件 + 行号，均为本轮 `BHOverlay.m`）

1. **窗口筛选**：`bhHostWindow`（L1122）显式 `if (w == gBHWindow) continue;`；只接受 `!hidden`、`windowLevel == UIWindowLevelNormal`、bounds 宽高 > 0 且与屏幕一致（±1pt）、`isKeyWindow` 的窗口；取不到返回 nil，走退路，不拿可疑窗口硬上。
2. **置顶 + 监听**：`showPanelInHost:`（L1194）在 `addSubview` 后和 `present` 后各 `bringSubviewToFront:` 一次；`startObservingWindowChanges`（L1290）监听 `UIWindowDidBecomeKeyNotification` + `UISceneDidActivateNotification`；`handleWindowChanged:`（L1310）把面板移到新 key window 并重新置顶；`verifyPanelInHost:`（L1165）每次校验并把 panel 提回最上层。
3. **验证后隐藏 + 防呆 + 看门狗**：
   - `showPanelInHost:` 在 addSubview + present 后同步 `verifyPanelInHost:`；失败立即 `abortPanelAndMaybeFallback`（L1271）。
   - `recheckPanelAfterDelay`（L1242）在 +0.3s 再验一次；两次都通过才 `gBHWindow.hidden = YES`。
   - `handleTap`（L1075）对 `_panel` 做防呆：`window == nil / window.hidden / panel.hidden / superview == nil / frame < 100` 视为过期残留，先清理、恢复球，再重新打开；`_panel` 为 nil 但球窗口被藏时也会先恢复球。
   - `watchdogPanel`（L1263）在 +1s 再验一次，面板丢失则自动走退路/恢复球。
4. **退路**：`abortPanelAndMaybeFallback`（L1271）——host 方案失败 → 面板放进 `gBHWindow` 全屏、`gBHGlassPlainFallback = YES`、只铺 30% 白 tint（不建 UIVisualEffectView）；tint 退路也失败 → `restoreBallWindow`（L1095）恢复小球。一次点按的终态只可能是“面板可见”或“小球回来”。
5. **渲染下限**：`present` 里 `_fieldSide` 增加 `< 160` 下限（L487）；`bhIsRenderable`（L466）检查 superview/window/hidden/alpha/panel frame ≥ 100/field frame ≥ 100。
6. **未动**：主面板仍屏幕正中；子面板仍 `convertPoint` 锚球（L743）；`closeSubPanel`（L894）/`closeAll`（L924）/`handleBackgroundTap` 不变；`Tweak.xm` 与 31 处门控未动。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 点小球 → 主面板在屏幕正中出现 | ⚠️ 未证实（待真机录屏） | 静态：host 只认 key + 屏幕尺寸 + level normal；失败自动 tint 退路；终态不会没面板 |
| 2. 透明：两圆可见模糊列表或至少半透明 tint、外围无白方块 | ⚠️ 未证实（待真机录屏） | host 方案走 effectView（key window 内可采样）；退路走 30% 白 tint，均不是实心白 |
| 3. 子面板锚在被点球上 | ⚠️ 未证实（待真机录屏） | 静态：`convertPoint:_balls[idx].center toView:self`（L743）保留 |
| 4. 关闭分层未退化 | ✅ 已证实（静态） | `closeSubPanel`（L894）/`closeAll`（L924）/`handleBackgroundTap` 均在；子面板 ✕/中心球/圆内空白 → closeSubPanel |
| 5. 防死局：面板没显示时 1s 内小球回来 | ✅ 已证实（静态逻辑） | 验证后隐藏 + 0.3s 复查 + 1s 看门狗 + 失败退路 + 失败恢复球；`handleTap` 不再被 `_panel` 吞掉 |
| 6. 12 开关门控未退化 | ✅ 已证实 | `Tweak.xm` SHA 未变（`5393c47c8f78…`），`BHSwitchEnabled` 31 处 |
| 7. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` |
| 8. 编译无错误 | ✅ 已证实 | clean 全量重编：0 error / 0 warning（`grep -c 'warning:'` = 0） |

> 所有 UI 项需 Arue 真机录屏 + `[BHOverlay]` 日志确认；静态核对不算通过。

---

## §3 未闭合项

1. **真机未测**：面板是否出现、透明效果、子面板贴球、防死局都需录屏 + 日志确认。
2. **根因仍未实锤**：本轮把 ①–⑤ 全部按“可能/已证实”做了防御；下一轮凭 `[BHOverlay]` 日志可定位到底是哪条（重点看 `tap candidates` 里有没有 56×56 的 gBHWindow、`host chosen` 是否 nil、`verify:` 失败原因）。
3. **退路无玻璃**：host 方案失败时只铺 30% 白 tint，能开但没模糊；这是任务书要求的优先级（能开 > 玻璃）。
4. **key window 变化**：已监听并迁移；若宿主在面板期间频繁切 key，可能重复迁移，日志会记录。
5. **tint 不随主题实时刷新**：创建时按 `userInterfaceStyle` 取 38%/22%（退路 30%）。
6. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构。
7. 日志用 `NSLog`，需要 Arue 用 Console/idevicesyslog 抓；未写文件日志。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 36,358 B | `c3a9285de3bebe6200ef8652a12d21de3265a512b7efc89f0fb238510edfe560` |
| `builds/BluedHush.dylib` | 126,704 B | `1315589d55ea5210f23168bd0350723a633058ce71da4069c8c0f957ab8a9ffb` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`4036352088c9b0f77615f1ef40bc65987129d50f`（`bluedhush: fix panel not showing (062 regression)`）
- 源码 `BHOverlay.m` SHA-256 前 12：`baa0c710aa19`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
