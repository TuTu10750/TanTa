# 任务 048-056-P0-B3 — 056-P0 地址级证据 canonical 复核（只读）

- task_id: 048 · task_revision: 056-P0-B3 · 类型：只读 canonical 复核（不改代码、不编译、不产包、不新增 hook、不接线、不重写已有结果文件）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**（无独立执行记录时不写自记结束时间；自记时间须标注「执行者自记，未独立核验」）
- 结果文件：`results/task-048-056-p0-b3.md`（新增复核记录，执行完立即推 GitHub 并报内容 SHA-256；**不得改写 `results/task-048-056-p0.md` 与 `results/task-048-056-p0-correction.md`**）
- 本轮不产包（只读复核，无成品包）
- 依据：056-P0-CORRECTION 结果（`results/task-048-056-p0-correction.md`，10,380 B，内容 SHA-256 `0bbe1b6bdf8e53f25b432c12987427e8c4aab1864135407b532499f19b323be9`）+ 056-P0 结果（`results/task-048-056-p0.md`，31,019 B，内容 SHA-256 `a9518491a18195fefc40b043e38d18faa1c7e8a0ae93aed5330e381ec0aa7100`）+ GPT 会话 17 阶段性通过裁决（2026-12-05 17:31）
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-056-P0-B3，056-P0 地址级证据 canonical 复核；(2) 结果文件 `results/task-048-056-p0-b3.md`，边界为只读复核；(3) 三条铁规则——先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

---

## 0. 背景与复核范围（只补 B3，不重跑已通过项）

056-P0-CORRECTION 已获 GPT「阶段性通过」（会话 17，2026-12-05 17:31），**056-P0 可阶段性通过、不能完整闭合**：分类结论、停止规则、26 key 汇总方法、3 getter types、E-C17 登记维持；地址级证据一律保持「待基线身份确认」，不得标 canonical DIRECT；待 canonical 到位后**仅补做 B3，不重跑已通过的分类与停止规则**。

canonical 原版现已在沙盒内：Arue 2026-12-05 17:51 经 Termius 实测，`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`（与项目已确立值一致）。**本轮执行者仍须在沙盒内自行重验 SHA/大小/LC_UUID/架构，不得只凭本段报告信任**（见 §1）。

**本轮只做两件事**，其余结论不重审、不重做：

1. **B3：关键证据 canonical 复核。**在已核验的 canonical 原版上逐项复核 056-P0 结果的地址级证据（§1 的 50 条 hook repl/安装点/orig 槽、§2 的 26 key CFString/槽/xref 计数、§3 的 3 getter types/安装点/orig 槽、§2.1/§2.2 的两处新增 literal），逐项记「一致（canonical DIRECT）/ 不一致（列出差异值）/ 无法复核（列原因）」。
2. **B4：两文件精确版本关系定版。**逐段比对分析文件与 canonical 原版，闭合补正 §4 留下的 UNKNOWN（同 UUID、同 5.19.4，但大小与 SHA 不同）。措辞须遵守 GPT 17:31 裁决：**不得把「同版本不同构建」写成已证实结论**；在比对证明之前，关系表述为「同源/同谱系可能；是否属于同一精确版本的不同构建或打包产物，仍为 UNKNOWN，待逐项比对」——本轮比对后按实测写结论。

**出发点（执行前复核）**：

- 分析文件 `/tmp/imgc048/OriginalHush.dylib` 实测 **2,992,960 B** / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / arm64 / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（补正 §1）。056-P0 §0 记的 2,993,960 B 与实测差 1,000 B：**记为「原结果尺寸记录错误，以本轮实测值为准」，不断言是抄写错还是测量错**（GPT 17:31 Q1）。
- 056-P0 已通过、无需重做的部分：50 条 hook 处置表（数量勾稽、26 条 BLOCKED、20 条读 device/risk/bugly key、4 条 TXUGC 无 key 读取）；26 开关筛查的方法与分级（key/CFString/槽逐项、读/写/addr 分列、原版默认除 watermark 外 UNKNOWN、0 候选不包装成实施结论）；三个保存 getter（types/安装点/orig 槽、#1/#2 返回分支、#3 语义 UNKNOWN、三项 orig IMP 均 BLOCKED）；0 候选停止规则；E-C17 与 049 六项登记；未接线/未编译/未产包/-47 零改动/image_save_menu OPEN 等边界记录。

