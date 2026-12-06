# task-065-panel-glass-align · 面板玻璃+对齐：删入口球漂移 + 宿主窗口真玻璃 + 跟随对齐

- task_id: 065 · task_revision: 065-PANEL-GLASS-ALIGN
- 执行时间：2026-12-06 21:15–21:25 +0800
- 结论：只改 `BHOverlay.m`；删入口球自动漂移、`bhHostWindow` 不再要求 key（优先 `BluedBaseTabbarController`）、主面板/子面板按圆心跟球、tick 日志统一屏幕坐标、子面板打开时主面板彻底隐藏、7 钮环半径 110；沙盒编译 0 error / 0 warning；源码提交 `5cbd00e413aa0a8937bb15daf5a1f41894fd6c27`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `f661afa`（064 `cf2adf0` 之后仅 build log）；`BHOverlay.m` 1566 行 / SHA `c2d71fada9a3…`；`Tweak.xm` SHA `5393c47c8f78…`、31 处门控，均与任务书一致 |
| 4. 设计稿 | ✅ | `reference/panel-design/panel-balls.html`（`55bfb3d`）在 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动：仅 `projects/bluedhush/BHOverlay.m`（+57 / −74 行，1545 行）。
- `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处门控未动。

---

## §1 修法

### 1.1 三项现状核对结论

**① 三次点按全是 fallback，玻璃是 none（日志铁证）**

Arue 上传的 `BHOverlay.log` 三次点按完全一致：

```
[2026-12-06 21:00:19] tap candidates: [UIWindow lvl=0 f={{0,0},{440,956}} key=0 hid=0 root=BluedBaseTabbarController] ... [BHOverlayWindow lvl=2001 f={{372,230.93},{56,56}} key=1 hid=0 root=UIViewController]
[2026-12-06 21:00:19] host chosen: nil
[2026-12-06 21:00:19] no host window, go fallback
[2026-12-06 21:00:19] render: branch=fallback glass=none tintAlpha=0.14 dimAlpha=0.05 host=BHOverlayWindow
```

21:00:44、21:00:50 同样 `host chosen: nil` → `branch=fallback glass=none`。结论：**一次都没进宿主窗口，全程 tint 退路，玻璃是 none**——没有液态玻璃质感的根因；再降 tint 是错方向。

**② 根因：063 的“只认 key”把宿主筛掉了（代码铁证）**

- 064 `bhHostWindow`（L1350–1378）最后一行 `if (w.isKeyWindow) { best = w; break; }`。
- 日志候选里宿主窗口 `lvl=0 f={{0,0},{440,956}} key=0 hid=0 root=BluedBaseTabbarController` 完全合格，但 key=0；而 `BHOverlayWindow lvl=2001 key=1` 自己抢了 key（iOS 把 key 给最上层可见窗口）。
- 于是循环走完 best 仍是 nil → fallback。063 的 key 假设在真机上不成立。

**③ 对齐：field 冻在屏幕正中，子面板在夹紧边界乱跳**

- 全部 `tick#` 行 `field={220,478}` 不动（440×956 屏幕正中）——主面板从没跟球；因为三次都走 fallback，`ballTick:`/`handlePan:` 开头 `if (_panel && _panelFallback) return` 把跟随全挡了。
- `panel=`（子面板中心）在 (148–292, 511–599) 跳，反复出现 148/292，就是 `positionFuncPanelForGroup` 的 cx 夹紧边界 [148, 292]；y 上限 772 再 +29 = 801，视图底部出屏 14px。
- 速度毛刺（21:00:39 `v={-49.73,-353.84}` → 21:00:40 `v={58.96,-52.71}`）是 `closeSubPanel` 的 kick：184–520px/s 随机方向 + 指数阻尼，设计内，不是坐标 bug。
- 坐标系混账：tick 行把 `ball0`（field 局部 0–340）、`field`（屏幕）、`panel`（容器）并排，无法核对；`panel=nil` 是无子面板，本身符合设计但没法对齐。

### 1.2 每项改了哪里（均为本轮 `BHOverlay.m` 行号）

