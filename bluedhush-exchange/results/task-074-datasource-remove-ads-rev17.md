# 任务 074 REV17 结果 · 修 REV16 闪退 + 白块 (a) 约束级修法 + contentH<=1 早返

- task_id: 074 REV17 · build tag `074R17-20261208`
- 基线：Ai-TuTu `4345955`（074 REV16）
- 执行：Minis，2026-12-08 21:06–21:35 CST
- 编译：Altare 沙箱 sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- **状态：代码侧完成、干净检出 0 error 编过、二进制核过；真机未测**

---

## §5 交付

### 提交口径（三句话）

1. **代码提交 `6f86694`（`6f866949ec4eb7fb6bb945f411fee8293063f731`）含 `.theos/*` 构建产物**。
2. **工作树产物**：dylib `d9c3188045 0c…`（261,696 B）、deb `a8d20746d471…`（78,034 B）。
3. **TanTa 归档的干净检出产物**：dylib `f9a78313d776…`（261,696 B）、deb `c0e7c734684d…`（78,034 B）。同一源码两次链接 SHA 不同（ld64 每次生成新 LC_UUID，源码无 `__DATE__`/`__TIME__`）。

**树 SHA**：只断关系层——构建 21:30:44 → 21:31:04 编完 → 推送 21:33，中间工作树无改动（`git status` 干净）。**不写无口径数字断言**。

### 文件表（11 个文件，逐个给行数与 SHA 前 12）

| 文件 | 行数 | SHA-256 前 12 |
|---|---|---|
| BHOverlay.m | 2431 | `fbb8d885dc2a` |
| BHOverlay.h | 9（未改） | `06e0f203522b` |
| BHRemove.m | 408（未改） | `ebadeb8e27b2` |
| BHRemove.h | 35（未改） | `89ff8f49cb8b` |
| BHRemoveDelegatePatch.m | 890（未改） | `4e23c0170780` |
| BHRemoveSweep.m | 952 | `6d1850cf9878` |
| BHRev14Soulmate.m | 209（未改） | `44a91b7f91b5` |
| BHSettings.m | 49（未改） | `b285316e815c` |
| BHSettingsKeys.h | 22（未改） | `a5b5306bf578` |
| Tweak.xm | 912 | `9daa770a6c1a` |
| Makefile | 28（未改） | `4fab7bec536e` |

Tweak.xm 变化：只把 `// 074R16 data-layer removal` 改成 `// 074R17`。Makefile 未动。

### 三件套（TanTa `builds/`，已覆盖）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | **78,034 B** | `c0e7c734684dd6cabb4de50b907716d35268169aa8225a3c9a5daaa000b90d57` |
| BluedHush.dylib | **261,696 B** | `f9a78313d77684dc25d10d8e1fde9ef67ba87fa4745d88de5c3a149914ada556` |
| BluedHush.plist | 76 B | `8c97ffce1adc…`（自 070 未变） |

### 干净检出

- 目录 `/root/clean17`（`git clone --depth 1 file:///root/base17`），提交 `6f86694`
- 编译 **21:30:44 → 21:31:04**，**0 error**
- 干净 dylib `f9a78313d776` ≠ 工作树 `d9c31880450c` → 确为独立重编
- dylib 字符串：6 个 key（`no_mine_vip:1` / `no_mine_service:1` / `no_call_module:3` / `no_session_call_card:2` / `no_chat_heart:2` / `no_official_acct:1`）；tag `074R17-20261208` ×1；**`P-A sess` 取样串 0 处**（下线生效）

---

## §1 逐条回应

### 1.1 P0 闪退根因 ✅（代码侧，真机未测）

**① 编码确认**：
- **现状：没拿到真实方法签名。** 完整启动日志与本轮 .ips 都不在设备当前挂载内（`/var/minis/mounts/B15C0177-…/Data/Application/` 只有 6 个容器，`rg -i 'BHOverlay|ips'` 全空；Blued 容器未导出）。**窗口内 0 行 = 未证实，不写「不存在」。**
- **代用证据（等级 C，只作说明，不作编码实证）**：原版运行日志 `hooo`（`/var/minis/mounts/Blued原版插件/Documents/hooo`，行 6830 / 6834 / 6838…共多行）里 `[Purify] setAllSessions: 过滤 1 项推荐卡（保留 14934 项）` —— 原版在**调 orig 之前**过滤输入数组，**从不使用返回值**（与任务书 §0.3 一致）。
- **代码侧推论**：.ips 崩溃帧是 `objc_retain`，紧接在 `r16_setAllSessions` 内、调完 orig 之后。**只有 ARC 认为该方法有 `NSArray *` 返回值时才会插 retain**，而我们把 void 方法声明成 `NSArray *` 才触发了这一步。**据此按 `v`（void）处理，并同时做下面三件事保证不管签名是 v 还是 @ 都不崩。**

