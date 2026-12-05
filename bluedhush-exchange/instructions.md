# 任务 048-054-IMPL2-PUSH — 推 -56 三件套到 builds/（机械推送）

- task_id: 048 · task_revision: 054-IMPL2-PUSH · 类型：机械推送（只核对 SHA、只覆盖 builds/ 三件套；不重编、不重签、不改源码、不做真机测试）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**
- 结果文件：`results/task-048-054-impl2-push.md`（执行完立即推 GitHub 并报内容 SHA-256）
- 依据：054-IMPL2 事后审查（GPT 会话 16，2026-12-05 16:29，「阶段性通过」，-56 三件套获准机械推送）；054-IMPL2 结果 `results/task-048-054-impl2.md`（内容 SHA-256 `f2384771cb46831afe1b06e8b2ae55dcc36c6d38dcad05f50b9a164a7f572b9c`，引入 commit `8398858d`）
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-054-IMPL2-PUSH，推 -56 三件套到 builds/；(2) 结果文件 `results/task-048-054-impl2-push.md`，边界为机械推送；(3) 三条铁规则——先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

## 0. 推送前核对（必须逐文件通过，否则立即停并报告）

沙盒 `/tmp/impl2_out/` 中三件套的大小与 SHA-256，必须与 054-IMPL2 结果 §3 **逐字节一致**：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 113,342 B | `3b35a56cd6781b12a11444644b1b739f13ed9ecd25df018c708d2f2366dd1097` |
| `BluedHush.dylib` | 474,000 B | `fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9` |
| `BluedHush.plist` | 305 B | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |

任一文件大小或 SHA 不一致 → **立即停止，不得推送**，在结果文件中如实记录不一致项与实测值。

## 1. 推送步骤

1. 核对 §0 三件套（`sha256sum` + `wc -c`），记录实测值。
2. 将三件套覆盖复制到仓库 `bluedhush-exchange/builds/`（只覆盖同名三件套；`builds/` 只留最新一份，旧 -55 内容被覆盖，无版本号残留）。
3. 推送 `builds/` 三件套（逐文件提交，记录各文件 commit）。
4. 推送后重新下载远端三件套，再核对 SHA-256 与 §0 一致（推送前核对 + 推送后重核，两次核对均记录）。
5. 更新 HANDOFF §1（见 §3 措辞，逐字填入实际 SHA/commit），随结果文件同推。

**禁止**：重编、重新签名、改包内文件、改源码、改行表、改默认值。**#121 地址勘误**（054-IMPL2 结果 §1 #121 OFF 路「0x14d578 ldr」应为「0x14d574 ldr」，与 SVGA §1.3 源证据一致；orig 槽 0x299528、调用路径与行为结论不受影响；不要求重新接线或重新编包）**只记入 HANDOFF §1**，不改写结果文件，不借本次推送扩大任何源码改动。

## 2. 结果文件 `results/task-048-054-impl2-push.md` 必须包含

- §0 基线（执行时仓库 commit、§0 核对实测值）。
- §1 推送记录：三件套逐文件推送前 SHA、推送 commit、推送后重核 SHA（三次一致）。
- §2 `builds/` 现状：仅 -56 三件套，旧 -55 已覆盖。
- §3 HANDOFF §1 记录（见 §3，逐字填入实际 SHA/commit 后由 Minis 或父侧补记）。

## 3. HANDOFF §1 正式记录（逐字措辞，SHA/commit 以实际推送回填）

> 推送（2026-12-05，依据本轮结果 `results/task-048-054-impl2-push.md`，内容 SHA-256 与结果引入 commit **以 HANDOFF §1 补记与本轮提交报告为准**）：054-IMPL2 已于 16:29 获 GPT「阶段性通过」（六问全过；-56 三件套获准机械推送），-56 三件套已覆盖推送 `builds/`（推送前后逐字节校验一致——`BluedHush.deb` 113,342 B SHA `3b35a56c…dd1097`、`BluedHush.dylib` 474,000 B SHA `fa1b694f…48a9`、`BluedHush.plist` 305 B SHA `4f552146…eae968`）；`builds/` 仅此 3 个覆盖式文件、旧 -55 内容已被覆盖。未改源码、未重编、未做真机测试。非阻断性勘误：054-IMPL2 结果 §1 #121 OFF 路「0x14d578 ldr」应为「0x14d574 ldr」（与 SVGA §1.3 源证据一致），orig 槽与行为结论不受影响，记入本条，不改写结果文件。-56 待 Arue 真机测试（批量测试方向，攒够一批再一次测；本轮不单独测）。

## 4. revision

task_id: 048 · task_revision: 054-IMPL2-PUSH
