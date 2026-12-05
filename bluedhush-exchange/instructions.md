# 任务 048-054-SVGA — Purify SVGA 四条证据轮（只读）

- task_id: 048 · task_revision: 054-SVGA · 类型：只读证据轮（不接线、不恢复安装器、不编译、不产包、不做真机测试、不碰授权门禁）
- 执行锚点：执行时仓库 commit 以结果文件 §0 记录为准；**结束时间未核实**（无独立执行记录时不写自记结束时间；自记时间须标注「执行者自记，未独立核验」）
- 结果文件：`results/task-048-054-svga.md`（执行完立即推 GitHub 并报内容 SHA-256）
- 依据：终极方案 §5 裁决点 1 + 054 设计 260 条表（#97/#119–121）+ 054-P0 §4（`purify_svg_ad` 槽 xref=0）+ 054-P1 §3（#119–121 未命中 key；#97 调用点未解析出 class/sel）+ Enhancer 抽取报告 §3.6（SVGA 条件契约）+ fkj 姐妹工程 `Blued-main.zip`（无条件 return）+ 054-P3（分级标准）+ hook 纪律技能
- 接手确认（HANDOFF §8，执行前复述）：(1) 当前任务 048-054-SVGA，Purify SVGA 证据轮；(2) 结果文件 `results/task-048-054-svga.md`，边界为只读证据闭合，不接线、不编包；(3) 三条铁规则——先核 types 再写替换（本轮只核 types，不写替换）；入口日志为 0 只查安装（本轮不装 hook）；原版 dylib 绝不推公开仓库。

---

## 0. 基线与前置

| 基线项 | 复核方式 | 结果 |
|---|---|---|
| 源码快照 `project-sync/proj-054-IMPL1.tar.gz` | `sha256sum` | `bb0fdaf1f3b1498a199a45dc371fc85698f1f2fa90f185fe83e97c9f81aba4d3` — 与 054-IMPL1 一致（DIRECT），无漂移方可开工；不一致则停并报告 |
| `HushSettingsRows.inc` | `sha256sum` | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — 一致（DIRECT） |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json` | 109 行 / 108 唯一 key，重复键仅 `switch_regret_auto` — 无漂移 |
| P3 统计 | 沿用已核验值 | CLOSED 7 / PARTIAL 9 / UNKNOWN 6（合计 22）；054-P3 阶段性通过（2026-12-05 14:20，GPT 会话 16） |
| IMPL1 统计 | 沿用已核验值 | 7 条 CLOSED splash hook 已接线，-55 已编包；054-IMPL1 阶段性通过（2026-12-05 15:09，GPT 会话 16）；-55 已推 `builds/` 并交 Arue 真机测试 |
| 工程路径 | 实测 | 沙盒工作拷贝 `/tmp/r2work/BluedHush`；原版 `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；若路径有变，记录实际路径 |
| 工具链 | 实测 | 反汇编 `llvm-objdump` + capstone（P2-CORRECTION 同款）；不编译，不用 Theos |

**本轮出发点（已证实，照用不重查，执行前复核原文）**：

