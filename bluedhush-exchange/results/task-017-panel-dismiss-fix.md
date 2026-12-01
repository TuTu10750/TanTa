# 任务 017 — 面板打不开回路：点「完成」无效（修复结果）

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。只改 `HushSettingsPanel.m` / `HushFloatBall.h` / `HushFloatBall.m`，未动 119 条钩子、未动快照逻辑。

## 1. 根因

### 面板怎么呈现的

`HushSettingsPanel.m`：

```
+ (void)open {
    HushSettingsPanel *panel = [self sharedPanel];
    UIViewController *root = [UIApplication sharedApplication].keyWindow.rootViewController;
    if (!root) return;
    UINavigationController *nav = [[UINavigationController alloc] initWithRootViewController:panel];
    [root presentViewController:nav animated:YES completion:nil];   // 模态推出
}
```

面板是**模态 present**（nav 包 panel），完成按钮 target/action 接在 `hushCloseModal`：

```
UIBarButtonItem *close = [[UIBarButtonItem alloc] initWithBarButtonSystemItem:UIBarButtonSystemItemDone
                                                                       target:self action:@selector(hushCloseModal)];
- (void)hushCloseModal { [self dismissViewControllerAnimated:YES completion:nil]; }
```

### 完成按钮为什么无效 → 悬浮球挡触摸（主因）

`HushFloatBall.m` 的 `inject` 把球加到 **keyWindow** 上，并置顶：

```
[win addSubview:sBall];
sBall.layer.zPosition = CGFLOAT_MAX;
[win bringSubviewToFront:sBall];
```

球 frame `{{387.33,133.8},{56,56}}`（右上角），`zPosition=CGFLOAT_MAX` 且 `bringSubviewToFront`——**球始终压在 keyWindow 最上层，正好盖住面板右上角「完成」按钮区域，吃掉触摸**。点「完成」的触摸被球截走，`hushCloseModal` 根本没被触发，所以无效。

（`dismissViewControllerAnimated:` 本身逻辑没问题，问题在触摸到不了按钮。）

### 快速滚动行重叠/重影

和关闭不是同一根因，是 cell 复用/布局的既有缺口，本轮按指令不顺手大改，仅记录。

## 2. 修法

1. **面板打开期间隐藏悬浮球**（核心修复）：
   - `HushFloatBall` 新增 `+ (void)setPanelVisible:(BOOL)visible`：`sBall.hidden = !visible; sBall.userInteractionEnabled = visible;`
   - `HushSettingsPanel +open` 里 present 之前调 `[HushFloatBall setPanelVisible:NO]` 隐藏球。
2. **关闭路径改可靠 + 恢复球**：`hushCloseModal` 先 `[HushFloatBall setPanelVisible:YES]` 恢复球，再 `presenter = self.presentingViewController ?: self.navigationController.presentingViewController`，有 presenter 就 `[presenter dismissViewControllerAnimated:]`，否则退到 `[self dismissViewControllerAnimated:]`。
3. **两条退路**（不依赖右上角「完成」）：
   - 左上角加「关闭」`UIBarButtonItem`（`hushCloseModal`）；
   - 面板 view 加下滑手势 `UISwipeGestureRecognizer`（direction=Down）触发 `hushCloseModal`。

## 3. 编包

结果：**成功**。关键行原样输出：

```
==> Compiling HushFloatBall.m (arm64)…
==> Compiling HushSettingsPanel.m (arm64)…
HushSettingsPanel.m:110:56: warning: null passed to a callee that requires a non-null argument [-Wnonnull]
==> Linking tweak BluedHush (arm64)…
==> Signing BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-36+debug_iphoneos-arm64.deb'
```

（仅无害 nonnull 警告。）

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-36+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 844
-rwxr-xr-x 1 root root 857792 Dec  2 01:41 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  2 01:41 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-36+debug_iphoneos-arm64.deb`
- dylib 字节数：**857792**
- dylib 完整路径：`/tmp/bh-panel/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-panel/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

符号确认：`llvm-nm` 可见 `+[HushFloatBall setPanelVisible:]`；日志串 `panel visible=%d ball hidden` / `关闭面板 presenter=%p` / `关闭` 均在 dylib。

## 4. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-36+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 5. 计数

- 119 条未注释安装调用数：**119**（未动）
- 快照独立安装数：**0**

## 6. 下次真机测试判据（按顺序）

1. 点悬浮球打开面板 → 点「完成」→ 回到 Blued。
2. 再打开一次面板 → 用退路（下滑 / 左上角「关闭」）关闭 → 回到 Blued。
3. 面板打开期间悬浮球不挡「完成」。

## 7. 项目规则逐条确认

1. ✅ 本轮不新增 replacement；未改快照逻辑（sid/复检问题留给下个任务）。
2. ✅ 同一修法一轮完成。
3. ✅ 改动前读了相关代码；本轮不新增 hook 选择器，不涉及类型编码。
