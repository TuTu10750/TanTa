# 任务 048-C1 — Gallery 只读调查（050 前置）

- task_id: 048 · task_revision: 048-C1 · 类型：只读调查（不改代码、不编译、不产包）
- 执行：2026-12-05 00:16–00:40 · 沙盒 sg-sgp03
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与推送确认

### 0.1 滞留结果文件已推送（新立规：执行完立即推 GitHub）

| 文件 | 大小 | SHA-256（推送后实测） |
|---|---|---|
| results/task-048-c-rev1.md | 15,182 B | `ba22b2a18960218c6a016f7ab8244015d733cf80a9ff061287e2c86372896978` |
| results/task-048-c-rev2.md | 21,314 B | `d87929d50888a66d3c6572c21afac61f216e4ab83232f5c0c361815ce64892b6` |

- 推送 commit：`d266aa7`（`task-048 push stranded C-REV1/C-REV2 results`）。
- rev2 完整性核对：109 行分类表逐行计数 = **109**（DIRECT）；`switch_watermark` 在表内只出现 **1 次**（`| 74 | 65 | switch_watermark`，DIRECT）。

### 0.2 审计基线

| 项 | 值 |
|---|---|
| 结果推送 commit | `d266aa7` |
| C1 源码基线 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988`（源码不在 Git，故与推送 commit 不同源；已注明） |
| `HushSettingsRows.inc` SHA-256 | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` |
| 调查路径 | `/tmp/r2work/BluedHush` |
| 父侧行表 SHA-256 | 当前父侧不可直接读取 → UNKNOWN |

### 0.3 基线复核（DIRECT）

- 109 SwitchRow / 108 唯一 key（`switch_regret_auto` 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28。均与 C-REV1/C-REV2 一致。
- 漂移：无新增；C-REV2 已记录的 watermark 表述修正沿用。

---

## 1. Gallery 5 开关逐项证据链

### 1.1 五字段表

| 行 | key | 行标题 | key→模块归属 | hook 登记对应 | replacement | 消费者读取 | 证据等级 |
|---|---|---|---|---|---|---|---|
| 119 | switch_chat_album | 普通照片入库 | CANDIDATE→冲突（原版槽 xref 落在 HushRecallTapTarget 区，非 HushGal 区） | 无对应登记 | NULL 骨架 | 工程 0 处读取；原版槽 xref 2 处 | UNKNOWN（冲突） |
| 120 | switch_chat_gallery | 展览馆入口 | CANDIDATE（组名 + 原版槽 xref 落在 HushGalController 区） | 无对应登记 | NULL 骨架 | 工程 0 处读取；原版槽 xref 1 处 | CANDIDATE |
| 121 | switch_chat_gallery_ball | 聊天页照片墙球 | CANDIDATE（组名 + 原版槽 xref 落在 HushGalController 区） | 无对应登记 | NULL 骨架 | 工程 0 处读取；原版槽 xref 1 处 | CANDIDATE |
| 126 | switch_legacy_auto_import | 自动导入 Eric 大佬插件的闪照 | CANDIDATE（原版槽 xref 落在 HushGalSection 区） | 无对应登记 | NULL 骨架 | 工程 0 处读取；原版槽 xref 2 处 | CANDIDATE |
| 129 | switch_auto_pick_photo | 发布时核对已选张数 | UNKNOWN（原版仅 CFString 默认表 1 处，无槽 xref） | 无对应登记 | NULL 骨架 | 工程 0 处读取；原版槽 xref 0 处 | UNKNOWN |

