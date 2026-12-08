# 任务 074 REV18 结果 · 目标值 1.0→67 + header 粘住 + 蓝卡复测 + M-1 参数形状

- task_id: 074 REV18 · build tag `074R18-20261208`
- 基线：Ai-TuTu `6f86694`（074 REV17）
- 执行：Minis，2026-12-08 22:33–22:50 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制核过；真机未测**

---

## §5 交付

### 提交口径（三句话）

1. **代码提交 `3c3c73d`（`3c3c73dde75541f570debd25b7839a9a4fd26de5`）含 `.theos/*` 构建产物**。
2. **工作树产物**：dylib `86c380ba90e5…`（278,152 B）、deb `8c9f8807666b…`（79,742 B）。
3. **TanTa 归档的干净检出产物**：dylib `b45172b17dc5…`（278,152 B）、deb `1cfca44a7fc9…`（79,742 B）。同一源码两次链接 SHA 不同（ld64 每次新 LC_UUID，源码无 `__DATE__`/`__TIME__`）。

**树 SHA**：只断关系层——构建 22:40:07 → 22:40:29 编完 → 推送 22:43，中间工作树无改动。**不写无口径数字断言**。
**推送方式**：`git push` **非 force**（`6f86694..3c3c73d` 快进），不是强推。

### 文件表（11 个文件，逐个给行数与 SHA 前 12）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | 2430 | `d5bcbb7de444` |
| BHOverlay.h | 9（未改） | `06e0f203522b` |
| BHRemove.m | 408（未改） | `ebadeb8e27b2` |
| BHRemove.h | 35（未改） | `89ff8f49cb8b` |
| BHRemoveDelegatePatch.m | 890（未改） | `4e23c0170780` |
| BHRemoveSweep.m | **1143** | `6936ec977a79` |
| BHRev14Soulmate.m | 209（未改） | `44a91b7f91b5` |
| BHSettings.m | 49（未改） | `b285316e815c` |
| BHSettingsKeys.h | 22（未改） | `a5b5306bf578` |
| Tweak.xm | 912 | `e657e9cf0e23` |
| Makefile | 28（未改） | `4fab7bec536e` |

### 三件套（TanTa `builds/`，已覆盖 REV17）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **79,742 B** | `1cfca44a7fc9e9fffaf70aad5623a635d44b473cea88d2dbba8154996dca0643` |
| BluedHush.dylib | **278,152 B** | `b45172b17dc51b51a5515c4210b7a0134985cbe2ffdb2633d90d8c120496fbdb` |
| BluedHush.plist | 76 B | `8c97ffce1adc…`（自 070 未变） |

### 干净检出

- 目录 `/root/clean18`（`git clone --depth 1 file:///root/base18`），提交 `3c3c73d`
- 编译 **22:40:07 → 22:40:29**，**0 error**
- 干净 dylib `b45172b17dc5` ≠ 工作树 `86c380ba90e5` → 确为独立重编
- dylib 字符串：6 个 key（1/1/3/2/2/1）；tag `074R18-20261208` ×1（R10–R17 全 0）；**`P-A sess` 取样串 0 处**（宏仍 0）

---

## §1 逐条回应

### 1.1 P0-1 目标值：ch 算坏时用 contentSize 兜底 ✅（代码侧）

**① 守卫写反修正**（`BHRemoveSweep.m:194-200`）：
```objc
CGFloat ch = sumH;
if (ch < 1.0 && beforeCS.height > 1.0) { BHLog(... ch fallback ...); ch = beforeCS.height; }
if (ch < 1.0) ch = 1.0;
```
原 `beforeCS.height < ch` 方向错（REV17 真机 ch=−4.0、contentSize=67 因「67 < −4 为假」被漏掉），现改成**ch 算坏才信 contentSize**，contentSize 也坏才 floor。

**② sumH 求和修法：选 (b)**（`BHRemoveSweep.m:180-190`）：
- 可见未隐藏 cell 只在 **帧高 > 1.0** 时计入；
- 帧高塌了（≤1.0）或未建好的一律**不计**——**不再取 `rowHeight`**（`rowHeight = -1.0` 是 `UITableViewAutomaticDimension` 哨兵，不是高度）；
- 理由：contentSize 在 pills 容器上可信（REV17 实测 `{440, 67}`），而逐行修补在「cell 帧已塌」时不可信（自强化塌陷）。塌陷状态下直接信 contentSize 比逐行修补稳。

