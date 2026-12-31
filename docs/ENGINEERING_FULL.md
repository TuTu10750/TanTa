# 探他 · 东京预热池完整工程文档

**版本**：2026-12-29 汇总  
**仓库**：`TuTu10750/TanTa`（commit `be978aa`）  
**一句话**：探他 App 在付费时段（20:00–01:00）不给新播放钥匙；所以在免费时段由手机 App 提前拿钥匙、在东京服务器建立 RTMP 连接并转成 HLS，Rex 只看服务器 HLS，付费时段点已预热的房间即可。

---

## 一、先给重点（一眼看懂）

| 问题 | 答案 |
|---|---|
| 为什么要预热池 | 付费时段 `Live.enterRoomNew` 返回 `40018`，拿不到 `pull`；但**已建立的 RTMP 连接不会被掐** |
| 提前存播放地址行不行 | **不行**。`auth_key` 只有 60 秒，2 分钟后新连接实测失败（11:42–11:45 控制测试） |
| 提前存 stream 行不行 | **不行**。stream 只是房间号，没 key 连不上 |
| 列表接口能不能给 pull | **不能**。`Home.getFollow / getClassLiveNew / getFilterLive / getClassLive` 全实测无 pull |
| 伪装时间绕时段锁行不行 | **不行**。header `timestamp` 伪造成 22:00，`checkLive` 仍返回 `code=0` |
| 免费时段要不要预热 | **不用**。点哪个房间，现场取 key、起一路 ffmpeg |
| 付费时段看什么 | 只看 19:40–20:00 已经预热好、且 HLS 还在出片的房间 |
| 服务器要一直挂 App 吗 | 看已预热房间**不用**；补新房间 / 免费点播 / 预热阶段**必须** App + Termux 活着 |
| 要不要 ADB / 端口转发 | **不要**。用户已关端口转发（会干扰节点网络）；Termux 在本机直接调 App 接口 |
| 导入 Rex 几次 | **一次**，之后自动读配置 |

---

## 二、底层原理（实测结论）

### 2.1 三层门

| 层 | 接口 | 什么时候生效 | 表现 |
|---|---|---|---|
| 时段锁 | `Live.checkLive` / `Live.enterRoomNew` | 20:00–01:00 准入时 | `40018`，无 pull |
| 房间票务 | `type=2` | 播放器前 30 秒 | 客户端暂停，服务端不掐已建连接 |
| 时长计费 | `Live.timeCharge` 每 60 秒 | 播放中 | `1008` 才暂停 |

**核心**：门只查「进门那一下」，不查「进去以后」。已建立连接实测单路连续 2h48m 无中断；跨 20:00 边界 4 路无中断。

### 2.2 播放钥匙格式

```text
rtmp://pull.rovwtn.cn/live/<stream>?auth_key=<expire>-0-0-<md5>
```

- `<stream>` = `<主播uid>_<开播时间戳>`，同一场直播不变
- `auth_key` 只在**建连时**校验，连上后过期不影响
- `auth_key` 不绑来源 IP（新加坡沙盒用手机侧 key 拉流成功）
- 同一把 key 换 `.m3u8` / `.flv` 一律 403（key 按路径签名）
- **新连接必须新 key**：11:42 取 fresh pull 立即 ffprobe 成功；11:44 房间还在播、stream 未变，旧 URL 重新 ffprobe 失败

### 2.3 App 本地接口协议

入口：`http://127.0.0.1:<随机端口>/appapi/?service=...`（端口每次 App 启动随机）

签名：
```text
timestamp = 当前秒
待签串 = 所有参数含 timestamp 按参数名升序取值直接拼接
signplus = HMAC-SHA256(key="jtn8ZdciaS4hcp3m", 待签串)
```
header 带 `timestamp`、`X-App-Version: 3.9.2.5`、`X-App-Source: android`、`User-Agent: Dalvik/2.1.0`。

响应：`AES-128-CBC`，`key = iv = jtn8ZdciaS4hcp3m`，PKCS7，Base64 编码。

### 2.4 接口实测清单（2026-12-26）