1. **终极方案裁决点 1（GPT 02:39 同意，附边界）**：SVGA #119–121 用 Enhancer 条件契约作**暂定参考**——仅当 `HeIsNoChatBigEmojiEnabled` 开且响应链含 `BDMessageViewController`/`PrivateChatViewController` 时拦截；fkj 无条件 return 只作备份证据。**暂定参考不是定论**：本轮须在原版 dylib 里找取舍证据，原版行为以哪个为准由本轮证据定，不得直接把 Enhancer 契约当作原版行为写进实施轮。
2. **Enhancer 抽取报告 §3.6（DIRECT，逐条反汇编）**：`BDSVGAAnimationView` 三条——`startAnimation`（Enhancer 内 replacement 0x6b80c，orig 槽 0x173318）、`playWithResource:bundle:completion:`（0x6b884，orig 0x173320）、`playWithURLString:completion:`（0x6b960，orig 0x173328）。拦截条件：`HeIsNoChatBigEmojiEnabled` 开 **且** 响应链（`nextResponder` 逐级走，`object_getClass` + `class_getName` + `strncmp` 比对，helper 0xadca4）里含有 `BDMessageViewController`（23 字符）或 `PrivateChatViewController`（25 字符）。拦截行为：`playWithResource:` / `playWithURLString:` 释放 retained 参数后直接 return，不播放；`startAnimation` 尾调 `[self stopAnimation]`（objc stub 0xd2860）。结论：这三条是「关闭聊天大表情动画」功能，**不是无条件广告拦截**。#97 `BDMineSVGAFloatView` **不在** Enhancer 的 485 条 hook 表里（DIRECT）。
3. **fkj 姐妹工程 `Blued-main.zip`**（`~/workspace/bluedhush-work/bluedhook-candidates/batch2/Blued-main.zip`，Tweak.x 985 B）：只有 SVGA 动画拦截，`BDSVGAAnimationView playWithResource:bundle:completion:` / `playWithURLString:completion:` / `startAnimation` + `SVGAPlayer startAnimation`，拦截即直接 return 不播放，**无条件、无响应链判定**；过滤 Blued 与极速版双包名。只作备份证据。
4. **054 设计 260 条表（P0 §2，B 档）**：#97/#119–121 均「注册有」，结论均为 UNKNOWN（登记线索；消费者/ON 缺）。`purify_svg_ad` 槽 xref=0（P0 §4）：静态扫描未见消费者证据；key 默认 0（`HushDefaults.inc:120`，`HushKeys.h:135`）。
5. **054-P1**：#119–121「未命中 key」（P1 §3，窗口扫描）；#97 `BDMineSVGAFloatView initWithFrame:` 的 MSHook 调用点未解析出 class/sel（P1 §3）。P1 的窗口扫描法已被 P2 证实会跨函数误读，**本轮不得沿用窗口法**，一律按函数边界（LC_FUNCTION_STARTS）重查。
6. **Arue 2026-12-05 15:33 定**：净化批量完善，**不再一个一个测**（手工成本太高）。本轮是证据轮，**不产包、不做真机测试**；证据齐了再批量接线。-55 真机测试反馈（净化全开、开屏广告没有、无崩溃）只说明开屏抑制的表观状态，**不得把「无开屏广告」算成 SVGA 四条的功劳**（SVGA 四条未接线，运行时验证仍为未闭合）。

**本轮四条清单（只分析这四条，不因同类或同 key 自动扩大范围）**：

| # | 宿主类 | 方法 | types（054 设计，B 档，待本轮从宿主 class_ro 复核） | origImp（054 设计，P0 栏） | P0/P1 状态 |
|---|---|---|---|---|---|
| 97 | BDMineSVGAFloatView | `initWithFrame:` | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | 0x13c6a4 | 注册有；UNKNOWN；P1 调用点未解析出 class/sel |
| 119 | BDSVGAAnimationView | `playWithResource:bundle:completion:` | `v40@0:8@16@24@?32` | 0x14d594 | 注册有；UNKNOWN；P1 未命中 key |
| 120 | BDSVGAAnimationView | `playWithURLString:completion:` | `v32@0:8@16@?24` | 0x14d684 | 注册有；UNKNOWN；P1 未命中 key |
| 121 | BDSVGAAnimationView | `startAnimation` | `v16@0:8` | 0x14d4b0 | 注册有；UNKNOWN；P1 未命中 key |

