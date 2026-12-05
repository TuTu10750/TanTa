# 任务 048-055-IMPL1 — 055 解锁组 DIRECT 8 行接线实施

- task_id: 048 · task_revision: 055-IMPL1-REV2 · 类型：接线实施（改代码、编译、产包；不改原版、不碰授权门禁实现）
- 执行锚点：执行时仓库 commit `2e4af48431`（055-IMPL1-REV2 任务书推送，2026-12-05T18:04:04Z = 02:04:04 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只接 DIRECT 8 行；PARTIAL 7 行未接线；**不做真机测试**（并入批量设备测试另行安排）。

## 0. 身份核验（全部通过）

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` / 同 LC_UUID / arm64 | 一致 |
| 055-P0 / 055-P0-CORRECTION | `6f019106…73641`（11,697 B）/ `43366a72…3793e`（5,158 B） | 一致 |
| TYPES-RECOVERY | `f689cdec…21944`（7,262 B） | 一致 |
| P1 / P1-CORRECTION / P1-CORRECTION-2 | `66c1e07a…5b01`（13,125 B）/ `adf9fd8c…3c4f`（6,883 B）/ `3ef7113f…5ba9`（5,514 B） | 一致 |
| 宿主 IPA | 247,569,909 B / `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 一致 |
| 宿主内层可执行 | `/tmp/uv_work/Blued`，161,699,808 B / `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | 一致 |
| 重建工程 | `/tmp/r2work/BluedHush`（与 054-IMPL1/IMPL2 同一份）；`control` 执行前 `Version: 5.19.4-56` | 记录 |

## 1. 接线表逐行落实（DIRECT 8 行）

文件 `Modules/HushUnlock.m`。签名按 TYPES-RECOVERY 逐字；每个替换第一行为入口日志；开关走 `[[HushConfig shared] isEnabled:<HushKey…>]`（按 key 名）；orig 走 `HushPatch` 的 origOut 回填指针；**未硬编码原版 slot 地址、未加 license 检查**。

| # | 类/方法 | 签名（逐字 types） | 门控 key（HushKeys） | 替换行为 | 源码行 |
|---|---|---|---|---|---|
| 1 | BDPrivilegeService `canGotoSecondLevelViewWithPid:`（**类方法**） | `B24@0:8q16` → `BOOL(id,SEL,long long)` | `HushKeyLocalVip` | 开→返回 YES；关→orig 并返回 orig | 49–57 |
| 5 | BDShadowPrivilegeController `distanceFromLocation` | `d16@0:8` → `double(id,SEL)` | `HushKeyTrack` + `HushKeyTrackInstant`（仅原版日志门控，未复制日志） | 调 orig 并返回其 double | 59–64 |
| 7 | BDShadowPrivilegeController `p_confirmAction` | `v16@0:8` → `void(id,SEL)` | 无 key | 调 org 后返回（void） | 66–71 |
| 10 | BDVIPPrivilegeConfigModel `is_filter_ads` | `q16@0:8` → `long long(id,SEL)` | `HushKeyPurifyMaster` | 开→1；关→orig | 73–79 |
| 11 | BDVIPPrivilegeConfigModel `is_global_view_secretly` | `q16@0:8` → `long long(id,SEL)` | `HushKeySecretViewAll` + `HushKeyReadReceipt`（**OR，顺序固定**：先 secret_view_all 后 read_receipt） | 任一开→1；否则 orig | 81–88 |
| 12 | BDVIPPrivilegeConfigModel `is_improve_backlist` | `q16@0:8` → `long long(id,SEL)` | `HushKeyBlacklistUnlock` | 开→1；关→orig | 90–96 |
| 14 | BDVIPPrivilegeConfigModel `is_vip_annual_mark` | `q16@0:8` → `long long(id,SEL)` | `HushKeyLocalVip` | **先调 orig 取 origVal，再读 key**；key≠0 → max(origVal,1)，否则 origVal | 98–106 |
| 15 | BDVIPPrivilegeConfigModel `is_vip_mark` | `q16@0:8` → `long long(id,SEL)` | `HushKeyLocalVip` | 同 #14 | 108–116 |

**PARTIAL 7 行（未接线）**：#2/#3/#4（helper 0xe02ac 语义未解析）、#6/#8/#9（多分支未逐链闭合）、#13（两段分支未闭合）——**不得写替换、不得调 HushPatch**；本轮状态：**无改动**（结果中 `partialKeys` 仅用于计数，未调用 HushPatch）。

## 2. 实施、编译、验收

### 2.1 改动范围（§2.1(b)：安装器被注释、必须恢复）

- 执行前核实：`Tweak.x` 第 46 行 `HushInstallUnlock()` 处于**注释**状态 → 适用 §2.1(b)。
- 实际改动文件（**3 个，无其他**）：
  1. `Modules/HushUnlock.m`（新增 8 个替换实现 + orig 指针 + 安装器改为仅注册 DIRECT 8 行）
  2. `Tweak.x`（**仅**第 46 行取消注释 `HushInstallUnlock();`，其余不动）
  3. `control`（`Version: 5.19.4-56` → `5.19.4-57`）
- `diff -rq`（对照 054-IMPL2 快照 `proj-054-IMPL2.tar.gz`）仅上述 3 文件 differ；-47 零改动；HushLicense 未碰。

### 2.2/2.3 写替换与注册

- 8 个替换函数见 §1；仅 8 行逐一调 `HushUnlockInstallOne`（内部 `HushPatch hookClass/hookClassMethod`，#1 走 `hookClassMethod:`）。
- PARTIAL 7 行：不注册、不调 HushPatch、无替换实现。

### 2.4 编译

- `export THEOS=/root/theos && make -j1 package DEBUG=0`：**成功**，产出 `packages/com.hush.bluedhush_5.19.4-57-1_iphoneos-arm64.deb`。唯一告警 `unused variable 'kHushUnlockHooks'`（注册表保留作记录、未引用），不影响产包。未改任务书降级。

### 2.5 静态验收

| 项 | 结果 |
|---|---|
| `.o` 中 8 个替换符号 | **8/8 存在**（`_HushRepl_BDPrivilegeService_canGotoSecondLevelViewWithPid_` … `_HushRepl_BDVIPPrivilegeConfigModel_is_vip_mark`） |
| 8 处入口日志字符串 | **8/8 存在**（dylib UTF-16LE 命中：`[Unlock] 入口`×8） |
| `control` 版本 | 5.19.4-56 → **5.19.4-57**（+1） |
| diff 范围 | 仅 `Modules/HushUnlock.m` / `Tweak.x` / `control` |
| 产包 trio（**仅暂存沙盒 `/tmp/im1.*`，未推 builds/**） | `im1.deb` 114,318 B / `a353d189215535a6224d4c5a1f09b22d08e7d7fb23f0269f30fb3e02d66068bb`；`im1.dylib` 474,080 B / `a2b4435c45346be1e6de7d4ca69b4421657e1a1b89956c9a4876e9cc8a448a3d`；`im1.plist` 305 B / `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |

