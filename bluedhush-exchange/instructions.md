# 任务 048-055-HOST-CORRECTION-3-CLOSURE — CORRECTION-3 事后审查补正（只读增量）REV1

- task_id: 048 · task_revision: 055-HOST-CORRECTION-3-CLOSURE-REV1 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 结果文件：`results/task-048-055-host-correction-3-closure.md`（执行完立即推 GitHub 并报内容 SHA-256；不得改写 055-HOST-CORRECTION-3 / 055-HOST-CORRECTION-2 / 055-HOST-CORRECTION / 055-HOST / 055-P0 / 055-P0-CORRECTION / 任何已有结果文件）
- 本轮只读，不接线、不编包、不产包；-47 零改动；R1 冻结未动。
- 背景：055-HOST-CORRECTION-3 结果（`results/task-048-055-host-correction-3.md`，14,502 B，内容 SHA-256 `0ad5ae7a594e618eb5a325abc4c464cfa69df988d2d8e6cecab1722cc3d3e7b3`）经 GPT 会话 19 事后审查（2026-12-05 21:42）裁决「需补做」——两项原始统计矛盾已实质解决（classlist 13/1/29、UTF-16LE 14 次命中定性为插件文案 7.50.0），但仍有三项证据记录缺口。本轮为**只读增量补证**，只闭合这三项：(1) 6 个 .a 的五类命中依据；(2) 14 次 UTF-16LE 命中的原始十六进制窗口；(3) classlist 实际命令记录。**不需要重扫全部 43 个候选，不需要重新做 14 次命中搜索，不需要重写原始 43 行候选表。**055 接线轮继续冻结。

## 0. 身份核验（canonical、分析文件与 CORRECTION-3 结果文件，先做）

