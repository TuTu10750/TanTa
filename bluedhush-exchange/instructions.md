# 任务 048-055-P0 — Unlock 本地 VIP 15 条 hook 原版核验（只读）

- task_id: 048 · task_revision: 055-P0 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 结果文件：`results/task-048-055-p0.md`（执行完立即推 GitHub 并报内容 SHA-256；不得改写 048-C / 056-P0 / 054 各轮 / 050 结果文件）
- 本轮只读，不接线、不编包、不产包；-47 零改动；R1 冻结未动。

## 0. 身份核验与漂移处理（先做，不通过则 §1 对照列记 UNKNOWN）

- canonical：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，须为 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64，四项全过方可继续。
- 分析文件：`/tmp/imgc048/OriginalHush.dylib`，须与 B3 基线一致：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`。缺失或漂移时 §1 对照列记 UNKNOWN、§2/§3/§4 继续执行，不得用其他文件替代。
- 宿主二进制：`/tmp/imgc048/Blued`（Blued 7.50.3 脱壳版，§3 查 types 用）。身份核验：预期大小 **247,569,909 B**（既定基线）；本轮须记录实际文件的大小与 SHA-256，并确认版本标记（CFBundleShortVersionString 7.50.3 / build 号）确为预期文件。**大小不符或版本无法确认时，§3 的 types 全记 UNKNOWN**，不得把该文件查出的 types 当作已确认的宿主签名。宿主缺失则 §3 全记 UNKNOWN，不得编造。
- 工具链：`llvm-objdump` + capstone；未用 Theos。
- **关键事实（不得搞错）**：下表 15 行的 `repl` 地址取自深挖报告 §6 / 工程 `Modules/HushUnlock.m`，是**原版 replacement 函数地址，不是 orig IMP**（054-SVGA 轮已证实：设计表的 origImp 列 = replacement 地址）。本轮任务之一就是用安装点扫描（`bl 0x1d6ee8` 全 `__text` + 回溯 `adr x2` / `add x3`）找出每条真正的 orig 槽地址；找不到则该行 orig 槽记 UNKNOWN，不得把 replacement 地址当 orig IMP 写。

## 0.5 清单完整性核验（先于 §1 逐条核验；不闭合则 §1 不得静默沿用 15 行）

- 来源 A（048-C 设计）：`results/task-048-c-design.md`，30,876 B，内容 SHA-256 `eec548d6f01b0a481c775d910250e967ac4e652944467bb6f8d613d83ca24949`；模块登记表第 15 行（Unlock 15 条）、Unlock 小结第 259 行（「15 全 NULL；归属 UNKNOWN」）。记录核对时的实际 SHA 与行号。
- 来源 B（工程）：`Modules/HushUnlock.m`，2,355 B，内容 SHA-256 `cd05e3410e2de4802ab187fad22859fc867675f8056dc2e1c06797ff105182d8`；`kHushUnlockHooks` 数组第 13–29 行、15 条记录第 14–28 行。记录核对时的实际 SHA 与行号。
- 对两份来源分别核对：应有 hook 总数（048-C：15；HushUnlock.m：15）、实际匹配数、缺失项、额外项、方法名或 replacement 地址不一致项。**只有两份来源都能闭合到 15/15，才能认定清单完整**；否则差异项记 UNKNOWN，不得静默沿用现有 15 行继续 §1。
- 上述 SHA 取自父侧本地副本；执行时须对沙盒侧副本重验 SHA，不一致时以沙盒侧实测为准并记录差异。

## 1. 15 条 Unlock hook 逐条核验（canonical 与分析文件）

逐行核验下表 15 行。对每行记录：① replacement 地址在两文件是否存在、函数长；② replacement 反汇编行为（返回什么常量/读哪个 key/调不调 orig，贴关键分支指令）；③ 安装点地址（`bl` 地址）与 orig 槽地址（两文件分别给，逐项列出）；④ 该行是否一对一（安装点数/槽数，重复/多对一逐地址列出）。

| # | 类 / 方法 | repl（原版 replacement 地址） |
|---|---|---|
| 1 | BDPrivilegeService `canGotoSecondLevelViewWithPid:` | 0x11c4a0 |
| 2 | BDPrivilegeService `isHavingSomePrivilege` | 0xd7d78 |
| 3 | BDPrivilegeService `isHavingThePrivilege:` | 0xd7cf4 |
| 4 | BDPrivilegeService `needToBuyPrivilege:sender:` | 0xd7dfc |
| 5 | BDShadowPrivilegeController `distanceFromLocation` | 0xbac08 |
| 6 | BDShadowPrivilegeController `inserShadowSetRecordWithKeyword:` | 0xba6c0 |
| 7 | BDShadowPrivilegeController `p_confirmAction` | 0xba5b8 |
| 8 | BDShadowPrivilegeController `selectApplePlacemark:` | 0xba2e0 |
| 9 | BDShadowPrivilegeController `selectGaodePOI:` | 0xba0e4 |
| 10 | BDVIPPrivilegeConfigModel `is_filter_ads` | 0x11885c |
| 11 | BDVIPPrivilegeConfigModel `is_global_view_secretly` | 0x117398 |
| 12 | BDVIPPrivilegeConfigModel `is_improve_backlist` | 0x1187c8 |
| 13 | BDVIPPrivilegeConfigModel `is_view_secretly` | 0x118724 |
| 14 | BDVIPPrivilegeConfigModel `is_vip_annual_mark` | 0x118974 |
| 15 | BDVIPPrivilegeConfigModel `is_vip_mark` | 0x1188f0 |

- replacement 行为只写反汇编证实的（DIRECT），推测记为推测；未反汇编的记「未分析（仅登记）」，不得写成已证实。
- 15 条在 048-C 中全为 NULL 骨架、归属 UNKNOWN（E-C04）；本轮不接线，只给每条的行为证据与归属判断（见 §4）。

## 2. 门控 key 定位（每条 replacement 读哪个开关）

- 对 §1 的每条 replacement，用 xref / LC_FUNCTION_STARTS 方法列出它读到的 `switch_*` key（槽地址 + key 名），无读 key 的记「无 key」。
- 重点核对 5 个 unlock 类 key 是否被这 15 条中的某条读取：`switch_privacy_unlock`、`switch_follow_unlock`、`switch_blacklist_unlock`、`switch_exchange_unlock`、`switch_visitor_unlock`（048-C §2.3：归属 UNKNOWN，跨 Privacy/Unlock/Stalk 冲突，无 xref 证据）。读到哪个就记哪个；没读到就记「本轮 15 条均未读该 key」，不得把 key 硬分给某条。
- 另核对本地 VIP 总开关：**在原版配置 key 清单（`__cstring` 区配置 key 表，约 136–138 个 key）中按 vip / privilege / local_vip / svip / annual / mark 等子串搜索本地 VIP 相关候选 key**，而非只搜索预设名称。对每个候选 key 记录原版字符串、槽地址、xref/读取位置及对应 replacement；若未发现，结论只写「**在本轮已核验的原版配置 key 范围内未发现本地 VIP 总开关**」，不得扩大为原版绝对不存在。
- key 的工程默认值与原版默认值：工程侧可引 HushConfig；原版默认值记 UNKNOWN，除非有直接证据（不得用工程默认值冒充原版默认值）。

## 3. Types（宿主 class_ro，逐条给，不得猜）

- 对 §1 的 15 个（类，方法）逐条查宿主 `/tmp/imgc048/Blued` 的 class_ro，给出完整 types 编码（如 `c16@0:8` 形态）与实例/类方法区分；查不到的记 UNKNOWN。
- 写 replacement 前必须先核 types（2026-12-01 签名根因教训）；本轮只记录，不写 replacement。
- 注意：Enhancer 抽取中 485 条 types 全 UNKNOWN——那是 Enhancer 侧的缺口，不是本轮的；本轮 types 以宿主 class_ro 为准。

## 4. 交叉证据与归属判定（只作对照，原版为准）

- fkj 第 9 组（本地 VIP，BluedHook-main.zip Tweak.xm）：`LoginData vip_grade` = 2 等强制、BDPrivilegeService `isHavingThePrivilege:` → YES。只作行为参考：核对原版 §1 第 3 行 replacement 是否同样返回 YES（或读 key 后条件返回）；不一致处如实记录，不得把 fkj 行为写成原版行为。
- Enhancer HeIsLocalVIPEnabled（enhancer-key-materials.md §3.4，DIRECT）：BDPrivilegeService `isHavingThePrivilege:`（类方法，Enhancer repl 0x85878，orig 槽 0x173ea0）——HeIsLocalVIPEnabled 或 HeIsMapAvatarClearEnabled 开时返回 YES，否则走 orig；BDProfile `vip_grade`（实例方法，Enhancer repl 0x85490，orig 槽 0x173e68）——返回 2。只作对照；Enhancer 的地址/槽位与 BluedHush 原版无关，不得混用。
- **BDShadowPrivilegeController 5 行归属判定**：048-C 称其为「选址面板」，可能属于定位/身边而非 Unlock。对每行给出归属判断：Unlock / Location-Nearby / UNKNOWN，并附一句证据（方法名语义、读 key、调用关系均可作据；无据则记 UNKNOWN，不得强行归属）。
- **边界（铁律）**：本轮只做本地 VIP 的静态核验；**不碰 HushLicense 授权门禁**（049 范围：爸爸用老师给的授权码在手机上正常激活；不分析、不实现授权绕过）。BDPrivilegeService 的 4 行若涉及授权判定，只记录行为，不给出绕过方案。

## 5. 交付物与停止规则

- 交付物：只新增 `results/task-048-055-p0.md`（§1 逐行表 + §2 key 表 + §3 types 表 + §4 归属表 + 未闭合项清单）。不得改写任何已有结果文件，不得新增其他文件。
- 停止规则：(1) canonical/分析文件身份核验不通过 → §1 对照列记 UNKNOWN 后继续，不得停整个任务；(2) 某行 replacement 地址在两文件均不存在 → 该行记「地址不存在」，继续其余行；(3) 发现扫描器系统性错误（如多行安装点/槽地址成批异常）→ 记录影响范围并停止该节，不自行重扫全部 619 处；(4) 只读：任何情况下不改代码、不编译、不接线、不产包；(5) 结束时间未核实则保持未核实，不得推算或补造；实际 SHA 与 commit 由执行后补记，不预造结果。
- 三项决定性验证问题（GPT 窄审用）：Q1 §0.5 的清单是否两份来源均闭合 15/15、§1 的 15 行是否逐行有 replacement 存在性、行为、安装点与 orig 槽地址（找不到的是否记 UNKNOWN 而非编造）；Q2 §2 的 key 归属是否有直接证据（5 个 unlock key 与本地 VIP 候选 key 搜索范围及证据是否如实记录）；Q3 宿主二进制身份是否核验通过、§3 types 是否逐条来自已确认的宿主 class_ro、§4 归属判定是否有据、授权门禁是否未碰。

## 6. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 18 任务书审查初审（2026-12-05 19:18）：「需修改」，3 项——① §1 增加清单完整性核验（048-C 与 HushUnlock.m 两份来源 15/15 闭合）；② §0/§3 增加宿主二进制身份核验（大小/SHA/版本标记，未确认则 §3 全 UNKNOWN）；③ §2 本地 VIP 总开关改为在原版配置 key 清单中按子串搜索候选 key、未发现只作范围限定结论。REV1 已按此修好（§0.5 新增、§0 宿主身份核验、§2 搜索范围、Q1/Q2/Q3 同步）。GPT 会话 18 REV1 窄审复核（2026-12-05 19:20）：**「方案可执行」，可直接推 Minis**；三项修改逐项落实，无剩余必须补正项；本裁决只批准 055-P0 只读分析轮，不预先认可执行结果，也不授权接线、编译或产包。
