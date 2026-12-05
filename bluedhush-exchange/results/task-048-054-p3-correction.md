# 任务 048-054-P3-CORRECTION — Purify 窄范围补正（只读）

- task_id: 048 · task_revision: 054-P3-CORRECTION · 类型：只读窄范围补正（未改代码、未编译、未产包、未新增 hook、未重做 P3、未重验 #2、未重扫 619）
- 执行锚点：执行时仓库 commit `5772a826`（054-P3-CORRECTION 任务书 REV1 推送，2026-12-05T05:34:48Z = 13:34:48 +08:00）；结果引入 commit 时间见推送记录；本轮为手动执行，无定时 watch 窗口；**结束时间未核实**
- 依据：054-P3-CORRECTION §1.1（#4 ABI 参数映射 6 项字段、出口 A/B）、§1.2（#1 分支角色 6 项字段）、§2（HANDOFF 记录措辞）、§7（GPT 13:32 审查边界）

---

## 0. 基线与漂移

| 基线项 | 复核 | 结果 |
|---|---|---|
| 源码快照 `proj-R2-FIX1.tar.gz` | `sha256sum` | `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` — **一致（DIRECT）** |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — **一致（DIRECT）** |
| 109/108、四类 7/49/47/6、Defaults 108+28、mapping 88+28、61 条 origImp=0、P0 260、P1 133+48 / 22+111、P2 1/15/6、P3 7/9/6 与候选 1+6 | 沿用前轮已核验值；本轮未改动 master / 行表 / mapping / dylib | 无漂移；未重做勾稽 |
| 路径 | 实测 | 原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；工程 `/tmp/r2work/BluedHush`——与前轮一致 |
| 桩符号 | `llvm-objdump --macho --indirect-symbols` | `0x1d6960 _objc_msgSend`、`0x1d6930 _objc_retain`、`0x1d6954 _objc_retainAutoreleasedReturnValue`、`0x1d6918 _objc_release`、`0x1d699c _objc_autoreleaseReturnValue`（本轮复核，沿用 P3） |

本轮只做两项补正，未触碰 P3 的任何其它结论；`results/task-048-054-p3.md`（内容 SHA-256 `b75c07c1…`）未被改写。

---

## 1. 两项窄范围补正

### 1.1 #4 `BDADXBaseSplashAdManager assembleSplashContainerView:needRemoveHandler:`（replacement 0x13749c）ABI 参数映射

**P3 原映射（留存，逐字）**：「参数在 orig 调用前逐个还原（x0=x22 容器、x1=x21 `needRemoveHandler:`、x2=x19、x3=x20）」。

**① 原始指令逐条表（OFF 路径，0x137558–0x137570，逐条不跳）**：

| 地址 | 指令 | 说明 |
|---|---|---|
| 0x137558 | `adrp x8, #0x298000` | 取 orig 槽页基址 |
| 0x13755c | `ldr x8, [x8, #0xd38]` | 载入 orig IMP（槽 0x298d38，安装器 0x13401c 登记） |
| 0x137560 | `mov x0, x22` | x0 ← x22 |
| 0x137564 | `mov x1, x21` | x1 ← x21 |
| 0x137568 | `mov x2, x19` | x2 ← x19 |
| 0x13756c | `mov x3, x20` | x3 ← x20 |
| 0x137570 | `blr x8` | 调用 orig |

恢复链完整落在分支目标 0x137558 之后（0x137558–0x137570），无跨目标指令，无遗漏。

**② 入口保存链（每个被引用寄存器的来源）**：

| 寄存器 | 入口保存指令 | 源 | 承载角色 |
|---|---|---|---|
| x22 | 0x1374bc `mov x22, x0` | x0 | **self**（receiver） |
| x21 | 0x1374b8 `mov x21, x1` | x1 | **_cmd**（selector） |
| x19 | 0x1374b4 `mov x19, x2` | x2 | **第一个显式参数：容器视图对象** |
| x20 | 0x1374b0 `mov x20, x3` | x3 | **第二个显式参数：`needRemoveHandler:` block** |
| x23 | 0x1374ec `mov x23, x0` | `[HushConfig shared]` 返回值 | 仅供 `-isEnabled:` 使用（用后 0x137510 释放） |
| x24 | 0x137508 `mov x24, x0` | `-isEnabled:` 返回值 | key 消费值（w24） |

