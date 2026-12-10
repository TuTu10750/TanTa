# rev27-p0-symbol-map — REV27-P0 离线符号化结果（REV27-P0-REV1）

- task_revision: `REV27-P0-REV1`　Tag: `REV27-P0-OFFLINE-SYMBOLIZE`
- 性质：**离线只读**。零修法、零新探针、零编译、零真机、零包；`builds/` 未动。
- 执行时间：2026-12-10 23:36–00:20 CST（Altare 沙箱）
- 产物：本报告 + `results/rev27-p0-address-map.csv`（37 行）

## §0 一句话结论

24 个 Blued 帧**全部**落在真实的 ObjC 方法实现范围内（0 个落在字符串/常量/方法间空隙），偏移口径确认为 **image 相对偏移**（addr − image 基址 = 打印的 `+N`，全部 24 帧同一基址 `0x100E18000`）。**109 的生产链和应用链现在都有具体 selector 了**：生产侧 `p_totalHeight ← refresh_ad_midway_UI / p_reloadCallModuleDisplay`（都在 `BDNearbyTopFixView`），应用侧 `p_fixTopHeaderOfSubTabs → synchronizeTopHeaderWithHeight: → setHeight: → bd_setFrame:`。但**"谁把 101/8 加进 totalHeight"仍未定位**（那需要 P1 的运行时数据流，不在本轮范围）。

## §1 二进制核验（四项全过）

| 项 | 值 | 判据 |
|---|---|---|
| IPA | `/root/blued7503.ipa`，247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` | 与任务书给定值一致 ✓ |
| 解出二进制 | `Payload/Blued.app/Blued`，161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` | — |
| 版本 | **7.50.3**（`CFBundleShortVersionString`），`CFBundleVersion`=0，`CFBundleIdentifier`=`com.danlan.xiaolan` | ✓ |
| 架构 | **arm64 单架构**：cputype `0x0100000C`（CPU_TYPE_ARM64），cpusubtype 0，filetype 2（MH_EXECUTE），`file` 报 `Mach-O 64-bit arm64 executable` | ✓（无 x86_64/多架构） |
| 解密 | `LC_ENCRYPTION_INFO_64`：`cryptid = 0`（cryptoff 16384） | ✓ 已脱壳 |
| UUID | **`5011EF41-3065-3A51-9104-C30C54190D58`**（LC_UUID） | 记录 |
| 段布局 | `__TEXT` vmaddr `0x100000000`、fileoff 0、vmsize 128,335,872；无 `LC_DYLD_CHAINED_FIXUPS` | 用于 §2 换算 |

**二进制未出沙箱**：本报告与 CSV 只含 UUID / SHA-256 / 大小 / 偏移与 selector，未贴二进制内容，未拷出沙箱，未推 TanTa。

## §2 偏移口径（先对口径，再查）

### 2.1 源码里的格式串（`projects/bluedhush/BHProbeRev26M.m`，只读抄录）

```objc
static NSString *R26Caller(int idx, NSArray<NSString *> *sym) {
    if (!sym || (NSInteger)sym.count <= idx) return @"(none)";
    NSString *s = [sym[idx] stringByTrimmingCharactersInSet:[NSCharacterSet whitespaceCharacterSet]];
    while ([s rangeOfString:@"  "].location != NSNotFound) s = [s stringByReplacingOccurrencesOfString:@"  " withString:@" "];
    if (s.length > 110) s = [s substringToIndex:110];
    return s;
}

static void R26LogStack(NSString *site, int frames) {
    @try {
        NSArray<NSString *> *sym = [NSThread callStackSymbols];
        NSMutableString *m = [NSMutableString string];
        for (int i = 1; i <= frames; i++) {
            if ((NSInteger)sym.count <= i) break;
            [m appendFormat:@" f%d=%@", i, R26Caller(i, sym)];
        }
        BHLog(@"[BHProbeBundle] probe %@ stack%@", site, m);
    } @catch (__unused NSException *e) {}
}
```

结论：**`+N` 不是我们算的**。我们只截断/压空白，`Blued 0x… Blued + 348104` 这一段整体来自 `[NSThread callStackSymbols]`（系统用 `dladdr` 生成，语义 = 地址 − 该 image 的加载基址）。所以口径问题是"系统给的基址是哪个"。

