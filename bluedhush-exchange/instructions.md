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

# 任务书：同城+隐私相册 EXP3 抄原版（Arue 2026-12-15 01:02）

Tag: `075CITYALBUM3`
基线：Ai-TuTu main 以 EXP2 合并后 HEAD 为准（d5e633d4 之后实查）；白块定版不动。
Arue 原话：跟刚才版本情况一样，别忘了我们有 GitHub 和原版参考抄作业。先对照原版/GitHub 再动手，不许再猜方向。

## §0 原版对照（future-features-comparison.md §N 实测）
隐私相册原版日志 hooo:7548：islock 1→1 不动，isAccessOpen 2→0。单功能 dylib 反汇编：privacy_photos_has_locked getter 恒返 1、setter 强制写 1、updatePrivateAlbum islock 强制 1。我们 EXP1/2 方向反了（islock 1→0、isAccessOpen 0→1），所以没生效。
同城：same-city-page-analysis.md + 原版 hooks_final.json 查同城相关 hook 抄行为；GitHub 搜 Blued 同城/隐私相册 tweak 对照。

## §1 隐私相册按原版
updatePrivateAlbum：islock 强制 1，isAccessOpen 强制 0；privacy_photos_has_locked getter 恒 1、setter 强制 1（视图+模型两层）；access_private_photos 按原版簇处理。日志记原值→改后值。

## §2 同城按原版
先查原版同城 hook 行为再改；城市页入口常驻可点进同城页，同城页内广告去干净；不许再把入口跟广告一起丢。

## §3 清理与交付
编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后；每份任务书默认带清理节。
Altare 编译三件套 TanTa builds/；results/city-album-3.md 立即推，写全哈希/SHA/对照出处/清单（入口常驻可点、同城无广、隐私相册清晰、开关 A/B、白块不回退）。