入口按 ABI 顺序保存：x0→x22(self)、x1→x21(_cmd)、x2→x19(arg1)、x3→x20(arg2)，与 3 个 `stp` 的寄存器保存/恢复顺序一致（0x1374a0 `stp x22,x21`、0x1374a4 `stp x20,x19`）。

**③ x0–x3 映射表（调用 orig 前）**，并与 types `@32@0:8@16@?24` 逐项对照：

| 寄存器 | ABI 角色（types 偏移） | 实际写入指令 | 源寄存器 | 值 |
|---|---|---|---|---|
| x0 | self（@0） | 0x137560 `mov x0, x22` | x22（0x1374bc ← 入口 x0） | self = BDADXBaseSplashAdManager 实例 |
| x1 | _cmd（@8） | 0x137564 `mov x1, x21` | x21（0x1374b8 ← 入口 x1） | `assembleSplashContainerView:needRemoveHandler:` |
| x2 | 第一个显式参数对象（@16，`@`） | 0x137568 `mov x2, x19` | x19（0x1374b4 ← 入口 x2） | 容器视图对象 |
| x3 | 第二个显式参数 block（@?24） | 0x13756c `mov x3, x20` | x20（0x1374b0 ← 入口 x3） | `needRemoveHandler:` block |

**与 types 逐项一致**：`@32@0:8@16@?24` = 返回对象(@)、总帧 32、self@0、_cmd@8、arg1 对象@16、arg2 block@?24 ⇒ x0=self、x1=_cmd、x2=arg1、x3=arg2。上表四项全部吻合，无冲突。

**④ 出口判定：出口 A —— 纠正保留 CLOSED / 候选。**
P3 的寄存器值本身没错（x22/x21/x19/x20 确实是四处来源），**错在角色标注**：把 x22(self) 写成「容器」、把 x21(_cmd) 写成「`needRemoveHandler:`」、把 x19（真正的容器参数）写成无角色、把 x20 写成 block（这一项角色对，但它是 4 号寄存器 = 第二个显式参数，不是「第 3 个」）。正确映射见上表 ③。因原始指令已完整证明 x0–x3 与 types 一致，#4 **保持 CLOSED**，新增候选 **保留**，候选总数保持 **1+6**（#2 + #4/#5/#6/#7/#11/#13）。

**⑤ 分级更新**：CLOSED 维持（ON 与 OFF 两路行为均已确定且各有证据位置、types 已闭合、orig 槽安装器一对一登记且静态判定）。标注沿用：「静态判定，未运行时核验」。

**⑥ 原映射处置**：P3 原文「x0=x22 容器、x1=x21 `needRemoveHandler:`、x2=x19、x3=x20」**原样留存**（未改写 P3 文件），矛盾点逐项列于 ④：三处角色写错（x22、x21、x19 的角色），一处角色对但寄存器序号表述不当（x20）。补正后的映射以本文件 ③ 为准。

**附带界定**：ON 路径（0x137594 `mov x21,#0` → 0x1375bc `b _objc_autoreleaseReturnValue` → 返回 nil）不调 orig，不在本次 ABI 争议内，未重做。types 字符串沿用 P3（ro 0x1081d5898，entry 0x1081d5618），未改写。

### 1.2 #1 `AppDelegateModel showSplashAd:`（replacement 0x13637c）的 0x136408 分支角色

**P2 原记录（逐字）**：「首个条件分支 0x136408 cbz → 0x136470」。
**P3 原记录（逐字）**：「消费分支 `cbnz w22` @0x136440（→0x136484）/ `cbz w22` @0x136480（→0x136444）」，未说明 0x136408 的作用。

**① 0x136408 处指令原文与两路走向**：

