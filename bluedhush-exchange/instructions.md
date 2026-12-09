# FLEX 全汉化任务书（FLEX-S1L1-20261209）

## §0 证据锚点（先对照，再动手）

### 0.1 基线（已验证，不许动）

- FLEX 上游基线 `63a6f58`（2026-06-11）；`libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`，arm64 单架构，install name `/usr/lib/FLEX.dylib`。
- 上一轮修复包 `FLEXTest-fix.deb` 1.0.0-2，518,078 B，SHA `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478`；内含 dylib 70,828 B，SHA `6b214905a6d6cd074fc4e1f56b6b3da26abeeecb2cf7ef2364a7f503504979c2`；Ai-TuTu 提交 `a21a45c`。
- Stage 1 修复真机已通过（2026-12-09 16:47–16:48 CST，`flex-stage1-fix-device-analysis.md`）：候选 A 证实（首次 show 前 keyWindow 就是 40×40 红球窗 level=2001 key=1），修法 A 有效（explorerWindow 440×956，工具栏 440×75），修法 B 有效（换玻璃 2 处），点选已证实（选中 `BDNearbyHeaderView {(0, 0), (440, 277)}`）。
- 本轮只做加法：修法 A/B 原样保留，FLEX 源码 0 改动，`libFLEX.dylib` 不重编。

### 0.2 真机已证实可用的功能（2026-12-09 16:52 三张截图）

- menu 点开：Globals 区（`UIApplication.sharedApplication`、`App Delegate`、`Key Window`、`Root View Controller`、`Cookies`）、`MISCELLANEOUS` 区（`UIPasteboard.generalPasteboard`、`UIScreen.mainScreen`、`UIDevice.currentDevice`、`NSURLSession.sharedSession`、`NSURLCache.sharedURLCache`、`NSNotificationCenter.defaultCenter` 等）、`PROCESS AND EVENTS` 区（`Network History`、`System Log`、`NSProcessInfo.processInfo`、`Heap Objects`、`Address Explorer`、`Runtime Browser`）、`APP SHORTCUTS` 区（`Browse Bundle Directory`、`Browse Container Directory`、`NSBundle.mainBundle`、`Preferences`、`Keychain`、`Push Notifications`，以及 Globals 行的重复快捷入口）。
- views 点开：`View Hierarchy Tree`，`Filter` 搜索框，层级树逐层展开（`UIWindow` → `UITransitionView` → `BluedBaseTabbarController` → `BluedNavigationController` → `BDNearbyBViewController` → `BDNearbyMenu` …），每行带 ⓘ 详情按钮。
- 右上角系统 `完成`（Done）按钮已是中文，不用翻。
- 待翻英文全部在上述截图中可见，本轮词典必须覆盖截图中出现的每一个界面词。

### 0.3 做法来源

- FLEX 没有中文语言包，界面串全是源码里的硬编码英文。本轮不改 FLEX 源码，改在我们自己的调用侧（`projects/flextest/`），用运行时遍历替换——与 S1F1 修法 B（遍历换玻璃）同一路数。
- 词典来源：从 63a6f58 源码只读抽取全部用户可见英文串（沙箱 `/root/flex-src`，只读 grep，不许写），逐条分类翻译，写进词典文件随代码提交。

## §1 任务：FLEX 界面全部汉化（调用侧运行时替换）

### 1.1 替换机制

- 新增汉化模块（例如 `FLEXI18N.h/.m`，放在 `projects/flextest/` 内），只做一件事：遍历给定的 view 层级，把系统控件上的英文按词典替换为中文。
- 覆盖的控件：`UILabel.text`、`UIButton` 各态 title、`UITextField.placeholder`、`UISearchBar.placeholder`、导航栏标题 label、`UITableViewCell` 的 `textLabel` / `detailTextLabel`（只改 `textLabel`，`detailTextLabel` 多为值，不翻）、`UISegmentedControl` 各段标题。
- 触发：show 后立即跑一次全量扫描；explorer 可见期间每 0.5 秒复扫一次（覆盖 push 新页、cell 懒加载、FLEX 内部刷新）；hide 后停表。定时器只在主线程跑，弱引用，不强持有任何 FLEX 对象，hide 时 invalidate。
- 扫描入口统一从 `explorerWindow` 开始（S1F1 已有该对象引用），不另建窗口，不另设 keyWindow。

