# 任务 048-055-P1 — 055-P0 十五行原版 replacement 行为证据（只读）REV1

- task_id: 048 · task_revision: 055-P1-REV1 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 只做 055-P0 十五行原版 replacement 的行为证据；不写任何替换实现，不接线。
- 本轮不批准接线；055 接线轮继续冻结，接线须另立实施轮并另行审查。

## 0. 身份核验（全部通过方可开始；任一不符即停止）

| 项 | 基线 | 核对方式 |
|---|---|---|
| canonical（原版 dylib） | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）/ arm64；沙盒路径 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 分析文件 | 沙盒内工作副本 `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 与 canonical 相同 `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64；角色：此前各轮（055-P0、056-P0 等）在沙盒内实际反汇编的工作文件，与 canonical 同源、不同构建产物（大 166,128 B）；056-P0-B3/B4 已证实二者 `__text` 全字节比对仅 19 字节 / 4 处不同，且均不在证据区域，尾部附加数据相差 166,128 B | 大小 + 完整 SHA-256 + 完整 LC_UUID；缺失时记「缺失」并只用 canonical 继续，不阻塞；存在时核对无误方可作交叉参照 |
| 地址映射依据 | **本轮所有 replacement 地址、关键指令地址、orig slot 地址一律以 canonical 原版 dylib 的虚拟地址（VA）为准**，反汇编以 canonical 文件（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）为唯一底本；分析文件只作交叉参照，不得作地址来源。若某行在分析文件同一地址处的字节与 canonical 不一致，逐项记录两边字节并将该行记 PARTIAL 或 UNKNOWN，不得默许用分析文件的字节冒充 canonical。工具输出若为文件偏移，须明确标注「文件偏移」并换算或并列 VA，不得与虚拟地址混用 | 逐行核对 |
| 055-P0 结果文件 | `results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641` | 大小 + 完整 SHA-256 |
| 055-P0-CORRECTION 结果文件 | `results/task-048-055-p0-correction.md`，5,158 B，内容 SHA-256 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整） | 大小 + 完整 SHA-256 |
| TYPES-RECOVERY 结果文件 | `results/task-048-055-host-types-recovery.md`，7,262 B，内容 SHA-256 `f689cdece6fde2f8ec5808db01c476bf273027fb08ebc3fff16e9ec5f4a21944` | 大小 + 完整 SHA-256 |
| 宿主 IPA | 完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 大小 + 完整 SHA-256 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；缺失或 SHA 不符时先从已核验 IPA 只读重解并复核大小 + 完整 SHA-256 + LC_UUID `5011EF41-3065-3A51-9104-C30C54190D58` + MH_MAGIC_64 ARM64 EXECUTE + ncmds 146，再开始；重解后仍不符则停止 | 大小 + 完整 SHA-256 |

## 1. 十五行原版 replacement 行为证据

**范围**：仅 055-P0 原表 15 行。逐行反汇编原版 dylib 中该行的 replacement（地址即行标识，见下表），确定其 ON/OFF 行为。**不猜、不按方法名推断、不按 fkj/Enhancer 的同名实现冒充原版行为**；fkj/Enhancer 的行为只可作 CORROBORATED 对照，不得作 DIRECT。

