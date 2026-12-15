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
# EXP16 虚拟定位面板形态重做（Arue 2026-12-16 01:30 真机）
Tag 076ALBUMCITY16。EXP15真机三差：
1 身边页顶上没有位置信息（只有灰条虚拟定位开…，无地址两行）→ 顶部两行：虚拟定位开/关+完整地址，贴标题右侧。
2 开关原本弹窗提示，现在跑顶上 → 开关切换必须居中弹窗（开：位置已更新…好的；关：虚拟定位已关闭/是否自动刷新…取消/自动刷新），顶部条只显示状态不代替弹窗。
3 定位面板原版中间悬浮窗口式，不占整个屏幕 → 面板改居中悬浮卡（四周留边见底），标题收藏取消搜索四钮信息卡地图开关确认全在卡内，元素不重叠。
已通不动。installed=0不许交付。清理低于80%报前后。Altare三件套TanTa results/album-city-16.md立即推。
