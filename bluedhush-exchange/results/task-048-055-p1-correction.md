# 任务 048-055-P1-CORRECTION — #14/#15 原始指令证据补证（只读增量）REV1

- task_id: 048 · task_revision: 055-P1-CORRECTION-REV1 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `aa0682b419`（055-P1-CORRECTION 任务书推送，2026-12-05T17:15:35Z = 01:15:35 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只补 #14/#15 关键指令原始证据；未重跑 P1、未反汇编 #1–#13、未改 P1 其他结论；**本轮不批准接线**。

## 0. 身份核验（全部通过）

| 项 | 实测 | 结果 |
|---|---|---|
| canonical（唯一地址底本） | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 通过 |
| 分析文件（仅交叉参照） | `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 同（完整）/ arm64 | 通过 |
| P1 结果（底本） | `results/task-048-055-p1.md`，13,125 B / `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01` | 一致 |
| 055-P0 / 055-P0-CORRECTION / TYPES-RECOVERY | `6f019106…73641` / `43366a72…3793e` / `f689cdec…21944` | 一致 |
| 宿主 IPA | 247,569,909 B / `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 一致 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B / `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | 一致 |

## 1. #14/#15 原始指令证据（canonical VA + 原文 + 机器码）

**方法**：captstone 反汇编 canonical `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` 的 `__TEXT,__text`；每条给出 VA、4 字节机器码（hex）、反汇编原文。脚本 `/tmp/p1c.py`，SHA-256 `455fcf708ac09b0065e708ac3bd411b4600d037d2892a407dbab035c9f9886db`，实际命令 `python3 /tmp/p1c.py`；底层 `llvm-objdump`（VA 与 `__TEXT,__text` 一致，无文件偏移混用）。

### 1.1 #14 `is_vip_annual_mark`（repl 0x118974）

| 角色 | VA | 机器码 | 指令原文 |
|---|---|---|---|
| （前序）取 orig slot | 0x118984 / 0x118988 | `080c0090` / `08f943f9` | `adrp x8,#0x298000` / `ldr x8,[x8,#0x7f8]` |
| 调 orig | **0x11898c** | `00013fd6` | `blr x8` |
| 存 orig 结果 | 0x118990 | `f30300aa` | `mov x19,x0` |
| 取 key 槽 | 0x1189b4 / 0x1189bc | `080900b0` / `026940f9` | `adrp x8,#0x239000` / `ldr x2,[x8,#0xd0]`（key `switch_local_vip` 槽 **0x2390d0**） |
| 取 isEnabled: selref | 0x1189c0 / 0x1189c4 | `080b00b0` / `010545f9` | `adrp x8,#0x279000` / `ldr x1,[x8,#0xa08]`（`isEnabled:`） |
| 调 `-isEnabled:` | 0x1189c8 | `e6f70294` | `bl #0x1d6960` |
| **w21 来源** | **0x1189cc** | **`f50300aa`** | **`mov x21,x0`**（w21 = isEnabled(key) 返回值） |
| cmp（GT 条件来源） | **0x1189d8** | `7f0600f1` | `cmp x19,#1` |
| csinc（max(x19,1)） | **0x1189dc** | `68c69f9a` | `csinc x8,x19,xzr,gt` |
| cmp（NE 条件来源） | **0x1189e0** | `bf020071` | `cmp w21,#0` |
| csel（返回选择） | **0x1189e4** | `0011939a` | `csel x0,x8,x19,ne` |
| 返回 | 0x1189f4 | `c0035fd6` | `ret` |

### 1.2 #15 `is_vip_mark`（repl 0x1188f0）

