# 任务 048-055-IMPL1-CORRECTION-2 — 055 接线实施结果证据补正第二轮

- task_id: 048 · task_revision: 055-IMPL1-CORRECTION-2 · 类型：结果证据补正第二轮（未改代码、未编译、未产包、不碰授权门禁实现）
- 执行锚点：执行时仓库 commit `df6dc30eac`（055-IMPL1-CORRECTION-2 任务书推送，2026-12-06T01:02:09Z = 09:02:09 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只读核查源码并记录证据；未重接线、未重编译、未改工程源码或已有结果文件。

## 0. 身份核验与源码锚定

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / 同 LC_UUID / arm64 | 一致 |
| 055-P0 / P0-CORRECTION / TYPES-RECOVERY | `6f019106…` / `43366a72…3793e` / `f689cdec…` | 一致 |
| P1 / P1-CORRECTION / P1-CORRECTION-2 | `66c1e07a…` / `adf9fd8c…` / `3ef7113f…` | 一致 |
| 055-IMPL1 结果 | `1f1d4e29…a71a0fb`（9,283 B） | 一致 |
| 055-IMPL1-CORRECTION 结果（补正对象） | `1571bb31…de5b801`（16,016 B） | 一致（未改写） |
| 宿主 IPA | 247,569,909 B / `0f77a037…746` | 一致 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B / `fa5d65e2…561` | 一致 |

**源码版本锚定复核（非 git 工程，文件哈希锚定）**

| 文件 | 当前 SHA-256 | 与锚定值 |
|---|---|---|
| `/tmp/r2work/BluedHush/Modules/HushUnlock.m` | `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f` | **一致**（与 IMPL1 部署源字节相同） |
| `/tmp/r2work/BluedHush/Tweak.x` | `a8573c07e3f319d0951fb5c06a5679ced87a903cc3bd618ab03b31326fa68131` | **一致**（相对 IMPL2 快照仅第 46 行一处） |
| `/tmp/r2work/BluedHush/control` | `7d386042859af177d3cbf17713b310c69c39b0955522b8f7f3440d0254dfc3a3` | **一致**（`5.19.4-57`） |

→ 当前源码即 IMPL1 执行时版本，可作补证依据。

## 1. 补正证据

### 1.1 orig-IMP 回填证据（逐字抄录；源文件 `/tmp/r2work/BluedHush/Modules/HushUnlock.m`）

**1) orig 指针声明全集（第 36–46 行，8 个全列，无省略）**

```c
36: static BOOL (*orig_BDPrivilegeService_canGotoSecondLevelViewWithPid_)(id, SEL, long long);
37: // #5 实例方法 d16@0:8 → double(id, SEL)
38: static double (*orig_BDShadowPrivilegeController_distanceFromLocation)(id, SEL);
39: // #7 实例方法 v16@0:8 → void(id, SEL)
40: static void (*orig_BDShadowPrivilegeController_p_confirmAction)(id, SEL);
41: // #10/#11/#12/#14/#15 实例方法 q16@0:8 → int64_t(id, SEL)
42: static long long (*orig_BDVIPPrivilegeConfigModel_is_filter_ads)(id, SEL);
43: static long long (*orig_BDVIPPrivilegeConfigModel_is_global_view_secretly)(id, SEL);
44: static long long (*orig_BDVIPPrivilegeConfigModel_is_improve_backlist)(id, SEL);
45: static long long (*orig_BDVIPPrivilegeConfigModel_is_vip_annual_mark)(id, SEL);
46: static long long (*orig_BDVIPPrivilegeConfigModel_is_vip_mark)(id, SEL);
```

- 计数：`orig_` 指针声明 **8 个**，与 DIRECT 8 行一一对应（1 BOOL / 1 double / 1 void / 5 long long）。

**2) `HushUnlockInstallOne` 实际函数体（第 117–125 行，全文）**

