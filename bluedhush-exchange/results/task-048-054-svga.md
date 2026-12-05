# 任务 048-054-SVGA — Purify SVGA 四条证据轮（只读）

- task_id: 048 · task_revision: 054-SVGA · 类型：只读证据轮（未接线、未恢复安装器、未编译、未产包、未做真机测试）
- 执行锚点：执行时仓库 commit `a4b025390b`（054-SVGA 任务书 REV1 推送，2026-12-05T07:42:54Z = 15:42:54 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 依据：终极方案 §5 裁决点 1、054 设计 260 条表（#97/#119–121）、054-P0 §4、054-P1 §3、Enhancer §3.6、fkj 姐妹工程、054-P3 分级标准

---

## 0. 基线与前置

| 基线项 | 复核 | 结果 |
|---|---|---|
| 源码快照 `proj-054-IMPL1.tar.gz` | `sha256sum` | `bb0fdaf1f3b1498a199a45dc371fc85698f1f2fa90f185fe83e97c9f81aba4d3` — **一致（DIRECT）** |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — **一致（DIRECT）** |
| 109/108、P3 7/9/6、IMPL1 7 条接线 | 沿用前轮已核验值；未改动 master/行表/源码 | 无漂移 |
| 路径/工具 | 实测 | 原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；反汇编 `llvm-objdump` + capstone；未用 Theos |

**设计表 `origImp` 栏定性（第一步，已核对）**：0x13c6a4/0x14d594/0x14d684/0x14d4b0 **全部是 replacement 函数地址**，不是 orig IMP。逐条来自安装器登记表（MSHook 调用点扫描，`bl 0x1d6ee8`，全 `__text` 共 619 处）：

| # | replacement | orig 槽 | 安装调用点 |
|---|---|---|---|
| 97 | 0x13c6a4 | 0x298fd0 | 0x134eb4 |
| 119 | 0x14d594 | 0x299530 | 0x14c060 |
| 120 | 0x14d684 | 0x299538 | 0x14c080 |
| 121 | 0x14d4b0 | 0x299528 | 0x14c040 |

（#97 安装在 0x134eb4，属 Purify 之外的登记区；#119–121 安装在 0x14c040–0x14c080，属 SVGA 动画模块自己的安装区。orig 槽均为静态判定，未运行时核验。）

---

## 1. 四条逐条证据

### 1.1 #119 `BDSVGAAnimationView playWithResource:bundle:completion:`

- **types**：`v40@0:8@16@24@?32`，宿主 `Blued` class_ro = 0x1083b4190，method entry = 0x1083b3d20（DIRECT）；与设计值逐字一致。
- **replacement**：0x14d594，函数 0x14d594–0x14d684，长度 **240 B**（LC_FUNCTION_STARTS 边界）。
- **读 key**：`ldr x2, #0x239370` @0x14d600（槽 0x239370 → `CFSTR "purify_chat_emoji"`，DIRECT）。**与 `purify_svg_ad` 无关**——本条读的是聊天大表情开关，不是 SVG 广告开关。
- **数据流链**：`-isEnabled:`（selref 0x27ad48）@0x14d608/60c → 返回 `w0` → `cbz w0` @0x14d610：
  - **w0 != 0（enabled）**：`mov x0,x23`(self) @0x14d614 → **调 helper 0x14e884**（响应链检查）@0x14d618 → 返回 `x25` → 释放 HushConfig shared @0x14d620/624 → `tbz w25,#0` @0x14d628（bit0==0 → 0x14d638 orig；bit0==1 → 0x14d62c `b 0x14d658` 跳过 orig）。
  - **w0 == 0（disabled）**：释放 shared @0x14d630/634 → 0x14d638 orig。
