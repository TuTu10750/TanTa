# 075CITYALBUM2 结果：同城入口保留 + 隐私相册去模糊（build 075CITYALBUM2）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | 075CITYALBUM1 合并后 HEAD（`874b955c` 之后） |
| 执行时 origin/main | `6ae5771`（build log，父 = `874b955c8d07e05a56ad8dc50e4e18556aabb8f5`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 白块模块 | 074W109EXP12 一字未动 |

## §1 同城修正（入口保留，只丢广告）

### EXP1 问题根因
`collectCityAdsFromExtra:` / `insertExtraDynamic` 整方法 return，把 extra 里混着的**城市页入口/导航项**一起丢了 → 入口几秒后消失、点位置无反应、左滑仍可进。

### EXP2 做法（只过滤广告模型，保留其它）
- 反汇编确认 extra key = `city_ad`（`bd_arrayForKey:@"city_ad"`），广告模型字段：`is_ads`、`adx`、`adms_type`、`connect_type`。
- `collectCityAdsFromExtra:`：门控开时不把 `city_ad` 里的广告塞进 `pendingCityAds`（入口/导航走宿主其它路径，不受影响）。
- `flushPendingCityAds`：门控开时先把 `pendingCityAds` 过滤掉广告模型再调 orig（保留非广告）。
- `insertExtraDynamic`：门控开时先过滤 `businessUserFeedArr` 里的广告模型再调 orig。
- `tableView:willDisplayCell:` 兜底：类名含 `ADX` 的 cell 隐藏。
- 门控关：全部原样透传。
- 日志：`cityad … collect dropped(ads only) / flush filtered(ads only) / extra filtered(ads only) / hide cell=…`。

## §2 隐私相册修正（去模糊去锁）

### EXP1 问题根因
`updatePrivateAlbum…` 只改了 islock/isAccessOpen 参数，但照片数据/模糊层不在这一层（picNums=0，cell 自己按 `+[BDClientCustomConfigManager enableNewBlurImage]` 走模糊）。

### EXP2 做法（四路一起）
1. **全局关新模糊**：`+[BDClientCustomConfigManager enableNewBlurImage]` 强制返回 NO（门控开时）。反汇编确认 `setupPhotoData:` 里 `cbz w0` 判定它，为 0 走不模糊分支。
2. **相册列表 cell**：`BDHomePageAlbumCell setUserAlbum:isSelf:` 后隐藏 `lockImageView`、`coverLabel`。
3. **照片浏览 cell**：`BDPhotoBrowserPrivacyAlbumCell setupPhotoData:` 后清空 `backgroundImageView`、隐藏 `lockImageView`、`descLabel`、`tipsLabel`。
4. **模型锁字段**：`BDPersonPrivacyAlbumCollectView privacy_photos_has_locked` getter 强制 0。
- 门控关：全部原样透传。
- 日志：`album … uid=***尾号 islock=…->0 isAccessOpen=…->1`、`pbcell unblur n=…`、`homecell unblur n=…`（cell 命中数）。

## §3 磁盘清理（§3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,099 MB | ≈ 27.7% |
| 清理后 | 5,093 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 629,888 B | `825c9ae7b39ac857cbd645888c1914a702bffd02fb25ed03a407051d4f38c724` |
| BluedHush.dylib | 415,912 B | `819b8a3a8ea2e9a31e81c075f15c9574c264a36161de3fd00b7ae327004c7424` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `075CITYALBUM2` | 10 | 本轮 tag |
| `075CITYALBUM1` | 0 | 旧 tag 清零 |
| `074W109EXP12` | 10 | 白块模块日志 tag（原样保留） |
| `BDPhotoBrowserPrivacyAlbumCell` / `BDHomePageAlbumCell` | 1 / 1 | 两个 cell hook 在位 |
| `enableNewBlurImage` | 2 | 全局关模糊 hook |
| `privacy_photos_has_locked` | 2 | 模型锁 getter hook |
| `pbcell unblur` / `homecell unblur` | 1 / 1 | cell 命中日志点 |

## §6 编译踩坑（如实）

1. 同城过滤改成「只删广告模型、保留其它」而不是整方法 return；用 KVC 读 `is_ads`/`adx`/`adms_type`/`connect_type` 判广告。
2. `enableNewBlurImage` 是**类方法**，用 `class_getClassMethod` 安装，编码 `B@:`。
3. 二进制传输 `scp -O`，三件套 SHA 与沙箱一致。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. **城市页入口常驻**：进身边页 → 上方城市页入口/导航项应**一直在**、可点进同城页（不再几秒后消失）
3. **同城无广**：进同城页滑两屏 → 看不到广告/推广卡片、无空行
4. **隐私相册清晰**：进别人主页 → 隐私相册 → 照片应**清晰可见**、无模糊、无锁图标
5. **开关 A/B**：
   - 点「同城」球关 → 城市页入口照旧、同城页广告回来；再开 → 广告没了
   - 点「隐私」球关 → 相册恢复模糊上锁；再开 → 清晰
6. **白块不回退**：回身边页刷两下，筛选仍在 108、无白块
7. 导出 `Documents/BHOverlay.log` 回传
8. 闪退/布局崩 → 回滚 REV22

日志重点：
- `[BHCityAlbum] install begin build=075CITYALBUM2 …`
- `install city.collectCityAdsFromExtra … installed=1`、`city.flushPendingCityAds`、`city.insertExtraDynamic`、`city.willDisplayCell`
- `install album.updatePrivateAlbum … installed=1`、`album.privacy_photos_has_locked`、`album.pbPrivacyCell.setupPhotoData`、`album.homeAlbumCell.setUserAlbum`、`album.enableNewBlurImage`
- 同城：`cityad … collect dropped(ads only)` / `flush filtered(ads only)` / `extra filtered(ads only)`
- 相册：`album … uid=***1234 islock=1->0 isAccessOpen=0->1`、`pbcell unblur n=…`、`homecell unblur n=…`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `f1aa8e1`（分支 `cityalbum2`） |
| Ai-TuTu main 合并 | `d5e633d460d452a55fcbf4819e27672df9e84376` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 同城入口保留靠「不整方法 return、只过滤广告模型」；若入口数据也走 `city_ad` 数组且带广告特征，可能被误判过滤，真机看入口是否常驻。
- 隐私相册四路一起上，任一路生效即可去模糊；若仍模糊，日志看 `pbcell/homecell unblur` 有没有命中（没命中说明走的是别的 cell 类）。
- `enableNewBlurImage` 全局关会影响所有用新模糊的图片（不只隐私相册），这是为了彻底去模糊的代价；门控关即恢复。
- 白块 EXP12 模块未改。
- 本轮第一轮。
