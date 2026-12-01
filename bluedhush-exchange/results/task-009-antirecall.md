# 任务 009 — 防撤回开关开了也不生效，查原因结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 防撤回 5 处真实行为（原始代码）

5 处都读 `switch_anti_recall`，都在 `Modules/HushAntiRecall.m`：

1. `GJIMMessageModel isSuperRecallTip`（第 889 行附近）

```
if ([[HushConfig shared] isEnabled:@"switch_anti_recall"]) return NO;
return orig_GJIMMessageModel_isSuperRecallTip(self, _cmd);
```

2. `GJIMMessageModel recallType`（第 915 行附近）

```
if ([[HushConfig shared] isEnabled:@"switch_anti_recall"]) return 0;
return orig_GJIMMessageModel_recallType(self, _cmd);
```

3. `GJIMMessageModel setIsSuperRecallTip:`（第 932 行附近）

```
if ([[HushConfig shared] isEnabled:@"switch_anti_recall"]) value = NO;
orig_GJIMMessageModel_setIsSuperRecallTip_(self, _cmd, value);
```

4. `GJIMMessageModel setRecallType:`（第 941 行附近）

```
if ([[HushConfig shared] isEnabled:@"switch_anti_recall"] && value != 0) {
    [HushLogger log:@"[Chat] 已拦截撤回标记写入 recallType=%ld（防撤回）", (long)value];
    return;
}
orig_GJIMMessageModel_setRecallType_(self, _cmd, value);
```

5. `GJIMMessageService deleteMessage:`（第 962 行附近）

```
if ([[HushConfig shared] isEnabled:@"switch_anti_recall"]) {
    id msgId = HushAntiRecallKeyValue(message, @"msgId");
    if (!msgId) msgId = HushAntiRecallKeyValue(message, @"messageId");
    ...
    if (lookupFn(self, lookup, [msgId unsignedLongLongValue])) {
        [HushLogger log:@"[Chat] 已拦截撤回（拒绝删除原消息） msgId=%llu", ...];
        return;
    }
}
orig_GJIMMessageService_deleteMessage_(self, _cmd, message);
```

覆盖范围：只改「超量召回提示 / recallType 标记 / 本地消息删除」这几步；没有删 UI、没有改撤回文案本身。

`switch_msg_heal` / `switch_deleted_mark` 核对结果：只在 `HushKeys.m`、`HushDefaults.inc`、`HushSettingsRows.inc` 里定义（默认都是 0），`HushAntiRecall.m` 里没有任何 `isEnabled:@"switch_msg_heal"` 或 `isEnabled:@"switch_deleted_mark"` 读取，也没有对应替换函数。这两个开关当前是空壳，不影响防撤回。

## 2. 撤回真实路径判定

从方法名和工程现有 hook 看，7.50.3 的一条撤回链路大致是：

1. 服务端推送进 `BDChatMessageManager didReceiveGRPCStreamMessage:`（新总入口；旧 `parseChatgRPCMsgPack:` / `parseSyncgRPCMsgPack:` 已无）。
2. 经 `GJIMSessionService p_handlePushPackage:` 进消息层。
3. 库层删除：`GJIMDBService p_deleteMessageForSession:msgId:msgLocalId:` 或 `p_deleteTempMessageForSession:msgId:msgLocalId:` 执行 DB 删除。
4. 消息层删除：`GJIMMessageService deleteMessage:`。
5. UI 刷新：`BDMessageViewController updateMessages:updateType:` / `didReceivePhotoRevoke:`。

我们覆盖的是第 4 步（`GJIMMessageService deleteMessage:`）和第 3/5 步涉及的几个模型标记（isSuperRecallTip / recallType / setRecallType / setIsSuperRecallTip）。

漏掉的关键段：`GJIMDBService p_deleteMessageForSession:msgId:msgLocalId:` 和 `p_deleteTempMessageForSession:msgId:msgLocalId:` 虽然装了 hook，但替换函数还是透传 + TODO：

