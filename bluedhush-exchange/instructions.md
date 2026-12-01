# 任务 015 — 快照 replacement 从来没跑过：-33 的抓入口日志是 0 行（先推翻任务 014 的结论，再修）

## 背景：-33 测试日志的分析结论（这次有决定性证据，任务 014 的结论是错的）

用户用 -33 测完发来日志 `hush-bdeed423.log`（2026-12-01 22:45:33–22:46:19，共 4465 行，46 秒），逐行查过：

1. **手机上跑的确实是 -33**：119/119 + 5 快照钩子 OK(已装载)，`[AntiRecall] 快照版防撤回已安装`；任务 014 加的“库空也记复检完成”生效了——9 次复检开始、9 次完成全记上了（-32 是 12 次开始 0 次完成）。
2. **4 个抓快照的方法被调了 8 次**：addMessages: ×3（:36、:51、:58）、updateMessages: ×3（:40、:51、:58）、receiveNewMessage: ×1（:51）、p_insertForMessages: ×1（:51）。22:45:51 有新消息到（receiveNewMessage: + addMessages: + p_insertForMessages: + updateMessages: 全触发，p_handlePushPackage: + initWithPushPackage: ×2）；22:45:58 有一次真撤回（didReceiveGRPCStreamMessage: → handleingGRPCPrivatePackage: → p_handlePushPackage: → initWithPushPackage: → updateMessage: → p_updateMessage: 写库 → addMessages: + updateMessages:）。
3. **但 `[Snap] 抓入口` = 0 行，快照已存 = 0，全量抓快照 = 0；9 次复检全是库中条数=0。**
4. 任务 014 加的抓入口日志应该在任何过滤（sid、内容、开关）之前打印，方法被调 8 次它却 0 次——**快照那 5 个 replacement 根本没被执行过**。任务 014 的结论（“函数跑了但被 sid/内容筛掉”）是错的。连续三轮（-31、-32、-33）改的都是“抓取函数内部逻辑”，改的全是永远不执行的代码。
5. 顺带：setRecallType 拦截 0 次（“已拦截撤回标记写入” 0 行），119 条里的拦截层在这次撤回链路上又是什么都没拦住——只作记录，本轮不动它。

## 第一性原理：为什么装上了却不跑

- 5 个快照钩子和 119 条钩子装在同一批方法上（addMessages:、p_insertForMessages:、receiveNewMessage:、updateMessages: 是重叠的）。如果两边用的安装机制不一样（比如一边 MSHookMessageEx、一边直接换 IMP），后装的会把先装的 replacement 整个顶掉，不走链——安装照样返回成功、OK(已装载) 照样打印，但被顶掉的代码永远不跑。
- [Call] 日志能打印（46 秒里 3313 行），证明 119 条那边的 replacement 是活的；快照这边 0 行，证明它被顶掉了（或从来没链上）。
- 所以这轮不准再改抓取函数内部。先证实、再修。

## 做（只做这三件事，不重跑任务 014 的 (a)–(f)，不动 119 条钩子的逻辑）

1. **证实**：读 `HushAntiRecallSnapshot.m` 的安装函数和 `HushPatch` 的实现，写清楚：快照 5 个钩子到底用什么机制装的、和 119 条是不是同一机制、%ctor 里谁先装谁后装。在每个快照 replacement 的第一行（任何判断、任何函数调用之前）加一行日志 `[Snap] 入口 <方法名>`；安装时记下每个方法装前/装后的 IMP（method_getImplementation），写进结果。
2. **修（按这个顺序，先试第一个；第一个因结构原因做不了才试第二个）**：
   - 首选：把抓快照改成在现有 119 条的 replacement 里顺手调——addMessages:、p_insertForMessages:、receiveNewMessage:、updateMessages: 这 4 个 replacement 本来就在跑（[Call] 为证），在里面 orig 之后调 `HushSnapCaptureMessage` / `HushSnapCaptureArray`。快照模块自己的 5 个独立安装全部删掉，不再装第二套钩子。复用已有的 `HushSnapCaptureMessageReason` / `HushSnapDiagEntry` 这些函数，只换调用点。
   - 备选：如果首选因结构原因做不了：快照钩子改成和 119 条完全相同的机制（HushPatch + MSHookMessageEx），并且在 119 条装完之后再装；装完立即校验 method_getImplementation == 快照 replacement 的 IMP，不等就报错停下、写进结果，不要硬编。
3. 编全量版：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
解包、把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回（results/task-015-snapshot-merge.md）

- 证实结果：快照钩子用的什么机制、安装顺序、装前/装后 IMP 对比，链断不断的结论。
- 用的哪个修法、改了哪几个 replacement、快照独立安装删没删。
- 编包结果（deb 文件名、dylib 字节数、沙盒路径）；失败贴最后 20 行。
- 119 条未注释安装调用数。
- 下次真机测试的判据：进聊天后日志里必须先出现 `[Snap] 入口 updateMessages:updateType:` 和 `[Snap] 快照已存` / `[Snap] 全量抓快照`，库中条数 > 0，才轮到测撤回；如果入口日志还是 0，直接停，不要再测撤回。

## 项目规则（以后每轮都遵守，在结果文件末尾逐条确认）

1. 每个新钩子/replacement 第一行先记入口日志，再写逻辑；没有入口日志的钩子不算装好。
2. 先证明代码在跑（入口日志出现），再推理它的逻辑；入口日志为 0 时，问题在安装/链路，永远不在函数体内，不准改函数体。
3. 同一个方法只装一套钩子；新行为一律写进已有的 replacement 里调函数，不另起一套安装。
4. 同一个修法最多试两轮，两轮没 observable 变化就换思路、换假设。
5. 新 replacement 写之前先在 `/root/blued/objc_meta.txt` 里核对类型编码。
