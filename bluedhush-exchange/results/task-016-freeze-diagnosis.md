# 任务 016 — -34 进聊天卡死/闪退：抓取调用 0 输出 + 主线程堵死（修复结果）

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 两个问题的答案

### (a) 为什么宿主 replacement 跑了，抓取调用却一行 [Snap] 都不打

读源码：抓取调用**位置是对的**——在 `orig_...()` 之后、函数末尾，不在 return 之后、不在死分支里。所以不是「没调到」，而是**调到了但卡在里面、日志没来得及打出来**（`HushSnapDiagEntry` 的最后一行 log 在整条消息处理完才打，处理中途就堵死了）。

根因在 `HushSnapKV` 的实现：它用 `performSelector` 走动态 getter（`get<Key>` / `is<Key>` / `_<key>` / `<key>`）。而消息模型的这些 getter（`msgId` / `content` / `msgExtra` / `image` 等）**本身在 119 条里也被 hook 了**——在 replacement 里同步调 `HushSnapKV` → 重入被 hook 的 getter → 触发更多 `[Call]` 洪水（日志里 `GJIMMessageModel_msgExtra` 69 次、`setContent` 41 次就是这个），甚至递归。日志在 `msgExtra` 洪水后戛然而止，就是主线程在这个重入链里堵死。

### (b) 主线程堵死的原因

`HushRepl_BDMessageViewController_updateMessages_updateType_` 在**主线程**同步调 `HushSnapCaptureArray(a0, sid)`。进聊天时 `updateMessages:` 拿到的是**全量历史消息**（几百条），`HushSnapCaptureArray` 在主线程 `for` 遍历每条消息，每条调 `HushSnapCaptureMessageReason`，里面多次 `HushSnapKV`（performSelector 重入被 hook 的 getter）。几百条 × 多次重入调用 = 主线程长时间阻塞 → iOS 看门狗杀掉进程（第一次闪退）；第二次还堵着（不闪退但卡死）。5 秒复检定时器一次没触发，也印证主线程 runloop 被堵死。

## 2. 修法

1. **HushSnapKV 改用 KVC 直取**（`valueForKey:` / `valueForKey:@"_key"`），不再 `performSelector`——避免重入被 hook 的 getter。这是堵死的根因修复。
2. **抓取一律移出主线程**：新增 `HushSnapCaptureArrayAsync` / `HushSnapDiagArrayAsync`，主线程只把数组 `copy` + sid `copy` 投递到快照串行队列 `sRecheckQueue` 就立即返回；队列里再做抓取 + 打日志。4 个 replacement 全部改用 Async 版本：
   - `addMessages:` → `HushSnapDiagArrayAsync("addMessages:", a0, nil)`
   - `p_insertForMessages:` → `HushSnapDiagArrayAsync("insertForMessages:", a0, nil)`
   - `receiveNewMessage:` → `HushSnapDiagArrayAsync("receiveNewMessage:", a0, _sid)`
   - `updateMessages:updateType:` → `HushSnapCaptureArrayAsync(a0, _sid)`
3. **判别日志**：
   - 每个 replacement 里抓取调用**之前**：`[Snap] 将调 capture <方法名>`
   - Async 队列入口：`[Snap] capture 已进 CaptureArrayAsync 列表=<n>条` / `[Snap] capture 已进 DiagArrayAsync <方法名> 列表=<n>条`
   - 每条消息处理最开始（任何条件判断前）：`[Snap] 抓入口 <方法名> sid=... msgId=... recallType=... 内容长度=... 存入=...`
4. **HushSnapApplyBadge 降级为只记日志**：本轮不在 cell 渲染路径加视图，只 `[Snap] 角标命中 msgId=<id>（本轮仅记日志，未加视图）`，避免重入 layout / 渲染路径重操作。

## 3. 编包

结果：**成功**。关键行原样输出：

```
==> Compiling HushAntiRecallSnapshot.m (arm64)…
==> Compiling Modules/HushAntiRecall.m (arm64)…
==> Linking tweak BluedHush (arm64)…
==> Signing BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-35+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-35+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 844
-rwxr-xr-x 1 root root 856432 Dec  2 01:01 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  2 01:01 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-35+debug_iphoneos-arm64.deb`
- dylib 字节数：**856432**
- dylib 完整路径：`/tmp/bh-antirecall8/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall8/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

判别日志字符串已确认编入 dylib（UTF-16LE）：`将调 capture` / `capture 已进` / `抓入口` / `角标命中` 全部 True。

## 4. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-35+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 5. 计数

- 119 条未注释安装调用数：**119**（未动）
- 快照独立安装数：**0**（`grep -c "HushPatch hookClass" HushAntiRecallSnapshot.m` = 0）

## 6. 下次真机测试判据（按顺序）

1. 进聊天**不卡死**（主线程不再被堵）。
2. 日志出现 `[Snap] 将调 capture` / `[Snap] capture 已进` / `[Snap] 抓入口`，且库中条数 > 0。
3. 然后才测撤回。
4. **如果进聊天还卡死，直接停，把日志发回，不要再测撤回。**

## 7. 项目规则逐条确认

1. ✅ 新增判别日志都在抓取调用第一行/之前。
2. ✅ 先证明代码在跑——本轮定位到「调到了但卡死」，根因在 HushSnapKV 的重入 + 主线程全量遍历，改的是调用位置（移出主线程）和取值方式（KVC），不是无脑改函数体。
3. ✅ 同一方法只装一套钩子——快照独立安装 0，全部并入 119 条 replacement。
4. ✅ 同一修法最多两轮——本轮换思路（从「合并调用」换成「查调用位置 + 移出主线程 + KVC 防重入」）。
5. ✅ 未新增 replacement，不涉及新 selector 签名。
