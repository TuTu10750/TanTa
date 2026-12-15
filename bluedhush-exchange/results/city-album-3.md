# 075CITYALBUM3 结果：隐私相册按原版方向重做（build 075CITYALBUM3）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP2 合并后 HEAD（`d5e633d4` 之后） |
| 执行时 origin/main | `40aeb60`（build log，父 = `d5e633d460d452a55fcbf4819e27672df9e84376`）✓ 一致，未停机 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 白块模块 | 074W109EXP12 一字未动 |

## §1 隐私相册：按原版方向（这是本轮核心改动）

EXP1/EXP2 方向反了（islock→0、isAccessOpen→1），本轮全部改成原版方向：

| 项 | EXP2（作废） | EXP3（本轮） |
|---|---|---|
| `updatePrivateAlbum…` islock | 强制 0 | **强制 1** |
| `updatePrivateAlbum…` isAccessOpen | 强制 1 | **强制 0** |
| `privacy_photos_has_locked` getter | 恒 0 | **恒 1** |
| `privacy_photos_has_locked` setter | 未接 | **强制写 1**（新增） |
| `access_private_photos` getter | 未接 | **恒 1**（新增） |
| `access_private_photos` setter | 未接 | **强制写 1**（新增） |
| 作用层 | 只有 CollectView | **CollectView + BDHomePrivacyAlbumModel 两层** |

安装行（dylib 内逐个核对）：
- `album.updatePrivateAlbum`（`v@:@@Biii`）
- `album.privacy_photos_has_locked`（`i16@0:8`）
- `album.setPrivacy_photos_has_locked`（`v@:i`）
- `album.access_private_photos`（`i16@0:8`）
- `album.setAccess_private_photos`（`v@:i`）
- `album.model.*` 同上四条（BDHomePrivacyAlbumModel）

EXP2 的去模糊四路保留（cell 去模糊、`enableNewBlurImage` 全局关等），与本次方向改动叠加。

日志（门控开）：
- `album … uid=***尾号 islock=原值->1 isAccessOpen=原值->0 picNums=…`
- `album … setLock v=原值->1 n=…`（前 10 次）
- `album … setAccess v=原值->1 n=…`（前 10 次）
- `pbcell unblur n=…` / `homecell unblur n=…`

## §2 同城：先查原版再定

按任务书 §2「先查原版同城 hook 行为再改」查了仓库里的原版对照材料：

| 来源 | 结论 |
|---|---|
| `docs/same-city-swipe-investigation.md` §1（老师原版 Hush 5.19.4） | `HushNearby.m` 全文 grep `sameCity/同城/switchToSubpage/disableScroll` **0 命中**；`hooks_final.json` 619 条里同城相关 **0 命中**；原版 dylib 字符串 `p_removeSameCityFromLocalIndexTab` **0 引用** |
| 同上 §2（BluedEnhancer 2.20.3） | 只做「禁左滑进同城」三条 hook（`gestureRecognizerShouldBegin:` / `setContentOffset:` ×2），**不碰同城页内广告数据层** |
| 同上 §2.5 | Enhancer 对 `switchToSubpage:` 是「先无条件调 orig」，不拦切页 |

即：**原版没有同城去广的先例**，所以同城去广只能沿用我们自己的实现，不能"抄原版"。本轮保持 EXP2 的「只过滤广告模型、保留其它」：
- 反汇编实据：extra key = `city_ad`（`bd_arrayForKey:@"city_ad"`），广告模型字段 `is_ads` / `adx` / `adms_type` / `connect_type`。
- `collectCityAdsFromExtra:` 不把广告塞进 `pendingCityAds`；`flushPendingCityAds` 先过滤再调 orig；`insertExtraDynamic` 先过滤 `businessUserFeedArr` 再调 orig；`willDisplayCell` 兜底隐藏 `ADX` cell。
- 入口/导航项不在这些数组里处理，因此不会被连带丢掉。

