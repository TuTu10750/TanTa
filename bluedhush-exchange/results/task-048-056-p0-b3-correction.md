# 任务 048-056-P0-B3-CORRECTION — 056-P0-B3 定点补证（只读）

- task_id: 048 · task_revision: 056-P0-B3-CORRECTION · 类型：只读定点补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `67b5752381`（056-P0-B3-CORRECTION 任务书 REV1 推送，2026-12-05T10:26:54Z = 18:26:54 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 `results/task-048-056-p0-b3.md`（`757f0739…`）、`results/task-048-056-p0.md`（`a9518491…`）、`results/task-048-056-p0-correction.md`（`0bbe1b6b…`）。

## 0. 基线

| 项 | 实测 | 结果 |
|---|---|---|
| canonical 路径 | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 存在 |
| canonical 四项 | 2,826,832 B / SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64 | **4/4 通过**（重验，非仅凭报告） |
| 分析文件 | `/tmp/imgc048/OriginalHush.dylib`：2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | **与 B3 基线逐字节一致**（大小+SHA 均一致）→ 可作为 §1 对照值 |
| 工具链 | `llvm-objdump` + capstone；安装器扫描命令 = 全 `__text` 扫 `bl 0x1d6ee8`，取前序 `adr x2`（replacement）与 `add x3,page,#imm`（orig 槽），记录 `bl` 地址为安装点 | 未用 Theos |
| 结束时间 | B3 照原样「未核实」 | 未推算、未补造 |

## 1. 补证 1：24 条非零 hook 逐项安装点与 orig 槽地址对表

**方法记录**（可审计）：对两个文件分别执行同一脚本 `b3c_tbl.py`，核心为 capstone 全 `__text` 扫描：识别 `bl #0x1d6ee8`（MSHookMessageEx 桩）调用点，回溯最近 7 条指令取 `adr x2, #<repl>` 与 `add x3, <adrp页>, #<imm>`（orig 槽），输出 repl→(slot, 安装点)。两文件扫描计数：**分析文件 619 / canonical 619**（与 B3 一致，不重数总数结论）。