**注意——设计表 `origImp` 栏的含义本轮须先定性**：上表 0x13c6a4/0x14d594/0x14d684/0x14d4b0 是 054 设计表的 origImp 栏位值。执行第一步须在原版安装器登记表（P3 §0 方法：逐条读 `MSHookMessageEx` 调用点，登记表区 0x133f5c–0x1344e4 一带）中核对：这四个地址究竟是 replacement 函数地址，还是 orig IMP 本身？**不得先假定再论证**。核对后逐条给出 replacement 地址、orig 槽、安装点三项；若登记表中找不到对应条目，如实记「安装器登记表内未找到」，不得用设计表栏位值顶替。

---

## 1. 四条逐条证据要求

**每条须闭合的字段（缺字段记 UNKNOWN，不得省略条目，不得把 P1 窗口命中当作已定位）**：

### 1.1 #119 `BDSVGAAnimationView playWithResource:bundle:completion:`

1. **types**：从宿主 `Blued` 的 class_ro + `__objc_methlist` 逐条读 types 字符串（ro 地址 + entry 地址逐项列出）；与设计值 `v40@0:8@16@24@?32` 对照。复核不一致则记 types 争议，不得拿设计值顶替；宿主 class_ro 里找不到该方法则 types 记 UNKNOWN，不得猜。
2. **原版 replacement 行为**：按 LC_FUNCTION_STARTS 边界反汇编 replacement 全函数（函数长度、起止地址逐项列出）。逐项确认：
   - 是否读 key？读的是哪个 key（槽地址 + key 字符串）？与 `purify_svg_ad` 是什么关系（直读 / 间接门控 / 无关）？若读的不是 `purify_svg_ad`，写明实际 key 名与槽地址。
   - 读 key 之后的数据流：`isEnabled` 返回进哪个寄存器、经哪个条件分支、分支目标各是什么（ON 路 / OFF 路逐条列地址）。**先排除日志闸门**：`HushLogger isEnabledForLevel:3` 的返回值进 w8、地址早于读 key，不得当作消费分支（P2-CORRECTION 教训）。
   - ON 路行为：是否释放参数后直接 return 不播放（fkj 式）？还是先判响应链再 return（Enhancer 式）？参数释放点、return 点逐项列地址。
   - OFF 路行为：是否尾调 orig（`br`/`blr` + orig 槽地址 + 调用点）？参数是否原样还原？
   - **响应链检查是否存在**：函数体内或一层 helper 内有无 `nextResponder` 逐级走 + `object_getClass`/`class_getName`/`strncmp` 比对 `BDMessageViewController`/`PrivateChatViewController` 的证据？有则逐项列 helper 地址、调用点、比对字符串地址；无则记「函数体内 + 一层 helper 内未见响应链检查」，并列已排查范围。
3. **orig 槽与安装点**：orig 槽地址（安装器登记表）、安装调用点地址、replacement 地址；orig 槽静态判定须标注「静态判定，未运行时核验」。
4. **分级**：按 §2 给 CLOSED / PARTIAL / UNKNOWN，并写明缺口。

### 1.2 #120 `BDSVGAAnimationView playWithURLString:completion:`

- 与 #119 同构，逐项同查。types 设计值 `v32@0:8@16@?24`，origImp 栏 0x14d684。特别注意：#119 与 #120 的 replacement 是否共享同一 helper 做响应链判定（若共享，按 P3 §1 第 4 项注明 helper 地址、调用点、共享行）；不得把 #119 的结论直接抄给 #120。

### 1.3 #121 `BDSVGAAnimationView startAnimation`

- 与 #119 同查。types 设计值 `v16@0:8`，origImp 栏 0x14d4b0。特别注意：ON 路行为是直接 return（fkj 式）还是尾调 `[self stopAnimation]`（Enhancer 式）？`stopAnimation` 的调用点、objc stub 地址逐项列出；若 ON 路既不 return 也不调 `stopAnimation`，如实写实际行为，不得按任一参照猜。

### 1.4 #97 `BDMineSVGAFloatView initWithFrame:`

