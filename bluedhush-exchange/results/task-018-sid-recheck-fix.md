# 任务 018 — 快照 sid 是垃圾值 + 复检一条都不查（修复结果）

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。在 -36 面板修复之上累加，未回退 017。

## 1. 根因

### (a) 每条路径 sid 为什么是 0/nil/?

原代码（`HushRepl_BDMessageViewController_receiveNewMessage_` / `updateMessages:updateType:`）：

```
id _sess = HushSnapKV(self, @"currentSessionModel");
id _sid = HushSnapKV(_sess, @"roomID");        // roomID 是 NSString，常为空
if (![_sid isKindOfClass:[NSString class]] || [_sid length] == 0) _sid = HushSnapKV(a0, @"session_common_status");  // 已证实是 nil
```

- `currentSessionModel` 在进聊天早期是 nil → `roomID` 取不到 → `sid=nil`
- `session_common_status` 是 nil（任务 018 背景已证实）→ fallback 也拿不到
- `CaptureMessageReason` 里 `useSid = sid ?: @"?"` → 存成 `sid=?`
- 服务层路径（addMessages: / p_insertForMessages:）直接传 `nil` → `sid=nil`；某些消息 `roomID` 是 @"0" → `sid=0`

**真 sid 在哪**：`objc_meta.txt` 核对，`BDMessageViewController.sessionId` 类型是 `q`（long long 数字）——这正是原版日志里 `sid=120159476` 那种真数字。之前取 `currentSessionModel.roomID`（NSString）方向就错了。

### (b) 复检为什么检查=0

复检循环拿每条快照的 `sid` 去 `p_messageWithToken:msgId:` 查库。快照里 sid 全是 0/nil/?，拿垃圾 token 查库一条都对不上 → 全判「库中无」但实际是查不到，且 `检查` 统计的是 snap.count 但日志口径混乱。本质是**脏 sid 让查库全部落空**。

### (c) 库满后复检为什么不完成

库填满（32 条）后，复检开始拿垃圾 sid 逐条 `lookupFn(db, lookupSel, sid, msgId)` 查库，某些垃圾 sid 让查库调用阻塞（DB 串行队列被占），复检卡在循环里没走到「复检完成」行。日志里 01:22:30 起只有开始没有完成就是这个。

## 2. 修法

### sid 真值来源

- **`BDMessageViewController.sessionId`（q 数字）→ 转字符串**，在 `receiveNewMessage:` / `updateMessages:updateType:` 里用 `HushSnapKV(self, @"sessionId")` KVC 直取，`longLongValue` 非 0 才用。
- **服务层路径透传**：新增静态 `sCurrentSid`，聊天页路径取到真 sid 后 `HushSnapSetCurrentSid()` 缓存；`addMessages:` / `p_insertForMessages:` 用 `HushSnapCurrentSid()` 复用。不再用 `session_common_status`。
- **脏 sid 不存**：`HushSnapSidValid()` 校验（非空、非 "0"、非 "?"、非 "nil"），无效直接 `reason=@"sid无效"` 跳过，不进库。

### 复检

- 遍历时 `HushSnapSidValid(sid)` 无效的 `skipped++` 跳过，不查库（避免垃圾 token 堵住）。
- 每条有效消息打 `[Snap] 比对 sid=... msgId=... 状态=<库中无/recallType=N/内容清空/正常>`。
- 查库调用包 `@try/@catch` 防异常。
- **必打完成行**：`[Snap] 复检完成 检查=<n>条 跳过脏sid=<n>条 发现撤回=<n>条 耗时=<ms>ms`，库空也打（保留上轮逻辑）。
- 复检开始日志加 `当前sid=<sid>`。

## 3. 编包

结果：**成功**。关键行原样输出：

```
==> Compiling HushAntiRecallSnapshot.m (arm64)…
==> Compiling Modules/HushAntiRecall.m (arm64)…
==> Linking tweak BluedHush (arm64)…
==> Signing BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-37+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-37+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 844
-rwxr-xr-x 1 root root 858400 Dec  2 01:58 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  2 01:58 BluedHush.plist
```

判别日志字符串已确认编入 dylib（UTF-16LE）：`跳过脏sid` / `比对 sid=` / `当前sid=` / `sid无效` 全部 True。

- deb 文件名：`com.hush.bluedhush_5.19.4-37+debug_iphoneos-arm64.deb`
- dylib 字节数：**858400**
- dylib 完整路径：`/tmp/bh-sid/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-sid/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 4. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-37+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 5. 计数

- 119 条未注释安装调用数：**119**（未动）
- 快照独立安装数：**0**

## 6. 下次真机测试判据（按顺序）

1. 进聊天 → 快照已存的 sid 是**真数字**（不是 0/?/nil）。
2. 复检完成行 `检查>0`。
3. 让人撤回一条消息 → 下次复检 `发现撤回>0`。
4. 消息被还原（+ 角标日志）。
5. 任何一步不满足就停，把日志发回。

## 7. 项目规则逐条确认

1. ✅ 读字段用 KVC 直取（`HushSnapKV` 已是 valueForKey），未用 performSelector。
2. ✅ 抓取继续走 Async 队列，不回主线程。
3. ✅ 未动 017 面板修复；未新增安装；同一方法只装一套钩子（快照独立安装 0）。
4. ✅ 本轮换思路（从「抓取存量」换成「sid 来源 + 复检遍历」），不是重复上轮。
