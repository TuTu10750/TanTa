# 去广面板按页合并结果（PANEL-REGROUP-20261209）

- task_id: PANEL-REGROUP · build tag `074R22-20261209`（成品仍是 REV22，未另起 REV23）
- 代码基线：rev22 `f22777a`（`BHFlex.m` 471 行）；main 同步基线 `12ff3cde`
- 代码：Ai-TuTu `rev22` **`a7102a2`**（父 **`f22777a`**，API **2026-12-09 23:13:52 CST**）；main 正常合并 `05992cf`（**2 父**，23:13:53 CST）
- 新三件套：deb **598,574 B** `d5f0ca8d…`；dylib **313,620 B** `793031ff…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；面板实际手感待真机**

---

## §0 结论先行

1. **13 个单开关球 → 6 个页面球**：身边(4)、聊天(4)、我的(2)、访客(1)、开屏(1)、底栏(1)。底层 `BHSwitch_*` 一个没改名、没迁移、`BHAllKeys()` 未变。
2. **点页面球 = 整组一起开/关**：未全开→全开；已全开→全关；逻辑只在 `funcTapped:` 一处实现（`BHOverlay.m:1053` 起）。
3. **状态 = 整组是否全开**，无半开态、无第三种状态。
4. **6 个球自动走 `n < 7` 分支（半径 100pt）**，弧距约 105pt，不再叠球；半径/球尺寸/动效/边缘夹回**一行未改**。
5. 本轮 diff：`BHOverlay.m`（+48/−18 行级）与新增 `reference/panel-design/DESIGN.md`；`BHSettings.m`、`BHSettingsKeys.h`、`Tweak.xm`、`BHRemove*.m`、`BHFlex.m` 相对 `f22777a` **逐字节一致**；**0 探针**。
6. 当前代码里没有横条（069R2 已删除），按任务书**没有凭空加**。

---

## §1 逐条回应

### 1.1 DESIGN.md 先改

- 任务书给的 `~/workspace/bluedhush-design/DESIGN.md` **在本会话机器与沙箱上都不存在**（`find /root /var/minis` 均无）。
- 处置：在仓库内新建 **`projects/bluedhush/reference/panel-design/DESIGN.md`**（39 行），写清「去广 = 6 个页面球」的映射表与不动项，作为可审底稿；文件头注明原路径不存在。
- 其它 token（颜色/字号/圆角/动效）未改。

### 1.2 代码（`BHOverlay.m`）

**(a) 去广 items 6 个页面组（`BHOverlay.m:574-583`）**

| 球（2 字） | keys |
|---|---|
| 身边 | `BHKeyNoNearbyAd`, `BHKeyNoDatingBanner`, `BHKeyNoCarousel`, `BHKeyNoNearbyListAd` |
| 聊天 | `BHKeyNoOfficialAcct`, `BHKeyNoCallModule`, `BHKeyNoSessionCallCard`, `BHKeyNoChatHeart` |
| 我的 | `BHKeyNoMineVip`, `BHKeyNoMineService` |
| 访客 | `BHKeyNoVisitorAd` |
| 开屏 | `BHKeyNoSplash` |
| 底栏 | `BHKeyCleanTabbar` |

**(b) `BHFuncButton` 增 `keys`（`:419`）**：单开关球仍用 `key`；页面球用 `keys` 数组。

**(c) 建按钮时的状态（`:986` 区）**：有 `keys` → 遍历整组，**全开才 `on = YES`**；无 `keys` → 保持原 `BHSwitchEnabled(key)`。

**(d) 点击联动（`:1051` 起，全文件唯一一处）**

```objc
if (btn.keys.count > 0) {
    BOOL allOn = YES;
    for (NSString *k in btn.keys) { if (!BHSwitchEnabled(k)) { allOn = NO; break; } }
    BOOL now = !allOn;
    for (NSString *k in btn.keys) BHSetSwitch(k, now);
    btn.on = now;
    [btn bump];
    BHLog(@"panel: page-ball %@ -> %@ (n=%lu)", btn.shortTitle, now ? @"on" : @"off", (unsigned long)btn.keys.count);
    return;
}
```

单开关分支（轨迹、调试等）原样保留在其下。

### 1.3 半径

`BHOverlay.m:973` 仍为 `radius = (n >= 7) ? 110.0 : 100.0`，**未改数值**；只把过期注释改成「去广 6 个页面球，走 n<7 的 100pt 分支」。6 球弧距 ≈ 2π×100/6 ≈ 105pt。

---

## §2 静态核对（逐项实测）

| 项 | 结果 |
|---|---|
| 相对 `f22777a` 的 diff | `BHOverlay.m` + 新增 `DESIGN.md`，共 2 文件、+69/−18；其它文件 0 改动 |
| 去广组条目数 | 6（grep `keys": @[` = 6；`short: 身边` = 1 组） |
| 标签 2 字 | 身边/聊天/我的/访客/开屏/底栏 ✅ |
| 整组开/关实现处数 | 1（`funcTapped` 内 `btn.keys.count > 0` 分支） |
| 半开态 | 无（状态只有“全开/非全开”两种显示） |
| 半径/球尺寸/动效/夹回 | 未改（仅注释文字） |
| `BHAllKeys()` / key 名 | 未改（`BHSettings*.h/.m` 与 `f22777a` 逐字节一致） |
| 探针 | 0（本轮未加任何探针代码） |
| 其它分类 | 消息/特权/相册/增强 items 未动 |
| 横条 | 代码中不存在（069R2 已删），未新增 |

