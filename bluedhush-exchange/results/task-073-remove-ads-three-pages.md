# task-073-remove-ads-three-pages · 去广三页（按真机 BHViewDump 真实类名）

- task_id: 073 · build tag `073-20261207`
- 执行时间：2026-12-07 16:56–17:05 +0800
- 基线：Ai-TuTu `830f5026`（072，BHOverlay.m 2306 行）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`ea548198`（Ai-TuTu main，三个提交：`ef1eb008` BHRemove.h/.m → `11e0826e` BHOverlay 接线 → `ea548198` Makefile）

---

## §1 数据来源（先读 dump，不凭记忆）

五份真机 dump 已从 TanTa `bluedhush-exchange/dumps/` 取回并逐行读过：

| 文件 | 页 | 行数 | 用到的结构 |
|---|---|---|---|
| BHViewDump-20261207-164221.txt | 身边 | 1859 | `BDNearbyTopFixView`(L1492) → `BDNearbyTopFixCallTableViewCell`(L1499) / `BDNearbySceneMatchingTableViewCell`(L1600) / `Blued.BDNearbyTopFixNowView`(L1663, hidden=1) / `BDNearbyTopFixAtTheMomentView_V2`(L1687) |
| BHViewDump-20261207-164229.txt | 聊天 | 629 | `BDSessionCallLiveHeader`(L455) → 2×`BDSessionCallLiveCardView`(L457 x=15 / L472 x=223) + `BDSessionCallLiveItemCell`(L488) |
| BHViewDump-20261207-164236.txt | 我的 | 365 | `BDMineHeaderView3`(L70) 是头部；其余 cell：`BDMineBannerCell`(L13) / `BDMineBannerTwoImageCollectionViewCell`(L18) / `BDOtherServiceCollectionCell`(L32) / `BDLiveServiceCollectionCell3`(L52) / `BDMineServiceCollectionCell3`(L212) / `BDMineWalletCollectionCell3`(L229) / `BDHealthServiceCollectionCell`(L241) / `BDMenHealthCareCenterCollectionViewCell`(L298)；创作有光轮播在 `BDOtherServiceCollectionCell` 内部（L48 `BDCarouselView`）与 `BDMineVipCarouselCardView`(L200) |

---

## §2 实现（路线 B：隐藏 + 尺寸归零 + 父容器重排）

新增 `BHRemove.h/.m`（`Makefile` 的 `BluedHush_FILES` 已加），`BHOverlay setup` 末尾 `[BHRemove install]`。

### 2.1 手段说明（为什么选 B 而不是 A）

任务书首选 A（数据源返回空）。但 dump 只有类名 + frame，**没有 VC 类、没有数据源方法名**，宿主侧的数据源方法（`numberOfItems` / `cellForRow` 之类）在 dump 里完全不可见，硬写 replacement = 猜。按 §2 的“找不到的类不许硬编码猜测”纪律，改用 B，并**只对 dump 里真实出现的类出手**。

### 2.2 机制（幂等，可重复触发）

`BHRemove` 每 0.6s 扫一次前台 key window 整棵视图树：

- 命中目标类 → `hidden = YES` + `frame = {x, y, 0, 0}`（**尺寸归零，不是只 hidden**）；
- 立刻让父容器重排：父是 `UITableView` → `beginUpdates/endUpdates`；`UICollectionView` → `performBatchUpdates:nil completion:nil`；其他 → `setNeedsLayout + layoutIfNeeded`；
- 每个类只在第一次命中时打一行 `[BHRemove] removed <类名>`，不刷屏；
- 每轮扫描前先查开关：`no_dating_banner` / `no_carousel` / `no_nearby_ad` 全关时直接返回（**关掉开关 = 目标恢复出现**，满足 3.4 回归可验证）。

### 2.3 目标清单与开关归属

| 页 | 类名（dump 行号） | 开关 |
|---|---|---|
| 身边 | `BDNearbySceneMatchingTableViewCell` / `BDNearbySceneMatchingItemView`（L1600/1603/1613/1623） | `no_dating_banner` |
| 身边 | `BDNearbyTopFixNowView`（L1663，“等你聊天”候选） | `no_dating_banner` |
| 身边 | `BDNearbyTopFixCallTableViewCell`（L1499，呼唤条） | `no_dating_banner` |
| 身边 | `BDNearbyTopFixAtTheMomentView_V2`（L1687） | `no_dating_banner` |
| 聊天 | `BDSessionCallLiveHeader` / `BDSessionCallLiveCardView` / `BDSessionCallLiveItemCell`（L455/457/472/488） | `no_dating_banner` |
| 我的 | `BDMineBannerCell`（L13）/ `BDMineBannerTwoImageCollectionViewCell`（L18，BLUED X 横幅候选项） | `no_dating_banner` |
| 我的 | `BDMineServiceCollectionCell3`（L212，更多服务）/ `BDMineWalletCollectionCell3`（L229，钱包）/ `BDOtherServiceCollectionCell`（L32，其他服务）/ `BDHealthServiceCollectionCell`（L241，健康服务）/ `BDMenHealthCareCenterCollectionViewCell`（L298）/ `BDLiveServiceCollectionCell3`（L52，直播频道） | `no_dating_banner` |
| 我的 | `BDMineVipCarouselCardView`（L200）/ `BDCarouselView`（L48，创作有光轮播） | `no_carousel` |
| 深圳入口 | dump 里**没有找到**任何城市/深圳类名（已全文检索 `City`/`ChoseCity`/`深圳` 相关均 0 命中） | **未定位**（`no_nearby_ad` 已就绪，类名未知） |

