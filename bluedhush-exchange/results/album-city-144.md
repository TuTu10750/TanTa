# 结果 · album-city-144（076ALBUMCITY144，2026-12-19）

## 结论
按爸爸要求，把「截图」功能球放进**消息分类球**里。
- 实现：`BHOverlay.m` 的 `_groups` 中，把 `{ @"key": BHKeyScreenshotOff, @"short": @"截图" }` 从「相册」组**移到「消息」组**（追加在 防撤/标签 之后）。同一个开关 `BHSwitch_screenshot_off`（默认开），即「解除截图保护 + EXP143 聊天页空壳遮罩修复」。
- 顺带 `BHSpyWatch.m` 仅 SWTAG 143→144。

## 三件套
- deb    884,202 B  sha256 `2d31ea32fda24a4ecaf7774e632159db229d70ca1afd66501b6880d5c184d3d9`
- dylib 1,259,672 B sha256 `7a0d8ddcb8974d0cc9022d59568b3127922dae008b860c501bc0a23771c3d2ac`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY144`

## 改动文件
- `BHOverlay.m`：分类球分组（消息组 +截图，相册组 -截图）。
- `BHSpyWatch.m`：仅 SWTAG。

## 待真机
- 点「消息」分类球：防撤 / 标签 / 截图 三项；点截图切换开关即时生效（截图开关打开=解除保护+去聊天空壳遮罩）。
- 相册球里不再有截图（如需两处都有，回退即加回相册一条）。
- 旧功能无回归。
