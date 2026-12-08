# 任务 075 结果 · objc_meta.txt 抽取（**没找到表**）

- task_id: 075 objc-meta-dump · tag `075DUMP-20261208`
- 执行：Minis，2026-12-08 22:58–23:05 CST
- 性质：只读抽取（**未改任何代码、未编译、未碰 Ai-TuTu、未碰 LiveContainer**）
- **结论一句话：沙箱里没有 `/root/blued/objc_meta.txt`，那个目录 `/root/blued/` 整个都不在；全盘搜过，没有任何 objc_meta 文件。表在本轮没找到，因此没有推送表文件到 TanTa `tables/`（该目录也是空的/不存在）。**

---

## §1.1 表在不在、多大、覆盖多少

### 1）`/root/blued/objc_meta.txt` 存在性

```
$ ls -l /root/blued/objc_meta.txt
ls: cannot access '/root/blued/objc_meta.txt': No such file or directory
$ ls -la /root/blued
ls: cannot access '/root/blued': No such file or directory
```

**上级目录 `/root/blued/` 本身不存在。** 大小 / 行数 / SHA-256 三项**无法给出**（文件不存在，不编造）。

### 2）按 §1.1 第 2 步找过哪几处（逐处结果）

| # | 查找位置 / 方式 | 命令 | 结果 |
|---|---|---|---|
| 1 | Taskbook 指定路径 | `ls -l /root/blued/objc_meta.txt` | **不存在** |
| 2 | 指定目录本身 | `ls -la /root/blued` | **目录不存在** |
| 3 | 该目录下按名找 | `find /root/blued -maxdepth 2 -iname '*objc*'` | 目录不存在，0 命中 |
| 4 | 全盘按名找（深度 4） | `find / -maxdepth 4 -iname 'objc_meta*'` | **0 命中** |
| 5 | 全盘按名找（不限深度） | `find / -iname 'objc_meta*' -o -iname '*objc*meta*'` | **0 命中**（排除 /proc） |
| 6 | `/root` 下同名目录 | `ls -d /root/blued*` | 只有 **`/root/blued.dylib`**（2,826,832 B，SHA `7ac5c1fff765ab12b34c1c0a2c0005c60a28b709d52302a383377fb07df1a711`）—— 是**宿主二进制**，不是表 |
| 7 | `/root` 历史工作目录 | `ls /root` | blob070–blob074r12（历轮编译工作树）、base13–base18（历轮基线检出）、bh070–bh18.tgz（历轮产物包）、Ai-TuTu —— **没有任何 objc_meta 相关产物** |
| 8 | `/root/workspace` | `ls /root/workspace` | 不存在 |
| 9 | 本机会话挂载 | `ls /var/minis/shared/bluedhush/`、`find /var/minis -iname '*objc*meta*'` | 只有 `BluedHush_unlocked.dylib`，**无表** |
| 10 | Minis 记忆库（minis-memory 全仓） | `rg -n 'objc_meta' /root/mmem` | **0 命中**（仓库里没有任何 objc_meta 相关内容，说明历轮从未把表收进过记忆库） |
| 11 | 记忆检索（memory_get，全 scope） | `memory_get keywords=objc_meta` | 3 条命中，全部是**「objc_meta 不存在」的旧记录**，见下 |
| 12 | TanTa 仓库 | `rg -l 'objc_meta' /root/tanta` | **0 命中**（`bluedhush-exchange/tables/` 目录本身不存在） |

### 3）记忆里关于这张表的全部记录（原样摘录，不加工）

- **2026-12-07 17:50（074 主任务）**：「**objc_meta 在 Ai-TuTu / TanTa 都不存在**（GitHub code search total_count 0），所以没法按任务书 hook 数据源方法；只能用 willDisplay 观察位替代，未编任何数据源方法名。」
- **2026-12-07 21:21（074 REV6）**：「数据层三组 hook **只验存在性没装（objc_meta 不存在，怕加载崩）**」
- **2026-12-07 13:01（069）**：「挂载沙盒里**没有宿主 class-dump/objc_meta**，按任务书纪律没编猜测类名。**需要 Arue 提供宿主 class-dump 或真机视图层级 dump。**」

**结论：这张表在历史上从未存在过。** 074 各轮任务书里的「写 replacement 前先核 objc_meta.txt」是一条**没有实物支撑的引用**；历轮执行时是靠 `class_getInstanceMethod` 在真机运行时探测替代的（`BHProbeAll` / `§1.7a probe` 那一套运行时存在性探测，就是当年 objc_meta 缺失后的替代方案）。**本轮无法凭空造出这张表。**

### 4）为什么不重新生成（依据任务书 §2）

任务书 §2 明确：「**不许重新 dump 二进制**（本任务是把已有的表拉出来，不是从头再 dump 一份；表要是不在，写明不在，**不许擅自对 7.50.3 二进制跑 class-dump**——那是另一个任务）。」

因此本轮**没有**对 `/root/blued.dylib` 跑 class-dump / 自写解析器生成新表。下面只贴一条**辅助观察**（不构成表，也不冒充 §1.2 的编码原文）：

