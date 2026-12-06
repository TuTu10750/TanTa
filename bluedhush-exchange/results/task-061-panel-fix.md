# task-061-panel-fix · 面板三修：液态玻璃透明 + 面板跟球走 + 子面板关闭回总面板

- task_id: 061 · task_revision: 061-PANEL-GLASS-FOLLOW-CLOSE
- 执行时间：2026-12-06 17:55–18:10 +0800
- 结论：只改 `BHOverlay.m`，沙盒编译通过（0 error / 0 warning）；三件套已覆盖 `bluedhush-exchange/builds/`；源码提交 `dcbb7b1db797fd9e60ffbbe015b5c131658b2635`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `6966810`（060 的 `b94226c` 之后仅 build log 前进）；7 个文件齐全；`Tweak.xm` 31 处 `BHSwitchEnabled` |
| 4. 设计稿 | ✅ | `reference/panel-design/panel-balls.html`（`55bfb3d`）在 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动范围：仅 `projects/bluedhush/BHOverlay.m`（+118 / −32 行）；`BHSettings.*`、`BHSettingsKeys.h`、`Tweak.xm`、`Makefile` 未动。
- `Tweak.xm` SHA-256 与 060 完全一致（`5393c47c8f78…`），31 处门控数量不变。

---

## §1 三项修法

### 1.1 液态玻璃透明

**原因判断**：060 里 `BHAddGlass` 对 `UIVisualEffectView` 自己设了 `layer.cornerRadius` + `clipsToBounds = YES`。UIVisualEffectView 被裁剪后会退化成不透明材质底，模糊失效，看起来就是实心白；再叠加 `SystemMaterial` 本身偏厚，所以整圆死白。

**改动（`BHOverlay.m`）**
- `BHBlurStyle`：`SystemMaterialLight/Dark` → `SystemUltraThinMaterialLight/Dark`（更薄、更透）。
- `BHAddGlass`（L29 起）：
  - 删除 `effectView.layer.cornerRadius` 与 `effectView.clipsToBounds`，圆角交给宿主容器裁剪（`_field` / `_circleView` / `_clip` / `_barClip` 都已 `clipsToBounds`）。
  - 在 effectView 之上插一层低透明度 tint：浅色 38% 白、深色 22% 白（`UIColor colorWithWhite:alpha:`），tag `0x424854`；不拦截触摸。
  - iOS 26+ 仍优先 `UIGlassEffect`（运行时 `NSClassFromString` 检测），无则 `UIBlurEffect`，与 060 逻辑一致。
- `BHFuncButton` 新增 `_clip` 裁剪容器（原来直接 `BHAddGlass(self)`，圆角没裁，玻璃是方形）；`layoutSubviews` 同步圆角。
- 底部条新增 `_barClip` 裁剪容器（`_bar` 保留硬阴影，不裁剪；玻璃在 `_barClip` 里裁圆角）；`buildBarForGroup` 与 `refreshBar` 同步 `_barClip` 宽度。
- 圆上不再有任何 `UIColor.white` / `alpha = 1` 的填充；`_field`、`_circleView`、`_funcPanel`、`_bar` 背景均为 clear。

### 1.2 面板跟球走

**原因判断**：060 的 `openGroupAtIndex:` 直接拿 `_balls[idx].center`（这是 `_field` 内部坐标）当 `self` 坐标用，而 `_field` 中心原本固定在屏幕中央，所以子面板总是跑到屏幕上方/中间；主面板也没有用入口球位置。

**改动**
- `BHGlassPanel` 的 `present` 改为 `presentFromPoint:(CGPoint)point`（L439）：
  - 水晶球区域中心 = 入口球中心 `point`，按半径 170 + 8pt 边距夹紧在屏内；屏幕过小时退回居中。
  - 展开动画从 0.6 缩放，spring damping 0.55（有轻微冲过头再回落）。
- `openGroupAtIndex:`（L699）：
  - 子面板位置改用 `CGPoint bc = [_field convertPoint:_balls[idx].center toView:self];`，把球心从 field 坐标换算到遮罩坐标；
  - 子面板圆心 = 换算后的球心，按 140pt 半径 + 8pt 边距夹紧；底部给横条留 184pt 余量，保证不出屏；
  - 弹出动画同样 0.6 → 1、spring 0.55，transform-origin 在圆心（即球点）。
