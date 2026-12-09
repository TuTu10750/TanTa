# FLEX Stage 2 第三轮修复结果（S2F3）· 调查先行：证据不足，停在调查结论

- task_id: FLEX Stage 2 修复第 3 轮 · build tag `074R22-20261209`（本轮不重编）
- 代码基线：rev22 `f22777a`（未改）；main 基线 `12ff3cde`（核过：HEAD 未变、`BHProbeP1.h` 404）
- 三件套：**未重编、未覆盖**（沿用 deb 598,336 B `3e50937f…` / dylib 313,628 B `92c2ed6c…` / plist 76 B `8c97ffce…`）
- **状态：按任务书 §1.1 完成调查；两条关键问题证据不足 → 停止在调查结论，未改代码、未推文件、未发安装指令**

---

## §0 结论先行

1. **两代包的 layout 完全同构**（实测解包）：dylibs + plist 都在 `var/jb/Library/MobileSubstrate/DynamicLibraries/`，**都没有 postinst/preinst**（control 归档里只有 `./control`）。
2. **Stage 1 与 Stage 2 的安装说明措辞完全相同**：都是“按装 REV20 的同一流程自签安装 <deb>”，没有任何一处提到单独指定文件——也就是说 **工具两次拿到的输入形式（整个 deb）没有文字差异**。
3. 真机证据只能确定：Stage 1 的 `Frameworks/` 里**确实有** libFLEX（16:47:49、17:45:05 候选 A `dlopen ok`）；Stage 2/S2F2 的 `Frameworks/` 与 `/var/jb/…/DynamicLibraries/` 里**都没有**（19 击、6 击全 `no such file`）。
4. **“Stage 2 为什么只注了主 dylib”无法判定**；**§0.3 的推断（工具只被给了主 dylib）既未证实也未证伪**。缺的证据见 §2 清单。
5. `builds-flex/stage2/libFLEX.dylib` 已存在且与 REV22 deb 内文件**逐字节相同**（`ba7db9da…`）——按 §1.2 第 2 条，**无需重推**，也没有谎称新推。
6. 本轮**没有**改 `BHFlex.m`、没有改 deb、没有动 `builds/`。§5 只给“待父侧放行”的安装方案，不催 Arue 动手。

---

## §1 调查（§1.1 四项逐一核对）

### 1.1 各轮“安装步骤”的原文

| 出处 | 原文 | 说明 |
|---|---|---|
| `results/task-flex-stage1.md:53` | 「按装 REV20 的同一流程自签安装 `FLEXTest.deb`（不卸 REV20）」 | 整包安装，未提单独文件 |
| `results/task-flex-stage1.md:37` | 「Theos 打包默认不签名，与 REV20 完全同一流程由 Arue 自签安装」 | 签名流程同 |
| `results/task-flex-stage1-fix.md` | 同上口径（按装 REV20 流程装 `FLEXTest-fix.deb`） | 整包安装 |
| `results/task-flex-stage2.md:126` | 「按装 REV20 的流程自签安装 REV22 三件套（覆盖安装）」 | **覆盖安装**，未提 libFLEX |
| 本任务书 §0.3 | Arue 20:57：「安装工具自动帮我选择路径注入的，且之前没有出错过」 | 工具自动选路径 |

**结论**：三轮的安装输入文字上都只是“给 deb / 给三件套”，**没有任何一轮交代“单独把 libFLEX 交给工具”**。

### 1.2 两代 deb 解包实测（同一口径）

| 项 | Stage 1 `builds-flex/stage1/FLEXTest-fix.deb`（518,078 B） | Stage 2 `builds/BluedHush.deb`（598,336 B） |
|---|---|---|
| 载荷 dylib 1 | `FLEXTest.dylib` 70,828 B | `BluedHush.dylib` 313,628 B |
| 载荷 dylib 2 | `libFLEX.dylib` 1,571,988 B | `libFLEX.dylib` 1,571,988 B |
| plist | `FLEXTest.plist` 54 B | `BluedHush.plist` 76 B |
| 路径 | 全部 `var/jb/Library/MobileSubstrate/DynamicLibraries/` | 同左 |
| control 脚本 | 仅 `./control`（**无 postinst/preinst**） | 同左 |
| LICENSE/其他 | — | 7 份 LICENSE 在 `usr/share/doc/com.aitu.bluedhush/` |

**结论**：两代包在“dylib 数量、命名规则、落点、有无安装脚本”上是同构的；不存在“Stage 1 包结构不同所以被全注”的证据。

### 1.3 真机证据能确定到什么程度

| 观测 | 事实 | 能推出什么 |
|---|---|---|
| Stage 1 16:47:49 / 17:45:05 | 候选 A `dlopen try …/Blued.app/Frameworks/libFLEX.dylib` → **`ok`** | 当时 `Frameworks/` 里确有 libFLEX；且主 tweak dylib 本身也从 `Frameworks/` 加载 |
| Stage 1 日志 | FLEXTest 的注入生效（有 `%ctor` 日志） | `FLEXTest.dylib` 被注进进程；plist 的落点未观测 |
| Stage 2 20:50 会话 | 候选 A 6 次 `no such file`；候选 C 6 次 `no such file`；候选 B 6 次 `no such file` | **三处都没有 libFLEX**：既不在 `Frameworks/`，也不在 `/var/jb/…/DynamicLibraries/`，也不在 FLEXLoader 目录 |
| Stage 2 五份 dump | 首行 `# BHViewDump 074R22-20261209` | 主包确实是 REV22，主 dylib 从 `Frameworks/` 加载 |
| 全日志 | 无签名/AMFI 类词 | 失败原因只是文件不存在，签名关都没走到 |

