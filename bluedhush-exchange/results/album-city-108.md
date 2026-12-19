# 076ALBUMCITY108 — 分模式提速 + 物理精修 + 定位后同步服务端坐标

- 基线 EXP107 `ff4048d4`；分支 `albumcity108` 头 `7f27ec1dfbe7cf59c468ad2957b010e6068bc396`
- 编译 EXIT=0；deb 896,136 B / dylib 1,058,272 B / plist 76 B
- Tag 076ALBUMCITY108。

## 你反馈的两个问题

1. 三个模式都慢（正常只有物理追踪该慢）
2. 定位过去后 0.00 过几秒变 0.03，没精准到 0

## 对照安卓源码后改

- 安卓 `locateFastAnalytic` 固定 3 轮，物理追踪专用；位置/快速不走同一路径。
- 我们此前三个模式都跑 3 轮 argo，所以都慢。

EXP108：
1. **分模式轮数**：
   - 物理追踪（mode 1）：3 轮 + 1 轮精修（步长 0.4r，压到 5m 内）
   - 位置追踪（mode 0）/ 快速定位（mode 2）：2 轮，残余 <30m 即收，速度约减半
2. **收敛判定**：物理 `<0.03`，位置/快速 `<0.03`；物理精修优先取更小残余
3. **定位后服务端同步**：`bh_track_apply_location` 写完虚拟坐标、触发宿主定位后，再用 argo `limit=1&lat/lng=目标` 同步服务端位置（日志 `locate sync server target`），避免宿主随后用旧位置刷新导致 0.00→0.03。

## 判据

- 位置/快速：`argo iter=1/2` 后 `argo done`，约 4–6 秒
- 物理：`argo iter=1..3` + `argo fine`，约 8–11 秒，残余 <0.01
- 定位后日志 `locate sync server target`，随后刷新距离应为 0.00

如果 0.03 仍出现：把 `locate sync server target` 后的 `argo base r0` 或列表距离发我，说明服务端仍在用旧位置刷新。