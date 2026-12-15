# results/album-city-11.md — 076ALBUMCITY11 最高画质查证

- 执行时间：2026-12-15 17:48–18:15（CST）
- 基线：Ai-TuTu main `e28816e`（EXP10 合并点）；分支 `albumcity11`
- 代码：`1dc6ae7`（分支 albumcity11）→ main 合并 `1ab9aa1`
- Tag：`076ALBUMCITY11`（dylib 内 6 处）；EXP10 的 44 处保留不改（它们的日志属于已通功能）
- 沙箱：`sg-sgp04.altare.global:25062`
- 一句话结论：**照片查看已经是最高画质（宿主写死 `!original.png`），保存画质=显示画质；视频画质由服务端下发、客户端无开关。所以本轮只加了一个「万一真机拿到的是降级图就重新拉原画」的保险，正常情况零网络请求。**

---

## 0. 结论速览

| 项 | 结论 | 依据 |
|---|---|---|
| 照片查看（全屏大图） | **已是最优（已证实）** | 两处代码把 `profileImageUrl` 拼 `!original.png` 再加载（§1） |
| 照片查看（缩略图页） | 宿主自带「原串 → 480 → 640 → 720 → 1080」降级链 | `cachedImage:` 反汇编（§2） |
| 照片保存 / 下载 | **画质 = 屏幕上那张图 = original（已证实）** | `p_savePhoto` 读 `backgroundImageView.image` 直接写相册（§3） |
| 视频查看 | **无客户端开关，服务端发什么播什么** | `BDPhotoBrowserData` 只有 `profileVideoPlayUrl`/`profileVideoCoverUrl`，无清晰度字段（§4） |
| 原版有没有画质开关 | **没有** | 原版 Hush 日志 5,912 行 + 注册表 + dylib 字符串 0 命中（§5） |
| 本轮施工 | 只加 1 个 hook（降级才重拉原画），门控默认开 | §6 |

---

## 1. 照片查看走 `!original.png`（已证实，实读反汇编）

### 1.1 全屏大图的预取路径

`-[BDPhotoBrowserController preDowloadImgWithModel:isSimilarPhoto:]`
- imp `0x10097b4c0`（`/tmp/mdcls.py` 直读 classlist 方法表）
- 反汇编关键片段（`llvm-objdump -d`，`/tmp/all_dis.txt`）：

```
10097b4f4:  ldr  ... ; Objc selector ref: modelData
10097b504:  ... ; Objc selector ref: profileImageUrl
10097b514:  ... ; Objc selector ref: bd_isValid
10097b584:  ... ; Objc selector ref: profileImageUrl
10097b5a4:  adrp x2, 29652 ; 0x107d4f000
10097b5a8:  add  x2, x2, #0xb8  ; Objc cfstring ref: @"!original.png"
10097b5ac:  bl   stringByAppendingString:
10097b5d0:  ...  ; Objc class ref: SDWebImagePrefetcher
10097b5ec:  ...  ; Objc selector ref: URLWithString:
```

调用链（用 `/tmp/resolve_calls.py` 逐条解 stub 得到）：`modelData → profileImageUrl → bd_isValid → profileImageUrl → stringByAppendingString:@"!original.png" → SDWebImagePrefetcher → URLWithString: → 预取`。

### 1.2 真正给 cell 赋值的那一步

`-[BDPhotoBrowserPhotoCell setupPhotoData:]`
- imp `0x1002f6a74`

```
1002f6bd8:  Objc selector ref: profileImageUrl
1002f6be8:  Objc selector ref: bd_isValid
1002f6c58:  bl  profileImageUrl（第二次取）
1002f6c6c:  add x2, x2, #0xb8  ; Objc cfstring ref: @"!original.png"
1002f6c70:  bl  stringByAppendingString:
1002f6c94:  bl  extraInfo → bd_boolForKey:@"fromTopicBusiness"   （业务分支重取）
1002f6d54:  profileImageUrl → cachedImage:                       （先查本地缓存）
1002f6db4:  URLWithString: → SDWebImageManager cacheKeyForURL:
1002f6ed8:  gjb_getWebpUrlStr:                                    （webp 变体）
1002f6f94:  p_setupImage:                                          （拿到图后布局）
1002f7298:  sd_setImageWithURL:placeholderImage:options:completed: （最终加载）
```

