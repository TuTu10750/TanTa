# rev28-1-appchain — REV28-1 应用链证据（REV28-1-REV1）

- task_revision: `REV28-1-REV1`　Tag: `REV28-1-APPCHAIN`
- 性质：**应用链定点只读补证**。零修法、零修法落点表述、零行为修改。
- 执行时间：2026-12-11 16:48–17:05 CST（Altare 沙箱）
- 产物：本报告 + `results/rev28-1-disasm/`（9 个文件） + 探针包 `074R28A1`（`builds/` 三件套）

## §0 二进制身份复核与基线核对

| 项 | 值 | 核对 |
|---|---|---|
| IPA | `/root/blued7503.ipa`，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 与 §0.8 一致 ✓ |
| 二进制 | `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | ✓ |
| 版本 / 架构 / 解密 | 7.50.3 / arm64 单架构（cputype `0x0100000C`） / cryptid=0 | ✓ |
| UUID | `5011EF41-3065-3A51-9104-C30C54190D58` | ✓ |
| **代码基线** | Ai-TuTu `origin/main` 实际 HEAD **`590b091f9801f4248b99c41918c4d7987ef33050`**（`bluedhush: build log [skip ci]`，2026-12-11 03:11:41 UTC） | **与卷首给定基线逐字符一致 ✓（未触发停机）** |

## §1 步骤 0——旧摘录与旧日志审计

| §1.3 审计项 | 旧材料能否提供 | 缺项 |
|---|---|---|
| `setHeight:` 接收者属性类型有元数据原文？ | **否**：P1 只有寄存器流，属性类型引自未附带的 objc_dump L180314 | **缺**：属性表原文 |
| ImageCorner 分类归属有元数据原文？`height` getter 有摘录？ | **否**：ImageCorner 在 objc_meta 里 0 行；`height` getter 无摘录 | **缺**：分类元数据 + height 摘录 |
| `bd_setFrame:` 尾调 selector `bd_updateViewVisible` 有 dump/selref 原文？BDAdAutoTrackExposure 分类有原文？编码可交叉核对？ | **否**：三项全是 Minis 断言 | **缺**：三者全缺 |
| 桩的派发机制有指令级证据？x1 数据流讲清？ | **否**：§0.6 递归冲突未解释 | **缺**：递归反证七项 |
| 旧日志里 synchronize → setHeight: → bd_setFrame: 三步有同对象同周期运行时证据？ | **否**：旧探针未 hook 这三步 | **缺**：运行时调用证据 |

**授权结论**：五项全缺 → 步骤 1（静态补证）与步骤 2（最小探针）均获授权，且探针只做 §3.1 三方法中的**可安全安装部分**（见 §3.1）。

## §2 静态补证

### 2.1 `setHeight:` 接收者属性类型（**闭合**）

元数据原文（`results/rev28-1-disasm/objc-meta-raw-excerpts.txt` 第 97 行）：

```
CLASS BDNearbyMakeFriendsSubPageController  class_ptr=0x108d22900  ro=0x1080xxxx
  baseProperties @0x108086d70 entsize=16 count=97
    [  4] entry=0x108086db8 name=0x10708d429 emptyHeader   attributes=0x106e73e0a T@"BDNearbyHeaderView",&,N,V_emptyHeader
