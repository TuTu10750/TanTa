# 075CITYALBUM1 结果：同城去广球 + 隐私相册

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP12 合并后 HEAD（`2029932c` 之后） |
| 执行时 origin/main | `d6f2236`（build log，父 = `2029932c5ac0c7c82f6ce2b977b196b962255470`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 白块模块 | 074W109EXP12 **一字未动**（机制保留，日志 tag 仍是 074W109EXP12） |

## §1 同城去广（开关 `BHSwitch_no_samecity_ad`，默认开）

### 静态核实（objc_meta 7.50.3 + 二进制实读）
- 同城页控制器 `BDNearbyDynamicPageViewController`，方法编码实读：
  - `collectCityAdsFromExtra:` `v24@0:8@16`
  - `flushPendingCityAds` `v16@0:8`
  - `insertExtraDynamic` `v16@0:8`
  - `tableView:willDisplayCell:forRowAtIndexPath:` `v40@0:8@16@24@32`
- 反汇编解析调用链（自写 stub→selref 解析器）：
  - `collectCityAdsFromExtra:` 读 `extra` 里的 `adx` 数组 → `mj_objectArrayWithKeyValuesArray` → 按 `layer` 排序 → `addObject:` 进 `pendingCityAds` → `setFloorsDownNumberForSingleList:`。
  - `flushPendingCityAds` 把 `pendingCityAds` 拼成 `data` 塞进 `dataManager.datas`（`insertDynamicAtFirstIndex:` 路径）。
  - `insertExtraDynamic` 遍历 `businessUserFeedArr`，读 `is_ads` 后 `insertDynamicAtFirstIndex:index:` 插进列表并 `reloadData`。
  - 广告 cell 类：`_TtC5Blued39BDADXDynamicPageSingleListTableViewCell`（含 `ADX`）。

### 做法（数据层不插 → 高度自然回收，不是藏视图留白）
1. `collectCityAdsFromExtra:` 门控开时直接 return（不收集城市广告）。
2. `flushPendingCityAds` 门控开时直接 return（不往 datas 插）。
3. `insertExtraDynamic` 门控开时直接 return（不插商务/推广 feed）。
4. `tableView:willDisplayCell:forRowAtIndexPath:` 兜底：cell 类名含 `ADX` 就 `hidden=YES`。
5. 门控关：全部原样 `%orig` 透传。
6. 日志（前 10 次）：`cityad tag=075CITYALBUM1 collect dropped / flush skipped / extra dropped / hide cell=…`。

## §2 隐私相册（开关 `BHSwitch_privacy_album`，默认开）

- 类 `BDPersonPrivacyAlbumCollectView`，方法 `updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums:`，编码实读 `v48@0:8@16@24B32i36i40i44`（uid @、photos @、hasMore B、islock i、isAccessOpen i、picNums i）。
- 门控开：强制传 `islock=0`、`isAccessOpen=1`（其余参数原样）；门控关：原样透传。
- 日志：`album tag=075CITYALBUM1 n=… uid=***尾号 islock=原值->0 isAccessOpen=原值->1 picNums=…`（uid 只留后 4 位，前 20 条逐条、之后每 60 条）。
- 对照原版：原版 hook 同名方法（future-features-comparison §N 记录），本轮按自有 runtime hook 结构重写，不照抄。

## §3 面板新增小球

- 「去广」分类球新增单项球 **「同城」**（key `BHSwitch_no_samecity_ad`，单开关，点一下开/关）。
- 「相册」分类球新增单项球 **「隐私」**（key `BHSwitch_privacy_album`，单开关）。
- 两个 key 都进 `BHAllKeys()`，默认 @YES（首次安装即开）。
- 去广球从 6 项变 7 项（面板自动走 n>=7 的 110pt 半径分支）。

## §4 磁盘清理（§3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,098 MB | ≈ 27.6% |
| 清理后 | 5,092 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §5 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 627,786 B | `b0bba8b8a5c241eeefa9b62cf03fdfab17cc383344360c98db28c869121cdb01` |
| BluedHush.dylib | 399,416 B | `4754689cf0aaca3a213e65906c47e505684906e89347170a0af5c006d4f6a8d9` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §6 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `075CITYALBUM1` | 8 | 本轮 tag（启动 tag + 新模块日志） |
| `074W109EXP12` | 10 | 白块模块日志 tag（原样保留） |
| `BHSwitch_no_samecity_ad` / `BHSwitch_privacy_album` | 1 / 1 | 两个新 key |
| `collectCityAdsFromExtra` / `flushPendingCityAds` / `insertExtraDynamic` | 2 / 2 / 2 | 安装 selector + 日志各 1 |
| `updatePrivateAlbumWithUid` / `BDPersonPrivacyAlbumCollectView` | 1 / 1 | 相册 hook 在位 |
| `BHCityAlbum` | 11 | 新模块日志前缀 |

## §7 编译踩坑（如实）

1. 新模块文件一开始只写在本地产物目录，没进工程目录 → scp 报 No such file；复制到 `projects/bluedhush/` 后重新上传解决。
2. 面板 7 项自动进 110pt 半径分支（代码本来就有 `n>=7` 判断），无需改布局。
3. 二进制传输 `scp -O`，三件套 SHA 与沙箱一致。

## §8 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 点悬浮球 → **「去广」分类球** → 里面应有 7 个小球：身边/聊天/我的/访客/开屏/底栏/**同城**
3. 点 **「相册」分类球** → 应有 2 个小球：保存/**隐私**
4. **同城去广 A/B**：进同城页滑两屏看广告/推广卡片 → 默认开应看不到广告卡、列表没有空行；点「同城」球关掉 → 重新进同城页，广告卡回来；再开 → 又没了
5. **隐私相册 A/B**：进别人主页 → 隐私相册 → 默认开应能看（锁图标/访问限制没了）；点「隐私」球关掉 → 再进应恢复原样（上锁）
6. **白块不回退**：回身边页刷两下，筛选仍在 108、无白块（EXP12 机制原样）
7. 导出 `Documents/BHOverlay.log` 回传
8. 闪退/布局崩 → 回滚 REV22

日志重点：
- `[BHCityAlbum] install begin build=075CITYALBUM1 …`
- `install city.collectCityAdsFromExtra … installed=1`、`city.flushPendingCityAds`、`city.insertExtraDynamic`、`city.willDisplayCell`、`album.updatePrivateAlbum … installed=1`
- 同城：`cityad … collect dropped n=…` / `flush skipped` / `extra dropped` / `hide cell=…ADX…`
- 相册：`album … uid=***1234 islock=1->0 isAccessOpen=0->1 picNums=…`
- 启动 tag：`build=075CITYALBUM1`

## §9 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `9528dcf`（分支 `cityalbum1`） |
| Ai-TuTu main 合并 | `874b955c8d07e05a56ad8dc50e4e18556aabb8f5` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §10 已知限制

- 同城广告走的是数据层拦截（不收集/不插入）+ ADX cell 兜底隐藏；若同城页还有别的推广位（如顶部推荐 header 的广告图），本轮未动，需要真机看残留再补。
- 隐私相册只 hook 了任务书点名的 `updatePrivateAlbumWithUid:…`；若还有别的入口校验锁，日志里 `album` 行没出现就说明走的不是这条路。
- 两个开关默认开，关掉即透传；面板里「去广」球从 6 项变 7 项，半径自动切换。
- 白块 EXP12 模块未改，若有回退先查 `install begin` 里 `headerClear=1` 是否还在。
- 本轮第一轮。