- 与 #119 同查。types 设计值 `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`，origImp 栏 0x13c6a4。特别注意：
  - P1 未解析出 class/sel 的调用点：本轮须先定位该条的 `MSHookMessageEx` 安装点（replacement 地址、orig 槽、安装调用点），再反汇编 replacement；找不到安装点则记「安装点未定位」，本条整体 UNKNOWN。
  - Enhancer 无此条：不得用 Enhancer 契约推断本条行为；本条行为只以原版 replacement 反汇编为准。
  - `initWithFrame:` 是初始化方法：ON 路若拦截，须写明返回值形态（返回 nil？返回 self？还是返回原对象？）与 orig 是否被调；不得按 play 类方法的行为类推。
  - 门控 key：是否读 `purify_svg_ad`？若读别的 key，写明 key 名与槽地址；若不读 key，写明是无条件还是别的条件。

---

## 2. 分级标准（沿用 054-P3，不得放宽）

1. **CLOSED**：三要素 + types 全闭合——(a) 门控 key 明确（槽地址 + key 字符串，DIRECT）；(b) 读 key 后的数据流闭合（`isEnabled` 返回 → 寄存器 → 条件分支 → ON/OFF 两路地址齐全）；(c) ON/OFF 行为明确（返回值/副作用/orig 调用形态逐项有地址）；(d) types 逐条取自宿主 class_ro（ro + entry 地址齐全）；(e) orig 槽静态判定已标注。缺任一项不得 CLOSED。
2. **PARTIAL**：部分要素闭合，其余缺口已逐项列明（缺什么、已排查到哪、还差什么）。**间接门控最高 PARTIAL**：若本条自身函数体内无读 key、但其调用链上的另一函数读 key 并以分支决定本条是否执行，记为「间接门控」（记录门控函数、调用点、分支、两路走向）；间接门控**不等于**本条是直接消费者，**不得**仅凭间接门控把本条列为候选（候选判定仍按 P2 §3，三要素 + types 须落在本条自身）。
3. **UNKNOWN**：要素未闭合，或在本轮已检查范围内未找到真实消费者。**「未找到」的诚实收敛条件为四项**（GPT 12:45）：① 已按 LC_FUNCTION_STARTS 确认原函数体边界，并复核本函数内确无目标 key 读取；② 已检查本函数的相关直接调用关系及规定范围内的一层 helper；③ 在已检查范围内未发现可证明的直接消费关系；④ 未解决的动态派发、函数指针或跨层调用路径逐项列明。满足以上条件后方可记录，保持 UNKNOWN；**不得写成「全局不存在消费者」**。
4. **范围上限**：跟进范围为本函数 + 一层 helper，不扩展为无限调用链；若一层 helper 又调用另一层才可能消费 key，记录为未闭合路径，保持 UNKNOWN，不得为了追到结果而自行扩层。**不得凭地址相邻认定消费关系，不得为凑定位数量降低标准，不得自动列候选。**
5. **日志闸门 trap**：`HushLogger isEnabledForLevel:3` 的调用（返回值进 w8）一律先定性为日志闸门，不得当作 key 消费分支；读 key 之后的第一个条件分支须核对寄存器来源（须是 `isEnabled` 返回值所在的寄存器），否则不得认定为消费分支。
6. **窗口法禁用**：反汇编边界为每条 replacement 至下一个 LC_FUNCTION_STARTS 边界（非 1600B 窗口）；P1 的窗口命中一律不作本轮证据，须按函数边界重查。
7. **types 规则**：types 只能取自宿主 `Blued` 的 class_ro；宿主 class_ro 里找不到该方法、或 types 字符串读不出，记 UNKNOWN，不得用设计表值、相邻方法或 Enhancer/fkj 的 types 顶替。设计表值只作复核对照，不作证据。
8. **orig 槽规则**：orig 槽地址取自原版安装器登记表（`MSHookMessageEx` 调用点）；只从静态登记表读出的槽，标注「静态判定，未运行时核验」。

---

## 3. 只读边界与停止规则

