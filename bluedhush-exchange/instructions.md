# 任务 001 — 数据层修复版编包

背景：数据层 42 个钩子里的 6 个方法签名已修（12 处替换已打上）。还剩 p_deleteTempMessageForSession 安装行错指 orig 变量那一处，之前 Python 脚本没匹配上（MISS 0），给了 sed 补修，但没确认跑没跑。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 先看安装行现在指到谁：
```
grep -n "p_deleteTempMessageForSession_msgId_msgLocalId_ original" Modules/HushAntiRecall.m
```
2. 如果那行 original 还是 `orig_GJIMDBService_p_deleteMessageForSession_msgId_msgLocalId_`（错的），跑这条 sed 修掉（只改含 p_deleteTemp 的那行）：
```
sed -i '/HushRepl_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_/s/orig_GJIMDBService_p_deleteMessageForSession_msgId_msgLocalId_/orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_/' Modules/HushAntiRecall.m
```
再跑第 1 步的 grep 确认，original 应该已经是 `orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_`。
3. 编包（数据层版，UI 安装调用保持注释掉的状态，不要动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
4. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-data-fixed.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-data-fixed.tar').extractall('/tmp/bh-data-fixed', filter='data')"
ls -l /tmp/bh-data-fixed/var/jb/Library/MobileSubstrate/DynamicLibraries/
```

## 回

把结果写进 `bluedhush-exchange/results/task-001-data-fixed.md` 并推到仓库，内容包括：
- 第 1 步 grep 的原样输出（修之前指到谁），sed 跑没跑，第 2 步复查的 grep 输出。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名（`$NEWDEB` 的值）、dylib 字节数、`BluedHush.dylib` 和 `BluedHush.plist` 在沙盒上的完整路径（供 Arue 用 Termius SFTP 下）。
- 当前 `Modules/HushAntiRecall.m` 里没被注释掉的安装调用有几条（数一下，用于核对是不是 42 条）。
