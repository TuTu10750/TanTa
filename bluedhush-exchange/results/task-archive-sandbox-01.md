# 任务 ARCHIVE-SANDBOX-01 — 重建工程源码封存到 Ai-TuTu 参考文件夹（只读复制）

- task_id: ARCHIVE · task_revision: ARCHIVE-SANDBOX-01 · 类型：只读复制 + 推送（未改源码、未编译、未产包、未做真机测试）
- 执行锚点：执行时仓库 commit `86906cce73`（任务书推送）；结果引入 commit 见提交报告；**结束时间未核实**

## 0. 基线表

| # | 项 | 实测 | 结论 |
|---|---|---|---|
| 1 | 沙盒工程 `/tmp/r2work/BluedHush` | 存在、可读；文本源码清点 **41 个** | ✔ 可用 |
| 2 | 新仓库 `TuTu10750/Ai-TuTu` main 可推送 | 推送前 head `2dd50e5f5d`；Git Data API（blobs → tree → commit → ref）推送成功 | ✔ 成功 |
| 3 | 禁止项（原版 dylib / 宿主 IPA / 老师材料 / 二进制 / 构建产物 / 激活码） | 逐项未复制；远端树中 `.dylib/.deb/.zip/.ipa/.o/.a` 计数 **0** | ✔ 无违规 |

- 推送共 **3 个提交**（如实记录，非任务书预设的「一次提交」）：`4eae24a5`（主提交：40 个文本源码 + `README.md` + `ARCHIVE-LOG.md` 初版）→ `a1dcb73b`（补 `BluedHush.plist`，首次清点漏了 `*.plist` 类型）→ `ca64fedd`（按 41 文件重生成 `ARCHIVE-LOG.md`）。三次提交信息均为 `bluedhush: archive rebuild source (reference only)` 系列。
- 结论（已证实）：**41 个文本源码已完整封存**；根 `projects/bluedhush/reference/` 现有 43 个文件 = 41 源码 + README + ARCHIVE-LOG；仓库其他项目文件夹未触碰（远端树中 `projects/` 下无其他项目文件被改）。

## 1. 复制清单（远端 `projects/bluedhush/reference/rebuild-source/<相对路径>`）

| # | 相对路径 | 字节 | SHA-256(前12) |
|---|---|---|---|
| 1 | `BluedHush.plist` | 305 | `4f552146b46e` |
| 2 | `HushActivationUI.h` | 861 | `1f7a3545c371` |
| 3 | `HushActivationUI.m` | 4687 | `f87371c603b4` |
| 4 | `HushAntiRecallSnapshot.h` | 849 | `e8ca4f3ba4cd` |
| 5 | `HushAntiRecallSnapshot.m` | 36571 | `54a877a0ecae` |
| 6 | `HushClasses.h` | 40953 | `e524e81ac8a0` |
| 7 | `HushClasses.m` | 36357 | `634dfaefbdaf` |
| 8 | `HushConfig.h` | 1368 | `373972b51a80` |
| 9 | `HushConfig.m` | 6434 | `c3a8167644c8` |
| 10 | `HushDefaults.inc` | 4945 | `93a9123274ff` |
| 11 | `HushFloatBall.h` | 796 | `fcac3a1649aa` |
| 12 | `HushFloatBall.m` | 7194 | `ddf2fd896ed6` |
| 13 | `HushKeys.h` | 13156 | `9ef365e14fc8` |
| 14 | `HushKeys.m` | 11393 | `e30bc2ad2917` |
| 15 | `HushLicense.h` | 1487 | `b118d3cad902` |
| 16 | `HushLicense.m` | 12145 | `91b9382261ee` |
| 17 | `HushLogger.h` | 803 | `82e085da97a7` |
| 18 | `HushLogger.m` | 4459 | `b4bf19702b90` |
| 19 | `HushModuleInstall.h` | 416 | `1265ee4d7cf5` |
| 20 | `HushPatch.h` | 1628 | `0ec9c6197b19` |
| 21 | `HushPatch.m` | 4568 | `32b6ee0b7d84` |
| 22 | `HushRuntimeKeys.inc` | 1343 | `eba97c53d115` |
| 23 | `HushSettingsModels.h` | 12587 | `1482ee311cb8` |
| 24 | `HushSettingsModels.m` | 21586 | `8a27fef9a516` |
| 25 | `HushSettingsPanel.h` | 1603 | `cc4ea6f9f8d8` |
| 26 | `HushSettingsPanel.m` | 13936 | `186a3684abf5` |
| 27 | `HushSettingsRows.inc` | 22462 | `57b0edc444d7` |
| 28 | `Makefile` | 1305 | `64f9e3005a6c` |
| 29 | `Modules/HushAntiRecall.m` | 114671 | `05b0b583958f` |
| 30 | `Modules/HushBackup.m` | 1314 | `418c7a7e1afa` |
| 31 | `Modules/HushGallery.m` | 2841 | `f72016a4c3c1` |
| 32 | `Modules/HushLocation.m` | 2921 | `d4be370bcb5a` |
| 33 | `Modules/HushNearby.m` | 5231 | `3b11c5208443` |
| 34 | `Modules/HushPrivacy.m` | 4246 | `a1eecc25af23` |
| 35 | `Modules/HushPurify.m` | 31668 | `94b9318b2921` |
| 36 | `Modules/HushRisk.m` | 1699 | `9a7c7ee7e92e` |
| 37 | `Modules/HushSpy.m` | 2031 | `ee210ad7e5e3` |
| 38 | `Modules/HushStalk.m` | 3679 | `f76468f234a7` |
| 39 | `Modules/HushUnlock.m` | 11390 | `c022cdc37bf8` |
| 40 | `Tweak.x` | 3058 | `a8573c07e3f3` |
| 41 | `control` | 448 | `14c08655898e` |

