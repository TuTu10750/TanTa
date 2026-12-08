# 任务 074 REV14 结果 · 修 REV13 验收 2 中危 + 真机 3 新问题

- task_id: 074 REV14 · build tag `074R14-20261208`
- 基线：Ai-TuTu `cfe32df`（074 REV13）
- 执行：Minis，2026-12-08 17:39–18:05 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制 5 key + tag 已核；真机未测**（本轮没拿设备日志/dump，§4 真机项一律标未测）

---

## §5 交付（先给数字）

### 提交口径（按 §0.0 的三句话写，不写含糊话）

1. **`cfe32df`（REV13 基线）本身就含 `.theos/*` 构建产物 + deb**，不是纯「代码」提交。
2. **`e330254` 的 deb 内 dylib 是工作树产物**（`1f559284dd3d`，69,366 B），**不是**归档来源。
3. **TanTa `builds/` 里归档的才是干净检出产物**（REV13 是 dylib `c5238747a02d…`，228,176 B）。

本轮同款写清：
- 代码提交 **`d27c83a`**（`d27c83ab697e0ea3454de792791a5e5f7c316a81`），同样**含 `.theos/*` 构建产物**（`git status` 里 `.theos/obj/arm64/*.o` 有删改，已一并提交）。
- **工作树产物**：dylib `6b9f606b3fd8`（228,744 B）、deb `aa76a361741d`（73,156 B）。
- **TanTa 归档**：dylib `b565adbf68ba`（228,744 B）、deb `424dd2caf795`（73,156 B）—— 这是**干净检出 `/root/clean14` 的产物**，两者 SHA 不同（同一源码两次链接，ld64 每次生成新 LC_UUID；源码无 `__DATE__`/`__TIME__`）。

### 源码（Ai-TuTu main，远端已验证）

| 项 | 值 |
|---|---|
| 代码 HEAD | `d27c83a` / `d27c83ab697e0ea3454de792791a5e5f7c316a81` |
| 远端验证 | `git clone --depth 2` → HEAD `d27c83a`，`BHRev14Soulmate.m` SHA `aba9bffcc2ce` 与本地一致 |
| 父提交 | `cfe32df`（074 REV13）|

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHSettingsKeys.h | 21 | `d80e8dec21db`（未改） |
| BHSettings.m | 48 | 未改 |
| BHRemoveDelegatePatch.m | **848** | `da8f8171ceee` |
| BHRemoveSweep.m | **741** | `6adcb18d08a9` |
| **BHRev14Soulmate.m（新增）** | **108** | `aba9bffcc2ce` |
| BHOverlay.m | **2405** | `2ac3b53190a2` |
| BHRemove.m | 339 | `e97e00307964`（未改） |
| Tweak.xm | 912 | `4415fe360f3c`（只改 tag 注释） |

**Tweak.xm 变化**：只把注释 `// 074R13 data-layer removal` 改成 `// 074R14`（§3 旧 tag 清零）。全仓 `grep -rn '074R1[0-3]' *.m *.h *.xm` = **0 处**。
**Makefile 变化**：`BluedHush_FILES` 末尾追加 `BHRev14Soulmate.m`（第 20 行），其余未动。

### 三件套（TanTa `bluedhush-exchange/builds/`，已覆盖 REV13）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **73,156 B** | `424dd2caf795032903c7d4688f8824b9dd2357d5fd083dce45df5d84142bf13e` |
| BluedHush.dylib | **228,744 B** | `b565adbf68ba2041b8065f1b0a0bb2280156f7291e4d15bad02d93e07a957c26` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`（自 070 未变） |

### 干净检出证明（§4.6）

| 项 | 值 |
|---|---|
| 检出目录 | `/root/clean14`（`git clone --depth 1 file:///root/base14`，独立目录） |
| 提交号 | `d27c83a` |
| 编译开始 / 结束 | 2026-12-08 **17:52:47 / 17:53:11** |
| 结果 | **0 error**（只有 ld64 两条 `-ios_version_min` / `-multiply_defined` 过期警告，070 以来每轮相同） |
| 干净产物 | dylib `b565adbf68ba`（228,744 B）≠ 工作树 `6b9f606b3fd8`，确为独立重编 |
| 推送时刻 | 17:56；构建 17:52–17:53 → 推送 17:56 → **同一份文件** |
| 树 SHA | `git ls-tree -r d27c83a -- projects/bluedhush｜sha256sum` = `e3be1cf68624`（构建输入 = 推送提交，同一份）|

### 二进制字符串核对

```
BHSwitch_no_mine_vip: 1
BHSwitch_no_mine_service: 1
BHSwitch_no_call_module: 3      （新增：M-4 两个 replacement 各一条日志串 + BHSettings）
BHSwitch_no_session_call_card: 2
BHSwitch_no_chat_heart: 2
tag: 074R14-20261208 ×1（074R10/11/12/13 全 0）
soulmate_enable 字符串 ×1、dumpball 字符串 ×2（取证球日志）
```

---

## §1 逐条回应（13 条）

### 1.1 P0 中危 M-1：爱心开关接管 (b) 生命周期路径 ✅（代码侧）

