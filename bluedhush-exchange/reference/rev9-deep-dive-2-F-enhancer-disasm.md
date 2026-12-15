# 074 REV9 深挖第二轮 F 轴：Enhancer 反汇编报告（M-2~M-6）

- 研究时间：2026-12-08 01:00–01:40 CST
- 对象：`BluedEnhancer-2.20.3-arm64e.dylib`（老师材料，仅本地只读；SHA-256 `dad939551b24157b2295737c454ee228c159e499964ed389a994012b1b5c83f6`，1,578,096 B，与 `enhancer-key-materials.md` §0 基线逐字节一致）
- 任务：把第一轮深挖里停留在 D 级“仅登记”的 M-2~M-6 的 replacement 逐个反汇编，确认每个 replacement 的行为（返回常量？调 orig 后改参数/返回值？条件分支？只记日志？），并核对 replacement 地址的含义与函数边界。
- 结论先行：**M-2~M-6 全部 15 个 replacement 均已反汇编读出，行为全部证实。** 按对照报告的证据等级标尺（A fkj 代码 / B 原版运行日志 / C Enhancer 已反汇编行为 / D 注册表位点 / E 合同表），它们从 **D 升到 C**。注意：任务书说的“升到 B 级”按本标尺应为 **C 级**——B 级是“原版真机运行日志”，反汇编产生的是 C 级 DIRECT 证据，不是 B 级。行为证实的是“原版 Enhancer 2.20.3 时代这个 replacement 干什么”，不是“7.50.3 一定如此”；7.50.3 存在性仍以 REV8 设备日志为准，需 REV10 先探后钩。

## 0. 总表

| 杠杆 | replacement | 行为（原版 2.20.3 时代） | 门控开关（`boolForKey:`） | 等级 |
|---|---|---|---|---|
| M-2 `BDMineHeaderView3 vipCardHeight`（类方法）`0x8763c` | 开关开 → 返回 `0.0`；关 → 尾调 orig（slot `0x173fd0`） | `HeIsRemoveMineVipEntryEnabled` | D→**C** |
| M-2 `vipCardHeight`（实例方法）`0x87698` | 同上（slot `0x173fd8`） | 同上 | D→**C** |
| M-2 `updateVipCardHidden:` `0x876f4` | 无分支：`arg' = arg \| 开关`，恒尾调 orig（slot `0x173fe0`）；开关开时强制 hidden=YES | 同上 | D→**C** |
| M-2 `updateVipCard` `0x8774c` | 先调 orig（slot `0x173fe8`），开关开 → `[self vipHeaderView] setHidden:YES` | 同上 | D→**C** |
| M-2 `layoutSubviews` `0x877d0` | 先调 orig（slot `0x173ff0`），开关开且 vipHeaderView 当前未隐藏 → `setHidden:YES` | 同上 | D→**C** |
| M-3 VC2 `sizeForItemAtIndexPath:` `0x8788c` | 先调 orig 取 CGSize；仅 section 0、开关开、且缓存值 `0x174600 > 0` 时高度减该缓存值，宽度不变 | `HeIsRemoveMineVipEntryEnabled`（+ 缓存 `0x174600`） | D→**C** |
| M-3 VC3 `sizeForItemAtIndexPath:` `0x8855c` | 与 VC2 逐指令相同（slot `0x174010`） | 同上 | D→**C** |
| M-3 VC2 `numberOfItemsInSection:` `0x8798c` | 查 section→类名表：命中且该类对应的隐藏开关开 → 返回 `0`（不调 orig）；否则调 orig（slot `0x174000`） | 按类名分发（见 §5 表） | D→**C** |
| M-3 VC3 `numberOfItemsInSection:` `0x8865c` | 与 VC2 逐指令相同（slot `0x174018`） | 同上 | D→**C** |
| M-3 VC2 `cellForItemAtIndexPath:` `0x87a54` | 先调 orig 取 cell；登记 section→类名；命中隐藏类 → `[cell setHidden:YES]` + 一次性异步 `reloadData`；section 0 + VIP 开关 + `BDMineHeaderView2` cell + 未处理过 → 约束手术（见 §5.4） | 按类名分发 + `HeIsRemoveMineVipEntryEnabled` | D→**C** |
| M-3 VC3 `cellForItemAtIndexPath:` `0x88724` | 短版：orig + 登记 + 命中隐藏类则藏 cell + 异步 reload；section 0 处只调一次开关 helper、结果丢弃（无约束手术） | 按类名分发 | D→**C** |
| M-4 `p_shouldDisplayCallModule` `0x6a82c` | 开关开 → 返回 `NO`（0）；关 → 尾调 orig（slot `0x173228`） | `HeIsNoLiveRecommendEnabled` | D→**C** |
| M-4 `p_shouldShowCallModule` `0x6a888` | 同上（slot `0x173230`） | 同上 | D→**C** |
| M-5 `preferredHeight`（类方法）`0x6b27c` | 开关开 → 返回 `0.0`；关 → 尾调 orig（slot `0x1732d0`） | `HeIsNoCallHeaderEnabled` | D→**C** |
| M-5 `preferredHeightForCallSection:liveSection:items:` `0x6b2d8` | 开关开 → 返回 `0.0`；关 → 调 orig（slot `0x1732d8`）取返回值返回 | 同上 | D→**C** |
| M-5 `p_contentHeight` `0x6b540` | 开关开 → 返回 `0.0`；关 → 尾调 orig（slot `0x1732f8`） | 同上 | D→**C** |
| M-5 `p_baseHeaderHeight` `0x6b4e4` | 同上（slot `0x1732f0`） | 同上 | D→**C** |
| M-5 `p_sessionCallLiveHeaderIfNeeded` `0x6b21c` | 开关开 → 返回 `nil`；关 → 调 orig（slot `0x1732c8`）返回其结果 | 同上 | D→**C** |
| M-6 V4 `showNsnofyView` `0x7810c` | 开关开 → 直接返回（吞掉，不调 orig）；关 → 尾调 orig（slot `0x173920`） | `HeIsNoSuperCallBannerEnabled` | D→**C** |
| M-6 V3 `showNsnofyView` `0x780b4` | 与 V4 逐指令相同（slot `0x173918`） | 同上 | D→**C** |
| `p_topHeight` / `synchronizeTopHeaderWithHeight:` | **Enhancer 里无 replacement**（`enh-hooks.json` / `enh-objc.json` 均为 0 命中）——本轴无法升级，仍为 D（仅 Hush 5.19.4 注册，replacement NULL） | — | 仍 **D** |

