# 任务 048-056-P0-B3-CORRECTION-2 — 第 46 条 orig 槽定点核验（只读）

- task_id: 048 · task_revision: 056-P0-B3-CORRECTION-2 · 类型：只读定点核验（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `db36f15f19`（任务书 REV1 推送）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 `task-048-056-p0-b3-correction.md` / `task-048-056-p0-b3.md` / `task-048-056-p0.md` / `task-048-056-p0-correction.md`。

## 0. 基线

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`：2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64 | 4/4 通过（重验） |
| 分析文件 | `/tmp/imgc048/OriginalHush.dylib`：2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| 工具链 | `llvm-objdump` + capstone | 未用 Theos |
| 过程异常（如实记录） | 本轮执行中沙箱 SSH 一次连接中断（`Connection closed by 198.18.33.195`），重连后两文件 SHA/大小复验仍与基线一致，未发生文件漂移 | 无影响 |

## 1. 第 46 条 orig 槽指令级核验（canonical 与分析文件）

**结论先说**：**第 46 条正确的 orig 槽 = `0x299840`（canonical 与分析文件相同），安装点 = `0x155ad0`**。B3-CORRECTION 结果 §1 第 46 行实际发布值是 `0x155ad0 / 0x299840`（安装点/槽），**并未把两者写成同一地址**；任务书 §0 转述的「canonical orig 槽 0x155ad0」与该行原文不符，属**转述误读**，不是扫描器识别错误。

### 1.1 完整指令序列（0x155ab0–0x155ad8，前序 9 条 + 后序 2 条，两文件逐字节相同）

| 地址 | 字节（canon/analysis 同） | 指令 | 说明 |
|---|---|---|---|
| 0x155ab0 | `0e050294` | `bl #0x1d6ee8` | 上一条 MSHook 调用（属前一处 hook） |
| 0x155ab4 | `280900d0` | `adrp x8,#0x27b000` | 取 selref 页 |
| 0x155ab8 | `01d942f9` | `ldr x1,[x8,#0x5b0]`（SELREF `startDetector:`） | selector |
| 0x155abc | `62cb0110` | `adr x2,#0x159428` | **replacement** |
| 0x155ac0 | `1f2003d5` | `nop` | 对齐 |
| 0x155ac4 | `230a0090` | `adrp x3,#0x299000` | 取槽页 |
| 0x155ac8 | `63002191` | `add x3,x3,#0x840` | **x3 = 0x299840 → orig 槽** |
| 0x155acc | `e00315aa` | `mov x0,x21` | receiver |
| **0x155ad0** | `06050294` | **`bl #0x1d6ee8`** | **安装点（MSHookMessageEx）** |
| 0x155ad4 | `805645f9` | `ldr x0,[x20,#0xaa8]` | 后序 |

- 数据流：`adrp x3,#0x299000` @0x155ac4 + `add x3,x3,#0x840` @0x155ac8 → **x3 = 0x299840**，随即 0x155ad0 调 MSHookMessageEx（第 4 参 = orig 输出地址）。安装点是 `bl` 自身地址 0x155ad0，二者不同。
- **槽属性**：`0x299840` 在 canonical 与分析文件均落在 **`__DATA,__bss`**（原始 IMP 保存槽区，其余 23 条槽亦在 0x298xxx–0x299xxx 同区）——不是代码地址、不是临时计算地址。
- 两文件该窗口**逐字节完全相同**（上表字节列）。

### 1.2 误识别原因与对其余 23 条的影响

- 本轮**未发现扫描器误识别**：`adr x2`（repl）、`add x3`（槽）、`bl`（安装点）三项在该窗口内均可正确回溯（回溯窗口 7 条指令即覆盖 0x155abc–0x155acc）。
- 任务书所述「orig 槽与安装点相同」系对结果行「`0x155ad0 | 0x299840`」的转述错误；结果文件原行两列本就不同。
- 对其余 23 条的影响：**无**。逐条计数为 24/24 一对一（§2），且各条 orig 槽地址均在 0x298xxx–0x299xxx 存储区、安装点均在代码区，无第二条出现「安装点=槽」现象。

## 2. 24 个 repl 的匹配计数表

方法：同一扫描器（`bl 0x1d6ee8` 全 `__text`；回溯 `adr x2` / `add x3`）分别对 canonical 与分析文件重跑，按 repl 聚合所有命中（保留列表，不覆盖）。

