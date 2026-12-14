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

# 任务书：白块 EXP7 筛选钉 VC 层（Arue 2026-12-14 17:12 真机）

Tag: `074W109EXP7`
基线：Ai-TuTu main 以 EXP6 合并后 HEAD 为准（9b51a1bd 之后实查）

## §0 真机事实
EXP6 高度与切页完美跟原版一样；滑动时筛选被遮挡。日志 pin winAfter y=199≠132：header 在滚动内容里随 contentOffset 平移，钉 header 内永远跟滚动走。原版筛选滑动时始终固定显示不变。

## §1 EXP7
1.1 保留 EXP6 全部（277→168、sync 钳 168、header setFrame 钉死、门控 BHSwitch_no_nearby_ad）。
1.2 筛选改钉滚动层之外：reparent BDTabSwitchView 到身边页 VC 的 view（BDNearbyMakeFriendsController.view，经 header 的 nextResponder 链找），frame {15,132,425,27} 窗口坐标即 132；其下加不透明白底 backing {0,110,440,58} 挡列表穿透；layoutSubviews/refreshUI 持续校验补钉；切页离开身边页时 backing+筛选随 VC view 自然隐藏，不得残留聊天/我的页。
1.3 编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后数字；每份任务书默认带清理节。
1.4 Altare 编译三件套 TanTa builds/；results/white109-exp7.md 立即推，写全哈希/SHA/清单（初始、滑动筛选始终固定、滑到底、切页无残留、去广 A/B）。
