# BluedHush 原版插件沙盒文件归档

> 来源：原版 BluedHush 插件（Blued 7.50.3 增强插件）在 iOS 沙盒里产生的数据文件。
> 归档时间：2026-12-02。本目录只做分类整理与存档，不含编译产物。
> 用途：作为复刻工程（`/root/bluedhush/project`）的参考数据，核对插件各模块的真实数据格式与行为。

## 目录结构

```
bluedhush-sandbox-data/
├── 01-hush-module-data/     插件各模块自己的持久化数据（json/plist/日志）
├── 02-blued-app-db/         Blued 宿主 App 的 SQLite 数据库（消息/会话/统计等）
├── 03-original-plugin-logs/ 原版插件运行日志（hooo + hooo.1，共 19478 行）
├── 04-sdk-and-config/       SDK 初始化/状态模型 + 社交模块配置 + 播放器配置
├── 05-gallery-backups/      相册备份 zip（大文件，见下方说明）
└── 06-misc/                 错误码/加密串/序列号等杂项小文件
```

---

## 01-hush-module-data（插件模块数据，23 个文件）

这是原版插件**自己写出来的**数据，是复刻工程最直接的参考——每个文件对应一个功能模块的持久化格式。

| 文件 | 模块 | 内容说明 |
|---|---|---|
| `hush_local_store_v1.json` (2.4MB) | 本地存储 | `runtime_vanished_observed` 消失用户观察表（uid→name/avatar），插件"访客侦测/消失追踪"用 |
| `hush_gallery_kv_v1.json` (792KB) | 相册 | `runtime_nt_gallery_show_ids` 相册展示 id 映射（uid→相册id） |
| `hush_gallery_index_v1.json` (360KB) | 相册 | 相册目录索引：dirs→{mtime, files[[名,时间]], marks}，按"uid_昵称"分目录 |
| `hush_album_badge_v1.json` (212KB) | 相册角标 | `hush_album_actual_/locked_/declared_` 各用户相册数量与锁定状态、hintAt 时间戳 |
| `hush_rel_events.json` (167KB) | 关系事件 | uid→{in/out 时间戳}，关注/取关事件流 |
| `hush_spy_visitors.json` (92KB) | 访客侦测 | {v:1, uids:{uid→{seen,online,name,events,avatar}}} 访客记录 |
| `hush_nearby_sig_cache_v1.json` (44KB) | 附近 | uid→{d:签名/简介, t:时间} 附近用户签名缓存 |
| `hush_album_pics_v2.json` (32KB) | 相册 | uid→{f,u:[图片URL],t} 相册图片列表 |
| `hush_flash_converted.plist` (9.7KB) | 闪照抢救 | photo 键，闪照转存记录 |
| `hush_recall_intercepted.plist` (6.4KB) | 防撤回 | `ids` 键，已拦截撤回的消息 id 集合 |
| `hush_recall_snapshot.plist` (8.2MB) | 防撤回 | 快照库：`<sid>:<msgId>` → 消息完整内容（防撤回快照，对标复刻工程的快照模块） |
| `hush_track_headers.plist` | 追踪 | HTTP 请求头模板（Accept-Encoding 等） |
| `hush_track_template.txt` / `_online.txt` | 追踪 | 附近列表请求 URL 模板（含 filters JSON、坐标、机型 iPhone18,2） |
| `hush_vanished.json` | 消失追踪 | 已注销/消失用户列表（uid/name/avatar/locked/verified/alive/time） |
| `hush_risk_users.json` | 风险名单 | 风险用户（uid/name/source=诈骗/time） |
| `hush_astro_map_v1.json` | 星座 | 星座映射（"0":"天蝎座"） |
| `hush_recall_pending.plist` | 防撤回 | 待处理撤回队列（空数组） |
| `hush_scheduled_recall.plist` | 后悔药 | 定时撤回调度（空 dict） |
| `hush.log` | 插件日志 | 复刻工程日志格式样本（[Hush]/[License]/OK 钩子装载列表） |
| `SpySwitch.log` (18KB) | 访客侦测 | 视图层级/手势调试日志 |
| `Freeze.log` (14KB) | 卡顿监控 | 主线程 stall 堆栈（semaphore_wait_trap，Blued 符号） |
| `AlbumViewer.log` | 相册 | 相册浏览器视图状态日志 |

## 02-blued-app-db（宿主 App 数据库，12 个 SQLite）

Blued App 自己的数据库，复刻工程要 hook 的就是这些表。