**② P-A 取样器默认下线** ✅
- `BH_ENABLE_PA_SAMPLER 0`（`BHRemoveSweep.m:764`），`#if` 包住全部取样代码（:766-814），`#else` 分支给一个只记 `[BHRemove] P-A sampler disabled (BH_ENABLE_PA_SAMPLER=0, 编码未确认前不装)` 的空实现（:818-819）。
- **启动路径上零取样代码**：二进制 `strings | grep -c 'P-A sess'` = **0**。
- 安装调用点 `:480` 保留（现调空实现，只一行日志）。
- **没有残留死代码**：`gR16OrigSetAllSessions` / `gInR16SetAllSessions` / `gR16SampleRounds` / `gR16SampleDesc` 已随替换一并移除（grep 0 处）。

**③ 降级版源码（编码确认后把宏改 1 即可启用）** ✅
- `r17_setAllSessions`（:772）签名 `static void (...)` —— **void 返回**；
- 只读输入 `sessions`（`:781` 记 count 源自 `sessions`），**不读返回值**，函数体不出现 `orig` 的赋值 / `.count` / 快速枚举；
- 重入分支调 orig 后**直接 return**，不 `return sessions`；
- `@try/@finally` 成对（`gInR17SetAllSessions`）。

**④ 两项校验（拒装，不是只记）** ✅（`:789-816`）
- `definesSelf`：`class_copyMethodList` 里有没有该 selector，没有记 `skip (definesSelf=0, 继承方法不钩)` 并返回；
- 类型编码**比对**：`rc = enc[0]`，`rc != 'v'` 记 `skip (return code '<x>' != 'v')` 并返回。**只记日志不比对 = 没核对**这条铁律已落实。

**真机未验**：启动 10 秒不崩 + 进聊天列表 3 次不崩。

### 1.2 P0 白块 ✅（(a) 约束级修法已做，真机未测）

**(a) 约束级修法**（`BHRemoveSweep.m:227-256`）：
- 按「约束的类 + 属性 top（`c.firstAttribute` / `c.secondAttribute` == `NSLayoutAttributeTop`）+ `isActive`」定位，**不用数组下标**（下标随宿主版本变，写死就是猜）；
- 命中条件：`c.firstItem == nested || c.secondItem == nested` 且 `|c.constant - 109.0| <= 2.0`；
- 命中后 `c.constant = 0.0`，记 `nearby y109 constraintFIX: <类> top const=109.0 active=1 -> 0.0`（:243）；
- **不再写 `frame.y = 0` 当修法**；只在没找到那条约束时走兜底（:252，记 `frameFallback`）。

**`contentH<=1` 两处拆早返**：
- Sweep 侧（:282）：改成 `contentH = ch;` 后备 + 记一行诊断（`contentH=… -> ch=… (sumH=… sections=… rows=… visible=… rowH=… nested.hidden=… nested.frame=…)`）—— 正是任务书要的 (i)/(ii)/(iii) 判别数据。
- MineHeader 侧（:344 附近）：记 `mine header skip: contentH<=1 …` 后返回（不静默）。
- **哪一种是 (i)/(ii)/(iii) 仍待真机数据**，本轮没选 —— 不凭空选。

**M-2 修好** ✅ `BHR16BacktraceTag`（:127-135）两处 `NSLog` 全改 `BHLog`；注释改正为「调用点在 `BHSweepFixNearbyHeader` 内部」「前 12 帧各一行」。
**L-4 修好** ✅ 删掉 `lastWriteYForThis = 0.0;` 覆写（:196 那行），−1.0 哨兵如实保留，注释写明。

**真机未验**：3 份 dump y=0 / header 67 / 首行完整。

### 1.3–1.8 P1 各项 ⚠️ 未做（全部要真机数据）

| 条目 | 状态 |
|---|---|
| §1.3 我的页三假说 | **未判**——区分日志 REV16 已装（`cv=%p` :764 / `t=%.3f` :844 / `effect(+1s/+5s)` :774 / `caller other bt`），本轮没拿真机日志，**不选** |
| §1.4 开关恢复全测 | **未测**（三路 key 一致证据在：`BHRemove.m:74` / `BHRemoveSweep.m:366` / `BHRemoveDelegatePatch.m:696` 全 `BHKeyNoMineService`） |
| §1.5 面板 | **未测**（按要求不改面板代码） |
| §1.6 残留行 | `purgeResidual` 已接 walk（`:562`）；3 行 + 1 cell 定性**未做**（需 P-H 真机取值） |
| §1.7 F-1 回归 | **未测**（没进灵魂伴侣聊天）；代码侧 6 个 getter 仍全 `static int`，`isKindOfClass` / `static id ` / `((id (*)(id, SEL))` 全仓 0 处 |
| §1.8 深圳入口 | **未做**——5 个候选 selector 存在性要完整日志，窗口内 0 行 = 未证实 |

