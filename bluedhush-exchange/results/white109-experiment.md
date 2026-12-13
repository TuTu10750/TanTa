# white109-experiment — 白块减 109 实验版（build `074W109EXP1`）

- Tag: `074W109EXP1`
- 性质：**实验版修法**（Arue 2026-12-14 01:27 直接指令，跳过 REV28-4 采样与设计评审，直接真机验证，坏了回滚 REV22）
- 执行时间：2026-12-14 01:28–01:40 CST

## §0 基线、二进制与授权

| 项 | 值 |
|---|---|
| Ai-TuTu `origin/main` 实际 HEAD（执行前） | **`13c85b9abb61083438c8e9f0aa410f9e7a44b6cb`** ✓ 与任务书一致，未触发停机 |
| 探针/修法分支 | `w109exp1` → **`92f2eec0d5a74ad995901a504ab3895ff4cf6b47`** |
| IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` ✓ |
| Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` ✓ |
| 版本 / 架构 / cryptid / UUID | 7.50.3 / arm64 / cryptid=0 / `5011EF41-3065-3A51-9104-C30C54190D58` ✓ |

**证据基础（引用，不重采）**：公式 277 = 101 + 67 + 59 + 50 同对象同周期 48/48；REV28-2 矩阵 40/44 生产链只在身边页触发；目标 168 = 277 − 109。

## §1 实现（唯一改动）

### 1.1 Hook 与替换逻辑

```objc
static double wh109_pTotalHeight(id self, SEL _cmd) {
    double ret = gWH109_pTotalOrig(self, _cmd);          // 先调 orig
    BOOL sw = WH109SwitchOn();                            // 开关
    double out = ret;
    if (sw && fabs(ret - WHITE_BLOCK_277) < 0.01) {       // 仅 277.0
        out = WHITE_BLOCK_TARGET;                          // → 168.0
        BHLog(@"[BHWhite109] hit tag=074W109EXP1 self=%p ret=%.1f returned=%.1f delta=%.1f thread=%s n=%lu", ...);
    } else {
        BHLog(@"[BHWhite109] pass tag=074W109EXP1 self=%p ret=%.1f returned=%.1f switch=%d thread=%s n=%lu", ...);
    }
    return out;
}
```

- **编码核验**：安装前 `class_getInstanceMethod(BDNearbyTopFixView, p_totalHeight)` 取编码，归一化后比对 `d@:`；不符则 `installed=0 reason=encoding mismatch (STOP, no fallback)`。
- **命中/透传都有入口日志**，带 tag、ret、returned、delta、线程、累计计数。

### 1.2 具名常量与来源（任务书 §1.4 要求 109 允许，但须具名+注释）

```objc
#define WHITE_BLOCK_109    109.0   // = bd_statusBar_H(59.0) + p_totalHeight 末尾 50.0
#define WHITE_BLOCK_277    277.0   // 实测稳态 p_totalHeight 返回值
#define WHITE_BLOCK_TARGET (WHITE_BLOCK_277 - WHITE_BLOCK_109)   // 168.0
```

来源实证（本轮复核，非推断）：
- `bd_statusBar_H` = **59.0**：常量池 `0x106a8c210` 实读 = 59.0；
- `p_totalHeight` 末尾浮点立即数 = **50.0**：`movz #0x4049 << 48` = `0x4049000000000000` = 50.0；
- 59.0 + 50.0 = **109.0**；101 + 67 + 59 + 50 = **277.0**；277 − 109 = **168.0**。

### 1.3 不碰的部分（逐项）

| 目标 | 状态 |
|---|---|
| `+[BDUIDefine bd_statusBar_H]` | 未改（共享 getter 跨页实证） |
| `p_topHeight` / `p_footerHeight` 返回值 | 未改 |
| `synchronizeTopHeaderWithHeight:` / `setHeight:` / `bd_setFrame:` | 未改、未 hook |

### 1.4 开关 `BHSwitch_white109_fix`

- 定义：`BHSettingsKeys.h` → `BHKeyWhite109Fix @"BHSwitch_white109_fix"`
- 注册：`BHSettings.m` 的 `BHAllKeys()` 追加 → 构造函数 `BHRegisterSwitchDefaults` 自动写入 `@YES`（**默认开**）
- 读取：`WH109SwitchOn()` 无值时返回 YES；关掉后全透传（不重装即可 A/B 对照）
- 面板：新增「实验」分类球，单项「白块-109」（`BHOverlay.m` buildGroups）

### 1.5 严格单 hook

`Tweak.xm` 中 `BHProbeRev28P4Install();` 已注释（**文件保留**），C3/G2/F1 保持停用；本 build **只激活 `BHWhite109FixInstall()`**。