### 2.2 一致性复核（24 帧全算一遍）

对 §3 的 24 个 Blued 帧逐行算 `打印地址 − 打印偏移`：

```
0x100e6cfc8 - 348104   = 0x100E18000
0x101388d44 - 5705028  = 0x100E18000
0x10270cc0c - 26168332 = 0x100E18000
0x100e1f338 - 29496    = 0x100E18000
…（24/24 全部相同）
```

**结论：单一基址 `0x100E18000`，24/24 帧同时成立，无一例外。**
- 该基址 = `__TEXT` vmaddr `0x100000000` + slide `0xE18000`（本次运行的实际加载地址）。
- 因此 **`vmaddr = 0x100000000 + 打印偏移`**，等价于 **文件偏移**（`__TEXT` fileoff=0，vmaddr 与文件偏移 1:1）。
- 不存在"个别行对不上"的情况，无需并列第二种口径；另一种常见口径（相对 `0x100000000` 固定基址）在本例中与上述等价（因为 slide 是常量），已在上面用同一式子覆盖。

## §3 逐帧映射（24 个 Blued 帧，全部有结论）

方法：`llvm-objdump --macho --objc-meta-data` 导出 1,969,614 行元数据 → 解析出 **269,865 个唯一 IMP**（类/元类/分类的方法表）→ 对每个 `vmaddr` 取"≤ 该地址的最大 IMP"并取下一 IMP 作为区间上界 → 再对每个候选方法反汇编，核对它是否真的调用了期望的 callee（`objc_stubs` 的 selector 由 adrp/ldr 指令解码得到，不是猜）。

### 3.1 总表

