# 任务 048-055-P0-CORRECTION — switch_local_vip 15 处 xref 窄表补证（只读）

- task_id: 048 · task_revision: 055-P0-CORRECTION · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `bf4b999ba1`（055-P0-CORRECTION 任务书推送，2026-12-05T11:38:13Z = 19:38:13 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 `results/task-048-055-p0.md`（`6f019106…`）或任何其他已有结果文件。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64 | **4/4 通过** |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| 工具链 | `llvm-objdump` + capstone | 未用 Theos；不涉及 types |

## 1. switch_local_vip（槽 0x2390d0）xref 窄表

**重数口径**：全 `__text` 扫描，识别指向 0x2390d0 的三类形态——`adrp`+`ldr [xN,#disp]`、literal-`ldr xN,#0x2390d0`、`add`——**未沿用「15 处」旧数字**；实测 **15 处**（与 055-P0 一致）。canonical 与分析文件**同址同序、15/15 完全相同**（`same addrs True`）。

| # | 引用地址 | 所在函数（LC_FUNCTION_STARTS） | 指令形态 | 归类 | 分析文件同址 |
|---|---|---|---|---|---|
| 1 | 0x1bcd8 | FUNC_1bc38+0xa0 | `adrp x9,#0x239000` + `ldr x9,[x9,#0xd0]`，紧接多条同类 key 装载并 `stp` 入栈 | **(b) 配置表/字符串构造**（key 枚举/表构造，非读取判定） | ✔ |
| 2 | 0x11822c | FUNC_1181e0+0x4c | `adrp x8,#0x239000` + `ldr x2,[x8,#0xd0]` → 随后 `-isEnabled:` | **(c) 其他引用**（同类 getter 读取，未在 055-P0 15 条内） | ✔ |
| 3 | 0x1182c8 | FUNC_11827c+0x4c | 同上 | (c) 其他引用 | ✔ |
| 4 | 0x118364 | FUNC_118318+0x4c | 同上 | (c) 其他引用 | ✔ |
| 5 | 0x1183fc | FUNC_1183b0+0x4c | 同上 | (c) 其他引用 | ✔ |
| 6 | 0x118490 | FUNC_118448+0x48 | 同上 | (c) 其他引用 | ✔ |
| 7 | 0x118518 | FUNC_1184d0+0x48 | 同上 | (c) 其他引用 | ✔ |
| 8 | 0x1185a4 | FUNC_118554+0x50 | 同上 | (c) 其他引用 | ✔ |
| 9 | 0x118698 | FUNC_118648+0x50 | 同上 | (c) 其他引用 | ✔ |
| 10 | 0x118938 | **FUNC_1188f0+0x48（055-P0 §1 #15 `is_vip_mark`，repl 0x1188f0）** | `ldr x2,[x8,#0xd0]` → `-isEnabled:` | **(a) replacement 读取（#15）** | ✔ |
| 11 | 0x1189bc | **FUNC_118974+0x48（055-P0 §1 #14 `is_vip_annual_mark`，repl 0x118974）** | 同上 | **(a) replacement 读取（#14）** | ✔ |
| 12 | 0x118a40 | FUNC_1189f8+0x48 | 同上 | (c) 其他引用 | ✔ |
| 13 | 0x11c4e8 | **FUNC_11c4a0+0x48（055-P0 §1 #1 `canGotoSecondLevelViewWithPid:`，repl 0x11c4a0）** | 同上 | **(a) replacement 读取（#1）** | ✔ |
| 14 | 0x11d8e0 | FUNC_11d854+0x8c | `ldr x2,[x8,#0xd0]` → `-isEnabled:` | **(c) 其他引用**（另一处函数读取，具体类/方法归属未解析） | ✔ |
| 15 | 0x1cff3c | FUNC_1ce35c+0x1be0 | `literal-ldr x2,#0x2390d0`，随后 `adr x3/x4`（CFSTR）+ `adr x5, CFSTR "crown.fill"` → 字符串/字典构造 | **(b) 配置表/字符串构造** | ✔ |

**总账**：15 处 = replacement 读取 **3** 处（#1 0x11c4e8 / #14 0x1189bc / #15 0x118938）+ 配置表/字符串构造 **2** 处（0x1bcd8 / 0x1cff3c）+ 其他引用 **10** 处（0x118xxx 区 9 处 + 0x11d8e0）+ 无法归类 **0** 处 → 3+2+10+0 = **15** ✔

- **未把 15 处 xref 等同于 15 个读取点**：真正的 replacement 读取只有 3 处；9 处是同一类其它 getter 的读取（属「其他引用」，未升级为 055-P0 15 条内的读取）；2 处是表/字符串构造，不是判定读取；1 处（0x11d8e0）是未解析归属的其它函数读取。
- 三处 (a) 均给出**函数内实际 ldr 地址**，与 055-P0 §1 行号对应（#1 / #14 / #15），不只写函数头。
- 无「无法归类」项；未编造、未补造地址。

## 2. 未闭合项

1. 0x118xxx 区 9 处与 0x11d8e0 的**具体类/方法归属未解析**（本轮只做窄表，未扩大解析）；如需归属，另立任务。
2. 055-P0 其余结论（15 条核验、types 全 UNKNOWN、归属表）维持不变，本轮不重审。
3. 全部条目「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 3. HANDOFF §1 记录

> 补证（2026-12-05，依据 `results/task-048-055-p0-correction.md`）：`switch_local_vip`（槽 0x2390d0）xref 重数 **15 处**（未沿用旧数），canonical 与分析文件同址同序 15/15 一致。归类总账：**replacement 读取 3 处**（#1 `canGotoSecondLevelViewWithPid:` 0x11c4e8、#14 `is_vip_annual_mark` 0x1189bc、#15 `is_vip_mark` 0x118938）＋**配置表/字符串构造 2 处**（0x1bcd8、0x1cff3c）＋**其他引用 10 处**（0x118xxx 区 9 处同类 getter + 0x11d8e0 未解析归属）＋**无法归类 0 处**，3+2+10+0=15。未把 xref 等同于读取点，未升级无法归类项，未编造地址。
