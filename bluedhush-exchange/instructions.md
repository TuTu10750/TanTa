# 任务 048-055-HOST — 宿主身份核验与 055 types 恢复（只读）

- task_id: 048 · task_revision: 055-HOST · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 结果文件：`results/task-048-055-host.md`（执行完立即推 GitHub 并报内容 SHA-256；不得改写 055-P0 / 055-P0-CORRECTION / 任何已有结果文件）
- 本轮只读，不接线、不编包、不产包；-47 零改动；R1 冻结未动。
- 背景：055-P0 §3 types 全 15 条 UNKNOWN——沙盒宿主 `/tmp/imgc048/Blued` 实测 161,699,808 B / SHA-256 `47a49b32…`，与任务书预期 247,569,909 B 不符，且 `strings` 未见可确证的 7.50.3 版本值。055 接线轮写 replacement 前必须先核 types（2026-12-01 签名根因教训），故本轮先恢复宿主身份与 types；找不到已确认宿主则 §2 全 UNKNOWN，不得用未确认文件顶替。

## 0. 身份核验（canonical 与分析文件，先做）

- canonical：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，须为 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64，四项全过方可继续。
- 分析文件：`/tmp/imgc048/OriginalHush.dylib`，须与 B3 基线一致：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`。缺失或漂移时对照列记 UNKNOWN，不得用其他文件替代。
- 工具链：`llvm-objdump` + capstone；未用 Theos。

## 1. 宿主身份核验（本轮核心之一）

- 对 `/tmp/imgc048/Blued` 逐项记录：大小、SHA-256、Mach-O 头（filetype、arch、LC_UUID、ncmds、`__text` 大小）、Info.plist/字符串中 `CFBundleShortVersionString` 与 `CFBundleVersion` 的**实际值**（不是只报键名）、内嵌版本/构建标记。判定它到底是哪个 Blued 版本、与 247,569,909 B 的 7.50.3 是否为同一文件；不是则写明差异（大小差、版本值、可能来源），不得写成已确认。
- ObjC 类总数抽查（辅助证据，不是版本身份证明）：统计方法——用 `llvm-objdump --macho --objc-meta` 或等效工具统计 `__objc_classlist` 条目数，记录实际命令与实测值；抽查 5 个类在候选文件中的存在性：BDPrivilegeService、BDShadowPrivilegeController、BDVIPPrivilegeConfigModel（055-P0 §1 涉及的 3 个）+ BDPhotoBrowserBasicCell、BDGlobalConfig（保存闸门对照类）；逐个记录存在/不存在。
- 在沙盒内找其他 Blued 宿主副本：检查 `/root/blued/`（历史记录：宿主 Blued 7.50.3 脱壳版 247,569,909 B 曾在此目录；注意 2026-12-04 沙盒重建后该目录可能已不存在，不存在就如实记「不存在」）。**搜索范围**：搜索沙盒可访问范围内的 Mach-O 候选文件，**不得仅以文件名 `Blued` 或大小 >100 MB 作为唯一筛选条件**；对 `.app` 包，定位其实际可执行文件并关联读取对应 Info.plist，不能只检查包目录名；对每个候选文件记录路径、大小、SHA、Mach-O 关键字段及可取得的版本实际值；明显非 Blued 的候选可按明确依据（如 bundle id、版本串、类名前缀）排除并记录排除依据；搜索范围受权限或挂载限制时，必须记录未覆盖范围，**不得写成「全盘已排查」**。
- 结论只写实测：已确认的 7.50.3 宿主是哪一个文件（路径 + 大小 + SHA + 版本值），或「**沙盒内未找到已确认的 7.50.3 宿主**」（不得把 161.7 MB 文件写成已确认）。

## 2. 055 types 恢复（只用已确认宿主）

- 仅当 §1 确认了 7.50.3 宿主时执行：对 055-P0 §1 的 15 个（类，方法）逐条查该宿主的 class_ro，给出完整 types 编码（如 `c16@0:8` 形态）与实例/类方法区分；查不到的记 UNKNOWN。
- 若 §1 未确认宿主：§2 15 条全记 UNKNOWN，并写明原因（文件不符/未找到），**不得用 `/tmp/imgc048/Blued` 的 161.7 MB 文件查出的签名顶替**。
- 15 行映射来源（防错行铁律）：执行者须从已审结果 `results/task-048-055-p0.md`（内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641`，执行前先核验 SHA）逐行抄录完整类名与方法名，核对 #1–#15 与 replacement 地址一一对应；交付表必须包含完整类名和方法名；**不得凭 replacement 地址或旧印象推定**。核对基准（抄录后须与此表逐行比对一致）：#1 BDPrivilegeService `canGotoSecondLevelViewWithPid:` 0x11c4a0、#2 BDPrivilegeService `isHavingSomePrivilege` 0xd7d78、#3 BDPrivilegeService `isHavingThePrivilege:` 0xd7cf4、#4 BDPrivilegeService `needToBuyPrivilege:sender:` 0xd7dfc、#5 BDShadowPrivilegeController `distanceFromLocation` 0xbac08、#6 BDShadowPrivilegeController `inserShadowSetRecordWithKeyword:` 0xba6c0、#7 BDShadowPrivilegeController `p_confirmAction` 0xba5b8、#8 BDShadowPrivilegeController `selectApplePlacemark:` 0xba2e0、#9 BDShadowPrivilegeController `selectGaodePOI:` 0xba0e4、#10 BDVIPPrivilegeConfigModel `is_filter_ads` 0x11885c、#11 BDVIPPrivilegeConfigModel `is_global_view_secretly` 0x117398、#12 BDVIPPrivilegeConfigModel `is_improve_backlist` 0x1187c8、#13 BDVIPPrivilegeConfigModel `is_view_secretly` 0x118724、#14 BDVIPPrivilegeConfigModel `is_vip_annual_mark` 0x118974、#15 BDVIPPrivilegeConfigModel `is_vip_mark` 0x1188f0。
- 15 行表：# / 类 / 方法 / repl（原版 replacement 地址，不是 orig IMP）/ types / 实例-类区分 / 来源宿主路径。