共同点：除 M-3 的三个大函数与 M-2 的 `updateVipCardHidden:` / `updateVipCard` / `layoutSubviews` 外，全部是同一个 23 条指令的“开关门控包装器”模板（见 §2）。**没有任何一个 replacement 只记日志不改行为**；也没有任何一个是无条件返回常量——全部是“开关开才拦截、开关关原样透传 orig”。

## 1. 地址含义核对（段表实测，不猜）

用 `enh-extract/macho_objc.py` 的 `MachO` 类实测（`__TEXT` vmaddr=0、fileoff=0）：

| 段 | vmaddr | vmsize | fileoff | filesize |
|---|---|---|---|---|
| `__TEXT` | `0x0` | `0x154000` | `0x0` | `0x154000` |
| `__DATA_CONST` | `0x154000` | `0x10000` | `0x154000` | `0x10000` |
| `__DATA` | `0x164000` | `0x14000` | `0x164000` | `0x10000` |
| `__LINKEDIT` | `0x178000` | `0x10000` | `0x173f90` | — |

- **replacement 地址 = `__TEXT` 虚拟地址 = 文件偏移**（因为 `__TEXT` vmaddr 与 fileoff 均为 0）。例如 `0x8763c` 既是 VA 也是文件内偏移 `0x8763c`，落在 `__text` 区（`0x4000–0xc5c34`）内。全部 15 个 replacement（`0x6a82c–0x88724`）都在 `__text` 内。
- **orig_slot 地址 = `__DATA.__bss` 内的运行时指针变量**（`__bss`：addr `0x1730d0`、size `0x1588`、off=0，无文件内容）。例如 `0x173fd0`、`0x173228`、`0x1732d0`、`0x173920`、`0x173ff8`、`0x174000`、`0x174008`、`0x174010`、`0x174018`、`0x174020` 全部落在 `__bss`。`_MSHookMessageEx` 安装时把原 IMP 写进这些槽位；replacement 用 `adrp x8, #0x173000` + `ldr xN, [x8, #off]` 取出后经 `braaz`/`blraaz` 调用。**文件里这些槽位是全零，不能从文件字节读出 orig 地址**——`va_to_off()` 对 `__bss` 地址返回的偏移（off=0 导致）是假象，本报告不引用。
- **函数边界核对**：每个 replacement 地址处第一条指令都是 `pacibsp`（arm64e 签名函数入口），前 4 字节是上一个函数的收尾（`braaz` 或 `b`）；函数体以 `retab`（返回型）或 `braaz xN`（尾调 orig 型）结束，下一 replacement 的 `pacibsp` 紧接其后。地址就是函数起始，不是函数中间。例外见 §5（M-3 大函数内部还有 landing pad，但入口仍是 `pacibsp`）。

## 2. 通用模板：开关门控包装器（23 条指令）

M-4 两条、M-5 的 `preferredHeight` / `p_contentHeight` / `p_baseHeaderHeight`、M-6 两条、M-2 的两条 `vipCardHeight`，共 9 个 replacement 是逐指令同构的模板（仅 helper 地址、orig 槽位偏移、拦截返回值不同）：

```
pacibsp
stp x20, x19, [sp, #-0x20]! ; stp x29, x30, [sp, #0x10] ; add x29, sp, #0x10
mov x19, x1        ; 保存 SEL
mov x20, x0        ; 保存 self
bl <helper>        ; 返回 BOOL（w0）：开关是否开
tbz w0, #0, <orig_path>   ; 开关关（bit0=0）→ 走 orig
<intercept>:  mov w0, #0            ; BOOL 方法 → NO
              或 movi v0.2d, #0      ; CGFloat/double 方法 → 0.0
              或（void 方法）直接收尾
              ldp x29, x30, [sp, #0x10] ; ldp x20, x19, [sp], #0x20 ; retab
<orig_path>:  adrp x8, #0x173000 ; ldr x2, [x8, #off]   ; off = orig_slot - 0x173000
              mov x0, x20 ; mov x1, x19
              ldp... ; autibsp ; eor x16, x30, x30, lsl #1 ; tbz x16, #0x3e, <braaz> ; brk #0xc471
              braaz x2        ; 尾调 orig（带 PAC 鉴权）
```

共享 helper（每个都是一模一样的 20 条指令小函数）：

```
pacibsp ; stp... ; adrp x8, #0x170000 ; ldr x0, [x8, #0x678]   ; x0 = NSUserDefaults 类（classref 槽 0x170678，bind ordinal 0xed → _OBJC_CLASS_$_NSUserDefaults，已核对）
bl <objc stub 0xd2580>    ; _objc_msgSend standardUserDefaults
bl <auth stub 0xc65a4>    ; _objc_retainAutoreleasedReturnValue
adrp x2, #0x156000/0x157000 ; add x2, x2, #off   ; x2 = CFString key
bl <objc stub 0xc7bc0>    ; _objc_msgSend boolForKey:
... ; mov x0, x20 ; retab     ; 返回 BOOL
```

| helper 地址 | 调用的 replacement | 读的 key（CFString 实测） |
|---|---|---|
| `0xadab0` | M-4 两条 | `HeIsNoLiveRecommendEnabled`（`0x156ba0`） |
| `0xadbdc` | M-5 五条（`preferredHeight` / `preferredHeightForCallSection…` / `p_contentHeight` / `p_baseHeaderHeight` / `p_sessionCallLiveHeaderIfNeeded`） | `HeIsNoCallHeaderEnabled`（`0x156c00`） |
| `0xbb648` | M-6 两条 | `HeIsNoSuperCallBannerEnabled`（`0x157020`） |
| `0xc42d0` | M-2 五条 + M-3 的 `sizeForItem`（VC2/VC3）+ VC2 `cellForItem` 的 section 0 分支 | `HeIsRemoveMineVipEntryEnabled`（`0x156f60`） |
| `0xaf834`（对照） | 开屏 `isNeedShowSplashAd` | `HeIsRemoveAllAdsEnabled` |
| `0xacbb4`（对照） | `BDProfile vip_grade` 等 VIP 组 | `HeIsLocalVIPEnabled` |

