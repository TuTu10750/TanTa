# 任务 011 — -30 的 setContent 拦住了空内容，但撤回走的是 UPDATE 不是 DELETE

背景：用户用 -30 版再测，功能还是没实现。-30 日志（hush-493b0ad4.log，4527 行，17:42:48–17:50:31）已定位：

- 119/119 条钩子装上了（比 118 多 1 条，就是新加的 setContent 钩子）。
- `switch_anti_recall=1 explicit=1`——开关真的开了。
- `isSuperRecallTip` 多次“blocked, skip orig”——这处拦在工作。
- `setRecallType` 全程“pass, call orig”——每次 value 都是 0，拦的条件（value != 0）一次都没触发；整份日志里“已拦截撤回”出现 0 次。
- `GJIMMessageService deleteMessage:`、`GJIMDBService p_deleteMessageForSession:`、`p_deleteTempMessageForSession:` 全程 0 次调用——删除方法还是没走。
- **17:43:23 撤回推送的完整链路**（这才是关键）：
```
BDChatMessageManager didReceiveGRPCStreamMessage:
→ GJIMEngine handleingGRPCPrivatePackage:（注意宿主方法名拼写就是 handleing，少一个 d）
→ GJIMSessionService p_handlePushPackage:
→ GJIMMessageModel initWithPushPackage:
→ GJIMMessageModel setContent:（空内容 → 我们的钩子“blocked, skip orig”，拦住了）
→ GJIMSessionService updateMessage:
→ GJIMSessionService addMessages:
→ GJIMMessageService updateMessage:
→ GJIMDBService p_updateMessage:（数据库 UPDATE，不是 DELETE）
→ BDMessageViewController updateMessages:updateType:（界面刷新）
```

结论：撤回不是删消息，是**就地 UPDATE 原消息**。setContent 的空内容拦住了，但拦不住后面的 updateMessage + p_updateMessage 把原消息写回数据库；撤回标记（recallType）根本没走 setRecallType: 这个 setter（全程 0 次拦截），一定是 initWithPushPackage: 里直接写 ivar、或走 msgExtra、或走别的路径设上的。界面是根据撤回标记渲染“XXX撤回了一条消息”，不是根据内容是否为空。所以只拦 setContent 救不回消息，必须在撤回包进门之前把它丢掉，或者拦住那条 UPDATE。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 反编译找撤回包的识别特征：`GJIMEngine handleingGRPCPrivatePackage:`、`BDChatMessageManager didReceiveGRPCStreamMessage:`、`GJIMSessionService p_handlePushPackage:`、`GJIMMessageModel initWithPushPackage:`。看撤回包在数据里长什么样（消息类型、某个字段、某个 flag），以及 recallType 是在哪一步、用什么方式设上的（直接写 ivar？msgExtra？KVC？）。把识别特征和设标记的路径写进结果。
2. 主修法：**在 GRPC 入口丢掉撤回包**。在 `didReceiveGRPCStreamMessage:` 的 replacement 里（如果 `handleingGRPCPrivatePackage:` 是更好的卡口，就改钩它——注意拼写 handleing，先在 objc_meta.txt 里核对它的类型编码再写 replacement），先判断这个包是不是撤回包：是撤回包且 `switch_anti_recall` 开着，就不调 orig、直接 return，并记日志 `[AntiRecall] 已丢弃撤回包`（带上能认出这条撤回的标识，比如 msgId 或 token）；不是撤回包就正常调 orig。只拦撤回，正常收发消息、已读回执这些不能断。
3. 诊断日志：给 UPDATE 那条线也加上 `[AntiRecall]` 日志——`GJIMSessionService updateMessage:`、`GJIMMessageService updateMessage:`、`GJIMDBService p_updateMessage:`，进方法时记一条，带上这条消息的 token/msgId 和它当时的 recallType/isSuperRecallTip（读得到就记）。这样下一份日志能确认 UPDATE 那条线在撤回时到底写了什么。
4. 现有的 119 条钩子一个都别动（setContent、isSuperRecallTip、setRecallType 的钩子都留着）。新钩的任何方法先在 `/root/blued/objc_meta.txt` 里核对类型编码再写 replacement，别再用默认模板。
5. 编全量版（119 条钩子 + 新增的 GRPC 入口拦点）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
6. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-antirecall3.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-antirecall3.tar').extractall('/tmp/bh-antirecall3', filter='data')"
ls -l /tmp/bh-antirecall3/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
7. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-011-antirecall3.md` 并推到仓库，内容包括：
- 撤回包的识别特征（哪个字段/类型/flag，判定依据，反编译看到的证据）。
- recallType 是在哪一步、用什么方式设上的（为什么 setRecallType: 钩子一次都没触发）。
- 选了哪个卡口（didReceiveGRPCStreamMessage: 还是 handleingGRPCPrivatePackage:）、为什么，改了什么（贴改动的那几行代码）。
- UPDATE 那条线加了哪些日志行。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（现在是多少条，新增了几条）。
