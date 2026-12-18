# 076ALBUMCITY91 — 探针改走身边数据管理器 bare 请求（不再刷 UI，止网络报错）

- 基线 EXP90 `7264befb`；分支 `albumcity91` 头 `470cc89e9d86153ca1ad3e746ee759b05ba14428`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 891,760 B `535247ec…`；dylib 1,040,856 B `405e9e49…`；plist 76 B
- Tag 076ALBUMCITY91。

## 截图网络报错的原版对照

- 21:33 两张截图出现宿主弹窗「网络异常，请稍后再试(-1016)」「网络不给力，请检查网络」。
- 我们 EXP88 日志（`3F67F946…/BHOverlay-20261218-212214.log`）显示：**每次探针都调用 `loadUserInfoData` + `p_headerRefreshWithCallbackApi` 两个宿主刷新**，5 探针 = 10 次列表/主页刷新；宿主收到高频刷新后弹网络错误。
- 原版日志（`7FC74693…/…/hooo.1`）探针只有 `探测 stage=… dist=… sync=bare approxR=…`，**没有**每次 `headerRefresh` / `loadUserInfoData` 行；原版一次探针对应一次 bare 请求。
- 原版同段日志还打印了 `BDNearbyMakeFriendsSubPageController` 的 ivars：`_currentLatitude/_currentLongtitude/_lastLatitude/_lastLongtitude`、`_dataManager(BDNearbyMakeFriendsSubPageManager)`、`_sort_type`、`_currentCondition`。

## EXP91 修复（按上述证据）

1. 探针不再刷新主页/身边列表 UI（删除 `loadUserInfoData`、`p_headerRefreshWithCallbackApi` 调用），避免宿主网络报错。
2. 改为写 subpage 的 `currentLatitude/currentLongtitude/lastLatitude/lastLongtitude`（原版 ivar 同名），再调数据管理器：
   `BDNearbyMakeFriendsSubPageManager -p_fetchLocationWithOffset:style:screeningConditionMode:refresh:success:failure:`，offset 0、refresh NO、style 取 subpage `cellStyle`、condition 取 `currentCondition`。
3. success 回包里按 uid 找 `distance`（新增 `bh_track_uid_distance`），日志 `probe bare ok dist=`。
4. 超时 2s 后回落：列表模型 `probe list` → header `probe host` → 详情接口（保留兜底，不再触发 UI 刷新）。

## 未验证

- 未真机验证。判据：`probe bare ok dist=` 应为非 0 且随位置变化；宿主不再弹网络错误；首次直接收敛。
- 若 `probe bare unavailable`：说明 subpage/dataManager 取不到，下一步按日志打印的 `_dataManager` 类名/实例获取方式再改。
- fold、位置预计算、快速定位地图直取、结果卡真地图仍未做。