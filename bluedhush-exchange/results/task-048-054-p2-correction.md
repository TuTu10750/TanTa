# 任务 048-054-P2-CORRECTION — Purify 最小补正（只读）

- task_id: 048 · task_revision: 054-P2-CORRECTION · 类型：只读最小补正（未改代码、未编译、未产包、未新增 hook、未恢复安装器代码、未重扫 619、未重做 133+48、未重验 #2）
- 执行锚点：执行时仓库 commit `03f6596d0e5c7d7fa273c60e5894c841985d763a`（任务书 054-P2-CORRECTION REV1 推送，2026-12-05T04:15:52Z = 12:15:52 +08:00）；本轮为手动接手执行，无定时 watch 窗口；**结束时间未核实**（无独立执行记录，按 §6 规则不写自记结束时间）
- 依据：054-P2 任务书 §1（9 条更正字段与证据标准）、§2（HANDOFF §1 正式勘误措辞）、§3（台账更新）、§8（GPT 12:10 六项审查边界）

---

## 0. 基线与漂移

| 基线项 | 复核方式 | 结果 |
|---|---|---|
| 源码快照 `project-sync/proj-R2-FIX1.tar.gz` | `sha256sum`（沙箱 `/root/bluedhush-exchange/bluedhush-exchange/project-sync/`） | `b41d97513ce0c0709515bd6c41ffbd0cab537411e06e10d5e9e1579180240988` — 与任务书基线**逐字节一致（DIRECT）** |
| 行表 `HushSettingsRows.inc` | `sha256sum`（`/tmp/r2work/BluedHush/`） | `57b0edc444d76fe24392d65e82c8b3e711d62713b85179571b6b854caa36d839` — **一致（DIRECT）** |
| 109 SwitchRow / 108 唯一 key | 复算 `/tmp/master.json`（2026-12-04 22:16 起未改动） | 109 行 / 108 唯一 key，重复 key 仅 `switch_regret_auto` 2 行 — **无漂移（DIRECT）** |
| 四类 7/49/47/6=109、Defaults 108+28、mapping 88+28、61 条 origImp=0（17/26/11/7） | 沿用 P0–P2 已核验值；本轮未改动 `master.json` 与行表 | 未发现漂移，未重做勾稽（符合边界） |
| P0 处置勾稽 11+181+68=260、P1 133+48=181、22+111=133、P2 1+15+6=22 | 沿用 P1/P2；本轮只更正 9 条分支栏 | 引用值不变 |
| 调查路径 | 实测 | 原版 dylib `/tmp/imgc048/OriginalHush.dylib`（2,993,960 B）；宿主 `/tmp/imgc048/Blued`（161,699,808 B）；工程 `/tmp/r2work/BluedHush` |

- 原版 dylib 路径与 P0/P1/P2 一致，本轮**未发现新漂移**；`/root/bluedhush/` 在本沙箱不存在，沿用 P0/P1/P2 实际路径 `/tmp/imgc048/OriginalHush.dylib`（任务书 §0.3 允许「若路径有变，记录实际路径」）。
- 关键 key 复核（DIRECT）：槽 `0x2392c8` 位于 `__DATA_CONST,__const`，内容为指向 `__cfstring` 区 `CFSTR "purify_splash_ad"` 的指针；9 条函数各自在本函数体内**只有 1 处**读取该槽（`adrp x8,#0x239000` + `ldr x2,[x8,#0x2c8]`），并各自只有 1 处 `-isEnabled:` 消息发送。
- 反汇编工具链：`llvm-objdump` + capstone 5.0.7（`/tmp/imgc048/annotate.py` 复用，未新装工具）；函数边界取 LC_FUNCTION_STARTS 的下一个起点，非 1600B 窗口。
- 桩符号复核（`llvm-objdump --macho --indirect-symbols`，DIRECT）：`0x1d6960 = _objc_msgSend`、`0x1d6930 = _objc_retain`、`0x1d6954 = _objc_retainAutoreleasedReturnValue`、`0x1d6918 = _objc_release`、`0x1d6bac = _objc_retainBlock`。据此判定下列「消息发送」「retain/release」「block 调用」的语义不是推测。

