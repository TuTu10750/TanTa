# white109-fix2 — 白块实验版 v2：筛选行锚定修复（build `074W109EXP2`）

- Tag: `074W109EXP2`
- 性质：实验版修法 v2（Arue 真机反馈 2026-12-14 01:44 驱动）
- 执行时间：2026-12-14 01:47–02:00 CST

## §0 基线与二进制

| 项 | 值 |
|---|---|
| Ai-TuTu `origin/main` 实际 HEAD（执行前） | **`e2440f3d4afeebf3f68ecada5f11f7061cf47fff`** ✓ 与任务书一致，未触发停机 |
| 修法分支 | `w109exp2` → **`1255d6e1c02c57037b33a19c4ed30e65b026c220`** |
| main 合并 | **`143a425672ed6a539091b76ffa32b3cd360cb309`** |
| 二进制 SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` ✓ |
| UUID | `5011EF41-3065-3A51-9104-C30C54190D58` ✓ |

## §1 真机现状（EXP1）与根因

EXP1（`074W109EXP1`）真机结论：277→168 命中有效，身边去广开关 A/B 闭环。缺陷：稳态下「距离/在线」筛选行被顶到标题区上方裁掉，下拉刷新时才露出。

### 1.1 根因（静态实证，本轮新增）

反汇编 `- [BDNearbyTopFixView refreshUI]`（IMP `0x10002eba0`）发现：

```asm
10002edb4: ldr  d8,[x8,#0x5b0]        ; d8 = *(0x106a8c5b0) = 53.0  ← 常量池实读
...
10002ee00: bl   0x106555e40            ; → -[self menuView]
10002ee0c: mov  x20,x0                ; x20 = menuView
10002ee10: fmov d0,d8                 ; 参数 = 53.0
10002ee14: bl   0x10667eb00            ; → -[menuView setTop:53.0]
```

- **`menuView.setTop(53.0)` 是与 header 高度无关的固定偏移**；53.0 是按 277 高度的 header 设计的。
- header 减到 168 后，`p_totalHeight` 变小 → header/tableView 重排，但 `menuView` 的 top 仍按 53.0 放置，落在新标题区之上 → **被裁掉**（下拉刷新会把顶部内容重新贴回去，所以刷新时才露出）。
- 同一 `refreshUI` 内另有 `filterBtn.setCenterY(...)` 与 `filterLineView.setCenterY(...)`（`0x1065f9820` 桩），它们以各自中心为基准，跟随 `menuView` 一起上移。

### 1.2 修复思路（任务书 §1.2 的"等价约束修正"路线）

不直接改宿主 `refreshUI` 的常量（那会造成回滚困难），而是在 `refreshUI` 之后做**一次位置修正**：

- 开关开（=`BHSwitch_no_nearby_ad` 开）：把 `menuView.frame.origin.y` 锚定到 **`footerContentView.frame` 的底边**（`CGRectGetMaxY`）——筛选行容器本身随 header 高度重排，底边即"标题下方可见位置"；`footerContentView` 缺失时退回 `footerView` 底边；两者都缺则不动（保留宿主原值）。
- 开关关：把 `menuView.frame.origin.y` 还原为 **53.0**（宿主原始锚点），并让 `p_totalHeight` 原样透传 → 完整回到宿主行为。
- 修正前后都写日志（见 §1.3）。

## §2 实现（`BHWhite109Fix.m` 重写为 v2）

### 2.1 两个 hook

| hook | 编码核验 | 行为 |
|---|---|---|
| `-p_totalHeight` | `d16@0:8` → `d@:` | 开关开且 `ret == 277.0` → 返回 **168.0**；其余值原样透传（176/321 不透传修法） |
| `-refreshUI` | `v16@0:8` → `v@:` | 先调 orig，再执行 §1.2 的锚定修正（幂等：已在目标位置则不动） |

### 2.2 开关并入身边页去广（任务书 §1.1，最终成品形态）

- **删除** EXP1 的独立开关 `BHSwitch_white109_fix`（`BHSettingsKeys.h` 与 `BHAllKeys()` 均已移除）
- **删除** 面板「实验」球与「白块-109」项（`BHOverlay.m` 已移除）
- 门控改为 **`BHSwitch_no_nearby_ad`**（身边页去广）：**去广开 = 168 + 筛选行锚定；去广关 = 原值透传 + 还原 53.0**
- 二进制核实：`BHSwitch_white109_fix` 字面量出现 **0** 次 ✓

### 2.3 不碰的部分

| 目标 | 状态 |
|---|---|
| `+[BDUIDefine bd_statusBar_H]` | 未改（59.0 = 109 的组成之一，但不触碰） |
| `p_topHeight` / `p_footerHeight` | 未改 |
| `synchronizeTopHeaderWithHeight:` / `setHeight:` / `bd_setFrame:` | 未改、未 hook |
| 聊天页 / 同城页视图 | 未改（只动 TopFix 的 `menuView` 与 `p_totalHeight` 返回值） |
| 冻结文件 `BHChatLiveFix.m` / `BHFlex.m` / `BHRemove*.m` | **未改** |
| `BHSettings*` | 仅删除 EXP1 新增的那一行 key（回到上一版形态） |

### 2.4 日志（tag `074W109EXP2`）

```
[BHWhite109] install begin build=074W109EXP2 switchKey=BHSwitch_no_nearby_ad (nearby-ad switch is the gate; EXP1 independent switch removed)
[BHWhite109] install W109EXP2.p_totalHeight expected=d@: actual=d16@0:8 sim_match=1 installed=1
[BHWhite109] install W109EXP2.refreshUI(anchor) expected=v@: actual=v16@0:8 sim_match=1 installed=1
[BHWhite109] hit tag=074W109EXP2 self=0x… ret=277.0 returned=168.0 delta=109.0 thread=main n=1
[BHWhite109] anchor tag=074W109EXP2 self=0x… nearAd=on menuBefore={…} menuAfter={…} target=… hdrH=… footerY=… footerContentMaxY=… t=…
[BHWhite109] pass tag=074W109EXP2 self=0x… ret=176.0 returned=176.0 nearbyAdSwitch=1 n=1
```

## §3 三件套与构建清单

| 项 | 值 |
|---|---|
| deb | 623,434 B，SHA-256 `a9485e209d71774ebabfc3a518bfcc1cba00627b68cc40727528b6e8dd06a476`（`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`） |
| dylib | 399,024 B，SHA-256 `759bf03b8d78e1940b6d4894f1e48e18aa876239e5eadd81e546980e928d0a67`（Mach-O arm64 单架构） |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；filter `com.danlan.xiaolan` + `com.bluecity.blued` |
| `074W109EXP2` 出现 | **6** |
| 旧 tag `074W109EXP1` / `074R28-4` / `074R27P1B` | **0 / 0 / 0** |
| `BHSwitch_white109_fix` | **0**（独立开关已删） |
| `109` 字面量 | 33 处：常量注释 + `BHSwitch_no_nearby_ad` 无 109 + 既有 `y109` 诊断串；修法本身允许，且已写成具名常量 `WHITE_BLOCK_109` |
| 构建 | Altare `sg-sgp04`，`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`，**EXIT=0 / 0 error** |

## §4 真机清单（Arue 执行）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）。
2. 进**身边页**，**不要下拉**，看稳态：白块应为 **168**，「距离/在线」**筛选行应该在「交友」标题下方可见、可点**。
3. 点一下筛选行（距离/在线）——应该能正常弹出选项。
4. **下拉刷新两次** —— 白块仍 168，筛选行不掉。
5. 进**聊天页**再返回身边 —— 同上；聊天正常。
6. 进**同城页**再返回身边 —— 同上；同城正常。
7. **A/B 对照**：悬浮球 →「去广」→「身边」**关掉** → 回身边页：白块恢复 **277**、筛选行回到原位置；再打开全部恢复。
8. 导出 `BHOverlay.log` 回传。
9. 若异常（筛选行仍被裁/错位/闪退）→ **回滚 REV22** 并把日志发回。

日志认：首行 `build=074W109EXP2`；`install … sim_match=1 installed=1`；`hit … returned=168.0`；每条 `anchor … menuBefore/menuAfter/target/footerContentMaxY` —— 用它能直接看出筛选行被锚到哪个 y。

## §5 已知限制（如实）

- **静态无法预判锚点是否恰好落在标题下沿**：`footerContentView` 的语义是 footer 内容区，未必等于"标题下沿"。若真机显示筛选行窝在标题里或压到列表上，需要按 §1.5 停下并报告实测 `menuBefore/menuAfter/footerContentMaxY`，**不扩围、不猜测其它容器**。
- `filterBtn` / `filterLineView` 用 `setCenterY` 定位，跟随 `menuView` 一起移动；本轮未单独修正它们（若真机显示它们与 menuView 脱节，属第二轮范围）。
- 两轮修不好即停（任务书 §1.5）。

## §6 推送记录

| 项 | 值 |
|---|---|
| 修法代码提交 | `1255d6e1c02c57037b33a19c4ed30e65b026c220`（分支 `w109exp2`） |
| main 合并 | `143a425672ed6a539091b76ffa32b3cd360cb309` |
| TanTa 推送 commit | `b76e08c51fbb4bd65bb5f01cf2a86ab70e14ce7a` |