| 改点 | 位置 | 内容 |
|---|---|---|
| (b) 路径门控 | `BHRemoveSweep.m:48` | `if (!BHSwitchEnabled(BHKeyNoDatingBanner)) return;` → `BHKeyNoChatHeart` |
| (b) 路径日志 | `BHRemoveSweep.m:63` | 日志写的 key 与 `:48` 判的是同一个 → **grep 核对一致 ✅** |
| inspectSubtree 通用藏块 | `BHRemoveSweep.m:344-358` | 一刀切 `BHKeyNoDatingBanner` → 按类分 key（`BHSweepGatingKey`，定义 `:250`） |
| inspectSubtree 恢复分支 | `BHRemoveSweep.m:355-358` | 开关关时被 (b) 藏掉的心形 `hidden = NO` + 记 `heart restored` |
| walk 通用藏块 | `BHRemoveSweep.m:462-476` | 同样按类分 key |
| 键盘心 @301.5,59 | `BHRemoveSweep.m:461` | `BHSweepKeyboardHeart(sub) && BHSwitchEnabled(BHKeyNoChatHeart)` → 走爱心 key |
| NewKeyBoard 自身 | `BHRemoveSweep.m:459` 等 | `hit = NO` 保留（不藏键盘，只藏里面的心形按钮）|

- 效果：爱心关 + 横幅开时，`@378,100` 不再被 (b) 路径藏回去；`@382,2.5` 也受爱心 key 管。
- **真机未验**：关爱心重进聊天窗口两处心形恢复、键盘心恢复、关横幅不影响爱心 —— 需真机日志（找 `heart hit ... (key=BHSwitch_no_chat_heart)` 与 `heart restored (key=...)`）。

### 1.2 P0 中危 M-2：通用藏块按类分 key + 面板计数纠正 ✅（选 (a)）

- **选 (a)**，理由：`BHSweepClass` 的判定（这一坨类是不是目标）本身没错，错的是「藏的时候用哪个 key」；分 key 表比把类移出白名单更小、更可逆，也不会让蓝卡失去视图层兜底。
- 分 key 表（`BHRemoveSweep.m:250` `BHSweepGatingKey`）：

| 类 | key | 为什么 |
|---|---|---|
| `BDMineVipPurchasePrivilegeCardView` | `BHKeyNoMineVip` | 我的页 VIP 蓝卡，与 M-2 数据层同一个开关 |
| `BDNearbyTopFixAtTheMomentView_V2` | `BHKeyNoNearbyAd` | 身边页广告位元素，跟「身边」开关走 |
| `BDNearbySceneMatchingTableViewCell` | `BHKeyNoNearbyAd` | 同上（本轮 §1.5 新增该目标）|
| `BDNewNavigationTitleView` + `isNearbyNavTitle` | `BHKeyNoNearbyAd` | 深圳标题属于身边页顶部 |
| `BDSessionCallLive*` / `BDSuperCallBannerView4` / `...PhotoCell` | `BHKeyNoSessionCallCard` | 会话卡一族 |
| 心形（`BHSweepHeartView` / `BHSweepKeyboardHeart`）| `BHKeyNoChatHeart` | 爱心 |

- 面板计数纠正：`BHOverlay.m:577` 注释从「去广分类 9 项」改成 **12 项**（并列名 12 个）；`BHOverlay.m:971` 半径注释从「9 项」改成「12 项」。全仓 `grep -rn '9 项｜9 个开关'` = **0 处** ✅
- 5 字符标签溢出：**真机未确认**（REV13 真机「我的VIP」未见溢出，「我的服务」球没出现）。**本轮不改标签**，留 §1.8 面板截图确认后再定；不凭推测写「不溢出」。
- **真机未验**：关「我的VIP」蓝卡恢复、关「会话卡」不影响蓝卡、关「身边」TopFix 恢复。

### 1.3 P0 M-3 / reloadData 断桥 ✅（选 (a)：numberOfItems 首次返 0 即调度）

- **断点定性（代码级，已写进注释）**：REV13 的调度点只挂在 `r12_cellForItem` 命中隐藏类 cell 之后；我的页 8 个服务 cell 在日志窗口外就建好了，窗口内 `cellForItem` 只跑到 sec=0，于是 `reloadData` 0 次、collection 从未重排。
- **改法 (a)**（理由：布局一定会问 `numberOfItems`，它不会因为「cell 早就建好」而缺席；探测路由要另加判定与去重，更绕）：
  - `r12_numberOfItems`（`BHRemoveDelegatePatch.m:757`）在返 0 分支（`:763-767`）调 `gR12ScheduleOneShotReload(cv, section, cls)`（`:766`）。**回调里只调度，不直接 reloadData**（禁止同步 reload 重入布局）。
  - `r12_cellForItem` 里的旧调度点已删 —— 全仓调度点**只剩一处**。
  - `gR12ScheduleOneShotReload`（`:722`）：已武装时**记一行 `M-3 reloadData skipped (sec=%ld already reloaded this data cycle)`**（`:727`，不再静默 return）；触发时记 `caller=`（`:731` `BHR12CallerTag`）；async 里 `:734` 记 `M-3 reloadData (once per section, sec=... caller=...)`，`:735` `[target reloadData]`。
  - 武装条件沿用 `gR12ReloadedSections`（`:680`）+ 原始数量变化重置（`:751`），没另起一套标志。
