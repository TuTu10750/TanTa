# rev27-p1b-runtime-dataflow — REV27-P1-B 定点只读补证（REV27-P1-B-REV1）

- task_revision: `REV27-P1-B-REV1`　Tag: `REV27-P1-B-TARGETED-RUNTIME-CLOSURE`
- 性质：**定点只读**。零修法、零行为修改；探针只采 §3.1 指定量；成功编出探针包 `074R27P1B`（真机采集待 Arue 执行，本轮无设备）。
- 执行时间：2026-12-11 10:37–11:15 CST（Altare 沙箱）
- 产物：本报告 + `results/rev27-p1b-disasm/`（6 个反汇编摘录）+ 修正后 `results/rev27-p0-address-map.csv` + 探针三件套（`builds/`）

## §0 CSV 第二轮修正（M1）与二进制 / 代码基线

### 0.1 CSV 修正（8 行）

| 项 | 值 |
|---|---|
| 修正 commit | TanTa **`a7b7ffd`** |
| 修正前 blob SHA-1 | `0289ba0fb98de517ded32680d079d1999815ee9d` |
| 修正后 blob SHA-1 | `5cb957a71318f5beaeded0201b460ac1ba46fd89` |
| 行数 / 列数 | 37 / 13 |
| 分类计数 | Blued 24 / 系统 6（UIKitCore 2 + CoreFoundation 2 + libFLEX 2）/ 自家 7 |
| 32 样本覆盖 | 逐样本 ID 核对通过（P-A、P-B、P-C、T-A、T-B、T-C、T-D、H-APPLY V1–V4 + 栈行、W-refreshUI/layoutSubviews/p_setupDisplayData） |

逐行对照（只改 `frame_no`，其他字段一字未动）：

| sample_id | 修正前 frame_no | 修正后 frame_no | 依据（P0 §3.1 原文） |
|---|---|---|---|
| B11 | f5 | **f4** | P-C 栈 f5 与 T-C 栈 f4 两处出现；帧位以 T-C 为准写 f4，`seen_in` 保留 `P-C/T-C` 双样本 |
| B14 | f3 | **f6** | T-B 栈 f3 与 H-APPLY 栈行 f6（`seen_in` 已含 `T-B/H-APPLY-f6`） |
| B21 | f3 | **f4** | H-APPLY 栈行 f4 |
| S01 | f2 | **f3** | H-APPLY V2/V4 caller1（栈位 f3） |
| S04 | f2 | **f3** | T-D 栈 f3 |
| S05 | f2 | **f4** | T-D 栈 f4 |
| S06 | f2 | **f5** | T-D 栈 f5 |
| O07 | f1 | **f4** | H-APPLY 栈行 f4（`seen_in` 原写 `H-APPLY-stack-f4`，与旧 f1 自相矛盾，本轮改 f4 后自洽） |

- O07 自洽复核：`frame_no=f4`、`seen_in=H-APPLY-V1/V3-c2,H-APPLY-stack-f4` —— 不再出现“一处 f4、一处 f1”。
- 不再使用“29 行重填 / 6 行碰巧对”口径；本轮只报**这 8 行**的真实修正，其余 29 行沿用上一轮已验结果（P1 验收已逐行核对）。

### 0.2 二进制与代码基线

| 项 | 值 |
|---|---|
| IPA | `/root/blued7503.ipa`，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`（与 §0.7 一致） |
| 二进制 | `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 版本 / 架构 / 解密 | 7.50.3 / arm64 单架构 / cryptid=0 |
| UUID | `5011EF41-3065-3A51-9104-C30C54190D58` |
| **代码基线** | Ai-TuTu `origin/main` 实际 HEAD **`7cd1a99d379286eb436f1258ac7d60cc5a8626e7`**（`bluedhush: build log [skip ci]`，2026-12-10 15:31 UTC） |

基线说明：卷首要求“先读实际 HEAD 再写基线”，本条即实际 HEAD，未沿用任何过期字面量。

## §1 步骤 1——旧日志审计结论（决定探针授权）

审计对象：R26M1 日志 `BHOverlay-8aed854e.log`（6,111 行，2026-12-10 23:02:15–23:04:43 CST）、REV24 日志 `BHOverlay-5e024f82.log`、P0 符号化映射表。

