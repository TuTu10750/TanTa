# 任务 048-055-IMPL1 — 055 解锁组 DIRECT 8 行接线实施（只接 DIRECT 行）

- task_id: 048 · task_revision: 055-IMPL1-REV2 · 类型：接线实施（改代码、编译、产包；不改原版、不碰授权门禁实现）
- 只接 055-P1 的 **DIRECT 8 行**（#1/#5/#7/#10/#11/#12/#14/#15）；PARTIAL 7 行（#2/#3/#4/#6/#8/#9/#13）**不接线**，继续只计数，不写替换实现、不调 HushPatch。
- 本轮只做静态接线 + 编译产包；**不做真机测试**（真机验证并入批量设备测试，另行安排）；接线冻结在本轮审查通过后按本任务书范围解除，**仅限本任务书列出的 8 行**。

## 0. 身份核验与证据基线（全部通过方可开始；任一不符即停止）

| 项 | 基线 | 核对方式 |
|---|---|---|
| canonical（原版 dylib，唯一地址底本） | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）/ arm64；沙盒路径 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 分析文件（仅交叉参照） | 沙盒内工作副本 `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 与 canonical 相同 / arm64；缺失时记「缺失」并只用 canonical 继续，不阻塞 | 大小 + 完整 SHA-256 + 完整 LC_UUID |
| 055-P0 结果文件 | `results/task-048-055-p0.md`，11,697 B，内容 SHA-256 `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641` | 大小 + 完整 SHA-256 |
| 055-P0-CORRECTION 结果文件 | `results/task-048-055-p0-correction.md`，5,158 B，内容 SHA-256 `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整） | 大小 + 完整 SHA-256 |
| TYPES-RECOVERY 结果文件 | `results/task-048-055-host-types-recovery.md`，7,262 B，内容 SHA-256 `f689cdece6fde2f8ec5808db01c476bf273027fb08ebc3fff16e9ec5f4a21944` | 大小 + 完整 SHA-256 |
| P1 结果文件 | `results/task-048-055-p1.md`，13,125 B，内容 SHA-256 `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01` | 大小 + 完整 SHA-256 |
| P1-CORRECTION 结果文件 | `results/task-048-055-p1-correction.md`，6,883 B，内容 SHA-256 `adf9fd8cdbe1ce2fcb173017a183229ccc4dc1f49a3ec3fabd473aa94f6e3c4f` | 大小 + 完整 SHA-256 |
| P1-CORRECTION-2 结果文件 | `results/task-048-055-p1-correction-2.md`，5,514 B，内容 SHA-256 `3ef7113f40c4d931510fc6e79bf1f309c7a775d8ca8233d199137b616b575ba9` | 大小 + 完整 SHA-256 |
| 宿主 IPA | 完整绝对路径 `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 大小 + 完整 SHA-256 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；缺失或 SHA 不符时先从已核验 IPA 只读重解并复核后再开始，重解后仍不符则停止 | 大小 + 完整 SHA-256 |
| 重建工程 | 沙盒内现有的 BluedHush 重建工程目录（与 054-IMPL1/IMPL2 实施轮同一份）；先核对工程绝对路径与 `control` 当前版本号并记录；**禁止**把原版 dylib 的 `__bss` slot 地址（0x298xxx）或原版 replacement 地址（0x11xxxx/0xd7xxx/0xbaxxx）当作重建工程的地址使用——那些只是原版证据，重建工程的 orig 由本工程自己的 hook 机制（MSHookMessageEx）在运行时填入 | 记录路径 + control 版本 |
| 地址依据 | 所有原版指令地址一律以 canonical 原版 dylib 的虚拟地址（VA）为准；工具输出若为文件偏移，须明确标注「文件偏移」并换算或并列 VA，不得与虚拟地址混用 | 逐项核对 |

## 1. 接线范围与替换行为（逐行必做；只接 DIRECT 8 行）

**铁律**：先核 types 再写替换——每行替换函数的签名一律按 TYPES-RECOVERY 逐字抄录的 types 编码写，**禁止**用默认 `void(id,SEL,id)` 模板；替换函数第一行写入口日志（hook 纪律）；一个方法只装一组 hook；开关读取一律走本工程现有的 HushConfig 开关读取路径（按 key 名读），**禁止**按原版 slot 地址（0x239xxx/0x238xxx）直接读内存；orig 调用一律走本工程现有的 orig-IMP 机制（与 054-IMPL1/IMPL2 同款），**禁止**硬编码原版 slot 地址；**禁止**在替换里加授权（license）检查——原版这 15 行替换里没有任何 license 读取，授权门禁只在配置层，不在本轮替换里。

**接线表（DIRECT 8 行；key 名为重建工程读取依据，原版 slot VA 仅作交叉参照）**：

| # | 类与方法 | types（逐字） | 门控 key（名） | 替换行为（按 P1 证据） |
|---|---|---|---|---|
| 1 | BDPrivilegeService `canGotoSecondLevelViewWithPid:`（**类方法**，metaclass_ro） | `B24@0:8q16` | switch_local_vip（原版槽 0x2390d0） | switch_local_vip 开 → 返回 1（YES）；关 → 调 orig 并返回 orig 值（原版 OFF 为尾调 orig）。类方法须走类方法 hook 路径。 |
| 5 | BDShadowPrivilegeController `distanceFromLocation`（实例方法） | `d16@0:8` | switch_track（0x2390f0）+ switch_track_instant（0x239178） | **所有路径返回 orig 的 double 值**；两 key 仅门控原版的日志行（OR：任一开即写日志），返回值不受 key 影响。本轮替换 = 调 orig 并返回 orig 值（double 返回须按 types 保真）；原版的 key 门控日志行**不复制**（日志 helper 未证实，不得编造日志调用），记为已记录缺口，见 §2。 |
| 7 | BDShadowPrivilegeController `p_confirmAction`（实例方法） | `v16@0:8` | 无 key | 无门控；调 orig，返回 orig 值（void）。本轮替换 = 调 orig 后返回；原版按 orig 返回值分两支写的日志行**不复制**（同 #5，记为已记录缺口）。 |
| 10 | BDVIPPrivilegeConfigModel `is_filter_ads`（实例方法） | `q16@0:8` | purify_master（原版槽 0x238ed8；属净化组总开关，本行仍按 P1 证据接线） | purify_master 开 → 返回 1；关 → 调 orig 并返回 orig 值。 |
| 11 | BDVIPPrivilegeConfigModel `is_global_view_secretly`（实例方法） | `q16@0:8` | switch_secret_view_all（0x239030）+ switch_read_receipt（0x239028） | **OR 顺序固定**：先读 switch_secret_view_all → 开则返回 1；否则读 switch_read_receipt → 其 isEnabled 返回值 bit0≠0（即 BOOL 为真）则返回 1；否则调 orig 并返回 orig 值。 |
| 12 | BDVIPPrivilegeConfigModel `is_improve_backlist`（实例方法） | `q16@0:8` | switch_blacklist_unlock（原版槽 0x239078） | switch_blacklist_unlock 开 → 返回 1；关 → 调 orig 并返回 orig 值。 |
| 14 | BDVIPPrivilegeConfigModel `is_vip_annual_mark`（实例方法） | `q16@0:8` | switch_local_vip（原版槽 0x2390d0） | **顺序固定：先调 orig 取值 x19，再读 key**；key≠0 → 返回 max(orig,1)（`csinc x8,x19,xzr,gt` 语义：orig>1 取 orig，否则取 1）；key==0 → 返回 orig。 |
| 15 | BDVIPPrivilegeConfigModel `is_vip_mark`（实例方法） | `q16@0:8` | switch_local_vip（原版槽 0x2390d0） | 同 #14：先调 orig，再读 key；key≠0 → max(orig,1)，key==0 → orig。 |

**不接线（PARTIAL 7 行，继续只计数）**：#2/#3/#4（helper 0xe02ac 语义未解析）、#6/#8/#9（多分支未逐链闭合）、#13（两段分支语义未闭合）。这 7 行**不得**写替换实现、**不得**调 HushPatch、**不得**按猜测行为接线；结果文件须逐行记录为「未接线（PARTIAL，原因）」。

**保留限制（须写入结果文件，不得淡化）**：15 行的 orig slot 目标地址在原版均「未证实」（slot 在 `__bss`，运行时填入）；本轮接线只以 DIRECT 行的静态行为证据为依据，PARTIAL 行不得按已闭合行为接线；全部「静态判定，未运行时核验」——真机验证另行安排。

## 2. 实施、编译与验收

1. **定位接线点与文件改动范围（二选一，执行前先定）**：在重建工程内定位 055 解锁组模块的现有注册点（048-C 设计表的 15 行注册位置与 Tweak.xm 的模块安装器）。先核实模块安装器当前状态并记录：(a) 若安装器已启用——**禁止修改 Tweak.xm**，只允许改动解锁组模块文件与 `control`（版本号 +1，执行前先记录当前值）；(b) 若安装器当前被注释且必须恢复——将 Tweak.xm 明确列为允许修改文件，**限定只能改本模块安装器调用这一处**，其余内容不动。两种情况均须在结果中写明实际改动的文件清单；静态验收（§2.5）须核对 diff 仅涉及列明文件。-47 零改动。
2. **写替换**：按 §1 接线表逐行写 8 个替换函数（签名按 types 逐字，入口日志第一行，开关读取走 HushConfig，orig 调用走本工程 orig-IMP 机制）；#5/#7 的原版日志行不复制，记为已记录缺口（缺口内容：日志 helper 与日志格式未证实；不影响返回值行为）。
3. **注册**：仅 DIRECT 8 行逐一调 HushPatch 注册；PARTIAL 7 行**不得新增或调用 HushPatch、不得新增替换实现**，只允许保留工程当前已有的计数状态（不改、不动）；结果文件须逐行记录 PARTIAL 7 行的实际状态及本轮是否发生改动（应为「无改动」）。
4. **编译**：沙盒 Theos 编译，`-j1`，release 版加 `DEBUG=0`；编译失败时记录完整报错，不得改任务书降级绕过。
5. **静态验收**（逐项必做并记录）：编译产物 `.o` 中 8 个替换符号存在；8 处入口日志字符串存在；`control` 版本号已 +1；`git diff`（或等效）只涉及 §2.1 列明的文件（解锁组模块文件 + `control`，及按 §2.1(b) 允许时的 Tweak.xm 本模块安装器调用一处），无其他文件改动；记录产包 trio（.deb/.dylib/.plist）的大小与完整 SHA-256——**产包只暂存于沙盒，不推入 `builds/`**（builds/ 推送须 GPT 事后审查通过后另立 PUSH 任务书）。
6. **逐行源码行为验收**（逐项必做并记录）：逐行审查 8 个替换函数的源码并记录可审计证据（源码行号、diff 片段或其他可审计记录）：(a) 8 行替换函数的实际签名与 TYPES-RECOVERY 逐字一致；(b) 8 行替换实现逐项对照 §1 行为；(c) #11 的 OR 顺序、#14/#15 的 orig-before-key 顺序已核对；(d) #5/#7 未复制未证实日志调用；(e) 所有 orig 调用使用工程 orig-IMP 机制；(f) PARTIAL 7 行没有新增替换实现或 HushPatch；(g) 未硬编码原版 slot 地址、未新增 license 检查。编译成功、符号存在和日志字符串存在**不能替代**本项验收。
7. **真机验证准备**（只记录，不执行）：结果文件须逐行写明每行接线后真机可观测的预期（例如 #1：switch_local_vip 开时 `canGotoSecondLevelViewWithPid:` 恒返回 YES；关时恢复宿主行为；#14/#15：开时 vip 标记返回值不小于 1），供批量设备测试时核对。
8. **失败回滚方案**（只记录，不执行）：若批量设备测试发现某行接线导致崩溃或行为与 §1 预期不符，回滚办法为撤销该行的 HushPatch 注册（恢复只计数状态）并重新编译产包，不动其他已接线行；回滚操作本身须另行记录，不得静默改动。真机测试与回滚均不在本轮执行。

## 3. 交付物与停止规则

- 只新增结果文件 `results/task-048-055-impl1.md`（§0 身份核验 + §1 接线表逐行落实 + §2 实施/编译/静态验收 + §3 未闭合项与真机验证准备 + §4 HANDOFF §1 记录）；执行完立即推并报内容 SHA-256。§4 的 HANDOFF §1 记录须明确引用本轮结果文件中的实际结论，不得将 PARTIAL 提升为已闭合、不得把静态验收说成运行时验证。
- 不得改写 055-P1-CORRECTION-2/055-P1-CORRECTION/055-P1/055-HOST-TYPES-RECOVERY/055-HOST-UPLOAD-VERIFY-CORRECTION-2/055-HOST-UPLOAD-VERIFY-CORRECTION/055-HOST-UPLOAD-VERIFY/055-HOST-CORRECTION-3-CLOSURE-3/055-HOST-CORRECTION-3-CLOSURE-2/055-HOST-CORRECTION-3-CLOSURE/055-HOST-CORRECTION-3/055-HOST-CORRECTION-2/055-HOST-CORRECTION/055-HOST/055-P0/055-P0-CORRECTION/任何已有结果文件。
- 只动 §2.1 列明的文件（解锁组模块文件与 `control`，及按 §2.1(b) 允许时的 Tweak.xm 本模块安装器调用一处）；不改原版 dylib、不碰 HushLicense 授权门禁、不新增 hook 到 PARTIAL 行。-47 零改动。R1 冻结未动。
- 结束时间未核实不得推算；实际 SHA 与 commit 执行后补记。
- §0 任一不符即停止；编译失败或静态验收任一项不通过即停止并如实报告，不得降级交付。

## 4. 审查记录（父侧）

GPT 会话 21 结果事后审查（2026-12-06 01:44）：055-P1-CORRECTION-2「阶段性通过」——§0、§1.1 工具链澄清、§1.2 命令与参数记录、§1.3 #14/#15 指令一致性、§2 未闭合项与冻结边界、§3 HANDOFF 全部通过；P1-CORRECTION 至此闭合；P1 行为证据足以支撑起草下一步接线实施轮任务书，但任务书必须按证据等级划定范围：DIRECT 项可作为静态行为依据；PARTIAL 项不得直接按已闭合行为接线；orig slot 目标未证实这一限制必须保留。本次不解除接线冻结，也不批准接线实施；接线实施轮仍须另立任务书，明确接线对象、运行时验证、失败回滚及验收标准，并单独接受审查。本轮无需再补做工具记录或重跑 P1。

GPT 会话 21 任务书审查（2026-12-06 01:49）：055-IMPL1 初版「需修改」——DIRECT 8 行范围、PARTIAL 7 行排除、#1/#5/#7/#10/#11/#12/#14/#15 替换行为、types 编码、铁律与 orig 机制、身份核验基线、真机验证准备、失败回滚、交付与冻结边界全部通过；必须修改两项：(1) §2.1 允许恢复 Tweak.xm 安装器调用与「只改解锁组模块文件与 control、其余文件零改动」冲突，须二选一写清执行口径；(2) §2.5 须补逐行源码行为验收（8 行签名与 TYPES-RECOVERY 一致、8 行实现对照 §1 行为、#11 OR 顺序与 #14/#15 orig-before-key 顺序已核对、#5/#7 未复制未证实日志调用、orig 调用走工程机制、PARTIAL 7 行无新增实现或 HushPatch、未硬编码原版 slot 地址、未新增 license 检查，可审计证据记录；编译/符号/日志字符串不能替代本项）。REV1 已按两项修好：§2.1 改为二选一条件口径（安装器已启用则禁改 Tweak.xm；被注释且必须恢复则 Tweak.xm 列为允许文件、仅限本模块安装器调用一处，diff 核对仅涉及列明文件）；§2 增加逐行源码行为验收（新 §2.6，原 §2.6/§2.7 顺延为 §2.7/§2.8）；§3 文件范围同步改为 §2.1 列明文件；其余内容不变。GPT 会话 22 窄审复核（2026-12-06 01:55，新会话 https://chatgpt.com/c/6b144f37-3928-83ec-969a-bf6dc1043105）：055-IMPL1 REV1「需修改」——① §2.1 文件修改范围通过（两状态区分清楚，§3 同步，无范围扩张）；② 逐行源码行为验收（新 §2.6）通过；③ 新发现的执行口径缺陷：§2 第 3 项「PARTIAL 7 行保持只计数注册（或保持现状不注册实现……）」与 §1「PARTIAL 7 行不得调 HushPatch」冲突，「只计数注册」可能被理解为可对 PARTIAL 行新增 hook 注册，与只接 DIRECT 8 行的冻结边界不一致。REV2 已按此一项修好：§2 第 3 项改为仅 DIRECT 8 行调 HushPatch 注册，PARTIAL 7 行不得新增或调用 HushPatch、不得新增替换实现，只允许保留工程当前已有的计数状态，结果文件逐行记录 PARTIAL 7 行实际状态及是否发生改动；其余内容不变。任务书版本号改为 055-IMPL1-REV2。本轮窄审在会话 22 继续。
