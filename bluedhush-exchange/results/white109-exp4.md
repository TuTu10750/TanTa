# 白块 EXP4 结果：彻底去除白块 + 筛选行钉死（build 074W109EXP4）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | Ai-TuTu main `cacd3437013619e430a02736c62bda67173b36b5` |
| 执行时 origin/main | `cacd3437013619e430a02736c62bda67173b36b5` ✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`（161,699,808 B） |

## §1 三处改动（都在身边页内，不碰 bd_statusBar_H / 聊天 / 同城）

### 1.1 保留 p_totalHeight 277→168（EXP1 起沿用）
`-p_totalHeight`（`d16@0:8`，安装前归一化核 `d@:`）：`ret==277.0 → 168.0`，其余值（176/321）原样透传。门控 = `BHSwitch_no_nearby_ad`（身边页去广开关，无独立实验球）。

### 1.2 新增：synchronizeTopHeaderWithHeight: 高度钳死 168
- 目标类 `BDNearbyMakeFriendsSubPageController`，编码 `v24@0:8d16`（objc_meta 表实读核对，归一化 `v@:d` 比对通过才装）。
- 门控开：**h 恒钳 168.0**（杀“白块变大变小”）；门控关：原样透传。
- 前 20 次打 `sync n= hOrig= hPass=`，便于核对宿主原始高度序列。

### 1.3 新增：筛选行 BDTabSwitchView 钉死
- 递归定位类名含 `TabSwitchView`/`TabSwitch` 的视图（覆盖 Swift 名 `_TtC5Blued21BDNearByTabSwitchView`）。
- 门控开：父不是 `BDNearbyTopFixView` 就 **reparent** 到 topFix；`frame = {15,132,425,27}`；`bringSubviewToFront`；**每次 refreshUI 校验，漂移即复位**。
- 门控关：不钉（宿主重建恢复），只记录。
- 打 `pin reparented= moved= frameBefore= frameAfter= winBefore= winAfter=`。

### 1.4 删除 anchor 定位器
EXP3 的 `W3FindFilterRow / W3LooksLikeFilterRow / W3ScanForText`（按「距离/在线」文本找行的定位器）**整段删除**；保留树 dump 前 3 次，用于验证钉死后坐标。

## §2 磁盘（编译前按 §1.5 检查，98% 已清理）

| 时点 | 可用 | 使用率 |
|---|---|---|
| 清理前 | 18,001,828 KB ≈ 17.2 GiB | 98% |
| 清理后 | 18,258,064 KB ≈ 17.4 GiB | 98% |
| 腾出 | 256,236 KB ≈ 250 MiB | — |

清的是过期工作树 + `.theos`（本轮可用空间本就紧，只腾出 250 MiB；编译够用）。

## §3 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 624,666 B | `1e7dbf5e0e59adb1496932c4634882cc30a87fe8ecefc79eeb35163a72afb044` |
| BluedHush.dylib | 399,072 B | `908a50389c0f7f3f6f25d1fa864e0e310460631abf6220f2c0a36fc5c7936b91` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb 包名/版本：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`

## §4 tag 计数（dylib 内）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP4` | 11 | 本轮 tag |
| `074W109EXP3` / `074W109EXP2` / `074R28-4` | 0 / 0 / 0 | 旧 tag 全清零 |
| `BHSwitch_white109_fix` | 0 | EXP1 独立开关已删 |
| `109` | 44 | 常量注释 + 旧 y109 诊断串（修法允许） |

## §5 编译踩坑（如实）

1. 删 anchor 定位器后，`W3FindFilterRow` 变成未使用函数 → `-Werror,-Wunneeded-internal-declaration`；把定位器三函数整段删除后解决。
2. `w4_syncTopHeader` 一度未接进安装行 → `-Werror,-Wunused-function`；补 `W3Install(subVC, @"synchronizeTopHeaderWithHeight:", @"v@:d", …)` 后解决。
3. 内联 heredoc 里含括号被 shell 误解析 → 改为先写脚本文件再执行。

## §6 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → **白块应彻底消失**（不是变小，是没有），「距离/在线」筛选行在**初始完美位置**（窗口 y≈132）
3. **刷动列表**（上下滑几次）→ 筛选行**不位移**、白块**不出现**
4. **下拉刷新两次** → 同上
5. **换页返回**：进同城→回身边、进聊天→回身边、进我的→回身边 → 筛选行仍在 y≈132，白块不出现
6. **去广开关 A/B**：悬浮球→「去广」→「身边」关掉 → 恢复宿主行为（白块回来、筛选随宿主）；再打开 → 又消失+钉死
7. 导出 `BHOverlay.log` 回传
8. 闪退或布局崩 → **回滚 REV22**

日志重点：
- `[BHWhite109] install … synchronizeTopHeaderWithHeight … installed=1`
- `sync n=… hOrig=… hPass=168.0`（门控开）
- `pin row=…_TabSwitchView reparented=? moved=? frameAfter={15.0,132.0,425.0,27.0} winAfter=…`
- `tree …` 前 3 次，验证钉死后坐标

## §7 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `8529b854939a9abbec9aa012a8f10d2dd9935f89`（分支 `w109exp4`） |
| Ai-TuTu main 合并 | `f495955b0bb292dff98e1b19fb8f3e101ea41693` |
| TanTa 推送 commit | `3ac581046670eb3563059b96c0059c80261dc91c` |

## §8 已知限制

- `{15,132,425,27}` 取自 EXP3 真机初始 frame（任务书给定），若不同机型/字号下宽度不同，可能需按屏宽换算——本轮按任务书固定值执行。
- 门控关不做还原（依赖宿主 refreshUI 重建），与 EXP2/EXP3 一致。
- 本轮为第一轮；两轮不过即停报告。