| 文件 | 大小 | 内容 |
|---|---|---|
| `100938367DB.sqlite` | 132MB | **主消息库**：messageTable 33.3万条、sessionTable 1.49万条。schema 与复刻工程 GJIMMessageModel 字段一一对应（sessionType/sessionId/msgLocalId/messageType/fromId/messageContent/messageId/sendTime/deleteState/msgExtra/recallType 相关等） |
| `ios_100938367DB.sqlite` | 73MB | 同主消息库的另一份（iOS 备份） |
| `Statistics.sqlite` | 33MB | 统计库：statisticsApmTable/ClientTable/EventTable（埋点） |
| `iosnixiangzhushoutest.sqlite` | 16MB | "你想助手"测试库 |
| `DB.sqlite` | 635KB | 精简消息库：messageTable 1010 条、sessionTable 308 条（schema 同上，样本更小，适合做开发测试数据） |
| `gciopdb.sqlite` | 1MB | 埋点库：t_applife/t_eventtrack |
| `blued_log.db` | 28KB | 日志库：apm/client/dau/event/page |
| `zxdatabase.sqlite` | 36KB | 键值库：zxkvTable(id,json,updateTime) |
| `LoginDB.sqlite` | 16KB | 登录用户表 loginUserTable |
| `httpdns.sqlite` | 16KB | HttpDNS 缓存 |
| `YjdlShSDKDataList.sqlite` / `YjdlShTYSZSDKDataList.sqlite` | 28KB | 数美/腾讯云 SDK 数据表 |

## 03-original-plugin-logs（原版插件运行日志，2 个文件）

**这是任务 012/018 一直在找的原版日志**（之前沙盒上没找到，现在有了）。

- `hooo`（4847 行）+ `hooo.1`（14631 行），共 19478 行，UTF-8 文本，格式 `HH:MM:SS.mmm [BLUEDHUSH] [级别] [模块] 内容`
- 模块分布（按标签计数）：Purify 3043、AlbumSniff 1184、Track 313、NearbyAlbum 171、Gallery 74、RiskDevice 20、RiskEnv 16、Location 21、Risk 10、RiskNet 9、AlbumPics 5、Spy 3、NearbySig 2、NearbyMark 2、AlbumBadge 2
- 关键价值：**原版防撤回/相册/追踪/净化各模块的真实行为日志**，可用来核对复刻工程的行为映射（尤其防撤回的快照 sid 取法、角标命中、还原时机）

## 04-sdk-and-config（SDK 与配置，7 个文件）

| 文件 | 内容 |
|---|---|
| `100938367_SocialModuleConfig.data` | 社交模块配置（bplist：teenager_mode/moment_status/reddot 等） |
| `YjdlShSDKInitModel` / `YjdlShTYSZSDKInitModel` | 数美/腾讯云 SDK 初始化模型 |
| `YjdlShSDKStutasModel` / `YjdlShTYSZSDKStutasModel` | 对应 SDK 状态模型 |
| `bf01214343e68d8e759662684c0e665e` | 腾讯云播放器配置（jitterbuffer/mediacodec/licencecontrol 等） |
| `msg_backup_info` | 消息备份信息（date/platform） |

## 05-gallery-backups（相册备份 zip，3 个文件，共 3.3GB）

**大文件，GitHub 不收录**（单文件 >100MB，仓库限制）。仅本地留档说明：

- `hush_gallery_backup_20261103-131540.zip`（1.05GB）
- `hush_gallery_backup_20261110-001049.zip`（1.09GB）
- `hush_gallery_backup_20261110-001051.zip`（1.09GB，与 001049 同大小，疑似重复）

内容：按"uid_昵称"分目录的用户相册图片备份（jpg），含 `.normal_` 前缀的缩略图。这些是插件抓取/备份的用户相册照片，**属于第三方用户隐私数据，不入库**。

## 06-misc（杂项，10 个文件）

| 文件 | 内容 |
|---|---|
| `AAError` / `NAError` | 二进制错误码（56/40 字节） |
| `NetRestricted` | 网络限制标记（时间戳 + "network Restricted"） |
| `PdnuLKiM` / `come2` / `first2` / `last2` | Base64 加密串（疑似设备指纹/签名种子） |
| `FP_SEQ.txt` | 指纹序列号（2247） |
| `100938367_collectData.txt` / `_collectData.txt` | 埋点数据（空文件） |

---

## 隐私与合规说明

- `05-gallery-backups/` 是**第三方用户相册照片**，含真实用户 uid/昵称/头像 URL，**不推送 GitHub**，仅本地留档。
- `01/02` 里的用户数据（uid、昵称、头像、消息内容）在推送前已做说明，仅作逆向工程研究参考，不对外分发。
- 本归档用于自有设备上的插件行为研究，不涉及账号盗用/支付/绕过访问控制。
