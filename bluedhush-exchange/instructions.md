# 去广面板按页合并任务书（PANEL-REGROUP-20261209，面板重组轮）

## §0 证据锚点（Arue 23:03 亲口要求 + 截图 + 源码核对）

### 0.1 Arue 2026-12-09 23:03 原话

> “另外这个去广也要优化一下，叠太多了，有点明明是同一页里的干嘛要分开，太杂乱了”

截图（22:59，去广环展开）里一圈 **13 个**功能球，互相重叠遮挡：官方号、开屏、身边、横幅、轮播、列表、访客、底栏、我的 VIP、我的服务、通话、会话卡、爱心。明明同一页里的开关被拆成一个个球，又多又乱。

### 0.2 当前去广 13 个开关一览（逐个核对过源码，key 与所属页）

源码出处（main HEAD `12ff3cde`）：`projects/bluedhush/BHOverlay.m:573-590`（`buildGroups` 去广分类）、`projects/bluedhush/BHSettingsKeys.h`（key 常量）、`projects/bluedhush/Tweak.xm`（hook 目标）。

| # | 球名 | key | 所属页 | 证据 |
|---|---|---|---|---|
| 1 | 开屏 | `BHSwitch_no_splash` | 启动页 | BHOverlay.m:575 |
| 2 | 身边 | `BHSwitch_no_nearby_ad` | 身边页 | BHOverlay.m:576 |
| 3 | 横幅 | `BHSwitch_no_dating_banner` | 身边页 | BHOverlay.m:577 |
| 4 | 轮播 | `BHSwitch_no_carousel` | 身边页 | BHOverlay.m:578 |
| 5 | 列表 | `BHSwitch_no_nearby_list_ad` | 身边页 | BHOverlay.m:579 |
| 6 | 访客 | `BHSwitch_no_visitor_ad` | **访客页（独立页）** | 见 §0.3 |
| 7 | 底栏 | `BHSwitch_clean_tabbar` | 底栏 | BHOverlay.m:581 |
| 8 | 我的VIP | `BHSwitch_no_mine_vip` | 我的页 | BHOverlay.m:584 |
| 9 | 我的服务 | `BHSwitch_no_mine_service` | 我的页 | BHOverlay.m:585 |
| 10 | 通话 | `BHSwitch_no_call_module` | 聊天页（身边通话模块） | BHOverlay.m:586 |
| 11 | 会话卡 | `BHSwitch_no_session_call_card` | 聊天页 | BHOverlay.m:587 |
| 12 | 爱心 | `BHSwitch_no_chat_heart` | 聊天页 | BHOverlay.m:588 |
| 13 | 官方号 | `BHSwitch_no_official_acct` | 聊天页（官方账号会话） | BHOverlay.m:589 |

### 0.3 访客归属已从源码核对（不是猜的）

- `BHSwitch_no_visitor_ad` 的 hook 目标是 `RecentlyVisitorViewController` 的 `p_processWithNewVisitors:` / `refreshVisitor` / `loadMoreVisitor`（`Tweak.xm:593-647`），过滤其中 uid==0 的广告占位条目。
- `RecentlyVisitorViewController` 是独立的访客页（谁看过我列表），**不属于身边页，也不属于我的页**。因此访客单列一个页面球，不并入身边页或我的页。
- 合并后去广环共 **6 个页面球**，正好顶格（≤6），见 §1。

### 0.4 为什么 13 个球会叠：展开半径的数学

- 展开逻辑 `BHOverlay.m:980`：`radius = (n >= 7) ? 110.0 : 100.0`；13 个球均分 360°，弧距 ≈ 2π×110/13 ≈ **53pt**，球直径 48pt，球与球之间只剩约 5pt；再经舞台边缘夹回（`:1001-1002`，左右留 28px、上下留 28px），球被往里压，重叠遮挡（截图为证）。
- 6 个球走半径 100pt 分支时弧距 ≈ 2π×100/6 ≈ **105pt**，球与球之间约 57pt 空隙，不会叠。这是本轮只改组织、不改动效就能解决的根本原因。

### 0.5 本轮不许改坏的部分（已验证通过的现状）

- 12 组去广 hook 与后续开关（`no_mine_vip`、`no_mine_service`、`no_call_module`、`no_session_call_card`、`no_chat_heart`、`no_official_acct`、`touch_trail`）的行为一律不变；本轮只改面板组织，不改去广逻辑。
- 白块现状：header 仍是 277（`=109+101+67`），本轮不碰；REV21 修法 shelve 中。
- FLEX 开关（`BHSwitch_flex_debug`）默认关，网络监听强制关，本轮不动。
- 面板现状：纯透明背景、防误触、漂浮球动效、DESIGN.md 规范，本轮不动。
- 注意：`DESIGN.md` 里写的“去广（7 项）”已过期——REV13/14/16 陆续加到 13 项。按 DESIGN.md 自身规矩“改面板先改这份 DESIGN.md，再改代码”，本轮 Minis 先改 DESIGN.md 的去广分类清单（7 项 → 6 页面球），再改代码；DESIGN.md 里其他 token（颜色、字号、圆角、动效）一律不动。
- 现有三件套（本轮默认重编，见 §1.4）：REV22 deb 598,336 B，SHA `3e50937f…`；dylib 313,628 B，SHA `92c2ed6c…`；plist 76 B，SHA `8c97ffce…`（S2F2 验收值）。