```c
117: static void HushUnlockInstallOne(NSString *cls, SEL sel, IMP repl, IMP *orig, BOOL isCls,
118:                                  NSUInteger *installed, NSUInteger *skipped, NSUInteger *already) {
119:     BOOL pre = [HushPatch isHookedClass:cls selector:sel classMethod:isCls];
120:     BOOL ok = isCls ? [HushPatch hookClassMethod:cls selector:sel replacement:repl original:orig]
121:                     : [HushPatch hookClass:cls selector:sel replacement:repl original:orig];
122:     if (!ok) { (*skipped)++; }
123:     else if (pre) { (*already)++; }
124:     else { (*installed)++; }
125: }
```

**3) 8 个安装调用连续代码（第 132–163 行，逐处全列）**

```c
132:     HushUnlockInstallOne(@"BDPrivilegeService", @selector(canGotoSecondLevelViewWithPid:),
133:                          (IMP)HushRepl_BDPrivilegeService_canGotoSecondLevelViewWithPid_,
134:                          (IMP *)&orig_BDPrivilegeService_canGotoSecondLevelViewWithPid_, YES,
135:                          &installed, &skipped, &already);
136:     HushUnlockInstallOne(@"BDShadowPrivilegeController", @selector(distanceFromLocation),
137:                          (IMP)HushRepl_BDShadowPrivilegeController_distanceFromLocation,
138:                          (IMP *)&orig_BDShadowPrivilegeController_distanceFromLocation, NO,
139:                          &installed, &skipped, &already);
140:     HushUnlockInstallOne(@"BDShadowPrivilegeController", @selector(p_confirmAction),
141:                          (IMP)HushRepl_BDShadowPrivilegeController_p_confirmAction,
142:                          (IMP *)&orig_BDShadowPrivilegeController_p_confirmAction, NO,
143:                          &installed, &skipped, &already);
144:     HushUnlockInstallOne(@"BDVIPPrivilegeConfigModel", @selector(is_filter_ads),
145:                          (IMP)HushRepl_BDVIPPrivilegeConfigModel_is_filter_ads,
146:                          (IMP *)&orig_BDVIPPrivilegeConfigModel_is_filter_ads, NO,
147:                          &installed, &skipped, &already);
148:     HushUnlockInstallOne(@"BDVIPPrivilegeConfigModel", @selector(is_global_view_secretly),
149:                          (IMP)HushRepl_BDVIPPrivilegeConfigModel_is_global_view_secretly,
150:                          (IMP *)&orig_BDVIPPrivilegeConfigModel_is_global_view_secretly, NO,
151:                          &installed, &skipped, &already);
152:     HushUnlockInstallOne(@"BDVIPPrivilegeConfigModel", @selector(is_improve_backlist),
153:                          (IMP)HushRepl_BDVIPPrivilegeConfigModel_is_improve_backlist,
154:                          (IMP *)&orig_BDVIPPrivilegeConfigModel_is_improve_backlist, NO,
155:                          &installed, &skipped, &already);
156:     HushUnlockInstallOne(@"BDVIPPrivilegeConfigModel", @selector(is_vip_annual_mark),
157:                          (IMP)HushRepl_BDVIPPrivilegeConfigModel_is_vip_annual_mark,
158:                          (IMP *)&orig_BDVIPPrivilegeConfigModel_is_vip_annual_mark, NO,
159:                          &installed, &skipped, &already);
160:     HushUnlockInstallOne(@"BDVIPPrivilegeConfigModel", @selector(is_vip_mark),
161:                          (IMP)HushRepl_BDVIPPrivilegeConfigModel_is_vip_mark,
162:                          (IMP *)&orig_BDVIPPrivilegeConfigModel_is_vip_mark, NO,
163:                          &installed, &skipped, &already);
```

- **8 处均传入各自的 `(IMP *)&orig_…`**；#1 的 isCls = `YES`（类方法），其余 7 处 = `NO`（实例方法）。

**4) 回填链核对**

