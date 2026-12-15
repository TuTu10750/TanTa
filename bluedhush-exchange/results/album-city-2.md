# 076ALBUMCITY2 结果：角标 + 全局去水印 + 同城去除（build 076ALBUMCITY2）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | 076ALBUMCITY1 合并后 HEAD（`0ac050c0` 之后） |
| 执行时 origin/main | `f202d5c`（build log，父 = `0ac050c0ee4a398ea65a3fe4d44ab7c98aae1639`）✓ 一致，未停机 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 白块 / 相册解锁 | 074W109EXP12 / 075CITYALBUM3 机制均未动 |

---

## §1 先说缺口（任务书 §0「查不到原版证据不许猜，先报缺口」）

### 1.1 原版「隐私相册 🔓」角标：**原版侧查不到证据**

| 查了什么 | 结果 |
|---|---|
| 原版运行日志 `bluedhush-sandbox-data/03-original-plugin-logs/hooo`、`hooo.1`（19,478 行）| grep `AlbumTag` **0 命中**；grep `隐私相册` **0 命中**；`updatePrivateAlbum`/`privacy_photos_has_locked` **0 命中**。任务书提到的 `hooo:7550` 那行实为 `[ProfileIntel] 附近属性栏…`（身边页属性栏日志），**不是角标逻辑** |
| 原版 dylib `project-sync/baseline-53/BluedHush-53.dylib` | `HushInstallPrivacy` 的注册表 11 条隐私 replacement 的 imp 全部超出文件大小（函数体不在该文件），**角标相关 replacement 无法反汇编** |
| 宿主二进制 | `"隐私相册 🔓"` 字面量：UTF-8 / UTF-16 **0 命中**（`🔓` U+1F513 也是 0）；宿主里 `隐私相册` 只有 6 处，全部是"S超级呼唤/个性卡片/上传提示"类文案，与角标无关 |
| 仓库文档 | `hooks_final.json`、`enh-hooks.json` **不在仓库里**；`docs/`、`results/` 全仓 grep `AlbumTag` 只有 1 处提及（`plan.md` 里的"角标三数"是 Hush 自己的 Gallery 统计角标，不是这个 UI） |

**结论：原版角标的位置/文案/判定逻辑，我手上没有任何可复核的原始证据。** 本轮按 Arue 截图描述做了一版合理实现（见 §2），但**这段不是抄原版**，标注为「按截图描述实现」。

### 1.2 原版「全局去水印」：**原版没有"全局"做法**

`results/task-048-img-d.md`（对原版 dylib 的 DIRECT 级反汇编记录）结论：
- 原版判定键是 `switch_watermark`（`0x2390c8`，12 处引用），它作用于 `album_ban_save` / `feed_pic_ban_save` / `is_open_pic_ban_save` —— 全是**保存资格闸门**；
- 原版 `-- 去水印存图` 行说明是"保存时去水印、解除保存限制"，即**靠放开保存限制间接实现**，没有"在合成点去掉水印"的 hook。

所以我们做的"在 `bd_imageWithWaterImage…` 上返回原图"是**自研路线**，不是抄原版。这轮把它从"只隐私相册"扩到"全 app 所有走水印合成的路径"——证据见 §3。

### 1.3 同城去除：原版也没有"去除"，只有 Enhancer 的"禁滑"

`docs/same-city-swipe-investigation.md`：原版 Hush 5.19.4 四层（源码/注册表/字符串/日志）对同城/左滑 **0 命中**；Enhancer 2.20.3 只有「禁滑」三条 hook，页还在。本轮按 Enhancer 方式重做（§4），并给出 EXP1 为什么没生效的实据。

---

## §2 提醒改角标（`BHAlbumExtra.m` 重写）

