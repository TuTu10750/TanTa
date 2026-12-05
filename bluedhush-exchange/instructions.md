# 任务 048-055-HOST-TYPES-RECOVERY — 055-P0 十五行宿主 types 恢复（只读）REV1

- task_id: 048 · task_revision: 055-HOST-TYPES-RECOVERY-REV1 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 结果文件：`results/task-048-055-host-types-recovery.md`（执行完立即推 GitHub 并报内容 SHA-256；不得改写 055-HOST-UPLOAD-VERIFY-CORRECTION-2 / 055-HOST-UPLOAD-VERIFY-CORRECTION / 055-HOST-UPLOAD-VERIFY / 055-HOST-CORRECTION-3-CLOSURE-2 / 055-HOST-CORRECTION-3 / 055-HOST-CORRECTION-2 / 055-HOST-CORRECTION / 055-HOST / 055-P0 / 055-P0-CORRECTION / 任何已有结果文件）
- 本轮只读，不接线、不编包、不产包；-47 零改动；R1 冻结未动。
- 背景：055-P0 结果（`results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641`）已核验 15 条 hook 的 replacement 存在与安装/orig 一一对应，但 **15 行的 types 全部 UNKNOWN**（当时无已确认宿主，任务书铁律禁止用未确认宿主的类型替代）。宿主现已由 UPLOAD-VERIFY 确认（结论 (a)，IPA 容器 247,569,909 B / SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`；内层可执行 161,699,808 B / SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`），UPLOAD-VERIFY-CORRECTION 链已于 2026-12-05 23:22 经 GPT 会话 20 事后审查「阶段性通过」闭合（§2 清单机器验证完成）。本轮**只做 15 行 types 恢复**，为 055 接线轮提供类型证据；**本轮不批准接线**，接线须另立实施轮并另行审查。055 接线轮继续冻结。

## 0. 身份核验（canonical、分析文件、已确认宿主与相关结果文件，先做）

