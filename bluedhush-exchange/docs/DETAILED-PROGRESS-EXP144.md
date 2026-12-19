# DETAILED-PROGRESS-EXP144（076ALBUMCITY144，2026-12-19）

> 接手读：TanTa `bluedhush-exchange/HANDOFF.md` §1（EXP144）→ 本文档 → 源码 Ai-TuTu `albumcity144` 分支 `projects/bluedhush/`（基于 albumcity143）。

## 改动
把「截图」功能球从「相册」分类**移到「消息」分类**（同一个开关 `BHKeyScreenshotOff`=`BHSwitch_screenshot_off`，默认开）。

- `BHOverlay.m` `-buildGroups` 的 `_groups`：
  - 消息组 items 追加 `@{ @"key": BHKeyScreenshotOff, @"short": @"截图" }`（在 防撤/标签 之后）。
  - 相册组删除原 `@{ @"key": BHKeyScreenshotOff, @"short": @"截图" }`。
- `BHSpyWatch.m`：仅 SWTAG 143→144。

## 分类球结构（BHOverlay.m）
七分类：消息 / 去广 / 特权 / 相册 / 定位 / 增强 / 筛选。每个球 `items` 里 `{key,short}`=单开关，或 `{short,keys:@[...]}`=一个"页面球"合并多个开关。点分类球展开它的 items。本轮只调「消息」「相册」两个组的 items。

## 该开关含义
`BHSwitch_screenshot_off` 同时控制：解除截图保护（BHScreenshotFix secure_updateSecure/mHackView/secure_addSubview + is_prohibit_chat_screenshot 恒0）+ EXP143 聊天页全屏空壳 BDSecurityView 隐藏。默认开（BHAllKeys 默认 @YES）。

## 产物
- tag `076ALBUMCITY144`；deb 884202 `2d31ea32…`、dylib 1259672 `7a0d8ddc…`、plist 76。
- 源码 Ai-TuTu `albumcity144`；结果 `results/album-city-144.md`；三件套 `builds/`。

## 待真机
- 消息分类球里出现「截图」功能球，点它切换开关即时生效。
- 相册分类球不再重复出现截图（如需两处都有，把相册那条加回即可）。
- 旧功能无回归。
