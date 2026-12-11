# rev28-1-fix3-probe — REV28-1 探针小修正轮（REV28-1-FIX3）

- task_revision: `REV28-1-FIX3`　build tag: `074R28A1F3`（boot 行 `build=074R28A1F3`）
- 性质：**只修 FIX2 验收的新 medium 一处**（`main_image` 悬垂栈指针），其余全部不动。零修法、零修法落点、零行为修改。
- 执行时间：2026-12-11 18:20–18:26 CST（Altare 沙箱）

## §0 基线与二进制身份复核

| 项 | 值 | 核对 |
|---|---|---|
| 代码基线 | Ai-TuTu `origin/main` 实际 HEAD **`30c1d2f568eb454190ac0e3ec751164e3f8158eb`** | **与任务书一致 ✓（未停机）** |
| 工作树 | `/root/clean28f3`（`git worktree add -f origin/main`） | 干净检出 |
| 宿主二进制 | 161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`；7.50.3 / arm64 / cryptid=0 / UUID `5011EF41-3065-3A51-9104-C30C54190D58` | ✓ |

## §1 修正：消除 `main_image` 悬垂栈指针

### 1.1 用的改法（三选一 → **①**）

**改法①：路径拷贝进 `static` 缓冲。**
- 新增文件级 `static char gF1MainImagePath[1024] = {0};`（进程常驻，生命周期 = 进程生命周期）。
- `P2F1MainImageSlide()` 用 `memcpy + 显式 '\0'` 把 `_dyld_get_image_name(0)` 拷进该 `static` 缓冲；`pathOut` 指向 `gF1MainImagePath`。
- 原 `char mainPath[1024] = {0};`（函数内局部数组）**已删除**；`(void)len;` 一行一并删除（`len` 不再需要）。
- `main_image=` 指向的现在是常驻缓冲，**不是**已销毁的栈帧；`strstr(gF1MainImagePath, "Blued")` 的主镜像确认逻辑不变。
- 另说明：也可直接返回 dyld 持有的 `_dyld_get_image_name(0)` 原指针，但本轮选了 `static` 缓冲——**理由**：`_dyld_get_image_name` 的返回值文档不保证在 dyld 状态变化后仍有效，拷贝一份进程常驻副本更保守，且不改变"路径含 Blued"这一判断的输入。

### 1.2 日志字段（不变）

`main_image=` 字段名、位置与原文语义不变；其余同行字段（`resolved_imp`、`slide`、`slide_ok`、`norm_addr`、`norm_ok`、`static_imp_match`）字段名与计算**一字未动**。

### 1.3 自查

**(1) grep 探针源码：无「return 局部数组 / `&` 局部变量 / 出参指向局部变量」模式**

```
$ grep -n "pathOut\|mainPath\|return .*\[\|&[a-zA-Z]*Path" BHProbeRev28F1.m
44: // 改法①：把主镜像路径拷进 static 缓冲（进程常驻），pathOut 指向它；缓冲生命周期 = 进程生命周期。
47: static BOOL P2F1MainImageSlide(uintptr_t *slideOut, const char **pathOut) {
49:     if (pathOut) *pathOut = "(none)";
58:     if (pathOut) *pathOut = gF1MainImagePath[0] ? gF1MainImagePath : "(index0)";

$ grep -n "char mainPath" BHProbeRev28F1.m
（无输出 —— 局部数组已删除）
```

- 唯一两处对 `*pathOut` 的赋值分别指向：字符串字面量 `"(none)"`、`"(index0)"`（静态存储），以及 `gF1MainImagePath`（**static 缓冲**）。**没有任何一处指向局部变量或局部数组**。
- 无 `return &局部`、无 `return 局部数组`。

**(2) 改动 diff 原文（相对基线 `30c1d2f5`，逐文件）**

`projects/bluedhush/BHProbeRev28F1.m`：

```diff
@@ 文件头
-//  BHProbeRev28F1.m — REV28-1-FIX2（build 074R28A1F2）
+//  BHProbeRev28F1.m — REV28-1-FIX2（build 074R28A1F3）

@@ P2F1MainImageSlide
+// REV28A1F3（新 M1）：消除悬垂栈指针 —— 路径不再存局部数组。
+// 改法①：把主镜像路径拷进 static 缓冲（进程常驻），pathOut 指向它；缓冲生命周期 = 进程生命周期。
+static char gF1MainImagePath[1024] = {0};
+
 static BOOL P2F1MainImageSlide(uintptr_t *slideOut, const char **pathOut) {
     if (slideOut) *slideOut = 0;
     if (pathOut) *pathOut = "(none)";
-    char mainPath[1024] = {0};
-    uint32_t len = sizeof(mainPath);
-    if (_dyld_get_image_name(0) && _dyld_get_image_header(0)) {
-        const char *p0 = _dyld_get_image_name(0);
-        if (p0) {
-            strncpy(mainPath, p0, sizeof(mainPath) - 1);
-        }
+    const char *p0 = _dyld_get_image_name(0);
+    if (p0 && _dyld_get_image_header(0)) {
+        size_t n = strlen(p0);
+        if (n >= sizeof(gF1MainImagePath)) n = sizeof(gF1MainImagePath) - 1;
+        memcpy(gF1MainImagePath, p0, n);
+        gF1MainImagePath[n] = '\0';
         uintptr_t sl = (uintptr_t)_dyld_get_image_vmaddr_slide(0);
         if (slideOut) *slideOut = sl;
-        if (pathOut) *pathOut = mainPath[0] ? mainPath : "(index0)";
-        return (strstr(mainPath, "Blued") != NULL) ? YES : NO;   // 主镜像是否确实是 Blued
+        if (pathOut) *pathOut = gF1MainImagePath[0] ? gF1MainImagePath : "(index0)";
+        return (strstr(gF1MainImagePath, "Blued") != NULL) ? YES : NO;   // 主镜像是否确实是 Blued
     }
-    (void)len;
     return NO;
 }

@@ 安装 begin / end（仅 tag 字串）
-    BHLog(@"[BHProbeR28] probe install begin build=074R28A1F2 subVC=%@ hdr=%@", …
+    BHLog(@"[BHProbeR28] probe install begin build=074R28A1F3 subVC=%@ hdr=%@", …
-    BHLog(@"[BHProbeR28] probe install end build=074R28A1F2 active={R28.SYNC, R28.SETHEIGHT}");
+    BHLog(@"[BHProbeR28] probe install end build=074R28A1F3 active={R28.SYNC, R28.SETHEIGHT}");
```

其它改动文件（仅 tag 字串替换，逻辑零改动）：`BHProbeRev28F1.h`（头注释 tag）、`BHProbeRev26M.m`（inactive 行 tag）、`BHProbeRev27P1B.m`（inactive 行 tag）、`BHOverlay.m`（`kBHBuildTag`）。

**(3) `BHLog` 格式串与参数逐项匹配**

- `P2F1MainImageSlide()` 内**没有** `BHLog` 调用（只有出参赋值与 `return`）。
- 调用方的两处 `BHLog`（`install %@` 与 `probe SETHEIGHT resolve …`）格式串**未改动**；唯一变化的实参是 `mp`（`const char *`）→ 仍走 `[NSString stringWithUTF8String:mp]`；`mp` 现在指向 `static` 缓冲，**非空时一定以 `'\0'` 结尾**（`memcpy` 后显式写入 `'\0'`），因此 `stringWithUTF8String:` 不会越界读。
- `%llx` 三个实参均 `(unsigned long long)` 强转，`%p` 实参 `(void *)`，`%s` 实参为 `enc`（`const char *`），与格式串逐项一致（编译 0 error / 0 format 警告）。

## §2 其余全部保持 FIX2 现状（核对）

| 项 | 状态 |
|---|---|
| 2.1 slide 归一化（`_dyld_get_image_vmaddr_slide(0)`、`norm_addr=imp−slide`、与 `0x10192cfac` 比对、确认不了记 `norm_ok=0` 不兜底、FIX1 旧字段作废注明） | **未动** |
| 2.2 active 清单 12 处（P1 5 + Bundle 5 + SYNC/SETHEIGHT 2）；无「只有两处」表述；`initWithCoder:` 点名披露 | **保持**；本轮 `BHProbeP1.m` / `BHProbeBundle.m` diff **为空** |
| 2.3 `setHeight:` 装 `BDNearbyHeaderView`（解析+编码门禁、`class_addMethod`、严禁通用类/继承 Method） | **未动** |
| 2.4 insideChain 窗口（最外层 exit 清零、pthread TLS、窗口外 `seq=0`/`insideChain=0`）；synchronize 安装 `R28.SYNC` | **未动** |
| 2.5 `bd_setFrame:` 停装（`BDSETFRAME` 无数据行属**预期，不是漏采**）；`owner_probe` **未运行**；P1-B `#if 0` 停用、入口只记 inactive、源码保留 | **未动**；inactive 行 tag 已同步 `074R28A1F3` |
| 2.6 冻结文件 diff | **空**（`BHChatLiveFix.m/.h`、`BHFlex.m/.h`、`BHRemove.m/.h`、`BHRemoveDelegatePatch.m`、`BHRemoveSweep.m`、`BHSettings.m/.h`、`BHSettingsKeys.h` 相对 `30c1d2f5` 全部未改） |
| 2.6 新源码 `109` | `BHProbeRev28F1.m` **0 处**；dylib 内 `109` 共 **8 处**，全部为既有 `[BHRemove] y109 …` 诊断串 |
| 2.7 聊天回归 | 只引用唯一表 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`（SHA-256 `bdea0583…d5fc1`）；不复制、不写「本轮未闪」、不写「已完整覆盖」；A1/A2 零调用 = 覆盖缺口口径保留 |

## §3 构建与三件套

| 项 | 值 |
|---|---|
| 构建命令 | `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` —— **额外参数 `MODULESFLAGS=`**：本沙箱 SDK16.5 libc++ 在开 modules 时对 `<mach-o/dyld.h>` 等头报 `unresolved using declaration`，属沙箱既有约束，非代码改动，在此披露 |
| 结果 | **EXIT=0，0 error** |
| deb | 609,474 B，SHA-256 `fda705c9c7f5ef67b1703ee117ce65080ce2829525a4c5bf80c5654855cd6cdc` |
| dylib | 348,360 B，SHA-256 `bef18207124e2ff05da8dd1391b781394de2f3aa3983fbad915f5e5a3012b753` |
| plist | 76 B，SHA-256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

### 3.1 dylib 内 tag 计数（Python 逐字节，避免子串误计）

| 串 | 次数 | 来源 |
|---|---|---|
| `074R28A1F3` | **5** | `kBHBuildTag`、boot 行格式串、`install begin`、`install end`、REV26M inactive 行 |
| `074R28A1F2` | **0** | —（源码内已全部替换） |
| `074R28A1F1` | **0** | — |
| `074R28A1`（**不含 F 后缀的裸串**） | **0** | 逐字节核对：每次命中 `074R28A1` 后第 9 字节均为 `F` |
| `074R27P1B` | **0** | — |
| `074R26M1` | **0** | — |

## §4 推送与提交

| 项 | 值 |
|---|---|
| Ai-TuTu 分支提交 | `rev28f3` → `8fe8d07` |
| 合并 main 前 HEAD | `30c1d2f568eb454190ac0e3ec751164e3f8158eb` |
| 合并 main 后 HEAD | `389ea8ba90e2be0721526e40a7e7677f68200d97` |
| TanTa 推送 commit | `PENDING_TANTA` |

## §5 真机清单（Arue 执行，九步）

1. 覆盖安装三件套；2. 打开 Blued 确认悬浮球；3. 进「身边」等 3 秒；4. 下拉刷新 2 次；5. 进同城等 3 秒；6. 回身边等 3 秒；7. 身边左滑 3 次（每次等 1 秒）；8. 身边 dump 一次；9. 导出完整日志。

**日志查找项**：boot 行 `build=074R28A1F3`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 `cls=BDNearbyHeaderView`；安装行的 `resolved_imp / slide / norm_addr / static_imp_match`；**`main_image=` 原文须为真实主镜像路径**（非乱码、非 `(null)`，应包含 `/Blued.app/Blued`）；`insideChain` 窗口内 1 带 seq、窗口外 0 且 `seq=0`；`BDSETFRAME` 无行属预期；旧 tag `074R27P1B` 行数 0。白块仍 277 属正常；测完不要求重装 REV22。

## §6 自查表

| 检查项 | 结果 |
|---|---|
| 循环外悬垂指针 | 已消除（local array → static buffer） |
| `pathOut` 指向 | 只指向字符串字面量或 `static` 缓冲 |
| `main_image=` 字段名/位置 | 未变 |
| 其他日志字段/计算 | 未变 |
| slide 取得方式 / 主镜像确认 / 归一化 | 未变 |
| active 探针 12 处口径 | 保持（未改动 P1/Bundle 源码） |
| 冻结 11 文件 diff | 空 |
| 新源码 `109` | 0 |
| dylib 旧 tag（F2/F1/裸 A1/P1B/R26M） | 0 / 0 / 0 / 0 / 0 |
| `bd_setFrame:` | 停装，无数据行（预期） |
| `owner_probe` | 未运行 |
| 零修法/零落点/零行为修改 | 是 |

## §7 证据缺口（不写修法落点）

1. 真机 `main_image=` 实际原文（验证悬垂指针已消除、路径可读）。
2. 真机 `resolved_imp / slide / norm_addr / static_imp_match`（`static_imp_match=1` 才证明运行时解析到的就是 `0x10192cfac`）。
3. 三步同周期成组数据（`insideChain=1` 且 `h` 相等的样本组）。