**结论**：全屏大图的 URL 是 `profileImageUrl + "!original.png"`，后面没有任何「按屏幕尺寸换小图」的改写。原版就是最高画质。

> 佐证：EXP10 真机日志已出现 `full-img cls=…PhotoCell`（说明大图走的就是 `BDPhotoBrowserPhotoCell`），与本轮静态结论一致。

### 1.3 全局 `!original.png` 出现位置（共 5 处）

| 地址 | 归属 | 作用 |
|---|---|---|
| `0x1002f6c6c` | `BDPhotoBrowserPhotoCell setupPhotoData:` | 全屏大图加载 |
| `0x10097b5a8` | `BDPhotoBrowserController preDowloadImgWithModel:` | 大图预取 |
| `0x1004520c0`（`@"%@!original.png"`） | 动态/朋友圈类图片 | 其它业务图片 |
| `0x100ab98f8`、`0x100ab9944` | 另一处业务类 | 同上 |

---

## 2. 缩略图页的降级链（宿主自带，不动）

`-[BDPhotoBrowserBasicCell cachedImage:]`
- imp `0x10040ea98`
- 逐级尝试顺序（实读）：

```
10040eac0:  sharedImageCache → imageFromDiskCacheForKey: (原串)
10040eb08:  cfstring ref: @"!480x720.png"
10040eb64:  cfstring ref: @"!640x960.png"
10040ebc0:  cfstring ref: @"!720x1080.png"
10040ebdc:  cfstring ref: @"!1080x1620.png"
```

**含义**：宿主先找原图，找不到才一级级往下退。这是「先最优后降级」的正确写法，插件改它反而会降质，所以本轮**一行没动**。

同族的格式串还有 `!400x400.png` / `!200x200.png`（列表/头像用），与本任务无关。

---

## 3. 保存画质 = 显示画质（已证实）

`-[BDPhotoBrowserBasicCell p_savePhoto]`
- imp `0x10040c768`

用解析器逐条解出的调用序列（节选）：

```
10040c7a0  isSelf
10040c7ac  targetVC
10040c7bc  fromSource
10040c808  album_ban_save            ← 075 模块已放开（恒 0）
10040c814  feed_pic_ban_save         ← 同上
10040c8f0  toUId
10040c90c  Collect_FULL_IMAGE_PAGE_SAVE_BTN_CLICK:from:
10040c92c  backgroundImageView        ← 屏幕上那张图
10040c93c  image
10040c970  waterMarkText              ← 075 模块已恒 nil
10040c98c  bd_isValid
10040c9f0  _UIImageWriteToSavedPhotosAlbum
10040cbd4  bd_imageWithWaterImage:waterText:position:waterRatio:
```

**结论**：保存写进相册的就是 `backgroundImageView.image`，也就是全屏那张 `!original.png`。既然 EXP10 已经证实大图加载走 `setupPhotoData`（写死 original），**保存拿到的就是原画**，本轮不需要为保存再加任何代码。

> 若要进一步验证，真机一次「保存后看相册文件像素尺寸 vs 屏幕图」即可，日志侧可用 `hi cls=` 行对照。

---

## 4. 视频：客户端没有画质开关（证据缺口）

`BDPhotoBrowserData` 方法表（`/tmp/mdcls.py` 直读，全量已列）只有：

```
-[BDPhotoBrowserData profileIsVideo]
-[BDPhotoBrowserData profileVideoCoverUrl]
-[BDPhotoBrowserData profileVideoPlayUrl]
```

