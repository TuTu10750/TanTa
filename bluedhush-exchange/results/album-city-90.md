# 076ALBUMCITY90 — 探针距离改用身边列表模型（日志实证：header/detail 都是 0）

- 基线 EXP89 `040a6ad2`；分支 `albumcity90` 头 `7264befb5e00b41c5099cbe4f8bc7872ccc94661`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 890,604 B `db40bdcb…`；dylib 1,040,800 B `ad73031f…`；plist 76 B
- Tag 076ALBUMCITY90。

## 新增日志证据（EXP88 实机，只读）

插件沙盒：`/var/minis/mounts/3F67F946-768C-4ACF-8BBC-EFE4965FE2E0`，最新 `BHOverlay-20261218-212214.log`

- 安装：`[BHTrack] 入口 BHTrackResultInstall build=076ALBUMCITY88`（EXP89 未装）
- 主页取距离：`home start mode=1 header=1 uidLen=7 dist=0.00` → **header 模型 distance 本身就是 0**
- 探测：`solve start … startDist=0.00` → 5 条 `probe ok uidLen=7 dist=0.000` → `solve success residual=0`
- 定位：`locate host refresh ok=1 cls=BDNearbyMakeFriendsSubPageController`、`locate applied …`

原版沙盒：`/var/minis/mounts/7FC74693-…/Data/Application/334B9464-.../Documents/hooo.1`

- 同一目标：`PreTrack 宿主快照 uid … dist=0.3700` / 探针 `stage=east … dist=0.4600 km`、`north-candidate dist=0.0000`、`探测 2 次 用时 1.9s`

## 结论（有日志，不猜）

1. 用户详情接口（EXP87/88）和主页 header 模型（EXP89）给的距离都是 **0**，与原版 0.37/0.46 不符，所以三圆全退化、首次不收敛、坐标退化成当前位置 → “定位不过去”。
2. 原版 `PreTrack 宿主快照` 的距离与身边列表模型一致（0.37km 量级）；列表模型才是正确来源。

## EXP90 修复

1. BHTarget 新增 `gUserDist`：每次 `BDNearbyListTableViewCell setUser:` 捕获时，把该 uid 的 `distance` 存进字典（同 uid 覆盖更新，不只用首次）。
2. 导出 `BHFindTargetDistanceForUID()` / `BHFindTargetHasUser()`（BHTarget.h）。
3. 探针顺序改为：
   - 设虚拟位置 → `loadUserInfoData`（主页）+ `p_headerRefreshWithCallbackApi`（身边列表）
   - 等 0.90s → 读 **列表模型距离**（`probe list ok dist=`）
   - 列表没有该 uid 才回落 header（`probe host ok`）→ 再回落详情接口
4. 日志新增 `probe list ok dist=`，可直接判别是否拿到原版同源距离。
5. 定位仍会刷新主页 `loadUserInfoData` + 身边列表 + 定位条。

## 未验证

- 未真机验证。判据：`probe list ok dist=` 是否出现非 0（0.3~2.0 量级）；有则说明对齐原版路径；若仍 0 或全无该行，说明目标不在当前列表（从别处进入），下一步改为按 uid 触发列表定位刷新或使用列表 cell 实时 distance。
- fold、位置预计算、快速定位地图直取、结果卡真地图仍未做。