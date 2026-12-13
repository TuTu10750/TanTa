# 任务书：白块 v3——筛选行真身定位与锚定（EXP2 真机未修好）

Tag: `074W109EXP3`
基线：Ai-TuTu main `5842285933b2e2683b31e97d692ac22feeaf35bf`（不符即停）

## §0 真机证据
EXP2：277→168 命中 52 次；anchor 日志 menuView y 13→67（footerContentMaxY=67，hdrH=0.0），但截图稳态「距离/在线」筛选行仍消失、下拉才露出。结论：menuView 不是筛选行本体，或其父视图坐标系/裁剪使 y=67 仍不可见。聊天往返视频无闪退。

## §1 修复
1.1 保留 277→168 + BHSwitch_no_nearby_ad 门控，无实验球。
1.2 refreshUI 后 dump BDNearbyTopFixView 与 emptyHeader 的完整子视图树（类名、frame、hidden、alpha、父链、window 坐标），找出含「距离/在线」按钮的真实视图（按钮 title 或类名匹配），日志 tag 074W109EXP3。dump 只在前 3 次 refreshUI，避免刷屏。
1.3 基于树结果在同一版内锚定真实筛选行：去广开时其 window 坐标落在标题下方可见区（约 y 110–150 屏幕坐标，以截图标题位置为准），去广关恢复。修正后日志打印筛选行修正前后 frame 与 window 坐标。若静态无法确定锚点公式，给出树 dump 版并在结果里说明，不要猜锚点乱改。
1.4 Altare 编译，三件套 TanTa builds/；results/white109-fix3.md 立即推，写全哈希、三件套 SHA、树 dump 摘要、真机清单。
1.5 两轮不过停下报告。

## §2 沙箱空间清理（Arue 2026-12-14 02:39 指令）
沙箱重启后、编译前先腾空间：删 .theos 缓存、旧 build 产物、临时文件，目标磁盘用量降到配额 80% 以下；报告清理前后 df 数字。不删源码、不删工具链本体、不删未归档结果。以后每次编译前检查磁盘，超 85% 先清再编。
