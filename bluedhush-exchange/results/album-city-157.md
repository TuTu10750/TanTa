# 结果 · album-city-157（076ALBUMCITY157，2026-12-20）复刻 EXP6 机制

## 做法
按记录（`results/album-city-6.md`）**原样复刻宿主防截图解除三件套** + EXP12 的 getter：
- ① `BDSecurityView -secure_updateSecure:` → 开关开时**直接 return**
- ② `-mHackView` getter → 恒 **nil**
- ③ `-secure_addSubview:` → 开关开时**全不转发（block ALL）**（EXP6 原版就是"不转发"；EXP12 后来为"点不了"改成转发）
- ④ `is_prohibit_chat_screenshot`(VM/Mgr) → 恒 0（EXP12）
- base：albumcity145 稳定版

## 三件套
- deb    883,632 B  sha256 `3200fe57c67f450a84413c50957634cb7dc71530ac...`（base64 校验，ar 正常）
- dylib 1,259,640 B sha256 `1edf0fb2a0c1a32b94a80d48398d648830497d748564988cf86c0d8f5c6088e1`
- plist      76 B   sha256 `8c97ffce...`
- tag `076ALBUMCITY157`

## 判定
- 截图 **不白/不黑** → EXP6 机制有效，问题就是之前③被改成转发导致遮挡层被加进来；下一步把③精修成"只拦遮挡、放内容"。
- 截图 **仍白** → 当前宿主机制已不是 EXP6 那套（旧锚点失效），需换锚。
- 风险：③ block ALL 可能把内容也吞了 → 私聊图片/视频**点不了**（EXP12 就是为此改的）；这是已知代价，先测截图。