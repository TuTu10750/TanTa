# 076ALBUMCITY104 — 照抄安卓 PhysicalTrackerHook + CircleIntersectionLocator

- 基线 EXP103 `d0828d42`；分支 `albumcity104` 头 `e799846078a941fb047ca12594ae76e4d95b2304`
- 编译 EXIT=0；deb 895,540 B / dylib 1,058,272 B / plist 76 B
- Tag 076ALBUMCITY104。

## 安卓源码实证（landan-project）

`PhysicalTrackerHook.fetchDynamicDistance(uid, token, lat, lng)`：
1. `updateServerLocation(token, lat, lng)`：
   `GET https://argo.blued.cn/users?sort_by=nearby&latitude=..&longitude=..&limit=1&llhook_ignore=1`，header `authorization: token`
2. `Thread.sleep(200)`
3. `GET https://argo.blued.cn/users/<uid>/basic?llhook_ignore=1`，header `authorization`
4. 取 `data[0]`：`is_hide_distance==0` 且 `distance>0.001` → 用该值（km）
5. 否则 `GET /users?sort_by=nearby&...&limit=100&llhook_ignore=1`，按 uid 找 distance

`CircleIntersectionLocator.locateFastAnalytic`：
- 步长：r>100→50km；>20→10；>5→2；>0.01→0.6r；否则 0.005
- 探北（lat+step/111.32）、探东（lng+step/(111.32·cos lat)）
- `solveTrilateration(r0,rN,rE,step)`：
  `xE=((r0²-rE²)+off²)/(2·off)`，`yN=((r0²-rN²)+off²)/(2·off)`
  新点 `lat+yN/111.32`、`lng+xE/(111.32·cos lat)`
- 复探新点；<0.001km 收敛，最多 3 轮

## EXP104 实现

- 新增 `bh_argo_get` / `bh_argo_distanance_once` / `bh_track_run_argo`，逐行对应上面逻辑：
  - 用捕获的 `Authorization` 作为 token
  - 先 limit=1 同步服务端位置，sleep 200ms，再 basic，再 limit=100 兜底
  - 步长与三边测量公式照抄
- `bh_track_run` 有 Authorization 时优先 `route=argo`；否则 fold/旧探测。
- 成功自动落位（0 距离）；失败还原原位。

## 判据

- `route=argo`
- `argo base r0=… km`（非 -1）
- `argo iter=1 step=… rN=… rE=… r2=…`
- `argo done ok=1 residual<0.05`

若 `argo no token`：宿主还没发 /users 请求 → 先进身边页下拉一次；若 `argo base fail`：把 r0 与 code 发我。