| 环节 | 证据 | 结论 |
|---|---|---|
| 声明 | 第 36–46 行 8 个 `orig_*` | **通过** |
| 安装调用传 `(IMP *)&orig_…` | 第 132–163 行 8 处，逐一对应 | **通过** |
| `HushPatch … original:orig` 回填 | 第 120–121 行（`hookClassMethod:` / `hookClass:`，均传 `original:orig`） | **通过** |
| 替换内调 `orig_*` 指针 | 第 55/62/69/77/86/94/100/110 行 | **通过** |

- 全链闭合；未硬编码原版 slot 地址（沿用 CORRECTION 轮全文检索 0 命中结论，本轮未重复检索，见 §2）。

### 1.2 PARTIAL 排除证据

**1) 完整 `HushInstallUnlock`（第 127–180 行，全文）**

```c
127: void HushInstallUnlock(void) {
128:     if (sHushUnlockInstalled) { [HushLogger log:@"[Unlock] 已装载，跳过"]; return; }
129:     NSUInteger installed = 0, skipped = 0, already = 0;
130:
131:     // 仅 DIRECT 8 行接线
132–163: （8 处 HushUnlockInstallOne，见 §1.1 第 3 项，逐处全列）
164:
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
177:     sHushUnlockInstalled = YES;
178:     [HushLogger log:@"[Unlock] 登记完成：未接线 %lu 条（PARTIAL），已装 %lu 条，跳过 %lu 条，已装载 %lu 条",
179:         (unsigned long)pending, (unsigned long)installed, (unsigned long)skipped, (unsigned long)already];
180: }
```

（说明：第 132–163 行为 §1.1 第 3 项已逐处全列，此处为避免重复仅标范围，未用省略号代替任何未列出的代码。）

**2) PARTIAL selectors 注册检索（范围 + 检索词 + 结果）**

- 检索范围：**全文** `/tmp/r2work/BluedHush/Modules/HushUnlock.m`（11,390 B）。
- 检索词与结果（逐 selector 单独检索 `@selector(<sel>)`，命中即注册调用）：

| PARTIAL selector | `@selector(...)` 命中（注册调用） | `partialKeys` 计数处 |
|---|---|---|
| `isHavingSomePrivilege` | **0** | 1 次（第 167 行） |
| `isHavingThePrivilege:` | **0** | 1 次（第 168 行） |
| `needToBuyPrivilege:sender:` | **0** | 1 次（第 169 行） |
| `inserShadowSetRecordWithKeyword:` | **0** | 1 次（第 170 行） |
| `selectApplePlacemark:` | **0** | 1 次（第 171 行） |
| `selectGaodePOI:` | **0** | 1 次（第 172 行） |
| `is_view_secretly` | **0** | 1 次（第 173 行） |

- 说明：上表「0」为**实际注册调用命中数**（`@selector(...)` 形式），与「全文字符串出现」分开统计；7 个 selector 在 `partialKeys` 各出现 1 次，仅用于计数，不构成注册。

**3) 计数核对（方法已记录）**

| 项 | 实测 | 计数方法 |
|---|---|---|
| `static …HushRepl_` 替换函数 | **8** | `grep -c 'static .*HushRepl_' Modules/HushUnlock.m` |
| `HushUnlockInstallOne(` 出现 | **9**（1 处定义 + 8 处调用） | `grep -c 'HushUnlockInstallOne(' Modules/HushUnlock.m` |

→ 安装器内仅注册 DIRECT 8 行；PARTIAL 7 行未注册。

### 1.3 orig-null 防御分支（条件行为）与措辞修正

**逐行条件行为（源码行）**

| 行 | orig 为 NULL 时行为 | 正常（orig 已回填）路径 |
|---|---|---|
| #1 | 记日志 `orig 未回填，跳过…` 并 **return NO**（第 54 行） | 第 55 行 `return orig_…(self,_cmd,pid);` |
| #5 | **return 0.0**（第 61 行） | 第 62 行返回 orig 的 double |
| #7 | 记日志并**提前 return**（第 68 行） | 第 69 行调 orig（void） |
| #10 | 记日志并 **return 0**（第 76 行） | 第 77 行返回 orig |
| #11 | 记日志并 **return 0**（第 85 行） | 第 86 行返回 orig |
| #12 | 记日志并 **return 0**（第 93 行） | 第 94 行返回 orig |
| #14 | `origVal = orig ? orig(...) : 0`（第 100 行）→ local-vip 开时**仍返回 1**（第 102 行 `(origVal>1)?origVal:1`，0 不大于 1 → 1）；关时**返回 0**（第 104 行） | orig 回填时按 max(origVal,1) / origVal 返回 |
| #15 | 同 #14（第 110/112/114 行） | 同上 |

