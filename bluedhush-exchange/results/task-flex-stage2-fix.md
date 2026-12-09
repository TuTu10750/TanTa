# FLEX Stage 2 修复结果（S2F1，REV22 重编）

- task_id: FLEX Stage 2 修复 · build tag `074R22-20261209`
- 基线：主插件 REV20 `c3851e2`；FLEX `63a6f58`；`libFLEX.dylib` 1,571,988 B `ba7db9da…`（未重编）
- 代码：Ai-TuTu 分支 **`rev22`** 提交 **`4f2d79d`**（父提交 **`c3851e2`**，GitHub API **2026-12-09 18:51:28 CST**）；main 同步提交 `7d04f8b`（18:51:44 CST）
- 新三件套：deb **598,140 B** `4ed57119…`；dylib **313,628 B** `d8218bf2…`；plist 76 B `8c97ffce…`
- **状态：M-1 已闭合（源码↔二进制一致）；Stage 2 通过/不通过仍待真机十步证据**

---

## §0 结论先行

1. **M-1 根因**：上一轮交付的**二进制是对的**（含谓词），但**提交的源码里没有**这处调用——构建时用的是另一份工作树，提交时漏掉了谓词块。本轮把 `<BHFlex.m>` 的谓词块补回源码（`BHFlex.m:254-268`），重编后**源码与二进制重新对齐**。
2. **重编出的 dylib 与上一轮逐字节相同**（`d8218bf2…`，313,628 B）——正好反证“二进制本来就是对的、缺的只是源码那一份”。deb 因打包时间戳不同而变（`4ed57119…`，598,140 B）。
3. 三点复核全过：源码 `setSkippedViewPredicate` **1 处**；二进制 `setSkippedViewPredicate:` 选择器 1 次、两条日志串合计 2 次（与上一轮一致）；新 SHA 已记。
4. 上一轮验证通过的部分**零改动**：默认关、零加载、12 组 hook、白块、修法 A/B、汉化、网络监听强制关全部原样（本轮代码 diff 只有 `BHFlex.m` 的这 16 行）。
5. L-1～L-6 已按验收报告逐条修正（本轮只改说明文字，不动代码）。

---

## §1 M-1：谓词调用补进源码

### 1.1 补在哪、补了几处

`BHFlex.m:254-268`（`BHFTShow` 内，dlopen 成功、取到 `FLEXManager` 之后，**第一次 show 之前**）：

```objc
    static BOOL gFTSkippedSet = NO;
    if (!gFTSkippedSet) {
        SEL skipSel = NSSelectorFromString(@"setSkippedViewPredicate:");
        if ([fm respondsToSelector:skipSel]) {
            BOOL (^pred)(UIView *) = ^BOOL(UIView *v) {
                return [NSStringFromClass([v class]) hasPrefix:@"BH"];
            };
            ((void (*)(id, SEL, id))objc_msgSend)((id)fm, skipSel, pred);
            gFTSkippedSet = YES;
            BHFTLog(@"[BHFlexTest] skippedViewPredicate set (BH* excluded)");
        } else {
            BHFTLog(@"[BHFlexTest] skippedViewPredicate absent");
        }
    }
```

- 只调一次（静态 `gFTSkippedSet`），谓词 = 类名以 `BH` 开头即跳过（我们的面板球/取证球/FLEX 球窗口）。
- 调不到记 `skippedViewPredicate absent`；调到记 `skippedViewPredicate set (BH* excluded)` —— 与二进制日志口径完全一致。
- `BHFlex.m` 现 **465 行**，SHA-256 `d230844f660bab2538fae08d57969fef025091c03ab43bb7f73a3f06408985de`。

### 1.2 本轮代码 diff（相对上一轮 `eae7425`）

只有 `BHFlex.m` 一个文件、+16 行（谓词块），其余 18 个文件 0 改动。构建产物（`.theos/`、`rootless/`）与构建日志均**不进本次提交**。

---

## §2 重编后三点复核（M-1 闭合条件）

| 复核项 | 实测 | 结论 |
|---|---|---|
| 源码里 `setSkippedViewPredicate` 出现次数 | `grep -c` = **1** | ✅ |
| 二进制 `setSkippedViewPredicate:` 选择器串 | `strings -a | grep -c` = **1** | ✅ |
| 二进制两行日志串（`skippedViewPredicate set…` / `…absent`） | `grep -c 'skippedViewPredicate'` = **2** | ✅（与上一轮一致） |
| 三件套 SHA | deb `4ed57119…`（598,140 B）、dylib `d8218bf2…`（313,628 B）、plist `8c97ffce…`（76 B） | ✅ 与上一轮不同/相同均已记录（dylib 相同是因为上一轮二进制本就含谓词） |

---

## §3 低危缺陷（L-1～L-6）

