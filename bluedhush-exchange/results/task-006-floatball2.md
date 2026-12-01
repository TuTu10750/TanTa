# 任务 006 — 悬浮球还是不出，真正原因排查结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. inject 实现关键行

`HushFloatBall.m` 的原始 `inject` 逻辑（任务 005 时）：

```
+ (void)inject {
    if (sBall) return;
    if (![[HushConfig shared] isEnabled:@"float_ball"]) return;  // 默认开
    UIWindow *win = [UIApplication sharedApplication].keyWindow;
    if (!win) win = [UIApplication sharedApplication].windows.firstObject;
    if (!win) return;
    ...
    sBall = [[HushFloatBall alloc] initWithFrame:CGRectMake(0, 0, 56, 56)];
    sBall.center = center;
    sBall.layer.cornerRadius = 28;
    [win addSubview:sBall];
}
```

调用点（Tweak.x）：

```
49:        [HushFloatBall inject];
50:        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(3 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
51:            [HushFloatBall inject];
52:        });
```

球的 frame：`CGRectMake(0, 0, 56, 56)`，center 默认 `(win.bounds.size.width - 40, 200)`。图标来自 `[UIImage systemImageNamed:@"bolt.circle.fill"]`（SF Symbol），包里没有自带图片资源。

## 2. 三个可能逐一判定

### a. 授权门 —— 排除

`float_ball` 不在 `kHushNeedsActivationKeys` 里（只有 7 个 `switch_*` 类键），`inject` 也没有任何 `[HushLicense isActivated]` 判断。面板 `+[HushSettingsPanel open]` 直接取 `keyWindow.rootViewController` present，没有授权门。日志里的 `[License] 未激活` 与悬浮球无关。

### b. window 不对 —— 命中（主因）

`keyWindow` 在 `%ctor` 和部分启动阶段为 nil；3 秒后即使有 window，`windows.firstObject` 可能是系统辅助 window（如 `UITextEffectsWindow`），球加进去后不可见或被盖住。原代码只做一次 `keyWindow → windows.firstObject`，没有校验 `hidden` / `bounds` / `windowLevel`，也没有在 window 真正变成 key 时重试。

### c. 图片资源缺失 —— 部分命中（次因）

包里确实没有 `BluedHush.bundle` 或 png（只有 dylib + plist），图标依赖系统 SF Symbol `bolt.circle.fill`。若该 symbol 在真机不可用，`refreshIcon` 会得到 `nil`，而球背景是 `clearColor`、iconView 也是 clearColor，整个球就是透明的，看不见。

## 3. 修改内容

### 3.1 window 选择 + 等 key window + 置顶

`HushFloatBall.m`：

```
    UIWindow *win = [UIApplication sharedApplication].keyWindow;
    if (!win || win.hidden || win.bounds.size.width <= 0) {
        UIWindow *fallback = nil;
        for (UIWindow *w in [UIApplication sharedApplication].windows) {
            if (w.isKeyWindow && !w.hidden && w.bounds.size.width > 0) { fallback = w; break; }
        }
        if (!fallback) {
            for (UIWindow *w in [UIApplication sharedApplication].windows) {
                if (!w.hidden && w.windowLevel == UIWindowLevelNormal && w.bounds.size.width > 0) { fallback = w; break; }
            }
        }
        if (!fallback) fallback = [UIApplication sharedApplication].windows.firstObject;
        win = fallback;
    }
    if (!win || win.hidden || win.bounds.size.width <= 0) {
        if (!sObservingKeyWindow) {
            sObservingKeyWindow = YES;
            [[NSNotificationCenter defaultCenter] addObserverForName:UIWindowDidBecomeKeyNotification ... usingBlock:^(NSNotification *note) {
                [HushFloatBall inject];
            }];
            [[NSNotificationCenter defaultCenter] addObserverForName:UIApplicationDidBecomeActiveNotification ... usingBlock:^(NSNotification *note) {
                [HushFloatBall inject];
            }];
        }
        return;
    }
    ...
    [win addSubview:sBall];
    sBall.layer.zPosition = CGFLOAT_MAX;
    [win bringSubviewToFront:sBall];
```

`Tweak.x` 里也加了 `UIWindowDidBecomeKeyNotification` 观察者，key window 出现时再调一次 `inject`。`sBall` 与 `sObservingKeyWindow` 保证不会重复加球、不会重复注册观察者。

### 3.2 图标兜底

`HushFloatBall.m` 的 `refreshIcon` 里：

```
    UIImage *img = [UIImage systemImageNamed:symbol];
    if (!img) {
        // SF Symbol 不可用时画一个可见的兜底图，避免透明球看不见
        UIGraphicsImageRendererFormat *fmt = [UIGraphicsImageRendererFormat defaultFormat];
        fmt.opaque = NO;
        img = [[[UIGraphicsImageRenderer alloc] initWithSize:CGSizeMake(56, 56) format:fmt]
            imageWithActions:^(UIGraphicsImageRendererContext *ctx) {
                [[UIColor blackColor] setFill];
                CGContextFillEllipseInRect(ctx.CGContext, CGRectMake(2, 2, 52, 52));
                [[UIColor whiteColor] setFill];
                CGContextFillRect(ctx.CGContext, CGRectMake(26, 12, 4, 32));
                CGContextFillRect(ctx.CGContext, CGRectMake(16, 22, 24, 4));
            }];
    }
    self.iconView.image = img;
```

原始文件备份：`/root/bluedhush/project/HushFloatBall.m.before-task006`、`/root/bluedhush/project/Tweak.x.before-task006`。

## 4. 编包

结果：**成功**。最后几行原样输出：

```
==> Compiling Tweak.x (arm64)…
==> Compiling HushFloatBall.m (arm64)…
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-26+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-26+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 780
-rwxr-xr-x 1 root root 793056 Dec  1 16:28 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 16:28 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-26+debug_iphoneos-arm64.deb`
- dylib 字节数：**793056**
- dylib 完整路径：`/tmp/bh-floatball2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-floatball2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 5. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-26+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 6. 未注释安装调用数

```
live hooks: 118
```

全量 118 条钩子未动。
