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
# EXP14 虚拟定位原版面板（Arue 2026-12-16 00:38 截图定版）
Tag 076ALBUMCITY14。照原版做：
身边页顶部显示位置信息：开=虚拟定位开+虚拟地址，关=虚拟定位关+真实实时地址；开关切换弹窗提示开启/关闭（关弹窗含自动刷新距离列表选项，开弹窗位置已更新）。
长按位置信息进地图面板：标题选择位置，左收藏右取消，搜索地址，输入位置/输入海拔/历史记录/收藏夹四钮，地图长按选址红针，左上信息卡位置坐标海拔地址，底部位置模拟开关+海拔模拟开关，确认位置大按钮生效存历史。
收藏夹页/已保存位置页/手动输入位置弹窗/手动输入海拔弹窗照截图。
已通不动。installed=0不许交付。清理低于80%报前后。Altare三件套TanTa results/album-city-14.md立即推。
