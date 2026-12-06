# 任务 049-ACTIVATION-UI — 激活码输入界面实现（本轮：只读定位后停止，待父侧确认文件范围）

- task_id: 049 · task_revision: 049-ACTIVATION-UI-REV2 · 类型：实现 + 编包（-58）——**本轮未改代码、未编译，按 §2.5 停在本轮允许文件清单之外**
- 执行锚点：执行时仓库 commit `e5d65e4067`（049-ACTIVATION-UI-REV2 任务书推送，2026-12-06T02:53:44Z = 10:53:44 +08）；结果引入 commit 见提交报告；**结束时间未核实**

## 0. 基线核对（逐项实测；含与任务书不符处，如实标注）

| 项 | 任务书 §0 所述 | 实测 | 结论 |
|---|---|---|---|
| 工程路径 | `/tmp/r2work/BluedHush` | 同 | 一致 |
| control | `5.19.4-57` | `5.19.4-57`，SHA-256 `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3` | 一致 |
| -57 trio | deb 114,318 B `a353d189…`／dylib 474,080 B `a2b4435c…`／plist 305 B `4f552146…` | 同（builds/ 已推版本，未改动） | 一致 |
| `HushSettingsPanel.m:194` 的 `// TODO: 激活 UI` | 存在 | **不存在**：该行实为 `- (void)searchBarTextDidEndEditing:` 空实现；全工程 `grep -rn 'TODO: 激活 UI'` = **0 命中** | **不符** |
| 谎称日志「已弹激活界面」 | 1 处 | **2 处**：`HushSettingsPanel.m:244` 与 `HushSettingsModels.m:534` | **不符（数量）** |
| 门禁 key 列表（7 键） | switch_virtual_location / switch_track / switch_physical_track / switch_track_instant / switch_device_fake / switch_device_empty / switch_license_bypass | `HushConfig.m` 的 `kHushNeedsActivationKeys` 与任务书**逐字一致**（另有 TODO：补齐其余 10 键） | 一致 |
| 校验路径 | 核心类 HushLicense；3 处状态写点 | 实测见 §1.2；`g_hushActivated` **在重建工程中不存在**（全工程 grep 0 命中），重建用 `bh.license.activated` + 已存码判定 | **名称不符（原版符号 vs 重建实现）** |
| 持久化键 | 以源码核实为准 | `bh.license.first_activated_at`（HushLicense.m:17）、`bh.license.activated`（:18）、已存激活码存于 `HushStoreKey()` 运行期解混淆键（:98/196/254）；旧草案 `hush.license.*` **0 命中** | 与「后期结论」一致，旧草案键名未采用 |

**源码基线 SHA-256（执行前记录）**

| 文件 | SHA-256 |
|---|---|
| `HushSettingsPanel.m` | `186a3684abf5a842a5d181e27f695629ed60c063a643c60028bae7b5e77be3dc` |
| `HushSettingsModels.m` | `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd` |
| `HushLicense.m` | `91b9382261eeea3c372e8e6570312c5ad755ac1e4327de0bae6e14fa6800d565` |
| `HushConfig.m` | `c3a8167644c8ba5c9665862885d3e2e53711bc35002b66b30e58570da64a65a0` |
| `control` | `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3` |
| `Modules/HushUnlock.m` | `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`（未改动） |

## 1. 只读定位结论（已证实 / 部分证实分开）

### 1.1 激活缺口与调用链归属（**已证实**）

- **实际开关路径在 `HushSettingsModels.m`**：`HushModuleDetailController`（`HushSettingsModels.m:458` 起）的 `- (void)hushToggleKey:(NSString *)key on:(BOOL)on cell:(HushSwitchCell *)cell`（约 527 行起）包含门禁判断与谎称日志：
  - `HushSettingsModels.m:532` `if (on && HushKeyNeedsActivation(key) && ![HushLicense isActivated]) {`
  - `HushSettingsModels.m:533` `[cell.sw setOn:NO animated:YES];`
  - `HushSettingsModels.m:534` `[HushLogger log:@"[Panel] %@ 需激活，已弹激活界面", key];` ← **实际生效的谎称日志**
- **`HushSettingsPanel.m` 的 `switchChanged:forKey:to:`（241 行）是死代码**：全工程 `grep -rn 'switchChanged:'` 仅 2 命中——定义处与本文件注释（`HushSettingsModels.m:788` 注释提及），**无任何调用点**；其 244 行的同一句日志不会被执行。
- **「已激活」行（InfoRow, type 3）**：`HushSettingsRows.inc:84`（隐私与特权/限制解放）与 `:100`（定位与追踪/授权）各一行，key 为空、sub 为「已激活 · 到期 …（可更换激活码）」；渲染在 `HushSettingsModels.m:571` 的 `if (it.rowType == 3)` 分支内（**即点击/展示逻辑也在 Models**）。

### 1.2 校验路径与状态写入（**已证实**）

