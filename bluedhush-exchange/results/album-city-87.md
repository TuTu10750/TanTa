# 076ALBUMCITY87 — 「定位到此」联动虚拟定位（0 距离）修复

- 基线 EXP86 `936efd6b`；分支 `albumcity87` 头 `0c589d10f53db33d1fd07871e093ce5f9113120b`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 888,688 B `bc1c6049…`；dylib 1,040,616 B `8a370897…`；plist 76 B `8c97ffce…`
- Tag 076ALBUMCITY87。

## 截图说明：解算已经跑通

截图结果卡显示「✓ 精确收敛 · 残余0米 · 探测5次」、真实坐标、落钉/推水，说明 EXP86 的主页按钮→加载窗→距离探针→三圆解算→结果卡链路已通（这是实测证据）。本轮只修「定位到此」按钮。

## 「定位到此」无效果的原因与修复

旧实现只做了 `BHVLocSetTarget` + prime host + `startLocationWithCompletion:`，缺少原版日志里的后续动作：
1. 未刷新定位条/状态行；
2. 未触发宿主身边页刷新（原版 `p_headerRefreshWithCallbackApi，等效下拉`）；
3. 没有把结果同步到列表距离，看起来“没效果”。

本轮 `bh_track_apply_location` 按原版日志做齐：
- `BHVLocSetTarget(lat,lng)` + `BHVLocPrimeHost()`
- `BHVLocBarSetVirtualAddr(lat,lng,@"track")` 刷新定位条
- `BDLocationService -startLocationWithCompletion:` 触发宿主重新定位
- 在 keyWindow 视图控制器树里找 `BDNearbyMakeFriendsSubPageController`，调 `p_headerRefreshWithCallbackApi`（等效下拉）刷新身边列表距离
- 日志：`locate applied lat= lng=` / `locate host refresh ok=1|unavailable`
- toast 改为「已定位到此 · 距离列表刷新中」

## 仍未验证/未做

- 未真机验证「定位到此」后列表距离是否变 0、定位条是否跳到目标；日志看 `locate applied` 与 `locate host refresh`。
- 结果卡地图仍是示意路网；空降地图仍是系统 Maps。
- 位置追踪后台预计算、快速定位地图直取、fold 通道未做。
- 距离探针已实测成功一次（5 探、残余 0），但稳定性/不同距离仍需多测。