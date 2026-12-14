# 白块 EXP6 结果：header layoutSubviews 持续校验补钉（build 074W109EXP6）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP5 合并后 HEAD（`1b2b15c6` 之后） |
| 执行时 origin/main | `22aa9c5f70cfb2df380506215f62560673f5c7fe`（仅 build log，父 = `1b2b15c660219016368cb60bab9a9c29d905f1f4`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 静态核实（§1.2 要求：核 objc_meta）

`BDNearbyHeaderView`（class `0x108d25d28`，ro `0x1080873f0`）自有方法表仍然只有：

- `-[BDNearbyHeaderView hitTest:withEvent:] @40@0:8{CGPoint=dd}16@32`，IMP `0x100653274`

**没有自有 `layoutSubviews`，也没有自有 `setFrame:`** → 两者都继承自 `UIView`，只能 `class_addMethod` 到本类，`method_setImplementation` 会把全 App 的 UIView 一起改掉。运行时安装前核编码（`v@:`、`v@:{CGRect={CGPoint=dd}{CGSize=dd}}`），不符即 STOP。

## §2 改动清单

### 2.1 保留 EXP5 全部
- `p_totalHeight` 277→168（门控 `BHSwitch_no_nearby_ad`）
- `synchronizeTopHeaderWithHeight:` 恒钳 168
- `BDNearbyHeaderView setFrame:` 恒 `{0,0,宽,168}`

### 2.2 新增：header layoutSubviews 持续校验
- `W5EnsureOwnMethod(headerCls, @selector(layoutSubviews), "v@:", …)` → `class_addMethod` 到 `BDNearbyHeaderView`。
- 每次布局：先跑宿主原实现，再校验筛选行 `BDTabSwitchView`：
  - 不在 header 子树（被摘/被移走）→ **reparent 回 header**
  - `frame ≠ {15,132,425,27}` → **复位**
  - `hidden == YES` → **hidden=NO**
  - 统一 `bringSubviewToFront`
- 重入保护 `gW5_inPin`：pin 内部改视图树时不会再触发一轮 pin。
- 日志只记**真纠正**：`pin row=… reparented= moved= hiddenReset= frameBefore= frameAfter= …`；行彻底找不到时只打一次 `row=(lost)`，不刷屏。
- 门控关：layoutSubviews 直接透传，pin 不动任何视图。

### 2.3 refreshUI 校验保留
`refreshUI` 之后仍校验一次（兜底），日志规则同上（只在纠正时打）。

## §3 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,089 MB | ≈ 27.6% |
| 清理后 | 5,085 MB | ≈ 27.6% |
| 腾出 | 4 MB | — |

清的是：项目 `.theos` 缓存、`/root/pkgchk` 解包临时、旧 deb、旧编译日志。源码、工具链（/root/theos + iPhoneOS16.5.sdk）、分析基座（dump76/base22/cleanw4）全保留。本轮本来就在 80% 以下（27.6%），清理只是守规矩。
`df /` 99% 是宿主整机盘，不作判据。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 624,510 B | `042d53deb981a8ea22642a5e6d385bcf6d3dfd4cd9e2c365f2839829c8b9ccdf` |
| BluedHush.dylib | 399,048 B | `6da92c2072bb723db37e65da22f2f35413bd1e7aac1767975672320850cca783` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（Mach-O cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag / 符号计数（dylib 内，逐字节）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP6` | 8 | 本轮 tag |
| `074W109EXP5` / `EXP4` / `EXP3` / `EXP2` / `EXP1` | 0 / 0 / 0 / 0 / 0 | 旧 tag 全清零 |
| `074R28-4` / `074R27P1B` / `074R26M1` | 0 / 0 / 0 | 旧探针 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `header.setFrame` / `header.layoutSubviews` | 1 / 1 | 两个安装行都在 |
| `pin tag=074W109EXP6` | 1 | 纠正日志点 |
| `tree begin` | 0 | 树 dump 仍为删净状态 |

## §6 编译踩坑（如实）

1. 首版 `w5_headerLayoutSubviews` 在调用 pin 前就把 `gW5_inPin=YES`，导致 pin 直接短路返回（自己把自己锁死）→ 改成锁只在 pin 内部改视图树时持有。
2. `ssh … base64` 拉 624 KB 的 deb 被截断（603,387 B，base64 报 `truncated input`）；改 `scp -O` 一次过，SHA 与沙箱一致。以后二进制一律 scp。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 白块没有，筛选在 y≈132
3. **反复上下刷列表 10+ 次**（EXP5 就死在这，筛选会丢）→ 筛选一直在、白块不冒
4. **滑到底再回顶** → 筛选仍在初始位置
5. **下拉刷新两次** → 同上
6. **换页返回**：同城/聊天/我的 各回一次 → 筛选不丢
7. **去广开关 A/B**：关掉 → 恢复宿主行为；再开 → 又焊死
8. 导出 `Documents/BHOverlay.log` 回传
9. 闪退/布局崩 → 回滚 REV22

日志重点：
- `install W109EXP6.header.layoutSubviews … sim_match=1 definedSelf=0 addMethod=1 installed=1`
- `install W109EXP6.header.setFrame … installed=1`
- 刷动时若宿主摘行：`pin row=… reparented=1 moved=0 hiddenReset=0 …`（只在这种时候出现，平时静默）
- `header n=… orig=… pass={0.0,0.0,440.0,168.0}`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `2231fdb`（分支 `w109exp6`） |
| Ai-TuTu main 合并 | `9b51a1bd6436ab62c1475e973d93e1f1452d7f3f` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 在 `layoutSubviews` 里 reparent/addSubview 会多触发一轮布局；有 `gW5_inPin` 兜底，但极端情况下可能出现一次多余布局（不影响显示）。
- `{15,132,425,27}` 仍是固定值，换机型/字号可能要按屏宽换算。
- 门控关不还原（靠宿主重建），与 EXP2–EXP5 一致。
- 本轮第一轮；两轮不过即停报告。
