# 任务 049-ACTIVATION-UI-CONTINUE — 实现激活 UI + 修谎称日志 + 编 -58（trio 暂存沙盒，不推 builds/）

- task_id: 049 · task_revision: 049-ACTIVATION-UI-CONTINUE-REV1 · 类型：实现（改代码 + 编译 + 产包，trio 暂存沙盒）
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置触发：补证轮已于 11:48 阶段性通过（GPT 会话 24）。停止轮（11:01）与补证轮（11:27 补证结果 + 11:43 锚点更正）已闭合全部只读证据；本轮做实现：激活码输入 UI + 修谎称日志 + 编 -58。父侧四项确认（11:06 审查第⑥项通过）全部写入本任务书：(1) 把 `HushSettingsModels.m` 加入并固定预期修改文件清单；(2) 允许新增 `HushActivationUI.h/.m`；(3) Panel 死代码 `switchChanged:forKey:to:` 不动，仅记录为死代码；(4) 确认后实现范围：激活 UI + 谎称日志修复 + 编 -58（trio 暂存沙盒，不推 builds/）。
- 审查记录：本任务书 REV1 待 GPT 会话 24 窄审复核；批准后推。

## 0. 基线与证据（执行前逐项核对，任一项不符即停）

1. 源码基线 SHA-256（以停止轮 §0 表为准，执行前逐文件重核；任一文件 SHA 与下表不符即停并报告漂移，不得在漂移源码上实现）：
   - `HushLicense.m` `91b9382261eeea3c372e8e6570312c5ad755ac1e4327de0bae6e14fa6800d565`
   - `HushConfig.m` `c3a8167644c8ba5c9665862885d3e2e53711bc35002b66b30e58570da64a65a0`
   - `HushSettingsModels.m` `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd`
   - `HushSettingsPanel.m` `186a3684abf5a842a5d181e27f695629ed60c063a643c60028bae7b5e77be3dc`
   - `Modules/HushUnlock.m` `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`（未改动）
   - `control` `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3`（版本 5.19.4-57）
2. 已更正的基线（停止轮证实，本轮一律以此为准，不得用旧草案说法）：
   - `HushSettingsPanel.m:194` **无** `// TODO: 激活 UI`（全工程 grep 0 命中）；该行实际是 `- (void)searchBarTextDidEndEditing:`（空实现）。
   - 谎称日志「已弹激活界面」在 **2 处**：`HushSettingsPanel.m:244`（死代码，**本轮不动**）与 `HushSettingsModels.m:534`（生效路径，**本轮修复**）。
   - 生效的门禁路径在 `HushSettingsModels.m`：`HushModuleDetailController`（从 :458），`- hushToggleKey:on:cell:`（约 :527）：`:532` `if (on && HushKeyNeedsActivation(key) && ![HushLicense isActivated]) {`，`:533` 弹回 OFF，`:534` 谎称日志。Panel 的 `switchChanged:forKey:to:`（:241）是**死代码**——全工程 grep `switchChanged:` 仅 2 命中（定义 + Models:788 注释提及），无调用点；表述保持「静态未发现调用」，不扩大为运行时绝对证明。
   - 「已激活」行：`HushSettingsRows.inc:84`（隐私组）与 `:100`（定位组），key 为空，副标题「已激活 · 到期 …（可更换激活码）」；在 `HushSettingsModels.m:571` 的 `if (it.rowType == 3)` 分支渲染；两行在重建工程共用同一渲染路径。
3. 校验路径（停止轮证实，本轮只调用、不改写）：
   - 校验入口 `+[HushLicense activateWithCode:error:]`（`HushLicense.m` 约 179 行起）；`+parseCode:`（版本字节 1、长度 N+20、subject/tail/window/duration/sig）；`+failureReason:code:` 顺序 签名→设备→window→duration，失败返回中文原因且**不写任何状态**；成功在 :196–199 写状态（`[d setObject:code forKey:HushStoreKey()]`、`:197–198` `bh.license.first_activated_at`、`:199` `bh.license.activated = YES`），随后 `recheckRemoteAsync:`；失败路径 :190–194 先返回 NO，**换码失败天然保留旧激活**（不得另加先清除再校验的步骤）。
   - `+isActivated`：解析已存码并重验 sig/device/duration，否则回落 `bh.license.activated`。`+expiryTimestamp` = MIN(window, first+duration)——源码 TODO，**部分证实**，本轮不改到期语义。
   - `clearActivation`（:254，删 HushStoreKey + 写 activated=NO）只由吊销/过期路径调用；本轮不得在换码流程中调用它。
