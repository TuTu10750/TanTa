# 白块 EXP12 结果：撤 inset 改动 + header 透明（build 074W109EXP12）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP11 合并后 HEAD（`a4afbc02` 之后） |
| 执行时 origin/main | `13433c0`（build log，父 = `a4afbc02b3cdf4633a05fa9ecac2b05e5ac2fbd6`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 改动

### 1.1 撤掉 EXP11 的 inset/offset 改动
- `W11FindList` / `W11FixList` 整段删除；dylib 内 `inset tag` 日志点 = 0，本模块不再读写 `contentInset` / `contentOffset`。
- 回到 EXP10 行为：总高 140、白底 `{0,102,440,38}`、筛选 `{15,108,425,27}`、pager host、逐帧校验、门控 `BHSwitch_no_nearby_ad`。

### 1.2 header 透明法
- `BDNearbyHeaderView` 本体 `backgroundColor = clearColor`（原色非透明才改）。
- 其子视图**除筛选相关子树外**全部 `hidden = YES`（`W7FindRow(s,0)` 命中 TabSwitch 的子树跳过，防止把筛选连带藏掉）。
- 逐帧校验里同步维持（`W12ClearHeader` 在 `W8Ensure` 可见路径调用），宿主把颜色/子视图改回来会立刻被重新压掉。
- 日志只记真纠正：`clear tag=074W109EXP12 n=… cls=… bg=clear subviews=…`，前 10 条逐条、之后每 60 条。

## §2 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,097 MB | ≈ 27.6% |
| 清理后 | 5,091 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §3 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 626,744 B | `cd72f3c11580a5011cf93af1413a36cd9b37ec3749840e84496169f6f718e082` |
| BluedHush.dylib | 399,248 B | `8256180818a0bbe8f7070837138d304690e13d5d39477340cba9845d33d152db` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §4 tag / 代码点计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP12` | 11 | 本轮 tag |
| `074W109EXP11` / `EXP10` | 0 / 0 | 旧 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| `headerClear=1` | 1 | 安装行 |
| `clear tag=074W109EXP12` | 1 | 透明化日志点 |
| `inset tag` | 0 | EXP11 日志点已删净 |
| `displaylink=1` | 1 | 逐帧校验仍在 |

（说明：dylib 里还有 1 处 `contentInset` 字符串来自其它模块的 selector 名，不是本模块代码；本模块源码已 grep 确认无 `contentInset`/`contentOffset`。）

## §5 编译踩坑（如实）

1. 撤代码用整段行替换（186–248 行）而不是逐句删，避免留下半截函数；编译 0 error。
2. 二进制传输 `scp -O`，三件套 SHA 与沙箱一致。

## §6 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 筛选 108、白底到 140，列表紧贴
3. **下滑**（重点，EXP11 就死在这）→ 下拉刷新要正常能拉、松手能弹回，不卡住
4. **上下滑 10+ 次** → 筛选下方透过 header 区看到列表，不再露白块；筛选固定 108
5. 滑到底再回顶 → 无白块
6. 切同城 → 白底+筛选隐藏，无残留；切回 → 回来
7. 进聊天/我的再返回 → 正常
8. 去广开关关 → display link 停、白底摘、回宿主（header 颜色/子视图不再被改）；开 → 回来
9. 导出 `Documents/BHOverlay.log` 回传
10. 还有白块 → 报「白块在筛选上方还是下方、大概几 pt」+ 日志 `clear …` 行

日志重点：
- `install begin … headerClear=1`
- `clear tag=074W109EXP12 n=1 cls=BDNearbyHeaderView bg=clear subviews=…`
- `pin … frameAfter={15.0,108.0,425.0,27.0}`

## §7 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `a1e5c03`（分支 `w109exp12`） |
| Ai-TuTu main 合并 | `2029932c5ac0c7c82f6ce2b977b196b962255470` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 透明法只处理 `BDNearbyHeaderView` 本体与子视图；若白块来自它的父视图（TopFix）背景，需要下一轮再把父层背景也透明化（日志 `clear` 行可对照白块位置判断）。
- 隐藏 header 子视图可能影响宿主依赖这些子视图的点击/动画（header 自身只有 `hitTest:withEvent:`，风险低）。
- 门控关不还原 header 颜色与子视图（靠宿主重建）。
- 本轮第一轮；两轮不过即停报告。