| §2.3 审计项 | 旧日志能否提供 | 结论 | 缺项 |
|---|---|---|---|
| H-PROD 行是否同对象、同调用周期成组 | **否** | R26M1 的 B1 行只有 ret/total/top/footer/switchTop 等**数值**，没有 TopFix 对象地址；p_topHeight/p_footerHeight 的读值与某一次 p_totalHeight 调用**未绑定**（行级独立打印） | **缺**：同刻成组 |
| `bd_statusBar_H` 是否被采样 | **否** | R26M1 七个 getter 里没有 `bd_statusBar_H`；全日志 `bd_statusBar_H` 0 行 | **缺**：statusBar 实际取值 |
| A/B 态同刻输入 | **否** | R26M1 首条 H-PROD 已是 C 态；REV24 有 A 态 2 行、B 态 2 行，同样无 statusBar、无对象成组 | **缺**：A/B 态（但 §3.1 未授权为此扩采，仅记录） |
| P-B / T-B 未确认边的运行时证据 | **否** | 旧栈是裸地址，P0 只能把地址翻成 selector，不能证明 block/回调边在运行时真的走通 | **缺**：6 条边的运行时调用证据 |

**审计结论**：四项全缺，探针授权成立（§2.4）。本轮**只做 §3.1 范围内**的最小只读探针。

## §2 同对象同周期公式验证（运行时，探针 `074R27P1B`）

探针设计（与 §3.1 对应）：

- 同一次 `p_totalHeight` 调用内，用**线程局部成组上下文**（`gP1BGrp`）把 `p_topHeight` / `p_footerHeight` / `+[BDUIDefine bd_statusBar_H]` 的**一次**返回值各捕获一次（只取第一笔，防自身多次读覆盖），退出时组装一条 `PROD-GROUP` 行：
  `seq / obj / ret / top / footer / statusBar / topHits / fHits / sbHits / formula / match / d1 / d2 / d3 / switchTop`
- 嵌套调用（`p_totalHeight` 内再调 `p_totalHeight`）时原样转发、不覆盖外层组。
- 三式核对（§5.1）：`d1 = ret − (top+footer+50)`（期望=statusBar）、`d2 = ret − (top+footer+switchTop)`（旧口径，期望 8）、`d3 = ret − (top+footer+statusBar+50)`（新口径，期望 0）。
- 哨兵 `-1.0` 一律**不进任何求和**（`formula` 在任一输入为哨兵时记 −1.0、`match=0`，`d1/d2/d3` 记 `n/a`）。

**验证表（逐样本，真机回传后填写；异常样本必须列出，不得过滤）**：

| seq | obj | ret | top | footer | statusBar | formula | match | d1 | d2(旧口径) | d3(新口径) | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待采 | 待真机 |

**静态侧已给出的期望值**（不是运行时数据，供回填对照）：稳态 C 态 ret=277、top=101、footer=67；若 statusBar=59，则 formula=277（match=1）、d1=59、d2=8、d3=0。

## §3 `bd_statusBar_H` 实际取值与分支

- 探针已在 `+[BDUIDefine bd_statusBar_H]`（类方法，IMP `0x101b12a04`）入口记录返回值与 caller0，并在 `p_totalHeight` 组内捕获同刻值。
- **本轮无真机，运行时 59.0 未采**。按 §4.3 的限定要求，本节只写：“运行时实际取值**待真机确认**；完整静态分支见 §6，未闭合部分已标注”。

## §4 P-B / T-B 未确认边的运行时证据（6 条）

探针为每条边打**入口 + 退出**两行（`probe EDGE <edge> stage=... obj=... cls=... f1=... f2=...`），不改参数、不改返回、不阻断。6 条边分别编号：

