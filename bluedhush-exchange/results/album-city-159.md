# 结果 · album-city-159（076ALBUMCITY159）★定版 FINAL

## 结论
**定版**。截图保护解除沿用 EXP12 良性版（不 block 内容），**图片/视频可点**；聊天"系统截图白"确认为**宿主 Blued 7.50.3 窗口/compositor 级排除**——**用户已确认原版插件装 iPhone 上截图同样白**（之前原版能截是因为一直装在 LiveContainer 里误打误撞）。插件层手段（155/156/157/158）全套皆白，非插件可解。

## 终版内容
- 全功能：EXP144「截图」功能球在消息分类 + EXP138 瞅你咋滴监控/你瞅啥后台 + 各既有模块。
- 截图相关（`BHScreenshotFix`，开关 `BHSwitch_screenshot_off`）：
  - `secure_updateSecure:` return、`mHackView` nil、`secure_addSubview:` **只拦遮挡层、转发内容**（图片可点）、`is_prohibit_chat_screenshot`=0、截图/录屏告警方法(no-op)。
  - 不阻止宿主窗口级采集（不可行），故系统截图白仍在；但**不再伤害图片点击**。

## 三件套
- deb    885,156 B  sha256 `3d9fe4cbbb603db5539b2f6b3a8797b7667d71085d6267d7f31db724548677e7`
- dylib 1,2xx,xxx B sha256 `a893c76718429389ce5e41b92e78f0e89741cfc8133dbe7fe6aba7f501e89b65`
- plist      76 B   sha256 `8c97ffce...`
- tag `076ALBUMCITY159`

## 已知限制（不可解，属宿主）
聊天页系统截图白。原版同环境亦白。

## 交接
- 源码 Ai-TuTu `albumcity159`；结果本文；`builds/`=159；HANDOFF §1 已标 FINAL。