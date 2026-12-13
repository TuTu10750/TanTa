# white109-fix3 — 白块 v3：筛选行真身定位与锚定（build `074W109EXP3`）

- Tag: `074W109EXP3`
- 性质：实验版修法 v3（EXP2 真机未修好 → 改为先 dump 树定位真身）
- 执行时间：2026-12-14 02:14–02:50 CST
- **状态：已出包，筛选行「真身」未静态确定**（任务书 §1.3 允许：拿不准就给树 dump 版，不猜锚点）

## §0 基线、二进制与磁盘

| 项 | 值 |
|---|---|
| Ai-TuTu `origin/main` 实际 HEAD（执行前） | **`5842285933b2e2683b31e97d692ac22feeaf35bf`** ✓ 与任务书一致，未触发停机 |
| 修法分支 | `w109exp3` → **`31620d167de6889039d2cf2c301007dcb03a1642`** |
| main 合并 | **`eed83a74438f323f11c4bfe1c40ca3358fe603ef`** |
| IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` ✓（清理后重新解包复验） |
| Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` ✓（161,699,808 B） |

### 0.1 清理前后磁盘数字（本轮 §2 要求）

| 时点 | 可用 | 已用 | 使用率 |
|---|---|---|---|
| **清理前** | `26,134,236 KB` ≈ 24.9 GiB | 807G | **98%** |
| **清理后** | `29,632,740 KB` ≈ 28.3 GiB | 804G | **97%** |
| **腾出** | **`3,498,504 KB` ≈ 3.34 GiB** | −3G | −1% |

清理内容（逐项）：
1. 全部 `.theos` 构建缓存：`/root/*/projects/bluedhush/.theos` + `/root/*/.theos` —— **33 MiB**
2. 10 个过期工作树（`clean26m1/27p1b/28f1/28f2/28f3/28c3/284/w109/w2/28c3`）—— 约 **2.8 GiB**（先 `git worktree remove` 再 `rm -rf`）
3. 解包缓存 `/root/ipa26`（429 MiB，用完即时重解）与 `/root/llvm-pkg`（801 MiB）

> 说明：`df` 显示的是**宿主整机盘**，不反映沙箱 16 GiB 配额（Arue 2026-12-13 口径）。上面数字仅用于说明清理动作的实际回收量。

### 0.2 中断与恢复记录（如实）

- 02:20–02:40 期间沙箱 SSH 在 `kex_exchange_identification` 阶段被对端关闭（TCP 可连、无 banner），重试 5 次 + 等待约 9 分钟均失败；期间在本地克隆了 `Ai-TuTu`（`5842285`）核对基线，未做任何编译。
- 02:42 沙箱重启后恢复；**本轮所有编译都在 Altare `sg-sgp04` 完成**。

## §1 为什么还留着 277→168

EXP2 真机数据：277→168 命中 52 次；`anchor` 行 `menuView y 13→67`（`footerContentMaxY=67`、`hdrH=0.0`），但筛选行仍不可见。

→ 结论（EXP2 自证）：**`menuView` 不是筛选行本体**。`hdrH=0.0` 说明从 TopFix 取到的 `headerView` 高度为 0（`headerView` 属性类型是 `UIView`，真正的 header 是 `emptyHeader`，在 `BDNearbyMakeFriendsSubPageController` 上），所以 EXP2 的锚定算了个错的高度参照。

## §2 v3 做法

### 2.1 保留 EXP1/EXP2 的有效部分

- `p_totalHeight`：`277.0 → 168.0`，门控 = **`BHSwitch_no_nearby_ad`**（身边页去广），其余值原样透传。
- 无独立实验开关、无「实验」球（EXP2 已删，本轮二进制核实 `BHSwitch_white109_fix` = **0** 次）。

### 2.2 新增：子树 dump（前 3 次 refreshUI）

```objc
if (gW3DumpCount < 3) {
    gW3DumpCount++;
    int budget = 90;
    W3DumpTree(topFix, @"topfix", 0, &budget);        // TopFix 整棵子树
    budget = 40;
    W3DumpTree(emptyHeader, @"header", 0, &budget);   // header（从 subPageVC 取）
}
```

每行格式：

```
[BHWhite109] tree tag=074W109EXP3 role=<topfix|header> d=<深度> cls=<类名> frame=<{x,y,w,h}>
             win=<{窗口坐标x,y,w,h}> hidden=<0|1> alpha=<..> super=<父类名> [text=|title=|lbl=]
```

- `win=` 用 `[superview convertRect:frame toView:window]` 计算，**直接用窗口坐标**，避免再被父链坐标系坑一次。
- `budget` 限 90/40 个节点，**只在前 3 次**，避免刷屏。
- 行内自动附 `lbl=`/`title=`/`text=`：含「距离」「在线」的标签会直接显形。

### 2.3 锚定（按窗口坐标带，不猜公式）

- 定位器 `W3FindFilterRow()`（C 递归，深度≤6、扫描≤40 节点）：
  1. 类名含 `Filter` 或 `Sort` → 命中；
  2. 子树里有 `UILabel.text` 或 `UIButton.title` 含 **「距离」或「在线」** → 命中。