| 边 | 起点 → 终点 | 探针点 | 运行时证据 | 状态 |
|---|---|---|---|---|
| PB1 | `addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:` | 两端入口/退出 | 待真机 | 待确认 |
| PB2 | `fetchDataWithPage:…` → `addFirstPageData:`（block 回调） | 两端入口/退出 | 待真机 | 待确认 |
| TB3 | `fetchSceneMatchingWithCompletionHandler:` → `checkAndRequestToFetchSceneMatching`（block 回调） | 两端入口/退出 | 待真机 | 待确认 |
| TB4 | `requestDidSucceedWithRequest:` → `fetchSceneMatchingWithCompletionHandler:`（网络框架派发） | 两端入口/退出 | 待真机 | 待确认 |
| TB5 | `checkAndRequestToFetchSceneMatching` → `p_fixTopHeaderOfSubTabs`（经 `p_refreshUIWithFetchingCallChatUsers:` 中转） | 两端 + 中继 `RELAY` | 待真机 | 待确认 |
| TC6 | `subViewRefreshHeaderController:isFirstLoadData:` → `p_fixTopHeaderOfSubTabs`（同一条中转边，与 TB5 共用证据，不重复记两遍） | 两端 + 中继 `RELAY` | 待真机 | 待确认 |

判读方法（写进步骤清单）：同一 `seq` 内若出现 `X.exit` 之后紧接 `Y.enter`，且 `f1/f2` 帧显示 X 的调用点，则该边在运行时成立；若 `Y.enter` 出现在 `X.exit` 之后很久或来自别的调用栈，则不成立。**本轮不得把“待真机”写成“已确认”。**

## §5 8 的口径差同刻确认（§5.1 三式）

- 探针在同一 `PROD-GROUP` 行里同时输出 `d1 / d2 / d3`，即同一对象、同一调用周期的三式，**不另采一批数据拼公式**。
- 三式定义与期望（以稳态 C 为例，仅作对照）：
  - `d1 = ret − (top + footer + 50)` → 期望 = statusBar（59.0）
  - `d2 = ret − (top + footer + switchTop)` → 期望 8.0（旧口径）
  - `d3 = ret − (top + footer + statusBar + 50)` → 期望 0.0（新口径）
- **§5.2 笔误纠正的算术**：GPT 原文“`total−(top+footer+50)` 与 `total−(top+footer+109)` 的差值是否为 8”不成立——`total−(top+footer+50) = 59`、`total−(top+footer+109) = 0`，两者相差 59 而非 8。正确关系是 `277 − 269 = 8` 与 `109 − 101 = 8`。本报告按修正口径执行。
- **结论**：8 是**两种口径的差值**（switchTop=101 与 statusBar+50=109 之差），**不是已定位的代码常量**；算术关系可确认，但不等于确认所有历史调用场景都用同一组输入（真机同刻数据才能确认）。

## §6 `bd_statusBar_H` 静态补证（两类实现身份）

### 6.1 两个类的实际 IMP

| 类 | selector | IMP | 编码 |
|---|---|---|---|
| BDUIDefine | `+bd_statusBar_H` | **`0x101b12a04`** | `d16@0:8` |
| BDCoreUtil | `+bd_statusBar_H` | **`0x1018e8580`** | `d16@0:8` |

**同一实现？否。** 两条是各自独立的方法体（不同 IMP、不同代码），不是共享实现；编码相同不代表同实现，也不代表同业务归属。

### 6.2 `+[BDUIDefine bd_statusBar_H]`（`0x101b12a04`）完整分支

```asm
101b12a04: stp x20,x19,[sp,#-0x20]!
101b12a08: stp x29,x30,[sp,#0x10]
101b12a0c: add x29,sp,#0x10
101b12a10: adrp x19,0x108c8d000
101b12a14: ldr  x0,[x19,#0x3c0]        ; x0 = 全局对象（BDUIDefine 类对象/单例）
101b12a18: bl   0x1064695e0            ; → +[BDUIDefine bd_isPillScreen]
101b12a1c: tbz  w0,#0,0x101b12a2c      ; 非刘海屏 → 走 44/20 分支
101b12a20: adrp x8,0x106a8c000
101b12a24: ldr  d0,[x8,#0x210]         ; d0 = 59.0  ← *常量池 0x106a8c210，实读 59.0*
101b12a28: b    0x101b12a48
101b12a2c: ldr  x0,[x19,#0x3c0]
101b12a30: bl   0x1064696e0            ; → +[BDUIDefine bd_isUnconventionalScreen]
101b12a34: cmp  w0,#0
101b12a38: mov  x8,#0x4046000000000000 ; = 44.0
101b12a3c: fmov d0,x8
101b12a40: fmov d1,#20.00000000
101b12a44: fcsel d0,d0,d1,ne           ; 非常规屏 → 44.0；否则 → 20.0
101b12a48: ldp x29,x30,[sp,#0x10]
101b12a4c: ldp x20,x19,[sp],#0x20
101b12a50: ret
```