## §3 磁盘清理

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,100 MB | ≈ 27.7% |
| 清理后 | 5,093 MB | ≈ 27.6% |
| 腾出 | 7 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、历次编译日志。源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 630,354 B | `71ab413f668d55505a9117fc0f96d372a4610ce1c18c79b288cb39745ef2b63e` |
| BluedHush.dylib | 415,960 B | `9f2527a031e2368f368d34a315c6176063efc517376cba449c965b48353d6a97` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `075CITYALBUM3` | 12 | 本轮 tag |
| `075CITYALBUM2` | 0 | 旧 tag 清零 |
| `074W109EXP12` | 10 | 白块日志 tag（原样保留） |
| `setPrivacy_photos_has_locked` | 3 | 视图 + 模型两层安装行 |
| `setAccess_private_photos` | 3 | 同上 |
| `BDHomePrivacyAlbumModel` | 1 | 模型层类名在位 |
| `islock=%d->1` | 1 | 方向已改成 1 |

## §6 必须如实说明的限制（重要）

任务书 §0 说"单功能 dylib 反汇编：getter 恒返 1、setter 强制写 1、updatePrivateAlbum islock 强制 1"，我这边**没能独立复核成功**：

- 仓库里可用的原版产物只有 `project-sync/baseline-53/BluedHush-53.dylib`（473,648 B）。
- 它的 objc 方法注册表里，11 条隐私类 replacement 的 imp 地址（`0x118a80`、`0x1194cc`、`0x119560`、`0x1195f0`、`0x119684`、`0x11a444`、`0x11a4d8`、`0x11a568`、`0x11a5fc`、`0x11b920`、`0x11a294`）**全部超出文件大小**（文件 `__TEXT` 只到 `0x2320c`），说明这些函数体不在这份 dylib 里——注册表来自更大的完整构建。
- 我在该 dylib 全 `__text` 段扫 `mov w0,#1; ret` 常量返回模式，**0 命中**；反汇编 `0x18a80`（imp 的低位偏移）落在 `HushSnapCaptureArray` 函数中间，不是隐私函数。
- 其余原版记录（`task-048-050.md`）里这三条方法的"行为"列明确写着 **UNKNOWN（未接线）**，`task-048-c1.md` 写的是 **NULL 骨架**。

所以本轮三条行为是**依据任务书 §0 转述**实现的，**不是本轮二进制证实**。真机日志的 `islock=原值->1` 那行会直接显示宿主原始值——如果宿主本来就是 1，方向这条结论本身就需要再核。

如果手上有能反汇编出这些 replacement 的那份 dylib（不是 baseline-53 这份），发过来我补一轮真反汇编再定稿。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`
2. 点悬浮球 → 「相册」球 → 应有「保存」「隐私」两个小球
3. 进别人主页 → 隐私相册 → **看能不能看**（本轮按原版方向 islock=1 + access 簇=1）
4. 点「隐私」球关掉 → 再进应恢复原样；再开 → 再看
5. 城市页入口：身边页上方入口应常驻可点
6. 同城页：滑两屏，广告/推广卡片应没有
7. 白块不回退：回身边页刷两下，筛选仍在 108
8. 导出 `Documents/BHOverlay.log`

日志重点（判断方向对不对的关键）：
- `install begin build=075CITYALBUM3`
- `install album.updatePrivateAlbum … installed=1`、`album.privacy_photos_has_locked`、`album.setPrivacy_photos_has_locked`、`album.access_private_photos`、`album.setAccess_private_photos`、四条 `album.model.*`
- `album … uid=***1234 islock=?->1 isAccessOpen=?->0 picNums=?` ← **看原值**
- `album … setLock v=?->1`、`album … setAccess v=?->1`
- `pbcell unblur n=…` / `homecell unblur n=…`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `0443089`（分支 `cityalbum3`） |
| Ai-TuTu main 合并 | `5c837bfa106d27ce6d655257ad4cbfb5a9ac0b52` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 隐私相册三条行为来自任务书转述，未在本轮二进制复核（见 §6）。
- `access_private_photos` 的"原版簇处理"我按 getter/setter 都恒 1 实现；原版是否还有别的成员在簇里，未经证据。
- 同城去广无原版先例（见 §2），仍是自有实现。
- 门控关时全部原样透传。
- 本轮第一轮。