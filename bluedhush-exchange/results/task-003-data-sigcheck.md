# 任务 003 — 数据层全量签名核对 + 恢复调用日志结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. 活跃安装调用

```
LIVE_HOOKS 42
```

当前没被注释掉的安装调用共 **42 条**。UI 安装调用保持注释状态，未改动。

## 2. 签名核对

用 `/root/blued/objc_meta.txt` 的 `types` 行逐条对照 42 条数据钩子的 `orig` / `HushRepl` 声明。结果：**发现 8 处对不上**，任务 001 已修的 6 条复核后都已正确。

修正清单（方法名 / types 行 / 原来错在哪 / 改成什么）：

1. `GJIMChatSessionModel distance` — `@16@0:8`
   - 原来：`double (id, SEL)`；改成：`id (id, SEL)`
2. `GJIMChatSessionModel soulmate_enable` — `i16@0:8`
   - 原来：`BOOL (id, SEL)`；改成：`int (id, SEL)`
3. `GJIMChatSessionModel soulmate_stage1` — `i16@0:8`
   - 原来：`long long (id, SEL)`；改成：`int (id, SEL)`
4. `GJIMChatSessionModel soulmate_stage2` — `i16@0:8`
   - 原来：`long long (id, SEL)`；改成：`int (id, SEL)`
5. `GJIMMessageModel isIdentifyYellow` — `i16@0:8`
   - 原来：`BOOL (id, SEL)`；改成：`int (id, SEL)`
6. `GJIMMessageModel recallType` — `i16@0:8`
   - 原来：`long long (id, SEL)`；改成：`int (id, SEL)`
7. `GJIMMessageModel setAutoDestroy:` — `v20@0:8B16`
   - 原来参数 `id`；改成 `BOOL`
8. `GJIMMessageModel setRecallType:` — `v20@0:8i16`
   - 原来参数 `long long`；改成 `int`

应用后复核：

```
LIVE_HOOKS 42
CHANGES 0
```

即 42 条全部与元数据 `types` 对齐。原始文件备份在 `/root/bluedhush/project/Modules/HushAntiRecall.m.before-task003`。

## 3. [Call] 日志

```
LOGS_ADDED 42
=== logs ===
42
```

42 个数据钩子的 replacement 第一行已恢复 `[Call] <类名>_<方法名>` 日志。UI 钩子保持注释，没有加日志。

## 4. 编包

结果：**成功**。最后几行原样输出：

```
82 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-23+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-23+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 732
-rwxr-xr-x 1 root root 742960 Dec  1 15:44 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 15:44 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-23+debug_iphoneos-arm64.deb`
- dylib 字节数：**742960**
- dylib 完整路径：`/tmp/bh-data-sigcheck/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-data-sigcheck/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 5. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-23+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 6. 未注释安装调用数

```
42
```

与预期一致。