| # | 原始地址 | 偏移 | 映射到的 selector | 类 | IMP 区间 | 帧内偏移 | 依据 |
|---|---|---|---|---|---|---|---|
| B01 | 0x100e6cfc8 | 348104 | `refresh_ad_midway_UI` | BDNearbyTopFixView | 0x100054f88–0x10005502c | +0x40 | 元数据+范围+反汇编（调用 `p_totalHeight` ✓） |
| B02 | 0x100e6ccdc | 347356 | `p_fetchTopData` | BDNearbyMakeFriendsController | 0x100054bc4–0x100054f88 | +0x118 | 同上（调用 `refresh_ad_midway_UI` ✓） |
| B03 | 0x100e6cb70 | 346992 | `subViewControllerHeaderRefresh:` | BDNearbyMakeFriendsController | 0x100054b18–0x100054bc4 | +0x58 | 同上（调用 `p_fetchTopData` ✓） |
| B04 | 0x100e6ca64 | 346724 | `p_headerRefreshWithCallbackApi` | BDNearbyMakeFriendsSubPageController | 0x1000549c0–0x100054b18 | +0xa4 | 同上（调用 `subViewControllerHeaderRefresh:` ✓） |
| B05 | 0x101388d44 | 5705028 | `p_reloadCallModuleDisplay` | BDNearbyTopFixView | 0x100570cf4–0x100570e10 | +0x50 | 同上（调用 `p_totalHeight` ✓） |
| B06 | 0x1013882f0 | 5702384 | `p_requestCallChatUsersWithMomentStatus:` | BDNearbyTopFixView | 0x1005700f8–0x100570350 | +0x1f8 | 同上（调用 `p_reloadCallModuleDisplay` ✓） |
| B07 | 0x1015d2820 | 8103968 | `addFirstPageData:` | BDCallForChatManager | 0x1007ba554–0x1007bab34 | +0x2cc | 同上（调用 `fetchDataWithPage:…` / `fetchMessageCallUsersWithFrom:…`） |
| B08 | 0x10123588c | 4315276 | `fetchDataWithPage:pageSize:role:rank_by:from:success:failed:` | BDCallForChatUsersRequest | 0x10041d548–0x10041d910 | +0x344 | 同上（请求构造帧） |
| B09 | 0x10138869c | 5703324 | `reapplyCallChatModelFilterIfNeeded` | BDNearbyTopFixView | 0x100570594–0x1005706b0 | +0x108 | 同上（调用 `p_reloadCallModuleDisplay` ✓） |
| B10 | 0x101941ecc | 11706060 | `subViewRefreshHeaderController:isFirstLoadData:` | BDNearbyMakeFriendsController | 0x100b29e98–0x100b2a0fc | +0x34 | 同上（调用 `reapplyCallChatModelFilterIfNeeded` ✓） |
| B11 | 0x100e82950 | 436560 | `p_refreshUIIfNeed` | BDNearbyMakeFriendsSubPageController | 0x10006a59c–0x10006a970 | +0x3b4 | 同上（调用 `subViewRefreshHeaderController:isFirstLoadData:` ✓） |
| B12 | 0x100e48500 | 197888 | `p_fixTopHeaderOfSubTabs` | BDNearbyMakeFriendsController | 0x1000304c8–0x100030520 | +0x38 | 同上（调用 `totalHeight` ✓ 且调用 `synchronizeTopHeaderWithHeight:` ✓） |
| B13 | 0x100e6ccfc | 347388 | `p_fetchTopData` | BDNearbyMakeFriendsController | 0x100054bc4–0x100054f88 | +0x138 | 同上（调用 `p_fixTopHeaderOfSubTabs` ✓） |
| B14 | 0x10193dfa4 | 11689892 | `checkAndRequestToFetchSceneMatching` | BDNearbyMakeFriendsController | 0x100b25ebc–0x100b261d8 | +0xe8 | 同上（调用 `p_refreshUIWithFetchingCallChatUsers:` / 场景匹配请求） |
| B15 | 0x10107c25c | 2507356 | `fetchSceneMatchingWithCompletionHandler:` | BDNearybyMakeFriendsManager | 0x100263fd4–0x100264298 | +0x288 | 同上（调用 `setNearbySceneMatchingModelArray:` 等） |
| B16 | 0x10270cc0c | 26168332 | `requestDidSucceedWithRequest:` | BDNetworkAgent | 0x1018f49d8–0x1018f4c58 | +0x234 | 同上（网络回调帧） |
| B17 | 0x1019420dc | 11706588 | `subViewRefreshHeaderController:isFirstLoadData:` | BDNearbyMakeFriendsController | 0x100b29e98–0x100b2a0fc | +0x244 | 同上 |
| B18 | 0x101475030 | 6672432 | `setADAlreadDismiss:` | BDNearbyMakeFriendsSubPageController | 0x10065cd88–0x10065d324 | +0x2a8 | 同上（调用 `p_refreshUIIfNeed` ✓） |
| B19 | 0x100e1f338 | 29496 | `bd_setFrame:`（**派发 thunk**，见 §3.4） | 分类 `BDAdAutoTrackExposure`（`cls` 槽未解析） | 0x100007300–0x10000734c | +0x38 | 同上（反汇编确认是 bd_setFrame: 的 objc_msgSend 转发） |
| B20 | 0x100e48598 | 198040 | `synchronizeTopHeaderWithHeight:` | BDNearbyMakeFriendsSubPageController | 0x100030530–0x1000309b8 | +0x68 | 同上（该处 `bl` 的是 `setHeight:` 桩，见 §3.4） |
| B21 | 0x100e485d0 | 198096 | `synchronizeTopHeaderWithHeight:` | BDNearbyMakeFriendsSubPageController | 0x100030530–0x1000309b8 | +0xa0 | 同上（同方法另一处 `setHeight:`/`setFrame:` 调用点） |
| B22 | 0x100e48508 | 197896 | `p_fixTopHeaderOfSubTabs` | BDNearbyMakeFriendsController | 0x1000304c8–0x100030520 | +0x40 | 同上（调用 `synchronizeTopHeaderWithHeight:` ✓） |
| B23 | 0x10193af74 | 11677556 | `p_refreshUIWithFetchingCallChatUsers:` | BDNearbyMakeFriendsController | 0x100b22d8c–0x100b22fb8 | +0x1e8 | 同上（调用 `refreshUI` ✓） |
| B24 | 0x101388d1c | 5704988 | `p_reloadCallModuleDisplay` | BDNearbyTopFixView | 0x100570cf4–0x100570e10 | +0x28 | 同上（调用 `p_setupDisplayData` ✓） |