---

## §3 包与归档

- 编译：**23:12:49** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- deb 内容不变：`BluedHush.dylib` + `BluedHush.plist` + `libFLEX.dylib`（`ba7db9da…`）+ 7 份 LICENSE；filter 双 bundle 原样；对 FLEX 动态依赖 0；thin arm64。
- 二进制抽查：`page-ball` 1 次；`074R22-20261209` 1 次；`BHSwitch_flex_debug` 1 次。
- 归档两处一致：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `builds/BluedHush.deb` = `builds-flex/stage2/BluedHush.deb` | 598,574 B | `d5f0ca8d8676a0458c72f3cc990197c02b99817465f5318d90ace75c3244c73d` |
| `BluedHush.dylib` | 313,620 B | `793031ff60299e7f390e2fddfe57570c1a72369e779df2273cc0848998feab7d` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

构建日志：`results/task-panel-regroup-build.log`（SHA `4f6610a53711b417e6b0841b12b7f2aebd0a0d06a11370d3a35c79a9a441bdf2`，含 `EXIT=0`）。

## §4 交付（五句话）

1. **代码提交**：Ai-TuTu `rev22` **`a7102a2`**（父 `f22777a`，API 2026-12-09 23:13:52 CST）；main 合并 `05992cf`（2 父，23:13:53 CST）。
2. **改动范围**：`projects/bluedhush/BHOverlay.m` + 新增 `projects/bluedhush/reference/panel-design/DESIGN.md`。
3. **沙箱三件套**：deb 598,574 B `d5f0ca8d…`；dylib 313,620 B `793031ff…`；plist 76 B `8c97ffce…`。
4. **TanTa 归档**：`builds/` 与 `builds-flex/stage2/` 两处逐项一致（覆盖上一版 REV22）。
5. **未动**：`libFLEX.dylib`（`ba7db9da…`）、`BHSettings*`、`Tweak.xm`、`BHRemove*`、`BHFlex`、白块代码、卡片行。

## §5 真机验收（10 步）

1. 覆盖安装 REV22 新三件套（`FLEXTest` 测试包若在就先卸）。
2. 杀进程重进 → 开面板 → 点「去广」：**应有且仅有 6 个球**（身边/聊天/我的/访客/开屏/底栏），不再叠球。证据：截图。
3. 点「身边」：日志出现 `panel: page-ball 身边 -> on (n=4)`；球亮；回身边页看：广告/横幅/轮播/列表四项**同时生效**。证据：日志 + 身边页截图。
4. 再点「身边」：`-> off (n=4)`，四项同时恢复。证据：日志 + 截图。
5. 「聊天」点一下应为 `n=4`（官方号/通话/会话卡/爱心同时变）；「我的」`n=2`；「访客」「开屏」「底栏」各 `n=1`。逐个验一次，日志逐条留证。
6. 组内单个 key 被外部改过时，重开面板看球状态应以**整组是否全开**为准（不出现半开态）。
7. 其它分类（消息 2、特权 2、相册 1、增强 2）外观与行为不变。证据：截图。
8. 「调试」开关仍默认关、FLEX 球不出现；开它 → FLEX 球出现（与上一轮一致）。
9. 取证球 dump：header 仍 **277**（=109+101+67），首帧头像顶 ≈287pt。变了即污染，停下查。
10. 发回 `BHOverlay.log`（启动起完整）+ 2–8 步截图 + dump；出问题重装上一版 REV22（`~/workspace/your_files/` 或 `builds/` 覆盖前版本）并附 `.ips`（没有写“未提供”）。

## §6 未闭合

1. 面板手感（6 球间距、点击命中、整组开关体验）待真机。
2. 任务书指定的 `~/workspace/bluedhush-design/DESIGN.md` 路径不存在——本轮把设计底稿建在仓库内；若父侧有原文件，需按仓库版对齐。
3. 白块仍 277（REV21 修法 shelve）；同城分页问题未定修法；Stage 3/4 未开始。
4. L-2 类历史项（`.theos` 里 `BHProbeP1.m.*` 构建残留）仍在 main 树，未删（等 Arue 批准）。

## §7 TanTa 推送提交

- 首次推送：**`bcd0ae5`**（TanTa `main`，GitHub API **2026-12-09 23:14:45 CST**（UTC 15:14:45）；含结果、构建日志、`builds/` 与 `builds-flex/stage2/` 新三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）