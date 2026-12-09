# 完整探针版结果（PROBE-BUNDLE-20261210 / 074R21P2）

- task_id: 完整探针版 · build tag `074R21P2-20261210`
- 代码基线：REV20 `c3851e2`（完整 hash `c3851e289eb9ba4b4f2ae74f469917caaf9b87ad`）
- 工作分支：`probe`，提交 **`1b35671`**（父 **`c3851e2`**，GitHub API **2026-12-10 00:47:13 CST**）
- 三件套：deb **87,506 B** `b8ffd625…`；dylib **295,700 B** `60bebcd8…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；P-1 判定 / U-2 / U-6 / U-3 / B 组 / C 组 / D 组全部待真机采数**

---

## §0 结论先行

1. **日志修法（§1）已完成并自测**：定位到三处根因（200KB 按字节轮转切头、无启动头、fallback 原子覆写），改为「启动头第 1 行 + 追加写 + 单次写与 fsync + 不轮转 + 旧文件整份改名保留」；沙箱等价单测：首行=启动头、写 3000 行不丢、重启后新文件首行仍是启动头、旧文件整份保留。
2. **探针 21 条全在**：P-1 的 7 条从 main 历史 `3c71d36` 原样取回（306 行，与 P-1 验收一致）；新增 6 条（A9/A10/B4/C4/D1/D2）在新建的 `BHProbeBundle.h/.m`（203 行）；B1–B3 是 FLEX 现场查（无代码），B5 只采基线。
3. **只读**：全部探针先调 orig 原样返回；`BHProbeBundle.m` 内无 `return 0.0`/`return NO`/`@[]` 改写；`heightForRow` 探针体内无取 cell；`BHSwitch_no_scene_match` 全仓 0；REV20 业务代码只被改了两处指定位置（sweep 的一行只读调用点、C4 的两行只读 frame 日志）。
4. **探针版 header 仍是 277**（未动三态/约束/写回；待真机复核）。
5. **一处与 §3.3 的偏差（如实报）**：探针版**未合并进 main**。原因：探针版树基于 `c3851e2`（REV20，无 FLEX/无面板重组），而当前 main `f95210e7` 已是 REV22（含 FLEX 融合 + 6 页面球）；把 REV20 树合进 main 会把这两个功能回退，与「main 与工作分支树一致」在语义上冲突且不可接受。故 **main 保持 `f95210e7` 不动，探针代码只在 `probe` 分支**，main 上 `BHProbe*` 仍 404（已核对）。请父侧确认此处置。

---

## §1 日志修法（§1.1–§1.3）

### 1.1 三处根因（读 REV20 `BHOverlay.m` 定位）

| 缺陷 | 根因（代码原文行） | 说明 |
|---|---|---|
| 文件只剩十几秒内容 | `BHLogWriteLine` 里 `if (size > 200*1024) { seekToFileOffset(size-100KB); 读尾巴; writeToFile 原子覆写 }` | 超 200KB 就**按字节**截掉前半段 → 启动段整段丢失，只剩尾部；日志写得快时 200KB 只需十几秒 |
| 首行是半截行 | 同上：`size - 100*1024` 是**任意字节偏移**，不是行边界 | 新文件第 1 字节落在某行中间 → 首行半截 |
| 启动时没有启动行 | 全文无启动头写入；`BHLog(@"build=…")` 在窗口 setup 时才写 | 启动行缺失、顺序也无保证 |
| 极端：只剩最后一条 | catch 分支 fallback 把 `gBHLogPath` 换到 Caches 并 `writeToFile` **原子写**（整文件重建） | 一旦触发就丢全部历史 |

### 1.2 修法（只动写盘）

- 删除 200KB 轮转、删除 fallback 原子覆写。
- `BHLogWriteLine` 改为：确保文件存在 → `NSFileHandle` 打开 → `seekToEndOfFile` → **单次 `writeData`** 整行 → `synchronizeFile`（fsync）→ 关闭。
- 启动头：`BHLog` 里 `dispatch_once` 首写，先写 `[时间] probe log boot build=074R21P2-20261210 base=c3851e2 injected=1`，保证是本次日志文件第 1 行。
- 不丢头：`BHLogArchivePreviousIfNeeded()`（dispatch_once）在首写前执行——若旧 `BHOverlay.log` 非空，**整份改名**为 `BHOverlay-yyyyMMdd-HHmmss.log` 保留（不删不截），再新建空文件写启动头。
- 未动：sweep 判定、三态目标、#5 改写、y109 修法、M-4/M-3、任何 hook 返回值、开关注册、面板结构。

### 1.3 自验（沙箱侧等价单测）

用 C 复刻同一算法（启动头 + 追加 + fsync + 不轮转 + 重启改名）实测：

```
size=171068                     # 3000 行全保留（旧实现 >200KB 会切头）
first=[T0] probe log boot build=074R21P2-20261210 base=c3851e2 injected=1
first_is_boot=1
second_first_is_boot=1          # 模拟第二次启动，新文件首行仍是启动头
old_kept_size=171068            # 旧文件整份保留
```

（说明：沙箱无 iOS 运行时，无法真跑进程；以上为同一写盘算法的等价单测。真机自验见 §5 取证脚本：首行必须是启动头。）

---

## §2 21 条探针逐条（安装/编码/格式/只读/状态）

### A 组（10 条）

| 条 | 内容 | 安装标签（日志） | 状态 |
|---|---|---|---|
| A1 | 全窗日志 + 5 条方法探针 `installed=1`（P-1a/b/c + P-2r + P-3r）+ r18 安装行 | `probe cellHeight installed=1` 等 5 行 + `probe syncTopHeader: encoding normalized and matched` | **待真机**（依赖 §1 日志修法） |
| A2 | 4 次进入 + ≥5 次下拉刷新（取证脚本） | 触发条件，无独立行 | **待真机** |
| A3 | P-1a `+cellHeight`（元类，d16@0:8） | `probe cellHeight ret=… caller… / callerMatch / summary` | 代码已取回安装；**待真机** |
| A4 | P-1b `heightForRow`（d32@0:8@16@24） | `probe heightForRow sec/row/ret/modelCount / summary` | 同上 |
| A5 | P-1c `numberOfRows`（q32@0:8@16q24） | `probe numberOfRows sec/ret / summary` | 同上 |
| A6 | P-1d 复用 r18 | `probe syncTopHeader …` | 同上 |
| A7 | P-1e 约束清单/contentSize/切换器 | `probe constraint idx=…`、`probe contentSize h=…`、`probe tabSwitch …` | 同上 |
| A8 | P-2r `p_shouldShowRecommendModule`（B16@0:8）/ P-3r `setNearbySceneMatchingModelArray:`（v24@0:8@16） | `probe recommendModule ret/summary`、`probe sceneMatchArray inCount/storedCount/summary` | 同上 |
| A9 | U-2 候选只读：`p_totalHeight`/`switchTopHeight`/`p_footerHeight`（d@:）+ `heightForHeaderInSection:`/`heightForFooterInSection:`（d@:@q） | `probe A9 <name> ret=… caller0/1/2`、`probe A9 heightForHeader/heightForFooter sec/ret` | 代码已装；**待真机** |
| A10 | `p_rowForData:`（q@:@）+ 模型计数入口行 | `probe A10 rowForData ret/dataCls`、`probe A10 modelArrayGetter present=` | 代码已装；**待真机** |

### B 组（5 条）

| 条 | 形式 | 状态 |
|---|---|---|
| B1 分页器 owner（delegate 类 + 父 VC） | FLEX 现场查（REV22 上做，不进探针版代码） | **待真机**（步骤见 §5 第一段） |
| B2 建页方法与调用栈 | FLEX 现场查 | **待真机** |
| B3 `BDDiscoveryViewController` 双重身份 | FLEX 现场查 | **待真机** |
| B4 是否走 xib（`BDNearbyScrollView`/`BDDynamicADTopView`/`BDNewPartSliderView` 的 `initWithCoder:` 只记，@24@0:8@16） | 代码探针（已装） | 已装；**待真机** |
| B5 方案 C 空表副作用 | 只采基线：本轮无 C 代码，**空表副作用待 C 过渡版实测**（不猜） | 待真机 |

### C 组（4 条）

| 条 | 形式 | 状态 |
|---|---|---|
| C1 启动起完整日志（首帧 vs M-5/M-4 首命中） | 日志补采（依赖 §1） | **待真机** |
| C2 启动后 1 秒内 2–3 份聊天页 dump | 真机操作 | **待真机** |
| C3 闪的瞬间截图 | 真机 | **待真机** |
| C4 `BHChatKickHeaderRelayout` 前后 header frame（只记） | 代码探针（`BHRemoveDelegatePatch.m` 内 2 行只读日志；无行为改动） | 已装；**待真机** |

### D 组（2 条）

| 条 | 形式 | 状态 |
|---|---|---|
| D1 服务消息/小蓝情报局行身份（`BDSessionViewController tableView:cellForRowAtIndexPath:`，@@:@@ — 只读记录 cell 类名与 model 类名） | 代码探针 | 已装；**待真机** |
| D2 开关状态只读（13 个 key 逐条 `probe switchState`）+ 爱心谓词 | 代码探针；**076 表无聊天窗口爱心按钮响应方法 → 按任务书记 `heartProbe missing=1` 并停止该条**（不猜方法名） | 已装；**待真机** |

### 只读性核对（代码走读）

- `+cellHeight` 体内 `return r`（原值）；`heightForRow` `return r`；`p_shouldShowRecommendModule` `return r`（不试返 NO）；`setNearbySceneMatchingModelArray:` 原参数透传，无 `@[]`/nil。
- A9/A10/B4/C4/D1 全部「先调 orig 再记日志、原样返回」。
- `heightForRow` 探针体内 0 处 `cellForRowAtIndexPath:` / `visibleCells`（`BHProbeP1.m` 内亦 0）。
- 注：`BHProbeBundle.m` 因 D1 需要，含**选择器字符串** `tableView:cellForRowAtIndexPath:`（是 hook 目标，不是调用）；按任务书 D1 要求实现，特此说明以免与红线 grep 混淆。

---

## §3 基线与沙箱核对

- 编译：**00:46** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- 二进制串（`strings -a`）：`probe log boot build=` 1、`base=c3851e2` 1、`074R21P2-20261210` 1、`BHProbeBundle` 20、`probe A9` 5、`probe A10` 2、`probe nibInit` 1、`probe chatHeaderFrame` 2、`probe sessionRow` 1、`probe switchState` 1、`probe chatHeaderFrame before/after` 各 1。
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`；包内 `BluedHush.dylib` + `BluedHush.plist`；filter 双 bundle 原样。
- `BHProbeP1OnNearbySweep`：sweep 1 处调用（唯一既有代码改动点）。
- main：HEAD `f95210e7`（未变），`BHProbeP1.h`/`BHProbeBundle.h` 404；探针只进 `probe` 分支（提交 `1b35671`）。**未合并 main 的原因见 §0 第 5 条。**

