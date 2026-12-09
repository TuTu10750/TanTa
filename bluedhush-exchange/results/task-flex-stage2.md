# FLEX Stage 2 融合结果（REV22，沙箱侧完成，真机待验）

- task_id: FLEX Stage 2 · build tag `074R22-20261209`
- 基线：主插件 REV20 `c3851e2`；FLEX `63a6f58`；`libFLEX.dylib` 1,571,988 B / `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（未重编）
- 代码：Ai-TuTu 分支 **`rev22`** 提交 **`eae7425`**（父提交 **`c3851e2`**，GitHub API 实测 **2026-12-09 18:08:39 CST**）；并入 main 的 merge 提交 `6e06d78`（18:08:40 CST）
- 三件套：deb **598,142 B** `604345eb…`；dylib **313,628 B** `d8218bf2…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；Stage 2 通过/不通过待 §5 真机十步的证据，本文件不写真机已验**

---

## §0 结论先行

1. **入口按 Arue 17:46 的新设计**：开关放在「增强」分类球里（第 1 个「轨迹」不动，第 2 个 **「调试」**，key `BHSwitch_flex_debug`），开关开 = FLEX 独立红球出现，开关关 = 球立即消失（FLEX 若开着先收）。
2. **默认关做对了**：`BHKeyFlexDebug` **没有**进 `BHAllKeys()`（那会给 `@YES`），改为启动时单独 `registerDefaults:@{ BHKeyFlexDebug: @NO }`；`BHFlexSwitchOn()` 取不到值时也返回 NO（双保险）。
3. **开关关 = 零加载**：`%ctor` 与 `Tweak.xm` 0 处 dlopen / `FLEXManager` / 建球；dlopen 只出现在 `BHFlex.m:237` 的点球回调 `BHFTShow` 里；建球只出现在 `BHFlexSetEnabled` / `BHFlexRestoreIfEnabled` 两条路径（:426 / :443）。
4. **三件套原样移植**：修法 A（:267 附近）、修法 B（:146 每次 show 都跑）、汉化（`FLEXI18N.m`，363 条，TSV↔头文件逐字节一致）。
5. `setSkippedViewPredicate` 已接入（:255 区，只调一次，类名以 `BH` 开头即跳过）。
6. **12 组 hook 与白块逻辑零改动**：`git diff c3851e2..eae7425` 对 `BHRemove.m` / `BHRemoveDelegatePatch.m` / `BHRemoveSweep.m` / `BHRev14Soulmate.m` / `Tweak.xm` **为空**（REV20 的 20/20 replacement、29/29 guard 计数天然不变）；`p_shouldShowRecommendModule` / `BHSwitch_no_scene_match` / `+cellHeight` / `nearbySceneMatchingModelArray` 全仓 0 命中。
7. `libFLEX.dylib` 与 7 份 LICENSE 已进 deb；主 dylib 对 FLEX 的**动态依赖 0**。

---

## §1 逐条回应（六件）

### ① 打包 libFLEX + 按需 dlopen

- `vendor/libFLEX.dylib` 取自 TanTa `builds-flex/libFLEX.dylib`，实测 SHA `ba7db9da…`（一致性已核对）。
- `Makefile` `before-package`（:31 起）把 `libFLEX.dylib` 拷进 `$(THEOS_STAGING_DIR)/Library/MobileSubstrate/DynamicLibraries/`（与 `BluedHush.dylib` 同目录 → 候选 A 的 `dladdr()` 能拼到），7 份 LICENSE 拷进 `usr/share/doc/com.aitu.bluedhush/`。
- dlopen 只在点球时：候选 A `BHFTNeighborPath()`（:217，`dladdr` 取自身路径同目录）→ 成功即停；失败记 `dlerror()` 原文再试候选 B `BHFTLegacyPath()`（:225，`/Library/Application Support/FLEXLoader/libFLEX.dylib`）；两条 `dlerror()` 各自一行（`:206` `BHFTTryDlopen`）。
- 失败 fail-safe：球留在原地、下次点按重试、不闪退、不藏球。
- 取类：`objc_getClass("FLEXManager")`，FLEX 头文件不进工程。

### ② 入口接线（逐行）

