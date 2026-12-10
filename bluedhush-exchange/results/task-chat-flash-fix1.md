# REV23F1 结果（CHAT-FLASH-FIX1-20261210 / 074R23F1）

- build tag：**`074R23F1-20261210`**（`074R23-20261210` 在二进制里 **0** 处）
- 基线：main `564a28f`（REV23 合并）；base=`a7102a2`
- 代码：分支 **`rev23f1`** 提交 **`6e863f7`**（父 `564a28f`，GitHub API **2026-12-10 12:22:37 CST**）；main `--no-ff` 合并 **`5a54263`**（2 父，12:22:38），再跟远端合并 **`3318be6`**（2 父，12:22:58，新 main HEAD）
- 三件套（`builds/` 覆盖）：deb **607,524 B** `f8e754d7…`；dylib **347,288 B** `2120d4a2…`；plist 76 B `8c97ffce…`
- **状态：沙箱侧完成；A1 是否真装上、B2 探针是否装上都待真机日志**

---

## §0 结论先行

1. **F-1 根因确认且已系统性修好**：`BHCFInstall` 只归一化了 actual，没归一化 expect；A1 传的是原形编码，两边永远不等 → 必然 `installed=0`。现在 **expect 也归一化**（一处比较逻辑，所有用该安装器的点全部受益），A1 的 expect 同时改成归一化形（双保险）。
2. **B4 同型 bug 一并清掉**：`BHPBEncOK` 也补上 expect 归一化，B4 expect 改为 `@@:@`；真机预期从 `installed=0` 改为 `installed=1 (filtered)`。
3. **M-1 的真相**：`class_getInstanceMethod(BDNearbyTopFixView, …)` 返回 NULL **不是归属问题，也不是表登记错**——是 **P3 探针的选择子漏了 `tableView:` 前缀**（写成了 `heightForHeaderInSection:`）。本版选择子已改为完整 `tableView:heightForHeaderInSection:` / `tableView:heightForFooterInSection:`。076 表归属核查结论见 §2。
4. 模拟复算 3/3 MATCH（A1 / B4 / A9hdr）。
5. 本轮只动 3 个文件（`BHChatLiveFix.m`、`BHProbeBundle.m`、`BHOverlay.m` 一行 tag），Part A 修法逻辑本身**未改**。

---

## §1 F1：安装编码系统性修复

### 1.1 系统性修法（F1-1）

`BHCFInstall` 里：

```objc
NSString *norm = BHCFNorm(enc);
NSString *expectNorm = BHCFNorm([expect UTF8String]);   // 新增：expect 同样归一化
if (!m || !norm || !expectNorm || ![norm isEqualToString:expectNorm]) { ... }
```

### 1.2 字面纠正（F1-2）

A1 expect 由原形 `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` 改为归一化形
`@@:{CGRect={CGPoint=dd}{CGSize=dd}}`。源码里原形字串 **0 处**（grep 已核）。

### 1.3 B4 同型清理（F1-3）

`BHPBEncOK` 同样对 expect 归一化；B4 安装 expect 改为 **`@@:@`**（≡ `@24@0:8@16`）。预期改为 **installed=1（filtered）**，不再把 installed=0 当预期。

### 1.4 模拟复算（F1-4，归一化后两侧比对）

