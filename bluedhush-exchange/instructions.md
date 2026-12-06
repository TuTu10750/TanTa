# 任务 061 — 面板三修：液态玻璃透明 + 面板跟球走 + 子面板关闭回总面板（新搭建）

- task_id: 061 · task_revision: 061-PANEL-GLASS-FOLLOW-CLOSE · 类型：修 UI + 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 060 已交付并真机验证（Arue 2026-12-06 17:42 录屏反馈）：入口球正常，12 开关正常；只面板 UI 有三处不对。本轮只修这三处，不动开关逻辑与 hook 门控。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060 的先例）。
- 证据：Arue 真机录屏（17.8 秒，Blued 交友页）：主面板圆与子面板圆都是实心不透明白色；子面板固定在屏幕上方，不在被点球的位置；关子面板后整个遮罩都没了，只剩入口球。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 060 提交 `b94226c5`（BHSettings.h/.m、BHSettingsKeys.h、BHOverlay.h/.m、Tweak.xm 31 处门控、Makefile）；拉取最新 main 核对这 7 个文件在，再动手。
4. 设计稿：Ai-TuTu `projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），玻璃与跟球行为以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m，必要时动 BHOverlay.h；不动 BHSettings.* 与 Tweak.xm 的门控）

### 1.1 液态玻璃透明（主面板圆与子面板圆都不许实心白）

- 问题：现在两个圆都是实心不透明白色填充，Blued 界面完全透不过来。
- 改法：圆的背景改成真正的 `UIVisualEffectView`（`UIBlurEffect`；iOS 26+ 有 `UIGlassEffect` 则用，无则降级普通磨砂，与 060 的检测逻辑一致），上面再叠一层低透明度 tint（约 40% 白；浅色下深线、深色下浅线，跟随主题动态色），**去掉纯白不透明填充**（`UIColor.white` / `alpha = 1` 的背景一律不得出现在圆上）。
- 保留：2.5pt 描边、左上高光、底部内阴影、硬阴影可留（不许用实心填充冒充玻璃）。
- 遮罩本身的黑 0.18  dim 可保留（060 的做法），但圆内必须透出模糊的 Blued 界面。
- 验证标准（写进结果）：真机录屏里，圆圈内能看到模糊的 Blued 列表内容（字与头像糊成一片但能认出是列表），不是一片死白。

### 1.2 面板跟球走（子面板从被点球的位置展开，主面板从入口球展开）

- 问题：子面板固定在屏幕上方中央，与被点的分类球没关系；主面板也固定居中，不从入口球展开。
- 改法：
  - 点分类球瞬间，取该球中心，换算到遮罩坐标系，**子面板中心 = 球中心**（屏幕内夹紧 clamp，不得出屏）；弹出动画从球点缩放出来（transform-origin 在球点，0.6→1 带一点冲过头到 1.05 再回落，与设计稿一致）。
  - 点入口球打开总面板时，水晶球区域中心 = 入口球中心（同样夹紧在屏幕内），从球点展开。
  - 子面板打开期间，被点的分类球定住不动（不漂移），子面板锚定在球点；其余球可继续漂。
- 验证标准：录屏里子面板出现在被点球的位置（球在面板中央放大），不是屏幕上方固定位置。

### 1.3 关闭分层（关子面板回总面板，关总面板才回入口球）

- 问题：关子面板（✕ / 中心球）后整个遮罩都没了，只剩入口球；正常应该是回到总面板。
- 改法：把关闭拆成两个函数——`closeSubPanel`（只收子面板：子面板 140ms 缩回球里 + 球随机方向弹开，总面板与 4 颗球保持打开）与 `closeAll`（收整个遮罩回入口球）。
  - 子面板的 ✕、中心分类球、子面板空白处，一律调 `closeSubPanel`，**禁止调 `closeAll`**。
  - 总面板的关闭（遮罩空白处、总面板 ✕）才调 `closeAll`。
  - 子面板打开时，点遮罩空白处（子面板圆之外的区域）= 关闭子面板回总面板，不是关闭全部；只有总面板打开且无子面板时，点空白处才关闭全部。
- 验证标准：关子面板后总面板还在（4 颗球可见，可再点另一分类）；关总面板后只剩入口球。

### 1.4 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: panel glass + follow ball + close hierarchy fix`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-061-panel-fix.md`。

## 2. 验收

1. 玻璃透明：真机录屏，两个圆内可见模糊的 Blued 列表（已证实/未证实 + 录屏描述）。
2. 跟球：子面板中心 = 被点球中心（录屏核对）；主面板从入口球展开。
3. 关闭分层：关子面板 → 回总面板（4 球可见）；关总面板 → 只剩入口球；逐项录屏核对。
4. 回归：12 开关仍正常（门控未动；静态核对 BHSwitchEnabled 调用点数量不变）。
5. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
6. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-061-panel-fix.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 三项修法（每项改了哪个文件/哪几行 + 关键实现点）。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；三项均需真机录屏描述）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的三件事；不动 BHSettings.* 与 Tweak.xm 的门控；不做真机测试（真机由 Arue 测）。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
