# 任务 012 — 防撤回快照版（快照 + 复检 + 还原）结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. sid 取法

`objc_meta.txt` 核对结论：`GJIMChatSessionModel` 的 77 个属性里**没有** `token` / `sessionId` / `UID` 字段，会话身份字段是 `roomID`（NSString）；`GJIMMessageModel` 也没有 token 字段。`GJIMDBService p_messageWithToken:msgId:` 的 token 参数类型是 `@`（id，NSString），与 `GJIMChatSessionModel.roomID` 一致。

因此 **sid = 会话对象的 `roomID`（NSString）**，取法：

- `BDMessageViewController` 的 `currentSessionModel`（类型 `GJIMChatSessionModel`）→ `.roomID`，抓快照时（`receiveNewMessage:` / `updateMessages:updateType:`）会话对象就在手边，直接取；
- `GJIMSessionService addMessages:` / `GJIMDBService p_insertForMessages:` 拿不到会话对象，用消息自带的 `session_common_status`（NSString）兜底作 sid；
- 复检时 `p_messageWithToken:msgId:` 的 token 参数直接用同一个 sid 比对，不作快照 key 的主要来源。

快照 key = `sid|msgId`。

## 2. 快照库结构

- 文件：`HushAntiRecallSnapshot.m`（新模块，独立于 HushAntiRecall.m 的 119 条拦截钩子）
- 快照库：`NSMutableDictionary<NSString*, NSDictionary*>`，key = `"<sid>|<msgId>"`，value 存：`sid`、`msgId`、`type`、`content`、`fromId`、`fromName`、`sendTime`、`status`、`recallType`
- 只快照 `recallType == 0` 且内容非空的消息；撤回态、空内容不进快照
- 「已拦截撤回」集合：`NSMutableSet<NSString*>`，存同样的 key，用于角标

## 3. 抓快照钩子（只读不改）

| 方法 | 抄什么 |
|---|---|
| `GJIMSessionService addMessages:` | 先调 orig，再遍历数组，每条 recallType==0 且非空的消息抄一份（sid 用 session_common_status 兜底） |
| `GJIMDBService p_insertForMessages:` | 先调 orig，再遍历数组抄一份（同上兜底） |
| `BDMessageViewController receiveNewMessage:` | 先调 orig，sid 取 `currentSessionModel.roomID`，抄这一条 |
| `BDMessageViewController updateMessages:updateType:` | 先调 orig，sid 取 `currentSessionModel.roomID`，把整个列表 recallType==0 的消息全抄（补快照主力），并顺带触发一次后台复检 |

所有钩子都是先调 orig 再抄，不写库、不改消息，不影响原流程。

## 4. 复检

- 触发：`NSTimer` 每 **5 秒** 一次（对标原版「前台全量复检」）+ `updateMessages:updateType:` 顺带触发一次
- 队列：专用串行后台队列 `com.hush.antirecall.recheck`，主线程零 I/O
- 查库方法：`GJIMDBService p_messageWithToken:msgId:`（只读）
- 判定被撤回的条件（任一）：
  1. 库里查不到这行（返回 nil）
  2. 查到了但 `recallType != 0`
  3. 内容被清空（content 为 nil 或空串）
- 判定后记日志：`[AntiRecall] 发现撤回 sid=<sid> msgId=<id>`

## 5. 还原

- 判定被撤回后，从快照重建 `GJIMMessageModel`（setValue 填 content/msgId/type/fromId/fromName/sendTime/status/recallType=0），调 `GJIMDBService p_insertForMessages:`（传数组）写回数据库
- 同时把 key 记进「已拦截撤回」集合，避免重复还原
- 还原完记日志：`[AntiRecall] 已还原 sid=<sid> msgId=<id>`

## 6. 角标

做了。挂点：`BDChatBasicCell setupData`（先调 orig，再检查该 cell 的 messageModel 的 msgId 是否在「已拦截撤回」集合里）。命中就在 cell 左上角加一个 `UILabel`：文字「已拦截撤回」，字号 10，底色 `#407EFD`，白字，圆角 3。用 tag `0x4855524B` 防重复添加。角标失败不影响主流程（消息还原优先）。

## 7. 编包

结果：**成功**。最后几行原样输出：

```
4 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-31+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-31+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 824
-rwxr-xr-x 1 root root 839248 Dec  1 19:57 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 19:57 BluedHush.plist
```

快照模块符号已确认编入 dylib（`llvm-nm`）：

```
_HushInstallAntiRecallSnapshot
_HushRepl_snap_GJIMSessionService_addMessages_
_HushRepl_snap_GJIMDBService_p_insertForMessages_
_HushRepl_snap_BDMessageViewController_receiveNewMessage_
_HushRepl_snap_BDMessageViewController_updateMessages_updateType_
_HushRepl_snap_BDChatBasicCell_setupData
_HushSnapCaptureMessage / _HushSnapCaptureArray / _HushSnapRecheck / _HushSnapStartRecheck
```

- deb 文件名：`com.hush.bluedhush_5.19.4-31+debug_iphoneos-arm64.deb`
- dylib 字节数：**839248**
- dylib 完整路径：`/tmp/bh-antirecall4/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall4/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 8. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-31+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 9. 未注释安装调用数

```
live hooks: 119
```

原有 119 条拦截钩子一条没动；快照模块的 5 个钩子走独立的 `HushPatch hookClass:` 安装（不计入 HushAntiRecall.m 的 119 条统计），新增 5 条快照钩子。