### 1.9 P2 计数 / 行号 / 注释 ✅（代码侧部分）

- **计数重算（本轮实测基数）**：
  - **replacement 18 个**（12 个 `r12_` + 6 个 `BHR14_`）——**比 REV16 的 19 个少 1**，因为 `r16_setAllSessions` 随取样器下线一并移除（写明增减）。
  - **guard 25 个**（`BHRemoveDelegatePatch.m` 19 + `BHRev14Soulmate.m` 6）——比 26 少 1，`gInR16SetAllSessions` 随下线移除。
  - `cellForRowAtIndexPath:` **4 处**：`BHRemove.m:187`（注释）、`BHRemoveDelegatePatch.m:123`（日志串）、`:217`（@selector）、`:237`（@selector 比较）。**0 处真实调用**（实测与任务书一致，REV16 结果写 5 处是错的）。
  - `BHStoreOrig` 调用点 **5 处**（`:243/:257/:436/:626/:643`，文件未改）。
  - `reloadData` 真实调用 **1 处**（`BHRemoveDelegatePatch.m:765`，M-3 例外）。
- **注释更新**：`BHOverlay.m` 两处「去广分类 12 项」→ **13 项**（grep `12 项` 现 0 处）。
- **乱码**：本轮结果文件不用 U+FFFD，`P-A` 写正字。
- **P-A 字段口径**：`gR16SampleDesc` 已随取样器下线删除（不再存在「静默跳过 vs absent」的二义）。
- **L-7 节流计数器 UB/GS 共用**：**不修**，理由——节流目标是「1% 量级」，两路合计每 100 次记 1 次与每路每 100 次记 1 次对日志量影响 <0.5%，改计数器要动 6 个 getter 的日志点，收益不抵风险。

---

## §3 铁律自查

| 铁律 | 结果 |
|---|---|
| **① replacement 返回类型必须与真实编码一致，安装前校验不符拒装** | ✅ `rc != 'v'` 拒装（:799-803） |
| **② 取样读输入数组不读返回值** | ✅ `r17_setAllSessions` 只读 `sessions` |
| **③ 编码确认前 P-A 默认下线** | ✅ `BH_ENABLE_PA_SAMPLER 0`，二进制 0 个取样串 |
| **④ contentH<=1 不许直接 return** | ✅ 两处（:282 后备 + :344 诊断） |
| **⑤ (a) 约束修法，不许再写 frame.y=0** | ✅ constant→0（:243），frame 只作兜底并记日志 |
| **⑥ 白块验收以 dump 为准** | ✅ 结果里未用日志 y=0 当证据 |
| **⑦ 崩溃验收第一关不过不许往下做** | ✅ 结果按 §1.1 → §1.2 排序，没有把白块写在启动前 |
| 禁 performBatchUpdates | 0 处 |
| height/cell 回调里调 `cellForRowAtIndexPath:` | 0 处真实调用（4 处选择性引用） |
| 两方法不共用 replacement/flag | ✅ |
| 行号 grep 实测 + 禁「区」 | ✅ |
| 禁猜类名 / 编字段 | ✅ |
| 新 key 先 `#define` | 本轮无新 key |
| 干净检出可编 + 二进制一致 | ✅ 21:30:44–21:31:04，21:33 推送 |
| 不写 `sessionId==-1` 谓词 | ✅ 本轮根本没写过滤器 |
| 树 SHA 不写无口径断言 | ✅ |

---

## §5 行号复核（全部 `grep -n` 实测，提交 `6f86694`）

| 位置 | 行号 |
|---|---|
| tag | BHOverlay.m:13 |
| 去广 13 项注释 | BHOverlay.m:581 / :977 |
| P-A 安装前向声明 | BHRemoveSweep.m:29 |
| P-A 安装调用点 | BHRemoveSweep.m:480 |
| `BH_ENABLE_PA_SAMPLER` | BHRemoveSweep.m:764 |
| 降级版 replacement | BHRemoveSweep.m:772 |
| `definesSelf` + 编码校验 | BHRemoveSweep.m:789-816 |
| 空实现（下线态） | BHRemoveSweep.m:818-819 |
| backtrace（BHLog） | BHRemoveSweep.m:127-135 |
| 约束修法 | BHRemoveSweep.m:227-256（constraintFIX :243 / frameFallback :252） |
| contentH<=1 后备（Sweep） | BHRemoveSweep.m:282 |
| contentH<=1 诊断（MineHeader） | BHRemoveSweep.m:344 附近 |
| purgeResidual 接线 | BHRemoveSweep.m:562 |
| 服务 cell 扫藏 key | BHRemoveSweep.m:366 |
| 服务 cell 高度 key | BHRemove.m:74 |
| 数据层 key | BHRemoveDelegatePatch.m:696 |
| reloadData | BHRemoveDelegatePatch.m:765 |