### 2.6 逐行源码行为验收（可审计）

| 项 | 证据 |
|---|---|
| (a) 8 行签名与 TYPES-RECOVERY 逐字一致 | 见 §1 签名列：`BOOL(id,SEL,long long)` / `double(id,SEL)` / `void(id,SEL)` / 5×`long long(id,SEL)`，与 `B24@0:8q16`/`d16@0:8`/`v16@0:8`/`q16@0:8` 逐一对应 |
| (b) 8 行实现对照 §1 行为 | 源码行 49–116：与 §1 表逐行一致 |
| (c) #11 OR 顺序 / #14/#15 orig-before-key | #11 行 81–88：先 `HushKeySecretViewAll` 后 `HushKeyReadReceipt`；#14 行 98–106、#15 108–116：先 `orig_...(...)` 取 origVal 再读 `HushKeyLocalVip` |
| (d) #5/#7 未复制未证实日志调用 | #5 行 59–64 仅调 orig 返回 double；#7 行 66–71 仅调 orig 返回 void；均无 logLevel/noteFiltered 调用 |
| (e) orig 调用走工程机制 | 全部经 `orig_*` 函数指针（由 `HushPatch ... original:` origOut 回填），无硬编码槽地址 |
| (f) PARTIAL 7 行无新增实现/无 HushPatch | `partialKeys` 仅 `[partialKeys count]` 计数；无对应 `HushRepl_*`、无 `HushUnlockInstallOne` 调用 |
| (g) 无硬编码原版 slot、无新增 license 检查 | 全文无 `0x239…/0x238…` 内存读、无 `HushLicense`/license 调用 |

## 3. 未闭合项与真机验证准备

**未闭合（须保留，不得淡化）**：15 行 orig slot 目标地址在原版均「未证实」（`__bss` 运行时填入）；#5/#7 的原版日志行未复制（日志 helper/格式未证实，不影响返回值）；PARTIAL 7 行仍为只计数、未接线；全部「静态判定，未运行时核验」。

**真机可观测预期（仅记录，不执行）**：
- #1：`switch_local_vip` 开 → `canGotoSecondLevelViewWithPid:` 恒返回 YES；关 → 恢复宿主行为。
- #5：所有路径返回宿主原来的 double（开关不改变返回值）。
- #7：行为与宿主一致（无门控）。
- #10：`purify_master` 开 → `is_filter_ads` 返回 1；关 → 宿主值。
- #11：`switch_secret_view_all` 或 `switch_read_receipt` 任一开 → 返回 1；否则宿主值。
- #12：`switch_blacklist_unlock` 开 → 返回 1；关 → 宿主值。
- #14/#15：`switch_local_vip` 开 → 返回值不小于 1（orig>1 取 orig）；关 → 宿主值。

**失败回滚（仅记录）**：若某行导致崩溃或行为与预期不符，撤销该行 `HushUnlockInstallOne` 注册、恢复只计数、重编译；不动其他已接线行；回滚须另行记录，不得静默改动。真机测试与回滚均不在本轮执行。

## 4. HANDOFF §1 记录

> 实施（2026-12-06，依据 `results/task-048-055-impl1.md`）：DIRECT 8 行（#1/#5/#7/#10/#11/#12/#14/#15）已按 TYPES-RECOVERY 逐字签名接线（入口日志第一行、HushConfig 按 key 名开关、orig 走 HushPatch origOut，无硬编码 slot、无 license）；PARTIAL 7 行未接线（无实现、无 HushPatch，仅计数）。改动仅 `Modules/HushUnlock.m` / `Tweak.x`（第 46 行取消注释一处）/ `control`（56→57）；`make -j1 DEBUG=0` 成功出 `5.19.4-57-1`；静态验收：8/8 替换符号、8/8 入口日志、版本 +1、diff 仅列明文件；产包 trio 暂存沙盒（deb 114,318 B `a353d189…`、dylib 474,080 B `a2b4435c…`、plist 305 B `4f552146…`），**未推 builds/**；逐行源码行为验收（a–g）全部通过。orig slot 目标仍「未证实」；#5/#7 原版日志未复制（已记录缺口）；**静态判定、未运行时核验**；真机测试与回滚另行安排。
