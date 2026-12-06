# 任务 063 — 面板点了没反应（062 回归：宿主 key window 方案打不开面板）（新搭建）

- task_id: 063 · task_revision: 063-PANEL-NOT-SHOWING · 类型：修 UI（回归）+ 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 062 已交付并真机验证失败（Arue 2026-12-06 19:49 录屏反馈）：**面板彻底不显示**——比 061 的白底更糟，是回归。061 时面板至少能打开（白底圆圈），062 连开都开不出来。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061/062 的先例）。
- 证据：Arue 真机录屏（19:49，9.5 秒，Blued 交友页）。父侧逐帧抽查（1 fps）：t≈1–3s 小球沿屏幕右侧漂移（漂移动画正常，球在右缘略被裁切）；t≈4s 帧小球已消失，之后到 t≈9s 结束全程无面板；其间他滑动列表，列表正常滚动，面板一直没出来。点按时刻是推断：Arue 自述约 4–5 秒点下小球，帧证据是小球在 t≈3s 帧还在、t≈4s 帧已无——点按发生在 3–5 秒之间，面板在点按后从未出现。
- 062 改了什么（父侧已核对 Ai-TuTu commit 8fbe639e 的 BHOverlay.m，SHA b323f48ce68d，1108 行）：主面板回屏幕正中（present L455，_field.center = bounds 中心 L466）；面板显示层从独立 overlay 窗口搬进宿主 key window（bhHostWindow L1054–1067，每次打开重取，不缓存；openPanel L1069–1094，[hostWindow addSubview:_panel] L1087；面板期间 gBHWindow.hidden = YES L1091）；圆角回 effectView 自身（L54–55）；描边 CAShapeLayer 圆路径（addCircleBorder:）；无 key window 时只铺 30% 白 tint（gBHGlassPlainFallback）；子面板仍锚在被点球上（convertPoint L719）；Tweak.xm 未动（SHA 5393c47c8f78…，BHSwitchEnabled 31 处）。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 062 提交 `8fbe639e`（BHOverlay.m SHA-256 `b323f48ce68d…`，1108 行）；拉取最新 main 核对这 7 个文件在，再动手。核对 Tweak.xm SHA-256 仍为 `5393c47c8f78…` 且 `BHSwitchEnabled` 仍 31 处——062 未动它，本轮也不动。
4. 设计稿：Ai-TuTu `projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），玻璃与位置以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m，必要时动 BHOverlay.h 与 Tweak.xm 的窗口创建处；不动 BHSettings.* 与 Tweak.xm 的门控）

### 1.1 根因排查清单（按优先级；执行时先读代码逐条核对是可能/排除，再动手修；结论写进结果 §1）

① **bhHostWindow 解析错了（头号嫌疑）**：Blued 是多 window / 多 scene 应用，062 的取法（foreground scene 里第一个 isKeyWindow → UIApplication.windows 里 isKeyWindow → 已废弃的 keyWindow）可能取到的不是可见主窗口。重点核三种子情况：(a) 取到自己的入口球窗口 gBHWindow——它是独立 UIWindow（level Alert+1，L981），一旦它在某个时刻成了 key window，bhHostWindow 就会把它返回，面板被加进 56×56 的小球窗口（_fieldSide = MIN(56−32, 340) = 24px），随后再执行 L1091 `gBHWindow.hidden = YES` 把球和面板一起藏掉——与录屏“一点小球就消失、面板从不出现”完全吻合；(b) 取到键盘、toast、后台 scene 的窗口；(c) 取到的窗口 bounds 为零或 hidden——这时 `_panel` frame 为零，present 里 `_fieldSide = MIN(宽−32, 340)` 会是负数，_field 与 _dim 都是零/负尺寸，什么都渲不出来。
② **面板加进 key window 后被宿主后加的视图盖住（z-order）**：062 只在 addSubview 当时在最上层，之后 Blued 加的视图（列表刷新、弹窗、键盘）可以盖住它；全程没有 bringSubviewToFront，也没有监听窗口变化。注意：这条解释不了“点按瞬间就没出现”，只能作并列嫌疑，不能当唯一根因。
③ **打开流程先藏球、无验证、无恢复（死局，代码已证实）**：openPanel 是先 `[hostWindow addSubview:_panel]`、`[_panel present]`，再无条件 `gBHWindow.hidden = YES`（L1091），全程不检查面板是不是真的可见；面板加失败（错窗口/零 frame/被盖）时球已经没了。更糟的是 `handleTap:` 开头 `if (_panel) return;`（L1049）——_panel 非空后此后一切点按都被吞掉；关闭路径只剩面板自己的 onClose → panelDidClose，而面板不可见，用户根本点不到。结果就是录屏里的状态：没球、没面板、没有任何办法恢复，只能杀进程。这是本轮必须修掉的结构缺陷，与根因 ①/②/④ 哪条成立无关。
④ **effectView / 面板视图 frame / hidden / alpha / superview 异常**：present（L455）里 _dim 初始 alpha 0 靠 0.34s 动画升到 1、_field 从 0.6 缩放展开；若 panel frame 为零（见 ①(c)），_fieldSide 为负；若动画没跑完或视图层级不对，面板同样不可见。核对 present 里所有 frame 是否都由 hostWindow.bounds 派生、_fieldSide 有无下限保护。
⑤ **无 key window 兜底分支走到死路**：bhHostWindow 返回 nil 时 fallback 复用 gBHWindow 全屏 + gBHGlassPlainFallback = YES（只铺 30% tint）；若这条路也失败（例如 gBHWindow 本身已不可用），openPanel 末尾 `if (!hostWindow) return;` 直接返回，没有任何后手；且 gBHGlassPlainFallback 是全局状态，panelDidClose 才清零，中途失败会残留。核对 fallback 每一步。

### 1.2 修复（按顺序做；修完每一条都要能在结果里说清改了哪里）

1. **打开时逐项打日志（日志是本轮的交付物之一，下一轮靠它定根因）**：用 NSLog，固定前缀 `[BHOverlay]`，点按打开时输出：候选窗口清单（foreground scene 每个 window 的 class、level、frame、isKeyWindow、hidden、rootViewController 的 class）+ 最终选中的 hostWindow（是不是 gBHWindow、bounds、hidden）+ `_panel` 的 frame / superview / alpha / hidden（addSubview 后、present 后、0.5 秒后各一次）+ 面板是不是 hostWindow 最上层子视图（index）+ 验证通过/失败及原因。日志格式写进结果 §1，Arue 真机复现后把日志贴回来，下一轮凭日志定根因，不再猜。
2. **bhHostWindow 绝不许返回自己的窗口**：显式排除 gBHWindow；候选窗口必须同时满足：非 hidden、bounds 尺寸与屏幕一致（宽高 > 0）、level 为 UIWindowLevelNormal、在前台 scene 内；有多个符合时选 level 最高且 frame 等于屏幕的那个。仍取不到时走第 5 条退路，不要拿可疑窗口硬上。
3. **面板必须加到 key window 最上层**：`[hostWindow addSubview:_panel]` 后立即 `[hostWindow bringSubviewToFront:_panel]`；present 完成后再 bring 一次；面板打开期间监听 `UIWindowDidBecomeKeyNotification` 与 `UISceneDidActivateNotification`，key window 变化时把面板移到新 key window 并重新置顶；宿主加新视图时面板不得被盖住。
4. **入口球窗口只有在面板确认可见后才隐藏；打开失败立即恢复小球**：openPanel 改成“验证后隐藏”——addSubview + present 后同步检查（panel.superview == hostWindow、panel.window == hostWindow、panel.frame 宽高 > 0、_field 宽高 > 0、面板是 hostWindow 最上层），0.3 秒后再复查一次；两项都通过才执行 `gBHWindow.hidden = YES`。任一项失败：立即拆掉面板（_panel = nil）、恢复 `gBHWindow.hidden = NO`、记日志、走第 5 条退路。`handleTap:` 的 `if (_panel) return;` 加防呆：如果 _panel 存在但 panel.window == nil 或 hidden 或 frame 为零，视为过期残留，先清掉再重新打开——点按永远不能被吞掉。
5. **退路（硬性要求）**：宿主窗口方案修不好时，回 061 的独立窗口方案但用半透明 tint 代替玻璃——面板放进独立 overlay 窗口（level Alert+1，全屏），gBHGlassPlainFallback = YES，不建 UIVisualEffectView，只铺 30% 白 tint（061 已证明独立窗口能打开面板；062 已证明纯 tint 是透的）。**面板能打开优先于玻璃效果，绝不允许再出现“点了没反应”**：一次点按的终态只许是两种——面板可见，或小球回来；绝不许没球也没面板。
6. **不动的东西**：主面板仍在屏幕正中（_field.center = bounds 中心）；子面板仍锚在被点球上（convertPoint L719）；关闭分层不变（closeSubPanel / closeAll / handleBackgroundTap，061 已修的“关子面板回主面板”不得退化）；Tweak.xm 与 31 处门控不动（SHA 须仍为 5393c47c8f78…）；不加新功能。

### 1.3 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: fix panel not showing (062 regression)`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-063-panel-not-showing.md`。

## 2. 验收

1. 点小球 → 主面板在屏幕正中出现（录屏核对；不出现即未通过）。
2. 透明：主面板圆与子面板圆内可见模糊的 Blued 列表，或至少是半透明 tint、外围无白方块（录屏核对；仍是实心白即未通过——但白与“打不开”相比，白是次要问题）。
3. 子面板锚在被点球上（录屏核对）。
4. 关闭分层：关子面板回主面板，关主面板小球回来（录屏核对；061 已修，不得退化）。
5. **防死局（本轮新增硬性验收）**：若面板因任何原因没能显示，小球必须自己回来（1 秒内），点按永远有回应——录屏里绝不许再出现“没球也没面板”的状态。
6. 回归：12 开关门控未退化（Tweak.xm SHA 未变，BHSwitchEnabled 仍 31 处）。
7. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
8. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-063-panel-not-showing.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：① §1.1 五条嫌疑逐条结论（代码核对：可能 / 排除 + 行号证据）；② 日志格式（前缀 `[BHOverlay]`，每条日志的字段，Arue 回贴日志后怎么读）；③ 验证后隐藏 / 置顶 / 监听 / 防呆 / 退路各改了哪里（文件 + 行号）。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；全部 UI 项均需真机录屏描述，静态核对不能算通过）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的一件事（修面板打不开 + 防死局）；不动 BHSettings.* 与 Tweak.xm 的门控；不做真机测试（真机由 Arue 测，日志由他贴回）。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
