# 任务 071 · 轨迹线优化 + 关面板后自弹开修复 + 三击 dump 触发修复

- task_id: 071 · build tag `071-20261207`
- 基线：Ai-TuTu 提交 `af352df4`（070 的 tip，BHOverlay.m 2164 行，含滑行限幅 0.10；注意：Arue 手上那版 070 成品实际是按 `7ffac9bbfe` 编的 0.05，本轮以 tip 为底子，两边自然统一）
- 结果文件：TanTa `bluedhush-exchange/results/task-071-trail-reopen-tripletap.md`
- 编译：沙箱（Altare 新沙盒 sg-sgp04，`-j1`，release `DEBUG=0`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/`

## §0 前情（必读，证据都在 Arue 15:16–15:17 的真机日志里）

Arue 测 070（`build=070-20261207`，日志 `BHOverlay-9f68cd6a.log`，809 行）报了三个问题，**全部属实，日志都对得上**：

1. **拖动时轨迹线乱成一团**：录屏里每次拖动都拖出一大把平行黄线。日志里轨迹坐标约是屏幕坐标的 **2 倍**（手指在球上时 from 应约等于球心 (225, 503)，实际记成 (422, 980)），**22 个 from 点超出屏幕**（x>440 或 y>956，如 `滑动 from={480.86, 993.76} to={463.19, 1154.43}`），`vpeak` 最高 **89109**（不可能的速度）。069 那轮修的是标记容器原点，没修轨迹点本身的取点空间——取点还在错的空间里。
2. **关面板后自己又弹开一次**：日志 15:16:40 `closed: ok`（正常关掉），15:16:43 `watchdog: panel lost, recovering`——关掉 3 秒后 watchdog 自己把面板恢复了，随后 15:16:47–49 又出现 `verify: not renderable` → watchdog → `fallback also failed, restoring entry` 的循环。录屏里 17.6 秒关掉、18.6 秒功能球又自己冒出来，对得上。
3. **三击 dump 一次都没触发**：日志里 **0 行 `dump:`**。Arue 发来的三个 sqlite（Statistics / gciopdb / zxdatabase）不是 dump 文件——dump 根本没生成。怀疑：点按开面板走 UIControl，第一个 tap 落下就开面板了，三击永远等不到第三下，且 `if (_panel) return` 把 dump 挡在门外；也可能三击时限太严。先读代码定位，再动手。

**去广不在本轮**：等 Arue 回传三个 `BHViewDump-*.txt` 后，072 再按真实类名做去广。本轮只修上面三件事。

**本次执行前必须重读本任务书全文。** 动手前先读 070 的 `handlePan:` / `slideTick:` / 三击手势 / `close` / watchdog / `verify` 定时器，定位根因写进结果文件。

## §1 轨迹线优化

- 拖动时只画**一条**连续的线：手指路径画成一条实时更新的 polyline（或只在手指处画一个小圆点），**不许每帧新增一条线**；松手后整条线一起淡出（淡出时长不变）。
- 修取点坐标空间：轨迹 from/to 必须落在手指上（屏幕坐标，0–440 × 0–956），核对方法：拖动开始时 from 点与球心重合（误差 < 10pt）；`vpeak` 恢复合理值（手指速度，不许出现五位数）。
- 点按 / 按压 / 滑动的标记保留，同样必须落在手指点上（点按标记之前是对的，别改坏）。
- 轨迹开关（增强「轨迹」）关掉时，一条线都不画（现状核对）。

## §2 关面板后自弹开修复

- 主动关闭必须解除 watchdog 与 verify 定时器（或设一个「用户已关」标志，watchdog 见到就直接跳过）。
- watchdog 只恢复一种情况：**面板开着、却被宿主干掉了**（如宿主移除了宿主窗口内容）。用户主动关掉的面板，watchdog 不许碰。
- 验收：日志里 `closed: ok` 之后，不许再出现 `watchdog: panel lost, recovering` / `fallback also failed`，除非面板是被宿主干掉的（那种情况要另记一行说明原因）。
- 副嫌疑一并核对：关面板的那一下 tap（空白处点按）会不会同时触发入口球的 open（手势/事件双重触发）；如果是，一并修掉，写清结论。

## §3 三击 dump 触发修复

- 先定位 070 三击一次都没触发的根因（代码 + 070 日志对照），写进结果文件。
- 修手势仲裁：三击必须能赢过点按开面板（例如开面板等 tap 次数落定，或把 dump 触发改成不与开面板抢同一手势的办法——具体由你定，但**不许破坏点按开面板、按压、拖动的现有手感**）。
- 触发放宽：三击的间隔容限写清（建议 3 击落在 1.0 秒内都算），别让 Arue 掐着秒表点。
- 每次点入口球记一行日志（含 tap 计数与当前 panel 状态），方便下次直接对日志查触发。
- 验收：Arue 按流程三击后，Documents 里出现 `BHViewDump-<时间>.txt` 且日志有 `dump: wrote …` 一行（真机由 Arue 验；你静态核对触发链路完整）。

## §4 验收

| 项 | 标准 |
|---|---|
| 4.1 轨迹 | 拖动全程只有一条线（或一个点），不扇形、不平行成堆；from/to 落在手指上，误差 < 10pt；vpeak 合理；轨迹开关关闭时无任何线 |
| 4.2 自弹开 | 主动关闭后 watchdog 不再恢复面板；`closed: ok` 后无 `watchdog recovering` / `fallback also failed`；空白处点按不误触发 open |
| 4.3 三击 | 根因写清；三击能触发 dump 写文件 + 日志一行；点按/按压/拖动手感不变 |
| 4.4 回归 | 1:1 拖动、松手滑行、点球开面板、按压回弹、收起链路均未破坏；轨迹标记不动 |
| 4.5 日志验收 | 新 build tag `071-20261207` 写入，需真机日志确认 |

## §5 交付

- 代码推 Ai-TuTu `projects/bluedhush/`（预期只改 BHOverlay.m；若必须动别的文件，在结果文件里写清原因）。
- 结果文件写 TanTa `bluedhush-exchange/results/task-071-trail-reopen-tripletap.md`，逐项对照 §4 打勾，附三处根因分析、Ai-TuTu 提交 SHA、三件套大小与 SHA。
- 构建走沙箱，不走 GitHub Actions；编好后三件套归档 TanTa `bluedhush-exchange/builds/`（覆盖 070 的）。