- canonical：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，须为 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64，四项全过方可继续。**归档记录须写完整 LC_UUID，不得用省略号截断。**
- 分析文件：`/tmp/imgc048/OriginalHush.dylib`，须与 B3 基线一致：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`。缺失、大小不符或 SHA-256 漂移时，如实报告并停止本任务，不得使用其他文件替代，也不得继续给出依赖该分析文件的比较结论。
- 055-P0 结果文件：内容 SHA-256 须为 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641`（11,697 B）；055-P0-CORRECTION 结果文件：内容 SHA-256 须为 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（5,158 B，64 位完整 SHA-256）。任一不一致时如实报告并停止，不得凭印象补做。
- UPLOAD-VERIFY 结果文件：内容 SHA-256 须为 `64523dbeca694dd728fe81707b5ea3a083274544611fa2d764aece18431fb948`（6,725 B）；UPLOAD-VERIFY-CORRECTION 结果文件：内容 SHA-256 须为 `0f25c9a9c194d189ce2bab8e019723327eca794b9c75836d8301f832571ef228`（4,162 行，303,492 B）；UPLOAD-VERIFY-CORRECTION-2 结果文件：内容 SHA-256 须为 `0cf4196ba708c3fd3be3ad277a6c08f8ccdd9d98dbaf588740c5dbe68337c48a`（5,407 B）。任一不一致时如实报告并停止，不得凭印象补做。
- 宿主 IPA：完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B / SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`；大小或 SHA 漂移时如实报告并停止，不得用其他文件替代。**路径必须用完整绝对路径，不得用相对路径或工作目录推断。**
- 内层可执行：`/tmp/uv_work/Blued` 须存在，161,699,808 B / SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；**若不存在或 SHA 不符，先从已核验 IPA 只读重新解包并复核（大小 + 完整 SHA-256 + LC_UUID `5011EF41-3065-3A51-9104-C30C54190D58` + MH_MAGIC_64 ARM64 EXECUTE + ncmds 146）后再开始**；重解后仍不符时如实报告并停止，不得用其他文件替代。

## 1. 十五行 types 恢复（本轮唯一实质项）

验收标准（逐项执行并逐项记录结果）：

1. **目标清单（15 行，055-P0 原表，类 + 方法名 + 原版 replacement 地址——地址为原版 dylib 侧引用，仅作行标识，不得当作宿主地址使用）**：
   - #1 `BDPrivilegeService canGotoSecondLevelViewWithPid:`（repl 0x11c4a0）
   - #2 `BDPrivilegeService isHavingSomePrivilege`（repl 0xd7d78）
   - #3 `BDPrivilegeService isHavingThePrivilege:`（repl 0xd7cf4）
   - #4 `BDPrivilegeService needToBuyPrivilege:sender:`（repl 0xd7dfc）
   - #5 `BDShadowPrivilegeController distanceFromLocation`（repl 0xbac08）
   - #6 `BDShadowPrivilegeController inserShadowSetRecordWithKeyword:`（repl 0xba6c0）
   - #7 `BDShadowPrivilegeController p_confirmAction`（repl 0xba5b8）
   - #8 `BDShadowPrivilegeController selectApplePlacemark:`（repl 0xba2e0）
   - #9 `BDShadowPrivilegeController selectGaodePOI:`（repl 0xba0e4）
   - #10 `BDVIPPrivilegeConfigModel is_filter_ads`（repl 0x11885c）
   - #11 `BDVIPPrivilegeConfigModel is_global_view_secretly`（repl 0x117398）
   - #12 `BDVIPPrivilegeConfigModel is_improve_backlist`（repl 0x1187c8）
   - #13 `BDVIPPrivilegeConfigModel is_view_secretly`（repl 0x118724）
   - #14 `BDVIPPrivilegeConfigModel is_vip_annual_mark`（repl 0x118974）
   - #15 `BDVIPPrivilegeConfigModel is_vip_mark`（repl 0x1188f0）
2. 对每一行，在已确认宿主内层可执行（`/tmp/uv_work/Blued`）的 ObjC 元数据中定位该类及其方法列表（class_ro）：先确认类存在于宿主类表，再确认方法存在于该类的方法列表；**逐行记录类型编码原文**（types 字符串逐字抄录，不得转写、不得按默认模板补全、不得按方法名推断）。
3. 分级：类存在 + 方法存在 + 类型编码已读出 → **DIRECT**；类未找到、方法未找到、元数据无法读取、或类型编码无法确认时，均记 **UNKNOWN**；可在证据备注中记录具体观察（如类未找到、方法未找到），但不得将其作为 DIRECT，也不得用其他二进制或 SDK 推导冒充 DIRECT；SDK 头文件推导如有，单列 CORROBORATED 并与 DIRECT 严格区分。执行时须记录实际读取的是类的 class_ro 还是 metaclass 的 class_ro；若目标方法不在指定元数据中，不得改用其他来源冒充 DIRECT。
4. 逐行记录证据定位依据：宿主类名、方法列表来源（class_ro 偏移或工具输出）、类型编码原文、读取所用的工具与命令（须给出实际命令，不得只写工具链名称）。
5. 不重做 055-P0 的 replacement 存在性核验、不重数 switch_local_vip 的 15 处 xref、不重做归属判定（055-P0 结论维持）；本轮只恢复 types。
6. 验收：15 行逐行有类型编码原文或明确 UNKNOWN；汇总表须列 15 行的类/方法/类型编码原文/分级/证据定位，不得只报总数。

## 2. 交付物与停止规则

- 交付物：只新增 `results/task-048-055-host-types-recovery.md`（§0 身份核验 + §1 十五行 types 恢复表 + 未闭合项）。不得改写任何已有结果文件，不得新增其他文件；不得修改 055-P0 的结论——本轮只补 types 证据，不重新确认 replacement 存在性与归属。
- 停止规则：(1) canonical/分析文件/相关结果文件/宿主 IPA/内层可执行任一核验不通过（重解后仍不符）→ 如实报告并停止，不得凭印象补做；(2) 只读：任何情况下不改代码、不编译、不接线、不产包；不得修改 HushLicense 源码、配置或既有构建产物；**本轮不批准接线**，接线须另立实施轮并另行审查；(3) 结束时间未核实则保持未核实，不得推算或补造；实际 SHA 与 commit 由执行后补记，不预造结果。
- 三项决定性验证问题（GPT 窄审用）：Q1 15 行是否逐行有类型编码原文或明确 UNKNOWN（类/方法/类型编码原文/分级/证据定位是否逐行齐全）；Q2 类型编码是否来自已确认宿主内层可执行的 class_ro（是否逐字抄录、无默认模板补全、无方法名推断、无原版/分析文件类型替代、无 SDK 推导冒充 DIRECT）；Q3 内层可执行是否存在性与 SHA 是否先核验（缺失或不符时是否先从已核验 IPA 只读重解并复核后再开始）。

## 3. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 20 任务书审查（2026-12-05 23:33）：TYPES-RECOVERY 任务书「需修改」——两项：① §0 的 055-P0-CORRECTION SHA-256 只有 58 个十六进制字符（父侧转录时漏了 6 个字符 `7cd76a`，已从本地存档文件重新取回完整 64 位 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e` 并同步核对文件大小 5,158 B，未自行补齐或猜测）；② §1 第 3 项括号措辞矛盾（「不得记为「不存在」以外的结论」与前文记 UNKNOWN 矛盾，已按裁决改写：类/方法未找到、元数据无法读取、或类型编码无法确认时均记 UNKNOWN，具体观察只记证据备注、不得作 DIRECT，不得用其他二进制或 SDK 推导冒充 DIRECT；执行时记录读取的是类的 class_ro 还是 metaclass 的 class_ro，目标方法不在指定元数据中时不得改用其他来源冒充 DIRECT）。其余全部通过（范围、不预先批准接线、各身份核验、15 行 types 证据标准、交付物与停止规则）。修正后任务范围及停止规则可接受；本次审查不批准接线，055 接线轮继续冻结。

