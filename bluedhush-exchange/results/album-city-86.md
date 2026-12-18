# 076ALBUMCITY86 — 主页追踪按钮“点击无反应”修复（UID 提取 + 必出加载窗）

- 基线 EXP85 `fa6699f1`；分支 `albumcity86` 头 `936efd6b6fa693086b9b9b086e4f1fb9bd2f6992`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 888,302 B `bcfab2bf…`；dylib 1,040,600 B `a435b437…`；plist 76 B `8c97ffce…`
- Tag 076ALBUMCITY86；清理见沙盒实测。

## 点击无反应的定位

按钮已出现说明「模式 → 按钮注入」这条链通了；点按无反应发生在 `homeBtnTapped` 之后：旧代码从按钮向上找 6 层、只认 `respondsToSelector(userInfo)`，并且 `uid` 取不到时直接 `return`。此时 `showToast` 还没有 overlay（`self.toast=nil`），所以既没有加载窗也没有可见提示——表现就是“点了没反应”。

本轮修正：
1. 按类找 header：先沿 superview 找 `BDHomePageHeaderView`，找不到就在 keyWindow 视图树递归找。
2. UID 优先读 header 的 `realUserId` / `userId`，再退回 `userInfo.target_uid/uid/user_id`；距离读 `userInfo.distance/dist`。
3. **不再提前 return**：无论 uid 是否有值都打开加载窗；uid 为空时 1.6s 后显示“✕ 未收敛”，用户能看到反馈。
4. 日志 `[BHTrack] home start mode=… header=0/1 uidLen=… dist=…`，可直接判断 header/UID 是否取到。

## 仍属尝试实现（未真机验证）

- 距离探针 `UserHTTPRequest getUserInformationWithUID` 是否随虚拟位置变化未验证；日志 `[BHTrack] probe ok/fail/timeout` 是判据。
- 位置追踪后台预计算、快速定位地图直取、fold 通道、宿主地图入口未做。
- 若点击后出现加载窗但结果“未收敛”，把 `BHTrack] probe` 与 `solve` 行发我，按日志换距离读取路径。
- 若连加载窗都没有，发 `home start` 行（header/uidLen）。