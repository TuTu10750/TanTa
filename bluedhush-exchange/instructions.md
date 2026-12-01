# 任务 012 — 原版日志已给出正解：防撤回不是拦截，是快照 + 复检 + 还原（任务 011 作废）

**任务 011 作废，不要做。** 用户刚发来原版插件的日志（`Blued_20261201_175210.zip`，已解压，`hooo` + `hooo.1`，共 23901 行），里面把原版防撤回的做法写得清清楚楚——原版根本不是在 GRPC 入口拦撤回包，也不是拦 setContent / setRecallType，而是**快照 + 定期复检 + 还原**。我们之前三轮（009/010/011）全在拦“删线”，方向错了，所以一直不生效。

## 原版日志里的证据（直接引用的原话）

1. 定期全量复检（一直在跑）：
```
[Chat][防撤回] 前台全量复检开始（快照 5451 条；比对在后台队列，主线程零 I/O）
[Chat][防撤回] 前台全量复检完成（快照 5451 条 / 库中撤回态 0 条 / 缺行 148 条（内存无撤回）/ 后台比对 228ms；主线程零 I/O）
```
——原版在内存里存了一份全部消息的快照（5451 条），定期在后台队列里拿快照跟数据库比对，主线程零 I/O。比对发现库里撤回态的行、或快照里有但库里缺的行，就是被撤回的消息。

2. 被拦下的撤回消息会打角标（这条图片消息 msgId=79 就是被撤回后又显示出来的）：
```
[Chat][防撤回] 角标命中「已拦截撤回」sid=120159476 msgId=79
[Chat][角标] 已加「已拦截撤回」角标 cell=BDMsgBigImageCellOther 锚点=imageContentView(54x60) 挂载层=BDMsgBigImageCellOther 字号10 底色#407EFD
```
——消息被撤回后，原版把它还原显示出来，并在 cell 上加一个「已拦截撤回」角标（字号 10，底色 #407EFD）。

3. 原版把消息流的每一步都记了日志（快照就是从这些点上抓的）：
```
SessionService.addMessages NSArray(0)
DBService.gji_insertForMessages NSArray(1) [0]=GJIMMessageModel type=1 msgId=81 status=1 recallType=0 ...
DBService.p_updateMessage GJIMMessageModel type=1 msgId=82 status=3 recallType=0 ...
ChatVC.updateMessages updateType=1 NSArray(11) [0]=GJIMMessageModel type=55 msgId=72 status=4 recallType=0 ...
ChatVC.receiveNewMessage GJIMMessageModel type=358 msgId=1796118670 status=3 recallType=0 ...
```
——每条消息经过 addMessages / 入库 / 更新 / 界面刷新时，原版都看得到它的 type、msgId、status、recallType、会话和发送者。

结论：撤回不管走哪条线（GRPC 推送、同步补拉、DB 删除、DB 更新、setter、直接写 ivar），最终结果都是“库里那行没了或被标成撤回态”。原版不拦过程，只拦结果：快照里有、库里没了（或变撤回态）→ 从快照还原回来。**这才是正解。**

## 做

在沙盒 1 的 `/root/bluedhush/project` 里，按原版的路子实现防撤回（新开一个模块文件，别把逻辑塞进 HushAntiRecall.m 的拦截钩子堆里）：

1. **快照库**：内存里一个字典，key 是（会话 token + msgId），value 是这条消息的完整内容（至少要有：msgId、会话 token、type、内容文本/图片 URL、发送者、发送时间、status）。只快照 recallType == 0 且内容非空的消息（撤回态的、空内容的不进快照）。
2. **抓快照的钩子**（消息流过就抄一份，用现成的 hook 机制，只读不改，别影响原流程）：
   - `GJIMSessionService addMessages:`、`GJIMDBService p_insertForMessages:`（新消息入库时抄一份）；
   - `BDMessageViewController receiveNewMessage:`（收到新消息时抄一份）；
   - `BDMessageViewController updateMessages:updateType:`（界面刷新时，把列表里 recallType == 0 的消息都抄一份——这是补快照的主力，打开聊天页就全量抓一次）。
   - 注意：抓快照时只抄不改，别调 orig 之外的任何写操作，别动数据库。
3. **定期复检**：用 NSTimer 或 dispatch 队列，每 5 秒跑一次（对标原版“前台全量复检”，也可以在 updateMessages: 里顺带触发一次）。复检在后台队列做，主线程零 I/O：拿快照里的每条消息去查库（用 GJIMDBService 现成的方法查，比如 `p_messageWithToken:msgId:`，只读），发现以下任一情况就判定为被撤回：库里查不到这行了；或查到了但 recallType != 0；或内容被清空了。判定后记一条日志 `[AntiRecall] 发现撤回 sid=<token> msgId=<id>`。
4. **还原**：判定为被撤回后，立刻从快照把这条消息还原回去——优先写回数据库（调 DB 层现成的插入方法，把快照里的那份原内容插回去），同时把（会话 token + msgId）记进一个“已拦截撤回”集合。还原完记一条日志 `[AntiRecall] 已还原 sid=<token> msgId=<id>`。还原只针对被撤回的那一条，别动别的消息。
5. **角标（次要，先保证消息能留下来，角标能做就一起做）**：在聊天 cell 渲染时（`BDChatBasicCell setupData` 或各 cell 的 setupData 里），如果这条消息在“已拦截撤回”集合里，就在 cell 上加一个「已拦截撤回」小角标（对标原版：字号 10，底色 #407EFD）。角标做不出来不卡主流程，先保证消息留下来。
6. 现有的 119 条钩子一个都别动（setContent、isSuperRecallTip、setRecallType 的钩子都留着，它们不碍事）。新加的方法先在 `/root/blued/objc_meta.txt` 里核对类型编码再写 replacement，别再用默认模板。
7. 编全量版：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
8. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-antirecall4.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-antirecall4.tar').extractall('/tmp/bh-antirecall4', filter='data')"
ls -l /tmp/bh-antirecall4/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
9. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-012-antirecall-snapshot.md` 并推到仓库，内容包括：
- 快照库的数据结构（key 是什么、value 存了哪些字段）、存在哪个文件。
- 抓快照的钩子是哪些方法、每个方法里抄了什么。
- 复检的触发方式（定时器几秒 / 还是 updateMessages: 触发）、在哪个队列跑、查库用的哪个方法、判定被撤回的条件。
- 还原用的哪个方法写回数据库（方法名、参数怎么填）。
- 角标做了没有（做了：贴实现位置和样式；没做：说明原因）。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（现在是多少条，新增了几条）。
