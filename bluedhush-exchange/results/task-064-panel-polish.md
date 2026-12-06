# task-064-panel-polish · 面板抛光：真透明 + 悬浮跟随 + 文字对齐 + 日志落文件

- task_id: 064 · task_revision: 064-PANEL-POLISH
- 执行时间：2026-12-06 20:37–20:50 +0800
- 结论：只改 `BHOverlay.m`；降低 tint/dim/装饰透明度、入口球自动漂移 + 面板每帧跟随、功能钮/分类球文字居中、`BHLog` 落 `Documents/BHOverlay.log`（含构建标识/render 行/tick 日志）；沙盒编译 0 error / 0 warning；源码提交 `cf2adf00e314b130a2da4768811eea79f48c8ac3`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `f67a99e`（063 `4036352` 之后仅 build log）；`BHOverlay.m` 1337 行 / SHA `baa0c710aa19…`；`Tweak.xm` SHA `5393c47c8f78…`、31 处门控，均与任务书一致 |
| 4. 设计稿 | ✅ | `reference/panel-design/panel-balls.html`（`55bfb3d`）在 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动：仅 `projects/bluedhush/BHOverlay.m`（+272 / −43 行，1561 行）。
- `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处门控未动。

---

## §1 修法

### 1.1 四项现状核对结论

| # | 项 | 代码核对结论 | 证据（063 版行号） |
|---|---|---|---|
| ① | 透明（灰色是哪一层） | 063 有三层叠加：effectView 材质 + 白 tint（亮 0.38 / 暗 0.22，退路 0.30）+ `_dim` 黑 0.18；装饰层高光 0.50、底部黑 0.14；`_field`/`_circleView` 硬阴影 0.18。灰色不是单一白底，是 tint + dim + 材质叠加。**具体分支需真机日志确认**（新 `render:` 行会写 branch/glass/tintAlpha/dimAlpha） | 063 `BHAddGlass` L40–84；`_dim` L480；`addFieldDecorations` 高光/内阴影；阴影 L493/L700 |
| ② | 跟随（为什么不动） | 063 **入口球没有任何自动漂移**（setup 只定初始位置、pan 拖动、restore 恢复）；唯一 drift 是面板内分类球 `tick:`，且打开后 `gBHWindow.hidden = YES` 把球藏了；面板固定屏幕正中；`handlePan` 面板打开时直接 return；`_frozenIndex` 还会把被点球冻住。录屏“球不动/面板不动/球消失”与代码一致 | 063 setup L982–1040；`tick:` L598；`_frozenIndex` L611/L653/L688/L910/L927；`recheckPanelAfterDelay` L1251；`handlePan` L1056 |
| ③ | 文字（错位点） | `BHFuncButton` 的 `_label` 在 init 时锚 `_dot.bounds`，但 `setOn:` 把 dot 从 34 改到 44 时**没有同步 `_label.frame`**，所以 ON 态文字偏上（SVIP/全开已录屏证实）；`BHCategoryBall` label 在 56px 下略压图标；主/子面板同时出现时 `_field` 不淡出，两圆文字重叠 | 063 `BHFuncButton` init L326 / setOn L342–350 / layout L352；`BHCategoryBall` layout L287；`openGroupAtIndex` 无 field fade |
| ④ | 日志（为什么没新的） | `BHLog` 只 `NSLog`，不写文件；Arue 没有电脑，翻沙盒看不到 | 063 `BHLog` L9–15；063 结果 §3 第 7 条已认 |

**tick 失效原因**：静态没找到必然失效点（link 在 present 创建、加入 main runloop common modes、velocities 非零、无提前 invalidate）。可能原因：真机上 display link 未回调 / 面板窗口切换导致 runloop 模式不对 / 录屏 2fps 帧间隔太短看不出 10–14px 位移。本轮不猜，已加 `tick#` 节流日志 + 1s 无进度自动切 `NSTimer` 兜底，下一轮凭日志定。

### 1.2 每项改了哪里（均为本轮 `BHOverlay.m` 行号）