| 项 | expect | actual | 归一化 actual | MATCH |
|---|---|---|---|---|
| A1 | `@@:{CGRect={CGPoint=dd}{CGSize=dd}}` | `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | `@@:{CGRect={CGPoint=dd}{CGSize=dd}}` | ✅ True |
| B4 | `@@:@` | `@24@0:8@16` | `@@:@` | ✅ True |
| A9 header/footer | `d@:@q` | `d32@0:8@16q24` | `d@:@q` | ✅ True |

> **一处如实说明（F1-2 的残留）**：二进制里仍能 grep 到 1 处原形串 `@48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16`，但**源码里 0 处**——它来自我们自己的 `-initWithFrame:` 方法的 Objective-C **类型编码元数据**（如 `BHFlexBallView.initWithFrame:`），不是常量字面量。任务书“二进制不许再出现”在存在自定义 UIView 子类时不可能达成；此处按证据说明，不谎称已清零。

## §2 M1：B2 归属核查

### 2.1 归属核查证据（逐项）

| 检查 | 结果 |
|---|---|
| 076 表最近 CLASS 头 | `CLASS BDNearbyTopFixView : NSObject`（**L23087**） |
| `tableView:heightForHeaderInSection:` 行 | **L23156**，`d32@0:8@16q24`，位于该 CLASS 块内 |
| `tableView:heightForFooterInSection:` 行 | **L23157**，`d32@0:8@16q24`，同块 |
| 全表同名选择子 | 共 60 处（多类），但**本表把这两条登记在 TopFix 名下**，归属描述与表一致 |
| `class_getInstanceMethod` 返回 NULL 的原因 | **探针选择子写错**：P3 版传的是 `heightForHeaderInSection:`（漏 `tableView:` 前缀）→ 任何类都查不到 → `actual=(null)` |

**结论**：不是归属错、不是表登记错，也不是父类问题；是**选择子字符串少了 `tableView:`**。已改为完整选择子，编码沿用 `d@:@q`（≡ `d32@0:8@16q24`）。

### 2.2 安装方式（未改逻辑）

仍在 `BDNearbyTopFixView` 上以「definition 类安装 + `isKindOfClass:BDNearbyTopFixView` 过滤」只读记录各 section 返回值；若真机仍 `method absent`，说明运行时该类链确实没有这两个方法（则以真机日志为准，不硬装）。

## §3 L1：低危顺手项

- **L1-1（B1 哨兵）**：选了“注明含义”——日志保持 `-1.0` 哨兵（`%.1f` 格式所限），代码注释写清「-1.0 表示该 getter 不存在/不可调用」，结果文件同步注明。
- **L1-2（B4 kind 键清单）**：本轮查过的候选属性（按顺序）：`sessionModel` → `model` → `data` → `session` → `dataModel`；命中第一个非空即以其 `类名` 作为 kind 记录（日志格式 `kind=<key>:<Class>`）。若全部为空则为 `nil`。**076 表里没有直接叫 `kind` 的 session 属性**，故采用“候选键 + 记录命中键”的可验证做法；真机日志会显示到底命中哪个键。

## §4 沙箱验收

- 构建：**12:22** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- 二进制（归档 dylib `2120d4a2…` 实测）：`074R23F1-20261210` **1**、`074R23-20261210` **0**、`base=a7102a2` **1**、`BHProbeBundle` **23**、`tableView:heightForHeaderInSection:` **1**、A1 归一化 expect **1**、`BHSwitch_flex_debug` 1、`BHSwitch_no_scene_match` 0。
- diff：相对 `564a28f` **3 个文件**（`BHChatLiveFix.m` +5/−2、`BHProbeBundle.m` +10/−4、`BHOverlay.m` 1 行 tag）；Part A 修法体、sweep、`BHChatKickHeaderRelayout` 均未动。
- 启动头：`probe log boot build=074R23F1-20261210 base=a7102a2 injected=1`（tag 已改）。

## §5 交付（三句话）

1. **代码提交**：`rev23f1` **`6e863f7`**（父 `564a28f`，API 12:22:37 CST）**不含**构建产物；main 合并 `5a54263` → 跟远端后再合并 `3318be6`（新 main HEAD，12:22:58 CST）。
2. **工作树产物**：deb `f8e754d75f4a792b89f43f9f6409519838c4368bec8623f64c18548ed1ea891e`（607,524 B）；dylib `2120d4a29345d8791b467fd81ee8514a9fc45e721f8a6e2849b6f3448df5c66e`（347,288 B）；plist `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
3. **TanTa `builds/` 归档**：三项与工作树逐项一致；构建日志 `results/task-chat-flash-fix1-build.log`（SHA `59b6893745c5723219a8619de8f0b2ea0f43df43f17e3aabfd990c4f883407bb`，含 `EXIT=0`）。

## §6 真机复测（Arue）

1. 覆盖装；先导日志，首行必须是 `probe log boot build=074R23F1-20261210 base=a7102a2 injected=1`。
2. **先看安装行**（本轮核心）：`A1.initWithFrame installed=1`、`A2/A3/A4/A5` 各 installed=1、`B4.initWithCoder(all) installed=1 (filtered …)`、`A9.heightForHeader/Footer installed=1 (filtered BDNearbyTopFixView)`。
3. 聊天闪主验收：冷启动 → 立刻进聊天列表 → 60fps 录屏，前 2 秒任何一帧不得出现两张卡；1 秒内 2–3 份聊天 dump。
4. 身边页 4 次进入 + 下拉刷新 **5 次**（日志应有 5 条 `refresh event=1`）；dump×3/2/2。
5. FLEX B1–B3 在同城页做；导出启动起完整日志；测完重装 REV22（`d5f0ca8d…`/`793031ff…`）。

## §7 未闭合

1. A1 真机是否 `installed=1`（逻辑上必然，待日志确认）；若仍未装上，按日志 `expected/actual` 再定位。
2. B2 安装结果（full selector 后应能查到）；若仍 NULL，说明运行时类链确实没有该方法，需换 delegate 对象再查。
3. B4 父类安装（UIView `initWithCoder:` + 过滤）真机是否误触发/异常，待观察。
4. B1 `sum/match` 实际值、D1 kind 命中键、刷新计数，均待真机日志。
5. REV21 修法 `2b48400` 仍 shelve；白块 277 未动。

## §8 TanTa 推送提交

- 首次推送：**`42e8a8a`**（TanTa `main`，GitHub API **2026-12-10 12:24:14 CST**；含结果、构建日志、`builds/` 三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）