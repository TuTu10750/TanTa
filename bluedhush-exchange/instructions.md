# 任务 072 · watchdog 开着面板也复活 + 三击 dump 结构性不可达（再修）

- task_id: 072 · build tag `072-20261207`
- 基线：Ai-TuTu 提交 `605b32b1`（071，BHOverlay.m 2226 行；注意：071 结果文件写 2219 行是笔误，实测 2226 行，SHA 前缀 `503486dcc591` 已核对无误）
- 结果文件：TanTa `bluedhush-exchange/results/task-072-watchdog-tripletap-rework.md`
- 编译：沙箱（Altare 新沙盒 sg-sgp04，`-j1`，release `DEBUG=0`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/`

## §0 前情（必读：071 两处都修偏了，证据在 Arue 15:46–15:47 的真机日志里）

Arue 测 071（`build=071-20261207`，日志 `BHOverlay-3820b592.log`，071 段 15:46:29–15:47:11）报：面板还是会自己打开一遍，三击文件还是一个没出。**日志证明两处都属实，且 071 的修法都没打中靶子：**

1. **自弹开不是“关了又复活”，是“开着也被 watchdog 复活”。** 071 加的 `_panelClosedByUser` + `_panelGen` 只防“用户关掉后复活”。但日志里 watchdog 全是在面板**开着**时开的火：15:46:33、15:46:38、15:46:39、15:47:02、15:47:03，五次 `verify: not renderable` → `watchdog: panel lost, recovering` → fallback（其中两次 `fallback also failed, restoring entry`，面板被 watchdog 自己关掉）。新加的 `watchdog: skipped (closed by user)` 在整份日志里出现 **0 次**——这道闸一次都没被触发过。规律：面板打开后 verify 先是 ok（+0.3s ok），约 1 秒后 verify 翻成 not renderable，watchdog 随即把它当成“丢了”重新 present 一遍——肉眼就是面板自己又打开一遍（fallback 分支还丢了玻璃，只剩纯色 tint）。
2. **三击结构上永远到不了 3。** 日志里 `ball tap count=1` 出现 5 次（15:46:31 / 36 / 41 / 46 / 15:47:00），一次 count=2 都没有，0 行 `dump:`。两层原因叠加：(a) Arue 的点按间隔约 5 秒，1.0 秒窗口本来就会清零；(b) **更根本的**——第 1 下点球就 `ballDoBounceAndOpen` 打开面板，入口球随即 `entry hidden` 藏起，第 2、3 下根本落不到球上（落在面板/屏幕上），计数永远到不了 3。071 把计数挪进 `ballTouchUpInside` + dump 前先收面板，没用，因为计数本身就拿不到第 2、3 下。**结论：只要“点球立刻开面板”还在，三击计数就不可能成立。**
3. **轨迹这轮修好了**（不用再动，只回归）：071 段 26 条 trail，vpeak 最高 1592（070 是 89109），录屏里不再有扇形黄线。球上点按记成球窗口局部坐标（如 from={25.66, 29.08}）是 071 `convertPoint:toView:window` 的预期行为——只要标记容器跟窗口一致就落在球上，录屏里没出现错位标记。

**去广仍不在本轮**：等 Arue 回传三个 `BHViewDump-*.txt` 后，073 再按真实类名做去广。本轮只修上面两件事。

**本次执行前必须重读本任务书全文。** 动手前先读 071 的 `verify` / `recheckPanelAfterDelay` / `watchdogPanel` / `ballTouchUpInside` / `ballDoBounceAndOpen`，定位根因写进结果文件。

## §1 watchdog：开着面板也不许复活

- 先定位：`verify` 到底判了什么，会在面板明明开着、visible 的情况下，打开后约 1 秒翻成 not renderable。把谓词逐项列进结果文件（窗口 key 状态？superview 链？renderable 标志？宿主重排？），写清哪一项翻的。
- 修法（二选一或组合，写清选了哪个、为什么）：
  - (a) 修 verify 谓词本身：开着的面板不许判丢（例如先判 `panel.superview != nil && panel.window != nil && !panel.hidden`，满足就直接算 ok，不走恢复）；
  - (b) watchdog 加确认：单次 verify 失败不恢复，连续两次失败（或 grace 期 2 秒内仍失败）才恢复；恢复前再确认一次面板确实不在屏上。
- **铁律**：watchdog 绝不 re-present 一个已经在屏上的面板；绝不在用户没关面板时把面板切到 fallback 分支（fallback 丢玻璃，肉眼可见）。
- 验收（日志为准）：面板打开后 10 秒内不许出现 `watchdog: panel lost, recovering`；`closed: ok` 之后不许出现任何 watchdog 行；面板打开后 verify 全程 ok。

## §2 三击 dump：改触发方式，不许再靠“点球计数”

- 现状已证不可达：**不许再修修补补留着“点球立刻开面板 + 事后计数”的结构**。必须改仲裁：
  - 首选方案：点球后**延迟开面板约 0.35 秒**做 tap 次数仲裁——窗口内累计 ≥3 下 → 直接 dump（面板一次都不开）；只有 1 下 → 窗口结束再开面板。每次点按记 `ball tap count=N`（N 必须能到 2、3）。
  - 备选（若首选会破坏手感，写清理由再换）：换一个与开面板不抢同一手势的触发（例如球上长按 1.5 秒出 dump，或面板内加一个小的 dump 按钮）。**不许选一个在真机上同样够不着的触发**；选备选必须在结果文件里写清“为什么这次够得着”。
- 触发放宽：三击窗口写清（建议 3 击落在 1.5 秒内都算，别让 Arue 掐秒表点）。
- dump 产出不变：`Documents/BHViewDump-<时间>.txt` + 日志一行 `dump: wrote …`。
- 验收：Arue 按“1 秒内连点三下”的自然速度点，Documents 里出现 BHViewDump 文件；日志里出现 `ball tap count=3` 与 `dump: wrote`；单下点球开面板的手感不变（只多 0.35 秒延迟）；按压/拖动路径未动。

## §3 回归

| 项 | 标准 |
|---|---|
| 3.1 面板 | 点球开面板、按压回弹、收起链路、分类球展开均未破坏 |
| 3.2 拖动 | 1:1 跟手、松手滑行未破坏；轨迹全程一条线，vpeak 合理（< 5000） |
| 3.3 日志 | 新 build tag `072-20261207` 写入，需真机日志确认 |

## §4 交付

- 代码推 Ai-TuTu `projects/bluedhush/`（预期只改 BHOverlay.m；若必须动别的文件，在结果文件里写清原因）。
- 结果文件写 TanTa `bluedhush-exchange/results/task-072-watchdog-tripletap-rework.md`，逐项对照 §1–§3 打勾，附两处根因分析（verify 谓词逐项结论 + 三击不可达的结构证明）、Ai-TuTu 提交 SHA、三件套大小与 SHA。
- 构建走沙箱，不走 GitHub Actions；编好后三件套归档 TanTa `bluedhush-exchange/builds/`（覆盖 071 的）。