4. 键基线（补证轮证实，11:48 阶段性通过）：
   - `bh.license.code`（`HushStoreKey()`，混淆 `kObfStoreKey` 15B，XOR 0x5B，:34/:61/:66；读 :98/:164/:174，写 :196，清除 :254）；`bh.license.first_activated_at`（:17；读 :153/:163/:197，写 :198，**静态未发现清除位置**）；`bh.license.activated`（:18；读 :177，写 :199/:230/:255）；其他持久化授权键**无**。
   - `g_hushActivated` 是**原版符号**，重建工程不存在（grep 0 命中）；重建以 `bh.license.activated` + 已存码解析为准；**不得**把原版状态布局（全局字节、原版写点）当作本轮实现基线。
   - K1 逐键设备证据仍为「未找到」；本轮不得声称设备上该键确实不存在。
5. 门禁 key 列表（`HushConfig.m` 的 `kHushNeedsActivationKeys`，本轮**不得改动**）：7 个 key（switch_virtual_location、switch_track、switch_physical_track、switch_track_instant、switch_device_fake、switch_device_empty、switch_license_bypass）+ 一个 TODO（待补其余 10 个）——本轮不补。

## 1. 做（实现 + 编 -58；trio 暂存沙盒，不推 builds/）

1. 执行前重核 §0 第 1 项全部 6 项 SHA；一致才继续。
2. 新增 `HushActivationUI.h/.m`（允许新建的指定文件；`HushSettingsModels.m` 导入其头文件）：
   - 激活码输入 UI：输入框 + 确认按钮；已激活时「已激活」行（rowType==3，`HushSettingsRows.inc:84/:100`）点按进入**更换激活码** UI。
   - UI **不得自己写任何授权状态**；只调用既有校验入口 `+[HushLicense activateWithCode:error:]`，按其返回决定成功/失败提示。
   - 失败提示**不得泄露输入的激活码**（不回显、不记日志、不写进任何文件）。
   - 换码流程：直接调 `activateWithCode:error:`；失败时旧激活天然保留（§0 第 3 项）；**不得先清后验**。
3. `HushSettingsModels.m`（固定清单内，目的限定）：(a) 未激活时点门禁开关改为打开激活 UI（走新增的 `HushActivationUI`，不再只弹回）；(b) 修复 `:534` 的谎称日志（只修这一处）；(c) rowType==3 行点按进激活/更换 UI。**不得**改门禁 key 列表、不得改授权判定、不得改开关状态逻辑、不得碰 -47、不得改 `HushUnlock`。
4. `HushSettingsPanel.m`：**不动**。死代码 `switchChanged:forKey:to:`（:241–254）及其 `:244` 谎称日志保持原样，仅在结果文件记录为死代码。
5. `HushLicense.m`、`HushConfig.m`：**只读参考，不改**（不改校验逻辑、不改门禁列表、不改到期语义）。
6. 编 -58：`control` 版本 5.19.4-57→58；`make -j1 DEBUG=0`；trio（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`）暂存沙盒并记录绝对路径与 SHA-256；**不推 builds/**（builds 推送须另行 GPT 批准的机械 PUSH 轮）。
7. 核对：原停止轮结果文件与原补证结果文件均未改写。

## 2. 验收（静态 + 编包证据）

1. 新增 `HushActivationUI.h/.m` 存在；`HushSettingsModels.m` 导入其头文件。
2. `HushSettingsModels.m` 的 diff 限定在 §1 第 3 项的三件事（开激活 UI、修 `:534` 谎称日志、rowType==3 行点按）；无门禁列表/授权判定/开关状态逻辑改动。
3. `HushSettingsPanel.m` 未改动（SHA 仍为 `186a3684…`）；死代码 `switchChanged:forKey:to:` 仍在，结果文件记录为死代码（表述「静态未发现调用」）。
4. `HushLicense.m`、`HushConfig.m`、`Modules/HushUnlock.m` 未改动（SHA 与 §0 一致）。
5. 激活 UI 只调用 `+[HushLicense activateWithCode:error:]`，不直接写授权状态；失败提示不泄露输入的激活码；换码流程无先清后验。
6. 编 -58 成功（`make -j1 DEBUG=0`，记录完整编译输出尾段与警告数）；`control` 版本为 5.19.4-58；trio 在沙盒内，逐文件记录字节数与 SHA-256；未推 builds/。
7. 原停止轮结果文件与原补证结果文件未改写。

## 3. 回（results/task-049-activation-ui-continue.md）

- §0 基线核对表（§0 五项逐项是/否 + 证据指针；含 6 项 SHA 重核结果）。
- §1 实现记录（新增文件清单 + 逐文件 diff 摘要 + 关键代码片段原文；谎称日志修复前后对比；换码流程说明）。
- §2 验收表（§2 七项逐项是/否 + 证据指针；含编译输出尾段、trio 字节数与 SHA-256、沙盒绝对路径）。
- §3 未闭合项（真机验收全部待 Arue：输码激活、6 门禁开关可拨且保持、已激活行到期正确、更换入口、失败码不解锁；K1 逐键设备证据仍未找到；expiryTimestamp 仍为部分证实）。
- 每个结论分已证实/部分证实/未证实；事实与推断分开；不含任何激活码值。

## 4. 执行边界

- 实现范围限定为 §1 的事；不改门禁 key 列表、不改 HushLicense 校验逻辑、不改到期语义、不碰 -47、不改 HushUnlock、不推 builds/。
- 绝不抄录、绝不记录任何激活码的值（任务书、结果文件、日志、commit message、聊天记录中都不出现）；失败提示不泄露输入的激活码。
- 不做任何绕过/模拟激活的逻辑；只走正常激活路径（`+[HushLicense activateWithCode:error:]`）。
- 不推送原版 dylib 到公开仓库；不在任务结果中复制完整原版二进制、可直接重建的二进制内容或大段原版实现代码。
- 每个结论分已证实/部分证实/未证实；事实与推断分开；不把阶段性结论写成最终定稿。
- 不改写停止轮与补证轮结果文件。文件边界（分层，编译与产包的生成物不在禁止之列）：
  - (1) 允许新增指定结果文件 `results/task-049-activation-ui-continue.md`（**必须新建**）；
  - (2) 允许新增源码文件 `HushActivationUI.h/.m`；
  - (3) 允许修改固定清单中的 `HushSettingsModels.m` 和 `control`（control 只改版本 5.19.4-57→58），其他源文件按 §1 明确禁止修改；
  - (4) 允许编译产生的构建中间文件（`.theos` 等）及本轮指定的 trio（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`），trio 只能暂存于指定沙盒路径，不得推送 builds/；
  - (5) 除上述源码、结果文件、编译生成物和指定 trio 外，**不新增其他源码或仓库文件**；临时日志如需保存，须限定在沙盒内指定路径并注明用途。