```
// TODO: DB 层方法（原 gji_ 改名）；防撤回的删除拦截在 GJIMMessageService deleteMessage: 层已做，本层先透传。
orig_GJIMDBService_p_deleteMessageForSession_msgId_msgLocalId_(self, _cmd, a0, a1, a2);
```

`BDChatMessageManager didReceiveGRPCStreamMessage:` 也是透传 + TODO：

```
// TODO: 旧 parseChatgRPCMsgPack:/parseSyncgRPCMsgPack: 的总入口（涉防撤回/闪照/时间戳/后悔药/截屏多路处理）；新入口的行为映射待逐行反编译确认。
orig_BDChatMessageManager_didReceiveGRPCStreamMessage_(self, _cmd, a0);
```

判定：如果宿主实际走 DB 层 `p_deleteMessageForSession:` 直接删库，不去走 `GJIMMessageService deleteMessage:`，我们的唯一删除拦截就不会触发，消息内容照样没——这正好解释“开关开了也不生效”。模型标记那 4 处只能改展示标记，救不了已经被 DB 删掉的内容。

## 3. 本次加的日志

5 处替换函数入口都加：

```
[HushLogger log:@"[AntiRecall] <方法名> called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
```

`explicit` 读 `hush_explicit_switch_anti_recall`，确认面板是否把显式标记写上了。

决定拦截 / 放行都打：

```
[HushLogger log:@"[AntiRecall] blocked, skip orig"];
[HushLogger log:@"[AntiRecall] pass, call orig"];
```

`setIsSuperRecallTip` 的强制改值打：

```
[HushLogger log:@"[AntiRecall] blocked, force value=NO"];
```

`setRecallType` / `deleteMessage` 的拦截分支分别打 `blocked, skip orig (recallType=%ld)` / `blocked, skip orig (deleteMessage)`。

实际日志行（原样）：

```
891:    [HushLogger log:@"[AntiRecall] isSuperRecallTip called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
892:    if (anti) { [HushLogger log:@"[AntiRecall] blocked, skip orig"]; return NO; }
893:    [HushLogger log:@"[AntiRecall] pass, call orig"];
921:    [HushLogger log:@"[AntiRecall] recallType called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
941:    [HushLogger log:@"[AntiRecall] setIsSuperRecallTip called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
953:    [HushLogger log:@"[AntiRecall] setRecallType called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
977:    [HushLogger log:@"[AntiRecall] deleteMessage called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
```

## 4. 面板开关回调核对

`HushSettingsPanel.m` 的 `switchChanged:forKey:to:`：

```
- (void)switchChanged:(UISwitch *)sw forKey:(NSString *)key to:(BOOL)on {
    if (on && HushKeyNeedsActivation(key) && ![HushLicense isActivated]) { ... return; }
    [[HushConfig shared] setEnabled:on forKey:key];
    ...
    [HushLogger log:@"[Panel] %@ -> %@", key, on ? @"ON" : @"OFF"];
}
```

确认调了 `setEnabled:forKey:`。任务 008 修改后 `setEnabled:forKey:` 会写 `hush_explicit_<key>`：

```
[self.defaults setBool:YES forKey:HushExplicitKey(key)];
[self.defaults setBool:enabled forKey:key];
```

所以 `switch_anti_recall` 打开后 `hush_explicit_switch_anti_recall` 会写上。本次日志的 `explicit=%d` 就是真机确认点：`switch_anti_recall=1 explicit=1` 才算开关真的生效。

## 5. 编包

结果：**成功**。最后几行原样输出：

```
6 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-29+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-29+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 796
-rwxr-xr-x 1 root root 810528 Dec  1 17:07 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 17:07 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-29+debug_iphoneos-arm64.deb`
- dylib 字节数：**810528**
- dylib 完整路径：`/tmp/bh-antirecall/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 6. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-29+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 7. 未注释安装调用数

```
live hooks: 118
```

全量 118 条钩子未动。
