# 结果 · album-city-158（076ALBUMCITY158，2026-12-20）屏蔽截图告警/白色遮罩

## 依据（从挂载沙盒扒到的原版实物）
- 沙盒里找到原版插件二进制：`Applications/com.danlan.xiaolan.app/Frameworks/OriginalHush.dylib`（2.99MB），其字符串含：
  `BDSecurityView`、`secure_updateSecure:`、`mHackView`、`isSecureTextEntry`、`setSecureTextEntry:`、`switch_screenshot`、**`p_screenshotTip` / `p_screenshotWarning` / `checkSendScreenshotTip`**。
- 原版运行日志 `Documents/hooo`（BLUEDHUSH 格式）只记录 `switch_screenshot = OFF/ON`，不打印截图实现细节。
- 推断：宿主检测到截图后会弹**白色安全告警/遮罩**，导致之后每张截图都白；原版把这类告警方法也屏蔽了。我们之前只做了 BDSecurityView（EXP6/12），没碰这些告警方法。

## 做法（EXP158，base albumcity157=EXP6机制）
在 `BHScreenshotFix.m` 额外 hook `BDMessageViewController`：
`p_screenshotTip` / `p_screenshotWarning` / `checkSendScreenshotTip` / `p_whiteAlertShow` / `userDidTakeScreenshot:` / `screenDidCapture:` —— 截图开关开时 **no-op**（不弹提示/不装白遮罩）。

## 三件套
- deb    885,418 B  sha256 `7987ca747e0e5bfd256ae50fd908d576ebdb9c9f80f9fd9c7a0ae1cd1e4bae5e`
- dylib 1,2xx,xxx B sha256 `a3cc9c1bd25c54824a0f95e3d0dd910012605b0c3c0114f15e5d17ff40d2114b`
- plist      76 B   sha256 `8c97ffce...`
- tag `076ALBUMCITY158`

## 判定
- 截图不白 → 真元凶是截图告警/白遮罩，收敛成正式版（再把③收窄放内容）。
- 仍白 → 另有机制（继续顺着 `p_whiteAlertShow`/其它告警链或二进制深挖）。