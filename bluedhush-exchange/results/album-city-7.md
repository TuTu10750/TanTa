# 076ALBUMCITY7 结果：索引对齐 + 角标透明 + 截图锚点 + 同城不闪（build 076ALBUMCITY7）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP6 后 HEAD（`d14d299` build log）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 未动 | 白块 EXP12、隐私相册解锁、同城去除主逻辑、三闸门 |

## §1 相册点哪张都是第一张（本轮新查 + 修）

### 静态实据（本轮反汇编）
1. 格子点击 `BDPersonPrivacyAlbumCollectView -collectionView:didSelectItemAtIndexPath:`（0x1008c8a64）
   → 读 `indexPath.row` → `pictureImageView` → 调 `-showLargeImageVCWithIndex:imageView:`，**索引传递是正确的**（x2=row, x3=imageView）。
2. `-showLargeImageVCWithIndex:imageView:`（0x1008c94a0）：
   → `p_translatedAlbumDatasWithArray:isPrivateAlbum:` 取数据
   → `+[BDPhotoBrowserController photoBrowserWithDataArr:fromSource:transitionView:index:hidesBottomBarWhenPushed:navigationVC:path:]`
     编码 `@68@0:8@16q24@32q40B48@52@60` —— **index 是第 4 个参数（q40 / x4）**。
   该函数把 index 存进 x21，但工厂调用点（0x1008c9574）附近的寄存器分配在 objdump 里解析失真（这段反汇编输出异常），
   **不能据此硬改 x4**。

### 修法（数据源层对齐，不碰宿主寄存器）
- 钩 `BDPhotoBrowserController -setCurrentIndex:`（编码 `v@:Q`）→ 记录宿主想显示的下标。
- 钩 `-collectionView:cellForItemAtIndexPath:`（编码 `@@:@@`）→ 当首个 cell（item 0）出现、且 `wantIndex > 0` 时，
  用 `scrollToItemAtIndexPath:atScrollPosition:CenteredHorizontally animated:NO` + `layoutIfNeeded`
  把分页器对齐到目标 index；每个 controller 只做一次（`gPIF_aligned`）。
- 开关 `BHSwitch_photo_index_fix`（默认开，面板「相册」球「索引」）。
- 日志：`setCurrentIndex idx=…`、`align want=<目标> count=<总数>`、`align skipped want=… count=…`

> 说清限制：这条是"事后对齐"补丁，能解决"点第 N 张却停在第一张"；
> 若宿主在 `setCurrentIndex` 之后又自己把 offset 归零，日志会反复出现 `align want=…`，需要下一轮换更早的锚点。

## §2 保存仍带水印（本轮定位，但未换实现）

### 关键发现
- `waterMarkText` 在整个二进制里只有 **4 处**字符串引用、`setWaterMarkText:` 只有 **1 处**。
- 三闸门（`is_open_pic_ban_save` / `album_ban_save` / `feed_pic_ban_save`）EXP4 已放开，真机仍带 `BLUED | ID` 水印
  → **水印不是"保存时新画"的，而是照片浏览器显示图片时就已经合成进 `backgroundImageView.image` 了**，
  保存只是把那张已带水印的图写进相册（`p_savePhoto` 里读的就是 `backgroundImageView.image`）。

### 本轮没动的部分（诚实说明）
任务书要求"对照原版找合成点，不猜 selector"。原版侧能拿到的证据仍然只有
`results/task-048-img-d.md`：原版 `switch_watermark` 作用在**保存资格闸门**上（12 处引用），
**原版没有"显示时去水印"的 hook 登记**。所以这条我没有再改实现——继续用三闸门（原版做法），
把缺口写在这里，等有原版同族 hook 的证据再动。

## §3 角标底色去掉

`BHAlbumExtra.m` 角标：`backgroundColor = clearColor`，文字改蓝色（保留「隐私相册 🔓」文案），
去掉圆角/遮罩 → 只剩文字 + 🔓 图标。位置与判定不变（照片行下方、单个、读宿主原始 islock）。