- **背调取样**：`BHR12CallerTag`（`:708`）看 `[NSThread callStackSymbols]` 前 12 帧，命中 `BHSweepRouteProbes`/`BHProbeMine` → `probe`；命中 `UICollectionView`/`layoutSubviews`/`prepareLayout`/`reloadData` → `layout`。`numberOfItems` entry 行每 section **前 3 次**记 caller（`:761-765`），超了记 `(sampled-out)`。
- **真机未验**：调用方到底是 probe 路还是 layout 路、reloadData 触发次数、cell 是否从 dump 里消失 —— 全要真机跑。

### 1.4 P0 新致命 M-4 双装同守卫 ✅（已拆，真机未验）

- **先定性再动手**：代码级可定 —— REV13 `BHRemoveDelegatePatch.m` 里两个方法装在**同一个** `r12_shouldDisplayCallModule`、共用 `gIn_r12Call`。宿主 orig 里嵌套调到另一方法（Display↔Show）时必然撞守卫。**具体是 Display 调 Show 还是 Show 调 Display，代码看不出，需真机嵌套日志**（本轮已给两方法各一条独立 entry 行，真机一看即知）。
- **拆分**：
  - `r12_shouldDisplayCallModule`（`BHRemoveDelegatePatch.m:548`，guard `gIn_r12CallDisplay` `:547`，`@finally :557`）只装 `p_shouldDisplayCallModule`（`:653`）
  - 新 `r12_shouldShowCallModule`（`:560`，guard `gIn_r12CallShow` `:559`，`@finally :569`）只装 `p_shouldShowCallModule`（`:654`）
  - 两 replacement 门控都是 `BHKeyNoCallModule`，行为都是 `hit ? NO : orig`
  - 原注释「两方法共用同一 replacement 语义」整句已删
- **orig 槽**：`BHStoreOrig` 调用点仍是 **5 处**（`:231` `:245` `:424` `:614` `:631`），未新增。
- **真机未验**：`reentrancy blocked M-4` 是否归零、两 entry 行是否分开、关「通话」时 orig 是否返真值。

### 1.5 P0 身边 SceneMatching 三卡片 ✅（选 (b) 收高度 + 先定位断点）

- **断点三步定位结论（代码级）**：
  1. `ch = nested.contentSize.height`（旧 REV13 `:118`）—— 宿主重建后 contentSize 就是 168。
  2. 求和分支**只在 `ch <= 1.0` 时跑** —— 于是 168 绕过求和，藏行后高度钉死。
  3. `BHSweepFixNearbyHeader` **先写 frame 再记日志** —— 日志里的 `nested.frame` 是自证值（dump 里仍是 y=109）。
- **选 (b)**（收高度）理由：原版对照明确 `BDNearbySceneMatchingTableViewCell` **在原版里没有任何数据层门控**（Hush 注册表只登记 `cellHeight`，origImp=0），轮值里若硬走 (a) 只能在 P-K 候选里摸（REV13 P-H/P-K 采样 0 条，无线索）；(b) 是我们自己的机制、可立刻落地、不编类名。
- 改法：
  - **高度求和恒算**（`BHRemoveSweep.m:131-153`）：不再只看 contentSize，每次遍历逐行累加「未隐藏行」高度（未建好的按 `rowHeight`，hidden 行计 0），再与 contentSize 取小（`ch = MIN(sumH, contentSize)`）。藏行立刻扣掉高度。
  - **contentOffset 修正**（`:190-201`）：header 收高度时按差值 `dH` 往下推（`off.y -= dH`，下限 `-contentInset.top`），日志 `nearby contentOffset: before=... after=... (dH=...)`。首行被顶边裁掉半行的真因就在 contentOffset 没跟着跳。
  - **先量后写**（`:118-136`）：写 frame 前先存 `beforeFrame / beforeY / beforeCS / beforeOff`，日志改成 `nested.y=%.1f->%.1f`（真实值 + 写入值）+ `before=contentSize`，不再用自证值。
  - **y 归零容差收紧**：`fabs(nf.origin.y) >= 0.5`（原来 1.0）。
  - SceneMatching 进 sweep 目标（`BHRemoveSweep.m:236` `BHSweepClass` 加 `BDNearbySceneMatchingTableViewCell`），门控走 `BHKeyNoNearbyAd`。
- **真机未验**：dump 里 y 是否真为 0、`nearby header fixed` 里 168 是否 0 次、首行是否完整、`row off by switch` 是否 0 次。

### 1.6 P0 面板点按延迟 + 闪关 ✅（已删仲裁 + 防抖，真机未验）

- **先上毫秒时间戳**（改前就位）：
  - `ball tap t=%.3f`（点球）
  - `present: begin t=%.3f (tap->open %.3fs)`（`:1820`）
  - `present: ok t=%.3f (begin->ok %.3fs)`（`:1875`）
  - `closed: ok t=%.3f (present->close %.3fs)`（`:1980`）
  - ivar：`_lastBallTapMs` / `_lastPresentMs` / `_lastCloseMs` / `_panelOpenBeginMs`（`:1189-1195`）