- 定性：属**运行时防护（防御性降级）**，不认定为已证实的接线行为缺陷；它**只在 orig 指针未回填时触发**，实际触发条件与真机表现**尚未验证**；任务书「否则调 orig 并返回 orig 值」描述的是**正常 orig 可用路径**，未规定 orig 未回填的异常路径，故本 guard 属额外异常处理语义。若 hook 安装成功但 orig 仍为空，当前代码将走上表降级行为；是否要求调整该行为**另行决定**（本轮不决定、不改代码）。

**措辞修正（只写本文件）**：CORRECTION 结果文件 §1.2 的「同一文件旧称」表述，按事后审查建议修正为更精确说法——**任务书使用了旧称/错误扩展名，工程实际安装器文件为 `Tweak.x`**；不断言两种扩展名曾是同一物理文件（无历史文件证据）。

**HANDOFF 表述修正**：§3 记录中 §2.6 (a)–(g) 结论改为**带条件**（前提为「正常 orig 可用路径」），并注明 orig-null 防御分支已另行记录、真机表现未验证；不再写无条件的「(a)–(g) 全通过」。

## 2. 未闭合项（保留）

1. 15 行 orig slot 目标地址在原版均「未证实」（`__bss` 运行时填入）。
2. #5/#7 的原版日志行未复制（已记录缺口；不影响正常路径返回值）。
3. PARTIAL 7 行仍为只计数、未接线。
4. orig-null 防御分支的实际触发条件与真机表现**未验证**；是否调整另行决定。
5. 全部「静态判定，未运行时核验」；本轮不解除真机验证前状态；真机测试与回滚另行安排。
6. 本轮只补证据与记录，不改变 IMPL1/CORRECTION 行为结论；补正证据不等同新接线行为。

## 3. HANDOFF §1 记录

> 补证（2026-12-06，依据 `results/task-048-055-impl1-correction-2.md`）：源码锚定复核通过（`Modules/HushUnlock.m` `c022cdc3…`、`Tweak.x` `a8573c07…`、control `7d386042…` 三项与基线一致；非 git，按文件哈希锚定）。三项补做完成：① orig-IMP 回填证据补齐——8 个 `orig_*` 声明（第 36–46 行）逐字全列、`HushUnlockInstallOne` 全文（117–125）、8 处安装调用（132–163）逐处全列且均传各自 `(IMP *)&orig_…`（#1 isCls=YES，其余 NO）、`HushPatch … original:orig`（120–121）→ **回填链闭合通过**。② PARTIAL 排除证据补齐——`HushInstallUnlock` 全文（127–180）、7 个 PARTIAL selector 的注册调用命中 **均为 0**（`partialKeys` 各 1 次仅计数）、`static …HushRepl_`=8、`HushUnlockInstallOne(`=9（1 定义+8 调用）→ PARTIAL 未注册。③ orig-null 防御分支逐行记录（#1 return NO / #5 return 0.0 / #7 提前 return / #10/#11/#12 return 0 / #14/#15 origVal=0 时开→1、关→0），定性为运行时防护、非已证实缺陷、真机未验证；`Tweak.xm` 措辞修正为「任务书旧称/错误扩展名，实际文件 Tweak.x」。**§2.6 (a)–(g) 的通过结论限于「正常 orig 可用路径」**，orig-null 分支另行记录、真机表现未验证。未改源码/未编译/未产包；IMPL1 未闭合项维持；静态判定、未运行时核验。
