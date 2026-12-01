# BluedHush 交换区 — Muse 与 Minis 的传话筒

Arue 不用再在中间复制粘贴命令和输出。流程：

1. **Muse 出方案**：把下一步写进 `bluedhush-exchange/instructions.md`，推到这个仓库。每次写新任务都标任务号（任务 001、任务 002……），只留当前任务，覆盖重写。
2. **Minis 只在 Arue 说了才跑，不自动循环**：Minis 平时不拉仓库、不循环搜索命令，一直待机。Arue 在 Minis 会话里说「执行」或「继续」，Minis 才去 GitHub 拉一次，看 `instructions.md` 的任务号是不是比上次执行过的新；有新任务就在沙盒 1 上照着跑，跑完把结果写进 `bluedhush-exchange/results/<任务名>.md`、把编好的包推到 `bluedhush-exchange/builds/`，推回仓库；**推完回到待机，等 Arue 下一次说「执行」/「继续」**。没新任务就回一句没新任务，继续待机。没说「执行」/「继续」就不动。
3. **Muse 排错**：读结果，诊断，写下一条 `instructions.md`，循环。**Muse 这边照旧**：正常出方案推上仓库，Muse 自己每 2 分钟扫一次 GitHub 看 Minis 有没有推回结果和包（有任务才扫，结果一回来就停，等下一条任务再开）。
4. **Arue 只做真机测试**：手机上注入安装测，把结果和 hush.log 发给 Muse；拿到新包再测。

注意：
- 这里只传文字（指令、日志、结果）。`.deb` / `.dylib` 是二进制，推不上 GitHub。
- 编出的包 Minis 在结果文件里写清楚沙盒上的准确路径，Arue 用 Termius SFTP 自己下；或者 Minis 传到文件托管后把链接写进结果文件。
- `instructions.md` 每轮由 Muse 覆盖重写，只留当前任务。`results/` 下按任务名留档，不删。
- 沙盒 1 是唯一执行地（`/root/bluedhush/project`）。沙盒 2 不动。
- 推送凭据：沙盒推 GitHub 用 GITHUB_TOKEN（Minis 配置里已配好）。不要用管道传 token——altare-run.sh 的 SSH 探测会把管道里的 token 先吃掉，远端读到空串就报 Invalid username or token；把 token 直接放进 git 命令参数里推。
- 成品交付：每次编出新包，Minis 把 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 一起提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉，不堆仓库）。Muse 从 GitHub 上拿下来直接发给 Arue，Arue 不用再去沙盒翻 SFTP。
