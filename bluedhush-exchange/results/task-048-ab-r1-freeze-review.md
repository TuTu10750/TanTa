# 任务 048-AB-R1-FREEZE — R1 最终冻结审查包（只读）

- task_id: 048 · task_revision: 048-AB-R1-FREEZE · 类型：只读审查包编制
- 执行：2026-12-04 · 未改代码 / 未编译 / 未产包 / 未改 mapping 基线 / 未改 02 文件 / 未新开静态扫描
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证支持 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到（≠不存在）

## 输入件与基线（本轮核对，DIRECT）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| results/task-048-ab-r1-mapping.md（mapping 基线） | 47,971 B | `05fee3af55aaf2070b22279b227a4d033374db4128f25d1eff7b594073bca75e` |
| results/048S-panel-architecture/02-subpanel-inventory.md（冻结 02） | 10,244 B | `e033a5364ec76535f45b4b89172bb729cdfb41b6144ec0cd374a6978473ebb22` |
| results/task-048-ab-r1-runtime-evidence.md | 47,348 B | `fad9b1da40ae07bac652d6d41d3ea4b10d90e5388908e04290db742668efb9e7` |
| results/task-048-ab-r1-evidence-closure.md | 23,399 B | `9829fbafdd51344de875d78ed32bc73bc39a7911a961c509f3a7bcf4fce65afb` |
| results/task-048-ab-r1-evidence-gap.md | 8,772 B | `6fc2762ebaaf73dfeababa07c7ea0949bdf51c8d4960b92d9d013c864dea481d` |
| results/p1-key-mapping.md（116 行状态表） | 27,910 B | `410f83db6bc25db46c424750d5ac61baddf25fd2493bfcc0600b937e4507b55d` |

---

## F1 — E1 关联核对（UI 行 ↔ key）

E1 定义沿用 CLOSURE 轮：插件面板 UI 行与其配置 key 的直接归属关系。逐项现状（DIRECT，均引自 task-048-ab-r1-runtime-evidence.md 各批记录）：

| # | UI 行 | key | 状态 | 证据 |
|---|---|---|---|---|
| 1 | 后悔药 | switch_scheduled_recall | **已闭合** | 批 1：15:42:07.655 / 08.254 日志，两段顺序与 Arue 确认一致 |
| 2 | 后悔药·自动撤回 | switch_regret_auto | **已闭合** | 批 1：15:42:09.121 / 09.670 日志 |
| 3 | 去水印存图 | switch_watermark | **已闭合** | 批 1：15:37:41–44 连续拨动 6 次；隐私与特权内唯一水印行（限制解放） |
| 4 | 聊天页相册 + 备注 | switch_chat_album_strip | **已闭合** | 批 2：15:38:27–29 拨动 4 次；同段只出 strip、不出 chat_album |
| 5 | 普通照片入库（chat_album 本尊） | switch_chat_album | **已闭合** | 批 5：16:31:08 OFF→ON；三个旧候选（展览馆/照片墙球/相册+备注）全部排除 |
| 6 | 长按动作（长按底栏「身边」旧候选已撤销） | longpress_nearby | **已闭合（枚举）** | 批 6 归属「长按动作」；批 14 枚举 {menu, sheet, stalk}，终值 stalk |
| 7 | 保存照片菜单项 | switch_image_save_menu | **未闭合（OPEN）** | 三次视觉确认；运行时 Key 证据 NOT_OBSERVED；静态唯一引用=默认值表（048-IMG-D） |

- 累计：批 1–5 共 23 项关联闭合（3+8+7+2+3），批 6–14 继续闭合至 108 项（HANDOFF 记录）。
- **仍未闭合的 E1 关联：仅 switch_image_save_menu 一项**；缺的证据是“该菜单项在运行时实际读取/写入的 key”（真机拨动 + 日志），属真机测试阶段，不另立 Minis 静态轮次。
- 无新造关联；候选未升级；`switch_chat_album` 的 strip 证据未被挪用到本尊。

---

## F2 — 19/30 重算与统计口径

### 2.1 两组数字分别属于哪个基线/字段（DIRECT）