| 接口 | 结果 |
|---|---|
| `Home.getFollow` | 有列表，**无 pull** |
| `Home.getClassLiveNew` | 有列表（15 间），**无 pull** |
| `Home.getFilterLive` | 有列表（118 间），**无 pull** |
| `Home.getClassLive` | 有列表，**无 pull** |
| `Home.getRecommendLive` | 404 |
| `Home.getHot` | 空列表 |
| `Live.getMicPullUrl` | 返回 `trtc://`，不是 RTMP |
| `Live.enterRoomNew` | **唯一 pull 来源**；`stream` 不校验（免费 liveuid + 目标 stream 可签目标房） |
| `Live.checkLive` 假 22:00 | 仍 `code=0` → H1 时间伪造不成立 |
| `User.setAttent` | 只查 `uid/touid`，不进房、不触发 40018 |

关注状态：已补到 **27 个关注**，当前在播 15 个全部已关注；`autofollow` 可自动补新开播主播。

---

## 三、总体架构

```text
┌────────────── Andarium 安卓虚拟机（iOS 上 LiveContainer guest）──────────┐
│  探他 App 3.9.2.5（包名 bmcbik.fxhfwv.dqksfnd，uid 2067270）           │
│    127.0.0.1:<随机端口>/appapi/  ← 签名 + AES 响应                     │
│    ↑ 本机直接访问，不需要 ADB / 端口转发                                 │
│  Termux watcher (phone/tanta_watcher.py)                                │
│    ├─ 自动发现 appapi 端口（/proc/net/tcp → su → ss/netstat）           │
│    ├─ 每 10s POST /heartbeat                                           │
│    ├─ 轮询 GET /cmd 取任务                                             │
│    └─ 执行后 POST /rooms、/pull 回传                                   │
└───────────────────────────────┬───────────────────────────────────────┘
                                │ HTTPS（Cloudflare Quick Tunnel）
┌───────────────────────────────▼───────────────────────────────────────┐
│  东京 AWS tutu-tokyo  18.180.69.110  2C4G/80G/4TB                     │
│  /opt/tanta-pool/pool.py  :18088                                       │
│    ├─ /rooms.json   ← Rex 读这个                                       │
│    ├─ /cmd          ← watcher 取任务                                   │
│    ├─ /demand       ← 免费时段点播触发                                 │
│    ├─ /pull         ← watcher 回传 RTMP pull                           │
│    ├─ /heartbeat    ← watcher 心跳                                     │
│    ├─ /bootstrap/<secret>/...  ← Termux 一次性安装/自诊断              │
│    └─ ffmpeg -c copy → HLS（/var/www/hls/<slot>/live.m3u8）            │
│  cloudflared Quick Tunnel → https://<随机>.trycloudflare.com           │
└───────────────────────────────┬───────────────────────────────────────┘
                                │
┌───────────────────────────────▼───────────────────────────────────────┐
│  Rex 模块 tanta-v2.6.js（只导入一次）                                    │
│    读 GitHub 上 rex/tanta-pool.json 获取 tunnel 地址                    │
│    免费：显示全部在播；付费：只显示已预热且在出片的                         │
└───────────────────────────────────────────────────────────────────────┘
```

---

## 四、服务器工程（东京 tutu-tokyo）

### 4.1 机器与目录

| 项 | 值 |
|---|---|
| 主机 | `tutu-tokyo`（AWS 东京），`ubuntu@18.180.69.110:22`，密钥 `~/.ssh/id_ed25519` |
| 配置 | 2 核 / 4G / 80G 盘 / 4TB 月流量，$24/月走 $200 抵扣金 |
| 已跑服务 | Magpie 网关、浏览器、AnyTLS 节点（不要动这些） |
| 池目录 | `/opt/tanta-pool` |
| 端口 | `18088`（`0.0.0.0`），AWS 安全组已放行 |
| HLS 目录 | `/var/www/hls/<slot>/` |
| 公网入口 | Cloudflare Quick Tunnel，当前 `https://congratulations-scoop-office-partnerships.trycloudflare.com` |

### 4.2 文件清单

