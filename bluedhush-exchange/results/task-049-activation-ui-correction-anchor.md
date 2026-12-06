# 任务 049-ACTIVATION-UI-CORRECTION — 键核实逐项对照表（只读补证）

- task_id: 049 · task_revision: 049-ACTIVATION-UI-CORRECTION-REV1 · 类型：只读补证（未改代码、未编译、未产包、未新增其他文件）
- 执行锚点：执行时仓库 commit `0ea487f0`（任务书推送，2026-12-06T03:22:39Z = 11:22:39 +08）；结果引入 commit `21a22a73`（2026-12-06T03:27:45Z = 11:27:45 +08）；执行发生于 03:22:39Z–03:27:45Z 区间内（以任务书推送 commit 与结果引入 commit 为界，**非**精确执行时间点）；**结束时间未核实**
- 只补键核实表；未改写停止轮结果文件；未出现任何激活码值。

## 0. 基线核对（逐项实测）

| # | 项 | 实测 | 结论 |
|---|---|---|---|
| 1 | 停止轮结果 `results/task-049-activation-ui.md` | 9,634 B / 内容 SHA-256 `ffb0a70d0cd565cbba6bd4c2d1718c29485f0b4f029a0bf5521621cd1eb554ae`（未改写） | ✔ 一致 |
| 2 | `HushLicense.m` | `91b9382261eeea3c372e8e6570312c5ad755ac1e4327de0bae6e14fa6800d565` | ✔ 一致 |
| 3 | `HushConfig.m` | `c3a8167644c8ba5c9665862885d3e2e53711bc35002b66b30e58570da64a65a0` | ✔ 一致 |
| 4 | `HushSettingsModels.m` | `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd` | ✔ 一致 |
| 5 | `HushSettingsPanel.m` | `186a3684abf5a842a5d181e27f695629ed60c063a643c60028bae7b5e77be3dc` | ✔ 一致 |
| 6 | `control` | `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3`（`5.19.4-57`） | ✔ 一致 |
| 7 | `Modules/HushUnlock.m` | `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`（未改动） | ✔ 一致 |

- 源码基线无漂移，继续补证。

## 1. 键核实逐项对照表（源码 `HushLicense.m`；只记键名与位置，不含任何码值）

### 1.1 键表（原样，逐键一行）

| # | 持久化键（NSUserDefaults key） | 用途 | 读取位置（行号） | 写入位置（行号） | 清除位置（行号） |
|---|---|---|---|---|---|
| K1 | **`bh.license.code`**（源码为混淆形态：`kObfStoreKey` 15 字节，`HushLicense.m:34`；`HushStoreKey()` 以 **XOR 0x5B** 解混淆，函数在 `:61`，解混淆循环在 `:66`；解出明文即 `bh.license.code`） | 保存已激活的激活码原文（供 `storedCode`/`isActivated` 解析与到期计算） | `:98`（`storedCode` → `objectForKey:HushStoreKey()`）；`:164`（`expiryTimestamp` 内 `storedCode`）；`:174`（`isActivated` 内 `storedCode`） | `:196`（`activateWithCode:error:` 成功后 `setObject:code forKey:HushStoreKey()`） | `:254`（`clearActivation` → `removeObjectForKey:HushStoreKey()`） |
| K2 | **`bh.license.first_activated_at`**（键常量声明 `:17`） | 记录首次激活时间（秒，epoch），用于 `duration` 计算与到期判定 | `:153`（`withinUsageDuration` → `doubleForKey:`）；`:163`（`expiryTimestamp` → `doubleForKey:`）；`:197`（`activateWithCode:` 内 `doubleForKey: == 0` 判首次） | `:198`（`setDouble:now forKey:`，仅在首次为 0 时写入） | **静态未发现清除位置**（`clearActivation` 只删 K1 与写 K3，未移除本键） |
| K3 | **`bh.license.activated`**（键常量声明 `:18`） | 布尔兜底激活标志（码不存在/无效时的回退判定，也是远程复核降级点） | `:177`（`isActivated` → `boolForKey:` 回退） | `:199`（成功 `setBool:YES`）；`:230`（远程复核「本地不可验」降级 `setBool:NO`）；`:255`（`clearActivation` → `setBool:NO`） | 同上 `:230`、`:255`（以写 NO 实现清除） |
| K4 | **其他持久化授权键** | **无**：全工程 `grep -rn 'bh\.license' --include=*.m --include=*.h .` 仅在 `HushLicense.m` 命中（17、18 两行声明及其使用处），其它文件 **0 命中**；旧草案键名 `hush.license.*` 全工程 **0 命中** | — | — | — |

### 1.2 与 -53 / -54 证据的逐项对应结论

| # | 键 | 对应证据（文件 + 记录行） | 结论 |
|---|---|---|---|
| K1 | `bh.license.code` | 仓库内**未找到**将「设备 plist `bh.license.code` NOT_PRESENT」写成记录的证据行（`results/` 无 -53/-54 真机结果文件；`HANDOFF.md` 内 `NOT_PRESENT` 仅出现于 048-IMG-C 的 `switch_image_save_menu` plist 记录，**与授权码键无关**）。相对可引用的记录：`HANDOFF.md:151`（-54 交付记录）只写「6 开关逐项根因闭合为 L3 授权门禁（kHushNeedsActivationKeys，**isActivated=NO**）」，未逐键给出本键的设备 plist 状态 | **未找到**（任务书 §0.4 所称「设备 plist … NOT_PRESENT」逐键证据在仓库内未定位到，**不推断补齐**）；与 `isActivated=NO` 的总体结论**不矛盾** |
| K2 | `bh.license.first_activated_at` | `HANDOFF.md:152`（-53 真机反馈，Arue 2026-12-04 20:57–20:59，4 张截图）：「定位授权行到期 **1970-01-01（epoch 0）**」 | **一致**（first=0 时 `expiryTimestamp` 走 `MIN(window, first+duration)` 必然给出 0/1970 显示，与 -53 实机一致） |
| K3 | `bh.license.activated` | `HANDOFF.md:151`：「6 开关逐项根因闭合为 L3 授权门禁（kHushNeedsActivationKeys，**isActivated=NO**）」；`HANDOFF.md:152` 的 9 个灰开关无法开启（同属激活门禁表现） | **一致**（`isActivated` 在码缺失时回落本布尔；未激活 → NO，门禁拦截与 -53/-54 实机表现吻合） |
| K4 | 其他键 | — | **无**（无其他授权键可对照） |

