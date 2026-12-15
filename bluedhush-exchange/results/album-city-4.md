# 076ALBUMCITY4 结果：单角标 + 原版三闸门去水印 + 启动即无同城（build 076ALBUMCITY4）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | 076ALBUMCITY3 合并后 HEAD（`0b368c92` 之后） |
| 执行时 origin/main | `6bd21f0`（build log，父 = `0b368c92b7ba656e0a70f5fd5382c270790477bf`）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 未动 | 白块 EXP12、隐私相册解锁（islock→1 / access 簇） |

## §1 角标只留一个（居中、照片行下方）

EXP3 是给**每个照片 cell** 各挂一个标签 → 一排照片出好几个角标。

本轮改法：
- 标签容器从 `cell` 换成 **`cell.superview`（照片行容器）**，全局只保留一个：
  ```
  host = cell.superview ?: cell;
  if (host != gABBadgeHost) { 摘掉旧 host 上的标签; gABBadgeHost = host; }
  ```
- 位置改成**水平居中**：`x = (host.width - 84)/2`，`y = 封面图 maxY + 2`（封面不在同一容器时用 `convertRect:toView:` 换算），超出容器时贴底。
- 显示判定仍读**宿主原始 islock**（EXP3 的缓存 `BHAlbumBadgeRecordRawLock`，不读被我们改写的 getter）。
- 开关 `BHSwitch_privacy_album` 关 → 隐藏。

日志：`badge tag=076ALBUMCITY4 n=… rawLock=<原值> locked=0/1 album=<类名>`

## §2 去水印改走原版保存三闸门（放弃猜 selector）

EXP3 的 `bd_imageWithWaterImage…` 路线整体**删除**（dylib 内该字符串计数已为 0）。

改走原版真实闸门（出处：`results/task-048-img-d.md`，对原版 dylib 的 DIRECT 级反汇编）：

| 闸门 | 类 | 宿主 imp | 原版行为 |
|---|---|---|---|
| `is_open_pic_ban_save` | `BDGlobalConfig` | 0x10011bd50 | 读 `switch_watermark`，为真时放行 |
| `album_ban_save` | `BDPhotoBrowserBasicCell` | 0x10040f40c | 为真 → **return 0**（保存禁令=NO） |
| `feed_pic_ban_save` | `BDPhotoBrowserBasicCell` | 0x10040f42c | 同上 |

本轮：三条都在 `BHSwitch_save_no_watermark` 开时**恒返 0 / NO**，关时原样透传。
- 保存资格由此完全放开 → 保存走宿主原路径，水印合成时的判定键（`waterMarkText`）随保存资格一起失效。
- 日志每次都打：`watermark tag=076ALBUMCITY4 gate=<闸门名> n=… orig=<原值> -> <新值>`
  → **three gate 行的 orig 值能直接看出宿主本来禁不禁**。

## §3 同城启动即不显示（治"先显示几秒再消失"）

### 找到真正的源头（静态实据）
`BDNearbyBViewController -p_initData`（0x10001ec38）：
```
… setLocalIndexTab:(indexing_top_bar 的副本)
→ 读 +[… ABTest_SameCityMoveToDiscoveryExperiment]
→ cbz 直接跳过  p_removeSameCityFromLocalIndexTab（0x10001ecdc 的调用）
```
即：**"把同城 tab 从 index tab 摘掉"本来就在建页最开始执行**，EXP3 的兜底（手势/偏移/点击）都属于事后补丁 → 入口已经画上去才被拦，才出现"先显示后消失"。

### 本轮做法
`CRInstall(@"BDNearbyBViewController", @"p_initData", …)`：在 orig **之后立刻**调一次
`p_removeSameCityFromLocalIndexTab`（与宿主自己的调用点同一阶段，此时还没上屏）。
→ 城市入口从一开始就不出现，不闪。

另保留 EXP3 的四道兜底：
1. `BDNearbyScrollView -gestureRecognizerShouldBegin:`（自家 pan 返 NO）
2. `setContentOffset:` / `setContentOffset:animated:`（x 钳 0）
3. `BDNearbyMakeFriendsController -switchToSubpage:`（拦点击）
4. `p_removeSameCityFromLocalIndexTab` 钩（保留计数日志）