---

## 1. 9 条 PARTIAL 分支栏更正（#11、#13、#15–#21）

**总表**（原错误分支 → 更正后消费分支）：

| # | 方法 | replacement / 函数区间 / 长度 | 原列分支（错误） | 更正后消费分支 | 结论 |
|---|---|---|---|---|---|
| 11 | BDADX_Blued_Splash_Image_ViewController presentBluedSplashImageViewController | 0x137a18 / 0x137a18–0x137b58 / 320 B | 0x137a58 `cbz w8` → 0x137a78 | 0x137acc `cbz w23` → 0x137b14 | PARTIAL（维持） |
| 13 | BDSplashImageAdViewController presentInViewController: | 0x137bec / 0x137bec–0x137d34 / 328 B | 0x137c3c `cbz w8` → 0x137c5c | 0x137cb0 `cbz w24` → 0x137cec | PARTIAL（维持） |
| 15 | BDIndexPageCoversManager showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished: | 0x137e58 / 0x137e58–0x137fbc / 356 B | 0x137ec4 `cbz w8` → 0x137ee8 | 0x137f3c `cbz w26` → 0x137f68 | PARTIAL（维持） |
| 16 | BDIndexPageCoversManager showSplashAd_Normal:isColdLaunch:finished: | 0x137fbc / 0x137fbc–0x138108 / 332 B | 0x13801c `cbz w8` → 0x138040 | 0x138094 `cbz w25` → 0x1380c0 | PARTIAL（维持） |
| 17 | BDIndexPageCoversManager p_showBluedImageSplash:currentWinAdModel:isColdLaunch:finished: | 0x138108 / 0x138108–0x138260 / 344 B | 0x138170 `cbz w8` → 0x138190 | 0x1381e4 `cbz w26` → 0x138210 | PARTIAL（维持） |
| 18 | BDIndexPageCoversManager p_showBluedVideoSplash:currentWinAdModel:isColdLaunch:finished: | 0x138260 / 0x138260–0x1383b8 / 344 B | 0x1382c8 `cbz w8` → 0x1382e8 | 0x13833c `cbz w26` → 0x138368 | PARTIAL（维持） |
| 19 | BDIndexPageCoversManager p_showPangleSplash:isColdLaunch:finished: | 0x1383b8 / 0x1383b8–0x1384f8 / 320 B | 0x138414 `cbz w8` → 0x138434 | 0x138488 `cbz w25` → 0x1384b4 | PARTIAL（维持） |
| 20 | BDIndexPageCoversManager p_showKSSplash:isColdLaunch:finished: | 0x1384f8 / 0x1384f8–0x138638 / 320 B | 0x138554 `cbz w8` → 0x138574 | 0x1385c8 `cbz w25` → 0x1385f4 | PARTIAL（维持） |
| 21 | BDIndexPageCoversManager p_showGDTSplash:isColdLaunch:finished: | 0x138638 / 0x138638–0x138778 / 320 B | 0x138694 `cbz w8` → 0x1386b4 | 0x138708 `cbz w25` → 0x138734 | PARTIAL（维持） |

**逐条 6 项字段**（字段顺序同 §1：①提前消费路径核查 ②更正后分支+数据流 ③ON/OFF 行为 ④极性 ⑤分级 ⑥原分支处置）：

### #11 BDADX_Blued_Splash_Image_ViewController `presentBluedSplashImageViewController`（0x137a18）