- 我确认过 `/root/blued.dylib` 里**没有 `__objc_methtype` 段**（历轮在 REV17 排查 `setAllSessions:` 编码时也确认过），全文件只有 59 条零散的类型编码串（如 `v24@0:8@16`、`v32@0:8@16@24`），**无法反查到具体某个方法**。也就是说，就算破例 dump，这份 Mach-O 也**给不出方法级类型编码表**——这解释了为什么历史上要专门造 objc_meta.txt（很可能是用别的工具/映像 dump 出来的，不是从这份 dylib 直接抽的）。

### 5）覆盖统计

**无法给出。** 类总数、方法总数、`BD*` 类数、11 个关键类的在/不在，全部依赖表文件本身；表不存在，这些数字**一个都不能写**。

（按要求「不许凭空编」，此处整体留空。）

### 6）格式说明 + 3 行原文样例

**无法给出。** 没有文件就没有格式可确认、没有样例可贴。不猜。

---

## §1.2 六个方法的类型编码原文

**全部无法从表里查——表不存在。**

| # | 类 | 方法 | 预期 | 表里结果 |
|---|---|---|---|---|
| 1 | `BDSessionViewController` | `-setAllSessions:` | `v` 或 `@` | **表不存在，未查到** |
| 2 | `BDNearbyTopFixView` | `p_topHeight` | `d` / `f` | **表不存在，未查到** |
| 3 | `BDNearbyMakeFriendsSubPageController` | `synchronizeTopHeaderWithHeight:` | `v@:d` | **表不存在，未查到** |
| 4 | `BDMineHeaderView3` | `vipCardHeight`（类/实例）、`updateVipCardHidden:`、`updateVipCard` | — | **表不存在，未查到** |
| 5 | `BDSessionViewController` | `p_baseHeaderHeight` / `preferredHeight` / `p_sessionCallLiveHeaderIfNeeded` / `p_contentHeight` | — | **表不存在，未查到** |
| 6 | — | 其余 | — | — |

**关于 `-setAllSessions:` 的判定（REV18 §1.5 要的那一行）：本轮仍然没有实证。**

- 严格按任务书要求写：**「表里没有」→ 更准确说是「表不存在，无从查起」**，不能写「方法不存在」。
- 已有证据等级仍然是 **C 级**（推理，不是实证）：`.ips` 崩溃帧 `objc_retain` 落在 `r16_setAllSessions` 内调完 orig 之后（只有 ARC 认为有返回值才插 retain）＋ 原版运行日志 `hooo:6830+` 显示原版过滤输入数组、从不用返回值。**这两条只支持「按 void 处理」，不构成类型编码实证。**
- 因此 REV18 的判断仍然成立且没有变化：**`BH_ENABLE_PA_SAMPLER` 保持 0，取样器继续下线**，直到拿到编码原文（完整启动日志里的 `P-A install: typeEncoding=…` 行，或真正的 class-dump 输出）。

---

## §1.3 整份表推到 TanTa

**未执行——没有表可推。**

- 目标路径 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`：**未创建**（TanTa 仓库里 `bluedhush-exchange/tables/` 目录本身也不存在，即历史上从未推过任何表）。
- 大小 / SHA-256 / 行数：**无法给出**。
- **没有静默截断，也没有伪造文件**——推一个空表或占位文件只会让下轮误判「表已归档」，所以不推。

---

## §4 结果与下一步

### 本轮交付

- **推送**：`bluedhush-exchange/results/task-075-objc-meta-dump.md`（本文件）。
- **未推送表文件**（原因见 §1.3）。
- **未改任何代码、未编译、未碰 Ai-TuTu、未碰 LiveContainer、未动 instructions.md 里的 REV18 任务书**（本轮只读 + 只写 TanTa results）。

### 需要父侧决定的事（三选一，我不擅自做）

1. **接受现状**：认定 objc_meta.txt 从未生成过，取消「写 replacement 前先核 objc_meta.txt」这条前置（历轮实际一直用运行时探测 `class_getInstanceMethod` / `definesSelf` / `method_getTypeEncoding` 替代，已足够），把任务书里这条铁律降级为「运行时探测优先」。
2. **另派一个 dump 任务**：明确「用 Xcode 侧工具 / 真机 attached 进程 dump 7.50.3 的类表」——注意：本沙箱里的 `/root/blued.dylib`（2,826,832 B，`7ac5c1ff…`）**没有 `__objc_methtype` 段**，从它抽不出方法级编码；要 dump 得换一个带符号的二进制或换工具/环境。**这是新任务的输入，不是本任务的补做。**
3. **继续等真机完整日志**：REV18 §1.5 原路径——Arue 导一份**从启动开始不截断**的 `BHOverlay.log`，里面 `P-A install: typeEncoding=… ret=…` 一行就直接给出 `setAllSessions:` 的返回码（这条最便宜，只要一次导出）。

### 诚实声明

- 本轮**没做成**任务书的预期交付（拉出整份表）。原因是**表不存在**，而任务书 §2 明令不许重新 dump、不许编路径。我按「找不到就写明找过哪几处」如实上报，没有编造任何数字、样例、编码。
- 所有「不存在」的表述都附了具体命令与路径；`setAllSessions:` 的结论维持 C 级推理，未升格为实证。