| 文件 | 作用 |
|---|---|
| `server/pool.py` | 主服务（HTTP API + 调度器 + ffmpeg 管理） |
| `server/start.sh` | 启动 pool.py |
| `server/stop.sh` | 停止 pool.py |
| `server/watchdog.sh` | 每分钟保活 pool.py 和 cloudflared |
| `server/bootstrap/setup.template.sh` | Termux 一次性安装脚本模板 |
| `server/bootstrap/repair.template.sh` | Termux 自修复 + 日志自动上传脚本模板 |
| `token.txt` | `/cmd`、`/rooms`、`/pull`、`/heartbeat` 的 `X-Pool-Token`（不入库） |
| `bootstrap_secret.txt` | `/bootstrap/<secret>/...` 访问密钥（不入库） |
| `diag/last.json`、`diag/diag.log` | Termux 自动回传的诊断日志 |

### 4.3 自启与保活（cron）

```cron
@reboot /opt/tanta-pool/start.sh
* * * * * /opt/tanta-pool/watchdog.sh
```

`watchdog.sh` 检查 `pool.py` 与 `cloudflared` 进程，不在就拉起。  
**注意**：cloudflared Quick Tunnel 每次重启地址会变，变了要同步 `rex/tanta-pool.json`；尽量不重启 cloudflared。

### 4.4 时段状态机（北京时间 Asia/Shanghai）

| 时段 | mode | 调度器行为 | `/rooms.json` 返回 |
|---|---|---|---|
| 01:00–19:40 | `free` | 每 30s 入队 `list_all`（拉首页全部在播）；每 30s 清理超过 `MAX_FREE_SLOTS=12` 的旧槽 | 全部在播（180s 内更新过） |
| 19:40–20:00 | `warm` | 每 10s 入队 `sync_follow`（拉关注列表 + 对每个关注主播 `enterRoomNew` 取 pull 并起 ffmpeg） | 关注列表中在播的房间 |
| 20:00–01:00 | `paid` | **不杀已有连接**；`/demand` 返回 403 | **只返回 `hls_alive(slot)==true` 的已预热房** |
| 01:00 后两分钟 | 清池 | `stop_all()` + 清空 HLS 目录与房间缓存 | 空 |

`hls_alive(slot)` 判断：`live.m3u8` 存在、非空、修改时间在 35 秒内。ffmpeg 参数：

```bash
ffmpeg -hide_banner -loglevel error -rw_timeout 15000000 \
  -i "<rtmp pull>" -c copy -f hls \
  -hls_time 4 -hls_list_size 20 \
  -hls_flags delete_segments+omit_endlist \
  -hls_segment_filename "/var/www/hls/<slot>/seg%03d.ts" \
  "/var/www/hls/<slot>/live.m3u8"
```

### 4.5 API 一览

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|---|---|
| GET | `/health`、`/` | 无 | `{ok, mode, port, watcher_age, rooms, procs}` |
| GET | `/rooms.json`、`/rooms_all.json` | 无 | Rex 主入口，返回 `mode/count/watcher_age/rooms[]` |
| GET | `/config.json` | 无 | 返回容量配置 |
| GET | `/demand?slot=&stream=` | 无 | 免费时段点播，入队 `pull`；返回 202 等 watcher 取 key |
| GET | `/hls/<slot>/live.m3u8` / `seg###.ts` | 无 | HLS 切片 |
| GET | `/cmd` | `X-Pool-Token` | watcher 取任务，无任务返回 204 |
| POST | `/heartbeat` | token | 更新 `watcher_at` |
| POST | `/rooms` | token | 回传 `source=list_all` 或 `source=follow` 房间列表 |
| POST | `/pull` | token | 回传 `pull` URL → 服务器起 ffmpeg；或回传 error |
| POST | `/result` | token | 预留 |
| GET | `/bootstrap/<secret>/setup.sh` | URL 内 secret | Termux 一次性安装 |
| GET | `/bootstrap/<secret>/repair.sh` | URL 内 secret | Termux 自修复 + 上传日志 |
| GET | `/bootstrap/<secret>/<file>` | URL 内 secret | 下载 watcher 脚本与配置 |
| POST | `/bootstrap/<secret>/diag` | URL 内 secret | 接收 Termux 日志，写 `diag/last.json` |

### 4.6 容量

