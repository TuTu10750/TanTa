# 任务 076 结果 · 用 7.50.3 IPA dump 出整份类表（成功）

- task_id: 076 class-dump-7.50.3 · tag `076DUMP-20261208`
- 执行：Minis，2026-12-08 23:18–23:35 CST
- 性质：只读 dump（**未改任何代码、未编译、未碰 Ai-TuTu、未碰 LiveContainer、未改 IPA**）
- **结论：成功。14,839 个类 / 281,128 个方法 / 295,967 行，已整份推到 TanTa `tables/objc_meta-7.50.3.txt`。`-setAllSessions:` 的编码拿到了 —— `v24@0:8@16`，返回 `v`（void），REV16 闪退根因证实。**

---

## §1.1 包信息

| 项 | 值 |
|---|---|
| 路径 | `/root/blued7503.ipa` |
| 大小 | **247,569,909 B** |
| SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| `CFBundleShortVersionString` | **7.50.3** ✅ |
| `CFBundleIdentifier` | `com.danlan.xiaolan` |
| `CFBundleExecutable` | `Blued` |
| 宿主二进制 | `Payload/Blued.app/Blued`，**161,699,808 B**，cputype `16777228`（0x100000C = arm64） |
| **cryptid** | **0**（`LC_ENCRYPTION_INFO`，`cryptid=0`）→ **未加密，可直接 dump** ✅ |

解包方式：`unzip` 只取 `Payload/Blued.app/Info.plist` 与 `Payload/Blued.app/Blued` 到 `/root/dump76/`，**IPA 本身未改（只读）**。

---

## §1.2 dump 工具

| 项 | 值 |
|---|---|
| 工具 | **自写 Python ObjC 元数据解析器**（`/root/dump76b.py`，约 130 行） |
| 版本 | 本轮现场编写，Python 3.12 + struct（无第三方依赖在关键路径上） |
| 来源 | 本仓库沙箱内自写；参考 `macholib 1.16.4`（`pip3 install --break-system-packages macholib` 已装，但最终解析器不依赖它） |

**工具链缺口与试过的**（按 §1.2 第 1–2 步）：
- `class-dump` / `class-dump-z` / `jtool2` / `ipsw` / `llvm-objdump` / `llvm-readobj` / `otool` / `objdump` —— **全部 MISSING**
- `apt-get install class-dump` → `E: Unable to locate package class-dump`
- `apt-get install llvm` → 装上了（`llvm 1:18.0`），但 **llvm-objdump / llvm-readobj 命令仍不在 PATH**（只有 `nm` / `objdump`，那俩是 binutils 的，不认 ObjC 元数据）
- `pip3 install macholib` → 成功（1.16.4），但它只解析 Mach-O 头/段，不做 ObjC 类表
- **最终自写解析器**（下面 §1.3 说明结构）

---

## §1.3 表的格式 + 统计

### 格式说明（每行结构）

```
CLASS <类名> : <超类名>                      ← 类声明行
<类名> <方法名> <类型编码>                    ← 实例方法（方法名不带前缀）
<类名> +<方法名> <类型编码>                   ← 类方法（方法名前带 +，无空格）
```

三列：**第 1 列类名 / 第 2 列方法名（类方法带 `+` 前缀）/ 第 3 列类型编码原文**。
类型编码就是 ObjC runtime 的 `method_getTypeEncoding` 原样字符串（如 `v24@0:8@16`）：首字符是返回码，
`24` 是参数区字节数，`@0` = self 在偏移 0，`:8` = _cmd 在偏移 8，`@16` = 第 1 个参数在偏移 16。

**为什么方法名不带 `-` 前缀**：这份二进制的 `__objc_methname` 段里存的是**裸方法名**（`setAllSessions:`），
不是 class-dump 那种已经拼好 `-`/`+` 的形态。类方法是我从 **meta-class 的 baseMethods** 解析出来再用 `+` 标出来的
（实例方法在类的 `baseMethods`，类方法在 `isa` 指向的 meta-class 的 `baseMethods`）——两者分开解析，不会混。

### 3 行原文样例（`BDSessionViewController` 优先）

```
BDSessionViewController searchBar @16@0:8
BDSessionViewController searchTableView @16@0:8
BDSessionViewController cat_refreshSearchBarPlaceholder v16@0:8
```

### 统计（grep 实测）