- ① **所列分支前是否另有消费路径：无。** 全函数只有 1 处读 key（0x137ab0）。原列分支 0x137a58 的条件来自 `[HushLogger isEnabledForLevel:3]` 的返回值：0x137a34 `ldr x0,[0x2718c8]`（CLASSREF HushLogger）、0x137a40 SELREF `isEnabledForLevel:`（0x27a820）、0x137a48 `mov w2,#3`、0x137a4c `bl _objc_msgSend`、0x137a50 `mov x8,x0`、0x137a58 `cbz w8`。key 值此刻尚未读入，且该分支条件与 key 无数据流关系 → 不能作为消费分支。
- ② **更正后消费分支（读 key 之后第一个条件分支，条件依赖 key）**：`adrp x8,#0x239000` @0x137aa8 + `ldr x2,[x8,#0x2c8]` @0x137ab0（槽 0x2392c8 → `CFSTR "purify_splash_ad"`）→ x1 = SELREF `isEnabled:`（0x27a9c8）@0x137ab8 → `bl _objc_msgSend` @0x137abc（x0 = `[HushConfig shared]`，x22 @0x137aa4）→ 返回值 `mov x23,x0` @0x137ac0 → `bl _objc_release`(x22) @0x137ac8 → **`cbz w23` @0x137acc → 0x137b14**。数据流：key 槽 → x2（消息参数）→ msgSend 返回 x0 → w23 → cbz，闭合。
- ③ **ON（w23≠0）**：落 0x137ad0，进入日志闸门（HushLogger isEnabledForLevel:3，0x137ae8 `cbz w8`），随后 0x137aec–0x137b00 走 `logLevel:format:` 或 0x137b38–0x137b54 走 `noteFiltered:`，两条都以 `b _objc_msgSend` 尾调日志（0x137b10 / 0x137b54）。**不调用 orig、不创建/展示开屏视图**，无显式 `ret`，返回值为该日志消息的返回值（void）。**OFF（w23==0）**：0x137b14，`ldr x2,[x8,#0xd70]` @0x137b18（槽 0x298d70，`__DATA`/`__bss` 原版 IMP 保存槽，运行时内容未核验）→ x0=x21(self)、x1=x19(_cmd) @0x137b1c/0x137b20 → **`br x2` @0x137b34**：尾调 orig，参数未改写，返回 orig 的返回值。**副作用**：ON 路径仅写日志；OFF 路径交由 orig（是否 push 视图属 orig 行为，静态未展开）。本方法无 `finished:` 回调。
- ④ **极性**：w23≠0 = key 已启用 = 过滤分支（完全跳过 orig，开屏链路无法执行）；w23==0 = 关闭 = orig 原行为。依据为 key 读取语义 + 分支结构（唯一不调 orig 的一侧）+ 与 #2 已闭合链同构（`-isEnabled:` 返回非零 → 不调 orig）。注册默认值 0 只作辅助上下文，未单独作为依据。
- ⑤ **分级：PARTIAL（维持，不升级 CLOSED）。** 分支已更正且证明依赖 key；缺口为：未运行时核验；槽 0x298d70 内容为静态结构判定（该槽在本函数内仅用于此 OFF 尾调，且与其余 8 条 orig 槽地址连续）；ON 路径返回值依赖日志消息实现。
- ⑥ **原分支处置**：0x137a58 `cbz w8`→0x137a78 保留在案，定性为「日志等级闸门分支，地址早于读 key（0x137ab0），条件来自 HushLogger 而非 key，非消费分支」。

### #13 BDSplashImageAdViewController `presentInViewController:`（0x137bec）

