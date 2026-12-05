# 任务 048-055-P1-CORRECTION-2 — 工具记录澄清（只读增量）

- task_id: 048 · task_revision: 055-P1-CORRECTION-2 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `3aa55d305d`（055-P1-CORRECTION-2 任务书推送，2026-12-05T17:32:56Z = 01:32:56 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只澄清工具使用记录；未重跑 P1、未反汇编 #14/#15 之外的行；**本轮不批准接线**。

## 0. 身份核验（全部通过）

| 项 | 实测 | 结果 |
|---|---|---|
| canonical（唯一地址底本） | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 通过 |
| 分析文件（仅参照） | `/tmp/imgc048/OriginalHush.dylib`，2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / LC_UUID 同（完整）/ arm64 | 通过 |
| P1-CORRECTION 结果（底本） | `results/task-048-055-p1-correction.md`，6,883 B / `adf9fd8cdbe1ce2fcb173017a183229ccc4dc1f49a3ec3fabd473aa94f6e3c4f` | 一致 |
| P1 结果 | `66c1e07a9456994e9c0a48049ca64e6a7da89d7d0d4156670a592769e4195b01`（13,125 B） | 一致 |
| 055-P0 / CORRECTION / TYPES-RECOVERY | `6f019106…73641` / `43366a72…3793e` / `f689cdec…21944` | 一致 |
| 宿主 IPA | 247,569,909 B / `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 一致 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B / `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | 一致 |

## 1. 工具记录澄清

### 1.1 核实实际工具链（以 P1-CORRECTION 轮实际执行为准）

- 脚本 `/tmp/p1c.py` **仍在沙盒**，SHA-256 = `455fcf708ac09b0065e708ac3bd411b4600d037d2892a407dbab035c9f9886db`（与 P1-CORRECTION 记录一致，未漂移）。
- 脚本源码实读：仅 `from capstone import *` + `Cs(CS_ARCH_ARM64, CS_MODE_ARM)` 做反汇编；Mach-O section 表由 `annotate.Annot`（基于 `macho_objc` MachO 解析，非 llvm-objdump）读取；机器码由 `code[addr-tm:addr-tm+4].hex()` **直接按文件偏移取字节**。**脚本内 `llvm` 出现次数 = 0**。
- Capstone 版本：**5.0.7**。

**结论（三选一 → 选「仅 Capstone」）**：(a) 反汇编主分析 = **Capstone 5.0.7**；(b) llvm-objdump **在本轮未实际使用**；(c) 上轮报告「底层 llvm-objdump」一句为**误记**——本轮予以更正：**P1-CORRECTION 的 #14/#15 指令证据完全来自 Capstone 反汇编 + 直接文件字节提取，未调用 llvm-objdump**。

### 1.2 实际命令与参数（逐行记录）

- 主分析（#14/#15 指令与机器码）：`python3 /tmp/p1c.py`（脚本 SHA-256 `455fcf708ac09b0065e708ac3bd411b4600d037d2892a407dbab035c9f9886db`；Capstone 5.0.7；ARM64/ARM 模式；`skipdata=True`）。
- Mach-O section/地址换算：`annotate.Annot('/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib', ...)` — 取 `__TEXT,__text` 的 VA 与文件偏移，VA→文件偏移换算后直接切 4 字节取机器码。
- llvm-objdump：**未使用**（另：本轮尝试 `llvm-objdump --macho --disassemble --start-address/--stop-address` 时观察到该版本对 Mach-O **不遵守 start/stop 区间**（输出落到 0x1d68f8 桩区），故不作为指令级证据来源；机器码真值以文件原始字节为准，Capstone 与文件字节同源）。

### 1.3 一致性核对（四条 × 两行，VA + 机器码）

| 行 | `cmp x19,#1` | `csinc x8,x19,xzr,gt` | `cmp w21,#0` | `csel x0,x8,x19,ne` | 与 P1-CORRECTION 一致 |
|---|---|---|---|---|---|
| #14 | 0x1189d8 `7f0600f1` | 0x1189dc `68c69f9a` | 0x1189e0 `bf020071` | 0x1189e4 `0011939a` | **一致** |
| #15 | 0x118954 `7f0600f1` | 0x118958 `68c69f9a` | 0x11895c `bf020071` | 0x118960 `0011939a` | **一致** |

- 逐条 VA 与机器码与 P1-CORRECTION §1 记录**完全相同**；#15 与 #14 四条机器码一致（无差异）。**故维持原指令、行为与分级：#14/#15 = DIRECT**，行为（key≠0 返回 max(orig,1)，key==0 返回 orig；w21 = isEnabled(switch_local_vip)）不变。
- **未发现原记录确有错误**（唯一更正为工具表述「底层 llvm-objdump」→「Capstone」，不影响指令/机器码/行为/分级）。

## 2. 未闭合项

1. #14/#15 的 orig slot（0x2987f8 / 0x2987f0）在 `__bss`、目标仍「未证实」（沿用 P1）。
2. P1 其余 PARTIAL 行（#2/#3/#4/#6/#8/#9/#13）未触及、维持 PARTIAL。
3. 055 接线轮继续冻结；**本轮不批准接线**；全部「静态判定，未运行时核验」。

## 3. HANDOFF §1 记录

> 补证（2026-12-06，依据 `results/task-048-055-p1-correction-2.md`）：工具记录已澄清——`/tmp/p1c.py`（SHA `455fcf70…886db`）实际**只用 Capstone 5.0.7**（ARM64），Mach-O section 由 annotate/MachO 解析、机器码按文件字节直取；**llvm-objdump 本轮未使用，上轮「底层 llvm-objdump」为误记，已更正**（另注：该 llvm-objdump 版本对 Mach-O 不遵守 --start/--stop，不作指令级证据）。一致性核对：#14（0x1189d8/0x1189dc/0x1189e0/0x1189e4）与 #15（0x118954/0x118958/0x11895c/0x118960）四条 VA + 机器码与 P1-CORRECTION 记录完全一致 → **指令/行为/分级不变，#14/#15 维持 DIRECT**。orig slot 目标仍「未证实」；P1 其余 PARTIAL 行维持；055 接线轮继续冻结，本轮不批准接线。
