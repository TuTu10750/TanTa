# 任务 048-C — C 阶段功能接线设计（只读调查）

- task_id: 048 · task_revision: 048-C · 类型：只读设计（不改代码、不编译、不产包）
- 前置：048 面板结构已完成（R2 实施 -53，2026-12-04 20:35；R2-FIX1 -54，2026-12-04 21:20，Arue 真机测试中）；048-S 设计 01–07 已封存；本轮是 07 建议的实施拆分第 ② 项「功能接线（C）」的设计基线
- 执行：沙盒 sg-sgp03 · 不产试包
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到
- 修订：REV1（GPT 会话 12 审查「需修改」后修订，6 项全改）

---

## 0. 第 0 步：基线复核（只读；发现漂移先报告再继续）

本轮不改代码，但以下基线事实是 P0–P3 的出发点。执行前先在沙盒当前源码上逐项复核，与下表不符的记漂移并写进结果报告 §0，不得按旧数继续做表：

| 基线项 | 值（Muse 2026-12-04 21:46 核对） | 核对方法 |
|---|---|---|
| 模块 hook 登记表 | 11 个模块文件，共 605 条登记；AntiRecall 119 条（119 条均有真实 replacement + 安装调用），其余 10 模块 486 条全部 replacement=NULL 骨架 | 数 `Modules/Hush*.m` 的 `kHush*Hooks[]` 条目与 `HushPatch hookClass` 调用 |
| AntiRecall 读 key | 只读 5 个 key，共 26 处 `isEnabled:` 调用：switch_anti_recall（12）、switch_screenshot（7）、switch_flash_photo（4）、switch_regret_auto（2）、switch_flash_text（1） | grep `isEnabled:@"` |
| 其余 10 模块读 key | 0 处；无任何 `isEnabled:` / `setEnabled:` 引用 | 同上 |
| Tweak.x 安装器 | 11 个安装器中只有 AntiRecall + AntiRecallSnapshot 启用；其余 10 个被注释（`// 临时禁用，二分定位`） | 读 `Tweak.x` 的 `%ctor` |
| 非模块消费者 | `HushFloatBall.m:98` 读 `float_ball`（DIRECT）；`switch_watermark` 在工程内只有 key 定义 + 默认值 + 面板行，**无任何消费者** | grep 全工程 |
| 保存闸门桩 | AntiRecall 内 `BDPhotoBrowserBasicCell album_ban_save / feed_pic_ban_save` 的 replacement 存在但是**透传桩**（只打日志 + 调 orig，不读 switch_watermark） | 读 `Modules/HushAntiRecall.m:525–539` |
| hook 清单对账 | manifest.json 613 条；模块表合计 605 条（差 8 条）；hooks_final.json 619 条（差 6 条）；三方未对齐 | 数三个来源的条目 |
| origImp=0 | 61 条登记无原始 IMP 地址：Nearby 7 条、Privacy 26 条、Purify 11 条、AntiRecall 17 条 | 数 `, 0 },` |
| 配置 key 总数 | HushKeys.m 176 个常量；HushDefaults.inc 注册 136 项；p1-key-mapping.md 覆盖 116 项；面板开关 109 项 | 数文件 |
| 面板开关基数（组） | 净化中心 36 / 聊天增强 16 / 隐私与特权 26 / 定位与追踪 7 / 自动化与筛选 5 / 视奸与访问 4 / 照片与相册 5 / 入口与手势 3 / 风控与设备 7 = 109 | R1 原版主面板 9 组 109 开关；各组一致率分母（13/16、35/36、19/26、4/7、5/5、4/4、5/5、1/3、6/7） |
| 面板行表（R2-FIX1 后） | 142 行 = SwitchRow 109（全部有 key）/ ActionRow 29 / SelectorRow 2 / InfoRow 2 | 以沙盒当前 `HushSettingsRows.inc` 为准复核 |

---

## 1. P0 — 消费者全 inventory（109 开关逐项核对）

### 1.1 先做三方对账（inventory 的前置表，不得跳过）

109（面板开关）/ 116（p1 key）/ 136（配置注册）三数来源不同，先对账再逐项：

1. 以沙盒当前 `HushSettingsRows.inc` 为准，取出 `type==SwitchRow && keybound` 的全部 109 个 key，与 §0 的组基数表逐组复核；组数对不上的先报告差数，不得强行凑平。
2. 列出 p1-key-mapping.md 有 key 但面板无开关行的 key（逐项注明：非开关配置值 / 未建 UI / 其他），以及面板有开关行但 p1 未匹配 / 候选的 key。
3. 列出 136 项配置注册中 p1 未覆盖的 20 项 key（注明每项的面板归属或未归属状态；`purify_*` 子项是重点）。
4. 对账结果写成一张表：136 = 109 面板开关 + A（非开关面板行 key）+ B（p1 未覆盖）+ C（其他，逐项列出）；A/B/C 每一项都要有 key 名，不得只给数字。

### 1.2 消费者状态定义（全表统一用这六档，不得自造第七档）