| 地址 | 指令 | 备注 |
|---|---|---|
| 0x1363e4 | `adrp x24, #0x271000` | 取页基址 |
| 0x1363e8 | `ldr x0, [x24, #0x8c8]` | x0 ← CLASSREF **HushLogger**（0x2718c8） |
| 0x1363ec | `adrp x8, #0x27a000`（原表略，nop 对齐） | 取页基址 |
| 0x1363f0 | `ldr x23, [x8, #0x820]` | x23 ← SELREF **`isEnabledForLevel:`**（0x27a820） |
| 0x1363f4 | `mov x1, x23` | selector 进 x1 |
| 0x1363f8 | `mov w2, #3` | 级别 3 |
| 0x1363fc | `bl #0x1d6960` | `_objc_msgSend`（`[HushLogger isEnabledForLevel:3]`） |
| 0x136400 | `mov x8, x0` | **x8 ← 该消息返回值** |
| 0x136404 | `ldr x0, [x24, #0x8c8]` | 重新取 HushLogger（供后续日志调用） |
| **0x136408** | **`cbz w8, #0x136470`** | **测试 w8（日志等级返回值）** |

两路走向：
- **跳（w8==0，日志等级未开启）→ 0x136470**：0x136470 `adrp x8` / 0x136474 `ldr x1,[x8,#0x830]`（SELREF **`noteFiltered:`** 0x27a830）/ 0x136478 `mov w2,#3` / 0x13647c `bl _objc_msgSend`（写「已过滤」日志）→ 0x136480 `cbz w22, #0x136444`（**真正的 key 消费分支之一**）。
- **不跳（w8!=0，日志等级开启）→ 0x13640c**：0x13640c–0x136438 组装 `logLevel:format:` 参数（其中 0x13641c `cmp w22,#0` + 0x136420 `csel x8,x9,x8,ne` 只用于**选择日志格式串**，不改变控制流）→ 0x13643c `bl _objc_msgSend` → 0x136440 `cbnz w22, #0x136484`（**真正的 key 消费分支之一**）。

**② 被测寄存器的数据流来源**：0x136408 测的是 **w8**，w8 的唯一写入点是 0x136400 `mov x8, x0`，而 x0 来自 0x1363fc 对 `[HushLogger isEnabledForLevel:3]` 的 `_objc_msgSend` 返回。逐项排除：
- 不是 key 链：key 读取在 0x1363c8（`ldr x2,[x8,#0x2c8]`），`-isEnabled:` 在 0x1363d4，返回进 **x22**（0x1363d8），全程未写 w8。
- 不是其它值：0x1363e4–0x1363fc 之间无其它写 x8/w8 的指令（原表逐条可见），0x136404 只写 x0。

**③ 定性（以指令与数据流为据）**：0x136408 是 **HushLogger 日志等级闸门**（`isEnabledForLevel:3` 的返回值测试），**与 key 无数据流关系**。注意本条与 P2-CORRECTION 的 9 条**顺序不同**：那 9 条日志闸门在读 key **之前**，本条日志闸门在读 key（0x1363c8）**之后**；因此定性依据是「被测寄存器来源 = logger 消息返回」这一数据流事实，而非地址顺序。

**④ 与真正消费分支的区分**：真正的 key 消费分支是 **0x136440 `cbnz w22` → 0x136484** 与 **0x136480 `cbz w22` → 0x136444**（P3 已闭合）。关系：0x136408 在两条消费分支之前执行、测试的是 w8（logger），w8 与 w22（key，经 x22）**无数据流交集**；0x136408 只决定「日志走 `logLevel:format:` 还是 `noteFiltered:`」，两路最终都会到达 0x136440/0x136480 的 key 判定（跳路先写 noteFiltered 再判 0x136480；不跳路先写 logLevel 再判 0x136440）。

**⑤ 分级更新**：#1 **维持 PARTIAL**（缺口仍是 ON 尾部 `b 0x1434c0` 未展开）；本项只补角色说明，**未升级 CLOSED、未列候选**。

**⑥ 原分支栏处置**：P2 的「首个条件分支 0x136408 cbz → 0x136470」**原样留存**（未改写 P2 文件），并说明其细化方式——0x136408 是日志闸门（依据 ① ②），真正的 key 消费分支在更后面（0x136440/0x136480），P2 的「首个」是「首个条件分支」而非「首个 key 消费分支」，两者不矛盾。

---

## 2. HANDOFF §1 正式记录（出口 A 措辞，逐项填实）

