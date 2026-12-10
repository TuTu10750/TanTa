# 白块 109 分量追猎结果（REV24 / WHITE-109-HUNT-20261210）

- build tag：**`074R24-20261210`**（`074R23F1-20261210` 在二进制里 0 处）
- 基线：Ai-TuTu main `a572848e`（分支时实测 HEAD，比上一轮 `3318be6` 新）；base=`a7102a2`
- 代码：分支 **`rev24`** 提交 **`74ef24c`**（父 `a572848e`，GitHub API **2026-12-10 13:36:58 CST**）；main `--no-ff` 合并 **`f95c5bf`**（2 父，13:36:58 CST）
- 三件套（`builds/` 覆盖）：deb **608,364 B** `ec7ce41c…`；dylib **347,376 B** `a9be7ad9…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；109 分量判定待真机日志（本轮只探不修）**

---

## §0 结论先行

1. **A-1 采样面按任务书补齐**：`p_totalHeight` 每次调用同刻采样 **12 项**——`totalHeight`、`getAtTheMomentViewTopToSuper`、`getAtTheMomentViewLeftToSuper`、8 个子视图 frame 高（`headerView/footerView/footerContentView/menuView/tabSwitchView/nowTabSwitchView/nowView/searchBarView`），并保留上一轮 `switchTop/p_footerHeight/p_topHeight` 对照。
2. **一行主采样 + 一行余项**：`probe B1 p_totalHeight ret=… total=… atTop=… atLeft=… hv=… fv=… fcv=… mv=… tsv=… ntsv=… nv=… sbv=… sum=… match=…`，以及 `probe B1 verdict ret-footer=… ret-top=… ret-total=…`。
3. **三个新 getter 已装只读探针**（`totalHeight` / `getAtTheMomentViewTopToSuper` / `getAtTheMomentViewLeftToSuper`，expect `d@:`，归一化比对），安装行标签 `A1.totalHeight` / `A1.atTheMomentTop` / `A1.atTheMomentLeft`。
4. **C-1**：D1 kind 增加了 `title/name/sessionName/uid/targetId` 二级键（`valueForKeyPath`，安全取），日志格式 `kind=<模型key>:<模型类>|<子键>=<值>`，便于直接看出区分键。
5. **聊天闪修法 A1–A5 一行未动**（`BHChatLiveFix.m` diff 为空）；`+cellHeight`、REV21 修法、面板、FLEX、sweep 全部未动。
6. **109 尚未定量**：本轮交付的是采样能力与判定口径，结论必须以真机日志的 Δ 关系为准，不预先写死。

---

## §1 A — 同刻采样（只读）

### 1.1 采样实现（`BHProbeBundle.m`）

| 采样项 | 取法 | 缺失时 |
|---|---|---|
| `totalHeight` / `getAtTheMomentViewTopToSuper` / `getAtTheMomentViewLeftToSuper` | `respondsToSelector` + `objc_msgSend`（double） | `-1.0` 哨兵（已注明含义） |
| 8 个子视图高度 | getter 返回 `UIView` → `frame.size.height` | `-1.0`（nil/非 UIView） |
| `switchTopHeight` / `p_footerHeight` / `p_topHeight` | 同上一轮，保留对照 | `-1.0` |

日志行（各 1 处，已核二进制）：
- `probe B1 p_totalHeight ret=%.1f total=%.1f atTop=%.1f atLeft=%.1f hv=%.1f fv=%.1f fcv=%.1f mv=%.1f tsv=%.1f ntsv=%.1f nv=%.1f sbv=%.1f sum=%.1f match=%d`（13 个 `%.1f` + 1 个 `%d` = 14 占位符对 14 实参）
- `probe B1 verdict ret-footer=%.1f ret-top=%.1f ret-total=%.1f`（3 对 3）

### 1.2 三个新探针（安装行）

| 标签 | 选择子 | expect（归一化） | 表编码 |
|---|---|---|---|
| `A1.totalHeight` | `totalHeight` | `d@:` | 076 L23202 `d16@0:8` |
| `A1.atTheMomentTop` | `getAtTheMomentViewTopToSuper` | `d@:` | `d16@0:8` |
| `A1.atTheMomentLeft` | `getAtTheMomentViewLeftToSuper` | `d@:` | `d16@0:8` |

安装器已带 expect 归一化（REV23F1 修法），模拟复算：`d@:` ≡ `d16@0:8` → **MATCH**。

### 1.3 A-4 判定口径（写死，真机按此判定）

- **加项候选**：某候选与 `ret` 的 **Δ 同步**（`ret` 277→321 时同幅变化，或在不同状态下差值恒定且与 `ret−footer` 的余项吻合）。
- **已排除**：恒定值且 `ret` 变化时不跟随（如 `switchTopHeight` 已由上一轮证伪：switchTop=0.0 时 ret 仍 277）。
- **若 top 是加项**：余项 = `ret − footer − top`，若恒为 109 → 等式 `ret = footer + top(101) + 109`；
- **若 top 不是加项**：余项 = `ret − footer` = 210，需再拆 101 + 109 或其他组合；
- **若全部候选都脱钩**：如实写「109 仍未知」+ 已排除清单，**不硬凑**。

> 本轮不预设结论；`ret−sum` 恒为 8 是上一轮已知事实，本轮用 `ret-total` / `ret-top` / `ret-footer` 三条余项交叉验证。

## §2 B — FLEX 详情页（真机人工）

1. 点开 **`BDNearbyScrollView` 本身**的详情页，找 `delegate` 属性行（上一轮只点了 header 与同城元素）。
2. 点开 TopFix 的 **`headerView` / `footerView`** 详情页，读子视图高度构成，与 §1 采样对齐。
3. 截图发回；不搜 `BDDiscoveryViewController`（已证伪）。

## §3 C — D1 换区分键

- 模型类名已是 `GJIMChatSessionModel`（全 66 行相同，无区分度）。
- 新增二级键尝试顺序：**`title` → `name` → `sessionName` → `uid` → `targetId`**（`valueForKeyPath`，nil/空串跳过），命中第一个即记录。
- 日志 `probe sessionRow cls=… kind=sessionModel:GJIMChatSessionModel|targetId=…`；若全部为空，kind 只到模型类名，结果文件将写「需另找键」，不编造。

## §4 L — 顺手项

- **L-1 行数**：相对 `a572848e` 的 diff 实测 **`BHProbeBundle.m` +59/−13（净 +46 行）、`BHOverlay.m` 1 行 tag**，合计 2 文件 +59/−13——与 §1/§3 所述改动逐项对应（新增采样函数 1 个、3 个探针函数、3 行安装、日志 2 行、kind 二级键 10 行左右）。
- **L-2 口径纠正**：`F1-2` 的“二进制不许再出现原形编码”改为「**源码字面 0 处**」——二进制里那 1 处是自家 `-initWithFrame:` 的 ObjC 类型编码元数据，不可清零；本轮沿用该口径。

## §5 沙箱验收

- 构建：**13:36** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- 二进制（归档 dylib `a9be7ad9…`）：`074R24-20261210` **1**、`074R23F1-20261210` **0**、`base=a7102a2` **1**、`BHProbeBundle` **27**、`probe B1 p_totalHeight ret=` **1**、`probe B1 verdict` **1**、`A1.totalHeight` 2（安装标签 + 探针日志串）、`BHSwitch_no_scene_match` **0**。
- 六个页面球标签与 `BHSwitch_flex_debug` 沿用 REV22；A1–A5 安装标签在。
- diff：相对 `a572848e` 仅 `BHProbeBundle.m` 与 `BHOverlay.m`（tag 一行）；`BHChatLiveFix.m`、`BHFlex.m`、`BHSettings*`、面板文件、`BHRemove*.m` diff **为空**。
- 启动头：`probe log boot build=074R24-20261210 base=a7102a2 injected=1`。

## §6 交付（三句话）

1. **代码提交**：`rev24` **`74ef24c`**（父 `a572848e`，API 13:36:58 CST）**不含**构建产物；main `--no-ff` 合并 **`f95c5bf`**（2 父，13:36:58 CST，新 main HEAD）。
2. **工作树产物**：deb `ec7ce41c77cc143025218e908f92c179c743e0dc760adb40d708b4790aeb47ed`（608,364 B）；dylib `a9be7ad9d92b8550fc651a2869933d1c133d8dfb717a887be8e83cf6d8bd90a7`（347,376 B）；plist `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
3. **TanTa `builds/` 归档**：三项与工作树逐项一致；构建日志 `results/task-white-109-hunt-build.log`（SHA `8d12582cb6146f13d608e338bc7d9a9bd005c4af542643bf74032e9331185ac8`，含 `EXIT=0`）。