- 没有 `quality` / `hd` / `definition` / `bitrate` / `streamType` 任何字段
- 全二进制里 `V_qnVideoURL` / `V_videoLowBandUrl` 属于其它业务（短视频/直播），不在照片浏览器链上
- 播放 URL 由服务端按清晰度下发，客户端脚本这一层没有「选最高清」的入口

**→ 没有锚点可钩。按任务书「无证据不动」，本轮视频侧零改动，如实标为缺口。**

---

## 5. 原版有没有画质开关（查过，没有）

| 检查项 | 结果 |
|---|---|
| 原版运行日志 `logs/hush-88262996.log`（191 行）+ `hush-c60ef412.log`（5,721 行）grep `hires\|highRes\|origin\|hd[_ -]?url\|高清\|原画\|quality` | **0 命中** |
| TanTa `bluedhush-exchange/` 内原版 dylib 字符串 grep `hires\|highRes\|highQuality\|origin_?pic\|hd_?pic\|bestQuality\|原画\|高清\|画质\|thumb` | **0 命中**（两份我们自己的旧构建也不含） |
| `docs/same-city-swipe-investigation.md` 同批原版材料 | 无画质相关条目 |

**→ 原版没有画质开关、也没有画质锚点。** 这条功能在原版里就是「什么也没做」，因为宿主本来就已经是原画。

---

## 6. 本轮施工（唯一一处）

新增模块 `BHPhotoHiQualityInstall`（并入 `Tweak.xm`，插在所有 `%ctor` 之前）：

| 位置 | 做什么 |
|---|---|
| `-[BDPhotoBrowserController collectionView:willDisplayCell:forItemAtIndexPath:]`（`v@:@@@`） | 门控开时：取 cell 里最像照片的 `UIImageView` → 读它的 `image.size` → 和分页器宽度比较；**只有**「已有图但宽 < 容器宽 × 0.9」或「还没图」时，才用 `modelData.profileImageUrl + "!original.png"` 调 `sd_setImageWithURL:` 重拉一次；同 `(imageView, url)` 只重试一次 |

设计取舍（都对得起证据）：

1. **不做全局换 URL**。宿主已经拼 `!original.png`，再加一层拼接会变成 `!original.png!original.png`，直接 404。
2. **只在真机上真的看出降级时才动作**。正常情况 `image.size.width ≈ 容器宽`，不打请求、只在前 8 次打一行 `q=… ok`。
3. **不去动 `cachedImage:` 降级链**。那是宿主自己的兜底，改了会反而降质。
4. `hi` 日志会带 `url_ok=1/0`，`url_ok=0` 说明这个 cell 的 URL 已含 `!original` 或带 query，下一轮按日志改拼接方式。

### 6.1 门控

新开关 `BHSwitch_hi_quality`（面板「相册」球第 6 个「画质」，默认开）。

### 6.2 真机判据

| 日志 | 判定 |
|---|---|
| `[BHPhotoHQ] install hq.willDisplayCell expected=v@:@@@ actual=v40@0:8@16@24@32 sim_match=1 installed=1` | 装上（必须有） |
| `q=… ok img=1080x1620 need=440` | **拿到的是原画**（宽 > 屏宽，正常） |
| `hi cls=… degraded=1` | 只有这种情况才触发重拉；看之后图有没有变清楚 |
| `hi cls=… missing=1` | 首次进入还没图，属于正常兜底，看后续有没有变清 |
| 打开大图**一行都没有** | 说明这个界面不走 `BDPhotoBrowserController` → 需要 Arue 说一句是从哪进的 |
| `hi-skip reason=no-sd_setImageWithURL` | 说明宿主这个类不是用 SDWebImage 4.x 的快捷方法，下一轮换成 `sd_setImageWithURL:placeholderImage:` |

---

## 7. 校验（三件套）

```
deb    640,094 B  sha256 43d4a8a84c0461c03f849791868028961856b42fd9571a741e2f81225f74af72
dylib  449,720 B  sha256 37dcfa62b456c247e23d6262899b718d0b5105330b6ddaea524b1c2f942e1a78
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64 dynamically linked shared library（单架构）
```