| 状态 | 判定标准 |
|---|---|
| 有实现 | 模块内存在 replacement，且其中 `isEnabled:` 读该 key；须贴文件 + 行号 + 读值代码片段 |
| 骨架 NULL | hook 表有对应宿主方法条目但 replacement 为 NULL（安装循环内 `(void)` 占位），且模块内无 `isEnabled:` 读该 key |
| 透传桩 | replacement 存在但只打日志 + 调 orig，不读 key（现仅 AntiRecall 的 album_ban_save / feed_pic_ban_save 两处）；**不算有实现**，单独列 |
| 阻塞（049） | 消费者状态按上三档照常记，另加阻塞标记：该 key 在 `kHushNeedsActivationKeys` 内且当前 `isActivated=NO`，实施需等 049（本轮不绕门禁、不改 License 语义） |
| 未知 | 模块表、原版 xref、面板行三源都无法确认消费者 |
| 无消费者 | 三源查遍确认无（须写清查过的范围；例：switch_watermark 在工程内无消费者） |

### 1.3 key→模块归属规则（按顺序适用；满足上一条即停，不得凭语义猜）

**证据等级定义（收紧版，REV1）：**
- **DIRECT**：某模块 replacement 实际读该 key（`isEnabled:`），且调用链与功能对应。仅此一档可作为接线依据。
- **CORROBORATED**：hook 表、类方法、调用链及功能证据四者相互印证，缺一不可；四者中任一缺失或冲突 → 降级，不得标 CORROBORATED。
- **CANDIDATE**：仅有单项弱证据（hook 表列入、组名对应、语义相近等），未达 CORROBORATED 标准；仅作候选，不得作为接线依据。
- **UNKNOWN**：证据不足或存在冲突。

**适用规则：**
1. 某 key 已在某模块 replacement 中被 `isEnabled:` 读取，且调用链与功能对应 → 归属该模块（DIRECT）。现仅 AntiRecall 5 key + FloatBall 的 float_ball。
2. 某 key 的行为宿主类 / 方法已列入某模块 hook 表 → 候选归属该模块（CANDIDATE）；须 hook 表、类方法、调用链及功能证据四者相互印证才升 CORROBORATED；四者印证后且 replacement 实际读 key 才升 DIRECT；多模块都列入则记冲突 UNKNOWN。
3. 面板组与模块名对应（净化中心→Purify、照片与相册→Gallery、定位与追踪→Location 等）→ 仅能定为 CANDIDATE，**不得升级为 CORROBORATED，不得作为接线依据**。
4. 其余（组内拆分、多模块候选）→ UNKNOWN，列入 P3 缺口，不得凭语义猜归属。
5. **无 DIRECT 或充分 CORROBORATED 证据的 key，不得直接指定模块并接线**；此类 key 只能进入 P3 缺口，待决定性证据补齐后再定归属。

**6 组横跨 2–3 模块的情况（独立缺口，见 E-C04）**：隐私与特权、风控与设备、定位与追踪、自动化与筛选、视奸与访问、入口与手势 6 组，每组逐 key 记录：key 名称及来源、当前已知消费者、候选模块、证据等级、尚缺的决定性证据、是否允许进入后续实施。

### 1.4 分表（11 个模块 + 非模块消费者，共 12 张表）

每张分表逐 key 一行，列：key | 面板组 / 行标题（以当前行表为准）| 消费者状态（§1.2 六档）| 消费者 hook（宿主类 / 方法 / origImp，有则填，无则填 —）| 证据等级 | 备注（含 049 阻塞标记、冻结标记）。

归属首轮假设（**待核验**，Minis 须按 §1.3 规则逐 key 验证或推翻，不得直接当结论抄进表；**凡仅凭组名对应的归属一律降为 CANDIDATE 并标注，不得作为接线依据**）：