**① 真透明**
- `BHAddGlass`：白 tint 亮 0.38→**0.08**、暗 0.22→**0.06**（L136/L139）；退路 0.30→**0.14**（L136）；记录 `gBHLastGlassType` / `gBHLastTintAlpha` 供 render 日志。
- `_dim` 黑 0.18→**0.05**（L556，`kBHDimAlpha`）。
- 装饰层：左上高光 0.50→**0.25**（L662）；底部内阴影 0.14→**0.06**（L673）。
- `_field` / `_circleView` 硬阴影 0.18→**0.10**。
- effectView/superview 不加 alpha<1（除 ③.3 的子面板打开时 field 淡出，见下）；祖先不加 mask/clips（保持 062 的 effectView 自身圆角）。
- 新增 `render:` 行（L1451）：`branch=host|fallback glass=UIGlassEffect|UIBlurEffect|none tintAlpha=… dimAlpha=… host=…`。

**② 悬浮跟随**
- 删除 `_frozenIndex`（ivar + L611/L653 跳过 + L688 置位 + L910/L927 清零全部删除），分类球永远漂。
- 入口球自动漂移：`setup` 里随机初速度 20–28px/s（L1195），`_ballLink` CADisplayLink（L1197），`ballTick:`（L1208）每帧移动、碰屏幕边反射、更新 `gBHWindow.center`/`_ball.center`；每 120 帧存一次位置并打 `ball tick#`。
- 面板跟随：`ballTick:` 每帧 `[_panel bhMoveFieldToPoint:_ballCenter]`（L1235）；`bhMoveFieldToPoint:`（L811）夹紧 field 中心并把子面板重定位；`positionFuncPanelForGroup:`（L801）每帧按被点球重算子面板位置（`stepPhysics` L783 每帧调用）。
- 打开动画从球心展开：`presentAtPoint:`（L554）按球心夹紧 field 中心，0.6→1；`showPanelInHost` 用 `_ballCenter` 作为 anchor（L1447）。
- 不藏球：`recheckPanelAfterDelay` 删除 `gBHWindow.hidden = YES` 及日志，改为 `panel verified (ball stays visible)`（L1482）；球窗全程可见。
- `handlePan`（L1265）：面板打开时不再 return，拖动球时实时 `bhMoveFieldToPoint`；松手保存位置。退路面板期间不拖（`_panelFallback` 直接 return）。
- 点球关面板：`handleTap`（L1300）在 `_panel` 存在且非 stale 时调 `[_panel closeAll]`，不再吞点按。
- 分类球速度持久化：`gBHCategoryVelocities` 静态数组（L101），`present` 只在首次创建时随机（L491 起），后续打开复用。
- 退路例外：fallback 面板仍居中、不跟随（`ballTick` 里 `_panelFallback` 直接 return；`presentAtPoint` 用 host 中心）。

**③ 文字对齐**
- `BHFuncButton`：`setOn:` 里 `_label.frame = _dot.bounds`（L417），ON/OFF 都随 dot 居中；`layoutSubviews` 调 `setOn:` 同步。
- `BHCategoryBall`：label y `side*0.46`→**0.48**、高 18（L357）；`adjustsFontSizeToFitWidth` + `minimumScaleFactor 0.75`（L320）。
- 主/子面板：`openGroupAtIndex` 里 `_field.alpha` 动画到 **0.12**（L894）；`closeSubPanel` 恢复 **1.0**（L1057）；`closeAll` 仍到 0。
- 横条：`buildBarForGroup`/`refreshBar` 的 label/全开/✕ frame 未改，随子面板整体移动。

**④ 日志落文件**
- `BHLog`（L62）保留 `NSLog`，同时追加写文件；每行 `[yyyy-MM-dd HH:mm:ss] 内容`；启动写 `build=064-20261206` + `log=<路径>`（L1200–1201）。
- `BHLogWriteLine`（L26）：`Documents/BHOverlay.log`；>200KB 截断只留后 100KB；写失败 `NSLog` 并改 `Library/Caches/BHOverlay.log`。
- `render:` 行（L1451）、`host chosen`/`verify` 行（063 已有）、`tick#` 每 60 帧（L790）、`ball tick#` 每 120 帧（L1243）。

### 1.3 日志文件路径与读法