| 项 | 处理 |
|---|---|
| **L-1** 行号差 2 | 已按实测改正：`BHFlexSetEnabled` 现在 **`:444`**（原写 :426）、`BHFlexRestoreIfEnabled` **`:461`**（原写 :443）；全文其它行号逐条重测（`BHFTShow` :237、`BHFTFixGlass` :146、`BHFTCreateBall` :417、谓词块 :254-268） |
| **L-2** main 死文件 | `BHProbeP1.h/.m` **仍在 main 分支**（merge 从 main 历史保留），rev22 分支没有；`Makefile` 未包含、`Tweak.xm` 未 import、二进制 0 次，不进包、无功能影响。**本轮按任务书未删除**，等 Arue 批准后再处理 |
| **L-3** `class_addMethod` 口径 | 限定范围：`BHFlex.m` 内 **0 处**；`BHRemoveDelegatePatch.m` 的 **5 处**是 REV20 已有机制（本次零改动），不是新增 swizzle |
| **L-4** `6e06d78` 描述 | 更正：它是**单父提交**（父 `60f3c32`）的**树替换式**提交，不是 merge；message “bluedhush tree takes rev22” 措辞不准确（main 仍保留 `BHProbeP1.h/.m`）。源码内容已逐文件比对一致 |
| **L-5** 修法 B 分支 | 写清：**只做 blur 替换**（`ev.effect = [UIBlurEffect effectWithStyle:UIBlurEffectStyleSystemMaterial]`），**不走** “effect=nil + 不透明底色” 那条分支；代码与 flextest 完全一致 |
| **L-6** 日志里 `error:` | 那一处是 **Makefile 回显模板第 65 行**（`Error: File $i does not exist.`，用于缺文件时的错误提示），不是真实编译错误；真实构建 `error:` 0 行、`EXIT=0` |

---

## §4 沙箱验收

- 编译：**18:49:25** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`；包内 `BluedHush.dylib` + `BluedHush.plist` + `libFLEX.dylib`（`ba7db9da…`）+ 7 份 LICENSE；filter 双 bundle 原样；dylib 对 `FLEX.dylib` 动态依赖 **0**。
- 回归：`git diff c3851e2 4f2d79d -- BHRemove.m BHRemoveDelegatePatch.m BHRemoveSweep.m BHRev14Soulmate.m Tweak.xm` **为空** → 12 组 hook、白块三态、replacement 20/20、guard 29/29 天然不变；卡片行四关键词全仓 0。
- 未覆盖项：`builds-flex/stage1/*`、`builds-flex/libFLEX.dylib`（`ba7db9da…`）未变；`builds/` 与 `builds-flex/stage2/` 被本轮新三件套覆盖（覆盖前 deb `604345eb…`、dylib `d8218bf2…`、plist `8c97ffce…`，已记录）。

## §5 交付（五句话）

1. **主插件代码提交**：Ai-TuTu `rev22` **`4f2d79d`**（父 `c3851e2`，API 2026-12-09 18:51:28 CST）；main 同步 `7d04f8b`（18:51:44 CST）。本轮 diff = `BHFlex.m` +16 行。
2. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，`ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（包内一致）。
3. **沙箱新三件套**：deb **598,140 B** `4ed571199f882ffc3373a648a2baf537182e37a50dec67b144fa5cf0ee04f11f`；dylib **313,628 B** `d8218bf2de24eed1bb74296afdca695f497acd1e40d18c61cb17c61f83465742`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
4. **TanTa `builds/` 归档**：三项 SHA 与第 3 条**逐项一致**（覆盖旧 REV22）。
5. **`builds-flex/stage2/` 镜像**：三项同样逐项一致；构建日志 `results/task-flex-stage2-fix-build.log`（SHA `d89d53650b4018e0dd0e293e1404d49bbbb5f732f3425e3a9c1b182a5c2cc8b7`，含 `EXIT=0`）。

## §6 真机步骤（沿用 Stage 2 十步，重点看谓词）

1. 卸 `FLEXTest` 1.0.0-4 → 覆盖安装 REV22 新三件套。
2. 杀进程重进 →「增强」应见「轨迹」「调试」，**调试必须关**。证据：截图 + `BHOverlay.log` 首行 `074R22-20261209`。
3. 身边页**不应有 FLEX 球**，`BHFlexTest.log` 无 `dlopen`。
4. 开「调试」→ 球出现（`ball created level=2001`）。
5. 关「调试」→ 球消失。
6. 再开 → 点球 → 工具条全宽中文；日志须有 `dlopen ok` / `FLEXManager got` / `networkObserverEnabled=0` / `fixA effective=1` / **`skippedViewPredicate set (BH* excluded)`**。
7. 菜单中文、视图层级“视图层级树/筛选”、点选 header 选中 `BDNearbyHeaderView {(0,0),(440,277)}`，**且面板球/取证球不会被选中**。证据：三张截图。
8. 开关 3 次无闪退；下拉刷新正常；「轨迹」可开合。
9. 取证球 dump：header 仍 **277**（109+101+67），头像顶 ≈287pt。变了即污染。
10. 发回两个日志（启动起完整）+ 2–9 步截图与 dump；出问题重装 REV20（`~/workspace/your_files/`）并附 `.ips`（没有写“未提供”）。

## §7 未闭合

1. Stage 2 判定仍待真机十步证据。
2. L-2 死文件（main 的 `BHProbeP1.h/.m`）等 Arue 批准后再删。
3. Stage 3 / Stage 4 未开始；P-1 补测仍未做。
4. S1L2 的 3 条 transient 串仍在未翻清单，本轮不动词典。

## §8 TanTa 推送提交

- 首次推送：**`d8208d2`**（TanTa `main`，GitHub API **2026-12-09 18:52:25 CST**（UTC 10:52:25）；含结果、构建日志、`builds/` 与 `builds-flex/stage2/` 新三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）