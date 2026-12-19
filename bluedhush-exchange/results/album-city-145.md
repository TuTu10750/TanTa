# 结果 · album-city-145（076ALBUMCITY145，稳定版）

## 结论
回滚 EXP143 的 `sf_fixEmpty`（聊天页隐藏空壳 BDSecurityView）。该改动导致两类问题：
1. 身边 / 聊天列表 / 我的 **全空白**（一刀切隐藏承载内容的 BDSecurityView）；
2. 聊天页 **白块**（把真实内容所在的安全容器也藏了）。

本版**移除 sf_fixEmpty**，恢复所有列表与聊天正常显示。聊天页「系统截图仍空白」属宿主 `BDSecurityView` 安全层本身的采集限制，强行隐藏会白块，暂不强行处理（需另做深度逆向）。

## 三件套
- deb    884,400 B  sha256 `621898a2ee6e87e1b22ebd7053bdf9993b1bc2c88c26cfa9cbebfb9d279ddd1f`
- dylib 1,259,648 B sha256 `eb7d5cab8824c1233bce21253c285c0cc11c1a7f611912995612e66a0db2e21d`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY145`（源码=上游 albumcity145 ffd3740a，EXP144 + 移除 sf_fixEmpty）

## 改动
- `BHScreenshotFix.m`：移除 `sf_fixEmpty` 及 `layoutSubviews/didMoveToWindow` 相关 hook（回到未加隐藏之前）。
- 保留：`secure_updateSecure:` 阻断、`mHackView` 恒 nil、`secure_addSubview:` 内容转发、`is_prohibit_chat_screenshot` 恒 0、空壳 hitTest/pointInside 透传。

## 待真机
- 身边 / 聊天 / 我的 列表正常；聊天页不再白块。
- 聊天页系统截图：仍可能空白（宿主安全层采集限制，需深度逆向另解）。