### 2.4 保留项（未动）

- `BDMineHeaderView3` + `BDMineHeaderStatItemView` + `BDMineHeaderBadgeLabel`（个人头部、关注/粉丝/来访、编辑资料 pill）—— **全部保留**。
- `BDMarqueeView`（身边 L1505，hidden=1）与 `BDMineMarqueeView`：未确认是不是广告跑马灯，按 §1.4 保留。
- `BDMineVipPurchasePrivilegeCardView` / `BDMineVipPrivilegeCardView` / `BDMineVipOperateView` / `BDMineVipPendingPayCardView`：这些是头部 VIP 卡内部视图（在 `BDMineHeaderView3` 下），任务书只要求去“其余区块”，VIP 卡属头部 —— **保留**，并在结果里写清（若 Arue 要连 VIP 卡一起去，另开）。

---

## §3 未定位清单（如实记录，未硬编码）

| 目标 | 找过的位置 | 结论 |
|---|---|---|
| 「深圳」城市入口 | 164221 全文检索 TopFix / 导航栏 / 顶部区域；检索 `City`、`ChoseCity`、`BDNearbyTopCity` 等候选类名 | **dump 里无对应节点**（只有 `BDNearbyTopFixView` 及其子 cell，没有独立城市按钮类）→ 留待下一份 dump（需要 Arue 在三击时停在带深圳按钮的状态） |
| 「呼唤 + 超级曝光」 | 164236 头部之外逐 cell 列出（L13–L298） | 没有名为 Call/Boom/Exposure 的独立 cell；`BDMineServiceCollectionCell3` 内可能有，但层级里只看到通用 UIView，无法确认 → 与“更多服务”一并处理（已隐藏整块） |
| 「带你聊天」到底是 `BDNearbyTopFixNowView` 还是 `AtTheMomentView_V2` | 两者都在 TopFixView 内：NowView(L1663, hidden=1) 含 4 个 `BDNearbyTopFixNowCell` + 1 UIControl（右侧入口）；AtTheMomentView_V2(L1687, x=341) 是右上角胶囊 | **两个都去**（都属“等你聊天”一带），已同时加入清单 |

---

## §4 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 3.1 身边：三卡行消失无留白 | ⚠️ 静态已证实 / 真机待测 | `BDNearbySceneMatchingTableViewCell` 整行 hidden + 0 尺寸 + 父表重排 |
| 3.1 等你聊天行 | ⚠️ 候选已去（NowView + AtTheMomentView_V2），未 100% 确认 | 见上表 |
| 3.2 聊天：呼唤/直播精选整块消失 | ⚠️ 静态已证实 / 真机待测 | `BDSessionCallLiveHeader` 整块 |
| 3.3 我的：横幅 / 服务块 / 创作有光 | ⚠️ 静态已证实 / 真机待测 | 8 个 cell 类 + 2 个轮播类 |
| 3.4 开关 | ✅ 已证实（静态） | 全部挂 `no_dating_banner` / `no_carousel`；关掉即恢复 |
| 3.5 回归 | ⚠️ 静态已证实 | 面板/拖动/轨迹/三击链路未改；头部与编辑资料 pill 未动 |
| 3.6 build tag | ✅ | `073-20261207` |

---

## §5 沙箱构建

沿用 070/072 的沙箱环境。两轮：

1. **第一轮失败**：`BHOverlay.m:1294 error: ... 'BHRemove'`（`NSClassFromString` + `performSelector` 被 `-Werror=arc-performSelector-leaks` 拦），头文件也没导入。
2. **修法**：改成直接 `#import "BHRemove.h"` + `[BHRemove install];`，重新编译通过，0 error / 2 warning（LLD 的 `-ios_version_min` / `-multiply_defined` 提示）。

---

## §6 交付

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 47,872 B | `bc40238ec0553e853754bfcf64c119e1034c3eb8be26141c36f8c82d43713d24` |
| `BluedHush.dylib` | 175,160 B | `dfbe9f8be0beb5e95dc85cb24583d067d3c336afa7ab1ba865abb3399ae516df` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- Ai-TuTu 提交：`ea548198`（+ `ef1eb008` / `11e0826e`）
- 源码：`BHOverlay.m` SHA 前 12 `9c4c76e15d9c`、`BHRemove.m` SHA 前 12 `db1a6d520fd6`；`Tweak.xm` 未动（SHA `5393c47c8f78…`，31 处门控）
- 三件套已归档 TanTa `bluedhush-exchange/builds/`（覆盖 072）

---

## §7 未闭合项

1. **真机未测**：三页去除效果、无留白、开关关闭后恢复，都要 Arue 看。
2. **「深圳」入口未定位** —— dump 里没有，需一份停在带深圳按钮状态的 dump。
3. **「呼唤 + 超级曝光」** 与「更多服务」在 `BDMineServiceCollectionCell3` 内可能共用同一 cell，当前整块隐藏；若 Arue 想只去前者，需要新 dump 看内部层级。
4. **我的页 VIP 卡（头部内）保留**，任务书未要求去除。
5. **0.6s 扫描**：页面首次进入最多 0.6 秒后消失（会有一下闪现）；若要更快，可缩到 0.3s，但会增加主线程遍历开销。