| 项 | 数值 | 说明 |
|---|---|---|
| 免费并发 | `MAX_FREE_SLOTS=12` | 按 mtime 淘汰旧 HLS 目录 |
| 预热上限 | `MAX_POOL_SLOTS=14` | 代码常量；实际受 4TB 流量与 2C4G 限制 |
| 单路带宽 | 1.5~2.5 Mbps | 实测 720×1280 h264 + aac |
| 单路内存 | 6~10 MB | `-c copy` |
| 单路磁盘 | 约 24 MB | 4 秒 × 20 片滑窗 |
| 月度流量估算 | 14 路 × 5h × 30 天 ≈ 1.4~2.4TB | 偶尔看远低于此；留 1TB 给 Magpie / AnyTLS |

---

## 五、手机侧工程（Termux watcher）

### 5.1 为什么不用 ADB

- 用户关闭了 Andarium 端口转发（开启时经常断流、影响节点网络）
- Android 内部的 `127.0.0.1:5555` 只有 Android 内进程能连，iSH 从外面进不去
- Termux 与探他同处 Android 内，直接访问 `127.0.0.1:<appapi端口>`，**不需要 ADB、不需要 root、不需要端口转发**
- 控制链：`服务器 /cmd 队列 → watcher 每 2s 轮询 → 本机调 App API → 回传结果`

### 5.2 文件（GitHub `phone/`）

| 文件 | 作用 |
|---|---|
| `tanta_watcher.py` | 主程序：端口发现、签名加密、任务执行、心跳、自动关注 |
| `config.json` | 服务器地址、pool_token、uid、token、hmac_key、autofollow（**含密钥，不入库**） |
| `start.sh` | 启动 watcher（写 `watcher.pid`），自动选 `python3`/`python` |
| `stop.sh` | 停止 watcher |
| `setup_termux.sh` | 首次安装脚本 |
| `config.example.json` | 脱敏配置模板 |

安装位置：`$HOME/tanta_watcher/`；日志：`$HOME/tanta_watcher/watcher.log`。

### 5.3 关键机制

**端口发现**（`candidate_ports()`）：
1. 直接读 `/proc/net/tcp`、`/proc/net/tcp6`（Android 10+ 普通 App 常被拒）
2. 权限不够 → `/product/bin/su -c 'cat /proc/net/tcp /proc/net/tcp6'`（已成功，读出 6 个候选端口）
3. 再兜底 `ss -ltn` / `netstat -ltn`
4. 逐个候选端口调 `Home.getConfig`，`ret==200` 即认定为 appapi 端口

**自动拉起探他**（`start_tanta()`）：
- 启动时先 `/system/bin/am start -n bmcbik.fxhfwv.dqksfnd/com.yunbao.phonelive.activity.LauncherActivity`
- 等 5 秒再发现端口；失败则每 10 秒重试并再拉起

**心跳与任务**：
- 每 10 秒 `POST /heartbeat`
- 每 2 秒 `GET /cmd`，按 `kind` 分发：
  - `list_all` → `Home.getClassLiveNew` 分页拉全量在播 → `POST /rooms`（source=list_all）；若 `autofollow=true` 则对未关注主播调 `User.setAttent`（间隔 1.5s）
  - `sync_follow` → `Home.getFollow` 拉关注在播 → `POST /rooms`（source=follow）→ 对每个调 `Live.enterRoomNew` 拿 pull → `POST /pull` 起 ffmpeg
  - `pull` → 单房间 `Live.enterRoomNew` 拿 pull → `POST /pull`
- 异常含 `Connection refused / urlopen / timed out` 时把 `port=None` 重新发现

**自诊断**（`repair.sh`）：
- 用 `/system/bin/curl` 下载最新脚本（避开 Termux 自带 curl 的 `libssl.so.1.1` 问题）
- 重启 watcher，等待 45 秒，把 `watcher.log` 尾部 base64 后 `POST /bootstrap/<secret>/diag`
- 服务器落盘 `diag/last.json`、`diag/diag.log`，不用截图传话

### 5.4 启动自动化

- `.bashrc` 末尾加 `[ -x "$HOME/tanta_watcher/start.sh" ] && "$HOME/tanta_watcher/start.sh"` → 打开 Termux 即自动启动
- `$HOME/.termux/boot/tanta.sh`（装 `Termux:Boot` 后）→ Android 开机后自动启动
- `termux-wake-lock` → 防止 CPU 休眠

---

## 六、Rex 模块工程

### 6.1 文件

| 文件 | 地址 |
|---|---|
| 模块 | `https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-v2.6.js` |
| 配置 | `https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-pool.json` |