**③ 自强化塌陷断掉**（`BHRemoveSweep.m:279-284`）：
```objc
CGFloat frameH = ch;
if (beforeCS.height > 1.0 && frameH < beforeCS.height) frameH = beforeCS.height;
if (fabs(nf.size.height - frameH) >= 1.0) { nf.size.height = frameH; changed = YES; }
```
写回嵌套表 frame 高时若算出的 ch 小于 contentSize，用 contentSize——**不再把 1.0 写进 frame 高**（REV17 诊断 `nested.frame={{0,0},{440,1}}` 就是被上一轮写坏的）。

**真机未验**：期望 fallback 行变成 `contentH=67.0 -> ch=67.0`（±1.0）、`nearby header fixed` target=67.0、`nested.frame` 高回 67 级。

### 1.2 P0-2 header 粘住 ✅（probe 三步全做 + 修法 (3) 已实现，真机待验）

**probe (a) 写回后按 +0.5s/+2s/+5s 观测**（`BHRemoveSweep.m:405-425`）：每次写回后三次采样，记
`nearby header persist(+Ns): headerH=%.1f target=%.1f scrolling=%d`；读数被推回且非滚动时**补写一次**并记
`nearby header rewrite(+Ns): %.1f -> %.1f`。

**probe (b) header 自身是不是 Auto Layout 驱动**（`:334-346`，每实例记一次）：`translatesMask` + `autoresizingMask` + header 自身约束清单（类 / 属性 / first / second / constant / active）。

**probe (c) `p_topHeight` 返回值**（`:349-366`）：**先 `method_getTypeEncoding` 核返回码**，只有 `d`/`f` 才调（`d` 走 double、`f` 走 float），不符记 `skip (return code '<c>' not d/f)` —— 不凭推测写调用签名。
**probe (c) 第二半 `synchronizeTopHeaderWithHeight:`**（`:847-880`）：`definesSelf` + 类型编码（要求 `v@:d` 四字符全对）才装，replacement 是**只记日志的透传钩子**（`nearby syncTopHeader h=%.1f t=%.3f`），**不改行为**。这是定位手段，不是修法。

**修法选择**：本轮实现 **(3) 刷新后重写（持久化重写）**，理由：
- (1) 宿主方法返回目标高 —— **依赖 probe (c) 的结果**，真机没跑，不知道 277 是否来自 `p_topHeight` / `synchronizeTopHeaderWithHeight:`；
- (2) 停用/改高度约束 —— **依赖 probe (b) 的约束清单**，同样要真机；
- (3) 与 (1)(2) 不冲突：即使 277 来自宿主方法，写回+补写也能在刷新结束后把 header 拉回 67；probe (a) 的 +5s 日志会直接告诉我们有没有粘住。

**因此：(1)/(2) 的最终选择留到真机 probe 数据回来后定**（任务书要求「按 probe 结果定」，不凭空选）。(3) 是先落地的可验证修法，**不是**「只写 frame 就声称修好」——它带 +0.5s/+2s/+5s 三行实证日志，且被铁律 ⑩ 的 +5s 验收卡着。

**contentOffset 补偿复核**（`:427-437`）：本轮未改（REV17 真机三次 `before==after` 是 `MAX(-contentInset.top, …)` 钳制挡住）；header 高度修好后是否仍被钳制，需真机 dump + 日志确认。**如实未改，理由：不单独成项，且改错会碰坏首行完整（REV14 §1.5 的教训）**——等 header 高度先粘住再说。

### 1.3 P0-3 蓝卡复测 ⚠️ 未测（需要真机两份 dump）

- 判定规则已按任务书准备好：两次都 `hidden=0` → 退化，查 `updateVipCardHidden:` 在新实例上有没有被 replacement 拦到（M-2 entry `arg=%d -> %d`）、是不是 `definesSelf` 跳过、参数改写是否失效；第二次变 `hidden=1` → 时序，结案不修。
- **本轮没拿到真机 dump，不做定性**（只有一份 dump 就定性是禁令）。

### 1.4 P1 M-1 参数形状比对 ✅

- `BHRemoveSweep.m:948-960`：返回码 `v` 之后继续核三段——`enc[1]=='@'`（self）、`enc[2]==':'`（SEL）、`enc[3]=='@'`（一个对象参数）；全对才继续，不符记
  `P-A install: -setAllSessions: skip (param shape %c%c%c != @:@)` 并返回。
- 日志格式 `P-A install: param shape self=%c sel=%c arg=%c (expect @:@)`。
- **宏仍是 0**（`:905` `#define BH_ENABLE_PA_SAMPLER 0`），二进制取样串 0 处 —— 补校验不等于恢复取样。

