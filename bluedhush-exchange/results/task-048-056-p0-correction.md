# 任务 048-056-P0-CORRECTION — 056-P0 结果窄范围补正（只读）

- task_id: 048 · task_revision: 056-P0-CORRECTION · 类型：只读窄范围补正（未改代码、未编译、未产包、未新增 hook、未接线、未改写原结果文件）
- 执行锚点：执行时仓库 commit `b082acaefe`（056-P0-CORRECTION 任务书 REV1 推送，2026-12-05T09:17:41Z = 17:17:41 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- **本补正触发停止规则 2**：canonical 原版在沙盒内**定位不到**（已按文件名全盘搜索），B3 的 canonical 复核**未执行**；未用任何其他文件顶替。
- 原结果文件 `results/task-048-056-p0.md`（31,019 B，SHA-256 `a9518491a18195fefc40b043e38d18faa1c7e8a0ae93aed5330e381ec0aa7100`）**未改写**。

---

## 0. 基线复核与漂移

| 项 | 实测 | 结果 |
|---|---|---|
| 056-P0 任务书 REV1 | SHA-256 `1cc30169…`（上游记录） | 与本轮 `instructions.md` 同源 |
| 056-P0 结果 | 31,019 B，`a9518491…c0aa7100` | 未改写（本轮只新增本文件） |
| 工程快照 `proj-054-IMPL2.tar.gz` | `0f0a0f78…24ad7ad0` | 沿用，无漂移 |
| `HushSettingsRows.inc` | `57b0edc4…a36d839` | 沿用，无漂移 |
| 工具链 | `llvm-objdump` + `strings` | 未用 Theos |
| 结束时间 | — | **未核实**（无独立执行记录） |

**漂移/异常（本轮核心）**：056-P0 §0 记录的分析文件 `/tmp/imgc048/OriginalHush.dylib` 实测 **2,992,960 B / SHA-256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`**，与项目已确立 canonical 原版（2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`）**大小与 SHA 均不同**（056-P0 §0 记 2,993,960 B 与实测 2,992,960 B 亦差 1,000 B，见 §1）。地址级证据在基线身份未闭合前**不得标 canonical DIRECT**。

---

## 1. B1 分析文件身份记录（逐项实测）

| # | 身份项 | 实测值 |
|---|---|---|
| 1 | SHA-256 | `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` |
| 2 | 大小 | **2,992,960 B**（056-P0 §0 写 2,993,960 B，差 1,000 B，判定为原文笔误/量错，以实测为准） |
| 3 | 架构 | `MH_MAGIC_64 / ARM64 / DYLIB`（单架构 arm64，非 fat） |
| 4 | LC_UUID | **4C4C4458-5555-3144-A1F0-8DB24AFF3DFD**（`llvm-objdump --macho --private-headers` 实测） |
| 5 | Mach-O 基本信息 | `ncmds 38`、`sizeofcmds 4352`、`filetype DYLIB`、`flags NOUNDEFS DYLDLINK TWOLEVEL`；段摘要：`__text` 0x1d2918、`__stubs` 0xb58、`__cstring` 0x12b67、`__cfstring` 0x2cb40、`__objc_classlist` 0x290、`__objc_selrefs` 0xec80；`LC_BUILD_VERSION` platform 3 / minos 20.1.2（iOS 20.1.2 语义见下） |
| 6 | 版本/构建标记（`strings` 实测，逐条） | `@rpath/BluedHush.dylib`、`[BLUEDHUSH]`、`com.bluedhush.log`、`5.19.4`、`[BOOT] build=%s %s`、`com.bluedhush.recall.recheck`、`com.bluedhush.flash.salvage`、`com.bluedhush.track`、`com.bluedhush.mapavatar`、`com.bluedhush.follow.real`。未见可确证“构建号/时间戳”的独立串（记 UNKNOWN）。 |
| 7 | 与 canonical 的关系 | **不同文件**：大小差 166,128 B、SHA 不同；**LC_UUID 相同**（同血统 arm64 dylib 的再构建/再打包产物）。能否归到同一版本号（both 5.19.4）见 §4 结论。 |

