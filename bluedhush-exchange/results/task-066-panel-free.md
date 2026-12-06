# task-066-panel-free · 无大圈自由漂浮面板：删 340 圆盘，4 分类球全屏漂 + 弹出/收回全套动画

- task_id: 066 · task_revision: 066-PANEL-FREE
- 执行时间：2026-12-06 22:56–23:05 +0800
- 结论：`BHOverlay.m` 整体重构（+579 / −567 行，1561 行）：删掉 `_field`/`_circleView` 大圆盘，4 分类球改为宿主窗口直接子视图全屏自由漂，加弹出/收回/收回全部三套动画，入口球确认可见后隐藏、关面板弹回；沙盒编译 0 error / 0 warning；源码提交 `381584f124bd8d474dafca5cfd98a808135e5c9e`。

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. Theos + iPhoneOS16.5.sdk 可编译 | ✅ | `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` 成功 |
| 2. Ai-TuTu 可读可推 / TanTa 可推 | ✅ | 均 push 成功 |
| 3. 源码基线 | ✅ | 拉取到 `09c8e3b`（065 `5cbd00e` 之后仅 build log）；`BHOverlay.m` 1549 行 / SHA `e2d1df53d4d9…`；`Tweak.xm` SHA `5393c47c8f78…`、31 处门控，均与任务书一致 |
| 4. 设计稿 | ✅ | 本轮以任务书 §1.2 为准（mockup 数字已抄入）；旧 `panel-balls.html` 作废不再参照 |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码 |

- 本轮改动：仅 `projects/bluedhush/BHOverlay.m`。
- `Tweak.xm` SHA 未变（`5393c47c8f78…`），31 处门控未动。

---

## §1 修法

### 1.1 现状核对结论

| # | 项 | 结论 | 证据 |
|---|---|---|---|
| ① | 065 面板结构 | 340 宽大圆盘 `_field`/`_circleView` 装 4 球，子面板锚被点球；065 日志 `host chosen: UIWindow root=BluedBaseTabbarController` + `render: branch=host glass=UIGlassEffect` 已证明宿主窗口与玻璃都对，但录屏大圆盘仍白底黑边——**发白是圆盘自身填充/描边，不是 blur**；`off={-118,0}` 全程不变是圆盘贴边夹紧的结构性错位 | 065 源码 `presentAtPoint:`/`bhMoveFieldToPoint:`/`positionFuncPanelForGroup`；065 日志 |
| ② | 065 保留项 | `bhHostWindow`（不认 key、优先 tabbar root）、玻璃（UIGlassEffect 优先、tint 0.08/0.06、dim 0.05）、063 防死局（verify/0.3s/1s watchdog/退路 30% tint）、12 开关、日志落文件——本轮原样沿用 | 本轮代码 `bhHostWindow` L1390 起、`BHAddGlass`、`recheckPanelAfterDelay`/`watchdogPanel`/`abortPanelAndMaybeFallback` |
| ③ | 065 的 kick | `speed = 184 + intensity*336` + 指数阻尼，设计内；本轮收子面板沿用同式，速度区间放宽到 100–520（`100 + intensity*420`） | 本轮 `closeSubPanel` L1085 |

### 1.2 每项改了哪里（本轮 `BHOverlay.m` 行号）

**① 拆大圆盘，分类球全屏自由漂**
- 删除 `_field`/`_circleView`/`presentAtPoint:`/`bhMoveFieldToPoint:`/field 夹紧/field alpha 切换/退路居中分支；`grep _field\|_circleView\|_frozenIndex` 现在 **0 命中**。
- 4 分类球改为 `BHPanel`（宿主窗口或退路窗口的直接子视图）的子视图；初始落点按比例：消息 (0.18W,0.22H)、去广 (0.55W,0.16H)、特权 (0.30W,0.55H)、相册 (0.62W,0.62H)（`spotForIndex:`）。
- 漂移物理（`tick:` L640 起）：初速度 20–28px/s；碰边钳制 [28, W−28]×[28, H−28] 并速度分量取反；每帧 1% 概率旋转 ±0.45rad；超 base×1.5 指数阻尼；两两中心距 <62 各推开一半。
- 球 56×56，玻璃沿用 065（UIGlassEffect + 2.5 黑描边 + 右下 2px 黑影 + 左上高光），图标线条风（bubble.left/sparkles/crown/photo）+ 2 字名，无颜色。

**② 入口球：只拖不漂；点开后分类球从它位置弹出；确认可见后藏球**
- 入口球平时位置右缘（默认中心 (W−38, 0.42H+28)），保存的 `BHBallCenterX/Y` 优先；不自动漂移；`handlePan` 全套保留。
- 呼吸：`startBreathing` 1↔1.06、1.7s 自动往返（≈3.4s 周期）。
- 点入口球 → 4 球从入口球位置飞出：起始 = 入口球位置、缩放 0.35，飞向各自落点，`easeOutBack`（c=1.70158）0.55s，逐颗错开 60ms（`presentFromEntry` L612）。
- 藏球时机：`recheckPanelAfterDelay`（L1505）0.3s 验证通过后才 `hideEntry`（L1513）；失败/1s watchdog → `abortPanelAndMaybeFallback` → `restoreEntry`（L1547）。
- 退路：分类球进独立窗口 + 30% tint，入口球藏/现逻辑一致。