| # | 类/方法 | repl | canonical 安装点 | canonical orig 槽 | 分析文件安装点（同法重跑） | 分析文件 orig 槽（同法重跑） | 读 key | 结论 |
|---|---|---|---|---|---|---|---|---|
| 1 | BDFingerprintManager `fingerprint` | `0x154604` | 0x152ec0 | 0x2996b8 | 0x152ec0 | 0x2996b8 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8) | 一致 |
| 2 | BDFingerprintManager `getDuDeviceId` | `0x1548b0` | 0x152f04 | 0x2996c8 | 0x152f04 | 0x2996c8 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288) | 一致 |
| 3 | BDFingerprintManager `getShumeiDeviceId` | `0x1546f8` | 0x152ee4 | 0x2996c0 | 0x152ee4 | 0x2996c0 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288) | 一致 |
| 4 | BDFingerprintManager `lastOutSideExtra` | `0x154a68` | 0x152f24 | 0x2996d0 | 0x152f24 | 0x2996d0 | switch_device_empty(0x239290) | 一致 |
| 5 | BDFingerprintManager `uploadDeviceInfoByLogin` | `0x154084` | 0x152e04 | 0x299698 | 0x152e04 | 0x299698 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) | 一致 |
| 6 | BDFingerprintManager `uploadDeviceInfoByRegister` | `0x1541c4` | 0x152e24 | 0x2996a0 | 0x152e24 | 0x2996a0 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) | 一致 |
| 13 | BDJailbreakChecker `checkForkWithCompletion:` | `0x153e84` | 0x152d70 | 0x299688 | 0x152d70 | 0x299688 | switch_bypass_jailbreak(0x239280); switch_risk_login_bypass(0x2390a8) | 一致 |
| 21 | Bugly `start:config:` | `0x15951c` | 0x155b3c | 0x299848 | 0x155b3c | 0x299848 | switch_bugly_off(0x2392a8) | 一致 |
| 22 | Bugly `start:config:completeHandler:` | `0x159628` | 0x155b5c | 0x299850 | 0x155b5c | 0x299850 | switch_bugly_off(0x2392a8) | 一致 |
| 23 | Bugly `startWithConfig:` | `0x159754` | 0x155b7c | 0x299858 | 0x155b7c | 0x299858 | switch_bugly_off(0x2392a8) | 一致 |
| 24 | DLDeviceFingerprint `getDeviceFingerprint` | `0x154e94` | 0x152fe0 | 0x2996f8 | 0x152fe0 | 0x2996f8 | switch_device_empty(0x239290) | 一致 |
| 25 | DLDeviceFingerprint `infoClsArray` | `0x154df4` | 0x152fc0 | 0x2996f0 | 0x152fc0 | 0x2996f0 | switch_device_empty(0x239290) | 一致 |
| 26 | DLDeviceFingerprint `p_deviceInfo` | `0x154d54` | 0x152fa0 | 0x2996e8 | 0x152fa0 | 0x2996e8 | switch_device_empty(0x239290) | 一致 |
| 27 | DLDeviceFingerprint `p_requestParams` | `0x154cb4` | 0x152f80 | 0x2996e0 | 0x152f80 | 0x2996e0 | switch_device_empty(0x239290) | 一致 |
| 28 | DLDeviceFingerprint `p_retryUploadDeviceInfoCompletion:` | `0x154494` | 0x152e70 | 0x2996b0 | 0x152e70 | 0x2996b0 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) | 一致 |
| 29 | DLDeviceFingerprint `p_uploadRequest:completion:` | `0x154304` | 0x152e50 | 0x2996a8 | 0x152e50 | 0x2996a8 | switch_device_intercept(0x239298); switch_block_device_upload(0x239278) | 一致 |
| 43 | SmAntiFraud `check:` | `0x159324` | 0x155ab0 | 0x299838 | 0x155ab0 | 0x299838 | switch_device_intercept(0x239298) | 一致 |
| 44 | SmAntiFraud `getDeviceId` | `0x158b8c` | 0x155a4c | 0x299828 | 0x155a4c | 0x299828 | switch_device_empty(0x239290); switch_risk_login_bypass(0x2390a8); switch_device_fake(0x239288); runtime_fake_device_id(0x2392a0) | 一致 |
| 45 | SmAntiFraud `getVdata` | `0x159230` | 0x155a6c | 0x299830 | 0x155a6c | 0x299830 | switch_risk_login_bypass(0x2390a8) | 一致 |
| 46 | SmAntiFraud `startDetector:` | `0x159428` | 0x155ad0 | 0x299840 | 0x155ad0 | 0x299840 | switch_device_intercept(0x239298) | 一致 |
| 47 | TXUGCLicenseChecker `isEnterpriseFunctionSupport` | `0x11cee0` | 0x116ba8 | 0x298a90 | 0x116ba8 | 0x298a90 | —（无 key） | 一致 |
| 48 | TXUGCLicenseChecker `isIMPluginFunctionSupport` | `0x11cf74` | 0x116bc8 | 0x298a98 | 0x116bc8 | 0x298a98 | —（无 key） | 一致 |
| 49 | TXUGCLicenseChecker `isSimpleFunctionSupport` | `0x11cdb8` | 0x116b68 | 0x298a80 | 0x116b68 | 0x298a80 | —（无 key） | 一致 |
| 50 | TXUGCLicenseChecker `isStandardFunctionSupport` | `0x11ce4c` | 0x116b88 | 0x298a88 | 0x116b88 | 0x298a88 | —（无 key） | 一致 |

- **逐条结论**：24/24 **一致**（安装点地址与 orig 槽地址两列在两文件完全相同；读 key 沿用 B3 原值）。**无多重安装点/多重 orig 槽**（每 repl 在扫描结果中唯一）。
- 对照值来源：分析文件与本轮 canonical 均按上述同一方法**现场重跑**得到，**未从 056-P0 结果文件抄录、未把 B3 的「相同」二字当地址**（056-P0 §1 原本就只记 repl/函数长/读 key，未记逐行安装点与槽）。

## 2. 补证 2：26 key 存在性与唯一性统计

计数口径：对象为 B3 结果 §2(b) 的 26 项；「存在」= 该地址在 canonical 内可解析出对应 CFString 对象 / 全局槽对象；「唯一」= 26 个地址互不相同、无一对多映射（每 key 的槽列表长度必须为 1）。

| 项 | 存在 | 唯一 | 重复/缺失 | 异常 |
|---|---|---|---|---|
| CFString 对象 | **26/26** | **26/26** | 0 | 0（逐项均为单值） |
| 全局槽 | **26/26** | **26/26** | 0 | 0（每 key 的 `slots` 长度均为 1，无多重槽） |

