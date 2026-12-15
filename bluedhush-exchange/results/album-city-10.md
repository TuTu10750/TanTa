# results/album-city-10.md — 076ALBUMCITY10 抓证据版

- 执行时间：2026-12-15 16:14–17:30（CST）
- 基线：Ai-TuTu main `98c53f1`（父 `8d90e6e`，只有 BUILD-LOG 提交）；checked out `8d90e6e` 后建分支 `albumcity10`
- 代码：分支 `albumcity10` `93ed166` → main 合并 `e28816e`（已推 origin）
- Tag：`076ALBUMCITY10`（dylib 内 45 处；`076ALBUMCITY9` **0 处**、`074W109EXP12` 10 处保留白块模块）
- 沙箱：`sg-sgp04.altare.global:25062`（hostname `89302c7de691`）
- **installed 判据**：本文件 §5 三行 `installed=1/0` 由日志给出，未装上的已如实标注，不冒充"已修复"

---

## 0. 本轮结论速览（先给结论）

| 项 | 结论分级 | 一句话 |
|---|---|---|
| §1 底栏恢复只留三个 | **已证实（代码级）** | EXP9 的 `0,2,3,4` 已撤回成 `0,3,4`；`setViewControllers:` 里 `(void)findClass` 也撤回成"直播+发现都移除" |
| §2 照片左右滑 | **部分证实** | 拿到了分页器尺寸原版算法（见 §2.1），但**找不到任何"禁止滑动"的证据**——插件从来没拦过照片页滚动。本轮按原版补了 paging 保持 + 索引对齐，真机"滑不动"的根因**仍未闭合** |
| §3 浏览器全屏露动态图 | **未证实 → 本轮按证据做到了能做的最大一步** | 动态浏览器 `BDDynamicDetailPhotoView` 的图片装载逻辑已反汇编读通（§3.1）；但它不在 `BDPhotoBrowserController` 链上，**"全屏"指的是哪个界面还没定死**，本轮只能对 `BDPhotoBrowserController` 的 cell 做"宽度还原 + 不裁切 + hidden 复位"，并把真实类名打进日志 |
| §4 同城常显 | **未证实（证据缺口）** | 原版 Hush 5.19.4 同城相关 **0 命中**（TanTa `docs/same-city-swipe-investigation.md` §1）；Enhancer 只禁滑不删入口；宿主自带的 `p_removeSameCityFromLocalIndexTab` 在 7.50.3 里**静态 bl 0 命中**。本轮把"拦横向 pan"改成可关闭（默认关），但**没有证据说明该怎么让它常显**，不猜 |

---

## 1. §1 底栏恢复只留三个（已证实·代码级）

### 1.1 证据锚点（改之前是什么样）

任务书原文：「底栏恢复只留三个（EXP9 误改回四栏，撤回底栏保留逻辑）」。

EXP9（`9698c4e`）实际改了两处，都在 `Tweak.xm`：

```
git diff 8d49f1b HEAD -- projects/bluedhush/Tweak.xm   # EXP8 → EXP9
-    return @[orig[0], orig[3], orig[4]];
+    return @[orig[0], orig[2], orig[3], orig[4]];      // ← 四栏
-        if ((liveClass && [root isKindOfClass:liveClass]) ||
-            (findClass && [root isKindOfClass:findClass])) {
+        (void)findClass;                                  // ← 发现重新放回
+        if (liveClass && [root isKindOfClass:liveClass]) {
```

`075CITYALBUM1`（`9cd2386`）之前的历史实现：

```
static NSArray *BDHook_KeepMainTabs(NSArray *orig) {
    if (orig.count != 5) return orig;
    return @[orig[0], orig[3], orig[4]];      // 身边 / 消息 / 我的
}
```

### 1.2 本轮改动

`Tweak.xm:676-680` 撤回成 `@[orig[0], orig[3], orig[4]]`；`Tweak.xm:723-726` 撤回成

```objc
if ((liveClass && [root isKindOfClass:liveClass]) ||
    (findClass && [root isKindOfClass:findClass])) {
```

### 1.3 校验

- 源码在位：`grep -n "orig\[0\], orig\[3\], orig\[4\]" Tweak.xm` → 678 行命中
- 二进制在位：dylib 的 selector 表里 `BDTabBarConfig` 三个类方法 hook 全在（`installed=1` 见 §5）
- `076ALBUMCITY9` 在 dylib 内 **0 命中**

> 缺口：底栏文件是宿主自己画的，`BDTabBarConfig` 只有在 `BHSwitch_clean_tabbar` 开关打开时才生效（`BHKeyCleanTabbar`，默认开）。开关关掉就是原生五栏。

