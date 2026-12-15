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

# 任务书：相册提醒+保存去水印+同城页去除（Arue 2026-12-15 10:12）

Tag: `076ALBUMCITY1`
基线：Ai-TuTu main 以 EXP3 合并后 HEAD 为准（5c837bfa 之后实查）；白块定版、隐私相册解锁成功机制不动。
Arue 原话：相册解锁成功生效，接下来跟原版一样加个提醒，还有保存照片去水印，都是老师原版该有的功能；同城页还是没去除。

## §0 对照原版/GitHub
先查原版 hooks_final.json + orig-log hooo 里相册提醒（toast/角标）、保存去水印相关 hook 与日志，GitHub 搜 Blued tweak 对照；抄行为融自有结构。

## §1 相册提醒
进主页隐私相册解锁生效时弹提醒（跟原版一样式/文案方向），开关随 BHSwitch_privacy_album；不重复刷屏，同一主页一次。

## §2 保存照片去水印
长按保存照片时去掉水印再存相册，相册分类球内独立开关 BHSwitch_save_no_watermark 默认开；保存闸门已有 Hook12 不动。

## §3 同城页去除
同城功能球开启时：上方城市入口去掉、左滑进不了同城页、pager 只剩身边页；关闭恢复。去广分类球内同城球开关 BHSwitch_no_samecity_ad 沿用，语义改去除同城页。

## §4 清理与交付
编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后；每份任务书默认带清理节。
Altare 编译三件套 TanTa builds/；results/album-city-1.md 立即推，写全哈希/SHA/对照出处/清单（提醒弹出、保存无水印、同城入口没了左滑进不去、开关 A/B、白块不回退、相册仍解锁）。