- **ON 路（key 开且链命中）**：不调 orig，释放 x21/x20/x19 后 `b _objc_release` 收尾（0x14d658–0x14d680），返回 void；不播放动画。
- **OFF 路（key 关，或链未命中）**：0x14d638 `adrp x8,#0x299000` + `ldr x8,[x8,#0x530]`（orig 槽 0x299530）→ x0=x23(self)、x1=x22(_cmd)、x2=x19(resource)、x3=x20(bundle)、x4=x21(completion) 原样还原 @0x14d640–654 → `blr x8` @0x14d654。
- **响应链检查**：**有**。helper 0x14e884（一层 helper，区间 0x14e884–0x14e950，204 B）：`[self nextResponder]`（selref 0x27aee8）→ 逐级 `object_getClass`（stub 0x1d6a8c）+ `class_getName`（0x1d73bc）→ `strncmp`（0x1d73a4）比对 `CFSTR "BDMessageViewController"`（0x17=23 字符）与 `CFSTR "PrivateChatViewController"`（0x19=25 字符）→ 命中返回 1、走完链返回 0。
- **分级**：**CLOSED**（key 槽+字符串 DIRECT、数据流闭合、ON/OFF 地址齐全、types DIRECT、orig 槽静态判定已标注）。

### 1.2 #120 `BDSVGAAnimationView playWithURLString:completion:`

- **types**：`v32@0:8@16@?24`，ro 0x1083b4190 / entry 0x1083b3d38（DIRECT）；与设计值一致。
- **replacement**：0x14d684，函数 0x14d684–0x14d754，长度 **208 B**。
- **读 key**：`ldr x2, #0x239370` @0x14d6e0（槽 0x239370 → `CFSTR "purify_chat_emoji"`，DIRECT）；与 `purify_svg_ad` **无关**。
- **数据流链**：`-isEnabled:` @0x14d6e8/6ec → 返回 `w0` → `cbz w0` @0x14d6f0：
  - enabled：`mov x0,x22`(self) → **helper 0x14e884** @0x14d6f8 → `x24` → 释放 shared → `tbz w24,#0` @0x14d708（0 → orig / 1 → 0x14d70c `b 0x14d734` 跳过）。
  - disabled：释放 shared → 0x14d718 orig。
- **ON 路**：不调 orig，释放 x20/x19 后 `b _objc_release`（0x14d734–0x14d750），返回 void。
- **OFF 路**：0x14d718 `ldr x8,[x8,#0x538]`（orig 槽 0x299538）→ x0=x22、x1=x21、x2=x19、x3=x20 原样 → `blr x8` @0x14d730。
- **响应链检查**：**有，与 #119 共享同一 helper 0x14e884**（调用点 0x14d6f8，与 #119 的 0x14d618 共用；helper 内读 key/分支与行为地址同 §1.1）。#119 与 #120 不共享 replacement，各自独立读 key、独立判定，仅共享该 helper。
- **分级**：**CLOSED**。

### 1.3 #121 `BDSVGAAnimationView startAnimation`

- **types**：`v16@0:8`，ro 0x1083b4190 / entry 0x1083b3dc8（DIRECT）；与设计值一致。
- **replacement**：0x14d4b0，函数 0x14d4b0–0x14d594，长度 **228 B**。
- **读 key**：`ldr x2, #0x239370` @0x14d4f0（槽 0x239370 → `CFSTR "purify_chat_emoji"`，DIRECT）；与 `purify_svg_ad` **无关**。
- **数据流链**：`-isEnabled:` @0x14d4f8/4fc → `cbz w0` @0x14d500：
  - enabled：`mov x0,x19`(self) → **helper 0x14e884** @0x14d508 → `x22` → 释放 shared @0x14d510/514 → `cbz w22` @0x14d518（0 → 0x14d574 orig；1 → 0x14d51c 拦截）。
  - disabled：释放 shared → 0x14d56c → 0x14d574 orig。
- **ON 路（key 开且链命中）**：`NSSelectorFromString("stopAnimation")`（CFSTR 0x25f898，stub 0x1d6b10）@0x14d51c–524 → 保留 self @0x14d530 → `respondsToSelector:`（selref 0x27ad80）@0x14d538–540 → `cbz w0` @0x14d544：
  - 响应：`[self performSelector:stopAnimation]`（`bl _objc_msgSend` x0=self x1=sel @0x14d548–550）→ 释放 self @0x14d558–564 → `b _objc_release` 收尾（void）。
  - 不响应：0x14d568 `mov x21,x19` → 0x14d56c 起释放 → **回落到 orig**（0x14d574）。
  即 ON 路是 **Enhancer 式「调 `stopAnimation`」**，不是 fkj 式直接 return；且带 `respondsToSelector:` 守卫。