## §4 BHLog 占位符/实参对照（本轮新增）

| # | 位置 | 占位符 | 实参 |
|---|---|---|---|
| 1 | boot 行（BHOverlay） | 0 | 0 |
| 2-8 | BHProbeBundle install 行（class absent / not defined / expected/actual / already / installed） | 0/0/2/1/1 | 同左 |
| 9-11 | A9 三个 d@: 探针 `probe A9 <n> ret=%.1f caller0=%@ caller1=%@ caller2=%@` | 4 | 4 |
| 12-13 | A9 header/footer `probe A9 heightForHeader sec=%ld ret=%.1f` | 2 | 2 |
| 14 | A10 `ret=%ld dataCls=%@` | 2 | 2 |
| 15 | A10 `modelArrayGetter present=%ld` | 1 | 1 |
| 16 | B4 `probe nibInit cls=%@ called=1` | 1 | 1 |
| 17 | D1 `probe sessionRow cls=%@ kind=%@ sec=%ld row=%ld` | 4 | 4 |
| 18 | D2 `probe switchState key=%@ on=%d` | 2 | 2 |
| 19 | D2 `heartProbe missing=1 (…)` | 0 | 0 |
| 20-21 | C4 `probe chatHeaderFrame before/after={{%.1f, %.1f}, {%.1f, %.1f}}` | 4 | 4 |

