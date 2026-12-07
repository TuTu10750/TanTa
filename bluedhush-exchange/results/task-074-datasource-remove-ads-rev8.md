# task-074-datasource-remove-ads-rev8 · 修 REV7 假修

- task_id: 074 REV8 · build tag `074R8-20261207`
- 执行时间：2026-12-07 21:52–22:05 +0800
- 基线：Ai-TuTu `7ff9f18f`（REV7）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`BHRemove.h` `f18835b3` → `BHRemoveDelegatePatch.m` `40b55cbd` → `BHRemoveSweep.m` `4cf49f5f` → `BHOverlay.m` `492a5fbd` → `Tweak.xm` `6ddc4b51` → `BHRemove.m` `0ef61d7f`（最新 `0ef61d7f`）

---

## §1 逐条修法（父侧 §4 要求“修没修、怎么修、代码行”）

### 1.1 ✅ 头号修法：header 的 orig 现在真的存了

**修法（一行）**：`BHRemoveDelegatePatch.m` 的 `BHProbeChatHeader()` 里，在 `Class defCls = BHDefiningClass(c, sel);` 之后、替换实现之前，加：

```objc
BHStoreOrig(defCls, sel, cur);   // ← 新加，第 268 行
if (defCls == c) method_setImplementation(m, specs[i].imp);
else             class_addMethod(c, sel, specs[i].imp, types ?: specs[i].types);
```

**三条分支现在分别走哪（代码行）**：

| 情况 | 走向 | 代码行 |
|---|---|---|
| 开关关（`!BHSwitchEnabled(BHKeyNoDatingBanner)`） | `return o ? ((CGFloat(*)(id,SEL))o)(self,_cmd) : 0.0;` —— **走 orig** | `BHRemoveDelegatePatch.m` `bh_chatHeaderHeight` 里 `if (!BHSwitchEnabled...)` 分支 |
| 开关开 + 内容未清（`!BHChatHeaderContentEmpty()`） | 同上 —— **走 orig** | 该函数 `if (BHChatHeaderContentEmpty()) return 0.0;` 之后的 `return o ? ...` |
| 开关开 + 内容全清 | `return 0.0;` | 同上 `BHChatHeaderContentEmpty()` 返回 YES 时提前 return |

- `BHOrigIMPForInstance(self, _cmd)` 现在在 `bh_chatHeaderHeight` / `bh_chatHeaderHeightWithTip` 两个 handler 的**首行**调用（`BHRemoveDelegatePatch.m` 第 225/236 行附近），因 orig 已存进 `gBHOrigIMPs`，能沿父类链查到。
- 自验：`grep BHStoreOrig` 现在在 `BHProbeChatHeader` 函数体内有 1 处（第 268 行），其它三处是定义（58）、addMissing 存 NULL（153）、BHPatchClass（167）。

### 1.2 ✅ 我的页诊断：改为“每 2 秒重试、命中即停”，判定放宽

**REV7 死因**：诊断嵌在 `%ctor` 的 1.0s + 再套 6.0s 定时器里，只在 dylib 加载后约 7 秒跑一次；App 启动落在身边页，那时几乎不可能已经在“我的”页。

**本轮做法**（`BHRemoveSweep.m` 末尾新增独立实现）：

- `BHRemoveSweepRunMineProbe()`：广度遍历 key window，找**类名或祖先链含 `BDMine`** 的 `UICollectionView`（**判定放宽**：不再要求里面已经有 `BDMine*` cell 子视图）；
- 命中后记 `mine probe: collection=<类名> sections=<n> frame=<rect>`，逐 section 记 `items=<n>`，再用 `layoutAttributesForSupplementaryViewOfKind:atIndexPath:` 探 header/footer 的 size，记 `mine probe: supp=<kind> sec=<n> size=<w>x<h>`；置 `gBHMineProbeDone = YES` 并停掉定时器；
- `BHRemoveSweepStartMineProbe()`：`NSTimer` **每 2 秒**重试，**命中即停**；**30 秒（15 次）后仍没命中就自己停**并记一行 `gave up after 30s`——有界，不是无穷定时器；
- `install` 里启动这个重试（`BHRemoveSweep.m` 第 113 行），并且在 `sweepNow` 结尾每次扫描时顺带试一次（每次切页/新视图加入都会走到，命中即停）。

### 1.3 ✅ 旧 tag 文案：改成读 `kBHBuildTag`（不是写死新值）

- `BHOverlay.m` 新增 `NSString *BHCurrentBuildTag(void) { return kBHBuildTag; }`（紧跟 `kBHBuildTag` 定义之后）；
- `BHRemove.h` 声明 `NSString *BHCurrentBuildTag(void);`
- 三处安装日志改成 `(%@)` + `BHCurrentBuildTag()`：`BHRemove.m` 第 101 行、`BHRemoveSweep.m` 第 114 行、`BHRemoveDelegatePatch.m` 第 293 行。
- **全仓库 grep `074R6`：0 处**（`Tweak.xm` 里那条注释也一并改成 074R8；`kBHBuildTag` 历史值已改为 `074R8-20261207`）。

