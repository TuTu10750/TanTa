# HANDOFF · 2026-12-26 · LiveContainer + Andarium 沙盒定位

**给新会话：先读这一份，再读 `HANDOFF.md` / `docs/HANDOFF_2026-12-01.md`。**

## 一、现场结论（2026-12-26 00:12 +0800）

### LiveContainer 数据根

当前挂载：

```
/var/minis/mounts/546CB868-AF80-4C77-A35E-8A6764DF5942
```

不要记 UUID（LiveContainer 重装后会变）。识别标记：

- 根目录有 `LC-AutoPiP.log` / `LCAutoClick.log`
- 根目录有 `Tweaks/`
- `Data/Application/*/LCContainerInfo.plist` 存在

用脚本自动找：

```bash
python3 tools/find_livecontainer.py
```

### 当前 guest 容器映射

| 容器 | appIdentifier | 说明 |
|---|---|---|
| `CEF74F96-FBD5-47D2-9496-1E3F740FD196` | `com.imxieyi.andarium` | **Android 模拟器（Andarium）** |
| `334B9464-8ACC-48C9-B36C-A0E3976B3510` | `com.danlan.xiaolan` | Blued |
| `40E6820E-3246-4EAD-B001-13FEFC69CF89` | `com.danlan.xiaolanLL` | Blued X |
| `4B8FA12F-B394-4B62-B358-DDEAD2F9CCB4` | `com.tutu10750.pajipaji` | PaJiPaJi |
| `527C8A2B-8A10-4234-B772-C130F74F59FB` | `tv.rexnow.app` | Rex |
| `78667743-13D6-4773-8815-804A11B1E4F7` | `com.baidu.youavideo` | 一刻相册 |
| `140481A4-F6B3-495A-B8C7-A5799F5B4E18` | `com.gear.app` | Gear |
| `2722DAB0-B4C0-478F-979C-F5F5178E1915` | `jp.co.bandainamcogames.BNGI0221` | Dokkan Battle |

**当前用户提供的模拟器沙盒 = `CEF74F96-FBD5-47D2-9496-1E3F740FD196`，已核对 appIdentifier = `com.imxieyi.andarium`。**

### Andarium 模拟器内部

- 系统：Android 17（`lineage_andarium`，build `CP2A.260605.016/72`）
- 配置：6 核 / 1536 MiB / 8 GiB data / root on / portForwardingOn true
- 磁盘：`.../Library/Guest/data.img`，8 GiB GPT：
  - partition 1 misc 1 MiB
  - partition 2 metadata 16 MiB
  - partition 3 userdata ext4 约 8127 MiB
- 已安装：`com.termux`、`com.topjohnwu.magisk`、`bmcbik.fxhfwv.dqksfnd`（探他）
- 探他数据：`/data/bmcbik.fxhfwv.dqksfnd`
  - `shared_prefs/SharedPreferences.xml`: `uid=2067270`、`vip.type=0`、`follows=3`
  - token 已从 prefs 读出用于排查，**不写入本文件 / GitHub**
  - `files/` 目前只有 netshield 工作目录，**没有 `tanta_cmd`，Termux 也还没初始化**（只有 `cache/`、`code_cache/`，没有 `files/home`）

## 二、付费时段“关注不了”的正确理解

用户测试时是**点击直播间卡片**：客户端先走 `Live.checkLive`，20:00–01:00 返回 `40018`，弹开通 VIP 窗。这不是关注动作。

真正关注路径：

1. `User.setAttent`（`Api/User.php:1102`）只读 `uid`、`touid`（`roomid` 客户端带上但服务端不校验）
2. App 侧 `CommonHttpUtil.setAttention()` 只检查 `uid/token/touid` 非空，再发 `User.setAttent`
3. 因此**从主播头像/资料页点关注**，或直接调用 `User.setAttent`，都不走 `Live.checkLive` 的 40018

下一步验证：

- 20:05 后**不要点房间卡片**，点头像/昵称进资料页 → 关注
- 再用 `Home.getFollow`（`live_type=0, p=1`）看返回 JSON 是否带 `"pull"`；如果带，关注列表就是钥匙机

## 三、当前 ADB 状态（2026-12-26 00:25 更新）

