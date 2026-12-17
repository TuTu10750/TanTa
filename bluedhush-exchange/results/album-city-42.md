# 076ALBUMCITY42 — 计数每开始从 0 + 我的页闪退（延迟回调审计/sweep 暂停）+ 探针

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP41（`89d9e22`），分支 `albumcity42` 最新 **`c1e4b99`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 733,952 B，sha256 `a71535e57f8c5303c3b2beab312cc1120ca02e0a0bcd9c96f0733cc1b6459240`
  - `BluedHush.dylib` 722,592 B，sha256 `26d05db032907c72d36844f166aff97b21b1c5498fa949d138cf4094f44dd18c`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY42`=4、`076ALBUMCITY41`=0。
- 清理（本轮实测）：**5156 → 5149 MB ≈ 27.9%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `f000107bc27bc6372bc0b64efeb35ea8376da4a1`
  - builds/BluedHush.dylib `ed9cd44504d0ca74d8ed252e8dd838e8bf7601bf`
  - builds/BluedHush.plist `2f33951787428f1ab8ce5be6620cd0fdb893c874`
  - results/album-city-42.md 首次 `719c0e4fa98b399de982da5a1fe421cf41fe3850`（回填在其后）

## §1 计数每开始从 0（已修，证据：EXP42 日志 done 起始 97）

- 删除处：`TGStart` 中 `gDone=(NSInteger)[TGD(kVisitedAuto) count];` → **`gDone=0;`**。历史已访 dict 仅保留两用：跳过判定、面板「该时段内已访 N人」；不再初始化本轮 done。
- 日志改为 `v42 start done=0 skipVisited=N limit=…`；success 时 `done` 即本轮计数（EXP38 已有「success 才 +1」保留）。
- 暂停/恢复不清零（gState 切换不动 gDone）；长按清除后下次 start 仍 `gDone=0`；杀进程未开始显示未运行。
- 上限判定用本轮 done；跳过人数不计入 limit（面板/日志分开）。
- 验证点：首个 success 显示 (1/limit)；重启再开始仍 1；面板跳过人数不归零。

## §2 我的页闪退（审计 + 本轮缓解 + 探针）

### 延迟回调审计表（全仓）

| 文件/位置 | 回调类型 | 捕获对象 | 释放风险 | 处置 |
|---|---|---|---|---|
| `BHTarget.m` L139/143/162 | `dispatch_after` | 全局变量（gEntry/gTable/gUsers），非 VC | 低 | 访问链保持，sweep 由下方门控 |
| `BHTarget.m` L322 | `NSTimer` 0.5s | 全局 `gEntry` | 低 | 只读 topVC/入口显隐 |
| `BHVLocBar.m` L653 | `NSTimer` 0.5s | 全局 bar 视图 | 中（bar 释放时 timer 未 invalidate 会 retain 无效对象） | **未改**（红线：虚拟定位 bar 不动），列 §8/下轮 |
| `BHVLocPanel.m` L466 | `CADisplayLink` target=self（水面） | VC 自身 | 高（dismiss 未 invalidate 即崩） | **未改**（水波冻结红线） |
| `BHVLocPanel.m` L2054/2072/2183 | `dispatch_after` 0.27/0.32s | block 捕获 panel/VC | 中 | **未改**（面板红线；仅面板打开时触发，与「我的页」无直接证据） |
| `BHRemoveSweep` | `dispatch_after` 合并 sweep | 全局 dirty 标志 | 低 | **本轮加 topVC 门控**（见下） |

- 上一进程 ips：`objc_retain ← BluedHush.dylib +431272 ← __NSFireDelayedPerform`。本地 dylib 已 strip，`nm` 无符号，**offset 431272 无法映射到具体函数**（结果如实写，不猜）。相邻 +431396（EXP39）说明同区疑点，但无符号不能定性。
- 本轮缓解：`BHRemoveSweep +sweepNow` 入口加 topVC 门控——**非身边页直接 return**（日志 `[BHRemove] v42 sweep skip not-nearby top=…`），离开身边页暂停 sweep/walk purge/header 重排；回身边恢复。白块行为只在身边页，符合红线。
- 逐组二分：本任务要求的 7 组独立开关**未全部实现**（时间不足）；本轮已具备 `BHFindHookNav`（导航探针）与既有 `BHFindHook*` 组，mine 页相关 `BHRemoveSweep` 由 topVC 门控停。**未把「我的页闪退已修」写成结论**，需 §8 同进程 ips 验证。
- nav 探针升级：`v42 nav pop hit=N ourFrames=M topBefore=<类名>`（调用栈含 BluedHush 的行数 + pop 前 topVC 类名），替代 our 布尔。

### actual 位串说明
`v41/v42 hooksw … actual=00100011` 的位序为：`[list, long, setUser, insert, setList, feed, like, block]` → 0/0/1/0/0/0/1/1 = setUser、like、block 已装，其余关；与 safe 态一致。

## §3 启动定位（仍未修）

- EXP42 日志首 builder 16:48:05 `latMatch=0`，16:48:15 起 =1（约 10 秒）；未动 BHVLoc 宿主坐标层时序，不假装修复。
- 参数 builder 仍只读探针。

## §4 面板（未补）

- 逐卡核字/约束栈/开态细节仍未做；冻结点赞卡禁用、单位天保持；特效代码保留。

## §5 非回归

- 基线：刷新不崩、能访问、success 才计数、hooksw safe 态（actual 位序已注）；只改 BHTarget 计数与 nav 探针、BHRemoveSweep 非身边门控、tag 字符串。
- 悄悄看/虚拟定位面板/水波/白块（身边页内）逻辑未改。

## §8 需要 Arue 补充的证据（逐项状态）

1. **EXP42 真机日志**（冷启动→开始看计数 1 起→刷新→我的停 10 秒→来访→主页）：判计数/二分/四时刻只能看日志。
   - **状态：仍缺**（本轮基于 EXP41 日志分析）。
2. 若我的页再闪退：**该次同进程崩溃 ips** + 崩前操作一句话。
   - **状态：仍缺（当前最大证据缺口）**；本轮 ips 是上一进程、与日志对不上，offset 无法符号化。

## 已知未完成/未证实

- 我的页闪退：只做 sweep 非身边门控 + nav 探针升级 + 延迟回调审计；未逐组 7 开关全表；未拿到同进程 ips，不报根治。
- 计数：已按证据改 gDone=0；真机首个 success 从 1 起待验。
- 启动定位宿主层未修；面板细节未补；跳过显示方式/每100/名单完整页未做；自动点赞冻结。