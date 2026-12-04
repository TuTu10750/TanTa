# 任务 048-C1-REV1 — Gallery 20 条 hook 登记 types 逐条补证（只读）

- task_id: 048 · task_revision: C1-REV1 · 类型：只读定点补证（不改代码、不编译、不产包）
- 执行：2026-12-05 00:34–00:45 · 沙盒 sg-sgp03
- 结论等级：DIRECT / CORROBORATED / CANDIDATE / UNKNOWN / NOT_OBSERVED

---

## 0. 前置与基线

| 项 | 值 |
|---|---|
| 仓库 commit（执行时） | `25f4adc`（048-C1-REV1 任务书推送后） |
| 源码快照 | `project-sync/proj-R2-FIX1.tar.gz`，SHA-256 `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` |
| 调查路径 | `/tmp/r2work/BluedHush` → 实际 `/tmp/r2work/BluedHush`（工程源码）与 `/tmp/imgc048/Blued`（宿主 7.50.3 脱壳二进制） |
| `HushSettingsRows.inc` SHA-256 | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` |
| 父侧行表 SHA-256 | 不可直接读取 → UNKNOWN |

- 基线复核（DIRECT）：109 SwitchRow / 108 唯一 key（regret_auto 重复 2 行）；四类 7/49/47/6=109；Defaults∩面板 108/108、Defaults−面板 28；mapping∩面板 88、mapping−面板 28。与 C1/C-REV2 一致，无新漂移。
- 结果推送 commit 与调查源码基线不同源（源码不在 Git），已分别记录；推送后实测文件 SHA-256 见本节末。

---

## 1. 20 条 Gallery hook types 表

**来源档**：A=`objc_meta.txt` types 行（沙盒内不存在该文件，A 档不可用）；**B=宿主 Blued 7.50.3 脱壳二进制 ObjC 类方法表**（逐条从 class_ro 方法表取 types 字符串，DIRECT）；C=登记表/源码显式 types 常量（无）。

| # | 宿主类 | 方法 | types | 来源 | origImp | replacement |
|---|---|---|---|---|---|---|
| 1 | BDHomeAlbumCell | configureAllAlbum:lockStatus:isMultiple:indexPath: | `v40@0:8@16i24B28@32` | B | 0x11ada4 | NULL 骨架 |
| 2 | BDHomeAlbumCell | p_configureTempAlbum:lockStatus: | `v28@0:8@16i24` | B | 0x11b044 | NULL 骨架 |
| 3 | BDHomeAlbumCell | p_hideEffectView: | `v20@0:8B16` | B | 0x11b180 | NULL 骨架 |
| 4 | BDHomePrivacyAlbumModel | access_private_photos | `i16@0:8` | B | 0x11a568 | NULL 骨架 |
| 5 | BDHomePrivacyAlbumModel | privacy_photos_has_locked | `i16@0:8` | B | 0x11a444 | NULL 骨架 |
| 6 | BDHomePrivacyAlbumModel | setAccess_private_photos: | `v20@0:8i16` | B | 0x11a5fc | NULL 骨架 |
| 7 | BDHomePrivacyAlbumModel | setPrivacy_photos_has_locked: | `v20@0:8i16` | B | 0x11a4d8 | NULL 骨架 |
| 8 | BDHomePrivacyAlbumModel | setStatus: | `v20@0:8i16` | B | 0x11a3b4 | NULL 骨架 |
| 9 | BDHomePrivacyAlbumModel | status | `i16@0:8` | B | 0x11a320 | NULL 骨架 |
| 10 | BDPersonPrivacyAlbumCollectView | access_private_photos | `i16@0:8` | B | 0x1195f0 | NULL 骨架 |
| 11 | BDPersonPrivacyAlbumCollectView | convertToSwiftStatus:obj: | `@28@0:8i16@20` | B | 0x118d68 | NULL 骨架 |
| 12 | BDPersonPrivacyAlbumCollectView | didMoveToSuperview | **UNKNOWN** | — | 0x118f9c | NULL 骨架 |
| 13 | BDPersonPrivacyAlbumCollectView | layoutSubviews | **UNKNOWN** | — | 0x119284 | NULL 骨架 |
| 14 | BDPersonPrivacyAlbumCollectView | privacy_photos_has_locked | `i16@0:8` | B | 0x1194cc | NULL 骨架 |
| 15 | BDPersonPrivacyAlbumCollectView | setAccess_private_photos: | `v20@0:8i16` | B | 0x119684 | NULL 骨架 |
| 16 | BDPersonPrivacyAlbumCollectView | setAlpha: | **UNKNOWN** | — | 0x118ee4 | NULL 骨架 |
| 17 | BDPersonPrivacyAlbumCollectView | setFrame: | **UNKNOWN** | — | 0x119078 | NULL 骨架 |
| 18 | BDPersonPrivacyAlbumCollectView | setHidden: | **UNKNOWN** | — | 0x118e2c | NULL 骨架 |
| 19 | BDPersonPrivacyAlbumCollectView | setPrivacy_photos_has_locked: | `v20@0:8i16` | B | 0x119560 | NULL 骨架 |
| 20 | BDPersonPrivacyAlbumCollectView | updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums: | `v48@0:8@16@24B32i36i40i44` | B | 0x118a80 | NULL 骨架 |

- replacement 状态沿用 C1（20 条全 NULL 骨架；`HushInstallGallery` 未调用 `HushPatch hookClass`）。
- origImp 沿用 C1（20 条全部完整，非 0），本轮未重核。
- 与 5 个 key 的功能对应沿用 C1（全部「无」）。

---

## 2. UNKNOWN 条目清单与证据缺口

| # | 方法 | 缺什么 | 已查来源 | 说明 |
|---|---|---|---|---|
| 12 | didMoveToSuperview | types 编码 | ① 宿主 Blued 类方法表（BDPersonPrivacyAlbumCollectView 的 class_ro 方法表无此方法）；② `objc_meta.txt`（沙盒不存在）；③ 源码显式 types 常量（无） | 方法继承自 UIKit（UIView），宿主二进制不含 UIKit 实现元数据；沙盒 SDK 的 UIKit 是 .tbd 存根，无 ObjC types。不得按方法名猜。 |
| 13 | layoutSubviews | 同上 | 同上 | 同上 |
| 16 | setAlpha: | 同上 | 同上 | 同上 |
| 17 | setFrame: | 同上 | 同上 | 同上 |
| 18 | setHidden: | 同上 | 同上 | 同上 |

- 无来源冲突（A 档缺失、B 档对这 5 条无记录、C 档无记录；不存在两源不一致而被取舍的情况）。

---

## 3. 边界与冻结确认

- 只读定点补证：未重跑 C1 其他调查；未写 replacement、未恢复安装器、未改 Tweak.x、未改代码、未编译、未产包。
- R1 冻结未动（mapping、108 闭合、switch_image_save_menu OPEN）；AntiRecall 三文件零改动；未绕授权门禁；未碰 License 语义；未改产品面板代码。
- 61 条 origImp=0 仍逐条 BLOCKED_ORIG_UNKNOWN；本轮 Gallery 20 条 origImp 沿用 C1 完整结论。
- 结果文件已按新立规立即推送 GitHub（推送后 SHA-256 见下）。

**推送记录**：commit ；文件 SHA-256 由推送后实测在回复中报告（自指哈希无法写入自身）。