- **删除 EXP1 的底部胶囊全屏 toast**（`ABShowToast`/`BUToast` 相关代码全部移除，dylib 内 `toast` 字样归零）。
- 新做法：hook `BDHomePageAlbumCell -setUserAlbum:isSelf:`，之后在 **cell 内、封面图下方**加一个 `UILabel`：
  - 文案「隐私相册 🔓」，字号 10，蓝底（`#2878F0`）白字，圆角 6，高 14、宽 84，左对齐 6pt；
  - 位置 = `pictureImageView` 的 `maxY + 2`，超出 cell 时贴底；
  - 显示判定读模型 `privacy_photos_has_locked`（也有 `status` 兜底）：**非 0 才显示**，为 0 隐藏；
  - 开关 `BHSwitch_privacy_album` 关 → 一律隐藏。
- 通过 `viewWithTag:` 复用同一个 label（`0x7E31002`），不会重复叠。
- 日志：`badge tag=076ALBUMCITY2 n=… locked=0/1 album=<模型类名> self=…`

## §3 全局保存去水印（`BHAlbumExtra.m`）

### 静态实据（Blued 7.50.3，`__text` 全扫 + `__la_symbol_ptr` 解析）
`UIImageWriteToSavedPhotosAlbum` 共 **13 个调用点**，逐个反查到归属：

| 调用点 | 归属方法 | 是否先合成水印 |
|---|---|---|
| 0x10040c9f0 / 0x10040cc0c | `BDPhotoBrowserBasicCell -p_savePhoto` | **是**（读 `waterMarkText` → `bd_imageWithWaterImage…`） |
| 0x10162c190 / 0x10162c1d4 | `_TtC5Blued21BDVirtualSnapShotView -layoutSubviews` | **是**（同一合成方法） |
| 0x1002c1fbc | `BDWebViewController -p_downImageWithUrl:` | 否（`bd_downloadImageWithUrlString:` 拿到已渲染图直接存） |
| 0x1009cb974 | `BDPartnerDynamicImageSharePreviewController -p_saveImageToAlbum` | 否 |
| 0x100b83e54 / 0x100b84034 | `BDPersonBgChangeView -saveBtnClick:` | 否（图取自 `bgImgView.image`） |
| 其余 6 处 | SDK 内部（TXLiteAV / SC / 直播） | 否 |

### 做法
钩 `+[UIImage bd_imageWithWaterImage:waterText:position:waterRatio:]`（`@48@0:8@16@24Q32d40`），开关开时**直接返回原图** → **所有**走水印合成的保存路径（主页/动态/聊天/相册浏览器）都无水印。
保存资格闸门（Hook12 `is_open_pic_ban_save` / `album_ban_save` / `feed_pic_ban_save`）**不动**。
日志：`watermark tag=076ALBUMCITY2 n=… bypass text=… pos=… ratio=…`

## §4 同城页去除（`BHCityRemove.m` 重做）

### EXP1 为什么没生效（实据）
- `BDNearbyBViewController -p_removeSameCityFromLocalIndexTab`（0x100ae0a48）在 7.50.3 里 **`bl` 调用点 0 命中、selref 引用 0 命中** → **死代码**，钩它永远不会触发。
- 它就算被调到，也只改 `localIndexTab` 模型（`default_show==2` 的项跳过），**不动分页容器/宽 880/手势**。
- 左滑进同城走的是 `BDNearbyScrollView` 的 pan 手势 + `setContentOffset`，不经过 `switchToSubpage`（那是点击入口），所以 EXP1 只拦点击入口也拦不住滑。

### 本轮做法（四条，门控 = `BHSwitch_no_samecity_ad`）
1. `BDNearbyScrollView -gestureRecognizerShouldBegin:` —— 若是**自家 pan 手势**（`self.panGestureRecognizer`），返回 **NO**（禁左右切页）。
2. `BDNearbyScrollView -setContentOffset:` / `setContentOffset:animated:` —— x 钳回 0（挡程序化切页）。
3. `BDNearbyMakeFriendsController -switchToSubpage:` —— 拦点击入口。
4. 仍保留 `p_removeSameCityFromLocalIndexTab` 钩（宿主将来若启用它照样生效）。

