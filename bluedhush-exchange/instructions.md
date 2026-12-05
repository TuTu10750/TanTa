# 任务 048-054-IMPL1-PUSH — 推送 -55 三件套到 builds/（GPT 已批准）

- task_id: 048 · task_revision: 054-IMPL1-PUSH · 类型：推送（只推 builds/ 三件套；不改源码、不编译、不做真机测试、不碰授权门禁）

## 0. 依据与边界

- **依据**：GPT 事后审查裁决（2026-12-05 15:09，会话 16）：054-IMPL1「阶段性通过」（实施与静态验证阶段），**批准 -55 三件套推 builds/ 并交 Arue 真机测试**。六问逐项通过；三处父侧小问题均不阻断（#11 第二路日志地址遗漏、HuskPatch.m 笔误已在 HANDOFF §1 补记，不需重编包；安装结果为静态预期 OK，符合本轮边界）。
- **源文件**：沙盒 `/tmp/impl1_out/` 内的三件套（054-IMPL1 结果 `results/task-048-054-impl1.md` §3，最终构建 C 的产物，覆盖式命名）。
- **边界**：只做复制 + 校验 + 推送。不得改源码、不得重新编译、不得改 `control` 或任何其他文件。若源文件不存在或 SHA 不符，**停手并报告**，不得推、不猜。

## 1. 执行步骤

1. 核对三件套 SHA-256 与结果 §3 逐项一致（大小与 SHA 都要对）：
   - `BluedHush.deb`：112,376 B，`713717356b4b9211ca60a89c16649211731ef74327f0909dde1f5955bc2000e2`
   - `BluedHush.dylib`：473,760 B，`054db295f9e2f4e594e26d4a08a682b8e7ff7aa11152ac8c07e0a72e25fc92ad`
   - `BluedHush.plist`：305 B，`4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968`
2. 复制到 `bluedhush-exchange/builds/`，覆盖同名文件（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号；`builds/` 只留最新一份）。
3. 立即推 GitHub（成品包适用「GPT 过后推」规则；结果文件同理立即推）。
4. 写结果文件 `results/task-048-054-impl1-push.md`：三件套大小与 SHA-256、引入 commit、推送时间；并更新 `bluedhush-exchange/HANDOFF.md` §1（补记本轮推送记录与 builds 引入 commit）。

## 2. 验收（缺一不可）

1. 三件套 SHA-256 与 §1 逐项一致才推？
2. `builds/` 内三件套为最新 -55（覆盖式命名，无旧版本号文件残留）？
3. 结果文件与 HANDOFF §1 已更新并推送？

## 3. GPT 审查裁决填空区（本任务为机械推送，GPT 已在 15:09 事后审查中批准推 builds/，不再另审任务书）

（待填：无——GPT 15:09 裁决原文见 HANDOFF §1。）

---
task_id: 048 · task_revision: 054-IMPL1-PUSH
