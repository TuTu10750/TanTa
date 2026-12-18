# 076ALBUMCITY88 — 首次未收敛自动重试 + 定位到此补宿主刷新

- 基线 EXP87 `0c589d10`；分支 `albumcity88` 头 `c8c2b622c5c5e0e5e9da8cc8b43051c6d02123ce`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 889,624 B `f51d5d5d…`；dylib 1,040,656 B `97890f6a…`；plist 76 B
- Tag 076ALBUMCITY88。

## 首次未收敛（截图）原因与修复

- 截图证明：探针/解算链路本身已工作（EXP87 截图残余 0/5 探成功），但首次常失败、手点重试成功——典型是**起点距离用了主页 header 的缓存值**（可能是上一次定位/卡片旧值）与实时探针不一致，三圆第一轮解错。
- 本轮：
  1. **不再用 header 距离当起点**，每次解算先探起点（多 1 探），拿当前距离。
  2. **探针设置虚拟位置后等待 0.40s 再发详情请求**，给宿主位置/缓存更新时间（原版每探约 1s）。
  3. **首次结果失败或残余 >120m，自动再跑一轮**（`solve retry attempt=2`），不用手动点重试；最多 2 轮。
  4. 结果卡仍显示最终残余与探测次数；重试中的加载窗保持。

## 「定位到此」仍无效的修复

- 旧版只 refresh 了 VC 树里的 `BDNearbyMakeFriendsSubPageController`，实际该实例可能挂在 `BDNearybyMakeFriendsManager.contentVC`，树里找不到→ `unavailable`，列表距离不刷新。
- 本轮：
  - 找 subpage：先 VC 树，再 `BDNearybyMakeFriendsManager.sharedInstance.contentVC`。
  - 额外调用 `BDLocationService -p_startLocation`（原版日志有主动投递）。
  - 保留 `startLocationWithCompletion:`、`BHVLocBarSetVirtualAddr`、`p_headerRefreshWithCallbackApi`。
  - 日志 `locate host refresh ok=1 cls=…` / `unavailable`，可直接判断刷新入口是否命中。

## 仍未验证

- 未真机验证：首次是否稳定收敛、定位到此列表距离是否变 0。看日志 `probe dist`、`solve retry`、`locate host refresh`。
- 结果卡地图仍是示意；fold/位置预计算/快速定位地图直取未做。
- 距离探针 0.40s 延时是工程折中（原版约 1s 间隔），若仍拿旧坐标，下一轮把延时调到 0.8s 或改为读宿主列表距离。