| 改动 | 位置 | 内容 |
|---|---|---|
| 新 key | `BHSettingsKeys.h:23` | `#define BHKeyFlexDebug @"BHSwitch_flex_debug"` |
| 单独注册 @NO | `BHSettings.m:31` | `registerDefaults:@{ BHKeyFlexDebug: @NO }`（**不在 BHAllKeys()**） |
| 网络强制关 | `BHSettings.m:34` | 启动时 `flex_networkObserverEnabled = NO` |
| 增强分类第 2 球 | `BHOverlay.m:604` | `@{ @"key": BHKeyFlexDebug, @"short": @"调试" }` |
| 开关联动 | `BHOverlay.m:1058-1061` | `funcTapped:` 里 key 命中 → `BHFlexSetEnabled(now)` + 日志 `flex: switch=` |
| 点球先收面板 | `BHOverlay.m:1262` 注册、`:1243` 实现、`:1247` 面板对象调用 | `BHFlexSetPanelCollapseFunction(BHCollapsePanelForFLEX)` → `[_panel closeSubPanel] / closeAll` |
| 启动恢复建球 | `BHOverlay.m:1264` | `BHFlexRestoreIfEnabled()`（只建球，不 dlopen） |
| FLEX 开着点主球=收起 | `BHOverlay.m:1635` | `if (BHFlexIsShown()) { BHFlexHide(); return; }` |

开关关的防呆顺序写死在 `BHFlexSetEnabled`（:426）：`if (gFTShown) BHFTHide();` → `FLEXI18NStop();` → 撤窗口（`gFTWindow.hidden = YES; gFTWindow = nil;`）→ 日志 `ball destroyed`。

### ③ FLEX 悬浮球

- `BHFTCreateBall`（:401）：40×40 红色圆、白字 `FLEX` 11pt、`windowLevel = UIWindowLevelAlert + 1.0`（2001），窗口只 40×40、只收自己矩形内触摸、**永不 makeKeyWindow**、可拖（4pt 阈值）。
- **默认位置**：`x = W-60, y = H-190`（比 flextest 的 `H-120` 上移 70pt）。原因：取证球默认中心 `(W-72, H-74)`，占 `y H-94..H-54`；flextest 位置占 `y H-120..H-80`，两者重叠 8×14pt。上移后 FLEX 球占 `y H-190..H-150`，**与取证球完全不重叠**。
- 单击 toggle 以实际状态为准：`gFTShown = full`（:322，只有 show 后窗口确为全屏才置位）；否则下次点按重试 show。
- 日志（写 `Documents/BHFlexTest.log`，前缀 `[BHFlexTest]` 原样）：`ctor` 由主插件启动路径经 `restore enabled=` 取代（外部测试包已卸载，`%ctor` 不再存在，等价入口日志改为 `restore enabled=<0/1>` 与 `switch=on/off`、`ball created level=2001`），其余行（`ball tap` / `dlopen try|ok|fail` / `FLEXManager got|nil` / `networkObserverEnabled=` / `showExplorer called` / `hideExplorer called` / `key restored to host window=` / `explorerWindow frame set to` / `fixA effective=` / `glass replaced count=` / `i18n scan` / `i18n total` / `i18n guard selfcheck`）全部保留。

### ④ 网络监听强制关

- `BHAllKeys` 之外单独 `setBool:NO forKey:@"flex_networkObserverEnabled"`（`BHSettings.m:34`，启动即执行）。
- 每次 show 前读一次并记日志（`BHFlex.m:251-252`）。
- `setNetworkDebuggingEnabled` 全仓 0 次；`flex_networkObserverEnabled = YES` 0 次。

### ⑤ 三件套移植对照（flextest → 主插件）

| 能力 | flextest（60f3c32） | 主插件 REV22 |
|---|---|---|
| 修法 A1 主窗设回 key | `Tweak.xm` `BHFTFullscreenHostWindow` + `makeKeyWindow` | `BHFlex.m:82` + `:267` 起 |
| 修法 A2 show 前强制全屏 | `Tweak.xm` A2 段 | `BHFlex.m:277` 起（scene→screen 三级回退） |
| 修法 B 玻璃→blur | `Tweak.xm:124-151` | `BHFlex.m:146` `BHFTFixGlass`，show 后立即 + 0.3s 各一次（:306/:313） |
| 汉化启动/停止 | `Tweak.xm` show/hide 分支 | `BHFlex.m:318-319` / `:332` |
| 汉化模块 | `FLEXI18N.h/.m` + `FLEXI18NDict.h` + `i18n-zh.tsv` + `gen_i18n_dict.py` | 同名文件原样搬入，词典 **363 条**，`gen_i18n_dict.py` 复跑 `DICT_SAME`（逐字节一致） |
| 守卫自检 | 运行时一行 | 保留 `i18n guard selfcheck rejected=0 dict=363`，离线复算 363/0 |
| 排除 BH* 视图 | 无（测试包没有面板） | 新增 `setSkippedViewPredicate:`（:255 区），只调一次 |
| 顺序 | pre-show → A1 → A2 → show → fixA 判定 → dump/玻璃 → +0.3s → 汉化 | 完全一致（`BHFlex.m:237-322`） |