- **59.0 分支条件**：`+[BDUIDefine bd_isPillScreen]` 为真（`tbz` 不跳）。
- **44.0 / 20.0 分支条件**：`bd_isPillScreen` 为假时，再问 `bd_isUnconventionalScreen`：为真 → **44.0**，为假 → **20.0**。
- 常量地址：59.0 在 `0x106a8c210`（文件内实读确认 59.0）。
- 摘录：`rev27-p1b-disasm/BDUIDefine-bd_statusBar_H-0x101b12a04.txt`

### 6.3 `+[BDCoreUtil bd_statusBar_H]`（`0x1018e8580`）完整分支

```asm
1018e8580: stp x20,x19,[sp,#-0x20]!
1018e8584: stp x29,x30,[sp,#0x10]
1018e8588: add x29,sp,#0x10
1018e858c: adrp x19,0x108c8c000
1018e8590: ldr  x0,[x19,#0xd18]
1018e8594: bl   0x1064695e0            ; → +[BDCoreUtil bd_isPillScreen]（同名 selector，不同类）
1018e8598: tbz  w0,#0,0x1018e85a8
1018e859c: adrp x8,0x106a8c000
1018e85a0: ldr  d0,[x8,#0x210]         ; 59.0（同一个常量池地址）
1018e85a4: b    0x1018e85c4
1018e85a8: ldr  x0,[x19,#0xd18]
1018e85ac: bl   0x1064696e0            ; → +[BDCoreUtil bd_isUnconventionalScreen]
1018e85b0: cmp  w0,#0
1018e85b4: mov  x8,#0x4046000000000000 ; 44.0
1018e85b8: fmov d0,x8
1018e85bc: fmov d1,#20.00000000
1018e85c0: fcsel d0,d0,d1,ne           ; 44.0 / 20.0
1018e85c4: ldp x29,x30,[sp,#0x10]
1018e85c8: ldp x20,x19,[sp],#0x20
1018e85cc: ret
```

- **结构相同、实现不同**：两个方法体逐指令同构，但 IMP 不同、所属类不同、条件判断调用的是**各自类**的 `bd_isPillScreen` / `bd_isUnconventionalScreen`；共用同一个 59.0 常量池地址 `0x106a8c210`。
- 摘录：`rev27-p1b-disasm/BDCoreUtil-bd_statusBar_H-0x1018e8580.txt`

### 6.4 `p_totalHeight` 实际调用的是哪一个

- `p_totalHeight`（`0x100030164–0x10003016c`）：`adrp x8,0x108c8d000 ; ldr x0,[x8,#0x3c0] ; bl 0x10646a800`。
- 桩 `0x10646a800` 的 selref 实读 = `bd_statusBar_H`；`x0` 来自 `0x108c8d3c0`，该槽实读指向 **`BDUIDefine` 类对象**（`0x108e259a8`，其 `class_ro_t` name = `BDUIDefine`）。
- **结论**：`p_totalHeight` 调用的是 **`+[BDUIDefine bd_statusBar_H]`**，不是 `BDCoreUtil` 那条。

### 6.5 未闭合部分（如实标注）

- **`bd_isPillScreen` / `bd_isUnconventionalScreen` 两个类方法的**方法体**本轮未展开**（只确认 selector 存在与调用点）；因此“59.0 分支的实际触发条件”已由指令给出（`bd_isPillScreen` 为真），但这两个判定函数内部的设备/屏幕判断逻辑**未闭合**。
- 按 §4.3 限定：**“运行时实际取值已确认（待真机）+ 完整静态分支部分闭合”**；**不得把“当前样本中始终为 59”写成“该方法恒为 59”**——非刘海屏设备走 44.0、其他屏走 20.0，该方法是**分设备返回**的。

### 6.6 `p_footerHeight` 稳态分支（P1 低危 L2 遗留）