## §7 真机复测（Arue）

1. 覆盖装；首行须 `probe log boot build=074R24-20261210 base=a7102a2 injected=1`；安装块里 A1–A5、A9 两条、B4 全 installed=1，**A-1 三个新 getter 也须 installed=1**。
2. 身边页进 4 次 + 下拉刷新 **5 次**；dump×3/2/2；聊天闪顺手看一眼（前 2 秒无卡片即过）。
3. FLEX：`BDNearbyScrollView` 本身详情页找 delegate；TopFix 的 `headerView`/`footerView` 详情页读子视图高度；截图。
4. 导出启动起完整日志；测完重装 REV22（`d5f0ca8d…`/`793031ff…`）。

## §8 未闭合

1. **109 定量待真机**：需 `ret`、`total`、`atTop/atLeft`、8 个子视图高、`ret-top`/`ret-total`/`ret-footer` 三条余项的实际分布才能定性；本轮不预设。
2. A9 delegate 0 调用是既有事实（上一轮 17 entry / 11 刷新 0 调用），本轮不加新探针，仅保留。
3. D1 二级键是否具备区分度待真机（若无则写「需另找键」）。
4. B1–B3 FLEX 现场项仍待（本轮只给脚本）。
5. 白块仍 277，未修；REV21 修法 `2b48400` 仍 shelve。

## §9 TanTa 推送提交

- 首次推送：**`7fad83c`**（TanTa `main`，GitHub API **2026-12-10 13:49:32 CST**；含结果、构建日志、`builds/` 三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）