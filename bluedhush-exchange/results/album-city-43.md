# 076ALBUMCITY43 — 我的页闪退：offset 符号化 + sweep/walk 双重门控 + nav 栈证据

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP42（`c1e4b99`），分支 `albumcity43` 最新 **`dbc6a8c`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 733,804 B，sha256 `1428941cb5eb7e38290c67b369807d5f3e66efd0a64d041b9c5d929de1a939e0`
  - `BluedHush.dylib` 722,592 B，sha256 `1f5ba8540e5bf863082b4855152c472ea36d60d31b9a2d0f8d9793c1a3b32818`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY43`=4、`076ALBUMCITY42`=0。
- 清理（本轮实测）：**5157 → 5149 MB ≈ 27.9%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `82d39340c4ba1fd4e5e99305a2e8fb611d56eb5e`
  - builds/BluedHush.dylib `72af31ad4a261ead07c168ba8cb8330b6c0b8558`
  - builds/BluedHush.plist `f85dcb436322c5fca5df04c0a65a073d2fc0a504`
  - results/album-city-43.md 首次 `9b4937589672a4117fff7683da765f695c5b3040`（回填在其后）

## §1 我的页闪退

### offset 符号化（本轮实测手段与结论）

- 手段：`llvm-nm -n` / `-a -n` 读 `.theos/obj/arm64/BluedHush.dylib`（构建产物），取 ≤ 目标 offset 的最近导出符号。
- 结果：
  - `432264 (0x69888)` → 最近导出符号 `_BHTargetInstall`（地址 424568），delta **+7696**
  - `431272 (0x694a8)` → `_BHTargetInstall`，delta +6704
  - `431396 (0x69524)` → `_BHTargetInstall`，delta +6828
- 结论：三个 offset 都落在 **BHTarget.m 编译区**（BHTargetInstall 之后的静态函数段）；但所有 `static` 函数已被 strip（`llvm-nm -a` 仅 110 条，无 TGStep/TGCell/sweep 等），**无法映射到具体函数名**。这是本轮能拿到的最大精度，如实写，不猜。

### 延迟回调审计表（全仓，结论与探针分开）

| # | 位置 | 类型 | 捕获对象/强弱 | 目标释放后风险 | 开关 |
|---|---|---|---|---|---|
| 1 | `BHTarget.m TGStep` 内 0.5s / 1.8s / interval dispatch_after | dispatch_after | 全局 gEntry/gTable/gUsers（strong 全局） | 低（无 VC 捕获） | 归寻找目标组 |
| 2 | `BHTarget.m` 入口 `NSTimer` 0.5s | NSTimer | 全局 gEntry | 低 | 归寻找目标 UI 组 |
| 3 | `BHTarget.m TGCell addSweepVisible` 0.5s | dispatch_after | CAGradientLayer 局部（strong） | 低（只 remove 自身 layer） | 归面板组 |
| 4 | `BHVLocBar.m` 0.5s `NSTimer` | NSTimer | 全局 bar（strong） | **中**：bar 若移除 timer 未 invalidate 会 retain 无效对象 | `BHFindHookLocBar`（本轮新增，默认 ON） |
| 5 | `BHVLocPanel.m` `CADisplayLink` target=self（水面） | CADisplayLink | VC 自身 strong | **高**：dismiss 未 invalidate 即崩 | 水波冻结红线，未改 |
| 6 | `BHVLocPanel.m` 0.27/0.32s dispatch_after | dispatch_after | block 捕获 panel/VC strong | 中 | 面板红线，未改 |
| 7 | `BHRemoveSweep` `dispatch_after` 合并 sweep | dispatch_after | 全局 dirty 标志 | 低 | 本轮 walk/sweep 双重门控 |

- **我的页相关钩 encoding 核对**：`BDMineViewController2/3`、`BDMineHeaderView3` collection/header/layout 的安装清单在 EXP42 日志 L679–691（探针），本轮未改其 hook；无证据指向具体钩（缺同进程 ips）。

### 本轮修复/缓解

1. **sweep 与 walk 双重 topVC 门控**（EXP42 只挡 sweepNow 入口，日志显示 walk purge 在主页/我的页仍 953 条）：新增 `BHR43IsNearbyTop()`（presented→tab.selected→nav.top 循环解析），`sweepNow` 入口与 `walk:` 入口都判；非身边页直接 return，日志 `[BHRemove] v43 sweep skip not-nearby`、`[BHRemove] v43 walk skip not-nearby`（各限 5 条）。这样 `walk purge`/mine probe/header 重排全部停。
2. **nav 探针补栈**：`v43 nav pop hit=N ourFrames=M topBefore=<类名> ourFirst=<首个 BluedHush 栈帧>`，`ourFirst` 直接给模块+offset，替代 ourFrames 计数归因。

### 未证实（不报根治）

- 我的页闪退是否由 walk purge 导致：无同进程 ips，无法确认；本轮只切断「非身边页 walk/sweep」这条已证高频路径。
- 7 组独立二分开关未全部实现（`BHFindHookLocBar` 新增；其余按现有 `BHFindHook*` 组），未做完整逐组关停矩阵。
- 悄悄看/面板 displaylink 未改（红线）。

## §2 离开身边页 UI 全停

- sweep + walk 双门控落地（见上）；BHTarget footer 已在 EXP41 加 `TGIsNearby` 门控；入口/定位条仅显隐；列表刷新只在身边页。
- 预期：进主页/我的/聊天期间 `walk purge` 与 `sweep` 日志为 0（仅 skip 汇总），访问计数继续；回身边恢复。真机待验。

## §3 启动定位（仍未修）

- EXP43 日志首 builder 17:11:07 `latMatch=0`，17:11:15 起 =1（约 8 秒）；未动 BHVLoc 宿主坐标层，builder 只读探针。四时刻表未实现。

## §4 面板（未补）

- 逐卡核字/约束栈/开态细节未做；冻结点赞卡禁用、单位天保持；特效代码保留。

## §5 非回归

- 计数 1 起（EXP42）保留；刷新不崩/能访问/success 才计数/hooksw safe 态保留；actual 位序：`[list,long,setUser,insert,setList,feed,like,block]`，`00100011`=setUser/like/block。
- 仅改 BHRemoveSweep（双门控）+ BHTarget（nav 探针/tag）+ tag 字符串；悄悄看/白块/虚拟定位面板/水波未改。

## §8 需要 Arue 补充的证据（逐项状态）

1. **EXP43 真机日志**（冷启动→开始计数 1 起→我的停 10 秒→来访→主页→聊天）：判二分/UI 全停/四时刻。
   - **状态：仍缺**（本轮基于 EXP42 日志分析）。
2. 若我的页再闪退：**同进程 ips**（时间在日志时段内）+ 崩前操作一句话。
   - **状态：仍缺（连续两轮最大证据缺口）**。

## 已知未完成（不报全功能完成）

- 我的页闪退未取得同进程 ips，未报根治；只切断非身边页 sweep/walk 高频路径。
- 启动定位宿主层未修；面板逐卡/约束/开态未做；7 组二分开关未全量；静默 100 人提示/划线隐藏/名单完整页未做；自动点赞冻结。