### 1.5 P1 编码确认 ⚠️ 未拿到（如实）

- 设备挂载 `/var/minis/mounts/B15C0177-…/Data/Application/` 只有 6 个容器，`rg -i 'BHOverlay|ips'` **全空**——完整日志、P-A 安装行、class-dump 都没有。
- **窗口内 0 行 = 未证实，不写「不存在」**。原版 `hooo` 日志只作 C 级说明（原版过滤输入数组、不用返回值），**不是编码实证**。
- 结论：编码仍未确认；**`BH_ENABLE_PA_SAMPLER` 保持 0**，本轮不恢复取样。
- 需要 Arue 导一份**从启动开始不截断**的完整日志（启动→进聊天列表 3 次→身边页），或 class-dump 输出。

### 1.6–1.11 P1 各项 ⚠️ 未测 / 未做（都要真机）

| 条目 | 状态 |
|---|---|
| §1.6 我的页三假说 | **未判**（区分日志在，缺完整日志） |
| §1.7 开关恢复 8 项 | **未测**（三路 key 证据：`BHRemove.m:74` / `BHRemoveSweep.m` 扫藏 case / `BHRemoveDelegatePatch.m:696` 全 `BHKeyNoMineService`） |
| §1.8 面板 | **未测**（按要求不改代码） |
| §1.9 残留行 | ✅ 补了 `walk purge residual %@ = 0 (缓存为空)` 明文日志（`:702`）；3 行 + 2 cell 定性**未做** |
| §1.10 F-1 回归 | **未测**（没进灵魂伴侣聊天） |
| §1.11 深圳入口 | **未做**（5 个 selector 存在性要完整日志） |

### 1.12 P2 计数 / 行号 / 注释 ✅

**计数（本轮实测）**：
- **replacement：编译态 18 / 源码态 19**（12 个 `r12_` + 6 个 `BHR14_` + 源码态 `r17_setAllSessions` :772，在 `#if BH_ENABLE_PA_SAMPLER` 内）
- **guard：编译态 25 / 源码态 26**（DelegatePatch 19 + Soulmate 6 + 源码态 `gInR17SetAllSessions`）
- `cellForRowAtIndexPath:` **4 处**（`BHRemove.m:187` 注释、`BHRemoveDelegatePatch.m:123` 日志串、`:217` @selector、`:237` @selector 比较），**0 处真实调用**
- `BHStoreOrig` 调用点 5 处；`reloadData` 真实调用 1 处（`BHRemoveDelegatePatch.m:765`）

**注释修正**：
- 调用点注释改成「调的是下线空实现（宏=0，不装取样）」；
- **恢复 `sessionId==-1` 禁令注释**（`:899-905` 上方三行）；
- 约束修法成功时也更新 `gR16LastWriteY`（:246-249）；
- 去广注释 13 项（:580 / :977）；
- tag → `074R18`。

**L-7 节流计数器 UB/GS 共用：不修**，理由同 REV17（1% 量级节流，影响 <0.5%，改计数器要动 6 个 getter 日志点，收益不抵风险）。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| ① 返回类型 + 参数形状必须比对 | ✅ 返回码 `v` + 三段 `@:@` 全比（:948-960） |
| ② 取样读输入不读返回值 | ✅ `r17_setAllSessions` 未改，仍只读 `sessions` |
| ③ 编码确认前取样默认下线 | ✅ 宏 0，二进制取样串 0 |
| ④ contentH<=1 不许直接 return | ✅ 保留 REV17 后备 + 诊断 |
| ⑤ (a) 约束修法，不写 frame.y | ✅ REV17 已改 constant；本轮未回退 |
| ⑥/⑩ 白块以 dump 为准、+5s 仍 67 才算修好 | ✅ 结果未用日志 y=0 当证据；+5s 日志已埋 |
| ⑦ 崩溃第一关不过不许往下做 | ✅ 结果按 §1.1 → §1.2 排序 |
| **⑧ 目标值算坏时用 contentSize 兜底** | ✅ `:194-200` |
| **⑨ header 修法先定位再选** | ✅ probe a/b/c 全做；(1)/(2) 选择留真机数据，(3) 先落地 |
| 禁 performBatchUpdates | 0 处 |
| height/cell 回调里调 `cellForRowAtIndexPath:` | 0 处真实调用 |
| 行号 grep 实测 + 禁「区」 | ✅ |
| 禁猜类名 / 编方法名 | ✅ `p_topHeight` 先核编码才调；`synchronizeTopHeaderWithHeight:` 先核 definesSelf+编码 |
| 干净检出可编 + 二进制一致 | ✅ 22:40:07–22:40:29，22:43 推送 |
| 不写 `sessionId==-1` 谓词 | ✅ 只恢复禁令注释，未写过滤器 |