| 模块 | 首轮假设归属 | 组开关数 | 已知消费者状态 | 归属证据等级（REV1） |
|---|---|---|---|---|
| HushAntiRecall | 聊天增强 16 开关 | 16 | 5 key 有实现；其余 11 key 未知；模块整体 -47 冻结 | 5 key DIRECT；其余 11 key 归属 CANDIDATE（仅凭组名对应），不得接线 |
| HushPurify | 净化中心 36 开关 | 36 | 260 条 hook 全 NULL | CANDIDATE（仅凭组名对应），不得接线 |
| HushPrivacy | 隐私与特权中部分 + 风控与设备中部分（指纹 / 越狱 / Bugly / 上报类） | 待分 | 50 条 hook 全 NULL；26 条 origImp=0 | CANDIDATE / UNKNOWN（组内拆分无证据，见 E-C04），不得接线 |
| HushUnlock | 隐私与特权中部分（会员 / 特权判定类）+ 选址面板（BDShadowPrivilegeController） | 待分 | 15 条 hook 全 NULL | CANDIDATE / UNKNOWN（见 E-C04），不得接线 |
| HushStalk | 视奸与访问中部分 + 隐私与特权中部分（资料字段类） | 待分 | 43 条 hook 全 NULL | CANDIDATE / UNKNOWN（见 E-C04），不得接线 |
| HushSpy | 视奸与访问中部分 + 自动化与筛选中的访客分析 | 待分 | 11 条 hook 全 NULL；**阶段图无 Spy 的阶段编号，须在 P2 定归属** | CANDIDATE / UNKNOWN（见 E-C04 / E-C08），不得接线 |
| HushNearby | 自动化与筛选中部分 + 身边列表类 | 待分 | 54 条 hook 全 NULL；7 条 origImp=0 | CANDIDATE / UNKNOWN（见 E-C04），不得接线 |
| HushLocation | 定位与追踪 7 开关 | 7 | 25 条 hook 全 NULL；4 开关阻塞（049） | CANDIDATE（仅凭组名对应），不得接线 |
| HushGallery | 照片与相册 5 开关 + switch_watermark 保存闸门 | 5+闸门 | 20 条 hook 全 NULL；保存闸门桩在 AntiRecall 内（归属待定，见 §4） | CANDIDATE（仅凭组名对应；闸门归属见 E-C06），不得接线 |
| HushBackup | 聊天增强备份 3 个 ActionRow（非开关，无 key） | 0 开关 | 0 条 hook 登记；操作本体未设计 | 不适用（非开关行；操作本体见 E-C10） |
| HushRisk | 风控与设备中部分（设备检测类） | 待分 | 8 条 hook 全 NULL | CANDIDATE / UNKNOWN（见 E-C04 / E-C11），不得接线 |
| 非模块 | HushFloatBall 读 float_ball（有实现）；入口与手势其余行待分 | 3 | float_ball 有实现；ball_icon / longpress_nearby 走 SelectorRow（§2.3） | float_ball DIRECT；其余 CANDIDATE / UNKNOWN（见 E-C04） |

分表汇总行：每模块统计 开关数 / 有实现 / 骨架 NULL / 透传桩 / 未知 / 无消费者 / 阻塞（049）。汇总须与 109 开关总数勾稽：各模块开关数之和 = 109；差数写明去向（未归属 key 逐项列入 P3）。

### 1.5 清单对账子项（逐条差异表）

1. 生成**逐条差异表**，三方清单（manifest.json 613 条 / 模块表 605 条 / hooks_final.json 619 条）逐条比对，表列：Hook 标识（class + selector + types）| 来源清单 | 模块归属 | 原始 IMP | 差异类型（仅 manifest 有 / 仅模块表有 / 仅 hooks_final 有 / 三方数量不一致 / origImp=0 / 其他）| 处理结论。8 条缺失与 6 条多出必须落在表内逐条说明（class/sel/origImp；多出条目须查清是 MSHook 点位还是重复登记），不得只给总数。
2. manifest.json / hooks_final.json 不在仓库（沙盒内也找不到）→ 记为**外部文件缺失**（对应子项 UNKNOWN 并列入 P3）；**不得用 605 条模块表反向补齐**，不得用记忆补数（文件在父侧本地 `~/workspace/bluedhush-work/manifest.json`、`hooks_final.json`，可后续补给）。
3. 61 条 origImp=0 的登记**独立逐条核验**：逐条确认是否存在可调用的原始 IMP（原版 dylib 反编译对应方法 / 运行时 method_getImplementation）；**不得假定存在可调用的原始 IMP**；核验结果逐条写入差异表（处理结论列），无法确认的标 BLOCKED_ORIG_UNKNOWN（见 §2.1 第 4 项），不得进入接线实施。

---

## 2. P1 — 接线模式设计（接线契约；C1 实施轮按此写代码）

### 2.1 开关→消费者接线契约

1. **读值点**：replacement 内每次调用时读 `[[HushConfig shared] isEnabled:@"<key>"]`；不得在安装时缓存、不得在 static 初始化时读。用户可运行时拨动；`isEnabled:` 有 flagCache，读值本身便宜。注意 `isEnabled:` 语义（HushConfig.m:117–135）：只有用户在本插件面板里改过的 key（`hush_explicit_<key>` 已置）才读持久值，其余一律回注册默认值——消费者不得绕过该语义直接读 NSUserDefaults。**读值须读当前实际生效的 key**（面板行 key 与消费者读的 key 须一致，行表改名后须同步复核）；**key 不存在时所取的默认值须有证据**（注册默认值或原版证据），无证据不得默认取 false / true；**OFF 透传不得改变原始参数或返回语义**（参数原样传、返回值原样回，不得顺带改写）；**不得因 master 开关存在默认所有子功能受其控制**（例：purify_master 的存在不等于各 purify_* 子项默认受其 gating，见 §2.3）。
2. **关→开语义**：replacement 开头先读 key；OFF 时调 orig 透传；ON 时执行插件行为（返回值伪造 / 拦截 / 改写）。行为细节以原版 replacement 反编译为准；P3 缺口处的 key 不得在设计里编行为。
3. **逐 hook 契约字段**：每个 hook 须在设计里明确：方法签名及 types；参数 / 返回值 / 副作用；OFF 是否调 orig；ON 具体行为及是否调 orig 与调用次数；orig 不存在时的处理；主线程 / 异步回调 / 对象生命周期。缺任一字段的 hook 不得进入接线实施。
4. **origImp=0 硬阻塞**：61 条 origImp=0 的登记标记 BLOCKED_ORIG_UNKNOWN，不得进入接线实施；须先按 §1.5 第 3 项逐条核验出可调用的原始 IMP，核验通过后方可解除阻塞。
5. **入口日志**：新 replacement 首行 `[HushLogger log:@"[Call] <Class>_<sel>"]`（Hook 纪律规则 1）。入口日志为 0 只查安装、不准改函数体（规则 2）。
6. **类型核对**：写 replacement 前 grep `/root/blued/objc_meta.txt` 的 types 行（规则 5）；禁止默认 `void (id, SEL, id)` 模板（2026-12-01 签名根因）。沙盒内找不到 objc_meta.txt 的，对应 replacement 的类型核对记 UNKNOWN 列入 P3。
7. **一方法一套钩子**：同一 selector 只装一套；新行为并进已有 replacement（规则 3）。`HushPatch` 按 class+selector 去重，二次安装静默失效（规则 6，2026-12-01 已证实）——实施轮安装前后须用 `method_getImplementation` 核对 IMP。
8. **同一修法最多两轮；两轮真机零进展换思路**（规则 4、8；Arue 2026-12-02 铁律）。
9. **编译**：Theos，`make package DEBUG=0 -j1`，arm64，iPhoneOS16.5.sdk（实施轮才用；本轮不编译）。