- ① **无提前消费路径。** 全函数 1 处读 key（0x137c94）。原列 0x137c3c `cbz w8`→0x137c5c 为日志闸门：0x137c18 `ldr x0,HushLogger`、0x137c24 SELREF `isEnabledForLevel:`、0x137c2c `w2=#3`、0x137c30 `bl msgSend`、0x137c34 `mov x8,x0`，早于读 key。
- ② **更正后**：`ldr x2,[x8,#0x2c8]` @0x137c94（key）→ SELREF `isEnabled:` 0x137c9c → `bl msgSend` @0x137ca0 → `mov x24,x0` @0x137ca4 → `bl _objc_release`(x23) @0x137cac → **`cbz w24` @0x137cb0 → 0x137cec**。数据流闭合同 #11。
- ③ **ON（w24≠0）**：0x137cb4 日志闸门 → 0x137ce8 `b 0x137d18`；**OFF（w24==0）**：0x137cec → `ldr x8,[x8,#0xd88]` @0x137cf0（槽 0x298d88 orig）→ x0=x21(self)、x1=x20(_cmd)、x2=x19（原参数）→ **`blr x8` @0x137d00** → 0x137d04 `b 0x137d18`。两路汇合 0x137d18：`mov x0,x19` → 尾声 → `b _objc_release` @0x137d30。**返回值 void（两路同一出口）**；x19 是入口 0x137c14 `bl _objc_retain` 保留的入参，用于跨 orig 调用生命周期，非返回语义。ON 路径不调 orig（开屏广告 VC 不被 present）；副作用仅日志。无 `finished:` 回调。
- ④ **极性**：w24≠0 = 过滤（不 present）；w24==0 = orig。依据同 #11。
- ⑤ **分级：PARTIAL（维持）**；缺口：未运行时核验；orig 槽内容静态判定；日志返回值不影响 void 语义（此项已确定）。
- ⑥ **原分支** 0x137c3c 保留，定性「日志等级闸门，早于读 key 0x137c94，非消费分支」。

### #15 BDIndexPageCoversManager `showSplashAd_Adx:currentWinAdModel:isColdLaunch:finished:`（0x137e58）

- ① **无提前消费路径。** 1 处读 key（0x137f20）。原列 0x137ec4 为日志闸门（0x137ea4 HushLogger、0x137eb0 `isEnabledForLevel:`、0x137eb8 `bl`、0x137ebc `mov x8,x0`），早于读 key。
- ② **更正后**：`ldr x2,[x8,#0x2c8]` @0x137f20 → `bl msgSend`(isEnabled:) @0x137f2c → `mov x26,x0` @0x137f30 → `bl _objc_release`(x25) @0x137f38 → **`cbz w26` @0x137f3c → 0x137f68**。
- ③ **ON（w26≠0）**：0x137f40 `cbz x21`（`finished:` block 为空则跳 0x137f8c）→ 0x137f44 `_objc_retainBlock(x21)` @0x137f48 → `ldr x8,[x0,#0x10]`（invoke 指针）→ **`mov w1,#1` @0x137f54 → `blr x8` @0x137f58**（回调 `finished:` 收到 BOOL **YES**）→ release block → 0x137f8c 收尾。**不调 orig。** **OFF（w26==0）**：0x137f68 `ldr x8,[x8,#0xd98]`（槽 0x298d98）→ x0=x24(self)、x1=x23(_cmd)、x2=x19、x3=x20、x4=x22、x5=x21（六个原参数原样）→ **`blr x8` @0x137f88**。两路汇合 0x137f8c：release x21、x20，0x137f9c `mov x0,x19` → `b _objc_release` @0x137fb8。**返回值 void**。
- ④ **极性**：w26≠0 = 过滤（不调 orig，直接以 YES 结束 `finished:`）；w26==0 = orig 原链路。
- ⑤ **分级：PARTIAL（维持）**；剩余缺口见 §5（`finished:` 的 YES 语义为结构推断，未运行时核验）。
- ⑥ **原分支** 0x137ec4 保留，定性「日志等级闸门，早于读 key 0x137f20，非消费分支」。

### #16 BDIndexPageCoversManager `showSplashAd_Normal:isColdLaunch:finished:`（0x137fbc）