`BHLog` 已带 `NS_FORMAT_FUNCTION`，编译 0 warning 即无错位。

## §5 交付（五句话）

1. **代码提交**：Ai-TuTu `probe` 分支 **`1b35671`**（父 `c3851e2`，API 2026-12-10 00:47:13 CST），9 个文件：`BHProbeP1.h/.m`、`BHProbeBundle.h/.m`、`BHOverlay.m`（日志修法 + tag）、`BHRemoveDelegatePatch.m`（C4 两行）、`BHRemoveSweep.m`（一行只读调用）、`Makefile`、`Tweak.xm`。
2. **沙箱产物**：deb **87,506 B** `b8ffd625f324ba924f2f6bce6815bca020385540b42da534cc4730f3c46c3fc1`；dylib **295,700 B** `60bebcd8dca65e7217136659e9b7bb5f2ece1c0965057fec3cd7291f969a4cb4`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
3. **TanTa 归档**：`probe-bundle/BluedHush.{deb,dylib,plist}` 三项 SHA 与第 2 条一致；`results/task-probe-bundle-build.log`（SHA `59af6e3333b9e7f05480c3e5267afd17275df371f574c3cc0f23e45d8215d183`，含 `EXIT=0`）。
4. **工作树产物与干净产物**：本包在工作树编出后直接归档（同一 SHA），未做二次干净重编（探针版不交付生产，测完即恢复）。
5. **未覆盖**：`builds/` 的 REV22 面板重组三件套（`d5f0ca8d…`/`793031ff…`）未动；`~/workspace/your_files/` 基线未动。