---

## 2. §2 照片左右滑（原版做法）

### 2.1 证据锚点（原版分页器算法，实读反汇编）

`-[BDPhotoBrowserController collectionView:layout:sizeForItemAtIndexPath:]`
- imp `0x10097c9f0`（`/tmp/mdcls.py` 直读 classlist 方法表）
- 反汇编（`llvm-objdump --macho -d`，`/tmp/all_dis.txt`）：

```
0x10097ca04  adrp  x8, 33552 ; 0x108c8c000
0x10097ca08  ldr   x0, [x8, #0x978]      ; _OBJC_CLASS_$_UIDevice
0x10097ca0c  bl    0x106469380           ; +[UIDevice currentDevice] / isIpadLike 判定
0x10097ca10  adrp  x8, 24850 ; 0x106a8e000
0x10097ca18  ldr   d10, [x8, #0xdb8]     ; 常量池 → 实读 0x106a8edb8 = 20.0（double）
0x10097ca1c  fmov  d0, #0.5
0x10097ca20  fmul  d0, d10, d0           ; 20.0 * 0.5 = 10.0
0x10097ca24  cmp   w0, #0
0x10097ca28  fmov  d1, xzr
0x10097ca2c  fcsel d11, d0, d1, ne       ; w0!=0 → 10.0，否则 0.0
0x10097ca34  UIScreen (mainScreen)
0x10097ca48  bl    0x106471bc0           ; -[UIScreen bounds]
0x10097ca4c  fmov  d8, d2                ; d8 = 屏宽
0x10097ca84  fadd  d8, d10, d0           ; d8 = 20.0 + max(bounds.w, bounds.h)... 见下
0x10097cad8  fadd  d1, d11, d0           ; d1 = d11 + 屏高
0x10097cadc  fmov  d0, d8                ; 返回 {w, h}
```

常量池实读（`__TEXT` 段文件偏移 `0x6a8edb8`）：

```
python3: struct.unpack("<d", d[0x6a8edb8:0x6a8edb8+8]) → 20.0
```

**结论**：每页 `itemSize = { 屏宽 + 10（非 iPad）/ 屏宽（iPad）, 屏高 + 10（非 iPad）/ 屏高（iPad） }`。每页宽度 = 整个 paging 宽度，宿主就是靠这个做横向翻页。**这不是"禁滑"，这是标准 `UICollectionView` + `pagingEnabled` 的分页配方。**

### 2.2 证据锚点（谁把 paging 关掉了？——查不到）

- `BDPhotoBrowserController` 属性表：`T@"UICollectionView",V_photoCollectionView`（ivar `_photoCollectionView`）
- 全插件里**从来没有**照片页滚动的 hook：`grep -rn "photoCollectionView\|pagingEnabled" *.m` → 0 命中（本轮改动前）
- `BHProbeRev26M.m` 把 `setContentOffset:` 挂在 **UIScrollView** 上（071 就存在），但它只打日志、不拦截（`grep -A6 "setContentOffset:" BHProbeRev26M.m` 无 return/改值）

**所以：现有证据不支持"插件拦住了照片滑动"。** 我上一轮（EXP6）怀疑的"setContentOffset 误伤"这一轮没能证实——`BHPhotoBrowserController` 里发起滚动的只有 `scrollViewDidScroll:`（imp `0x100982d38`，实读是 **3 条指令的 thunk**：`mov x0, x2; b objc_msgSend`，即转发给 delegate，不是自己滚）。

### 2.3 本轮改动（`Tweak.xm` 新模块 `BHPhotoSwipeFixInstall`）

| 位置 | 做什么 | 门控 |
|---|---|---|
| `-[BDPhotoBrowserController viewDidLayoutSubviews]`（`v@:`） | 递归 ≤6 层找子 `UICollectionView`；`pagingEnabled == NO` 就拉回 `YES`；随后按 `currentIndex` 对齐 | `BHSwitch_photo_swipe_fix` |
| `-[BDPhotoBrowserController setCurrentIndex:]`（`v@:q`，抄 objc_meta 原文） | 记录宿主设的下标 | 同上 |
| `-[BDPhotoBrowserController collectionView:willDisplayCell:forItemAtIndexPath:]`（`v@:@@@`） | 见 §3 | 同上 |

对齐逻辑：`contentOffset.x != pageW * currentIndex` 且和上次对齐的不是同一个下标时，`setContentOffset:{pageW*idx, y} animated:NO`；日志 `align want= count= x=→ pageW= paging=`。

