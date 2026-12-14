# 任务书：白块 EXP4 彻底去除 + 筛选钉死（Arue 2026-12-14 14:57 定）

Tag: `074W109EXP4`
基线：Ai-TuTu main `cacd3437013619e430a02736c62bda67173b36b5`（不符即停）

## §0 目标（Arue 原话）
彻底去除白块，不是隐藏；筛选行彻底钉死在初始完美位置。EXP3 初始布局完美（BDTabSwitchView 窗口 y=132，frame {15,132,425,27}），但刷动时筛选被挡、白块变大变小，换页返回仍变。根因：只压总高 277→168，宿主同步高度仍动态变化，筛选行在嵌套表内随滚动位移。

## §1 EXP4
1.1 保留 p_totalHeight 277→168 + BHSwitch_no_nearby_ad 门控。
1.2 hook `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:`（enc v24@0:8d16，先核 objc_meta）：门控开时 h 恒钳 168.0（杀变大变小），关时透传；日志记原始 h 前 20 次。
1.3 筛选钉死：refreshUI 后定位 BDTabSwitchView，若其父视图不是 BDNearbyTopFixView 则 reparent 到 topFix，frame 固定 {15,132,425,27}，bringSubviewToFront；每次 refreshUI 校验位置漂移即复位。门控关时不钉（宿主重建恢复）。
1.4 删 anchor 定位器，保留树 dump 前 3 次验证钉死后坐标。
1.5 编译前查磁盘超 85% 先清；Altare 编译三件套 TanTa builds/；results/white109-exp4.md 立即推，写全哈希/SHA/清单（初始、刷动筛选不位移、换页返回、去广开关 A/B）。
