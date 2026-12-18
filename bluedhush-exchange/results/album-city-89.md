# 076ALBUMCITY89 — 追踪探针改用宿主模型距离（实机日志定位）

- 基线 EXP88 `c8c2b622`；分支 `albumcity89` 头 `040a6ad2d8cc0897727495e334bcc499055a85ac`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 890,090 B `4849b962…`；dylib 1,040,664 B `f5141b0e…`；plist 76 B
- Tag 076ALBUMCITY89。

## 实机日志对照（双方沙盒，只读）

- 我们插件沙盒：`/var/minis/mounts/7D4821C5-2A3D-4742-81FF-29324657ECD4`（159 个 BHOverlay 日志）
  - 日志 `BHOverlay-20261218-210632.log`
  - 安装行：`[BHVLoc] install begin build=076ALBUMCITY77`（主模块 tag 仍是 77）；`[BHTrack] 入口 BHTrackResultInstall build=076ALBUMCITY87`（追踪面板确为 EXP87）
  - 解算行：`solve start mode=1 uidLen=8 startDist=0.00` → 4 条 `probe ok uidLen=8 dist=0.000` → `solve success residual=0.0000 probes=5`（这一次是成功）
  - 定位行：`locate host refresh ok=1`、`locate applied`
- 原版沙盒：`/var/minis/mounts/7FC74693-B5A8-494B-9760-C03AC30B7BD8/Data/Application/334B9464-.../Documents/hooo.1`
  - 原版同一目标探针：`探测 stage=east … dist=0.4600 km sync=bare approxR=0.4600`；`stage=north-candidate … dist=0.0000`；`候选 northResidual=0.0000 southResidual=-1.0000 → finalResidual=0.0000`；`探测 2 次 用时 1.9s`
  - 说明原版距离来自宿主模型（`PreTrack 宿主快照 dist=`），**不是**用户详情接口。

## 根因（有日志证据，不猜）

1. 我们 4 次探测全部 `dist=0.000`，与原版同目标 `0.46 km` 不符 → `getUserInformationWithUID` 返回的距离字段取到 0（或不是当前定位算出的距离）。因此三圆全部退化、首次常不收敛。
2. “定位到此”只刷新了列表（`locate host refresh ok=1`），没有刷新当前主页模型 `userInfo.distance`，所以页面显示距离没有变化。

## 本轮修复

1. **探针改读宿主模型距离**：每次设完虚拟位置后，找当前 `BDHomeViewController`，调 `loadUserInfoData` 刷新主页数据，等 0.75s 读 `vc.userInfo.distance`（或 header userInfo.distance）；成功即用该值，日志 `probe host ok dist=`；失败才回落 `getUserInformationWithUID`。
2. **定位到此补主页刷新**：`locate` 里同调 `loadUserInfoData`（日志 `locate home refresh ok=1`），再刷新身边列表与定位条。
3. 保留 EXP88 的自动重试、起点必探、0.4s 沉降（探针内部现为 0.75s 主页刷新）。
4. Tag 升 89。

## 未验证

- 未真机验证；判据日志：`probe host ok dist=` 是否随虚拟位置变化（0.46/1.2 等非 0），以及首次是否无需手点重试。
- 若 `probe host ok` 仍全 0，说明该用户详情/主页距离本身是隐藏或缓存，下一步改为“设位后刷新身边列表并读列表 cell 距离”。
- fold、位置预计算、快速定位地图直取、结果卡真地图仍未做。