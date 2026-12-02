# Preferences · iOS 偏好设置（NSUserDefaults）归档

> 来源：iOS 设备上各 App / SDK 的 `Library/Preferences/*.plist`（NSUserDefaults 二进制 plist）。
> 归档时间：2026-12-02。本目录只做分类存档，不含编译产物。
> 用途：作为 BluedHush 复刻工程的参考——核对宿主 App（Blued）与各 SDK 的真实偏好键值、插件自身持久化格式。

## 目录结构

```
Preferences/
├── 01-blued-host/          Blued 宿主 App（com.danlan.xiaolan）的 NSUserDefaults
├── 02-bluedhush-plugin/    BluedHush 插件自己写的 hush_* 数据
├── 03-blued-related/       Blued 相关（moirai 元数据 / 另一增强插件 heis / 相册缓存）
├── 04-kuaishou-kdt/        快手 SDK / KDT 直播容器
├── 05-tencent-liteav-bugly/ 腾讯 LiteAV / Bugly / 播放器 / 支付
├── 06-amap-location/       高德定位 / DNS
├── 07-cmcc-sdk/            中国移动 SDK
└── 08-other/               其他
```

---

## 01-blued-host（Blued 宿主 App，7 个文件）

| 文件 | 大小 | 内容 |
|---|---|---|
| `com.danlan.xiaolan.plist` | 453KB | **Blued 主 NSUserDefaults，4224 个键**。含 matchMsgSend_*、BD_PERSONAL_FOLLOW_GUIDE_VISIT_*、kCSJProductionTimeKey、runtime_custom_lng 等宿主业务键 |
| `com.danlan.xiaolan.plist.pak` | 489KB | 同上另一份（324 键），含 hush.* 插件键（hush.license.code、hush_album_*、switch_ip_location、fingerprint_key、HeIs* 增强开关）——**插件与宿主偏好混存** |
| `com.danlan.xiaolan-v4_online_cache.plist` | 87B | v4 在线缓存 |
| `com.danlan.xiaolan-com.liteav.storage.global.plist` | 364B | LiteAV 存储全局（App Group） |
| `com.danlan.xiaolan-LicenseChecker.plist` | 11.7KB | **腾讯云 License 检查**（TRTC/VOD v_cube.license URL + Last-Modified） |
| `group.NotificationPush.plist` | 822B | 推送 App Group：BDIDFA/BDCurrentUid/BDCurrentToken/BDCurrentUserAgent/BDCurrentHostName 等**关键身份字段** |
| `group.bluedlite.notification.plist` | 690B | Blued Lite 通知 App Group |

## 02-bluedhush-plugin（插件自身数据，6 个文件）

复刻工程最直接参考——原版插件写的偏好键。

| 文件 | 大小 | 内容 |
|---|---|---|
| `hush_recall_snapshot.plist` | 8.2MB | **防撤回快照库**：`<sid>:<msgId>` → 消息完整内容（对标复刻工程快照模块） |
| `hush_recall_intercepted.plist` | 6.4KB | 已拦截撤回消息 id 集合（`ids` 键） |
| `hush_recall_pending.plist` | 182B | 待处理撤回队列（空数组） |
| `hush_scheduled_recall.plist` | 181B | 后悔药定时撤回调度（空 dict） |
| `hush_flash_converted.plist` | 9.7KB | 闪照转存记录（`photo` 键） |
| `hush_track_headers.plist` | 1.7KB | 追踪 HTTP 请求头模板 |

## 03-blued-related（Blued 相关，3 个文件）

| 文件 | 内容 |
|---|---|
| `com.blued.moirai.metadata.plist` | Blued Moirai 元数据（`metadata.response.data`，二进制 blob） |
| `com.heis.bluedenhancer.plist` | **另一增强插件 HeIs（bluedenhancer）**的偏好：`HeIsSpoofBundleVideoEnabled` |
| `AlbumCache.plist` | 相册缓存（196KB） |

## 04-kuaishou-kdt（快手 / KDT，8 个文件）

| 文件 | 内容 |
|---|---|
| `com.kuaishou.platform.startup.config.plist` | 快手平台启动配置 |
| `ksad_user_defaults.plist` | 快手广告 SDK 偏好（61KB，键为 base64 编码） |
| `KSAdDefaults.plist` | 快手广告默认值 |
| `kLiveUserDefaults.plist` | 快手直播偏好 |
| `com.kdt.livecontainer.X983H6M6MH*.plist`（4 个） | KDT 直播容器（LiteAV 存储 / v4 在线缓存 / LiveProcess 子进程） |

## 05-tencent-liteav-bugly（腾讯系，6 个文件）

| 文件 | 内容 |
|---|---|
| `com.tencent.tds.bugly.plist` | Bugly 崩溃上报配置 |
| `apm.heimdallr.userdefaults.plist` | 腾讯 APM（Heimdallr）监控偏好 |
| `pag_data.plist` | PAG 动画数据 |
| `PayConfigUserDefaults.plist` | 支付配置 |
| `tx.tableName.DeviceInfo.plist` | 腾讯设备信息表 |
| `live_china.plist` | 直播区域配置 |

## 06-amap-location（高德 / DNS，4 个文件）

| 文件 | 内容 |
|---|---|
| `com.autonavi.locationUserDefault.plist` | 高德定位偏好（1.3KB） |
| `lbs.amap.foundation.log.plist` | 高德 LBS 日志开关 |
| `amap_foundation_network_userdefault.plist` | 高德网络偏好 |
| `dnsHost.plist` | DNS 主机配置 |

## 07-cmcc-sdk（中国移动，2 个文件）

| 文件 | 内容 |
|---|---|
| `com.cmcc.sdk.userdefaults.privacy.plist` | 移动 SDK 隐私授权（2.6KB） |
| `com.cmcc.unique.id.plist` | 移动 SDK 唯一设备 id |

## 08-other（1 个文件）

| 文件 | 内容 |
|---|---|
| `TipsGuideHandlerUserDefaultsName.plist` | 引导提示处理偏好 |

---

## 隐私说明

- `group.NotificationPush.plist` 含 `BDCurrentToken`/`BDCurrentUid`/`BDIDFA` 等**身份字段**，`com.cmcc.unique.id.plist` 含设备唯一 id，`com.danlan.xiaolan.plist` 含大量用户行为键——均属敏感数据，仅作逆向研究参考，不对外分发。
- 本归档用于自有设备上的插件/App 偏好研究，不涉及账号盗用/支付/绕过访问控制。