- 用户截图（`photo_E1B8C158.png`）显示 Android 开发者选项里「通过网络使用 ADB」，并给出 `adb connect 192.168.1.11:5555`；guest 侧已开启
- iSH 本机 `192.168.1.11` 与 iPhone 同网，`adb` 已安装；但 `adb connect 192.168.1.11:5555` 仍返回 `Connection refused`
- 原因：Andarium 宿主机没有把 guest 的 5555 转发到 iPhone 的 5555
- 2026-12-26 01:00 截图 `photo_8D2FD7AD.png` 是 Andarium「添加端口转发」表单：名称 `adb`、协议 `TCP`、Android 端口 `5555`、此设备上端口 `5555`，底部提示「端口 5555 已预留给『通过网络使用 ADB』」
  - 不要把这条 5555→5555 保存；5555 已被内置 ADB over network 占用
  - 如果一定要手动转发，改用「此设备上端口 5556 / Android 端口 5555」，然后连 `adb connect 192.168.1.11:5556`
  - 优先方案：保持 Android 的「通过网络使用 ADB」开启，直接 `adb connect 192.168.1.11:5555`（需要 VM 前台/未被系统挂起）
- **2026-12-26 09:10**：Andarium 切回前台后 ADB 恢复，使用 `adb -P 5045 -s emulator-5554`（adb server 卡住时换 `-P 5046` 或更高端口即可）；当前 appapi 端口为 `45259`（每次启动会变，需从 `/proc/net/tcp` 里 uid 10132 的 listener 中识别）。当前分类列表 15 间；用 `liveuid=1677658` + 目标 `stream=68065_1798243462` 调 `enterRoomNew` 成功返回目标房 `pull`。
- **2026-12-26 09:05**：`5555/5556` 都 closed；`LC-AutoPiP.log` 当前 guest 是 `com.tutu10750.pajipaji`，Andarium 已被切到后台；`data.img` 仍有 09:02 写入，VM 没死。把 Andarium 切回前台/PiP 后 ADB 会恢复。

## 三·补：ADB 实测进度（2026-12-26 01:10）

- iSH `nc` 测 `192.168.1.11:5555`、`:5556` 均 open
- `adb -P 5038 connect 192.168.1.11:5555` 返回 `unauthorized`，`devices` 显示：
  - `192.168.1.11:5555 unauthorized`
  - `192.168.1.11:5556 offline`
  - `emulator-5554 unauthorized`
- 说明端口已通，卡在 Android 的「允许 USB 调试」授权弹窗；需在 Andarium 的 Android 画面点允许（勾选始终允许），然后重试 5555
- 5556 先不管；5555 是正路

## 三·补二：ADB 已通 + 关注实测（2026-12-26 01:30）

- iSH 使用 `adb -P 5040` 连上 `emulator-5554`，状态 `device`
- 探他 3.9.2.5，进程 PID `5728`，包名 `bmcbik.fxhfwv.dqksfnd`
- **关注实测成功**：搜索 `quan666` → 点结果右侧「关注」→ 按钮变「已关注」
  - 没有进入直播间，没有触发 `Live.checkLive` 的 40018
  - 这验证了「关注走资料/搜索结果，不走房间卡片」这条路
- **播放地址实测**：01:15 打开房间 `1228768` 时，logcat 捕获到
  `rtmp://pull.rovwtn.cn/live/1228768_1798209021?auth_key=...`
  说明 App 的 IJK 播放器确实使用 RTMP pull；具体 auth_key 不写进仓库
- 下一步：验证 `Home.getFollow` 返回里是否带 `pull`；若带，关注列表就可以替代预热池

## 三·补三：接口实测（2026-12-26 01:45，免费时段）

直接对 `127.0.0.1:41919/appapi/` 发签名请求，响应为
`AES-128-CBC(key=iv=jtn8ZdciaS4hcp3m, PKCS7)`，可直接解密看 JSON。

| 接口 | 结果 |
|---|---|
| `Home.getFollow` | 有列表，**没有 `pull`** |
| `Home.getClassLiveNew` | 有列表（15 间），**没有 `pull`** |
| `Home.getFilterLive` | 有列表（118 间），**没有 `pull`** |
| `Home.getClassLive`（带 liveclassid） | 有列表，**没有 `pull`** |
| `Home.getRecommendLive` | `404 no such service` |
| `Home.getHot` | 空列表 |
| `Live.getMicPullUrl` | 返回 `trtc://cloud.tencent.com/...`，不是 RTMP，不能给 IJK/ffmpeg |
| `Live.enterRoomNew` | **返回 `pull`**（目前唯一 pull 来源） |

### 重要实测

- **`enterRoomNew` 的 `stream` 不校验**：用免费在播房 `liveuid=1228768` + 目标 `stream=1143441_1798208182`，返回了目标房的 `pull`
- **`checkLive` 伪造 header `timestamp=22:00` 仍返回 code=0**（免费时段），说明 H1（客户端时间伪造）不成立，服务端不按 header 判断时段
- `enterRoomNew` 同样用假 22:00 返回 code=0 + pull；但当前服务端时间是免费时段，不能据此判定付费时段门
- **旧 URL 新连接实测（11:42–11:45）**：对房间 `224907` 取 fresh pull，立即 ffprobe 成功（h264 720×1280 + aac）；2 分钟后同一房间仍在播、stream 仍是 `224907_1798130258`，但用旧 URL 重新 ffprobe 失败。说明 `auth_key` 在**新建连接时确实过期校验**；用户之前“隔一天还能看”只可能是旧连接一直没断或 HLS 缓存，不是 URL 可以复用
- **结论**：关注列表钥匙机死；`enterRoomNew` 在付费时段也已被旧会话验证为 40018；URL 不能提前存；预热池仍是唯一已证实可用的方案

