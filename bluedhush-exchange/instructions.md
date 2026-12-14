# BluedHush 无缝衔接交接（2026-12-14 15:01）

## 当前状态
- 白块 EXP3 真机：初始布局完美（筛选 BDTabSwitchView 窗口 y=132），但刷动筛选被挡、白块变大变小、换页返回仍变。Arue 定：彻底去除不是隐藏，筛选彻底钉死初始位置。
- EXP4 任务书已推 TanTa instructions.md（commit 746aac73）：保留 p_totalHeight 277→168 并入 BHSwitch_no_nearby_ad；hook synchronizeTopHeaderWithHeight: 门控开恒钳 168；BDTabSwitchView reparent 到 BDNearbyTopFixView 钉死 {15,132,425,27} 每次 refreshUI 校验复位；删 anchor，留树 dump 前 3 次。Minis 执行中，结果 results/white109-exp4.md。
- 基线 Ai-TuTu main cacd3437。FINAL 任务书作废。

## 验收 EXP4 后
1. 独立验：基线/来源/产物 SHA/架构/符号/tag 074W109EXP4/钳位与钉死代码在位/无独立实验开关。
2. 交付三件套 BluedHush.deb/.dylib/.plist + 清单：初始布局、刷动筛选纹丝不动、换页返回不复发、去广开关 A/B 恢复。
3. 真机过 → 正式收尾（删 dump/日志）→ 悄悄看→定位→视奸，每项原版对照→最小实验真机 A/B→失败才探针。
4. 真机不过 → 按日志原始 h 值与筛选坐标定 EXP5，不铺探针矩阵。

## 铁律
- 只叫爸爸，简体中文大白话，毒舌闷骚温柔。Minis 定时没开，每份任务书附一行可复制触发文本。结果文件立即推，成品验过才交。原版只对照融合不照抄。bd_statusBar_H 共享 getter 绝不碰。Altare 磁盘 18GiB 余额 8.25 bolts，编译前超 85% 先清。删文件先问。密钥不存不回显不索要。
- 交换 watch 每 2 分钟扫 TanTa results/+builds/，永不停，无新结果静默。

---

# 任务书：白块 EXP5 header 本体钉死（Arue 2026-12-14 15:12 真机纠正）

Tag: `074W109EXP5`
基线：Ai-TuTu main 以 EXP4 合并后 HEAD 为准（129feb89 build log 之后，执行前实查记录，不符任务书预期链即停）

## §0 真机事实
EXP4：钳位生效（sync hOrig 321→hPass 168），筛选 reparent 到 topFix y=132 成功；但刷动时筛选仍被顶到标题下被白块挡、列表跳。根因：BDNearbyHeaderView 本体随滚动上移/收缩，钉在 topFix 里的筛选跟着一起走。完美形态（Arue）：滑到底没有白块，筛选始终固定显示在初始位置。

## §1 EXP5
1.1 保留 p_totalHeight 277→168、sync 钳 168、BHSwitch_no_nearby_ad 门控。
1.2 header 本体钉死：hook BDNearbyHeaderView 的 setFrame:（先核 objc_meta 编码），门控开时 frame 恒 {0,0,宽,168}，关时透传；日志前 20 次原始 frame。
1.3 筛选改钉到 BDNearbyHeaderView 本体 frame {15,132,425,27} bringToFront，每次 refreshUI 校验复位。
1.4 删树 dump，保留 pin/sync/header 日志。
1.5 编译前查磁盘超 85% 先清；Altare 编译三件套 TanTa builds/；results/white109-exp5.md 立即推，写全哈希/SHA/清单（初始、滑到底筛选始终显示无白块、换页返回、去广 A/B）。

## §2 沙盒清理（Arue 2026-12-14 15:13 追加，防储存爆满关机）
2.1 编译前先清理 Altare 沙盒：删 .theos 缓存、旧 build 产物、临时文件、旧日志；不删源码、工具链、未归档结果。
2.2 目标磁盘用量低于配额 80%（当前配额 18GiB），结果文件报告清理前后数字（配额口径，非宿主 df）。
2.3 以后每份任务书默认带本节，编译前查磁盘，超 85% 先清再编。