| 项 | 实测 |
|---|---|
| 校验入口 | `+[HushLicense activateWithCode:error:]`（`HushLicense.m` 约 179 行起） |
| 前置解析 | `+parseCode:`（版本字节 1、长度 N+20、subject/tail/window/duration/sig） |
| 判定顺序 | `+failureReason:code:`：签名 → 设备 → window → duration（失败返回中文原因，**不写任何状态**） |
| 成功写入（既有代码） | `HushLicense.m:196` `[d setObject:code forKey:HushStoreKey()];`；`:197-198` 首次激活时间 `bh.license.first_activated_at`；`:199` `bh.license.activated = YES`；随后 `recheckRemoteAsync:` 异步复核 |
| 失败路径 | `:190-194` 先返回 NO（未触及任何写入） → **更换激活码失败时旧状态天然保持**（未先清除再校验），符合 §1.4 |
| 读取判定 | `+isActivated`（码可解析且签名/设备/时长通过 → YES；否则回落到 `bh.license.activated` 布尔） |
| 到期 | `+expiryTimestamp`（取 window 与 first+duration 的**较早者**，MIN，源码 TODO 标注未确认） |
| 状态清除点 | `clearActivation`（:254 起移除 HushStoreKey 与 activated）仅由吊销/到期路径调用 |

- 结论（**已证实**）：UI 只需调用 `+activateWithCode:error:` 并按**其真实返回值**刷新界面即可满足 §1.2「不自行写授权状态」；成功分支的写入确实发生在既有 `HushLicense` 代码内。

### 1.3 结论：**必须修改 `HushSettingsModels.m` 才能落地本轮要求**

- 需改点全部落在 `HushSettingsModels.m`：
  1. `hushToggleKey:on:cell:`（约 527–534）——未激活时改为**实际弹出激活 UI**（并消除谎称日志）；
  2. `cellForRow` 的 `rowType == 3` 分支（约 571）——「已激活」行点击 → 打开激活/更换 UI（两处「已激活」行共用同一渲染路径）。
- 该文件**不在任务书 §2.5 的默认允许清单**（默认：`HushSettingsPanel.m` + 激活 UI 新增文件 + `control`）。

**按 §2.5 规定，已在任何时候修改代码之前停止**（本轮**未改一行代码、未新增文件、未编译、未产包**），记录该文件基线 SHA-256：`59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd`，并请求父侧确认。

## 2. 待父侧确认（请求项，逐条）

1. **把 `HushSettingsModels.m` 加入并固定预期修改文件清单**（基线 SHA 如上）。用途限定为：未激活时打开激活 UI、修复谎称日志、`rowType==3` 行点击进入激活/更换界面；**不改门禁 key 列表、不改授权判断、不改开关状态逻辑、不改 -47、不改 HushUnlock**。
2. **是否需要新增文件 `HushActivationUI.h/.m`**（激活 UI 组件，供 Models 调用）——新增文件属于默认允许范围（「激活 UI 新增文件」），但**头文件需被 Models import**，故仍与第 1 项一并确认。
3. **`HushSettingsPanel.m` 的死代码 `switchChanged:forKey:to:`（241–254）如何处理**：可选 (a) 同步修复其日志并接同一入口（保持两处一致，但为死代码，改动无功能收益）；(b) 本轮不动，仅记录为死代码。默认建议 (b)。
4. 确认后本轮实现范围：激活 UI（输码框 + 确认按钮、已激活行更换入口、失败提示不泄露输入码）+ 谎称日志修复 + 编 `-58`（trio 暂存沙盒，不推 builds/）。

## 3. 未闭合项

- **本轮无代码产出**：未实现激活 UI、未修日志、未编 `-58`（按 §2.5 阻塞于文件范围确认）。
- 原版「已激活」行与定位组「授权」段是否共用同一组件：重建版两行由**同一 `rowType==3` 渲染路径**处理（可视为共用），但**原版是否共用未核实**（任务书 §0 第 8 项为截图转录，非代码证据）。
- `+expiryTimestamp` 取 MIN(window, first+duration) 属源码 TODO（未与原版逐行核对）→ 到期显示语义**部分证实**。
- 真机验收全部待 Arue（输码激活、6 门禁开关可拨且保持、已激活行到期显示、更换入口、失败码不解锁）。
- **本文件、日志、commit message 全程未出现任何激活码值**（无输入码、无持久化码值）。

## 4. HANDOFF §1 记录

> 停止报告（2026-12-06，依据 `results/task-049-activation-ui.md`）：049-ACTIVATION-UI **只读定位完成、未改代码未编译**——实测发现任务书基线两处不符：① `HushSettingsPanel.m:194` **无** `TODO: 激活 UI`（全工程 0 命中），② 谎称日志「已弹激活界面」实为 **2 处**（Panel:244 为**死代码**、`HushSettingsModels.m:534` 为**生效路径**）；「已激活」InfoRow 两行（rows inc:84/100）由 `HushSettingsModels.m:571` 的 `rowType==3` 渲染。**所有必改点都在 `HushSettingsModels.m`（基线 SHA `59e2dd41…`），该文件不在 §2.5 默认允许清单** → 按 §2.5 在任何修改前停止，请求父侧确认：把 `HushSettingsModels.m`（及可能新增的 `HushActivationUI.h/.m`）加入固定清单；并确认 Panel 死代码 `switchChanged:` 是否同步修。校验路径已摸清且满足约束：`+activateWithCode:error:` 成功时才写 `HushStoreKey()`/`bh.license.first_activated_at`/`bh.license.activated`，失败在写入前返回 NO（旧激活天然保留）；`g_hushActivated` 在重建工程不存在（用 `bh.license.activated`）。未出现任何激活码值。