GPT 会话 20 结果事后审查（2026-12-05 23:22）：055-HOST-UPLOAD-VERIFY-CORRECTION-2「阶段性通过」——§0 六重身份核验通过；§1 七项验收全部通过（namelist 4,097 条原序无去重；清单提取 4,097 行、歧义 0、仅 §2 代码块内按首个制表符切分、无清洗；编号严格连续 1–4,097；决定性验证 ReportedPaths == ZIP.namelist() 为 True，无差异项；重复数量两侧均为 0；关键路径 Info.plist 两侧第 5 条、Blued 两侧第 4,097 条；摘要 SHA-256 两侧同为 c6ad508a…，仅作辅助）；§2 /proc 扫描覆盖通过（原轮日志缺失记「未核实」，未补造、未重扫，符合任务书规定；不影响阶段性通过——本轮真正要闭合的唯一未闭合项是 §2 清单机器验证，不能因附带记录项保留 UNKNOWN 而要求做任务书明确禁止的重扫）；§3 未闭合项通过。最终确认：① UPLOAD-VERIFY-CORRECTION 链就此闭合（原先唯一未闭合的 §2 清单机器验证已完成）；② 下一轮 types 恢复可以按任务书 §3 第 2 项启动，开始前必须先核验 /tmp/uv_work/Blued 的存在性、161,699,808 B 大小及完整 SHA-256 fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561，若文件缺失或不符须从已核验 IPA 重新解包并复核后再继续；③ 055 接线轮仍继续冻结，本轮只闭合宿主上传清单的机器审计证据，不构成接线、编译、产包或运行时核验授权。055 接线轮继续冻结。
