# 结果 · album-city-155（076ALBUMCITY155，2026-12-20）空壳隔离

## 目的
"关功能"不等于"关插件"——插件照样注入、常驻钩子/窗口还在。本版把两个 `%ctor` 顶部直接 `return`，**不调用任何 Install（零 hook / 零窗口）**，等于"插件在、但什么都不做"，用来判定聊天截图白到底是**某个模块**还是**dylib 注入/环境**。

## 三件套
- deb    880,336 B  sha256 `d28da2788ca5e649ef2bd1bb5ca3c3de713155e3d8a19b4900364b020786a4bc`（已用 base64 传输校验，ar 正常）
- dylib 1,226,456 B sha256 `5018d33556435b2ae30938019d971fe0a6caa3d00202de4988949bfbb1febf3c`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY155`

## 判读
- 装 155 截图 **能截** → 是某模块（我逐模块二分）。
- 装 155 截图 **仍白** → dylib 注入本身/环境，与任何模块无关（那就不是插件能修的）。

## 备注
之前 exp154/155 的 deb 用 `cat` 传回本地有截断（lzma 被削），已改 base64 传并校验；本条 sha 为准。