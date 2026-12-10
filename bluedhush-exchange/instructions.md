# 任务书：REV27-P0 离线符号化现有调用栈（REV27-P0-REV1）

Tag: `REV27-P0-OFFLINE-SYMBOLIZE`
task_revision: `REV27-P0-REV1`
宿主：Blued 7.50.3（脱壳 Mach-O，见 §1）
基线：本轮不改源码、不编译、不产包，无代码基线。参考材料：Ai-TuTu 仓库 `projects/bluedhush/BHProbeRev26M.m`（REV26 合并探针源码，分支 `rev26m1` / main `c59f71f`，只读引用，见 §2）；TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（076 方法表，15,486,647 B，SHA-256 `85a51876…fa1fd`，只作交叉确认，见 §3.5）；真机日志 `BHOverlay-8aed854e.log`（6,111 行，2026-12-10 23:02:15–23:04:43 CST，32 个调用栈样本原文以本任务书 §3 所列表为准，不再另传日志文件）
归档：主报告 `bluedhush-exchange/results/rev27-p0-symbol-map.md` + 映射表 `bluedhush-exchange/results/rev27-p0-address-map.csv`；Minis 执行完立即推 GitHub，不等 GPT 审过才推；`builds/` 本轮不动
任务性质：离线只读调查（Altare 沙箱内，不碰手机、不碰真机）；产物性质：地址→方法映射表；是否允许修法：禁止；是否允许编新探针：禁止；是否允许改变宿主业务行为：禁止

## §0 证据锚点（只读对照，不靠猜）

1. **GPT 第四轮裁决**（`gpt-debate-r26m1-device-verdict.md`，会话 28，2026-12-10 23:15–23:17）：**不批准修法，允许进入定点补证。** 下轮命名 `REV27-SELECTOR-AND-DATAFLOW-CLOSURE`，目标只有一个：把现有证据从“裸地址和数值关系”推进到“可复核的宿主 selector 和数据流”。P0 为最优先：离线符号化现有栈——必须交付现有 25+4+3 样本的地址映射表。裁决原文三点校正：符号化是 P0 但不是全部（翻出 selector 后还要证它真生产了 109、真写进身边页、只影响身边页）；H1 是“未判别、搁置”不是死（不再等无卡片对照，只靠调用链判）；`bd_setFrame:` 不能当修法落点（只是最终写入入口，不是业务层应用方法）。subtract-109 的修法落点必须有两个真实宿主 selector（生产 + 应用），且须经 P1–P3 证实，目标 168pt（277−109），不是 176。三条停止条件全保留，新增一条：生产/应用路径无法分别确认、或只能改通用 UIView / UIScrollView 层则不批。
2. **R26M1 真机证据已验**（`r26m1-device-analysis.md`，2026-12-10 23:02–23:05，build `074R26M1`，base `7e111ecf4def33cf7abbe83417a17dba6eac83cf`）：**109 仍未定位到代码来源。** 五项判定：CITY-GATE 门控成立（左滑 4 次进同城、4 次返回，tab[1] 字符串身份未确认、CG-1c 快照未采到两处小缺口）；H-PROD 未定位（total−footer−top=109 在 10/10 行成立，但只有稳态 C 的 10 行采样，调用栈全是未符号化的裸地址）；H-APPLY 写入口确认是 `bd_setFrame:`，但 BVC 侧具体方法未确认，且两次高度变化写入混进了我们自己的 `BHProbeAdsModel`；H-SWITCH-WRITE 写入时机在 refreshUI（0→101），内部具体方法未定位；H1 未判别（无无卡片态对照）。白块仍 277，crash 0。32 个调用栈样本（H-PROD 25 行、H-APPLY 4 行、H-SWITCH-WRITE 相关 3 行）原文见本任务书 §3。
3. **原工程对照已做，本轮不新增对照需求**：老师原版 Hush 5.19.4 与第三方 BluedEnhancer 2.20.3 均无针对身边页白块 / 109 / totalHeight 的已知处理（见 `same-city-swipe-investigation.md` 与 `github-research-white109-samecity.md`）；GitHub 公开检索亦无任何仓库 hook 过第三方 App 的计算型 header 高度 getter。本轮是离线符号化，不涉及原版对照的新工作；后续修法必须融进我们自己的插件结构和运行时补丁机制，**REV10 直接照抄致栈溢出闪退是教训**。
4. **TopFix 四边约束已闭合**（GPT 第二次回复，针对 2026-12-10 23:15 补发的 FLEX 截图）：TopFix `0x1297d6400` 约束数组共 4 条，全是内层 UITableView `0x11fbb9c00` 的四条边贴 TopFix 四条边，无 constant、无 multiplier、无高度约束，与 REV26-PRE 19:26 的 4 条一致；TopFix 的 67pt 不是由这组约束算出来的，内部没有通过这组约束隐藏额外的 109pt。**本轮不重复采 TopFix 约束，不要求 Arue 再开 FLEX 详情页。**
5. **Arue 约束（2026-12-10 23:11–23:26 亲口确认）**：插件开着卡片一直被杀成白块，自然无卡片态碰不到（H1 对照记碰不到，不再试）；他都是直接覆盖安装，嫌换来换去麻烦（本轮是离线任务，**不需要他装包、不需要他重装 REV22**，只闪退回滚时才提）；TopFix 在 FLEX 里他不会开（约束类手工活不再派给他）；**宿主二进制已定位：脱壳 IPA 在 Altare 沙箱 `/root/blued7503.ipa`（247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`），Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa` 是同一文件（Git LFS 存，2026-12-10 23:30 入库；来源：Arue 提供的脱壳包，2026-10-02）**。任务书仍要求从 IPA 里解出 Mach-O 再逐项验过（见 §1），不得假设解出的二进制版本、架构、解密状态。