注意：M-4 的门控 key 是 `HeIsNoLiveRecommendEnabled`（“去直播推荐”），不是一个名为 TopFix/CallModule 的专用开关——两条近义方法共用同一个 helper、同一个 key。M-2/M-3 共用 `HeIsRemoveMineVipEntryEnabled`（“去我的页 VIP 入口”），也不是按方法名各设一 key。

## 3. M-2：我的页 `BDMineHeaderView3`（5 条，全 C 级）

### 3.1 `vipCardHeight`（类方法）`0x8763c`，orig slot `0x173fd0`

模板（§2）。拦截分支（`0x87658` 起）：

```
0x87654: bl #0xc42d0
0x87658: tbz w0, #0, #0x8766c
0x8765c: movi v0.2d, #0000000000000000   ; 返回 double 0.0
0x87660: ldp x29, x30, [sp, #0x10]
0x87664: ldp x20, x19, [sp], #0x20
0x87668: retab
0x8766c: adrp x8, #0x173000
0x87670: ldr x2, [x8, #0xfd0]            ; 0x173000+0xfd0 = 0x173fd0 ✓ 与 enh-hooks.json 一致
0x87674: mov x0, x20
0x87678: mov x1, x19
... ; braaz x2
```

行为：`HeIsRemoveMineVipEntryEnabled` 开 → 类方法返回 `0.0`；关 → 尾调 orig。**不是无条件返回 0。**

### 3.2 `vipCardHeight`（实例方法）`0x87698`，orig slot `0x173fd8`

与 3.1 逐指令相同，仅 orig 槽位改为 `ldr x2, [x8, #0xfd8]`（`0x173fd8` ✓）。行为相同：开关开 → 返回 `0.0`；关 → 尾调 orig。

### 3.3 `updateVipCardHidden:` `0x876f4`，orig slot `0x173fe0`（无分支的改参透传）

22 条指令，**没有 `tbz`/`cbz` 分支、没有 `ret`**，全程只有一条尾调：

```
0x876f4: pacibsp
0x876f8: stp x22, x21, [sp, #-0x30]!
0x876fc: stp x20, x19, [sp, #0x10]
0x87700: stp x29, x30, [sp, #0x20]
0x87704: add x29, sp, #0x20
0x87708: mov x19, x2        ; 保存传入的 BOOL 参数
0x8770c: mov x20, x1        ; 保存 SEL
0x87710: mov x21, x0        ; 保存 self
0x87714: bl #0xc42d0        ; 开关 BOOL → w0
0x87718: adrp x8, #0x173000
0x8771c: ldr x3, [x8, #0xfe0]   ; orig → x3（0x173fe0 ✓）
0x87720: orr w2, w19, w0    ; 新参数 = 原参数 OR 开关
0x87724: mov x0, x21
0x87728: mov x1, x20
...收尾... ; braaz x3
```

行为：恒调 orig，但传入的 BOOL 被改写为 `arg | HeIsRemoveMineVipEntryEnabled`。开关开时无论宿主传什么都强制 hidden=YES；开关关时原参数原样透传。**不是“开关开才调 orig”，是“永远调 orig、开关开才改参数”。**

### 3.4 `updateVipCard` `0x8774c`，orig slot `0x173fe8`（先 orig、后藏卡）

33 条指令：

```
0x8775c: mov x19, x0
0x87760: adrp x8, #0x173000
0x87764: ldr x8, [x8, #0xfe8]   ; orig（0x173fe8 ✓）
0x87768: blraaz x8              ; 先调 orig（无参数改写）
0x8776c: bl #0xc42d0            ; 再读开关
0x87770: cbz w0, #0x877b0       ; 开关关 → 直接 ret
0x87774: mov x0, x19
0x87778: bl #0xd3c60            ; _objc_msgSend vipHeaderView
0x87780: bl #0xc65a4            ; _objc_retainAutoreleasedReturnValue
0x87784: mov x19, x0
0x87788: mov w2, #1
0x8778c: bl #0xcf580            ; _objc_msgSend setHidden: (YES)
0x87790: mov x0, x19
...收尾... ; b #0xc6564         ; _objc_release（尾调）
0x877b0: ldp... ; retab
```

行为：先原样调 orig，再在开关开时把 `[self vipHeaderView]` 置 `hidden=YES`。开关关时等价于纯透传。

### 3.5 `layoutSubviews` `0x877d0`，orig slot `0x173ff0`（先 orig、条件藏卡）

47 条指令：

```
0x877e4: mov x20, x0
0x877e8: adrp x8, #0x173000
0x877ec: ldr x8, [x8, #0xff0]   ; orig（0x173ff0 ✓）
0x877f0: blraaz x8              ; 先调 orig
0x877f4: bl #0xc42d0            ; 再读开关
0x877f8: cbz w0, #0x87824       ; 开关关 → ret
0x877fc: mov x0, x20
0x87800: bl #0xd3c60            ; vipHeaderView
0x87808: bl #0xc65a4
0x8780c: mov x19, x0
0x87810: bl #0xcaf00            ; _objc_msgSend isHidden
0x87814: mov x21, x0
0x87818: mov x0, x19
0x8781c: bl #0xc6564            ; _objc_release
0x87820: tbz w21, #0, #0x87834  ; isHidden bit0=0（当前可见）→ 去藏
0x87824: ...收尾... ; retab     ; 已隐藏或开关关 → 返回
0x87834: mov x0, x20
0x87838: bl #0xd3c60            ; vipHeaderView（再取一次）
0x87844: mov x19, x0
0x87848: mov w2, #1
0x8784c: bl #0xcf580            ; setHidden: YES
...收尾... ; b #0xc6564         ; _objc_release
```

行为：先调 orig 布局；开关开 **且** `vipHeaderView.isHidden == NO` 时才置 `hidden=YES`（已隐藏的不重复操作）。开关关时纯透传。

