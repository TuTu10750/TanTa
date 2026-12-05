# 任务 050 — Gallery 照片与相册实施（接线 + 编包）

- task_id: 048 · task_revision: 050 · 类型：实施（接线 + 编包）
- 前置：048-C1 已阶段性闭合（2026-12-05 00:49，GPT 会话 13「阶段性通过」）；054 已阶段性闭合（2026-12-05 08:43，GPT 会话 14「阶段性通过（只读设计阶段）」，054-REV1 结果 commit 8d8e521e，6,642 B，内容 SHA-256 dce79a59…，blob c0fa3beb…；E-C05 未闭合/P3，master 关系 UNKNOWN）。本轮为终极方案 §4 第 1 行（050 Gallery）的实施轮，P2 顺序第 1 位。
- 本任务书须经 GPT 会话 14 审查至「方案可执行」后方可推送执行；执行结果文件由 Minis 完成后立即推送 GitHub，不得等待 GPT 对结果的审查。GPT 对执行结果进行事后审查，审查结论及必要补正记录另行提交。
- 修订：本稿为 REV1（GPT 会话 14 2026-12-05 09:08 裁决「需修改」后修订：§4 保存闸门改只核验不接线；§10 验收分母改批准接线开关；新增 §13 GPT 审查边界；其余按裁决接受）。GPT 复审通过后以本稿推送。

## 0. 前置与基线

