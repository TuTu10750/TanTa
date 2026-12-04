# 任务 048-C1-REV1 — Gallery 20 条 hook 登记 types 逐条补证（只读）

- task_id: 048 · task_revision: C1-REV1 · 类型：只读定点补证（不改代码、不编译、不产包）
- 前置：048-C1 执行结果已回（2026-12-05 00:16–00:40，results/task-048-c1.md，10,320 B，已推 GitHub）；GPT 裁决「需补做」（2026-12-05 00:30，会话 13）：§6 验收 5 项中 4 项通过（§0 推送与基线、安装器恢复条件、watermark 归属未预设、红线与冻结），唯一缺项是 §1.2 的 20 条 HushGallery hook 登记表缺少逐条 types（Objective-C 方法类型编码），而任务书 §1.2 明确要求列出宿主类、方法、types、origImp。**本轮只做这一项定点补证，不重跑 C1 其他调查，不重做已通过结论。**
- GPT 审查：草稿一次通过「方案可执行」（2026-12-05 00:33，会话 13，5 项全过 + 5 条执行时验收重点：20 行逐条有 types 或 UNKNOWN、来源须对应具体方法、UNKNOWN 逐条说明已查来源、origImp 与 replacement 沿用 C1 值、结果执行完立即推；不要求 20 条全查成确定值，有证据地标 UNKNOWN 是合格结果）；原 C1 任务书与执行结果不动

## 0. 前置与基线

1. 本轮只交一个新文件 `results/task-048-c1-rev1.md`，执行完**立即推 GitHub**（新立规：结果文件执行完立即推，不得等待 GPT 对结果的审查；GPT 事后审查）。不得再写「不推/父侧推」。
2. 记录执行 commit 与源快照 SHA-256 作审计基线：本次 C1-REV1 执行的仓库 commit、源码快照（project-sync tarball SHA-256）、`HushSettingsRows.inc` SHA-256、实际调查的源码路径；父侧行表 SHA-256 若不可直接读取标 UNKNOWN。**区分两个 commit：结果推送 commit 与 C1-REV1 调查所依据的源码基线 commit；若两者相同，注明相同即可。**
3. 基线复核（DIRECT）：沿用 C1 §0.3——109 SwitchRow / 108 唯一 key；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28。若复核出新漂移，先记录、不强行凑平、不改冻结基线。

## 1. 唯一补证：Gallery 20 条 hook 登记逐条 types

### 1.1 目标表（C1 §1.2 原表，逐条加 types 列）

在 C1 §1.2 的 20 条表基础上**增加 types 列**，保留原有宿主类、方法、origImp、replacement 状态（全部 NULL 骨架）及与 5 key 的功能对应（全部「无」）。20 条如下（宿主类 / 方法 / origImp，C1 已 DIRECT）：

| # | 宿主类 | 方法 | origImp |
|---|---|---|---|
| 1 | BDHomeAlbumCell | configureAllAlbum:lockStatus:isMultiple:indexPath: | 0x11ada4 |
| 2 | BDHomeAlbumCell | p_configureTempAlbum:lockStatus: | 0x11b044 |
| 3 | BDHomeAlbumCell | p_hideEffectView: | 0x11b180 |
| 4 | BDHomePrivacyAlbumModel | access_private_photos | 0x11a568 |
| 5 | BDHomePrivacyAlbumModel | privacy_photos_has_locked | 0x11a444 |
| 6 | BDHomePrivacyAlbumModel | setAccess_private_photos: | 0x11a5fc |
| 7 | BDHomePrivacyAlbumModel | setPrivacy_photos_has_locked: | 0x11a4d8 |
| 8 | BDHomePrivacyAlbumModel | setStatus: | 0x11a3b4 |
| 9 | BDHomePrivacyAlbumModel | status | 0x11a320 |
| 10 | BDPersonPrivacyAlbumCollectView | access_private_photos | 0x1195f0 |
| 11 | BDPersonPrivacyAlbumCollectView | convertToSwiftStatus:obj: | 0x118d68 |
| 12 | BDPersonPrivacyAlbumCollectView | didMoveToSuperview | 0x118f9c |
| 13 | BDPersonPrivacyAlbumCollectView | layoutSubviews | 0x119284 |
| 14 | BDPersonPrivacyAlbumCollectView | privacy_photos_has_locked | 0x1194cc |
| 15 | BDPersonPrivacyAlbumCollectView | setAccess_private_photos: | 0x119684 |
| 16 | BDPersonPrivacyAlbumCollectView | setAlpha: | 0x118ee4 |
| 17 | BDPersonPrivacyAlbumCollectView | setFrame: | 0x119078 |
| 18 | BDPersonPrivacyAlbumCollectView | setHidden: | 0x118e2c |
| 19 | BDPersonPrivacyAlbumCollectView | setPrivacy_photos_has_locked: | 0x119560 |
| 20 | BDPersonPrivacyAlbumCollectView | updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums: | 0x118a80 |