## 4. M-4：身边 `BDNearbyTopFixView`（2 条，全 C 级）

### 4.1 `p_shouldDisplayCallModule` `0x6a82c`，orig slot `0x173228`

模板（§2），helper `0xadab0`（`HeIsNoLiveRecommendEnabled`）。拦截分支：

```
0x6a844: bl #0xadab0
0x6a848: tbz w0, #0, #0x6a85c
0x6a84c: mov w0, #0             ; 返回 BOOL NO
0x6a850: ldp x29, x30, [sp, #0x10]
0x6a854: ldp x20, x19, [sp], #0x20
0x6a858: retab
0x6a85c: adrp x8, #0x173000
0x6a860: ldr x2, [x8, #0x228]   ; 0x173228 ✓
... ; braaz x2
```

行为：开关开 → 返回 `NO`；关 → 尾调 orig。

### 4.2 `p_shouldShowCallModule` `0x6a888`，orig slot `0x173230`

与 4.1 逐指令相同，仅 orig 槽位 `ldr x2, [x8, #0x230]`（`0x173230` ✓）。行为相同：开关开 → 返回 `NO`；关 → 尾调 orig。两条方法在 Enhancer 里是完全相同的逻辑、共用同一个 helper 与 key，分工差异只在宿主侧（哪个调用点咨询哪一个），本 dylib 内无从区分。

## 5. M-5：聊天 `BDSessionCallLiveHeader`（5 条，全 C 级）

### 5.1 `preferredHeight`（类方法）`0x6b27c`，orig slot `0x1732d0`

模板（§2），helper `0xadbdc`（`HeIsNoCallHeaderEnabled`）。拦截分支：

```
0x6b294: bl #0xadbdc
0x6b298: tbz w0, #0, #0x6b2ac
0x6b29c: movi v0.2d, #0000000000000000   ; 返回 double 0.0
0x6b2a0: ldp... ; retab
0x6b2ac: adrp x8, #0x173000
0x6b2b0: ldr x2, [x8, #0x2d0]            ; 0x1732d0 ✓
... ; braaz x2
```

行为：开关开 → 返回 `0.0`；关 → 尾调 orig。

### 5.2 `preferredHeightForCallSection:liveSection:items:`（类方法）`0x6b2d8`，orig slot `0x1732d8`

54 条指令（参数多，需 retain 三个对象参数）。关键段：

```
0x6b2f4: mov x21, x4 ; mov x20, x3 ; mov x22, x1 ; mov x23, x0   ; 保存 self/SEL/三参数
0x6b304: mov x0, x2 ; bl #0xc6574   ; _objc_retain（参数1）
0x6b310: mov x0, x20 ; bl #0xc6574  ; _objc_retain（参数2）
0x6b31c: mov x0, x21 ; bl #0xc6574  ; _objc_retain（参数3）
0x6b328: bl #0xadbdc                ; 开关
0x6b32c: movi v8.2d, #0000000000000000  ; 预置返回值 0.0
0x6b330: tbnz w0, #0, #0x6b358      ; 开关开 → 跳过 orig，直接返回 0.0
0x6b334: adrp x8, #0x173000
0x6b338: ldr x8, [x8, #0x2d8]       ; orig（0x1732d8 ✓）
0x6b33c: mov x0, x23 ; mov x1, x22 ; mov x2, x19 ; mov x3, x20 ; mov x4, x21
0x6b350: blraaz x8                 ; 调 orig
0x6b354: mov v8.16b, v0.16b         ; 返回值存入 v8
0x6b358: ...释放三个参数...
0x6b370: mov v0.16b, v8.16b         ; 返回 v8（0.0 或 orig 返回值）
0x6b388: retab
```

行为：开关开 → 返回 `0.0`（不调 orig）；关 → 调 orig 并原样返回其 double 值。**是“条件返回 0 或透传”，不是“调 orig 后改返回值”。**

### 5.3 `p_contentHeight` `0x6b540`，orig slot `0x1732f8`

模板同 5.1，仅 orig 槽位 `ldr x2, [x8, #0x2f8]`（`0x1732f8` ✓）。开关开 → 返回 `0.0`；关 → 尾调 orig。

### 5.4 `p_baseHeaderHeight` `0x6b4e4`，orig slot `0x1732f0`

模板同 5.1，仅 orig 槽位 `ldr x2, [x8, #0x2f0]`（`0x1732f0` ✓）。开关开 → 返回 `0.0`；关 → 尾调 orig。

### 5.5 `p_sessionCallLiveHeaderIfNeeded`（`BDSessionViewController`）`0x6b21c`，orig slot `0x1732c8`

24 条指令（返回对象指针）：

```
0x6b234: bl #0xadbdc
0x6b238: tbz w0, #0, #0x6b244
0x6b23c: mov x0, #0             ; 开关开 → 返回 nil
0x6b240: b #0x6b260             ; 跳过 orig，直奔收尾
0x6b244: adrp x8, #0x173000
0x6b248: ldr x8, [x8, #0x2c8]   ; orig（0x1732c8 ✓）
0x6b24c: mov x0, x20 ; mov x1, x19
0x6b254: blraaz x8              ; 调 orig
0x6b258: mov x29, x29
0x6b25c: bl #0xc65a4            ; _objc_retainAutoreleasedReturnValue
0x6b260: ldp... ; autibsp... ; b #0xc6444   ; _objc_autoreleaseReturnValue（尾调）
```

行为：开关开 → 返回 `nil`（header 不创建/不返回）；关 → 调 orig 并返回其结果。

## 6. M-6：SuperCall `showNsnofyView`（2 条，全 C 级）

### 6.1 `BDSuperCallBannerView4 showNsnofyView` `0x7810c`，orig slot `0x173920`

模板（§2），helper `0xbb648`（`HeIsNoSuperCallBannerEnabled`），void 方法、拦截分支无返回值设置：

