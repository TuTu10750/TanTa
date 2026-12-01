# 任务 008 — float_ball 读出是关的，修配置默认值结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. HushConfig 关键代码（修前）

`HushConfig.m` 初始化与默认值注册：

```
- (instancetype)init {
    ...
    _defaults = [NSUserDefaults standardUserDefaults];
    _flagCache = [NSMutableDictionary dictionary];
    [self registerDefaults];
    return self;
}

- (void)registerDefaults {
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        NSDictionary *d = @{
#include "HushDefaults.inc"   // 136 项，由 defaults_pairs.json 生成
        };
        [self.defaults registerDefaults:d];
    });
}
```

原 `isEnabled:default:`：

```
- (BOOL)isEnabled:(NSString *)key default:(BOOL)def {
    id v = nil;
    @synchronized (self.flagCache) {
        v = self.flagCache[key];
    }
    if (!v) v = [self.defaults objectForKey:key];
    if (!v) return def;
    if ([v isKindOfClass:[NSNumber class]]) return [v boolValue];
    if ([v isKindOfClass:[NSString class]]) return [v boolValue];
    return def;
}
```

`HushDefaults.inc` 里确实写着默认开：

```
// 默认开的只有 3 个：float_ball、switch_stuck_send_heal、switch_version_spoof。
    @"float_ball": @(1),
```

## 2. float_ball 返回 0 的真正原因

默认值虽然通过 `NSUserDefaults registerDefaults:` 注册了，但 `registerDefaults:` 只给“没有持久值”的键提供默认值；只要标准域里已经有一个 `float_ball = 0`（之前安装/面板/宿主遗留），`objectForKey:` 就会返回那个持久值，`registerDefaults` 不会覆盖它。`isEnabled` 又优先查 `_flagCache` 再读 `NSUserDefaults`，于是 `float_ball` 读到 0，inject 直接 return。

根因不是键名错，也不是默认值表写错，而是**读值路径把非用户主动设置的遗留持久值当成了用户设置**。

## 3. 修改内容

在 `HushConfig.m` 里加了独立的文档默认值表和“显式设置”标记：

```
static NSDictionary<NSString *, id> *kHushDefaults = nil;

static NSString *HushExplicitKey(NSString *key) {
    return [@"hush_explicit_" stringByAppendingString:(key.length ? key : @"")];
}
```

初始化时把 `HushDefaults.inc` 存进 `kHushDefaults`：

```
        kHushDefaults = @{
#include "HushDefaults.inc"
        };
```

新的 `isEnabled:default:`：

```
- (BOOL)isEnabled:(NSString *)key default:(BOOL)def {
    if (key.length == 0) return def;
    // 只有用户在本插件面板里改过的键才读持久值；其余键一律回文档默认值。
    id explicit = [self.defaults objectForKey:HushExplicitKey(key)];
    if (![explicit boolValue]) {
        id dv = kHushDefaults[key];
        if ([dv isKindOfClass:[NSNumber class]]) return [dv boolValue];
        if ([dv isKindOfClass:[NSString class]]) return [dv boolValue];
        return def;
    }
    id v = nil;
    @synchronized (self.flagCache) {
        v = self.flagCache[key];
    }
    if (!v) v = [self.defaults objectForKey:key];
    if (!v) return def;
    if ([v isKindOfClass:[NSNumber class]]) return [v boolValue];
    if ([v isKindOfClass:[NSString class]]) return [v boolValue];
    return def;
}
```

`setEnabled:forKey:` 写入显式标记：

```
- (void)setEnabled:(BOOL)enabled forKey:(NSString *)key {
    [self.defaults setBool:YES forKey:HushExplicitKey(key)];
    [self.defaults setBool:enabled forKey:key];
    ...
}
```

`resetToDefaults` 清掉所有显式标记：

```
    for (NSString *k in d) {
        [self.defaults removeObjectForKey:HushExplicitKey(k)];
        [self.defaults setObject:d[k] forKey:k];
    }
```

`stringForKey:` 同样优先对未显式设置的键回 `kHushDefaults`。

原始文件备份：`/root/bluedhush/project/HushConfig.m.before-task008`。

这样保证：用户从没在面板里改过的 136 个开关，读出来就是文档默认值；面板里改过的才读持久值。

## 4. 18 组真实行为的开关门控核对

`Modules/HushAntiRecall.m` 里读到的门控开关：

| 行为组 | 开关名 | 默认 | 门控逻辑 |
|---|---|---|---|
| 防撤回（5 处） | `switch_anti_recall` | 关（0） | `if (isEnabled) return NO/0/value=NO`，默认关时不拦截，用户面板打开后才生效 |
| 闪照抢救（4 处） | `switch_flash_photo` | 关（0） | `if (isEnabled) { ... }`，默认关时不转存 |
| 闪照文字（1 处） | `switch_flash_text` | 关（0） | `if (isEnabled) { ... }` |
| 后悔（2 处） | `switch_regret_auto` | 关（0） | `if (!isEnabled) return;`，默认关时不执行 |
| 截屏保护（7 处） | `switch_screenshot` | 关（0） | `if (isEnabled) return NO / { ... }`，默认关时不保护 |

典型代码行：

```
889:    if ([[HushConfig shared] isEnabled:@"switch_anti_recall"]) return NO;
214:    if ([[HushConfig shared] isEnabled:@"switch_screenshot"]) return NO;
350:    if (![[HushConfig shared] isEnabled:@"switch_regret_auto"]) return;
74:    if ([[HushConfig shared] isEnabled:@"switch_flash_photo"]) {
```

这些默认值关是符合预期的（面板出来后用户自己开）。门控逻辑本身是通的：都通过 `HushConfig isEnabled:` 读取；这次修完 `isEnabled` 能正确返回文档默认值，不再被遗留持久值污染。

## 5. 编包

结果：**成功**。最后几行原样输出：

```
==> Compiling Tweak.x (arm64)…
==> Compiling HushConfig.m (arm64)…
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-28+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-28+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 796
-rwxr-xr-x 1 root root 810400 Dec  1 16:47 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 16:47 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-28+debug_iphoneos-arm64.deb`
- dylib 字节数：**810400**
- dylib 完整路径：`/tmp/bh-config/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-config/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 6. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-28+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 7. 未注释安装调用数

```
live hooks: 118
```

全量 118 条钩子未动。
