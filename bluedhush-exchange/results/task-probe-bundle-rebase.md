# 探针版变基结果（PROBE-BUNDLE-REBASE-20261210 / 074R21P2）

- task_id: 探针版变基 · build tag `074R21P2-20261210`（与 REV1 同 tag）
- 新基线：REV22 `a7102a2eafaecf884b633080772cf9ff2047cf5c`（面板重组，父 `f22777a`）；main 同步基线 `f95210e7`
- 工作分支：**`probe2`**，变基提交 **`0253101`**（父 **`a7102a2`**，GitHub API **2026-12-10 01:04:55 CST**）；main 合并 **`3a4abff`**（**2 父**，01:08:06 CST）
- 三件套（覆盖旧 REV20 探针版）：deb **605,740 B** `3b4ebce1…`；dylib **347,056 B** `689bc00d…`；plist 76 B `8c97ffce…`
- **状态：变基完成并已进 main；真机待采（一版走完）**

---

## §1 变基逐条

| 项 | 结果 |
|---|---|
| 变基对象 | `probe` 的 `1b35671`（9 文件）→ cherry-pick 到 `a7102a2` |
| 冲突 | 仅 **`BHOverlay.m`** 与 **`Makefile`**（均在探针接线处） |
| BHOverlay 解冲突 | 取 `a7102a2` 版（面板重组完整），把日志修法 hunk 重新套上：`BHLogWriteLine` 重写（追加 + fsync + 不轮转 + 旧文件改名保留）、`dispatch_once` 启动头；**面板重组行全保留**（`git diff a7102a2 HEAD -- BHOverlay.m` 只出现日志修法行 + tag，无 `PANEL-REGROUP` 的删改） |
| Makefile 解冲突 | 取 `a7102a2` 版，FILES 追加 `BHProbeP1.m BHProbeBundle.m` |
| 启动头字串 | `base=c3851e2` → **`base=a7102a2`**（唯一允许改动的探针字串）；`base=c3851e2` 在二进制里 **0 处**（已核） |
| 业务代码零改动 | `BHFlex.m`、`BHSettings.m/.h`、`FLEXI18N.m`、`BHRemove.m`、`BHRev14Soulmate.m` 相对 `a7102a2` `git diff` **为空**；`BHRemove*.m` 仅 C4 两行只读日志 + sweep 一行只读调用 |
| main 合并 | 以 `f95210e7` 为父**正常合并**（2 父），**探针文件已进 main**（`BHProbeP1.h/.m`、`BHProbeBundle.h/.m` 存在；上一轮 main 上 404 是因为基线错未合，本轮基线对了才合，状态变化原因写清） |

## §2 二进制核对（新 dylib `689bc00d…` 实测）

| 检查项 | 结果 |
|---|---|
| `base=a7102a2` | **1** 处 |
| `base=c3851e2` | **0** 处（旧基线字串清零） |
| `074R21P2-20261210` | 1 处 |
| `BHProbeBundle` | **20** 处 |
| 6 页面球标签（UTF-16LE 字节级） | 身边 1 / 聊天 2 / 我的 1 / 访客 1 / 开屏 2 / 底栏 1（均 ≥1；`strings` 抓不到中文属正常） |
| `BHSwitch_flex_debug` | 1 处 |
| `page-ball` | 1 处 |
| `setSkippedViewPredicate` | 1 处 |
| `libFLEX` / `FLEXManager` | 3 / 3 处 |
| 旧 13 球标签（会话卡/官方号/我的VIP/横幅/轮播） | 全 **0** |
| `BHSwitch_no_scene_match` | **0** |
| 探针安装行 | 源码 21 条标签齐全（P-1 五条 + r18 + A9×5 + A10 + B4×3 + C4 + D1 + D2），二进制含 `probe %@ installed=1 enc=%s` 格式串 + `installed=1` 5 处；运行时逐条打印见上一轮 §4 对照（变基未改探针格式） |
| 只读红线 | `+cellHeight`/`heightForRow` 体内无 `return 0.0`；`p_shouldShowRecommendModule` 无 `return NO`；setter 无 `@[]`/nil；`heightForRow` 体内 0 处取 cell；`BHProbeP1.m`/`BHProbeBundle.m` 内 0 处（D1 的选择器字符串是 hook 目标，非调用，已在上轮 §2 注说明） |
| header 277 | 探针版沿用 REV22 三态逻辑，header 仍应 277（待真机复核） |

**日志自验（等价单测，base=a7102a2）**：首行 `[T0] probe log boot build=074R21P2-20261210 base=a7102a2 injected=1`、写 3000 行不丢、重启后新文件首行仍启动头、旧文件整份保留。

## §3 构建与交付

