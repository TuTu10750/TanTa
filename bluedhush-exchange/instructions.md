# 任务书：白块 109 分量追猎（REV24）

Tag: `WHITE-109-HUNT-20261210`
新 build tag: `074R24-20261210`
基线：Ai-TuTu main 当前 HEAD（Minis 分支时记录实际 HEAD；REV23F1 已合入 main，聊天闪修法 A1–A5 不动），base=`a7102a2`（REV22）不变
归档：三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）；结果文件 `bluedhush-exchange/results/task-white-109-hunt.md` + `task-white-109-hunt-build.log`，Minis 执行完立即推 GitHub

## §0 证据锚点（REV23F1 真机证据，不靠猜）

1. **聊天闪已修复，不动**：REV23F1 真机（2026-12-10 12:48:33–12:50:22，分析见 `chat-flash-fix1-device-analysis.md`）录屏进聊天后 2 秒 120 帧无卡片，冷启动 dump 两张卡 hidden=1，A4（p_baseHeaderHeight 234→0）+ A5（layoutSubviews 重藏 2 张）闭合。A1/A2 调用各 0 次记为覆盖缺口，本轮不改修法、不重测闪（只留 A1–A5 原样在包里）。
2. **101 调用链现状（B1，70 行同刻采样）**：
   - `p_totalHeight` ret=277.0 ×68、321.0 ×2；switchTop=0.0 ×2 / 101.0 ×68；footer=67.0 ×68 / 111.0 ×2；top=101.0 ×70；match=0 ×70；ret−sum 恒为 8。
   - **switchTop 已证伪**：switchTop=0.0 时 ret 仍 277，不许再投 switchTop。
   - **footer 已证实是加项**：67→111（+44）与 ret 277→321（+44）精确同步。
   - **ret−footer 恒为 210**：top 恒 101 无法判定是否为加项；若 top 是加项，余项为 109 未解释；若 top 不是，余项为 210 未解释。旧分解 277=109+101+67 里的 101 不是 switchTop，**真正的 109 分量来源仍未知——本轮唯一目标**。
3. **A9 delegate 方法全程 0 调用**：17 次身边 entry、11 次刷新期间宿主一次也没调 `tableView:heightForHeaderInSection:` / `tableView:heightForFooterInSection:`。header/footer 高度不走这两个 delegate 方法，**U-3（109 来源）不要再等它们**；本轮不给 A9 加新探针，只保留已装的两条（0 调用本身就是数据）。
4. **076 表对照（2026-12-10 13:30 父侧直接查表，§1 候选的唯一依据）**：`BDNearbyTopFixView`（L23087 起）高度相关方法除已探的 p_totalHeight / p_topHeight / p_footerHeight / switchTopHeight 外，还有**未探的 `totalHeight`（d16@0:8，L23202，与 p_totalHeight 是两个方法）**、`getAtTheMomentViewTopToSuper`（d16@0:8）、`getAtTheMomentViewLeftToSuper`（d16@0:8），以及子视图 getter `headerView` / `footerView` / `footerContentView` / `menuView` / `tabSwitchView` / `nowTabSwitchView` / `nowView` / `searchBarView`（均为 @16@0:8）。本轮只探表里有的，不编新方法名。
5. **D1 kind 此路不通**：66 行 sessionRow 全是 `sessionModel:GJIMChatSessionModel`，无法区分 服务消息 / 小蓝情报局。需换区分键（见 §1 C）。
6. **FLEX B3 已证伪**：同城页 VC 是 `BDNearbyDynamicPageViewController`（x=440），身边页 `BDNearbyMakeFriendsController`（x=0），`BDDiscoveryViewController` 全程未出现。本轮 FLEX 只查 `BDNearbyScrollView` 本身的 delegate 行与 TopFix 子视图高度（见 §1 B），不许再搜 BDDiscovery。
7. **白块现状**：仍 277（9/9 身边 dump 首 cell y=277.0，场景 cell hidden=1，`headerH=277.0` 674 行）。本轮只探不修，修法等 109 分量闭合后再定。

## §1 本轮范围（只探不修，聊天闪修法不动）

### A — 109 分量同刻采样（只读探针，核心）

A-1. 在 `p_totalHeight` 每次调用时，同刻采样以下候选（全部只读、不改返回值；缺失 getter 记 `-1.0` 哨兵并注明，见 REV23F1 L-1 口径）：
  - `totalHeight`（d16@0:8）
  - `getAtTheMomentViewTopToSuper`（d16@0:8）
  - `getAtTheMomentViewLeftToSuper`（d16@0:8）
  - 子视图 frame 高度：`headerView`、`footerView`、`footerContentView`、`menuView`、`tabSwitchView`、`nowTabSwitchView`、`nowView`、`searchBarView`（各取 `frame.size.height`；视图为 nil 记 `-1.0`）
  - 保留上一轮 B1 的 switchTop / p_footerHeight / p_topHeight 同刻采样不动（用于对照）。