- 清单来源：沙盒 `/tmp/r2work/BluedHush` 递归清点（排除 `.theos`、`packages`、`rootless`、`.git`），仅收 `.m/.h/.inc/.plist` 与 `Makefile/control/Tweak.x`，且仅 UTF-8 可解码文本。

## 2. 验收逐项

| # | 项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 远端清单与沙盒清点一致（文件名+数量；抽查 SHA） | **是** | 远端 `rebuild-source` 41 文件；抽查 `HushLicense.m` `91b9382261ee`、`Makefile` `64f9e3005a6c`、`control` `14c08655898e`、`Tweak.x` `a8573c07e3f3` 均与本地一致 |
| 2 | `reference/README.md` 与 `reference/ARCHIVE-LOG.md` 已建且内容与本轮实际一致 | **是** | README 写明「旧逆向重建工程源码封存副本、原版二进制与老师材料绝不在此、封存时间、来源路径」；ARCHIVE-LOG 含 41 行清单与三次提交记录 |
| 3 | 未复制任何禁止项（逐项确认） | **是** | 未复制原版 dylib（`/root/bluedhush/…`）、宿主 IPA、老师材料（Enhancer/FakeGPS/FakeTools/eric.deb/两份注入包 zip）、任何 `.deb/.dylib/.zip/.ipa/.o/.a`、`.theos/packages/rootless`；全文无任何激活码值 |
| 4 | 未改沙盒源码、未编译、未产包、未碰 TanTa builds/ | **是** | 沙盒零写入（仅 `cat`/`sha256sum`/`os.walk` 只读）；TanTa 侧只新增本结果文件 |

## 3. 未闭合项

1. **提交次数偏差**：任务书写「一次提交」，实际 3 次（原因：首清点漏 `*.plist` → 补提交；再重生成 ARCHIVE-LOG 以准确记录 41 文件）。如父侧要求严格单提交，可用 squash/重写历史处理；本轮未自行改写历史。
2. `*.plist` 只含 `BluedHush.plist`（305 B，文本）——工程内无其他 plist。
3. 未做真机测试、未编译、未产包（均不在本轮范围）。
4. TanTa 的 HANDOFF 未更新（任务书未要求；本轮仅在 TanTa 新增 results 文件，不碰 builds/ 与其他文件）。