- 命中后**取最外层匹配者**（视觉上覆盖整行）。
- 开关开：读其**窗口坐标** `wy`；若 `wy` 已在 **[110, 150]** 带内 → 不动；否则 `Δwin = 110 − wy`，把 `frame.origin.y += Δwin`（同父坐标系 1:1 位移），再打修正前后 frame + 窗口坐标。
- 开关关：**不做还原**（宿主下次 `refreshUI` 会按 53.0 重排），只记录当前 frame/win。
- 定位失败：打 `row=(not-found)`，**不改任何视图**——这就是"不猜锚点乱改"。

### 2.4 边界

| 目标 | 状态 |
|---|---|
| `bd_statusBar_H` | 未改 |
| `p_topHeight` / `p_footerHeight` | 未改 |
| `synchronize` / `setHeight` / `bd_setFrame` | 未改、未 hook |
| 聊天 / 同城页面 | 未改 |
| 冻结文件 `BHChatLiveFix.m` / `BHFlex.m` / `BHRemove*.m` | **未改** |

## §3 三件套与构建清单

| 项 | 值 |
|---|---|
| deb | 624,666 B，SHA-256 `8e9dcc350f21275a504e9b14b3429798019020a56bfdf61a15122095416fada1` |
| dylib | 399,064 B，SHA-256 `fb1b8000fcf8ff122dfeac4c0692e186b3170385f650ec306e231edbfd54bded`（Mach-O arm64 单架构） |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；filter `com.danlan.xiaolan` + `com.bluecity.blued` |
| `074W109EXP3` 出现 | **12** |
| 旧 tag `074W109EXP2` / `074W109EXP1` / `074R28-4` / `074R27P1B` | **0 / 0 / 0 / 0** |
| `BHSwitch_white109_fix` | **0** |
| `109` 字面量 | 44 处（常量注释 + 既有 `y109` 诊断串；具名常量 `WHITE_BLOCK_109`） |
| 构建 | Altare `sg-sgp04`：`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`，**EXIT=0 / 0 error** |

**编译踩坑（如实）**：`__block void (^walk)(UIView *)` 自递归触发 `-Werror,-Warc-retain-cycles` → 改为 C 递归函数 `W3ScanForText()`，第二轮通过。

## §4 树 dump 摘要

**本轮无静态树数据**——dump 是运行时行为（只在真机 `refreshUI` 时打）。静态侧已知的视图结构（用于对照 dump）：

| 属性 | 类型 | 说明 |
|---|---|---|
| `menuView` | `UIView`（只读） | EXP2 误当成筛选行；`setTop(53.0)` 固定偏移 |
| `filterBtn` / `filterLineView` | `UIButton` / `UIView` | 用 `setCenterY` 跟随 menuView |
| `footerContentView` / `footerView` | `UIView` | p_footerHeight=67 区域 |
| `headerView` | `UIView` | **真机 `hdrH=0.0`**（不是真 header） |
| `emptyHeader` | `BDNearbyHeaderView`（在 subPageVC 上） | 真 header，EXP3 dump 会带上 |

**筛选行真身**静态无法唯一确定：`filterBtn`（按钮）和 `filterLineView`（下划线）都是候选，但两者都由 `setCenterY` 定位、且父视图未知。所以 v3 不猜，交给 dump。

## §5 真机清单（Arue 执行）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）。
2. 进**身边页**，等 3 秒（触发前 3 次 `refreshUI` dump）。
3. 看稳态：白块 168，「距离/在线」筛选行——**这次可能已经可见**（如果定位器命中了真身并锚进 110–150 带）。
4. **下拉刷新两次**。
5. **聊天往返**、**同城往返**。
6. **A/B**：悬浮球 →「去广」→「身边」关掉 → 白块回 277、筛选行回原位；再打开。
7. 导出 `BHOverlay.log` 回传。

**日志重点（这次是诊断版）**：
- `[BHWhite109] tree begin/end … n=1..3` —— dump 区间
- `tree … cls=<类名> frame=… win=… hidden=… lbl=/title=` —— **找含「距离」「在线」的那一行**，那就是真身
- `anchor row=<类名> frameBefore/After winBefore/After deltaWin=… band=[110,150]` —— 命中并修正的记录
- `anchor row=(not-found)` —— 定位器没找到，需要看 dump 决定第二轮

## §6 已知限制（如实）

1. **定位器可能命中 `filterBtn` 或 `filterLineView` 之一**（取最外层匹配者）；若真机上筛选项是"按钮组容器"，可能命中容器，导致整行位移正确但内部按钮未跟随 —— 届时看 dump 与 `anchor` 行再定。
2. **110–150 带是按截图标题位置估的**（任务书给定区间）；若真机标题实际位置不同，会出现"可见但偏上/偏下"，需按 dump 修正带。
3. **不做还原**（开关关时靠宿主重排）；若宿主重排不及时，会出现"关了开关筛选行仍偏"，届时需要补还原逻辑（第二轮）。
4. 按 §1.5，**两轮不成就停**：本轮为第一轮（诊断+尝试锚定）。

## §7 推送记录

| 项 | 值 |
|---|---|
| 修法代码提交 | `31620d167de6889039d2cf2c301007dcb03a1642`（分支 `w109exp3`） |
| main 合并 | `eed83a74438f323f11c4bfe1c40ca3358fe603ef` |
| TanTa 推送 commit | `848cafb88a6d7c48a30f9fd885e12ee05f815e9d` |