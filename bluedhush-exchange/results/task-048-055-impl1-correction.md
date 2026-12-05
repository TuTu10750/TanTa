# 任务 048-055-IMPL1-CORRECTION — 055 接线实施结果证据补正（只补证据与记录）

- task_id: 048 · task_revision: 055-IMPL1-CORRECTION-REV1 · 类型：结果证据补正（未改代码、未编译、未产包、不碰授权门禁实现）
- 执行锚点：执行时仓库 commit `bdb42b87b9`（055-IMPL1-CORRECTION-REV1 任务书推送，2026-12-05T18:23:49Z = 02:23:49 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只读核查已完成源码 + 文件身份，写入新结果文件；未重接线、未重编译、未改任何源码/已有结果文件。

## 0. 身份核验与证据基线

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / 同 LC_UUID / arm64 | 一致 |
| 055-P0 / 055-P0-CORRECTION | `6f019106…`（11,697 B）/ `43366a72…3793e`（5,158 B） | 一致 |
| TYPES-RECOVERY | `f689cdec…`（7,262 B） | 一致 |
| P1 / P1-CORRECTION / P1-CORRECTION-2 | `66c1e07a…`（13,125 B）/ `adf9fd8c…`（6,883 B）/ `3ef7113f…`（5,514 B） | 一致 |
| 055-IMPL1 结果（补正对象） | `1f1d4e297c2168c2aa06b3ca42fb6bf45ae8de5d7ec5ace5baee5011ae71a0fb`（9,283 B） | 一致（未改写） |
| 宿主 IPA | 247,569,909 B / `0f77a037…746` | 一致 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B / `fa5d65e2…561` | 一致 |
| 重建工程 | `/tmp/r2work/BluedHush`；`control` 当前 `Version: 5.19.4-57` | 记录 |

### 0.1 源码版本锚定（四步）

1. **commit 关系**：工程目录 `git rev-parse HEAD` → `fatal: not a git repository`；无 `.git` → **非 git 工程**，改用文件哈希锚定（第 3 步）。
2. **工作区状态**：`Modules/HushUnlock.m` mtime **2026-12-06 02:07:07**（与 055-IMPL1 编译出包时点一致）；`Tweak.x` mtime 同刻；自 055-IMPL1 执行后无其他改动记录。
3. **文件 SHA-256 锚定**：
   - `Modules/HushUnlock.m` 当前 SHA-256 = **`c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`**，与 055-IMPL1 部署源（`/var/minis/workspace/HushUnlock_new.m` 同字节）**完全一致**。
   - `Tweak.x` 当前 SHA-256 = **`a8573c07e3f319d0951fb5c06a5679ced87a903cc3bd618ab03b31326fa68131`**；与 054-IMPL2 快照 `proj-054-IMPL2.tar.gz` 的 `Tweak.x` 做 diff：**仅第 46 行一处**（`// HushInstallUnlock(); // 临时禁用…` → `HushInstallUnlock();`）。
   - `control` 当前 SHA-256 = **`7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3`**（`5.19.4-57`）。
4. **结论**：源码与 055-IMPL1 执行时版本**一致**（非 git，按文件哈希 + diff 锚定通过），可作为 IMPL1 原始实现的补证依据。

## 1. 补正证据

### 1.1 补做项(1)：DIRECT 8 行及 §2.6 (a)–(g) 可审计源码证据

> 源文件绝对路径 **`/tmp/r2work/BluedHush/Modules/HushUnlock.m`**；以下为逐字抄录（行号为当前文件行号）。

**1) 8 个替换函数签名 + 首行入口日志（逐字）**

```
49: static BOOL HushRepl_BDPrivilegeService_canGotoSecondLevelViewWithPid_(id self, SEL _cmd, long long pid) {
50:     [HushLogger log:@"[Unlock] 入口 BDPrivilegeService canGotoSecondLevelViewWithPid:"];
59: static double HushRepl_BDShadowPrivilegeController_distanceFromLocation(id self, SEL _cmd) {
60:     [HushLogger log:@"[Unlock] 入口 BDShadowPrivilegeController distanceFromLocation"];
66: static void HushRepl_BDShadowPrivilegeController_p_confirmAction(id self, SEL _cmd) {
67:     [HushLogger log:@"[Unlock] 入口 BDShadowPrivilegeController p_confirmAction"];
73: static long long HushRepl_BDVIPPrivilegeConfigModel_is_filter_ads(id self, SEL _cmd) {
74:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_filter_ads"];
81: static long long HushRepl_BDVIPPrivilegeConfigModel_is_global_view_secretly(id self, SEL _cmd) {
82:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_global_view_secretly"];
90: static long long HushRepl_BDVIPPrivilegeConfigModel_is_improve_backlist(id self, SEL _cmd) {
91:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_improve_backlist"];
98: static long long HushRepl_BDVIPPrivilegeConfigModel_is_vip_annual_mark(id self, SEL _cmd) {
99:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_vip_annual_mark"];
108: static long long HushRepl_BDVIPPrivilegeConfigModel_is_vip_mark(id self, SEL _cmd) {
109:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_vip_mark"];
```