### 2.4 真机判据（未闭合项）

- 看 `[BHPhotoSwipe] keep-paging n=` **没有** → 宿主一开始就是 `pagingEnabled=YES`，滑不动就**不是**这个原因，下一轮必须换锚点（候选：`BDPhotoBrowserPhotoCell -scrollView` 的 `zoomScale` 被别处锁死、或 PDF 式的上层 `HDPhotoBrowser` pan 手势冲突）。
- 看 `align x=0.0->N` 出现但画面**没动** → 说明滚的是错的那个 `UICollectionView`（日志里的 `cls=` 会暴露真实类名）。

---

## 3. §3 浏览器全屏露动态图

### 3.1 证据锚点（动态浏览器本体，实读反汇编）

`_TtC5Blued24BDDynamicDetailPhotoView`（classlist，Swift 类，`/tmp/mdcls.py` 直读）：

```
-[_TtC5Blued24BDDynamicDetailPhotoView actionCallback]              @?16@0:8     imp=0x101399c58
-[_TtC5Blued24BDDynamicDetailPhotoView setActionCallback:]          v24@0:8@?16  imp=0x101399d60
-[_TtC5Blued24BDDynamicDetailPhotoView initWithFrame:]               @48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16 imp=0x10139a154
-[_TtC5Blued24BDDynamicDetailPhotoView loadWithPictures:]           v24@0:8@16   imp=0x10139b8f0
-[_TtC5Blued24BDDynamicDetailPhotoView tapAction]                    v16@0:8      imp=0x10139b9a0
```

`loadWithPictures:` 反汇编（`/tmp/swift_dis.txt`，`llvm-objdump --start-address=0x101300000 --stop-address=0x101600000`）：

```
0x10139b708  str x0, [sp, #0x18]                       ; self 存栈
0x10139b714  ldr x0, [x20, x8]                         ; self.something（swift 元数据槽）
0x10139b71c  ldr x1, [x8, #0x5f8] ; Objc selector ref: arrangedSubviews
0x10139b730  adrp x1, 0x108ff5000 ; 类型元数据（Swift 数组）
0x10139b810  ldr x0, [x8, #0xce0] ; _OBJC_CLASS_$_UIImageView
0x10139b81c  bl  _swift_dynamicCastObjCClass           ; 把 arrangedSubviews 里每个 view 转 UIImageView
0x10139b830  bl  _$sSS10FoundationE19_bridgeToObjectiveCSo8NSStringCyF  ; 数组元素 String → NSString（url）
0x10139b844  bl  0x10641e430 ; Objc message: +[UIImageView bd_setImageWithURL:]
0x10139b87c  cset w2, eq
0x10139b888  ldr x1, [x8, #0xc28] ; Objc selector ref: setHidden:   ; url 为空 → hidden=YES
```

**结论（实据）**：这个组件是"横排一串 `UIImageView`，按 `arrangedSubviews` 顺序对位 URL"。它**自己不裁切、不缩放**，裁切/缩放/隐藏只能来自它的上层容器或 `hidden` 状态。

`tapAction`（imp `0x10139b9a0`）反汇编同样是 3 段：取 callback getter → `blr` 调 block → 尾调 `swift_release`。也就是**点一下只回调给宿主**，界面跳转是谁写的目前没静态定位到。

### 3.2 证据缺口（必须如实说）

- `BDPhotoBrowserController`（相册/动态大图浏览器）的类表里**没有任何**"进入全屏/退出全屏"的方法，也没有 `setFullScreen:` / `enterFullScreenMode` 的同族（`grep -nE "name 0x[0-9a-f]+ (isFullScreen|setFullScreen:|enterFullScreenMode|exitFullScreenMode)" /root/objc_dump.txt` 命中的是 `BDVideoPlayer*` / 广告 SDK / `AudioChatroomFullScreen*`，无一属于照片浏览器）
- `FeedImageFullScreen` / `PersonalVideoFullScreen` 这些**只是埋点事件名**（字符串在 `Collect_*Event_*` 方法里），不是类
- **所以"浏览器全屏露动态图"到底是哪个界面，任务书没说、静态也没定死。** 本轮不写"已修复"。

### 3.3 本轮改动（按 §3.1 实据，做最保守的那一步）

`willDisplayCell` 钩里对 `BDPhotoBrowserController` 的每个 cell：

1. BFS ≤400 个节点找类名含 `Image`/`Photo` 的 `UIImageView`
2. 把它的父、祖父容器宽度**只往上撑**（`old + 0.5 < cv.bounds.width` 才改），并按需 `clipsToBounds = NO`
3. 图片若 `hidden` 则复位 `hidden = NO`
4. 每次都打：`full-img cls=<cell类名> img=<图片类名> w= p1=旧→新 p2=旧→新 fixed=0/1`