## 四、预热池 Rex 模块

- `rex/tanta-v2.5.js`：新模块，`loadList` 只读外部服务器 `/rooms.json`，过滤 `live === true`，**不在播不显示**；无在播时显示提示卡。
- `rex/tanta-pool.json`：外部预热池地址配置，填 `pool: "http://服务器IP:端口"`。
- 外部服务器 `/rooms.json` 需返回：
  ```json
  {"rooms":[{"slot":"68065","url":"/68065/live.m3u8","title":"...","nums":"36378","type":0,"live":true}]}
  ```
  只包含仍在写切片的槽位；30 秒无切片就剔除。
- 当前关注：原有 4 个 + 2026-12-26 10:20 补关注 15 个 + 11:36 补关注 8 个新在播主播，共 **27 个关注**；当前分类 1 的 15 个在播主播全部已关注。`Home.getFollow` 只返回当前在播的关注主播。

## 六、东京预热池（2026-12-26 12:35）

- 服务器：`tutu-tokyo` `ubuntu@18.180.69.110:22`，2 核 / 4G / 80G，ffmpeg 已装
- 服务目录：`/opt/tanta-pool`；端口 `18088`；`pool.py`、`watchdog.sh`、`token.txt`
- 公网入口：Cloudflare Quick Tunnel
  - **当前地址**：`https://congratulations-scoop-office-partnerships.trycloudflare.com`
  - 仅当服务器上 cloudflared 没重启时有效；重启会变，需同步 `rex/tanta-pool.json`
- 已配 `crontab`：
  - `@reboot /opt/tanta-pool/start.sh`
  - `* * * * * /opt/tanta-pool/watchdog.sh`
- `pool.py` 行为：
  - 免费：watcher 每 30 秒推 `Home.getClassLiveNew` 全量在播；Rex 显示全部，点哪个 `/demand` 现场取 key
  - 19:40–20:00：每 10 秒让 watcher 拉 `Home.getFollow`，逐个 `enterRoomNew` 入池
  - 20:00–01:00：`/rooms.json` 只返回已预热且 HLS 仍在写切的房间
  - 01:00：清池
- 手机 watcher：`phone/tanta_watcher.py`，Termux 里跑；自动发现 appapi 端口、轮询 `/cmd`、心跳；`autofollow` 可补关注
- **2026-12-26 14:15 路线变更**：用户关闭 Andarium 端口转发（开启时经常断流、节点网络受影响），ADB 路线作废；改用 **Termux 直接跑 watcher**，不需要 ADB、不需要端口转发
  - 服务器已提供 `/bootstrap/<secret>/setup.sh`
  - 在 Andarium 的 Termux 执行一条命令即可：
    `curl -fsSL <bootstrap>/setup.sh | bash`
  - 本机保存的完整命令：`/var/minis/workspace/tanta_livecontainer/TERMUX_BOOTSTRAP.txt`
  - 脚本会安装 python/openssl、写入配置、配置 `.bashrc` 和 `.termux/boot`，并启动 watcher
  - Termux 不需要 root；watcher 直接访问本机 `127.0.0.1:<appapi端口>`
  - **待办**：在 Termux 执行一次并确认打印 `TANTA_WATCHER_SETUP_OK`，然后服务器 `/health` 的 `watcher_age` 应变为正常值

## 七、Rex 模块

- 导入：`https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-v2.6.js`
- 配置：`https://raw.githubusercontent.com/TuTu10750/TanTa/main/rex/tanta-pool.json`
- `pool` 字段 = 上面的 Cloudflare Tunnel 地址
- 免费时段显示全部在播；付费时段只显示已预热且在出片

- `tools/find_livecontainer.py`：按 marker 自动找 LiveContainer 根和 guest 容器，不依赖 UUID

## 五、下一步

1. `Home.getFollow` / `Home.getClassLiveNew` / `Home.getFilterLive` / `Home.getClassLive` 已实测全都没有 `pull`，不再重复测关注列表
2. `Live.enterRoomNew` 在 20:00–01:00 已被旧会话验证为 40018，不重复当新方案
3. 目前唯一已证实可用的是预热池：19:50 前灌满 6 路，锁内只切换，不重启 ffmpeg
4. 每次跑完把结果追加到本文件或新 HANDOFF，并推 GitHub