- ① **无提前消费路径。** 1 处读 key（0x138078）。原列 0x13801c 为日志闸门（0x137ffc HushLogger、0x138008 `isEnabledForLevel:`、0x138010 `bl`、0x138014 `mov x8,x0`）。
- ② **更正后**：@0x138078 `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x138084 → `mov x25,x0` @0x138088 → `bl _objc_release`(x24) @0x138090 → **`cbz w25` @0x138094 → 0x1380c0**。
- ③ **ON**：0x138098 `cbz x20`（`finished:`）→ 0x1380a0 `_objc_retainBlock` @0x1380a0 → `mov w1,#1` @0x1380ac → `blr x8` @0x1380b0 → 0x1380e0 收尾；不调 orig。**OFF**：0x1380c0 `ldr x8,[x8,#0xda0]`（槽 0x298da0）→ x0=x23、x1=x22、x2=x19、x3=x21、x4=x20 → **`blr x8` @0x1380dc**。汇合 0x1380e0：release x20，`mov x0,x19` → `b _objc_release` @0x138104。**void**。
- ④⑤⑥ 同 #15：极性 w25≠0 = 过滤；分级 PARTIAL 维持；原分支 0x13801c（日志闸门，早于 0x138078）不是消费分支。

### #17 BDIndexPageCoversManager `p_showBluedImageSplash:currentWinAdModel:isColdLaunch:finished:`（0x138108）

- ① **无提前消费路径。** 1 处读 key（0x1381c8）。原列 0x138170 为日志闸门（0x138150 HushLogger、0x13815c `isEnabledForLevel:`、0x138164 `bl`、0x138168 `mov x8,x0`）。
- ② **更正后**：@0x1381c8 `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x1381d4 → `mov x26,x0` @0x1381d8 → release(x25) @0x1381e0 → **`cbz w26` @0x1381e4 → 0x138210**。
- ③ **ON**：0x1381e8 `cbz x21`（finished）→ `_objc_retainBlock` @0x1381f0 → `w1=#1` @0x1381fc → `blr x8` @0x138200 → 0x138234 收尾；不调 orig。**OFF**：0x138210 `ldr x8,[x8,#0xda8]`（槽 0x298da8）→ 六参数原样 → **`blr x8` @0x138230**。汇合 0x138234；`b _objc_release` @0x13825c。**void**。
- ④⑤⑥ 同 #15；原分支 0x138170（早于 0x1381c8）不是消费分支。

### #18 BDIndexPageCoversManager `p_showBluedVideoSplash:currentWinAdModel:isColdLaunch:finished:`（0x138260）

- ① **无提前消费路径。** 1 处读 key（0x138320）。原列 0x1382c8 为日志闸门（0x1382b0 `isEnabledForLevel:`、0x1382b8 `w2=#3`、0x1382bc `bl`、0x1382c0 `mov x8,x0`，HushLogger x25）。
- ② **更正后**：@0x138320 `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x13832c → `mov x26,x0` @0x138330 → release(x25) @0x138338 → **`cbz w26` @0x13833c → 0x138368**。
- ③ **ON**：0x138340 `cbz x21`（finished）→ `_objc_retainBlock` @0x138348 → `w1=#1` @0x138354 → `blr x8` @0x138358 → 0x13838c；不调 orig。**OFF**：0x138368 `ldr x8,[x8,#0xdb0]`（槽 0x298db0）→ 六参数原样 → **`blr x8` @0x138388**。汇合 0x13838c；`b _objc_release` @0x1383b4。**void**。
- ④⑤⑥ 同 #15；原分支 0x1382c8（早于 0x138320）不是消费分支。

### #19 BDIndexPageCoversManager `p_showPangleSplash:isColdLaunch:finished:`（0x1383b8）

- ① **无提前消费路径。** 1 处读 key（0x13846c）。原列 0x138414 为日志闸门（0x1383f4 HushLogger、0x138400 `isEnabledForLevel:`、0x138408 `bl`、0x13840c `mov x8,x0`）。
- ② **更正后**：@0x13846c `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x138478 → `mov x25,x0` @0x13847c → release(x24) @0x138484 → **`cbz w25` @0x138488 → 0x1384b4**。
- ③ **ON**：0x13848c `cbz x20`（finished）→ `_objc_retainBlock` @0x138494 → `w1=#1` @0x1384a0 → `blr x8` @0x1384a4 → 0x1384d4；不调 orig。**OFF**：0x1384b4 `ldr x8,[x8,#0xdb8]`（槽 0x298db8）→ x0=x23、x1=x22、x2=x19、x3=x21、x4=x20 → **`blr x8` @0x1384d0**。汇合 0x1384d4；`b _objc_release` @0x1384f4。**void**。
- ④⑤⑥ 同 #15；原分支 0x138414（早于 0x13846c）不是消费分支。

