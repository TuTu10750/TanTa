# 任务 048-055-HOST-CORRECTION-3-CLOSURE — CORRECTION-3 事后审查补正（只读增量）REV1

- task_id: 048 · task_revision: 055-HOST-CORRECTION-3-CLOSURE-REV1 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `69b19f89e4`（055-HOST-CORRECTION-3-CLOSURE-REV1 任务书推送，2026-12-05T14:38:52Z = 22:38:52 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只补三项记录缺口；**不改 CORRECTION-3 结论**（classlist 13/1/29、UTF-16 14 次命中定性），不重扫 43 候选、不重做命中搜索。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 4/4 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| CORRECTION-3 结果 | 内容 SHA-256 `0ad5ae7a594e618eb5a325abc4c464cfa69df988d2d8e6cecab1722cc3d3e7b3`（14,502 B） | 一致 |
| CORRECTION-2 结果 | 内容 SHA-256 `47e60a8df39ff2e9ee4b284d76fbcae212dadeb537feaee977ca8cad7f0e7ced`（15,908 B） | 一致 |

## 1. 六个 `.a` 的五类命中依据（独立补证）

**身份守门**：六个 `.a` 的当前完整 SHA-256 与 CORRECTION-3 §1.3 表逐项一致（下表），未漂移。

**独立检查方法**：
1. **元数据层尝试**：按 fat header（`cafebabe`）逐架构切片、按 ar 成员逐条读取，尝试用 Mach-O 解析器读 `__objc_classlist` —— **成员枚举与解析失败**：解析器对 fat/archive 入口抛 `AssertionError('0xbebafeca')`（实测原文），**元数据层结论 = UNKNOWN**（不得据此说「不存在」）。
2. **字符串层完整覆盖**：对**整个文件全部字节（含全部 fat 切片与全部成员，无遗漏、无抽样）**检索 5 个类名的 UTF-8 与 UTF-16LE 字节串。若类存在，其类名必以字符串形式出现；因此这是完整覆盖的类名检索。

| # | 文件 | 大小 | 完整 SHA-256（与 C3 一致） | 元数据层 | 全字节类名检索（5 类 × UTF-8/UTF-16LE） |
|---|---|---|---|---|---|
| 1 | `/root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/libc++experimental.a` | 18,648 B | `4124e421b76ecf918cf7347c3aef61f5ecfb8a8ee6d93f710ec2457e103c9c8e` ✔ | UNKNOWN（成员解析失败） | 5 类全部 **0/0**（无任何命中） |
| 2 | `/root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/swift/libswiftAuthenticationServicesSwiftSDKOverlay.a` | 50,496 B | `4920df9ea8a5355b99f356356f3fd78d6ff87e8f57ab2003a9cb6fc1ba9715f6` ✔ | UNKNOWN | 5 类全部 **0/0** |
| 3 | `/root/theos/vendor/lib/libroot.a` | 26,640 B | `a7a6a4bc78ddc5ff4665d625b2ef5ae40431b5db453d18b5c47774f109682ff3` ✔ | UNKNOWN | 5 类全部 **0/0** |
| 4 | `/root/theos/vendor/lib/libroot_oldabi.a` | 26,792 B | `8127b51276e045970d848dc59dc2f8bc419f3c3c4b4212009adc5516dbd8eb61` ✔ | UNKNOWN | 5 类全部 **0/0** |
| 5 | `/root/theos/vendor/lib/iphone/rootless/libroot.a` | 25,256 B | `5e5cb29ac4953ece4b0d25ad237fc085ccf5111e2a47e6f34f96dd936ae9d887` ✔ | UNKNOWN | 5 类全部 **0/0** |
| 6 | `/root/theos/vendor/lib/iphone/rootless/libroot_oldabi.a` | 25,368 B | `d96926f4cbb7522bfa08ae80c40d072b7e73ca3c195f197a5a0b91a04a033c25` ✔ | UNKNOWN | 5 类全部 **0/0** |