**24/24 全部归属成功，0 个"无法映射"，0 个落在方法间空隙。** 帧内偏移最大 0x3b4（B11），无跨方法越界。

### 3.2 每个样本的调用链还原（只写已确认 selector）

| 样本 | 还原后的链（外 → 内） |
|---|---|
| P-A ×4 | `p_headerRefreshWithCallbackApi` → `subViewControllerHeaderRefresh:` → `p_fetchTopData` → `refresh_ad_midway_UI` → **`p_totalHeight`** |
| P-B ×1 | `fetchDataWithPage:…`（帧 B08，回调/block 帧） → `addFirstPageData:` → `p_requestCallChatUsersWithMomentStatus:` → `p_reloadCallModuleDisplay` → **`p_totalHeight`** |
| P-C ×5 | `p_refreshUIIfNeed` → `subViewRefreshHeaderController:isFirstLoadData:` → `reapplyCallChatModelFilterIfNeeded` → `p_reloadCallModuleDisplay` → **`p_totalHeight`** |
| T-A ×4 | `p_headerRefreshWithCallbackApi` → `subViewControllerHeaderRefresh:` → `p_fetchTopData` → **`p_fixTopHeaderOfSubTabs` → `totalHeight`** |
| T-B ×5 | `requestDidSucceedWithRequest:` → `fetchSceneMatchingWithCompletionHandler:` → `checkAndRequestToFetchSceneMatching` → **`p_fixTopHeaderOfSubTabs` → `totalHeight`** |
| T-C ×5 | `setADAlreadDismiss:` → `p_refreshUIIfNeed` → `subViewRefreshHeaderController:isFirstLoadData:` → **`p_fixTopHeaderOfSubTabs` → `totalHeight`** |
| T-D ×1 | CoreFoundation → libFLEX（FLEX 触发的读取，非宿主链，见 §3.5） |
| H-APPLY V1/V3 | `p_fixTopHeaderOfSubTabs` → **自家插件帧 `BHProbeAdsModel +1396`** → `synchronizeTopHeaderWithHeight:` → `setHeight:` → **`bd_setFrame:`** → header.frame |
| H-APPLY V2/V4 | `UIKitCore +7823544` → `synchronizeTopHeaderWithHeight:`(+0xa0) → `setHeight:`/`setFrame:` → **`bd_setFrame:`** → header.frame |
| W-refreshUI | `p_refreshUIWithFetchingCallChatUsers:` → **`refreshUI`**（0→101 的唯一一次 switchTop 写入） |
| W-layoutSubviews | `UIKitCore +46580` → **`layoutSubviews`**（changed=0） |
| W-p_setupDisplayData | `p_reloadCallModuleDisplay` → **`p_setupDisplayData`**（changed=0） |

链一致性（静态可证的部分）：P-A 3/3、P-C 3/3、T-A 3/3、T-C 2/3 逐对成立（`f(i+1)` 的方法确实调用 `f(i)` 的方法）。P-B 与 T-B 有 3 处"NO"，原因是这些帧来自 **block/回调**（`addFirstPageData:` 由 `fetchDataWithPage:` 的成功回调块调用；`checkAndRequestToFetchSceneMatching` 由场景匹配请求的完成块调用），block 的代码符号挂在父方法名下，静态调用指令不落在父方法体内，**不是映射错误**。H-APPLY 的 `synchronize → bd_setFrame:` 也不是直接调用（中间是 `setHeight:` 尾调用），见 §3.4。

### 3.3 `objc_meta` 交叉确认（只作确认，不作反查）

18 个（类, selector）组合逐个到 `tables/objc_meta-7.50.3.txt` 核对，**18/18 全部命中且类型编码一致**（例：`BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight: v24@0:8d16`、`BDNearbyTopFixView p_totalHeight d16@0:8`、`BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs v16@0:8`）。

**该表只有 selector 名 + 类型编码，没有 IMP 地址、没有文件偏移**，本轮所有映射都不是从它反查出来的（反查用的是元数据 IMP 表 + 反汇编），它只用于二次确认。凡只凭该表"找到"的 selector 在本轮一律不计。

### 3.4 H-APPLY 关键发现（宿主/插件分离）