### #20 BDIndexPageCoversManager `p_showKSSplash:isColdLaunch:finished:`（0x1384f8）

- ① **无提前消费路径。** 1 处读 key（0x1385ac）。原列 0x138554 为日志闸门（HushLogger + `isEnabledForLevel:` + `w2=#3` + `bl msgSend`，返回值进 w8），早于读 key。
- ② **更正后**：@0x1385ac `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x1385b8 → `mov x25,x0` @0x1385bc → release(x24) @0x1385c0 → **`cbz w25` @0x1385c8 → 0x1385f4**。
- ③ **ON**：0x1385cc `cbz x20`（finished）→ `_objc_retainBlock` @0x1385d0 → `w1=#1` @0x1385e0 → `blr x8` @0x1385e4 → 0x138614；不调 orig。**OFF**：0x1385f4 `ldr x8,[x8,#0xdc0]`（槽 0x298dc0）→ x0=x23、x1=x22、x2=x19、x3=x21、x4=x20 → **`blr x8` @0x138610**。汇合 0x138614：0x138618 `bl _objc_release`(x20) → 0x13861c `mov x0,x19` → 尾声 → `b _objc_release` @0x138634。**void**。
- ④⑤⑥ 同 #15；原分支 0x138554（早于 0x1385ac）不是消费分支。

### #21 BDIndexPageCoversManager `p_showGDTSplash:isColdLaunch:finished:`（0x138638）

- ① **无提前消费路径。** 1 处读 key（0x1386ec）。原列 0x138694 为日志闸门（0x138674 HushLogger、0x138680 `isEnabledForLevel:`、0x138688 `bl`、0x13868c `mov x8,x0`）。
- ② **更正后**：@0x1386ec `ldr x2,[x8,#0x2c8]` → `bl msgSend` @0x1386f8 → `mov x25,x0` @0x1386fc → release(x24) @0x138704 → **`cbz w25` @0x138708 → 0x138734**。
- ③ **ON**：0x13870c `cbz x20`（finished）→ `_objc_retainBlock` @0x138714 → `w1=#1` @0x138720 → `blr x8` @0x138724 → 0x138754；不调 orig。**OFF**：0x138734 `ldr x8,[x8,#0xdc8]`（槽 0x298dc8）→ 五参数原样 → **`blr x8` @0x138750**。汇合 0x138754；0x13875c `mov x0,x19` → `b _objc_release` @0x138774。**void**。
- ④⑤⑥ 同 #15；原分支 0x138694（早于 0x1386ec）不是消费分支。

**本轮 9 条共性（可直接复核）**：

1. 9 条全部为同一编译模板：入口 retain 参数 → `HushLogger isEnabledForLevel:3` 日志闸门 → `[HushConfig shared]` → `ldr x2,[0x2392c8]`（`purify_splash_ad`）→ `-isEnabled:` msgSend → `cbz w<ret>` → ON 侧仅写日志/触发 `finished:`、OFF 侧 `ldr orig 槽` + `blr`。
2. 9 条各自**唯一**的分支条件依赖 key 的指令即更正后的 `cbz`；`blr` 计数与原表一致（#13/#15–#21 有 orig `blr` 或 ON 侧 block `blr`；#11 为 orig 尾 `br` 加日志尾 `b`）。
3. 9 条**均未改写参数**：orig 调用前把 x0–x5 逐个还原为入口保存值。
4. 9 条返回值均为 void（末条为 `b _objc_release` 尾调），ON 与 OFF 返回值语义一致，无「ON 返回 0」类差异。