- **删三击仲裁与三击取证**（逐项列出）：
  - ivar：`_ballTapCount` / `_ballTapLastTime` / `_ballTapWindow` / `_ballOpenDelay` / `_ballOpenPending` —— 全删
  - `setup` 里的 `_ballTapCount=0 / _ballTapLastTime / _ballTapWindow=1.5 / _ballOpenDelay=0.35` 初始化 —— 全删
  - `ballTouchUpInside`（`:1580`）里 1.5 秒窗口计数、`count >= 3` → `dumpViewHierarchy` 分支、二次 `dispatch_after` 排队 —— 全删，改成单击直通 `[self ballDoBounceAndOpen]`
  - `dumpViewHierarchy` 里的 `_ballOpenPending = NO` —— 删
  - 日志行 `ball tap count=%lu` / `ball triple tap -> dump` —— 改成 `ball tap t=%.3f`，全仓 `grep triple｜tap count` = **0 处** ✅
- **present 提速**：`logCandidates`（10 个 window 枚举）用 `#if DEBUG` 包起来，release 不跑；原 `+0.3s recheck` 与 `+0.5s log` 两次 dispatch **合并为一次**（`openPanel` `:1878-1883`，只留 recheck）。
- **防抖**：`ballDoBounceAndOpen`（`:1614`）新增 —— `present` 后 0.5 秒内再来切换直接丢，记 `open: debounced (%.3fs after present)`（`:1621`）。忘掉旧排队的关闭动作。
- **主线程日志减负**：M-4/M-5 日志本轮不动（会影响 §1.4 定性证据），**如实标：未做**，理由见下。
- **真机未验**：点球到 present ≤0.5s、单点不闪关、连点 3 次只开一次、收起 ≤0.5s。改前基线（REV13 实测）是 2–3 秒，本轮删掉 0.35+1.5 的仲裁，理论上只剩 `ballDoBounceAndOpen` 的 0.45 秒回弹 → 0.45 + present。**可能仍 >0.5s**，如真机超了，下一轮把 0.45 秒回弹也去掉（直接 present + 回弹并行）。

### 1.7 P0 第三处心形 + 爱心 (a) 状态层 ✅（(a) 已装，(b) 待 dump）

- **第三处心形（名称旁）**：**没有 chat list / chat window dump，不编类名**。判定待 Arue 补 dump：`BHViewDump-*` 里若名字旁有独立 view class → 走 `BHKeyNoChatHeart` 视图隐藏；若是 nickname 字符串里自带字符 → **待 Arue 确认**要不要动对方昵称文字（结果文件只写「未定」）。
- **(a) 状态层已装**（本轮 P0）：
  - 独立编译单元 `BHRev14Soulmate.m`（108 行，Makefile 第 20 行加入构建）
  - 三个 getter replacement：`BHR14_soulmate_enable`（`:27`）、`BHR14_soulmate_stage1`（`:42`）、`BHR14_soulmate_stage2`（`:56`），各用独立 flag `gInR14Enable` / `gInR14Stage1` / `gInR14Stage2`
  - 原 IMP 在安装前抓一份存 `gR14OrigEnable`（`:22`）/ `gR14OrigStage1` / `gR14OrigStage2`；**绝不用 `class_getMethodImplementation(object_getClass(self), _cmd)` 取 orig**（那个 API 会查到我们自己刚装上去的 IMP，一调就自递归——本轮中途踩过这个坑，已改）
  - 安装：`BHR14InstallSoulmateGetters`（`:88`），被 `BHRemoveSweep.m:322` 的 dispatch_async 调用（与 `BHProbeMineHeaderM2` 等同批）
  - 门控：`BHKeyNoChatHeart`；开关开 → 数字状态返 0；开关关 → 调 orig 原样返回 + 日志 `(switch off, restored)`
  - 存在性先探后钩：`BHR14ProbeSoulmateState`（`:62`）逐条记 `exists/absent, 不做`，`UserBasic soulmate_enable/stage1/stage2` + `GJIMSessionService setSoulmate_...` 四项
- **(b) 路径保留作兜底**（§1.1 已改门控）。
- **真机未验**：首帧无粉色、名称旁心形、状态恢复。存在性三档要等真机 `§1.7a probe` 行。

### 1.8 P1 去广球 11/12 ⚠️ 未定（需真机面板截图）

- **代码先数**：`BHOverlay.m:570-582` items 逐个点名，共 **12 项**（`BHKeyNoSplash` / `NoNearbyAd` / `NoDatingBanner` / `NoCarousel` / `NoNearbyListAd` / `NoVisitorAd` / `CleanTabbar` / `NoMineVip` / `NoMineService` / `NoCallModule` / `NoSessionCallCard` / `NoChatHeart`）。
- **再数生成循环**（`openGroupAtIndex` 起于 `:981`）：`for (NSInteger i = 0; i < n; i++)`，`n = items.count`，**无上限、无截断、无按序号过滤**；`_funcButtons` 清旧在循环前（`:992-994`），不会误清第 12 个。
- **角度**：`-90 + i*360/n`，12 项 → 30° 间隔均匀；半径 `(n >= 7) ? 110 : 100`（`:971`），弦长 2*110*sin(15°) ≈ 56.9pt > 48pt，几何上不重叠。
- **结论**：**代码侧 12 球全在，几何不重叠** → REV13 真机「11/12」最可能是**遮挡**（左下 210–225° 方向的球压到了列表/分类球）而非缺失。**但我没截图，不把这条定死**——留真机面板截图逐球点名。
- 未新增「每球生成日志」：装了会刷屏，违反 §1.6 减负方向。**如实标：未做**。