| 项 | 数字 |
|---|---|
| **类总数** | **14,839**（`grep -c '^CLASS '`） |
| **方法总数** | **281,128**（实例 264,012 + 类 17,116） |
| `BD*` 开头的宿主类 | **3,759** |
| 总行数 | **295,967** |
| 文件大小 | **15,486,647 B**（约 14.8 MB） |

### 11 个关键类（逐个在/不在）

| 类 | 在表里？ |
|---|---|
| `BDSessionViewController` | **在** |
| `BDNewNavigationView` | **在** |
| `BDMineHeaderView3` | **在** |
| `BDMineViewController2` | **在** |
| `BDMineViewController3` | **在** |
| `BDNearbyTopFixView` | **在** |
| `BDNearbyMakeFriendsSubPageController` | **在** |
| `BDSessionCallLiveHeader` | **在** |
| `BDVIPPrivilegeConfigModel` | **在** |
| `BDSessionCell` | **在** |
| `BDMineServiceCollectionCell3` | **在** |

**11/11 全在。**

---

## §1.4 关键方法的类型编码原文（逐行贴原文）

### 1. `-setAllSessions:`（**本任务最重要的一行**）

```
BDSessionViewController setAllSessions: v24@0:8@16
```

**判定：返回码 `v` = void。**

**这就把 REV16 的闪退根因彻底坐实了**：真实 `-setAllSessions:` 返回 void，而 REV16 的 replacement 声明成 `NSArray *` 并 `return orig`，ARC 在调完 orig 后对 x0 里的残留垃圾做 `objc_retainAutoreleasedReturnValue` → `EXC_BAD_ACCESS`（.ips 崩溃帧 `objc_retain` 落在 `r16_setAllSessions` 内）。**REV17 的处置（取样器下线 + void 签名 + `rc != 'v'` 拒装）方向完全正确，现在有实证了。**

参数形状也对上了：`24@0:8@16` = self@0、_cmd@8、**一个对象参数@16** → 就是 `- (void)setAllSessions:(NSArray *)sessions`。REV18 补的 `enc[1]=='@' && enc[2]==':' && enc[3]=='@'` 比对与真实签名一致。

### 2. `p_topHeight`（REV18 §1.2 probe (c) 要的）

```
BDNearbyTopFixView p_topHeight d16@0:8
```
**返回 `d`（double / CGFloat）** ✅ —— 正是 REV18 probe 期望的 `d`/`f` 之一（是 `d`）。那个 `if (rc == 'd' || rc == 'f')` 的类型校验可以直接调用，不会 skip。

### 3. `synchronizeTopHeaderWithHeight:`

```
BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight: v24@0:8d16
```
**`v` + 一个 double 参数**（`d16`）→ `- (void)synchronizeTopHeaderWithHeight:(CGFloat)h`。
REV18 probe 里要求的四字符 `v@:d` 完全一致，钩子可以放心装。

### 4. `BDMineHeaderView3` 的四个方法

```
BDMineHeaderView3 vipCardHeight d16@0:8
BDMineHeaderView3 +vipCardHeight d16@0:8
BDMineHeaderView3 updateVipCardHidden: v20@0:8B16
BDMineHeaderView3 updateVipCard v16@0:8
```
- **实例 `-vipCardHeight`** → `d16@0:8`（返回 CGFloat）✅ 与 REV13/14 的 `"d@:"` 装法一致
- **类 `+vipCardHeight`** → `d16@0:8`（返回 CGFloat）✅ 与 `BHInstallClassMethodOne(..., "d@:")` 一致
- `updateVipCardHidden:` → `v20@0:8B16`（void + BOOL 参数）✅ 与 `"v@:B"` 一致
- `updateVipCard` → `v16@0:8`（void 无参）✅ 与 `"v@:"` 一致

顺带：`BDMineHeaderView3 vipCardHeightConstraint @16@0:8` —— 有个返回值是对象、名字带 Constraint 的方法，REV19 若要动 VIP 卡高度可以留意（本轮只记录，不据此改代码）。

### 5. `BDSessionViewController` 的四个高度/取头方法

```
BDSessionViewController p_sessionCallLiveHeaderIfNeeded @16@0:8
```
- `p_baseHeaderHeight` → **表里没有**（`grep '^BDSessionViewController p_baseHeaderHeight'` 0 命中）
- `preferredHeight` → **表里没有**
- `p_contentHeight` → **表里没有**
- `p_sessionCallLiveHeaderIfNeeded` → `@16@0:8`（返回对象）✅ 与 REV12 的 `"@@"` 一致

