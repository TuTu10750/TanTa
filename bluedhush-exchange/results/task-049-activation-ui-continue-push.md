# 任务 049-ACTIVATION-UI-CONTINUE-PUSH — 机械推 -58 三件套到 builds/

- task_id: 049 · task_revision: 049-ACTIVATION-UI-CONTINUE-PUSH · 类型：机械推送（未改源码、未编译、未重签、未删 builds/ 其他文件）
- 执行锚点：执行时仓库 commit `a843fb13b6`（任务书推送，2026-12-06T04:59:56Z = 12:59:56 +08）；结果引入 commit 见提交报告；**结束时间未核实**
- 不做真机验收；真机由 Arue 用自己的码实测。

## 0. 预检表（三项）

| 项 | 实测 | 结论 |
|---|---|---|
| (a) 沙盒 trio `/tmp/im58/` | `BluedHush.deb` 116,760 B `67318b12e2d7607ff9b37428830929e36be10f520505ca85cb88d591101e38e5`；`BluedHush.dylib` 490,992 B `8599ca97ac65f706fb01d4ecdb571c7f2de0080385460afac79d1f631c0ffda1`；`BluedHush.plist` 305 B `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` | ✔ 与 §0 第 1 项逐项一致 |
| (b) 工程 `/tmp/r2work/BluedHush` | 路径**可用**；`control` = `5.19.4-58`，SHA `14c08655898e8893f72f5e7076beedbd74875557ac4301cdb538a727daeb6799` | ✔ 与 §0 第 3 项一致 |
| (c) 线上 builds/ 现状（推前） | `BluedHush.deb` 114,318 B `a353d189…66068bb`；`BluedHush.dylib` 474,080 B `a2b4435c…48a3d`；`BluedHush.plist` 305 B `4f552146…eae968` | ✔ 与 §0 第 2 项（-57）一致 |

- 无停表项；未重编、未重打包、未从别处拼 trio。

## 1. 每文件推送记录（覆盖式）

| 文件 | 推前 | 推后 | 引入 commit | 服务器时间 |
|---|---|---|---|---|
| `builds/BluedHush.deb` | 114,318 B `a353d189…` | **116,760 B `67318b12…`** | `e1b1d2f9` | 2026-12-06T05:03:25Z = 13:03:25 +08 |
| `builds/BluedHush.dylib` | 474,080 B `a2b4435c…` | **490,992 B `8599ca97…`** | `67ea858d` | 2026-12-06T05:03:28Z = 13:03:28 +08 |
| `builds/BluedHush.plist` | 305 B `4f552146…` | **305 B `4f552146…`（同 SHA，预期）** | `fe958f14` | 2026-12-06T05:03:30Z = 13:03:30 +08 |

- plist 与 -57 内容相同（默认值未变）→ 覆盖后 SHA 不变，**属预期，不按失败处理**。
- `builds/` 其他文件未删除、未清理。

## 2. 推后重核表（重新下载远端）

| 文件 | 远端字节数 | 远端 SHA-256 | 与 §0 第 1 项 |
|---|---|---|---|
| `builds/BluedHush.deb` | 116,760 | `67318b12e2d7607ff9b37428830929e36be10f520505ca85cb88d591101e38e5` | ✔ |
| `builds/BluedHush.dylib` | 490,992 | `8599ca97ac65f706fb01d4ecdb571c7f2de0080385460afac79d1f631c0ffda1` | ✔ |
| `builds/BluedHush.plist` | 305 | `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` | ✔ |

**3/3 一致。**

## 3. 验收表

| # | 项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 预检 (a)(b)(c) 三项全过，无停表项 | **是** | §0 |
| 2 | 线上三件套 = §0 第 1 项（字节数 + SHA 逐项；plist 同 SHA 属预期） | **是（3/3）** | §2 |
| 3 | 仅覆盖 3 个指定文件；builds/ 其他文件未动 | **是** | §1（无删除/清理记录） |
| 4 | 无源码修改、无编译、无重签；结果文件已新建；全文无激活码值 | **是** | 本轮仅 PUT 3 个 builds 文件 + 本结果文件 + HANDOFF；未触碰工程源码 |

## 4. 未闭合项

1. **真机验收全部待 Arue**：输码激活成功、6 个门禁开关可拨动并保持、「已激活」行到期显示正确、更换激活码入口可用、失败码不解锁。本轮仅机械推送，**不代表真机验收通过**。
2. K1（`bh.license.code`）逐键设备证据仍未找到（补证轮结论延续）。
3. `expiryTimestamp` 取 MIN(window, first+duration) 仍为源码 TODO → 到期语义**部分证实**。
4. -58 已进 `builds/`，等 Arue 批量真机；若某行表现异常，回滚方式仍按实现轮记录（撤销相应注册并重编，另行记录）。

## 5. HANDOFF §1 记录

> 推送（2026-12-06，依据本轮结果 `results/task-049-activation-ui-continue-push.md`）：-58 三件套已覆盖推送 `builds/` 三个指定文件，推前预检三项全过（沙盒 trio SHA、工程 control `5.19.4-58`/`14c08655…`、线上 builds/ -57 现状），**推后重新下载重核 3/3 逐字节一致**：`BluedHush.deb` 116,760 B `67318b12…e38e5`（commit `e1b1d2f9` 13:03:25）、`BluedHush.dylib` 490,992 B `8599ca97…ffda1`（`67ea858d` 13:03:28）、`BluedHush.plist` 305 B `4f552146…eae968`（`fe958f14` 13:03:30；与 -57 同 SHA 属预期）。未删除/未清理 builds/ 其他文件；未改源码、未编译、未重签；未做真机测试。边界：真机验收待 Arue；K1 逐键证据仍未找到；到期语义部分证实；本轮「阶段性通过」不代表真机验收完成。