A-2. 日志行格式：`probe B1 p_totalHeight ret=%.1f total=%.1f atTop=%.1f atLeft=%.1f hv=%.1f fv=%.1f fcv=%.1f mv=%.1f tsv=%.1f ntsv=%.1f nv=%.1f sbv=%.1f sum=%.1f match=%d`，并附一行 `probe B1 verdict ret-footer=%.1f ret-top=%.1f ret-total=%.1f` 的逐行余项（ret−footer、ret−top、ret−total 各自恒定值与次数）。
A-3. 编码核对先于安装：每个候选先核对 076 表编码（`d16@0:8` / `@16@0:8`），再归一化比对安装；安装行逐条记 `installed=1/0` 与 enc。**不许再出现 REV23 的 A1 式错误**：expect 必须归一化后比对，安装前附模拟复算 MATCH。
A-4. 判定口径（写进结果文件）：哪个候选与 ret 同步变化（Δ 一致）即为加项候选；哪个恒定、哪个与 ret 脱钩，逐项写明；109 分量若对应某候选，直接给出等式（如 ret = footer + X + Y）；若全部候选都脱钩，如实写“109 仍未知 + 已排除的候选清单”，不许硬凑。

### B — FLEX 详情页（真机人工项，写进 §4 脚本）

B-1. 下轮 FLEX 须点开 `BDNearbyScrollView` 本身的详情页，找 delegate 属性行（上一轮只点了 header 与同城元素，scroll view 本身没开）。
B-2. 点开 TopFix 的 `headerView` / `footerView` 详情页，读子视图高度构成，与 A-1 的同刻采样对照。

### C — D1 换区分键（只读探针）

C-1. kind 不再只记模型类名：对 sessionModel 依次试 `title` / `name` / `sessionName` / `uid` / `targetId`（`valueForKeyPath` 安全取，nil 即跳过），记第一个非空且在 11 行会话里有区分度的值；结果文件附试过的键清单与各键命中情况。
C-2. 若全部键都无区分度，如实写“需另找键”，不许编造。

### L — 顺手项

L-1. 结果文件 diff 行数必须与实测一致（REV23F1 验收 L-1 教训：行数统计有误）；每一条“已改/已修”附 diff 行号或二进制证据。
L-2. 任务书 F1-2 口径纠正：二进制里自家 `initWithFrame:` 的元数据编码不可清零，验收口径改为“源码字面 0 处”。

## §2 铁律

- 只探不修：不许动 A1–A5 聊天闪修法、不许动 `+cellHeight`、不许合入 REV21 修法 `2b48400`、不许回滚、不许删文件。
- 同一方法只装一套钩子；写 replacement 前先核对编码（076 表 + 运行时复核 + 模拟复算）。
- 结果文件必须写明：TanTa 推送 commit、Ai-TuTu 提交（含分支与合并 commit）、实际基线 HEAD、每条安装确认、A-4 的逐项判定、已排除的候选清单。
- **不许再写没发生的改动**：结果文件里每一条“已改/已修/已探”都必须有 diff 行号或日志行对应；验收会逐条核对。

## §3 沙箱验收（Minis 自验，写进结果文件）

1. 构建 EXIT=0，0 error；三件套大小与 SHA-256 全列；dylib 为 arm64 单架构。
2. 二进制字串：`074R24-20261210` 出现、`074R23F1-20261210` 为 0、`base=a7102a2` 出现；`BHProbeBundle` ≥20；六个页面球标签与 `BHSwitch_flex_debug` 在；`BHSwitch_no_scene_match` 为 0；A1–A5 安装标签在；`probe B1 p_totalHeight ret=` 与 `probe B1 verdict` 各 1。
3. diff 范围：相对基线 HEAD 只动 A/C 涉及的探针文件与 tag 行；`BHFlex.m`、`BHSettings*`、面板文件、`BHRemove*.m`（除探针文件外）、`BHChatLiveFix.m` diff 为空。
4. 启动头字串为 `probe log boot build=074R24-20261210 base=a7102a2 injected=1`。

## §4 真机复测脚本（Arue 执行，Minis 不写代码）

1. 从当前 REV23F1 覆盖装，不卸 FLEXTest。装好先导日志，首行必须是 `probe log boot build=074R24-20261210 base=a7102a2 injected=1`，不是就停；安装块里 A1–A5、A9 两条、B4 全是 installed=1，A-1 的 3 个新 getter 也须 installed=1。
2. 身边：进身边页 4 次（每次等 3 秒），**下拉刷新 5 次**，身边 dump×3、我的×2、聊天×2；聊天闪顺手看一眼（前 2 秒无卡片即过，不另录长视频）。
3. FLEX：点开 `BDNearbyScrollView` 本身的详情页找 delegate 行；点开 TopFix 的 headerView / footerView 详情页读子视图高度；截图发回。
4. 导出从启动开始的完整日志（不要 8 秒就导）。
5. 测完重装干净 REV22；闪退回滚 REV22，REV22 有问题再回 REV17；禁装 REV19/18/16/14/12/10/9。