配置内容：
```json
{
  "pool": "https://congratulations-scoop-office-partnerships.trycloudflare.com",
  "note": "东京 tutu-tokyo 预热池；服务器 18.180.69.110:18088 的 Cloudflare 隧道",
  "updated": "2026-12-26 12:25"
}
```
模块先读 GitHub 配置，失败则读本地 `Widget.storage` 的 `tanta26_pool`。

### 6.2 显示规则

`loadList` 读 `/rooms.json`：

- `watcher_age === -1 || > 120` → 提示「手机 watcher 不在线：请打开 Andarium + 探他 + Termux」
- `mode=paid` 且无房间 → 提示「付费时段：暂无已预热的在播主播」
- `mode=warm` 且无房间 → 提示「预热中：关注的主播还没开播」
- 有房间 → 每条标题格式：`主播名 · 已预热/点播 · N人`，付费房加 `· 付费房`
- **只显示服务器返回的房间**：付费时段服务器已过滤掉未预热/不出片的，所以不在播的不显示

`loadDetail` / `loadResource`：
- 先 GET `/hls/<slot>/live.m3u8` 判断是否 `#EXTM3U`
- 未就绪且带 `stream` 参数 → 调 `/demand?slot=&stream=` → 最多等 8×1.2s 轮询 HLS
- 付费时段 `/demand` 返回 403，所以不会假装在播

---

## 七、部署状态与当前卡点（2026-12-29 复核）

### 7.1 已完成

- ✅ 东京服务器 `18.180.69.110`：ffmpeg 装好，`/opt/tanta-pool/pool.py` 在 18088，cron 自启 + 看门狗，Quick Tunnel 已开
- ✅ `pool.py` 全部 API、时段状态机、ffmpeg HLS、bootstrap、diag 已实现并推 GitHub
- ✅ Rex `tanta-v2.6.js` + `tanta-pool.json` 已推 GitHub
- ✅ 关注补全到 27 个，当前在播 15 个全部已关注
- ✅ Termux 已安装、包状态修好、`TANTA_WATCHER_SETUP_OK` 已打印；`repair.sh` 已跑过，日志自动上传通道已验证
- ✅ 关掉 Andarium 端口转发，ADB 路线作废，Termux 直连路线生效

### 7.2 未完成 / 卡点

1. **watcher 心跳未确认**：12-26 14:53 最后一次诊断日志显示
   ```text
   proc net read via /product/bin/su
   candidate ports: [37593, 45133, 43077, 43095, 36275, 38185]
   ```
   当时刚把 `repair.sh` 等待时间从 4 秒延长到 45 秒、并加了逐端口探测日志（commit `be978aa`），尚未跑完一次完整诊断即中断会话。服务器 `/health` 当时仍是 `watcher_age: -1`。
2. **12-29 复核时服务器暂不可达**：`18.180.69.110:22` TCP 通但 SSH 立即断开，Quick Tunnel `/health` 报 TLS EOF。可能是云主机重启、隧道漂移或 SSH 限流，需先复核服务器状态。

### 7.3 恢复步骤（按顺序）

1. 复核东京机：
   ```bash
   ssh -i ~/.ssh/id_ed25519 ubuntu@18.180.69.110
   curl -s http://127.0.0.1:18088/health
   grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' /opt/tanta-pool/logs/tunnel.log | tail -1
   ```
   若 tunnel 地址变了，更新 `rex/tanta-pool.json` 的 `pool` 字段。
2. 触发一次 Termux 自诊断（在 Andarium Termux 里，端口转发保持关闭）：
   ```bash
   /system/bin/curl -fsSL https://congratulations-scoop-office-partnerships.trycloudflare.com/bootstrap/<secret>/repair.sh | bash
   ```
   `<secret>` 见本机 `/var/minis/workspace/tanta_livecontainer/TERMUX_REPAIR.txt`（不入库）。
3. 读服务器 `/opt/tanta-pool/diag/last.json` 解码 `log_b64`：
   - 若某端口 `Home.getConfig` 返回 `ret=200` → 锁定 appapi，`watcher_age` 应变为 0~10
   - 若 `am start` 失败 → 检查探他是否在画中画前台
   - 若所有端口连接拒绝 → 探他未运行
