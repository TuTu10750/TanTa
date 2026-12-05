# 任务 048-055-HOST — 宿主身份核验与 055 types 恢复（只读）

- task_id: 048 · task_revision: 055-HOST · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `47761a8e6d`（055-HOST 任务书推送，2026-12-05T12:01:04Z = 20:01:04 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 055-P0 / 055-P0-CORRECTION 或任何已有结果文件。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD` / arm64 | **4/4 通过** |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| 工具链 | `llvm-objdump` + capstone + python(macho/plistlib) | 未用 Theos |

## 1. 宿主身份核验

### 1.1 `/tmp/imgc048/Blued` 逐项实测

| 项 | 实测值 |
|---|---|
| 大小 | **161,699,808 B**（≠ 预期 247,569,909 B，差 85,870,101 B） |
| SHA-256 | `47a49b325924ac33f5cb81b2e51ce26648b3b7b5b46d915e5b7f21ef4e240f4a` |
| Mach-O | `MH_MAGIC_64 / ARM64 / DYLIB`，ncmds 153，sizeofcmds 15888，`__text` 0x064123d8（约 104.9 MB） |
| LC_UUID | `5011EF41-3065-3A51-9104-C30C54190D58` |
| `LC_BUILD_VERSION` | 存在，但未提供可用版本值 |
| **`CFBundleShortVersionString` / `CFBundleVersion` 实际值** | **取不到实际值**：无 `__TEXT/__DATA` 的 `__info_plist` section（已逐项检查），`strings` 只命中键名，**无配套值** |
| 版本/构建标记 | `7.50.3` / `7.50` / `750.3` 在 UTF-8 与 UTF-16LE 下均 **0 命中**；`7.5` 仅 4/6 处噪声，无法确证 |
| bundle 前缀（辅助） | `com.blued.userinfo.alert.storage`、`com.blued.telemetry.port`、`com.blued.upload` 等 → 确为 Blued 相关二进制 |
| 类总数（辅助证据，非身份证明） | `__objc_classlist` 条目 **14,839**（section 大小 0x1cfb8 ÷ 8 = 14,839；python 解析得到同名类 14,839 个，两法一致） |
| 5 个抽查类 | BDPrivilegeService ✔ / BDShadowPrivilegeController ✔ / BDVIPPrivilegeConfigModel ✔ / BDPhotoBrowserBasicCell ✔ / BDGlobalConfig ✔ |

**判定**：Blued 相关二进制，但**无法确证为 7.50.3**（无版本值、无 `7.50` 串），且**大小与既定 7.50.3 脱壳版（247,569,909 B）不符** → **不认定为已确认的 7.50.3 宿主**。可能来源（其它版本/处理产物）记 **UNKNOWN**，不写成已确认。

### 1.2 沙盒内其他副本搜索

**方法**：按 Mach-O magic（`0xfeedfacf`/`0xcefaedfe`/`0xcafebabe`）遍历 `/root`、`/tmp`、`/opt`、`/home`、`/srv`、`/usr/local`、`/var/lib`、`/var/tmp`、`/mnt`、`/data` 下 ≥2 MB 文件（不以文件名/大小作唯一条件）；另收集全部 `Info.plist` 并解析 bundle id/版本/可执行名。

| 结果 | 内容 |
|---|---|
| Mach-O 候选（全部） | 3 个：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`（2,826,832 B）、`/tmp/imgc048/OriginalHush.dylib`（2,992,960 B）、`/tmp/imgc048/Blued`（161,699,808 B） |
| `/root/blued/` | **不存在**（No such file or directory） |
| Blued 的 Info.plist / .app | **未找到**：13 个 Info.plist 全属 Theos，无 Blued bundle |
| 覆盖限制 | 未覆盖 `/proc`、`/sys`、`/dev` 与 iOS 设备侧；Altare 单机（sg-sgp03），无法跨机查；**不称「全盘已排查」** |

**结论**：**沙盒内未找到已确认的 7.50.3 宿主**（无 247,569,909 B 文件、无版本值可证、`/root/blued/` 不存在）。

## 2. 055 types 恢复（按守门规则）

宿主未确认 → **15 条 types 全部 UNKNOWN**，**未用** `/tmp/imgc048/Blued` 查出的签名顶替。15 行映射逐条抄自 `results/task-048-055-p0.md`（执行前核对其内容 SHA-256 = `6f0191060a5b6f9494388f17833f81aca4eec04631c88b660f340d1baad73641`，一致）并与任务书核对基准表逐行一致。

