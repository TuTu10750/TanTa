# 076ALBUMCITY1 结果：相册提醒 + 保存去水印 + 同城页去除（build 076ALBUMCITY1）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP3 合并后 HEAD（`5c837bfa` 之后） |
| 执行时 origin/main | `e5aaf80`（build log，父 = `5c837bfa106d27ce6d655257ad4cbfb5a9ac0b52`）✓ 一致，未停机 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 白块模块 | 074W109EXP12 一字未动 |
| 隐私相册解锁机制 | 075CITYALBUM3 的机制原样保留（islock→1 / isAccessOpen→0 / lock getter+setter=1 / access 簇） |

## §1 相册提醒（新文件 `BHAlbumExtra.m`）

- 挂点：`BDPersonPrivacyAlbumCollectView -updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums:`（EXP3 已在同一方法上改参数，这里在**同一方法**再挂一层 toast，先调 orig 再弹）。
- 触发条件：门控 `BHSwitch_privacy_album` 开 + 该方法被调用（= 解锁机制生效）。
- **同一主页一次**：去重键 = 对象地址 + photos 条数；另加 **30 秒最短间隔**，防切主页时刷屏。
- 样式：底部胶囊（黑 82% 底、白字、圆角 16、白描边），文案「隐私相册已解锁」，1.6 秒后 0.45 秒淡出。
- 日志：`toast tag=076ALBUMCITY1 n=… key=… islock=… isAccessOpen=… pics=…`

## §2 保存去水印（开关 `BHSwitch_save_no_watermark`，默认开）

### 宿主实据（本轮反汇编，BDPhotoBrowserBasicCell `p_savePhoto` 0x10040c768）
```
backgroundImageView.image → waterMarkText（BDPhotoBrowserController 属性）→ bd_isValid
→ +[UIImage bd_imageWithWaterImage:waterText:position:waterRatio:]   (imp 0x101925f28, 编码 @48@0:8@16@24Q32d40)
→ 返回带水印图 → UIImageWriteToSavedPhotosAlbum
```

### 做法
- 钩 `UIImage` 的类方法 `bd_imageWithWaterImage:waterText:position:waterRatio:`，门控开时**直接返回原图**（不合成水印），保存仍走宿主原路径。
- 保存闸门 Hook12（`is_open_pic_ban_save` / `album_ban_save` / `feed_pic_ban_save`）**一字未动**。
- 日志：`watermark tag=076ALBUMCITY1 n=… bypass text=… pos=… ratio=…`
- 原版对照：`switch_watermark`（面板「去水印存图」）在原版里 12 处引用、是**保存资格闸门**，不是水印合成点；原版是靠放开保存限制间接实现"去水印存图"。我们保留 Hook12 放行 + 额外在合成点兜底。

### 已知
- 该 `UIImage` 分类方法在当前包里静态只有 1 处引用（就是 p_savePhoto 那条链）；安装行日志会打 `installed=1/0`，真机看 `watermark … bypass` 有没有出现即可判断这条链走没走。

## §3 同城页去除（新文件 `BHCityRemove.m`，开关沿用 `BHSwitch_no_samecity_ad`）

### 宿主实据（本轮反汇编）
`BDNearbyBViewController -p_removeSameCityFromLocalIndexTab`（0x100ae0a48）：
```
array → localIndexTab → sort（排序副本）
→ 遍历：读 default_show.integerValue → cmp #0x2 → **type==2 的项跳过不加**（即同城 tab）
→ setLocalIndexTab:(去掉了 type==2 的副本) → setSort: → setDefault_show: 取 firstObject
→ scrollView setContentOffset:animated: 归位
```
即：**宿主自带方法就是"把 type==2（同城）从 index tab 里摘掉并归位"**。

### 做法（严格单 hook + 两道兜底）
1. 主路径：hook `p_removeSameCityFromLocalIndexTab`，门控开时照常调用（并打日志计数）。
2. 兜底 A：`BDNearbyMakeFriendsController -switchToSubpage:` 门控开时不切页。
3. 兜底 B：`BDNearbyScrollView -setContentOffset:` / `setContentOffset:animated:` 门控开时把 x 钳回 0（挡左滑与程序化切页）。
4. 门控关：三条全部原样透传。

### 原版对照
- 老师原版 Hush 5.19.4：`HushNearby.m`、`hooks_final.json`、dylib 字符串、运行日志 **四层对同城/左滑 0 命中**（见 `docs/same-city-swipe-investigation.md` §1）。
- BluedEnhancer 2.20.3：只做「禁左滑」三条 hook（手势 + 偏移双保险），**不用**宿主自带的 `p_removeSameCityFromLocalIndexTab`。
- 本轮取两者之长：**主路径用宿主自带方法**（真正摘页，符合 Arue「同城页去除」的要求），**兜底用 Enhancer 的偏移钳制**（防滑进去）。

