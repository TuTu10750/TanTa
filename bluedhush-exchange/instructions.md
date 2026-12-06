# 任务 048-055-IMPL1-PUSH — 推 -57 三件套到 builds/（机械推送）

- task_id: 048 · task_revision: 055-IMPL1-PUSH-REV2 · 类型：机械推送（未重编、未重签、未改源码、未做真机测试）
- 执行锚点：执行时仓库 commit（PUSH 任务书推送时填写）；结果引入 commit 见提交报告；**结束时间未核实**
- 依据：055-IMPL1-CORRECTION-2 窄审事后审查（GPT 会话 22，2026-12-06 09:11「阶段性通过」，3 项补做全闭合，批准 -57 按 DIRECT 8 行范围机械推送）；本任务书 REV2 已按会话 23 的 09:20 窄审「需修改」1 项新问题修订（REV1 的 4 项修订已全数通过）

## 0. 基线

- 沙盒源文件 `/tmp/im1.*`，与 055-IMPL1 结果（`1f1d4e29…a71a0fb`，9,283 B）§3 逐字节一致：

| 文件 | 实测大小 | 实测 SHA-256 | 与任务书 §0 一致 |
|---|---|---|---|
| im1.deb | 114,318 B | `a353d189215535a6224d4c5a1f09b22d08e7d7fb23f0269f30fb3e02d66068bb` | 待核 |
| im1.dylib | 474,080 B | `a2b4435c45346be1e6de7d4ca69b4421657e1a1b89956c9a4876e9cc8a448a3d` | 待核 |
| im1.plist | 305 B | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` | 待核 |

- plist 与 -56 基线 SHA 相同（`4f552146…`），已确认字节一致；默认值未改动符合本轮机械推送范围，未发现文件身份差异。（相同 SHA 只证明内容相同，不单独证明「未改动是有意的」；该解释合理，不是可疑信号。）

## 1. 执行步骤（推前核对 → 推送 → 推后重核，三次一致）

1. 推前核对：对沙盒 `/tmp/im1.deb`、`/tmp/im1.dylib`、`/tmp/im1.plist` 逐个 `sha256sum` + `stat`，与 §0 的大小和 SHA 逐项比对；同时核对重建工程绝对路径为 `/tmp/r2work/BluedHush`、其 `control` 版本字段为 `5.19.4-57`、其 `control` 的 SHA-256 与已锚定的 `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3` 一致。**任何一项不符（文件缺失、大小或 SHA 不同、路径或版本字段不符）→ 立即停止，不推送任何文件，不修改源码、不重编、不重新产包，只把实测值与不符项记入结果文件。**
2. 推送：把三件套拷到仓库 `builds/`，覆盖式命名为 `BluedHush.deb`、`BluedHush.dylib`、`BluedHush.plist`（不带版本号）。本轮允许触碰的文件只有以下 5 个：`builds/BluedHush.deb`、`builds/BluedHush.dylib`、`builds/BluedHush.plist`（三者均为覆盖）、`results/task-048-055-impl1-push.md`（新增本结果文件）、`bluedhush-exchange/HANDOFF.md`（仅更新 §1，措辞见 §3）；除此之外一律不得修改、删除或清理任何仓库文件。任务书文件本身（`bluedhush-exchange/instructions.md`）由父侧随任务书推送，不属本轮执行范围。
3. 推后重核：重新下载远端三件套再 `sha256sum` + `stat`，与 §0 逐字节一致，并记下每次引入的 commit 与服务器时间。
4. 结果文件：`results/task-048-055-impl1-push.md`，含推前核对表、每次引入 commit、服务器时间、推后重核表（格式照 054-IMPL2-PUSH 结果）。

## 2. `builds/` 现状

- 本轮只覆盖三个指定文件：`BluedHush.deb` 114,318 B、`BluedHush.dylib` 474,080 B、`BluedHush.plist` 305 B。
- 旧 -56 的同名三个文件将被覆盖；不删除、不清理 builds/ 其他文件。
- 未重编、未重签、未改包内文件、未改源码/行表/默认值。

## 3. HANDOFF §1 记录（措辞见本节，补记时填实际 SHA/commit）

> 推送（2026-12-06，依据本轮结果 `results/task-048-055-impl1-push.md`）：055-IMPL1-CORRECTION-2 已于 09:11 获 GPT「阶段性通过」（3 项补做全闭合；-57 三件套获准按 DIRECT 8 行范围机械推送），-57 三件套已覆盖推送 `builds/` 的三个指定文件（推送前后逐字节校验一致——`BluedHush.deb` 114,318 B SHA `a353d189…66068bb`、`BluedHush.dylib` 474,080 B SHA `a2b4435c…48a3d`、`BluedHush.plist` 305 B SHA `4f552146…eae968`）；旧 -56 的同名文件已被覆盖；本轮未删除、未清理 builds/ 其他文件。未改源码、未重编、未做真机测试。边界：15 行原版 orig slot 地址仍未证实，PARTIAL 7 行仍未接线；本轮「阶段性通过」仅确认补正证据与记录闭合，不等于真机验收通过。-57 待 Arue 真机测试（批量测试方向，攒够一批再一次测；本轮不单独测）。

## 4. 验收

1. 三件套推前与任务书 §0 逐项一致？**是**（3/3，否则停）。
2. 三个目标文件为最新 -57 且推前推后 SHA 一致？**是**（3/3）。
3. 推后重核与推前一致？**是**（3/3）。
4. HANDOFF §1 与结果文件已推送？**是**（随本文件同推）。

## 5. 冻结边界（不可逾越）

- 只按已批准的 DIRECT 8 行（#1/#5/#7/#10/#11/#12/#14/#15）实施范围编包推送；不把本轮证据补正说成新接线或运行时验证。
- 不碰授权门禁实现（HushLicense / g_hushActivated / 激活码），不写激活码值。
- 不改源码、不重编、不重签、不做真机测试；真机测试与回滚另行安排。
- 不得修改 HushUnlock 实现、orig-null guard、PARTIAL 计数逻辑、默认值 plist 或其他模块；不得删除或清理 builds/ 其他文件；本轮只允许覆盖指定的三个文件。