---

## 2. B2 canonical 原版核验记录

- 标准位置 `/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`：**不存在**（`ls /root/bluedhush/` → No such file or directory；`/root/` 下仅 `bluedhush-exchange / r2work / theos`）。
- 全盘按文件名搜索：`find / -name 'BluedHush_5.19.4_1031-0011.dylib'` → 0 命中；`find / -iname '*1031*'` → 0 命中；`find / -name '*.dylib' -size +1M` → 仅 `/tmp/imgc048/OriginalHush.dylib`（即分析文件本身）。
- 当前 Altare 沙箱为**单机**部署（`sg-sgp03`），无可切换的第二台沙箱可供查找。
- **结论：canonical 原版定位不到 → 按停止规则 2，停止并报告，不用任何其他文件顶替做 B3。** 需 canonical 时请父侧把 `BluedHush_5.19.4_1031-0011.dylib`（2,826,832 B / `57c990af…`）传入沙盒 `/root/bluedhush/` 后再补做 B3。

---

## 3. B3 关键证据 canonical 复核（未执行）

**未执行原因**：B2 停止条件触发（canonical 不在沙盒）。逐组状态：

| 组 | 复核项 | 状态 |
|---|---|---|
| (a) | 50 条 hook 的 replacement/安装点/orig 槽 + 安装点总数（619） | **无法复核（canonical 缺失）**；056-P0 结果值维持“待基线身份确认”。26 条 origImp=0 的 BLOCKED 状态按原结果与工程安装记录维持，不因未复核而改变。 |
| (b) | 26 key 的 CFString/槽/xref 计数 | **无法复核**；维持“待基线身份确认”。 |
| (c) | 3 getter types/安装点/orig 槽 | types 依赖宿主 `Blued` class_ro（本轮未发现宿主身份争议，属宿主证据）；**安装点/orig 槽在 canonical 原版内无法复核**。 |
| (d) | 两处新增 literal（watermark 0x1cfef4、private_photo 0x1cfeac，FUNC_1ce35c） | **无法复核**；维持“待基线身份确认”。 |

**判定规则执行**：本轮没有任何一项可标“canonical 原版 DIRECT”；也没有把分析文件地址继承为 DIRECT。

---

## 4. B4 关系结论（只写证据支持的）

1. **分析文件 ≠ canonical 原版（实测确定）**：大小 2,992,960 vs 2,826,832 B；SHA `faba6aec…` vs `57c990af…`。两者**不是同一二进制**，不能把分析文件默认为项目已确立的原版。
2. **同源谱系**：LC_UUID 同为 `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`、产品串同为 `BluedHush` / `5.19.4`，说明是同一产品同版本的**不同构建/打包产物**（大小差 166,128 B，段表规模不同）。
3. **版本限定的实际影响**：056-P0 的**地址级证据**（repl/槽/安装点/CFString/槽 xref/新增 literal）只能限定到**分析文件这一构建**；在 canonical 复核完成前，不得称为 canonical 原版的 DIRECT 证据。**056-P0 已通过的分类结论与停止规则（26 BLOCKED / 20 读 device-risk key / 4 TXUGC 无 key / 0 候选 / 26 key 汇总方法 / 3 getter 语义与 types / E-C17 登记）不因此重审**，只是把“地址级证据的基线身份”标为待确认。
4. **关系无法完全定版**：canonical 文件缺失，无法逐段比对确认二者差异是“同版本不同构建”还是“不同版本”；版本标记串两者都只到 `5.19.4`，无独立 build/时间戳证据 → 记 **UNKNOWN（版本关系待 canonical 到位后复核）**。

---

## 5. 疑点 A：switch_version_spoof 表述修正

**实际分析范围核实**：056-P0 执行中对该 key 只做了 **key 字符串 → CFString 对象 → 全局槽定位 + xref 计数**（读 7 / 写 0 / 地址 0）；**未**检查 7 处引用的所属函数与分支语义，**未**做消费者追踪，**未**改动任何冻结项。