---

## 1. canonical 原版核验（复核前置条件，先核验再复核）

1. 定位沙盒内 canonical 原版：标准位置 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`（Arue 2026-12-05 17:51 已传至该路径并实测 SHA 一致；若不在，先在沙盒内按文件名搜索，记录实际找到的路径）。
2. 核验四项：大小 **2,826,832 B**、SHA-256 **`57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`**、LC_UUID **`4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`**、架构 **arm64**。**任一项不符 → 停下并报告，不得用该文件做 B3 复核，不得自行找另一份“原版”顶替。**
3. 记录 canonical 原版的 Mach-O 基本信息（magic、ncmds、段表摘要 `__text`/`__cstring`/`__cfstring`/`__objc_classlist`/`__objc_selrefs`、LC_BUILD_VERSION、install name），供 §3 的 B4 比对。

---

## 2. B3 关键证据 canonical 复核（逐项对表，不重跑全轮）

在已核验的 canonical 原版上复核 056-P0 结果的关键地址证据，逐项记「一致 / 不一致（列出 canonical 值 vs 结果值）/ 无法复核（列原因）」。**判定规则**：复核一致的项，记为「canonical 原版 DIRECT」；不一致的项逐项列出差异值，记为「待处理差异」，不得把分析文件的地址直接继承为 DIRECT；无法复核的项记 UNKNOWN 并列原因。**不得因个别项一致就宣布全部地址证据有效；不得因个别项不一致就全盘否定已通过的分类结论**（分类与停止规则已通过，不重审）。

### (a) 50 条 hook（056-P0 §1 表）

- 24 条非零行：逐条核对 replacement 地址是否落在 canonical 原版内同一函数（类+方法须一致），并核对读 key（槽/名）是否一致。24 行 repl 与读 key 如下（056-P0 §1 原值）：

| # | 类 | 方法 | repl | 读 key（槽/名） |
|---|---|---|---|---|
| 1 | BDFingerprintManager | `fingerprint` | 0x154604 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8) |
| 2 | BDFingerprintManager | `getDuDeviceId` | 0x1548b0 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288) |
| 3 | BDFingerprintManager | `getShumeiDeviceId` | 0x1546f8 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288) |
| 4 | BDFingerprintManager | `lastOutSideExtra` | 0x154a68 | switch_device_empty(0x239290) |
| 5 | BDFingerprintManager | `uploadDeviceInfoByLogin` | 0x154084 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) |
| 6 | BDFingerprintManager | `uploadDeviceInfoByRegister` | 0x1541c4 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) |
| 13 | BDJailbreakChecker | `checkForkWithCompletion:` | 0x153e84 | switch_bypass_jailbreak(0x239280); switch_risk_login_bypass(0x2390a8) |
| 21 | Bugly | `start:config:` | 0x15951c | switch_bugly_off(0x2392a8) |
| 22 | Bugly | `start:config:completeHandler:` | 0x159628 | switch_bugly_off(0x2392a8) |
| 23 | Bugly | `startWithConfig:` | 0x159754 | switch_bugly_off(0x2392a8) |
| 24 | DLDeviceFingerprint | `getDeviceFingerprint` | 0x154e94 | switch_device_empty(0x239290) |
| 25 | DLDeviceFingerprint | `infoClsArray` | 0x154df4 | switch_device_empty(0x239290) |
| 26 | DLDeviceFingerprint | `p_deviceInfo` | 0x154d54 | switch_device_empty(0x239290) |
| 27 | DLDeviceFingerprint | `p_requestParams` | 0x154cb4 | switch_device_empty(0x239290) |
| 28 | DLDeviceFingerprint | `p_retryUploadDeviceInfoCompletion:` | 0x154494 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) |
| 29 | DLDeviceFingerprint | `p_uploadRequest:completion:` | 0x154304 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) |
| 43 | SmAntiFraud | `check:` | 0x159324 | switch_device_intercept(0x239298) |
| 44 | SmAntiFraud | `getDeviceId` | 0x158b8c | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288); runtime_fake_device_id(0x2392a0) |
| 45 | SmAntiFraud | `getVdata` | 0x159230 | switch_risk_login_bypass(0x2390a8) |
| 46 | SmAntiFraud | `startDetector:` | 0x159428 | switch_device_intercept(0x239298) |
| 47 | TXUGCLicenseChecker | `isEnterpriseFunctionSupport` | 0x11cee0 | —（无 key 读取） |
| 48 | TXUGCLicenseChecker | `isIMPluginFunctionSupport` | 0x11cf74 | —（无 key 读取） |
| 49 | TXUGCLicenseChecker | `isSimpleFunctionSupport` | 0x11cdb8 | —（无 key 读取） |
| 50 | TXUGCLicenseChecker | `isStandardFunctionSupport` | 0x11ce4c | —（无 key 读取） |

- 26 条 origImp=0 的 BLOCKED 行：逐条核对，不得合并成一个「整体一致」结论。26 条逐项清单（056-P0 §1 原值；repl 均为 0，即 origImp=0）：
  - BDJailbreakChecker（13 条）：#7 `amIJailBroken`、#8 `amIRunInEmulator`、#9 `canOpenURLFromList:`、#10 `checkDYLD`、#11 `checkExistenceOfSuspiciousFiles`、#12 `checkFork`、#14 `checkRestrictedDirectoriesWriteable`、#15 `checkSuspiciousFilesCanBeOpened`、#16 `checkSymbolicLinks`、#17 `checkURLSchemes`、#18 `emulatorCheckCompile`、#19 `emulatorCheckRuntime`、#20 `performChecks`
  - DLJailbreakChecker（13 条）：#30 `amIJailBroken`、#31 `amIRunInEmulator`、#32 `canOpenURLFromList:`、#33 `checkDYLD`、#34 `checkExistenceOfSuspiciousFiles`、#35 `checkFork`、#36 `checkRestrictedDirectoriesWriteable`、#37 `checkSuspiciousFilesCanBeOpened`、#38 `checkSymbolicLinks`、#39 `checkURLSchemes`、#40 `emulatorCheckCompile`、#41 `emulatorCheckRuntime`、#42 `performChecks`
  - 结果表必须逐项引用原结果对应行，并至少记录：hook 编号、类名、方法名；原结果中的 replacement（=0）/ 安装点 / orig 槽值（若有）；工程安装记录中的对应证据位置（`Modules/HushPrivacy.m` 表行与安装器登记）；canonical 中该方法/地址的核验结果。**origImp=0 的 BLOCKED 状态来源仍为原结果与工程安装记录，不由 canonical 二进制单独证明。**
- 安装点总数复核：`bl 0x1d6ee8` 全 `__text` 扫描总数（056-P0 记 619 处），在 canonical 原版内重数并记录。

### (b) 26 key（056-P0 §2 表）

逐项核对 CFString 对象地址 + 全局槽地址存在且唯一；xref 计数逐项重数（读/写/addr 分开），差异逐项列出。26 项原值如下：

| # | key | cf 对象 | 槽 | read/write/addr |
|---|---|---|---|---|
| 1 | switch_spoof_lite | 0x243eb8 | 0x239068 | 14/0/0 |
| 2 | switch_nearby_signature | 0x243a38 | 0x238f48 | 10/0/0 |
| 3 | switch_version_spoof | 0x244298 | 0x239160 | 7/0/0 |
| 4 | switch_nearby_album | 0x243c58 | 0x238fd0 | 6/0/0 |
| 5 | switch_nearby_default_distance | 0x243c78 | 0x238fd8 | 3/0/0 |
| 6 | switch_privacy_unlock | 0x243f78 | 0x239098 | 18/0/0 |
| 7 | switch_follow_unlock | 0x243f98 | 0x2390a0 | 6/0/0 |
| 8 | switch_chat_watermark | 0x243e38 | 0x239048 | 5/0/1 |
| 9 | switch_chat_album_strip | 0x243e78 | 0x239058 | 3/0/0 |
| 10 | switch_album_count_badge_visible | 0x244018 | 0x2390c0 | 8/0/0 |
| 11 | switch_album_grant | 0x243b98 | 0x238fa0 | 3/0/0 |
| 12 | switch_private_photo | 0x243ff8 | 0x2390b8 | 50/0/0 |
| 13 | switch_watermark | 0x244038 | 0x2390c8 | 13/0/0 |
| 14 | switch_local_vip | 0x244058 | 0x2390d0 | 15/0/0 |
| 15 | switch_blacklist_unlock | 0x243ef8 | 0x239078 | 9/0/0 |
| 16 | switch_fair_exchange | 0x243f18 | 0x239080 | 8/0/0 |
| 17 | switch_exchange_unlock | 0x243f38 | 0x239088 | 5/0/0 |
| 18 | switch_exchange_peek | 0x243f58 | 0x239090 | 4/0/0 |
| 19 | switch_license_bypass | 0x244158 | 0x239110 | 16/0/0 |
| 20 | switch_visitor_unlock | 0x244818 | 0x2392c0 | 13/0/0 |
| 21 | switch_nearby_mark | 0x243c98 | 0x238fe0 | 9/0/0 |
| 22 | switch_deleted_mark | 0x243df8 | 0x239038 | 4/0/0 |
| 23 | switch_risk_user_block | 0x243e98 | 0x239060 | 6/0/0 |
| 24 | switch_past_entangle | 0x2441f8 | 0x239138 | 8/0/0 |
| 25 | switch_card_intel | 0x243cb8 | 0x238fe8 | 5/0/0 |
| 26 | switch_vanished | 0x2445d8 | 0x239230 | 10/0/0 |

### (c) 3 getter（056-P0 §3 表）——宿主侧与 dylib 侧证据分开

**宿主侧证据（非本轮 canonical 复核对象）**：types 字符串与 class_ro / entry 地址来自宿主 Blued 的 class_ro，不是 canonical BluedHush dylib 自身的地址空间证据。**维持原宿主证据，不重做，不得标成 canonical dylib DIRECT。**三项原值：#1 `album_ban_save` `i16@0:8`（BDPhotoBrowserBasicCell，ro 0x107ffe6a0 / entry 0x107ffe1e8）；#2 `feed_pic_ban_save` `i16@0:8`（BDPhotoBrowserBasicCell，ro 0x107ffe6a0 / entry 0x107ffe218）；#3 `is_open_pic_ban_save` `q16@0:8`（BDGlobalConfig，ro 0x10813fca8 / entry 0x10813cd40）。结果表须注明每项的来源与身份（宿主证据）。

**dylib 侧证据（本轮 canonical 复核对象）**：getter replacement、安装点、orig 槽在已核验 canonical dylib 中逐项复核，只有一致项才标 canonical DIRECT：#1 `album_ban_save`（repl 0x11bb08），inst 0x116630 / 槽 0x2989a8；#2 `feed_pic_ban_save`（repl 0x11bb9c），inst 0x116650 / 槽 0x2989b0；#3 `is_open_pic_ban_save`（repl 0x11bd50），inst 0x1166b8 / 槽 0x2989c8。

### (d) 两处新增 literal（056-P0 §2.1/§2.2）

核对两处 literal-ldr 引用在 canonical 原版内是否存在、所属函数是否同为 FUNC_1ce35c：switch_watermark 第 13 处 **0x1cfef4**（FUNC_1ce35c+0x1b98）；switch_private_photo 第 50 处 **0x1cfeac**（FUNC_1ce35c+0x1b50）。

---

## 3. B4 两文件精确版本关系定版（逐段比对，只写实测结论）

补正 §4 留下的 UNKNOWN 在本轮闭合。比对分析文件（`/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / `faba6aec…`）与 canonical 原版（2,826,832 B / `57c990af…`），逐项实测并记录：

