# 任务 064 — 面板抛光：真透明 + 悬浮跟随 + 文字对齐 + 日志落文件（新搭建）

- task_id: 064 · task_revision: 064-PANEL-POLISH · 类型：修 UI（视觉四项）+ 沙盒编译 + 交付
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：任务 063 已交付并真机验证半通过（Arue 2026-12-06 20:24 录屏 29.9 秒）：死局修好了——面板能打开、小球能回来；但视觉四点不行。Arue 原话：①背景透明度不够；②面板没有悬浮——点了球球应该还是照样悬浮动态的，但是没有，所以面板跟着他一起禁止了；③文字错位；④日志没看到有新的（他目前没有电脑，只能翻 app 沙盒看有没有）。
- 审查记录：本任务书为新搭建任务的机械指令，父侧直接下发，不经过 GPT 审查（沿用 060/061/062/063 的先例）。
- 证据：Arue 真机录屏（20:24，29.9 秒，Blued 交友页）。父侧 2 fps 抽帧 + 逐帧看图核实：
  - t≈0–1s：入口小球在右缘，f001 与 f003 帧同位，基本不动。
  - t≈1–2s：球上移约 160px（f003→f005），速度远超设计漂移 20–28px/s，更像手指拖动/甩动，不能当成“自动漂移正常”的证据。
  - t≈3s：主面板打开（f007），入口球已到左上角半出屏；大圆是灰的、背后列表被压暗，字迹勉强透出来。
  - t≈3–4s：主面板内分类球位置分毫不差（f007 vs f009：消息/相册/特权/去广四球同位）——tick: 的漂移在真机上没有生效。
  - t≈6s：特权子面板打开（f013），主、子两个大圆重叠；SVIP/全开两个 ON 态功能钮的文字不在圆心（偏上）；中心特权黄球盖住主面板的相册球；下方横条与主面板圆边重叠；两圆都是灰的。
  - t≈25.7s：面板关掉，小球回到右缘继续漂移（父侧记录）。
- 063 代码基线（父侧已核对 Ai-TuTu commit 40363520 的 BHOverlay.m，SHA `baa0c710aa19…`，1337 行；Tweak.xm SHA `5393c47c8f78…`，BHSwitchEnabled 31 处，均未动）。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒有 Theos + iPhoneOS16.5.sdk，可编译（`make -j1`，禁止 -j2 及以上）。
2. Ai-TuTu 可读可推（`TuTu10750/Ai-TuTu`，分支 main）；TanTa 可推。
3. 当前源码基线：Ai-TuTu `projects/bluedhush/`，任务 063 提交 `40363520`（BHOverlay.m SHA-256 `baa0c710aa19…`，1337 行）；拉取最新 main 核对这 7 个文件在，再动手。核对 Tweak.xm SHA-256 仍为 `5393c47c8f78…` 且 `BHSwitchEnabled` 仍 31 处——063 未动它，本轮也不动。
4. 设计稿：Ai-TuTu `projects/bluedhush/reference/panel-design/panel-balls.html`（commit 55bfb3dc），玻璃与位置以它为准。
5. 绝对禁止的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip、任何真实激活码值。

## 1. 做（只改 BHOverlay.m 优先；不动 BHSettings.* 与 Tweak.xm 的门控；不加新功能）

### 1.1 现状核对（每项先读代码核对，再动手修；结论写进结果 §1）