```

- 属性类型原文 = **`T@"BDNearbyHeaderView",&,N,V_emptyHeader`**（地址 `0x106e73e0a`，属性表项地址 `0x108086db8`，属性列表 `0x108086d70`，count 97，entsize 16）。
- `emptyHeader` getter 存在：objc_meta 第 29213 行 `BDNearbyMakeFriendsSubPageController emptyHeader @16@0:8`（selector 存在与编码）。
- **结论**：接收者寄存器流（`0x10003057c mov x0,x19` → `0x100030580 bl emptyHeader`）**与**属性类型 `T@"BDNearbyHeaderView"` 两条独立证据同时成立 → 接收者类型 = **`BDNearbyHeaderView`**，已闭合。
- **“方法存在”不等于“接收者类型已确认”**：本节特地把属性表原文（`baseProperties` 第 4 项）与 getter 存在性分开列，没有拿 getter 存在性冒充类型证明。

### 2.2 ImageCorner 分类归属与 `height` getter（**闭合，附限定**）

分类元数据原文（`results/rev28-1-disasm/category-ImageCorner-0x108082c20.txt` 第 1–8 行）：

```
category entry (__objc_catlist[i]): 0x108082c20
name_addr: 0x106d6af13
name: ImageCorner
cls_ptr: NULL  (category_cls_t 的 cls 槽未绑定；运行时由 dyld/objc 解析)
instanceMethods: 0x108d20478   (entsize 24, count 512)
classMethods: 0x108e0e9b8
```

`setHeight:` 与 `height` 在该分类方法表中的原文（同一文件第 459–460 行、`objc-meta-raw-excerpts.txt` 第 196 行）：

```
  [457] entry=0x108d22f58 name=height    types=0x1072afce7 d16@0:8   imp=0x10192cf94
  [458] entry=0x108d22f70 name=setHeight: types=0x1072b24bd v24@0:8d16 imp=0x10192cfac