1. 段表逐项对比：`__text`、`__stubs`、`__cstring`、`__cfstring`、`__objc_classlist`、`__objc_selrefs`、`__DATA_CONST` 等段大小与文件偏移（两文件各列一表，差值逐项列出）。
2. `LC_BUILD_VERSION`（platform / minos / sdk）与 ncmds、sizeofcmds 对比。
3. 版本/构建标记串对比：两文件内 `5.19.4`、`[BLUEDHUSH]`、`[BOOT] build=%s %s` 等串逐条有无；有无可确证构建号/时间戳的独立串（有则列出，无则记 UNKNOWN）。
4. 抽样函数级对比：至少取 (a) 组中 3 条不同类的 replacement（如 #1 `fingerprint`、#21 Bugly `start:config:`、#47 TXUGC `isEnterpriseFunctionSupport`）与 (d) 组 FUNC_1ce35c，在两文件内逐字节/逐指令比对是否同一实现；差异逐项列出。**判定限制：4 个函数抽样仅作为局部对照，不单独构成「同一精确版本不同构建」的证明。若要定版为同一精确版本的不同构建，必须对两文件可比的 `__text` 代码范围进行完整或足够覆盖的函数级差异分析，并列出差异范围及无法比较区域。若未完成全面差异分析，或仍存在未解释的代码差异，则版本关系继续记 UNKNOWN。**