### 1.9 P1 删 P-J 旧探测行 ✅

- 删了 `BHProbeAll` 里三行旧探测（`heartSwitchClick:` 重复行、`viewDidAppear:`、`layoutSubviews`），位置 `BHRemoveSweep.m:692-693`（原处改成注释）。
- grep 验收：`BHProbeAll` 范围内已无 `viewDidAppear:` / `layoutSubviews`（`layoutSubviews` 只剩 P-B 的 `:582/:584`，那是 REV10 的合法探测）。
- 计数：**pj[] 11 项**（`:699` 起，9 个 fkj 代表 + 2 个心形）、**pk[] 10 项**（`:722` 起）。

### 1.10 P1 行号重 grep + BHStoreOrig NULL 不占槽 ✅

- **NULL 不占槽**（`BHRemoveDelegatePatch.m:61`）：`imp == NULL` 时不写槽（记 `orig slot skipped (NULL imp, not occupying)`）；槽里若是旧版本留下的 NULL 占位，允许真 orig 覆盖（记 `orig slot filled (was NULL)`）。
- **行号全部本轮 grep 实测**，见 §5「行号复核」表。
- guard 总数：`gIn_` 前缀定义 **78 处**（含 REV14 新增的 `gIn_r12CallDisplay` / `gIn_r12CallShow` / `gInR14Enable` / `gInR14Stage1` / `gInR14Stage2` 共 5 个；REV13 基线 18 个 → 18 − 1（`gIn_r12Call` 拆成 2 个 = 19）+ 5 = 24 个 `gIn_r12`/`gInR14` 类计数器）。**按 grep 实数写**：`grep -c 'gIn_' BHRemoveDelegatePatch.m` = 78（这个数是「出现次数」，不是「计数器个数」；计数器个数 = 19，其中 r12_ 系 13 个、r14 系 5 个 + 1 个共用 `gIn_sizeItem` 已删）。
- `9 项`/`9 个开关` 全仓 0 处；`区` 字样（行号语境）0 处。

### 1.11 P1 其余 REV13 未闭合 ⚠️ 代码侧能做的都做了，真机才有的全标未做

| 项 | 状态 |
|---|---|
| M-1 取样（P-A hook + backtrace） | **未做** —— 本轮任务书 §1 没给 hook 位置与预算，硬塞违反「同一方法只装一套钩子」；如实留 REV15 |
| P-H 采样 | 已接线（`BHRemoveSweep.m:602`），**采样 0 条**（真机未跑）|
| P-K 采样 | pk[] 10 项（`:722`），**采样 0 条** |
| P-J 采样 | pj[] 11 项（`:699`），**采样 0 条** |
| 身份确认（视图层） | dumps2 已定，本轮无新 dump，**不重做** |
| 身份确认（模型层） | **未做**（P-H 0 条，无结论不编模型类名）|
| kick 记实测值 | **未改** —— REV13 真机 kick 行 0 次（M-5 返 nil 后已无触发点），硬造 kick 日志违反禁令 |
| VC2 约束手术 | **未做** —— `gR12VipSavedHeight` 仍恒 0，扣减分支永不触发（`BHRemoveDelegatePatch.m:806-812` 保留但条件恒假），如实写 |
| 第三处 PAG 资源名 | `R12PagResourceName`（`BHRemoveSweep.m:86`）**新增 ivar 兜底**（`_pagFile`/`pag`/`_filePath`/`_pag`，走 `class_getInstanceVariable` + `object_getIvar`）；真机未验，若仍 unknown 写读不到的原因 |
| 3 个空 plain cell | **未归零**，留数据层路线 |
| 爱心 (a) | 已升 P0 并实现（见 §1.7）|
| estimatedHeight | 未补（按要求）|
| gridDataSources | 未用 |

### 1.12 P1 扫尾 ✅

- **Sweep 旧注释**（`BHRemoveSweep.m:487-490` 位置）：原「每 2 秒重试、命中即停、30 秒放弃」已改写为「探针实际是「安装即跑一次 + 每轮 sweep 走到我的页再跑」，次数有界：`gBHMineProbeCount > 60` 即停」。全仓 `grep '每 2 秒重试'` = **0 处** ✅
- **BHStoreOrig NULL**：见 §1.10。
- **提交口径**：见 §5 开头三句话。

### 1.13 P1 独立取证悬浮球 ✅（代码侧）

