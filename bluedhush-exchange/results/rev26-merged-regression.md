# rev26-merged-regression — 真机回归清单（074R26M1）

状态：**未执行**（本轮无设备，由 Arue 按 instructions.md §17 执行）。每条含判据与失败处置。

## 0. 安装与首行

| # | 步骤 | 通过判据 | 失败处置 |
|---|---|---|---|
| 0.1 | 从当前 REV24 覆盖装，不卸 FLEXTest | 安装成功、App 能起 | 装不上先查签名/路径 |
| 0.2 | 装好先导日志，看首行 | `probe log boot build=074R26M1 base=7e111ecf4def33cf7abbe83417a17dba6eac83cf injected=1` | **不是就停**（§17.1） |
| 0.3 | 看安装块 | CHAT-FIX-A1..A5 全 `installed=1`；CITY-GATE / NEARBY-HEADER 探针 `installed=1`（076 无该方法或无 setter 的记 `installed=0`+原因，不算失败） | 有 `installed=0` 但编码不符 → 按 §9(1)(2) 停该条 |

## 1. CITY-GATE

| # | 检查 | 通过判据 |
|---|---|---|
| 1.1 | 身边页正常 | 无白屏、无卡顿、无闪退 |
| 1.2 | 同城页正常 | 能进、能出、tab 正常 |
| 1.3 | 左右分页正常 | 左滑/右滑行为与装探针前一致 |
| 1.4 | `_disableScroll` 没有被写入 | 日志里 `disableScroll=` 只出现读值，从未出现我方写值（我方无写代码） |
| 1.5 | contentOffset.x 没有被探针钳制 | `1b` 行 x 序列自然（0 → 中间值 → 目标值），无“突然卡在某个值” |
| 1.6 | tab 数据没有变化 | 同城 tab 数量/顺序与装前一致 |

## 2. NEARBY-HEADER

| # | 检查 | 通过判据 |
|---|---|---|
| 2.1 | 白块保持宿主原始行为 | header 高度仍 277（稳态）、首 cell y 仍 277.0、contentSize 不变 |
| 2.2 | 刷新正常 | 下拉刷新 2 次成功，`refresh event=1` 出现 2 次 |
| 2.3 | 场景匹配 cell hidden 状态不变 | `H1-CARD willDisplay/cellForRow` 行里 `hidden=1` 与装前一致 |
| 2.4 | 同城分页正常 | 同 1.2/1.3 |
| 2.5 | 导航栏联动正常 | 滚动时吸顶栏行为与装前一致 |
| 2.6 | H-PROD 三态齐全 | A/B/C 各至少 2 行 H-PROD 链（§5.4） |
| 2.7 | H-APPLY 有记录 | `bd_setFrame` 行至少 2 条，且带 caller0..2 |

## 3. 全局回归

| # | 检查 | 通过判据 |
|---|---|---|
| 3.1 | CHAT-FIX-A1..A5 保持 | 聊天页冷启动前 2 秒无闪、无白卡 |
| 3.2 | D1 sessionName 区分键保持 | 会话行日志 `kind=` 仍能区分会话（含小蓝情报局） |
| 3.3 | FLEX 融合保持 | 点“调试”球能起 FLEX，中文仍在 |
| 3.4 | crash = 0 | 全程无闪退、无 jetsam |
| 3.5 | 无死锁 | 主线程无卡死 |
| 3.6 | 无可见卡顿 | 滚动 60fps 观感与装前一致 |
| 3.7 | 关闭探针后宿主行为恢复 | 重装干净 REV22 后白块/聊天/同城行为回到基线 |

## 4. 测后处置

1. 测完重装干净 **REV22**（三件套在 `~/workspace/your_files/`）。
2. 闪退回滚 REV22；REV22 有问题再回 REV17。
3. **禁装**：REV19、REV18、REV16、REV14、REV12、REV10、REV9（REV21 已作废）。
4. 日志全量导出（不要 8 秒就导），重点 `probe CITY-GATE` / `probe NEARBY-HEADER` / `[BHChatFix]` 三类行。

## 5. 本轮自检（沙箱侧已完成）

| 项 | 结果 |
|---|---|
| 构建 EXIT=0，0 error | ✓ |
| dylib arm64 单架构 | ✓ |
| 三件套大小与 SHA-256 全列 | ✓（见 build-manifest） |
| 结果文件首行含 tag `REV26-MERGED-PROBE-REV1` | ✓（主结果文件） |
| 修法代码 0 行 | ✓（禁改扫描，见 build-manifest §5） |
| diff 范围 | ✓（build-manifest §6） |