### 1.2 词典（必须逐条落实，不许只翻 5 个词）

- 先从 FLEX 源码抽取：`grep -rn` 全部 `@"..."` 字面量，逐条分类为“翻”或“不翻”，分类结果写进任务结果文件附表。
- “翻”的范围：全部 FLEX 界面 chrome——工具栏 5 词、menu 各区标题与行标题、View Hierarchy Tree 标题与 Filter、对象详情页通用 chrome（标题、按钮、区头、占位文案）、Network History / System Log / File Browser 等子页通用 chrome、常见系统按钮（Cancel / Search / Edit / Save / Delete / Share / Copy / Done / Close / Back 等，凡 FLEX 自己写的）。
- “不翻”的范围（精确全串匹配天然排除，但必须在附表里逐条写明不翻的理由）：代码标识与类名（`UIApplication.sharedApplication`、`NSBundle.mainBundle`、`BDNearbyMenu`、`UIWindow`、`frame {(0, 0), (440, 956)}`）、属性名与属性值（`backgroundColor`、地址、指针值）、文件路径、URL、数字与单位、用户数据（用户名、聊天内容）。
- 截图中已见的词必须在词典里（对照 §0.2，逐个打勾）：menu、views、select、move、close、View Hierarchy Tree、Filter、MISCELLANEOUS、PROCESS AND EVENTS、APP SHORTCUTS、Network History、System Log、Heap Objects、Address Explorer、Runtime Browser、Browse Bundle Directory、Browse Container Directory、Preferences、Keychain、Push Notifications、Cookies、Key Window、Root View Controller、App Delegate。
- 统一译法（词典以此为准，不许自造第二套）：
  - menu 菜单；views 视图层级；select 点选；move 移动；close 关闭
  - View Hierarchy Tree 视图层级树；Filter 筛选
  - Globals 全局对象；MISCELLANEOUS 其他；PROCESS AND EVENTS 进程与事件；APP SHORTCUTS 应用快捷入口
  - Network History 网络记录；System Log 系统日志；Heap Objects 堆对象；Address Explorer 地址查看器；Runtime Browser 运行时浏览器
  - Browse Bundle Directory 浏览 Bundle 目录；Browse Container Directory 浏览沙盒目录；Preferences 偏好设置；Keychain 钥匙串；Push Notifications 推送通知；Cookies Cookie
  - Key Window 主窗口；Root View Controller 根视图控制器；App Delegate App 代理
  - Cancel 取消；Search 搜索；Edit 编辑；Save 保存；Delete 删除；Share 分享；Copy 复制；Done 完成
  - 其余词典条目由 Minis 按同一口径翻译，结果文件附完整对照表。

### 1.3 容错设计（用户明确要求，本轮硬指标，逐条验收）

- ㊀ 精确全串匹配才替换：控件文字与词典 key 一字不差才换；含 `.` `(` `)` `:` `/` `{` `}` 或像代码/类名/路径的串永不匹配（词典 key 本身全是纯界面词，双保险）。
- ㊁ 单条失败隔离：每一次替换包在 `@try/@catch` 里；一条抛异常只记一行日志并跳过该控件，不中断本次扫描，不抛到 FLEX，不影响其它控件。
- ㊂ 只读文字，不动结构：不改 frame、不调 `sizeToFit`、不改约束、不动 firstResponder、不改任何 FLEX 对象的属性（只改系统控件的 `text` / title / placeholder）。中文比英文长时，窄 cell 里允许截断显示省略号，不算缺陷（功能不受影响）。
- ㊃ 翻不出保持英文：词典缺失、匹配不上、替换失败，全部保持英文原样，功能照常。汉化是纯显示层，FLEX 任何功能（点选、层级树、Globals 行跳转、网络记录、日志）都不依赖被替换的文字。
- ㊄ 可观测：每次扫描记一行日志 `i18n scan replaced=<n> skipped=<n> dict=<总数>`；累计替换数记一行 `i18n total replaced=<n>`。`BHFlexTest.log` 里必须能看到这两类行。
- ㊅ 回滚：本包出问题直接重装 `FLEXTest-fix.deb` 1.0.0-2（Stage 1 修复版）即回退，不改 `libFLEX.dylib`、不动主工程、不动 `builds/`。