**③ 呼吸 + 速度挤压 + 果冻**
- 呼吸：每球 `1 + 0.045·sin(now·brSp+phase)`，brSp 1.2–1.8 随机、phase 随机。
- 速度挤压：`k = min(0.22, max(0, sp−base)/2000)`，rotate(th)·scale(1+k,1−0.7k)·rotate(−th)。
- 果冻：`jelly *= exp(−dt·2.0)`，附加 `1 + 0.1·jelly·sin(jellyT·14)`。

**④ 点分类球：停住变黄浮动，功能球 Q 弹围圈，横条挂下**
- 点球 → `openGroupAtIndex`（L880）：速度清零、`on=YES`（黄色渐变）、1.15× 放大、`bobX=sin(t·0.9)·6`/`bobY=sin(t·1.25)·9` 浮动；涟漪黄圈 1→2.1、550ms 淡出（`showRippleAt:`）。
- 功能球：48×48，从球心 0.25 缩放、alpha 0 起，`animateKeyframes` 72% 处超调 14%（translate −14%、缩放 1.14），落点 1.06（已开）/1.0（未开），520ms、逐颗 45ms、cubic-bezier(.34,1.56,.64,1) 近似；完成清起始态。
- 环布局：首颗 −90°、均匀分布；**半径去广 7 颗 110、其他 100**（L895）；位置钳制 [28, W−28]×[28, H−28]。
- 功能球样式：外圈+内点+2 字标签（`label.frame = dot.bounds`）；已开内点黄顶满（inset 2）+ bump。
- 横条：挂球下方（x 钳制 [8, W−bw−8]、y=min(cy+78, H−44)），分类全名 + n/m + 全开/全关 pill + ✕；滑入 0.28s；计数变化 label 弹 1.3→1。
- 别的球进 170px 圈被推开（`tick:` 内 `_openGroup` 分支）。
- 切球：旧球恢复随机 20–28px/s，旧环丢弃。

**⑤ 收子面板：球立刻弹飞，功能球追着吸回**
- `closeSubPanel`（L1085）：球立即受力（随机方向 100–520px/s）+ 果冻（jelly=intensity）+ 变回玻璃色（`on=NO`），不等功能球。
- 功能球进 `_closingButtons`，`tick:` 里每帧按 `k=1−exp(−dt·14)` 追 `_closingBall` 实时中心，缩放/alpha = clamp(距离/110, 0.15, 1)，<12px 移除；全部吸完清 `_closingSub`。
- 横条同步 0.28s 淡出；收回中功能球/横条 `userInteractionEnabled=NO` + `_closingSub` 守卫。
- 点分类球可立即重开：`openGroupAtIndex` 开头清 `_closingButtons`、`_ringGen++`。

**⑥ 收回全部：点空白处，4 球依次加速飞回入口球**
- `backgroundTapped`：有子面板 → `closeSubPanel`；无 → `closeAll`。
- `closeAll`（L1122）：4 球逐颗延迟 50ms、0.45s、`UIViewAnimationOptionCurveEaseIn` 飞回入口球位置、缩到 0.35、alpha 0；全部完成 → `notifyCloseAll`（L1169）→ `panelDidCloseAll` → `restoreEntry`（入口球弹回 0.4→1.08→0.96→1）。
- 收回中 `_closingAll` 锁所有点按；1s watchdog（L1160）兜底 `notifyCloseAll`，防卡死。

**⑦ 宿主窗口 + 玻璃 + tint**：`bhHostWindow`（L1390 起）沿用 065（不认 key、优先 tabbar root、否则 level 最低面积最大）；玻璃 UIGlassEffect 优先；tint 0.08/0.06、dim 0.05 未动；候选日志 + `host chosen` 行保留。

**⑧ 12 开关**：`BHKey*` 12 个全用（grep 12 个 key 全在）；读写走 `BHSettings`；Tweak.xm 31 处门控未动（SHA 未变）。

**⑨ 文字红线**：功能标签 `label.frame = dot.bounds`；去广 7 颗半径 110（弧距约 98.7px）；横条 label/pill/✕ 布局 `layoutBar` 不重叠；分类球 2 字名 y=0.48 居中。

**⑩ 日志**：`kBHBuildTag = 066-20261206`（L12）；`render:` 行保留；tick 行（L833）`tick# ball=… balls={…} open=… ring=… off=… subOff=…`（全屏幕坐标，无子面板时 ring/off/subOff=none）；写 `Documents/BHOverlay.log`。

### 1.3 日志路径与格式