**逐行记录（每行必含）**：
1. replacement 地址、类、方法、宿主 types 原文（取自 TYPES-RECOVERY 结果，逐字抄录）。
2. 门控 key 核实：replacement 内实际读取的开关 key 与 slot（ldr 目标地址），与 055-P0 的归属逐项核对；一致记「与 P0 一致」，不一致记实际读到的 key 并说明 P0 的归属是否需修正（只记录，不改 P0 结论）。
3. ON 路径行为：key 开时 replacement 做了什么——返回值常量、是否提前 return、是否调用原实现、是否改写参数/返回值；引用反汇编证据（关键指令地址 + 指令原文）。
4. OFF 路径行为：key 关时是否尾调原实现（tail-call orig）、还是同样提前 return、还是原样透传；orig slot 按三者分别记录：(a) replacement 中调用 orig 的指令地址（VA，canonical）、(b) 该间接调用所读取的 slot 地址（VA，canonical）、(c) slot 当前指向的目标地址（仅当可直接证实时记录，否则记「未证实」）；**三者不得互相等同**，任一无法确定即该项记 UNKNOWN，不得猜。
5. 分级：DIRECT（行为已由反汇编证实）、PARTIAL（部分行为证实，其余未闭合，逐项列出）、UNKNOWN（replacement 无法解析或无行为证据）。**「key 字符串已证实」不等于「key 对应的行为已证实」**：不得因 key 字符串与 P0 一致就将整个 replacement 提升为 DIRECT。
6. 多 key 行的条件组合（适用于 #5、#6、#11 及本轮新发现的任何多 key 行）：**不得仅列出 key 集合**。须记录每个 key 的读取顺序、各 key 之间的条件分支关系及实际组合逻辑（AND / OR / 嵌套条件 / 其他，逐项由反汇编证实）；ON/OFF 按各门控 key 的实际开关状态定义，记录能从反汇编直接确定的状态组合与对应路径；无法完整列举时至少明确关键分支条件及未覆盖组合。若组合关系无法确定，该行记 PARTIAL，不得仅凭 key 集合判定 ON/OFF。

**15 行表（replacement 地址 = 原版侧行标识；types 取自 TYPES-RECOVERY）：**

| # | 类 | 方法 | repl | types 原文 | P0 归属 key |
|---|---|---|---|---|---|
| 1 | BDPrivilegeService | `canGotoSecondLevelViewWithPid:` | 0x11c4a0 | `B24@0:8q16`（类方法） | switch_local_vip |
| 2 | BDPrivilegeService | `isHavingSomePrivilege` | 0xd7d78 | `B16@0:8`（类方法） | switch_map_avatar_clear |
| 3 | BDPrivilegeService | `isHavingThePrivilege:` | 0xd7cf4 | `B24@0:8q16`（类方法） | switch_map_avatar_clear |
| 4 | BDPrivilegeService | `needToBuyPrivilege:sender:` | 0xd7dfc | `v32@0:8q16@24`（类方法） | switch_map_avatar_clear |
| 5 | BDShadowPrivilegeController | `distanceFromLocation` | 0xbac08 | `d16@0:8`（实例方法） | switch_track + switch_track_instant |
| 6 | BDShadowPrivilegeController | `inserShadowSetRecordWithKeyword:` | 0xba6c0 | `v24@0:8@16`（实例方法） | runtime_coord_fav + switch_virtual_location |
| 7 | BDShadowPrivilegeController | `p_confirmAction` | 0xba5b8 | `v16@0:8`（实例方法） | （P0 未读到 key） |
| 8 | BDShadowPrivilegeController | `selectApplePlacemark:` | 0xba2e0 | `v24@0:8@16`（实例方法） | switch_virtual_location |
| 9 | BDShadowPrivilegeController | `selectGaodePOI:` | 0xba0e4 | `v24@0:8@16`（实例方法） | switch_virtual_location |
| 10 | BDVIPPrivilegeConfigModel | `is_filter_ads` | 0x11885c | `q16@0:8`（实例方法） | purify_master |
| 11 | BDVIPPrivilegeConfigModel | `is_global_view_secretly` | 0x117398 | `q16@0:8`（实例方法） | switch_read_receipt + switch_secret_view_all |
| 12 | BDVIPPrivilegeConfigModel | `is_improve_backlist` | 0x1187c8 | `q16@0:8`（实例方法） | switch_blacklist_unlock |
| 13 | BDVIPPrivilegeConfigModel | `is_view_secretly` | 0x118724 | `q16@0:8`（实例方法） | switch_secret_view_all |
| 14 | BDVIPPrivilegeConfigModel | `is_vip_annual_mark` | 0x118974 | `q16@0:8`（实例方法） | switch_local_vip |
| 15 | BDVIPPrivilegeConfigModel | `is_vip_mark` | 0x1188f0 | `q16@0:8`（实例方法） | switch_local_vip |

