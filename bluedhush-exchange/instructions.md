# 任务 002 — 流水线连通测试

目的：验证 Muse ↔ Minis 自动循环是否正常（Minis 不等 Arue 下指令，自己拉到新任务、执行、推回结果）。这只是连通测试，不改工程、不重新编包。

## 步骤

1. 在沙盒 1 的 `/root/bluedhush-exchange` 里 `git log --oneline -5`，确认拉到了最新（应包含 README 更新 d26a189）。
2. `ls -l /root/bluedhush/project/packages/`，列出已编出的 .deb。
3. `ls -l /tmp/bh-data-fixed/var/jb/Library/MobileSubstrate/DynamicLibraries/`，确认 BluedHush.dylib（709808 字节）和 BluedHush.plist（305 字节）在。
4. 把上面三条命令的原样输出写进 `bluedhush-exchange/results/task-002-pipeline-test.md`，提交并推回 GitHub（token 直接放 git 命令参数里，别走管道）。

## 结果文件要包含

- 三条命令各自的原样输出。
- 一句话：自动循环是否正常（拉到任务、执行、推回是否都不用 Arue 下指令）。