## §6 真机取证（三段，写清给 Arue）

**第一段：FLEX 现场查 B1–B3（当前 REV22 在机上，装探针版之前做完）**
1. 进身边页 → 增强球里开「调试」→ 点 FLEX 球打开 → 点工具栏「视图」→ 视图层级树找 `BDNearbyScrollView`。
2. 点「点选」选中它，看对象详情：记 `delegate` 类名、父 VC 类名（B1）；看第二页容器 `UIView @440,0` 由哪个方法建/加入、建页调用栈（B2）；核对 delegate 是不是 `BDDiscoveryViewController`（B3，是/否写死）。
3. 发回：B1–B3 结论 + 对象详情截图 + 层级树截图。

**第二段：代码探针（装探针版后，启动起完整日志）**
1. 装探针版（从 REV22 覆盖安装，先让父侧备份当前三件套）。**先导出日志再操作**：首行必须是 `probe log boot build=074R21P2-20261210 base=c3851e2`。
2. 进身边页 **4 次**（每次等 3 秒、离开停 3 秒以上再进），期间**下拉刷新 ≥5 次**（自己数）。
3. 取证：身边页 dump ×3（副球「取证」单点导出）+ 同刻截图；我的页 dump ×2（间隔 5 秒）；聊天列表 dump ×2；身边页截图 ×2（白区 + 切换器）。
4. 导出**完整日志**（首行=启动头，不截断）连同 dump/截图发回。

**第三段：聊天卡片闪 C1–C3（与第二段同一次启动）**
1. 杀进程冷启动，立刻进聊天列表：启动后 1 秒内连抓 2–3 份 dump（或录屏），看有没有一份 header hidden=0（C2）。
2. 闪的瞬间截图一张（C3）。
3. C1 用第二段那份启动起完整日志，看首帧 vs M-5/M-4 首命中先后。
4. 测完**重装 REV20 恢复**：恢复用 TanTa `builds/` 历史提交里的 REV20 三件套（deb `0ddbb798…`、dylib `f3844a60…`、plist `8c97ffce…`，见 REV20 验收记录），或按 `c3851e2` 重编。**恢复后 FLEX 融合与 6 页面球暂不在机上**，等后续修法轮以 REV22 为基线合入。闪退先回滚 REV20，再往下 REV17；REV19/18/16/14/12/10/9 禁装。

## §7 未闭合

1. P-1 判定、U-2/U-6/U-3、B 组、C 组、D 组结论全部待真机采数（本轮只交探针与日志修法）。
2. §3.3 的 main 合并未执行（原因见 §0 第 5 条），请父侧确认处置。
3. 探针版不修任何问题：白块仍 277、同城仍在、聊天卡片闪未修——四条线独立，本轮不许顺手修。
4. 探针一次到位，本轮不删探针；去除版等功能全做好后统一做。

## §8 TanTa 推送提交

- 首次推送：**`fb370da`**（TanTa `main`，GitHub API **2026-12-10 00:49:50 CST**；含结果、构建日志、`probe-bundle/` 三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）