**特别注意**：
- 第 7 行 `p_confirmAction`：P0 未读到任何 key，本轮须确定它到底读什么（若读到 key，逐项记录；若确实不读任何开关，记「无门控」并记录其实际行为；不得因无 key 就跳过）。
- 第 5 行 `distanceFromLocation` 返回 double：ON 路径返回什么值须由反汇编证实，不得按「特权应返回 0」之类推断。
- 第 4 行 `needToBuyPrivilege:sender:` 返回 void：ON 路径是直接 return（跳过购买提示）还是调原实现，须由反汇编证实。
- 第 10 行读 `purify_master`：核实 replacement 内是否只读该 key，还是另有其他门控。
- 逐行记录实际使用的反汇编命令与工具（如 `llvm-objdump` 参数、脚本路径与 SHA-256）。
- 不重做 replacement 存在性核验、不重数 xref、不重做归属判定（除本轮逐行核实的门控 key 外）、不写替换实现。

## 2. 交付物与停止规则

- 只新增结果文件 `results/task-048-055-p1.md`（§0 身份核验 + §1 十五行行为证据表 + §2 未闭合项 + §3 HANDOFF §1 记录）；执行完立即推并报内容 SHA-256。§3 的 HANDOFF §1 记录须明确引用本轮结果文件中的实际结论，**不得将 PARTIAL 或 UNKNOWN 提升为已闭合**。不得改写 055-HOST-TYPES-RECOVERY/055-HOST-UPLOAD-VERIFY-CORRECTION-2/055-HOST-UPLOAD-VERIFY-CORRECTION/055-HOST-UPLOAD-VERIFY/055-HOST-CORRECTION-3-CLOSURE-3/055-HOST-CORRECTION-3-CLOSURE-2/055-HOST-CORRECTION-3-CLOSURE/055-HOST-CORRECTION-3/055-HOST-CORRECTION-2/055-HOST-CORRECTION/055-HOST/055-P0/055-P0-CORRECTION/任何已有结果文件。
- 只读：不改代码、不编译、不产包、不新增 hook、不接线。-47 零改动。R1 冻结未动。
- 结束时间未核实不得推算；实际 SHA 与 commit 执行后补记。
- §0 任一不符即停止；replacement 无法解析时该行记 UNKNOWN，不得用其他行或 fkj/Enhancer 的行为填充。

## 3. 审查记录（父侧）

GPT 会话 21 任务书审查（2026-12-06 00:15）：055-P1 任务书「需修改」——范围与冻结边界通过；身份核验基线基本通过；15 行覆盖与逐行记录要求通过；DIRECT/PARTIAL/UNKNOWN 分级通过；交付物与停止规则通过。必须修改的三项：① §0 补充分析文件的完整路径、文件角色、架构及 LC_UUID，明确其与 canonical 的关系和地址映射依据（分析文件与 canonical 大小不同，不能默认地址空间一致）；② §1 多 key replacement 须记录各 key 的条件组合关系与分支逻辑（读取顺序、AND/OR/嵌套条件），不得仅列 key 集合，无法确定组合关系时记 PARTIAL；③ §1 地址证据须统一使用 canonical 原版 dylib 的反汇编地址（VA），文件偏移须明确标注不得与 VA 混用，orig slot 须区分调用指令地址、slot 地址、slot 当前目标地址三者。非阻断性建议：§3 HANDOFF §1 记录须引用实际结论，不得将 PARTIAL/UNKNOWN 提升为已闭合。REV1 已按此三项 + 建议修订（见上），待窄审复核。
