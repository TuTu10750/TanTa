# 076ALBUMCITY99 — 照原版 fold 通道：临时关注→fold_list→取精确坐标→取关

- 基线 EXP98 `356ce54c`；分支 `albumcity99` 头 `32c67a647c7ddff06295f02b312e454a6a916264`
- 编译 EXIT=0；deb 895,778 B / dylib 1,057,888 B / plist 76 B
- Tag 076ALBUMCITY99。

## 原版日志新证据（00:58:22，原版沙盒 hooo）

```
[Track][fold] ★ fold 通道命中精确坐标 uid=… (34.265926,108.947017)
主通道 code=404，旁路 code=401（均未取到）
退出漫游 DELETE /users/roam → 404
同步服务端位置 34.249624,108.940927 → code=200
位置卡片已弹出 residual=-1.000 km
定位到此：虚拟定位已设为 34.265926,108.947017
```

这条链路里 **没有任何 distance 探测**：原版直接靠 fold 拿到精确坐标。

## 原版字符串对应

- `/users/private/fold_list?is_info=1`
- `/users/private/add_fold_chat`
- `/users/private/del_fold_chat`
宿主同源方法（类表已核）：
- `addQuietlyFollowWithUID:fromSourse:success:failure:`
- `getQuietlyFollowListWithUserID:pageNumber:success:failure:`
- `removeFollowedWithUID:success:failure:`

## EXP99 实现

1. 追踪开关 `BHTrackFoldCoord` 打开时，先走 fold：
   - `addQuietlyFollow`（临时关注）
   - `getQuietlyFollowList`（等价 `fold_list?is_info=1`），在回包里按 uid 找 `lat/latitude` 与 `lng/lon/longitude`
   - 取完坐标立即 `removeFollowedWithUID` 取关
2. 命中：日志 `fold hit ★ lat/lng`，直接 `bh_track_apply_location` 写入虚拟定位（0 距离），结果卡残余 0。
3. 未命中：`fold miss -> distance probes`，回落 EXP98 的距离解算（0.9s 同步等待）。
4. token 守卫防重试雪崩；失败还原原位，不再漂。

## 判据

- `fold hit ★ lat=… lng=…`：直接成功，主页距离变 0。
- `fold miss` + `probe basic/raw`：回落路径。
- `fold unavailable`：发我该行（req/myUid/add/list 0/1）。

注意：fold 会临时关注再取关（原版行为）；请把追踪面板「fold 精确坐标（试验）」打开再测。