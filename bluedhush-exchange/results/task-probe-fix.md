# 探针安装编码修复结果（PROBE-FIX-20261210 / 074R21P3）

- task_id: 探针安装编码修复 · build tag **`074R21P3-20261210`**（P2 作废）
- 基线：main HEAD `3a4abff`（父 `0253101`，再上 `a7102a2`）
- 工作分支：**`probe3`**，修复提交 **`a652928`**（父 **`3a4abff`**，GitHub API **2026-12-10 10:54:35 CST**）；main 合并 **`a8c14d5`**（**2 父**，10:54:51 CST）
- 新三件套（覆盖旧 P2）：deb **605,860 B** `42dd8d7e…`；dylib **347,064 B** `35099c7f…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；真机复测待 Arue**

---

## §0 结论先行

1. **根因找到了**：四条安装失败不是宿主方法不存在，而是我上一版在编码核对里多写了一条 **“冒号数 + 2 == method_getNumberOfArguments”** 的二次核。
   - `d@:` 只有 1 个冒号 → 我要求 3 个参数，而实际方法只有 2 个（self、_cmd）→ **必然失败**；
   - 其余同理（`q@:@q` 等）。
2. **修法**：删除这条错误的参数个数核，保留「**归一化整串比对**（剥数字与空格）+ 返回类型首字符」两步；归一化单测 8/8 通过：
   `d@:`≡`d16@0:8`、`d@:@@`≡`d32@0:8@16@24`、`q@:@q`≡`q32@0:8@16q24`、`B@:`≡`B16@0:8`、`v@:@`≡`v24@0:8@16`、`@@:@@`≡`@32@0:8@16@24`、`d@:@q`≡`d32@0:8@16q24`。
3. **A9 后两项 / B4**：改为「**定义类/父类安装 + 类名过滤**」——只记目标类实例，其它类走过只调 orig、不记日志（不会全仓刷日志）。
4. **A10 present=0 是日志口径错**（成功时我把计数变量设成 0 再打印）；改为显式 `present=1/0`，并注明 getter 名与 076 行号。
5. **tag 改 P3**，`base=a7102a2` 不变；`074R21P2-20261210` 在二进制里 **0** 处。
6. 本轮只改 3 个文件（`BHProbeP1.m`、`BHProbeBundle.m`、`BHOverlay.m` 的一行 tag），业务代码 diff 为空。

---

## §1 修法逐条

### 1.1 四条必修（P-1 主探针）

| 探针 | expected | actual（真机日志） | 修前 | 修后（预期/依据） |
|---|---|---|---|---|
| cellHeight | `d@:` | `d16@0:8`（076 L17938 一致） | installed=0 | **installed=1**（归一化相等 + 返回 d） |
| heightForRow | `d@:@@` | `d32@0:8@16@24`（L23155 一致） | installed=0 | **installed=1** |
| numberOfRows | `q@:@q` | `q32@0:8@16q24`（L23151 一致） | installed=0 | **installed=1** |
| recommendModule | `B@:` | `B16@0:8`（L23122 一致） | installed=0 | **installed=1** |
| sceneMatchArray | `v@:@` | `v24@0:8@16` | installed=1 | **不动**，复核仍为 1 |

### 1.2 A9 / A10 / B4 / D1

| 项 | 修前 | 修法 | 修后 |
|---|---|---|---|
| A9 p_totalHeight / switchTopHeight / p_footerHeight | installed=0（expected d@:） | 同 1.1 归一化 | **installed=1** |
| A9 heightForHeader / heightForFooter | installed=0 reason=not defined by self | 改用「定义类/父类安装 + `isKindOfClass:BDNearbyTopFixView` 过滤」；expect `d@:@q`（表 L23156/L23157 实为 `d32@0:8@16q24`） | 方法存在即 **installed=1（filtered）**；方法确实不存在则记 `installed=0 reason=method absent`（真机日志判定，不猜） |
| A10 p_rowForData | installed=1 | 不动 | 仍 1 |
| A10 modelArrayGetter | present=0（日志口径错） | 改为显式 `present=%d` + 名称/行号 | 真机应见 `present=1 (BDNearbyTopFixView -> nearbySceneMatchingModelArray, 076 L23213)` |
| B4 三条 initWithCoder | installed=0 reason=not defined by self | 父类安装 + 三类名过滤（`BDNearbyScrollView` / `BDDynamicADTopView` / `BDNewPartSliderView`） | **installed=1（filtered）**；非这三类只调 orig 不记日志 |
| D1 cellForRow | installed=0（expected @@:@@） | 同 1.1 归一化 | **installed=1** |

### 1.3 安装行对照表（修前→修后，真机复核用）

| # | 探针 | 修前 installed | 修后预期 | 修法 |
|---|---|---|---|---|
| 1 | cellHeight | 0 | 1 | 归一化 |
| 2 | heightForRow | 0 | 1 | 归一化 |
| 3 | numberOfRows | 0 | 1 | 归一化 |
| 4 | recommendModule | 0 | 1 | 归一化 |
| 5 | sceneMatchArray | 1 | 1 | 不动 |
| 6 | syncTopHeader | （P1 轮为 1） | 1 | 不动 |
| 7 | A9.p_totalHeight | 0 | 1 | 归一化 |
| 8 | A9.switchTopHeight | 0 | 1 | 归一化 |
| 9 | A9.p_footerHeight | 0 | 1 | 归一化 |
| 10 | A9.heightForHeader | 0（not defined by self） | 1（filtered）或 0（method absent） | 父类/定义类安装 + 过滤 |
| 11 | A9.heightForFooter | 0（同上） | 同上 | 同上 |
| 12 | A10.p_rowForData | 1 | 1 | 不动 |
| 13 | A10.modelArrayGetter | present=0（口径错） | present=1 | 日志口径修正 |
| 14 | B4.NearbyScrollView.initWithCoder | 0 | 1（filtered） | 父类安装 + 过滤 |
| 15 | B4.DynamicADTopView.initWithCoder | 0 | 1（filtered） | 同上 |
| 16 | B4.NewPartSliderView.initWithCoder | 0 | 1（filtered） | 同上 |
| 17 | D1.BDSessionViewController.cellForRow | 0 | 1 | 归一化 |
| 18 | constraint（P-1e） | （既有只读调用点） | 不变 | 不动 |
| 19 | D2.switchState / heartProbe | 已记（missing=1） | 不变 | 不动 |

---

## §2 二进制核对（新 dylib `35099c7f…` 实测）

| 检查项 | 结果 |
|---|---|
| `074R21P3-20261210` | **1** |
| `074R21P2-20261210` | **0**（旧 tag 清零） |
| `base=a7102a2` / `base=c3851e2` | 1 / **0** |
| `BHProbeBundle` | **22** |
| `BHSwitch_flex_debug` / `page-ball` / `setSkippedViewPredicate` | 1 / 1 / 1 |
| `BHSwitch_no_scene_match` | **0** |
| 6 页面球标签 | REV22 面板原样（本轮未动面板；UTF-16 字节级见上轮同项） |
| libFLEX / FLEXManager | 在（REV22 融合原样） |
| 只读红线 | 未改探针体返回值逻辑；`BHProbeP1.m`/`BHProbeBundle.m` 的 `heightForRow` 体内 0 处取 cell |

**日志自验（P3 等价单测）**：首行 `[T0] probe log boot build=074R21P3-20261210 base=a7102a2 injected=1`、`first_is_boot=1`。

> 说明：沙箱无 iOS 运行时，无法真跑 21 条安装行；已用「归一化单测 8/8 + 编译 0 error + 二进制串核对」替代，真机日志为最终判据。

## §3 构建与交付

- 构建：**10:54:13** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- 三句话口径：代码提交 `a652928` **不含**构建产物（只 3 个源文件）；工作树产物 deb `42dd8d7e…` / dylib `35099c7f…`；TanTa 归档与工作树**同 SHA**（探针版不交付生产，未二次干净重编）。
- TanTa `probe-bundle/` 覆盖：deb **605,860 B** `42dd8d7e25af3d847efaa15f547b6029cbc898bd751f891289084234508ce8dc`；dylib **347,064 B** `35099c7f92c55199020e1be3954210a75133cdbc58edac62e0912a0fed71a690`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
- **P2 三件套作废**：deb 605,740 B `3b4ebce1…`、dylib 347,056 B `689bc00d…`——不许交付、不许装机。
- 构建日志 `results/task-probe-fix-build.log`（SHA `26e64b052efdd9d3781e623978b35d9880130107fe840e5415ad7514a2c3ba5b`，含 `EXIT=0`）。
- 未覆盖：`builds/` REV22 三件套（`d5f0ca8d…`/`793031ff…`）、`~/workspace/your_files/` 基线未动。

## §4 BHLog 占位符

本轮只改安装/比对逻辑与一行 tag，**未新增 BHLog 调用**（沿用上一轮 §4 的对照表）；改动处复核：`installed=0 reason=expected=%@ actual=%@` 2/2、`installed=1 enc=%s (filtered %@)` 2/2、`modelArrayGetter present=%d …` 2/2、`nibInit cls=%@ called=1` 1/1。编译 0 warning。

## §5 21 条探针（一字不增不减）

A1–A10、B1–B5、C1–C4、D1–D2 全部保留；本轮只改安装比对与安装落点，探针体、日志格式、汇总行逐字不变。证据状态全部 **待真机**（B1–B3 为 FLEX 现场查；B5 只采基线，空表副作用待 C 过渡版实测）。

## §6 真机取证（基线 a7102a2，恢复 REV22）

1. 装本探针版（先让父侧备份当前三件套）。**先导日志再操作**：首行必须是 `probe log boot build=074R21P3-20261210 base=a7102a2 injected=1`。
2. **重点核对安装行**：P-1 五条（cellHeight / heightForRow / numberOfRows / recommendModule / sceneMatchArray）必须全部 `installed=1`；A9 三条 =1；heightForHeader/Footer 为 `installed=1 (filtered BDNearbyTopFixView)` 或 `installed=0 reason=method absent`；B4 = `installed=1 (filtered …)`；D1 =1；`modelArrayGetter present=1`。
3. 第一关：启动 10 秒不崩 + 进聊天列表 3 次不崩 + 身边页连续刷新 **5 次**（这次务必真刷，日志里要能看到刷新相关行）。
4. 身边页进 **4 次**（每次等 3 秒、离开停 3 秒以上），dump ×3 + 同刻截图；我的页 dump ×2；聊天列表 dump ×2。
5. 聊天卡片闪：冷启动 1 秒内连抓 2–3 份聊天页 dump + 闪的瞬间截图。
6. 测完**重装 REV22 恢复**（`d5f0ca8d…` / `793031ff…`）；闪退先回滚 REV22，再往下 REV17；REV19/18/16/14/12/10/9 禁装；REV20 与 P2 探针版均已作废。

## §7 未闭合

1. 真机安装行是否如预期全 1（沙箱无运行时，只能给逻辑与单测证据）。
2. A9 heightForHeader/Footer 的最终归属（TopFix 自身 or 父类）以真机安装行为准；本版已兼容两种情况。
3. B4 父类探针虽加过滤，仍 hook 了 UIView 的 `initWithCoder:`——真机若见异常再回滚（任务书允许加过滤的父类安装）。
4. P-1 判定、U-2/U-6/U-3、B/C/D 组结论仍待真机；白块 277 未动。
5. 探针不删，等功能完善后统一去除。

## §8 TanTa 推送提交

- 首次推送：**`10e8b8b`**（TanTa `main`，GitHub API **2026-12-10 10:55:40 CST**；含结果、构建日志、`probe-bundle/` 覆盖三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）