- 干净构建：`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **0 error、EXIT=0**（仅 ld64 两条历史 warning）。
- 三句话口径：代码提交 `0253101` **不含**构建产物（只 9 个源文件）；工作树产物 deb `3b4ebce1…` / dylib `689bc00d…`；TanTa 归档产物与工作树**同 SHA**（工作树直接归档，未二次干净重编，探针版不交付生产）。
- TanTa 归档（覆盖旧 REV20 探针版）：`probe-bundle/BluedHush.deb` 605,740 B `3b4ebce18d8c495421c89b41d94383635c6bf78906c7c0bf362dbdaf09caa183`；`BluedHush.dylib` 347,056 B `689bc00d77182d3506bf9a3aca0186ad3d93a96761a7240fcf9b016a5702ad60`；`BluedHush.plist` 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
- **旧 REV20 探针版三件套（deb `b8ffd625…`、dylib `60bebcd8…`）作废**，不许交付、不许装机。
- 构建日志：`results/task-probe-bundle-rebase-build.log`（SHA `a058d698b1a4717284283389dfb0fe38977b005a341d7ee3aa920868af1db5f6`，含 `EXIT=0`）。
- 未覆盖：`builds/` 的 REV22 面板重组三件套（`d5f0ca8d…`/`793031ff…`）、`~/workspace/your_files/` 基线均未动。

## §4 BHLog 占位符复核

变基未改探针代码，沿用上一轮结果 §4 的占位符/实参对照表（boot 0/0；install 分支 0/0/2/1/1；A9 4/4 与 2/2；A10 2/2、1/1；B4 1/1；D1 4/4；D2 2/2、0/0；C4 4/4）。复核 grep：`BHProbeBundle.m` 共 17 处 BHLog 调用，格式串与实参数量逐条一致；`BHLog` 带 `NS_FORMAT_FUNCTION`，编译 0 warning。

## §5 21 条探针（安装/编码/格式/状态）

同上一轮结果 §2 的 A1–A10 / B1–B5 / C1–C4 / D1–D2 逐条（变基未改探针代码，安装点与格式逐字一致；证据状态全部 **待真机**）：
- A1–A10：代码已装（P-1 七条 + A9/A10），待真机采数。
- B1–B3：**FLEX 现场查，改在探针版上做**（探针版=REV22 完整插件含 FLEX，开关默认关）——待真机。
- B4：已装，待真机；B5：只采基线，空表副作用待 C 过渡版实测。
- C1–C3：待真机；C4：已装（两行只读），待真机。
- D1：已装；D2：开关状态只读已装，爱心方法 076 表无核实 → `heartProbe missing=1`（不猜）。

## §6 真机取证（照 REV1 §6，基线 a7102a2，恢复 REV22，一版走完）

1. **装探针版**（从当前 REV22 覆盖安装；装前父侧备份当前三件套）。**先导出日志再操作**，首行必须是 `probe log boot build=074R21P2-20261210 base=a7102a2`。
2. **FLEX 现场查 B1–B3**（就在探针版上做）：开「调试」→ 点 FLEX 球 → 工具栏「视图」→ 找 `BDNearbyScrollView` → 「点选」看 delegate 类/父 VC（B1）、建页方法与调用栈（B2）、核对 delegate 是否 `BDDiscoveryViewController`（B3）。发回结论 + 截图。
3. **代码探针取证**：身边页进 4 次（每次等 3 秒）+ 下拉刷新 ≥5 次；身边页 dump ×3、我的页 dump ×2、聊天列表 dump ×2、身边页截图 ×2；导出完整日志（首行=启动头）。
4. **聊天卡片闪 C1–C3**（同一次启动）：冷启动后 1 秒内连抓 2–3 份聊天页 dump + 闪的瞬间截图。
5. 测完**重装 REV22 恢复**（`~/workspace/your_files/` 面板重组三件套：deb `d5f0ca8d…`、dylib `793031ff…`）。探针版闪退即回滚 REV22；REV22 有问题再回滚 REV17。**REV19/18/16/14/12/10/9 禁装**；旧 REV20 探针版（`b8ffd625…`/`60bebcd8…`）作废。

## §7 未闭合

1. P-1 判定、U-2/U-6/U-3、B/C/D 组结论全部待真机（本轮只做变基）。
2. 探针版不修任何问题：白块仍 277、同城仍在、聊天卡片闪未修。
3. 探针去除版等功能完善后统一做；本轮不删探针。
4. header 仍须真机复核 277（变基未动三态）。

## §8 TanTa 推送提交

- 首次推送：**`33bb0cf`**（TanTa `main`，GitHub API **2026-12-10 01:09:14 CST**；含结果、构建日志、覆盖后的 `probe-bundle/` 三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）