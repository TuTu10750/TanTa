# 任务 001 — 数据层修复版编包结果

执行环境：沙盒 1（linux-sandbox），工程目录 `/root/bluedhush/project`。未触碰 `/root/tanta-sources/`。

## 1. 安装行核对与修正

第 1 步 grep 原样输出（修正前）：

```
=== STEP1 grep ===
1356:                 replacement:(IMP)HushRepl_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_ original:(IMP *)&orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_]) installed++;
```

修正前 `original` 已经指向 `orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_`（正确变量），不是错误的 `orig_GJIMDBService_p_deleteMessageForSession_msgId_msgLocalId_`。

仍按指令执行了 sed：

```
sed -i '/HushRepl_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_/s/orig_GJIMDBService_p_deleteMessageForSession_msgId_msgLocalId_/orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_/' Modules/HushAntiRecall.m
```

第 2 步复查 grep 原样输出：

```
=== STEP2 recheck ===
1356:                 replacement:(IMP)HushRepl_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_ original:(IMP *)&orig_GJIMDBService_p_deleteTempMessageForSession_msgId_msgLocalId_]) installed++;
```

结论：无需实际改动，sed 执行后状态不变，仍正确。

## 2. 编包

结果：**成功**。最后几行原样输出：

```
82 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-22+debug_iphoneos-arm64.deb'
```

## 3. 产物

`$NEWDEB` 的值：

```
packages/com.hush.bluedhush_5.19.4-22+debug_iphoneos-arm64.deb
```

解包目录原样输出：

```
total 700
-rwxr-xr-x 1 root root 709808 Dec  1 15:04 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 15:04 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-22+debug_iphoneos-arm64.deb`
- dylib 字节数：**709808**
- deb 完整路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-22+debug_iphoneos-arm64.deb`
- dylib 完整路径：`/tmp/bh-data-fixed/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-data-fixed/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

Arue 可用 Termius SFTP 从上述路径下载。

## 4. 未被注释的安装调用数

```
=== live hooks ===
42
```

当前 `Modules/HushAntiRecall.m` 里没被注释掉的安装调用共 **42 条**，与预期的数据层版一致；UI 安装调用保持注释状态，未改动。
