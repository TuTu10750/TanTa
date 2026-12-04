# 任务 048-R2-FIX1 — 修灰开关：备份行改 ActionRow + 6 开关逐项根因

- task_id: 048 · task_revision: R2-FIX1（REV1）· 类型：修复（真机反馈驱动）
- 执行：2026-12-04 21:16–21:20 · 沙盒 sg-sgp03 · 试包 **-54**
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到

---

## 0. 第 0 步备份（通过后才改代码）

| 项 | 结果 |
|---|---|
| Git HEAD | `83a18641fda05b44e022f916461e46e0189c4c65` |
| 工作区 | 干净（porcelain 0） |
| 远端一致性 | `origin/main` = `83a1864…`（fetch 后一致） |
| 基线源码包 | `project-sync/proj-R2.tar.gz`，SHA-256 `90a1b3d5e8800bcc651571e7a9dc475d15eab6bea3787898240aab96e4ce1e48`；39 文件 |
| 临时解压恢复 | 解压到 `/tmp/f1restore`，逐文件 SHA-256 与 `proj-R2-MANIFEST.txt` **diff 一致 → RESTORE_OK** |

### -53 基线保留（P1-8）

| 文件 | SHA-256 |
|---|---|
| `project-sync/baseline-53/BluedHush-53.deb` | `4a70213af76324f95c91f3edeec242764051a5991476dedaf2afaacb8d10db80`（110,924 B） |
| `project-sync/baseline-53/BluedHush-53.dylib` | `533bb3215590cff3a7a76a33db57c83c8ce71e88e68c4905e51af16c332fd2d8`（473,648 B） |
| `project-sync/baseline-53/BluedHush-53.plist` | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968`（305 B） |

---

## 1. 备份三行：行类型错误（已修复）

**根因（DIRECT）**：`docs/p1-panel-labels.md`「记录备份」段明确记录这三行原版是**操作**（备份 / 还原 / 查看按钮）；R2 因无 key 把它们渲染成置灰 SwitchRow（L1 灰显禁用，`sw.enabled=NO`）。

**修复**：`HushSettingsRows.inc` 三行 `type` 0→1（ActionRow），子面板渲染为 Disclosure 行，点击只弹「R2 占位：入口已接入，具体功能待后续任务实现」，**无任何备份/还原/删除副作用**，不写 SwitchRow 状态。三行不再计入分母/分子。

| 行 | 原类型 | 新类型 | 点击行为 |
|---|---|---|---|
| 备份聊天记录 | SwitchRow（无 key，灰） | ActionRow | 占位提示，无副作用 |
| 还原聊天记录 | SwitchRow（无 key，灰） | ActionRow | 占位提示，无副作用 |
| 管理备份 | SwitchRow（无 key，灰） | ActionRow | 占位提示，无副作用 |

修复后行表统计：**SwitchRow 109（全部有 key）/ ActionRow 29 / SelectorRow 2 / InfoRow 2 = 142 行**。

---

## 2. 六个开关：逐项全链路根因（L3 激活门禁）

### 2.1 共用证据（DIRECT）

- 六个 key **全部**在 `HushConfig.m` 的 `kHushNeedsActivationKeys`（7 键集合）中，逐字匹配：
  `switch_device_fake`、`switch_device_empty`、`switch_virtual_location`、`switch_track`、`switch_physical_track`、`switch_track_instant`。
- 当前真机 plist（`com.danlan.xiaolan.plist`，4,246 键，2026-12-04 21:14 读取）：
  - `bh.license.code` = **NOT_PRESENT**
  - `bh.license.activated` = **NOT_PRESENT**
  → `HushLicense storedCode` 为空、fallback flag 为 false → **`isActivated` = NO**（DIRECT；`HushStoreKey()` 反混淆为 `bh.license.code`）。
- 六行的 `keybound=1`、`key.length>0` → cell `sw.enabled=YES`，**不是 L1 灰显禁用**；触摸会触发回调。
- 回调链路：`switchChanged` → `hushToggleKey:` → 判断 `on && HushKeyNeedsActivation(key) && ![HushLicense isActivated]` → 命中 → `setOn:NO animated:YES` 并 return，**`setEnabled:forKey:` 从未被调用**。
- 因此故障层级统一为 **L3（门禁拒绝）**，不是 L2/L4/L5/L6。
- `HushKeyNeedsActivation` 与 License 语义未改（红线 P0-2）。

### 2.2 逐项证据表

| 开关 | key | UI 状态 | 激活门禁 | 授权状态 | 互斥 peer | isEnabled（当前） | 写入 | 持久化 | 层级 |
|---|---|---|---|---|---|---|---|---|---|
| 伪装设备指纹 | switch_device_fake | OFF，可触摸 | 在集合内 | isActivated=NO | device_empty | 默认 false（`hush_explicit_` 缺失） | 未调用 | 无 | **L3** |
| 设备码返回空值 | switch_device_empty | OFF，可触摸 | 在集合内 | 同上 | device_fake | 默认 false | 未调用 | 无 | **L3** |
| 虚拟定位 | switch_virtual_location | OFF，可触摸 | 在集合内 | 同上 | 无 | 默认 false | 未调用 | 无 | **L3** |
| 位置追踪 | switch_track | OFF，可触摸 | 在集合内 | 同上 | physical_track / track_instant | 默认 false | 未调用 | 无 | **L3** |
| 物理追踪 | switch_physical_track | OFF，可触摸 | 在集合内 | 同上 | track / track_instant | 默认 false | 未调用 | 无 | **L3** |
| 快速定位 | switch_track_instant | OFF，可触摸 | 在集合内 | 同上 | track / physical_track | 默认 false | 未调用 | 无 | **L3** |

补充（DIRECT，plist 21:14）：六键历史值分别为 false / true / true / false / true / false，但 `hush_explicit_<key>` 均缺失，`isEnabled:` 按设计回落默认值（false）→ UI 一律 OFF。这是**状态读取语义**问题，不是本轮门禁根因；未按历史 True 强制恢复 ON（P1-5）。

### 2.3 修复结论

- 根因已定位到 **L3**，但按 **P0-2 红线**：**不得绕过授权门禁**、不得强制 `isActivated=YES`、不得改 License 语义。因此六个开关**本轮不改代码**，保持门禁拦截。
- 这不是“开关坏了”，是**授权状态未初始化**：重建版的 `bh.license.code / bh.license.activated` 在宿主 defaults 中不存在（原插件授权状态未迁移到重建版）。按任务要求列为**独立授权问题**，需 049 License 任务处理（或由 Arue 在重建版重新激活），处理后这六个开关无需改门禁即可通过。
- 按停止规则 1/3：六个开关记 **根因已定位（L3）/ 修复阻塞（授权）**，不做猜测性修改；其余修复继续。

---

## 3. 主面板与页脚计数（已修复，统一口径）

**统一定义（两处共用 `hushCountTextForGroup`）**：
- 分子：`type==0 && keybound && isEnabled` 的行数。
- 分母：`type==0 && keybound` 的行数。
- 不计入：ActionRow / SelectorRow / InfoRow / 无 key 行。

**修复内容**：
1. 主面板每组的 `detailTextLabel` 改为「副标题 · 已开 x/y」（原 R2 只显示副标题，计数只放在子面板 footer，主面板看不到 → 真机反馈“无计数”属实）。
2. 子面板 footer 使用同一函数，口径一致。
3. 备份三行改 ActionRow 后自动退出计数：聊天增强分母由“含 3 个无 key 置灰行”变为 16 个有效 key 开关，`已开 16/16` 与实际一致（3 个备份操作不再被当成开关）。

---

## 4. 构建与交付

| 项 | 值 |
|---|---|
| 构建 | Theos `make package DEBUG=0 -j1`，arm64 / iPhoneOS16.5.sdk |
| 试包 | **-54**（`5.19.4-54`） |
| deb | `builds/BluedHush.deb`，110,952 B，SHA-256 `3af111abeb96cf82687c676536155b44e74f949d5a0ef9c38d8a0df5e02ade46` |
| dylib | `builds/BluedHush.dylib`，473,648 B，SHA-256 `68da4def2b8fa109efd962eb0fff487b5be081e031a692c3922d22932b1b0185` |
| plist | `builds/BluedHush.plist`，305 B，SHA-256 `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |
| 签名 | `LC_CODE_SIGNATURE` 1 个（ad-hoc） |
| 源码归档 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` + manifest |

改动文件 SHA-256：`HushSettingsRows.inc` `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`、`HushSettingsPanel.m` `186a3684abf5a842a5d181e27f695629ed60c063a643c60028bae7b5e77be3dc`、`control` `42fd4062c39d72b75c408dc573c59e8a1593b5938b2371965b3d5fcd88fb7997`。

---

## 5. 真机验证矩阵（本轮可填/待 Arue 测）

| 行 | UI 可触摸 | 回调执行 | 根因证据 | 状态生效 | 重启保持 |
|---|---|---|---|---|---|
| 备份聊天记录（ActionRow） | 是（弹占位） | — | 行类型 DIRECT | — | — |
| 还原聊天记录（ActionRow） | 是（弹占位） | — | 行类型 DIRECT | — | — |
| 管理备份（ActionRow） | 是（弹占位） | — | 行类型 DIRECT | — | — |
| 伪装设备指纹 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |
| 设备码返回空值 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |
| 虚拟定位 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |
| 位置追踪 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |
| 物理追踪 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |
| 快速定位 | 是 | 是（被门禁回退） | L3 DIRECT | 阻塞（授权） | 待授权后测 |

- 主面板 9 组计数：已实现（副标题 · 已开 x/y），待真机确认布局未被遮挡。
- 页脚计数：统一口径已生效（备份行不再计入）。
- 其余面板行为未改动（仅 Panel 主面板 cell 文本与行表 type）。

---

## 6. 未闭合 / 下一步

1. **授权状态初始化（阻塞 6 个开关）**：重建版缺 `bh.license.code` / `bh.license.activated`；属 049 License 范围，本轮不碰。建议 Arue 在重建版重新激活，或由 049 任务迁移授权状态；门禁不改。
2. 状态读取语义：`hush_explicit_*` 缺失时 `isEnabled` 回落默认（不复用 plist 历史值）。是否应在首次运行时把原插件值写成 explicit（P1-5 禁止仅凭历史 True 强制 ON）——留待裁定，未改。
3. 真机回归：ActionRow 无副作用点击、主面板计数布局、其余行不退化，待 Arue 测。
4. 未碰：P2 快速滚动、051 定位功能、049 License、C 阶段、AntiRecall（零改动）、R1 冻结基线。