# 076ALBUMCITY98 — 按原版探针节拍：写虚拟位置后等 0.9s 再请求 basic

- 基线 EXP97 `ed6378dd`；分支 `albumcity98` 头 `356ce54c495f1b971efcd5f9c65cef06837faa2e`
- 编译 EXIT=0；deb 893,368 B / dylib 1,057,824 B / plist 76 B
- Tag 076ALBUMCITY98。

## 原版反汇编证据

- 探针 helper（0xc926c）只接收 uid，构造 `%@/users/%@/basic`，无 lat/lon 参数 → 距离由服务端按“已同步的位置”计算。
- 原版日志每次探测间隔约 1.0s（17:33:44、45、46…），并伴随 `同步服务端位置 … code=200`；说明设置位置后需要时间/一次同步，服务端才认新坐标。
- 我们此前在同一 tick 内设位置后立即请求 basic，服务端仍用旧坐标 → 距离不变/为 0，解算必失败。

## EXP98 改动

- `bh_track_probe`：设置虚拟位置后，先让主 RunLoop 跑 0.90s（给宿主 `startLocationWithCompletion:` 把位置同步到服务端），再发 `/users/<uid>/basic`（或 raw nearby）。
- 其余保持：成功 `solve auto-apply target`；失败 `solve restore origin`。

## 判据

- `probe basic ok dist=`（或 `probe raw dist=`）应随探针点变化，不再恒定/0。
- 首次收敛后自动落位；失败还原原位。

若仍恒定：发我连续两条 `probe basic ok` 的 distance 与对应 `target set` 坐标，即可判定是同步未生效还是 basic 回包字段问题。