4. 确认 `/health` 的 `watcher_age` 正常后，Rex 导入一次 `tanta-v2.6.js` 测试。

---

## 八、日常使用说明（给爸爸的大白话）

### 平时要做什么

1. 保持 **Andarium 画中画** 开着
2. 保持 **探他 App** 开着（前台或画中画）
3. 保持 **Termux** 开着（打开就自动跑 watcher）
4. **端口转发一直关着**，别开

### 不用做什么

- 不用敲命令
- 不用开 iPhone 上的 Termius / 隧道
- 不用每次找我
- 不用导入第二次 Rex

### 各时段体验

| 时段 | Rex 显示 | 点开行为 |
|---|---|---|
| 免费 01:00–19:40 | 首页全部在播房间 | 自动 `/demand` 取 key、起 ffmpeg，3~10 秒出画面 |
| 预热 19:40–20:00 | 关注列表中在播的房间 | 服务器持续给每个关注在播房取 key 并建连接 |
| 付费 20:00–01:00 | **只显示已预热且还在出片的** | 点即看，不显示未预热/不在播的 |
| 01:00 后 | 清池 | 等次日免费时段 |

### 被杀后怎么恢复

| 情况 | 操作 |
|---|---|
| 画中画被关 | 重新打开探他；Termux 还活着就自动继续 |
| 探他被杀 | 打开探他；watcher 每 10s 会重新拉起并发现新端口 |
| Termux 被杀 | 打开 Termux 一次，`.bashrc` 自动启动 watcher |
| 安卓虚拟机重启 | 打开 Andarium → 探他 → Termux（装了 Termux:Boot 则 Termux 自动起） |
| 东京机重启 | cron `@reboot` 自动拉起池 + 隧道；隧道地址若变需更新 `tanta-pool.json` |

---

## 九、已排雷清单（别再重复试）

| 路线 | 结论 |
|---|---|
| `Home.getFollow / getClassLiveNew / getFilterLive / getClassLive` 取 pull | 全实测无 pull，死 |
| `Home.getRecommendLive` | 404，死 |
| `Live.getMicPullUrl` | 返回 `trtc://`，不能给 ffmpeg，死 |
| `Live.enterRoomNew` 付费时段直接取 key | 旧会话已实测 `40018`，死 |
| 伪造 header `timestamp=22:00` | `checkLive` 仍 `code=0`，H1 死 |
| 提前存 `pull` URL 以后再用 | 60 秒过期，2 分钟后新连接失败，死 |
| 提前存全量 `stream` 不挂 App 看 | 没 key 连不上，死 |
| 仅关注列表当钥匙机 | 无 pull，死 |
| 开 Andarium 端口转发走 ADB | 会断流影响节点，已关，死 |
| 被主播拉黑后旧链接 | 已建连接能看（CDN 不认账号），新 key 拿不到 |

**唯一已证实可用**：免费时段取 key + 提前建立 RTMP 连接（预热池）+ 服务器转 HLS。

---

## 十、GitHub 与本机文件索引

**GitHub `TuTu10750/TanTa` 最新 commit `be978aa`**：

| 路径 | 说明 |
|---|---|
| `rex/tanta-v2.6.js` | Rex 模块（导入这个） |
| `rex/tanta-pool.json` | 池地址配置 |
| `server/pool.py` | 东京服务器主程序 |
| `server/start.sh` / `stop.sh` / `watchdog.sh` | 启停与保活 |
| `server/bootstrap/setup.template.sh` | Termux 安装模板 |
| `server/bootstrap/repair.template.sh` | Termux 自修复 + 日志上传模板 |
| `phone/tanta_watcher.py` | Termux watcher |
| `phone/start.sh` / `stop.sh` / `setup_termux.sh` | Termux 启停 |
| `phone/config.example.json` | 脱敏配置模板 |
| `docs/HANDOFF-2026-12-26-LIVECONTAINER.md` | 沙盒/接口/部署交接 |
| `docs/HANDOFF_2026-12-01.md` | 早期预热池设计交接 |
| `docs/RELAY_ARCHITECTURE.md`、`docs/PLAN_2026-12-01.md` | 40018 与预热池旧结论 |
| `docs/REPORT_PAID_WINDOW_VIEWING.md`、`docs/BOUNDARY_2000_RESULT.md` | 跨 20:00 / 票务房实测 |
| `docs/PHASE17_VIP_EVIDENCE_REVIEW/` | VIP 三层机制审计 |
| `tools/find_livecontainer.py` | LiveContainer 自动定位（不依赖 UUID） |
| `tools/tanta-follow-v1.js` | Frida 探针 |