**结论（按任务书口径）**：这 6 个 `.a` 的**五类命中结果改为 UNKNOWN**（元数据层解析失败，字符串层完整检索为 0 但仅为字符串证据，不冒充 ObjC 元数据结论）。其余 **37 个已证实**（`/tmp/imgc048/Blued` 5/5 + 其余 36 个 0/5）维持不变。
→ 修正后汇总：**37 个已证实（1 个 5/5、36 个 0/5）+ 6 个 UNKNOWN**（合计 43）。

## 2. 14 次 UTF-16LE 命中的原始十六进制窗口

**源文件身份守门**：逐条核对完整路径、大小与完整 SHA-256 是否与 CORRECTION-3 §1.3 一致；**13 条一致，按原偏移读取；1 条源文件已不存在，记 UNKNOWN（不替换、不重搜）**。

口径与 C3 一致：`7.50.3` / `7.50` / `750.3` 各自按 UTF-16LE（ASCII + `00`）搜索，不去重跨串；14 次为三串命中数之和。窗口 = 命中偏移前 16 B 与命中后 16 B（命中段 12 B 单列）。

| # | 完整路径 | 偏移 | SHA 守门 | 前 16 B（hex） | 命中段（hex，12 B） | 后 16 B（hex） | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | `/root/bluedhush-exchange/bluedhush-exchange/builds/BluedHush.dylib` | 0x335ca | ✔ 一致（`68da4def2b8f…`） | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` | 字符串层命中（`7.50`） |
| 2 | `/root/bluedhush-exchange/bluedhush-exchange/project-sync/baseline-53/BluedHush-53.dylib` | 0x3353e | ✔（`533bb3215590…`） | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上 | 同上 | 同上 |
| 3 | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 0x219164 | ✔（`57c990affc2f…`） | `10620000250040002000f25dce4e2000` | 同上 | `2000fb7964960cfff38dc78f00005b00` | 同上 |
| 4 | `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib` | 0x21e350 | ✔ | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上 | `2000ca53e54e0a4e09ff0000ea956771` | 同上 |
| 5 | `/tmp/r2work/BluedHush/.theos/_/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 0x34bc4 | ✔（`fa1b694fac18…`） | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上 | 同上 | 同上 |
| 6 | `/tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib` | 0x34bc4 | ✔（`fa1b694fac18…`） | 同上 | 同上 | 同上 | 同上 |
| 7 | `/tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib` | 0x34bc4 | ✔（`677ffe1059c0…`） | 同上 | 同上 | 同上 | 同上 |
| 8 | `/tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushSettingsPanel.m.b4dc4397.o` | 0x369e | **✘ 源文件已不存在** | **UNKNOWN** | **UNKNOWN** | **UNKNOWN** | **UNKNOWN（文件缺失，不替换不重搜）** |
| 9 | `/tmp/impl1_out/BluedHush.dylib` | 0x342c2 | ✔（`054db295f9e2…`） | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上 | 同上 | 字符串层命中 |
| 10 | `/tmp/pkg2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 0x3353e | ✔（`533bb3215590…`） | 同上 | 同上 | 同上 | 同上 |
| 11 | `/tmp/pkg54/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 0x335ca | ✔（`68da4def2b8f…`） | 同上 | 同上 | 同上 | 同上 |
| 12 | `/tmp/imgc048/OriginalHush.dylib` | 0x219164 | ✔（`faba6aec4940…`） | `10620000250040002000f25dce4e2000` | 同上 | `2000fb7964960cfff38dc78f00005b00` | 同上 |
| 13 | `/tmp/imgc048/OriginalHush.dylib` | 0x21e350 | ✔ | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上 | `2000ca53e54e0a4e09ff0000ea956771` | 同上 |
| 14 | `/tmp/impl2_out/BluedHush.dylib` | 0x34bc4 | ✔（`fa1b694fac18…`） | 同上 | 同上 | 同上 | 同上 |

- 命中段 `37002e00350030002e003000` = `"7.50.0"`（UTF-16LE）；14 次全部落在 `__TEXT,__ustring`（.o 为无 segment 名的 `__ustring`），上下文为插件文案（「仅 7.50.0 及以上」「已从 7.50.0 移除」）。
- **定性维持 C3**：14 次均为插件文案中的 `7.50.0` 字样，与宿主版本无关，非随机巧合，不能作版本证据。**第 8 条因源文件缺失，其原始窗口记 UNKNOWN**（不替换文件、不重搜冒充原始证据）。

## 3. classlist 实际命令记录（补 §1 方法）

| 项 | 实际记录 |
|---|---|
| 目标文件枚举与 section 读取脚本 | `/tmp/cc3.py`，SHA-256 `6b8f158a3d8e1d4f7c511ce21870496188ec46ddfe2d92c2be44825e3a53b4da`；实际命令 `python3 /tmp/cc3.py` |
| classlist 全表与 5 类统计脚本 | `/tmp/gen56.py`，SHA-256 `bb6575f9f354cc2e637680d47816a818c397ecf3bbd7023a41d5332a6d15f9e6`；实际命令 `python3 /tmp/gen56.py`；逻辑：`MachO` 读 section 表 → `__objc_classlist` 的 `size // 8` 得条目数（arm64 8 字节指针），再按指针逐条解析 class_ro 取类名 |
| UTF-16 命中脚本 | `/tmp/u16.py`，SHA-256 `b1a2bb4d420c98b7d2ba4cc6abfe42abdd3b77b6777e5e44732019a3a9f62879`；实际命令 `python3 /tmp/u16.py` |
| Mach-O 头字段 | `llvm-objdump --macho --private-headers <file>`（读 magic/cputype/filetype/ncmds/LC_UUID）；section 表用 `llvm-objdump --macho --section-headers <file>` |
| `.a` 解析失败原文 | 对 `.a` 调用 `Annot(path)` 时抛 **`AssertionError('0xbebafeca')`**（Mach-O 解析器不支持 fat/archive 入口），即上表「成员解析失败」的来源；成员级 ar 枚举另行尝试，未能取得可靠成员类型清单 |
| 未保存的记录 | 本补证之前（C3 轮）曾使用的交互式命令行未完整留档：**未核实**（不补造）；本轮以上脚本路径/哈希/命令为实际执行记录 |

