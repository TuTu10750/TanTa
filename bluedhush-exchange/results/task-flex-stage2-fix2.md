# FLEX Stage 2 第二轮修复结果（S2F2，REV22 重编）

- task_id: FLEX Stage 2 修复第 2 轮 · build tag `074R22-20261209`
- 代码基线：rev22 `4f2d79d`（`BHFlex.m` 465 行）；main 同步基线：`8253183e`（19:41 删探针死文件后）
- 代码：Ai-TuTu 分支 **`rev22`** 提交 **`f22777a`**（父 **`4f2d79d`**，API **2026-12-09 20:02:43 CST**）；main 正常合并 `90bd1f9`（**2 父提交**，20:03:58 CST）
- 新三件套：deb **598,336 B** `3e50937f…`；dylib **313,628 B** `92c2ed6c…`；plist 76 B `8c97ffce…`
- **状态：候选 C 已进代码并重编；真机结果待 Arue（本次不写真机已验）**

---

## §0 结论先行

1. **根因确认**：`dladdr()` 拼出的“同目录”是真机上 `BluedHush.dylib` 被注入的位置 `Blued.app/Frameworks/`，不是 deb 的落盘处 `…/DynamicLibraries/`。S2 任务书“deb 里同目录 = 加载时同目录”的假设是错的。
2. **修法（唯一代码改动）**：`BHFlex.m` 加候选 C `/var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`，尝试顺序改为 **A → C → B**；每条候选各自 `dlopen try` + `ok`/`fail <dlerror 原文>`。
3. 相对 `4f2d79d` 的 diff：**只有 `BHFlex.m` +6 行**（一个路径函数 4 行 + 一处调用 1 行 + 1 行注释）；谓词块、修法 A/B、汉化、网络监听、默认关、零加载全部原样。
4. 主包其余一切不变：`libFLEX.dylib` 未重编（包内 `ba7db9da…`）、7 份 LICENSE、filter 双 bundle、thin arm64、对 FLEX 无动态依赖。
5. 三条实测值见 §2（§1.3 铁律），其中「真机上 libFLEX 是否存在于候选 C 路径」只能由真机 dlopen 结果回答，本文件标「待真机」。

---

## §1 候选 C（唯一代码修法）

### 1.1 代码

```objc
// 候选 C（S2F2 新增）：deb 实际落盘处（DynamicLibraries）
static NSString *BHFTJBPath(void) {
    return @"/var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib";
}
```

`BHFTShow` 里的顺序改为：

```objc
pA = BHFTNeighborPath();          // A：dladdr() 同目录（真机 = Blued.app/Frameworks/）
if (pA) { if (BHFTTryDlopen(pA)) gFTLoaded = YES; }
if (!gFTLoaded) { if (BHFTTryDlopen(BHFTJBPath())) gFTLoaded = YES; }      // C：deb 落盘处
if (!gFTLoaded) { if (BHFTTryDlopen(BHFTLegacyPath())) gFTLoaded = YES; }  // B：FLEXLoader 老路
```

每条候选在 `BHFTTryDlopen`（`BHFlex.m:206` 区）里先记 `dlopen try <路径>`，成功记 `dlopen ok <handle>`，失败记 `dlopen fail <dlerror() 原文>`（原文一字不改）。

- `BHFlex.m` 行号（实测）：候选 C 定义 `:229-232`，调用 `:247`；谓词块仍在 `:254-268` 区不变（`setSkippedViewPredicate` 源码 1 处）。
- `git diff --stat 4f2d79d f22777a -- projects/bluedhush/BHFlex.m` → **6 insertions，0 deletions**；其余文件 0 改动。

### 1.2 二进制核对

- `strings -a BluedHush.dylib`：
  - `var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib` → 1
  - `FLEXLoader/libFLEX.dylib` → 1
  - `libFLEX.dylib`（三处路径合计）→ 3
  - `setSkippedViewPredicate:` → 1（谓词未被改坏）
  - `074R22-20261209` → 1
- 包内 `libFLEX.dylib` 实测 SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`；7 份 LICENSE 齐。

---

## §2 §1.3 三项实测值（铁律，缺一不可）

| # | 项 | 实测值 | 依据 |
|---|---|---|---|
| 1 | tweak dylib（`BluedHush.dylib`）的 `dladdr()` 实际落点 | **`/private/var/containers/Bundle/Application/3C8D9B4B-1785-4516-9C7A-D66297AFDE6F/Blued.app/Frameworks/`**（即 `Blued.app/Frameworks/libFLEX.dylib` 是候选 A 拼出的路径） | 真机日志 `BHFlexTest-10152c57.log` 第 539–655 行的 `dlopen try …/Blued.app/Frameworks/libFLEX.dylib`（19:51:56 起 19 次） |
| 2 | `libFLEX.dylib` 的实际落盘路径 | **deb 内：`var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`**（实测存在，1,571,988 B / `ba7db9da…`）。**真机上该路径是否存在：待真机**——候选 C 的 `dlopen` 结果就是判据（本轮无法离机实测） | deb 解包实测（`tar -xOf` + `sha256sum`）；真机侧标「待真机」 |
| 3 | 签名方式 | **沙箱包内两个 dylib 均无 `LC_CODE_SIGNATURE`**（`llvm-objdump --macho --private-headers` 实测 0 个签名段）→ Theos 打包不签名；**真机签名由 Arue 的自签安装流程统一处理**。本次失败停在 `no such file`，签名校验**未执行**，故「真机实际签名方式」= 未观测（不猜） | 包内 dylib 头部实测 + 真机日志失败原因 |

---

## §3 沙箱验收

- 编译：**20:02:13** 结束，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64`；包内 `BluedHush.dylib`（313,628 B）+ `BluedHush.plist` + `libFLEX.dylib`（`ba7db9da…`）+ 7 份 LICENSE；filter `com.danlan.xiaolan` + `com.bluecity.blued` 原样；dylib 对 `FLEX.dylib` 动态依赖 0。
- 回归：`git diff 4f2d79d f22777a -- projects/bluedhush` 只有 `BHFlex.m`；`BHRemove*.m`、`BHRev14Soulmate.m`、`Tweak.xm` 相对 `c3851e2` 仍逐字节一致（12 组 hook、白块三态、20/20 replacement、29/29 guard 不变）；卡片行四关键词 0 命中。
- main 同步：合并提交 `90bd1f9` **2 父提交**（`782520b` + `18091f4`），非树替换；main HEAD 上 `BHProbeP1.h/.m` **不存在**（实测 0），`.theos/` 里 2 个 `BHProbeP1.m.*` 构建残留仍在（按铁律未删）。
- 未覆盖项：`builds-flex/libFLEX.dylib`（`ba7db9da…`）、`builds-flex/stage1/*` 未变；`builds/` 与 `builds-flex/stage2/` 被新三件套覆盖（覆盖前 deb `4ed57119…`、dylib `d8218bf2…`、plist `8c97ffce…`）。