1. **只读**：不写 replacement、不恢复安装器、不改源码、不编译、不产包、不新增 hook、不重扫 619、不重做 133+48 映射、不重新验证 #2（唯一候选）、不重新验证 22 条 splash（P3 已闭合）。
2. **不碰**：-47 AntiRecall（三文件零改动）、HushLicense.*、HushSettingsRows.inc、HushDefaults.inc、授权门禁、049 激活界面（Arue 15:27 反馈的激活 UI 缺失属 049 任务，不在本轮）。
3. **停止规则**：
   - 找不到就写「未找到」加 §2 第 3 项的四条件；**不得猜、不得用相邻函数或同名方法顶替、不得把 Enhancer/fkj 的行为直接写成原版行为**。
   - 跟进上限：本函数 + 一层 helper；超出一层即停，记未闭合路径。
   - **同一修法最多两轮的 hook 纪律不适用本轮**：本轮是证据轮，无修法、无编译；停止只按上述三条（找不到四条件、跟进上限、不猜）执行。
   - 执行完成不自动授予阶段性通过：结果须经 GPT 事后审查裁决；审查结论及必要补正记录另行提交。
4. **证据来源按字段适用性确定，不设跨字段的统一优先级**：types 仅以宿主 `Blued` class_ro 为依据；replacement、安装点、orig 槽及原版行为以原版安装器登记表和原版 dylib 反汇编为依据；Enhancer 与 fkj 仅作交叉/备份证据，不得覆盖原版证据，也不得在原版证据缺失时直接补成原版结论；054 设计表仅作登记线索和对照，不作行为证据。来源不适用于该字段或证据不足时，记 UNKNOWN，不得以其他来源替代。每项结论注明 DIRECT / 交叉证据 / 登记线索及已证实、已登记或 UNKNOWN 状态。三层证据不混。
5. **时间只写可核验锚点**：执行时仓库 commit、结果引入 commit、服务器时间；结束时间未核实或标注自记。

---

## 4. 结果文件格式

**结果文件 `results/task-048-054-svga.md` 必须包含：**

- §0 基线复核（快照 SHA、行表 SHA、执行时仓库 commit、原版/宿主路径与大小实测、工具链；结束时间未核实或标注自记）。
- §1 四条逐条证据表：每条写明 types 复核（ro/entry 地址是否对上设计值）、replacement 地址、函数长度、读 key 点（槽地址 + key 字符串）、数据流链（`isEnabled` 返回寄存器 → 条件分支 → ON/OFF 地址）、ON/OFF 行为（返回值/副作用/orig 调用形态 + 调用点）、orig 槽与安装点、响应链检查有无（helper 地址/调用点/比对字符串，或已排查范围）、分级与缺口。
- §2 SVGA 条件 vs 无条件裁决依据：逐条对照 Enhancer 条件契约（HeIsNoChatBigEmojiEnabled + 响应链）与 fkj 无条件 return 在原版里的证据；给出每条「以哪个为准」的结论与证据等级；若原版行为与两者都不同，如实写原版实际行为，不得强行归入任一参照。
- §3 #97 单独结论：安装点定位结果、行为、门控 key、分级；Enhancer 无此条的对照说明。
- §4 统计：四条分级汇总（CLOSED / PARTIAL / UNKNOWN 各几条）；四条中可列候选的有几条（候选判定按 P2 §3，三要素 + types 须落在本条自身；间接门控不得列候选）。
- §5 未闭合项清单：四条的缺口逐项列明；11 条 origImp=0 未解阻；E-C14 未闭合；其余 22 条 splash、其余 Purify 表项保持原分级；全部条目「静态判定，未运行时核验」。
- §6 HANDOFF §1 记录（见 §6，逐字填入实际 SHA/commit 后由 Minis 或父侧补记）。

---

## 5. 交付物与验收

**决定性验证问题（本轮验收只认这六问，缺一不可）：**