日志：`initData early-remove n=…` / `remove n=…` / `gesture blocked n=…` / `offset x=…->0` / `switchToSubpage blocked`

## §4 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,104 MB | ≈ 27.7% |
| 清理后 | 5,097 MB | ≈ 27.6% |

## §5 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 632,962 B | `86c2988825fd45aa7fac093501972451be30372f14db765a4e619c301431004d` |
| BluedHush.dylib | 416,484 B | `6069910d88bada68aca353895857ae2c43dfa0037dc536eac2b8afb001fd47bc` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §6 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `076ALBUMCITY4` | 24 | 本轮 tag |
| `076ALBUMCITY3` | **0** | 旧 tag 清零（首版编译残留 11 处来自 BHCityAlbum.m 未同步，重编后为 0） |
| `074W109EXP12` | 10 | 白块日志原样 |
| `bd_imageWithWaterImage` | **0** | 猜 selector 路线已删净 |
| `save.gate.is_open_pic_ban_save` / `save.gate.album_ban_save` / `save.gate.feed_pic_ban_save` | 1 / 1 / 1 | 三条闸门安装行都在 |
| `initData early-remove` | 1 | 启动即摘 tab |
| `gate=%s` | 1 | 闸门日志 |

## §7 编译踩坑

1. 删掉 `bd_imageWithWaterImage` 路线后，`ABInstallClassMethod` / `ab_waterImage` / `gABOrigWaterImage` 变未使用 → `-Werror` 风险，已整段删除。
2. 首版编译 `BHCityAlbum.m` 里 tag 仍为 EXP3（11 处），二进制 tag 计数 13/11 混着；统一后重编（现 24/0）。

## §8 真机清单

1. 覆盖安装 `BluedHush.deb`
2. **角标**：进有锁相册的主页 → 照片行下方**只有一个**居中「隐私相册 🔓」；无锁主页不显示；关「隐私」球 → 消失
3. **去水印**：主页照片 / 动态 / 聊天 / 相册浏览器 分别长按保存 → 存的图都没有 `BLUED | ID` 水印
4. **同城**：冷启动直接进身边页 → 城市入口**一开始就不在**（不许"先出现几秒再消失"）；左滑进不去
5. 白块、隐私相册解锁不回退
6. 导出 `Documents/BHOverlay.log`

日志判读：

| 日志 | 结论 |
|---|---|
| `initData early-remove n=1` | 建页阶段就摘了同城 tab |
| `badge … rawLock=1 locked=1` | 宿主原始有锁，角标应显示（只一个） |
| `watermark gate=is_open_pic_ban_save orig=1 -> 0` | 宿主本来禁止保存，被我们放开 |
| `gate=album_ban_save orig=1 -> 0` / `feed_pic_ban_save orig=1 -> 0` | 对方开了相册保护，被我们放开 |
| 三条 gate 全是 `orig=0 -> 0` | 本来就没禁，说明水印不是禁令产生的 —— 看是否还带水印，若带则水印另有合成点，下一轮再找 |
| `gesture blocked` / `offset x=…->0` | 左滑拦截在跑 |

## §9 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `32c7714`（分支 `albumcity4`） |
| Ai-TuTu main 合并 | `ab0ed5f8a4d89c03b57a1c14bc8585f56037b8c3` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §10 已知限制

- 角标依赖 `updatePrivateAlbum` 被调用过；缓存命中直接渲染的主页可能没有 `badge` 行。
- 三闸门路线是**放开保存资格**（原版做法），不是"擦掉已画上的水印"；如果水印不是由保存资格产生（三条 gate 都 orig=0），仍会带水印 → 那时需要回到合成点另行处理。
- 同城 `p_initData` 阶段调用依赖开关在启动时已读得到（NSUserDefaults 默认为 YES，正常）。
- 门控关时全部透传；本轮第一轮。