tag 计数：

```
076ALBUMCITY11 = 6
076ALBUMCITY10 = 44     ← 已通功能的日志 tag，保留
076ALBUMCITY9  = 0
074W109EXP12   = 10     ← 白块模块，按「已通不动」保留
```

关键符号：

```
BHPhotoHQ                 8
hq.willDisplayCell        1
BHSwitch_hi_quality       1
hi cls=                   1
hi-skip                   1
"画质"（UTF-16LE）         1
```

编译命令（必须这样，见 EXP10 §5.4）：

```sh
export THEOS=/root/theos
make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64
```

---

## 8. 已通功能一行没动

水印（`BHAlbumExtra`）、截图（`BHScreenshotFix`）、角标、解锁、白块（`BHWhite109Fix`/`074W109EXP12`）、
左右滑与全屏容器（`BHPhotoSwipeFix`，EXP10）、三栏底栏 —— 本轮 `git diff` 只动了：

```
projects/bluedhush/Tweak.xm        +模块 +1 行安装调用
projects/bluedhush/BHSettingsKeys.h +1 个 key
projects/bluedhush/BHSettings.m    +1 个 key 注册
projects/bluedhush/BHOverlay.m     +1 个面板球 + build tag 号
```

同城常显按任务书「影响不大暂放」，本轮未碰。

---

## 9. 沙箱清理（任务书要求报前后）

| 时点 | `df -h /` |
|---|---|
| EXP11 开工（17:48） | `876G 769G 82G 91%` |
| EXP11 收尾（18:15） | `876G 769G 81G 91%` |

`df` 是宿主整机盘不是 16 GiB 配额（2026-12-14 已确认），比值不能当配额读数。

`/root` 体积清单（`du -sm`）：

```
529  /root/Ai-TuTu      503  /root/base22    386  /root/tanta
265  /root/theos        244  /root/cleanw4   237  /root/blued7503.ipa
182  /root/models       172  /root/dump76     65  /root/objc_dump.txt
```

**可清候选（按铁律「删文件先问」，一个都没删）**：

- `/root/base22`（503 MB）旧基线副本
- `/root/tanta`（386 MB）TanTa 旧克隆（本轮查原版材料用它，清之前要确认不再查）
- `/root/cleanw4`（244 MB）白块阶段工作拷贝
- `/root/models`（182 MB）模型文件

合计可腾约 **1.3 GB**。要清哪个、清几项，**等 Arue 点头**。

---

## 10. 交付路径

```
/root/Ai-TuTu/projects/bluedhush/rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb
/root/Ai-TuTu/projects/bluedhush/.theos/obj/BluedHush.dylib
/root/Ai-TuTu/projects/bluedhush/BluedHush.plist
```

TanTa 已推：`bluedhush-exchange/builds/BluedHush.{deb,dylib,plist}`（deb `14f04fc0…`、dylib `fbcedbdf…`）

---

## 11. 下一轮真机最小信息集

1. `[BHPhotoHQ]` 全部行（特别是 `install … installed=`、`q=… ok img=…x… need=…`）
2. 大图页面里有没有出现 `hi cls=` / `degraded=1`
3. 保存一张图后，相册里那张的像素宽高（跟屏幕截图比一下）
4. 视频页有没有任何异常（本轮视频侧零改动，只确认没被误伤）

---

## 12. 铁律自查

- [x] 每项写了证据锚点（文件+地址+实读指令/常量/selector 链），再谈施工
- [x] 原版「没有画质开关」是查出来的（日志 5,912 行 + 字符串 + 注册表 0 命中），不是猜
- [x] 无锚点的视频侧如实写成缺口，没动
- [x] 已通的（水印/截图/角标/解锁/白块/滑动/底栏）代码一行没动
- [x] `installed=0` 不交付：判据写在 §6.2，没装上的会直接打在日志里
- [x] 结果立即推 TanTa
- [x] 删文件先问（§9 只列候选）
- [x] 密钥不落仓库