1. 四条 types 是否逐条取自宿主 `Blued` class_ro（ro/entry 地址齐全），与设计值逐项对照？（types 未知须标 UNKNOWN，不得猜。）
2. 四条 orig 槽与安装点是否逐条取自原版安装器登记表（replacement 地址、orig 槽、安装调用点齐全）？设计表 origImp 栏的含义是否已定性（replacement 还是 orig IMP）？
3. 四条门控 key 链是否逐条闭合（读 key 点槽地址 + key 字符串、`isEnabled` 返回寄存器、条件分支、ON/OFF 两路地址）？与 `purify_svg_ad` 的关系是否逐条写明（直读 / 间接门控 / 无关 / 未找到）？日志闸门是否已排除？
4. SVGA 条件 vs 无条件裁决依据是否逐条成立：响应链检查（`nextResponder` + `object_getClass`/`class_getName`/`strncmp` 比对 `BDMessageViewController`/`PrivateChatViewController`）在原版里有无逐条确认？每条「以 Enhancer 条件版 / fkj 无条件版 / 原版自有行为为准」的结论是否有地址级证据？本问的 Enhancer 条件契约与 fkj 无条件行为对照仅适用于 #119–121。#97 不适用该对照；只按原版 replacement 证据给出行为结论。若 #97 原版函数中实际出现响应链检查，可记录其存在，但不得据此套用 Enhancer 契约。
5. #97 `BDMineSVGAFloatView initWithFrame:` 的安装点是否已定位？其行为与门控 key 是否以原版反汇编为准（未用 Enhancer 契约推断）？`initWithFrame:` 的返回值形态是否写明？
6. 四条分级（CLOSED / PARTIAL / UNKNOWN）是否按 §2 标准逐条给分级与缺口？间接门控是否最高 PARTIAL 且未列候选？「未找到」是否满足四项诚实收敛条件且未写成全局不存在？

---

## 6. HANDOFF §1 正式记录（逐字措辞，SHA/commit 以实际推送回填）

> 证据轮（2026-12-05，依据本轮结果 `results/task-048-054-svga.md`，内容 SHA-256 与结果引入 commit **以 HANDOFF §1 补记与本轮提交报告为准**——本文件不能自引用自身内容哈希，故此处不写自身 SHA）：054-SVGA 已完成对 SVGA 四条 #119、#120、#121、#97 的只读证据调查。各条证据字段、分级 CLOSED / PARTIAL / UNKNOWN、候选数量及未闭合项以本轮结果 §1–§5 为准；不得将调查完成等同于证据闭合。11 条 origImp=0 未解阻；E-C14 未闭合；其余 Purify 表项保持原分级；全部结论为静态判定，未运行时核验。本轮只读，未接线、未编包。后续是否批量接线，须依据本轮结果及事后审查裁决另行确定；若四条中有 UNKNOWN 或不满足候选标准，不得因本轮完成就自动纳入接线。

---

## 7. GPT 审查裁决填空区（REV1 时由父侧填入，不由执行者填写）

GPT 审查（2026-12-05 15:38，会话 16）：**「需修改」**。六问裁决：Q1 范围方案可执行；Q2 四条证据要求方案可执行；Q3 §2 分级标准方案可执行；Q4 §3.4 需修改（全局来源优先级改为按字段指定来源）；Q5 §5 需修改（§6 预写「已闭合」与验收预设结果冲突）；Q6 需修改（§6 预设结论 + 条件/无条件对照仅适用于 #119–121）。三项补正（① §6 改结果中性表述、去「下一轮批量接线」自动授权；② §3.4 改按字段指定来源；③ §5 第 4 问限定 #119–121，#97 单独处理）已落实入本 REV1。GPT：修改后可直接复审，无需重写任务书；本轮允许四条全部 UNKNOWN、无新增候选，仍为有效证据轮，不得为「闭合」降低分级标准。

---

## 8. revision

task_id: 048 · task_revision: 054-SVGA
