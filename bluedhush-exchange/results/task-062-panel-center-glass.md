# task-062-panel-center-glass · 主面板回屏幕正中 + 真透明（找白底来源）

- task_id: 062 · task_revision: 062-PANEL-CENTER-GLASS（含 REV1）
- 执行时间：2026-12-06 18:15–18:25 +0800
- 结论：只改 `BHOverlay.m`；主面板回屏幕正中；面板显示层从独立遮罩窗口移到宿主 key window，圆角回 effectView 自身；沙盒编译 0 error / 0 warning；源码提交 `8fbe639e5193c6aad568f13ab0cd7e23e513221a`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `d6d2b99`（061 `dcbb7b1` 之后仅 build log 前进）；7 个文件齐全；`Tweak.xm` 31 处 `BHSwitchEnabled` |
| 4. 设计稿 | ✅ | `reference/panel-design/panel-balls.html`（`55bfb3d`）在 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动：仅 `projects/bluedhush/BHOverlay.m`（+110 / −65 行）。
- `Tweak.xm` SHA-256 与 060/061 完全一致（`5393c47c8f78…`），31 处门控未变。

---

## §1 修法

### 1.1 主面板回屏幕正中

- 061 的 `presentFromPoint:` 作废，改回 `- (void)present`（L455）。
- 水晶球区域（`_field`）中心固定为面板 bounds 中心（L466）：
  `_field.center = CGPointMake(CGRectGetMidX(self.bounds), CGRectGetMidY(self.bounds));`
- 展开动画仍是 0.6 → 1，spring damping 0.55（轻微冲过头）。
- 入口球位置不再参与主面板定位；子面板仍按 061 的 `convertPoint:` 锚在被点分类球上（L719），未改。

### 1.2 白底来源审计表 + 真透明改法

**审计（当前源码逐项 grep，行号为本轮文件）**

| 视图 | 背景色 | 行号 | 结论 |
|---|---|---|---|
| 独立遮罩窗口 `window` | `clearColor` | L982 | 不是白底 |
| 窗口根视图 | `clearColor` | L984 | 不是白底 |
| `BHGlassPanel` 自身 | `clearColor` | L401 | 不是白底 |
| `_field`（主面板圆） | `clearColor` | L467 | 不是白底 |
| `fieldBg`（点击层） | `clearColor` | L477 | 不是白底 |
| `decor`（高光/内阴影容器） | `clearColor` | L536 | 不是白底 |
| `_funcPanel` | `clearColor` | L677 | 不是白底 |
| `circleBg`（子面板点击层） | `clearColor` | L685 | 不是白底 |
| `_bar`（横条） | `clearColor` | L756 | 不是白底 |
| `BHBallView` / `BHCategoryBall` / `BHFuncButton` 自身 | `clearColor` | L132 / L214 / L302 | 不是白底 |

**结论**：没有任何不透明白底视图（与 REV1 的父侧结论一致）。白方块来自两件事叠加：
1. **独立遮罩窗口装不了 blur**：`UIVisualEffectView` 只模糊同一窗口内的内容；在 `windowLevel = alert + 1` 的独立窗口里没有可采样内容，只能渲出材质底色（白）。
2. **061 的圆角在祖先容器上**：effectView 自身是方形，祖先 `clipsToBounds` 对 effectView 的 backdrop 不生效，所以白材质呈方形，中间才是黑色圆描边。

**改法（按 REV1 顺序）**
1. 面板显示层（`_dim` + `_field` + `_funcPanel` + `_bar`，即整个 `BHGlassPanel`）不再放进独立遮罩窗口，改为加到宿主 Blued 的 **key window**：新增 `bhHostWindow`（L1054，前台 scene 的 keyWindow → `UIApplication.windows` 里 `isKeyWindow` → `keyWindow`），每次打开重新取，不缓存；`[hostWindow addSubview:_panel]`（L1087）。入口球窗口保持 56×56 独立窗口不动，面板期间 `hidden = YES`（L1091），关闭后恢复（L1104），避免 alert+1 盖住面板。
2. 圆角改回 `UIVisualEffectView` 自身：`effectView.layer.cornerRadius = cornerRadius; effectView.layer.masksToBounds = YES;`（L54–55）；删除 `_field` / `_circleView` / `_clip` / `_barClip` 上的 `cornerRadius + clipsToBounds`（当前文件已无这些祖先裁剪；`clipsToBounds` 只剩装饰容器 `decor`，它不包 effectView）。描边改为独立 `CAShapeLayer` 圆形路径（`addCircleBorder:`），阴影改 `shadowPath`，避免方形阴影。
3. tint 保留并同样圆角：浅色 38% 白 / 深色 22% 白；iOS 26+ 仍优先 `UIGlassEffect`，无则 `UIBlurEffect`（ultraThin）。
4. 兜底：`bhHostWindow` 取不到时 `gBHGlassPlainFallback = YES`，`BHAddGlass` 不再创建 effectView，只铺 30% 白 tint（普通 alpha 合成跨窗口可用），并把面板放回独立窗口铺满屏；保证至少是透的，不再交实心白。