## §1 步骤 1——定位并验二进制（先验再用，不过就停）

1.1 首选候选：沙箱 `/root/blued7503.ipa`（脱壳 IPA，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`；Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa` 是同一文件，Git LFS 存；来源：Arue 提供的脱壳包，2026-10-02）。先核对该 IPA 文件的 SHA-256 与上述值一致，再从中解出 `Payload/Blued.app/Blued` 可执行文件；若该路径不存在、SHA 对不上、或解出的 Mach-O 验不过（§1.2），再在沙箱内搜索其他候选（例如 `find /root -iname '*blued*' -type f`、已解包的 `.app` 目录、脱壳产物目录），找到几个候选就逐个验，不得只取第一个就当作对的。
1.2 逐项核验，全部通过才能进入 §3；任一项不过即按 §5 停止并报告，不得硬查：
- 版本：必须是 Blued **7.50.3**（核对 `CFBundleShortVersionString` / `CFBundleVersion`，或二进制内版本串；版本不对即停）；
- 架构：必须是 **arm64 单架构**（`lipo -info` / `file` 核对；含 x86_64 或多架构即停）；
- 已解密：`LC_ENCRYPTION_INFO` / `LC_ENCRYPTION_INFO_64` 的 `cryptid` 必须 == 0（加密的即停——App Store 官方包是 FairPlay 加密的，直接解不开，不得拿加密包硬查）；
- 身份：记录 Mach-O **UUID**（`LC_UUID`）、**SHA-256**、**文件大小**、沙箱内完整路径，写进主报告 §1；
- 不得把宿主二进制推上 TanTa（公开仓库）：只记录 UUID / SHA-256 / 大小 / 偏移映射结果，**绝不上传二进制本身**；也不得把二进制拷出沙箱到本地工作区。
1.3 匹配性说明（写进主报告，不得跳过）：本轮真机日志的 Blued 栈行**没有记录宿主 image UUID**（只有 CoreFoundation 行带 UUID），所以“二进制与日志同一份”不能只凭版本号认；§3 映射完成后必须用映射一致性反证——24 个 Blued 帧的偏移若全部落在合理的 ObjC 方法 IMP 地址范围内（见 §3.4），才算匹配；若多帧落在字符串、常量区或方法范围之外，即判定二进制与日志不匹配，按 §5 停止并报告，不得强行出表。

## §2 步骤 2——先对偏移口径（口径不明就两种都列，不要猜一个去查）

