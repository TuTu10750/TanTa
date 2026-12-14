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

# 任务书：白块 EXP12 撤 inset 改透明 header（Arue 2026-12-14 22:21 真机）

Tag: `074W109EXP12`
基线：Ai-TuTu main 以 EXP11 合并后 HEAD 为准（a4afbc02 之后实查）

## §0 真机事实
EXP11 下滑大白块持续、松手刷新卡住。inset/offset 改法破坏下拉刷新，作废。

## §1 EXP12
1.1 撤掉 EXP11 全部 contentInset/contentOffset 修改，回到 EXP10 行为（总高140、backing38、筛选108、pager host、逐帧校验、门控 BHSwitch_no_nearby_ad）。
1.2 滑动白块改透明法：BDNearbyHeaderView 本体 backgroundColor=clear，其子视图除筛选相关外 hidden/透明，逐帧校验维持；列表滑动时透过 header 区显示，不再露白。
1.3 编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后；每份任务书默认带清理节。
1.4 Altare 编译三件套 TanTa builds/；results/white109-exp12.md 立即推，写全哈希/SHA/清单（静态、下滑刷新正常、滑动无白块、切页、去广 A/B）。