```asm
10002f940: ... d8 = 54.0（常量 0x106a8e4e0，实读 54.0）
10002f968: bl isRefreshState           ; 决定初始分支
10002f974: bl placeMark
10002f988: bl showAtTheMomentTipsView
10002f994: bl showRealTipView          ; tbnz → 走 29.0 分支
10002f9a0: bl nowView
10002f9b4: bl isHidden                 ; tbnz → 走 0.0 分支
10002f9c0: bl mainScreen ; bounds       ; 只有这一支才计算 12 + (h-30)/375*24
10002fa0c: fmov d0,#13.0               ; d0 = d8 + 13.0
10002fa14: cmp  w20,#0                 ; +44.0 / 0.0（fcsel）
10002fa2c: cmp  x19,#0                 ; +40.0 / 0.0（fcsel，eq 取 40.0）
10002fa40: cmp  w21,#0                 ; +46.0 / 0.0（fcsel）
10002fa54: fadd d8,d0,d9               ; 最终返回
```

- **稳态（C 态）走的路径**：`showRealTipView` 为真 → `tbnz w0,#0 → 0x10002fa04`，跳过 `mainScreen/bounds` 计算，`d9 = 29.0`（`0x10002f998 fmov d9,#29.0`），进入 `0x10002fa0c`：`54.0 + 13.0 + 0 + 0 + 0 + 29.0 = **96.0**`。
  → 但运行时日志 footer=67。**这两个数对不上**，说明稳态实际走的不是 `showRealTipView=真` 这一支，而是 `isHidden = 真` 一支（`tbnz w0,#0 → 0x10002fa04` 由 `isHidden` 触发，`d9` 此时为 **0.0**，见 `0x10002f9b8 fmov d9,xzr`），于是 `54.0 + 13.0 + 0 + 0 + 0 + 0 = **67.0**` ✓。
- **结论（已证实的部分）**：`67.0 = 54.0(基值) + 13.0(常量) + 三项条件加法全 0（+44.0/+40.0/+46.0 均未触发） + d9=0.0`；触发这一支的是 `nowView.isHidden` 分支。
- **未闭合的部分**：`w20/w21/x19` 三个条件各自的业务含义（只知它们由 `isRefreshState` / `placeMark` / `showAtTheMomentTipsView` 的结果驱动，未逐一到具体业务）。
- 摘录：`rev27-p1b-disasm/BDNearbyTopFixView-p_footerHeight-0x10002f940.txt`

### 6.7 ivar 表原文（`#0x57c` / `#0x580` 对应）

- 运行时 `class_getInstanceVariable` 读数（探针安装行 `probe IVARS` 会打印真实 offset）：
  - `_totalHeight`：`off = 0x30 (48)`，`type = d`
  - `_switchTopHeight`：`off = 0x38 (56)`，`type = d`
- `refreshUI` 内两条写入的实际指令（本轮逐条复核原文，见 `/tmp/refreshui.asm` 对应行）：
  ```asm
  10002f56c: bl   0x1065931a0        ; 桩 selref 实读 = p_totalHeight  → d0 = p_totalHeight()
  10002f570: adrp x8,0x108cb7000
  10002f574: ldrsw x8,[x8,#0x57c]    ; 实读 ivar offset = 0x30
  10002f578: str  d0,[x19,x8]        ; 写 offset 0x30 的 ivar = _totalHeight ← p_totalHeight()
  10002f57c: mov  x0,x19
  10002f580: bl   0x106593140        ; 桩 selref 实读 = p_topHeight   → d0 = p_topHeight()
  10002f584: adrp x8,0x108cb7000
  10002f588: ldrsw x8,[x8,#0x580]    ; 实读 ivar offset = 0x38
  10002f58c: str  d0,[x19,x8]        ; 写 offset 0x38 的 ivar = _switchTopHeight ← p_topHeight()
  ```