**结论写法（只写比对支持的）**：若逐段比对证明两文件除少量构建差异外同源同版本，方可写「同一精确版本的不同构建/打包产物」并列出差异清单；若比对显示版本标记或函数实现存在版本级差异，写「不同版本」并列证据；若仍无法定版，继续记 UNKNOWN 并列出缺失的证据。**在比对证明之前，不得把「同版本不同构建」写成已证实结论**（GPT 17:31 裁决）；§4.2 的收紧表述（「同源/同谱系可能；是否同一精确版本的不同构建仍 UNKNOWN」）在结论定版前继续有效。

---

## 4. 交付物与验收

**结果文件 `results/task-048-056-p0-b3.md` 必须包含**：

- §0 基线复核（执行时仓库 commit、canonical 原版 SHA 核验结果、分析文件当前状态；结束时间未核实或标注自记）与漂移记录。
- §1 canonical 原版核验记录（路径、大小、SHA、LC_UUID、架构、Mach-O 基本信息）。
- §2 B3 复核对表（(a)(b)(c)(d) 四组逐项一致/不一致/无法复核，差异值逐项列出；复核一致的项标注 canonical DIRECT；待处理差异逐项列出）。
- §3 B4 关系结论（逐段比对表 + 结论：同一精确版本不同构建 / 不同版本 / UNKNOWN + 依据；版本限定时写明限定范围）。
- §4 证据状态总表（056-P0 结果 §1–§3 各项的最新状态：canonical DIRECT / 待处理差异 / 待基线确认 / UNKNOWN；已通过的分类与停止规则结论维持不变，不重列）。
- §5 未闭合项（B3 未闭合差异、E-C11/E-C17/E-C14 维持未闭合、其余 056 表项保持原分级；全部条目「静态判定，未运行时核验」）。
- §6 HANDOFF §1 记录（按 §5 条件模板填写实际结果，不得预写完成结论；实际 SHA/commit 由 Minis 或父侧补记）。
- 不得改写 056-P0 原结果文件与 056-P0-CORRECTION 结果文件，不得改写 054-P0 / 054 / 050 / 048-C / C-REV2 结果文件，不得新建其他结果文件。

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. canonical 原版定位不到，或 SHA/大小/LC_UUID 任一项不符 → 停下并报告，不得用其他文件顶替做 B3。
3. 分析文件已不在沙盒 → 记录已检查路径及其缺失状态；继续执行可独立完成的 canonical B3 复核（§2）。**B4 两文件比较无法执行，版本关系保持 UNKNOWN，不得以历史摘要或地址相似性替代分析文件，不得预写版本关系结论。**
4. B3 出现不一致 → 逐项记录差异，保持待处理，不得强行凑平、不得把分析文件地址继承为 DIRECT。
5. 需要裁定 E-C11 划界或 E-C17 解除条件 → 停下并报告（本轮只产出证据，不裁定）。
6. 需要改动 R1 冻结基线（含解除 switch_version_spoof 冻结）→ 停下并报告，不得擅自改动。
7. 需要为核验新增 hook 或改动冻结模块 → 停下并报告，不得擅自做。
8. 需要碰 HushLicense 或分析授权绕过 → 停下并报告（049 范围）。

