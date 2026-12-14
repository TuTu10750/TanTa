# 任务书：白块修法正式版收尾（EXP3 真机成功）

Tag: `074W109FINAL`
基线：Ai-TuTu main `cacd3437013619e430a02736c62bda67173b36b5`（不符即停）

## §0 真机结论（2026-12-14 14:52 视频+日志）
EXP3 成功：白块消失、筛选行 BDTabSwitchView 窗口坐标 y=132 稳态可见可点、下拉刷新/聊天/我的/同城/面板全正常。关键：anchor 定位器全程 not-found、从未移动任何视图——168 高度下宿主自然布局本来就正确，EXP2 的 menuView 锚定才是把筛选行顶没的元凶。

## §1 收尾
1.1 保留 p_totalHeight 277→168 + BHSwitch_no_nearby_ad 门控（身边页去广）。
1.2 删除 refreshUI dump+anchor hook 及树 dump、定位器代码；hit 日志降为仅安装一行（或全删，保留 tag 074W109FINAL 安装日志）。
1.3 编译前查磁盘超 85% 先清；Altare 编译，三件套 TanTa builds/；results/white109-final.md 立即推，写全哈希、三件套 SHA、清理数字、真机清单（身边筛选行/刷新/去广开关 A/B/聊天同城往返）。