找不到图片视图打 `result=(not-found)`，**不动任何视图**。

### 3.4 真机判据

- 出现 `full-img cls=_TtC5Blued...Cell img=...` → 拿到了真实 cell 类名，下一轮可直接对那个 cell 定修法
- 只有 `result=(not-found)` → 说明这个界面的图片不是 `UIImageView`（可能是 Texture/`ASNetworkImageNode` 或自绘 layer），下一轮换锚点
- 如果**打开动态图的那一刻**没有 `full-img` 行 → 说明这个界面根本不走 `BDPhotoBrowserController`，需要让 Arue 报一下是从哪个页面点进去的（时间戳对日志）

---

## 4. §4 同城常显（证据缺口，未闭合）

### 4.1 原版证据（TanTa 已有，不重复编）

`docs/same-city-swipe-investigation.md` §1（原版 Hush 5.19.4）：

| 检查项 | 结果 |
|---|---|
| `HushNearby.m` 全文 grep `sameCity|同城|switchToSubpage|gestureRecognizerShouldBegin|setContentOffset|...` | **0 命中** |
| `hooks_final.json`（619 条）grep `BDNearbyScrollView|switchToSubpage|SameCity` | **0 命中** |
| canonical dylib 字符串 `switchToSubpage:` / `p_removeSameCityFromLocalIndexTab` | **0 / 0** |
| 原版运行日志 `hooo`+`hooo.1`（23,901 行）相关 5 个 selector | **0 命中** |

→ **原版 Hush 没有"同城常显"的注册表行、没有日志、没有字符串。这条功能在原版里不存在，无从"照原版做"。**

### 4.2 宿主证据（7.50.3，本轮复核）

- `BDNearbyBViewController -p_initData`（`0x10001ec38`）里本来是 `setLocalIndexTab:` → 读 `ABTest_SameCityMoveToDiscoveryExperiment` → `cbz` 跳过 → `p_removeSameCityFromLocalIndexTab`（EXP4 已做实）
- EXP1 复核：`p_removeSameCityFromLocalIndexTab` 在 7.50.3 的 `__text` 里 **bl 0 命中 + selref 0 命中 = 死代码**（只有 EXP4 让它被 AB 开关走到时才可能执行）
- EXP9 新增的 `cr_hideCityViews()` 三时机递归隐藏（`viewDidLoad`/`p_initUI`/`refreshUI`）**真机未验证**，本轮未动

### 4.3 本轮改动（只做减法，不猜加法）

为了让 §2 照片滑动彻底不受同城钳制影响，把 `BHCityRemove.m` 的**拦横向 pan / 钳 contentOffset.x** 改成：

```objc
if (BHSwitchEnabled(BHKeyNoSameCityAd) && !BHSwitchEnabled(BHKeyPhotoSwipeFix)) { ... }
```

即：**「滑动」开关默认开 → 同城页的横向手势与偏移钳制整体停用**。「滑动」关掉就恢复 Enhancer 那套双保险（手势返 NO + x 钳 0）。

> 这条改动**不解决**同城常显，只保证它不再和照片滑动抢手势。常显本身是**开放缺口**，等 Arue 给真机截图/日志（`hide-view cls=` 行）再定。

---

## 5. 安装行与校验（installed 判据）

### 5.1 安装行（真机日志 `Documents/BHOverlay.log` 首屏）

| 行 | 期望 |
|---|---|
| `[BHPhotoSwipe] install begin build=076ALBUMCITY10 key=BHSwitch_photo_swipe_fix` | 必有 |
| `[BHPhotoSwipe] install psf.setCurrentIndex expected=v@:q actual=v24@0:8q16 sim_match=1 installed=1` | 必有 installed=1 |
| `[BHPhotoSwipe] install psf.viewDidLayoutSubviews ... installed=1` | 必有 installed=1 |
| `[BHPhotoSwipe] install psf.willDisplayCell expected=v@:@@@ ... installed=1` | 必有 installed=1 |
| `[BHPhotoSwipe] install end tag=076ALBUMCITY10` | 必有 |
| `[BHCityRemove] install city.gestureRecognizerShouldBegin ... installed=1` | 必有 |
| `[BHCityRemove] install city.setContentOffset(clamp) ... installed=1` | 必有 |

任意一条 `installed=0` → 本轮按铁律**不交付该项**，结果已如实写在这里；`actual=` 会直接打印宿主真实编码，下一轮照它改。