`showExplorer` / `hideExplorer` / A1 / A2 / B 全在 `dispatch_async(dispatch_get_main_queue(), ...)` 内（点球回调本身已切主队列）。

### ⑥ 12 组 hook 与白块零改动

- `git diff --stat c3851e2 eae7425 -- BHRemove.m BHRemoveDelegatePatch.m BHRemoveSweep.m BHRev14Soulmate.m Tweak.xm` → **空**。→ REV20 的 20/20 replacement、29/29 guard、三态常量、三态机、contentSize 兜底全部原样。
- 卡片行相关：`p_shouldShowRecommendModule` / `BHSwitch_no_scene_match` / `+cellHeight` / `nearbySceneMatchingModelArray` 在 `projects/bluedhush/*.m` 里 **0 命中**。
- 探针已清：`BHProbeP1.h/.m` 不存在、`Makefile` 无 `BHProbeP1.m`、`Tweak.xm` 912 行（REV20 原样）；dylib 里 `074R21P1` 0 次、`BHProbeP1` 0 次。

---

## §2 铁律自查

| 项 | 结果 |
|---|---|
| FLEX 源码 0 改动 | ✅ `/root/flex-src` 只读；`libFLEX.dylib` 未重编（包内 `ba7db9da…`） |
| 只改 `projects/bluedhush/` | ✅ 19 个文件（见 §4），`projects/flextest/` 0 改动，`builds-flex/libFLEX.dylib` 与 `stage1/` 0 改动 |
| 0 swizzle / 0 FLEX 类修改 | ✅ `MSHookMessage` / `MSHookFunction` / `method_exchangeImplementations` / `class_addMethod` = 0 |
| 12 组 hook + 白块不变 | ✅ 相关文件 diff 为空 |
| 卡片行零碰 | ✅ 四个关键词全仓 0 |
| 网络监控关 | ✅ 见 ④ |
| 主线程 | ✅ 全在 main queue |
| 不覆盖 stage1 / builds-flex/libFLEX | ✅ 只新增 `stage2/` 与覆盖 `builds/`（探针版下线，见 §4） |

---

## §3 沙箱验收

### 3.1 编译与包