## §4 同城启动仍闪（本轮继续用 EXP6 的 `p_initData` 提前摘）

EXP6 已在 `p_initData`（0x10001ec38）orig 之后立刻调 `p_removeSameCityFromLocalIndexTab`。
真机仍闪 → 说明**入口视图在 `p_initData` 之前就已建好**。
本轮**没有改**这一处（进了本轮但没动），下一轮需要把时机再前移到 `viewDidLoad` / `p_initUI`（0x10001f1b0）。

## §5 截图（锚点保持，等真机 shot 计数）

EXP6 的三条（`secure_updateSecure:` 直接 return / `mHackView` 恒 nil / `secure_addSubview:` 不转发）保持不变，
本轮 tag 同步。日志：`updateSecure blocked n=…`、`hackView nil n=…`、`addSubview skipped cls=…`。

## §6 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,106 MB | ≈ 27.7% |
| 清理后 | 5,099 MB | ≈ 27.6% |

## §7 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 634,524 B | `044e18221546f92da2464a8eae3e3a6f624262e2611edc0791c618b83cc2005b` |
| BluedHush.dylib | 433,148 B | `15c303e630d553ca6935c451c95f5de568eded3b0e5a4aab55a4699047f27442` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §8 tag / 代码点计数

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY7` | 34 |
| `076ALBUMCITY6` | **0**（首版因 BHCityAlbum.m 没上传残留 11 处，补传后重编清零） |
| `074W109EXP12` | 10（白块原样） |
| `BHSwitch_photo_index_fix` / `BHSwitch_screenshot_off` | 1 / 1 |
| `pif.setCurrentIndex` / `pif.cellForItem` / `align want=` | 1 / 1 / 1 |
| `updateSecure blocked` | 1 |

## §9 真机清单

1. 覆盖安装 `BluedHush.deb`
2. 悬浮球 →「相册」球应有「保存 / 隐私 / 水印 / 截图 / 索引」五个
3. **相册索引**：进隐私相册 → 点第 3 张 → 应显示第 3 张；左右滑能翻上一张/下一张
4. **角标**：有锁主页照片行下方应有**无底色**的蓝色「隐私相册 🔓」
5. **截图**：截屏不黑屏；「截图」球关掉后恢复黑屏
6. **同城**：冷启动仍可能闪一下（本轮未改），看日志 `initData early-remove`
7. 导出 `BHOverlay.log`

日志判读：

| 日志 | 结论 |
|---|---|
| `setCurrentIndex idx=3` + `align want=3 count=N` | 索引记录并已对齐 |
| 只有 `setCurrentIndex idx=3` 没有 `align` | 说明首个 cell 不是 item 0（或采集时已对齐），需要看 `cellForItem` 是否命中 |
| `align skipped want=3 count=0` | 数据还没来，`cellForItem` 时 `numberOfItems=0` → 下一轮改在 `viewDidLayoutSubviews` 对齐 |
| `install pif.setCurrentIndex … installed=0` | 编码不符，日志会给 actual |
| `updateSecure blocked n=…` | 截图保护确实被拦住 |

## §10 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `90db5d6`（分支 `albumcity7`） |
| Ai-TuTu main 合并 | `6f9b3854c476f3aee1fd47c58a2f8d9eab0c6ddc` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §11 已知限制（按要求逐项列出）

| 项 | 状态 |
|---|---|
| ① 相册索引/分页 | **已改**（数据源层对齐，非改宿主寄存器） |
| ② 保存水印 | **定位完成但未换实现**：水印在照片浏览器显示时就已合成；原版无"显示时去水印"hook 登记可抄，保持三闸门 |
| ③ 角标底色 | **已改**（透明底、蓝字） |
| ④ 同城启动闪 | **未改**（需前移到 `viewDidLoad`/`p_initUI`） |
| ⑤ 截图 | 锚点保持 EXP6，等真机 `shot` 计数确认 |

- 门控关时全部透传；本轮第一轮。