# 任务 002 — 流水线连通测试结果

执行环境：沙盒 1（linux-sandbox），仓库工作区 `/root/bluedhush-exchange`。本任务为连通测试，未改工程、未重新编包。

## 1. git log --oneline -5

```
=== git log ===
ca4131e BluedHush exchange: task 002 pipeline test
0e3a134 Add task 001 build artifacts
d26a189 BluedHush exchange: auto-poll loop + binary delivery
ab68187 Add task 001 data fixed result
59648f0 BluedHush exchange: add folder + task 001
```

## 2. ls -l /root/bluedhush/project/packages/

```
=== packages ===
total 2628
-rw-r--r-- 1 root root 122984 Nov 30 22:26 com.hush.bluedhush_5.19.4-1+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124524 Dec  1 08:05 com.hush.bluedhush_5.19.4-10+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124518 Dec  1 08:15 com.hush.bluedhush_5.19.4-11+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124572 Dec  1 08:26 com.hush.bluedhush_5.19.4-12+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124570 Dec  1 08:27 com.hush.bluedhush_5.19.4-13+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124570 Dec  1 09:12 com.hush.bluedhush_5.19.4-14+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124500 Dec  1 09:22 com.hush.bluedhush_5.19.4-15+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124548 Dec  1 09:31 com.hush.bluedhush_5.19.4-16+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 122732 Dec  1 10:14 com.hush.bluedhush_5.19.4-17+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 122346 Dec  1 10:41 com.hush.bluedhush_5.19.4-18+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 116270 Dec  1 13:57 com.hush.bluedhush_5.19.4-19+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 122886 Nov 30 23:55 com.hush.bluedhush_5.19.4-2+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 116356 Dec  1 14:42 com.hush.bluedhush_5.19.4-20+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 116362 Dec  1 14:46 com.hush.bluedhush_5.19.4-21+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 116352 Dec  1 15:04 com.hush.bluedhush_5.19.4-22+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 116368 Dec  1 00:21 com.hush.bluedhush_5.19.4-3+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 113338 Dec  1 00:42 com.hush.bluedhush_5.19.4-4+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 113476 Dec  1 01:01 com.hush.bluedhush_5.19.4-5+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 113278 Dec  1 01:16 com.hush.bluedhush_5.19.4-6+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 112080 Dec  1 01:52 com.hush.bluedhush_5.19.4-7+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 122446 Dec  1 02:08 com.hush.bluedhush_5.19.4-8+debug_iphoneos-arm64.deb
-rw-r--r-- 1 root root 124284 Dec  1 02:36 com.hush.bluedhush_5.19.4-9+debug_iphoneos-arm64.deb
```

## 3. ls -l /tmp/bh-data-fixed/var/jb/Library/MobileSubstrate/DynamicLibraries/

```
=== extracted ===
total 700
-rwxr-xr-x 1 root root 709808 Dec  1 15:04 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 15:04 BluedHush.plist
```

`BluedHush.dylib` 709808 字节、`BluedHush.plist` 305 字节，都在。

## 结论

自动循环正常：Minis 自己拉到了任务 002，在沙盒 1 执行了三条核对命令，正在把结果写回 `results/` 并推送，全过程不需要 Arue 下指令。
