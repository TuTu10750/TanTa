# 任务 004 — UI 钩子全量签名核对 + 全量恢复结果

执行环境：沙盒 1（linux-sandbox），工程 `/root/bluedhush/project`，仓库 `/root/bluedhush-exchange`。未触碰 `/root/tanta-sources/`。

## 1. UI 钩子清单

被注释的 UI 安装调用：**76 条**。逐条对照 `/root/bluedhush/objc_meta.txt` 的 `types` 行与 `orig` / `HushRepl` 声明。

## 2. 查无此方法（5 条，声明未改）

以下命令在 `objc_meta.txt` 里查不到 `types` 行，按指令先不动声明：

- `BDChatHeartSoulmateCell layoutSubviews`
- `BDChatSafeTipCell systemLayoutSizeFittingSize:`
- `BDChatSafeTipCell systemLayoutSizeFittingSize:withHorizontalFittingPriority:verticalFittingPriority:`
- `BDChatTextAndFaceCellSelf setupData`
- `BDSessionCell layoutSubviews`

## 3. 签名修正清单（16 条）

格式：方法名 / types 行 / 原来错在哪 / 改成什么。

1. `BDChatProtectionManager is_prohibit_chat_screenshot` — `q16@0:8`
   - 返回 `BOOL` → `long long`
2. `BDChatProtectionModel is_prohibit_chat_screenshot` — `q16@0:8`
   - 返回 `BOOL` → `long long`
3. `BDMessageViewController chatKeyBoardWillChangeFrameWithNewFrame:animationTime:keyBoardState:` — `v60@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16d48i56`
   - 第三参数 `long long` → `int`
4. `BDMessageViewController is_prohibit_chat_screenshot` — `q16@0:8`
   - 返回 `BOOL` → `long long`
5. `BDMessageViewController updateMessages:updateType:` — `v32@0:8@16Q24`
   - 第二参数 `id` → `unsigned long long`
6. `BDPhotoBrowserBasicCell album_ban_save` — `i16@0:8`
   - 返回 `BOOL` → `int`
7. `BDPhotoBrowserBasicCell feed_pic_ban_save` — `i16@0:8`
   - 返回 `BOOL` → `int`
8. `BDPhotoBrowserBasicCell setAlbum_ban_save:` — `v20@0:8i16`
   - 参数 `id` → `int`
9. `BDPhotoBrowserBasicCell setFeed_pic_ban_save:` — `v20@0:8i16`
   - 参数 `id` → `int`
10. `BDPhotoBrowserController setIsChatProtection:` — `v20@0:8B16`
    - 参数 `id` → `BOOL`
11. `BDPhotoBrowserController setIsSecurity:` — `v20@0:8B16`
    - 参数 `id` → `BOOL`
12. `BDPhotoBrowserController setPrivatePhoto:` — `v20@0:8B16`
    - 参数 `id` → `BOOL`
13. `BDPhotoBrowserController setPrivatePhotoOn:` — `v20@0:8B16`
    - 参数 `id` → `BOOL`
14. `BDSessionCell configureSubviewsWithData:inSearchResultController:` — `v28@0:8@16B24`
    - 第二参数 `id` → `BOOL`
15. `BDSessionPageController updateMessagesUnreadCount:unreadNotiCount:showWeakBadge:roomType:` — `v44@0:8Q16q24B32Q36`
    - 四个参数 `id,id,id,id` → `unsigned long long,long long,BOOL,unsigned long long`
16. `BDSessionViewController removeRecommendSessionWithUid:` — `v24@0:8q16`
    - 参数 `id` → `long long`

`orig` 与 `HushRepl` 声明都已同步改对，必要时补了 `return`。原始文件备份：`/root/bluedhush/project/Modules/HushAntiRecall.m.before-task004`。

## 4. 全量恢复 + 调用日志

```
live: 118
commented: 0
logs: 118
```

76 条 UI 安装调用的注释已全部取消，加上原有 42 条数据钩子，恢复为全量 **118 条**。118 个 replacement 函数第一行都带 `[Call] <类名>_<方法名>` 日志。

## 5. 编包

结果：**成功**。最后几行原样输出：

```
6 warnings generated.
==> Linking tweak BluedHush (arm64)…
ld64.lld: warning: Option `-multiply_defined' is obsolete. Please modernize your usage.
==> Signing BluedHush…
> Making stage for tweak BluedHush…
dm.pl: building package `com.hush.bluedhush:iphoneos-arm64' in `./packages/com.hush.bluedhush_5.19.4-24+debug_iphoneos-arm64.deb'
```

`$NEWDEB`：

```
packages/com.hush.bluedhush_5.19.4-24+debug_iphoneos-arm64.deb
```

解包原样输出：

```
total 776
-rwxr-xr-x 1 root root 788288 Dec  1 15:56 BluedHush.dylib
-rw-r--r-- 1 root root    305 Dec  1 15:56 BluedHush.plist
```

- deb 文件名：`com.hush.bluedhush_5.19.4-24+debug_iphoneos-arm64.deb`
- dylib 字节数：**788288**
- dylib 完整路径：`/tmp/bh-full/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib`
- plist 完整路径：`/tmp/bh-full/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.plist`

## 6. builds/ 推送文件名

`bluedhush-exchange/builds/` 已清空旧文件，只留这组：

- `com.hush.bluedhush_5.19.4-24+debug_iphoneos-arm64.deb`
- `BluedHush.dylib`
- `BluedHush.plist`

## 7. 未注释安装调用数

```
118
```

与全量版预期一致。