- **OFF 路**：0x14d574 `ldr x2,[x8,#0x528]`（orig 槽 0x299528）→ x0=x19(self)、x1=x20(_cmd) 原样 → `br x2` @0x14d590 尾调 orig。
- **响应链检查**：**有**（helper 0x14e884，调用点 0x14d508，同 §1.1）。
- **分级**：**CLOSED**。

### 1.4 #97 `BDMineSVGAFloatView initWithFrame:`

- **types**：`@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`，宿主 `Blued` class_ro = 0x108756cb8，method entry = 0x108756930（DIRECT）；与设计值逐字一致。
- **replacement**：0x13c6a4，函数 0x13c6a4–0x13c7c4，长度 **288 B**。
- **安装点**：已定位——MSHook 调用点 0x134eb4，orig 槽 0x298fd0。P1 的「调用点未解析出 class/sel」由本轮的 `bl 0x1d6ee8` 全段扫描补齐（repl=0x13c6a4 slot=0x298fd0）。
- **读 key**：`ldr x2, #0x239330` @0x13c6fc（槽 0x239330 → `CFSTR "purify_svg_ad"`，DIRECT）。**与 `purify_svg_ad` 是直读关系**。
- **数据流链**：`-isEnabled:`（selref 0x27a9c8）@0x13c704/708 → 返回 `x22` → 释放 shared @0x13c710/714 → `cbz w22` @0x13c718：
  - **w22 == 0（disabled）→ 0x13c75c orig 路**：`ldr x21,[x8,#0xfd0]`（orig 槽 0x298fd0）@0x13c760 → 保留 self @0x13c768 → 还原 d0–d3（CGRect 四个 double）@0x13c770–77c → `blr x21` @0x13c780 → 返回 orig 的返回对象（0x13c784 mov x20,x0）。
  - **w22 != 0（enabled）→ 日志闸门**：0x13c71c HushLogger `isEnabledForLevel:`（**w2=#4**，日志级别 4）@0x13c730 → `mov x8,x0` @0x13c734 → `cbz w8` @0x13c73c：
    - 日志开：`logLevel:format:` @0x13c744–754 → `b 0x13c79c`
    - 日志关：`noteFiltered:` @0x13c790–798 → 0x13c79c
    - 两路汇合 `mov x20,#0` @0x13c79c → `mov x0,x19`(self) → `bl _objc_release` @0x13c7a4 → `mov x0,x20` @0x13c7a8 → 收尾 `ret` @0x13c7c0。
- **ON 行为**：**返回 nil**（x20=#0），不调 orig，释放 self；无 `stopAnimation`、无响应链检查。
- **返回值形态**：`initWithFrame:` 属初始化方法，ON 路返回 **nil** 并释放 receiver（init 接收者为 +1，返回 nil 时释放）；OFF 路返回 orig 的初始化对象。**不按 play 类方法类推**。
- **响应链检查**：**无**。函数体内无 `nextResponder` 调用、无 helper 调用（仅 objc 桩：msgSend/retain/release），已排查范围 = 本函数 0x13c6a4–0x13c7c4 全段 + 无 helper。
- **分级**：**CLOSED**（key=purify_svg_ad 直读、数据流闭合、ON/OFF 齐全、types DIRECT、orig 槽静态判定）。

---

## 2. SVGA 条件 vs 无条件裁决（仅适用 #119–#121）

| # | Enhancer 条件契约（参考） | fkj 无条件（备份） | 原版替代行为（本轮证据，DIRECT） | 结论 |
|---|---|---|---|---|
| 119 | HeIsNoChatBigEmojiEnabled 开 且 链含 BDMessageViewController/PrivateChatViewController → 拦截 | 无条件 return | 读 `purify_chat_emoji` → 非零才调 helper 0x14e884 判链 → 链命中才跳过 orig；否则 orig | **以原版为准：条件版**；与 Enhancer 形状一致（key 名不同：原版 `purify_chat_emoji`），fkj 无条件版**不成立** |
| 120 | 同 #119 | 同 | 同 #119，共享 helper 0x14e884（调用点 0x14d6f8） | **条件版**；fkj 不成立 |
| 121 | 条件 且 拦截时 `[self stopAnimation]` | 无条件 return | 条件同 #119 + `respondsToSelector:stopAnimation` → `performSelector:stopAnimation` → 返回 | **条件版 + stopAnimation**，与 Enhancer 一致；fkj 不成立 |