2.1 到 Ai-TuTu 仓库沙箱检出里找到探针源码 `projects/bluedhush/BHProbeRev26M.m`（REV26 合并探针，分支 `rev26m1` / main `c59f71f`），**逐行读出打印调用栈的那几行格式串**，把格式串原文抄进主报告 §2。只读，不改源码、不编译。
2.2 确认 `Blued 0x… +<偏移>` 这一行里第二个数字的语义：到底是**文件偏移**（地址减去 slide 后的 image 基址，即 Mach-O 文件内的偏移），还是 **slide 相对值**（地址减去不含 slide 的 `0x100000000` 基址），或是其他（例如相对 __TEXT 段基址）。只认源码里的计算方式，不得凭 `backtrace_symbols` 的默认格式猜。
2.3 一致性复核（必须做，写进主报告）：对 §3 的 24 个 Blued 帧逐一验算——是否存在**同一个** image 基址，使得全部 24 行的“打印地址 − 基址 = 打印偏移”同时成立；若存在，记下该基址与口径结论；若不存在（个别行对不上），逐行列出对不上的帧与差值，**两种口径的映射结果都列出**，不得只挑一种去查、把另一种藏起来。
2.4 口径定不下来（源码找不到、格式串含糊、复核对不上）就停在 §2，报告“偏移口径未确认 + 已试的两种口径 + 各自的映射草表”，不得进入 §3 猜着查。

## §3 步骤 3——逐帧映射（32 个样本，每一帧都映射；猜的不算）

3.1 样本总表（全部取自 `BHOverlay-8aed854e.log`，2026-12-10 23:02:16–23:04:35；**共 32 个样本**：H-PROD 25 行、H-APPLY 4 行、H-SWITCH-WRITE 相关 3 行；f1 全是我们自己的探针安装帧 `BHProbeRev26MInstall`，已知，无需映射，但 CSV 里要逐行标明）：

**H-PROD p_totalHeight stack（10 行，3 种不同栈形）：**
- P-A ×4：f2 `Blued 0x0000000100e6cfc8 Blued + 348104`；f3 `Blued 0x0000000100e6ccdc Blued + 347356`；f4 `Blued 0x0000000100e6cb70 Blued + 346992`；f5 `Blued 0x0000000100e6ca64 Blued + 346724`
- P-B ×1：f2 `Blued 0x0000000101388d44 Blued + 5705028`；f3 `Blued 0x00000001013882f0 Blued + 5702384`；f4 `Blued 0x00000001015d2820 Blued + 8103968`；f5 `Blued 0x000000010123588c Blued + 4315276`
- P-C ×5：f2 `Blued 0x0000000101388d44 Blued + 5705028`；f3 `Blued 0x000000010138869c Blued + 5703324`；f4 `Blued 0x0000000101941ecc Blued + 11706060`；f5 `Blued 0x0000000100e82950 Blued + 436560`

**H-PROD totalHeight stack（15 行，4 种不同栈形）：**
- T-A ×4：f2 `Blued 0x0000000100e48500 Blued + 197888`；f3 `Blued 0x0000000100e6ccfc Blued + 347388`；f4 `Blued 0x0000000100e6cb70 Blued + 346992`；f5 `Blued 0x0000000100e6ca64 Blued + 346724`
- T-B ×5：f2 `Blued 0x0000000100e48500 Blued + 197888`；f3 `Blued 0x000000010193dfa4 Blued + 11689892`；f4 `Blued 0x000000010107c25c Blued + 2507356`；f5 `Blued 0x000000010270cc0c Blued + 26168332`
- T-C ×5：f2 `Blued 0x0000000100e48500 Blued + 197888`；f3 `Blued 0x00000001019420dc Blued + 11706588`；f4 `Blued 0x0000000100e82950 Blued + 436560`；f5 `Blued 0x0000000101475030 Blued + 6672432`
- T-D ×1（23:04:35，FLEX 触发的读取，非宿主自然调用链，单独标注）：f2 `CoreFoundation 0x000000019db81554 9426FC9A-B36C-3096-B836-D17D6744A75B + 615764`；f3 `CoreFoundation 0x000000019db818a0 9426FC9A-B36C-3096-B836-D17D6744A75B + 616608`；f4 `libFLEX.dylib 0x000000010e3e03c0 FLEXConstructorsShouldRun + 15676`；f5 `libFLEX.dylib 0x000000010e3dff08 FLEXConstructorsShouldRun + 14468`