- 冻结：新增 `_frozenIndex`；`openGroupAtIndex:` 设 `_frozenIndex = idx`；`tick:` 里跳过被冻球的位移/速度更新（L566），球对球轻推也跳过（L608）。关闭子面板时解冻并给随机弹开速度。

### 1.3 关闭分层

**原因判断**：060 只有一个 `closePanel`，子面板的 ✕ / 中心球 / 空白处全调它，直接把整个遮罩收掉。

**改动**
- 拆成三个入口（L842 起）：
  - `handleBackgroundTap`：有子面板 → `closeSubPanel`；无子面板 → `closeAll`。
  - `closeSubPanel`：只收子面板——140ms 缩到 0.5 + 淡出，移除 `_funcPanel`，被点球随机方向 184–520pt/s 弹开、果冻；`_field`、4 颗球、遮罩全部保留；`_openGroup = -1`。
  - `closeAll`：收整个遮罩——子面板/水晶球/遮罩一起 160ms 缩退淡出，invalidate display link，移除面板并回调入口球窗口缩回。
- 路由：
  - 遮罩空白、`fieldBg` 空白 → `handleBackgroundTap`；
  - 子面板圆空白、中心分类球、横条 ✕ → `closeSubPanel`；
  - 新增总面板右上角 28pt 黄色 ✕（L496）→ `closeAll`。
- 子面板打开期间点遮罩空白，只会回总面板，不会连总面板一起关。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 玻璃透明：圆内可见模糊 Blued 列表 | ⚠️ 未证实（待真机录屏） | 静态已证实：两个圆都是 `UIVisualEffectView`（ultraThin / UIGlassEffect）+ 38% 白 tint，effectView 不再自裁剪，圆内无实心填充。真机效果需 Arue 录屏确认 |
| 2. 跟球：子面板中心 = 被点球中心；主面板从入口球展开 | ⚠️ 未证实（待真机录屏） | 静态已证实：field→self 坐标换算 + 夹紧；`presentFromPoint:` 用入口球坐标；被点球冻结。录屏需确认视觉位置 |
| 3. 关闭分层：关子面板回总面板；关总面板只剩入口球 | ⚠️ 未证实（待真机录屏） | 静态已证实：✕/中心球/子面板空白 → `closeSubPanel`；遮罩空白/总面板 ✕ → `closeAll`；`closePanel` 已无引用（grep 0） |
| 4. 回归：12 开关门控未动 | ✅ 已证实 | `Tweak.xm` SHA 未变（`5393c47c8f78…`），`BHSwitchEnabled` 仍 31 处 |
| 5. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` 变更；未碰 `BHSettings.*`、`Tweak.xm`、LiveContainer、其他项目 |
| 6. 编译无错误 | ✅ 已证实 | `make clean` 后全量重编：0 error / 0 warning（`grep -c 'warning:'` = 0） |

> 三项 UI 修复均为静态核对；按任务书要求，真机录屏由 Arue 侧完成后再补“已证实”。

---

## §3 未闭合项

1. **真机未测**：三项均需 Arue 录屏确认（玻璃透出列表、子面板贴球、关闭分层）。
2. **iOS 26 `UIGlassEffect` 仍是优先路径**：如果真机上 glass 材质本身偏白，可能还需要把大圆强制降级为 `UIBlurEffect`；本轮按任务书保留“有 glass 则用”。
3. **tint 不随主题实时刷新**：tint 在创建时按 `userInterfaceStyle` 取 38%/22%，运行中切深浅色不会自动改（下次打开面板会按新主题）。
4. **冲过头 1.05 为 spring 近似**：用 damping 0.55 的 spring 实现，未用关键帧精确锁 1.05。
5. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构，Actions 可出 fat。
6. 主面板从入口球展开时，如果入口球贴边，水晶球中心会被夹紧，视觉上不完全等于球心（任务书允许 clamp）。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 31,582 B | `96779896a110565855d1a1f7bf32b74d650ed60d254cc96c75bd48b7ee21dee2` |
| `builds/BluedHush.dylib` | 109,344 B | `0de134a650cfdb5034136cf22628198ebcd4801259682e9774c1232ae8c1e04e` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`dcbb7b1db797fd9e60ffbbe015b5c131658b2635`（`bluedhush: panel glass + follow ball + close hierarchy fix`）
- 源码 `BHOverlay.m` SHA-256 前 12：`960b8d701f2b`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
- dylib 仍导出 `BHSwitchEnabled` 与 `BHOverlay` / `BHGlassPanel` 类（Mach-O arm64）。