## §1 任务：去广环按页合并，只留 6 个页面球

### 1.1 合并方案（13 个开关 → 6 个页面球）

| # | 页面球（2 字标签） | 包含的开关 key（底层不动） | 球数 |
|---|---|---|---|
| 1 | 身边 | `no_nearby_ad`、`no_dating_banner`、`no_carousel`、`no_nearby_list_ad` | 4 |
| 2 | 聊天 | `no_official_acct`、`no_call_module`、`no_session_call_card`、`no_chat_heart` | 4 |
| 3 | 我的 | `no_mine_vip`、`no_mine_service` | 2 |
| 4 | 访客 | `no_visitor_ad` | 1 |
| 5 | 开屏 | `no_splash` | 1 |
| 6 | 底栏 | `clean_tabbar` | 1 |

- 页面球标签一律 2 个字（DESIGN.md 规矩：球上标签 2 字以内，不换行）：身边、聊天、我的、访客、开屏、底栏。
- 点页面球 = 该页全部去广开关一起开/关：**该组未全开时点一下 → 整组全开；该组已全开时点一下 → 整组全关**。不许出现“点一下只开其中一个”的行为。
- 页面球状态 = 该组是否全开：全开时亮黄（内圆点满 + 放大 1.06 倍，现行 `BHFuncButton` 规则），非全开时不亮。组内个别开关若被其他途径改动过，下次以整组状态为准，不许显示半开态、也不许为此加第三种状态。
- **底层 `BHSwitch_*` key 一律不动、不迁移、不改名**：页面球只是同时设置它那组 key（逐个调现成的 `BHSetSwitch` / `BHSwitchEnabled`，不许新写存储、不许改 `BHSettings.m` 的注册表）。`BHAllKeys()` 清单不变；各 hook 读到的 key 与现在逐字节一致。
- 展开半径：6 个球走现行 `n < 7` 分支（半径 100pt），弧距约 105pt；**不许为本轮改半径、改球尺寸（48pt）、改展开动效（520ms、45ms 延迟、Q 弹曲线）**——重叠是球太多造成的，不是半径造成的。舞台边缘夹回逻辑（左右 28px、上下 28px）原样保留。
- 横条（如有“分类名 + 开/总数”“全开/全关”横条）：计数与全开/全关按页面组计，例如“去广 6/6 已开”指 6 个页面球全开。Minis 先核对横条实现再改；**若当前代码里没有横条，不许凭空加一个**，只改球本身。
- 面板其他分类球（消息 2 项、特权 2 项、相册 1 项、增强 2 项：轨迹 + 调试）**一律不动**，只动去广分类内部的组织。

### 1.2 实施顺序

1. 先改 `DESIGN.md` 的去广分类清单（7 项 → 6 页面球，写清每球含哪几个开关），再改代码。
2. 再改 `BHOverlay.m` 的 `buildGroups`：去广分类的 `items` 从 13 个单开关条目改成 6 个页面组条目（每组带 key 列表）；点页面球的联动逻辑（整组一起开/关、状态取整组是否全开）写在 `funcTapped:` 一处，不许在 6 处各写一份。
3. 不改 `BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`BHRemove*.m`、`BHFlex.m`；不改 hook 逻辑、不改白块相关代码。
4. **本轮不加任何探针。** Arue 2026-12-09 23:03 立规：探针只出一个完整版、一次性补齐，不许一版加探针、下一版删探针来回折腾；面板重组是纯 UI 组织改动，不需要运行时探针，不许顺手加探针。

### 1.3 基线核对（开工前先核对，基线不对就停）

- 代码基线：rev22 分支 HEAD **`f22777a`**（完整 hash `f22777a2812f766494973aeae4ddb3a9a7c22739`，`BHFlex.m` 471 行）。diff 相对 `f22777a`，只改面板组织证明必须改的部分，其余文件逐字节一致。
- main 同步基线：**必须是当前 main HEAD `12ff3cde`**（完整 hash `12ff3cde9de957e4dacfb01371b0f60e0dccc8f4`）。
  - 同步前先核对：main HEAD 仍是 `12ff3cde`；`BHProbeP1.h/.m` 在 main 上不存在（404）。
  - 基线不对（main HEAD 已变、或两个死文件又回来了）就**停下来报**，不许用旧提交当同步父提交，不许树替换式提交把旧树写回 main。
  - 同步方式：以当前 main HEAD 为父提交做正常合并 / 追加提交，禁止单父提交的树替换；同步描述须把真正的同步合并（含冲突）写全。

## §2 铁律（沿用全部既有铁律 + 本轮新增）

- 只动 `projects/bluedhush/BHOverlay.m`（面板组织）与 `~/workspace/bluedhush-design/DESIGN.md`（去广清单）；不碰 `projects/flextest/`、主插件 REV20 基线文件、`builds-flex/`、`builds/` 里的旧三件套（重编后新三件套按 §4 交付）。
- 0 swizzle；FLEX 开关默认关；网络监听强制关。
- 基线：代码基线 rev22 `f22777a`；main 同步基线当前 main HEAD `12ff3cde`（§1.3）；本轮成品仍为 REV22（不许另起 REV23 编号）；不许碰卡片行、不许碰白块。
- **不许删任何文件**（`.theos` 构建产物仍在 main 树里，单独清理，删前仍按规矩先问 Arue）。
- 底层 key 不动、不迁移、不改名；`BHAllKeys()` 不变；去广 hook 逻辑不变。
- **本轮是去广面板重组的第 1 轮；真机仍不通过就停手报父侧，不许自开第 2 轮。**

## §3 沙箱验收

- diff 核对：相对 `f22777a` 只改 `BHOverlay.m` 与 `DESIGN.md`（+ 同步提交本身）；`BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`BHRemove*.m`、`BHFlex.m` 逐字节一致；`BHAllKeys()` 清单不变；无新增探针代码、无新增开关 key。
- 结构核对：去广分类 items 为 6 个页面组（身边 4、聊天 4、我的 2、访客 1、开屏 1、底栏 1），每组 key 列表与 §1.1 表逐项一致；标签均为 2 字；展开半径走 `n < 7` 分支（100pt）。
- 联动核对：点页面球的逻辑只在一处实现整组开/关；状态取整组是否全开；无半开态、无单开分支。
- DESIGN.md 核对：去广清单已改为 6 页面球且与代码一致；其余 token（颜色、字号、圆角、动效）未变。
- 构建：`EXIT=0`；三件套 SHA 重核并记录；构建日志全文归档。
- main 同步核对：同步提交的父提交链须以 `12ff3cde` 为基线（merge_base 核实）；同步后 `BHProbeP1.h/.m` 在 main 上仍不存在；main 与 rev22 的树比对（排除 `.theos` 与 `BUILD-LOG.md`）除同步提交本身外全部一致。
- 结果文件数字逐项实测复核，错的记下来；行号须按新文件实测重算。

