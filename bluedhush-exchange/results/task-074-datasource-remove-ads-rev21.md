# 任务 074 REV21 结果 · 身边三卡片行改为数据层去除（白块真因）

- task_id: 074 REV21 · build tag `074R21-20261209`
- 基线：Ai-TuTu `c3851e2`（074 REV20）；本轮代码提交 **`2b48400`**（`2b48400` 的父提交 = `c3851e2`，已核）
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制核过；真机未测**
- 本轮性质：**补做 REV19/REV20 一直挂着的「卡片行数据层来源未知」**（REV20 §6 第 4 条），不是重修同一处

---

## §1 本轮定位（白块的真因，不再是猜）

REV19/REV20 把身边 header 的目标高度做成三态（176/277/322.5/423.5），但 `cardRowPresent` 被**硬编码成 YES**（`BHRemoveSweep.m` 原文：「卡片行：本轮数据层来源未知，保守按『存在』处理」），所以真机必然落 277 —— 卡片行只被 `hidden=YES` 藏了，行高 101pt 还在占位，这就是白块。

**这次把来源查死了，三条独立证据：**

1. **076 类表**（`tables/objc_meta-7.50.3.txt`，`BDNearbyTopFixView`，23087 行起）——它**自己就是嵌套表的 dataSource/delegate**，实现了：
   - `tableView:numberOfRowsInSection:` `q32@0:8@16q24`
   - `tableView:cellForRowAtIndexPath:` `@32@0:8@16@24`
   - `tableView:heightForRowAtIndexPath:` `d32@0:8@16@24`
   - `tableView:willDisplayCell:forRowAtIndexPath:` `v40@0:8@16@24@32`
   并且有 **`p_shouldShowRecommendModule` `B@:`**、`refresh_recommend_UI`、`p_shouldShowCallModule`、`p_shouldDisplayCallModule`。
2. **真机 dump**（`dumps/BHViewDump-20261207-234124.txt:1679` 起）：嵌套表三行 =
   `UITableViewCell`（普通，hidden=0）+ `BDNearbyTopFixCallTableViewCell`（hidden=1）+ `BDNearbySceneMatchingTableViewCell`（hidden=1）。
   → 通话行、卡片行都只是「藏」，没从数据层拔。
3. **REV12/13 已证**：通话行走 `p_shouldDisplayCallModule`/`p_shouldShowCallModule` 返 NO 能真去掉（M-4）。同类推法：卡片行 = `p_shouldShowRecommendModule`。

**做法**：与 M-4 同构——`BDNearbyTopFixView -p_shouldShowRecommendModule` 开关开返 NO，宿主自己就不建这一行，`numberOfRows` 自然减一，`heightForRow` 也不再有它，header 高度跟着宿主逻辑走，不需要再拿常数硬压。

---

## §2 改动（3 处，行号为 `2b48400` 实测）

| # | 文件:行 | 改动 |
|---|---|---|
| 1 | `BHRemoveDelegatePatch.m:589-610` | 新增 `r21_shouldShowRecommendModule`（独立 flag `gIn_r21Recommend`，入口/出口日志，开关 `BHKeyNoNearbyAd`，关时走 orig）+ `gR21RecommendHooked` 与 `BHRev21RecommendHookInstalled()` |
| 2 | `BHRemoveDelegatePatch.m:697-706` | 安装点：`BHInstallOne(topFix, @"p_shouldShowRecommendModule", …, "B@:")`；装完回读 IMP 判是否真装上，写 `gR21RecommendHooked` 并打日志 |
| 3 | `BHRemoveSweep.m:437-448` | `cardRowPresent` 不再硬编码 YES：`cardRowPresent = !(hookInstalled && switchOn)`；新增 `nearby rows: total=… cardHook=… cardSwitch=… -> cardRowPresent=…` 一行，真机可直接看判定 |

**为什么必须「装成功才算已移除」**：如果方法名在宿主版本里不存在（`BHInstallOne` 会打 `absent，不做`），却把 header 压到 176，卡片行还在 → 直接盖住真实内容。所以安装失败/开关关一律按「存在」处理，落 277（= REV20 现状，不倒退）。

