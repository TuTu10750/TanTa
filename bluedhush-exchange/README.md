# BluedHush 交换区 — Muse 与 Minis 的传话筒

Arue 不用再在中间复制粘贴命令和输出。流程：

1. **Muse 出方案**：把下一步写进 `bluedhush-exchange/instructions.md`，推到这个仓库。
2. **Minis 执行**：在沙盒 1 上 `git pull` 拉下来，照着跑，跑完把结果写进 `bluedhush-exchange/results/<任务名>.md`，推回仓库。
3. **Muse 排错**：读结果，诊断，写下一条 `instructions.md`，循环。
4. **Arue 只做真机测试**：手机上注入安装测，把结果和 hush.log 发给 Muse；拿到新包再测。

注意：
- 这里只传文字（指令、日志、结果）。`.deb` / `.dylib` 是二进制，推不上 GitHub。
- 编出的包 Minis 在结果文件里写清楚沙盒上的准确路径，Arue 用 Termius SFTP 自己下；或者 Minis 传到文件托管后把链接写进结果文件。
- `instructions.md` 每轮由 Muse 覆盖重写，只留当前任务。`results/` 下按任务名留档，不删。
- 沙盒 1 是唯一执行地（`/root/bluedhush/project`）。沙盒 2 不动。