**决定性验证问题（本轮验收只认这六问，缺一不可）**：

1. canonical 原版是否先核验 SHA/大小/LC_UUID/架构再用于复核（任一项不符是否停住报告，未用其他文件顶替）？
2. 50 条 hook 是否逐项 canonical 复核（24 条非零行的 repl/读 key、26 条 BLOCKED 按原结果与工程安装记录、安装点总数 619 重数），并有逐项一致/不一致/无法复核对表？
3. 26 key 是否逐项 canonical 复核（CFString/槽地址存在且唯一、xref 计数读/写/addr 分开重数），差异是否逐项列出？
4. 3 getter 是否按宿主侧/dylib 侧拆分复核（types/ro/entry 维持原宿主证据、不得标 canonical DIRECT；repl/安装点/orig 槽在 canonical 内逐项复核），两处新增 literal 是否逐项 canonical 复核（FUNC_1ce35c 归属），并有逐项对表？
5. 两文件精确版本关系是否有逐段比对支撑（段表/LC_BUILD_VERSION/版本串/抽样函数级比对），结论措辞是否遵守「比对证明前不得把同版本不同构建写成已证实结论」，且 4 函数抽样是否仅作局部对照、定版同一精确版本不同构建是否以完整或足够覆盖的函数级差异分析为前提、否则记 UNKNOWN？
6. 范围是否守住（056-P0 与补正结果文件未改写；已通过的分类与停止规则未重审；未接线、未编译、未产包；-47 零改动；E-C11/E-C17/E-C14 未裁定；全部「静态判定，未运行时核验」）？