① **透明（灰色是哪一层）**：`BHAddGlass`（L40–84）——effectView 在 index 0（iOS 26+ 优先 `UIGlassEffect` style 0，否则 `UIBlurEffect` SystemUltraThinMaterial），上面永远再盖一层白 tint 在 index 1（亮 0.38 / 暗 0.22，退路 0.30）；`_dim` 全屏黑 0.18（L480，动画升到 1.0）；装饰层高光白 0.50 + 底部黑 0.14（addFieldDecorations）；`_field` / `_circleView` 硬阴影 0.18；分类球、功能钮、横条各自调一次 `BHAddGlass`（同样结构）。先定位：本次渲染到底走的哪个分支（host 窗口 blur 还是 tint 退路），灰色里 tint / dim / 玻璃底色各占多少——逐层降 alpha 验证，不改结构，结论写进结果。
② **跟随（为什么不动）**：入口球没有任何自动漂移机制——setup 只定初始位置（L991）、pan 手势拖动（L1055–1074）、restore 恢复（L1099）；唯一的 drift timer 是主面板内部分类球的 `CADisplayLink` `tick:`（L552 创建，L598 循环，closeAll L940 invalidate），且只在面板打开期间存在；063 打开后藏球窗（`recheckPanelAfterDelay` L1251 `gBHWindow.hidden = YES`）；主面板固定屏幕正中（present L490）；`_frozenIndex`（L688 置位、L611/L653 跳过、L910/L927 清零）；`handlePan` 面板打开时直接 return（L1056）；`_velocities` 每次 present 重新随机（L522–528）。另：录屏证实分类球漂移未生效（f007 vs f009 同位），`tick:` 失效原因一并查（link 是否创建并跑在主 runloop、velocities 是否为零、present 是否走了另一条路径、`_link` 是否被提前 invalidate）。
③ **文字（错位点）**：`BHCategoryBall` label（init L249 `(0,27,w,17)`；layoutSubviews L287 `(0, side*0.48, side, 17)`，14pt Heavy）；`BHFuncButton` label（init L326 `_dot.bounds`；`setOn:` L342–350 改 `_dot.frame` 但不改 `_label.frame`；layoutSubviews L352–358 调 `setOn:` 也不同步 `_label.frame`——ON 态 dot 从 34 变 44，label 仍 34 锚在 (0,0)，文字偏上，SVIP/全开已在录屏证实）；中心球 64px；横条 `buildBarForGroup` L770–830 / `refreshBar` L860–880（sizeThatFits 定宽，`_bar.center (140, 309)`）；子面板位置 L743–748（锚被点球 +29y，夹紧 [148, W−148]×[148, H−184]）；主、子面板同时存在时主面板不避让，两圆重叠、文字压在一起。
④ **日志（为什么没新的）**：`BHLog`（L9–15）只 `NSLog`，不写文件；063 结果 §3 第 7 条已认“未写文件日志”。Arue 没有电脑，只能翻 app 沙盒。

### 1.2 修复

**① 真透明（先查清灰色是哪一层，只留细边框 + 轻微 blur）**
1. 先确认本次渲染分支并打日志（见 ④）：host blur 还是 fallback tint、用的 `UIGlassEffect` 还是 `UIBlurEffect`、tintAlpha / dimAlpha 各是多少。
2. `BHAddGlass` 里有 effectView 时，白 tint 0.38/0.22 → 0.06–0.10（效果不够再直接去掉 tint，只留 effectView + 2.5 细边框）；退路 tint 0.30 → 0.12–0.15；`_dim` 黑 0.18 → 0.05（仍压暗就去掉 `_dim`，只留面板自身）；装饰层高光 0.50 → 0.25、底部黑 0.14 → 0.06。分类球、功能钮、横条共用 `BHAddGlass`，改一处全生效，但要逐个核对视觉。
3. 不许把 effectView 或其 superview 的 alpha 改 < 1（M-001：alpha < 1 会坏 blur）；不许在祖先容器加 mask/clips（会坏 blur）。
4. 验收：录屏里圆内列表字迹清晰可读、圆外无灰块、列表不被压暗。

