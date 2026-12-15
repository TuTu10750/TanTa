# 076ALBUMCITY9 结果：三项待修 + 编码修正（build 076ALBUMCITY9）

## §0 基线与已通项

| 项 | 值 |
|---|---|
| 任务书基线 | EXP8 后 HEAD（`d9c94a1` build log）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 已通不动 | 水印无、截图不黑、角标底色、相册解锁、白块 EXP12 |

---

## §1 `save.gate.is_open_pic_ban_save` installed=0 → 编码修正

### objc_meta 原文
```
46086:BDGlobalConfig is_open_pic_ban_save q16@0:8     ← 返回 long
16024:BDPhotoBrowserBasicCell album_ban_save i16@0:8  ← 返回 int（本来就是对的）
16026:BDPhotoBrowserBasicCell feed_pic_ban_save i16@0:8
```

| 项 | 值 |
|---|---|
| 宿主真实编码 | `q16@0:8` |
| 归一化 | **`q@:`** |
| EXP8 写的 | **`B@:`** ← 返回类型写成 BOOL，永远不匹配 |

### 修法
- expect 改 `q@:`，替换函数改为 `long ab_isOpenPicBanSave(id, SEL)`，日志用 `%ld`。
- 另两条 `album_ban_save` / `feed_pic_ban_save` 的 `i16@0:8` 本来就是对的，不动。

---

## §2 照片"上一张/下一张"翻不动（真值 currentIndex=3 索引已对）

### 现状
真机已确认 `currentIndex=3` 正确（EXP8 的 `v@:q` 钩子生效），但**显示没对齐、也翻不动**。

### 本轮加的时机
EXP8 只在 `collectionView:cellForItemAtIndexPath:` 里对齐（要求 `ip.item == 0`）。
真机上首 cell 未必是 item 0 → 对齐永远不会触发。

新增：钩 `BDPhotoBrowserController -viewDidLayoutSubviews`（`v@:`），每次布局后：
- 找 controller 下第一个 `UICollectionView`
- `numberOfItemsInSection:0 > wantIndex` 时才对齐
- `scrollToItemAtIndexPath:atScrollPosition:CenteredHorizontally animated:NO` + `layoutIfNeeded`
- 最多尝试 60 次（防抖），对齐成功后置 `gPIF_aligned`

日志：`align-layout want=… count=…`（成功）/ `align want=… count=…`（cellForItem 路径）

### 诚实说明
"翻不动"是**手势层**问题还是**分页内容**问题，静态没法区分。本轮只修了"显示对齐"这一半；
如果真机上对齐后**仍然**不能左右滑，说明是 `UIScrollView` 的 pan 手势被别的钩子拦了
（嫌疑：`BHProbeRev26M.m:639` 装在 `UIScrollView` 上的 `setContentOffset:` / `gestureRecognizerShouldBegin:`），
下一轮把那条探针钩子关掉即可——本轮没动，避免误伤身边页。

---

## §3 同城"进去一直显示，点一下才消失"

EXP8 的三处 `p_removeSameCityFromLocalIndexTab` 都只改**模型数组**，屏幕上的 tab 视图已经画好就不会撤。

### 本轮新增：视图层兜底
- 新增 `cr_hideCityViews()`：递归扫子树，类名含 `SameCity` / `CityTab` / `CitySwitch`，或 `UILabel.text` 含「同城」→ `hidden = YES`
- 调用时机：`viewDidLoad` / `p_initUI` / `BDNearbyTopFixView -refreshUI`（门控 `BHSwitch_no_samecity_ad`）
- 日志：`hide-view cls=<类名>`、`early-remove@viewDidLoad|@p_initUI`

### 诚实说明
「同城 tab 视图」到底是哪个类，静态没有直接证据（宿主没有 `SameCityTab` 之类的类名可对）。
本轮按类名/文案模糊匹配，日志 `hide-view cls=…` 会打出真实类名——
**真机看到这行就是找到了**，下一轮可以把它写成精确类名。

