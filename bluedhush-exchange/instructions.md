# 任务 010 — 防撤回还是不生效，日志已定位删线不在钩子里

背景：用户用 -29 版再测，功能还是未生效。-29 日志（hush-424cba2d.log，10137 行，17:18:12–17:19:35）已定位：

- `switch_anti_recall=1 explicit=1`——开关真的开了，显式标记也写上了。
- `isSuperRecallTip` 多次“blocked, skip orig”——这处拦在工作。
- `setRecallType` 多次“pass, call orig”——每次 value 都是 0，拦的条件（value != 0）没触发。
- `GJIMMessageService deleteMessage:` 全程 0 次调用——我们唯一的删除拦截一次都没触发。
- 17:19:26 撤回推送到了：`BDChatMessageManager didReceiveGRPCStreamMessage:` 和 `GJIMSessionService p_handlePushPackage:` 都被调了。
- 但 `GJIMDBService p_deleteMessageForSession:` / `p_deleteTempMessageForSession:` 全程 0 次调用——数据库层那两个删方法也没走。

结论：撤回推送进了 GRPC 总入口，之后消息内容还是没了，但我们 118 个钩子里的任何一个删除方法都没被调——删除发生在 `didReceiveGRPCStreamMessage:` / `p_handlePushPackage:` 的 orig 内部，走的是我们没钩的方法。只给 DB 层加拦不够，得找到真正的删线。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 查 `BDChatMessageManager didReceiveGRPCStreamMessage:` 和 `GJIMSessionService p_handlePushPackage:` 的 orig 内部：撤回包进来后，到底调了哪个方法删消息（或把消息内容清空/标记撤回）。方法：看宿主 7.50.3 里这两个方法的反编译（原工程深挖时有没有这两个函数的反编译结果，有就直接用；没有就用 Ghidra / otool 看调用关系），把删线上的方法名、类名、调用顺序写进结果。
2. 根据查到的删线修防撤回（二选一，选能拦住的那种）：
   a. 在 `didReceiveGRPCStreamMessage:` 入口识别撤回包（只拦撤回类包，别拦正常消息），拦住不调 orig；或
   b. 钩住真正删消息的那个方法（如果它不在 118 个钩子里，把它加进 hook 清单和 manifest），开关开时直接 return 不删。
   修的时候注意：只拦撤回，正常收发消息、已读回执这些不能断。
3. 给新拦点加日志（用现成的日志宏，和 `[AntiRecall]` 同一格式）：进拦点写 `[AntiRecall] <方法名> called, switch_anti_recall=%d`，拦住写 `blocked, skip orig`，放行写 `pass, call orig`。DB 层那两个删方法（p_deleteMessageForSession / p_deleteTempMessageForSession）也补上同样的日志（现在它们是透传没日志，万一哪天走了那条线也看得见）。
4. 编全量版（118 条钩子 + 新增的删线钩子）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-antirecall2.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-antirecall2.tar').extractall('/tmp/bh-antirecall2', filter='data')"
ls -l /tmp/bh-antirecall2/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-010-antirecall2.md` 并推到仓库，内容包括：
- 撤回删线的真正路径（方法名、类名、调用顺序，判定依据）。
- 选了哪种修法、为什么，改了什么（贴改动的那几行代码）。
- 加了哪些日志行。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（现在是多少条，新增了几条）。