### 1.4 §1.1 三问的判定

| 问题 | 判定 | 依据 / 缺什么 |
|---|---|---|
| Stage 1 工具注了哪几个文件 | **部分确定**：确定注了 `FLEXTest.dylib` 与 `libFLEX.dylib`（后者由 `dlopen ok` 反证在 `Frameworks/`）；**不确定 plist 及其他文件**；也**不确定**是“工具注了两个”还是“工具只注主 dylib、libFLEX 另有来源”（见下条） | 有：dlopen 成功路径、两包解包；缺：工具的安装日志/文件清单、安装器截图、工具名与版本 |
| Stage 2 为什么只注了主 dylib | **无法判定** | 缺：工具行为记录（输入是整包还是逐文件、是否只替换“已知文件”、覆盖安装与全新安装是否走不同分支）、Stage 2 安装时的文件清单 |
| §0.3 推断（工具只被给了主 dylib） | **无法判定（既不证实也不证伪）** | 同上。另有同样无法证实的候补假设：**覆盖安装只替换已有同名的 dylib+plist，deb 里新增的 libFLEX 不会被注入**（Stage 1 是全新包装、Stage 2 是覆盖 REV20）——这只是推断，任务书要求不许当事实写 |

**因此按 §1.1 末段：停下来报，未进入 §1.2 的“发文件/发安装指令”，也未按 §1.3 改代码或改包。**

---

## §2 缺的证据清单（补齐任一组即可继续）

1. **安装工具侧**：工具名与版本；它接受什么输入（整个 deb / 单个 dylib / 逐个文件指定）；Stage 1 与 Stage 2 各自的安装日志或“将被注入的文件清单”截图。
2. **Stage 1 现场**：当时 `Blued.app/Frameworks/` 的目录清单（有没有 `libFLEX.dylib`、有没有 `FLEXTest.plist`）；是全新安装还是覆盖安装。
3. **Stage 2 现场**：安装器显示的已安装文件列表；`Frameworks/` 目录清单（确认只有 `BluedHush.dylib`）。
4. **工具对“新增文件”的策略**：覆盖安装时是否只处理与已有 tweak 同名的文件——这一条能直接判定 §0.3 的推断与“覆盖安装假设”哪个成立。

---

## §3 沙箱侧已核对的值（本轮实测）

| 项 | 值 |
|---|---|
| `builds-flex/stage2/libFLEX.dylib` | 存在，1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1` |
| `builds-flex/libFLEX.dylib` | 同上 SHA（与 stage2 副本同一文件） |
| 从 REV22 deb 解出的 libFLEX | 1,571,988 B，同上 SHA，`cmp` 与 stage2 副本**逐字节相同** |
| 判定 | **已存在且一致 → 按 §1.2 第 2 条不重推**，如实记录“无需重推” |
| 代码 | rev22 `f22777a` 未动；`BHFlex.m` 471 行 |
| main | HEAD `12ff3cde`（20:05:48 CST），`BHProbeP1.h/.m` 404 |
| 三件套 | 未重编：deb `3e50937f…` / dylib `92c2ed6c…` / plist `8c97ffce…` |

---

## §4 交付与改动

- **代码改动：0**（`BHFlex.m` 与 `f22777a` 一致；无新 Ai-TuTu 提交、无 main 同步提交）。
- **产物改动：0**（`builds/`、`builds-flex/stage2/` 三件套未覆盖；未推新文件）。
- 本轮只新增本结果文件。

## §5 待父侧放行的安装方案（本文件只记录，本轮不发安装指令）

放行后给 Arue 的做法（复现 Stage 1 能跑的条件）：

1. `libFLEX.dylib` 取 TanTa `builds-flex/stage2/libFLEX.dylib`（1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`）。
2. `BluedHush.dylib` 取 REV22 三件套里的同名文件（313,628 B，SHA `92c2ed6c45aa7b404fb37ffa2168f837c098511de384ffd7eb985daff0f338a6`）。
3. 用安装工具把**这两个文件一起**注进 `Blued.app/Frameworks/`；若工具需要逐个指定文件，两个都要指定。
4. 装完按原十步测：第 6 步日志应出现 `dlopen try …/Blued.app/Frameworks/libFLEX.dylib` → **`dlopen ok`**，随后 `FLEXManager got` / `pre-show` / `fixA effective=1` / `skippedViewPredicate set (BH* excluded)`。
5. 若工具不支持指定多个文件、或注完仍 `no such file`，把工具的输入方式与文件清单发回，本轮不再自行换手段。

## §6 未闭合

1. §1.4 三条判定里的两条（Stage 2 原因、§0.3 推断）等 §2 证据。
2. 本轮未发安装指令、未改代码——S2F3 的修法 B 实际落地与否，取决于父侧对 §1.1 调查结论的处置。
3. 白块仍 277（REV21 修法 shelve）；同城分页问题只记录未定修法；Stage 3/4 未开始。
4. `.theos/` 里 `BHProbeP1.m.*` 构建残留仍在 main 树（源码已 404，未删）。

## §7 TanTa 推送提交

- 首次推送：**`7e3f83e`**（TanTa `main`，GitHub API **2026-12-09 21:34:10 CST**（UTC 13:34:10）；只含本结果文件，无代码/产物改动）
- 回填：`__PUSH2__`（内容：本段推送信息）