# 任务 007 — 悬浮球 inject 加日志定位结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 加的日志行

`HushFloatBall.m` 新增 `#import "HushLogger.h"`，`inject` 全流程日志：

```
HushFloatBall.m:85:    [HushLogger log:@"[FloatBall] inject called, sBall=%p", sBall];
HushFloatBall.m:87:        [HushLogger log:@"[FloatBall] already added, skip"];
HushFloatBall.m:91:    [HushLogger log:@"[FloatBall] float_ball enabled=%d", enabled ? 1 : 0];
HushFloatBall.m:94:    [HushLogger log:@"[FloatBall] keyWindow=%p hidden=%d w=%f", win, win.hidden, win.bounds.size.width];
HushFloatBall.m:95:    [HushLogger log:@"[FloatBall] windows count=%lu", (unsigned long)[UIApplication sharedApplication].windows.count];
HushFloatBall.m:107:        [HushLogger log:@"[FloatBall] fallback window=%p hidden=%d w=%f", fallback, fallback.hidden, fallback.bounds.size.width];
HushFloatBall.m:111:        [HushLogger log:@"[FloatBall] no valid window, observing keyWindow"];
HushFloatBall.m:118:                [HushLogger log:@"[FloatBall] keyWindow notification fired, retry inject"];
HushFloatBall.m:125:                [HushLogger log:@"[FloatBall] active notification fired, retry inject"];
HushFloatBall.m:140:    [HushLogger log:@"[FloatBall] ball added to window=%p frame=%@ zPosition=%f",
```

`Tweak.x` 的 `%ctor` 里调用 inject 前加了一行：

```
Tweak.x:49:        [HushLogger log:@"[FloatBall] ctor calling inject"];
```

`isEnabled:@"float_ball"` 已改成先存 `BOOL enabled` 再判断，日志会直接打出 0/1。默认开来自 `HushDefaults.inc`：

```
// 默认开的只有 3 个：float_ball、switch_stuck_send_heal、switch_version_spoof。
    @"float_ball": @(1),
```

`HushConfig` 读取逻辑在 `HushConfig.m`：`isEnabled` 先查 `_flagCache`，再读 `NSUserDefaults`，`registerDefaults` 把 136 项默认值注册进去。如果 `HushConfig shared` 初始化失败，`float_ball` 会读到 NO，inject 第一行日志就能看出来。

原始文件备份：`/root/bluedhush/project/HushFloatBall.m.before-task007`、`/root/bluedhush/project/Tweak.x.before-task007`。

## 2. 设置入口调查

工程里**没有真正实现设置页入口钩子**：

- `Modules/HushPurify.m` 的 `kHushPurifyHooks` 里登记了 `BDSettingViewController` 的 6 个方法：
  - `tableView:cellForRowAtIndexPath:` (0x142404)
  - `tableView:heightForRowAtIndexPath:` (0x14266c)
  - `viewDidAppear:` (0x161aa0)
  - `viewDidDisappear:` (0x16203c)
  - `viewDidLoad` (0x141418)
  - `viewWillAppear:` (0x161a74)
- 但 `HushInstallPurify` 里这些 hook 全部是 `TODO`，只 `pending++`，没有传入任何 replacement IMP：
  ```
  // TODO: 待实现替换函数后，把 NULL 换成对应 IMP 并传入 orig 槽位。
  (void)cls; (void)sel;
  pending++;
  ```
- 全仓库文档里没有找到“设置入口”相关实现说明。

结论：当前工程只有悬浮球入口（`onTap → [HushSettingsPanel open]`）；设置页里插入入口这件事，Hook 名单里有，但代码没实现。

## 3. 编包

结果：**成功**。最后几行原样输出：

```
==> Compiling Tweak.x (arm64)…
==> Compiling HushFloatBall.m (arm64)…
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-27+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-27+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 796
-rwxr-xr-x 1 root root 810144 Dec  1 16:39 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 16:39 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-27+debug_iphoneos-arm64.deb`
- dylib 字节数：**810144**
- dylib 完整路径：`/tmp/bh-floatball3/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-floatball3/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 4. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-27+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 5. 未注释安装调用数

```
live hooks: 118
```

全量 118 条钩子未动。