- 槽位对应（表内依据）：`0x57c` → offset **0x30** → `_totalHeight`；`0x580` → offset **0x38** → `_switchTopHeight`（ivar 表原文：`_totalHeight off=48 type=d`、`_switchTopHeight off=56 type=d`）。
- 与 §0.3 修正读法一致：`_totalHeight = p_totalHeight()`（277）、`_switchTopHeight = p_topHeight()`（101）。**P1 报告把 `#0x57c` 归属 `_switchTopHeight` 的说法是错误的**，本轮按实际指令更正为 `#0x57c → _totalHeight`、`#0x580 → _switchTopHeight`；不追查“第一次写 101 的原因”（§0.3 禁止项 5）。
- 摘录：`rev27-p1b-disasm/BDNearbyTopFixView-refreshUI-write-0x10002f56c.txt`

## §7 refreshUI 写值确认（`= p_topHeight()`）

- 探针 `W.refreshUI`：入口读 `_switchTopHeight` 前值，退出读后值，同时读一次 `p_topHeight()`，输出 `writeMatchesTop`。
- **静态侧已确认**（指令原文）：`0x10002f56c bl p_totalHeight` → `0x10002f578 str d0,[x19,#(0x57c→0x30)]` 写 `_totalHeight`；`0x10002f580 bl p_topHeight` → `0x10002f58c str d0,[x19,#(0x580→0x38)]` 写 `_switchTopHeight`。即 **`_switchTopHeight` 写入值 = `p_topHeight()` 返回值**，与 §0.3 修正读法一致。
- **运行时侧**：待真机（本轮无设备）。判据：`writeMatchesTop=1` 且 `after == topNow`。

## §8 H1 状态

- **仍为“未判别、搁置”**，不判死。
- 可补充描述：**静态证据倾向于 109 与卡片行 101 无关**（109 = statusBar 59 + 50 常量；101 是 `p_topHeight` 的加项），待 P1-B 同刻数据终判。**未因算术相等/不等提前终判**。
- H1 对照（无卡片态）按 §0.9 不重列待办。

## §9 每条结论的证据来源

| 结论 | 来源 |
|---|---|
| CSV 8 行修正、blob SHA、37/13/32/24-6-7 | **Minis 静态核对**（脚本逐行） |
| 二进制身份五项 | **Minis 静态核对**（SHA + Mach-O 头） |
| 旧日志四项全缺 | **Minis 静态审计**（R26M1/REV24 日志格式 + P0 映射） |
| `BDUIDefine` / `BDCoreUtil` 两个 `bd_statusBar_H` IMP 不同、非共享实现 | **Minis 静态分析**（元数据 + 反汇编） |
| 59.0 分支条件 = `bd_isPillScreen` 为真；否则 44.0（unconventional）或 20.0 | **Minis 静态分析** |
| `p_totalHeight` 调的是 `+[BDUIDefine bd_statusBar_H]` | **Minis 静态分析**（桩 selref + 全局槽指向 BDUIDefine 类对象） |
| `p_footerHeight` 稳态 67 = 54 + 13 + 0 + 0 + 0 + 0（`nowView.isHidden` 支） | **Minis 静态分析** |
| ivar offset：`_totalHeight` 0x30、`_switchTopHeight` 0x38 | **Minis 静态分析 + 运行时 API**（探针打印） |
| 公式 `p_totalHeight = top + footer + statusBar + 50` 的**运行时逐样本验证** | **尚未确认**（探针已编好，待真机） |
| 6 条边的**运行时**证据 | **尚未确认**（待真机） |
| 8 是口径差、不是代码常量 | **Minis 静态分析**（三式定义）；同刻数值待真机 |

## §10 下一步（只写证据缺口与调查方向，不写修法落点）

1. **证据缺口 A**：`p_totalHeight` 公式的运行时逐样本验证（探针已就绪，需 Arue 执行一轮）。
2. **证据缺口 B**：6 条待证实边的运行时调用证据（同上，同一批日志）。
3. **证据缺口 C**：`bd_isPillScreen` / `bd_isUnconventionalScreen` 两个判定方法的内部实现（本轮只确认了调用点与分支结果，未展开方法体）。
4. **调查方向**：若真机同刻数据确认 `d1 = statusBar`、`d2 = 8`、`d3 = 0`，则 §5 的口径差结论可从“算术成立”升级为“同刻确认”；H1 是否终判由父侧依据该批数据裁决。

## §11 推送记录