1. **只交两个新文件**：结果文件 `results/task-048-050.md`（本轮全部证据、接线记录与验收结论）+ 成品包 `builds/BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（仅覆盖式命名，不得带版本号；试包编号顺延为 -55，若构建计数顺延不一致，以实际构建计数为准并记录）。**推送时序不同**：结果文件执行完**立即推 GitHub**并报内容 SHA-256（新立规，不得等 GPT 审查）；成品包须等 GPT 对结果文件的事后审查通过后再推（见 §8）。
2. **命名核对**：结果文件 `results/task-048-050.md` 已按 HANDOFF §4 与既往轮次核对——HANDOFF 格式为 `results/task-XXX-<英文短名>.md`；054 用 `task-048-054-design.md`、054-REV1 用 `task-048-054-rev1.md`、R2 实施用 `task-048-r2-implementation.md`。本轮取 `task-048-050.md`（task-048-<revision> 词干，与 054-REV1 结构一致，省略短名）；若 GPT 要求加短名，改为 `task-048-050-implementation.md`，改动须记录。
3. **审计基线**：源码快照 `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`；`HushSettingsRows.inc` SHA-256 `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839`；父侧行表 SHA-256 不可直接读取 → UNKNOWN。调查路径：工程源码 `/tmp/r2work/BluedHush`；宿主 7.50.3 脱壳二进制 `/tmp/imgc048/Blued`（C1-REV1 同款路径；若路径有变，记录实际路径）；原版 dylib `/root/bluedhush/`。记录执行时仓库 commit、结果推送 commit 与源码基线 commit（结果推送 commit 与源码基线不同源，须分别记录）。
4. **基线复核（DIRECT，与 C1/C1-REV1 一致，无新漂移方可继续）**：109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28。漂移先记录、不强行凑平、不改冻结基线。
5. **048-C1 结论逐项（本轮的全部出发点，以 C1 为准；048-C §2.7 曾标 5 开关全 CANDIDATE，C1 已修正，修正处见下）**：
   - Gallery 20 条 hook 登记：origImp 全部非 0（无 BLOCKED_ORIG_UNKNOWN）；replacement 全部 NULL 骨架；与 5 key 的功能对应全部「无」（C1 §1.2）。
   - 5 开关：3 CANDIDATE（switch_chat_gallery、switch_chat_gallery_ball、switch_legacy_auto_import）+ 2 UNKNOWN（switch_chat_album 归属冲突、switch_auto_pick_photo 无槽 xref）（C1 §1.1）；5 开关在重建工程内 0 处读取（消费者读取全 0）。
   - 20 条 types：15 条 B 档（宿主 7.50.3 脱壳二进制 class_ro 方法表，DIRECT）+ 5 条 UNKNOWN（C1-REV1 §1）；A 档 `objc_meta.txt` 沙盒内不存在；C 档无显式 types 常量。
   - 安装器：`HushInstallGallery`（`Modules/HushGallery.m`）只做计数循环 `(void)cls; (void)sel; pending++`，**未调用 `HushPatch hookClass`**，即使恢复也不会实际安装（C1 §1.2/§2 DIRECT）；`Tweak.x:40` 注释「临时禁用，二分定位」，禁用起点早于 project-38 快照，原因 UNKNOWN；entry 日志就绪 0/20（C1 §2）。
   - switch_watermark 归属 UNKNOWN（C1 §3.3）：原版消费者在 BDPhotoBrowserBasicCell，不在 Gallery；Gallery 20 条无该宿主类；**不列 CANDIDATE**。048-C §7「闸门归属 E-C06 定为 Gallery 050」的表述是范围建议，不是已证实归属结论；本轮以 C1 §3.3 为准，**不预设闸门归 Gallery**（见 §4）。
   - C1-REV1 追溯信息（父侧已核对，GPT 00:49 复审「阶段性通过」）：结果文件 5,619 B，SHA-256 `1fd4c000…`，blob `40c754a5…`；首次推入 commit `38a35d86cc`，其后记录行清理 commit `456404a049`；38a35d86cc 提交信息写「B档16条」与正文 15 条差 1，**正文为准，Minis 笔误**，不构成新补做项。C1-REV1 的 5 UNKNOWN 措辞已按 GPT 00:44 收紧：不写「方法继承自 UIKit（UIView）」为已证实，改为「目标类 class_ro 未发现该方法；UIKit 元数据及完整 superclass/declaring-class 链尚未确认」。
   - **C1 闭合不等于批准接线**：GPT 00:49 裁决明确——048-C1 阶段性闭合「不等于批准 Gallery 接线、恢复安装器、编译或产包」。本轮接线内容仍须经本任务书的 GPT 审查，逐条按 §1–§5 的证据规则执行。
6. **终极方案 §4 第 1 行（本轮范围）**：20 条 hook 接线（5 UNKNOWN types 为 ABI 前置条件，未确认不 hook）+ 5 开关接线（3 CANDIDATE + 2 UNKNOWN）+ 恢复 HushInstallGallery（现只计数不安装）；验收：本轮批准接线的开关逐项运行时验证（2 个 UNKNOWN 不计入分母），保存原图无水印在主页相册验证。证据来源：048-C1/C1-REV1；fkj 保存闸门；Enhancer 闪照转视频（VIDEO_URL）与 setter 对照。
7. **裁决点 5 的 3 条硬约束（终极方案 §5，GPT 02:39 同意，本轮逐条遵守）**：①本轮开始前先列出本轮 hook 清单及其证据状态（即 §2 表）；②只分析本轮功能依赖的 hook，不因同类或同 key 自动扩大范围；③本轮结束后更新证据台账，未分析项保持 UNKNOWN，不影响已闭合部分的验收。

## 1. 第 0 步：ABI 前置条件——5 UNKNOWN types 确认（先做，不通过不接线）

C1-REV1 §2 的 5 条 UNKNOWN（均为 `BDPersonPrivacyAlbumCollectView`，目标类 class_ro 无此方法；A 档缺失；C 档无记录）：

| # | 方法 | C1-REV1 origImp | 证据缺口（C1-REV1 §2 原文） |
|---|---|---|---|
| 12 | didMoveToSuperview | 0x118f9c | 宿主类 class_ro 方法表无此方法；`objc_meta.txt` 沙盒不存在；源码无显式 types 常量 |
| 13 | layoutSubviews | 0x119284 | 同上 |
| 16 | setAlpha: | 0x118ee4 | 同上 |
| 17 | setFrame: | 0x119078 | 同上 |
| 18 | setHidden: | 0x118e2c | 同上 |

执行顺序（缺一不可，顺序不可颠倒）：

1. **重核 B 档（不得跳过）**：按 C1-REV1 同款办法，从宿主 7.50.3 脱壳二进制的 `BDPersonPrivacyAlbumCollectView` class_ro 方法表逐条复核 5 条是否仍无记录；同时沿 superclass 链向上逐级查 class_ro（须记录查到的每一级类名与结果，查到哪一级、停在哪一级）。**只重复 C1-REV1 已做过的方法而得出同一结论，不算新的确认**——本步的新增量必须是 superclass 链核查。
2. **SDK 头文件签名推导（仅当第 1 步仍无记录时）**：在沙盒 iPhoneOS SDK 的 UIKit 头文件中找到 5 条方法的声明（记录头文件名 + 行号 + 声明原文），据声明推导 types 编码。证据等级记 **CORROBORATED（SDK 头文件推导），不是 DIRECT**；推导过程逐条写清（参数类型→编码字符的对应关系），不得只贴结论。
3. **判定**：5 条中确认了 types 的，方可进入 §2 接线；**未确认的 hook 不接线、不猜填、不纳入**；若确认不了，保持不 hook 并记 UNKNOWN，写入结果文件（§2 表中该行 types 列保持 UNKNOWN，处置列写「未接线」）。
4. **功能依赖前置（裁决点 5 第 2 条）**：即使 types 确认，仍须先在 §2 表中写明该 hook 被 Gallery 哪个功能依赖（依赖关系须有证据：原版调用链、宿主方法语义或已证实的开关对应）；**无功能依赖的 hook 不接线**，即使 types 已确认。这 5 条是 UIView 生命周期方法（didMoveToSuperview / layoutSubviews / setAlpha: / setFrame: / setHidden:），hook 后会影响每一次布局与可见性变化，**不得以「登记表里有」为由默认接线**。
5. **措辞纪律**：结果文件中不得写「方法继承自 UIKit（UIView）」为已证实结论（GPT 00:44 收紧）；只能写已核查的事实——「目标类 class_ro 未发现该方法；superclass 链核查到 X 级（结果）；SDK 头文件声明见 Y」。

## 2. 20 条 hook 接线清单

**接线总规则（048-C §4 接线契约，逐条遵守）**：①读值点：replacement 内每次调用时 `[[HushConfig shared] isEnabled:@"<key>"]`，不得安装时缓存；不得绕过 `hush_explicit_` 语义直接读 NSUserDefaults；读的 key 必须与面板行 key 一致。②OFF 透传：参数原样传、返回值原样回，不得改写；ON 行为须逐 hook 写清（是否调 orig、调用次数、副作用）。③master 不默认 gating（与本轮无关，purify_master 不在本轮）。④origImp 缺失不得接线（本轮 20 条 origImp 全完整，此条仅作复核）。⑤行类型规则与本轮无关。⑥安装器一次只恢复一个模块（见 §6）。⑦写 replacement 前逐条核 types（§1；禁用默认 `void(id,SEL,id)` 模板）。

**逐条表（class / selector / types / 来源档 / origImp / replacement 现状 / gating key / ON 行为契约来源）**：

| # | 宿主类 | 方法 | types | 来源 | origImp | replacement | gating key | ON 行为契约来源 |
|---|---|---|---|---|---|---|---|---|
| 1 | BDHomeAlbumCell | configureAllAlbum:lockStatus:isMultiple:indexPath: | `v40@0:8@16i24B28@32` | B | 0x11ada4 | NULL→待写 | 待定（见下） | UNKNOWN（无原版行为证据） |
| 2 | BDHomeAlbumCell | p_configureTempAlbum:lockStatus: | `v28@0:8@16i24` | B | 0x11b044 | NULL→待写 | 待定 | UNKNOWN |
| 3 | BDHomeAlbumCell | p_hideEffectView: | `v20@0:8B16` | B | 0x11b180 | NULL→待写 | 待定 | UNKNOWN |
| 4 | BDHomePrivacyAlbumModel | access_private_photos | `i16@0:8` | B | 0x11a568 | NULL→待写 | 待定 | UNKNOWN |
| 5 | BDHomePrivacyAlbumModel | privacy_photos_has_locked | `i16@0:8` | B | 0x11a444 | NULL→待写 | 待定 | UNKNOWN |
| 6 | BDHomePrivacyAlbumModel | setAccess_private_photos: | `v20@0:8i16` | B | 0x11a5fc | NULL→待写 | 待定 | UNKNOWN |
| 7 | BDHomePrivacyAlbumModel | setPrivacy_photos_has_locked: | `v20@0:8i16` | B | 0x11a4d8 | NULL→待写 | 待定 | UNKNOWN |
| 8 | BDHomePrivacyAlbumModel | setStatus: | `v20@0:8i16` | B | 0x11a3b4 | NULL→待写 | 待定 | UNKNOWN |
| 9 | BDHomePrivacyAlbumModel | status | `i16@0:8` | B | 0x11a320 | NULL→待写 | 待定 | UNKNOWN |
| 10 | BDPersonPrivacyAlbumCollectView | access_private_photos | `i16@0:8` | B | 0x1195f0 | NULL→待写 | 待定 | UNKNOWN |
| 11 | BDPersonPrivacyAlbumCollectView | convertToSwiftStatus:obj: | `@28@0:8i16@20` | B | 0x118d68 | NULL→待写 | 待定 | UNKNOWN |
| 12 | BDPersonPrivacyAlbumCollectView | didMoveToSuperview | UNKNOWN（§1） | — | 0x118f9c | NULL→§1 通过后待写 | 待定 | UNKNOWN |
| 13 | BDPersonPrivacyAlbumCollectView | layoutSubviews | UNKNOWN（§1） | — | 0x119284 | NULL→§1 通过后待写 | 待定 | UNKNOWN |
| 14 | BDPersonPrivacyAlbumCollectView | privacy_photos_has_locked | `i16@0:8` | B | 0x1194cc | NULL→待写 | 待定 | UNKNOWN |
| 15 | BDPersonPrivacyAlbumCollectView | setAccess_private_photos: | `v20@0:8i16` | B | 0x119684 | NULL→待写 | 待定 | UNKNOWN |
| 16 | BDPersonPrivacyAlbumCollectView | setAlpha: | UNKNOWN（§1） | — | 0x118ee4 | NULL→§1 通过后待写 | 待定 | UNKNOWN |
| 17 | BDPersonPrivacyAlbumCollectView | setFrame: | UNKNOWN（§1） | — | 0x119078 | NULL→§1 通过后待写 | 待定 | UNKNOWN |
| 18 | BDPersonPrivacyAlbumCollectView | setHidden: | UNKNOWN（§1） | — | 0x118e2c | NULL→§1 通过后待写 | 待定 | UNKNOWN |
| 19 | BDPersonPrivacyAlbumCollectView | setPrivacy_photos_has_locked: | `v20@0:8i16` | B | 0x119560 | NULL→待写 | 待定 | UNKNOWN |
| 20 | BDPersonPrivacyAlbumCollectView | updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums: | `v48@0:8@16@24B32i36i40i44` | B | 0x118a80 | NULL→待写 | 待定 | UNKNOWN |

**逐条接线前的必填项（缺任一不得写 replacement）**：

1. **gating key 判定**：C1 §1.2 已证实 20 条与 5 key 的功能对应全部「无」——即没有任何一条 hook 有已证实的 gating key。写 replacement 前，须逐条从原版 dylib 证据定位 gating key（原版 key 全局槽 xref + 宿主调用链，048-IMG-D 方法；或原版运行时读点）。定位到的 key 写进上表「gating key」列并附证据；**定位不到的，gating key 记 UNKNOWN，该 hook 不接线**（replacement 保持 NULL，处置列写「未接线：gating key 未定位」）。**不得按方法名猜测 gating key，不得把 5 开关默认分摊到 20 条 hook 上。**
2. **ON 行为契约**：E-C14 未闭合——486 条 NULL replacement 的行为契约均未定，本轮 20 条的 ON 行为同样 UNKNOWN。逐条写清：ON 时是否调 orig、调用次数、参数/返回值改写、副作用、线程与对象生命周期；缺任一字段记该字段 UNKNOWN。**无原版证据的 ON 行为一律 UNKNOWN，不得编行为**（054 任务书 §2 同款规则）。只有 gating key 与 ON 行为均有证据的 hook 才能接线。
3. **OFF 行为**：一律透传 orig（参数原样、返回值原样），须逐条验证并记录。
4. **验收口径**：「20/20 全接线」**不是**本轮硬验收指标。验收改为：20 条逐条有处置结论（已接线 + 证据 / 未接线 + 缺口），已接线项逐条有入口日志与真机行为验证（见 §8）；未接线项保持 NULL 不得强行接线。结果文件须交完整 20 行接线表（不是只报数字）。

## 3. 5 开关接线条件

| 行 | key | 行标题 | 证据等级（C1 §1.1） | 原版槽 xref（048-IMG-D 方法，DIRECT 限静态范围） | 接线条件 |
|---|---|---|---|---|---|
| 119 | switch_chat_album | 普通照片入库 | UNKNOWN（冲突） | `ChatAlbum` 槽 0x239250 → 2 处，落在 HushRecallTapTarget 区（`.onTap:`），非 HushGal 区（C1 §1.1 原文缩写） | **本轮不接线**。归属冲突未解决；若 Minis 发现新证据，另立补证，不得在本轮内自行升 CANDIDATE 或接线 |
| 120 | switch_chat_gallery | 展览馆入口 | CANDIDATE | `_HushKeyChatGallery` 槽 0x2391e8 → 1 处，HushGalController 区 | 接线前须先定位重建工程内的消费者点（对应 HushGalController 区的读点/调用链）；定位到→按 §2 规则接线；定位不到→不接线，记 UNKNOWN |
| 121 | switch_chat_gallery_ball | 聊天页照片墙球 | CANDIDATE | `ChatGalleryBall` 槽 0x2391f0 → 1 处，HushGalController 区（C1 §1.1 原文缩写） | 同上 |
| 126 | switch_legacy_auto_import | 自动导入 Eric 大佬插件的闪照 | CANDIDATE | `LegacyAutoImport` 槽 0x2391f8 → 2 处，HushGalSection 区（C1 §1.1 原文缩写） | 同上；另注意：原版功能证据仅有 HushGalSection 区 xref（旁证），无运行时时序证据 → 功能证据 UNKNOWN，ON 行为不得编 |
| 129 | switch_auto_pick_photo | 发布时核对已选张数 | UNKNOWN | `AutoPickPhoto` 槽 0x239240 → 0 处槽 xref；仅 CFString 默认表 1 处（C1 §1.1 原文缩写） | **本轮不接线**。无消费者证据；不得凭行标题猜功能接线 |

补充：

1. 5 开关在重建工程内 0 处读取（C1 §1.1 DIRECT）——「接线」的前提是先有消费者点。**不得为接线而编造消费者点**；消费者点的定位方法与证据等级逐项记录（原版槽 xref 区 ≠ 重建工程内已定位的消费者点，前者是旁证，后者才是接线依据）。
2. 展览馆入口 / 照片墙球的 R1 真机录屏证据不在沙盒 → 对应 UI 行为核对 UNKNOWN（C1 §1.1）；真机验收时以 -55 实测为准（见 §8）。
3. 归属规则（048-C §1.3）：仅凭面板组名「照片与相册」对应 → CANDIDATE，不得升 CORROBORATED；多模块候选或证据冲突 → UNKNOWN。

## 4. 保存闸门（switch_watermark，getter 版为准）

**契约（048-IMG-D DIRECT，原版 dylib 静态反编译）**：

- `BDPhotoBrowserBasicCell album_ban_save` getter（原版地址 0x11bb08，orig 槽 0x2989a8）与 `feed_pic_ban_save` getter（0x11bb9c，orig 槽 0x2989b0）：读 `isEnabled:*(0x2390c8)`（= `switch_watermark`）；为真 → `return 0`（保存禁令=NO，放行）；为假 → 尾调 orig（`br x3`）。
- `setAlbum_ban_save:` / `setFeed_pic_ban_save:`（0x11bc30 / 0x11bcc0）：同样读 `switch_watermark`；为真 → 强制写入 0；为假 → 尾调 orig。
- `BDPhotoBrowserController isSecurity` / `isChatProtection`（0x11b580 / 0x11b750）及 setter：同时读 0x2390b8（`switch_private_photo`）与 0x2390c8（`switch_watermark`）做组合判断。
- `BDGlobalConfig is_open_pic_ban_save`（0x11bd50，`HushPurify.m:49` 登记，origImp 0x11bd50）：读 `switch_watermark`，为真时调用 `FUNC_38744`。与 watermark 闸门是否同一入口**无直接证据 → UNKNOWN，不合并**（C1 §3.2）；本轮不碰 Purify 模块，不动该登记。
- 判定键是 **`switch_watermark`**（0x2390c8，12 处引用；辅以 `switch_private_photo`），**不是 `switch_image_save_menu`**（048-IMG-D §3；`switch_image_save_menu` 保持 OPEN/UNRESOLVED，不标 OFF/废弃/未实现）。

**本轮定位（GPT 2026-12-05 09:08 裁决「需修改」第 3 问，REV1 修订）**：050 **只核验 getter 契约，不实施闸门接线**。不解冻、不修改 -47 AntiRecall 三文件；不为绕过冻结而将 getter 移到其他模块重复登记；不预设保存闸门归属 Gallery。本轮只完成 getter 的类型、返回语义、调用点及原始 IMP 状态核验（见下）；若后续确认该 getter 必须依赖冻结文件中的代码或登记，记录阻塞，另行提交解冻/归属裁决，不在 050 内自行处理。

**实施前须闭合（终极方案 §5 裁决点 2，GPT 02:39 限定）**：getter 的完整类型、返回语义、调用点、原始 IMP 状态。逐项要求：

1. **类型**：`album_ban_save` / `feed_pic_ban_save` getter 的 types 须按 C1-REV1 办法从宿主 7.50.3 脱壳二进制 class_ro 确认（`BDPhotoBrowserBasicCell` 方法表）；未确认前不得写 replacement。fkj 源码中两 getter 声明为 `- (unsigned int)`（`Tweak.xm:498–499`），只作参考，不作 types 证据。
2. **返回语义**：0 = 放行保存（禁令=NO），非 0 = 禁止；OFF 时尾调 orig 的返回值原样回，不得改写。
3. **调用点**：`handleLongpress:` → `gjw_actionSheet:clickedButtonIndex:` → `p_savePhoto` 链路中 getter 的实际调用位置（048-IMG-C 已证实链路）；记录调用方与调用时机，不得只写「某处调用」。
4. **原始 IMP 状态**：orig 槽 0x2989a8 / 0x2989b0 的可调用性按 054 任务书 §3 的解阻标准核验（静态对应 + 目标运行环境中可核验的实际 IMP + class/selector + 准确 types + 调用约定与生命周期）；未满足前 BLOCKED_ORIG_UNKNOWN，不得接线。

**禁止事项（GPT 02:39 限定，原样执行）**：

- **不得把 Enhancer setter 的强制关闭逻辑移植进 getter**。Enhancer hook 的是 setter（`setAlbum_ban_save:` replacement 0x6a62c，orig 槽 0x173200；`setFeed_pic_ban_save:` 0x6a688，orig 槽 0x173208；`HeIsUnblockAlbumSaveEnabled` 开时强制参数为 0 再走 orig——enhancer-key-materials.md §3.5 DIRECT）。BluedHush hook 的是 getter，两条路都能放行保存，但接线点不同；**以 BluedHush 原有设计为准，Enhancer setter 写法只作对照**。
- **不得把 fkj 的无条件 return 照搬进 getter**。fkj（`BluedHook-main/BluedHook-main/Tweak.xm:486–522`）：`is_open_pic_ban_save → NO`（无条件）、`album_ban_save → 0`、`feed_pic_ban_save → 0`（均无条件）。BluedHush 原版是**条件** getter（watermark ON → 0，OFF → orig）；fkj 的无条件版只作行为参考，**不得**写成无条件 return 0。
- **不得据此推断所有保存路径都由该 getter 控制**。048-IMG-C 已证实保存本体是 `p_savePhoto`（插件字符串中无 `p_savePhoto`，未替换保存本体）；闸门只介入保存资格判定。

**归属与登记位置（本轮必须先定位，后接线）**：

1. C1 §3.3 已裁决 watermark 归属 UNKNOWN（原版消费者在照片浏览器，不在 Gallery；Gallery 20 条无 `BDPhotoBrowserBasicCell`）。**050 不预设闸门归 Gallery**；接线位置以重建工程中实际登记该 hook 的模块为准。
2. C-REV2 已记录：重建工程 AntiRecall 内 `album_ban_save` / `feed_pic_ban_save` 是透传桩（只日志 + 调 orig，不读 key）。Minis 须先核查：该透传桩位于哪个文件、哪几行；getter hook 的登记表在哪个模块文件。
3. **冻结冲突处理（GPT 09:08 已裁决）**：不解冻、不转移模块归属、不重复登记。050 只核验 getter 契约；若核查确认 getter 的登记或实现必须依赖冻结文件内的代码，记录阻塞并报告，由 GPT/父侧另行裁决解冻或归属路径，不得在 050 内自行处理（见 §9 停止规则第 6 条）。

## 5. 闪照转正常（Enhancer 对照，不预设功能）

Enhancer 证据（enhancer-key-materials.md §3.1，DIRECT，replacement 地址与 orig slot 均为 Enhancer dylib 内 file offset）：

- `BluedFileCache deleteFlashListFromFile`（类方法，replacement 0x82530，orig slot 0x173d28）：`HeIsSnapImgToNormalEnabled`（0x156e40）或 `HeIsSnapVideoToNormalEnabled`（0x156e60）任一为真 → 直接 return，不调 orig，闪照列表文件不删除 → 闪照/闪视频留存；两者都为假 → 尾调 orig，正常删除。底层是**阻止宿主删除闪照文件**，不是改闪照属性。
- `GJIMSessionService p_handlePushPackage:`（replacement 0x812ac，orig slot 0x173c88）：改写 msgExtra，写入标记 `BLUEDHOOK_IS_FLASHTXT` 与 `BLUEDHOOK_VIDEO_URL`；在 0x8175c、0x81814 两处调用 orig（改写后交给 orig 处理，不是丢弃）。
- `BLUEDHOOK_VIDEO_URL` 是 BluedHush 缺失的标记；`HeIsNativeConvertedSnapVideo` 为已转码闪视频标记。

本轮要求：

1. **先核查登记有无**：重建工程 11 模块登记表中是否有 `BluedFileCache deleteFlashListFromFile` hook（C1/C1-REV1 未核查此项）；有则记录模块与 origImp/replacement 状态，无则记「重建工程无此登记」。
2. **开关映射缺口**：5 Gallery 开关中没有「闪照转正常」开关；最接近的是 `switch_legacy_auto_import`（「自动导入 Eric 大佬插件的闪照」，CANDIDATE），但那是**导入**闪照，不是闪照转正常。**不得把 `switch_legacy_auto_import` 默认为闪照转正常的门禁 key**。
3. **VIDEO_URL 标记**：只在确认 BluedHush 有对应闪照转视频功能后才补；**不得先加标记再找功能**。若本轮确认不了，记 UNKNOWN，留待后续轮次（不得为补标记而编功能）。
4. Enhancer 的改写式路径（msgExtra 标记写法）只作对照；BluedHush 047 防撤回已有自有实现，本轮不碰 AntiRecall。

## 6. 安装器恢复（HushInstallGallery）

恢复前置条件（C1 §2.4，逐条执行，缺一不可）：

1. 一次只启用一个模块安装器（本轮只恢复 Gallery，不得顺带恢复其他 9 个被注释的安装器）。
2. 该模块内 replacement + entry 日志先补齐（§2 的已接线 hook 全部有 replacement 且首行有入口日志；未接线 hook 不计入）。
3. 恢复后首要验收 = entry 日志出现（测日志，不测功能）；入口日志 0/20 的判定规则：**入口日志为 0 只查安装、不准改函数体**（铁规则；见 §7）。须逐条记录：安装器是否被调用、hookClass 是否被调用、每条 hook 的安装返回值。
4. 记录入口日志、初始化与回归，确认无回归再启用下一个（本轮只有一个模块，回归指 -54 基线：主面板 9 组、102/109 ON、备份 3 行 ActionRow 均不受影响）。
5. 一次全开不准；失败只停该模块（停 Gallery，不得扩大停其他模块）。
6. 恢复方式：`HushInstallGallery` 须补上 `HushPatch hookClass` 调用（现只有计数循环）；补实现前须先有 §2 的 replacement 与 §7 的入口日志。**只恢复安装器不等于接线完成**——安装器恢复后 20 条是否实际安装，以入口日志为准。
7. `Tweak.x:40` 的注释「临时禁用，二分定位」：恢复时须记录该行注释的处理（解除注释 / 保留注释另行启用，二者选一并写理由）；禁用原因仍 UNKNOWN，不得在结果文件中写「原因已查明」。
8. 本轮不恢复其他模块安装器；不改 `Tweak.x` 除 Gallery 安装器外的任何行。

## 7. Hook 纪律（照抄执行）

1. 新钩子首行先记入口日志。
2. 入口日志为 0 只查安装、不准改函数体。
3. 同一方法只装一套钩子。
4. 同一修法最多两轮。
5. 写 replacement 前先核 `objc_meta.txt` 的 types 行（禁用默认 `void(id,SEL,id)` 模板）；沙盒无该文件时按 C1-REV1 办法从宿主二进制 class_ro 取 types（B 档），仍无则按 §1 第 2 步处理，不得猜填。
6. 编译 -j1，release 加 DEBUG=0。
7. 读值点规则（048-C §4 第 1 条）：replacement 内每次调用时 `[[HushConfig shared] isEnabled:@"<key>"]`；不得安装时缓存；不得绕过 `hush_explicit_` 语义直接读 NSUserDefaults；读的 key 必须与面板行 key 一致。

## 8. 交付

只交 §0 第 1 项指定的两个新文件（结果文件 + 成品包三件套）；不得改写 C1/C1-REV1/048-C/054 结果文件，不得新建其他结果文件。

结果文件 `results/task-048-050.md` 内容：§0 基线复核与漂移；§1 五条 UNKNOWN types 逐条确认记录（含 superclass 链核查级数、SDK 头文件引用）；§2 完整 20 行接线表（每行含 gating key 判定证据与 ON 行为契约字段，缺项记 UNKNOWN）；§3 5 开关逐项接线记录（消费者点定位证据或未接线缺口）；§4 保存闸门闭合记录（类型/返回语义/调用点/orig IMP 状态四项逐项结论）；§5 闪照转正常核查记录；§6 安装器恢复记录（hookClass 调用、入口日志逐条统计、回归记录）；§7 证据台账更新（裁决点 5 第 3 条：本轮结束后更新，未分析项保持 UNKNOWN）；§8 边界与冻结确认；§9 未闭合项清单。执行完立即推 GitHub，并报告文件内容 SHA-256（**内容 SHA-256，不是 git blob SHA**；核对以内容 SHA 为准）。

成品包推送时序：结果文件先行立即推；成品包（`builds/BluedHush.deb` / `.dylib` / `.plist`，覆盖式命名）**等 GPT 对结果文件的事后审查通过后再推**；GPT 审查结论及必要补正记录另行提交（补正不等待，先推结果文件）。

HANDOFF 更新：本轮推送须随同一推送更新 `bluedhush-exchange/HANDOFF.md` 第 1 节（当前任务改为 050，记录执行结果与 GPT 裁决）；HANDOFF 是唯一接手档案，每做完一次任务就更新。

## 9. 红线

- 不绕授权门禁；不碰 HushLicense（不分析、不改动授权校验语义；049 的 6 门禁开关与本轮无关，Gallery 5 开关均非门禁）。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；不为未归属 key 新建开关行；不改产品面板代码。
- 不碰 054/056/055/052/053/057/058 及 051（一次一个任务；`BDGlobalConfig is_open_pic_ban_save` 在 `HushPurify.m:49`，属 Purify，本轮不动）。
- AntiRecall 三文件零改动（-47 冻结）；保存闸门登记若在冻结文件内，按 §4 停止规则处理，不得擅自改。
- 原版 dylib 与老师材料（fkj/Enhancer/FakeGPS/FakeTools/eric deb/注入包/Surge 脚本）绝不推公开仓库；只读核查，不安装、不运行、不改动。
- 不新增 hook（超出 048-C 605 清单的 hook 须单独授权；`BluedFileCache deleteFlashListFromFile` 若重建工程无登记，是否新增由 GPT 裁决，本轮不自行新增）。
- 结果文件执行完立即推 GitHub 并报内容 SHA-256（不得等 GPT 审查）；成品包等 GPT 审查通过后再推。

## 10. 停止规则与验收

**停止规则**：

1. 只做本任务书范围；超出范围先停，写入结果文件「未做」并说明原因。
2. §1 的 ABI 前置条件未闭合仍强行接线 → 停下并报告（5 UNKNOWN types 未确认的 hook 不得接线）。
3. 某 hook 的 gating key 三源无法确认 → 该 hook 记 UNKNOWN 不接线，不得猜归属、不得凭空编实现（其余已闭合 hook 继续）。
4. 入口日志全 0 且安装查不出原因 → 停下并报告（只查安装：安装器是否被调用、hookClass 是否被调用、安装返回值；不得改函数体碰运气）。
5. 接线需要改动 R1 冻结基线 → 停下并报告，不得擅自改动。
6. 保存闸门核验发现登记或实现必须依赖 -47 冻结的 AntiRecall 三文件 → 记录阻塞并报告（见 §4），由 GPT/父侧另行裁决解冻或归属路径，不得在 050 内自行处理。
7. 接线需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
8. 需要新增 hook（超出 605 清单）→ 停下并报告，新增须单独授权。
9. 编译失败同一修法两轮未过 → 停下并报告，换思路（铁规则：两轮无进展换思路，从第一性原理找最本质原因）。

**验收（GPT 审查标准 + 真机验收标准）**：

1. §1 五条 UNKNOWN types 逐条有确认记录（确认 / 仍 UNKNOWN + 缺口），未确认项未被纳入接线。
2. §2 完整 20 行接线表已交付：每行含 gating key 判定证据、ON 行为契约字段（缺项记 UNKNOWN，不得编行为）；已接线项逐条有入口日志证据；未接线项有明确缺口记录。
3. §3 5 开关逐项有结论：CANDIDATE 3 项有消费者点定位证据或未接线缺口；UNKNOWN 2 项未被接线、未被擅自升级。
4. §4 保存闸门四项（类型/返回语义/调用点/orig IMP 状态）逐项有核验结论；**本轮不接线**（只核验 getter 契约，不解冻 -47，不转移模块归属，不重复登记）；未移植 setter 逻辑、未照搬 fkj 无条件版。
5. §6 安装器恢复记录完整：`HushPatch hookClass` 已调用、入口日志逐条统计、-54 基线无回归。
6. **真机验收**（成品推给 Arue 前须先过静态验收；真机标准）：**本轮验收分母为经证据审查批准接线的 Gallery 开关**（2 个 UNKNOWN 开关不计入本轮分母，仍记录为 UNKNOWN / 未接线）；每个批准接线的开关必须具备运行时消费证据、预期行为和真机验证结果；面板显示 ON、Defaults 写入、日志打印 ON 均**不算**生效证据（终极方案 §6 GPT 修订；-54 已显示照片 5/5 ON，显示≠生效）；**保存原图无水印**须在**主页相册保存**中验证（2026-12-03 18:26 Arue 纠正：聊天照片原版与插件均无水印，水印差异只在主页相册保存中观察；聊天照片保存不作水印验收依据），并分别核验开关 ON / OFF 的预期行为；保存原图（未压缩）与无水印两项分别验证、分别记录；**若本轮没有任何开关满足接线条件，不得为凑验收而强行接线**，报告阻塞原因与逐条处置结果。
7. 本轮结束后证据台账已更新（裁决点 5 第 3 条）；未分析项保持 UNKNOWN。

## 11. 本轮不裁定事项

- 054 的 E-C05/P3、purify_master 三选一、master 与子项运行时关系：054 已阶段性闭合（E-C05 未闭合/P3，master 关系 UNKNOWN），本轮不碰、不重议、不选 gating 方案。
- SVGA 契约（054 #119–121，终极方案 §5 裁决点 1）：属 054 Purify 实施轮，本轮不碰。
- 三边定位（052）：属 052 轮，本轮不碰；`social.irisgw.cn` 与 `BDBCSignRequestSigner` 不在本轮范围。
- FakeTools 抽取：单独立任务，058 轮之前，本轮不做。
- 605 总账勾稽（终极方案 §6 第 2 项）：须先做只读总账勾稽才可作最终验收指标，本轮不做总账勾稽；本轮验收分母为 §2 的 20 条 + §3 的 5 开关 + §4 闸门，不以 605 为分母。

## 12. 待 GPT 裁决的问题清单（本稿送审时一并提交；获批的执行边界按 054-REV1 §6 写法补入本任务书并以 REV1 推送）

1. §2 的接线前提是否成立：20 条 hook 无已证实 gating key、无 ON 行为契约（E-C14 未闭合）——本任务书要求「无证据不接线、20/20 全接线不是硬指标」是否可接受？还是 GPT 要求先立只读轮补齐 20 条的 gating key 与 ON 行为契约再进入实施？
2. §1 第 2 步的 SDK 头文件签名推导（CORROBORATED 非 DIRECT）是否可作为 5 条 UIKit 方法 types 的接线依据？还是必须另寻 DIRECT 来源（如 UIKit 二进制元数据）？
3. §4 的冻结冲突：保存闸门登记若在 -47 冻结的 AntiRecall 三文件内，是解冻后改桩、还是改由其他模块登记、还是 050 不接闸门只验 getter 契约？请 GPT 裁决处理路径。
4. §5 的闪照转正常：重建工程若无 `BluedFileCache deleteFlashListFromFile` 登记，050 是否新增该 hook（超出 605 清单），还是留待后续轮次？`BLUEDHOOK_VIDEO_URL` 标记的补加条件是否如 §5 第 3 条所写？
5. §3 的 `switch_chat_album`（UNKNOWN 冲突）与 `switch_auto_pick_photo`（UNKNOWN 无 xref）本轮不接线，是否同意？还是 GPT 要求先做定点补证再决定？
6. 真机验收口径（§10 第 6 条）：「相册 5/5 = 逐项运行时生效」与「保存原图无水印只在主页相册验证」是否可接受为本轮验收标准？

## 13. GPT 审查边界（2026-12-05 09:08，会话 14「需修改」，REV1 已落实）

1. 20 条 hook 无 gating key / ON 行为契约：同意「无证据不接线，20/20 全接线不是硬指标」，不要求先全量只读补证；每条 hook 须有独立处置结论（接线 / 不接线 / 证据不足阻塞 / 与本轮功能无关）；不得仅凭 15 条 B 档认定功能契约已闭合；每条接线项须写明对应 Gallery 功能、开关或明确行为依赖；已接线项才进入真机行为验收，未接线项保留 UNKNOWN 或 BLOCKED。
2. SDK 头文件推导：同意作 5 条 UIKit 方法 types 的接线依据，须标 CORROBORATED；须先确认 BDPersonPrivacyAlbumCollectView 真实 superclass 链、方法归属该链而非同名自定义方法、头文件声明与目标 iOS SDK / arm64 构建环境一致、完整类型来源与继承链记入结果；不得伪装成宿主 class_ro 的 DIRECT 证据；链或归属无法确认则该 hook 继续 UNKNOWN 不接线。
3. 保存闸门：050 只核验 getter 契约，不接线；不解冻 -47，不转移模块归属，不重复登记；C1 §3.3（归属 UNKNOWN）为准，不预设 Gallery 归属。
4. 闪照转正常：重建工程无登记则 050 不新增 hook，不扩大 605 清单，功能记未闭合留待后续；VIDEO_URL 仅在确认对应功能及调用点后补。
5. switch_chat_album 与 switch_auto_pick_photo 本轮不接线，无须为本轮强制另立只读补证。
6. 真机验收：分母为本轮批准接线的开关；2 个 UNKNOWN 不计入分母；保存原图无水印只在主页相册验证；无开关满足接线条件时不得强行接线，报告阻塞原因与逐条处置结果。

## 附录：材料位置

- 终极方案：`~/workspace/goals/bluedhush/files/BluedHush-终极方案-2026-12-05.md`（§4 第 1 行 = 050 范围；§5 裁决点 1/2/5；§6 终极验收 GPT 修订）。
- 048-C 设计：`results/task-048-c-design.md`（§2.7 Gallery 表、§4 接线契约、§5 P2 排序、§6 E-C06/E-C14/E-C15、§7 下一轮范围建议）。
- C1：`results/task-048-c1.md`（§1.1 五开关、§1.2 二十条、§2 安装器、§3 watermark；本地存档 `~/workspace/goals/bluedhush/hidden_files/exchange-results-task-048-c1.md`）。
- C1-REV1：`results/task-048-c1-rev1.md`（§1 二十条 types 表、§2 五条 UNKNOWN 缺口；本地存档 `~/workspace/goals/bluedhush/hidden_files/exchange-results/task-048-c1-rev1.md`）。
- 048-IMG-C/D：`results/task-048-img-c.md`、`results/task-048-img-d.md`（保存链路 `handleLongpress:` → `gjw_actionSheet:clickedButtonIndex:` → `p_savePhoto`；闸门 getter 契约 DIRECT；本地存档 `~/workspace/goals/bluedhush/hidden_files/exchange-results/task-048-img-d.md`）。
- Enhancer 抽取：`~/workspace/goals/bluedhush/hidden_files/enhancer-key-materials.md`（§3.1 闪照转视频/VIDEO_URL、§3.5 保存 setter 对照；只作交叉证据，不移植）。
- fkj 起步源码：`~/workspace/bluedhush-work/bluedhook-candidates/BluedHook-main/BluedHook-main/Tweak.xm`（Hook 12 保存闸门，行 486–522；只作行为参考）。
- 054 任务书（格式范本）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-draft-rev1.md`；054-REV1 任务书（§6 GPT 边界写法）：`~/workspace/goals/bluedhush/hidden_files/task-048-054-rev1-draft.md`。
- 054 执行结果与 REV1 结果：`results/task-048-054-design.md`（commit fa8c73f1）、`results/task-048-054-rev1.md`（commit 8d8e521e，GPT 08:43「阶段性通过（只读设计阶段）」）。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`；原版 dylib `/root/bluedhush/`；宿主脱壳版 `/root/blued/`（C1-REV1 调查路径 `/tmp/imgc048/Blued`）。
