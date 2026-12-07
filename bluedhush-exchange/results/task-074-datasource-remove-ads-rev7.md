# task-074-datasource-remove-ads-rev7 · 修 REV6 致命缺陷

- task_id: 074 REV7 · build tag `074R7-20261207`
- 执行时间：2026-12-07 21:31–21:42 +0800
- 基线：Ai-TuTu `f99e6016`（REV6）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`BHRemoveDelegatePatch.m` `5b548fb2`、`Tweak.xm` `08b8fa2a`、`BHOverlay.m` `7ff9f18f`（最新提交 `7ff9f18f`）

---

## §1 逐条修法（父侧 §4 要求“修没修、怎么修、代码行”）

### 1.1 ✅ 致命：`bh_table_cellForRow` 返回 nil —— 已修

**修法**：
- 删掉死掉的全局 `orig_table_cellForRow`（全仓库 grep 现在 **0 处**，已核）。
- 改为与其它 5 个 handler 完全一致：`IMP o = BHOrigIMPForInstance(self, _cmd);`，然后 `if (o) ((id (*)(id,SEL,UITableView*,NSIndexPath*))o)(self,_cmd,tv,ip);`。
  - **handler 取 orig 的确切代码行**：`BHRemoveDelegatePatch.m` 的 `bh_table_cellForRow` 首行 `IMP o = BHOrigIMPForInstance(self, _cmd);`（rev7 版第 74 行一带）；该函数定义在同文件 `BHOrigIMPForInstance()`（第 46 行起，沿 superclass 链查 `gBHOrigIMPs`）。
- **delegate 未实现 cellForRow 时**：specs 循环里新增一条**特判**——`if (sel == @selector(tableView:cellForRowAtIndexPath:)) { BHLog(@"skip addMissing cellForRow on %@", key); continue; }`，即 **不补**。理由是给它补一个实现会把宿主本来由 dataSource 提供的 cell 换成我们的 nil，UIKit 会直接抛 `NSInternalInconsistencyException`。
  - 所以现在的行为是：**类实现了 → 正常 swizzle 并调 orig；类没实现 → 跳过，什么都不动**。handler 里的 `if (!o) return nil` 分支只在极端情况（orig 查不到）走到，并会先记一行 `cellForRow: no orig on %@`。

### 1.2 ✅ 中危：聊天 header 高度无条件归零 —— 已修

| 问题 | 修法 |
|---|---|
| 不查开关 | `bh_chatHeaderHeight` / `bh_chatHeaderHeightWithTip` 首行 `if (!BHSwitchEnabled(BHKeyNoDatingBanner)) return orig(...)` —— 关掉即完整恢复，不重启 App |
| 没有“内容全清”判定 | 新增 `BHChatHeaderContentEmpty()`：在 key window 里找 `BDSessionCallLiveHeader` 与**未隐藏**的 `BDSessionCallLiveCardView`，只有“header 在 + 没有可见卡”才返回 YES；否则走 orig |
| 原实现丢了 | 不再 `(void)o`。orig 由 `BHStoreOrig` 存在 `gBHOrigIMPs`（定义方类名下），`BHOrigIMPForInstance` 沿父类链查回——**与其它 handler 同一套机制** |
| 签名丢参数 | `bh_chatHeaderHeightWithTip(id self, SEL _cmd, id tip)` 保留 tip 参数，type 串 `"d@:@"` |
| 直接改父类方法表 | 改为走 `BHDefiningClass(c, sel)`：`defCls == c` 才 `method_setImplementation`，否则 `class_addMethod(c, ...)` 只加在本类 |

- 触发条件：只有 `BDSessionListHeader1` 与这两个方法在 7.50.3 真实存在时才开火；不存在时整段是死代码（只在构造期记一行 `absent`）。

### 1.3 ✅ 中危：探测日志进不了 BHOverlay.log —— 已修

- `Tweak.xm` 顶部加 `extern "C" void BHLog(NSString *fmt, ...);`（REV7 编译时正是缺这个导致 `undefined symbol: __Z5BHLogP8NSStringz`，已补）。
- `BHDataLog` 内部从 `NSLog` 改为 `BHLog(@"[BHRemove] %@", m)` —— **写进 `Documents/BHOverlay.log`**。
- **自验说明（不谎报）**：本地无真机，**已改走 BHLog，待真机日志确认六行出现**；不写“已出现”。六行分别是：`data hook exists/absent: BDNearbyDataAdapter insertBigMap...`、`setAdmsArray:`、`setOriginUserAdsArray:` 各一行，以及 `SubPageManager p_constructWithModel:` / `insertNewUerListWithModel:` 各一行。

### 1.4 ✅ 低危：我的页诊断假实现 —— 已改成真实现