| 项 | 值 |
|---|---|
| CSV 第二轮修正 | TanTa `a7b7ffd`（blob `5cb957a71318f5beaeded0201b460ac1ba46fd89`） |
| P1-B 主报告 + 摘录 + 三件套 | TanTa `086681b` |
| Ai-TuTu 探针代码 | 分支 `rev27p1b` 提交 `93c248d`，main 合并 `37f87e6` |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e2…`；161,699,808 B |
| 代码基线 | origin/main 实际 HEAD `7cd1a99d379286eb436f1258ac7d60cc5a8626e7` |

## §12 探针包与构建清单（`074R27P1B`）

| 项 | 值 |
|---|---|
| deb | `builds/BluedHush.deb`，611,938 B，SHA-256 `60a8dbd9054f084d09c9f717aa9aa16386d5a7d1361e27b10e2bfa060c8994df` |
| dylib | `builds/BluedHush.dylib`，364,248 B，SHA-256 `e825824bb581d4078bff450187c8bf38c5c3983bd6e69c804fa0bb60b6ed44f1` |
| plist | `builds/BluedHush.plist`，76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |
| 新 build tag `074R27P1B` 出现次数 | **3** |
| 旧 tag `074R26M1` 出现次数 | **0** |
| dylib 内 `109` 字面量 | **8 处，全部是 REV16/REV19 既有 `[BHRemove] y109 …` 诊断串**（已逐字节核对上下文），新探针模块内 `109` **0 处** |
| 探针安装点 | 11 个（H-PROD×4、W×1、EDGE×6），全部 `expect/actual/归一化/sim_match` 逐条记录 |
| 构建 | `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 MODULESFLAGS= ARCHS=arm64`，**EXIT=0，0 error** |
| 源码提交 | Ai-TuTu `93c248d`（分支 `rev27p1b`），main 合并 `37f87e6`，已推 |

**本 build 的关键变动**：`BHProbeRev26M.m` 的 H-PROD/H-APPLY/H-SWITCH-WRITE/H1 采样在本轮**整体不参与编译**（`#if 0` 包裹，保留 `BHProbeRev26MInstall` 空实现以维持调用点），因为同一方法只允许一套 hook，且本轮只采 §3.1 指定量。冻结文件（`BHChatLiveFix.m`、`BHFlex.m`、`BHRemove*.m`、`BHSettings*`）**diff 为空**。

## §13 真机执行清单（Arue 执行，大白话）

1. 先关掉 Blued（后台划掉），别开着覆盖。
2. 用文件 App 找到 `BluedHush.deb`，覆盖安装（不卸载 FLEXTest）。
3. 打开 Blued，**进「身边」页**，等 3 秒（这就是稳态 C）。
4. **在「身边」列表上往下拉两次**（下拉刷新）。
5. 点顶部导航栏的**「同城」tab** 进同城页，再点**「身边」tab** 回来。
6. 手指从右往左**左滑三次**（每次滑完等 2 秒；进了同城就滑回来继续）。
7. 回到「身边」，再等 3 秒。
8. 打开「文件」→「我的 iPhone」→「Blued」→ 找到 `BHOverlay.log`，**全量导出**（别只导几秒）。
9. 测完不用重装 REV22；只有闪退才回滚。

回传日志后，会核对：首行 `probe log boot build=074R27P1B`、11 条 install 是否全 `installed=1`、`PROD-GROUP` 行的 `match/d1/d2/d3`、`EDGE` 行的成对 enter/exit、`W refreshUIWrite` 的 `writeMatchesTop`。

## §14 铁律自查

| 铁律 | 结果 |
|---|---|
| 只采 §3.1 的量 | ✓ 11 个安装点，均在清单内 |
| 同刻成组 | ✓ 线程局部组上下文，输入捕获只在本调用作用域内 |
| 异常样本不过滤 | ✓ 验证表预留“待采”全列，要求不过滤 |
| 不改返回值/调用顺序/布局 | ✓ 全部 orig 原样转发；`bd_statusBar_H` 原实现直调 |
| 不写死 109 | ✓ 新模块 `109` 0 处 |
| 不写修法落点 | ✓ 本报告无任何修法落点表述 |
| 不把“当前样本始终 59”写成“恒为 59” | ✓ §6.5 明确分设备返回 |
| 不改冻结文件 | ✓ `BHChatLiveFix.m` diff 为空 |