**本机（不入库，含密钥）**：

| 路径 | 说明 |
|---|---|
| `/var/minis/workspace/tanta_livecontainer/TERMUX_BOOTSTRAP.txt` | Termux 一次性安装命令（含 bootstrap secret） |
| `/var/minis/workspace/tanta_livecontainer/TERMUX_REPAIR.txt` | Termux 自修复命令（含 bootstrap secret） |
| `/var/minis/workspace/tanta_livecontainer/ENGINEERING_FULL.md` | 本文档 |
| `/var/minis/workspace/tanta_livecontainer/live_rooms_20261226_*.json` | 两次在播房间快照 |

---

## 十一、2026-12-29 固定域名与服务器迁移补记

- **服务器 IP 变更**：`tokyo.tutu10750.eu.cc` → `18.180.44.114`（旧 `18.180.69.110` 已弃用，22 端口 TCP 通但 SSH 立即断开）。
- **固定入口（方案 C）**：Cloudflare 命名隧道 `tanta-pool` → 本机 `127.0.0.1:18088`（配置 `/home/ubuntu/.cloudflared/config.yml`，PID 922015）；固定域名 `https://pool.tutopool.loc.cc`（主域 `tutopool.loc.cc` 到期 2027-12-29，CF 托管）。
- 443 被 sing-box 占、18080 是别的项目的 Quick Tunnel，都没动；此前临时 18088 Quick Tunnel（PID 897710）已停。
- 已切换：`rex/tanta-pool.json`（commit `4e4ec77`）、服务器 `/opt/tanta-pool/bootstrap/config.json`、本机 `TERMUX_BOOTSTRAP.txt` / `TERMUX_REPAIR.txt` 全部指向 `https://pool.tutopool.loc.cc`；bootstrap 端点实测正常。
- `pool.tutu10750.eu.cc` 的 CNAME 因 Quick Tunnel 不认自定义主机名而弃用，保留无害。
- **状态**：`mode=paid`、`watcher_age=-1`、`rooms=0`、`procs=0`；外部进程（Termux / su 2000）调 netshield 已实测全超时，下一步按旧工程走改包 v22 探针 + watch8 扫 logcat，不另起炉灶。

---

## 十二、改包 v23 探针桥（2026-12-29 23:30）

**背景**：外部进程（Termux / `su 2000`）调 netshield 本地端口全超时，且按 UID 过滤后确认那 6 个端口就是探他自己的；P1_STATUS 早已定位是 netshield 会话路由问题。按 12-01 旧工程路线，改走 App 内探针。

**v23 改包**：
- 基于 GitHub `meta/tanta-3295-sf.apk`（sha256 `82121378...`，包名 `peeuhhg.fxhfwv.qcwncp`，版本 3.9.2.5）
- 新增 `classes3.dex`（6084B，3 个类）：`com.tanta.probe.Probe`
- 注入点：`CommonAppContext.onCreate()` 末尾加 `invoke-static {}, Lcom/tanta/probe/Probe;->start()V`
- Probe 在主线程 `Handler(Looper.getMainLooper())` 每 3 秒轮询 `/sdcard/Download/tanta_cmd`，用 App 自己的 `HttpClient` 调 `Home.getClassLiveNew` / `Home.getFollow` / `Live.enterRoomNew` / `User.setAttent`，把明文 JSON 写到 `/sdcard/Download/tanta_probe.json` 并打 logcat `TANTA-PROBE`
- 重建时 apktool 2.7.0 对 `res/values-v34/colors.xml` 的 79 处 `@android:color/...` 私有引用替换为 `#FF1C1C1E`
- 签名：新 keystore `tanta-v23.jks`（沙箱 `/tmp/tanta-probe/`），zipalign + apksigner verify 通过
- APK：sha256 `e069ecf4a55bf8db0ba0e2c110b6ef2cfa81ad877b7315107770fb239f9516d1`，56,227,556B
- 下载：`https://pool.tutopool.loc.cc/apk`（pool.py 新增 `/apk` 路由）

