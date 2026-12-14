# 白块 EXP9 结果：白底缩短 + 筛选下压（build 074W109EXP9）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP8 合并后 HEAD（`520ede9e` 之后） |
| 执行时 origin/main | `8fb5791`（build log，父 = `520ede9e95b021e7890d956dfeb6fbcf575fd508`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 改动（只动两个坐标）

| 项 | EXP8 | EXP9 |
|---|---|---|
| 白底 backing | `{0,110,宽,58}` | **`{0,102,宽,38}`** |
| 筛选行 | `{15,132,425,27}` | **`{15,108,425,27}`** |

- 逐帧校验的目标值同步改成新坐标（display link 每帧比的就是这两个常量）。
- 列表起始位置、header 高度（168）、p_totalHeight、sync 钳位、pager host、显隐逻辑、门控 `BHSwitch_no_nearby_ad` **全部不动**。
- 白底 102–140，筛选 108–135：上面刚好接标题，下面留 5pt 压边。

## §2 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,094 MB | ≈ 27.6% |
| 清理后 | 5,088 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §3 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 626,496 B | `e2375b83c996b8608d3c7ff79503fee498e03a5cb72509192f8ab777ff50e140` |
| BluedHush.dylib | 399,248 B | `eec00fd7d6d1bd89a0775ece0595038ad47045a66cf38aa0dbba7c1943602ebd` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）
- dylib 大小与 EXP8 相同（399,248 B，只改常量不改结构），SHA 已变

## §4 tag / 常量计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP9` | 10 | 本轮 tag |
| `074W109EXP8` / `EXP7` | 0 / 0 | 旧 tag 清零 |
| `074R28-4` | 0 | 旧探针 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `row={15,108,425,27} backing={0,102,440,38}` | 1 | 安装行常量已换新 |
| `displaylink=1` | 1 | 逐帧校验仍在 |
| `CADisplayLink` | 3 | 逐帧代码在位 |
| `vis tag=074W109EXP9` | 1 | 日志点在位 |

## §5 编译踩坑（如实）

1. 本轮只改常量，无编译错误；dylib 体积不变属正常（常量在指令流里，不新增字符串）。
2. 二进制传输继续 `scp -O`，三件套 SHA 与沙箱一致。
3. 注意：含中文的日志串仍是 UTF-16 字面量，校验时按 UTF-16LE 复核过。

## §6 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 白块明显变矮（38 高），筛选贴着标题下沿（y≈108），不再有空一大条
3. **上下滑 10+ 次** → 筛选全程固定 108，不消失、不跟滚
4. 滑到底再回顶 → 不动
5. 下拉刷新两次 → 同上
6. 切同城 → 白底+筛选立刻隐藏，无残留；切回立刻回来
7. 进聊天/我的再返回 → 返回后仍在 108
8. 去广开关关 → display link 停、白底摘、回宿主；开 → 回来
9. 导出 `Documents/BHOverlay.log` 回传
10. 位置还嫌高/嫌低 → 只报「再上/下移几 pt」，下一轮只改 `108` 和 `102`

日志重点：
- `install begin … row={15,108,425,27} backing={0,102,440,38} displaylink=1`
- `pin … frameAfter={15.0,108.0,425.0,27.0}`（首次钉）
- `vis visible=1 host=BDNearbyBViewController`
- 切同城 `hide … 离页隐藏`；关去广 `backing … removed (gate off)`

## §7 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `369c642`（分支 `w109exp9`） |
| Ai-TuTu main 合并 | `3c92e2d8c14a6b0c14a08bb21c6c36f2befe23ca` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 白底/筛选坐标是固定值，换机型或字号要按屏宽/标题高度换算。
- 白底 102–140 会遮住列表顶部 38pt（比 EXP8 少 20pt）。
- 逐帧校验仍有 CPU 成本（门控关即停）。
- 门控关不还原筛选原位置（靠宿主重建）。
- 本轮第一轮；两轮不过即停报告。