**修正后表述（写入本补正，不修改原结果文件）**：

> switch_version_spoof：R1 冻结维持；本轮将其纳入 26 key 只读 inventory（key→CFString → 全局槽 0x239160 定位 + xref 计数 7/0/0），**未作消费者语义追踪、未改判冻结状态、未改代码**。候选数 0 只表示本 50 条 hook 未消费该 key，不构成对冻结状态的重新裁决。

**冻结状态**：R1 冻结维持不变（未解冻、未改判）。

---

## 6. 证据状态总表（056-P0 §1–§3 各项最新状态）

| 项 | 状态 |
|---|---|
| 50 条 hook 分类（26 BLOCKED / 20 device-risk / 4 TXUGC / 0 候选） | **维持（已通过，不重审）** |
| 50 条 hook 的 repl/安装点/orig 槽地址 | **待基线身份确认**（分析文件非 canonical，canonical 缺失未复核） |
| 26 key 的 CFString/槽/xref 计数 | **待基线身份确认**（同上） |
| 26 key 的汇总方法、默认分级、0 候选 | **维持（已通过）** |
| 3 getter types（i16/i16/q16，宿主 class_ro） | **维持**（宿主证据，非原版 dylib 地址） |
| 3 getter 安装点/orig 槽 | **待基线身份确认** |
| 新增 literal（0x1cfef4 / 0x1cfeac） | **待基线身份确认** |
| E-C17 六项登记、049 门禁交集 | **维持（已通过）** |
| switch_version_spoof | 表述已按 §5 修正；冻结维持 |

---

## 7. 未闭合项

1. **B3 canonical 复核未执行**（canonical 缺失）；056-P0 全部原版地址级证据“待基线身份确认”，未标 DIRECT。
2. 分析文件与 canonical 的**精确版本关系 UNKNOWN**（同 UUID/同 5.19.4，大小与 SHA 不同；无 build 号/时间戳独立证据）。
3. E-C11、E-C17、E-C14 维持未闭合；其余 056 表项保持原分级。
4. 全部条目「静态判定，未运行时核验」；本轮未接线、未编译、未产包、未改写任何原结果文件、-47 零改动。

---

## 8. HANDOFF §1 记录（按条件模板填写实际结果，不预写完成结论）

> 补正（2026-12-05，依据本轮结果 `results/task-048-056-p0-correction.md`）：056-P0-CORRECTION **触发 B2 停止条件**——canonical 原版（`BluedHush_5.19.4_1031-0011.dylib`，2,826,832 B / SHA `57c990af…` / LC_UUID `4C4C4458-…3DFD`）在沙盒内定位不到（`/root/bluedhush/` 不存在，全盘按文件名/`*1031*`/`>1M dylib` 搜索均无命中；Altare 为单机部署），**B3 canonical 复核未执行，未用其他文件顶替**。已完成 B1：分析文件 `/tmp/imgc048/OriginalHush.dylib` 实测 2,992,960 B / SHA `faba6aec…` / arm64 DYLIB / LC_UUID 同为 `4C4C4458-…3DFD` / Mach-O ncmds 38、`__text` 0x1d2918 等 / 版本串 `5.19.4`、`[BLUEDHUSH]`——与 canonical **不同文件**（大小差 166,128 B、SHA 不同，同 UUID 同产品版本次构建）；版本精确关系 UNKNOWN。056-P0 **已通过的分类/停止规则/26 key 汇总/3 getter types/E-C17 登记维持不重审**；其**地址级证据一律标“待基线身份确认”**，未标 canonical DIRECT。switch_version_spoof 表述已修正为“R1 冻结维持；只读 inventory（CFString 0x244298 → 槽 0x239160，xref 7/0/0），未作消费者语义追踪、未改判、未改代码”，冻结不变。E-C11/E-C17/E-C14 未闭合；未接线、未编译、未产包、-47 零改动；全部静态判定、未运行时核验。**下一步需父侧将 canonical 原版传入沙盒后补做 B3。**