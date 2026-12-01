# 任务 016 — -34 进聊天就卡死/闪退：合并进来的抓取调用没有 [Snap] 输出，且主线程在进聊天时堵死

## 背景：-34 真机测试日志的分析结论

用户用 -34 测完发来日志 `hush-d17acab6.log`（2026-12-02 00:34:38–00:34:40，
共 682 行，48,956 字节，只有 2 秒），逐行查过：

1. **手机上跑的确实是 -34**：`BluedHush 5.19.4 (rebuild) loaded`；
   `[AntiRecall] 安装完成：119/119 条`；
   `[AntiRecall] 快照版防撤回已初始化（复用 119 条钩子，不另装）`（这行是 -34 新的，
   -33 是“快照版防撤回已安装”）。
2. **进聊天了**：`BDMessageViewController_viewDidLoad` ×1、`viewWillAppear:` ×1、
   `GJIMSessionService_addMessages_` ×1（日志第 495 行）、
   `BDMessageViewController_updateMessages_updateType_` ×1（第 610 行）、
   `setContent` ×41（历史消息加载）。`setupData` 的 [Call] 是 0 行——
   消息 cell 还没渲染到。
3. **日志在 00:34:40 戛然而止**：最后是连续的 `GJIMMessageModel_msgExtra` [Call]
   洪水（全日志 69 次）+ `setMessages:` ×2 + `is_prohibit_chat_screenshot`，
   然后断掉。5 秒复检定时器一次都没触发（初始化在 :38，第一次该在 :43；
   用户 00:36 拉日志，中间 2 分钟没有任何定时器行）——主线程堵死或进程已死。
4. **用户症状**：第一次进聊天卡死，一会后闪退；第二次点进去卡死但不闪退。
   卡死后闪退符合 iOS 看门狗杀掉主线程长期阻塞的进程；第二次没闪退是还堵着。
5. **最关键的异常：[Snap] 输出还是 0 行**——`抓入口` 0、`全量抓快照` 0、
   `快照已存` 0、`复检开始/完成` 0。`[Snap]` 全日志只有初始化那 1 行。
   宿主 replacement 明明跑了（addMessages:、updateMessages: 的 [Call] 行都在），
   合并进去的抓取调用却一行日志都没打出。
6. **对照**：-33（同样的 119 条钩子，快照是死的）跑了 46 秒不卡不闪。
   -34 唯一的功能变化就是合并进来的抓取调用（+ setupData 里的角标调用，
   但 setupData 一次都没跑到）。所以卡死的首要嫌疑就是合并进来的代码。

## 做

1. **读源码，先定位两个问题，不要猜**：
   - 读 `HushAntiRecall.m` 里 4 个 replacement 的实际函数体：
     `HushRepl_GJIMSessionService_addMessages_`、
     `HushRepl_GJIMDBService_p_insertForMessages_`、
     `HushRepl_BDMessageViewController_receiveNewMessage_`、
     `HushRepl_BDMessageViewController_updateMessages_updateType_`，
     看抓取调用到底写在什么位置：是不是写在 `return` 之后（死代码）？
     是不是包在某个不执行的条件分支里？是不是在 orig 之前？
     再读 `HushSnapCaptureArray`、`HushSnapDiagEntry`、
     `HushSnapCaptureMessageReason`、`HushSnapApplyBadge` 的实现。
   - 回答两个问题：(a) 为什么宿主 replacement 跑了，抓取调用却一行 [Snap]
     都不打（位置？条件？提前 return？）；(b) `HushSnapCaptureArray` 里有什么
     能在进聊天时堵住主线程（主线程上遍历全量历史消息？每条消息做重操作？
     调了会被钩子重入的方法？锁？DB 调用？）。注意：进聊天时
     updateMessages: 拿到的是全量历史（可能几百条），不是一两条新消息。
2. **修**：
   - (a) 抓取调用必须放在 orig 之后、任何 return 之前，保证每次都跑到。
   - (b) **抓取一律不许在主线程做**：replacement 里只把数组引用/消息 ID
     交给快照串行队列就立即返回，队列里再做抓取 + 打日志。主线程只负责
     把任务投递出去。
   - (c) 加判别日志：每个 replacement 里抓取调用**之前**一行
     `[Snap] 将调 capture <方法名>`；`HushSnapCaptureArray` /
     `HushSnapDiagEntry` 的第一行 `[Snap] capture 已进 <函数名>`。
     下次测试能分清“没调到”和“调到了但卡住”。
   - (d) `[Snap] 抓入口` 日志放在每条消息处理的最开始、任何条件判断之前。
   - (e) `HushSnapApplyBadge`（setupData 里）核对一次：不能重入 layout、
     不能在 cell 渲染路径上做重操作；有疑问就先只记日志不加角标视图。
3. 编全量版（同任务 015 的命令），解包、把新编的 `.deb` 和解出来的
   `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/`
   推上来（只留最新一个，旧的删掉）。

## 回（results/task-016-freeze-diagnosis.md）

- 两个问题的答案：抓取调用为什么 0 输出（贴出相关代码行/位置）；
  主线程堵死的原因是什么（贴出堵点的代码）。
- 修法：调用位置、线程模型（主线程只投递、队列里抓取）、判别日志。
- 编包结果（deb 文件名、dylib 字节数、沙盒路径）；失败贴最后 20 行。
- 119 条未注释安装调用数；快照独立安装数（应为 0）。
- 下次真机测试判据（按顺序）：进聊天**不卡死**；日志出现
  `[Snap] 将调 capture` / `[Snap] capture 已进` / `[Snap] 抓入口`，
  且库中条数 > 0；然后才测撤回。如果进聊天还卡死，直接停，把日志发回，
  不要再测撤回。

## 项目规则（逐条确认，见任务 015）

1. 每个新 replacement 第一行先记入口日志；本轮新增的判别日志也一样。
2. 先证明代码在跑再推理逻辑；入口日志为 0 时只查安装/调用位置，不改函数体。
3. 同一方法只装一套钩子；不新增安装。
4. 同一修法最多两轮；本轮是换思路（从“合并调用”换成“查调用位置 + 移出主线程”）。
5. 新 replacement 写前核对类型编码；本轮不新增 replacement。
