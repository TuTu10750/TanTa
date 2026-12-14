# 白块 EXP7 结果：筛选钉到身边页 VC 视图 + 白底（build 074W109EXP7）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP6 合并后 HEAD（`9b51a1bd` 之后） |
| 执行时 origin/main | `42311a7`（build log，父 = `9b51a1bd6436ab62c1475e973d93e1f1452d7f3f`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 静态核实

- `BDNearbyHeaderView`（class `0x108d25d28`）自有方法表仍只有 `hitTest:withEvent:`，`setFrame:` / `layoutSubviews` 都继承自 `UIView` → 继续 `class_addMethod` 只加本类。
- `BDNearbyMakeFriendsController`（class `0x108d4a430`）在二进制里存在，是身边页主 VC。
- VC 不写死类名：从 header 沿 `nextResponder` 链上溯（最多 64 跳），拿到第一个 `UIViewController` 就用它的 `view`，兼容子类/包装。

## §2 改动清单

### 2.1 保留 EXP6 全部
`p_totalHeight` 277→168、`synchronizeTopHeaderWithHeight:` 恒钳 168、header `setFrame:` 钉 `{0,0,宽,168}`、门控 `BHSwitch_no_nearby_ad`。

### 2.2 筛选改钉滚动层之外
- 宿主树里能找到的 `BDTabSwitchView` 就是权威行；找不到就沿用已钉在 VC 上的那行。
- 目标宿主 = `header` 所属 VC 的 `view`（找不到 VC 才退回 header，并在日志 `host=header` 标明）。
- 不在 VC 视图里 → **reparent**；`frame = {15,132,425,27}`；`hidden=NO`；`bringSubviewToFront`。
- 宿主新建了一行时，旧的摘掉，防重影。

### 2.3 白底 backing
- 不透明白色 `UIView`（`userInteractionEnabled=NO`），`frame = {0,110,宽,58}`（宽 = min(440, VC view 宽)），`insertSubview:belowSubview:` 垫在筛选正下方，挡列表穿透。
- 门控关：backing 摘除（打一行 `backing … removed (gate off)`），恢复宿主行为。

### 2.4 持续校验
- `header layoutSubviews`、header `setFrame:`（宿主每次滚动设 frame 都会走到）、`refreshUI` 三处都调同一个 pin。
- 日志只记真纠正：`pin row=… host=… reparented= moved= hiddenReset= backing=new/moved backingFrame= winBefore= winAfter=`；行彻底丢了只打一次 `row=(lost)`。
- `gW5_inPin` 重入锁：pin 内部改树时不会自锁死（EXP6 踩过）。

### 2.5 切页不残留
筛选与白底都挂在身边页 VC 的 view 上，离页时随 VC view 一起隐藏；不会挂到聊天/我的页的视图树上。

## §3 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,092 MB | ≈ 27.6% |
| 清理后 | 5,086 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是：项目 `.theos`、`/root/pkgchk` 解包临时、旧 deb、旧编译日志。源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 625,384 B | `666ae79293bbe089468fb691dc4692fc11a2ad42d8f7f71c85e40098252d1679` |
| BluedHush.dylib | 399,064 B | `b073d86e3d782d5aba3074e761fa183da092363527fcaf39fa6b6405739a11f6` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag 计数（dylib 内，逐字节）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP7` | 9 | 本轮 tag |
| `074W109EXP6` / `EXP5` / `EXP4` / `EXP3` | 0 / 0 / 0 / 0 | 旧 tag 全清零 |
| `074R28-4` / `074R27P1B` / `074R26M1` | 0 / 0 / 0 | 旧探针 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `header.setFrame` / `header.layoutSubviews` | 1 / 1 | 安装行都在 |
| `backing tag=074W109EXP7` / `pin tag=074W109EXP7` | 1 / 1 | 日志点在位 |
| `tree begin` | 0 | 树 dump 仍删净 |

## §6 编译踩坑（如实）

1. 首版白底插入逻辑写了两段重复判断（`backingNew` 后又判断一次 frame），已合并成一段，避免重复插 view。
2. 二进制一律走 `scp -O`（上一轮 `ssh … base64` 拉 624 KB deb 被截断过），本轮三件套 SHA 与沙箱一致。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 白块没有，筛选在 y≈132，筛选下面有白底挡住列表
3. **上下滑列表 10+ 次**（EXP6 就死在这，筛选被顶到 y≈199）→ 筛选**始终固定 132**，列表从白底下面滚过去
4. **滑到底再回顶** → 筛选不动
5. **下拉刷新两次** → 同上
6. **切页**：进同城/聊天/我的 → **筛选和白底都不许跟过去**（不能残留在别的页面）；返回身边页 → 筛选仍在 132
7. **去广开关 A/B**：关掉 → 白底立刻消失、筛选回宿主行为；再开 → 白底 + 钉死回来
8. 导出 `Documents/BHOverlay.log` 回传
9. 闪退/布局崩 → 回滚 REV22

日志重点：
- `install W109EXP7.header.layoutSubviews … installed=1`
- `pin … host=BDNearbyMakeFriendsController reparented=1 … backing=new … winAfter={15.0,132.0,425.0,27.0}`（第一次钉的时候）
- 滑动中若宿主又抢回 header：会出现 `pin … reparented=1`（说明宿主在抢，下一轮要换更硬的锚）
- 关去广：`backing … removed (gate off)`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `3a78aaf`（分支 `w109exp7`） |
| Ai-TuTu main 合并 | `ec93e452b7cb83fcf199e4fd298b7456b4275fb3` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 白底固定 `{0,110,宽,58}`（宽 ≤440），会遮住列表顶部 58pt；这是任务书要求的挡穿透形态。
- 假设身边页 VC 的 view 从屏幕 y=0 开始（窗口坐标即 132）；若宿主给 VC view 加了导航栏偏移，实际窗口 y 会跟着偏，日志 `winAfter` 会暴露。
- 若宿主每次布局都把筛选行抢回 header，会出现 pin 与宿主互抢（日志会连续打 `reparented=1`），表现为闪烁——那就是下一轮要换锚点的信号。
- 门控关不还原筛选行原位置（靠宿主重建），backing 会摘除。
- 本轮第一轮；两轮不过即停报告。
