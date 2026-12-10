# 聊天闪修复 + 101 调用链探针结果（CHAT-FLASH-FIX-20261210 / REV23）

- build tag：**`074R23-20261210`**（`074R21P3-20261210` 在二进制里 0 处）
- 基线：main 合并点 `a8c14d5`；base=`a7102a2`
- 代码：分支 **`rev23`** 提交 **`45a73fa`**（父 `a8c14d5`，GitHub API **2026-12-10 11:55:14 CST**）；main `--no-ff` 合并 **`734526c`**（2 父，11:55:15 CST），再跟远端 main 合并 **`564a28f`**（2 父，11:55:31 CST，新 main HEAD）
- 三件套（`builds/` 覆盖，只叫 BluedHush）：deb **607,388 B** `8ed98e7c…`；dylib **347,288 B** `9e5cbb1b…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；聊天闪消失与探针数据待真机**

---

## §0 结论先行

1. **Part A 五条全部落地**（新建 `BHChatLiveFix.h/.m`，108 行）：LiveHeader 的 `initWithFrame:`（创建即 `hidden=YES`）、`+preferredHeight`/`-p_contentHeight`/`-p_baseHeaderHeight`（开关开返 0.0）、`layoutSubviews`（重建后把两张卡重新 `hidden=1`）。全部只在 `BHSwitch_no_call_module` 开时生效，关时原样放行。
2. **Part B 四项全在**：`p_totalHeight` 同刻采样 `switchTopHeight / p_footerHeight / p_topHeight` 并算 `sum`、`match`；A9 已按 §0.6 的正确选择子（`heightForHeaderInSection:`/`heightForFooterInSection:`，`d32@0:8@16q24`）；新增刷新事件行 `refresh event=1`（`MJRefreshComponent beginRefreshing`）；D1 kind 改为多候选键（`sessionModel/model/data/session/dataModel`）并记录命中的键名。
3. sweep 与 `BHChatKickHeaderRelayout` **一行未改**；`BDSessionListHeader1` 既有 patch、身边页、`+cellHeight`、面板、开关注册、FLEX 全部未动。
4. 二进制核对：`074R23` 1 / P3 0 / `base=a7102a2` 1 / `base=c3851e2` 0 / `BHProbeBundle` 23 / `BHSwitch_flex_debug` 1 / `BHSwitch_no_scene_match` 0；A1–A5 安装标签与 `refresh event=1`、`sum=%.1f match` 各 1。
5. 头仍是 277 口径（本轮不改白块）。

---

## §1 Part A（修理：聊天闪）

| 条 | 方法 | 编码（076 表） | 修法 | 安装标签 |
|---|---|---|---|---|
| A1 | `-initWithFrame:` | L8932 `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | orig 后立即 `hidden=YES`（开关开时） | `A1.initWithFrame` |
| A2 | `+preferredHeight` | L8929 `d16@0:8`（类方法） | 开关开返 0.0，关走 orig | `A2.preferredHeight` |
| A3 | `-p_contentHeight` | L8952 `d16@0:8` | 同上 | `A3.p_contentHeight` |
| A4 | `-p_baseHeaderHeight` | L8941 `d16@0:8` | 同上 | `A4.p_baseHeaderHeight` |
| A5 | `-layoutSubviews` | L8934 `v16@0:8` | orig 后：任一 `BDSessionCallLiveCardView` `hidden==0` → 置 1 | `A5.layoutSubviews` |

编码核对方式：归一化整串（剥 ABI 偏移）+ definesSelf；不符则 `installed=0 reason=expected=… actual=…`，不装。每次入口均记 `entry` 行（含 switch 值与 orig 值），`layout` 只在真改了卡片时记 `cards=`。

**未改**：`BHChatKickHeaderRelayout()`（仍只当兜底）、sweep、节流、`BDSessionListHeader1` patch。

## §2 Part B（探针，只读）

| 条 | 实现 | 日志 |
|---|---|---|
| B1 101 调用链 | `a9_totalHeight` 每次调用同刻读 `switchTopHeight`/`p_footerHeight`/`p_topHeight`（先 `respondsToSelector`，缺则 -1） | `probe A9 p_totalHeight ret=%.1f switchTop=%.1f footer=%.1f top=%.1f sum=%.1f match=%d`（match = 与 sum 差 <0.01） |
| B2 A9 纠正 | 选择子改为 `tableView:heightForHeaderInSection:` / `…Footer…`，expect `d@:@q`（≡ 表 `d32@0:8@16q24`）；裸 `heightForHeader` 已不再使用 | `probe A9 heightForHeader sec=%ld ret=%.1f` / `…Footer…` |
| B3 刷新事件 | hook `MJRefreshComponent -beginRefreshing`（v16@0:8） | `refresh event=1 cls=%@`（只记数） |
| B4 D1 kind | 依次尝试 `sessionModel/model/data/session/dataModel`，记录命中键名 | `probe sessionRow cls=%@ kind=key:Class sec row` |
| B5 A10 | 原样不动（`p_rowForData` + `modelArrayGetter present`） | 不变 |

