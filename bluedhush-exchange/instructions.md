# 任务 048-056-P0 — Privacy 证据优先筛选（只读）

- task_id: 048 · task_revision: 056-P0 · 类型：只读证据筛选（不改代码、不编译、不产包、不新增 hook、不接线）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**（无独立执行记录时不写自记结束时间；自记时间须标注「执行者自记，未独立核验」）
- 结果文件：`results/task-048-056-p0.md`（执行完立即推 GitHub 并报内容 SHA-256）
- 本轮不产包（只读筛选，无成品包）
- 依据：终极方案 §4 第 3 行（056 Privacy）+ 054-P0 方法（任务书 `task-048-054-p0-draft-rev1.md`，GPT 会话 14 09:51「方案可执行」）+ 048-C 设计 + 048-IMG-C/D + Enhancer 抽取报告 §3.5 + hook 纪律技能
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-056-P0，Privacy 证据优先筛选；(2) 结果文件 `results/task-048-056-p0.md`，边界为只读证据筛选；(3) 三条铁规则——先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

---

## 0. 基线与漂移

| 基线项 | 复核方式 | 结果 |
|---|---|---|
| 源码快照 `project-sync/proj-054-IMPL2.tar.gz` | `sha256sum` | `0f0a0f7804e4f5dd94e766f119b801a86aa44969844fb2bd2ddf41da24ad7ad0` — 与 054-IMPL2 一致（DIRECT），无漂移方可开工；不一致则停并报告 |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — 一致（DIRECT） |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json` | 109 行 / 108 唯一 key，重复键仅 `switch_regret_auto` — 无漂移 |
| 056 统计 | 沿用已核验值 | 隐私与特权组 26 开关；HushPrivacy hook 登记 50 条；origImp=0 26 条；主面板核对一致率 19/26 |
| 054 统计 | 沿用已核验值 | P0/P1/P2/P3/IMPL1/IMPL2/SVGA 全部阶段性通过；-56 已推 builds/（父侧 2026-12-05 16:36 从 GitHub raw 重下载三件套 SHA 核验一致：deb 113,342 B `3b35a56c…dd1097` / dylib 474,000 B `fa1b694f…48a9` / plist 305 B `4f552146…eae968`；推送 commits `598fcdd2ef` / `7d648ad6f7` / `6238400778`，16:33:24–29 +08），待批量真机测试 |
| 工程路径 | 实测 | 沙盒工作拷贝 `/tmp/r2work/BluedHush`；原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；若路径有变，记录实际路径 |
| 工具链 | 实测 | 反汇编 `llvm-objdump` + capstone；未用 Theos（本轮只读，不编译） |

**本轮出发点（已核对的对应关系，执行前复核）**：

1. **054-P0 是本轮的方法参照**：三要素（功能依赖 + 消费者证据 + ON 行为可描述，缺一不可）与漏斗（Pass 0 清单核对 → Pass 1 全量初筛 → Pass 2 仅 PLAUSIBLE 定点深查 → Pass 3 开关汇总）直接沿用 054-P0 §3；分级标准沿用 054-P3（见 §4）。054-P0 结果 `results/task-048-054-p0.md`（46,815 B，内容 SHA-256 `d3b24260…`）是上一轮的交付范本。
2. **048-C 设计（`results/task-048-c-design.md`，30,876 B）是本轮的清单来源**：§1.5 模块 hook 登记表——11 个模块文件合计 **605 条**，Privacy **50 条（26 条 origImp=0）**；§2.3 隐私与特权 26 开关全 UNKNOWN（惟 switch_watermark 记 DIRECT 无消费者，见下条）；§2.11 分表汇总——Privacy/Unlock/Stalk 26 行：有实现 0、骨架 NULL 0、未知 24、阻塞 **2（device_fake/empty）**；§3 61 条 origImp=0 清单——Privacy 26 条全是越狱检测方法（见 §1 预识别锚点）；§5 实施优先级第 3 行——056 Privacy：26 项中的部分、50 条 hook、**049 阻塞 2、orig0 26、与 058 重叠 E-C11、归属拆分前不得实施**；§6 证据缺口——E-C04（6 组跨 2–3 模块，key→模块无 xref）、E-C06（保存闸门归属未定）、E-C11（Risk 与 Privacy 风控 hook 重叠，056/058 划界）、E-C14（486 NULL replacement 行为契约未定）、E-C17（049 门禁与模块阻塞关系未成表）。
3. **switch_watermark 已定位**：C-REV2（`results/task-048-c-rev2.md`，21,314 B，SHA `d87929d5…`）确认 switch_watermark 是隐私组**行表第 74 行 / Switch#65**（限制解放组），默认 0；消费者状态 = 在所列范围内未发现读取；另有 2 个透传桩（album_ban_save / feed_pic_ban_save，不读 key）。048-IMG-C/D 已证实保存链：保存资格判定读 switch_watermark（槽 **0x2390c8**，12 处引用）；`isSecurity` / `isChatProtection` 读 switch_private_photo（槽 **0x2390b8**，49 处引用）+ switch_watermark。本轮只筛查、不裁定保存闸门归属（见 §3）。
4. **冻结项（本轮不得改判、不得重开）**：switch_version_spoof 已 R1 冻结（不可拨动）；switch_image_save_menu 保持 **OPEN/UNRESOLVED**（R1 冻结，不标 OFF/废弃/未实现，不再开新静态轮次追它，本轮只在 §5 验收第 5 问确认冻结维持）；-47 AntiRecall 三文件零改动（保存闸门的两个透传桩在 `HushAntiRecall.m:525–539`，属冻结模块，本轮只读引用、不碰本体）。
5. **重建工程现状（本地拷贝核对，执行前按快照复核）**：`Modules/HushPrivacy.m` 的 `kHushPrivacyHooks` 表共 **50 行**（与 048-C 的 Privacy 50 一致）；`HushInstallPrivacy()`（:66）为**只计数循环**（`pending++`，`installed` 恒 0，从未调 `HushPatch hookClass`，TODO 注释「待实现替换函数后，把 NULL 换成对应 IMP 并传入 orig 槽位」）；`Tweak.x:47` 的 `HushInstallPrivacy();` 仍被注释（「临时禁用，二分定位」）。本地 `~/workspace/bluedhush-work/project` 是 IMPL2 之前的状态，**不得用作本轮基线**；基线以沙盒快照为准。
6. **终极方案 §5 裁决点 5 的 3 条硬约束（GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §1 表，以 048-C 设计为准）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。
7. **本轮是证据处置阶段，不是实施**：0 候选时明写「本轮 0 候选」并列阻塞原因，不得把 0 候选包装成 Privacy 功能实施完成；候选清单是实施轮的输入，不是实施结论。

---

## 1. 隐私模块 hook 清单筛查

**清单来源（Pass 0）**：048-C 设计 §1.5/§3 的 HushPrivacy 50 条（`Modules/HushPrivacy.m` 的 `kHushPrivacyHooks` 表，50 行）+ 原版安装器登记表（`bl 0x1d6ee8`，全 `__text` 共 619 处调用点，054-P1 同款扫描办法）交叉核对。逐条核对类名、selector、replacement 地址、orig 槽、安装点；漂移先记录、不强行凑平。**不得把 054 的结论（key 槽、types、orig 槽）套用到 056 的条目上**——054 的地址只属 Purify 表项，056 每条须独立核查。

**筛选方法（三要素 + 漏斗，沿用 054-P0 §3）**：

1. **功能依赖**：该 hook 的宿主方法服务于某个隐私与特权面板功能（隐私相册与保存、水印与截图、解锁类、访客与黑名单、风控检测、本地 VIP）。可接受证据（至少一项，逐项注明等级）：
   - (a) 原版 dylib 同类/同选择子 hook 的 replacement 反汇编行为（DIRECT）；
   - (b) fkj 起步源码同类/同选择子 hook 的原始实现（CORROBORATED，交叉证据）；
   - (c) Enhancer 抽取报告同类/同选择子 hook 的已反汇编行为（CORROBORATED，交叉证据；仅报告 §3 已反汇编的约 25 条，登记未分析项不算行为证据）；
   - (d) 宿主方法语义 + 宿主调用链（调用方与调用时机，DIRECT 限静态范围）。
   仅方法名含 privacy / watermark / screenshot 等语义相似不算充分证据，至多记为线索（CANDIDATE 以下），须另有 (a)–(d) 之一才升候选。
2. **消费者证据**：原版 dylib 内某隐私开关 key 的全局槽 xref 须按以下判定规则确认，不得仅凭“落在宿主类/调用链区域”认定：
   - 每个消费者 xref 必须定位到具体引用指令、所属函数及读／写／绑定性质；
   - 必须沿该引用确认 key 槽实际进入该 hook replacement 或明确的一层 helper，并说明数据流或分支关系；
   - 仅在宿主类附近、同一模块、同一调用链附近出现的 xref，或仅有地址引用但无法确认数据流的，只能记线索，不满足消费者证据；
   - key 经 helper 间接门控，按既定标准最高 PARTIAL；不得因调用链相关就升级 CLOSED。
   判定来源：原版 dylib 的 hook 表 / replacement 内读该 key（DIRECT 限静态范围）。重建工程内 0 读取是已知基线，不得把重建工程的 0 读取当作消费者证据缺失的唯一依据；原版槽 xref 是旁证，重建工程内已定位的消费者点才是未来接线依据。找不到消费者证据 → 该 hook 不列候选。
3. **ON 行为可描述**：ON 时是否调 orig、调用次数、参数/返回值改写、副作用、线程与对象生命周期；逐字段写清，缺字段记 UNKNOWN。无原版证据的 ON 行为一律 UNKNOWN，不得编行为。

**types 状态（单列记录，不属三要素）**：每条候选 hook 记录 types 现状（B / CORROBORATED / UNKNOWN，来源为 048-C 设计表）；UNKNOWN 的候选实施前须先按 C1-REV1 办法从宿主 class_ro 确认（ro 地址 + entry 地址齐全；不在目标类 class_ro 时按 GPT 09:08 条件走 superclass 链 + SDK 推导，CORROBORATED，目标 ABI UNKNOWN 则不接线）。**不得猜、不得拿相邻 hook 的 types 顶替。**

**漏斗（顺序不可颠倒）**：

- **Pass 0 清单核对**：26 开关（§2 表）+ 50 条 hook（048-C §1.5/§3 + `HushPrivacy.m` 表）逐行核对，确认无漂移；漂移先记录、不强行凑平。
- **Pass 1 全量初筛（50 条，低成本，不反汇编）**：宿主方法语义 + fkj / Enhancer 交叉引用 + 原版 dylib hook 表有无同类/同选择子登记及 replacement 状态 → 每条记 PLAUSIBLE（有功能依赖线索，附线索来源）/ NOT_PLAUSIBLE（无线索，记原因）/ BLOCKED（26 条 origImp=0，见下；只确认状态，不进入候选，不进入 Pass 2）。
- **Pass 2 定点深查（仅 PLAUSIBLE；26 条 BLOCKED 不进入本 Pass，三要素栏填 BLOCKED／N/A）**：原版 key 槽 xref 分区 + 定点反汇编原版 replacement（只读，只反汇编该 hook 在原版内的 replacement 函数体，不扩大范围）→ 判定三要素 → CANDIDATE / UNKNOWN（记缺口）。
- **Pass 3 开关汇总（26 项）**：每开关列候选 hook 清单或无候选 + 缺口（缺口按三要素分项记录）。

**预识别的筛查锚点（须逐条按三要素验证，不得预设为候选）**：

- **越狱检测 26 条（048-C §3 清单，全 BLOCKED_ORIG_UNKNOWN，须逐条确认状态未变）**：`BDJailbreakChecker` 与 `DLJailbreakChecker` 各 13 个方法——`amIJailBroken`、`amIRunInEmulator`、`canOpenURLFromList:`、`checkDYLD`、`checkExistenceOfSuspiciousFiles`、`checkFork`、`checkRestrictedDirectoriesWriteable`、`checkSuspiciousFilesCanBeOpened`、`checkSymbolicLinks`、`checkURLSchemes`、`emulatorCheckCompile`、`emulatorCheckRuntime`、`performChecks`。本轮只确认其 BLOCKED 状态未变（静态对应仍 UNKNOWN、未进行运行时核验），不解阻、不列候选；运行时 IMP 核验不在本轮范围（054 §3 同款标准：静态对应关系不得单独解阻）。**注意**：26 条越狱检测 = Privacy 26 条 origImp=0 的全部（048-C §3 清单逐行对上）；若核对发现任一条不在此 26 条内，记漂移并单独说明。
- **TXUGCLicenseChecker 4 条（本地 `HushPrivacy.m` 表尾，须按快照核对）**：`isEnterpriseFunctionSupport`（0x11cee0）、`isIMPluginFunctionSupport`（0x11cf74）、`isSimpleFunctionSupport`（0x11cdb8）、`isStandardFunctionSupport`（0x11ce4c）。逐条按三要素验证；与 HushLicense 授权链的关系只记录、不分析、不碰授权门禁（049 范围）。
- **保存闸门 3 个 getter（跨模块归属，见 §3）**：`album_ban_save` / `feed_pic_ban_save` / `is_open_pic_ban_save` 不在 `HushPrivacy.m` 表内（前两个的透传桩在冻结的 `HushAntiRecall.m:525–539`，后一个登记在 `HushPurify.m:49`、054 设计表 #36）；本轮只在 §3 做专项证据筛查，不把它们计入 HushPrivacy 50 条，不改归属（E-C04/E-C06）。
- **Enhancer 交叉证据（`enhancer-key-materials.md` §3.5，映射 050 照片 + 056 隐私）**：`BDPhotoBrowserBasicCell setAlbum_ban_save:` setter（replacement 0x6a62c，orig 槽 0x173200；`HeIsUnblockAlbumSaveEnabled` 开时强制参数为 0 再走 orig）——注意 BluedHush 走 getter 路（读 switch_watermark），Enhancer 走 setter 路，**以 BluedHush 原版为准，Enhancer 只作对照**；水印文字读写 hook（key `HeIsNoWatermarkEnabled`，对照 switch_watermark）；聊天截图限制 hook（key `HeIsNoChatScreenshotLimitEnabled`，对照 056 隐私截图限制）；`HeIsSnapImgToNormalEnabled` / `HeIsSnapVideoToNormalEnabled`（闪照转正常，属 050，不在本轮接线范围，只作归属对照）。
- **fkj 交叉证据组（`BluedHook-main/Tweak.xm`，12 组）**：本地 VIP（`LoginData vip_grade`=2 等，属 055，不在本轮范围，只作归属对照）；`BDPrivilegeService isHavingThePrivilege:` → YES（属 055）；相册保护绕过（`is_open_pic_ban_save` → NO；`album_ban_save` / `feed_pic_ban_save` → 0，见 §3）。逐条核对 50 表中有无同类/同选择子登记，记交叉引用，不自动升候选。

**禁止事项**：不得按方法名猜 gating key；不得把 26 开关默认分摊到 50 条 hook 上；不得把 fkj / Enhancer 的行为直接当作 BluedHush 原版行为（交叉证据须标注来源与等级）；不得因发现登记就自动接线（登记 ≠ 功能证据）；不得新增 hook（超出 048-C 605 清单的 hook 须单独授权）；不得为凑候选数量降低三要素标准；不得把 054 的 key 槽/types/orig 槽套用到 056 条目上。

---

## 2. 26 开关 key 筛查

**清单（048-C §2.3，全 26 项，逐项核对 key / 行标题与 048-C 一致，漂移先记录）**：

| # | key | 面板行标题（048-C §2.3） | 048-C 状态 |
|---|---|---|---|
| 1 | switch_spoof_lite | 显示对方属性 | UNKNOWN |
| 2 | switch_nearby_signature | 身边列表显示个性签名 | UNKNOWN |
| 3 | switch_version_spoof | 伪装客户端版本 | UNKNOWN（**R1 已冻结，不可拨动，本轮不碰**） |
| 4 | switch_nearby_album | 身边列表显示隐私相册 | UNKNOWN |
| 5 | switch_nearby_default_distance | 身边页默认「距离」 | UNKNOWN |
| 6 | switch_privacy_unlock | 距离时间保密解锁 | UNKNOWN |
| 7 | switch_follow_unlock | 关注粉丝数解锁 | UNKNOWN |
| 8 | switch_chat_watermark | 聊天页资料行 | UNKNOWN（行表第 69 行 / Switch#60，C-REV2 DIRECT） |
| 9 | switch_chat_album_strip | 聊天页相册 + 备注 | UNKNOWN |
| 10 | switch_album_count_badge_visible | 相册数量标记 | UNKNOWN |
| 11 | switch_album_grant | 相册授权快捷菜单 | UNKNOWN |
| 12 | switch_private_photo | 解锁隐私相册 | UNKNOWN |
| 13 | switch_watermark | 去水印存图 | 行表第 74 行 / Switch#65，默认 0（C-REV2 DIRECT）；消费者状态见 §2 下文 |
| 14 | switch_local_vip | 本地 VIP | UNKNOWN（属 055 解锁，本轮只筛查归属、不接线） |
| 15 | switch_blacklist_unlock | 拉黑访问解锁 | UNKNOWN |
| 16 | switch_fair_exchange | 真实认证 | UNKNOWN |
| 17 | switch_exchange_unlock | 换照限制解锁 | UNKNOWN |
| 18 | switch_exchange_peek | 免交换直看 | UNKNOWN |
| 19 | switch_license_bypass | 跳过 License | UNKNOWN（在 HushConfig 门禁列表内；是否计入 048-C 的「阻塞 6」见下文核查） |
| 20 | switch_visitor_unlock | 解锁查看所有访客记录 | UNKNOWN |
| 21 | switch_nearby_mark | 卡片样式（一屏一人） | UNKNOWN |
| 22 | switch_deleted_mark | 注销用户标记 | UNKNOWN |
| 23 | switch_risk_user_block | 风险用户标记 | UNKNOWN（与 058 重叠 E-C11，见 §5 不裁定事项） |
| 24 | switch_past_entangle | 聊天状态标记 | UNKNOWN |
| 25 | switch_card_intel | 卡片资料情报 | UNKNOWN |
| 26 | switch_vanished | 别想玩消失 | UNKNOWN |

**key → 全局槽定位规则（§2 通用，逐项执行）**：

- 先确认 key 字符串及其注册／绑定关系（048-C §2.3 + `HushDefaults.inc` 注册项），再按 048-IMG-D 方法定位对应全局槽；不得跳过字符串确认直接认槽。
- 逐项记录：key 字符串地址、全局槽地址、定位证据（字符串→注册→槽的链条）和槽 xref；字符串引用与槽引用分开计数。
- **不得把 key 字符串本身的 xref 数当作全局槽读／写／绑定计数**；字符串引用只证明字符串被引用，不证明槽被消费。
- 若无法建立 key → 全局槽映射，记 UNKNOWN／缺口；不得猜槽、不得强行统计。

**每开关的筛查记录（缺一不可）**：

1. **key 字符串存在性**：在原版 dylib `__cstring` 区的存在性（逐字节核对，中文串用 UTF-16LE 核对办法不适用于 key——key 是 ASCII，见 054-P0 办法）；不存在记 NOT_FOUND，不得猜别名。
2. **默认注册值（来源分级，逐项记来源与等级）**：(a) 原版 dylib 中直接证实的注册／默认行为（DIRECT）；(b) 重建工程 `HushDefaults.inc` 中的工程默认值；(c) 048-C／C-REV2 已有的历史结论。**不得把重建工程的默认值直接写成“原版默认值”或 DIRECT 原版证据**；若原版默认注册行为未证实，明确写“工程默认值已核对，原版默认值 UNKNOWN”。switch_watermark 默认 0 已 DIRECT（C-REV2），其余逐项实测并分级。
3. **xref 计数（读 / 写 / 绑定分开记）**：原版 dylib 内该 key 全局槽的引用总数，并逐条定性——**直接消费**（replacement 函数体内读 key 并分支）vs **间接门控**（经 helper / 配置层间接读到）；**间接门控最高 PARTIAL**（054-P3 裁决）。xref 只证明地址引用、不能证明实际读取或控制行为时，降级为线索，不满足消费者证据闭合。
4. **Pass 2 产生的候选 hook 清单**；若无候选，记缺口（消费者证据缺失 / 功能依赖缺失 / ON 行为缺失，三选一或多选）。

**switch_watermark 与 switch_private_photo 引用定性（专项，逐条写清）**：

- switch_watermark（槽 **0x2390c8**，048-IMG-C/D 已证实 **12 处引用**）：逐条定性 12 处引用（直接消费 vs 间接门控 vs 仅登记），写出每处的函数地址与分支形态；保存资格判定（album_ban_save / feed_pic_ban_save getter 读 switch_watermark）见 §3，不在本节重复裁定。
- switch_private_photo（槽 **0x2390b8**，048-IMG-C/D 已证实 **49 处引用**）：逐条定性 49 处引用；`isSecurity` / `isChatProtection` 读 switch_private_photo + switch_watermark 的分支形态逐项记录。
- 两 key 的引用数若与 12 / 49 不符，记漂移并说明（不得强行凑平）。

**049 门禁核查（E-C17，登记不裁定解除条件）**：

“阻塞 6”的六项准确名单（C-REV2 行级分类，DIRECT 行/分类，行号为 C-REV2 109 行表行号）：

| # | key | 面板组（C-REV2 行号） | 在本轮 26 key 内 | 在 HushConfig.m 门禁列表内 | 在 048-C“阻塞 6”名单内 |
|---|---|---|---|---|---|
| 1 | switch_virtual_location | 定位与追踪（行 92） | 否 | 是 | 是 |
| 2 | switch_track | 定位与追踪（行 94） | 否 | 是 | 是 |
| 3 | switch_physical_track | 定位与追踪（行 95） | 否 | 是 | 是 |
| 4 | switch_track_instant | 定位与追踪（行 96） | 否 | 是 | 是 |
| 5 | switch_device_fake | 风控与设备（行 135） | 否 | 是 | 是 |
| 6 | switch_device_empty | 风控与设备（行 136） | 否 | 是 | 是 |

逐项核对 `HushConfig.m` 门禁列表（现 7 键：switch_virtual_location、switch_track、switch_physical_track、switch_track_instant、switch_device_fake、switch_device_empty、switch_license_bypass，另 10 个待补）与 26 开关的交集，并对以下三键分别登记实际出现位置及关系：

- switch_device_fake / switch_device_empty：风控与设备组，六项之内，在 HushConfig 门禁列表内，**不在**本轮 26 key 表内；
- switch_license_bypass：隐私与特权组（C-REV2 行 80，分类“未知”），在 26 key 表内，在 HushConfig 门禁列表内，**不在**“阻塞 6”六项内。

**口径缺口（只登记，不裁定）**：048-C §5 写“前置：阻塞 6 开关（Privacy 2 / Location 4）”，048-C §2.11 写“Privacy/Unlock/Stalk 26 行，阻塞 2（device_fake/empty）”；而 C-REV2 行级分类为 Location 4 + 风控 2（上表六项），两处表述无法勾稽，记为 **E-C17 数据口径缺口**。本轮不裁定、不修改 048-C、不擅自把 switch_license_bypass 加入或移出“阻塞 6”；解除条件属 049，本轮不碰 HushLicense、不分析授权绕过。

- switch_version_spoof：R1 已冻结，本轮**不筛查、不碰、不改判**（只在结果中确认冻结维持）。

**归属规则（048-C §1.3 沿用）**：仅凭面板组名「隐私与特权」对应 → CANDIDATE，不得升 CORROBORATED；多模块候选或证据冲突 → UNKNOWN；**不得为未归属项新建开关行**。

---

## 3. 保存闸门专项

**对象**：`album_ban_save` / `feed_pic_ban_save` / `is_open_pic_ban_save` 三个 getter 的完整证据。三个 getter **不在** `HushPrivacy.m` 50 条表内——前两个的透传桩在冻结的 `HushAntiRecall.m:525–539`，后一个登记在 `HushPurify.m:49`（054 设计表 #36）；本轮只做跨模块证据筛查，**不改归属、不合并、不接线**（E-C04/E-C06）。

**逐项证据表（缺项记 UNKNOWN，不得编）**：

| # | getter | 已证实证据（照用不重查，执行前复核） | 本轮须闭合 |
|---|---|---|---|
| 1 | `album_ban_save`（原版 replacement 0x11bb08） | 050 已证 types **`i16@0:8`**（DIRECT，宿主 class_ro）；048-IMG-C/D 已证实：getter 内读 switch_watermark → 真返回 0（允许保存），假尾调 orig；透传桩在 `HushAntiRecall.m:525–539`（不读 key，-47 冻结） | 调用点完整清单；orig IMP 状态（现 BLOCKED_ORIG_UNKNOWN）；返回语义逐项写清（0 = 允许保存的完整分支形态） |
| 2 | `feed_pic_ban_save`（原版 replacement 0x11bb9c） | 同上：types **`i16@0:8`**（DIRECT）；读 switch_watermark → 真返回 0，假尾调 orig；透传桩同在 `HushAntiRecall.m:525–539` | 同上 |
| 3 | `is_open_pic_ban_save`（原版 replacement 0x11bd50） | 054 设计表 #36：types **`q16@0:8`**，origImp 0x11bd50，`HushPurify.m:49` 登记；与 watermark 闸门是否同一入口 UNKNOWN（C1 §3.2 沿用，050 §4 沿用）；fkj 原始实现 → NO，仅作 CORROBORATED 交叉证据，**不得替代原版返回语义**；若原版分支不能说明 0／非 0 的完整含义，按缺口记录，不得仅凭 fkj 的 NO 补齐 | types 须按宿主 class_ro 复核（ro/entry 地址齐全）；调用点；orig IMP 状态；与前两个 getter 是否同一入口（只筛查、不裁定归属） |

**实施前置四项闭合要求（终极方案裁决点 2，逐项对）**：

1. **getter 完整 types**：#1/#2 的 `i16@0:8` 已 DIRECT（050），本轮复核 ro/entry 地址；#3 的 `q16@0:8` 须按宿主 class_ro 复核。复核不一致则该项停住记 UNKNOWN，不猜、不拿相邻 hook 顶替。
2. **返回语义**：逐项写清返回值含义（0/非 0 各代表允许/禁止保存的完整分支，含假分支的尾调 orig 形态）；缺字段记 UNKNOWN。
3. **调用点**：三个 getter 在原版内的全部调用点（调用方、调用时机、参数来源）；调用点未找全记 PARTIAL 并列缺口。
4. **orig IMP 状态**：三个 getter 的 orig IMP 现均为 BLOCKED_ORIG_UNKNOWN（050 结论）；本轮只确认状态未变，不解阻（运行时 IMP 核验不在本轮范围，054 §3 同款标准）。

**与 Enhancer 的对照（只作对照，不顶替原版）**：Enhancer hook 的是 **setter** `setAlbum_ban_save:` / `setFeed_pic_ban_save:`（`HeIsUnblockAlbumSaveEnabled` 开时强制参数为 0 再走 orig）；BluedHush hook 的是 **getter**。实施以 BluedHush getter 版为准；Enhancer setter 版只记入对照栏，不得把 setter 行为写成 BluedHush getter 的 ON 行为。

**禁止**：不得因发现登记就自动接线；不得把 switch_watermark 的 12 处引用直接当作三个 getter 各自的消费者证据（须逐 getter 核对读点）；不得为核验改动 `HushAntiRecall.m:525–539`（-47 冻结）；不得把 `BLUEDHOOK_VIDEO_URL` 标记先加后找功能。

---

## 4. 分级标准（沿用 054-P3 标准）

- **CLOSED**：三要素齐全（功能依赖 + 消费者证据 + ON 行为可描述）**且** types 齐全（每条自身有 ro/entry 地址 + types 字符串）；缺任一要素不得标 CLOSED。
- **PARTIAL**：三要素缺一项或多项，但已有部分证据；须逐项写明缺口（缺哪一要素、缺到什么程度、补什么证据能闭合）。间接门控最高 PARTIAL。
- **UNKNOWN**：三要素均无或只有方法名线索；origImp=0 的 26 条越狱检测与 11 条 Purify（本轮不碰）等一律 BLOCKED_ORIG_UNKNOWN（BLOCKED 是 UNKNOWN 的子状态，只确认状态、不解阻）。
- **「未找到」诚实收敛（054-P3 裁决，逐项满足才可写「未找到」）**：① 已在指定范围（本函数 + 一层 helper）内逐项排查；② 排查方法与工具已记录；③ 未找到的是否定性结论限于该范围，不扩大为全局否定；④ 已记录排查的起止地址与覆盖情况。任一条件不满足，只写「未核查」或「UNKNOWN」，不得写「未找到」。
- **范围上限**：单条 hook 的证据范围 = 本函数 + 一层 helper；超出须另立任务，不得在本轮扩大。
- **证据等级**：DIRECT（原版 dylib / 宿主 class_ro 实测）；CORROBORATED（fkj / Enhancer 交叉证据，须标注来源与等级）；UNKNOWN（无证据）。交叉证据不得顶替原版证据；登记 ≠ 功能证据。

---

## 5. 交付物与验收

**结果文件 `results/task-048-056-p0.md` 必须包含**：

- §0 基线复核（快照 SHA、行表 SHA、执行时仓库 commit、工具链实测路径；结束时间未核实或标注自记）与漂移记录。
- §1 50 条 hook 逐条处置表（每行含：宿主类、方法、types 档、origImp、Pass 1 线索、Pass 2 三要素判定、处置 CANDIDATE / UNKNOWN / NOT_PLAUSIBLE / BLOCKED_ORIG_UNKNOWN；26 条越狱检测逐条确认 BLOCKED 状态）。
- §2 26 开关逐项筛查表（每项含：key 存在性、默认注册值、xref 计数（读/写/绑定分开）、引用定性、候选 hook 清单或缺口三要素）；switch_watermark 12 处与 switch_private_photo 49 处引用逐条定性表；049 门禁登记表（E-C17）。
- §3 保存闸门专项证据表（三个 getter 逐项：types 复核、返回语义、调用点、orig IMP 状态；四项闭合要求逐项对）。
- §4 候选清单（满足三要素的 hook，每条附 gating key、消费者点、ON 行为、types 状态；0 候选时明写「本轮 0 候选」并列阻塞原因）。
- §5 证据台账更新（裁决点 5 第 3 条）：台账 = (a) 本轮结果文件 §5 证据台账更新节（只更新本轮已分析项的证据状态与结果引用；未分析项保持 UNKNOWN）+ (b) `bluedhush-exchange/HANDOFF.md` §1（唯一接手档案，每任务更新一次，记录本轮执行结果与 GPT 裁决）。不新建其他文件；若 HANDOFF 无法更新，在结果文件记录“台账未更新及原因”，由父侧补记。
- §6 边界与冻结确认（switch_version_spoof 冻结维持、switch_image_save_menu OPEN 维持、-47 零改动、R1 基线未动）。
- §7 未闭合项清单（26 条 origImp=0、E-C11、E-C17、E-C14、其余 056 表项保持原分级；全部条目「静态判定，未运行时核验」）。
- §8 HANDOFF §1 记录（见 §6，逐字填入实际 SHA/commit 后由 Minis 或父侧补记）。
- 不得改写 054-P0 / 054 / 050 / 048-C / C-REV2 结果文件，不得新建其他结果文件。

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. 某 hook 的 gating key / 消费者证据 / ON 行为三源无法确认 → 该 hook 记 UNKNOWN 不列候选，不得猜归属、不得凭空编实现（其余 hook 继续筛选）。
3. 某 hook 的 origImp=0 → 保持 BLOCKED_ORIG_UNKNOWN，不解阻、不列候选（运行时核验不在本轮范围）。
4. 筛选需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
5. 筛选需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
6. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
7. 需要为核验新增 hook 或改动冻结模块（`HushAntiRecall.m:525–539` 等）→ 停下并报告，不得擅自做。
8. 需要裁定 E-C11 划界或 E-C17 解除条件 → 停下并报告（本轮只产出证据，不裁定，见下）。

**本轮不裁定事项**：

- E-C11（Risk 与 Privacy 风控 hook 重叠）：本轮只产出划界证据（key→代码 xref + 宿主调用链），**不裁定** 056/058 归属拆分；拆分另行裁决。
- E-C17（049 门禁与模块阻塞关系）：本轮只登记 6 开关（Privacy 2 / Location 4）及门禁列表交集，**不裁定**解除条件；解除条件属 049。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §1 的 50 条 + §2 的 26 开关，不以 605 为分母。
- 保存闸门归属（E-C06）：本轮只筛查证据，不裁定归属到 050 / 056 / 054 中的哪一个；归属另行裁决。
- switch_local_vip（055 解锁）：本轮只筛查归属，不接线、不分析 VIP 机制本体。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。

**决定性验证问题（本轮验收只认这六问，缺一不可）**：

1. 50 条 hook 处置表是否完整交付（CANDIDATE / UNKNOWN / NOT_PLAUSIBLE / BLOCKED_ORIG_UNKNOWN 四类齐全，每行有判定依据；26 条越狱检测逐条确认 BLOCKED 状态，且 Pass 2 三要素栏填 BLOCKED／N/A、未执行深查；未按方法名猜 key，未分摊开关）？
2. 26 开关与 50 条 hook 的验收对象是否分开（26 开关逐项核对 key 存在性、默认注册值（来源分级）、读／写／绑定 xref 计数及引用定性（key→槽定位规则已执行）；50 条 hook 逐条记录 types 档，每条 CANDIDATE 有自身宿主 class_ro 的 ro/entry 地址和完整 types，未拿相邻 hook 顶替；候选 types 未闭合时不得进入实施）？
3. 26 开关的 key xref 统计是否完整（存在性、默认注册值、读/写/绑定分开计数）？switch_watermark 12 处与 switch_private_photo 49 处引用是否逐条定性（直接消费 vs 间接门控，间接最高 PARTIAL）？
4. 保存闸门三个 getter 的四项闭合要求是否逐项有结论（types 复核、返回语义、调用点、orig IMP 状态；#1/#2 的 `i16@0:8` 已 DIRECT 复核，#3 的 `q16@0:8` 已按 class_ro 复核；orig IMP 仍 BLOCKED_ORIG_UNKNOWN 未解阻）？
5. switch_image_save_menu 是否保持 OPEN/UNRESOLVED 冻结（未改判为 OFF/废弃/未实现，未开新静态轮次追它）？switch_version_spoof 冻结是否维持？
6. 未闭合清单是否完整（26 条 origImp=0、E-C11、E-C17、E-C14、其余 056 表项保持原分级；全部「静态判定，未运行时核验」；0 候选时是否明写「本轮 0 候选」并列阻塞原因，未包装成实施完成）？

---

## 6. HANDOFF §1 记录（结果中性措辞，实际 SHA/commit 由补记填）

> 证据轮（2026-12-05，依据本轮结果 `results/task-048-056-p0.md`，内容 SHA-256 与结果引入 commit 以 HANDOFF §1 补记与本轮提交报告为准）：056-P0 已完成隐私与特权模块 50 条 hook 与 26 开关的只读证据筛查。50 条 hook 按漏斗分级（CANDIDATE / UNKNOWN / NOT_PLAUSIBLE / BLOCKED_ORIG_UNKNOWN，26 条越狱检测保持 BLOCKED_ORIG_UNKNOWN）；26 开关逐项筛查（key 存在性、默认注册值、xref 计数）；switch_watermark 12 处与 switch_private_photo 49 处引用已逐条定性；保存闸门三个 getter 的四项闭合要求逐项有结论（types / 返回语义 / 调用点 / orig IMP 状态）。switch_version_spoof 冻结维持；switch_image_save_menu 保持 OPEN/UNRESOLVED。本轮只读，未接线、未编包、未真机测试；E-C11、E-C17、E-C14 未闭合。

---

## 7. GPT 审查裁决填空区（REV1 时由父侧填入，不由执行者填写）

GPT 会话 16 审查（2026-12-05 16:49）：裁决「需修改」，暂不批准推送；任务总体方向成立，7 项必须修改已全部落实在本 REV1 中：

1. §5 第 2 问对象错误（26 开关是 key 不是方法）→ 已拆分为开关核查 + hook types 两部分；
2. §1 消费者证据标准收紧 → 已加四条判定规则（定位到具体指令/函数/性质、确认 key 槽进入 replacement 或一层 helper 并说明数据流、仅附近出现只记线索、间接门控最高 PARTIAL）；
3. §2 补 key→全局槽定位规则 → 已加（先确认字符串与注册/绑定、记录字符串地址/槽地址/定位证据、不得把字符串 xref 当槽计数、建不了映射记 UNKNOWN）；
4. §2 默认注册值来源分级 → 已加三级（原版 DIRECT / 工程 HushDefaults.inc / 历史结论），未证实原版默认时写“工程默认值已核对，原版默认值 UNKNOWN”；
5. §2 049 门禁核查列出六项准确名单 → 已加六项表（C-REV2 行级分类 DIRECT：switch_virtual_location / switch_track / switch_physical_track / switch_track_instant / switch_device_fake / switch_device_empty），逐项三集合登记，048-C §5“Privacy 2 / Location 4”与 C-REV2“Location 4 + 风控 2”无法勾稽记为 E-C17 数据口径缺口，不裁定、不改 048-C；
6. §5 六问修正第 2 问，并补 Pass 2 blocked 处理 → 26 条越狱检测 Pass 2 三要素栏填 BLOCKED／N/A，不执行深查；
7. §5 证据台账更新指定现有台账 → 台账 = 本轮结果文件 §5 节 + `bluedhush-exchange/HANDOFF.md` §1，不新建文件，HANDOFF 无法更新时记原因由父侧补记。

另落实：§3 #3 fkj 实现仅作 CORROBORATED，不得替代原版返回语义；§0 的“-56 已推 builds/”补父侧实测依据（2026-12-05 16:36 raw 重下载 SHA 核验 + 推送 commits）。保留边界不变。待 GPT REV1 窄审复核。

---

## 8. revision

task_id: 048 · task_revision: 056-P0
