# E7_FILLED —— 播放地址来源与可用性（2026-11-30）

## 一、结论（四句）

1. `pull` **由 `Live.enterRoomNew` 下发**（不是 checkLive，也不是列表接口）。
2. 格式为 **RTMP**：`rtmp://pull.rovwtn.cn/live/<stream>?auth_key=<expire>-0-0-<md5>`。
3. **RTMP 实测可播**：`ffprobe` 拿到 `h264 720x1280` + `aac`。
4. **HLS / HTTP-FLV 不可用**：同一把 key 请求 `.m3u8` / `.flv` 一律 **403**（key 按路径签名，路径变了签名就废）；且 key 有效期仅 **60 秒**。

## 二、证据

### 2.1 明文探针（本日新增手段）

在 `FuelRequest$execute$4`（HttpCallback 主通道）的解密结果处、`$6`（StringHttpCallback）的原始响应处各插一行
`android.util.Log.e("TANTA-RESP" / "TANTA-STR", value)`，得到**解密后的完整 JSON**。

- 读法：`su -c 'logcat -d -s TANTA-REQ TANTA-RESP'`
- 请求侧同时可见：`GET http://127.0.0.1:<port>/appapi/?service=...&signplus=...` 与 `timestamp` 头

### 2.2 enterRoomNew 响应片段

```
"code": 0,
"pull": "rtmp://pull.rovwtn.cn/live/242957_1795962877?auth_key=1796017947-0-0-3e5a2c5a01b075e1adfec183f2979ee0",
"linkmic_pull": "",
"isvideo": 0,
"live_platform": 4
```

### 2.3 CDN 实测

| 请求 | 结果 |
|---|---|
| `rtmp://pull.rovwtn.cn/live/<stream>?auth_key=…`（ffprobe） | **成功**，h264 720x1280 + aac |
| `https://pull.rovwtn.cn/live/<stream>.m3u8?auth_key=…`（剩余 56s） | **403**（Tengine） |
| `http://pull.rovwtn.cn/live/<stream>.flv?auth_key=…` | **403** |

→ 403 与过期无关（剩余 56 秒），是 **auth_key 路径绑定**：签名覆盖的 URI 是 `/live/<stream>`，换成 `.m3u8` / `.flv` 即不匹配。

## 三、对 Rex 的含义

- **不能**直接用 HLS/FLV URL；
- 可行架构：**VM 侧做转流端**
  1. App 进房 → 日志里出现新的 `pull`（60 秒有效）；
  2. 本地 `ffmpeg -i "rtmp://…?auth_key=…" -c copy -f hls out.m3u8` 转 HLS；
  3. 到期前 10 秒重新进房换 key，重启 ffmpeg（`-c copy` 无缝）；
  4. Rex/播放器只连局域网 HLS。
- 关键约束：**新 pull 只能由 App 产生**（netshield 只服务本进程），所以"自动换房/换 key"必须落在 VM 内（`input tap` + 解析 logcat）。

## 四、环境坑（今天踩过的，写下来别再踩）

| 现象 | 真因 | 解法 |
|---|---|---|
| `pm` / `settings` / `am` 全部 `Failed transaction (2147483646)` | Magisk 域 `u:r:magisk:s0` 被系统服务拒收；**与系统健康无关**（新 VM 一样报） | 用 root 直接读写文件；装包走 Andarium 界面 |
| 改系统时钟后整机 services 半瘫 | `system_server` 定时器错乱 | 只校一次；超 1 分钟才校 |
| 就地替换 `/data/app/*/base.apk` 的 dex | 重启扫描发现签名不一致，**包被删除** | 不要就地改；走安装器 |
| Termux 读 `/sdcard/Download` | Android 13+ 分区限制 | 用 root 读，或 `su -c cp` 到 Termux 家目录 |
| 镜像 `grimler.se` 返回 `Clearsigned file isn't valid` | 中间链路篡改 | 源钉回 `mirrors.sdu.edu.cn` |

## 五、账号状态

新 VM 新 deviceId → 新游客号：`uid=2014468`、`token=4d7659…`（旧 `2001231 / ca6165…` 作废）。
`deviceId` 随设备属性变，签名脚本里的 `uid/token` 每次换机都要重读。

## 六、下一步

1. **VM 内转流端**：watch logcat → ffmpeg → HLS，先在局域网跑通；
2. **自动续期**：到期前重进房（`input tap` 或 `am start`），保证不断流；
3. **剥离 App 依赖**（可选）：若能让签名请求直连服务器，就不必靠 App；但 netshield 的 pid 限制 + ECH 握手是两道墙，暂不投入。

## 七、边界

只观测自有账号、自有设备；不含凭证分发、不含他人账号、不做持久化植入。
---

## 八、转流链路（2026-11-30 16:5x 打通）

### 8.1 关键行为：auth_key 只在建连时校验

- 用一条 pull 起 ffmpeg 后，**连续播放 1 分多钟未中断**（key 早已过期）；
- 说明 RTMP 服务端**只在握手时验证 auth_key**，连上就不再管；
- 于是**不需要每 60 秒续期**，只需在**重连时**（ffmpeg 重启、换房、断网）拿新 pull。

### 8.2 架构（已落地）

```
App 进房 → TANTA-RESP 出现新 pull
        → Termux 脚本 watch.sh 每 4 秒扫 logcat
        → POST https://<tunnel>/pull
        → 沙盒 ffmpeg -c copy -f hls → /var/www/hls/live.m3u8
        → 公网 https://<tunnel>/live.m3u8
```

- 沙盒组件：`/root/relay.py`（静态 HLS + `POST /pull`）、`/root/hls.sh`（ffmpeg 转流）
- 公网出口：Cloudflare Quick Tunnel（`cloudflared`，无需账号）
- 实测：`live.m3u8` 200、切片 3 秒、约 1.2MB/片、公网拉取 200

### 8.3 跨 IP 结论

沙盒（新加坡出口）用手机侧 auth_key 成功拉流（h264 720×1280 + aac）
→ **auth_key 不绑定来源 IP**，转流可以放到任意服务器。

### 8.4 未做/待做

- 隧道地址随沙盒重启变化，需固定域名或每次重新分发；
- 换房需人工点（或后续用 `sendevent` 自动化）；
- Rex 侧接入：直接把 `live.m3u8` 交给播放器即可。
