# 任务 048-055-HOST-CORRECTION-3 — classlist 数量勾稽与 UTF-16LE 命中证据补正（只读增量）

- task_id: 048 · task_revision: 055-HOST-CORRECTION-3 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `2c2248c5bf`（055-HOST-CORRECTION-3 任务书推送，2026-12-05T13:26:58Z = 21:26:58 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 055-HOST-CORRECTION-2 / -CORRECTION / -HOST / 055-P0 / -CORRECTION 任何已有结果文件。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 4/4 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| CORRECTION-2 结果 | 内容 SHA-256 `47e60a8df39ff2e9ee4b284d76fbcae212dadeb537feaee977ca8cad7f0e7ced`（15,908 B） | 核验一致 |
| 工具链 | `llvm-objdump` + capstone + python(annotate/MachO) | 未用 Theos |

## 1. classlist 数量勾稽（以 CORRECTION-2 §1.3 的 43 行为基准，逐行重核）

**计数方法与命令**：逐文件读取 Mach-O section 表，定位 `__objc_classlist`（`__DATA_CONST` 或 `__DATA`），记录所属 segment、文件偏移、section 大小；arm64 为 8 字节指针数组，**条目数 = section 大小 ÷ 8**；再以 python 解析该指针数组实际取类名（`MachO` + `__objc_classlist` 解析）。工具链与 CORRECTION-2 一致。

| 路径 | section 存在 | 位置 | 文件偏移 | section 大小 | 条目 | 解析方法 | 5类 |
|---|---|---|---|---|---|---|---|
| /root/bluedhush-exchange/bluedhush-exchange/builds/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 295576 | 656 | 82 | section大小/8 | 0/5 |
| /root/bluedhush-exchange/bluedhush-exchange/project-sync/baseline-53/BluedHush-53.dylib | 是 | __DATA_CONST,__objc_classlist | 295544 | 656 | 82 | section大小/8 | 0/5 |
| /root/bluedhush/BluedHush_5.19.4_1031-0011.dylib | 是 | __DATA_CONST,__objc_classlist | 2550840 | 656 | 82 | section大小/8 | 0/5 |
| /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/libc++experimental.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/swift/libswiftAuthenticationServicesSwiftSDKOverlay.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /root/theos/vendor/lib/libroot.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /root/theos/vendor/lib/libroot_oldabi.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /root/theos/vendor/lib/iphone/rootless/libroot.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /root/theos/vendor/lib/iphone/rootless/libroot_oldabi.a | 解析失败 | — | — | — | UNKNOWN（fat/archive 容器，Annot 不解析） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/_/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 297112 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 297112 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 297112 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushKeys.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushLogger.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushPatch.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushConfig.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsModels.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushLicense.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushAntiRecallSnapshot.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushFloatBall.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushClasses.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Tweak.x.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsPanel.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushStalk.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushLocation.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushSpy.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPrivacy.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushGallery.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushAntiRecall.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushRisk.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushUnlock.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushBackup.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushNearby.m.b4dc4397.o | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/impl1_out/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 296504 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/pkg2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 295544 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/pkg54/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 295576 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/imgc048/ours.dylib | 是 | __DATA_CONST,__objc_classlist | 273272 | 664 | 83 | section大小/8 | 0/5 |
| /tmp/imgc048/BluedHushRE.dylib | 否 | — | — | — | —（无 section；非"空 section"） | — | 0/5 |
| /tmp/imgc048/OriginalHush.dylib | 是 | __DATA_CONST,__objc_classlist | 2550840 | 656 | 82 | section大小/8 | 0/5 |
| /tmp/imgc048/Blued | 是 | __DATA_CONST,__objc_classlist | 133320856 | 118712 | 14839 | section大小/8 | 5/5 |
| /tmp/bhlc/bluedhush-exchange/builds/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 273272 | 664 | 83 | section大小/8 | 0/5 |
| /tmp/impl2_out/BluedHush.dylib | 是 | __DATA_CONST,__objc_classlist | 297112 | 656 | 82 | section大小/8 | 0/5 |