- 三条**均无「无条件直接 return」迹象**：ON 路的入口条件都包含 helper 0x14e884 的返回判定（tbz/cbz），helper 内逐级走 `nextResponder` 并用 `strncmp` 比对两个 VC 类名。
- **key 名纠正**：Enhancer 的 `HeIsNoChatBigEmojiEnabled` 在 BluedHush 原版对应的实际 key 字符串是 `purify_chat_emoji`（槽 0x239370）；**不是 `purify_svg_ad`**。054 设计表把 #119–121 归到 `purify_svg_ad` 属登记线索错配，本轮以原版为准纠正。
- 三条行为差异：#119/#120 命中即「释放参数后 return，不播放」；#121 命中是「调 `stopAnimation` 再返回」（带 respondsToSelector 守卫）。这与 Enhancer §3.6 逐条吻合。

---

## 3. #97 单独结论

- **安装点**：已定位（0x134eb4；repl 0x13c6a4、orig 槽 0x298fd0）。P1「调用点未解析出 class/sel」已补齐。
- **门控 key**：`purify_svg_ad`（槽 0x239330，DIRECT，直读）。
- **行为**：ON → 返回 nil（不调 orig，释放 self）；OFF → 原样调 orig（`blr x21` @0x13c780，self + CGRect 四 double 原样）。
- **返回值形态**：init 方法 ON 返回 nil（已写明，未按 play 类类推）。
- **Enhancer 对照**：Enhancer 无此条（DIRECT），**未用 Enhancer 契约推断**；本条行为仅以原版 replacement 反汇编为准。
- **响应链**：无（已排查全函数）。
- **分级**：**CLOSED**。

---

## 4. 统计

- 四条分级：**CLOSED 4 / PARTIAL 0 / UNKNOWN 0**。
- 与 `purify_svg_ad` 的关系：#97 **直读**；#119/#120/#121 **无关**（读 `purify_chat_emoji`）。
- 可列候选（按 P2 §3：三要素 + types 均落在本条自身）：**4 条均满足资格**——#97（`purify_svg_ad` 场景）、#119/#120/#121（`purify_chat_emoji` 场景）。本报告只给资格判定，**不自动纳入接线**；是否实施由后续裁决。
- 无间接门控升级（四条均为自身函数内直读 key）；无窗口法证据；无 Enhancer/fkj 顶替原版。

---

## 5. 未闭合项

1. 四条均为静态判定，**未运行时核验**；orig 槽内容运行时写入（静态判定）。
2. 11 条 origImp=0 未解阻；E-C14 未闭合；其余 22 条 splash 与 Purify 表项保持原分级。
3. #119–#121 的实际 key 为 `purify_chat_emoji`（非 `purify_svg_ad`），054 设计表中的归类错配已在 §2 纠正；是否据此调整接线归属，留待后续裁决。
4. 本轮只读：未接线、未编包、未真机测试。

---

## 6. HANDOFF §1 记录（中性措辞，实际 SHA/commit 由补记填）

> 证据轮（2026-12-05，依据本轮结果 `results/task-048-054-svga.md`，内容 SHA-256 与结果引入 commit 以 HANDOFF §1 补记与本轮提交报告为准）：054-SVGA 已完成 SVGA 四条 #119、#120、#121、#97 的只读证据调查。四条 types 均取自宿主 class_ro 且与设计值一致；设计表 origImp 栏已定性为 replacement 地址（四条 repl/slot/inst 已列）；#97 直读 `purify_svg_ad`、ON 返回 nil / OFF 调 orig；#119–#121 实读 `purify_chat_emoji`（与 `purify_svg_ad` 无关），均为「key + 响应链 helper 0x14e884」条件拦截，#121 命中时调 `stopAnimation`。四条分级均为 CLOSED（静态判定，未运行时核验），可列候选资格 4 条；本报告不自动纳入接线。11 条 origImp=0 未解阻；E-C14 未闭合；其余 Purify 表项保持原分级。本轮只读，未接线、未编包。