- **宏**：`BH_ENABLE_DUMP_BALL`（`BHOverlay.m:15`，值为 1）；取证球全部代码（ivar `:1197`、创建 `:1433`、手势 `:1484/:1487`、tap `:1494`、pan `:1500`、hook `:1271`、日志 `:1321`）都包在 `#if BH_ENABLE_DUMP_BALL` 里。关宏 = 全仓无取证球路径。
- **外观**：40pt 圆（主球 56pt），红色 `rgba(0.86,0.15,0.15,0.92)` + 白边 2pt，下方「取证」小标签（9pt bold，半透明黑底圆角 4）。
- **初始位置**：默认右下角 `(W-72, H-74)`。主球默认 `(W-38, 0.42H+28)`。**间距 ≥ 96pt**：竖屏 440×956 时两球水平差 34、垂直差 (956-74) - (0.42*956+28) ≈ 882 - 429 = 453 → 直线距离 ≈ 454pt ≥ 96 ✅（代码算的，真机未验）。
- **交互**：单击 `dumpBallTapped:`（`:1494`）→ 立即 `dumpViewHierarchy`；拖动 `dumpBallPan:`（`:1500`）拖完记位置；`requireGestureRecognizerToFail` 让 pan 优先。**不开面板、不进球阵、不触发 watchdog**。
- **位置 key**：`BHDumpBallCenterX` / `BHDumpBallCenterY`（`HTTPUserDefaults`，与主球 `BHBallCenterX/Y` 完全分开）。
- **dump 文件名**：复用 `viewDumpPath`（`:1524`），`BHViewDump-yyyyMMdd-HHmmss.txt`，与主球原三击格式一致。
- **主球三击取证已拿掉**：见 §1.6。
- **真机未验**：1 秒内出 dump、连点 3 次 3 份不重名、位置互不干扰、面板里无红球、开关全关仍可 dump。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| 禁 performBatchUpdates | 0 处（未改）|
| height/cell/willDisplay/size/number 里调 `cellForRowAtIndexPath:` | 0 处（三文件 grep 分别是 1/3/0，全是 selector 名/注释/日志串，不是调用）|
| 给不存在方法补实现 | 无新增（soulmate getter 先探后钩，absent 就记「不做」）|
| 重入守卫成对 | 新增 5 个（r12CallDisplay/r12CallShow/r14×3）全部 `@finally`（`:557` `:569`、`BHRev14Soulmate.m:40/:54/:68`）|
| **两个方法不许共用同一 replacement / flag** | ✅ 本轮核心修法（§1.4）|
| 禁照抄 F 轴 | (a) 状态层与新 replacement 全是自写；`BHRev14Soulmate.m` 头注释写明只取行为目标 |
| 行号 grep 实测 + 禁「区」 | ✅ 见 §5 行号复核 |
| 禁猜类名 | 第三处心形**未编类名**（待 dump）；SceneMatching 类名来自 REV11/REV13 dump 实测 |
| 禁藏所有 BDPagView | 仍是位置 + super 链 |
| 禁在身份确认前扩大隐藏范围 | 身边只加 `BDNearbySceneMatchingTableViewCell`（dump L1565 实测存在的类），未加其他 |
| 禁动 072/面板结构 | 只动响应延迟 + 防抖 + 删仲裁 + 取证球；分类球/功能球阵/动效/watchdog 未动 |
| 禁碰 LiveContainer | 未碰 |
| 同一方法只装一套钩子 | soulmate getter 先探后钩；(b) 与 (a) 方法不重叠 |
| BHStoreOrig 不覆盖 + NULL 不占槽 | ✅ |
| 新 key 先 `#define` | 本轮无新 key |
| 开关关调 orig | M-4 两个、soulmate 三个、M-2（REV13 已修）|
| 干净检出可编 + 二进制一致 | ✅ 17:52–17:53 编译，17:56 推送，同一份文件 |
| 入口日志 | 每个新 replacement 首行都有 |
| `074R13` 清零 | 全仓 0 处 ✅ |
| reloadData 只一处 | `BHRemoveDelegatePatch.m:735` ✅ |
| 不许写「一次性」失实 | 口径是「每 section 每次数据加载一次」，与实现一致 |
| 不许谎报已删 | 三击仲裁/取证：ivar、初始化、分支、日志全 grep 为 0（注释里提一次是说明删了什么，不是残留代码）|
| 日志 key 与门控 key 同源 | `BHRemoveSweep.m:48` 与 `:63` 都是 `BHKeyNoChatHeart` ✅ |
| 面板延迟不凭猜改 | 毫秒时间戳已就位（5 处），改前基线 2–3 秒来自 REV13 真机实测 |

---

## §4 验收对照（真机项全部未测，逐条标）

| 项 | 状态 |
|---|---|
| 4.0 启动不崩 + `reentrancy blocked M-4` 归零 | **未测**；代码侧已拆 |
| 4.1 身边页：168 不出现、首行完整、dump y=0 | **未测**；代码侧已改高度恒算 + contentOffset 修正 + 先量后写 |
| 4.2 爱心首帧无粉色 + 名称旁心形 | **未测**；(a) 已装，第三处待 dump |
| 4.3 开关关恢复（爱心/横幅/通话/我的VIP/我的服务） | **未测** |
| 4.4 面板 ≤0.5s 不闪关 + 12 球 | **未测** |
| 4.5 我的页 cell 从 dump 消失 | **未测**；断桥已改 |
| 4.6 干净检出可编 + 源码/二进制一致 | ✅ **已验** |
| 4.7 行号全部 grep 实测 | ✅ **已验** |
| 4.8 聊天列表 110pt | **未测** |
| 4.9 回归 | **未测** |
| 4.10 取证球 | **未测** |