**没动的**：三态常量（423.5/277/322.5/176）、#5 约束改 constant、y=109 约束修法、sumH fail-closed、contentOffset 109、P0-2 编码归一化、P-A 取样器——全部原样，diff 为空。

---

## §3 静态验证

- 编译：工作树 10:24:18 → 10:24:36，**0 error**（只有 ld64 两条历史 warning）。
- 二进制串（`strings -a` 计数）：`R21 entry` 1、`R21 recommend hook installed` 1、`nearby rows: total=` 1、`074R21-20261209` 1、`074R20-20261209` **0**、`P-A entry` 1、`sweep skip: in cell creation` 1、`nearby #5 constraint` 1。
- 计数（当天重算，沿用 REV20 口径）：replacement **21/21**（REV20 的 20 + `r21_shouldShowRecommendModule`）；guard **30/30**（REV20 的 29 + `gIn_r21Recommend`）；`p_shouldShowRecommendModule` 源码出现 4 处（1 定义、1 安装、1 日志、1 注释），安装点唯一。
- 全仓 BHLog 格式串：本轮新增 3 行（`reentrancy blocked` 0 占位、`R21 entry` 2 占位对 2 实参、`installed` 1 对 1、`nearby rows` 4 对 4），0 错位；`NS_FORMAT_FUNCTION` 仍在，编译器可拦。

## §4 干净检出

- `/root/clean21`（`git clone --depth 1 file:///root/base20`），提交 `2b48400`
- 编译 **10:25:06 → 10:25:25**，0 error
- 干净 dylib `fa6952c91785…` ≠ 工作树 `a9f391d5887c…` → 确为独立重编

## §5 交付

- 代码提交：**`2b48400`**（含 `.theos/*` 构建产物，与 REV19/20 同口径）
- 已推 Ai-TuTu `main`：`c3851e2..2b48400`
- TanTa `builds/`（覆盖 REV20 三件套，同一提交推送）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 80,990 B | `63210a069ee6b2e08808a37184cace80cf4de50157c09c6eb7d19951d249fc9b` |
| BluedHush.dylib | 278,776 B | `fa6952c9178530b45ba378ccf35eb5367918cc2128502642484c404b14f86c52` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

## §6 未闭合

1. **真机全项未测**（设备容器未导出）。
2. **本轮唯一判据**：进身边页看日志 `nearby rows: total=N cardHook=1 cardSwitch=1 -> cardRowPresent=0` + `nearby target state: card=0 call=0 -> final(176) target=176.0`。
   - 若 `cardHook=0` → 方法名在该版本不存在或已被别的 IMP 占住，本轮等于没生效，落回 277，**不会崩也不会盖内容**。
   - 若 `cardRowPresent=0` 但 header 仍高 → 说明宿主 `p_totalHeight`/外层表没跟着变，下一轮查 `p_totalHeight` 与 `BDNearbyHeaderView` 高度约束谁在写。
3. **F-1 回归仍待真机**（REV20 修的 `:459`）：进身边页一次应出现 `nearby #5 constraint` 行且不闪退。
4. P0-2 归一化日志、P0-3 蓝卡 dump×2、开关 8 项、面板时序、深圳入口、我的页三假说、服务消息/小蓝情报局——全部待真机。
5. **禁装名单不变**：REV19 / REV18 / REV16 / REV14 / REV12 / REV10 / REV9 禁装；设备从 **REV17** 升级装 REV21；闪退回滚 REV17。

## §7 安装指引（大白话）

1. 设备现在是 REV17 → 直接装 **REV21**（REV20 未测过，本轮在 REV20 基础上只加了一处数据层钩子）。
2. 打开 Blued 等 10 秒不崩 → 进身边页一次不崩（看 `nearby #5 constraint`）→ 连续刷新 5 次不崩 → 进聊天列表 3 次不崩。
3. 进身边页后看两行日志：`R21 entry: -p_shouldShowRecommendModule orig=? -> 0`、`nearby rows: total=? cardHook=1 … cardRowPresent=0`。
4. 白块这版应该真没了（176）。**如果 header 变矮但卡片还在显示/被裁**，立刻截图 + 导日志，回滚 REV17。
5. 导 dump：身边页 ×3（间隔 5 秒，含刷新和滚动）。