**① 删入口球自动漂移**
- 删除 setup 里随机初速度/`_ballLink` 创建（原 L1193–1202）；删除整个 `ballTick:` 方法（原 L1208–1250）；删除 ivar `_ballLink`/`_ballLastTime`/`_ballVelocity`/`_ballTickCount`（原 L1119–1122）；`ball tick#` 日志一并删除。
- 保留：`handlePan` 全套（translation、`clampCenter`、保存 `BHBallCenterX/Y`）、`restoreBallWindow`、面板打开时拖动跟随（`[_panel bhMoveFieldToPoint:newCenter]`）。
- 分类球 `stepPhysics`/`_velocities` 不动；入口球静止时仍用保存位置/默认右缘 62%。
- 构建标识 `kBHBuildTag` 改 `065-20261206`（L9）。

**② 宿主窗口解析 + 真玻璃**
- `bhHostWindow`（L1309）重写：**删除 `isKeyWindow` 要求**；候选仍排除自身 gBHWindow、hidden、非 normal level、非全屏；剩余候选中**优先 rootViewController 是 `BluedBaseTabbarController`**（L1323/L1334），否则选 level 最低、面积最大的（`fallbackBest`）；一个都没有才 nil 走退路。
- `host chosen` 行（L1352）记录 class + root + bounds + hidden + key（key=0 也选中并记录）。
- 面板仍 `[host addSubview:_panel]` + `bringSubviewToFront:`；玻璃仍 iOS 26+ 优先 `UIGlassEffect`；`render:` 行（L1434）保留，目标 `branch=host glass=UIGlassEffect`。
- tint/dim 未动（0.08/0.06、dim 0.05），因为灰色根因不是 tint。

**③ 跟随对齐**
- 主面板跟球：`presentAtPoint:`（L556）与 `bhMoveFieldToPoint:`（L826）记录 `_followCenter` 并按 field 半径夹紧；`handlePan`（L1223）改为 `windowMode = _usingWindow && !_panelFallback`，**退路也跟随**——host 分支用 56×56 球窗口，fallback 分支球窗口已全屏、用 `_ball.center`，两种模式都把新球心传给 `bhMoveFieldToPoint:`。
- 子面板锚点：`positionFuncPanelForGroup:`（L813）保留 `convertPoint`；圆心 x 夹紧 [148, W−148]，y 夹紧 [148, H−206]（圆心 +29 +169 = 底边 ≤ H−8）；`_funcPanel.center = (cx, cy+29)`，圆心 = 被点球心（夹紧内偏移 ≈0）。
- tick 日志（L806）：`tick# ball=<入口球屏幕坐标> field=<主面板圆心屏幕坐标> sub=<子面板圆心|none> off=<field−ball> subOff=<子面板圆心−被点球屏幕坐标>`；不再出现 `panel=nil`/`ball0` 并排。
- 子面板打开时主面板彻底隐藏：`_field.alpha` 0.12→**0.0**（L908）；`closeSubPanel` 恢复 1.0（L1071）；`closeAll` 仍到 0。
- 去广 7 标签：功能钮环半径 100→**110**（L889），7 钮弧距约 98.7px，48px 钮 + 8px 间隔满足；标签仍 `_label.frame = _dot.bounds`（064 已修，复核 7 钮）。
- 退路可拖：fallback 里 `[container bringSubviewToFront:_ball]`（L1429）让球在面板上层可拖/可点；`verifyPanelInHost` 对 fallback 跳过“panel 必须最上层”检查（L1382），host 分支仍严格置顶。

### 1.3 日志路径与新格式

