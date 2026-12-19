# 076ALBUMCITY111 — 修 fold-raw 失败不回调导致的一分钟挂起

- 基线 EXP110 `377d3ef1`；分支 `albumcity111` 头 `a23b7849c2537d1b44214905155b9b4c897cf0c3`
- 编译 EXIT=0；deb 901,586 B / dylib 1,074,856 B / plist 76 B
- Tag 076ALBUMCITY111。

## 挂起根因（日志实证）

`BHOverlay_5.log`：
```
route=fold-raw-first
fold raw add code=404
fold raw list code=400 len=2473 lat=-999 lng=-999
fold raw del code=404
fold raw miss -> host fold
（然后 59 秒无日志，手动取消）
```

`bh_track_fold_try` 的 raw 分支在失败时只打日志、**没有调用 cb(NO)**；外层一直等，既不进 argo 也不返回 → 挂到用户取消。

## EXP111 修复

- fold raw 失败 → `cb(NO,0,0)`，外层立即走 argo（`gNoFold=YES`，不再重入 fold）。
- fold 私有端点先试 `argo.blued.cn`（social 返回 404），list 带 `target_uid`。
- argo 仍在 8–9 秒给出 0.01；fold 若成功则 0.00。

## 现状

- 不再一分钟挂起
- fold 端点仍 404/400 → 需继续确认原版 fold 的 host/body；在此之前 argo 兜底
- argo 残余 0.01 = 服务端 10m 量化，无法到 0.00；0.00 只能 fold 精确坐标

## 判据

- `fold raw miss -> cb(NO) continue argo` 后应出现 `route=argo` 与 `argo done`
- 不再出现长时间无日志