**注意：这里写的是「表里没有」，不是「方法不存在」**——表是 `BDSessionViewController` 这个类自己的方法表（402 个方法），
`p_baseHeaderHeight` / `preferredHeight` / `p_contentHeight` 若定义在**父类**或**分类**里，就不会出现在这一类的行内。
本解析器**解析了 `__objc_catlist` 段存在但未展开分类方法**（见 §6 尾巴），所以分类里的方法可能缺。
**REV19 若要用这三个方法，先从运行时 `class_getInstanceMethod` 再核一遍**（历史上 REV12 探头报过 `p_baseHeaderHeight` 存在）。

### 6. 哪个方法表里没有

- `BDSessionViewController p_baseHeaderHeight` —— **表里没有**
- `BDSessionViewController preferredHeight` —— **表里没有**
- `BDSessionViewController p_contentHeight` —— **表里没有**

其余全部查到（见上）。

---

## §1.5 整份表推到 TanTa

| 项 | 值 |
|---|---|
| TanTa 路径 | `bluedhush-exchange/tables/objc_meta-7.50.3.txt` |
| 大小 | **15,486,647 B** |
| SHA-256 | **`85a518768df1718326f9bf9545ade6c7f8ed970dbfd6902d0a5f6247d58fa1fd`** |
| 行数 | **295,967** |
| 提交 | TanTa `dddea8e` |
| 分片 | **未分片**（15.5 MB 一次推上去了，`git` 直接提交，没有截断） |
| 远端核对 | `git clone --depth 1` 后重算 SHA = `85a51876…`，**与沙箱原文件逐字节一致** ✅ |

（推送方式：沙箱侧把表 `cp` 进 TanTa 工作树后 `git commit` + `push`，文件全程没经过 base64 中转，不会出现 M-004 那种静默截断。）

---

## §6 未闭合 / 注意事项

1. **分类方法未展开**（本解析器只解析了类的 `baseMethods` + meta-class 的 `baseMethods`，没有展开 `__objc_catlist`）。
   §1.4 第 5 组三个方法「表里没有」很可能落在这里。**下一轮若要更全，可以把 `__objc_catlist` / `__objc_nlcatlist` 也展开**（本任务只求整份类表 + 那份最重要的编码，已达成，不擅自扩范围）。
2. **属性区（PROPERTY）为 0 条**：解析器尝试了 `baseProps`，但 `class_ro_t` 的字段偏移在链接后二进制上不是标准位置，本轮没有解出来。**不影响方法级编码**（§1.4 全部拿到）；若要属性表，下轮单独做。
3. 超类名字段对少数类返回了非字符串（本轮已加 ASCII 过滤，乱码 0 处，但没有回溯查真正的超类）——这些类一律显示 `NSObject`，**可能有不准**。对查方法编码无影响。
4. 7.50.4 的表**没有任何引用**（本任务只 dump 7.50.3，版本已核 `CFBundleShortVersionString = 7.50.3`）。
5. 沙箱内产物：`/root/dump76/table.txt`（原表，SHA 同上）、`/root/dump76b.py`（解析器源码）、`/root/dump76/Payload/Blued.app/`（解包的两个文件）。
   **IPA 原包未改**（`sha256sum` 与 §1.1 一致，未被 unzip 原地改）。

---

## §7 对下一步（REV19）的直接价值

1. **`setAllSessions:` = `v24@0:8@16`** → REV17 的 void 签名 + `rc=='v'` 校验是**对的**；REV18 补的参数形状 `@` 也对。**恢复取样只剩「把宏改 1」这一步**，不再需要等设备日志。
2. **`p_topHeight` = `d16@0:8`** → REV18 的 probe (c) 可以**安全直调**（类型是 `d`，走 double 分支），能直接读出 277 是不是它给的。
3. **`synchronizeTopHeaderWithHeight:` = `v24@0:8d16`** → REV18 的只记日志透传钩子**四字符全对**，可以装。
4. `vipCardHeight` 类/实例都是 `d`、`updateVipCardHidden:` 是 `v@:B`、`updateVipCard` 是 `v` —— M-2 那套装法全部对得上，没签错。
5. **`p_baseHeaderHeight` / `preferredHeight` / `p_contentHeight` 不在 `BDSessionViewController` 自己的方法表** → 聊天 header 三分支高度方法的落点需要重新核（可能要查父类/分类），别按老假设硬装。