| 角色 | VA | 机器码 | 指令原文 |
|---|---|---|---|
| （前序）取 orig slot | 0x118900 / 0x118904 | `080c0090` / `08f943f9` | `adrp x8,#0x298000` / `ldr x8,[x8,#0x7f0]` |
| 调 orig | **0x118908** | `00013fd6` | `blr x8` |
| 存 orig 结果 | 0x11890c | `f30300aa` | `mov x19,x0` |
| 取 key 槽 | 0x118930 / 0x118938 | `080900b0` / `026940f9` | `adrp x8,#0x239000` / `ldr x2,[x8,#0xd0]`（`switch_local_vip` 槽 **0x2390d0**） |
| 取 isEnabled: selref | 0x11893c / 0x118940 | `080b00b0` / `010545f9` | `adrp x8,#0x279000` / `ldr x1,[x8,#0xa08]` |
| 调 `-isEnabled:` | 0x118944 | `07f80294` | `bl #0x1d6960` |
| **w21 来源** | **0x118948** | **`f50300aa`** | **`mov x21,x0`**（w21 = isEnabled(key) 返回值） |
| cmp（GT 条件来源） | **0x118954** | `7f0600f1` | `cmp x19,#1` |
| csinc（max(x19,1)） | **0x118958** | `68c69f9a` | `csinc x8,x19,xzr,gt` |
| cmp（NE 条件来源） | **0x11895c** | `bf020071` | `cmp w21,#0` |
| csel（返回选择） | **0x118960** | `0011939a` | `csel x0,x8,x19,ne` |
| 返回 | 0x118970 | `c0035fd6` | `ret` |

### 1.3 条件来源与 w21 追踪结论

- **GT（`cmp x19,#1`）**：x19 = orig 返回值（0x118990/0x11890c `mov x19,x0`），比较后 NZCV 供 `csinc ... ,gt` 使用；`csinc x8,x19,xzr,gt`：GT 成立时 x8=x19，否则 x8=xzr+1=1 → **x8 = max(orig,1)**。
- **NE（`cmp w21,#0`）**：**w21 来源已闭合**——#14 为 0x1189cc `mov x21,x0`（其 x0 来自 0x1189c8 `-isEnabled:` 调用，参数 key 为槽 0x2390d0 `switch_local_vip`）；#15 为 0x118948 `mov x21,x0`（来自 0x118944 `-isEnabled:`，同一 key 槽 0x2390d0）。→ **NE 判断的就是 `switch_local_vip` key 的读取结果**（与 P1 报告 #14/#15 行为一致）。
- **结论**：key≠0（NE 成立）→ `csel x0,x8,x19,ne` 取 x8 = **max(orig,1)**；key==0 → 取 x19 = **orig**。与 P1 转录一致。
- **#15 与 #14 逐条对比**：四条关键指令机器码完全相同（`7f0600f1` / `68c69f9a` / `bf020071` / `0011939a`），操作数、条件码、顺序**无任何差异**；唯一差异是函数基址与 orig slot（0x2987f8 vs 0x2987f0）。（此处为逐条记录，不以「同构」代替。）

### 1.4 分级裁定

实际指令与 P1 报告转录**完全一致**（操作数、条件码、顺序均一致）→ **#14、#15 维持 DIRECT**，行为描述不变（key≠0 返回 max(orig,1)，key==0 返回 orig）。未发现需修正项。

## 2. 未闭合项

1. #14/#15 的 orig slot（0x2987f8 / 0x2987f0）位于 `__bss`，运行时由 MSHookMessageEx 填入 → **slot 目标地址仍「未证实」**（与本轮无关，沿用 P1）。
2. P1 其余 PARTIAL 行（#2/#3/#4/#6/#8/#9/#13）**本轮未触及，维持 PARTIAL**。
3. 055 接线轮继续冻结；**本轮不批准接线**；全部「静态判定，未运行时核验」。

## 3. HANDOFF §1 记录

> 补证（2026-12-06，依据 `results/task-048-055-p1-correction.md`）：#14/#15 关键指令逐条原始证据已补（canonical VA + 机器码 + 原文）：`cmp x19,#1`（#14 0x1189d8 / #15 0x118954）、`csinc x8,x19,xzr,gt`（0x1189dc / 0x118958）、`cmp w21,#0`（0x1189e0 / 0x11895c）、`csel x0,x8,x19,ne`（0x1189e4 / 0x118960），#15 与 #14 四条机器码完全一致、无差异；**w21 来源闭合**（#14 0x1189cc `mov x21,x0`、#15 0x118948 `mov x21,x0`，均来自 `-isEnabled:` 对 key `switch_local_vip`(0x2390d0) 的调用）→ NE 判断即 local_vip key；实际指令与 P1 转录一致，**#14/#15 维持 DIRECT**。orig slot 目标仍「未证实」；本轮不批准接线；055 接线轮继续冻结。