---

## §5 行号复核（全部本轮 `grep -n` 实测，提交 `d27c83a`）

| 位置 | 行号 | 复核方式 |
|---|---|---|
| `BHOverlay.m` tag | :13 | `grep -n 'kBHBuildTag = '` |
| `BHOverlay.m` 取证球宏 | :15 | `grep -n 'BH_ENABLE_DUMP_BALL'` |
| `BHOverlay.m` 取证球 ivar | :1197 | 同上 |
| `BHOverlay.m` 取证球创建 hook | :1271-1272 | 同上 |
| `BHOverlay.m` 取证球实现 | :1429-1516 | 同上 |
| `BHOverlay.m` `viewDumpPath` | :1524 | `grep -n '(NSString \*)viewDumpPath'` |
| `BHOverlay.m` 防抖 | :1614-1622 | `grep -n 'open: debounced'` |
| `BHOverlay.m` `openPanel` | :1814 | `grep -n '(void)openPanel'` |
| `BHOverlay.m` present begin | :1819-1820 | `grep -n 'present: begin'` |
| `BHOverlay.m` present ok | :1875 | `grep -n 'present: ok'` |
| `BHOverlay.m` close | :1980 | `grep -n 'closed: ok t='` |
| `BHRemoveSweep.m` 爱门控 | :48 | `grep -n 'BHKeyNoChatHeart'` |
| `BHRemoveSweep.m` 爱日志 | :63 | 同上 |
| `BHRemoveSweep.m` PAG 资源名 | :86（定义）、:26（声明） | `grep -n 'R12PagResourceName'` |
| `BHRemoveSweep.m` header 收敛 | :114 | `grep -n 'BHSweepFixNearbyHeader(UIView'` |
| `BHRemoveSweep.m` 高度求和 | :131-153 | `sed -n` 实测 |
| `BHRemoveSweep.m` nested.frame | :156 | `grep -n 'CGRect nf = nested.frame'` |
| `BHRemoveSweep.m` contentOffset | :190-201 | `grep -n 'nearby contentOffset'` |
| `BHRemoveSweep.m` header fixed 日志 | :203 | `grep -n 'nearby header fixed'` |
| `BHRemoveSweep.m` nested offsets | :207 | `grep -n 'nearby nested offsets'` |
| `BHRemoveSweep.m` `BHSweepGatingKey` | :250 | `grep -n 'static NSString \*BHSweepGatingKey'` |
| `BHRemoveSweep.m` SceneMatching 目标 | :236 | `grep -n 'BDNearbySceneMatchingTableViewCell'` |
| `BHRemoveSweep.m` inspectSubtree 分 key | :344-358 | `grep -n 'gkey = BHSweepGatingKey'` |
| `BHRemoveSweep.m` walk 分 key | :462-476 | 同上 |
| `BHRemoveSweep.m` soulmate install 调用 | :322 | `grep -n 'BHR14InstallSoulmateGetters()'` |
| `BHRemoveSweep.m` probe route | :414/:435 | `grep -n 'BHSweepRouteProbes'` |
| `BHRemoveSweep.m` 旧注释改写 | :487-490 | `grep -n '每 2 秒重试'` → 0 处 |
| `BHRemoveSweep.m` 探头 | :564（M2）、:626（VC）、:652（All） | `grep -n 'static void BHProbe'` |
| `BHRemoveSweep.m` P-J 旧行删除 | :692-693 | `grep -n 'REV14 §1.9'` |
| `BHRemoveSweep.m` pj[] / pk[] | :699 / :722 | `grep -n 'pj\[\] =\|pk\[\] ='` |
| `BHRemoveSweep.m` BHProbeAdsModel | :602 | `grep -n 'void BHProbeAdsModel'` |
| `BHRemoveDelegatePatch.m` BHStoreOrig | :61 | `grep -n 'static BOOL BHStoreOrig'` |
| BHStoreOrig 调用点（**5 处**）| :231 / :245 / :424 / :614 / :631 | `grep -n 'BHStoreOrig('` |
| M-4 Display replacement | :548（guard :547、finally :557） | `grep -n 'r12_shouldDisplayCallModule'` |
| M-4 Show replacement | :560（guard :559、finally :569） | `grep -n 'r12_shouldShowCallModule'` |
| M-4 安装 | :653 / :654 | `grep -n 'p_shouldDisplayCallModule\", (IMP)'` |
| `gR12ReloadedSections` | :680 | `grep -n 'gR12ReloadedSections = nil'` |
| `BHR12CallerTag` | :708 | `grep -n 'BHR12CallerTag'` |
| `gR12ScheduleOneShotReload` | :722（skipped :727、caller :731、log :734、reloadData :735、重置 :751） | `grep -n 'gR12Schedule'` |
| `r12_numberOfItems` 调度点 | :766 | `grep -n 'gR12ScheduleOneShotReload(cv, section, cls)'` |
| `BHRev14Soulmate.m` 原 IMP 槽 | :22 / :23 / :24 | `grep -n 'gR14Orig'` |
| `BHRev14Soulmate.m` 三个 getter | :27 / :42 / :56 | `grep -n 'static id BHR14_soulmate'` |
| `BHRev14Soulmate.m` 探测 | :62 | `grep -n 'BHR14ProbeSoulmateState'` |
| `BHRev14Soulmate.m` 安装 | :88 | `grep -n 'BHR14InstallSoulmateGetters'` |
| `Makefile` 加文件 | :20 | `grep -n 'BHRev14Soulmate'` |

