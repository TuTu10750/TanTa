# 任务 014 — 快照根本没存下来：抓快照那一步是坏的（修复结果）

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。只改 `HushAntiRecallSnapshot.m`，HushAntiRecall.m 的 119 条拦截钩子没动，复检/还原/刷新/定时器逻辑没动。

## 1. 根因定位（按 (a)–(f) 逐条查）

对照 -32 日志（12 次复检全 `库中条数=0`、`快照已存` 0 行、`全量抓快照` 0 行）逐条排查：

- **(a) capture 调用在不在 replacement 体内**：在。四个 replacement 都调了 `HushSnapCaptureMessage` / `HushSnapCaptureArray`。排除。
- **(b) sid 是不是 nil → 命中，主因**：
  - `addMessages:` / `p_insertForMessages:` 里原来写的是 `if ([scs isKindOfClass:[NSString class]] && [scs length] > 0) { HushSnapCaptureMessage(...) }`——`session_common_status` 取不到就**整条跳过**，一条不存。
  - `updateMessages:` 里原来 `if (![sid isKindOfClass:[NSString class]] || [sid length] == 0) return;`——`currentSessionModel.roomID` 取不到就**整个全量抓直接 return**，这是补快照主力，它一退就全空。
  - `receiveNewMessage:` 里 sid 为 nil 时 `HushSnapCaptureMessage` 第一行 `if (!msg || sid.length == 0) return;` 也直接跳过。
  - 结论：`currentSessionModel` 在打开聊天早期是 nil、`session_common_status` 也常为空，导致所有抓取被 sid 空挡掉，库一直 0 条。
- **(c) 内容字段空**：也是隐患。图片消息 `content` 常为空（图片走 `image`/`destroyUrl`），原来 `if (!content || 空) return;` 会把图片消息全筛掉。已一并修（见下）。
- **(d) recallType 误判**：读的是 `recallType`，正常消息为 0，没问题。排除。
- **(e) 被开关 gate**：capture 路径只 gate 了 `switch_anti_recall`（这是防撤回总开关，开着的），没查 `switch_msg_heal` 之类默认 OFF 的开关。排除。
- **(f) 字典实例**：抓和复检读写同一个 `sSnapshot` 静态字典。排除。

**根因 = (b) sid 取不到导致整条/整批被跳过（主因）+ (c) 图片消息内容字段为空被筛掉（次因）。**

## 2. 改了什么

1. **sid 取不到不再跳过**：`HushSnapCaptureMessageReason` 里 sid 为 nil 时用 `"?"` 占位，宁可 key 粗一点也存下来；复检查库时用同一个 `useSid`（存进 entry 的 `sid` 字段）。四个 replacement 都去掉了「sid 非空才抓」的 gate，sid 取不到就传 nil。
2. **内容兜底**：`content` 为空时依次兜底读 `image`（NSString）、`destroyUrl`（NSString），都不空才判「内容空」跳过。图片消息不再被误筛。
3. **拆分函数**：新增 `HushSnapCaptureMessageReason(msg, sid, &reason)` 返回是否存入 + 跳过原因；`HushSnapCaptureMessage` 变成它的薄包装。新增 `HushSnapDiagEntry(method, msg, sid)` 记抓入口原始值。
4. **复检完成日志**：库空时也记 `[Snap] 复检完成 检查=0条 发现撤回=0条 耗时=<ms>ms`，不再提前 return 跳过完成行。

## 3. 诊断日志格式与触发点

- 抓入口（addMessages: / insertForMessages: / receiveNewMessage: 每条）：
  `[Snap] 抓入口 <方法名> sid=<sid或nil> msgId=<id> recallType=<n> 内容长度=<n> 存入=<是/否(原因)>`
- 全量抓（updateMessages: 整批）汇总：
  `[Snap] 全量抓快照 sid=<sid或nil> 列表=<n>条 存入=<n> 新增=<n> 库中条数=<n> 跳过(内容空=<n> recallType非0=<n> 其他=<n>)`
- 单条存成功：`[Snap] 快照已存 sid=<sid> msgId=<id> 库中条数=<n>`（保留）
- 复检：`[Snap] 复检开始 库中条数=<n>` / `[Snap] 复检完成 检查=<n>条 发现撤回=<n>条 耗时=<ms>ms`（库空也记）

## 4. 编包

结果：**成功**。关键行原样输出：

```
==> Compiling HushAntiRecallSnapshot.m (arm64)…
HushAntiRecallSnapshot.m:133:16: warning: unused variable 'sidEmpty' [-Wunused-variable]
==> Linking tweak BluedHush (arm64)…
==> Signing BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-33+debug_iphoneos-arm64.deb'
```

（仅一个无害的 unused variable 警告，不影响功能。）

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-33+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 844
-rwxr-xr-x 1 root root 858912 Dec  1 22:11 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 22:11 BluedHush.plist
```

诊断日志字符串已确认编入 dylib（UTF-16LE）：

```
[Snap] 抓入口 True
[Snap] 全量抓快照 True
[Snap] 复检完成 检查=0条 True
内容空 True
```

- deb 文件名：`com.hush.bluedhush_5.19.4-33+debug_iphoneos-arm64.deb`
- dylib 字节数：**858912**
- dylib 完整路径：`/tmp/bh-antirecall6/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall6/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 5. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-33+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 6. 未注释安装调用数

```
live hooks: 119
```

HushAntiRecall.m 的 119 条拦截钩子未动；快照模块 5 个钩子独立安装，本轮未新增钩子（只修抓取逻辑 + 加诊断日志）。