- **19 候选 / 30 未匹配**：属于**原表（第 11 批修订前）**的“匹配状态”字段，基线 **67 / 19 / 30**。出处：results/task-048-ui-wrap-up.md 第三轮记录（“唯一 67 / 候选 19 / 未匹配 30”）；4C-A 的“19 项候选逐项裁决”即此集合。
- **73 / 16 / 27**：属于**现行** results/p1-key-mapping.md 116 行表的“匹配状态”列。本轮逐行解析 116 行（脚本按行首 `| 数字 |` 取第 7 列）：唯一匹配 73、候选匹配 16、未匹配 27（DIRECT，73+16+27=116）。
- **49 项四分类（27 已证实 / 2 候选 / 14 未归属 / 6 非开关行）**：是**另一维度**——对“原 19+30=49 这一集合”的**运行时 UI 归属分类**（第 13 批），不是 16+27 的替代，也不能与 73 相加。

### 2.2 互斥与重复检查（DIRECT）

- 116 个 key 在表中各出现一次，每行只有一个“匹配状态”值；三类互斥，73+16+27=116，无重复计数。
- 49 项集合与 116 行表**不是同一集合**：49 由原 19+30 构成；现行 16+27=43，差的 6 项即第 11 批升级为“唯一”的 6 个 key。跨分类直接相加（73+27 等）会重复计数，已避免。
- 维度差异记录（不视为基线错误）：`switch_watermark` 在 116 行表中状态仍为“候选匹配”，但运行时归属已在第 13 批计入“已证实 27”——前者是**标签匹配状态**，后者是**运行时 UI 归属**；第 13 批明确“不修改上方原始 116 行表”。按任务口径如实记录，不改表。

### 2.3 变化逐项（第 11 批 → 现行）

| key | 旧 | 新 | 性质 |
|---|---|---|---|
| switch_spoof_lite | 候选 | 唯一 | 推翻+升级 |
| switch_deleted_mark | 候选 | 唯一 | 升级 |
| switch_follow_unlock | 候选 | 唯一 | 升级 |
| switch_private_photo | 未匹配 | 唯一 | 升级 |
| switch_exchange_peek | 未匹配 | 唯一 | 升级 |
| switch_chat_watermark | 未匹配 | 唯一 | 升级 |

- 3 候选 + 3 未匹配 → 唯一：19−3=16、30−3=27、67+6=73。**19/30 与 73/16/27 的差异完全由这 6 项解释**，不是统计错误。

### 2.4 19 项候选的闭合情况（DIRECT，按第 13 批已证实 27 项反查）

- 原 19 项候选中，因运行时证据闭合 **16 项（含 switch_watermark）**；按任务口径“watermark 相关除外”计 **15 项**。
- 仍为候选 **3 项**：`switch_image_save_menu`（49，OPEN）、`stalk_name_color`（89，Key 未观测）、`switch_debug_log`（93，未归属/与 log_level 关系未证实）。
- **048-IMG-D 对候选/未匹配计数无新增闭合**：watermark 早在批 1 已闭合；image_save_menu 在 IMG-C/IMG-D 后仍 OPEN，未升级。
- 30 项未匹配：3 项在第 11 批升级为唯一，**其余 27 项仍为未匹配**；未按 key 猜译标题。

### 2.5 重算结论

- 现行三数：**唯一 73 / 候选 16 / 未匹配 27**，与基线一致，**本轮无变化**。
- 与“19/30”的差异：**基线时点不同**（67/19/30 → 73/16/27），差异=第 11 批 6 项升级，已逐项列出。
- 统计口径成立：两类数字属不同表/不同字段；49 项四分类属第三维度。未发现需要停工的基线不一致。

---

## F3 — 02 完整 SHA 证据

- 文件：`results/048S-panel-architecture/02-subpanel-inventory.md`，10,244 B。
- 当前完整 SHA-256：`e033a5364ec76535f45b4b89172bb729cdfb41b6144ec0cd374a6978473ebb22`（64 字符）。
- 与 HANDOFF/任务书记录 **一致**（DIRECT）。文件未被改动。

---

## F4 — 搜索排除确认

- 裁决记录：GPT CLOSURE 终审第 ⑥ 条——“**P2 搜索导航排除出 R2 验收范围批准**（不是‘原版没有搜索功能’，是当前证据不足以作确定性验收要求）”；CLOSURE 报告 P2 节亦记录“排除对象=搜索导航验收项；最终由审查方批准”。
- 审查包口径（按任务要求写明）：
  - **搜索功能（导航）不列入 R2 验收范围**；
  - **R2 实施不以搜索为准/不以搜索为验收通过项**；
  - 该排除**不等于“原版无搜索”**——静态已见 UISearchController/UISearchBar 引用（原版具备实现基础），只是入口/范围/点击/返回的实机证据不足。