- 最终构建 **18:07:51** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- deb 内容实测：`var/jb/Library/MobileSubstrate/DynamicLibraries/{BluedHush.dylib, BluedHush.plist, libFLEX.dylib}` + `var/jb/usr/share/doc/com.aitu.bluedhush/` 下 **7 份 LICENSE**。
- control：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64` / 依赖 `mobilesubstrate (>= 0.9.5000)`。
- filter plist：`{ "com.danlan.xiaolan", "com.bluecity.blued" }`（与 REV20 一致，未改）。
- 包内 `libFLEX.dylib` SHA 实测 `ba7db9da…` ✅；`BluedHush.dylib` 依赖里 `FLEX.dylib` 出现 **0** 次。
- 二进制串抽查：`074R22-20261209` 1、`074R21P1` 0、`BHProbeP1` 0、`BHSwitch_flex_debug` 1、`i18n scan` 2、`fixA effective` 1、`networkObserverEnabled` 2、`dlopen try` 1、`FLEXManager got` 1、`ball tap` 2、`restore enabled` 1、`skippedViewPredicate` 2。

### 3.2 判定

**沙箱侧全部通过；Stage 2 通过/不通过待真机十步证据**（按 §3.2，缺真机证据不能判“通过”）。

---

## §4 交付（五句话）

1. **主插件代码提交**：Ai-TuTu 分支 `rev22` **`eae7425`**（父提交 **`c3851e2`**，API 2026-12-09 18:08:39 CST）；并入 main 的 merge 提交 `6e06d78`（18:08:40 CST）；19 个文件：`BHFlex.h/.m`、`FLEXI18N.h/.m`、`FLEXI18NDict.h`、`i18n-zh.tsv`、`gen_i18n_dict.py`、`vendor/libFLEX.dylib`、`vendor/licenses/`（7）、`BHOverlay.m`、`BHSettings.m`、`BHSettingsKeys.h`、`Makefile`。
2. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（包内实测一致）。
3. **沙箱 REV22 三件套**：deb **598,142 B** `604345eb593d9bbe1cbf38190ca592e8cc424426e736333a7ae88235a010914e`；dylib **313,628 B** `d8218bf2de24eed1bb74296afdca695f497acd1e40d18c61cb17c61f83465742`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
4. **TanTa `builds/` 归档**：`BluedHush.{deb,dylib,plist}` 三项 SHA 与第 3 条**逐项一致**。覆盖前 `builds/` 是探针版（deb 84,808 B `59cbd433…`、dylib 279,048 B `85d5582d…`），**本轮覆盖即表示探针版下线**。
5. **`builds-flex/stage2/` 镜像**：`BluedHush.{deb,dylib,plist}` 与主槽位逐项一致 + `libFLEX.dylib`（1,571,988 B / `ba7db9da…`）单独一份。构建日志 `results/task-flex-stage2-build.log`（SHA `8caca5fcd92d8045779b66bc099486e88a507f32b31768cfb9f64edebd75d51b`，含 `EXIT=0`）。

## §5 真机步骤（给 Arue，10 步）

1. 先卸载 `FLEXTest` 测试包（1.0.0-4，不卸会有两个 FLEX 球）；再按装 REV20 的流程自签安装 REV22 三件套（覆盖安装）。
2. 杀进程重进 → 主入口球 →「增强」→ 应有两个开关球「轨迹」「调试」，「调试」必须是**关**。证据：截图 + `BHOverlay.log`（首行 `074R22-20261209`）。
3. 关面板回身边页 → **不应有红色 FLEX 球**（只有主球与取证球）。证据：截图 + `BHFlexTest.log` 无 `dlopen` 行。
4. 点「调试」开 → FLEX 红球立即出现在右下角（与取证球不重叠）。证据：截图 + `ball created level=2001`。
5. 点「调试」关 → FLEX 球立即消失。证据：截图 + 日志。
6. 再开 → 点 FLEX 球 → 工具条全宽且 5 个词中文。证据：截图 + `dlopen ok` / `FLEXManager got` / `showExplorer called` / `networkObserverEnabled=0` / `fixA effective=1`。
7. 点「菜单」看 Globals 行中文（`App 代理`/`主窗口`/`根视图控制器`/`Cookie`）；点「视图层级」看“视图层级树”“筛选”；点「点选」点 header 应选中 `BDNearbyHeaderView {(0,0),(440,277)}`。证据：三张截图。
8. 开关 3 次无闪退；身边页下拉刷新正常；「轨迹」开关仍可用。证据：截图 + 日志无闪退。
9. 取证球 dump 一张 + 同刻截图：header 应仍 **277**（=109+101+67），首行头像顶 ≈287pt。**变了即污染，停下查。**
10. 发回 `BHFlexTest.log` + `BHOverlay.log`（启动起完整）+ 第 2–9 步截图与 dump。**出问题立即重装 REV20 三件套（`~/workspace/your_files/`）并附 `.ips`（没有就写“未提供”）。**

## §6 未闭合

1. Stage 2 判定待真机（§5 十步证据未回）。
2. Stage 3（直达视图层级 + 取证联动）、Stage 4（全量回归与体积报告）未开始。
3. P-1 补测仍未做（与 REV22 互不阻塞，仍用探针版三件套单独跑）。
4. S1L2 的 3 条漏网 transient 串（`Setting superclasses…` / `Saving Image…` / `Browse Bundle as Database…`）仍留在未翻清单，本轮不动词典。
5. fishhook 与宿主重复符号：只 dlopen 已编 dylib，仍不涉及。
6. 本包 `FLEXTest` 测试包已不再需要（真机第 1 步要求卸载）；`builds-flex/stage1/*` 保留作回滚/对照。

## §7 TanTa 推送提交

- 首次推送：**`c0ec86d`**（TanTa `main`，GitHub API 实测 **2026-12-09 18:10:00 CST**（UTC 10:10:00）；含结果、构建日志、`builds/` 覆盖与 `builds-flex/stage2/` 镜像）
- 回填：`__PUSH2__`（内容：本段推送信息）