### 1.1 四类情况区分（不得统一写「classlist = 0」）

| 情况 | 文件数 | 具体 |
|---|---|---|
| (1) **没有 `__objc_classlist` section** | **23** | 22 个 `.o`（`.theos/obj/arm64/**` 与 `Modules/**`）+ **`/tmp/imgc048/BluedHushRE.dylib`**（193,792 B / SHA `08332a575f71f3868b67ddb3c5192e37ac0a07eb7acb0208c2d53fb0a91a5c16`）：实测 **无该 section**（非空 section，也不是解析得 0） |
| (2) 存在 section 但大小为 0 | **0** | 无 |
| (3) 存在非空 section、解析得 0 条目 | **0** | 无 |
| (4) 解析失败、无法确认 | **6** | 6 个 Theos vendor/SDK `.a`（fat archive，`0xcafebabe`，本解析器不支持归档，记 **UNKNOWN**——不等于「没有类表」） |

### 1.2 修正后的 §1.4 classlist 汇总（替换原数字）

- 有 `__objc_classlist` section 的文件：**14 个**，其中 **13 个为 82 或 83 条**（11 个 82 + 2 个 83：`/tmp/imgc048/ours.dylib`、`/tmp/bhlc/.../builds/BluedHush.dylib`），**1 个为 14,839 条**（`/tmp/imgc048/Blued`）。
- 无类表计数的文件：**29 个 = 23 个「无 section」+ 6 个「解析失败（.a 归档，UNKNOWN）」**；**其中 `BluedHushRE.dylib` 属「无 section」，不是「classlist = 0」**。
- 逐项变动原因：原 CORRECTION-2 §1.4 把 14 个「有 section」文件全部描述为「82/83 + canonical + 分析文件」，把 `BluedHushRE.dylib` 一并写成 0，导致汇总（14 个有类表）与 43 行表（13 个 82/83）矛盾；本轮按 section 实测修正为 13/1/29，并单列 section 存在性与解析失败两类。
- **5 个指定类逐行核对**：仅 `/tmp/imgc048/Blued` 为 **5/5**；其余 **42 个全部为 0/5**（逐行见上表「5类」列）。

## 2. UTF-16LE 命中证据（12 个文件、14 次）

**精确搜索口径**：对以下三个串各自按 UTF-16LE（ASCII 字符 + `00` 字节）搜索，**不去重跨串**，同一偏移因包含关系重复命中分别列出：
- `7.50.3` → `37 00 2E 00 35 00 30 00 2E 00 33 00`
- `7.50` → `37 00 2E 00 35 00 30 00`
- `750.3` → `37 00 35 00 30 00 2E 00 33 00`

**实测**：`7.50.3` 命中 **0**、`750.3` 命中 **0**、`7.50` 命中 **14**（分布在 12 个文件）；**14 = 原表 §1.4 的统计口径（三个串计数之和）**，与 CORRECTION-2 的「12 文件各 1 次」表述不符——**正确表述：12 个文件共 14 次命中（canonical 与分析文件各 2 次，其余 10 个文件各 1 次，另 31 个文件为 0）**。

