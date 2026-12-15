# 076ALBUMCITY6 结果：按原版锚点解除截图保护（build 076ALBUMCITY6）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP5 后 HEAD（`87eba5b` build log，父 = EXP5 合并）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 未动 | 白块 EXP12、隐私相册解锁、同城去除（EXP4 已成功）、角标（EXP5 已定位位置） |

## §1 锚点（Arue 指定，非本轮猜测）

**`BDSecurityView -secure_updateSecure:`** —— 原版注册表里的截图保护锚点。

宿主实据（本轮反汇编，Blued 7.50.3）：

| 项 | 值 |
|---|---|
| 类 | `BDSecurityView`（安全层容器） |
| 方法 | `-secure_updateSecure:` imp `0x101a3099c`，编码 `v20@0:8B16` |
| 同族方法 | `setup` / `layoutSubviews` / `secure_addSubview:` / `getWeakContentView` / `dealloc` |
| 属性 | `mRootLayer`、**`mHackView`（防截屏遮挡层）**、`mWeakContent` |
| 实现 | `mov w0,#2; mov w1,#13; … bl`（环境判断）→ `cbz w0` **直接 return**（不启用保护）；否则取子层 → 调 `update` 把遮挡层挂上 |

引用方（宿主）：`BDPhotoBrowserPhotoCell -setIsScurity:`（0x1002f6a3c）→ `bd_securityView` → `secure_updateSecure:`
同类还有 `BDPhotoBrowserOpenAlbumCell`、`BDMessageViewController`、`BDTavernChatingViewController`、`BDAutoDestoryImageViewController`。

## §2 做法（三条，全部只作用在 `BDSecurityView` 自身）

| # | 钩点 | 门控开时行为 | 日志 |
|---|---|---|---|
| ① 主锚点 | `-secure_updateSecure:` | **直接 return**（安全层永不启用） | `updateSecure blocked n=… secure=… cls=…` |
| ② 兜底 | `-mHackView` getter | 恒返 **nil**（取不到遮挡层） | `hackView nil n=…`（前 5 次） |
| ③ 兜底 | `-secure_addSubview:` | **不转发**（不往里塞遮挡内容） | `addSubview skipped cls=…` |

- 新开关 `BHSwitch_screenshot_off`（默认开，面板「相册」球「截图」）。
- **没有碰全局 `UIView` / `UIScrollView`**，三条都装在 `BDSecurityView` 这一个类上，不会误伤照片浏览器分页手势或别的页面。
- 门控关：三条全部原样透传。

## §3 关于 EXP5 的三处遗留（本轮状态说明）

| 项 | EXP5 定位 | 本轮 |
|---|---|---|
| 截图黑屏 | 宿主自带 `BDSecurityView` 安全层（工程内 `Scurity` 0 命中，不是我们插的） | **已按锚点解决**（§2） |
| 翻页"上一张/下一张无反应" | 照片浏览器是 `collectionView` 横向分页（`BDPhotoBrowserController scrollViewDidScroll:` 0x100982d54）；我们的 `setContentOffset` 钩子装在 **UIScrollView** 上但**按实例类名过滤**（`R26Cls(self) != BDNearbyScrollView → return`），理论不碰照片浏览器 | 未改（先看截图解除后是否随之恢复；若仍不翻页，下一轮再查 `BDPhotoBrowserBasicCell gestureRecognizerShouldBegin:` 0x10040e950） |
| 同城仍闪一下 | `p_initData`（0x10001ec38）里宿主自己调 `p_removeSameCityFromLocalIndexTab`，`ABTest_SameCityMoveToDiscoveryExperiment` 为假时 `cbz` 跳过；我们的钩子在 orig 之后调 | 未改（这一轮没碰；下一轮把时机前移到 `viewDidLoad`/`p_initUI`） |
| 三闸门水印 | 三条 gate 的 `orig` 被放开，但水印仍合成 → 说明水印不由保存资格产生 | 未改（本轮聚焦截图；下一轮回合成点） |

## §4 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,105 MB | ≈ 27.7% |
| 清理后 | 5,098 MB | ≈ 27.6% |

## §5 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 633,616 B | `3131ee80626233f541f78cb2369c5290c64db31d85b7bbf850483794954c6e5a` |
| BluedHush.dylib | 416,612 B | `227b9e02ef4701c25b11d5b0c3bcc7e386729a7f244ed840641c31118aa2ccb9` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §6 tag / 代码点计数（dylib 内）

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY6` | 29 |
| `076ALBUMCITY4` / `076ALBUMCITY5` | 0 / 0 |
| `074W109EXP12` | 10（白块日志原样） |
| `BHSwitch_screenshot_off` | 1 |
| `BDSecurityView` | 2（类名查找 + 日志） |
| `shot.secure_updateSecure` / `shot.mHackView` / `shot.secure_addSubview` | 1 / 1 / 1（三条安装行都在） |

## §7 真机清单

1. 覆盖安装 `BluedHush.deb`
2. 悬浮球 →「相册」球应有「保存 / 隐私 / 水印 / 截图」四个
3. **截图**：照片浏览器 / 聊天页 / 动态详情 分别截屏 → **不再黑屏**，看到什么截出来就是什么
4. 关「截图」球 → 再截一张 → 应恢复黑屏（A/B 验证）
5. 白块、隐私相册解锁、同城去除、角标 不回退
6. 导出 `Documents/BHOverlay.log`

日志判读：

| 日志 | 结论 |
|---|---|
| `install shot.secure_updateSecure … installed=1` | 主锚点装上了 |
| `updateSecure blocked n=…` 有出现 | 宿主每次要启用安全层都被拦住 → 截图应不黑 |
| **完全没有 `updateSecure blocked`** | 说明宿主的截屏保护不走 `BDSecurityView`（或用了别的类）→ 下一轮换锚（`BDPhotoBrowserPhotoCell -setIsScurity:` 0x1002f6a3c 或 `-isScurity` getter） |
| `install … installed=0 (STOP)` | 签名不匹配，日志会打 actual 编码，照它改 |
| `hackView nil n=…` | 兜底生效（遮挡层取不到） |

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `b7dfa94`（分支 `albumcity6`） |
| Ai-TuTu main 合并 | `38ef582130e7d2b41ea0b781ea449b7fbb50a030` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 三条钩子只在 `BDSecurityView` 上；若宿主另有一套截屏保护（例如 `BDPhotoBrowserPhotoCell` 自己建的黑层），需要再补一条。
- 解除后**任何页面**截屏都不再被拦——这是开关语义，关掉即恢复。
- 门控关全部透传；本轮第一轮。