### 1.3 子面板透明

- 子面板圆 `_circleView` 走同一套：effectView 自身圆角 + tint 圆角；祖先 `_circleView` 不再 `cornerRadius/clipsToBounds`；描边改 `CAShapeLayer` 圆路径，阴影 `shadowPath`。
- 功能小圆 `BHFuncButton`、分类球 `BHCategoryBall` 的 `_clip` 容器同样去掉圆角/裁剪；玻璃与 tint 各自圆角，黄色层 `_yellow` 自己 `cornerRadius + masksToBounds`。
- 子面板仍锚在被点球上（`convertPoint`，L719），弹出 0.6 → 1，未改。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 主面板在屏幕正中 | ⚠️ 未证实（待真机录屏） | 静态已证实：`_field.center = bounds 中心`（L466），不再使用入口球坐标 |
| 2. 真透明：两圆内可见模糊 Blued 列表，外围无白方块 | ⚠️ 未证实（待真机录屏） | 静态已证实：面板加到宿主 key window（L1087）；effectView 自身圆角（L54–55）；祖先无裁剪；tint 38%/22%。白方块的两条成因都已按 REV1 处理 |
| 3. 子面板锚在被点球上 | ⚠️ 未证实（待真机录屏） | 静态已证实：`convertPoint:_balls[idx].center toView:self`（L719）+ 夹紧，061 逻辑保留 |
| 4. 关闭分层未退化 | ✅ 已证实（静态） | `closeSubPanel`（L870）/`closeAll`（L900）/`handleBackgroundTap` 均在；`closePanel` 无引用；子面板 ✕/中心球/圆内空白 → closeSubPanel |
| 5. 12 开关门控未退化 | ✅ 已证实 | `Tweak.xm` SHA 未变（`5393c47c8f78…`），`BHSwitchEnabled` 仍 31 处 |
| 6. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` 变更 |
| 7. 编译无错误 | ✅ 已证实 | `make clean` 后全量重编：0 error / 0 warning（`grep -c 'warning:'` = 0） |

> 三项 UI 均需 Arue 真机录屏后才能改“已证实”；本轮只做静态核对。

---

## §3 未闭合项

1. **真机未测**：主面板居中、两圆真透明、子面板贴球都需录屏确认。
2. **iOS 26 `UIGlassEffect` 仍是优先路径**：若 glass 材质本身偏白，可能还需把大圆强制降级为 `UIBlurEffect`；本轮按任务书保留优先 glass。
3. **宿主 key window 切换**：面板打开期间若 App 切换 key window（少见），面板留在旧窗口；关闭后下次打开会重新取。
4. **tint 不随主题实时刷新**：创建时按 `userInterfaceStyle` 取 38%/22%，运行中切深浅色需重新打开面板。
5. **spring 冲过头为近似**：damping 0.55，未用关键帧精确锁 1.05。
6. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构。
7. 面板打开期间入口球窗口隐藏（避免 alert+1 盖住面板）；关闭后恢复，位置不变。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 32,460 B | `46bf4fef8b8db3c37fe85aedad08234c6adbf2492100b4b5185afcbab0fa9e40` |
| `builds/BluedHush.dylib` | 109,360 B | `b0c90251ba884742c55a547c96b338ca6eca3567fd00b55f691394e11837af75` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`8fbe639e5193c6aad568f13ab0cd7e23e513221a`（`bluedhush: panel centered + real transparency`）
- 源码 `BHOverlay.m` SHA-256 前 12：`b323f48ce68d`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
