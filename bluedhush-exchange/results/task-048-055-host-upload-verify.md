# 任务 048-055-HOST-UPLOAD-VERIFY — 上传宿主文件身份核验（只读）

- task_id: 048 · task_revision: 055-HOST-UPLOAD-VERIFY · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `b9261dba11`（055-HOST-UPLOAD-VERIFY 任务书推送，2026-12-05T13:05:14Z = 21:05:14 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写任何已有结果文件；只读解包到临时目录，原 IPA 未改动。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / `4C4C4458-…3DFD` / arm64 | **4/4 通过** |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致（未漂移） |
| 工具链 | `llvm-objdump` + capstone + python(zipfile/plistlib) | 未用 Theos |

## 1. 上传文件识别

| 项 | 实测 |
|---|---|
| 完整文件名 | `Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`（未截断） |
| 目录 | `/root/bluedhush/`（该目录仅此 IPA + `BluedHush_5.19.4_1031-0011.dylib`） |
| 精确大小 | **247,569,909 B**（界面 236.1 MB ≈ 236.1 MiB，吻合） |
| 完整 SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 前 16 字节 magic | `504b0304`（ZIP）→ 容器类型：**IPA（ZIP 结构）** |
| 稳定性核验 | 间隔 3 秒两次 `stat`：大小恒 247,569,909 B、mtime 恒 `1796473652`（= 2026-12-05 20:27）；无第二候选文件 → 判定上传已完成、文件稳定后计算 SHA |

## 2. 容器解包（只读，临时目录隔离）

| 项 | 实测 |
|---|---|
| 容器条目数 | **4,097** |
| 顶层 app | `Payload/Blued.app/` |
| Info.plist | `Payload/Blued.app/Info.plist`（存在，XML plist） |
| **CFBundleIdentifier** | `com.danlan.xiaolan` |
| **CFBundleName** | `Blued` |
| **CFBundleShortVersionString** | **`7.50.3`** |
| CFBundleVersion | `0` |
| CFBundleExecutable | `Blued` |
| MinimumOSVersion | `13` |
| 不安全路径检查 | 绝对路径 / `..` 段：**0 条**（无路径穿越、无符号链接逃逸；解包仅写 `/tmp/uv_work/` 新建独立目录，未覆盖原文件、未执行归档内任何程序） |
| 提取的可执行文件 | `/tmp/uv_work/Blued`（`Payload/Blued.app/Blued`） |

## 3. 内层可执行文件身份核验

| 项 | 实测值 | 与既定 7.50.3 对照 |
|---|---|---|
| 精确大小 | **161,699,808 B** | 与任务书「预期 247,569,909 B（脱壳可执行文件本身）」**不吻合**——247,569,909 B 实为**IPA 容器**大小；可执行文件本身为 161,699,808 B（该差异已解释，非缺失证据） |
| 完整 SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | — |
| magic / cputype | `MH_MAGIC_64` / `ARM64`（magic 字节 `cffaedfe0c000001`） | 吻合 arm64 |
| filetype | **EXECUTE**（iOS app 主可执行） | 吻合 |
| ncmds / sizeofcmds | 146 / 15,440 | — |
| LC_UUID | `5011EF41-3065-3A51-9104-C30C54190D58` | — |
| `__text` | VMA 0x100004000、大小 104,932,312（0x064123d8）、文件偏移 16,384 | — |
| `__objc_classlist` | **14,839** 个类（section 大小 0x1cfb8 ÷ 8；python 解析同值） | — |
| `__info_plist` 段 | 主可执行内不存在；版本值来自 **app 包 Info.plist**（§2） | — |
| 版本串 `7.50.3` | 主可执行内 UTF-8 **0**、UTF-16LE **0**（版本只存在于 Info.plist，属正常） | 版本确认依据 = Info.plist 精确字段 `7.50.3`（DIRECT） |
| 5 个指定类 | BDPrivilegeService ✔ / BDShadowPrivilegeController ✔ / BDVIPPrivilegeConfigModel ✔ / BDPhotoBrowserBasicCell ✔ / BDGlobalConfig ✔ | **5/5** |

- **与 `/tmp/imgc048/Blued` 的关系（旁证，不影响本轮结论）**：二者**大小相同（161,699,808 B）、LC_UUID 相同（5011EF41-…）、`__text` 大小相同、classlist 同为 14,839、5 类同命中**；但 `/tmp/imgc048/Blued` 的 filetype 为 **DYLIB**、ncmds 153、SHA `47a49b32…`，而 IPA 内层为 **EXECUTE**、ncmds 146、SHA `fa5d65e2…` → **不是同一文件**（同一二进制谱系的两种封装/改写），此前无法从它取版本值的原因即版本只在 app 包 Info.plist 中。

## 4. 结论闭合

**(a) 已确认的 7.50.3 宿主**

- 路径：`/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`（容器）；内层可执行文件解包于 `/tmp/uv_work/Blued`（临时目录，**不持久**）。
- 精确大小：容器 247,569,909 B；内层可执行文件 **161,699,808 B**。
- 完整 SHA-256：容器 `0f77a037…14d946`；内层可执行文件 `fa5d65e2…64561`。
- **版本值 `7.50.3`，来源 = `Payload/Blued.app/Info.plist` 的 `CFBundleShortVersionString` 字段（DIRECT）**；主可执行内无版本串（0 命中），故不使用串命中作版本依据。
- 身份佐证：arm64 / EXECUTE / classlist 14,839 / 5 类 5/5 / bundle id `com.danlan.xiaolan`。

→ **types 恢复可在下一轮以此文件为准进行**；本轮不做 types。055 接线轮在 types 恢复完成并通过审查前**继续冻结**。

## 5. 未闭合项

1. 提取的可执行文件位于 `/tmp/uv_work/`（临时），沙盒重启可能丢失；下一轮 types 恢复前若丢失，需重新从 IPA 解包（原 IPA 在沙盒内，SHA 已记录）。
2. 055 接线轮冻结维持（types 15/15 UNKNOWN）。
3. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 6. HANDOFF §1 记录

> 核验（2026-12-05，依据 `results/task-048-055-host-upload-verify.md`）：上传文件已核验——完整名 `Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，**247,569,909 B**，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`，ZIP/IPA；稳定性经双次 stat（大小与 mtime 恒定）确认。解包 4,097 条目 → `Payload/Blued.app/Info.plist`：**bundle id `com.danlan.xiaolan`、CFBundleShortVersionString `7.50.3`**、CFBundleVersion 0、Executable `Blued`；无路径穿越（0 条）。内层可执行 **161,699,808 B / SHA `fa5d65e2…64561` / MH_MAGIC_64 ARM64 EXECUTE / ncmds 146 / LC_UUID `5011EF41-…` / __text 0x064123d8 / classlist 14,839 / 5 类 5/5**。**结论 (a)：已确认的 7.50.3 宿主**——版本值来源为 Info.plist 精确字段（主可执行内 7.50.3 UTF-8/UTF-16 均 0 命中）；任务书预期 247,569,909 B 实为容器大小，可执行文件本身为 161,699,808 B（差异已解释）。types 恢复可在下一轮以此文件为准；055 接线轮在 types 恢复通过前继续冻结。