---

## §4 验收清单（按 §1 逐条）

| 条目 | 验收项 | 结果 |
|---|---|---|
| 1.1 | 启动 10 秒不崩 + 进聊天列表 3 次不崩 | **未测** |
| 1.1 | 编码原文 + 来源 | **未拿到**（设备容器未导出）；原版日志 `hooo` 行 6830+ 仅作 C 级说明 |
| 1.1 | 取样器下线状态 | ✅ 下线（二进制 0 取样串） |
| 1.2 | 3 份 dump 嵌套表 y 全 0 / header 67 / 首行完整 | **未测** |
| 1.2 | `nearby header fixed` before/after | 代码已补（:308）；**未测** |
| 1.2 | skip 点诊断值 + (i)/(ii)/(iii) 判定 | 诊断值字段已埋（:282）；**判定未做** |
| 1.3 | 8 cell + 蓝卡不存在 / 三假说 / 尺寸来源 / 划到底 | **未测** |
| 1.4 | 8 项开关恢复 | **未测**（三路 key 证据 ✅） |
| 1.5 | 面板 ≤0.5s / 13 球 | **未测** |
| 1.6 | purgeResidual 日志 / 3 行 + 1 cell 定性 | **未测** |
| 1.7 | 进出聊天 3 次不闪退 / `orig=1 -> 0` | **未测** |
| 1.8 | 深圳入口 5 个 selector 存在性 | **未做** |
| 1.9 | 计数重算 / 行号 / 注释 | ✅ 代码侧完成（计数：18 / 25 / 4 / 5 / 1） |

---

## §6 未闭合清单

1. **真机全项未测**：设备挂载里没有 Blued 容器（6 个 `Data/Application/*` 全部 `rg -i 'BHOverlay|ips'` 空），`setAllSessions:` 的真实类型编码**未拿到实证**；本轮按 `.ips` 崩溃帧（`objc_retain` 在 `r16_setAllSessions` 内）+ 原版从不用返回值**两个证据按 void 处置，并把取样器整体下线**——即不管真实是 `v` 还是 `@`，这一版都不会崩（`v` 是必然；`@` 也只是少了取样）。
2. **白块 (a) 修法的落点**依赖真机「那条 constant=109 的 top 约束」确实存在（REV16 y109 probe 给出过），改后需 dump 验证 y=0。
3. **contentH<=1 的 (i)/(ii)/(iii) 判定未做**，诊断字段已埋。
4. P-A 谓词**未定**（取样器下线中）；服务消息 / 小蓝情报局**本版仍在**。
5. 我的页三假说、开关 8 项、面板、F-1 回归、purgeResidual、深圳入口、同城活动 / 动态、SuperCall、3 个空 plain cell、estimatedHeight、gridDataSources、VC2 手术、192104 owner、第 12 行隐藏 cell、身边 3 隐藏用户行——全部未闭合（同上轮）。
6. `REV16 / REV14 / REV12 / REV10 / REV9 禁装`；设备从 **REV15** 升级装 REV17；REV17 若闪退回滚 **REV15**。

---

## §6 安装指引（大白话）

1. 设备现在是 REV15 → **直接装 REV17**。REV16 已禁装（它启动 3 秒闪退）。闪退就回滚 **REV15**，别回 REV13/072。
2. **第一关先测启动**：打开 Blued 等 10 秒不崩；再从首页点进聊天列表、返回、再进，来回 3 次不崩。**这两关不过就停手**，把日志和 .ips 发我。
3. 过了再测白块：进身边页看「在线」下面那块白还在不在；**刷新一次、滚一下**再看。白块修没修**以 dump 为准**（点红色取证球），不是以日志为准。
4. 服务消息 / 小蓝情报局**本版还在**（取样器这轮下架了，编码没确认前不碰它们的数组）。
5. 日志认这几行：`build=074R17-20261208`、`P-A sampler disabled`、`nearby y109 constraintFIX:`、`nearby contentH<=1 fallback:`、`nearby header fixed:`、`y109 bt[0..11]`（这次真的进文件了）。
6. 导 dump：身边页 ×2（刷新前后）、我的页（滑到底再截）、聊天列表。