### 2.2 安装器追溯（只读；恢复是后续实施前置，C 阶段不得恢复）

Tweak.x 内 10 个安装器现被注释禁用（`// 临时禁用，二分定位`）。**048-C 只做只读追溯，不恢复安装器；C 阶段不得修改 Tweak.x、不得恢复安装器、不得编译。**

1. **只读追溯**：查禁用原因（git 历史 / 任务记录，确认是哪一轮、为定位什么问题禁用的）、相关提交、日志、已知故障；查不到记 UNKNOWN，不得推测。追溯结果写入结果报告，作为后续恢复的输入。
2. **后续恢复是实施前置（不在 C 阶段执行）**：后续模块实施前，单独完成安装器恢复验证——一次只启用一个模块的安装器，记录入口日志、初始化及回归结果，确认无回归后再启用下一个；一次全开不准；**某模块恢复失败只停该模块**，其余模块继续。恢复前该模块内须先补齐 entry 日志（规则 1）；恢复后首要验收是 entry 日志出现（规则 7：测的是日志不是功能）。
3. 恢复顺序与 P2 规划顺序一致（§3.2）；恢复验证的通过标准与责任归属由后续实施轮任务书定，C 设计不替实施轮背书。

### 2.3 ActionRow / SelectorRow / InfoRow 接线模式

- **独立契约**：ActionRow / SelectorRow / InfoRow 三类行须分别输出独立契约（操作本体 / 读写 key / 展示来源、触发条件、副作用、失败处理），**不得仅凭 UI 类型推导功能消费者**——行类型只说明交互形式，不说明功能由谁实现；消费者须有 hook 表 / 原版证据支撑，无证据的记 UNKNOWN 列入 P3。
- **ActionRow（29 行）**：操作本体是独立函数 / 控制器（备份 / 还原 / 管理、设备检测面板、选址面板容器、名单页、历史闪照闪文转换、相册导入导出），不走 `isEnabled:`；点击先记日志再执行业务；无功能时保持占位提示、零副作用（R2-FIX1 P1-7 约束延续）。需宿主数据 / DB 的操作（备份聊天库、还原、闪照转换）须先定数据源与副作用边界（写坏库不可逆），设计里写清、实施轮再实现。
- **SelectorRow（2 行）与数值 / 枚举 key**：`regret_auto_read_delay`（已读后延迟秒数）、`longpress_nearby`（三值枚举 {menu, sheet, stalk} 已闭合，终值 stalk）、`ball_icon`（悬浮球样式）、`stalk_name_color`（昵称颜色）走 `stringForKey:` / `setString:`（HushConfig 已有）；面板选择器只读写，不触发 hook。跳过显示方式（独立非开关选择器，两值隐藏用户 / 仅划线已观测，Key 未观测）不建新 key，不并入 switch_skip_list。
- **InfoRow（2 行）**：只读展示（授权行、日志等级当前值），不接线。
- **purify_master 主开关模式（设计问题，须给方案，不得默认）**：现状是净化中心总开关（23 项子项，副标题原文已恢复）；23 项子项各有自己的 `purify_*` key；总开关与子项的 gating 关系在原版未证实（R1 保留项：23 项清单粗算得 24，差 1 待证实）。设计须回答：消费者读子项 key 时是否同时读 purify_master？或在 `isEnabled:` 层面对 purify_master 做短路？——两种方案的利弊与原版证据要求；无证据时不得默认其中一种写进 C1；列为 P3 缺口，C1 实施 purify 子项时以子项 key 为准、总开关只做 UI 状态（或反之，须 GPT 裁决后定）；两种方案均不得默认总开关存在即子项受其控制，须有原版证据支撑。

### 2.4 互斥与门禁（接线契约的约束条件，不在本轮改）