## §3 沙箱验收

### 3.1 构建

- `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **0 error、EXIT=0**（仅 ld64 两条历史 warning），构建 11:54:26 结束。
- dylib **347,288 B**（arm64 单架构）；deb **607,388 B**；plist 76 B。

### 3.2 二进制字串（实测）

`074R23-20261210` **1**、`074R21P3-20261210` **0**、`base=a7102a2` **1**、`base=c3851e2` **0**、`BHProbeBundle` **23**、`BHSwitch_flex_debug` **1**、`BHSwitch_no_scene_match` **0**、`BHChatFix` 12、`A1.initWithFrame`/`A2…`/`A3…`/`A4…`/`A5…` 各 1、`refresh event=1` 1、`probe A9 p_totalHeight ret=` 1、`sum=%.1f match` 1。
六个页面球标签与 FLEX 相关串沿用 REV22（本轮未动面板/FLEX）。

### 3.3 diff 范围

相对 `a8c14d5`：**6 个文件**——`BHChatLiveFix.h/.m`（新）、`BHProbeBundle.m`、`BHOverlay.m`（只改 tag 一行）、`Makefile`（加一个源文件）、`Tweak.xm`（import + 安装一行）。`BHFlex.m`、`BHSettings*`、`BHRemove*.m`（除探针文件外的业务）、`FLEXI18N.m` 均未动。

### 3.4 启动冒烟（静态）

启动头字串已改为 `probe log boot build=074R23-20261210 base=a7102a2 injected=1`（本轮只改 tag）；沙箱无 iOS 运行时，真机见 §4。

## §4 交付（三句话）

1. **代码提交**：`rev23` **`45a73fa`**（父 `a8c14d5`，API 11:55:14 CST）**不含**构建产物；main 合并 `734526c` → 跟远端后再合并 `564a28f`（新 main HEAD，11:55:31 CST）。
2. **工作树产物**：deb `8ed98e7c20b3ea98d79142863c65e682241e08900a4e893a378960f6aee7933e`（607,388 B）；dylib `9e5cbb1b91262a217f6c816de39dd3acb34345949caf4e42e818db70fa5909ac`（347,288 B）；plist `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
3. **TanTa `builds/` 归档**：三项与工作树**逐项一致**；构建日志 `results/task-chat-flash-fix-build.log`（SHA `3925f049cc1a6fe865d54917f66af09403ee681c25ecfcafc6cb5cf2f9f3f3fc`，含 `EXIT=0`）。

## §5 真机复测（Arue，照任务书 §4）

1. 从当前 REV22/P3 覆盖装；先导日志，首行必须是 `probe log boot build=074R23-20261210 base=a7102a2 injected=1`。
2. **聊天闪（主验收）**：冷启动 → 立刻进聊天列表 → **全程 60fps 录屏**，前 2 秒任何一帧都不许出现两张卡；另在冷启动 1 秒内连抓 2–3 份聊天 dump。闪还在就发录屏（不要只发 dump）。
3. 身边页进 4 次（每次等 3 秒）、**下拉刷新 5 次**（日志应见 5 条 `refresh event=1`）；身边 dump×3、我的×2、聊天×2。
4. FLEX B1–B3：进**同城页**等加载完再搜 `BDDiscoveryViewController`；ⓘ 详情页往下翻找 delegate；点选同城元素看其 VC。
5. 导出**从启动开始的完整日志**；测完重装干净 REV22（`d5f0ca8d…`/`793031ff…`）；闪退回滚 REV22，再往下 REV17；禁装 REV19/18/16/14/12/10/9。

## §6 未闭合

1. 聊天闪是否真消失（前 2 秒零帧）——待录屏判定；若仍有，按下一轮从「宿主重建路径」再挖（本轮只做创建时藏与高度源头归零）。
2. 101 调用链结论待 B1 日志（`sum`/`match` 实际值）；本轮不预设结论，`switchTopHeight` 只是最强候选。
3. D1 kind 命中键名待真机日志确认（多候选键已就绪，未命中会显示 `nil` 并在结果中记录查过的键）。
4. B3 刷新事件是否 5 条待真机；A10 `p_rowForData` 仍 0 调用（P3 观测），本轮不动。
5. 白块 277 未动；REV21 修法 `2b48400` 仍 shelve。

## §7 TanTa 推送提交

- 首次推送：**`d281118`**（TanTa `main`，GitHub API **2026-12-10 11:56:31 CST**；含结果、构建日志、`builds/` 三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）