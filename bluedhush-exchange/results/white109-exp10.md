# 白块 EXP10 结果：总高压到 140（build 074W109EXP10）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | EXP9 合并后 HEAD（`3c92e2d8` 之后） |
| 执行时 origin/main | `61822eb`（build log，父 = `3c92e2d8c14a6b0c14a08bb21c6c36f2befe23ca`）✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |

## §1 改动（只动总高）

| 项 | EXP9 | EXP10 |
|---|---|---|
| `WHITE_BLOCK_TARGET`（p_totalHeight / sync 钳位 / header 钉死） | 168.0 | **140.0** |
| 白底 backing | `{0,102,宽,38}` | 不变 |
| 筛选行 | `{15,108,425,27}` | 不变 |

- `p_totalHeight`：`ret==277.0 → 140.0`
- `synchronizeTopHeaderWithHeight:`：门控开恒钳 140.0
- header `setFrame:`：恒 `{0,0,宽,140}`
- 白底 102–140、筛选 108–135 → 白底底边正好是 header 底边，列表从 140 开始，紧贴筛选下方（5pt 缝）。
- pager host、CADisplayLink 逐帧校验、显隐逻辑、门控 `BHSwitch_no_nearby_ad` 全部不动。

## §2 磁盘清理（§1.3）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,095 MB | ≈ 27.6% |
| 清理后 | 5,089 MB | ≈ 27.6% |
| 腾出 | 6 MB | — |

清的是项目 `.theos`、`/root/pkgchk`、旧 deb、旧编译日志；源码/工具链/分析基座全保留。本来就在 80% 以下。
`df /` 99% 是宿主整机盘，不作判据。

## §3 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 626,488 B | `c39f75e0f36652922007caf8b695d0ab4aaa6dfc7ed8adc4069231081c101554` |
| BluedHush.dylib | 399,248 B | `644e779bc32239dcc0b44dcd2fb427c3a78a1b46fcc66c3ceb35e828f8f4cf5f` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）
- dylib 体积仍 399,248 B（只改常量），SHA 已变

## §4 tag / 常量计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP10` | 10 | 本轮 tag |
| `074W109EXP9` / `EXP8` | 0 / 0 | 旧 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关 |
| 双精度常量 `140.0` | 1 | 新总高已进二进制 |
| 双精度常量 `168.0` | 0 | 旧总高彻底消失 |
| 双精度常量 `277.0` | 1 | 触发值仍在 |
| `row={15,108,425,27} backing={0,102,440,38}` | 1 | 安装行坐标未变 |
| `displaylink=1` | 1 | 逐帧校验仍在 |

## §5 编译踩坑（如实）

1. 只改常量，无编译错误；注释同步改成 140，避免下一轮看日志误判。
2. 二进制传输 `scp -O`，三件套 SHA 与沙箱一致。
3. 校验注意：`38.0`/`108.0` 这类小常量被编码进指令立即数，不在字面量池里，按双精度搜不到是正常的。

## §6 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 筛选贴标题（108），白底到 140 就结束，**列表紧贴筛选下方**，中间那条空白没了
3. 上下滑 10+ 次 → 筛选固定 108，不消失、不跟滚；列表从 140 开始滚
4. 滑到底再回顶 → 不动
5. 下拉刷新两次 → 同上
6. 切同城 → 白底+筛选立刻隐藏，无残留；切回立刻回来
7. 进聊天/我的再返回 → 仍在 108，列表仍贴 140
8. 去广开关关 → display link 停、白底摘、回宿主；开 → 回来
9. 导出 `Documents/BHOverlay.log` 回传
10. 还嫌高/低 → 只说「再压/放几 pt」，下一轮只改 `140.0` 一个数

日志重点：
- `install begin … target=140.0 row={15,108,425,27} backing={0,102,440,38} displaylink=1`
- `hit … ret=277.0 returned=140.0 delta=137.0`
- `sync … hPass=140.0`
- `header … pass={0.0,0.0,440.0,140.0}`
- `pin … frameAfter={15.0,108.0,425.0,27.0}`

## §7 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `df16b58`（分支 `w109exp10`） |
| Ai-TuTu main 合并 | `38eb51420da6886f23df077e5452aea21772ee3f` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 总高 140、筛选 108、白底 102–140 都是固定值，换机型/字号要按屏宽和标题高度换算。
- header 从 168 压到 140，宿主若对 header 高度有其它假设（如吸附点），可能出现新的布局偏差——真机 `header … pass` 行会暴露。
- 逐帧校验仍有 CPU 成本（门控关即停）；门控关不还原筛选原位置。
- 本轮第一轮；两轮不过即停报告。