- 互斥组（`HushKeyHasExclusivePeer` / `HushExclusivePeerGroup`，5 组）：消费者不得各读各的 key 自行其是；面板层 `switchChanged` 已执行开一关多，接线设计须写明每组互斥 key 的消费者是否需要互斥感知（例：位置追踪 / 物理追踪 / 快速定位三者的后台解算是否互斥）。
- 激活门禁（`HushKeyNeedsActivation`，7 键；当前 `isActivated=NO`）：6 个开关（switch_device_fake、switch_device_empty、switch_virtual_location、switch_track、switch_physical_track、switch_track_instant）拨动即被门禁回退（R2-FIX1 已定位 L3）。接线设计只登记阻塞状态，不设计绕过；门禁解除属 049。

---

## 3. P2 — 实施优先级（按模块排实施顺序）

### 3.1 排序原则

1. 消费者明确 + 可真机验证的先；2. 不依赖 049 / 051 的先；3. hook 表条目少、行为单一的模块先（风险低、易回归）；4. 冻结（-47）与依赖项排后；5. 发现前置阻塞须记录并调整，不得机械按序推进。

### 3.2 首轮排序建议（仅规划顺序，不能认定为已证实的技术依赖顺序；Minis 须逐项写排序依据；GPT 可调整顺序，但须有依据）

| 序 | 阶段 | 模块 | 开关数 | hook 条目 | 依赖 / 阻塞 | 真机可验证性 | 排序依据（须逐项记录：功能依赖 / 已有消费者及 hook 覆盖率 / 运行时安装器状态 / orig IMP 完整性 / key 归属确定性 / 真机验证难度及风险） |
|---|---|---|---|---|---|---|---|
| 1 | 050 | Gallery | 5 + 保存闸门 | 20 | 保存闸门归属待定（E-C06）；其余无依赖 | 高：隐私相册解锁、原图保存可直接看 | 功能依赖：无；已有消费者：保存闸门桩 1 处（透传，不算实现）；hook 覆盖率：20 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE（仅凭组名对应）；真机难度：低 |
| 2 | 054 | Purify | 36 | 260 | purify_master 语义缺口（§2.3）；量大，分批 | 高：广告 / 入口消失可直接看 | 功能依赖：无；已有消费者：0；hook 覆盖率：260 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE；真机难度：中（量大，分批） |
| 3 | 056 | Privacy | 待分 | 50 | **049 门禁阻塞 2 开关**（switch_device_fake、switch_device_empty）；26 条 origImp=0（BLOCKED_ORIG_UNKNOWN）；与 058 Risk 归属重叠，须先拆分（E-C11） | 高：指纹拦截、越狱绕过可测 | 功能依赖：049（2 开关）；已有消费者：0；hook 覆盖率：50 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：26 条缺失；归属确定性：CANDIDATE / UNKNOWN；真机难度：中 |
| 4 | 055 | Unlock | 待分 | 15 | 无 | 高：会员判定可直接看 | 功能依赖：无；已有消费者：0；hook 覆盖率：15 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE / UNKNOWN；真机难度：低 |
| 5 | 052 | Stalk + Spy | 待分 | 43 + 11 | **Spy 无阶段编号，须先定归属（并入 052 或单独立阶段，E-C08）** | 中：视奸名单、访客记录可测 | 功能依赖：无；已有消费者：0；hook 覆盖率：54 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE / UNKNOWN；真机难度：中 |
| 6 | 053 | Nearby | 待分 | 54 | 7 条 origImp=0（BLOCKED_ORIG_UNKNOWN）；**不得擅自实现定位本体（属 051）** | 中：身边列表字段可测 | 功能依赖：051（定位本体）；已有消费者：0；hook 覆盖率：54 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：7 条缺失；归属确定性：CANDIDATE / UNKNOWN；真机难度：中 |
| 7 | 057 | Backup | 0 开关，3 个 ActionRow | 0 | **当前登记为 0 条 hook，不能默认存在可直接接线的 hook**；须先从原版反编译确认操作本体（E-C10）；DB 写操作须先定副作用边界 | 低：须备库演练，不可在主力库上试 | 功能依赖：无；已有消费者：0；hook 覆盖率：0 条登记；安装器：无（未登记）；orig IMP：不适用；归属确定性：UNKNOWN（操作本体未定）；真机难度：高（DB 写操作风险） |
| 8 | 058 | Risk | 待分 | 8 | 与 Privacy 的风控 hook 有重叠，**实施前须先完成归属拆分（E-C11），否则不得实施** | 中：设备检测面板可测 | 功能依赖：056 Privacy 归属拆分；已有消费者：0；hook 覆盖率：8 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE / UNKNOWN；真机难度：中 |
| — | 049 | License | — | — | **前置依赖**：阻塞 056 Privacy 的 2 开关（switch_device_fake、switch_device_empty）与 051 Location 的 4 开关（switch_virtual_location、switch_track、switch_physical_track、switch_track_instant）；C 设计不设计 049 本体（见 E-C17） | — | 功能依赖：—；已有消费者：门禁集合 kHushNeedsActivationKeys；其余见 E-C17 |
| — | 051 | Location | 7 | 25 | **功能本体属 051**：虚拟定位机制（CLLocationManager 覆盖方式）不在 C 设计；C 只做 inventory + 标依赖；4 开关阻塞（049）；053 Nearby 不得擅自实现定位本体 | — | 功能依赖：049（4 开关）；已有消费者：0；hook 覆盖率：25 条全 NULL；安装器：禁用，待后续恢复验证；orig IMP：完整；归属确定性：CANDIDATE；真机难度：高（定位本体未设计，见 E-C12） |
| — | — | AntiRecall 剩余 11 聊天开关 | 11 | — | **-47 冻结**：5 个已有消费者除外（C1 可回归验证）；其余 11 个只做 inventory 与冻结标注，不设计 replacement 改动 | — | 功能依赖：-47 解冻；已有消费者：5 key DIRECT；hook 覆盖率：119 条均有 replacement；安装器：启用中；orig IMP：17 条缺失；归属确定性：5 key DIRECT，其余 CANDIDATE / UNKNOWN；真机难度：—（冻结） |