---

## §4 底部"发现"入口没了 → **去广误伤，已修**

### 根因（代码直读）
`Tweak.xm` 的「底栏」开关（`BHSwitch_clean_tabbar`）：
```objc
static NSArray *BDHook_KeepMainTabs(NSArray *orig) {
    if (orig.count != 5) return orig;
    return @[orig[0], orig[3], orig[4]];      // ← 原 1(直播)、2(发现) 都被删掉
}
```
以及 `setViewControllers:animated:` 里同时跳过 `BDLiveTabController` **和** `BDNewFindListViewController`。
5 个 tab 只剩 3 个 → **发现入口消失**，且消息/我的的徽章索引也要重映射。

### 修法
- 保留下标 `[0, 2, 3, 4]`（只摘掉 1=直播，**保留 2=发现**）
- VC 过滤只跳 `BDLiveTabController`，`BDNewFindListViewController` 不再跳过（`(void)findClass;` 保留引用避免 unused 警告）

### 如果还缺
那说明「发现」是被**别的**开关删的（如 `BHSwitch_no_nearby_ad` 的扫藏路径），
真机可先关「底栏」球做 A/B：关掉后发现有、开着没有 → 就是这条。

---

## §5 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,108 MB | ≈ 27.7% |
| 清理后 | 5,102 MB | ≈ 27.6% |

## §6 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 635,678 B | `0e7c2fa647acdbe4d61a20cd3e85313f07ad44695ec055c063b71c89b933f9e8` |
| BluedHush.dylib | 449,604 B | `82df3277d566407a0032eee390b3c74c1dbd3414c621cb6b623c9abdf8e95fbe` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §7 tag / 代码点计数

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY9` | 38 |
| `076ALBUMCITY8` | **0**（首版残留 17 处，全部补传重编后清零） |
| `074W109EXP12` | 10 |
| **`q@:`** | 2（正确的闸门编码） |
| `save.gate.is_open_pic_ban_save` | 1 |
| `align-layout` | 1 |
| `hide-view cls=` | 1 |

## §8 编译踩坑

1. `cr_hideCityViewsInstall` 定义在使用点之后 → `-Wimplicit-function-declaration`，加前置声明后过。
2. 首版漏传 `BHAlbumExtra.h` / `BHCityAlbum.m` 等 6 个文件，二进制残留 17 处 EXP8 tag；全部补传重编后清零。

## §9 真机清单 + 判据

| 项 | 判据 | 失败含义 |
|---|---|---|
| 闸门编码 | `install save.gate.is_open_pic_ban_save expected=q@: actual=q16@0:8 sim_match=1 installed=1` | 仍 0 → 日志 actual 是真编码 |
| 索引对齐 | `align-layout want=3 count=N` | 无此行 → 找不到 UICollectionView，下轮换 `viewDidAppear` |
| 翻页 | 对齐后能左右滑 | **能对齐但不能滑** → 探针 `setContentOffset` 钩子在拦（`BHProbeRev26M.m:639`），下轮关掉 |
| 同城 | `hide-view cls=<类名>` + 进去不显示 | 无此行 → 类名/文案不匹配，需要真机 dump |
| 发现入口 | 底部 4 个 tab（身边/发现/消息/我的） | 仍缺 → 关「底栏」球 A/B |

## §10 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `9698c4e`（分支 `albumcity9`） |
| Ai-TuTu main 合并 | `8d90e6e272b392c3664d4c01906ba3a6274a0765` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §11 逐项状态

| 项 | 本轮 |
|---|---|
| `save.gate` 编码 | **已修**（`q@:`，按 objc_meta 原文） |
| 索引显示对齐 | **已加 `viewDidLayoutSubviews` 对齐**；翻页手势未动，附判据 |
| 同城启动/常显 | **已加视图层 `hidden` 兜底 + 三处 early-remove**；类名待真机日志确认 |
| 底部发现 | **已修**（底栏开关只摘直播，保留发现） |