1. **`bd_setFrame:` 的"实现"是一个派发 thunk**（0x100007300–0x10000734c，76 字节）：
   ```asm
   fcmp d0,d0 ; fcsel d0,d0,d4,vc   ; CGRect 四个分量 NaN→0（d0..d3 各一遍）
   bl   <objc_msgSend 桩>           ; x1 = @selector(bd_setFrame:)（selref 槽 0x108bcad50 实读 = "bd_setFrame:"）
   mov  x0, x19 ; … ; b <objc_msgSend 桩>   ; 尾调用另一条 selector
   ```
   即：该地址是 **`bd_setFrame:` 的派发/规范化入口**，不是业务方法。栈里 B19 这一帧（+0x38）是 thunk 内 `bl objc_msgSend` 的返回地址。**不能把它当"业务应用方法"**（与 GPT 第四轮裁决一致）。
2. **真正的业务应用 selector 是 `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`**（B20/B21）。它在 +0x64 处 `bl setHeight:`（selector 桩实读 = `setHeight:`，不是 `bd_setFrame:`），`setHeight:` 的实现再尾调用 `bd_setFrame:`，所以栈上看到的是 `bd_setFrame:` 紧贴 `synchronize`。
3. **发起者**：`-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]`（B22）同时做两件事——读 `totalHeight`（B12 反汇编里直接可见 `totalHeight` 调用）并调用 `synchronizeTopHeaderWithHeight:`。**这是 H-PROD 与 H-APPLY 的桥**：`totalHeight` 的值由这里交给 `synchronizeTopHeaderWithHeight:` 去落 frame。
4. **宿主 / 插件分离**：
   - **宿主发起**：V2/V4（caller1 = `UIKitCore +7823544`，caller2 = `synchronizeTopHeaderWithHeight:+0xa0`），是 UIKit 布局驱动的写入。
   - **经过我方插件**：V1/V3（caller2 = `BHProbeAdsModel +1396`，栈行 f4 同），写入链里有一帧是我方 dylib 的 hook 代码（说明宿主 `p_fixTopHeaderOfSubTabs` 调到了我们 hook 过的方法）。**这两类不得合并成一条"宿主应用链"**。
   - `setHeight:` 的**接收者类未确认**（`synchronize` 里接收者由前一条消息取回，本轮没做寄存器级回溯）——按 §9 不猜，记为待 P2 补证。

### 3.5 T-D 特殊处理

T-D（23:04:35）是 FLEX 里手动触发的 `totalHeight` 读取：f2/f3 是 CoreFoundation（`9426FC9A-…`），f4/f5 是 libFLEX（`FLEXConstructorsShouldRun +15676/+14468`）。**不是宿主自然调用链**，6 帧里的系统/FLEX 帧只记录、不映射、不纳入 P1 候选；T-D 的结论只有一句"FLEX 侧读取 totalHeight 时会走 CF + FLEX 帧"。

## §4 未映射清单

| 帧 | 原因 |
|---|---|
| UIKitCore ×2（0x1a24c00b8 +7823544、0x1a1d555f4 +46580） | 系统镜像，沙箱无对应 dyld shared cache 二进制，离线不可符号化；按 §3.7 仅记录 |
| CoreFoundation ×2（0x19db81554 +615764、0x19db818a0 +616608） | 同上 |
| libFLEX ×2（0x10e3e03c0 +15676、0x10e3dff08 +14468） | 第三方 dylib，非宿主镜像；仅记录 |
| 自家探针 6 + 1 | `BHProbeRev26MInstall` ×6（其中 2 帧 §3.1 未打印地址）、`BHProbeAdsModel` ×1 —— 已知，无需映射 |

Blued 24 帧：**0 个未映射**。

## §5 P1 可直接用的已确认 selector