- 对照 TYPES-RECOVERY：`BOOL(id,SEL,long long)` = `B24@0:8q16`（#1）；`double(id,SEL)` = `d16@0:8`（#5）；`void(id,SEL)` = `v16@0:8`（#7）；`long long(id,SEL)` ×5 = `q16@0:8`（#10/#11/#12/#14/#15）——**逐字一致**。

**2) #11 OR 分支顺序（完整函数体，第 81–87 行）**

```
81: static long long HushRepl_BDVIPPrivilegeConfigModel_is_global_view_secretly(id self, SEL _cmd) {
82:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_global_view_secretly"];
83:     if ([[HushConfig shared] isEnabled:HushKeySecretViewAll]) return 1;
84:     if ([[HushConfig shared] isEnabled:HushKeyReadReceipt]) return 1;
85:     if (!orig_BDVIPPrivilegeConfigModel_is_global_view_secretly) { [HushLogger log:@"[Unlock] orig 未回填，跳过 is_global_view_secretly"]; return 0; }
86:     return orig_BDVIPPrivilegeConfigModel_is_global_view_secretly(self, _cmd);
87: }
```

- 第 83 行先 `HushKeySecretViewAll`、第 84 行后 `HushKeyReadReceipt` → **OR 顺序与 §1 一致**；任一为真返回 1，否则第 86 行走 orig。

**3) #14 / #15 orig-before-key 与 max(orig,1)（完整函数体）**

```
 98: static long long HushRepl_BDVIPPrivilegeConfigModel_is_vip_annual_mark(id self, SEL _cmd) {
 99:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_vip_annual_mark"];
100:     long long origVal = orig_BDVIPPrivilegeConfigModel_is_vip_annual_mark ? orig_BDVIPPrivilegeConfigModel_is_vip_annual_mark(self, _cmd) : 0;
101:     if ([[HushConfig shared] isEnabled:HushKeyLocalVip]) {
102:         return (origVal > 1) ? origVal : 1;
103:     }
104:     return origVal;
105: }
106:
107: // #15 BDVIPPrivilegeConfigModel is_vip_mark（同 #14：先调 orig 再读 key；key≠0 → max(orig,1)）
108: static long long HushRepl_BDVIPPrivilegeConfigModel_is_vip_mark(id self, SEL _cmd) {
109:     [HushLogger log:@"[Unlock] 入口 BDVIPPrivilegeConfigModel is_vip_mark"];
110:     long long origVal = orig_BDVIPPrivilegeConfigModel_is_vip_mark ? orig_BDVIPPrivilegeConfigModel_is_vip_mark(self, _cmd) : 0;
111:     if ([[HushConfig shared] isEnabled:HushKeyLocalVip]) {
112:         return (origVal > 1) ? origVal : 1;
113:     }
114:     return origVal;
115: }
```

- 第 100/110 行**先调 orig 取 origVal**，第 101/111 行**再读 `HushKeyLocalVip`**；第 102/112 行 `return (origVal > 1) ? origVal : 1;` = **max(origVal,1)**（origVal>1 取 origVal，否则 1）；第 104/114 行 key==0 返回 origVal。**顺序与最大值语义与 §1 一致**（此处为实际代码，非结论）。

**4) #5 / #7 orig 调用且未复制日志（完整函数体）**

```
59: static double HushRepl_BDShadowPrivilegeController_distanceFromLocation(id self, SEL _cmd) {
60:     [HushLogger log:@"[Unlock] 入口 BDShadowPrivilegeController distanceFromLocation"];
61:     if (!orig_BDShadowPrivilegeController_distanceFromLocation) { [HushLogger log:@"[Unlock] orig 未回填，跳过 distanceFromLocation"]; return 0.0; }
62:     return orig_BDShadowPrivilegeController_distanceFromLocation(self, _cmd);
63: }
64:
65: // #7 BDShadowPrivilegeController p_confirmAction（无门控，调 orig）
66: static void HushRepl_BDShadowPrivilegeController_p_confirmAction(id self, SEL _cmd) {
67:     [HushLogger log:@"[Unlock] 入口 BDShadowPrivilegeController p_confirmAction"];
68:     if (!orig_BDShadowPrivilegeController_p_confirmAction) { [HushLogger log:@"[Unlock] orig 未回填，跳过 p_confirmAction"]; return; }
69:     orig_BDShadowPrivilegeController_p_confirmAction(self, _cmd);
70: }
```