- 地址沿用 B3 §2(b) 原值（#1 0x243eb8/0x239068 … #26 0x2445d8/0x239230），本轮在 canonical 上重新解析验证，未发现重复地址、未解析地址或一对多映射。

## 3. 补证 3：B4 版本关系结论措辞降级（逐字采用）

> 两文件均标记为 5.19.4，且代码布局高度一致；完整 `__text` 比对发现 19 字节、4 处差异，均不在本轮证据区。两文件确定不是同一文件。现有证据支持其属于同一 5.19.4 版本谱系的不同产物，但是否为同一精确版本的不同构建/处理产物尚未证实，记 UNKNOWN。4 处代码差异的性质及尾部附加数据内容均记 UNKNOWN。

**分层依据**：

| 层 | 内容 |
|---|---|
| **已证实** | 两文件不是同一文件；版本标记均为 5.19.4；26 个 section 布局（大小+偏移）一致；`__text` 全量 1,911,064 B 逐字节比对仅 4 处、19 字节差异；本轮证据区（24 hook / 26 key / 3 getter / 2 literal）地址级内容复核一致 |
| **工作性判断（不得写成已证实）** | 两者属于同一 5.19.4 版本谱系的不同产物 |
| **仍 UNKNOWN** | 是否为同一精确版本的不同构建/处理产物；哪一方代码被修改；尾部附加数据（279,720 vs 113,592 B，差 166,128 B）的来源与内容 |

- 本轮**未扩大比对范围**（未做全文件逐字节比较，未重复分析证据区函数）；B3 结果文件**未改写**，修正结论只落在本文件。

## 4. 证据状态更新（补证后）

| 项 | 状态 |
|---|---|
| 24 条非零 hook 的 repl/安装点/orig 槽/读 key | **canonical DIRECT**（本轮逐项地址对表，24/24 一致） |
| 安装点总数 619 | 维持（引用 B3，未重数） |
| 26 key CFString/槽/xref | **canonical DIRECT**（26/26，存在/唯一统计已落表） |
| 3 getter（宿主 types + dylib 侧） | 维持 B3 结论（宿主证据不标 canonical DIRECT；dylib 侧一致） |
| 两处新增 literal | 维持 B3（canonical DIRECT） |
| B4 版本关系 | 按 §3 降级：同谱系不同产物为工作性判断；精确构建关系 UNKNOWN |
| 056-P0 分类/停止规则/0 候选 | 维持（不重审） |

## 5. 未闭合项

1. B4：是否为同一精确版本的不同构建/处理产物、4 处代码差异性质（哪一方被修改）、尾部 166,128 B 附加数据内容 → **UNKNOWN**。
2. E-C11、E-C17、E-C14 维持未闭合；其余 056 表项保持原分级。
3. 全部条目「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。
4. 056-P0 即使本轮补证通过也只记「阶段性通过」，不得记「完整通过」。

## 6. HANDOFF §1 记录（按条件模板填写实际结果）

> 补证（2026-12-05，依据 `results/task-048-056-p0-b3-correction.md`）：canonical 四项重验通过；分析文件大小/SHA 与 B3 基线一致。**三项补证完成**：① 24 条非零 hook 逐项地址对表——两文件用同一安装器扫描（`bl 0x1d6ee8`，各 619 处）现场重跑，24/24 的安装点地址与 orig 槽地址完全一致（canonical DIRECT），无多重安装点/槽；② 26 key 存在性/唯一性统计——CFString 26/26 存在、26/26 唯一，全局槽 26/26 存在、26/26 唯一，重复/缺失 0、异常 0；③ B4 措辞已降级为「两文件均标记 5.19.4、布局高度一致、`__text` 仅 19 B/4 处差异且不在证据区、确定不是同一文件；同属 5.19.4 谱系不同产物为工作性判断；是否同一精确版本的不同构建/处理产物、4 处差异性质、尾部附加数据内容均 UNKNOWN」。056-P0 分类/停止规则/0 候选维持，不重审；E-C11/E-C17/E-C14 未闭合；未接线/未编译/未产包/-47 零改动；全部静态判定。**056-P0 仅可记「阶段性通过」，不得记「完整通过」。**