---

## 5. HANDOFF §1 更新规则（条件模板，执行完成后按实际结果填写，不得预写完成结论）

> **HANDOFF §1 更新规则：**执行完成后，按实际结果填写复核记录，不得预写完成结论。若 §1 canonical 核验通过且 §2 B3 完成，按实际逐项结果记录 canonical DIRECT、待处理差异和 UNKNOWN，以及 §3 的版本关系结论；若 §1 停止条件触发，则记录停止原因、已完成步骤及未执行步骤，不得写“关键证据已逐项复核”，不得预设关系结论。所有状态以复核结果文件为准。

（说明：本节是条件模板，不是已完成的记录。复核结果文件的 §6 按本规则填写实际结果，实际 SHA/commit 由 Minis 或父侧补记。）

---

## 6. GPT 审查裁决填空区（由父侧填入，不由执行者填写）

GPT 会话 17 审查（2026-12-05 17:54）：初审裁决「需修改」，四项必须修改——① B3(a) 须补齐 26 条 BLOCKED hook 逐项清单（类/方法名、原结果 repl/安装点/orig 槽、工程安装记录位置、canonical 核验结果，不得合并成整体结论）；② B3(c) 须拆分宿主侧证据（types/ro/entry 维持原宿主证据，不得标 canonical DIRECT）与 dylib 侧证据（repl/安装点/orig 槽 canonical 复核）；③ B4 不得以 4 函数抽样证明同一精确版本不同构建，定版须以完整或足够覆盖的函数级差异分析为前提，否则记 UNKNOWN；④ 停止规则 (3) 须与 B4 前提统一（分析文件缺失时只继续可独立完成的 canonical B3，B4 无法执行、版本关系保持 UNKNOWN）。REV1 已按四项修好（§2(a) 补 26 条逐项清单；§2(c) 拆宿主侧/dylib 侧；§3 加 B4 判定限制；停止规则 (3) 改写；六问 Q4/Q5 同步修正）。GPT 17:55 窄审复核裁决「方案可执行」，四项修改均通过，无剩余问题；本轮属窄审，未重审其他已通过内容。REV1 可按既定范围推送执行。

---

## 7. revision

task_id: 048 · task_revision: 056-P0-B3