**② 悬浮跟随（设计改口：061 的“点中球冻住”作废）**
1. 删 `_frozenIndex`：L688 置位、L611/L653 跳过、L910/L927 清零全部删掉；分类球永远漂，点中也不冻。
2. 入口球补自动漂移：BHOverlay 侧常驻 `CADisplayLink`（或复用一个 link），初速度 20–28px/s 随机方向，碰屏幕边反弹（`clampCenter` 限位 + 速度反射）；面板打开/关闭不重建、不重置速度方向。分类球 `_velocities` 同样改为持久保存，present 不再重新随机（只在首次创建时随机一次）。
3. 面板跟随：面板打开期间，每帧把 `_panel.center` 更新为球心（`_ballCenter` 转 host 坐标，夹紧保证 280 圆不出屏：cx ∈ [150, W−150]，cy ∈ [150, H−150]）；子面板锚点每帧随 `_field` 内被点球重算（L743–748 的逻辑每帧跑一次）。面板打开动画仍从球心展开一次，之后跟随。
4. 不藏球：删 `recheckPanelAfterDelay` 里 `gBHWindow.hidden = YES`（L1251）及对应日志；面板打开期间球窗始终可见；`panelDidClose` / `closeAll` 不用恢复球窗（它一直可见），但 abort / 看门狗路径保留恢复逻辑（球窗万一被藏仍能回来）。
5. `handlePan`：面板打开时不再 return；拖动球时面板实时跟随；松手保存位置（现有 L1066–1072 不变）。
6. 点球关面板：`handleTap` 在 `_panel` 存在且非 stale 时，改为 `closeAll`（原来直接 return）；球在面板中心上方（Alert+1），点它能关面板。
7. 退路例外：fallback 路径（面板在 gBHWindow 全屏内）球停在 (28,28) 无意义位置，跟随不适用——退路里主面板保持屏幕正中（现状），并在结果里写明。
8. `tick:` 失效排查：按 §1.1② 所列逐条查，加节流日志（每 60 次打一次 ball0 center + velocity + panel center，进文件日志），下一轮凭日志定。
9. 验收：录屏里开面板后球和面板一起缓慢漂移；球始终可见；关面板后球继续漂、速度方向不断；分类球在主面板内持续漂移（前后两帧位置不同）。

**③ 文字对齐（逐项核对每个 label 的 frame）**
1. `BHFuncButton`：`setOn:` 与 `layoutSubviews` 里 `_label.frame` 始终等于 `_dot.frame`（居中），ON/OFF 都验证；字号 11 不变，文字在 dot 正中。
2. `BHCategoryBall`：label 在 `layoutSubviews` 里按 side 居中（现有 L287 基本对，核对 56px 与 64px 两档），文字不得压圆圈边、不超出圆。
3. 主、子面板同时出现：子面板打开时 `_field` 淡出到 alpha 0.12（关闭子面板恢复 1.0），只留子面板的圆与字可见；`_dim` 不变；横条随子面板走，不与主面板圆边重叠。
4. 横条：逐项核对（分类名 + n/m 已开 + 全开/全关 + ✕）的 frame（`buildBarForGroup` L820–830 / `refreshBar` L870–876），文字不裁切、不压按钮。
5. 验收：录屏里每个标签都落在自己圆圈正中、不压别的字；主、子面板不同时抢字；横条文字完整。

**④ 日志落文件（不用电脑、直接翻沙盒就能看到）**
1. `BHLog` 扩展：`NSLog` 照旧，同时追加写进 app 沙盒固定文件 **`Documents/BHOverlay.log`**；每行带时间戳 `[yyyy-MM-dd HH:mm:ss]`；启动（install/setup）时写一行版本/构建标识（静态常量 `kBHBuildTag`，本轮写 `064-20261206`）+ 一行文件路径；写失败时 `NSLog` 记一行并改写 `Library/Caches/BHOverlay.log`。
2. 文件大小控制：超过 200KB 时截断只留后 100KB（防止无限涨）。
3. 每次打开面板记一行渲染分支：`render: branch=host|fallback glass=UIGlassEffect|UIBlurEffect|none tintAlpha=%.2f dimAlpha=%.2f host=<class>` + 已有的 host chosen / verify 结果；`tick:` 节流日志每 60 次一次（ball0 center + velocity + panel center）。
4. 文件完整路径（写进结果 §1，Arue 按它找）：`<Blued 沙盒>/Documents/BHOverlay.log`，即 `/var/mobile/Containers/Data/Application/<Blued 的 UUID>/Documents/BHOverlay.log`，用 Filza / 巨魔沙盒浏览器直接看，不用电脑。
5. 验收：Arue 在沙盒里能找到该文件并看到当次打开的 render 行 + tap/verify 行；日志里能分清这次渲染走的分支（host blur 还是 tint 退路）。