### 日志
`samecity tag=076ALBUMCITY1 remove n=… cls=…` / `switchToSubpage blocked` / `offset x=?.?->0 n=…`

## §4 面板

- 「相册」球新增单项球 **「水印」**（`BHSwitch_save_no_watermark`，默认 @YES）。
- 「去广」球里的 **「同城」** 语义改为「同城页去除」（key 不变）。

## §5 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,101 MB | ≈ 27.7% |
| 清理后 | 5,094 MB | ≈ 27.6% |
| 腾出 | 7 MB | — |

## §6 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 632,822 B | `de5d944c069d8a20906038c3f2982d3e6e125e477d7f7656655a05f126a80d1c` |
| BluedHush.dylib | 416,376 B | `c0490c55e733ce66977600ae1b0d70d9ac9173bc10b9d678ca20c369464a34f1` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构 arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §7 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `076ALBUMCITY1` | 21 | 本轮 tag |
| `075CITYALBUM3` | 0 | 旧 tag 清零 |
| `074W109EXP12` | 10 | 白块日志 tag（原样） |
| `BHSwitch_save_no_watermark` | 1 | 新开关 key |
| `BHSwitch_no_samecity_ad` / `BHSwitch_privacy_album` | 1 / 1 | 沿用 key |
| `BHCityRemove` / `BHAlbumExtra` | 9 / 8 | 两个新模块日志前缀 |
| `p_removeSameCityFromLocalIndexTab` | 2 | 安装行 + 日志 |
| `bd_imageWithWaterImage` | 1 | 水印兜底安装行 |
| 「隐私相册已解锁」 | UTF-16 1 处 | 中文日志/文案按 UTF-16 存（ASCII 搜不到属正常） |

## §8 编译踩坑（如实）

1. `BHCityRemove.m` 首版没 import `BHSettingsKeys.h`，`BHKeyNoSameCityAd` 未声明 → 补 import 后过。
2. 中文文案被 clang 存成 UTF-16（`__TEXT,__ustring`），校验要按 UTF-16LE 搜。

## §9 真机清单

1. 覆盖安装 `BluedHush.deb`
2. 悬浮球 →「相册」球应有「保存」「隐私」「水印」三个球
3. **提醒**：进别人主页 → 隐私相册解锁生效时，底部弹一次「隐私相册已解锁」；**换另一个主页再弹一次**，同一主页来回进出不重复
4. **保存去水印**：长按照片 → 保存 → 存的图**没有水印**；关掉「水印」球再存 → 水印回来
5. **同城去除**：身边页上方城市入口应消失；左滑**进不去**同城页；关掉「同城」球 → 入口回来、左滑能进
6. **白块不回退**：身边页刷两下，筛选仍在 108
7. **相册仍解锁**：隐私相册照片可看（EXP3 机制不动）
8. 导出 `Documents/BHOverlay.log`

日志重点：
- `install begin build=076ALBUMCITY1`
- `[BHAlbumExtra] install album.toast.updatePrivateAlbum … installed=1`、`save.watermark.strip … installed=?`
- `[BHCityRemove] install city.p_removeSameCityFromLocalIndexTab … installed=?`、`city.switchToSubpage(guard)`、`city.setContentOffset(clamp)`
- `toast n=… key=… pics=…` / `watermark … bypass n=…` / `samecity … remove n=…` / `offset x=?.?->0`

## §10 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `f1ab5fe`（分支 `albumcity1`） |
| Ai-TuTu main 合并 | `0ac050c0ee4a398ea65a3fe4d44ab7c98aae1639` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §11 已知限制

- 提醒文案与样式是朴素实现（底部胶囊），不是逐像素复刻原版面板 toast；原版 `hooks_final.json` 里没有相册提醒 hook 的登记（属于原版面板自绘 UI，不属于宿主 hook），因此无"抄原版代码"的对象。
- 去水印兜底依赖 `bd_imageWithWaterImage…` 被调用；若真机日志 `watermark` 行从未出现，说明该链在 7.50.3 里没走（或走了别的合成路径），需要下一轮再探。
- 同城主路径是调宿主自带方法；`type==2` 是按反汇编 `cmp #0x2` 判定，未在真机确认本地 index tab 里同城项的值就是 2（日志会打 `remove n=` 计数，能反证）。
- 门控关时三条全部透传，不做状态还原。
- 本轮第一轮。