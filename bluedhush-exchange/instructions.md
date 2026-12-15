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

# 任务书：提醒角标+全局去水印+同城去除 EXP2（Arue 2026-12-15 11:16 纠正）

Tag: `076ALBUMCITY2`
基线：Ai-TuTu main 以 076ALBUMCITY1 合并后 HEAD 为准（0ac050c0 之后实查）；白块、相册解锁不动。
Arue 原话：原版是有锁相册在相册底下有个隐私相册🔓提醒标志，没有锁则不会有，不是全屏弹窗；同城页还是没有被去除；保存照片还是有水印，保存无水印是全局通用，app 内保存所有照片都无水印；原版都有对照，抄作业，不要乱推理乱猜。

## §0 对照
原版截图实证：主页照片行下方蓝色小角标「隐私相册 🔓」。查原版 hooks_final/orig-log AlbumTag 行（hooo:7550 角标逻辑）抄角标判定与位置；水印查原版全局保存 hook；同城查原版去除方式。GitHub 对照。查不到原版证据不许猜，先报缺口。

## §1 提醒改角标
删全屏弹窗；有锁相册时照片行下方显示「隐私相册🔓」蓝色角标，无锁不显示；随 BHSwitch_privacy_album。

## §2 全局去水印
BHSwitch_save_no_watermark 开时 app 内所有保存照片路径都无水印（主页/动态/聊天/相册浏览器全覆盖），不是只隐私相册。

## §3 同城页去除
EXP1 没生效，查原版方式重做：入口去掉、左滑进不去；日志记命中计数，入口还在就是没做完。

## §4 清理与交付
编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后；每份任务书默认带清理节。
Altare 编译三件套 TanTa builds/；results/album-city-2.md 立即推，写全哈希/SHA/对照出处/清单（角标有锁显示无锁不显示无弹窗、各处保存无水印、同城入口没了左滑进不去、开关 A/B、白块相册不回退）。