| # | 类 | 方法 | repl | types | 实例/类 | 来源宿主 |
|---|---|---|---|---|---|---|
| 1 | BDPrivilegeService | `canGotoSecondLevelViewWithPid:` | 0x11c4a0 | **UNKNOWN** | — | 未确认 |
| 2 | BDPrivilegeService | `isHavingSomePrivilege` | 0xd7d78 | **UNKNOWN** | — | 未确认 |
| 3 | BDPrivilegeService | `isHavingThePrivilege:` | 0xd7cf4 | **UNKNOWN** | — | 未确认 |
| 4 | BDPrivilegeService | `needToBuyPrivilege:sender:` | 0xd7dfc | **UNKNOWN** | — | 未确认 |
| 5 | BDShadowPrivilegeController | `distanceFromLocation` | 0xbac08 | **UNKNOWN** | — | 未确认 |
| 6 | BDShadowPrivilegeController | `inserShadowSetRecordWithKeyword:` | 0xba6c0 | **UNKNOWN** | — | 未确认 |
| 7 | BDShadowPrivilegeController | `p_confirmAction` | 0xba5b8 | **UNKNOWN** | — | 未确认 |
| 8 | BDShadowPrivilegeController | `selectApplePlacemark:` | 0xba2e0 | **UNKNOWN** | — | 未确认 |
| 9 | BDShadowPrivilegeController | `selectGaodePOI:` | 0xba0e4 | **UNKNOWN** | — | 未确认 |
| 10 | BDVIPPrivilegeConfigModel | `is_filter_ads` | 0x11885c | **UNKNOWN** | — | 未确认 |
| 11 | BDVIPPrivilegeConfigModel | `is_global_view_secretly` | 0x117398 | **UNKNOWN** | — | 未确认 |
| 12 | BDVIPPrivilegeConfigModel | `is_improve_backlist` | 0x1187c8 | **UNKNOWN** | — | 未确认 |
| 13 | BDVIPPrivilegeConfigModel | `is_view_secretly` | 0x118724 | **UNKNOWN** | — | 未确认 |
| 14 | BDVIPPrivilegeConfigModel | `is_vip_annual_mark` | 0x118974 | **UNKNOWN** | — | 未确认 |
| 15 | BDVIPPrivilegeConfigModel | `is_vip_mark` | 0x1188f0 | **UNKNOWN** | — | 未确认 |

- 实例/类区分：无确认宿主、未读 class_ro → 全部 **—（UNKNOWN）**，不按方法名推测；15/15 UNKNOWN，未编造。

## 3. 未闭合项

1. 宿主身份未恢复（无版本值、无 247,569,909 B 文件、`/root/blued/` 不存在）。
2. 15 条 types 全 UNKNOWN → **055 接线轮不得启动**。
3. 055-P0/CORRECTION 其余结论维持；E-C04/E-C11/E-C17/E-C14 未闭合。
4. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 4. 最终状态（任务书 §3 固定措辞）

**宿主身份恢复未成功；types 恢复按守门规则完成，15/15 UNKNOWN。本任务按规定完成，但宿主恢复目标未达成，后续接线不得启动。**

## 5. HANDOFF §1 记录

> 核验（2026-12-05，依据 `results/task-048-055-host.md`）：canonical 四项与分析文件身份通过。宿主 `/tmp/imgc048/Blued` 实测 161,699,808 B / SHA `47a49b32…` / LC_UUID `5011EF41-…` / `__text` 0x064123d8 / classlist 14,839；**取不到 `CFBundleShortVersionString`/`CFBundleVersion` 实际值（无 `__info_plist`，仅键名）**，`7.50.3`/`7.50`/`750.3` 在 UTF-8/UTF-16 均 0 命中 → **不认定为已确认 7.50.3**。Mach-O 候选仅 3 个；`/root/blued/` 不存在；13 个 Info.plist 全属 Theos；未覆盖 /proc /sys /dev 与设备侧 → **沙盒内未找到已确认的 7.50.3 宿主**。§2 15 条 types 全 UNKNOWN（未顶替），映射抄自 055-P0（`6f019106…`）并核对一致。**最终状态：宿主身份恢复未成功；types 恢复按守门规则完成，15/15 UNKNOWN；本任务按规定完成，但宿主恢复目标未达成，后续接线不得启动。**