```
0x78124: bl #0xbb648
0x78128: tbz w0, #0, #0x78138
0x7812c: ldp x29, x30, [sp, #0x10]   ; 开关开 → 直接收尾返回（吞掉展示）
0x78130: ldp x20, x19, [sp], #0x20
0x78134: retab
0x78138: adrp x8, #0x173000
0x7813c: ldr x2, [x8, #0x920]        ; orig（0x173920 ✓）
0x78140: mov x0, x20 ; mov x1, x19
... ; braaz x2
```

行为：开关开 → 空实现式吞掉（不调 orig，banner 不展示）；关 → 尾调 orig。

### 6.2 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView` `0x780b4`，orig slot `0x173918`

与 6.1 逐指令相同，仅 orig 槽位 `ldr x2, [x8, #0x918]`（`0x173918` ✓）、同一 helper `0xbb648`。行为相同：开关开 → 吞掉；关 → 尾调 orig。

## 7. M-3：我的页服务 cell（VC2 + VC3，6 条，全 C 级）

VC2 与 VC3 的三件套逐指令相同（仅 orig 槽位不同），先讲 VC2，VC3 只列差异。

### 7.1 `sizeForItemAtIndexPath:` VC2 `0x8788c` / VC3 `0x8855c`（orig slot `0x173ff8` / `0x174010`）

64 条指令。**不是返回 `CGSizeZero`**，是“先调 orig、再条件扣高度”：

```
0x8788c: pacibsp ; ...保存 self/SEL/collectionView/layout/indexPath（x19/x20/x21 均 retain）
0x878dc: adrp x8, #0x174000
0x878e0: ldr x8, [x8, #0xff8]       ; orig（VC2：0x173ff8 ✓；VC3：#0x10 → 0x174010 ✓）
0x878e4: mov x0, x23 ; mov x1, x22 ; mov x2, x19 ; mov x3, x20 ; mov x4, x21
0x878f8: blraaz x8                  ; 先调 orig → CGSize 在 v0（宽）/v1（高）
0x878fc: mov v8.16b, v0.16b
0x87900: mov v9.16b, v1.16b         ; 保存 orig 尺寸
0x87904: mov x0, x21
0x87908: bl #0xcdc80                ; _objc_msgSend section（indexPath.section）
0x8790c: cbnz x0, #0x87930           ; section != 0 → 跳过调整，原尺寸返回
0x87910: bl #0xc42d0                ; section 0 才读开关 HeIsRemoveMineVipEntryEnabled
0x87914: adrp x8, #0x174000
0x87918: ldr d0, [x8, #0x600]        ; 读缓存 double（0x174600，见 §8）
0x8791c: fcmp d0, #0.0
0x87920: cset w8, gt                ; w8 = (缓存 > 0)
0x87924: fsub d0, d9, d0            ; d0 = orig 高 − 缓存（d9 = orig 高）
0x87928: tst w0, w8                ; 开关 AND 缓存>0
0x8792c: fcsel d9, d0, d9, ne       ; 两条件都真 → 高度取扣减值，否则保持 orig 高
0x87930: ...释放参数...
0x87948: mov v0.16b, v8.16b         ; 返回（orig 宽，条件扣减后的高）
0x8794c: mov v1.16b, v9.16b
0x87964: retab
```

行为：section 非 0 → 原样返回 orig 尺寸；section 0 且开关开且缓存 `0x174600 > 0` → 高度减去缓存值，宽度不变；其余情况原样返回。缓存 `0x174600` 的写入点见 §7.3（只在 VC2 `cellForItem` 里）。

### 7.2 `numberOfItemsInSection:` VC2 `0x8798c` / VC3 `0x8865c`（orig slot `0x174000` / `0x174018`）

50 条指令。“查表命中且开关开 → 返回 0”：

```
0x8798c: pacibsp ; ...保存 self/SEL/section（x21）/collectionView（x19，retain）
0x879bc: mov x0, x21
0x879c0: bl #0xc4334                ; 查 section→类名表（见 §8）：返回类名字符串或 nil
0x879c8: bl #0xc65a4
0x879cc: mov x20, x0
0x879d0: cbz x0, #0x879e8            ; 查表无结果 → 调 orig
0x879d4: mov x0, x20
0x879d8: bl #0xc43e8                ; 类名分发器（见 §8）：该类是否应隐藏 → BOOL
0x879dc: tbz w0, #0, #0x879e8        ; 不应隐藏 → 调 orig
0x879e0: mov x21, #0                ; 应隐藏 → 返回 0（不调 orig）
0x879e4: b #0x87a08
0x879e8: adrp x8, #0x174000
0x879ec: ldr x8, [x8]               ; orig（VC2：0x174000 ✓；VC3：#0x18 → 0x174018 ✓）
0x879f0: mov x0, x23 ; mov x1, x22 ; mov x2, x19 ; mov x3, x21
0x87a00: blraaz x8
0x87a04: mov x21, x0               ; orig 返回的个数
0x87a08: ...释放... ; mov x0, x21 ; retab
```

行为：该 section 在表里有类名、且该类对应的隐藏开关开 → 返回 `0`；否则返回 orig 的个数。**依赖 `cellForItem` 先登记过该 section 的类名**（见 §7.3 步骤 2）：若某 section 从未创建过 cell，查表得 nil，走 orig。

### 7.3 `cellForItemAtIndexPath:` VC2 `0x87a54`（706 条指令，orig slot `0x174008`）

最大的一个 replacement。分五步（指令地址均为 VC2 的）：

**步骤 1——先调 orig 取 cell。** `0x87ab0`：`adrp x8, #0x174000; ldr x8, [x8, #8]`（orig `0x174008` ✓）；`0x87acc`：`blraaz x8`，cell 存 `[sp, #0x60]`；cell 为 nil → `0x87adc: cbz x0, #0x87c88` 直接走收尾返回 nil。

**步骤 2——登记 section→类名。** `0x87ae0` 起：`[_objc_opt_class(cell)]` → `NSStringFromClass` 得类名字符串（`[sp, #0x50]`）；`0x87af8: bl #0xc466c` 取共享字典；`[indexPath section]` → `numberWithInteger:` → `setObject:forKeyedSubscript:`（`0x87b40`，stub `0xd0320`），即 `dict[@(section)] = 类名`。这就是 `numberOfItemsInSection:` 查的那张表。

