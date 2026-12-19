# 结果 · album-city-143（076ALBUMCITY143，2026-12-19）

## 结论
修「聊天页系统截图空白」。根因=FLEX 视图层级实锤：聊天页有一个**全屏空壳 `BDSecurityView`**（secure 层、无子视图、盖在最上层），截图时被渲染成空白遮住聊天。修法=开关开时空壳 `hidden=YES; alpha=0`（有真实内容则恢复，不误伤私密照片安全容器）。

## 三件套
- deb    885,420 B  sha256 `5fc3ee5e2a098d32fb3dffb5ae4e0d5a74783d581fd0539952a0663f14435f06`
- dylib 1,259,720 B sha256 `c415084dde6b4b88e0d7b8d745eab4683e7843af1f6ae7912892b41b8a3f513f`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY143`（strings 命中 3，142 命中 0）

## 改动文件
- `BHScreenshotFix.m`：新增 `sf_fixEmpty` + hook `BDSecurityView layoutSubviews/didMoveToWindow`；`secure_updateSecure:` 里也调。
- `BHSpyWatch.m`：仅 SWTAG 142→143。

## 边界
- 只隐藏"空壳"；私密照片/视频的真实安全容器（有内容）不隐藏、会恢复。
- 依赖 `BHSwitch_screenshot_off` 默认开（BHAllKeys 默认 @YES）。
- 未真机验证：需 Arue 确认聊天页截图有内容、图片视频仍可点、私密相册正常。