## §4 交付（五句话）

1. **主插件代码提交**：Ai-TuTu `rev22` **`f22777a`**（父 `4f2d79d`，API **2026-12-09 20:02:43 CST**）；main 合并 `90bd1f9`（2 父，20:03:58 CST）。本轮 diff = `BHFlex.m` +6 行。
2. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，`ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（未重编，包内一致）。
3. **沙箱新三件套**：deb **598,336 B** `3e50937f444c53a36317657a9929753c07743d20bfd33fe5fea96967ba3874ce`；dylib **313,628 B** `92c2ed6c45aa7b404fb37ffa2168f837c098511de384ffd7eb985daff0f338a6`；plist 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`。
4. **TanTa `builds/` 归档**：三项 SHA 与第 3 条**逐项一致**（覆盖上一轮 REV22）。
5. **`builds-flex/stage2/` 镜像**：三项同样一致；构建日志 `results/task-flex-stage2-fix2-build.log`（SHA `2af982374cbaceb68e8b405a96e719fb67d15f0ad0b17ac3c5acbdf4785e97a8`，含 `EXIT=0`）。

## §5 真机步骤（沿用十步，重点第 6 步看三条候选）

1. 装新 REV22（覆盖安装；`FLEXTest` 测试包若还在就先卸）。
2. 杀进程重进 →「增强」→「轨迹」「调试」，**调试必须关**；`BHOverlay.log` 首行 `074R22-20261209`。
3. 身边页无 FLEX 球；`BHFlexTest.log` 无 `dlopen` 行。
4. 开「调试」→ 球出现（`ball created level=2001`）。
5. 关「调试」→ 球消失。
6. 再开 → 点球，日志应依次出现：
   - `dlopen try /private/var/containers/.../Blued.app/Frameworks/libFLEX.dylib` → 大概率仍 `no such file`
   - **`dlopen try /var/jb/Library/MobileSubstrate/DynamicLibraries/libFLEX.dylib`** → 期望 `dlopen ok`
   - `dlopen try /Library/Application Support/FLEXLoader/libFLEX.dylib` → 仅在前两条都失败时才会出现
   - 之后必须有 `FLEXManager got` / `networkObserverEnabled=0` / `fixA effective=1` / `skippedViewPredicate set (BH* excluded)`
   - **若候选 C 的失败是签名类错误（AMFI / code signature）而不是 `no such file`：停下，把三条 `dlerror()` 原文发回，按 §1.2 不许自行改安装流程或换加载手段。**
7. 菜单中文、视图层级“视图层级树/筛选”、点选 header 选中 `BDNearbyHeaderView {(0,0),(440,277)}` 且**面板球/取证球点不中**。
8. 开关 3 次无闪退；下拉刷新正常；「轨迹」可开合。
9. 取证球 dump：header 仍 **277**（109+101+67）。
10. 发回 `BHFlexTest.log` + `BHOverlay.log`（启动起完整）+ 截图与 dump；出问题重装 REV20（`~/workspace/your_files/`）并附 `.ips`（没有写“未提供”）。

## §6 未闭合

1. 候选 C 真机是否可 dlopen（含签名是否放行）——**待真机**；若签名失败按 §1.2 停手报父侧，备选修法 B（把 libFLEX 与主 dylib 一起注进 `Frameworks/`）不在本轮范围。
2. **Stage 1 时 `libFLEX.dylib` 是怎么进 `Blued.app/Frameworks/` 的**：现有证据未记录（是安装工具自动注入还是手动拷贝，不知道）——结果文件如实写「未记录」，不猜；不弄清就无法保证重装 App 后不掉。
3. Stage 2 判定仍待真机十步证据；白块仍是 277（REV21 修法 shelve 中，本轮不碰）。
4. `.theos/` 里 2 个 `BHProbeP1.m.*` 构建残留仍在 main 树（源码文件已 404，未删）。
5. S1L2 的 3 条 transient 串仍未补；Stage 3/4 未开始。

## §7 TanTa 推送提交

- 首次推送：**`263849d`**（TanTa `main`，GitHub API **2026-12-09 20:04:53 CST**（UTC 12:04:53）；含结果、构建日志、`builds/` 与 `builds-flex/stage2/` 新三件套）
- 回填：`__PUSH2__`（内容：本段推送信息）