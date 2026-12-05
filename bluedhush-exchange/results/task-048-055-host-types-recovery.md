# 任务 048-055-HOST-TYPES-RECOVERY — 055-P0 十五行宿主 types 恢复（只读）REV1

- task_id: 048 · task_revision: 055-HOST-TYPES-RECOVERY-REV1 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `5e3905b4b5`（TYPES-RECOVERY 任务书推送，2026-12-05T15:53:30Z = 23:53:30 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只恢复 15 行 types；未重做 055-P0 的 replacement 存在性核验、未重数 switch_local_vip 的 15 处 xref、未重做归属判定；**本轮不批准接线**。

## 0. 身份核验（全部通过）

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 4/4 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 一致 |
| 055-P0 结果 | `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641`（11,697 B） | 一致 |
| 055-P0-CORRECTION 结果 | `43366a7239959e727eaa54954f2795307f3b6a7cd76a2f0cedb7bef309c3793e`（64 位完整，5,158 B） | 一致 |
| UPLOAD-VERIFY 结果 | `64523dbeca694dd728fe81707b5ea3a083274544611fa2d764aece18431fb948`（6,725 B） | 一致 |
| UPLOAD-VERIFY-CORRECTION | `0f25c9a9c194d189ce2bab8e019723327eca794b9c75836d8301f832571ef228`（4,162 行 / 303,492 B） | 一致 |
| UPLOAD-VERIFY-CORRECTION-2 | `0cf4196ba708c3fd3be3ad277a6c08f8ccdd9d98dbaf588740c5dbe68337c48a`（5,407 B） | 一致 |
| 宿主 IPA（完整绝对路径） | `/root/bluedhush/Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，247,569,909 B / `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 一致 |
| 内层可执行 | `/tmp/uv_work/Blued` 存在：161,699,808 B / `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | 一致（无需重解包） |

## 1. 十五行 types 恢复（宿主内层可执行 class_ro / metaclass_ro）

**方法**：对 `/tmp/uv_work/Blued`（已确认 7.50.3 宿主）读 `__DATA_CONST,__objc_classlist` 定位三个类的 class 对象 → 取 class_ro（`class->ro`，`data & ~7`）与 metaclass_ro（`class->isa->ro`）；逐类扫描方法列表（`ro+0x20` → methodlist，相对/绝对表均解析），按 selector 精确匹配；**types 字符串逐字抄录，未转写、未按模板补全、未按方法名推断、未用原版/SDK 值替代**。**逐行记录实际命中于 class_ro 还是 metaclass_ro。**

**类定位（DIRECT）**：BDPrivilegeService（class 0x108f43090 / ro 0x10875f4e0 / isa 0x108f430b8 / metaclass_ro 0x10875f498）；BDShadowPrivilegeController（class 0x108d0dee0 / ro 0x107fa51f8 / isa 0x108d0df08 / metaclass_ro 0x107fa3cc8）；BDVIPPrivilegeConfigModel（class 0x108d383e0 / ro 0x108139b80 / isa 0x108d38408 / metaclass_ro 0x1081390d0）。

| # | 类 | 方法 | repl（原版侧行标识） | 元数据来源 | 方法 entry | types 原文（逐字） | 分级 |
|---|---|---|---|---|---|---|---|
| 1 | BDPrivilegeService | `canGotoSecondLevelViewWithPid:` | 0x11c4a0 | metaclass_ro | 0x10875f378 | `B24@0:8q16` | **DIRECT** |
| 2 | BDPrivilegeService | `isHavingSomePrivilege` | 0xd7d78 | metaclass_ro | 0x10875f450 | `B16@0:8` | **DIRECT** |
| 3 | BDPrivilegeService | `isHavingThePrivilege:` | 0xd7cf4 | metaclass_ro | 0x10875f390 | `B24@0:8q16` | **DIRECT** |
| 4 | BDPrivilegeService | `needToBuyPrivilege:sender:` | 0xd7dfc | metaclass_ro | 0x10875f438 | `v32@0:8q16@24` | **DIRECT** |
| 5 | BDShadowPrivilegeController | `distanceFromLocation` | 0xbac08 | class_ro | 0x107fa3ec8 | `d16@0:8` | **DIRECT** |
| 6 | BDShadowPrivilegeController | `inserShadowSetRecordWithKeyword:` | 0xba6c0 | class_ro | 0x107fa4180 | `v24@0:8@16` | **DIRECT** |
| 7 | BDShadowPrivilegeController | `p_confirmAction` | 0xba5b8 | class_ro | 0x107fa42b8 | `v16@0:8` | **DIRECT** |
| 8 | BDShadowPrivilegeController | `selectApplePlacemark:` | 0xba2e0 | class_ro | 0x107fa4060 | `v24@0:8@16` | **DIRECT** |
| 9 | BDShadowPrivilegeController | `selectGaodePOI:` | 0xba0e4 | class_ro | 0x107fa4078 | `v24@0:8@16` | **DIRECT** |
| 10 | BDVIPPrivilegeConfigModel | `is_filter_ads` | 0x11885c | class_ro | 0x108139600 | `q16@0:8` | **DIRECT** |
| 11 | BDVIPPrivilegeConfigModel | `is_global_view_secretly` | 0x117398 | class_ro | 0x108139210 | `q16@0:8` | **DIRECT** |
| 12 | BDVIPPrivilegeConfigModel | `is_improve_backlist` | 0x1187c8 | class_ro | 0x1081393f0 | `q16@0:8` | **DIRECT** |
| 13 | BDVIPPrivilegeConfigModel | `is_view_secretly` | 0x118724 | class_ro | 0x108139240 | `q16@0:8` | **DIRECT** |
| 14 | BDVIPPrivilegeConfigModel | `is_vip_annual_mark` | 0x118974 | class_ro | 0x1081394e0 | `q16@0:8` | **DIRECT** |
| 15 | BDVIPPrivilegeConfigModel | `is_vip_mark` | 0x1188f0 | class_ro | 0x108139480 | `q16@0:8` | **DIRECT** |

- **15/15 全部 DIRECT**（类存在 + 方法存在 + types 原文读出）；其中 #1–#4 为**类方法**（命中 metaclass_ro），#5–#15 为**实例方法**（命中 class_ro）。
- types 关键事实（供接线轮参考，不在本轮使用）：#1/#3 `B24@0:8q16`（BOOL，第二参 int64）、#2 `B16@0:8`（BOOL）、#4 `v32@0:8q16@24`（void，int64 + 对象）、#5 `d16@0:8`（double）、#6/#8/#9 `v24@0:8@16`、#7 `v16@0:8`、#10–#15 `q16@0:8`（int64 返回）。
- **实际命令与工具**：`python3 /tmp/tr.py`（SHA-256 `ff4b17f02d342058b2093e9617f5ff8b09ca792418c22b542e4f1fa91e5d4637`）——基于 `/tmp/imgc048/annotate.py` 的 MachO 读取（`__objc_classlist` → class/ro/isa/metaclass_ro → methodlist 解析）；`python3 /tmp/roaddr.py`（SHA-256 `61d7192185ad1b409222f37106ec07400a6b8ccf46b4e98754dc879742197501`）取类 ro/isa/metaclass_ro 地址；备用字段核对用 `llvm-objdump --macho --private-headers <file>`、`llvm-objdump --macho --section-headers <file>`。

## 2. 未闭合项

1. 无（本项 15/15 DIRECT）；接线仍需另立实施轮并另行审查——**本轮不批准接线**。
2. 055 接线轮继续冻结直至实施轮审查通过。
3. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 3. HANDOFF §1 记录

> 恢复（2026-12-05，依据 `results/task-048-055-host-types-recovery.md`）：身份九项全部通过（canonical 完整 LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`、分析文件、055-P0、055-P0-CORRECTION（64 位 `43366a72…3793e`）、UPLOAD-VERIFY、CORRECTION、CORRECTION-2、IPA、内层可执行 `fa5d65e2…` 161,699,808 B）。**15 行 types 全部 DIRECT**（宿主 `__objc_classlist` → class_ro / metaclass_ro → methodlist 精确匹配，types 逐字抄录）：#1 `B24@0:8q16`、#2 `B16@0:8`、#3 `B24@0:8q16`、#4 `v32@0:8q16@24`（以上 #1–#4 命中 metaclass_ro，类方法）；#5 `d16@0:8`、#6 `v24@0:8@16`、#7 `v16@0:8`、#8 `v24@0:8@16`、#9 `v24@0:8@16`、#10–#15 `q16@0:8`（命中 class_ro，实例方法）。方法/命令记录：`/tmp/tr.py`（`ff4b17f0…`）、`/tmp/roaddr.py`（`61d71921…`）。**本轮不批准接线**；055 接线轮继续冻结，接线须另立实施轮并另行审查。
