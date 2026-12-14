# 白块 EXP8 结果：筛选钉 pager 层 + CADisplayLink 逐帧校验（build 074W109EXP8）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP7 合并后 HEAD（`ec93e452` 之后） |
| 执行时 origin/main | `4886b78`（build log，父 = `ec93e452b7cb83fcf199e4fd298b7456b4275fb3`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 静态核实

- `BDNearbyBViewController` 在二进制里存在（pager owner，有 `searchBar` / `searchTableView` 等）。
- 宿主不写死层级：先从 header 沿 `nextResponder` 找当前 VC，再沿 `parentViewController` 上溯（最多 16 跳）找类名含 `BDNearbyBViewController` 的那个，用它的 `view`；找不到才退回最上层父 VC。
- `BDNearbyHeaderView` 自有方法表仍只有 `hitTest:withEvent:`，`setFrame:` / `layoutSubviews` 继续 `class_addMethod` 只加本类。

## §2 改动清单

### 2.1 保留 EXP7 全部
`p_totalHeight` 277→168、`synchronizeTopHeaderWithHeight:` 恒钳 168、header `setFrame:` 钉 `{0,0,宽,168}`、门控 `BHSwitch_no_nearby_ad`。

### 2.2 host 上移一层
- 目标宿主 = `BDNearbyBViewController.view`（pager 层，不跟 contentOffset 走）。
- 筛选 `BDTabSwitchView` reparent 到该 view，`frame={15,132,425,27}`；白底 backing `{0,110,min(440,view宽),58}` 垫在下面，`userInteractionEnabled=NO`。
- 宿主新建行时旧行摘掉，防重影；找不到 VC 才退回 header（日志 `host=` 会写明实际类名）。

### 2.3 逐帧校验（CADisplayLink）
- `CADisplayLink` 挂在 main run loop 的 `NSRunLoopCommonModes`，target 是专用 ticker 对象（不持有 VC，避免环）。
- 每帧只做便宜判断：行 superview 是否 == host、frame 是否 == `{15,132,425,27}`、hidden 是否为真、backing 是否在位；漂移才动手复位 + bringToFront。
- 快速路径：行已经在 host 上就不做递归树搜索，只扫 header 直接子视图（防宿主新建行）。
- 可见性：`host.window` 存在、host 窗口 x≈0、header 窗口 x≈0（同城页横向偏移即判定离页）。
- 离页：筛选与 backing 一起 `hidden=YES`，日志打 `hide … 离页隐藏`；返回后下一帧自动恢复并复位。
- 门控关：invalidate display link、摘掉 backing，恢复宿主行为。

### 2.4 日志节流
- 只记纠正与显隐切换；纠正前 20 次逐条，之后每 60 次一条（防 60fps 刷爆日志）。

## §3 磁盘清理（§1.4）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,093 MB | ≈ 27.6% |
| 清理后 | 5,087 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 626,488 B | `c9b803f637d80c0b61b9382622241d6b1c4e87ec7d5c0021fd5f70f0f5131f51` |
| BluedHush.dylib | 399,248 B | `75a03a777262138c0f7f863ae847cebdcaaa64ed329b61dd924e94f62100ef2e` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag / 日志点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP8`（UTF-8） | 10 | 本轮 tag（纯 ASCII 日志串） |
| `074W109EXP7` / `EXP6` / `EXP5` / `EXP4` | 0 / 0 / 0 / 0 | 旧 tag 全清零 |
| `074R28-4` / `074R27P1B` / `074R26M1` | 0 / 0 / 0 | 旧探针 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `displaylink=1` | 1 | 安装行 |
| `CADisplayLink` | 3 | 逐帧校验代码在位 |
| `vis tag=074W109EXP8` / `pin tag=074W109EXP8` / `backing tag=074W109EXP8` | 1 / 1 / 1 | 日志点 |
| `parentViewController` | 1 | pager 上溯代码在位 |
| `tree begin` | 0 | 树 dump 仍删净 |

注意：含中文的日志串（如 `hide … 离页隐藏`）clang 存成 **UTF-16** 字面量，按 ASCII 搜不到，需按 UTF-16LE 搜（本轮已实测存在 1 处）。

## §6 编译踩坑（如实）

1. 含中文的 `BHLog` 格式串会被存成 UTF-16（`__TEXT,__ustring`），二进制按 UTF-8 搜会误判“日志点丢失”；校验脚本要同时搜 UTF-16LE。
2. `CADisplayLink` 的 target 会强引用，ticker 用独立单例对象、不持有 VC，避免把页面钉在内存里。
3. 二进制传输继续 `scp -O`（base64 over ssh 会截断），本轮三件套 SHA 与沙箱一致。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 白块没有，筛选在 y≈132，下面白底挡住列表
3. **上下滑 10+ 次 + 快速甩** → 筛选全程固定在 132，不许消失、不许跟着滚
4. **滑到底再回顶** → 筛选不动
5. **下拉刷新两次** → 同上
6. **切同城页** → 筛选和白底立刻隐藏，同城页看不到残留；切回身边 → 立刻回来
7. **进聊天/我的再返回** → 返回后筛选在 132，不残留到聊天页
8. **去广开关 A/B**：关 → display link 停、白底摘除、恢复宿主；开 → 逐帧钉回来
9. 导出 `Documents/BHOverlay.log` 回传
10. 闪退/发热/掉帧 → 回滚 REV22（逐帧校验有 CPU 成本，异常先报）

日志重点：
- `install begin … displaylink=1`
- `vis visible=1 host=BDNearbyBViewController headerWin={0.0,…}`
- 首次钉：`pin n=1 row=…_TabSwitchView host=BDNearbyBViewController reparented=1 backing=1/0 …`
- 滑动中若宿主抢行：会出现 `pin … reparented=1`（节流后每 60 次一条）
- 切同城：`hide … 离页隐藏`；切回：`vis visible=1`
- 关去广：`backing … removed (gate off)`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `0b1c3d0`（分支 `w109exp8`） |
| Ai-TuTu main 合并 | `520ede9e95b021e7890d956dfeb6fbcf575fd508` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- CADisplayLink 每帧跑一次（60/120Hz），有固定 CPU 成本；只在门控开 + 页面存在时运行，关掉即 invalidate。
- 可见性靠“host/header 窗口 x≈0”判断；若同城页不是横向位移而是别的切换方式，会判成“仍可见”→ 需要真机日志 `vis` 行确认。
- 若宿主每帧都把筛选抢回 header，会与 display link 互抢（日志连续 `reparented=1`），表现可能闪烁——那是下一轮换锚的信号。
- 白底遮列表顶部 58pt，任务书要求的挡穿透形态。
- 门控关不还原筛选原位置（靠宿主重建），backing 会摘除。
- 本轮第一轮；两轮不过即停报告。