**步骤 3——命中隐藏类则藏 cell + 一次性异步 reload。** `0x87b58: bl #0xc43e8`（类名分发器，§8）；返回 0 → 跳过；返回 1 → `0x87b60: [cell setHidden:YES]`（`0xcf580`，w2=1），再 `0x87b70: bl #0xc46f0`（collectionView）：该 helper 查 collectionView 的关联对象标志 `0x174618`——已置则直接返回；未置则置 YES 并 `dispatch_async` 主队列一个 block（`0xc4870`）：`[collectionView reloadData]` 后清除标志（`objc_setAssociatedObject(cv, &0x174618, nil, YES)`）。即“隐藏后只 reload 一次、可重新武装”。

**步骤 4——section 0 的 VIP header 约束手术（仅 VC2 有；条件层层收紧）。** `0x87b74` 起：

```
0x87b74: [indexPath section] ; cbnz x0, #0x87c80   ; section != 0 → 跳过
0x87b80: bl #0xc42d0                              ; HeIsRemoveMineVipEntryEnabled
0x87b84: cbz w0, #0x87c80                          ; 开关关 → 跳过
0x87b88: [cell retain] ; NSClassFromString(@"BDMineHeaderView2")（cfstr 0x160200）
0x87ba8: bl _objc_opt_isKindOfClass                ; cell 是否 BDMineHeaderView2
0x87bac: tbz w0, #0, #0x87be0                      ; 不是 → 跳过
0x87bb0: objc_getAssociatedObject(cell, &0x174619) → boolValue
0x87bdc: tbz w20, #0, #0x87be8                     ; 已处理过（标志为真）→ 跳过；未处理 → 做手术
0x87be8: x24 = [cell headerViewNew] ; [sp,#0x28] = [cell bottomView] ; [sp,#0x20] = [cell middleStackView]
0x87c28: 三者任一为 nil → 跳过
0x87c3c: [headerViewNew isHidden] ; tbnz w0, #0, #0x87c60   ; 已隐藏 → 跳过
0x87c48: [middleStackView bounds] → convertRect:fromView:(contentView) → CGRectGetHeight
0x87c54: fmov d1, #1.0 ; fcmp d0, d1 ; b.pl #0x87ce8   ; 高度 ≥ 1.0 才继续
```

手术本体（`0x87ce8–0x882bc`）：枚举 `cell.contentView.constraints` 与 `cell.superview.constraints`，筛选 `firstItem` 与 `secondItem` 二者之一等于 `headerViewNew`、且 `firstAttribute ∈ {3,4,5,10}`（按 UIKit 公共枚举：Top/Bottom/Leading/CenterY）或 `== 8`（Height）的约束，把它们的 `constant` 记进一个调试字典（key 为 `stringWithFormat:@"%p…"`，含 `%p` / `%p_a` / `%p_c` 三种）；随后：

```
0x88054: x22 = [cell bottomViewTopToVipViewBottomConstraint]
0x88068: x23 = [cell bottomViewTopToMiddleStackViewBottomConstraint]
0x881bc: [x22 setActive:NO]        ; 0xcdfe0，w2=0
0x881c8: [x23 setActive:YES]       ; w2=1
0x881d4: [x23 setConstant:0.0]     ; 0xceb40，movi v0.2d, #0
0x881e0: [x24 setHidden:YES]       ; headerViewNew 藏掉
0x881ec: [cell setNeedsLayout]     ; 0xd0220
0x881f4: [cell layoutIfNeeded]     ; 0xcb400
0x881fc: 再取 middleStackView bounds → convertRect → 高度 d1
0x88214: d0 = d8 − d1 ; fadd d0, d0, d0 ; frinta d0, d0 ; fmul d8, d0, #0.5
       ; d8 = round(2×(原高−现高))/2，即高度差取整到 0.5pt（d8 的初值来自 0x87d1c 处第一次 convertRect 的 v1）
0x88228: fcmp d8, #0.0 ; b.le #0x8826c   ; 差值 ≤ 0 → 不写缓存
0x88230: adrp x8, #0x174000
0x88234: str d8, [x8, #0x600]       ; 写缓存 0x174600（sizeForItem 读的那个值）
0x88238: objc_setAssociatedObject(cell, &0x17461a, <调试字典>, YES)
0x88250: objc_setAssociatedObject(cell, &0x174619, <真值>, YES)   ; 置“已处理”标志
0x8826c: fcmp d8, #0.0 ; cset w19, gt
0x882bc: tbz w19, #0, #0x87c80      ; 差值 ≤ 0 → 直接返回 cell
0x882c0: dispatch_async(主队列, block 0xc4814)   ; 差值 > 0 才派发
       ; block 0xc4814：[[collectionView collectionViewLayout] invalidateLayout]
```

即：VC2 的 `cellForItem` 在 VIP 开关开、section 0、`BDMineHeaderView2`、未处理过、三个视图齐全、header 未隐藏、middle 高度 ≥ 1.0 时，把底部约束从 VIP 视图切到 middleStackView（constant 归 0）、藏 headerViewNew、重布局，算出省下的高度（取整到 0.5pt）写进 `0x174600`，再异步 `invalidateLayout` 让 `sizeForItemAtIndexPath:` 重新被问、扣掉这段高度。最后返回 orig 的 cell（`b #0xc6444`，`_objc_autoreleaseReturnValue`）。

**步骤 5——返回 cell。** 其余路径（cell 为 nil、未命中、条件不满足）都收敛到 `0x87c80` 起的收尾，返回 `[sp, #0x60]` 的 cell。

### 7.4 `cellForItemAtIndexPath:` VC3 `0x88724`（106 条指令，orig slot `0x174020`）——短版

与 VC2 前三步相同（orig → 登记 → 命中隐藏类则藏 cell + `0xc46f0` 异步 reload），但**没有步骤 4 的约束手术**：