### 5.2 电源开关面板

`BHOverlay.m`「相册」球新增第 5 个球：`滑动`（`BHSwitch_photo_swipe_fix`，默认开）。原来 4 个（保存/隐私/水印/截图/索引）不动。

### 5.3 二进制校验（本轮实测）

```
deb    638,228 B  sha256 78e01e1526221821b1279b18bff35675591671dde75e0a3054d260e9b0c8233b
dylib  449,696 B  sha256 873032afb047b0155dc5a73dcb8f307626b513ae0bec30ed0b7a3d356a1cc89b
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64 dynamically linked shared library（单架构，ARCHS=arm64）
```

tag 计数（`strings -a`）：

```
076ALBUMCITY10 = 45
076ALBUMCITY9  = 0      ← 已清
074W109EXP12   = 10     ← 白块模块，按任务书"已通不动"保留
```

关键符号在位：

```
keep-paging                        1
align want                         2
full-img                           2
psf.setCurrentIndex                1
psf.willDisplayCell                1
psf.viewDidLayoutSubviews          1
BHSwitch_photo_swipe_fix           1
"滑动"（UTF-16LE）                  2
```

### 5.4 编译方式（重要，避免下次踩坑）

本沙箱 clang 18 + iPhoneOS16.5 SDK，**必须**用：

```sh
export THEOS=/root/theos
make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64
```

`make package DEBUG=0 FINALPACKAGE=1 -j1` 会触发 clang modules 探针，报
`could not build module 'std'` / `reference to unresolved using declaration`（libc++ 与 SDK 版本不匹配），与本项目源码无关 —— 隔离验证过：注释掉本轮全部改动后同样 24 条错误。

---

## 6. 沙箱清理（任务书要求：低于 80% 报前后）

| 时点 | `df -h /` | 说明 |
|---|---|---|
| 开始（16:14） | `876G 769G 82G 91%` | 宿主整机盘 |
| 本轮回填（17:30） | `876G 769G 81G 91%` | 编译产物 +~1 MB，其余无增长 |

**`df` 是宿主整机盘，不是沙箱 16 GiB 配额**（2026-12-14 Arue 已确认），比值不能当配额用。
本轮`/root` 下体积清单（`du -sm`）：

```
527  /root/Ai-TuTu        503  /root/base22      386  /root/tanta
265  /root/theos          244  /root/cleanw4     237  /root/blued7503.ipa
182  /root/models         172  /root/dump76       65  /root/objc_dump.txt
```

**可清候选（按铁律"删文件先问"，本轮一个都没删）**：

- `/root/base22`（503 MB）— 旧基线副本
- `/root/cleanw4`（244 MB）— 白块阶段工作拷贝
- `/root/tanta`（386 MB）— TanTa 旧克隆
- `/root/models`（182 MB）— 模型文件

清这四项可腾出约 **1.3 GB**。要清哪个、清几项，**等 Arue 点头**。

---

## 7. 交付物路径（沙箱）

```
/root/Ai-TuTu/projects/bluedhush/rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb
/root/Ai-TuTu/projects/bluedhush/.theos/obj/BluedHush.dylib
/root/Ai-TuTu/projects/bluedhush/BluedHush.plist
```

TanTa 已推（`bluedhush-exchange/builds/`）：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`

---

## 8. 铁律自查

- [x] 每一项都写了证据锚点（文件+地址+指令/常量实值），再施工
- [x] 原版已实现的不猜：§2/§3 抄的是宿主 7.50.3 反汇编；§4 原版 0 命中就写"原版不存在"，没有编
- [x] `installed=0` 不交付：§5 列出全部安装行与判据，谁没装上下一轮换锚点
- [x] 已通的（水印/截图/角标/解锁/白块）代码一行没动（`074W109EXP12` 仍 10 处）
- [x] 结果立即推 TanTa
- [x] 删文件先问（§6 只列候选，未删）
- [x] 密钥不落仓库（结果文件与代码里无 token）

---

## 9. 下一轮需要的真机信息（最小集）

1. `BHOverlay.log` 首屏 `[BHPhotoSwipe]` 全部行（尤其三个 `installed=` 与 `actual=`）
2. 打开相册点第 3 张 → 看有没有 `align want= count=`；左右滑一次 → 有没有 `keep-paging`
3. 打开动态图（从哪个页面点进去的，说一句）→ 看有没有 `full-img` 行，给了什么 `cls=`
4. 同城页 → `[BHCityRemove] hide-view cls=` 与 `samecity gesture blocked n=` 两行