- 说明：K2 的「1970-01-01」在 -53 中被记录为**既有「已激活」行的显示值**（零值时间戳），与「未激活」并不矛盾：`isActivated` 为 NO 时仍可显示该行，仅仅是到期显示为零值；本轮**不**据此推断激活状态。

## 2. g_hushActivated 澄清

- `g_hushActivated` 是**原版 dylib 的全局符号**（原版证据：0x299f08 槽，3 处写点——初始化/激活成功/到期回锁）。
- 重建工程 **`grep -rn 'g_hushActivated' --include=*.m --include=*.h .` = 0 命中**：重建工程**不存在**该符号，激活状态以 `bh.license.activated` + `HushLicense isActivated`（已存码解析通过则 YES）为准。
- 后续 049 实现任务书**不得**把原版状态布局（全局字节、原版写点）当作重建工程的实现基线；只能走 `+activateWithCode:error:` 的既有返回与既有键写入。

## 3. 验收表

| # | 项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 键核实对照表存在、每键一行、字段齐全（用途/读/写/清除/行号） | **是** | §1.1（K1–K4，含行号；K2 清除写「静态未发现清除位置」） |
| 2 | 每行均有与 -53/-54 的逐项对应结论（引用文件+记录行），不一致已标记，无笼统结论 | **是** | §1.2（K1 记「未找到」，K2/K3 引用 `HANDOFF.md:152`/`:151`） |
| 3 | g_hushActivated 澄清已记录 | **是** | §2 |
| 4 | 停止轮结果文件未改写（SHA 仍 `ffb0a70d…`） | **是** | §0 第 1 项 |
| 5 | 无源码修改、除指定结果文件外无新增文件、无编译、无产包 | **是** | 本轮只读；仅新增本文件 |

## 4. 未闭合项

1. **K1 的逐键设备证据未找到**：仓库内无「设备 plist `bh.license.code` NOT_PRESENT」的原始记录行；该条只能以 `isActivated=NO` 的总体记录旁证（`HANDOFF.md:151`），**逐键结论维持「未找到」**。
2. -53/-54 真机结果文件未入库（`results/` 无 048-053/054 真机文件），故对应证据只能引用 `HANDOFF.md` 记录行。
3. `expiryTimestamp` 取 `MIN(window, first+duration)` 仍属源码 TODO（未与原版逐行核对）→ 到期语义**部分证实**。
4. 真机验收（输码激活、6 门禁开关可拨且保持、已激活行到期正确、更换入口、失败码不解锁）全部待 Arue。
5. 本文件、日志、commit message **未出现任何激活码值**；只记录键名与位置。

## 5. HANDOFF §1 记录

> 补证（2026-12-06，依据 `results/task-049-activation-ui-correction.md`）：049-ACTIVATION-UI-CORRECTION 只读补证完成——6 项源码基线 SHA 与停止轮 §0 全一致（停止轮结果文件未改写，SHA 仍 `ffb0a70d…`）。**键核实对照表**：K1 `bh.license.code`（混淆形态 `kObfStoreKey` 15B，XOR 0x5B，`HushLicense.m:34/61/66`；读 :98/:164/:174，写 :196，清除 :254）；K2 `bh.license.first_activated_at`（声明 :17；读 :153/:163/:197，写 :198，**静态未发现清除位置**）；K3 `bh.license.activated`（声明 :18；读 :177，写 :199，清除 :230/:255）；K4 其他授权键**无**（`bh.license` 全工程仅 HushLicense.m 命中，旧草案 `hush.license.*` 0 命中）。逐项对照 -53/-54：K2 与 `HANDOFF.md:152`「到期 1970-01-01（epoch 0）」**一致**；K3 与 `HANDOFF.md:151`「isActivated=NO」**一致**；**K1 逐键设备证据「未找到」**（仓库内无该 NOT_PRESENT 记录行，不推断补齐）。**g_hushActivated 澄清**：原版符号，重建工程 0 命中，以 `bh.license.activated`/`isActivated` 为准，后续实现不得把原版状态布局当基线。未改源码/未编译/未产包；无任何激活码值出现。

## 更正说明（执行锚点）

- 原结果文件 `results/task-049-activation-ui-correction.md`（8,952 B，内容 SHA-256 `0df57b02361ec12a590b8473784f4f8b3ea33d44211fdb4c703d6417fb03090d`，引入 commit `21a22a73`）头部所写 `8988258a90` 实为任务书文件 `bluedhush-exchange/instructions.md` 的 **blob SHA**（完整 `8988258a900c3759abcf838a04a5f6adf2c52a1f25e9299f6015b380f5d680df`），**不是**仓库 commit。
- 正确执行锚点：任务书推送 **commit `0ea487f0`**（2026-12-06T03:22:39Z = 11:22:39 +08）；结果引入 commit `21a22a73`（03:27:45Z = 11:27:45 +08）；执行时间以两 commit 为界的**区间**标注，不伪造精确时间点。
- 除本锚点行与本节外，全文与原文件**逐字节一致**，未重排版、未改任何结论。
