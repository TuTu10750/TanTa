# 任务 009 — 防撤回开关开了也不生效，查原因

背景：用户把面板里所有开关都打开了，实测防撤回：对方撤回消息后，聊天里只剩“奔波尔灞___撤回了一条消息”，原消息内容没了，防撤回没生效。-28 版日志已确认球出来了、float_ball enabled=1。面板截图显示所有开关都是绿的（开）。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 先把 `Modules/HushAntiRecall.m` 里防撤回那 5 处真实行为的代码贴出来：钩的是哪几个方法、替换函数里干了什么、开关 `switch_anti_recall` 是怎么读的、开了以后到底拦了哪一步（是不删库、不删 UI、还是只改显示）。再把 `switch_msg_heal`、`switch_deleted_mark` 那几处也贴出来。
2. 查撤回的真实路径：对方撤回一条消息，宿主 7.50.3 里是走哪条线——是 `GJIMDBService` 的 `p_deleteMessageForSession:msgId:msgLocalId:` / `p_deleteTempMessageForSession:msgId:msgLocalId:` 删库，还是 `BDChatMessageManager` 的 `didReceiveGRPCStreamMessage:` 收撤回包，还是 `BDMessageViewController` 的 `didReceivePhotoRevoke:` / `updateMessages:` 刷 UI？我们钩的 5 处覆盖的是哪一段、漏了哪一段。把判定依据（方法名、调用关系）写进结果。
3. 给防撤回的替换函数加日志（用现成的日志宏，和 `[FloatBall]` 同一格式）：
   - 每次进替换函数写：`[AntiRecall] <方法名> called, switch_anti_recall=%d`（读出来的开关值）。
   - 决定拦截时写：`[AntiRecall] blocked, skip orig`；决定放行时写：`[AntiRecall] pass, call orig`。
   - 另外在 `isEnabled:@"switch_anti_recall"` 的读值处确认：用户在面板里打开后，`hush_explicit_switch_anti_recall` 标记是不是真的写上了（面板开关的回调是不是调了 `setEnabled:forKey:`）。
4. 编全量版（118 条钩子不动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-antirecall.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-antirecall.tar').extractall('/tmp/bh-antirecall', filter='data')"
ls -l /tmp/bh-antirecall/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-009-antirecall.md` 并推到仓库，内容包括：
- 防撤回 5 处代码原文（方法名、替换函数、开关读法）。
- 撤回真实路径的判定（走哪条线、我们覆盖哪段、漏了哪段）。
- 加了哪些日志行。
- 面板开关回调是不是调了 setEnabled:forKey:、显式标记写没写上。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（核对是不是 118 条）。