- 状态：**已记录（DIRECT）**。

---

## F5 — switch_image_save_menu 冻结状态

正式记录（冻结时以 OPEN 纳入）：

- disposition: **OPEN / UNRESOLVED**（not_closed: true）
- binary_default_registration: **PRESENT_FALSE**（原版 v5.19.4，唯一引用 `0x18ddc`，block `0x2394c0` invoke `0x18598` ← `HushConfig registerDefaults` 经 dispatch_once；DIRECT）
- binary_consumer: **NONE_FOUND**（D1–D3 指定范围；DIRECT 限范围）
- save_gate_key: **switch_watermark**（`0x2390c8`，12 处引用；辅 switch_private_photo `0x2390b8`，49 处）
- image_save_menu_in_save_gate: **0 refs**（`0x2390b0` 代码引用 0）
- menu_hook: photo_save_menu_control **UNKNOWN（倾向否证）**
- functional_relation: **UNKNOWN（倾向否证）**

冻结语义（按 GPT 审查要求）：以 OPEN/UNRESOLVED 状态纳入冻结记录，**仅固定当前证据与未闭合状态**，不代表功能已闭合、已证实无效或已废弃；**不写 OFF / DEPRECATED / UNIMPLEMENTED / INERT**。运行时验证保留至成品真机测试阶段，不另立 Minis 任务。

---

## F6 — 审查包交付与冻结建议

### F1–F5 结论汇总

| 项 | 结论 | 等级 |
|---|---|---|
| F1 E1 关联 | 四项（后悔药对/去水印/chat_album/longpress_nearby）全部闭合；唯一未闭合=image_save_menu | DIRECT |
| F2 19/30 重算 | 19/30=旧基线；现行 73/16/27 与基线一致；差异=第 11 批 6 项升级；49 项为独立维度 | DIRECT |
| F3 02 SHA | 与记录一致 `e033a536…` | DIRECT |
| F4 搜索排除 | 已记录：排除搜索导航验收，非“原版无搜索” | DIRECT |
| F5 key 冻结 | OPEN/UNRESOLVED 口径完整，无违规标注 | DIRECT |

### 冻结建议

**建议冻结 R1 当前证据基线与已完成范围**（F1–F5 核对通过，未闭合项已明确纳入冻结并保留后续真机责任）。

**冻结范围**：

- 108 项开关闭合 + 1 项冻结（`switch_version_spoof`，伪装客户端版本）。
- mapping 基线 `task-048-ab-r1-mapping.md`（47,971 B / `05fee3af…`）与 116 行状态表（73/16/27）。
- 冻结 02 `02-subpanel-inventory.md`（10,244 B / `e033a536…`）。
- 49 项 UI 归属四分类：已证实 27 + 候选 2 + 未归属 14 + 非开关行 6。
- E1 已闭合关联（含后悔药对、去水印、chat_album、longpress_nearby 枚举）。
- `switch_image_save_menu`：**以 OPEN/UNRESOLVED 状态冻结**（不闭合、不废弃、不标未实现）。
- P2 搜索导航：**排除出 R2 验收范围**（不等于原版无搜索）。

**不冻结/仍保留**：

- `switch_image_save_menu` 的功能结论（OPEN），及保存链的运行时行为——待成品真机测试时一并验证。
- 候选 2 项（image_save_menu、stalk_name_color）与未归属 14 项：保留登记，R2 不建 UI、不强行归属。
- 14 项未归属中的 debug_log 与 log_level 关系：维持未证实。

**边界说明**：本任务书仅授权审查包编制，**不等于 R1 最终冻结已批准**；最终冻结仍由审查方按 F1–F6 实际交付裁决。R2 未启动、-47/-52 继续冻结、049 不启动。

---

## 证据索引 / 未检查范围

- 已核对：上述 6 个输入件（SHA/字节数/状态列逐行计数/第 11 批与第 13 批修订记录/运行时各批闭合记录/CLOSURE 的 P2）。
- 未检查：真机运行状态、插件面板实际点击（不属本任务）；更早历史版本的映射文件（仅以现行文件与修订记录为准）。
- 阴性结果限制：本包只做“文件内证据一致性”核对，不新增静态扫描；任何“未发现”均限所列文件与字段范围。