## §4 交付与真机验收

- 结果文件：`bluedhush-exchange/results/task-panel-regroup.md`（全文，含 diff 摘要、DESIGN.md 改动、三件套新 SHA、Ai-TuTu 提交与 TanTa 推送 commit）。
- 构建日志：`bluedhush-exchange/results/task-panel-regroup-build.log`（全文，含 `EXIT=0`）。
- 三件套：TanTa `builds/`（REV22 新包，覆盖式，不带版本号：`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`）。
- 代码推 Ai-TuTu `projects/bluedhush/`，记提交 hash 与时间。
- 真机复测步骤（给 Arue，沿用 Stage 2 §5 十步的证据口径）：
  1. 覆盖安装 REV22 新三件套（不卸 REV20，用安装工具正常覆盖；两个 dylib 的注入方式与 S2F3 相同：`BluedHush.dylib` 与 `libFLEX.dylib` 一起注进 `Blued.app/Frameworks/`）。
  2. 杀进程重进 → 主入口球 → 点「去广」分类球 → 展开后一圈应为 **6 个球**（身边、聊天、我的、访客、开屏、底栏），**无重叠、无遮挡**。证据：展开截图。
  3. 逐个点 6 个页面球开/关：点「身边」关 → 身边页横幅、轮播、列表广告应出现；再点「身边」开 → 全部消失。点「聊天」关 → 聊天页官方号、通话、会话卡、爱心应出现；再点开 → 全部消失。点「我的」关 → 我的页 VIP 蓝卡、服务 cell 应出现；再点开 → 全部消失。点「访客」关 → 访客页广告占位应出现；再点开 → 消失。点「开屏」「底栏」各验证一次开/关。证据：每页开/关各一张截图 + `BHOverlay.log`（首行 `074R22-20261209`）。
  4. 页面球状态：整组全开时球亮黄，全关时不亮；不存在半开态。证据：截图。
  5. 消息/特权/相册/增强四个分类球展开后内容与原来一致（增强里仍有「轨迹」「调试」，「调试」默认关；FLEX 球不出现）。证据：截图。
  6. 白块：身边页 header 应仍 **277**（=109+101+67），首行头像顶 ≈287pt；变了即污染，停下查。证据：取证球 dump 一张 + 同刻截图。
  7. 开关 3 次无闪退；身边页下拉刷新正常。证据：截图 + 日志无闪退。
  8. 发回 `BHOverlay.log`（启动起完整）+ 第 2–7 步截图与 dump。**出问题立即重装 REV20 三件套（`~/workspace/your_files/`）并附 `.ips`（没有就写“未提供”）。**

## §5 止损

- 本轮是去广面板重组的第 1 轮；真机仍不通过就停手报父侧，不许自开第 2 轮。
- 面板重组与白块、同城分页、聊天卡片闪是三条独立线：本轮只验收面板组织，不许顺手合入白块修法、同城修法或聊天卡片修法；发现其他线的问题只记录进结果文件，不动手。