**watcher v2（probe bridge）**：
- `phone/tanta_watcher.py` 重写：不调 appapi，改为写 `/sdcard/Download/tanta_cmd`、读 `/sdcard/Download/tanta_probe.json`（均经 `su -c` 绕 Termux 存储权限），把结果 POST 给东京机 `/rooms`、`/pull`
- 配置 `bootstrap/config.json` 精简为 server / pool_token / uid / app_version / autofollow，不再含 App token 与 hmac_key
- 新包名与现装 `bmcbik.fxhfwv.dqksfnd` 不同且签名不同，作为独立 App 安装；关注列表由 `autofollow` 自动补回

**交付步骤**：
1. 在 Andarium 内置浏览器打开 `https://pool.tutopool.loc.cc/apk` 下载并安装 v23，打开一次
2. Termux 跑一次 `repair.sh`（固定域名）更新 watcher
3. 01:00 免费时段后自动跑全量列表 + 按需点播；19:40 自动预热关注列表

GitHub commit `e833bcb`。

---

## 十二、2026-12-31 最终闭环（App 内 Probe 直连）

- **架构定案**：外部进程调 netshield、Termux 文件桥（`/sdcard` 分区限制、私有目录 SELinux 标签、UID 分类）全部放弃；改为 **App 内 Probe 直连固定域名取任务/回传**。
- **v32 APK**（`https://pool.tutopool.loc.cc/apk`，sha256 `a825e24eb2262e17d47fe7c32d687c9fbb13c4e3a53253b7a9dd2e412ea86e53`）：`CommonAppContext.onCreate` 注入 `Probe.start()`；后台线程每 3 秒 `/cmd` 取任务、`/probe_result` 回传；反射调默认包 `j30.q()` 取 uid/token，用 App 自身 `HttpClient` 调 `Home.getClassLiveNew` / `Home.getFollow` / `Live.enterRoomNew` / `User.setAttent`；回调里再起线程 POST 避免 NetworkOnMainThreadException。
- **关键修复**：`info[]` 每个元素就是一个房间；`User.setAttent` 是 toggle，服务器按 `isattent` 校验回拨；CF 1010 用自定义 UA 绕过；watcher UA `TantaWatcher` 在 `/cmd` 只保活不抢任务，Probe UA `TantaProbe` 取任务。
- **服务端**（commit `0fc82c1`）：free 全量在播点播；warm 19:40–20:00 自动补关注 + 逐个预热；paid 只显示已预热；01:00 清池；crontab watchdog 每分钟保活。
- **实测闭环**：`mode=free, rooms=15, watcher_age=1~3`；warm 模式 `followadd isattent=1`、`pull ok=True`、`prewarmed=True`、HLS 200；App 被杀后 watcher 60 秒内自动拉起。

---

## 十三、2026-12-31 全量房间（122 间）修复

- **问题**：`list_all` 只调 `Home.getClassLiveNew(p=1)`，每页固定 15 条 → `/rooms.json` 只有 15 间。
- **修复（v36，sha256 `81b2f22e1827ae235b589eb29aa281e1fb35c78992ed90c9f365decc8f0d32b1`）**：
  - `list_all` 分页拉 `Home.getClassLiveNew` p=1..10（infoLen<15 时停），再调 `Home.getFilterLive` 兜底
  - `getFilterLive` 回调不返回时 6 秒超时兜底提交（`LIST_DONE` AtomicBoolean 防重复）
  - 分页拼接 `[a],[b]` → 合并为 `[a,b]`（之前嵌套数组导致 JSON 非法、服务器 `body_json err`）
  - 房间 JSON 用 `org.json.JSONObject` 重新序列化（防止昵称/标题里的引号破坏 JSON）
- **服务器**：`/probe_result` 按 slot 去重；`/diag` 免 token；`body_json` 失败保存 `logs/bad_body.bin` 便于诊断
- **实测**：`/rooms.json` count=122（unique 122），`watcher_age=1~3`；免费时段点播 `/demand` → Probe `pull ok=True` → ffmpeg → HLS 200
- **APK 下载**：`https://pool.tutopool.loc.cc/apk`（v36）