**H-APPLY bd_setFrame 值行（4 行）与栈行（1 行，23:02:16）：**
- 值行 V1（23:02:16，176→277）：caller0 `Blued 0x0000000100e1f338 Blued + 29496`；caller1 `Blued 0x0000000100e48598 Blued + 198040`；caller2 `BluedHush.dylib BHProbeAdsModel + 1396`（自家插件模块，见 §3.6）
- 值行 V2（23:02:16，277→277）：caller0 `Blued 0x0000000100e1f338 Blued + 29496`；caller1 `UIKitCore 0x00000001a24c00b8 AAC84A00-13AB-3B06-B622-A4E676971EB8 + 7823544`；caller2 `Blued 0x0000000100e485d0 Blued + 198096`
- 值行 V3（23:02:17，77→277）：与 V1 同一组 caller（caller0 `Blued 0x0000000100e1f338 Blued + 29496`；caller1 `Blued 0x0000000100e48598 Blued + 198040`；caller2 `BHProbeAdsModel + 1396`）
- 值行 V4（23:02:17，277→277）：与 V2 同一组 caller（caller0 `Blued 0x0000000100e1f338 Blued + 29496`；caller1 `UIKitCore 0x00000001a24c00b8 AAC84A00-13AB-3B06-B622-A4E676971EB8 + 7823544`；caller2 `Blued 0x0000000100e485d0 Blued + 198096`）
- 栈行（23:02:16，6 帧）：f1 `BluedHush.dylib 0x000000010b0d06c0 BHProbeRev26MInstall + 10128`；f2 `Blued 0x0000000100e1f338 Blued + 29496`；f3 `Blued 0x0000000100e48598 Blued + 198040`；f4 `BluedHush.dylib 0x000000010b0c5404 BHProbeAdsModel + 1396`；f5 `Blued 0x0000000100e48508 Blued + 197896`；f6 `Blued 0x000000010193dfa4 Blued + 11689892`

**H-SWITCH-WRITE caller1（3 行）：**
- refreshUI（23:02:16，changed=1，0→101，全日志唯一一次）：caller0 `BluedHush.dylib 0x000000010b0d0b0c BHProbeRev26MInstall + 11228`（自家探针）；caller1 `Blued 0x000000010193af74 Blued + 11677556`
- layoutSubviews（23:02:16，changed=0，101→101）：caller0 `BluedHush.dylib 0x000000010b0d0a14 BHProbeRev26MInstall + 10980`（自家探针）；caller1 `UIKitCore 0x00000001a1d555f4 AAC84A00-13AB-3B06-B622-A4E676971EB8 + 46580`
- p_setupDisplayData（23:02:17，changed=0，101→101）：caller0 `BluedHush.dylib 0x000000010b0d0c04 BHProbeRev26MInstall + 11476`（自家探针）；caller1 `Blued 0x0000000101388d1c Blued + 5704988`