- **归属规则**：仅凭面板组名「照片与相册」对应 → CANDIDATE（048-C §1.3 规则 3），不得升 CORROBORATED；`switch_chat_album` 原版槽 xref 落在 `HushRecallTapTarget` 区（2 处），与 Gallery 候选冲突 → 记 UNKNOWN，不强行归 Gallery。
- **原版槽 xref（048-IMG-D 方法）**：`_HushKeyChatGallery` 槽 0x2391e8 → 1 处（HushGalController 区）；`ChatGalleryBall` 0x2391f0 → 1 处（同区）；`LegacyAutoImport` 0x2391f8 → 2 处（HushGalSection 区）；`ChatAlbum` 0x239250 → 2 处（HushRecallTapTarget.onTap: 区）；`AutoPickPhoto` 0x239240 → 0 处槽 xref（仅 CFString 默认表 1 处）。DIRECT（静态 xref，函数归属按最近方法区，非符号级证明）。
- **特别核查**：展览馆入口 / 照片墙球的 R1 真机录屏证据**不在沙盒** → 对应 UI 行为核对 UNKNOWN；`switch_legacy_auto_import` 的原版功能证据仅有 HushGalSection 区 xref（旁证），无运行时时序证据 → 功能证据 UNKNOWN。

### 1.2 HushGallery 20 条 hook 登记（逐条）

| # | 宿主类 | 方法 | origImp | 与 5 key 的功能对应 |
|---|---|---|---|---|
| 1 | BDHomeAlbumCell | configureAllAlbum:lockStatus:isMultiple:indexPath: | 0x11ada4 | 无（首页/个人隐私相册宿主） |
| 2 | BDHomeAlbumCell | p_configureTempAlbum:lockStatus: | 0x11b044 | 无（首页/个人隐私相册宿主） |
| 3 | BDHomeAlbumCell | p_hideEffectView: | 0x11b180 | 无（首页/个人隐私相册宿主） |
| 4 | BDHomePrivacyAlbumModel | access_private_photos | 0x11a568 | 无（首页/个人隐私相册宿主） |
| 5 | BDHomePrivacyAlbumModel | privacy_photos_has_locked | 0x11a444 | 无（首页/个人隐私相册宿主） |
| 6 | BDHomePrivacyAlbumModel | setAccess_private_photos: | 0x11a5fc | 无（首页/个人隐私相册宿主） |
| 7 | BDHomePrivacyAlbumModel | setPrivacy_photos_has_locked: | 0x11a4d8 | 无（首页/个人隐私相册宿主） |
| 8 | BDHomePrivacyAlbumModel | setStatus: | 0x11a3b4 | 无（首页/个人隐私相册宿主） |
| 9 | BDHomePrivacyAlbumModel | status | 0x11a320 | 无（首页/个人隐私相册宿主） |
| 10 | BDPersonPrivacyAlbumCollectView | access_private_photos | 0x1195f0 | 无（首页/个人隐私相册宿主） |
| 11 | BDPersonPrivacyAlbumCollectView | convertToSwiftStatus:obj: | 0x118d68 | 无（首页/个人隐私相册宿主） |
| 12 | BDPersonPrivacyAlbumCollectView | didMoveToSuperview | 0x118f9c | 无（首页/个人隐私相册宿主） |
| 13 | BDPersonPrivacyAlbumCollectView | layoutSubviews | 0x119284 | 无（首页/个人隐私相册宿主） |
| 14 | BDPersonPrivacyAlbumCollectView | privacy_photos_has_locked | 0x1194cc | 无（首页/个人隐私相册宿主） |
| 15 | BDPersonPrivacyAlbumCollectView | setAccess_private_photos: | 0x119684 | 无（首页/个人隐私相册宿主） |
| 16 | BDPersonPrivacyAlbumCollectView | setAlpha: | 0x118ee4 | 无（首页/个人隐私相册宿主） |
| 17 | BDPersonPrivacyAlbumCollectView | setFrame: | 0x119078 | 无（首页/个人隐私相册宿主） |
| 18 | BDPersonPrivacyAlbumCollectView | setHidden: | 0x118e2c | 无（首页/个人隐私相册宿主） |
| 19 | BDPersonPrivacyAlbumCollectView | setPrivacy_photos_has_locked: | 0x119560 | 无（首页/个人隐私相册宿主） |
| 20 | BDPersonPrivacyAlbumCollectView | updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums: | 0x118a80 | 无（首页/个人隐私相册宿主） |