### 1.4 ✅ `p_updateHeaderHeight` 加回探测

在 `BHProbeChatHeader()` 的 specs 之前加了一段独立探测，只记日志、不 patch：

```objc
SEL s3 = NSSelectorFromString(@"p_updateHeaderHeight");
Method m3 = class_getInstanceMethod(c, s3);
BHLog(@"[BHRemove] chat header method p_updateHeaderHeight: %@ (probe only)", m3 ? @"exists" : @"absent");
```

---

## §2 保留 REV7 已做对的部分

致命 nil-cell 修复（`orig_table_cellForRow` 仍 0 处、handler 走 `BHOrigIMPForInstance`、未实现跳过不补）、探测走 BHLog、嵌套表 y 归 0、遍历无条件重藏、两处心形谓词、`is_filter_ads` 只读、安装即扫、`reloadData` 0 次、072 未动 —— `BHRemove.m` 除 tag 文案外一字未动（SHA 从 `c83ca88f` 变到 `b62963bd` 只因为那一行文案）。

---

## §3 验收

| 项 | 结论 |
|---|---|
| 3.1 `BHStoreOrig` 在 `BHProbeChatHeader` 内出现 | ✅ 第 268 行 |
| 3.1 三条分支分别走 orig / orig / 0.0 | ✅ 见 §1.1 表 |
| 3.2 聊天 header 开关恢复 | ⚠️ 真机待测（依赖 `BDSessionListHeader1` 存在） |
| 3.3 我的页诊断 | ⚠️ 真机待测；代码层面已保证“每 2s 重试，命中即停，30s 放弃” |
| 3.4 全仓 `074R6` = 0；`p_updateHeaderHeight` 有探测 | ✅ 两条都做了 |
| 3.5 其余 REV7 验收 | ⚠️ 真机待测 |
| 3.6 tag `074R8-20261207` | ✅ dylib 内可查 |

**编译 4 轮**（每一步都是真错误，逐条记）：
1. `BHRemoveSweepStartMineProbe` 未声明（前向调用）→ 加 `static` 前向声明；
2. **重复定义**：我先把诊断段插在 `walk:` 之后，又把原 REV7 的尾部段补了回来，形成重复定义 → 删掉重复的尾部段；
3. `BHRemoveSweepStartMineProbe` 声明在文件头、定义在文件尾仍有 internal linkage 问题 → 把整段诊断实现**移到文件尾独立段**，声明保留在头；
4. 通过，0 error / 2 warning（LLD 对 Theos 旧参数）。

---

## §4 交付

| 项目 | 值 |
|---|---|
| 提交 | `f18835b3` / `40b55cbd` / `4cf49f5f` / `492a5fbd` / `6ddc4b51` / `0ef61d7f`（最新） |
| `BHRemoveDelegatePatch.m` | 294 行，SHA-256 前 12 `83a5ffb36ce7` |
| `BHRemoveSweep.m` | 281 行，`64413b328eff` |
| `BHRemove.m` | 334 行，`b62963bd3ca0` |
| `BHOverlay.m` | 2314 行，`dbde9541d3f5` |
| `BHRemove.h` | 32 行，`97ac9c7ce27c` |
| `Tweak.xm` | 912 行，`7ac0901d340b`（仅注释 tag 一行变化） |
| `Makefile` | 未变，`48219ca6702b` |
| `Tweak.xm` 原有门控 | `BHSwitchEnabled` 仍 **31 处** |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 58,690 B | `e1bbfd4c2f0599ccb50776d0e6d62a2da061738126f6947116f38f0027313697` |
| `BluedHush.dylib` | 194,444 B | `72eb7709d6c96a688cfbe1b818e6253a51b6cd5b891c37d146f9a8af4f31886c` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `22:00`，源码推送完成 `22:04`。构建输入是 `src074r8/` 的 tar，推送是同一份文件；本地与远端 SHA 已逐项核对（上表）。

---

## §5 未闭合项（如实）

1. **数据层去广仍未落地**：只做了存在性探测，等真机回传六行 `data hook` 日志。
2. **3 个空 plain `UITableViewCell` 未归零**（无稳定判据）。
3. **我的页页尾空白未归零**：本轮加了诊断（等真机 `mine probe:` 行），归零待下一轮按结构结果做。
4. **`estimatedHeightForRowAtIndexPath:` 未补**。
5. **SuperCall 未验证**（测试未出现）。
6. **同城活动子视图**：无 dump，未做。
7. **聊天 header 方法存在性未知**：`BDSessionListHeader1` 的两个方法是否在 7.50.3 真实存在，等真机日志 `chat header method ...: exists/absent` 才能确定这段是否能动。
8. 心形两处仍是位置判定，宿主改 frame 会失效。