---

## §5 行号复核（全部 `grep -n` 实测，提交 `3c3c73d`）

| 位置 | 行号 |
|---|---|
| sumH 求和（b 修法） | BHRemoveSweep.m:180-190（计入判据 :187） |
| ch 守卫修正 | :194-200（fallback 日志 :197） |
| 嵌套表 frameH 守卫 | :279-284（日志 :284） |
| 约束修法 + LastWriteY | :240-250 |
| header meta / 约束清单 probe | :334-346 |
| p_topHeight probe | :349-366 |
| header persist/rewrite | :405-425 |
| contentOffset 补偿 | :427-437 |
| purge 0 明文 | :702 |
| `BH_ENABLE_PA_SAMPLER` | :905 |
| 参数形状比对 | :948-960 |
| `r17_setAllSessions` | :772（`#if` 块内） |
| syncTopHeader probe 安装 | :847-880 |
| 去广 13 项注释 | BHOverlay.m:580 / :977 |
| tag | BHOverlay.m:13 |

---

## §4 验收清单（按 §1 逐条）

| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | fallback 变 `contentH=67.0 -> ch=67.0`；target=67.0；pills 可见 | **未测** |
| 1.2 | 3 份 dump y=0/header 67/首行完整；+0.5s/+2s/+5s 三行；+5s 仍 67 | **未测** |
| 1.3 | 蓝卡两份 dump 定性 | **未测** |
| 1.4 | 参数形状比对代码位置 + 三项 | ✅ 代码侧 |
| 1.5 | 编码原文 + 来源 | **未拿到** |
| 1.6–1.11 | 三假说 / 开关 / 面板 / 残留行 / F-1 / 深圳 | **未测**（残留行补了 0 次明文日志） |
| 1.12 | 计数 / 行号 / 注释 | ✅ |

---

## §6 未闭合清单

1. **真机全项未测**（设备容器未导出，日志/dump/ips 都拿不到）。
2. **编码仍未确认**，`BH_ENABLE_PA_SAMPLER` 保持 0——恢复取样需 Arue 导完整日志或 class-dump。
3. **§1.2 的 (1)/(2) 修法未选**：要 probe (c)/(b) 的真机数据才能定；本轮只落地了 (3) 重写方案。
4. **§1.2 contentOffset 补偿未改**（钳制问题，等 header 粘住后一起看）。
5. §1.3 蓝卡定性、§1.6 我的页三假说、§1.7 开关、§1.8 面板、§1.9 定性、§1.10 F-1、§1.11 深圳——全部要真机。
6. 服务消息 / 小蓝情报局：取样器下线中，谓词未定，本版仍在。
7. 同城活动 / SuperCall / 3 个空 plain cell / estimatedHeight / gridDataSources / VC2——沿用前轮未闭合并。
8. `REV16 / REV14 / REV12 / REV10 / REV9 禁装`；设备从 **REV17** 升级装 REV18；闪退回滚 **REV15**。

---

## §6 安装指引（大白话）

1. 设备现在是 REV17 → **直接装 REV18**。闪退就回滚 REV15。
2. **先看白块**：进身边页，「在线」pills 那行下面第一个人上面的白。**刷新一次、滚一下**再看。
   - 这版修了两处：目标高度不再被算成 1.0（改成 67，用宿主自己算的内容高兜底），并且写回后 0.5/2/5 秒各盯一次，被推回就再写一次。
3. 日志认这几行（都在 `Documents/BHOverlay.log`）：
   - `nearby ch fallback: sumH=… -> contentSize 67.0`（说明兜底生效了）
   - `nearby header fixed: headerH=…->… target=67.0`
   - `nearby header persist(+0.5s/+2s/+5s): headerH=… target=67.0` ← **这三行是关键**，+5s 还是 67 才算真粘住
   - `nearby p_topHeight ret=…` / `nearby syncTopHeader h=…` ← 看 277 到底是谁给的
   - `walk purge residual … = 0 (缓存为空)`
4. 导 dump：身边页 ×3（间隔 5 秒、含刷新和滚动）、我的页 ×2（间隔 5 秒，看蓝卡）。
5. 服务消息 / 小蓝情报局本版还在（取样器仍下架）。