### 1.2 types 填写规则（铁律：先核 types 再写替换；不猜）

- types 指 Objective-C 方法类型编码（如 `v@:`、`@@:`、`v@:@` 等，含返回值与全部参数类型），逐条填写，**每条注明证据来源**（来源分三档：A. `objc_meta.txt` types 行；B. 宿主二进制 ObjC 运行时元数据 / class-dump 类型签名；C. 登记表或源码内显式 types 常量）。
- **不得按方法名猜测 types**：方法名只能提示，不能作为 types 的证据。属性访问器（`access_private_photos`、`status`、`setXxx:`）与 Swift 方法（`convertToSwiftStatus:obj:`）尤其不得凭名推断——须以 A/B/C 档证据为准。
- **无法确认的条目记 UNKNOWN，并说明证据缺口**（缺哪一档证据、已查过哪些来源），不得强行填一个「看起来对」的编码。UNKNOWN 条目逐条列出，不得合并成一句。
- 若同一方法在多处来源的 types 不一致，逐条记录差异，不自行取舍、不覆盖。
- 补证结果只用于 050 实施前置（核实每条 hook 的 types 与方法签名），**本轮不写 replacement、不恢复安装器**。

## 2. 交付物

- 只交一个新文件：`results/task-048-c1-rev1.md`（新文件；不得改写 task-048-c1.md，不得改动其他结果文件）。
- 内容：§0 基线与 commit 记录；§1 完整 20 行 types 表（宿主类 / 方法 / types / 证据来源档 / origImp / replacement 状态）；§2 UNKNOWN 条目清单与证据缺口；§3 边界与冻结确认。
- 执行完立即推 GitHub（§0 第 1 项），并报告文件 SHA-256。

## 3. 边界

- 只读定点补证：不重跑 C1 其他调查（5 开关证据链、安装器恢复条件、watermark 归属均已裁决通过，不重做）；不恢复安装器、不改 Tweak.x、不改代码、不编译、不产包。
- R1 冻结不动（mapping、108 闭合、switch_image_save_menu OPEN）；AntiRecall 三文件零改动；不绕授权门禁；不碰 License 语义；不改产品面板代码。
- 61 条 origImp=0 仍逐条 BLOCKED_ORIG_UNKNOWN；本轮 Gallery 20 条 origImp 全部完整（C1 已 DIRECT），不重核。

## 4. 验收（GPT 审查标准）

1. 完整 20 行表已交付（不是只报数字）：每行含宿主类、方法、types、证据来源档、origImp、replacement 状态；types 逐条有来源，不得出现无来源的编码。
2. UNKNOWN 条目逐条列出并说明证据缺口；无来源冲突未记录的情况。
3. 未恢复安装器、未改代码、未编译、未产包；R1 冻结、AntiRecall 零改动、image_save_menu OPEN 均保持。

## 5. 停止规则

1. 只做 §1 一项补证；超出范围的调查先停，写入结果文件「未做」并说明原因。
2. types 无证据不填、不猜；来源冲突不自行取舍。
3. 统计漂移先报告，不强行凑平。
4. 需要修改冻结基线时停止。
5. 不绕授权门禁、不碰 License。
6. 三铁规则：先核 types 再写替换（本轮只查 types，不写替换）；入口日志为 0 只查安装（本轮不装钩子）；原版 dylib 绝不推公开仓库。

## 附录：材料位置

- C1 执行结果：`results/task-048-c1.md`（10,320 B，GitHub 已有）。
- C-REV2 完整 109 行分类表：`results/task-048-c-rev2.md`（21,314 B，GitHub 已有）。
- 源码基线：`project-sync/proj-R2-FIX1.tar.gz`（SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`）；调查路径 `/tmp/r2work/BluedHush`。
- types 证据来源：`objc_meta.txt` types 行（钩子纪律：写 replacement 前先核 types）；宿主 Blued 7.50.3 脱壳版 ObjC 元数据。
