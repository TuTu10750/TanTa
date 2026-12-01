# 任务 014 — 快照根本没存下来：抓快照那一步是坏的（-32 测了，库里一直是 0 条）

## 背景：-32 测试日志的分析结论（这次日志够长，根因定位了）

用户用 -32 测完发来日志 `hush-a2a49a5d.log`（2026-12-01 20:36:55–20:37:55，共 9333 行，60 秒），我逐行查过，结论如下：

1. **定时器和复检都在跑，没问题**：`[Snap] 复检定时器已启动 间隔=5秒`（20:36:55）；之后每 5 秒一次复检，共 12 次（:00、:05、:10……:55），一次没落。
2. **快照库全程是空的**：12 次复检全是 `库中条数=0`。`快照已存` 0 行，`全量抓快照` 0 行，`发现撤回` / `已还原` / `还原写库` / `刷新界面` 全是 0 行。
3. **抓快照的机会明明很多，钩子也都触发了**：
   - 20:36:57 `addMessages:`、20:36:58 `updateMessages:`（打开聊天，全量抓的时机）；
   - 20:37:14 新消息到了：`receiveNewMessage:` + `addMessages:` + `p_insertForMessages:` + `updateMessages:` 全触发（同时有 `p_handlePushPackage:` + `initWithPushPackage:` ×2）；
   - 20:37:22 一次真撤回：`didReceiveGRPCStreamMessage:` → `handleingGRPCPrivatePackage:` → `p_handlePushPackage:` → `initWithPushPackage:` → `setContent:` 空写被拦 1 次 → `updateMessage:` → `p_updateMessage:`（DB 更新）→ 随后 `addMessages:` + `updateMessages:`；
   - 20:37:40、20:37:47 又两次 `updateMessages:`（每次伴随 11 次 setContent 空写拦截，是历史加载）。
   - 开关是开的（日志里 `switch_anti_recall=1 explicit=1`），`isSuperRecallTip` 拦截了 340 次。
4. **结论：问题不在复检、不在还原、不在定时器，在“抓”这一步**——钩子装上了、方法也跑了，但 `HushSnapCaptureMessage` / `HushSnapCaptureArray` 一条都没存下来，库一直是 0，所以复检没东西可查、还原无从谈起。还有一个小症状：12 次 `复检开始` 却 0 次 `复检完成`，说明复检在库空时提前返回了、没走到完成那行日志。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里，只改 `HushAntiRecallSnapshot.m`（别碰 HushAntiRecall.m 的 119 条拦截钩子，别改复检、还原、刷新、定时器的逻辑，只修“抓”）：

1. **先定位为什么一条都存不下来**（按这个顺序查，查到哪条就修哪条）：
   - (a) 抓快照的 replacement 里到底调没调 capture 函数——确认 `HushSnapCaptureMessage` / `HushSnapCaptureArray` 的调用真的在 replacement 体内（不是只调了 orig 就返回了，也不是调用被条件挡住了）。
   - (b) sid 是不是 nil——`updateMessages:` 里取 `currentSessionModel.roomID` 时 currentSessionModel 是不是 nil；`addMessages:` / `p_insertForMessages:` 里取 `session_common_status` 时是不是 nil/空串。如果 sid 取不到就导致整条被跳过，改成：sid 取不到时用消息自带的会话标识兜底，实在没有也先用 msgId 单独存下来（宁可 key 粗一点，也别一条都不存）；复检查库时用同一个 sid 规则。
   - (c) 内容字段是不是 nil——抓的时候读的消息内容（文本/图片 URL）是不是空的（比如这个时机 content 还没填好），导致“内容非空”那条过滤把所有消息都筛掉了。确认读的是哪个字段、这个时机有没有值；如果这个时机确实没值，改到有值的时机/字段抓。
   - (d) recallType 的判断是不是错了——确认抓的时候读到的 recallType 是不是 0（别把正常消息误判成撤回态筛掉）。
   - (e) 抓快照是不是被某个开关 gate 住了——确认 capture 路径没有去查某个默认 OFF 的开关（比如 switch_msg_heal 之类）；快照抓取不该被任何面板开关 gate。
   - (f) 快照字典是不是只有一个实例——确认抓和复检读写的是同一个字典（别出现抓进一个字典、复检读另一个空字典的情况）。
2. **加诊断日志**：每个 capture replacement 入口记一行，带原始值：`[Snap] 抓入口 <方法名> sid=<sid或nil> msgId=<id> recallType=<n> 内容长度=<n> 存入=<是/否 原因>`。全量抓时每条都记原因太吵就记汇总：列表条数、跳过条数、跳过原因分布（sid空×n / 内容空×n / recallType非0×n / 其他×n）。这样下次测试一眼就能看出是哪条过滤在挡。
3. **复检完成日志**：库空时也记一行 `[Snap] 复检完成 检查=0条 发现撤回=0条 耗时=<ms>ms`（别提前返回跳过完成日志）。
4. 新加的方法先在 `/root/blued/objc_meta.txt` 里核对类型编码再写 replacement，别用默认模板。
5. 编全量版：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
6. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-antirecall6.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-antirecall6.tar').extractall('/tmp/bh-antirecall6', filter='data')"
ls -l /tmp/bh-antirecall6/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
7. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-014-snapshot-capture-fix.md` 并推到仓库，内容包括：
- 根因是哪一条（上面 (a)–(f) 中的哪一个，贴出定位证据：比如抓入口日志、sid/content/recallType 的实测值）。
- 改了什么（怎么修的、改了哪几行逻辑）。
- 诊断日志的格式和触发点。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（现在是多少条，新增了几条）。