```
0x88760: adrp x8, #0x174000
0x88764: ldr x8, [x8, #0x20]       ; orig（0x174020 ✓）
0x88778: blraaz x8
...登记（0x887a4 0xc466c / 0x887e8 setObject:forKeyedSubscript:）...
0x88800: bl #0xc43e8               ; 分发器
0x88804: cbz w0, #0x8881c
0x88808: [cell setHidden:YES] ; 0x88818: bl #0xc46f0
0x8881c: [indexPath section] ; cbnz x0, #0x8882c   ; section != 0 → 收尾
0x88828: bl #0xc42d0               ; section 0 时调一次开关 helper……
0x8882c: ...收尾，返回 cell         ; ……但 w0 的结果从未被测试（无 tbz/cbz），调用无实际效果
```

行为：orig + 登记 + 按类隐藏。section 0 处对 `HeIsRemoveMineVipEntryEnabled` 的调用是死代码（结果丢弃），不写 `0x174600`、不做约束手术。VC3 的 `sizeForItem` 读的 `0x174600` 只能由 VC2 的 cell 路径写入——两个 VC 共用同一缓存地址。

## 8. M-3 的两个共享 helper 与共享状态

### 8.1 类名分发器 `0xc43e8`：`BOOL HeIsShouldHideMineCellClass(NSString *className)`

入口 x0 为类名字符串（retain 后）；逐个 `isEqualToString:` 比对 11 个类名，命中则读对应 key 的 `boolForKey:`，开 → 返回 1，关 → 继续比对下一组；全部不命中 → 返回 0。尾部（`0xc4604`）：`tbz w21, #0, #0xc4610`（key 关 → w20=0）/`0xc4608: mov w20, #1`（key 开 → w20=1），`mov x0, x20; retab`。

| 类名（cfstr 地址） | 对应 key（cfstr 地址） |
|---|---|
| `BDMineServiceCollectionCell`（`0x1600a0`）、`BDMineServiceCollectionCell3`（`0x1600c0`） | `HeIsRemoveMineServiceCardEnabled`（`0x156ee0`） |
| `BDHealthServiceCollectionCell`（`0x1600e0`）、`BDMenHealthCareCenterCollectionViewCell`（`0x160100`） | `HeIsRemoveHealthServiceCardEnabled`（`0x156f00`） |
| `BDOtherServiceCollectionCell`（`0x160120`） | `HeIsRemoveOtherServiceCardEnabled`（`0x156f20`） |
| `BDLiveServiceCollectionCell`（`0x160140`）、`BDLiveServiceCollectionCell3`（`0x160160`） | `HeIsRemoveLiveServiceCardEnabled`（`0x156f40`） |
| `BDMineBannerCell`（`0x160180`）、`BDMineBannerTwoImageCollectionViewCell`（`0x1601a0`） | `HeIsRemoveMineBannerEnabled`（`0x156f80`） |
| `BDMineWalletCollectionCell3`（`0x1601c0`）、`BDMineWalletCollectionCell`（`0x1601e0`） | `HeIsRemoveMineWalletEnabled`（`0x156fa0`） |

### 8.2 查表 helper `0xc4334`：`dict[@(section)]`

`0xc4334(section NSNumber)`：取共享字典（`0xc466c`，见下）→ `[NSNumber numberWithInteger:section]`（`0xcc140`，类为 `NSConstantDoubleNumber`，classref 槽 `0x170738`，bind ordinal 4）→ `dict[NSNumber]`（`0xcc220 objectForKeyedSubscript:`）→ 返回类名字符串或 nil。

### 8.3 共享状态（全部在 `__bss`，文件内为零、运行时填写）

| 地址 | 用途 | 写者 | 读者 |
|---|---|---|---|
| `0x174000` / `0x174008` / `0x174010` / `0x174018` / `0x174020` | VC2/VC3 三件套的 orig IMP 槽位（`_MSHookMessageEx` 填写） | hook 安装时 | 各 replacement（`ldr x8, [x8, #off]`） |
| `0x174600`（double） | 缓存的 VIP header 省下高度（0.5pt 取整） | VC2 `cellForItem`（`0x88234: str d8, [x8, #0x600]`，仅当差值 > 0） | VC2/VC3 `sizeForItem`（`0x87918` / `0x885e8: ldr d0, [x8, #0x600]`） |
| `0x174608`（指针） | 共享 section→类名字典（懒加载，`0xc466c` 返回；创建点 `0xc46b0`） | `0xc46b0`（`_objc_opt_new`） | `cellForItem`（登记）、`0xc4334`（查询） |
| `0x174610`（8 字节） | `0xc466c` 字典的 once 标志（`cmn x8, #1` 判定） | `0xc466c` 相关路径 | `0xc466c` |
| `0x174618`（关联对象 key） | collectionView 的“已派发 reload”标志 | `0xc46f0` 置 YES；block `0xc4870` 清除（置 nil） | `0xc46f0` |
| `0x174619`（关联对象 key） | cell 的“VIP 手术已做过”标志（`boolValue` 判定） | VC2 `cellForItem`（`0x88250`） | VC2 `cellForItem`（`0x87bb0`） |
| `0x17461a`（关联对象 key） | cell 的调试字典（约束 constant 记录） | VC2 `cellForItem`（`0x88238`） | —（仅记录，未见读取点） |

## 9. `p_topHeight` / `synchronizeTopHeaderWithHeight:`——本轴无法升级

- `grep -c 'p_topHeight|synchronizeTopHeader' enh-hooks.json` = **0**；`enh-objc.json` 同样 0 命中。Enhancer 2.20.3 里没有这两个方法的 replacement，不存在可反汇编的代码。
- 它们只在 Hush 5.19.4 注册表里（`HushNearbym` L44/L64，replacement NULL、origImp `0x1399f4` / `0x1392b4`）。本轴结论：**仍为 D 级**，REV10 若要用，只能走“先探 7.50.3 存在性 + 记 orig 返回值/调用”的路线，没有原版行为可抄。

## 10. 方法验证与工具局限（必须写明的两点）

