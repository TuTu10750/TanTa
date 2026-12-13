# 任务书：白块减 109 实验版（Arue 2026-12-14 01:27 直接指令）

Tag: `074W109EXP1`
基线：Ai-TuTu main `13c85b9abb61083438c8e9f0aa410f9e7a44b6cb`（2026-12-14 01:28 CST 查得，不符即停）

## §0 背景与授权
Arue 决定跳过 REV28-4 采样与设计评审，直接上减 109 实验版真机验证，坏了回滚 REV22。证据基础：公式 277=101+67+59+50 同对象同周期 48/48 + REV28-2 矩阵 40/44（生产链只在身边页触发）；目标 168=277-109。原工程只作对照不照抄，融进自有运行时补丁机制（REV10 教训）。

## §1 实现（只做这一处）
1.1 Hook `BDNearbyTopFixView p_totalHeight`（编码 d16@0:8，安装前核 objc_meta，编码不符停装报告）。Replacement：调 orig 得 ret；**仅当 ret == 277.0 时返回 168.0**，其余值（176 启动态、321 瞬态等）原样透传。每次命中/透传打入口日志（tag 074W109EXP1、ret、returned、线程）。
1.2 不碰 `bd_statusBar_H`（共享 getter 跨页实证）、不碰 p_topHeight/p_footerHeight 返回、不碰 synchronize/setHeight/bd_setFrame。开关：新增 BHSwitch_white109_fix 默认开，关时全透传（方便 A/B 对照，不用重装）。
1.3 严格单 hook：停 P4 入口（旧探针文件不删），历史探针 active 如实披露。冻结文件（BHChatLiveFix.m、BHFlex.m、BHRemove*.m、BHSettings*）不动，聊天修法 A1-A5 不动，12 组功能与面板不动。
1.4 Altare 沙箱编译（-j1/-j2 防 OOM），三件套归档 TanTa builds/ 覆盖式命名；构建清单：074W109EXP1 计数、旧 tag 计数、架构、plist filter、deb 包名版本。109 字面量本轮允许（修法本身），但写成具名常量并注释来源 59+50。
1.5 结果文件 results/white109-experiment.md 执行完立即推 GitHub，写明探针/合并/TanTa 推送全哈希、三件套 SHA、真机清单（大白话点名 UI：身边看白块高度、下拉刷新两次、聊天往返、我的往返、同城往返、开关关掉对照、黄色小悬浮球导日志；闪退回滚 REV22）。
1.6 停止条件：编码不符、基线不符、编译两轮不过——停下报告，不扩围不改其他落点。