**H-PROD（生产侧）**
- `-[BDNearbyTopFixView p_totalHeight]`（0x10003013c，`d16@0:8`）
- 它的**直接调用者**（同轮已确认会调它）：`-[BDNearbyTopFixView refresh_ad_midway_UI]`（0x100054f88）、`-[BDNearbyTopFixView p_reloadCallModuleDisplay]`（0x100570cf4）
- 上层：`p_fetchTopData` / `subViewControllerHeaderRefresh:` / `p_headerRefreshWithCallbackApi` / `p_requestCallChatUsersWithMomentStatus:` / `reapplyCallChatModelFilterIfNeeded` / `subViewRefreshHeaderController:isFirstLoadData:` / `p_refreshUIIfNeed`
- **读取总高并转交应用**：`-[BDNearbyMakeFriendsController p_fixTopHeaderOfSubTabs]`（同时调 `totalHeight` 与 `synchronizeTopHeaderWithHeight:`）

**H-APPLY（应用侧）**
- `-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`（0x100030530，`v24@0:8d16`）
- 其内部 `setHeight:`（selector 桩 0x106622540）→ `bd_setFrame:`（派发 thunk 0x100007300）

**H-SWITCH-WRITE**
- `-[BDNearbyTopFixView refreshUI]`（0x10002eba0，`v16@0:8`）是 0→101 那次写入的发起方法；`layoutSubviews` / `p_setupDisplayData` 两处 changed=0（只读不写）
- 写入仍是 **ivar `_switchTopHeight` 直写**（076 无 setter），refreshUI 内部具体指令未定位

**H1**
- 场景匹配链路已露出：`checkAndRequestToFetchSceneMatching` → `fetchSceneMatchingWithCompletionHandler:` → `setNearbySceneMatchingModelArray:`（B15 反汇编可见）→ `p_refreshUIWithFetchingCallChatUsers:`（B23 可见 `nearbySceneMatchingModelArray` 读取）。**这条链只证明"卡片数据存在并被刷新"，尚未证明 101 被加进 totalHeight**（那要 P1 数据流）。

## §6 下一步（给父侧裁决用）

- **P1（生产路径）**：可直接推进——已有 `p_totalHeight` + 两个直接调用者 + `p_fixTopHeaderOfSubTabs` 的静态锚点；缺的是"101/8 在 `p_totalHeight` 内部怎么被加进去"，需要运行时在 `p_totalHeight` 内读 `tableView:numberOfRowsInSection:`/`+cellHeight`/`p_rowForData:` 的调用顺序（REV26M1 的 P-1a/P-1c 已埋点，可直接复用）。
- **P2（应用路径）**：`synchronizeTopHeaderWithHeight:` 已确认；缺 `setHeight:` 的接收者类（需一次寄存器级/运行时确认）。
- **P3（switchTop 写入）**：`refreshUI` 已确认是发起方法；写入是 ivar 直写，只能靠"refreshUI 内哪条指令写 `_switchTopHeight`"的反汇编定位（下一步可直接反汇编 refreshUI 找 `str d?, [x0, #_switchTopHeight偏移]`）。
- 本轮**没有**、也不该有的东西：109 来源结论、修法落点、任何返回值改动。

## §7 推送记录

| 项 | 值 |
|---|---|
| TanTa 推送 commit | `0f982fb`（`results/rev27-p0-symbol-map.md` + `results/rev27-p0-address-map.csv`） |
| 宿主二进制 | UUID `5011EF41-3065-3A51-9104-C30C54190D58`；SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；161,699,808 B |
| 偏移口径 | `vmaddr = 0x100000000 + 打印偏移`；运行基址 `0x100E18000`（slide `0xE18000`），24/24 帧一致 |
| CSV | 37 行 × 13 列；Blued 24 / 系统 6 / 自家 7 |

## §8 铁律自查

| 铁律 | 结果 |
|---|---|
| 只读离线（不改源码/不编译/不产包/不真机/不猜 selector） | ✓ 本轮零编译、零包、零真机；`builds/` 未动 |
| 映射只认三样（符号表 / ObjC 元数据+IMP 范围 / 反汇编交叉） | ✓ 24 帧全部有反汇编佐证 |
| 原始地址永不丢 | ✓ CSV 每行都有 `raw_address` 与 `image_relative_offset` |
| 不把"附近的方法"当调用者 | ✓ 全部按 IMP 区间判定，最大帧内偏移 0x3b4，无越界 |
| 不把数值巧合写成 109 来源 | ✓ 本轮未做任何 109 判定 |
| 目标高度只写 168pt | ✓ 未提修法 |
| 不推二进制 | ✓ 只推报告与 CSV |