> 补正（2026-12-05，GPT 13:21 裁决，依据本轮补正结果 `results/task-048-054-p3-correction.md`，内容 SHA-256 与结果引入 commit **以 HANDOFF §1 补记与本轮提交报告为准**——本文件不能自引用自身内容哈希，故此处不写自身 SHA）：#4 `BDADXBaseSplashAdManager assembleSplashContainerView:needRemoveHandler:`（replacement 0x13749c）的 ABI 参数映射已纠正——调用 orig 前 x0–x3 的实际值为 x0=x22（self，0x137560）、x1=x21（_cmd，0x137564）、x2=x19（容器对象，0x137568）、x3=x20（`needRemoveHandler:` block，0x13756c），与 types `@32@0:8@16@?24`（ro 0x1081d5898，entry 0x1081d5618）逐项一致；P3 §2 原标注「x0=x22 容器、x1=x21 `needRemoveHandler:`、x2=x19、x3=x20」为文字/寄存器标注错误，错在把 x22(self) 标成容器、把 x21(_cmd) 标成 `needRemoveHandler:`、x19(真正容器参数)未标角色、x20 标成 block 但未标明其为第二个显式参数，正确映射见本轮补正结果 §1.1。#4 保持 CLOSED，新增候选保留；候选总数保持 1+6（#2 + #4/#5/#6/#7/#11/#13）。#1 的 P2 分支 0x136408 cbz → 0x136470 已补角色说明：为 HushLogger `isEnabledForLevel:3` 日志等级闸门（被测 w8 来自 0x1363fc `_objc_msgSend` 返回，经 0x136400 `mov x8,x0`；与 key 链 w22 无数据流交集），定性依据见本轮补正结果 §1.2；真正的 key 消费分支仍为 0x136440 `cbnz w22` / 0x136480 `cbz w22`；#1 维持 PARTIAL。原始 P3 结果文件不改写。

（提交后以实际 SHA/commit 回填 HANDOFF 中的占位。）

---

## 3. 证据台账更新

1. **#4**：新增入口保存链（x22←x0、x21←x1、x19←x2、x20←x3，地址 0x1374bc/0x1374b8/0x1374b4/0x1374b0）、OFF 恢复链逐条（0x137558–0x137570）、x0–x3 与 types 的逐项对照；结论出口 A（CLOSED 维持、候选保留）。
2. **#1**：新增 0x136408 指令原文与两路走向（0x136470 目标代码）、被测寄存器 w8 的产生链（0x1363fc→0x136400）、与 key 链 w22 的无交集说明；结论：日志闸门，非 key 消费分支；PARTIAL 维持。
3. **统计不变**：CLOSED 7 / PARTIAL 9 / UNKNOWN 6（合计 22）；候选 1+6（#2 + #4/#5/#6/#7/#11/#13）。
4. 未分析项保持 UNKNOWN；未重扫 619、未重做 133+48、未重验 #2、未重做 P3、未做实施轮工作。

---

## 4. 边界与冻结确认

- 只读：未写 replacement、未恢复安装器代码、未改 `Tweak.x`/源码、未编译、未产包、未新增 hook。
- 未改写 `results/task-048-054-p3.md`（`b75c07c1…`）亦未改写 P0/P1/P1-CORRECTION/P2/P2-CORRECTION 任何结果文件；本轮只交本文件 + HANDOFF §1 补记。
- 未把 #4 的 ABI 问题扩大为对其余 14 条的复审；未重验 #2；未碰 License/R1/-47；未解阻 11 条 origImp=0；未做 E-C14 全局闭合。
- 未把本轮写成「054-P3 阶段性通过」（是否授予由 GPT 事后审查裁决）。

---

## 5. 未闭合项（本轮不处理）

1. #1 ON 尾部 `b 0x1434c0`（区间 0x1434c0–0x143de0，非 Purify 表内）入参与返回值仍不展开（第二层，按边界）。
2. #15–#21 `finished:` YES 语义仍为「静态推断，未运行时核验」。
3. #22 types 仍 UNKNOWN（宿主 class_ro 与分类表均无该方法）。
4. 全部条目无运行时核验；orig 槽内容运行时写入，仅静态判定。
5. E-C14 全局契约未闭合；11 条 origImp=0 未解阻。