删掉原来那句静态占位日志，换成**真诊断**（`Tweak.xm`，启动 6 秒后执行）：
1. 从 key window 广度遍历，找 `UICollectionView` 且**子视图里出现过 `BDMine*` / `BDOtherService*` / `BDLiveService*` / `BDHealthService*` / `BDMenHealthCare*` 前缀**的容器；
2. 记 `mine probe: collection=<类名> sections=<n> size=<frame>`；
3. 逐 section 记 `items=<n>`；
4. 用 `collectionViewLayout` 的 `layoutAttributesForSupplementaryViewOfKind:atIndexPath:` 探 header/footer 的 size，记 `mine probe: supp <kind> sec=<n> size=<CGSize>`。

### 1.5 ✅ 结果文件表述

- 9.4 深圳：改标 **“待真机确认”**（不再 ✅）。
- cellForRow 的装法：如实写“类没实现时**跳过不补**（原 REV6 会 `class_addMethod` 一个返回 nil 的实现，本轮已禁止）”。

---

## §2 保留 REV6 已做对的部分

嵌套表 y 归 0（幂等守卫）、遍历无条件重藏、两处心形谓词（位置+父链）、`is_filter_ads` 只读、安装即扫、`reloadData` 为 0、072 未动 —— **均未改动**，`BHRemove.m` / `BHRemoveSweep.m` 的 SHA 与 REV6 一致（`c83ca88f…` / `1a70f643…`）。

---

## §3 验收（代码自验）

| 项 | 结论 |
|---|---|
| 3.1 `orig_table_cellForRow` 0 处 | ✅ grep 0 |
| 3.1 6 个 handler 取 orig 方式一致 | ✅ 全部 `BHOrigIMPForInstance(self, _cmd)` |
| 3.2 聊天 header 带开关 + 可恢复 | ✅ 静态已证实（入口查 `BHSwitchEnabled`） |
| 3.3 探测走 BHLog | ✅ 已改；**待真机确认六行** |
| 3.4 其余 REV6 验收项 | ⚠️ 真机待测 |
| 3.5 tag `074R7-20261207` | ✅ dylib 内 1 处 |

**编译 4 轮**（每一步都真踩了）：
1. `BHKeyNoDatingBanner` / `BHSwitchEnabled` 未声明 → 补 `#import "BHSettings.h"` / `"BHSettingsKeys.h"`；
2. `unused function 'BHAllSocialSwitchesOn'` → 删；
3. `undefined symbol: __Z5BHLogP8NSStringz`（C++ mangled）→ `extern "C"` 声明；
4. 通过，0 error / 2 warning（LLD 对 Theos 旧参数）。

---

## §4 交付

| 项目 | 值 |
|---|---|
| 提交 | `BHRemoveDelegatePatch.m` `5b548fb2`、`Tweak.xm` `08b8fa2a`、`BHOverlay.m` `7ff9f18f` |
| `BHOverlay.m` | 2311 行，SHA-256 前 12 `301efd36ae2c` |
| `BHRemove.m` | 334 行（未动），`c83ca88fbaef` |
| `BHRemoveSweep.m` | 201 行（未动），`1a70f6435d0d` |
| `BHRemoveDelegatePatch.m` | **285 行**，`71e2aaaa60c8` |
| `Tweak.xm` | **912 行**，`dd29d9fbf34a`（+56 行：BHLog 声明、我的页真诊断） |
| `Makefile` | 未变，`48219ca6702b` |
| `Tweak.xm` 原有门控 | `BHSwitchEnabled` 仍 **31 处** |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 57,294 B | `9793c9bf133fe5f195df0f21a80b50bbe1fef5d54b0ccd65438305852f2b04f1` |
| `BluedHush.dylib` | 194,068 B | `80f505672b5cad30e105e0545d509991f7cb2465bc1547898abd231adfeb8d6d` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `21:37`，源码推送完成 `21:41`。构建输入是 `src074r7/` 的 tar，推送是同一份文件；本地与远端 SHA 已逐项核对一致（上表）。

**三件套已归档** TanTa `bluedhush-exchange/builds/`（覆盖 REV6）。

---

## §5 未闭合项（如实）

1. **数据层去广仍未落地**：只做了存在性探测；等真机回传六行日志。
2. **3 个空 plain `UITableViewCell` 未归零**（无稳定判据，不许按类杀）。
3. **我的页页尾空白未归零**：本轮只加了结构诊断（等真机 `mine probe:` 三行/若干行），没归零。
4. **`estimatedHeightForRowAtIndexPath:` 未补**。
5. **SuperCall 未验证**（测试未出现）。
6. **同城活动子视图**：无 dump，未做。
7. **聊天 header 方法存在性未知**：`BDSessionListHeader1` 的 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:` 只有在真机日志出现 `exists` 才证明这段能动。
8. 心形两处仍是位置判定，宿主改 frame 会失效。