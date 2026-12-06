# 任务 049-ACTIVATION-UI-CONTINUE — 实现激活 UI + 修谎称日志 + 编 -58

- task_id: 049 · task_revision: 049-ACTIVATION-UI-CONTINUE-REV1 · 类型：实现（改代码、编译、产包；trio 暂存沙盒，**未推 builds/**）
- 执行锚点：执行时仓库 commit `602d897d`（任务书推送，2026-12-06T04:03:17Z = 12:03:17 +08）；结果引入 commit `ebcd6cd3`（2026-12-06T04:07:57Z = 12:07:57 +08）；执行发生于 04:03:17Z–04:07:57Z 区间内（以任务书推送 commit 与结果引入 commit 为界，**非**精确执行时间点）；**结束时间未核实**
- 不做真机验收；真机由 Arue 用自己的码实测。

## 0. 基线核对（执行前逐项实测）

| # | 项 | 实测 | 结论 |
|---|---|---|---|
| 1 | `HushLicense.m` | `91b9382261eeea3c372e8e6570312c5ad755ac1e4327de0bae6e14fa6800d565` | ✔ 一致 |
| 2 | `HushConfig.m` | `c3a8167644c8ba5c9665862885d3e2e53711bc35002b66b30e58570da64a65a0` | ✔ 一致 |
| 3 | `HushSettingsModels.m` | `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd`（执行前） | ✔ 一致 |
| 4 | `HushSettingsPanel.m` | `186a3684abf5a842a5d181e27f695629ed60c063a643c60028bae7b5e77be3dc`（执行后仍同） | ✔ 未动 |
| 5 | `Modules/HushUnlock.m` | `c022cdc37bf8ea5c475abefe223a520ac256fb669b3a212b9a6f4fd05a7e4a2f`（未动） | ✔ 一致 |
| 6 | `control` | 执行前 `7d386042…`（`5.19.4-57`）→ 执行后 **`14c08655898e8893f72f5e7076beedbd74875557ac4301cdb538a727daeb6799`（`5.19.4-58`）** | ✔ 按计划改版本 |
| 7 | 已更正基线 | TODO 不存在（旧说法作废）；谎称日志 2 处=Panel:244（死代码，未动）/Models:534（已修）；门禁路径 Models `hushToggleKey:on:cell:`；已激活行 rows inc:84/:100 → Models `rowType==3` 渲染 | ✔ 按此执行 |

## 1. 实现记录

### 1.1 新增文件（允许范围 (2)）

| 文件 | 字节 | SHA-256 | 说明 |
|---|---|---|---|
| `HushActivationUI.h` | 861 | `1f7a3545c3714661df13876773ee832ee571e37d469150f675836b75dc000f1b` | 接口：`+presentFromViewController:editing:completion:`、`+expiryText` |
| `HushActivationUI.m` | 4,687 | `f87371c603b4d0b0288d17c82fa27752b1ac11182a7b8bcda7a78e02b21c6aa4` | 实现：输入框+确认/取消；只调 `+[HushLicense activateWithCode:error:]` |

**关键纪律（已证实于源码）**
- UI **不写任何授权状态**：全文无 `g_hushActivated`、无 `NSUserDefaults`、无 `setBool/setObject/removeObject`（只读 `isActivated`/`expiryTimestamp`）。
- **换码不先清后验**：`grep -c clearActivation HushActivationUI.h/.m` = 0/0；流程 = 直接调 `activateWithCode:error:`，失败即返回提示，旧激活由 HushLicense 的失败路径（写前返回 NO）天然保留。
- 失败提示只用 `error.localizedDescription`（HushLicense 给出的中文原因：非本店签发的码 / 设备不匹配 / 已过激活期限 / 已过期），**不回显输入码**；日志只记 `校验结果=成功|失败` 与 `editing` 标志，**不记录输入码**。
- 已激活时（`editing=YES`）文案为「更换激活码」并提示「校验失败时原激活状态保持不变」。

### 1.2 `HushSettingsModels.m` 改动（固定清单 (3)，仅三件事）

1. 导入 `#import "HushActivationUI.h"`（跟在 `HushLicense.h` 后）。
2. **谎称日志修复（生效路径 :534）**——改前/改后原文：
   - 改前：`[HushLogger log:@"[Panel] %@ 需激活，已弹激活界面", key];`
   - 改后：`[HushLogger log:@"[Panel] %@ 未激活，已打开激活界面", key];` + 实际调用 `[HushActivationUI presentFromViewController:self editing:NO completion:^(BOOL activated) { …reloadData…; if (activated) log 激活成功…}]`
   - 校验：全文 `grep -c '已弹激活界面' HushSettingsModels.m` = **0**（Panel 仍 1 处，属未动死代码，见 §2.3）。
3. **rowType==3（已激活行）可点按**：cell 配置由 `accessoryType=None / selectionStyle=None` 改为 `DisclosureIndicator / Default`，并按状态显示副标题——已激活 → `已激活 · 到期 <yyyy-MM-dd HH:mm>（可更换激活码）`；未激活 → `未激活 · 点此输入激活码`。
4. **didSelectRowAtIndexPath 新增 rowType==3 分支**：打开激活/更换 UI（`editing:[HushLicense isActivated]`），完成后 `reloadData`。
5. 未改：门禁 key 列表（`HushConfig.m` 未动）、授权判定、开关状态逻辑（`setEnabled:`/互斥处理原样）、`HushLicense` 校验逻辑、到期语义、-47、`HushUnlock`。

### 1.3 构建系统改动（超出源文件清单，如实报告）

- `Makefile` 新增编译项 `HushActivationUI.m`（在 `HushSettingsModels.m` 之后），否则新 `.m` 不参与编译。这是**编译配置**改动，不含逻辑；`Makefile` 执行后 SHA `64f9e3005a6c7a85e5c1c4aaa95b7418f2837586e7ce77f12cc7de022e45c802`。**未获事前确认，特此报告**：若父侧认为 `Makefile` 不在允许清单，请裁定是否保留该行（删除则 `.m` 无法编译）。

## 2. 验收表

| # | 项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 新增 `HushActivationUI.h/.m`；Models 导入其头 | **是** | §1.1；`HushSettingsModels.m` 第 7 行 `#import "HushActivationUI.h"` |
| 2 | Models diff 仅限三件事；无门禁/授权判定/开关逻辑改动 | **是** | §1.2；`HushConfig.m`/`HushLicense.m` SHA 未变 |
| 3 | Panel 未改动；死代码仍在并记录 | **是** | Panel SHA `186a3684…` 不变；`switchChanged:forKey:to:`（241–254）+ `:244` 谎称日志原样；表述：**静态未发现调用** |
| 4 | License/Config/Unlock 未改 | **是** | §0 第 1/2/5 项 |
| 5 | 只调 `activateWithCode:error:`；不写授权状态；失败提示不泄露；无先清后验 | **是** | §1.1（`grep activateWithCode`=2 处=声明调用；无 NSUserDefaults/clearActivation） |
| 6 | 编 -58 成功；control=58；trio 沙盒；未推 builds/ | **是** | 见下 |
| 7 | 停止轮/补证轮结果文件未改写 | **是** | `ffb0a70d…` / `0df57b02…` 均未动（本轮未触碰） |

**编译证据（`make -j1 package DEBUG=0`，THEOS=/root/theos）**
- 输出尾段：`==> Linking tweak BluedHush (arm64)…` / `==> Stripping…` / `==> Signing…` / `dm.pl: building package com.hush.bluedhush:iphoneos-arm64 in ./packages/com.hush.bluedhush_5.19.4-58-1_iphoneos-arm64.deb`
- 告警数：**59**（全为既有 `-Wnullability-completeness` 类告警，无 error）
- 符号：`HushActivationUI.m` 目标文件 `llvm-nm | grep -c HushActivationUI` = **10**
- 入口日志串（dylib UTF-16LE）：`[Activation] 校验结果`=1、`未激活，已打开激活界面`=1、`未激活 · 点此输入激活码`=1、`打开激活/更换界面`=1

**trio（沙盒绝对路径 `/tmp/im58/`；未推 builds/）**

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `/tmp/im58/BluedHush.deb` | 116,760 | `67318b12e2d7607ff9b37428830929e36be10f520505ca85cb88d591101e38e5` |
| `/tmp/im58/BluedHush.dylib` | 490,992 | `8599ca97ac65f706fb01d4ecdb571c7f2de0080385460afac79d1f631c0ffda1` |
| `/tmp/im58/BluedHush.plist` | 305 | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |

## 3. 未闭合项

1. **真机验收全部待 Arue**：输码激活成功、6 个门禁开关可拨动并保持、「已激活」行到期显示正确、更换激活码入口可用、失败码不解锁。**本轮只做静态与编包证据，不得视为已真机验证**。
2. K1（`bh.license.code`）**逐键设备证据仍未找到**（补证轮结论，本轮未改变）。
3. `expiryTimestamp` 取 MIN(window, first+duration) 仍为源码 TODO → 到期语义**部分证实**（未改）。
4. `Makefile` 增行属构建配置改动，**未获事前许可**，待父侧裁定（见 §1.3）。
5. 未推送 builds/；-58 推送需另行 GPT 批准的 PUSH 轮。
6. 全程未出现任何激活码值；失败提示与日志均不含输入码。

## 4. HANDOFF §1 记录

> 实施（2026-12-06，依据 `results/task-049-activation-ui-continue.md`）：049 激活 UI 已实现并编 **-58**（trio 暂存 `/tmp/im58/`，未推 builds/）。新增 `HushActivationUI.h/.m`（输入框+确认；只调 `+[HushLicense activateWithCode:error:]`，不写授权状态、无 NSUserDefaults、无 clearActivation，换码失败由既有失败路径天然保留旧激活；失败提示不泄露输入码）。`HushSettingsModels.m` 仅三处：导入头、修复生效路径 `:534` 谎称日志（`已弹激活界面`→`未激活，已打开激活界面`+真实打开 UI）、`rowType==3` 行改为可点并显示动态到期/未激活文案 + didSelect 打开激活/更换 UI。`HushSettingsPanel.m`（死代码 `switchChanged:` 与 `:244` 谎称日志）、`HushLicense.m`、`HushConfig.m`、`HushUnlock.m` 均未动；门禁 key、授权判定、开关逻辑、到期语义未改。**超范围报告**：`Makefile` 增加 `HushActivationUI.m` 编译项（否则新 .m 不编译），待父侧裁定。编译成功（告警 59、无 error）；trio：deb 116,760 B `67318b12…`、dylib 490,992 B `8599ca97…`、plist 305 B `4f552146…`。真机验收待 Arue；K1 逐键证据仍未找到；到期语义部分证实。全程无激活码值。

## 更正说明（执行锚点）

- 原结果文件 `results/task-049-activation-ui-continue.md`（8,999 B，内容 SHA-256 `4446b764bbcab730fef99861b83b18a0cbefd4779e978dd6b08e75b03d007078`，引入 commit `ebcd6cd3`）头部所写 `bff39bba58` 实为任务书文件 `bluedhush-exchange/instructions.md` 的 **blob SHA**（完整 `bff39bba5850f69a1305ede4f699277c66ccbeaace067504f2a029021ca39d0b`），**不是**仓库 commit。
- 正确执行锚点：任务书推送 **commit `602d897d`**（2026-12-06T04:03:17Z）；结果引入 commit `ebcd6cd3`（04:07:57Z）；执行时间以两 commit 为界的**区间**标注。
- **Makefile 编译项裁决（12:14 事后审查第⑧项）**：接受保留 `Makefile` 中新增的 `HushActivationUI.m` 编译项（SHA `64f9e3005a6c7a85e5c1c4aaa95b7418f2837586e7ce77f12cc7de022e45c802`）——新增 `.m` 所必需的最小构建配置例外、无业务逻辑；不要求回退。
- 除本锚点行与本节外，全文与原文件**逐字节一致**，未重排版、未改任何结论。
