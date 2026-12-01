# 任务 005 — 悬浮球入口修复结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 原始代码关键点

Tweak.x 里 `%ctor` 调用 `[HushFloatBall inject]` 的原文（改动前）：

```
48-        // 悬浮球注入（点球开设置面板；位置持久化在 runtime_ball_center）
49:        [HushFloatBall inject];
50-    }
51-}
```

`HushFloatBall.m` 的 `inject` 实现：

```
68:+ (void)inject {
69-    if (sBall) return;
70-    if (![[HushConfig shared] isEnabled:@"float_ball"]) return;  // 默认开
71-    UIWindow *win = [UIApplication sharedApplication].keyWindow;
72-    if (!win) win = [UIApplication sharedApplication].windows.firstObject;
73-    if (!win) return;
74-    NSString *saved = [[HushConfig shared] stringForKey:@"runtime_ball_center"];
75-    CGPoint center = saved.length ? CGPointFromString(saved)
76-                                  : CGPointMake(win.bounds.size.width - 40, 200);
77-    sBall = [[HushFloatBall alloc] initWithFrame:CGRectMake(0, 0, 56, 56)];
78-    sBall.center = center;
79-    sBall.layer.cornerRadius = 28;
80-    [win addSubview:sBall];
81-}
```

提前返回条件：

1. `sBall` 已存在（已有防重复保护）
2. `float_ball` 开关关闭
3. 没有 `keyWindow`（已兜底 `windows.firstObject`）
4. 连 `windows.firstObject` 也没有 → 直接返回

球加到 `[UIApplication sharedApplication].keyWindow`，兜底加到 `windows.firstObject`。

## 2. 修改内容

在 `[HushFloatBall inject];` 后加了 3 秒重试；因为 `inject` 第 69 行 `if (sBall) return;` 已有防重复保护，重试不会重复加球。

改动后的代码：

```
48-        // 悬浮球注入（点球开设置面板；位置持久化在 runtime_ball_center）
49:        [HushFloatBall inject];
50:        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(3 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
51:            [HushFloatBall inject];
52:        });
53-    }
54-}
```

原始 Tweak.x 备份：`/root/bluedhush/project/Tweak.x.before-task005`。

## 3. 编包

结果：**成功**。最后几行原样输出：

```
==> Compiling Tweak.x (arm64)…
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-25+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-25+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 776
-rwxr-xr-x 1 root root 788688 Dec  1 16:14 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 16:14 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-25+debug_iphoneos-arm64.deb`
- dylib 字节数：**788688**
- dylib 完整路径：`/tmp/bh-floatball/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-floatball/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 4. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-25+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 5. 未注释安装调用数

```
live hooks: 118
```

全量 118 条钩子保持不变。