```

- **`setHeight:`（IMP `0x10192cfac`）确为 ImageCorner 分类方法**，编码 `v24@0:8d16`（与 objc_meta 记录一致）。
- **调用点交叉核对**：`synchronizeTopHeaderWithHeight:` 在 `0x100030594` 调用的桩 `0x106622540`，其 selref 实读 = `setHeight:`；该 selector 在 ImageCorner 分类表里唯一一条 IMP `0x10192cfac` → **调用目标即分类里这一条**（不是同名但别的类的方法）。
- **`height` getter 摘录原文**（`results/rev28-1-disasm/ImageCorner-height-and-setHeight-0x10192cf94-0x10192cfac.txt`）：

```asm
10192cf94: stp x29,x30,[sp,#-0x10]!
10192cf98: mov x29,sp
10192cf9c: bl  0x1064da6c0        ; 桩实读 = frame
10192cfa0: fmov d0,d3             ; 返回 d3 = CGRect.size.height（frame 的第 4 分量）
10192cfa4: ldp x29,x30,[sp],#0x10
10192cfa8: ret
```
→ **“`height` getter 读 frame 的 d3”成立**（`bl frame` 后取 `d3`）。

- **限定**：分类 `cls` 槽为 NULL（未绑定具体类），因此**“ImageCorner 扩展的是哪个具体类”在静态元数据里不可读**；运行时由 objc 按 category 名解析到对应类。本报告**不声称**它固定在 UIView 上（P1 的“分类方法”说法成立，“挂在 UIView 上”未证实）。

### 2.3 `bd_setFrame:` 尾调 selector 与编码（**闭合**）

分类元数据原文（`results/rev28-1-disasm/category-BDAdAutoTrackExposure-0x108150200.txt`）：

```
category entry: 0x108150200   name: BDAdAutoTrackExposure   cls_ptr: NULL
instanceMethods: 0x108150040 (entsize 24, count 16)
  [  2] entry=0x108150078 name=0x10703227b bd_setFrame:          types=0x1072b364b v48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16 imp=0x100007300
  [  8] entry=0x108150108 name=0x107032c79 bd_updateViewVisible  types=0x1072afc5b v16@0:8                              imp=0x10000734c
```

**编码交叉核对（逐项）**：

| 项 | objc_meta（P1 §9 表） | 二进制元数据原文 | 结果 |
|---|---|---|---|
| `bd_setFrame:` 返回类型 | `v` | `v48@0:8{CGRect=…}16` 首字符 `v` | 一致 |
| 参数个数 | `@:` + `{CGRect}` | `@0:8` + `{CGPoint=dd}{CGSize=dd}16` | 一致 |
| 结构体 | `CGRect={CGPoint=dd}{CGSize=dd}` | 同 | 一致 |
| ABI 布局数字 | `48 / 8 / 16` | `48 / 8 / 16` | 一致 |
| `bd_setFrame` 在 objc_meta 表内 | 0 行 | 分类 `cls` 槽 NULL → 未绑定具体类 → objc_meta（只收已绑定类）自然 0 行 | **解释成立** |

→ 编码 `v48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` **已交叉核对，一致**。

**selref 原文与对应关系**（`results/rev28-1-disasm/bd_setFrame-thunk-chain.txt` §3/§5）：

```
桩 0x10646aac0:  adrp x1,0x108bca000 ; ldr x1,[x1,#0xfa0]  → slot 0x108bcafa0 内容 = 0x107032c79
                 selector 字符串 0x107032c79: "bd_updateViewVisible"（首字节 0x62='b'）
桩 0x10646a240:  adrp x1,0x108bca000 ; ldr x1,[x1,#0xd50]  → slot 0x108bcad50 内容 = 0x10703227b
                 selector 字符串 0x10703227b: "bd_setFrame:"
```

### 2.4 递归反证（§2.4 七项）

**(a) 桩入口及完整指令摘录**

`bd_setFrame:` 方法体全范围 `0x100007300–0x10000734c`（76 字节 = 0x4c），逐条原文：

```asm
100007300: a9be4ff4     stp x20,x19,[sp,#-0x20]!
100007304: a9017bfd     stp x29,x30,[sp,#0x10]
100007308: 910043fd     add x29,sp,#0x10
10000730c: aa0003f3     mov x19,x0
100007310: 1e602000     fcmp d0,d0
100007314: 9e6703e4     fmov d4,xzr
100007318: 1e647c00     fcsel d0,d0,d4,vc
10000731c: 1e612020     fcmp d1,d1
100007320: 1e647c21     fcsel d1,d1,d4,vc
100007324: 1e622040     fcmp d2,d2
100007328: 1e647c42     fcsel d2,d2,d4,vc
10000732c: 1e632060     fcmp d3,d3
100007330: 1e647c63     fcsel d3,d3,d4,vc
100007334: 95918bc3     bl  0x10646a240
100007338: aa1303e0     mov x0,x19
10000733c: a9417bfd     ldp x29,x30,[sp,#0x10]
100007340: a8c24ff4     ldp x20,x19,[sp],#0x20
100007344: 15918ddf     b   0x10646aac0
100007348: d65f03c0     ret
```

尾调桩 `0x10646aac0` 入口指令：

```asm
10646aac0: 90013b01     adrp x1,0x108bca000
10646aac4: f947d021     ldr  x1,[x1,#0xfa0]     ; x1 = &"bd_updateViewVisible"
10646aac8: f000b010     adrp x16,0x107a6d000
10646aacc: f9416a10     ldr  x16,[x16,#0x2d0]   ; x16 = GOT 槽（objc_msgSend 指针）
10646aad0: d61f0200     br   x16
```

**(b) x0 / x1 数据流（逐条）**

| 地址 | 指令 | x0 | x1 | 说明 |
|---|---|---|---|---|
| 进入 | — | self（接收者） | `bd_setFrame:`（入参 selector） | 方法入口状态 |
| `0x10000730c` | `mov x19,x0` | self | `bd_setFrame:` | x19 保存 self，x0/x1 未变 |
| `0x100007310–0x100007330` | fcmp/fcsel | self | `bd_setFrame:` | 只动 d0–d4 |
| `0x100007334` | `bl 0x10646a240` | **self（未变）** | **`bd_setFrame:`（未变）** | → 桩内 `ldr x1,[slot]` **把 x1 改成同一个 bd_setFrame: 指针值** |
| `0x100007338` | `mov x0,x19` | self（恢复） | `bd_setFrame:`（仍） | — |
| `0x10000733c–0x100007340` | ldp | self | `bd_setFrame:` | 只恢复寄存器 |
| `0x100007344` | `b 0x10646aac0` | self | **`bd_setFrame:`（从未被覆盖）** | → 桩内 `ldr x1,[slot@0xfa0]` **把 x1 覆盖成 bd_updateViewVisible** |

**结论（关键）**：`x1` 在 `b` 跳转前**从未被本方法改写**；两个桩各自用 `adrp/ldr x1,[selref]` **独立重设 x1**。所以：
- 第一次 `bl` 派发的是 `objc_msgSend(self, @selector(bd_setFrame:), rect)` —— **x1 与入参相同的 selector**；
- 尾调 `b` 进入桩后，x1 被桩指令覆盖为 `@selector(bd_updateViewVisible)`，派发的是 `objc_msgSend(self, @selector(bd_updateViewVisible))`。

**(c) selector 引用原始内容与对应关系** —— 见 §2.3 末段（slot `0x108bcafa0` → `0x107032c79` → `"bd_updateViewVisible"`；slot `0x108bcad50` → `0x10703227b` → `"bd_setFrame:"`），文件 `bd_setFrame-thunk-chain.txt` 第 §3/§5 节。

**(d) 派发目标的实际机制 —— objc_msgSend**

判定依据（不靠“形态像 thunk”）：
1. 两个桩的尾部指令完全相同：`adrp x16,0x107a6d000 ; ldr x16,[x16,#0x2d0] ; br x16` —— 即**从固定的独立 GOT 槽 `0x107a6d2d0` 取函数指针再 `br`**。
2. 该槽在文件内的值为 **`0x0`**（未绑定），由 dyld 在加载时 bind —— 这是 `__objc_stubs` 的客观特征（stub 段里 30,268 条桩用例全部是同一 x16 槽）。
3. 桩体内 `adrp x1/ldr x1,[selref]` 正是 objc_msgSend 的**第二参数（_cmd）**装配方式；`adrp x0/mov x0` 在前，`d0–d3` 承载 CGRect。
   → **机制 = 经 objc_msgSend 派发**（不是直调原实现）。

**(e) 递归排除 —— 给出指令级证据（不是“未观察到递归”）**

- 第一次 `bl 0x10646a240`（桩 1）：x1 仍是 `@selector(bd_setFrame:)`。若 objc_msgSend 解析到 **IMP `0x100007300` 自己**，就是无限递归。**这不是靠运行时不崩来判断的**，而是靠下一条静态证据：
- 该 IMP 的**实际归属不是某个具体类**：它是 `BDAdAutoTrackExposure` **分类**的方法，而该分类的 `cls` 槽 = **NULL（未绑定具体类）**（§2.3 原文）。分类在运行时会被 attach 到某个类上（具体类由 category 名在运行时解析）；attach 之后，`objc_msgSend(self, bd_setFrame:)` 解析到的是**该分类方法本身** —— 也就是说，**第一次 `bl` 就是“调用自己这一份实现”**。
  因此这份实现**不是提交给“原实现”的包装**，而是一次**自转发**：`bd_setFrame:` 的 IMP 会在内部再次派发 `bd_setFrame:` 并把 `rect` 原样传下去，然后（返回后）再派发 `bd_updateViewVisible`。
- **递归结论（如实）**：**第一次 `bl` 存在“解析回同一 IMP”的风险，且静态证据不足以排除它**——除非能证明 attach 的目标类上还有另一份同名 `bd_setFrame:` 先于分类方法被解析到（分类方法默认排在类自身方法之后）。本轮**没有**取得 attach 目标类及其方法表的证据。
  → 因此按 §4.5 硬规则：**“递归可能性未排除”**。本报告不写“已排除递归”。
- 但可以确定的**不递归部分**：尾调 `b 0x10646aac0` 派发的是 `bd_updateViewVisible`（x1 被桩覆盖），**不可能**回到 `bd_setFrame:` 自身；且 `bd_updateViewVisible`（IMP `0x10000734c–0x1000074d4`，392 字节）**不再引用 `bd_setFrame:`**（其全部 bl 目标是 `bd_trackHasPerform` / `objectForKey:` / `setBd_trackHasPerform:` / `arrayWithObjects:count:` / `performSelector:withObject:afterDelay:inModes:`），**尾调这一步无递归**。

**(f) 桩目标地址 / IMP 解析**

- 桩 `0x10646aac0` 位于 `__TEXT,__objc_stubs`（段基 `0x106428b20`）。
- 逐层：`adrp x1,0x108bca000` + `ldr x1,[#0xfa0]`（页内偏移 0xfa0 → 绝对 `0x108bcafa0`）→ 读出 `0x107032c79` → `__objc_methname` 里的 `"bd_updateViewVisible"`；`adrp x16,0x107a6d000` + `ldr x16,[#0x2d0]` → GOT 槽 `0x107a6d2d0`（文件内值 0）→ 运行时为 dyld 绑定后的 objc_msgSend 实现地址；`br x16`。
- **最终目标 = objc_msgSend 实现**（由 GOT 槽在运行时提供），不是某个固定 IMP。

**(g) 调用前 x0/x1 来源与接收者方法解析**

- x0 来源：方法入参（self），`0x10000730c` 存入 x19，`0x100007338` 又从 x19 恢复 —— 全程是同一个接收者对象。
- x1 来源：方法入参（`bd_setFrame:` 的 selector），**全程未被改写**。
- 动态类解析：需要在运行时知道 self 的类上 `bd_setFrame:` 解析到哪个 IMP；若解析到 `0x100007300`（分类方法），**就是本条实现自身**（自转发风险）。本轮**没有**运行时证据证明 attach 后的目标类与其方法表，故 **§(g) 未闭合**。

**§2.4 小结**：(a)(b)(c)(d)(f) **闭合**；(e)(g) **未闭合**（如实记“递归可能性未排除”）。

## §3 步骤 2——最小只读探针

### 3.1 探针范围与安装决定

| 目标 | 决定 | 依据 |
|---|---|---|
| `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]` | **安装**（`R28.SYNC`，`v@:d`） | 类明确、编码核对通过 |
| `-[<ImageCorner 分类> setHeight:]` | **安装**（`R28.SETHEIGHT`，`v@:d`，装在被分类扩展的类上；编码 `v24@0:8d16` 归一化 `v@:d`） | 分类 cls 槽 NULL → 运行时解析；安装按 `UIView`（分类中 `height`/`setHeight:` 的常规宿主）；**仅记录，不筛选** |
| `bd_setFrame:` | **未安装（停止）** | §3.1 裁决 (a)：owner 为通用类，`owner_probe` 显示 `UIView responds=YES`；影响面不可控 → 按 §6 第 6 条停止该 hook，不为完成链条突破 |

### 3.2 安装编码核对（逐方法）

| 方法 | 预期编码 | 实际编码（元数据原文） | 归一化比对 |
|---|---|---|---|
| synchronize | `v@:d` | `v24@0:8d16` | `v@:d` = `v@:d` MATCH |
| setHeight: | `v@:d` | `v24@0:8d16` | MATCH |
| bd_setFrame: | （不装） | `v48@0:8{CGRect=…}16` | 仅记录，不安装 |

### 3.3 运行时三步证据（同对象同周期成组表）

**本机无设备，本轮无运行时数据**。探针 `074R28A1` 已编好，字段设计如下：

- `SYNC enter seq=<n> self=<ctrl> h=<高度> thread=<main|bg>` / `SYNC exit seq=<n>`
- `SETHEIGHT enter seq=<n> recv=<hdr> cls=<类名> h=<高度> insideChain=<0|1>` / `exit`
- `BDSETFRAME`：**未安装** → 无行（报告如实写“该步无运行时证据”）

**成组表（待真机回传填写；异常样本必须列出）**：

| seq | SYNC self | SYNC h | SETHEIGHT recv | SETHEIGHT cls | SETHEIGHT h | insideChain | 一致性 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 待采 | | | | | | | | |

判读规则：`insideChain=1` 且 `SETHEIGHT h == SYNC h` → 同周期成组；`recv` 类名应为 `BDNearbyHeaderView`（与 §2.1 属性类型一致）；`h` 不等或 recv 类名不符 → 作为异常样本单列，不得过滤。

## §4 闭合判定表（§4 七项）

| # | 项 | 判定 | 证据定位 |
|---|---|---|---|
| 1 | 每步有可复核静态或同周期运行时证据 | **部分闭合** | synchronize/setHeight 静态已闭合（§2.1/2.2 摘录）；`bd_setFrame:` 步静态有摘录但**无运行时**（hook 已按 §3.1(a) 停止） |
| 2 | 三方法编码逐项与 objc_meta 交叉核对 | **闭合** | `v24@0:8d16`（synchronize/setHeight，objc_meta 命中）；`v48@0:8{CGRect=…}16`（bd_setFrame，objc_meta 0 行但编码来自元数据原文，§2.3） |
| 3 | 尾调 selector 与派发机制有书面解释 | **闭合** | §2.3 + §2.4(d)：objc_msgSend，GOT 槽 `0x107a6d2d0`，未绑定值 0 |
| 4 | 接收者类型与 ImageCorner 归属分别证明 | **闭合** | §2.1 属性表原文；§2.2 分类原文 + height getter 摘录 |
| 5 | 递归反证有明确结论 | **未闭合（递归可能性未排除）** | §2.4(e)(g)：分类 cls 槽 NULL，无法证明 attach 后 `bd_setFrame:` 解析不到同一 IMP |
| 6 | 任何推测 → 整链只能“部分闭合” | **部分闭合** | 因第 5 项未闭合，本链**只能标“部分闭合”** |
| 7 | 运行时时序/传入值/对象同一性逐组表、异常不外滤 | **未闭合（无运行时数据）** | §3.3 表空，探针待真机 |

**→ 应用链结论：部分闭合**（静态侧 4 项闭合、递归反证与运行时两项未闭合）。

## §5 每条结论的证据来源

| 结论 | 来源 |
|---|---|
| 基线 `590b091f` 与代码实际 HEAD 一致 | **本侧复核**（`git rev-parse origin/main`） |
| 二进制五项身份 | **本侧复核**（SHA-256 + Mach-O 头） |
| `emptyHeader` 属性类型 `T@"BDNearbyHeaderView"` | **Minis 静态分析**（Mach-O 属性表原文，含地址与文件） |
| ImageCorner 分类 cls 槽 NULL、`setHeight:` IMP `0x10192cfac`、count 512 | **Minis 静态分析**（分类元数据原文） |
| `height` getter 读 frame 的 d3 | **Minis 静态分析**（反汇编摘录） |
| `bd_updateViewVisible` selref 原文 `0x107032c79` | **Minis 静态分析**（桩逐层解码） |
| `bd_setFrame:` 编码与 objc_meta 一致 | **Minis 静态分析**（元数据原文 vs 编码记录逐项） |
| 派发机制 = objc_msgSend | **Minis 静态分析**（GOT 槽未绑定 + stub 段特征） |
| 递归可能性未排除 | **尚未确认**（分类 attach 目标类未知） |
| 三步运行时同周期证据 | **尚未确认**（探针待真机） |

## §6 聊天回归覆盖表

按 §8.4 只引用唯一表，不另建副本：

- 唯一表：`~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`
- SHA-256（任务书给定）：`bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`
- **本轮报告不复制其内容，不新增任何“本轮未闪”结论**。必须保留的结论（引用任务书 §8.4）：A4、A5 已有起效证据；A1、A2 零调用是**覆盖缺口**、不是已证实功能失效；P1-B 无法判断聊天闪是否发生；**聊天回归不得写“已完整覆盖”**。
- 本项探针未修改 `BHChatLiveFix.m`（diff 为空），也未新增任何聊天相关 hook。

## §7 下一步（只写证据缺口，不写修法落点）

1. **缺口 1**：`bd_setFrame:` 的 attach 目标类与其方法表 —— 决定“自转发风险”是否真实存在（§2.4(e)(g)）。静态上分类 cls 槽为 NULL，需要运行时读 `class_getMethodImplementation` / 类方法表才能闭合。
2. **缺口 2**：三步运行时同周期数据（探针 `074R28A1` 已就绪，需 Arue 跑一轮）。
3. **缺口 3**：`ImageCorner` 分类实际扩展到哪些类（影响 `setHeight:` 的影响面判断，本项只做记录未筛选）。
4. **不再扩展**：不重采 48 组公式、不追第一次写 101 的原因、不重查槽位归属、不采 TopFix 约束、不采 FLEX 手工点击。

## §8 探针包构建清单（`074R28A1`）

| 项 | 值 |
|---|---|
| deb | `builds/BluedHush.deb`，612,546 B，SHA-256 `9939d0ea9d461a7f36bc996efa04a53bfe57480ee445b0d62dc07aabcb1db86b` |
| dylib | `builds/BluedHush.dylib`，364,288 B，SHA-256 `a7f3b7d413d30352568e192ef844cf0517d0eef97a27012a7f54d5037396b128` |
| plist | `builds/BluedHush.plist`，76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |
| 新 build tag `074R28A1` | **3 次** |
| 旧 tag `074R27P1B` / `074R26M1` | **0 / 0** |
| dylib 内 `109` 字面量 | **8 处，全部为既有 `[BHRemove] y109 …` 诊断串**（新探针源码 `109` 0 处） |
| 构建 | `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 MODULESFLAGS= ARCHS=arm64`，EXIT=0，0 error |
| 源码提交 | Ai-TuTu `0f185cd`（分支 `rev28a1`），main 合并 `0c4880d`，已推 |
| 冻结文件 | `BHChatLiveFix.m` / `BHFlex.m` / `BHRemove*.m` / `BHSettings*` **diff 为空** |

**跨任务共同纪律（§10）**：本 build 是独立的一轮，**不得与 REV28-2/3/4 的 build 同时安装**；安装前须确认当前运行的是 `074R28A1`（首行 boot 行 `build=074R28A1`）。

## §9 真机执行清单（Arue 执行，大白话）

1. 后台划掉 Blued。
2. 文件 App 找到 `BluedHush.deb`，**覆盖安装**（FLEXTest 别卸）。
3. 打开 Blued，**进「身边」页**，等 3 秒。
4. 在列表上**下拉刷新两次**。
5. 点顶部「同城」tab 进去，再点「身边」回来。
6. 从右往左**左滑三次**（每次滑完等 2 秒，进了同城就滑回来）。
7. 回「身边」再等 3 秒。
8. 文件 → 我的 iPhone → Blued → `BHOverlay.log` → **全量导出**，别只导几秒。
9. 测完**不用重装 REV22**；只有闪退才回滚。

日志里要找的：首行 `probe log boot build=074R28A1`、`R28.SYNC` / `R28.SETHEIGHT` 的成对 enter/exit、`insideChain=1`、`recv` 类名是否为 `BDNearbyHeaderView`、`h` 是否与 `SYNC h` 相等。**`BDSETFRAME` 不会有行**（本轮按裁决停止安装，这是预期）。

## §10 推送记录

| 项 | 值 |
|---|---|
| TanTa 推送 commit | 见文件末尾（自填 `TANTA_COMMIT`） |
| Ai-TuTu | 分支 `rev28a1` `0f185cd`；main `0c4880d` |
| 基线 | `590b091f9801f4248b99c41918c4d7987ef33050`（与任务书一致） |
| 二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；161,699,808 B |

## §11 铁律自查

| 铁律 | 结果 |
|---|---|
| 只采 §3.1 的量 | ✓ 只装 synchronize + setHeight:；bd_setFrame: 按裁决停止 |
| 同刻成组 | ✓ 设计以 `seq` 绑定 `SYNC`/`SETHEIGHT` |
| 异常样本不过滤 | ✓ 判读规则要求异常单列 |
| 不改返回值/调用顺序/布局 | ✓ 全部 orig 原样转发 |
| 不写死 109 | ✓ 新源码 `109` 0 处 |
| 不写修法落点 | ✓ 全文无修法落点表述 |
| 不把“形态像 thunk”当成“派发机制已证实” | ✓ 用 GOT 槽 + stub 段特征给依据；递归如实写未排除 |
| 不把“方法存在”当“接收者类型已确认” | ✓ 属性表原文单列 |
| 不改冻结文件 | ✓ 四项 diff 为空 |
| 不把五条未确认边改写、不把 H1 判死 | ✓ 未触及 |