3.2 去重后待映射的不同帧共 **37 帧**：Blued 24 帧（§3.1 所列全部 Blued 地址去重）、系统/FLEX 6 帧（UIKitCore ×2、CoreFoundation ×2、libFLEX ×2）、自家探针 7 帧（`BHProbeRev26MInstall` ×6——p_totalHeight / totalHeight / bd_setFrame 三处安装帧 + H-SWITCH-WRITE 三行 caller0、`BHProbeAdsModel` ×1，已知，不用查，但 CSV 里要逐行标明“自家探针，无需映射”）。CSV 必须一帧一行，37 行全有，不得只映射“看起来重要”的几帧、把其余帧漏掉。
3.3 映射方法（按 GPT Q1 §3 裁决，顺序执行）：
- 先用符号表：`atos` / `nm` / `llvm-objdump --syms` 对 §2 确认的偏移做符号查询；符号表里没有的，再走 ObjC 元数据。
- 再用 ObjC 类元数据 + IMP 地址范围 + 反汇编交叉确认：解析宿主二进制的 `__objc_classlist` / `__objc_methlist`，建 IMP 地址→（类，selector）映射；待查偏移必须落在某个方法的 IMP 地址范围内（IMP 起始 ≤ 偏移 < 下一方法 IMP 起始或方法实现结束地址），才可写成该方法的 selector；同时反汇编该方法实现，确认其行为与调用位置一致（例如调用 totalHeight 的帧，其反汇编里应出现对 totalHeight getter 的调用）。
- stripped 方法（符号表里无名）只能用上一条的元数据 + 反汇编交叉确认；两种方法互相印证不上的一律写无法映射，不得只凭“这个地址附近有个方法”写上去。
- **“附近的方法”不算调用者**：对于一个调用栈地址，只有在确认它确实对应某个方法的 IMP 或方法代码范围时，才可以写成该方法的 selector；不得把相邻方法的 selector 当成调用者。
3.4 映射一致性（写进主报告）：全部 24 个 Blued 帧映射完成后，逐帧核对偏移是否落在方法实现范围内；若某帧落在字符串、常量区、或两个方法之间无法归属的空隙，记“无法映射 + 原因”，不得硬塞进最近的方法。24 帧里若超过半数无法归属，判定二进制与日志不匹配，按 §5 停止。
3.5 `objc_meta` 交叉确认（只作确认，不作反查）：候选 selector 得出后，到 TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（076 方法表）核对该 selector 是否在对应类上存在、类型编码是否一致（例如 `totalHeight d16@0:8`）。**该表只有 selector 名与类型编码、没有 IMP 地址、没有文件偏移，不能用它把偏移反查成 selector**——这一点写进主报告，凡是只凭该表“找到”selector 的映射一律无效。
3.6 宿主/插件发起分离（H-APPLY 必做）：`BHProbeAdsModel + 1396`（值行 V1/V3 的 caller2、栈行 f4）是我们自己的插件模块。映射表里把它标为“自家插件发起”，与宿主发起的帧分开统计；主报告里 H-APPLY 的结论必须分开写——宿主业务发起的写入链是哪几帧、插件发起的是哪几帧，不得合并成一条“宿主应用链”。
3.7 T-D 特殊处理：T-D（23:04:35）是 FLEX 触发的 totalHeight 读取，调用链经过 libFLEX，不属于宿主自然调用链。6 帧里的 CoreFoundation / libFLEX 帧若能用系统符号查到就记，查不到就写“非宿主镜像，仅记录、不纳入 P1 候选”；不得把 T-D 的帧当成宿主生产链的证据。

## §4 步骤 4——交付（结果文件立即推 GitHub，不等审查）

4.1 主报告 `results/rev27-p0-symbol-map.md`，必须包含：§1 二进制核验结果（版本、架构、cryptid、UUID、SHA-256、大小、沙箱路径）；§2 偏移口径结论（格式串原文 + 复核结果 + 基址）；§3 映射结果总表（24 个 Blued 帧逐帧的 selector 或无法映射的原因）；每一样本（P-A/P-B/P-C、T-A/T-B/T-C/T-D、H-APPLY V1–V4 + 栈行、H-SWITCH-WRITE 3 行）映射后的调用链还原（只写已确认的 selector，未确认的帧保留原始地址 +“未映射”）；H-APPLY 宿主/插件发起分离结论；T-D 特殊处理结论；`objc_meta` 交叉确认结果；P1 可用的已确认 selector 清单（只列已确认的，未确认的不列）；未映射清单及原因；下一步建议（P1–P3 哪些能直接用本轮映射推进、哪些仍缺）。
4.2 映射表 `results/rev27-p0-address-map.csv`，一帧一行，共 37 行 + 表头，每行必须含以下列（按 GPT Q1 §3 要求，缺一列即不合格）：`sample_id`（样本编号，如 P-A / T-B / H-APPLY-V1 / W-refreshUI）、`frame_no`（f2/f3/…）、`raw_address`（打印的原始地址，如 `0x0000000100e48500`）、`image`（Blued / UIKitCore / CoreFoundation / libFLEX.dylib / BluedHush.dylib）、`image_uuid`（有就写，无就写空）、`image_relative_offset`（打印的 +偏移，如 `197888`）、`symbol_or_selector`（映射到的符号或 selector，未映射写空）、`class`（映射到的类，未映射写空）、`imp_range_start` / `imp_range_end`（IMP 地址范围，未映射写空）、`basis`（映射依据：符号表 / ObjC 元数据+反汇编 / 自家探针已知 / 未映射）、`unmapped_reason`（无法映射的原因，映射成功的写空）、`seen_in`（该帧出现在哪几个样本里）。
4.3 主报告与 CSV 的数字必须自洽：CSV 37 行、Blued 24 帧、映射成功数与未映射数之和等于 37；样本数 32（H-PROD 25 + H-APPLY 4 + H-SWITCH-WRITE 3）；主报告里引用的每个地址、偏移都必须与 §3.1 原文逐字一致，不得转抄错。
4.4 执行完结果文件立即推 GitHub（`results/rev27-p0-symbol-map.md` + `results/rev27-p0-address-map.csv`），不等 GPT 审过才推。结果文件必须写明 TanTa 推送 commit、二进制 UUID / SHA-256 / 大小、偏移口径结论。
4.5 `builds/` 本轮不动：不编译、不产包、不覆盖三件套。