关开关时四条全部原样透传。
日志：`gesture blocked n=…` / `offset x=?.?->0 n=…` / `switchToSubpage blocked` / `remove n=…`

## §5 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,102 MB | ≈ 27.7% |
| 清理后 | 5,095 MB | ≈ 27.6% |

## §6 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 632,818 B | `7f8eed0a4b402527be3426fc0c45902dbd48dda54fe7aff8eab9b990133236a8` |
| BluedHush.dylib | 416,316 B | `afb75872653873851da453d26bf6ed6e65daf034aa3239c6fc73ed7404cf9059` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §7 tag / 代码点计数（dylib 内）

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY2` | 22 |
| `076ALBUMCITY1` | **0**（旧 tag 清干净，第一版二进制里残留 11 处，统一后重编） |
| `074W109EXP12` | 10（白块日志，原样） |
| `gestureRecognizerShouldBegin` | 3 |
| `badge tag=076ALBUMCITY2` / `watermark tag=076ALBUMCITY2` | 1 / 1 |
| `BHCityRemove` / `BHAlbumExtra` | 10 / 8 |

## §8 编译踩坑（如实）

1. `ABAssetModel` 定义后没用到 → `-Werror,-Wunused-function`，删掉后过。
2. 第一版标签没同步 `BHCityAlbum.m` / `BHSettingsKeys.h`，二进制里 11 处旧 tag 残留；统一为 `076ALBUMCITY2` 后重编复验（现为 0）。

## §9 真机清单

1. 覆盖安装 `BluedHush.deb`
2. **角标**：进别人主页 → 照片行下方应出现蓝底小标签「隐私相册 🔓」；**不再有全屏弹窗**；无锁相册不显示；关「隐私」球 → 角标消失
3. **全局去水印**：主页照片 / 动态 / 聊天 / 相册浏览器 分别长按保存 → 存的图都无水印；关「水印」球再存 → 水印回来
4. **同城**：身边页上方城市入口应消失；左滑**进不去**同城页；关「同城」球 → 入口回来、左滑能进
5. 白块不回退（筛选 108）；隐私相册仍解锁
6. 导出 `Documents/BHOverlay.log`

日志重点：
- `[BHAlbumExtra] badge n=… locked=1 album=<类名>` ← 角标有没有命中
- `[BHAlbumExtra] watermark … bypass n=…` ← 水印有没有被拦
- `[BHCityRemove] gesture blocked n=…` / `offset x=…->0` ← 左滑拦没拦
- `install city.gestureRecognizerShouldBegin … installed=?`

**如果「同城」还是能进去**：看日志里有没有 `gesture blocked` / `offset x=`。两条都没有 → 说明同城页切换不经 `BDNearbyScrollView` 的 pan/offset，需要下一轮换锚点（`subViewControllerUpstairScroll:offsetY:` 一类的子页联动路径）。
**如果角标没出现**：看 `badge` 行有没有打；没打说明主页照片行用的是别的 cell 类（`BDHomePageAlbumCell` 之外），需要真机 dump 一个 cell 类名再定。

## §10 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `74d855f`（分支 `albumcity2`） |
| Ai-TuTu main 合并 | `9a0770f4b8b4904f2c228976f8f37abcc7494795` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §11 已知限制

- **角标**：原版无任何可复核证据（§1.1），本轮按截图描述实现；文案/位置/配色如需精确复刻，请给一张原版截图量像素。
- **去水印**：只覆盖"走 `bd_imageWithWaterImage…` 合成"的路径；若还有别的合成函数（如直播截图水印），日志里 `watermark` 行不出现就说明那条路没走。
- **同城**：若宿主用非 `BDNearbyScrollView` 的容器切页（如 `subViewControllerUpstairScroll:` 联动），需要换锚点。
- 门控关时全部透传，不做状态还原；本轮第一轮。