| # | 类/方法 | repl | 安装点数 c/a | orig 槽数 c/a | 安装点地址 | orig 槽地址 | 重复/多对一 | 结论 |
|---|---|---|---|---|---|---|---|---|
| 1 | BDFingerprintManager `fingerprint` | `0x154604` | 1 / 1 | 1 / 1 | 0x152ec0 / 0x152ec0 | 0x2996b8 / 0x2996b8 | 无 | 一对一、一致 |
| 2 | BDFingerprintManager `getDuDeviceId` | `0x1548b0` | 1 / 1 | 1 / 1 | 0x152f04 / 0x152f04 | 0x2996c8 / 0x2996c8 | 无 | 一对一、一致 |
| 3 | BDFingerprintManager `getShumeiDeviceId` | `0x1546f8` | 1 / 1 | 1 / 1 | 0x152ee4 / 0x152ee4 | 0x2996c0 / 0x2996c0 | 无 | 一对一、一致 |
| 4 | BDFingerprintManager `lastOutSideExtra` | `0x154a68` | 1 / 1 | 1 / 1 | 0x152f24 / 0x152f24 | 0x2996d0 / 0x2996d0 | 无 | 一对一、一致 |
| 5 | BDFingerprintManager `uploadDeviceInfoByLogin` | `0x154084` | 1 / 1 | 1 / 1 | 0x152e04 / 0x152e04 | 0x299698 / 0x299698 | 无 | 一对一、一致 |
| 6 | BDFingerprintManager `uploadDeviceInfoByRegister` | `0x1541c4` | 1 / 1 | 1 / 1 | 0x152e24 / 0x152e24 | 0x2996a0 / 0x2996a0 | 无 | 一对一、一致 |
| 13 | BDJailbreakChecker `checkForkWithCompletion:` | `0x153e84` | 1 / 1 | 1 / 1 | 0x152d70 / 0x152d70 | 0x299688 / 0x299688 | 无 | 一对一、一致 |
| 21 | Bugly `start:config:` | `0x15951c` | 1 / 1 | 1 / 1 | 0x155b3c / 0x155b3c | 0x299848 / 0x299848 | 无 | 一对一、一致 |
| 22 | Bugly `start:config:completeHandler:` | `0x159628` | 1 / 1 | 1 / 1 | 0x155b5c / 0x155b5c | 0x299850 / 0x299850 | 无 | 一对一、一致 |
| 23 | Bugly `startWithConfig:` | `0x159754` | 1 / 1 | 1 / 1 | 0x155b7c / 0x155b7c | 0x299858 / 0x299858 | 无 | 一对一、一致 |
| 24 | DLDeviceFingerprint `getDeviceFingerprint` | `0x154e94` | 1 / 1 | 1 / 1 | 0x152fe0 / 0x152fe0 | 0x2996f8 / 0x2996f8 | 无 | 一对一、一致 |
| 25 | DLDeviceFingerprint `infoClsArray` | `0x154df4` | 1 / 1 | 1 / 1 | 0x152fc0 / 0x152fc0 | 0x2996f0 / 0x2996f0 | 无 | 一对一、一致 |
| 26 | DLDeviceFingerprint `p_deviceInfo` | `0x154d54` | 1 / 1 | 1 / 1 | 0x152fa0 / 0x152fa0 | 0x2996e8 / 0x2996e8 | 无 | 一对一、一致 |
| 27 | DLDeviceFingerprint `p_requestParams` | `0x154cb4` | 1 / 1 | 1 / 1 | 0x152f80 / 0x152f80 | 0x2996e0 / 0x2996e0 | 无 | 一对一、一致 |
| 28 | DLDeviceFingerprint `p_retryUploadDeviceInfoCompletion:` | `0x154494` | 1 / 1 | 1 / 1 | 0x152e70 / 0x152e70 | 0x2996b0 / 0x2996b0 | 无 | 一对一、一致 |
| 29 | DLDeviceFingerprint `p_uploadRequest:completion:` | `0x154304` | 1 / 1 | 1 / 1 | 0x152e50 / 0x152e50 | 0x2996a8 / 0x2996a8 | 无 | 一对一、一致 |
| 43 | SmAntiFraud `check:` | `0x159324` | 1 / 1 | 1 / 1 | 0x155ab0 / 0x155ab0 | 0x299838 / 0x299838 | 无 | 一对一、一致 |
| 44 | SmAntiFraud `getDeviceId` | `0x158b8c` | 1 / 1 | 1 / 1 | 0x155a4c / 0x155a4c | 0x299828 / 0x299828 | 无 | 一对一、一致 |
| 45 | SmAntiFraud `getVdata` | `0x159230` | 1 / 1 | 1 / 1 | 0x155a6c / 0x155a6c | 0x299830 / 0x299830 | 无 | 一对一、一致 |
| 46 | SmAntiFraud `startDetector:` | `0x159428` | 1 / 1 | 1 / 1 | 0x155ad0 / 0x155ad0 | 0x299840 / 0x299840 | 无 | 一对一、一致 |
| 47 | TXUGCLicenseChecker `isEnterpriseFunctionSupport` | `0x11cee0` | 1 / 1 | 1 / 1 | 0x116ba8 / 0x116ba8 | 0x298a90 / 0x298a90 | 无 | 一对一、一致 |
| 48 | TXUGCLicenseChecker `isIMPluginFunctionSupport` | `0x11cf74` | 1 / 1 | 1 / 1 | 0x116bc8 / 0x116bc8 | 0x298a98 / 0x298a98 | 无 | 一对一、一致 |
| 49 | TXUGCLicenseChecker `isSimpleFunctionSupport` | `0x11cdb8` | 1 / 1 | 1 / 1 | 0x116b68 / 0x116b68 | 0x298a80 / 0x298a80 | 无 | 一对一、一致 |
| 50 | TXUGCLicenseChecker `isStandardFunctionSupport` | `0x11ce4c` | 1 / 1 | 1 / 1 | 0x116b88 / 0x116b88 | 0x298a88 / 0x298a88 | 无 | 一对一、一致 |