## 3. 交付物与停止规则

- 交付物：只新增 `results/task-048-055-host.md`（§0 身份核验 + §1 宿主身份核验 + §2 types 表 + 未闭合项）。不得改写任何已有结果文件，不得新增其他文件。
- 停止规则：(1) canonical/分析文件身份核验不通过 → 对照列记 UNKNOWN 后继续，不得停整个任务；(2) 未找到已确认宿主 → §2 全 UNKNOWN，任务仍算完成，不得停在半路也不得编造；最终状态固定为：「**宿主身份恢复未成功；types 恢复按守门规则完成，15/15 UNKNOWN。本任务按规定完成，但宿主恢复目标未达成，后续接线不得启动**。」（区分「任务按停止规则完成」与「宿主已恢复成功」）；(3) 只读：任何情况下不改代码、不编译、不接线、不产包；(4) 结束时间未核实则保持未核实，不得推算或补造；实际 SHA 与 commit 由执行后补记，不预造结果。
- 三项决定性验证问题（GPT 窄审用）：Q1 §1 是否给出 `/tmp/imgc048/Blued` 的版本实际值与 7.50.3 判定依据、是否排查 `/root/blued/` 与其他副本；Q2 §2 types 是否只来自已确认宿主、未确认时是否全 UNKNOWN 而非顶替；Q3 15 行 types 是否逐条有编码与实例-类区分。

## 4. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 18 任务书审查初审（2026-12-05 19:55）：「需修改」，3 项——① §1 宿主搜索范围太窄（不得只搜文件名 Blued 或 >100 MB Mach-O；须查可访问范围内 Mach-O 候选及 .app 内实际 executable 并记录覆盖限制）+ 类总数抽查须明确统计方法与抽查类（只作辅助证据）；② §2 15 行映射须从已核验 SHA 的 055-P0 结果逐行抄录完整类名/方法名并核对；③ §3 未找到已确认宿主的最终状态须固定措辞（区分「任务完成」与「宿主已恢复」）。REV1 已按此修好（§1 搜索范围+类总数方法、§2 抄录核对+15 行核对基准表、§3 最终状态措辞）。GPT 会话 19 窄审复核（2026-12-05 19:57，新会话 https://chatgpt.com/c/6b13fc2f-7fa8-83ec-819e-5885bf8bb35a，会话 18 已达上下文上限）：**「方案可执行」，可直接推 Minis**；三项修改逐项落实，无剩余必须修改内容；本裁决只批准 055-HOST 只读分析轮，不预先认可执行结果，不授权接线、编译或产包。