---

## 2. HANDOFF §1 正式勘误 — P1「22 条均读 key」子结论降级

> 勘误（2026-12-05，GPT 会话 15 12:04 裁决，依据 P2 结果 `results/task-048-054-p2.md`，内容 SHA-256 `d4579184e89375ae2eb3e55be9d857b98e61d5871e25175c5d0e67f6e2110317`，结果引入 commit `e57ae9073` 服务器时间 11:57:01）：P1 的「22 条 splash_ad 均为直接读 key 消费者」更正为「16 条函数内直读 + 6 条 P1 窗口跨函数误读（#3/#8/#9/#10/#12/#14）」。6 条误读的机制：P1 的 ≤1600B 扫描窗口跨函数边界，其命中来自相邻函数——#12 函数仅 12 B，其 P1 窗口必然扫到 #13 的读 key 0x137c94；#3 窗口覆盖 #4 的读 key 0x1374f8；#8/#9/#10 窗口覆盖 #11 的读 key 0x137ab0；#14 窗口覆盖 #15 的读 key 0x137f20。原始 P1 结果文件不改写；P1 已授予的阶段性通过（2026-12-05 11:35）不撤销，仅该子结论降级；P1 的 133/181 hook-level mapping 总体扫描及 133+48 勾稽不受影响。

**编号与机制地址对照**：

| 误读条目 | 函数长度（P2） | P1 窗口命中的读 key | 该读 key 实际所属 |
|---|---|---|---|
| #3 | 260 B（0x137398） | 0x1374f8 | #4 `assembleSplashContainerView:…`（0x13749c） |
| #8 | 136 B | 0x137ab0 | #11 `presentBluedSplashImageViewController`（0x137a18） |
| #9 | 136 B | 0x137ab0 | #11 |
| #10 | 156 B | 0x137ab0 | #11 |
| #12 | 12 B（0x137b58） | 0x137c94 | #13 `presentInViewController:`（0x137bec） |
| #14 | 292 B（0x137d34） | 0x137f20 | #15 `showSplashAd_Adx:…`（0x137e58） |

- 原始 P1 结果 `results/task-048-054-p1.md`（内容 SHA-256 `b3d9fcbb33e82b64b168223cc90e718ebdc9c424db24b0d2c1a96d88c40bea91`）**未改写、未重推**；其错误表述按存档保留。
- 本勘误不改 P2 任何技术结论（函数边界纠正、6 条误读、#2 候选、统计 1/15/6 均有效），也不改变 054-P2 的「需补做」状态（阶段性通过须另行复审）。
- HANDOFF §1 已随本推送补记该勘误（列出 6 条编号、引用 P2 结果与 commit `e57ae9073`）；父侧 commit `99c7a928` 的「留待裁决」临时注记保留不改写，其待定状态由本条正式勘误取代。

---

## 3. P2 结果及证据台账更新

**未原地重写** `results/task-048-054-p2.md`（内容 SHA-256 `d4579184…` 存档不变），更新全部落在本文件与 HANDOFF §1。

