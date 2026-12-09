# FLEX 全汉化补丁结果（FLEX-S1L2-20261209）

- 基线：`builds-flex/libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（未重编）
- 上一轮包：`FLEXTest-i18n.deb` 1.0.0-3，525,152 B，SHA `692cf64a…`（**未覆盖**，M-1 阻塞的那版）
- 本轮包：`FLEXTest-i18n-fix.deb` **1.0.0-4**，**525,510 B**，SHA-256 `1a9743087d6416cac38c99f38b2ed998ceab11da16806dbe04da38e0e6138329`
- 代码：Ai-TuTu `projects/flextest/` **`60f3c32`**
- **状态：沙箱侧完成；汉化效果与 C-2① 全部待真机**（本文件不写“汉化完成/能用了”）

---

## §0 结论先行

1. **M-1 已修**：从源码抽到 **33 条 emoji 前缀菜单行**，其中 **14 条**是界面词、已原样（emoji + 双空格）进词典；其余 19 条按规则不翻（16 条是代码标识、1 条是品牌 `FLEX`、2 条是排序箭头）。详情页标题与菜单行是同一个串，一并解决。
2. **匹配逻辑没碰**：精确全串匹配、每条 `@try/@catch`、0.5 秒复扫、扫描根、定时器全部原样。唯一代码改动是 L-4 要求的守卫字符集（并顺手删掉我上一轮自己加的双空格/纯数字两条额外规则——正是这两条把 emoji 行挡死的）。
3. 词典 **363 条**（343 − 1 死条目 + 21 新增），离线守卫自检 **0 条被拒**。
4. L-1～L-5 全部按验收报告修，数字可复现（口径写在 §2.1）。
5. 屏幕串覆盖表按**屏幕实际串**算：**44 条基础串命中 25（56.8%）**；把大写区头变体另算则 **49 条命中 30（61.2%）**，未命中的每一条都写了理由（§3）。
6. 旧包与 `builds/` 全部未动（SHA 已复核）。

---

## §1 M-1：emoji 菜单行（唯一修法）

### 1.1 抽取（源码 33 条，逐条原文）

来源：`Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:117-165` 的 `globalsEntryTitle:` 及各子页同名方法；行文本经 `FLEXGlobalsSection.m:74` 原样进 `cell.textLabel.text`。抽取方式：遍历 `Classes` 下 `.m/.mm/.h` 的 `@"…"` 字面量，命中任意 emoji/符号区（U+1F000+、U+2600–27BF、U+2B00–2BFF、U+FE0F）。

| # | 原文（emoji + 双空格保留） | 来源 | 处理 |
|---|---|---|---|
| 1 | `📡  Network History` | Network/FLEXNetworkMITMViewController.m:321 | ✅ 翻 |
| 2 | `🎟  App Delegate` | ObjectExplorers/FLEXObjectExplorerFactory.m:120 | ✅ 翻 |
| 3 | `🔑  Key Window` | 同上 :122 | ✅ 翻 |
| 4 | `🌴  Root View Controller` | 同上 :124 | ✅ 翻 |
| 5 | `🚦  NSProcessInfo.processInfo` | 同上 :126 | ❌ 代码标识 |
| 6 | `💾  Preferences` | 同上 :128 | ✅ 翻 |
| 7 | `📦  NSBundle.mainBundle` | 同上 :130 | ❌ 代码标识 |
| 8 | `🚀  UIApplication.sharedApplication` | 同上 :132 | ❌ 代码标识 |
| 9 | `💻  UIScreen.mainScreen` | 同上 :134 | ❌ 代码标识 |
| 10 | `📱  UIDevice.currentDevice` | 同上 :136 | ❌ 代码标识 |
| 11 | `📋  UIPasteboard.generalPasteboard` | 同上 :138 | ❌ 代码标识 |
| 12 | `📡  NSURLSession.sharedSession` | 同上 :140 | ❌ 代码标识 |
| 13 | `🔔  NSNotificationCenter.defaultCenter` | 同上 :144 | ❌ 代码标识 |
| 14 | `📎  UIMenuController.sharedMenuController` | 同上 :146 | ❌ 代码标识 |
| 15 | `🗄  NSFileManager.defaultManager` | 同上 :148 | ❌ 代码标识 |
| 16 | `🌎  NSTimeZone.systemTimeZone` | 同上 :150 | ❌ 代码标识 |
| 17 | `🗣  NSLocale.currentLocale` | 同上 :152 | ❌ 代码标识 |
| 18 | `📅  NSCalendar.currentCalendar` | 同上 :154 | ❌ 代码标识 |
| 19 | `🏃🏻‍♂️  NSRunLoop.mainRunLoop` | 同上 :156 | ❌ 代码标识 |
| 20 | `🧵  NSThread.mainThread` | 同上 :158 | ❌ 代码标识 |
| 21 | `📚  NSOperationQueue.mainQueue` | 同上 :160 | ❌ 代码标识 |
| 22 | `🍪  Cookies` | GlobalStateExplorers/FLEXCookiesViewController.m:77 | ✅ 翻 |
| 23 | `💩  Heap Objects` | GlobalStateExplorers/FLEXLiveObjectsController.m:140 | ✅ 翻 |
| 24 | `🔎  Address Explorer` | GlobalStateExplorers/FLEXAddressExplorerCoordinator.m:26 | ✅ 翻 |
| 25 | `📌  Push Notifications` | GlobalStateExplorers/FLEXAPNSViewController.m:365 | ✅ 翻 |
| 26 | `⚠️  System Log` | SystemLog/FLEXSystemLogViewController.m:260 | ✅ 翻 |
| 27 | `📁  Browse Bundle Directory` | FileBrowser/FLEXFileBrowserController.m:133 | ✅ 翻 |
| 28 | `📁  Browse Container Directory` | 同上 :134 | ✅ 翻 |
| 29 | `📚  Runtime Browser` | RuntimeBrowser/FLEXObjcRuntimeViewController.m:174 | ✅ 翻 |
| 30 | `💪  FLEX` | Globals/FLEXGlobalsViewController.m:170 | ❌ 品牌名，不翻 |
| 31 | `🔑  Keychain` | Keychain/FLEXKeychainViewController.m:184 | ✅ 翻 |
| 32 | `⬆️` | DatabaseBrowser/FLEXTableColumnHeader.m:53 | ❌ 排序箭头 |
| 33 | `⬇️` | 同上 :56 | ❌ 排序箭头 |

**统计：33 条 → 翻 14 条 / 不翻 19 条**（不翻的每一条都在上表写了理由）。

### 1.2 词典新增（14 条，原样保留 emoji 与双空格）

| en | zh |
|---|---|
| `📡  Network History` | `📡  网络记录` |
| `🎟  App Delegate` | `🎟  App 代理` |
| `🔑  Key Window` | `🔑  主窗口` |
| `🌴  Root View Controller` | `🌴  根视图控制器` |
| `💾  Preferences` | `💾  偏好设置` |
| `🍪  Cookies` | `🍪  Cookie` |
| `💩  Heap Objects` | `💩  堆对象` |
| `🔎  Address Explorer` | `🔎  地址查看器` |
| `📌  Push Notifications` | `📌  推送通知` |
| `⚠️  System Log` | `⚠️  系统日志` |
| `📁  Browse Bundle Directory` | `📁  浏览 Bundle 目录` |
| `📁  Browse Container Directory` | `📁  浏览沙盒目录` |
| `📚  Runtime Browser` | `📚  运行时浏览器` |
| `🔑  Keychain` | `🔑  钥匙串` |

> 详情页标题用的是同一个串，所以这 14 行同时解决菜单行与详情页标题两处。

---

## §2 低危缺陷修复（L-1～L-5）

### 2.1 L-1：统计口径写死、可复现

**抽取口径**：遍历 `63a6f58` 的 `Classes/**`，正则 `@"([^"\\]*)"`，**按串去重**；不统计 `Example/`、`FLEXTests/`，不统计 plist/JSON。三组文件范围各跑一遍：

| 口径 | 文件范围 | 唯一字面量 |
|---|---|---|
| A | `*.m` | **1270** |
| B | `*.m` + `*.mm` | **1283** |
| C | `*.m` + `*.mm` + `*.h`（**词典以此为准**） | **1292** |

（上一轮写 1242 是误用了另一条 grep 管道、含转义丢失，已作废。）

**分类互斥求和**（口径 C，`分类判定顺序固定`：`%` → 代码字符 → 超长 → 空白/单字符 → `$` → `_` → 其余）：

| 类别 | 条数 |
|---|---|
| 含 `%` 的格式串 | 168 |
| 含 `.():/{}<>` 的串 | 244 |
| 超长（>60） | 10 |
| 空白/单字符 | 52 |
| `$` 开头 | 37 |
| `_` 开头 | 35 |
| 其余普通英文串 | 467 |
| **合计（= 不翻数）** | **1013** |

核对：1292 − 279（词典命中的字面量）= **1013** = 上表合计 ✅（上一轮 984≠983 的求和错误已消失）。

### 2.2 L-2：行号按实测改正

| 位置 | 上一轮写的 | 实测（本轮） |
|---|---|---|
| UILabel | :64 | **:65** |
| UIButton | :75 | **:71** |
| UITextField | :90 | **:85** |
| UISearchBar | :97 | **:91** |
| UITableViewCell.textLabel | :104 | **:97** |
| UISegmentedControl | :112 | **:106** |
| UINavigationBar | :120 | **:114** |

本轮所有行号引用均按 `grep -n` 实测，来源见 §3.4。

### 2.3 L-3：删除死条目

`Adjust This Window's Level` 已从 TSV 与 `FLEXI18NDict.h` 同步删除（词典 343 → 342，再加 21 = 363）。理由：该串是 FLEX 窗口层级设置里的说明文案，不在本轮截图界面词内；按 ㊃ 保持英文，不占词典位。

### 2.4 L-4：守卫字符集与任务书一致

- `BHFTIsPlainUILabel`（`FLEXI18N.m:30`）字符集改为 **`.():/{}`**（补齐 `)`），长度上限 60。
- **同时删掉**上一轮我自己加的两条额外规则：① 含双空格即拒；② 纯数字即拒。这两条不在任务书 ㊀ 里，而且正是它们把 `🔑  Key Window` 这类双空格串挡死的——删除属于“与任务书对齐”，不是放宽。
- 回归自检：**离线**对 363 个 key 用同一字符集跑一遍 → **0 条被拒**；**运行时**每次 `FLEXI18NStart` 追加一行 `i18n guard selfcheck rejected=<n> dict=363`（`FLEXI18N.m` 新增），真机可直接看。

### 2.5 L-5：transient 状态串

源码抽取核对后新增 **7 条**（其余 transient 串上一轮已在词典里：`Computing size…`、`Generating snapshot…`、`Loading metadata…`）：

| en | zh |
|---|---|
| `Adding methods…` | `添加方法…` |
| `Adding ivars…` | `添加成员变量…` |
| `Adding properties…` | `添加属性…` |
| `Adding class-to-protocol conformances…` | `添加类到协议的遵循…` |
| `Adding protocol-to-protocol conformances…` | `添加协议到协议的遵循…` |
| `Adding loaded images…` | `添加已加载图像…` |
| `Save As…` | `另存为…` |

动态拼接的（含 `%@`/`%ld`）一律不翻，已归入 §2.1 的“含 `%` 的格式串 168 条”。

---

## §3 屏幕串覆盖表（按屏幕实际串算）

### 3.1 基础串（不含大写变体）

| 屏幕位置 | 串 | 结果 |
|---|---|---|
| 工具栏 | `menu` / `views` / `select` / `move` / `close` | 5/5 命中 |
| menu 区头 | `Globals` / `Miscellaneous` / `Process and Events` / `App Shortcuts` | 4/4 命中 |
| views 页 | `View Hierarchy Tree` / `Filter` | 2/2 命中 |
| menu 行（emoji） | 见 §1.1 的 33 条 | **14/33 命中**；19 条不命中，理由：16 条代码标识 + 1 条品牌 + 2 条排序箭头 |

**基础串合计：44 条，命中 25 条 → 覆盖率 56.8%。**

### 3.2 大写区头变体（UIKit 自动大写化时的实际显示串）

`GLOBALS` / `MISCELLANEOUS` / `PROCESS AND EVENTS` / `APP SHORTCUTS` / `SHORTCUTS` —— 5 条全部命中（词典里显式收了变体）。

**含变体合计：49 条，命中 30 条 → 覆盖率 61.2%。**

### 3.3 未命中的 19 条（逐条理由）

| 条数 | 内容 | 理由 |
|---|---|---|
| 16 | `🚦  NSProcessInfo.processInfo` 等 16 条 Globals 行 | 英文部分是**代码标识**（类名/方法名），按任务书 ㊀ 与“不翻范围”保持英文；翻了反而看不懂指向哪个对象 |
| 1 | `💪  FLEX` | **品牌名**，不翻（与 `libFLEX`/`FLEXManager` 一致） |
| 2 | `⬆️` / `⬇️` | **排序箭头**，无文字可翻（emoji 一个字符） |

> 这里不再用“词典成员覆盖率”冒充“屏幕覆盖率”。凡未命中的，都是**按规则不该翻**的，不是漏翻。

### 3.4 本轮引用的实测依据

- 行号：`grep -n 'isKindOfClass:\[UILabel\|…' FLEXI18N.m`（7 处，见 §2.2）。
- emoji 33 条：`Classes` 全量字面量扫描（§1.1 表的 `文件:行`）。
- 词典↔源码双向抽查 10 条（§4.3）。

## §4 沙箱验收

### 4.1 编译与包

- 最终一轮构建：**17:24**，`0 error`、`EXIT=0`（仅 ld64 两条历史 warning）。
- deb：`com.aitu.bluedhush.flextest` / **1.0.0-4** / `iphoneos-arm64` / 依赖 `mobilesubstrate (>= 0.9.5000)`。
- filter：`{ Filter = { Bundles = ( "com.danlan.xiaolan" ); }; }`（只一个）。
- 包内：`FLEXTest.dylib` **88,204 B**（SHA `58c742fd…`）、`FLEXTest.plist`、`libFLEX.dylib` 1,571,988 B（`ba7db9da…`）、7 份 LICENSE；`*BluedHush*` 命中 **0**。
- dylib：`Mach-O 64-bit arm64`；对 `FLEX.dylib` 动态依赖 **0**。
- 二进制 emoji 串核验（`grep -a`）：`🔑  主窗口` 1、`⚠️  系统日志` 1、`网络记录` 1、`堆对象` 1、`钥匙串` 1、`浏览沙盒目录` 1。

### 4.2 字典与生成物一致

- `i18n-zh.tsv` 363 条；`FLEXI18NDict.h` 363 条；生成脚本复跑逐字节一致（`gen_i18n_dict.py i18n-zh.tsv` → entries=363）。
- 重复 key 0；守卫拒 0（§2.4）。

### 4.3 双向抽查 10 条（源码 ↔ 词典）

| 抽查串 | 源码有 | 词典有 |
|---|---|---|
| `📡  Network History` | ✅ FLEXNetworkMITMViewController.m:321 | ✅ |
| `🔑  Key Window` | ✅ FLEXObjectExplorerFactory.m:122 | ✅ |
| `🌴  Root View Controller` | ✅ :124 | ✅ |
| `💾  Preferences` | ✅ :128 | ✅ |
| `📚  Runtime Browser` | ✅ FLEXObjcRuntimeViewController.m:174 | ✅ |
| `🍪  Cookies` | ✅ FLEXCookiesViewController.m:77 | ✅ |
| `💩  Heap Objects` | ✅ FLEXLiveObjectsController.m:140 | ✅ |
| `📌  Push Notifications` | ✅ FLEXAPNSViewController.m:365 | ✅ |
| `📁  Browse Container Directory` | ✅ FLEXFileBrowserController.m:134 | ✅ |
| `🔑  Keychain` | ✅ FLEXKeychainViewController.m:184 | ✅ |

（反向：这 10 条词典条目在源码里都能找到同名串，无凭空条目。）

### 4.4 未覆盖项 SHA 复核（本轮前后一致）

| 文件 | SHA-256 |
|---|---|
| `builds-flex/libFLEX.dylib` | `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1` |
| `stage1/FLEXTest.deb` | `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f` |
| `stage1/FLEXTest-fix.deb` | `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478` |
| `stage1/FLEXTest-i18n.deb` | `692cf64a12378ffc53451c52c72a02f86609a33880a14857ed36ed4acd5dbcee` |
| `builds/BluedHush.deb` | `59cbd433a90cf75fe5c1092f2350ca52a3f8e5cc5b2f0652ccf829f9afb1ddad` |
| `builds/BluedHush.dylib` | `85d5582db4ea9af6a885f956a30d59dffe7feabad699f5011b32302d13300480` |
| `builds/BluedHush.plist` | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

## §5 交付（五句话）

1. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（未重编，包内一致）。
2. **代码提交**：Ai-TuTu `projects/flextest/` **`60f3c32`**，GitHub API 提交时间 **2026-12-09 17:26:09 CST**（UTC 09:26:09）。
3. **沙箱产物**：`com.aitu.bluedhush.flextest_1.0.0-4_iphoneos-arm64.deb`，**525,510 B**，SHA `1a9743087d6416cac38c99f38b2ed998ceab11da16806dbe04da38e0e6138329`；dylib **88,204 B**，SHA `58c742fdfaf044ab1b5b7c24245b8f3dcd5606f496fdfec0b311c20af9a844f2`。
4. **TanTa 归档**：`builds-flex/stage1/FLEXTest-i18n-fix.deb` 525,510 B，SHA **`1a974308…`（一致）**；`FLEXTest-i18n-fix.dylib` SHA **`58c742fd…`（一致）**；日志 `results/task-flex-stage1-i18n-fix-build.log`（137 行，SHA `9bcb8f28eaab40649e7aea89dabae445b72373363aa9782a274da3633f54bc35`）。
5. **对照包（均未覆盖）**：`FLEXTest-i18n.deb` 1.0.0-3 `692cf64a…`（525,152 B）、`FLEXTest-fix.deb` 1.0.0-2 `4bea5a2c…`（518,078 B，回滚首选）、`FLEXTest.deb` 1.0.0-1 `c8e53c1e…`（512,868 B）。

## §6 真机步骤（8 步，重点看 menu 行）

1. 杀 Blued 进程重进；点红球打开 FLEX。
2. 看工具栏 5 个词是否中文（菜单/视图/点选/移动/关闭）。
3. 点 menu：**Globals 区每一行 emoji 行是否中文**；往下翻 MISCELLANEOUS、PROCESS AND EVENTS、APP SHORTCUTS，各截一张。
4. 点 views：标题“视图层级树”、搜索框“筛选”。
5. 点一行 Globals（如 `🔑  主窗口`）进详情页，看标题是否中文、返回是否正常。
6. 连开关 3 次，每次看工具栏是否仍中文、有无闪退。
7. 导出完整 `BHFlexTest.log`（含 `i18n scan`、`i18n guard selfcheck` 行）+ 截图发回。
8. 出问题立即重装 `FLEXTest-fix.deb` 1.0.0-2 恢复，把日志发回，不要反复重装新包。

**本文件所有“汉化效果”“C-2①”结论一律待真机。**

## §7 未闭合

1. 汉化实际效果与 C-2① 全部待真机（尤其 14 条 emoji 行与详情页标题）。
2. 16 条代码标识行按规则保持英文；若父侧要求“标识也翻”，那是另一口径，本轮不动。
3. 中文比英文宽，窄列可能截断（㊂ 允许），真机截图确认。
4. transient 串在状态变化瞬间才出现，真机日志里能看到替换计数变化；静态截图未必抓到。
5. 本轮是 M-1 的第 1 轮修复；若真机仍翻不了 menu 行，按“同一修法最多两轮”停手报父侧，不开第三轮。
6. Stage 2/3/4 未开始。

## §8 TanTa 推送提交

- 首次推送：**`2690abd`**（TanTa `main`，GitHub API 实测提交时间 **2026-12-09 17:27:53 CST**（UTC 09:27:53）；含结果文件、构建日志、`FLEXTest-i18n-fix.{deb,dylib}`）
- 回填：`__PUSH2__`（内容：本段推送信息）

---

## 附录：词典全文（363 条）

| en | zh |
|---|---|
| menu | 菜单 |
| views | 视图 |
| select | 点选 |
| move | 移动 |
| close | 关闭 |
| Globals | 全局对象 |
| Miscellaneous | 其他 |
| Process and Events | 进程与事件 |
| App Shortcuts | 应用快捷入口 |
| Shortcuts | 快捷入口 |
| View Hierarchy Tree | 视图层级树 |
| Filter | 筛选 |
| Search | 搜索 |
| Cancel | 取消 |
| Done | 完成 |
| Save | 保存 |
| Delete | 删除 |
| Share | 分享 |
| Copy | 复制 |
| Edit | 编辑 |
| Back | 返回 |
| Clear | 清除 |
| Clear All | 全部清除 |
| Reset | 重置 |
| Rename | 重命名 |
| Sort | 排序 |
| Start | 开始 |
| Stop | 停止 |
| Dismiss | 收起 |
| Close All | 全部关闭 |
| Close Selected | 关闭选中项 |
| Remove Selected | 移除选中项 |
| Add | 添加 |
| Add a New Row | 新增一行 |
| Add to Bookmarks | 加入书签 |
| Add Keychain Item | 新增钥匙串条目 |
| Keep Changes | 保留修改 |
| Keep Changes and Dismiss | 保留修改并收起 |
| Revert Changes | 撤销修改 |
| Confirm Deletion | 确认删除 |
| Delete All Rows | 删除全部行 |
| Are You Sure? | 确定吗？ |
| Network History | 网络记录 |
| Requests | 请求 |
| Request | 请求 |
| Response | 响应 |
| Request Headers | 请求头 |
| Response Headers | 响应头 |
| Request Body | 请求体 |
| Response Body | 响应体 |
| Request URL | 请求地址 |
| Request Method | 请求方法 |
| Status Code | 状态码 |
| Status | 状态 |
| Latency | 延迟 |
| Total Duration | 总耗时 |
| Enable Capture | 开启抓包 |
| Disable Capture | 关闭抓包 |
| Enable persistent logging | 开启持久日志 |
| Disable persistent logging | 关闭持久日志 |
| Clear All Recorded Requests? | 清除全部已记录请求？ |
| Clear Filtered Requests? | 清除已筛选请求？ |
| System Log | 系统日志 |
| System Log Settings | 系统日志设置 |
| Settings | 设置 |
| Heap Objects | 堆对象 |
| Find Live Instances | 查找活动实例 |
| Address Explorer | 地址查看器 |
| Runtime Browser | 运行时浏览器 |
| Browse Bundle Directory | 浏览 Bundle 目录 |
| Browse Container Directory | 浏览沙盒目录 |
| Preferences | 偏好设置 |
| Keychain | 钥匙串 |
| Push Notifications | 推送通知 |
| Cookies | Cookie |
| Key Window | 主窗口 |
| Root View Controller | 根视图控制器 |
| App Delegate | App 代理 |
| Windows | 窗口 |
| Windows and Scenes | 窗口与场景 |
| View Controllers | 视图控制器 |
| Class Hierarchy | 类层级 |
| Classes | 类 |
| Methods | 方法 |
| Properties | 属性 |
| Ivars | 成员变量 |
| Protocols | 协议 |
| Conformances | 遵循协议 |
| Metadata | 元数据 |
| Attributes | 属性列表 |
| Declaration | 声明 |
| Selector | 选择器 |
| Signature String | 签名串 |
| Type Encoding | 类型编码 |
| Return Type | 返回类型 |
| Return Size | 返回大小 |
| Instance Size | 实例大小 |
| Class Name | 类名 |
| Image Name | 图像名 |
| Value | 值 |
| Value Address | 值地址 |
| Value Preview | 值预览 |
| Variable Previews | 变量预览 |
| Text | 文本 |
| Description | 描述 |
| Password | 密码 |
| Path or Name Too Short | 路径或名称过短 |
| File Not Found | 文件不存在 |
| Empty File | 空文件 |
| File Removed | 文件已移除 |
| Image Saved | 图像已保存 |
| Copied to Clipboard | 已复制到剪贴板 |
| Column Copied to Clipboard | 列已复制到剪贴板 |
| Copy Path | 复制路径 |
| Copy URL | 复制地址 |
| Copy curl | 复制 curl |
| Copy as CSV | 复制为 CSV |
| Copy Password | 复制密码 |
| Copy Service | 复制服务 |
| Copy Account | 复制账户 |
| Copy Address | 复制地址 |
| Copy Description | 复制描述 |
| Save Image | 保存图像 |
| View Image | 查看图像 |
| Preview Image | 预览图像 |
| Dynamically Open Library | 动态打开库 |
| Explore | 查看 |
| Explore Bundle for Class | 查看该类所属 Bundle |
| Explore Metadata | 查看元数据 |
| Explore Object at Address | 查看地址处的对象 |
| Focus on Row | 定位到该行 |
| Full Hierarchy | 完整层级 |
| Hide | 隐藏 |
| Hide selected view | 隐藏选中视图 |
| Show | 显示 |
| Move selected view left | 左移选中视图 |
| Move selected view right | 右移选中视图 |
| View Controllers at Tap | 点击时的视图控制器 |
| Views at Tap | 点击时的视图 |
| Toggle FLEX toolbar | 切换 FLEX 工具栏 |
| Toggle FLEX globals menu | 切换 FLEX 全局菜单 |
| Toggle view hierarchy menu | 切换视图层级菜单 |
| Toggle network history view | 切换网络记录视图 |
| Toggle file browser menu | 切换文件浏览菜单 |
| Toggle select tool | 切换点选工具 |
| Toggle move tool | 切换移动工具 |
| Toggle outlines | 切换描边 |
| Toggle headers | 切换请求/响应头 |
| Adjust FLEX Window Level | 调整 FLEX 窗口层级 |
| Set as FLEX Window Scene | 设为 FLEX 窗口场景 |
| Already the FLEX window scene | 已是 FLEX 窗口场景 |
| Main Menu | 主菜单 |
| Choose from Bookmarks | 从书签中选择 |
| Could Not Push View Controller | 无法打开视图控制器 |
| In use, cannot push | 使用中，无法打开 |
| Cannot Push View Controller | 无法打开视图控制器 |
| Unable to View Response | 无法查看响应 |
| Unable to View HTTP Body | 无法查看 HTTP 体 |
| Cannot View HTTP Body Data | 无法查看 HTTP 体数据 |
| Empty HTTP Body | 空 HTTP 体 |
| Invalid URL | 无效地址 |
| Error | 错误 |
| Failed | 失败 |
| Finished | 已完成 |
| Entries | 条目 |
| Entry | 条目 |
| General | 通用 |
| Appearance | 外观 |
| Animation Speed | 动画速度 |
| Change Animation Speed | 修改动画速度 |
| Color | 颜色 |
| Font | 字体 |
| Size | 尺寸 |
| Type | 类型 |
| Count | 数量 |
| Name | 名称 |
| Class | 类 |
| Image | 图像 |
| File | 文件 |
| Files | 文件 |
| Page | 页面 |
| Pages | 页面 |
| Message | 消息 |
| Items | 项目 |
| Item | 项目 |
| Actions | 操作 |
| Preview | 预览 |
| Execute an SQL query | 执行 SQL 查询 |
| Edit Query | 编辑查询 |
| Edit Default | 编辑默认值 |
| Get | 读取 |
| Set | 写入 |
| Setter | 设值方法 |
| Getter | 取值方法 |
| Run | 运行 |
| Insert | 插入 |
| Unattached | 未附加 |
| Unavailable with empty bounds | 空 bounds 不可用 |
| Awaiting Response | 等待响应 |
| Receiving Data | 接收数据 |
| Yes | 是 |
| No | 否 |
| YES | 是 |
| NO | 否 |
| Turn On | 开启 |
| Connected Scenes | 已连接场景 |
| Supported | 支持 |
| GLOBALS | 全局对象 |
| MISCELLANEOUS | 其他 |
| PROCESS AND EVENTS | 进程与事件 |
| APP SHORTCUTS | 应用快捷入口 |
| SHORTCUTS | 快捷入口 |
| Active | 活跃 |
| Inactive | 未激活 |
| Account | 账户 |
| Address | 地址 |
| Call | 调用 |
| Cell | 单元格 |
| Host | 主机 |
| Options | 选项 |
| Row | 行 |
| Section | 分区 |
| Version | 版本 |
| Width | 宽度 |
| Height | 高度 |
| Object | 对象 |
| Property | 属性 |
| Localized | 本地化 |
| Static | 静态 |
| Path | 路径 |
| Directory | 目录 |
| Date | 日期 |
| Time | 时间 |
| Default | 默认 |
| Custom | 自定义 |
| Editable | 可编辑 |
| Enabled | 已启用 |
| Disabled | 已停用 |
| Categories | 分类 |
| Category | 分类 |
| Title | 标题 |
| Subtitle | 副标题 |
| Identifier | 标识符 |
| Signature | 签名 |
| Arbitrary | 任意 |
| Algorithm | 算法 |
| Capacity | 容量 |
| Bounds | 边界 |
| Frame | 框架 |
| Center | 中心 |
| Origin | 原点 |
| Alpha | 透明度 |
| Hidden | 隐藏 |
| Opaque | 不透明 |
| Layer | 图层 |
| Superview | 父视图 |
| Subviews | 子视图 |
| Window | 窗口 |
| Scene | 场景 |
| Application | 应用 |
| Delegate | 代理 |
| Bundle | Bundle |
| Container | 沙盒 |
| Document | 文稿 |
| Downloads | 下载 |
| Folder | 文件夹 |
| ARE YOU SURE? | 确定吗？ |
| APNS Device Token | 推送设备令牌 |
| APNS capture disabled | 推送抓取已关闭 |
| Affect | 影响 |
| Album | 相册 |
| Arbitrary Binary | 任意二进制 |
| AutoLayout | 自动布局 |
| Backgrounded | 已后台 |
| Bar | 条 |
| Cache Media Responses | 缓存媒体响应 |
| Cancel style | 取消样式 |
| Class Methods | 类方法 |
| Class Properties | 类属性 |
| Clear Keychain | 清除钥匙串 |
| Computing size… | 正在计算尺寸… |
| Copy… | 复制… |
| Creation Date | 创建日期 |
| Custom Additions | 自定义补充 |
| Default style | 默认样式 |
| Defaults | 偏好 |
| Destructive style | 警告样式 |
| Disable os_log | 关闭 os_log |
| Empty string | 空字符串 |
| Error Deleting Item | 删除条目出错 |
| Execution | 执行 |
| Generating Database | 正在生成数据库 |
| Generating snapshot… | 正在生成快照… |
| Hide headers for views like this | 隐藏此类视图的头 |
| Host Denylist | 主机拒绝名单 |
| Interface | 接口 |
| Keep Changes? | 保留修改？ |
| Key-Value Observing | 键值观察 |
| Likely Private Methods | 疑似私有方法 |
| List Subclasses | 列出子类 |
| List all references | 列出全部引用 |
| Loading metadata… | 正在加载元数据… |
| MIME Type | MIME 类型 |
| Make Key And Visible | 设为主键并显示 |
| Manage File | 管理文件 |
| Mechanism | 机制 |
| Method Call Overrides | 方法调用重写 |
| Nearest View Controller | 最近的视图控制器 |
| Network Debugging | 网络调试 |
| Network Debugging Settings | 网络调试设置 |
| Network Monitor Disabled | 网络监控已关闭 |
| Never modified | 从未修改 |
| New Tab | 新标签页 |
| New file name | 新文件名 |
| No Universal Link Handler | 无通用链接处理器 |
| None | 无 |
| Not yet registered | 尚未注册 |
| Number of Arguments | 参数个数 |
| Object Graph | 对象图 |
| Offset | 偏移 |
| Oh No… | 出错了… |
| Open | 打开 |
| Open Tabs | 打开的标签页 |
| Open URL | 打开地址 |
| Open URL… | 打开地址… |
| Open if Universal | 通用链接则打开 |
| Orientations | 方向 |
| Paste | 粘贴 |
| Please Wait | 请稍候 |
| Prepared statement | 预编译语句 |
| Property Setter Failed | 属性设值失败 |
| Property-Backing Ivars | 属性背后的成员变量 |
| Property-Backing Methods | 属性背后的方法 |
| Pull ↓ | 下拉 ↓ |
| Push ↑ | 上推 ↑ |
| Push View Controller | 打开视图控制器 |
| Query Parameters | 查询参数 |
| Reminder | 提醒 |
| REST | REST |
| URL | 地址 |
| UTC | UTC |
| Firebase | Firebase |
| 📡  Network History | 📡  网络记录 |
| 🎟  App Delegate | 🎟  App 代理 |
| 🔑  Key Window | 🔑  主窗口 |
| 🌴  Root View Controller | 🌴  根视图控制器 |
| 💾  Preferences | 💾  偏好设置 |
| 🍪  Cookies | 🍪  Cookie |
| 💩  Heap Objects | 💩  堆对象 |
| 🔎  Address Explorer | 🔎  地址查看器 |
| 📌  Push Notifications | 📌  推送通知 |
| ⚠️  System Log | ⚠️  系统日志 |
| 📁  Browse Bundle Directory | 📁  浏览 Bundle 目录 |
| 📁  Browse Container Directory | 📁  浏览沙盒目录 |
| 📚  Runtime Browser | 📚  运行时浏览器 |
| 🔑  Keychain | 🔑  钥匙串 |
| Adding methods… | 添加方法… |
| Adding ivars… | 添加成员变量… |
| Adding properties… | 添加属性… |
| Adding class-to-protocol conformances… | 添加类到协议的遵循… |
| Adding protocol-to-protocol conformances… | 添加协议到协议的遵循… |
| Adding loaded images… | 添加已加载图像… |
| Save As… | 另存为… |