- **结论：24/24 一对一，无重复、无多对一**（canonical 与分析文件两侧安装点数、orig 槽数均为 1，地址列表逐项相同）。第 46 条按 §1 核验值 `安装点 0x155ad0 / orig 槽 0x299840` 填入。

## 3. 扫描器可审计信息

- 脚本：`/tmp/v46.py`（本轮使用的同算法脚本，沙盒路径），SHA-256 `0d1ca596a4347cce9022bc661c1440802c9d4aa61024be245ea5ae9859be50cc`；上一轮记录脚本 `/tmp/b3_tbl.py` 仍存在，SHA-256 `707c6b14af2b14937cf197f4226459626fe9fde526b4c1ad0c62265515a38cb9`。
- 实际命令：`echo <base64> | base64 -d > /tmp/v46.py; python3 /tmp/v46.py`（脚本内输入路径写死为 `/tmp/imgc048/OriginalHush.dylib` 与 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，输出至 `/tmp/t24c.md`）。
- 方法标识：桩地址 `0x1d6ee8`（`_MSHookMessageEx`）；回溯窗口 **7 条指令**（`state[-7:-1]`）；识别规则 `adr x2`（replacement）、`add x3, page, #imm`（orig 槽，页来自 `adrp`）；安装点 = `bl` 指令地址。与 B3-CORRECTION §0/§1 记录一致，**无差异**。

## 4. 证据状态更新

| 项 | 状态 |
|---|---|
| 第 46 条 orig 槽 | **0x299840（canonical + 分析文件一致，__bss 存储槽，指令级证实）**；安装点 0x155ad0 |
| 24 条地址对表 | 24/24 一对一一致；第 46 行原发布值即正确 |
| 26 key 存在性/唯一性 | 维持已闭合（不重列） |
| B4 措辞降级 | 维持已闭合（不重列） |
| 056-P0 分类/停止规则/0 候选 | 维持；**056-P0 维持「阶段性通过」，不得记「完整通过」** |

## 5. 未闭合项

1. E-C11、E-C17、E-C14 维持未闭合；其余 056 表项保持原分级。
2. B4 的「是否同一精确版本的不同构建/处理产物、4 处差异性质、尾部附加数据内容」维持 UNKNOWN（本轮不扩大）。
3. 全部条目「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 6. HANDOFF §1 记录（按 §4 修正措辞，不得预写完成结论）

> 核验（2026-12-05，依据 `results/task-048-056-p0-b3-correction-2.md`）：三项补证中，26 key 存在性/唯一性统计已闭合，B4 措辞降级已闭合；24 条非零 hook 地址对表已完成，**第 46 条经指令级核验：orig 槽为 `0x299840`（__bss 存储槽），安装点为 `0x155ad0`，二者不同；B3-CORRECTION 结果 §1 原行发布值即为 `0x155ad0 / 0x299840`，任务书 §0 所述「orig 槽 0x155ad0」系转述误读，扫描器未见误识别**；其余 23 条无同类异常，24/24 一对一、两文件逐项一致。该项核验结果待窄审确认。056-P0 当前维持此前阶段性通过状态，不得记完整通过。扫描器可审计信息（脚本路径/SHA、命令、方法标识）已补齐。