- origImp 完整性：20 条全部非 0（`, 0 },` 计数 0）→ 无 BLOCKED_ORIG_UNKNOWN（DIRECT）。
- replacement 状态：20 条**全部 NULL 骨架**。`HushInstallGallery` 循环只做 `(void)cls; (void)sel; pending++`，**没有任何 `HushPatch hookClass` 调用**（DIRECT：HushGallery.m 安装函数）。

---

## 2. 安装器恢复条件只读验证

1. **禁用原因追溯**：`Tweak.x:40` 注释「临时禁用，二分定位」；源码不在 Git（仅 tarball），git-历史不可查；`project-38`、`project-48`、`proj-48AB` 三个快照中 Gallery 均已在第 40 行被注释 → **禁用起点早于 38 快照，原因 UNKNOWN**（未推测）。
2. **安装内容核对**：`HushInstallGallery`（Modules/HushGallery.m）只有登记计数循环，**未调用 `HushPatch hookClass`**，也不调用模块初始化；即使恢复安装器，20 条 hook 也不会被实际安装 → 恢复前须先补安装实现（属 050 实施，不在本轮）。
3. **entry 日志就绪**：20 条均无 replacement（NULL），因此**没有任何 entry 日志**；恢复前必须先写 replacement 并首行补入口日志（铁规则 2）。未就绪项：20/20。
4. **恢复前置条件清单**：①一次只启用一个模块安装器；②该模块内 replacement + entry 日志先补齐；③恢复后首要验收=entry 日志出现（测日志，不测功能）；④记录入口日志、初始化与回归，确认无回归再启用下一个；⑤一次全开不准；⑥失败只停该模块；⑦顺序与 048-C P2 一致（Gallery 首位）。
5. **本轮不恢复**：未启用安装器、未改 Tweak.x、未编译（DIRECT：只读）。

---

## 3. watermark 归属调查（不预设 Gallery/050）

### 3.1 两组证据分列

- **原版行为（048-IMG-C/D，已裁决）**：`album_ban_save` / `feed_pic_ban_save` getter 读 `switch_watermark`（槽 0x2390c8，12 处代码引用）→ true 返回 0（放行），false 尾调 orig；宿主类是 BDPhotoBrowserBasicCell（照片浏览器），不是 Gallery 模块类。
- **重建现状**：全工程 0 处读取；AntiRecall 内两个透传桩不读 key；Gallery 20 条 hook 登记均为首页/隐私相册宿主，**不含 BDPhotoBrowserBasicCell** → 重建工程既未接线，也没有 Gallery 的 hook 登记指向该闸门。
- 区分：原版有消费者 ≠ 重建已接线；重建无消费者 ≠ 原版无此功能。

### 3.2 is_open_pic_ban_save 关系

- `BDGlobalConfig is_open_pic_ban_save` 在 `HushPurify.m:49` 登记（origImp 0x11bd50），replacement NULL；与 watermark 闸门是否同一入口**无直接证据** → UNKNOWN，不合并。

### 3.3 结论

**UNKNOWN**。理由：①重建工程无读取；②Gallery hook 表无对应宿主类；③原版消费者落在照片浏览器，不在 Gallery；④面板组为「隐私与特权」，不指向 Gallery。无单项弱证据指向 Gallery，故不列 CANDIDATE。
证据缺口：原版 watermark 闸门所属模块（Gallery / Purify / AntiRecall）无决定性归属证据；补证方法=原版运行时观察保存动作日志 + key 读点 xref 到模块初始化/安装表；或真机保存测试对照。不得凭名称/组名/默认值推断。

---

## 4. 边界与冻结确认

- 只读：未接线、未改代码、未编译、未产包、未改 Tweak.x、未恢复安装器。
- 未改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN）；R1 结论未推翻。
- AntiRecall 三文件零改动；未绕授权门禁；未碰 License 语义；未改产品面板代码。
- 61 条 origImp=0 仍逐条 BLOCKED_ORIG_UNKNOWN；本轮 Gallery 20 条 origImp 全部完整（0 缺失）。
- 结果文件按新立规已推送 GitHub。
