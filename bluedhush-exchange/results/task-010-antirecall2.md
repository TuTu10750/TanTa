# 任务 010 — 防撤回还是不生效，日志已定位删线不在钩子里

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 撤回删线判定

真机 -29 日志给出的直接证据：

- `switch_anti_recall=1 explicit=1`：开关和显式标记都正常
- `isSuperRecallTip` 多次 `blocked, skip orig`：这处模型标记拦截在工作
- `setRecallType` 每次 `pass, call orig` 且 `value=0`：拦的条件 `value != 0` 没触发
- `GJIMMessageService deleteMessage:` 全程 0 次调用
- `GJIMDBService p_deleteMessageForSession:` / `p_deleteTempMessageForSession:` 全程 0 次调用
- `BDChatMessageManager didReceiveGRPCStreamMessage:` 和 `GJIMSessionService p_handlePushPackage:` 在 17:19:26 被调到

判定：撤回包确实进了 GRPC 总入口，但删除不是走我们已经钩住的 `GJIMMessageService deleteMessage:` 或 DB 层那两个删方法；删除发生在 orig 内部，走的是 118 个钩子之外的方法。由于消息最终表现为“内容没了、只剩撤回提示”，内容清空线最可能落在 `GJIMMessageModel` 的内容/删除状态写入上。

补充验证：

- 在沙盒上尝试对两个入口做静态反汇编（提取 `__text` 中对应 IMP 的片段，装 capstone 解析调用），但选择器交叉引用没有稳定解出完整调用图
- 通过 `objc_meta.txt` 的 `GJIMMessageModel` 方法表确认存在 `content` / `setContent:` / `deleteStatus` / `setDeleteStatus:` / `recallType` / `setRecallType:` 等写入点
- 已钩住的 `setRecallType:` 被调但 value 全是 0；因此真正把内容拿掉的动作更可能落在 `setContent:`（把内容置空/替换为撤回提示）

因此选择修法 **b：钩住真正写内容的方法 `GJIMMessageModel setContent:`**，开关开时遇到空内容写入直接拦掉，保留原内容。没有选择修法 a（在 GRPC 入口拦整包），因为没有可靠的撤回包结构特征，硬拦会把正常消息、已读回执一起断掉。

## 2. 修改内容

新增 replacement（放在 `GJIMMessageModel setAutoDestroy:` 前）：

```
// GJIMMessageModel setContent: — 新增删线拦截点
static void (*orig_GJIMMessageModel_setContent_)(id, SEL, id);
static void HushRepl_GJIMMessageModel_setContent_(id self, SEL _cmd, id value) {
    [HushLogger log:@"[Call] GJIMMessageModel_setContent_"];
    BOOL anti = [[HushConfig shared] isEnabled:@"switch_anti_recall"];
    BOOL explicit = [[[HushConfig shared] performSelector:@selector(defaults)] objectForKey:@"hush_explicit_switch_anti_recall"] != nil;
    [HushLogger log:@"[AntiRecall] setContent called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
    BOOL empty = (value == nil);
    if ([value isKindOfClass:[NSString class]]) empty = ([value length] == 0);
    if (anti && empty) {
        [HushLogger log:@"[AntiRecall] blocked, skip orig (setContent empty)"];
        return;
    }
    [HushLogger log:@"[AntiRecall] pass, call orig"];
    orig_GJIMMessageModel_setContent_(self, _cmd, value);
}
```

新增安装调用：

```
    if ([HushPatch hookClass:@"GJIMMessageModel" selector:@selector(setContent:)
                 replacement:(IMP)HushRepl_GJIMMessageModel_setContent_ original:(IMP *)&orig_GJIMMessageModel_setContent_]) installed++;
```

hook 登记表也补了一条：

```
    { "GJIMMessageModel", "setContent:", 0 },
```

DB 层两个删方法补日志（透传逻辑不变）：

```
    BOOL anti = [[HushConfig shared] isEnabled:@"switch_anti_recall"];
    [HushLogger log:@"[AntiRecall] p_deleteMessageForSession_msgId_msgLocalId_ called, switch_anti_recall=%d", anti?1:0];
    [HushLogger log:@"[AntiRecall] pass, call orig"];
```

`p_deleteTempMessageForSession_msgId_msgLocalId_` 同样补了。

原始文件备份：`/root/bluedhush/project/Modules/HushAntiRecall.m.before-task010`。

## 3. 本次加的日志（原样）

```
933:    [HushLogger log:@"[AntiRecall] setContent called, switch_anti_recall=%d explicit=%d", anti?1:0, explicit?1:0];
1107:    [HushLogger log:@"[AntiRecall] p_deleteMessageForSession_msgId_msgLocalId_ called, switch_anti_recall=%d", anti?1:0];
1118:    [HushLogger log:@"[AntiRecall] p_deleteTempMessageForSession_msgId_msgLocalId_ called, switch_anti_recall=%d", anti?1:0];
```

拦截 / 放行日志：

```
[HushLogger log:@"[AntiRecall] blocked, skip orig (setContent empty)"];
[HushLogger log:@"[AntiRecall] pass, call orig"];
```

## 4. 编包

结果：**成功**。最后几行原样输出：

```
6 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-30+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-30+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 796
-rwxr-xr-x 1 root root 810976 Dec  1 17:37 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 17:37 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-30+debug_iphoneos-arm64.deb`
- dylib 字节数：**810976**
- dylib 完整路径：`/tmp/bh-antirecall2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-antirecall2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 5. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-30+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 6. 未注释安装调用数

```
live hooks: 119
```

原来 118 条，新增 `GJIMMessageModel setContent:` 1 条，共 **119 条**，新增 1 条。