| # | 文件 | 串 | 命中偏移 | 所属 section | 上下文（UTF-16 解码，前后各 16 B） |
|---|---|---|---|---|---|
| 1 | `/root/bluedhush-exchange/bluedhush-exchange/builds/BluedHush.dylib` | 7.50 | 0x335ca | `__TEXT,__ustring` | `…关闭「对话爱心进度」（仅 7.50.0 及以上）…` |
| 2 | `/root/bluedhush-exchange/.../project-sync/baseline-53/BluedHush-53.dylib` | 7.50 | 0x3353e | `__TEXT,__ustring` | 同上 |
| 3 | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 7.50 | **0x219164** | `__TEXT,__ustring` | `…%@ 已从 7.50.0 移除，跳过…` |
| 4 | 同上 | 7.50 | **0x21e350** | `__TEXT,__ustring` | `…关闭「对话爱心进度」（仅 7.50.0 及以上）…` |
| 5 | `/tmp/r2work/BluedHush/.theos/_/.../BluedHush.dylib` | 7.50 | 0x34bc4 | `__TEXT,__ustring` | `…（仅 7.50.0 及以上）…` |
| 6 | `/tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib` | 7.50 | 0x34bc4 | `__TEXT,__ustring` | 同上 |
| 7 | `/tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib` | 7.50 | 0x34bc4 | `__TEXT,__ustring` | 同上 |
| 8 | `/tmp/r2work/.../Modules/HushSettingsPanel.m.b4dc4397.o` | 7.50 | 0x369e | `__ustring`（.o 无 segment 名） | 同上 |
| 9 | `/tmp/impl1_out/BluedHush.dylib` | 7.50 | 0x342c2 | `__TEXT,__ustring` | 同上 |
| 10 | `/tmp/pkg2/var/jb/.../BluedHush.dylib` | 7.50 | 0x3353e | `__TEXT,__ustring` | 同上 |
| 11 | `/tmp/pkg54/var/jb/.../BluedHush.dylib` | 7.50 | 0x335ca | `__TEXT,__ustring` | 同上 |
| 12 | `/tmp/imgc048/OriginalHush.dylib` | 7.50 | **0x219164** | `__TEXT,__ustring` | `…%@ 已从 7.50.0 移除，跳过…` |
| 13 | 同上 | 7.50 | **0x21e350** | `__TEXT,__ustring` | `…（仅 7.50.0 及以上）…` |
| 14 | `/tmp/impl2_out/BluedHush.dylib` | 7.50 | 0x34bc4 | `__TEXT,__ustring` | 同上 |

**命中性质判定（带偏移与上下文证据）**：

- 14 次命中**全部**位于 UTF-16 字符串字面量区（`__ustring`），解码后均为**可读文案中的 `7.50.0`**（插件内「仅 7.50.0 及以上」「已从 7.50.0 移除」等说明文字），**不是随机数据、不是版本字段、也不是 `7.50.3`**。
- 因此：**不能作为宿主版本证据**；同时也不是「随机字节巧合」——应准确记为「**插件 `__ustring` 文案中的 `7.50.0` 字样，与宿主版本无关**」。
- 精确 `7.50.3`：14 次中 **0 次**；`750.3`：**0 次**。故 CORRECTION-2 把 UTF-16 命中称为「字节级巧合」不准确，本轮修正为上述定性。

## 3. 未闭合项

1. 6 个 `.a` 归档的 classlist 解析为 UNKNOWN（本解析器不支持 fat archive；不影响「无类表」结论的其余 23 个）。
2. 宿主身份结论沿用 055-HOST-UPLOAD-VERIFY（已确认 7.50.3 宿主）；055 接线轮在 types 恢复前**继续冻结**。
3. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 4. HANDOFF §1 记录

> 补正（2026-12-05，依据 `results/task-048-055-host-correction-3.md`）：§1 classlist 逐行重核——有 section 的 **14** 个（**13 个 82/83 + 1 个 14,839**），无类表计数的 **29** 个拆为 **23 个「无 `__objc_classlist` section」（含 `BluedHushRE.dylib`，实测无 section，非「空/0」）** + **6 个 `.a` 解析失败 UNKNOWN**；汇总数字由「14 个有类表」修正为 13/1/29，5 类命中仅 `/tmp/imgc048/Blued` 5/5、其余 42 个 0/5。§2 UTF-16LE：搜索口径 `7.50.3`/`7.50`/`750.3`（各 ASCII+00），实测 **`7.50.3` 0、`750.3` 0、`7.50` 14 次（12 个文件：canonical 与分析各 2、其余 10 个各 1）**，逐条给出偏移与 `__ustring` 上下文；14 次全部是可读文案中的 **`7.50.0`**（“仅 7.50.0 及以上”“已从 7.50.0 移除”），既非版本字段也非随机巧合，不能作版本证据；CORRECTION-2 的「各 1 次」「字节级巧合」措辞已修正。
