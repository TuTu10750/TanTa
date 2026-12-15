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

# 任务书：角标+去水印 EXP3（Arue 2026-12-15 12:01 真机）

Tag: `076ALBUMCITY3`
基线：Ai-TuTu main 以 EXP2 合并后 HEAD 为准（9a0770f4 之后实查）；白块、相册解锁、同城去除已成功不动。
真机：城市入口确实没了；角标还是没有；保存照片还是有水印（BLUED | ID 水印）。
日志实证：badge locked=0 全程（判定读到解锁后的值）；save.watermark.strip install sim_match=0 installed=0，水印 hook 根本没装上。

## §1 角标判定修正
角标判定读宿主原始锁状态（updatePrivateAlbum 原始 islock/access 原值），不读解锁 hook 改后的值；有锁显示「隐私相册🔓」蓝色角标在照片行下方，无锁不显示。

## §2 去水印 hook 装上
查 objc_meta 核 bd_imageWithWaterImage 真实签名/类，修正编码装上；全局所有保存路径无水印；日志 watermark bypass 计数，installed=0 不许交付。

## §3 清理与交付
编译前沙盒清理：删 .theos 缓存/旧产物/临时文件，不删源码工具链未归档结果；目标低于配额 80%（18GiB），报告清理前后；每份任务书默认带清理节。
Altare 编译三件套 TanTa builds/；results/album-city-3.md 立即推，写全哈希/SHA/清单（有锁角标显示无锁不显示、各处保存无水印、同城仍去除、白块相册不回退）。