## 4. 未闭合项

1. 6 个 `.a` 的元数据层五类结果 **UNKNOWN**（字符串层完整检索为 0，但不冒充元数据结论）。
2. 第 8 条 UTF-16 命中（`HushSettingsPanel.m.o`）源文件已不存在，原始窗口 **UNKNOWN**。
3. 055 接线轮在 types 恢复前继续冻结；宿主已由 UPLOAD-VERIFY 确认。
4. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 5. HANDOFF §1 记录

> 补证（2026-12-05，依据 `results/task-048-055-host-correction-3-closure.md`）：三项记录缺口已闭合。① 六个 `.a` 身份 SHA 与 C3 表逐项一致；**元数据层成员解析失败**（`AssertionError('0xbebafeca')`）→ 五类结果 **UNKNOWN**；全字节（全部切片与成员）类名 UTF-8/UTF-16LE 检索 5 类均 **0/0**（字符串层证据，不冒充元数据）。修正汇总：**37 个已证实（1 个 5/5、36 个 0/5）+ 6 个 UNKNOWN = 43**。② 14 次 UTF-16 命中逐条补原始十六进制窗口：**13 条 SHA 守门通过并按原偏移读取**（窗口与命中段已录，命中段 `37002e00350030002e003000`=`7.50.0`），**第 8 条源文件缺失记 UNKNOWN**；定性维持「插件文案 7.50.0、非版本证据」。③ classlist 实际命令已补：`/tmp/cc3.py`（SHA `6b8f158a…`）、`/tmp/gen56.py`（`bb6575f9…`）、`/tmp/u16.py`（`b1a2bb4d…`）、`llvm-objdump --macho --private-headers/--section-headers`；C3 轮交互命令未留档记「未核实」，不补造。055 接线轮继续冻结。