- #5 仅 `return orig…(self,_cmd)`（double）；#7 仅 `orig…(self,_cmd)`（void）；**函数体内无 `logLevel` / `noteFiltered` / 日志 helper 调用**（仅入口日志与 orig 未回填日志）。

**5) orig-IMP 回填机制（声明 + 安装调用 + 回填参数 连续上下文）**

```
36: static BOOL (*orig_BDPrivilegeService_canGotoSecondLevelViewWithPid_)(id, SEL, long long);
37: // #5 实例方法 d16@0:8 → double(id, SEL)
38: static double (*orig_BDShadowPrivilegeController_distanceFromLocation)(id, SEL);
39: // #7 实例方法 v16@0:8 → void(id, SEL)
40: static void (*orig_BDShadowPrivilegeController_p_confirmAction)(id, SEL);
41: // #10/#11/#12/#14/#15 实例方法 q16@0:8 → int64_t(id, SEL)
42: static long long (*orig_BDVIPPrivilegeConfigModel_is_filter_ads)(id, SEL);
43-46: …（另 4 个 long long orig 指针）
```

```
120:     BOOL ok = isCls ? [HushPatch hookClassMethod:cls selector:sel replacement:repl original:orig]
121:                     : [HushPatch hookClass:cls selector:sel replacement:repl original:orig];
```

```
132:     HushUnlockInstallOne(@"BDPrivilegeService", @selector(canGotoSecondLevelViewWithPid:),
133:                          (IMP)HushRepl_BDPrivilegeService_canGotoSecondLevelViewWithPid_,
134:                          (IMP *)&orig_BDPrivilegeService_canGotoSecondLevelViewWithPid_, YES,
135:                          &installed, &skipped, &already);
136-163: …（其余 7 行 HushUnlockInstallOne 同构，均传 (IMP *)&orig_… 作为 original 参数）
```

- `HushPatch … original:orig` 将 origOut 回填到各 `orig_*` 指针；替换内一律调这些指针。**无硬编码原版 slot 地址**（见第 7 项检索）。

**6) PARTIAL 7 行未注册的实际源码依据**

```
165:     // PARTIAL 7 行不接线、不调 HushPatch，仅计数
166:     NSArray<NSString *> *partialKeys = @[
167:         @"BDPrivilegeService|isHavingSomePrivilege",
168:         @"BDPrivilegeService|isHavingThePrivilege:",
169:         @"BDPrivilegeService|needToBuyPrivilege:sender:",
170:         @"BDShadowPrivilegeController|inserShadowSetRecordWithKeyword:",
171:         @"BDShadowPrivilegeController|selectApplePlacemark:",
172:         @"BDShadowPrivilegeController|selectGaodePOI:",
173:         @"BDVIPPrivilegeConfigModel|is_view_secretly",
174:     ];
175:     // 未接线 = PARTIAL 7 行（不注册、不调 HushPatch）
176:     NSUInteger pending = [partialKeys count];
```

- `partialKeys` 仅用于 `[partialKeys count]`（第 176 行），**无对应 `HushRepl_*`（全文 `static …HushRepl_` 计数 = 8，恰为 DIRECT 8 行）、无对这些 selectors 的 `HushUnlockInstallOne` 调用**；`HushUnlockInstallOne(` 全文出现 **9 次 = 1 处函数定义 + 8 处 DIRECT 调用**，安装器 `HushInstallUnlock`（第 127 行起）内仅注册 DIRECT 8 行。

**7) 禁止项检索（范围+检索词+结果）**

- 检索范围：**整个文件** `/tmp/r2work/BluedHush/Modules/HushUnlock.m`（11,390 B / 全文）。
- 检索命令与词：`grep -nE '0x239|0x238|HushLicense|[Ll]icense' Modules/HushUnlock.m`。
- 结果：**0 命中（grep 退出码 1）**——全文无 `0x239xxx`/`0x238xxx` 槽地址字形、无 `HushLicense`/`license` 调用/引用。

**8) 逐项对照 §2.6 (a)–(g)**

| 项 | 结论 | 证据指针 |
|---|---|---|
| (a) 8 行签名与 TYPES-RECOVERY 逐字一致 | **通过** | 第 49/59/66/73/81/90/98/108 行签名（见上 1）） |
| (b) 8 行实现对照 §1 行为 | **通过** | 第 49–57、59–63、66–70、73–78、81–87、90–95、98–105、108–115 行 |
| (c) #11 OR 顺序 / #14/#15 orig-before-key | **通过** | 第 83–84 行；第 100–102 / 110–112 行（见上 2)3)） |
| (d) #5/#7 未复制未证实日志调用 | **通过** | 第 59–63、66–70 行（无 logLevel/noteFiltered） |
| (e) orig 调用走工程机制 | **通过** | 第 36–46 声明、120–121 `HushPatch … original:`、132–163 传 `(IMP *)&orig_…` |
| (f) PARTIAL 7 行无新增实现/无 HushPatch | **通过** | 第 165–176 `partialKeys` 仅计数；替换函数 8 个、安装调用 8 处（第 6 项） |
| (g) 无硬编码原版 slot、无新增 license 检查 | **通过** | 第 7 项全文检索 0 命中 |