1. **对照验证通过。** 同一套流程（`analyze_funcs.py` + 原始反汇编复核）复现了材料文档 §3.4–§3.6 已知的三条 DIRECT 行为：`isNeedShowSplashAd`（`0x6f3c8`）→ `mov w0, #0; retab`（返回 NO）、`BDProfile vip_grade`（`0x85490`）→ 返回 2（`LoginData` 的 `isKindOfClass` 检查在前）、`BDPrivilegeService isHavingThePrivilege:`（`0x85878`）→ 条件返回 1。方法可信。
2. **`analyze_funcs.py` 的 `icalls` 字段不可直接采信。** 它的寄存器追踪在 `ldr xN, [x8, #off]` 读 `__bss` 槽位时，会去读文件内对应偏移的字节（`__bss` 在文件里无内容，`va_to_off` 给出的是假象偏移），于是 `braaz`/`blraaz` 的目标被解成垃圾值（如 `_deflate`、`0x2617262694c`）。本报告所有 orig 调用目标均以**原始反汇编的 `adrp` 页 + `ldr` 立即数**为准逐条核对（`0x173000 + off` 与 `enh-hooks.json` 的 `orig_slot` 逐一对上，见各节），不引用 tracker 的 `icalls.value`。

## 11. 未读出（诚实清单）

1. **共享字典的创建类未完全确认。** `0xc46b0` 用 `_objc_opt_new` 创建 `0x174608` 的字典，类指针取自槽 `0x170848`；该槽静态解码为 chained-fixup bind ordinal `0x23`（`_objc_opt_class`，是个函数符号、不是类符号），与“字典类”不符。字典的行为（`setObject` / `objectForKeyedSubscript:`）不受影响，但创建时到底 `new` 了哪个类，本轮未读出——不影响 M-3 各 replacement 的行为结论。
2. **VC2 `cellForItem` 约束枚举的调试字典细节未全解。** 记录用的 key（`%p` / `%p_a` / `%p_c`，`stringWithFormat:` 在 `0x87f7c` / `0x87fb4` 等处）与 `firstAttribute` 判定（`{3,4,5,10}` 或 `8` 时记录，`secondAttribute` 在 `0x87fcc` 处被读了一次但结果未用于分支）已读出；但每条约束具体以哪个 key 存、以及 `bottomViewTopToVipViewBottomConstraint` / `bottomViewTopToMiddleStackViewBottomConstraint` 之外的第三条约束是否参与，未逐条核对——只影响调试记录，不影响手术行为结论。
3. **运行时值无法从静态反汇编得知。** 各开关的默认值、`0x174600` 缓存的实际数值、`preferredHeight` 等方法的 orig 返回值基线、`0xc4334` 表在真机上的实际内容，都只能由 REV10 在 7.50.3 上探。本报告只证实“原版代码长这样”，不承诺 7.50.3 的数值。

## 附录：工具与完整命令记录

- 本机工具普查：`otool` / `llvm-objdump` / `radare2` / `r2` / `ghidra` **均未安装**；`/usr/bin/objdump` 为 GNU x86_64 版，不支持 Mach-O/arm64e，未采用。
- `capstone` 不在系统 Python（3.12）里：用 venv 隔离安装（PyPI 官方包，与第一轮抽取同一工具，非来路不明）：`python3 -m venv /tmp/csvenv && /tmp/csvenv/bin/pip install capstone` → capstone 5.0.7。未动系统包。
- 复用第一轮抽取脚本（只读）：复制 `macho_objc.py` / `hook_track.py` / `analyze_funcs.py` 到 `/tmp/faxis/`（**未修改原目录**；`analyze_funcs.py` 的输出写到 `/tmp/faxis/faxis-funcs.json`，未覆盖原 `enh-funcs.json`）。
- dylib 定位：`find ~/workspace -name 'BluedEnhancer*'` → `/home/hatch/workspace/user/files/BluedEnhancer-2.20.3-arm64e.dylib`；全程只读，未复制、未运行、未安装。
- 段表核对：`/tmp/csvenv/bin/python -c "…MachO(…).segments / sect_list / va_to_off…"`（见 §1）。
- 批量行为分析：`cd /tmp/faxis && /tmp/csvenv/bin/python analyze_funcs.py <dylib> faxis M2-vipCardHeight-class:0x8763c M2-vipCardHeight-inst:0x87698 M2-updateVipCardHidden:0x876f4 M2-updateVipCard:0x8774c M2-layoutSubviews:0x877d0 M3-VC2-sizeForItem:0x8788c M3-VC2-numberOfItems:0x8798c M3-VC2-cellForItem:0x87a54 M3-VC3-sizeForItem:0x8855c M3-VC3-numberOfItems:0x8865c M3-VC3-cellForItem:0x88724 M4-p_shouldDisplayCallModule:0x6a82c M4-p_shouldShowCallModule:0x6a888 M5-preferredHeight:0x6b27c M5-preferredHeightForCallSection:0x6b2d8 M5-p_contentHeight:0x6b540 M5-p_baseHeaderHeight:0x6b4e4 M5-p_sessionCallLiveHeaderIfNeeded:0x6b21c M6-showNsnofyView-V4:0x7810c M6-showNsnofyView-V3:0x780b4 CTRL-isNeedShowSplashAd:0x6f3c8 CTRL-vip_grade:0x85490 CTRL-isHavingThePrivilege:0x85878`
- 原始反汇编（逐条复核用，`/tmp/faxis/dump.py` 为本次新写的小脚本：capstone 线性反汇编 + 前 4 条指令边界检查）：`dump.py` 对全部 20 个目标 + helper（`0xadab0` / `0xadbdc` / `0xbb648` / `0xc42d0` / `0xaf834` / `0xacbb4` / `0xc4334` / `0xc43e8` / `0xc466c` / `0xc46f0`）逐个输出；block `0xc4814` / `0xc4870` 与分发器尾部 `0xc45d8–0xc4630` 单独补读；stub 目标用 `Tracker.auth_stub_map` / `objc_stub_map` 解析；CFString key 用 `MachO.u64(va+16)` + `decode_ptr` + `cstr` 解析。
- 中间文件（全部在 `/tmp/faxis/`，未进工作区、未推仓库）：`dump-small.txt`、`dump-m2.txt`、`dump-m2b-m5-m6.txt`、`dump-m3ab.txt`、`dump-m3vc3ab.txt`、`dump-cell-vc2.txt`（713 行）、`dump-cell-vc3.txt`、`dump-helpers.txt`、`analyze-helpers.txt`、`faxis-funcs.json`、`dump.py`、`dump_helpers.py`、`analyze_helpers.py`。