- 路径：`/var/mobile/Containers/Data/Application/<Blued UUID>/Documents/BHOverlay.log`（Filza 直接看）。
- `build=066-20261206`；`render: branch=host glass=UIGlassEffect …`（三次点按都应为 host/glass）；`host chosen: … root=BluedBaseTabbarController …`；`entry hidden (panel verified)`；`tick# … ball=… balls={…} open=… ring=… off=… subOff=…`；`closeAll watchdog fired`（若触发）。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 无大圆盘，4 球全屏漂，两球推开 | ⚠️ 未证实（待真机录屏） | 静态：`_field`/`_circleView` 0 命中；球为窗口直接子视图，碰边钳制 + 两两推开 |
| 2. 弹出动画：4 球从右边小球带回弹飞出，入口球随后消失 | ⚠️ 未证实（待真机录屏） | 静态：`presentFromEntry` easeOutBack 0.55s 错开 60ms；0.3s 验证后 `hideEntry` |
| 3. 点开子面板：变黄放大浮动、功能球 Q 弹围圈、横条、别球推开 170 | ⚠️ 未证实（待真机录屏） | 静态：`openGroupAtIndex` + `showRippleAt` + keyframe 超调 + 半径 110/100 + 170 推开 |
| 4. 收子面板：同帧球弹飞、功能球追着吸回、横条淡出、变玻璃色 | ⚠️ 未证实（待真机录屏） | 静态：`closeSubPanel` 立即给速度 + `_closingButtons` 每帧追 |
| 5. 收回全部：4 球依次加速飞回、小球弹回、中途点按无反应 | ⚠️ 未证实（待真机录屏） | 静态：`closeAll` easeIn 逐颗 50ms + `notifyCloseAll` + `restoreEntry`；`_closingAll` 锁点按 |
| 6. 真玻璃：日志三次 `branch=host glass=UIGlassEffect`，球玻璃质感 | ⚠️ 未证实（待真机录屏+日志） | 静态：bhHostWindow 沿用 065；玻璃 UIGlassEffect 优先 |
| 7. 防死局不退化 | ✅ 已证实（静态逻辑） | verify/0.3s/1s watchdog/退路 30% tint/终态“分类球可见或入口球回来”全保留；收回全部另有 1s watchdog |
| 8. 12 开关门控未退化；入口球开面板前静止 | ✅ 已证实 | Tweak.xm SHA 未变、31 处；入口球无自动漂移（仅拖动） |
| 9. 日志落文件 build=066 + tick 行（off/subOff 在） | ⚠️ 未证实（待 Arue 翻沙盒） | 静态：build tag 066、tick 行含 off/subOff |
| 10. 未改 hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` |
| 11. 编译无错误 | ✅ 已证实 | clean 全量重编：0 error / 0 warning |

> 所有 UI 项需 Arue 真机录屏 + 沙盒日志确认；静态核对不算通过。

---

## §3 未闭合项

1. **真机未测**：无圆盘漂移、弹出/收回/收回全部三套动画、玻璃、日志都要录屏+日志确认。
2. **功能球 Q 弹超调用 UIView 关键帧近似**（72% 超调 14%），非逐帧物理；肉眼接近 mockup，未逐帧对齐。
3. **收回全部用 UIView 动画（easeIn）而非 CADisplayLink 逐帧**：4 球飞回是并发 UIView 动画 + 50ms 延迟；`_closingAll` 期间 `tick:` 直接 return（不再跑物理），完成靠动画 completion + 1s watchdog 双保险。
4. **`_closingBall` 追吸**：收子面板时被点球已脱离 `_openGroup`（置 -1），用 `_closingBall` 指针追；若同一帧又点开新球，`openGroupAtIndex` 会清 `_closingButtons` 并 `_ringGen++`，旧追吸停止。
5. **host 选中但玻璃仍灰**：若真机仍灰，下一轮可把球强制降级 `UIBlurEffect`（本轮按 065 保留 UIGlassEffect 优先）。
6. **沙盒仍只出 arm64 单架构**（llvm-lipo 不合并 arm64e）；仓库 Makefile 保留双架构。
7. **入口球呼吸用 CABasicAnimation autoreverse**，与分类球的 CADisplayLink 呼吸是两套机制（入口球不在面板里，没有 display link）。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` | 39,732 B | `635281122e1c2fef64a90ae79ecd5ab9658f0ce6e26a3abfabc92dd0fc187ea1` |
| `builds/BluedHush.dylib` | 127,472 B | `a77cd4e3e4ef4ef68ef20200a3efd099be6507d5d83ad833ebc3442945bc41a0` |
| `builds/BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`381584f124bd8d474dafca5cfd98a808135e5c9e`（`bluedhush: free-floating panel, no disc (066)`）
- 源码 `BHOverlay.m` SHA-256 前 12：`08abd8ddad01`
- deb 内 dylib 与 `builds/BluedHush.dylib` SHA 一致（已校验）；deb 版本 1.0.0-1，rootless 路径不变。
