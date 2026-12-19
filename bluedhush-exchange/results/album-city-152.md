# 结果 · album-city-152（076ALBUMCITY152，2026-12-20）

## 结论
修「聊天页系统截图空白」。根因定位：原版插件是靠 **secureTextEntry 关掉安全文本框** 解除的；我们之前把 `mHackView` getter 恒返 nil，等于蒙眼没拿到真正的 hack view。本版用 `object_getIvar` 直读 `BDSecurityView` 的所有对象 ivar，递归对任何 `isSecureTextEntry==YES` 的对象 `setSecureTextEntry:NO`。

## 三件套
- deb    887,304 B  sha256 `a9e3282e051e5244831743437cf12a5593d3713e3335e9b4489360c4d0f4d1e6`
- dylib 1,259,856 B sha256 `da66fe69b4bb981f4f953400d0cf59b6d4fdc3236416dc2449a5e4c091bf7d69`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY152`

## 改动文件
- `BHScreenshotFix.m`：新增 `sf152_scan` / `sf152_disableSecure`（绕开 mHackView getter，直读 ivar 递归关 secureTextEntry），hook `BDSecurityView setup / secure_updateSecure: / layoutSubviews`。
- `BHSpyWatch.m`：仅 SWTAG 150→152。

## 待真机
- 聊天页系统截图能看到内容（不空白）。
- 回传 `[BHScreenshot] tag=076ALBUMCITY152 realHack=… secureTextEntry OFF cls=…` 确认命中。
- 无回归（列表/聊天显示正常）。