**推进规则**：发现前置阻塞须记录并调整，不得机械按序推进；排序依据缺失的模块不得进入实施；本表顺序只是规划顺序，不能认定为已证实的技术依赖顺序。

### 3.3 049 License 在其中的位置

049 是 6 个门禁开关的前置依赖，不是 C 阶段的实施项：C 设计只登记这 6 个开关的消费者状态与阻塞标记；049 完成后这 6 个开关无需改门禁即可通过（R2-FIX1 结论）。若 049 先行完成，P2 排序不变（Gallery / Purify 仍在前），只解除这 6 个开关的阻塞标记。**049 阻塞的模块**：056 Privacy（2 开关：switch_device_fake、switch_device_empty）与 051 Location（4 开关：switch_virtual_location、switch_track、switch_physical_track、switch_track_instant）；其余模块不受 049 阻塞（见 E-C17）。

---

## 4. P3 — 证据缺口（每个缺口编号 E-C01 起；缺证据的功能不得在实施轮凭空编实现）

每项缺口写：缺什么 / 为什么缺 / 补证据的方法 / 阻塞哪个实施项。以下为已知的缺口起点（Minis 须补齐，不止这几项）。

**覆盖确认（REV1）**：以下 7 项必须被 E-C01–E-C18 覆盖，未纳入的补充为新缺口或并入现有缺口：① 安装器禁用原因与恢复条件（E-C03）；② 61 条 origImp=0 的处理分类（E-C02）；③ 486 条 NULL replacement 的行为契约（E-C14）；④ hook types 与方法签名核验（E-C15）；⑤ 模块优先级的依赖证据（E-C16）；⑥ 049 门禁与模块实施的阻塞关系（E-C17）；⑦ 真机测试与验收责任（E-C18）——C 阶段只交设计，不得将静态设计通过等同于功能实现通过。