### 1.3 编译与交付

- 沙盒 Theos：`make -j1 package DEBUG=0`（release）。产物 deb/dylib/plist。
- 编译失败：读日志修，同一错误最多修两轮；修不好如实报，不猜。构建产物不得进 Ai-TuTu。
- 三件套推到 TanTa `bluedhush-exchange/builds/`，覆盖写 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（不要带版本号后缀）。
- 改动的源码推回 Ai-TuTu `projects/bluedhush/`（git，main 分支；只改本项目文件；提交信息 `bluedhush: polish panel (064 transparency, float-follow, labels, file log)`）。
- 结果文件推到 TanTa `bluedhush-exchange/results/task-064-panel-polish.md`。

## 2. 验收

1. 真透明：主/子面板圆内列表字迹清晰可读、圆外无灰块、列表不被压暗（录屏核对；仍是灰的即未通过）。
2. 悬浮跟随：开面板后球和面板一起缓慢漂移，球始终可见；关面板后球继续漂、速度方向不断；分类球在主面板内持续漂移（录屏核对，前后两帧位置不同）。
3. 文字对齐：每个标签落在自己圆圈正中、不压别的字；主、子面板不同时抢字；横条文字完整（录屏核对）。
4. 日志落文件：沙盒 `Documents/BHOverlay.log` 存在且有当次 render 行 + tap/verify 行（Arue 翻沙盒核对；没有文件即未通过）。
5. **防死局不退化（063 硬性验收仍在）**：验证后不藏球、1s 看门狗、一次点按终态只许“面板可见”或“小球回来”——录屏里绝不许再出现“没球也没面板”的状态。
6. 回归：12 开关门控未退化（Tweak.xm SHA 未变，BHSwitchEnabled 仍 31 处）。
7. 未改动 fkj hook 的目标方法签名与替换逻辑；未碰原版 dylib、宿主 IPA、老师材料；未碰 LiveContainer 与其他项目。
8. 编译无错误（警告可留，列出数量）。

## 3. 回（results/task-064-panel-polish.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线核对结果（逐项）。
- §1 修法：① 四项现状核对结论（代码行号证据 + 渲染分支结论 + tick: 失效原因）；② 每项改了哪里（文件 + 行号）；③ 日志文件完整路径 + render 行格式 + Arue 怎么翻沙盒找。
- §2 验收逐项结论（已证实/未证实；未证实的写明原因；全部 UI 项均需真机录屏描述，静态核对不能算通过）。
- §3 未闭合项（如有）。
- §4 三件套 SHA + 大小 + Ai-TuTu 提交 SHA。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只做本任务书的四件事（真透明 + 悬浮跟随 + 文字对齐 + 日志落文件）；不动 BHSettings.* 与 Tweak.xm 的门控；不做真机测试（真机由 Arue 测，日志由他贴回）。
- 063 的防死局（验证、看门狗、终态只许“面板可见”或“小球回来”）不许回退；唯一改动是“验证后不藏球”（见 §1.2②第 4 条），球窗始终可见。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 新 UI 代码只用公开 UIKit API；不猜宿主私有 API；不 hook 除 Tweak.xm 已有目标外的宿主方法。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
