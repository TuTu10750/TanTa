# 白块 EXP11 结果：列表 contentInset 对齐 140（build 074W109EXP11）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP10 合并后 HEAD（`38eb5142` 之后） |
| 执行时 origin/main | `872cb2e`（build log，父 = `38eb51420da6886f23df077e5452aea21772ee3f`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 真机问题与改法

EXP10 静态贴合，但滑动时筛选与列表之间露白：列表的 `contentInset.top` 还按旧高度 168 算，内容起点比 header 底边低 28。

- 逐帧校验里新增列表修正：找到身边页里**最大的竖向 UIScrollView**（排除横向 pager：`contentSize.width <= bounds.width*1.5`，且 `contentSize.height > bounds.height*1.2`）。
- `contentInset.top` 统一改成 **140.0**（= 新总高）。
- 顶部静止时把 `contentOffset.y` 归到 `-140.0`（原为 -168），只在**非拖拽/非减速/非跟踪**时纠正，避免打断用户滑动。
- 修正只在新值不一致时动手，日志记 `insetBefore/insetAfter/offsetBefore/offsetAfter`，前 10 次逐条、之后每 60 次一条。
- 其余机制全部保留：总高 140、白底 `{0,102,440,38}`、筛选 `{15,108,425,27}`、pager host、CADisplayLink、显隐、门控 `BHSwitch_no_nearby_ad`。

## §2 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,096 MB | ≈ 27.6% |
| 清理后 | 5,090 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §3 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 627,174 B | `b2ce2221158051098aaa52617a21c3aa77b729d8c6daceb366fe5aacb33ebe5d` |
| BluedHush.dylib | 399,264 B | `d56cee18bf374c8ce7e1390d06d4f2dc594eae8594951d4cb0d0b5be812f0d97` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §4 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP11` | 11 | 本轮 tag |
| `074W109EXP10` / `EXP9` | 0 / 0 | 旧 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `inset=140.0` | 1 | 安装行 |
| `inset tag=074W109EXP11` | 1 | 修正日志点 |
| `contentInset` | 1 | 属性访问代码在位 |
| `displaylink=1` | 1 | 逐帧校验仍在 |

## §5 编译踩坑（如实）

1. 只加一段 inset 修正，无编译错误。
2. 列表定位加了限频重试（找不到时每 15 帧再找一次），避免页面还没建好时每帧递归扫树。
3. 二进制传输 `scp -O`，三件套 SHA 与沙箱一致。

## §6 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 筛选 108、列表紧贴 140，静态无白块
3. **上下滑 10+ 次**（重点，EXP10 就死在这）→ 筛选下方**直接是列表**，中间不再露白条
4. 滑到底再回顶 → 无白块，筛选不动
5. 下拉刷新两次 → 刷新后仍贴合
6. 切同城 → 白底+筛选隐藏，无残留；切回 → 回来
7. 进聊天/我的再返回 → 仍贴合
8. 去广开关关 → display link 停、白底摘、回宿主（列表 inset 不再改）；开 → 回来
9. 导出 `Documents/BHOverlay.log` 回传
10. 还有白块 → 报「白块高度大概几 pt」+ 日志里 `inset …` 行的 before/after

日志重点：
- `install begin … inset=140.0`
- `inset tag=074W109EXP11 n=1 cls=UITableView insetBefore=168.0 insetAfter=140.0 offsetBefore=-168.0 offsetAfter=-140.0`
- 若宿主每帧改回 inset：会周期性出现 `inset …` 行（节流后每 60 次一条）

## §7 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `4fb39e7`（分支 `w109exp11`） |
| Ai-TuTu main 合并 | `a4afbc02b3cdf4633a05fa9ecac2b05e5ac2fbd6` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 列表靠启发式定位（最大竖向滚动视图）；若同页有多个竖向列表（如内嵌二级列表），可能选错，日志 `cls=` 会暴露。
- 只改 `contentInset.top` 与顶部静止偏移，不改 `contentSize`/`contentOffset` 其它分量。
- 用户正在拖拽/减速时不动 offset，避免手感被打断；因此松手瞬间可能看到一次 1–2 帧的旧位置。
- 门控关不还原 inset（宿主 refresh 会自己重设）。
- 本轮第一轮；两轮不过即停报告。