| 编号 | 缺口 | 补证方法 | 阻塞 |
|---|---|---|---|
| E-C01 | hook 清单三方对不上：manifest 613 vs 模块表 605（差 8 条）vs hooks_final 619（差 6 条） | §1.5 逐条比对；manifest 不在仓库时先记 UNKNOWN | 全部模块的 inventory 完整性 |
| E-C02 | 61 条 origImp=0 登记无原始 IMP 地址；处理分类未定 | 原版 dylib 反编译对应方法 / 运行时 method_getImplementation 逐条核验；处理分类：BLOCKED_ORIG_UNKNOWN（硬阻塞，不得接线）/ 已核验可调用 / 无法确认（续列缺口）；不得假定存在可调用的原始 IMP | 对应 hook 的 C1 实施 |
| E-C03 | Tweak.x 禁用 10 个安装器的原因与恢复条件未记录 | 查 git 历史 / 任务记录、相关提交、日志、已知故障；查不到记 UNKNOWN，不得推测；恢复条件：逐个启用 + 入口日志 + 初始化 + 回归结果（后续实施前置，见 §2.2；C 阶段不得恢复） | 安装器追溯（只读）与后续恢复前置 |
| E-C04 | 6 个组横跨 2–3 个模块，key→模块归属无原版 xref 证据（隐私与特权、风控与设备、定位与追踪、自动化与筛选、视奸与访问、入口与手势）；每组为独立缺口 | 原版 dylib 内 key 全局槽位 xref（048-IMG-D 方法：找读该 key 的 getter / hook 替换函数）+ 宿主调用链；每组逐 key 记录：key 名称及来源、当前已知消费者、候选模块、证据等级、尚缺的决定性证据、是否允许进入后续实施 | 对应模块的实施；无 DIRECT 或充分 CORROBORATED 证据的 key 不得直接指定模块并接线 |
| E-C05 | purify_master 与 23 项子项的 gating 关系未证实；23 项清单粗算得 24，差 1 待证实 | 原版运行时证据（拨总开关看子项行为）/ 原版 dylib 内 purify_master 读点 | 054 Purify 实施 |
| E-C06 | 保存闸门归属未定：switch_watermark 的消费者是 BDPhotoBrowserBasicCell album_ban_save / feed_pic_ban_save（桩在 AntiRecall 内）+ BDGlobalConfig is_open_pic_ban_save（Purify 表内，NULL）；桩不读 key | 048-IMG-C/D 已有原版证据（getter 读 switch_watermark，12 处引用）；设计须定归属模块（Gallery 050 或 Purify 054）并写理由 | 050 Gallery C1 |
| E-C07 | switch_image_save_menu 保持 OPEN：原版存在 + 注册默认 false，__text 内无消费者（048-IMG-C/D 已裁决） | 不再开静态轮次；保存链运行时行为待真机验证 | 不阻塞 C；C1 不得为其写消费者 |
| E-C08 | Spy 无阶段编号；视奸与访问组在 Stalk / Spy 之间的拆分无证据 | 原版访客类 hook 的 key 归属（§1.3 规则 2） | 052 实施范围 |
| E-C09 | AntiRecall 剩余 11 个聊天开关的消费者未知（switch_msg_heal、switch_deleted_mark 据 hook-discipline 技能记载 defined but never read，须复核，不得直接抄结论当 DIRECT） | 原版 dylib 内 key 读点 xref；-47 解冻后才实施 | 聊天增强剩余 11 开关 |
| E-C10 | Backup 模块 0 条 hook 登记：备份 / 还原 / 管理三个 ActionRow 的操作本体在原版如何实现（DB 文件操作？）无 hook 表 | 原版 dylib 内备份相关函数反编译 + 宿主 DB 路径确认 | 057 Backup 实施 |
| E-C11 | Risk 与 Privacy 的风控 hook 重叠：BDFingerprintManager / BDJailbreakChecker / Bugly / SmAntiFraud 在 Privacy 表内，DLRiskInfo / DLRiskAppChecker 在 Risk 表内；风控与设备 7 开关分属未定 | 原版 key→代码 xref（§1.3 规则 2） | 058 Risk 与 056 Privacy 的划界 |
| E-C12 | 虚拟定位机制本体（CLLocationManager / BDLocationService 覆盖方式）未设计 | 属 051，不在本轮设计；C 只标依赖 | 051 Location |
| E-C13 | 136 / 116 / 109 三方对账差数（§1.1） | §1.1 方法 | inventory 完整性 |
| E-C14 | 486 条 NULL replacement 的行为契约未定（10 个模块全 NULL，无 isEnabled: 读 key） | 每条 NULL replacement 按 §2.1 第 3 项输出契约（方法签名及 types、参数 / 返回值 / 副作用、OFF 是否调 orig、ON 具体行为及是否调 orig 与调用次数、orig 不存在时处理、主线程 / 异步回调 / 对象生命周期）；无契约不得接线 | 对应模块的 C1 实施 |
| E-C15 | hook types 与方法签名核验未完成 | 逐条 grep `/root/blued/objc_meta.txt` types 行；沙盒内无 objc_meta.txt 的记 UNKNOWN；禁止默认 `void (id, SEL, id)` 模板 | 对应 hook 的 replacement 编写 |
| E-C16 | 模块优先级的依赖证据未记录（§3.2 顺序只是规划顺序，非已证实技术依赖顺序） | 每模块按 §3.2 逐项记录排序依据：功能依赖、已有消费者及 hook 覆盖率、运行时安装器状态、orig IMP 完整性、key 归属确定性、真机验证难度及风险；发现前置阻塞须记录并调整 | P2 排序的实施准入 |
| E-C17 | 049 门禁与模块实施的阻塞关系未成表 | 登记 6 个门禁开关分属模块（056 Privacy 2 个、051 Location 4 个）及解除条件（049 完成）；C 设计不设计 049 本体 | 6 个门禁开关的实施 |
| E-C18 | 真机测试与验收责任未定（C 阶段只交设计） | 后续实施轮任务书定验收标准、真机验证方法与责任人；不得将静态设计通过等同于功能实现通过 | C1 及后续实施轮的验收 |

---

## 5. 交付物

只产一个文件：`results/task-048-c-design.md`（新建，不原位改写已有文件）。结构：

0. 前置与基线（§0 复核结果 + 漂移记录）
1. 三方对账（§1.1 表）
2. 消费者 inventory（§1.4 十二张分表 + 汇总勾稽）
3. 清单对账（§1.5：逐条差异表 + 61 条 origImp=0 逐条核验）
4. 接线契约（§2.1–2.4：开关逐 hook 契约 / ActionRow / SelectorRow / InfoRow 独立契约 / purify_master 方案 / 安装器追溯（只读）+ 后续恢复前置条件）
5. 实施优先级（§3.2 排序表 + 逐项排序依据 + 规划顺序声明 + 049/051 位置）
6. 证据缺口清单（§4 编号表 E-C01–E-C18 + 7 项覆盖确认）
7. 下一实施轮 048-C1 范围建议（建议：050 Gallery——照片与相册组全部开关 + switch_watermark 保存闸门 + 该模块安装器恢复验证（C1 前置，逐个启用并记录）；须写清 C1 的验收标准与真机验证方法）
8. 边界与冻结确认（AntiRecall 零改动、R1 基线、门禁、image_save_menu OPEN、P2/051 只标依赖）

