# 076ALBUMCITY107 — 破案：argo 已算出坐标，但结果没接到加载/结果面板

- 基线 EXP106 `6de869b8`；分支 `albumcity107` 头 `ff4048d4d520b976f183260eddad53fcc34b02bf`
- 编译 EXIT=0；deb 895,724 B / dylib 1,058,272 B / plist 76 B
- Tag 076ALBUMCITY107。

## 你的日志已经证明 argo 解算成功

`BHOverlay_2.log`：
```
argo base r0=5.7500 km
argo iter=1 step=2.000 rN=7.490 rE=7.060 cand=31.188528,121.448914 r2=0.0200
argo iter=2 step=0.012 rN=0.030 rE=0.030 cand=31.188394,121.448758 r2=0.0100
argo iter=3 step=0.005 rN=0.010 rE=0.010 cand=31.188417,121.448784 r2=0.0100
argo done ok=1 residual=0.0100 probes=10
```

但后面**没有** `flow solve` / `auto-apply` / 结果卡更新 —— 因为 `showLoadingForMode` 在 EXP96 改代码时丢了引擎调用，仍保留旧逻辑：
```
1.6 秒后无条件 [self showResult]
```
所以面板永远显示占位/未收敛，argo 的结果被丢掉。

## EXP107 修复

`showLoadingForMode` 恢复为：
- 调 `bh_track_run`（有 Authorization 时内部走 argo）
- 回调里 `applyResultOk` 写入 lat/lng/residual/probes
- 保证最短 1.6s 展示，然后 `showResult` 用真实数据
- argo 成功时 `bh_track_apply_location` 自动落位（0 距离）

## 判据

- `route=argo` → `argo done ok=1`
- 紧跟 `flow solve ok=1 residual=0.01 probes=10`
- 结果卡显示真实坐标与残余，主页距离变 0
- 不再出现「未收敛/当前没有有效坐标」

这次不是算法问题，是 UI 没接上；日志已证 argo 正确。