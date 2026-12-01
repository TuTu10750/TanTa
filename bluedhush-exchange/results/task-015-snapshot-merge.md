# 任务 015 — 快照 replacement 从来没跑过：合并进 119 条钩子（结果）

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 证实：为什么装上了却不跑

读 `HushPatch.m` 的 `hookClass:selector:replacement:original:classMethod:` 实现，找到根因：

```
NSString *key = [self keyForClass:className selector:sel classMethod:isCM];
@synchronized (sHookLock) {
    if ([sHookedSet containsObject:key]) {
        [HushLogger log:@"OK(已装载)  %@ %@", className, NSStringFromSelector(sel)];
        return YES;                      // ← 已装过就直接返回，不调 MSHookMessageEx
    }
    [sHookedSet addObject:key];
}
IMP orig = method_getImplementation(m);
if (origOut) *origOut = orig;
MSHookMessageEx(cls, sel, replacement, origOut);   // ← 真正的安装在这里
```

- **机制**：119 条钩子和快照 5 个钩子**用的是同一套 `HushPatch` + `MSHookMessageEx`**。
- **安装顺序**：`%ctor` 里先 `HushInstallAntiRecall()`（119 条），后 `HushInstallAntiRecallSnapshot()`（快照 5 个）。
- **链断原因**：`HushPatch` 用 `sHookedSet` 按「类名+方法名」去重。快照要装的 `addMessages:` / `p_insertForMessages:` / `receiveNewMessage:` / `updateMessages:updateType:` / `setupData` 这 5 个方法，119 条那边**已经先装过了**，`sHookedSet` 里已有 key → 快照安装时命中 `if containsObject` 分支，直接 `return YES` 并打印 `OK(已装载)`，**`MSHookMessageEx` 根本没调**。
- **结论**：快照的 5 个 replacement 从未被挂上方法，永远不执行。安装照样返回成功、`OK(已装载)` 照样打印，但代码是死的。这解释了 -33 日志「方法被调 8 次、`[Snap] 抓入口` 0 行」——抓入口日志在快照 replacement 里，而 replacement 从没跑过。任务 014 的结论（函数跑了被 sid/内容筛掉）是错的。
- **装前/装后 IMP**：快照安装时 `method_getImplementation` 拿到的已是 119 条的 replacement IMP（因为 119 先装），快照再传自己的 replacement 给 `MSHookMessageEx` 前就被 `sHookedSet` 挡下了，所以方法 IMP 一直是 119 条那个，快照 IMP 从未写入。

## 2. 用的修法：首选（合并进 119 条 replacement）

- **删掉快照模块的 5 个独立安装**：`HushAntiRecallSnapshot.m` 里 `HushPatch hookClass:` 调用数从 5 → **0**；`HushInstallAntiRecallSnapshot` 改成只初始化字典 + 启动复检定时器，不再装任何钩子。
- **抓取调用并入 119 条已有的 replacement**（这些 replacement 本来就在跑，[Call] 为证）：
  - `HushRepl_GJIMSessionService_addMessages_`：orig 之后遍历数组调 `HushSnapDiagEntry("addMessages:", ...)`
  - `HushRepl_GJIMDBService_p_insertForMessages_`：orig 之后调 `HushSnapDiagEntry("insertForMessages:", ...)`
  - `HushRepl_BDMessageViewController_receiveNewMessage_`：orig 之后取 sid（currentSessionModel.roomID，兜底 session_common_status）调 `HushSnapDiagEntry("receiveNewMessage:", ...)`
  - `HushRepl_BDMessageViewController_updateMessages_updateType_`：orig 之后调 `HushSnapCaptureArray(a0, sid)`
  - `HushRepl_BDChatBasicCell_setupData`：orig 之后调 `HushSnapApplyBadge(self)`（角标）
- 复用已有的 `HushSnapCaptureMessageReason` / `HushSnapDiagEntry` / `HushSnapCaptureArray` / `HushSnapApplyBadge`，只换调用点。这些函数从 static 改为外部可见，新建 `HushAntiRecallSnapshot.h` 声明，`HushAntiRecall.m` import 它。
- `HushSnapKV` 也导出供 HushAntiRecall.m 取 sid 用。

## 3. 诊断日志（现在真的会跑）

- `[Snap] 抓入口 <方法名> sid=<sid或nil> msgId=<id> recallType=<n> 内容长度=<n> 存入=<是/否(原因)>`（addMessages: / insertForMessages: / receiveNewMessage: 每条）
- `[Snap] 全量抓快照 sid=<sid或nil> 列表=<n>条 存入=<n> 新增=<n> 库中条数=<n> 跳过(内容空=<n> recallType非0=<n> 其他=<n>)`（updateMessages: 整批）
- `[Snap] 快照已存 sid=<sid> msgId=<id> 库中条数=<n>`
- `[Snap] 复检开始/完成 ...`（库空也记）

## 4. 编包

结果：**成功**。关键行原样输出：

```
==> Compiling HushAntiRecallSnapshot.m (arm64)…
==> Compiling Modules/HushAntiRecall.m (arm64)…
==> Linking tweak BluedHush (arm64)…
==> Signing BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-34+debug_iphoneos-arm64.deb'
```

（编译中修了一个错误：`HushSnapKV` 原为 static，HushAntiRecall.m 调用报未声明 → 导出并加头声明后通过。剩一个无害 unused variable 警告。）

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-34+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 844
-rwxr-xr-x 1 root root 856960 Dec  1 22:58 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 22:58 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-34+debug_iphoneos-arm64.deb`
- dylib 字节数：**856960**
- dylib 完整路径：`/tmp/bh-antirecall7/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall7/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 5. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-34+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 6. 未注释安装调用数

```
live hooks: 119
```

119 条拦截钩子未动（快照抓取并入它们的 replacement 体内，不新增安装）。快照模块独立安装 0 个。

## 7. 下次真机测试判据

进聊天后日志里**必须先出现** `[Snap] 抓入口 updateMessages:updateType:`（或 addMessages:/receiveNewMessage:/insertForMessages:）和 `[Snap] 全量抓快照` / `[Snap] 快照已存`，且 `库中条数 > 0`，才轮到测撤回。**如果 `[Snap] 抓入口` 还是 0 行，直接停，不要再测撤回**——那说明合并调用也没跑，问题在别处。

## 8. 项目规则逐条确认

1. ✅ 每个新 replacement 第一行先记入口日志——本轮不新增 replacement，抓取调用点都在 orig 之后；诊断日志 `HushSnapDiagEntry` 在每条抓取前打原始值。
2. ✅ 先证明代码在跑再推理——本轮先证实「快照 replacement 从未执行」（sHookedSet 去重挡掉），根因在安装/链路，不在函数体；没有改抓取函数内部逻辑。
3. ✅ 同一方法只装一套钩子——已删掉快照的 5 个独立安装，全部并入 119 条已有 replacement。
4. ✅ 同一修法最多两轮——本轮是换思路（从「改函数体」换成「查安装链路 + 合并安装」），不是重复上一轮。
5. ✅ 新 replacement 写前核对类型编码——本轮未新增 replacement（复用现有），抓取调用不涉及新 selector 签名。