### 1.2 补做项(2)：Tweak.x 与任务书 Tweak.xm 的文件身份差异

- 工程目录 `/tmp/r2work/BluedHush` 实际文件清单（`ls -1 | grep -i tweak`）：**仅存在 `Tweak.x`**，**不存在 `Tweak.xm`**。
- 实际被本轮改动并部署的安装器文件：**`/tmp/r2work/BluedHush/Tweak.x`**（扩展名 `.x`），当前 SHA-256 `a8573c07…8131`。
- **对应关系**：任务书所称 `Tweak.xm` 与工程实际文件 `Tweak.x` 为**同一安装器文件**——项目早期可能以 `.xm` 称谓沿袭（Logos 传统扩展名），工程实际以 `.x` 命名；属**任务书命名沿用旧称**，非两个不同文件（工程内无另一 `Tweak.xm`）。
- 改动范围确认：`Tweak.x` 相对 054-IMPL2 快照**仅第 46 行一处**（`// HushInstallUnlock(); …` → `HushInstallUnlock();`），其余内容未动（`diff` 仅显示该 1 行）。
- **IMPL1 结果文件应更正之处（只写本文件，不改原文）**：§2.1 文件清单与 §2.5、§4 HANDOFF 中「`Tweak.x`」命名与任务书「`Tweak.xm`」的对应关系需注明「工程实际文件为 `Tweak.x`；任务书 `Tweak.xm` 为同一文件旧称，实改文件是 `Tweak.x` 第 46 行一处」；除命名对应外，改动范围（3 文件、Tweak 仅第 46 行）结论不变。

### 1.3 补做项(3)：§1 #7「org」笔误更正

- #7 源码实际调用 orig（逐字）：

```
66: static void HushRepl_BDShadowPrivilegeController_p_confirmAction(id self, SEL _cmd) {
...
69:     orig_BDShadowPrivilegeController_p_confirmAction(self, _cmd);
```

- **更正记录**：IMPL1 结果文件 §1 表格 #7 行「调 org 后返回」应更正为「调 **orig** 后返回」——**属记录层笔误，不构成接线行为缺陷，不需重做代码或编译**（更正只写于本文件，IMPL1 原文不改）。

## 2. 未闭合项（保留，不淡化）

1. 15 行 orig slot 目标地址在原版均「未证实」（`__bss` 运行时填入）。
2. #5/#7 的原版日志行未复制（日志 helper/格式未证实，已记录缺口；不影响返回值）。
3. PARTIAL 7 行仍为只计数、未接线。
4. 全部「静态判定，未运行时核验」；不解除真机验证前状态；真机测试与回滚另行安排。
5. 本轮只补证据与记录，不改变 IMPL1 行为结论；补正证据不等同新的接线行为。

## 3. HANDOFF §1 记录

> 补证（2026-12-06，依据 `results/task-048-055-impl1-correction.md`）：源码版本锚定通过（非 git；`Modules/HushUnlock.m` SHA `c022cdc3…` 与 IMPL1 部署源字节一致、mtime 02:07:07；`Tweak.x` SHA `a8573c07…` 相对 IMPL2 快照仅第 46 行一处；control `5.19.4-57`）。三项补做完成：① §1.1 逐字抄录 8 个替换签名+入口日志、#11 OR 顺序（83→84）、#14/#15 orig-before-key 与 `(origVal>1)?origVal:1`（100–104/110–114）、#5/#7 仅调 orig 无日志 helper、orig 回填机制（36–46/120–121/132–163）、PARTIAL 7 行仅 `[partialKeys count]`（166–176）、禁止项全文检索（`0x239|0x238|HushLicense|license`）**0 命中**；§2.6 (a)–(g) 全通过并附行号指针。② §1.2 实查工程**仅有 `Tweak.x`（无 `Tweak.xm`）**，任务书 `Tweak.xm` 为同一文件旧称、实改 `Tweak.x` 第 46 行一处；IMPL1 记录命名需按此更正。③ §1.3 #7「org」→「orig」属记录笔误、行为无缺陷、无需重做。未改源码/未编译/未产包；IMPL1 未闭合项维持；静态判定、未运行时核验。