## §5 停止条件（出现任一情况立即停止，不得自行改写任务范围）

(1) 沙箱里找不到 Blued 7.50.3 宿主 Mach-O；(2) 找到的二进制版本不是 7.50.3；(3) 不是 arm64 单架构；(4) cryptid != 0（仍加密）；(5) 探针源码 `BHProbeRev26M.m` 在沙箱检出里找不到，格式串读不到；(6) 偏移口径确认不了（§2.4）；(7) 24 个 Blued 帧里超过半数无法归属（§3.4）；(8) 映射所用的二进制与日志不匹配（§1.3）。停止后只报告已取得的证据和具体阻塞项（例如“已定位候选二进制 2 个，版本分别为 X/Y，均不是 7.50.3”），不得猜一个 selector 交差，不得把“附近的方法”写进映射表。

## §6 禁止事项

1. 不编新探针、不改任何探针源码、不编译、不产包。
2. 不修改 totalHeight、p_totalHeight、switchTopHeight 的业务返回值或存储值；不修改 BDNearbyHeaderView.frame。
3. 不减 109，不将 277 改为 168，不在 `bd_setFrame:` 上加任何修正。
4. 不做真机测试、不碰 Arue 的手机、不要求 Arue 装包或重装 REV22。
5. 不碰 `instructions.md`、`HANDOFF.md`、`results/rev27-p0-*` 以外的 TanTa 路径；不碰 `builds/`；不碰 `plan.md`。
6. 不把宿主二进制本身推上 TanTa（公开仓库）；不把二进制拷出沙箱；结果文件里只写 UUID / SHA-256 / 大小 / 偏移映射，不得贴二进制内容或大段反汇编（短指令片段作证据除外）。
7. 不把数值巧合（例如某 constant 恰好等于 109）写成已定位的 109 来源；不把“109 在计算关系里成立”写成“已定位到代码”。
8. 不得凭 `objc_meta` 表反查偏移（该表无 IMP 地址、无文件偏移，见 §3.5）。
9. 不得把未映射的帧写成 selector；不得把相邻方法的 selector 当成调用者。

## §7 完成标准

只有同时满足以下条件才算 P0 完成：(1) 二进制核验四项全过且 UUID / SHA-256 / 大小已记录；(2) 偏移口径已确认（格式串原文 + 复核结果在报告里）；(3) CSV 共 37 行，每行 13 列齐全，无空缺列（未映射的行在 `unmapped_reason` 里写明原因）；(4) 24 个 Blued 帧逐帧有结论（selector 或无法映射的原因），无一漏；(5) H-APPLY 宿主/插件发起已分离；(6) 主报告与 CSV 数字自洽；(7) 结果文件已推 GitHub 并写明推送 commit；(8) 零修法代码、零新探针、零真机测试。
本任务不授权修法，不授权编新探针，不授权生成最终产品版。

## §8 下一步

P0 结果交父侧审查。父侧根据映射表决定 P1（H-PROD 生产路径）、P2（H-APPLY 应用路径）、P3（H-SWITCH-WRITE 写入点）能否直接推进，还是要补运行时映射探针。不得自行进入 P1–P3 或修法实现轮。

## §9 铁律

- 只读离线：不改源码、不编译、不产包、不真机、不猜 selector。
- 映射只认三样东西：符号表、ObjC 元数据 + IMP 地址范围、反汇编交叉确认；三样印证不上的，一律写无法映射。
- 原始地址永不丢：映射表里每一行都保留原始地址与偏移，不得只留下推测出的 selector。
- 目标高度只写 168pt（277−109）；A 态与 B 态的实测数值不许写成目标高度。