历史探针 active 清单（如实披露）：`BHProbeP1Install()`（5 点）、`BHProbeBundleInstall()`（5 点）仍启用——既有行为，未改动，与 `p_totalHeight` 无交集。

### 1.6 冻结文件

`BHChatLiveFix.m`（聊天修法 A1–A5）/ `BHFlex.m` / `BHRemove*.m` / `BHSettings*` 的**既有功能逻辑未改**；`BHSettings*` 仅追加一个新 key（`BHSettingsKeys.h` +1 行、`BHSettings.m` +1 行），不触碰任何已有开关定义。12 组功能与面板项未改。

## §2 三件套与构建清单

| 项 | 值 |
|---|---|
| deb | 622,744 B，SHA-256 `a899d53723ce5223f0263c2dec9b53d3cfd783e8088f135d64bf7f805e0c9bb0`（包名 `com.aitu.bluedhush`，Version `1.0.0-1`，Architecture `iphoneos-arm64`） |
| dylib | 382,616 B，SHA-256 `5be642d9a50f5b2cfaa0777318383e9530ee25831e7434924db7181f39699b44`（Mach-O arm64 单架构） |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`；filter = `com.danlan.xiaolan` + `com.bluecity.blued` |
| `074W109EXP1` 出现 | **4** |
| 旧 tag `074R28-4` / `074R28C3` / `074R27P1B` / `074R26M1` | **0 / 0 / 0 / 0**（停用探针的字面量已改为 `W109-INACTIVE`） |
| `109` 字面量 | 28 处；来源：① 开关名 `BHSwitch_white109_fix`（含 "109"，2 处）、② 既有 `[BHRemove] y109 …` 诊断串、③ 本模块常量注释文本（**修法本身允许**，且已写成具名常量 `WHITE_BLOCK_109`） |
| 构建 | Altare `sg-sgp04`，`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=`（`MODULESFLAGS=` 为沙箱既有约束），**EXIT=0 / 0 error** |

## §3 真机清单（Arue 执行，大白话）

1. 覆盖安装 `BluedHush.deb`（**不用卸载** Blued、**不用卸载** FLEXTest）。
2. 打开 Blued，进**身边页**，看**白块高度**：应该从 277 变成 **168**（第一个 cell 会顶上来）。
3. 在名单最上面**往下拉一次松手**触发刷新，等刷新完；**再下拉一次**（共 2 次）——看刷新后白块是否仍是 168。
4. 点**同城**标签进同城页，再点回**身边**——看身边白块高度是否仍 168。
5. 进**聊天页**（任一会话）再返回身边——看身边白块高度是否仍 168，聊天页是否正常。
6. 进**我的页**再返回身边——同上。
7. **关掉开关对照**：点悬浮球 → 「实验」→「白块-109」关掉 → 回身边页，白块应**恢复 277**；再打开应回到 168。
8. 点**黄色小悬浮球** → 导出日志（`BHOverlay.log`），回传。
9. 若闪退或布局崩：**直接回滚到 REV22**（`~/workspace/your_files/` 里的三件套），并把日志发回。

**日志查找**：首行 `build=074W109EXP1`；`[BHWhite109] install installed=1 … constant109=109.0 (=59.0 statusBar + 50.0 const) target=168.0`；命中行为 `hit … ret=277.0 returned=168.0 delta=109.0`；非 277 值为 `pass … ret=<原值> returned=<原值>`（176/321 等必须透传）。

## §4 风险与回滚

- 只改 `277.0 → 168.0` 一个值；176（启动态）与 321（瞬态）**原样透传**，不走这条修法。
- 若真机出现：白块不是 168、首 cell 错位、刷新后跳动、同城页异常 → 关开关即可立刻回到宿主原行为（不重装），或回滚 REV22。
- 每命中一次都打 `hit` 行，可据此统计该修法在刷新/切页后是否被重复触发。

## §5 下一步

等 Arue 真机反馈：a) 白块是否 168；b) 刷新/切页/聊天/我的往返后是否保持；c) 关开关是否恢复 277；d) 是否闪退。若稳定，可作为后续正式版的基础；若异常，按 §4 回滚并报告日志。

## §6 推送记录

| 项 | 值 |
|---|---|
| 修法代码提交 | `92f2eec0d5a74ad995901a504ab3895ff4cf6b47`（分支 `w109exp1`） |
| Ai-TuTu main 合并 | `b10606c6697db064bb992d49f5078b93a36b1553` |
| TanTa 推送 commit | `d37eac7a75f3d930f2ffa7664fe4d7786b947ef8` |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e2…`；161,699,808 B |
| 代码基线 | `13c85b9abb61083438c8e9f0aa410f9e7a44b6cb` |