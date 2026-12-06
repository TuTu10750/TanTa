# 任务 062 — 主面板回屏幕正中 + 真透明（找白底来源）（新搭建）

- task_id: 062 · task_revision: 062-PANEL-CENTER-GLASS · 类型：修 UI + 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 061 已交付并真机验证（Arue 2026-12-06 18:05 录屏反馈）：**玻璃仍不透明**（白底白块还在），且 061 的主面板位置理解错了——061 把主面板锚到入口球，Arue 要的是屏幕正中。本轮纠正这两点。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061 的先例）。
- 证据：Arue 真机录屏（18:05，13.7 秒，Blued 交友页）：主面板外围一圈实心白方块（约场域大小，方块内是黑圈水晶球）；子面板圆也是实心白（功能小圆与横条正常）；主面板不在屏幕正中。
- **062-REV1（父侧 2026-12-06 18:15 修正，执行前必读）**：初版 §1.2 的“找白底”前提是错的——父侧已拉取 Ai-TuTu 最新 BHOverlay.m（1063 行）全量 grep：窗口 backgroundColor clear（L962）、根视图 clear（L964）、_field/fieldBg/_funcPanel/circleBg/_bar 全部 clear，**没有任何不透明白底**。白方块的真因见新 §1.2（独立窗口装不了 blur），本轮不再重复审计，直接按根因修。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 061 提交 `dcbb7b1d`（BHOverlay.m 三修版）；拉取最新 main 核对这 7 个文件在，再动手。
4. 设计稿：Ai-TuTu `projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），玻璃与位置以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m，必要时动 BHOverlay.h 与 Tweak.xm 的窗口创建处；不动 BHSettings.* 与 Tweak.xm 的门控）

### 1.1 主面板回屏幕正中（纠正 061 的理解错误）

- 061 把主面板锚到入口球是错的。**主面板（水晶球区域）中心 = 屏幕中心**，从屏幕中心缩放展开（0.6→1，spring 轻微冲过头）；入口球位置不再决定主面板位置。
- 子面板仍按 061 的做法：锚在被点分类球上（`convertPoint` 从 field 坐标换算到遮罩坐标，夹紧在屏内），这一点 Arue 没改口，保留。

### 1.2 真透明——根因已定：独立窗口装不了 blur（REV1 修正，初版“找白底”作废）

- **根因（父侧已证实）**：父侧拉取 Ai-TuTu 最新 BHOverlay.m（1063 行）全量 grep——窗口 backgroundColor clear（L962）、根视图 clear（L964）、_field/fieldBg/_funcPanel/circleBg/_bar 全部 clear，**没有任何不透明白底**。白方块不是白底视图，是 UIVisualEffectView 在独立遮罩窗口里没有可模糊的内容，只能渲出材质底色（白）。
- **依据（已查 GitHub/Apple 文档，验过）**：
  - Apple UIVisualEffectView 文档：blur 只渲染宿主窗口内的内容；superview 上加 mask 会让 effect 失效；直接加在 effectView 自身的 mask 会被转发，是允许的；effectView 或其 superview 的 alpha < 1 会让效果不正确。
  - slavins-co/keep-in-touch `tasks/lessons.md`：独立 UIWindow（alert+1）盖得住系统弹窗，但装不了 UIVisualEffectView blur——blur 只采宿主窗口的内容；要真模糊就放同一窗口，独立窗口只适合不透明遮罩。
- **改法（按顺序做）**：
  1. 面板（_field + _funcPanel + _dim + _bar，整个 BHGlassPanel 的显示层）不再放在独立遮罩窗口里，改为加到宿主 Blued 的 key window 上。每次打开时重新取当前 key window（foreground scene 的 keyWindow，取不到则退回 `UIApplication.windows` 里 `isKeyWindow` 的那个；不要缓存）。入口球窗口不动（它不需要模糊，独立窗口没问题）。
  2. 圆角改回 effectView 自身：`UIVisualEffectView.layer.cornerRadius` + 自身 `masksToBounds`；删掉祖先容器（_field/_circleView/_clip/_barClip）上的 cornerRadius + clipsToBounds（祖先 mask 会让 effect 失效；061 把圆角移到容器上是反方向，作废）。tint（38%/22%）与 ultraThin 材质保留（iOS 26+ 优先 UIGlassEffect，无则 UIBlurEffect）。
  3. 兜底：如果同窗口方案走不通（key window 取不到或面板被宿主遮住），去掉 UIVisualEffectView，改用纯半透明 tint（白 30% 左右）——普通 alpha 合成跨窗口是通的，保证至少是透的。不要再交一个实心白的版本。
- 验证标准（写进结果）：真机录屏里，主面板圆与子面板圆内都能看到模糊的 Blued 列表内容（字与头像糊成一片但能认出是列表），外围没有白方块。

### 1.3 子面板透明

- 同 1.2 的修法：子面板圆也必须是透的（玻璃或半透明 tint），圆内能看到模糊的 Blued 列表；子面板仍锚在被点球上。

### 1.4 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: panel centered + real transparency`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-062-panel-center-glass.md`。

## 2. 验收

1. 主面板在屏幕正中（录屏核对；仍是锚在入口球即未通过）。
2. 真透明：主面板圆与子面板圆内可见模糊 Blued 列表，外围无白方块（录屏核对；仍是白块即未通过）。
3. 子面板锚在被点球上（录屏核对）。
4. 回归：关闭分层（061 已修：关子面板回总面板，关总面板只剩入口球）与 12 开关门控未退化（Tweak.xm SHA 未变，BHSwitchEnabled 仍 31 处）。
5. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
6. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-062-panel-center-glass.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：①主面板回正中改了哪里；②白底来源审计表（视图名 + 背景色 + 行号）与改法；③子面板透明改法。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；三项 UI 均需真机录屏描述）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的两件事（主面板回正中 + 真透明）；不动 BHSettings.* 与 Tweak.xm 的门控；不做真机测试（真机由 Arue 测）。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