## §2 铁律（沿用 S1F1 ㉜–㉞，新增 ㊱–㊴）

- ㉜ 修法 A 在首次 show 之前（已满足，不许改顺序）；㉝ 调用侧运行时 only，0 swizzle、0 处 FLEX 类/方法修改；㉞ 本轮只做汉化，不加第三个修法、不自开下一轮。
- ㊱ FLEX 源码 0 改动：`/root/flex-src` 提交前后 `git status` 必须干净；`libFLEX.dylib` 不重编，三处 SHA 必须仍是 `ba7db9da…`（包内、vendor、TanTa 归档）。
- ㊲ 只改 `projects/flextest/`；不碰 `projects/bluedhush/`；不碰主插件；不碰 `builds/`。
- ㊳ 包名仍 `com.aitu.bluedhush.flextest`，版本升到 **1.0.0-3**；成品归档 `builds-flex/stage1/FLEXTest-i18n.{deb,dylib}`；不许覆盖 `stage1/FLEXTest.deb`、`stage1/FLEXTest-fix.deb`、`builds-flex/libFLEX.dylib`。
- ㊴ 词典文件必须随代码提交（Ai-TuTu 可见、可审）；结果文件必须附“已翻对照表 + 未翻清单（逐条理由）+ 源码抽取统计（共抽取 N 条，翻 M 条，不翻 K 条）”。

## §3 沙箱验收（Minis 自验 + 父侧独立复验）

- 编译 0 error；`EXIT=0`；构建日志全文归档。
- Ai-TuTu 提交只改 `projects/flextest/`，diff 逐项对 §1.1/§1.2/§1.3：词典文件在列、扫描触发点在列、容错四条（㊀–㊃）在代码里找得到对应实现（行号引用）。
- deb 解开核对：control（包名、版本 1.0.0-3、arm64、依赖 mobilesubstrate）、filter 只含 `com.danlan.xiaolan`、dylib arm64 单架构、无 FLEX 链接依赖、二进制字符串里 `i18n scan` 与词典中文串齐全。
- 未覆盖项 SHA 复核：`FLEXTest.deb`（`c8e53c1e…`）、`FLEXTest-fix.deb`（`4bea5a2c…`）、`libFLEX.dylib`（`ba7db9da…`）、`builds/` 探针三件套全部未变。
- 结果文件数字逐项实测复核（行数、大小、SHA、提交时间），错的记下来，不许抄 Minis 自己的数当结论。

## §4 交付

- 结果文件：`bluedhush-exchange/results/task-flex-stage1-i18n.md`（全文，含 §3 全部核对值、词典统计、已翻对照表、未翻清单）。
- 构建日志：`bluedhush-exchange/results/task-flex-stage1-i18n-build.log`（全文，134 行左右，含 `EXIT=0`）。
- 代码推 Ai-TuTu `projects/flextest/`，记提交 hash 与时间。
- 成品归档 TanTa `builds-flex/stage1/FLEXTest-i18n.deb` + `FLEXTest-i18n.dylib`，记大小与 SHA-256。
- C-2① 与汉化效果全部待真机：结果文件一律写“待真机”，不许提前写“汉化完成/能用了”。

## §5 真机步骤（给 Arue，8 步，测完把日志与截图发回）

1. 杀掉 Blued 进程重进（保证新包加载）；点红色 FLEX 球打开。
2. 看工具栏：menu / views / select / move / close 是否已是中文。
3. 点 menu：Globals 区、MISCELLANEOUS 区往下翻到 PROCESS AND EVENTS、APP SHORTCUTS，各截一张，看区标题与行标题是否中文。
4. 点 views：看标题是否“视图层级树”、搜索框是否“筛选”，层级树点开一行看 ⓘ 详情页。
5. 点一行 Globals（例如 Key Window）进详情页，看标题与按钮是否中文，返回是否正常。
6. 开关 3 次（close 再 open），每次都看工具栏是否仍是中文、有无闪退。
7. 导出完整 `BHFlexTest.log`（从启动开始，含 `i18n scan` 行），连同截图发回。
8. 若闪退或功能打不开：立即重装 `FLEXTest-fix.deb` 1.0.0-2 恢复，把日志发回，不要反复重装新包。