1. **9 条更正后分支证据位置**：见 §1 总表与逐条 ②③④ 字段（分支地址/目标、key 读取地址、msgSend 地址、orig 槽地址、返回值、极性依据）；与原错误分支对照见 §1 总表的「原列分支」列与逐条 ⑥。
2. **6 条误读最终状态**：#3/#8/#9/#10/#12/#14 在 P2 的 UNKNOWN 结论**不变**（函数体内未读 key）。其真实消费者关系须在别的函数/helper 重新定位，属 054-P3；本轮只定性误读机制，未建立新消费者关系。
3. **#2 候选状态**：`AppDelegateModel isNeedShowSplashAd`（replacement 0x1364e4）**CANDIDATE 不变**；完整 ON/OFF 链与 types `B16@0:8` 沿用 P2 §3；本轮未重复分析、未改动其结论。
4. **台账更新内容（裁决点 5 第 3 条）**：新增 9 条的「key 读取 → msgSend → 分支 → 两路行为 → orig 槽」证据位；新增 6 条误读的最终状态；新增 HANDOFF §1 正式勘误记录；新增本轮工具链事实（桩符号 `_objc_msgSend` 0x1d6960、`_objc_retain` 0x1d6930、`_objc_retainAutoreleasedReturnValue` 0x1d6954、`_objc_release` 0x1d6918、`_objc_retainBlock` 0x1d6bac，DIRECT）。其余 13 条 P2 结论原样保留，不重复登记；未分析项保持 UNKNOWN。
5. **复审提交材料**：本文件 + 原始 P2 结果（`d4579184…`，blob `beae5150…`，引入 commit `e57ae9073`）+ HANDOFF §1 更新（本条推送对应 commit 见 HANDOFF 记录）。按 §8 第 4 问，不另立汇总文件；复审范围限 9 条更正、P1 勘误、台账与边界/时间记录，不重审 P2 已保留结论。
6. **修订影响**：P2 §1 的 9 条分支栏在本轮后标注为「已更正（见本文件 §1）」，不再作为「已发现顺序矛盾、待更正」引用；其余 13 条不受影响。

---

## 4. 边界与冻结确认

- **只读**：未写 replacement、未恢复安装器代码、未改 `Tweak.x`/任何源码、未编译、未产包、未新增 hook、未改 `master.json`/行表/`mapping`。
- 未重扫 P1 的 619 调用点；未重做 133+48 勾稽；未重新验证 #2；未做 P3 工作（6 条 UNKNOWN 重新定位、15 条 PARTIAL 全闭合均未启动）；未解阻 11 条 origImp=0。
- 未碰 License/门禁（`purify_splash_ad` 非门禁）、未碰 R1 冻结基线（mapping、108 闭合、`switch_image_save_menu` OPEN）、未碰 AntiRecall 三文件（-47 冻结）、未碰 050/052/053/055/056/057/058 与 SVGA 契约选择。
- 未改写 P0/P1/P1-CORRECTION/P2 任何结果文件；未新建其他结果文件；未推原版 dylib 或任何二进制。
- 未把 PARTIAL 升级为 CLOSED；未把更正后的 9 条列为候选（候选仍按 P2 §3 三要素 + types 判定，仍为 1 条 #2）；未把本补正写成「054-P2 阶段性通过」。

---

## 5. 未闭合项清单（本轮如实保留）

1. **9 条全部维持 PARTIAL**：分支依赖 key 已证明，但**无运行时核验**；orig 槽内容（0x298d70/d88/d98/da0/da8/db0/db8/dc0/dc8）为静态结构判定（`__bss` 无文件内容，运行时写入），未运行时确认指向对应方法原 IMP。
2. **`finished:` 回调语义**：#15–#21 的 ON 路径以 BOOL **YES** 调用 `finished:`（`w1=#1`），该 YES 表示「已完成/已结束」还是「已展示」属静态推断，未运行时核验；OFF 路径不调用 `finished:`（由 orig 负责）。
3. **#11 的 ON 返回值**依赖 HushLogger 日志消息返回值（void 语义推断明确，具体返回未核验）。
4. **6 条误读（#3/#8/#9/#10/#12/#14）的真实消费者**未定位（属 054-P3）。
5. **15 条 PARTIAL 的极性/返回值/副作用**：#1/#4/#5/#6/#7/#22 本轮未重做；#11/#13/#15–#21 已按 §1 更正，其余行为面缺口按第 1–3 项保留。
6. **E-C14 全局契约**未闭合（本轮只做 9 条定点更正，未拼接全局）；**11 条 origImp=0** 运行时核验未做；**#2 之外的 types** 未逐条确认。

（本轮不授予阶段性通过；054-P2 阶段性通过须按 §8 第 4 问另提交复审。）