- 完整路径：`/var/mobile/Containers/Data/Application/<Blued UUID>/Documents/BHOverlay.log`（Filza / 巨魔沙盒浏览器直接看）。
- 新 build 行：`[时间] build=065-20261206`。
- render 行：`[时间] render: branch=host|fallback glass=UIGlassEffect|UIBlurEffect|none tintAlpha=… dimAlpha=… host=…`；**三次点按都应为 `branch=host glass=UIGlassEffect`**。
- host 行：`[时间] host chosen: <class> root=<rootVC> isSelf=0 bounds=… hidden=0 key=0|1`。
- tick 对齐行（每 60 帧）：`[时间] tick#60 ball={x,y} field={x,y} sub={x,y}|none off={dx,dy} subOff={dx,dy}|none`，全部屏幕坐标；夹紧范围内 off/subOff 应 ≈0，球到边上时等于夹紧距离。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 入口球开面板前静止；拖动时球+面板一起走；分类球继续漂 | ⚠️ 未证实（待真机录屏） | 静态已删 `ballTick`/漂移 ivar；`handlePan` host/fallback 都调 `bhMoveFieldToPoint`；分类球 `stepPhysics` 未动 |
| 2. 真玻璃：日志三次 `branch=host glass=UIGlassEffect`，圆内清晰、圆外无灰块 | ⚠️ 未证实（待真机录屏+日志） | 静态已删 key 限制、优先 tabbar root；host 窗口 root 日志为 `BluedBaseTabbarController`，应能选中；若仍灰按 §1.2② 第 4 条下一轮强制 UIBlurEffect |
| 3. 对齐：field−ball≈0、subOff≈0、无跳变、无 panel=nil、7 标签不重叠 | ⚠️ 未证实（待真机录屏+日志） | 静态已改圆心夹紧公式、统一 tick 坐标、field alpha 0、环半径 110；日志可直接算 off/subOff |
| 4. 日志落文件：`Documents/BHOverlay.log` 有 build=065/render/tick 行 | ⚠️ 未证实（待 Arue 翻沙盒） | 静态已改 build tag，日志路径/rotation 保留 |
| 5. 防死局不退化 | ✅ 已证实（静态逻辑） | verify/0.3s/1s watchdog/fallback 保留；fallback 球置顶可拖/可点；终态仍“面板可见或球回来” |
| 6. 12 开关门控未退化 | ✅ 已证实 | `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处 |
| 7. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` |
| 8. 编译无错误 | ✅ 已证实 | clean 全量重编：0 error / 0 warning（`grep -c 'warning:'` = 0） |

> 三项 UI + 日志均需 Arue 真机录屏 + 沙盒日志确认；静态核对不算通过。

---

## §3 未闭合项

1. **真机未测**：入口球静止/拖动跟随、host 真玻璃、对齐、日志文件都要录屏+日志确认。
2. **host 选择仍可能失败**：若宿主 root 不是 `BluedBaseTabbarController` 且没有 level 0 全屏窗口，会走 fallback（日志会写 `host chosen: nil`）；本轮按日志铁证优先 tabbar root。
3. **host 选中但玻璃仍灰**：下一轮按任务 §1.2② 第 4 条把 `_field`/`_circleView` 强制降级 `UIBlurEffect`（SystemUltraThinMaterial），不再试 UIGlassEffect；本轮不猜、不改。
4. **子面板 y 夹紧用 [148, H−206]**：保证 338 高视图底边留 8px；任务书写 [169,787]，按 956 屏会底边贴到 956（无 8px 余量），本轮按“8 边距”取更严格的 H−206。
5. **fallback 球置顶**：退路里球被 `bringSubviewToFront` 放到面板上层（56×56 区域），才能拖动/点按关闭；verify 对 fallback 跳过“panel 最上层”检查，host 分支仍严格。
6. **子面板打开时 `_field.alpha=0`**：主面板整个隐藏（不只是球/标签），避免 0.12 残影重影；关闭恢复 1.0。
7. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构。
8. `_dragging` 标志保留但已无自动漂移可暂停，仅记录拖动状态。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 39,274 B | `d01707f56928898a59bb90d21c8b22ab2249bb7a377aa4350535118122ec9ce2` |
| `builds/BluedHush.dylib` | 127,584 B | `7345e325925b8c35329ed66fb2eaf407c17de992ae8969723f793b29b8b90553` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`5cbd00e413aa0a8937bb15daf5a1f41894fd6c27`（`bluedhush: fix glass + align (065 host window, no ball drift, follow math)`）
- 源码 `BHOverlay.m` SHA-256 前 12：`e2d1df53d4d9`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