- 完整路径：`/var/mobile/Containers/Data/Application/<Blued 的 UUID>/Documents/BHOverlay.log`
- 即 Blued 沙盒的 `Documents/BHOverlay.log`，Filza / 巨魔沙盒浏览器直接打开，不用电脑。
- 关键行：
  - `[时间] build=064-20261206`
  - `[时间] log=/var/mobile/.../Documents/BHOverlay.log`
  - `[时间] tap candidates: ...`
  - `[时间] host chosen: ...`
  - `[时间] render: branch=host glass=UIGlassEffect tintAlpha=0.08 dimAlpha=0.05 host=...`
  - `[时间] verify: top=1`
  - `[时间] panel verified (ball stays visible)`
  - `[时间] tick#60 ball0=... v=... field=... panel=...`
  - `[时间] ball tick#120 center=... v=... panel=open`
- 若 `render` 是 `branch=fallback` / `glass=none`，说明这次走的是 tint 退路（不是真模糊）；若 `tick stalled`，说明 display link 没回调、已切 NSTimer。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 真透明：圆内字迹清晰、圆外无灰块、列表不被压暗 | ⚠️ 未证实（待真机录屏） | 静态已降：tint 0.08/0.06、dim 0.05、高光 0.25、内阴影 0.06、阴影 0.10；render 行可确认分支 |
| 2. 悬浮跟随：球和面板一起漂、球始终可见、分类球持续漂 | ⚠️ 未证实（待真机录屏） | 静态已加：入口球 20–28px/s 漂移 + 碰边反射；面板每帧 `bhMoveFieldToPoint`；子面板每帧重定位；不再藏球；`tick#` 日志可验证 |
| 3. 文字对齐：标签居中、不抢字、横条完整 | ⚠️ 未证实（待真机录屏） | 静态已改：功能钮 label=dot.bounds；分类球 label y=0.48；子面板打开时 field 淡出 0.12 |
| 4. 日志落文件：沙盒 `Documents/BHOverlay.log` 有 render/tap/verify 行 | ⚠️ 未证实（待 Arue 翻沙盒） | 静态已实现路径、时间戳、构建标识、rotation、Caches 兜底 |
| 5. 防死局不退化：验证、看门狗、终态“面板可见/球回来” | ✅ 已证实（静态逻辑） | 063 的 verify/0.3s/1s watchdog/fallback 保留；唯一改动是不再藏球 |
| 6. 12 开关门控未退化 | ✅ 已证实 | `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处 |
| 7. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` |
| 8. 编译无错误 | ✅ 已证实 | clean 全量重编：0 error / 0 warning（`grep -c 'warning:'` = 0） |

> 四项 UI/日志均需 Arue 真机录屏 + 沙盒日志确认；静态核对不算通过。

---

## §3 未闭合项

1. **真机未测**：透明、悬浮跟随、文字、日志文件都需录屏/翻沙盒确认。
2. **tick 根因未实锤**：静态未发现必然失效点；已加 `tick#` 日志 + 1s 无进度自动切 NSTimer。若日志里 `tick stalled`，说明 display link 在真机没回调。
3. **灰色可能来自 UIGlassEffect 本身**：本轮只降 tint/dim；若 render 行显示 `glass=UIGlassEffect` 且仍灰，下一轮可把大圆强制降级 `UIBlurEffect`。
4. **子面板打开时 `_field.alpha=0.12` 会破坏 field 的 blur**：这是任务 ③.3 明确要求，属于有意为之；子面板自身的玻璃不受影响。
5. **退路不跟随**：fallback 面板保持居中、球停在 (28,28)，按任务 ②.7 例外处理。
6. **tint 不随主题实时刷新**：创建时按 `userInterfaceStyle` 取 0.08/0.06（退路 0.14）。
7. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构。
8. 日志每 1–2 秒写一次文件；长时间挂机会触发 200KB 截断（保留后 100KB）。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 39,448 B | `4c71c6b64af128ec06af1093401a602175b9d67941cf819177796c48af3c1f9c` |
| `builds/BluedHush.dylib` | 127,600 B | `851b53926234b5175731463ce12ff566bbd79bcedd93bda20e9cb124b26a2a7c` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`cf2adf00e314b130a2da4768811eea79f48c8ac3`（`bluedhush: polish panel (064 transparency, float-follow, labels, file log)`）
- 源码 `BHOverlay.m` SHA-256 前 12：`c2d71fada9a3`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