## 5. 设计依据（本任务书的审查记录）

- 链路：停止轮 11:01（§2.5 正确停止，未改代码）→ 事后审查 11:06「需补做」（仅第⑤项键核实表）→ 补证轮 11:27（键表 K1–K4 + 逐项对照，K1 逐键设备证据未找到）→ 事后审查 11:34「需补做」（仅第⑨项执行锚点）→ 锚点更正轮 11:43（恰好两处改动）→ 事后审查 11:48「阶段性通过」（补证轮闭合；限定含义：不代表 K1 设备逐键证据已找到、到期语义已完全核实、激活 UI 已实现或真机已验收）。
- 父侧四项确认（11:06 审查第⑥项通过）：(1) 把 `HushSettingsModels.m`（基线 SHA `59e2dd41…`）加入并固定预期修改文件清单；(2) 允许新增 `HushActivationUI.h/.m`；(3) Panel 死代码 `switchChanged:forKey:to:` 不动，仅记录为死代码（表述保持「静态未发现调用」）；(4) 确认后实现范围：激活 UI + 谎称日志修复 + 编 -58（trio 暂存沙盒，不推 builds/）。
- 停止轮基线更正（已证实）：TODO 不存在；谎称日志 2 处（Panel:244 死代码、Models:534 生效路径）；g_hushActivated 为原版符号，重建以 bh.license.activated 为准。
- 审查：本任务书初审 11:52「需修改」1 项：§4 文件边界与编译、产包要求存在实质性歧义（「不新增任何文件」会把 trio 与 .theos 构建中间文件也禁掉）。REV1 已按 GPT 要求改为分层边界：(1) 允许新增指定结果文件；(2) 允许新增 HushActivationUI.h/.m；(3) 允许修改 Models.m 与 control（control 只改版本），其他源文件禁止修改；(4) 允许编译中间文件及指定 trio（trio 只暂存沙盒，不推 builds/）；(5) 除上述外不新增其他源码或仓库文件，临时日志须限定沙盒内指定路径并注明用途。其余 §0–§3、§5 不动。另注意：会话 24 页面底部已出现「上下文窗口已达上限」提示，后续审查可能需要开新会话 25（先带背景摘要）。
- HANDOFF 待办（父侧随本轮推送一并完成）：ANCHOR 轮 Minis 未更新 HANDOFF §1——§1 补证记录里的错误锚点 `8988258a` 待更正为 `0ea487f0`、新增锚点更正记录、恢复 3 行 compact 摘要（049-ACTIVATION-UI-REV2、-57 真机、055 链闭合）、新增 1 行 compact 摘要；GPT 11:48 已接受该处理方式。