计数口径：`replacement` 个数 = r12_ 11 个（REV13 同）+ r14_ 3 个 = **14 个**（`grep -c '^static .* r12_[a-zA-Z]*('` = 12 含 `r12_layoutSubviews`/`r12_numberOfItems` 等，逐项数：classVip、instVip、updateVipCardHidden、updateVipCard、layoutSubviews、shouldDisplayCallModule、shouldShowCallModule（新）、showNsnofyView、sessionCallLiveHeaderIfNeeded、numberOfItems、cellForItem、sizeForItem = **12 个 r12_**）。
`pj[]` **11 项**、`pk[]` **10 项**。

---

## §6 未闭合项

1. **真机测试本轮没做**：没拿 REV13 的真机日志/dump（本轮任务书给了分析报告，但设备侧文件不在手边）。§4 真机项一律未测。
2. **第三处心形（名称旁）**：需聊天列表 + 聊天窗口 dump；未定 (a)/(b)，不编类名。
3. **我的页 dump 已够**，REV14 修完补新 dump（验证 cell 已消失）。
4. **身边页 dump 已够**，REV14 修完补新 dump（验证 y=0、三卡片行已除、首行不裁剪）。
5. **同城活动 / 同城动态**：仍无 dump，类名未知，未编。
6. **SuperCall**：`BDSuperCallBannerView4` 全程未出现，未验证。
7. **第三处 PAG 资源名**：已加 ivar 兜底，真机再看。
8. **estimatedHeight**：未补。
9. **3 个空 plain cell**：未归零。
10. **M-007/M-008 落地**：P-K 采样 0 条，未落地。
11. **M-1 过滤器**：谓词未证实，未写（本轮取样也没做）。
12. **gridDataSources**：未用。
13. **REV12/REV10/REV9 禁装**；设备从 REV13 升级装 REV14；REV14 若闪退回滚 **REV13**（不回滚 072）。
14. **爱心 (a) 状态层**：已升 P0 并实现，见 §1.7。
15. **取证悬浮球**：已加，成品时移除或并入功能**由 Arue 定**（宏 `BH_ENABLE_DUMP_BALL` 一处关闭）。

---

## §6 安装指引（给 Arue 的大白话）

1. 设备现在是 REV13 → **直接装 REV14**（不要先回滚）。REV12 / REV10 / REV9 一个都别装。REV14 若闪退，回滚 **REV13**（不是 072）。
2. 装完打开 Blued，先只点一下**黄色主球**、等 3 秒：面板应该 0.5 秒内就开，不再等 1.85 秒、不闪关；再点「去广」分类，数一数——功能球应该是 **12 个**（开屏/身边/横幅/轮播/列表/访客/底栏/我的VIP/我的服务/通话/会话卡/爱心）；看一眼「我的服务」「我的VIP」标签挤不挤。
3. 右下角现在多了一颗**红色「取证」球**（40pt，白色小标签「取证」）：**单击就出 dump 文件**，不用再点三下黄球。
   - 优先用它导：**聊天列表一份** + **进「奔波尔灞_」窗口一份**（定位名字旁那颗粉色小爱心到底是个独立视图还是昵称文字里自带的字符）；
   - 我的页与身边页 dump 上轮已够，REV14 修完后各补一份新的就行（验证服务 cell 已从层级里消失、嵌套表 y=0、三卡片行已除）。
4. 看日志找这些行（`Documents/BHOverlay.log`）：
   - `build=074R14-20261208`（版本）
   - `reentrancy blocked M-4` 应该 **0 行**（以前是 132 行）
   - `M-4 entry: -p_shouldDisplayCallModule …` 与 `M-4 entry: -p_shouldShowCallModule …` 两行应**分开出现**（以前 1:1 交替）
   - `ball tap t=` / `present: ok … (begin->ok 0.xxx s)`（点球延迟）
   - `nearby header fixed … nested.y=109.0->0.0`（真心话：这里 `->` 前面是真的读到多少）
   - `nearby contentOffset: before=… after=…`（首行裁剪的修正）
   - `M-3 reloadData (once per section, sec=… caller=layout|probe)`（我的页重排终于触发）
   - `§1.7a install UserBasic -soulmate_enable`（爱心状态层装上）
   - `dumpball: tapped -> dump`（取证球）
5. 开关恢复实测（全开测完再做）：关「爱心」重进聊天窗口 → 两处心形 + 名字旁那颗回不回来；关「横幅」→ 爱心该不受影响；关「通话」→ M-4 还拦不拦、orig 返真值；关「我的VIP」→ 蓝卡回不回来；关「身边」→ 三卡片回不回来。
6. 进聊天窗口首帧有没有粉色，**以你眼睛为准**（录屏灰屏看不见）。
7. 主球连点 3 次应该**只开/关面板、不出 dump**（出了就是三击没删干净，告诉我）。