报告内每个结论标证据等级；UNKNOWN 不得写成肯定句；不得出现无来源的数字。

---

## 6. 不做（边界）

- 不改代码、不编译、不产包、不出试包号。
- 不修改 Tweak.x、不恢复安装器（只读追溯，见 §2.2）。
- 无 DIRECT 或充分 CORROBORATED 证据的 key 不得直接指定模块并接线（见 §1.3 第 5 项）。
- 61 条 origImp=0（BLOCKED_ORIG_UNKNOWN）不得进入接线实施（见 §2.1 第 4 项）。
- AntiRecall 三文件零改动（-47 冻结）；涉 AntiRecall 的 11 个聊天开关只做 inventory 与冻结标注。
- 不改 R1 冻结基线（mapping、108 闭合、switch_image_save_menu OPEN 状态）。
- 不绕授权门禁、不碰 License 语义、不改 `HushKeyNeedsActivation` / `isActivated`。
- 不碰 P2 快滚（需新增 hook，未授权）、051 定位功能本体（只在设计里标依赖）。
- 不为未归属 key 新建开关行、不猜 key、不编 replacement 行为。
- 不原位改写已有结果文件；不推 GitHub（本任务只出设计稿，推送由父侧在 GPT 审查通过后执行）。

---

## 7. 验收（GPT 审查标准；设计稿须经 GPT 辩论到「方案可执行」才推）

1. **inventory 可复核**：每个结论带文件 + 行号 + 证据等级；109 开关逐项有状态，汇总与 109 勾稽；三方对账差数有去向。
2. **接线契约可执行**：C1 实施轮能直接按契约写代码（读值点、逐 hook 契约字段、origImp=0 硬阻塞、入口日志、类型核对、一方法一套、安装器追溯与后续恢复前置条件齐全，无“到时再定”）。
3. **优先级有依据**：排序表每项有排序依据（§3.2 七项）；规划顺序声明在位；049 阻塞模块、051 / -47 的位置写清；Spy 归属有结论或明确列为缺口。
4. **证据缺口明确**：缺口编号、缺什么、补证方法、阻塞项四项齐全；E-C01–E-C18 全部回应（闭合或续列，不得丢项）；§4 七项覆盖确认逐项有着落。

---

## 8. 停止规则

1. 某 key 三源无法确认消费者 → 记 UNKNOWN，不得猜归属、不得凭空编实现（其余已闭合 key 继续）。
2. 设计需要改动 R1 冻结基线（mapping、108 闭合、switch_image_save_menu 状态）→ 停下并报告，不得擅自改动。
3. 设计需要绕过授权门禁或改 License 语义 → 停下并报告（049 范围）。
4. 设计需要改动 AntiRecall 三文件（-47 冻结）→ 停下并报告；涉 AntiRecall 的 11 个聊天开关只做 inventory。
5. manifest.json / hooks_final.json / objc_meta.txt 在沙盒内找不到 → 对应子项记 UNKNOWN 并列入 P3，不得用记忆补数。
6. 109 / 116 / 136 对账对不上 → 先报告差数，不得强行凑平。
7. 若设计需要新增 hook（超出 613 清单）→ 停下并报告（P2 快滚同类：新增 hook 须单独授权）。
8. 设计将无 DIRECT 或充分 CORROBORATED 证据的 key 直接指定模块并接线 → 停下并报告（§1.3 第 5 项）。
9. 61 条 origImp=0 的登记未经逐条核验即进入接线实施 → 停下并报告（BLOCKED_ORIG_UNKNOWN 硬阻塞，§2.1 第 4 项）。

---

## 附录：材料位置

- 任务书格式与项目规则：本仓库 `bluedhush-exchange/instructions.md`（当前 R2-FIX1 版）、`bluedhush-exchange/HANDOFF.md` §1
- 面板基线：`bluedhush-exchange/results/p1-key-mapping.md`（116 行）、`bluedhush-exchange/results/048S-panel-architecture/04-key-state-mapping.md`、`07-implementation-plan.md`、`bluedhush-exchange/docs/p1-panel-labels.md`
- R2 / R2-FIX1 报告：`bluedhush-exchange/results/task-048-r2-implementation.md`、`task-048-r2-fix1.md`（r2-defaults-five-layer.csv 若仓库缺失则以沙盒内文件为准，缺失则从当前源码重算）
- 保存链原版证据：`bluedhush-exchange/results/task-048-img-c.md`、`task-048-img-d.md`
- Hook 纪律：`~/workspace/custom-skills/bluedhush-hook-discipline/SKILL.md`（父侧；沙盒内若无则按本任务书 §2.1 引用执行）
- 分析产物（父侧本地，沙盒内若无则对应子项记 UNKNOWN）：`~/workspace/bluedhush-work/manifest.json`（613 条）、`hooks_final.json`（619 条）、`hushkeys.json`（178 key）
- 沙盒内路径：工程源码（project-sync 同步）、原版 dylib `/root/bluedhush/`、宿主脱壳版 `/root/blued/`、类型编码 `/root/blued/objc_meta.txt`
