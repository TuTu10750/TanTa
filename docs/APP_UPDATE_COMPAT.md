# 探他 App 更新兼容清单（2027-01-02）

App 更新会变的东西，按风险从高到低：

| # | 会变的东西 | 影响 | 我们怎么抗 |
|---|---|---|---|
| 1 | **包名**（每次下载随机，如 `peeuhhg.fxhfwv.qcwncp`） | watcher 硬编码包名会失效 | watcher `find_pkg()` 用 `pm list packages \| grep fxhfwv` 自动发现 |
| 2 | **混淆类名**（`j30` / `q()` / `C()` / `B()`） | Probe 反射失败拿不到 uid/token | v37 改为**优先读 shared_prefs 的 uid/token**，反射只做兜底 |
| 3 | **接口名**（`Home.getClassLiveNew` / `Home.getFollow` / `Live.enterRoomNew` / `User.setAttent`） | 取任务会 `code=-1` | 心跳/结果里带 `code`，服务器日志能看到；接口改名需改 Probe 重建 |
| 4 | **签名变化** | 官方新包不能覆盖安装我们的改包 | 必须先卸载旧包再装新改包（会变新游客号，服务器 `/login_state` 自动同步） |
| 5 | **App 版本号** | 不知道手机上跑的是哪版 | v37 心跳带 `ver` / `pkg`，服务器 `/health` 暴露 `probe_ver`、`probe_pkg`，变化写日志 |

## 服务器能看到的版本信息

```bash
curl https://pool.tutopool.loc.cc/health
# {"ok":true,...,"probe_ver":"3.9.2.5","probe_pkg":"peeuhhg.fxhfwv.qcwncp"}
```

`logs/server_events.log` 里会有：

```text
probe app version 3.9.2.5 -> 3.9.3.0
probe app package peeuhhg.fxhfwv.qcwncp -> abcdxy.fxhfwv.xxxxx
```

## App 更新后的处理流程

1. 用新版 APK 重建改包（`tools/build_mod.sh <新apk>`）
2. 卸载手机上的旧改包 → 装新改包 → 打开进首页
3. Termux 跑一次 `repair.sh`（watcher 会自动发现新包名）
4. 看 `/health` 的 `probe_ver` 是否变成新版本号
5. 若 `probe_ver` 还是旧值 → 看 `logcat -s TANTA-PROBE`，多半是接口/类名改了

## 已踩过的坑

- 外部进程调 netshield 全超时 → 只能 App 内 Probe
- `/sdcard/Download` App 读不到 → 改 App 私有目录（后又改成 Probe 直连，不再用文件）
- root 写的文件 SELinux 标签不对 → App 读不到（已放弃文件桥）
- Probe 回调在主线程 POST → `NetworkOnMainThreadException`，必须起线程
- 分页拼接 `[a],[b]` 成嵌套数组 → JSON 非法（已修）
- 昵称含引号破坏 JSON → 用 `org.json.JSONObject` 重序列化（已修）
- CF 1010：Python urllib 默认 UA 被拦 → 自定义 UA