- canonical：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，须为 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64，四项全过方可继续。**归档记录须写完整 LC_UUID，不得用省略号截断。**
- 分析文件：`/tmp/imgc048/OriginalHush.dylib`，须与 B3 基线一致：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`。缺失、大小不符或 SHA-256 漂移时，如实报告并停止本任务，不得使用其他文件替代，也不得继续给出依赖该分析文件的比较结论。
- CORRECTION-3 结果文件：内容 SHA-256 须为 `0ad5ae7a594e618eb5a325abc4c464cfa69df988d2d8e6cecab1722cc3d3e7b3`（14,502 B）；不一致时如实报告并停止，不得凭印象补做。
- CORRECTION-2 结果文件：内容 SHA-256 须为 `47e60a8df39ff2e9ee4b284d76fbcae212dadeb537feaee977ca8cad7f0e7ced`（15,908 B）；不一致时如实报告并停止。

## 1. 六个 .a 的五类命中依据（补 §1）

- CORRECTION-3 §1 表把 6 个 `.a` 文件（`/root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/libc++experimental.a`、`/root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/swift/libswiftAuthenticationServicesSwiftSDKOverlay.a`、`/root/theos/vendor/lib/libroot.a`、`/root/theos/vendor/lib/libroot_oldabi.a`、`/root/theos/vendor/lib/iphone/rootless/libroot.a`、`/root/theos/vendor/lib/iphone/rootless/libroot_oldabi.a`）的 classlist 记为解析失败 UNKNOWN（fat/archive 容器，解析器不支持归档），但同一批文件的五类命中结果却全部写为 0/5——解析器无法解析归档中的类表，不等于已证明归档中不存在五个指定类（BDPrivilegeService / BDShadowPrivilegeController / BDVIPPrivilegeConfigModel / BDPhotoBrowserBasicCell / BDGlobalConfig）。
- **补证规则**：若这 6 个 .a 已通过独立方法检查五个指定类（例如逐个读取 archive member 并检查类名 / ObjC 元数据），补充具体命令、方法与证据，逐个文件给出五类命中结果；若未通过独立方法检查，**将这 6 个文件的五类命中结果改为 UNKNOWN**（不得把解析失败写成没有指定类）。其余 37 个已完成检查的候选（/tmp/imgc048/Blued 5/5 + 其余 36 个 0/5）维持原结果，不得改动。候选总数勾稽：43 = 1（5/5）+ 36（0/5）+ 6（.a 待独立核验）；若六个 .a 最终全部采用 UNKNOWN，正确汇总为 **37 个已证实（1 个 5/5、36 个 0/5）+ 6 个 UNKNOWN**。
- **独立检查覆盖标准**：若采用逐个读取 archive member 的方法，**必须覆盖该归档内全部可读取成员及其相关架构切片，不得只抽查部分成员**；对无法读取或无法解析的成员，须记录具体原因；无法证明完整覆盖时，不得将对应类标记为不存在（只能给 UNKNOWN）。负面结论比正面结论要求更高：找到一个成员包含指定类，可以证明存在；没找到某个类，只有在完整检查范围后才能证明不存在。
- **六个 .a 的身份守门**：补证前须核对六个 .a 的当前完整 SHA-256 与 CORRECTION-3 §1.3 对应行一致；若原文件已漂移，不得拿不同版本的归档来补证原结果，漂移的文件记 UNKNOWN 并如实说明。
- 明确结论：在补证前，「其余 42 个均为 0/5」不得作为全部已证实的结论；补证后写明修正后的五类命中汇总（例如「37 个已证实（1 个 5/5、36 个 0/5）+ 6 个 UNKNOWN」或逐个独立检查后的实际数字）。

## 2. UTF-16LE 原始十六进制窗口（补 §2）

- **源文件身份守门（先做）**：对 14 次命中涉及的全部源文件，先按 CORRECTION-3 §1.3 候选表核验完整文件路径、大小及完整 SHA-256；**只有大小和完整 SHA 均一致时**，才允许按原记录偏移读取原始字节窗口；若漂移或丢失则标记 UNKNOWN，**不得替换文件或重新搜索冒充原始证据**。补证表须使用完整文件路径，不得继续使用「...」缩写。
- 对 CORRECTION-3 §2 表中的 **14 次命中逐条补充原始十六进制窗口**：命中偏移前 16 字节与命中后 16 字节的原始十六进制内容（即命中点前后各 16 B 的 hex dump），保留已有偏移、所属 section（__TEXT,__ustring；.o 无 segment 名）与解码后的字符串上下文。**可读字符串上下文不能替代原始十六进制窗口**。
- 搜索口径与去重规则与 CORRECTION-3 一致：三个字符串 `7.50.3` / `7.50` / `750.3` 各自按 UTF-16LE（ASCII 字符 + `00` 字节）搜索，不去重跨串，同一偏移因包含关系重复命中分别列出；最终 14 次命中须与 CORRECTION-3 表的统计口径一致，并写明采用的计数口径。
- 命中性质判定维持 CORRECTION-3 结论（14 次全部是插件 `__ustring` 文案中的 `7.50.0` 字样，与宿主版本无关，非随机巧合，不能作版本证据），补齐原始十六进制窗口后才算完整证据归档。

## 3. classlist 实际命令记录（补 §1 方法）

- 补充本轮 CORRECTION-3 实际使用的工具命令、Python 脚本入口及关键参数（例如 llvm-objdump 的实际调用、Python MachO 解析脚本的入口文件与参数、section 大小除以 8 的具体计算过程），特别是 6 个 .a 归档解析失败的实际记录（实际命令与输出/报错原文）。
- **没有保存的执行记录，明确标注「未核实」，不得事后编造。** 只需如实补充本轮已有执行记录，不需要重新扫描全部 43 个候选。

## 4. 交付物与停止规则

- 交付物：只新增 `results/task-048-055-host-correction-3-closure.md`（§0 身份核验 + §1 六个 .a 的五类命中依据 + §2 14 次命中的原始十六进制窗口 + §3 实际命令记录 + 未闭合项）。不得改写任何已有结果文件，不得新增其他文件；不得修改 CORRECTION-3 的结论——本轮只补证据记录，不重做统计核验。
- 停止规则：(1) canonical/分析文件/CORRECTION-3 结果文件/CORRECTION-2 结果文件任一核验不通过 → 如实报告并停止，不得凭印象补做；(2) 只读：任何情况下不改代码、不编译、不接线、不产包；不得修改 HushLicense 源码、配置或既有构建产物；(3) 结束时间未核实则保持未核实，不得推算或补造；实际 SHA 与 commit 由执行后补记，不预造结果。
- 三项决定性验证问题（GPT 窄审用）：Q1 六个 .a 的五类命中结果是否有独立检查依据（独立检查须覆盖归档全部成员及相关架构切片，不完整只能给 UNKNOWN；六个 .a 的当前完整 SHA 须与 CORRECTION-3 §1.3 一致），其余 37 个候选结果是否维持（1 个 5/5、36 个 0/5），汇总是否为 37 个已证实 + 6 个 UNKNOWN（或逐个独立检查后的实际数字）；Q2 14 次命中是否逐条补齐命中前后各 16 字节原始十六进制窗口（先过源文件身份守门：完整路径、大小、完整 SHA 与 CORRECTION-3 一致方可按原偏移读取，漂移或丢失记 UNKNOWN，补证表用完整路径），统计与定性是否维持；Q3 实际命令记录是否如实补充（无保存记录是否标注未核实、未补造）。

## 5. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 19 结果事后审查（2026-12-05 21:42）：055-HOST-CORRECTION-3「需补做」——两项原始统计矛盾已实质解决（classlist 13/1/29、UTF-16LE 14 次命中定性为插件文案 7.50.0），但三项证据记录缺口须补：① 6 个 .a 的五类命中结果缺少独立依据（classlist 解析失败 UNKNOWN 却写成 0/5）；② 14 次 UTF-16LE 命中没有提供任务书要求的原始十六进制字节窗口（只给了可读字符串上下文）；③ classlist 实际命令记录缺失（只写了工具链与解析方法，无实际命令/脚本入口/参数）。不需要重扫全部 43 个候选，不需要重新做 14 次命中搜索，不需要重写原始 43 行候选表；建议另立只读 055-HOST-CORRECTION-3-CLOSURE 增量补证任务，仅闭合以上三项。055 接线轮继续冻结；055-HOST-UPLOAD-VERIFY 已确认 7.50.3 宿主。

GPT 会话 19 任务书审查（2026-12-05 ~22:07）：CLOSURE 任务书「需修改」——三项定点修改：① §1 候选数量错误：初稿写「其余 36 个已完成检查的候选（1 个 5/5 + 35 个 0/5）」，正确为 43 − 6 = 37（1 个 5/5 + 36 个 0/5），若六个 .a 全部 UNKNOWN 则为 37 个已证实 + 6 个 UNKNOWN；② §1 增加 .a 独立检查覆盖标准（全成员 + 相关架构切片，不完整只能 UNKNOWN，同时核对六个 .a 原始完整 SHA）；③ §2 增加 14 次命中源文件身份守门（先核对完整路径、大小、完整 SHA，漂移或丢失记 UNKNOWN，不得替换或重搜，补证表用完整路径）；Q1/Q2 同步修正。其余部分全部通过，不需要重写。REV1 已按以上三项定点修改。
