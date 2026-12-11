# 任务书：REV28-1 探针修正轮（REV28-1-FIX1）

Tag: `REV28-1-FIX1`
task_revision: `REV28-1-FIX1`
宿主：Blued 7.50.3（脱壳 Mach-O，见 §0.4）
基线：Ai-TuTu `projects/bluedhush/` **origin/main 实际 HEAD `b31dd517bf88f4ebf501a551dbcf8ffc7330524f`**（REV28-1 探针段已并入 main，旧基线 `590b091f` 已失效）；执行前复核实际 HEAD，不符即停并报告，不得用别的基线硬编（R26M1 M1 教训）
新 build tag：`074R28A1F1`；boot 行必须为 `build=074R28A1F1`
归档：主报告 `bluedhush-exchange/results/rev28-1-fix1-probe.md`，执行完立即推 GitHub，不等审查；三件套归档 `bluedhush-exchange/builds/`（覆盖式命名 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号）
任务性质：**只修探针实现，使其符合已批准的原任务书（`task-rev28-1-appchain-taskbook.md`，REV28-1-REV1）§3.1，不扩大调查范围；零修法、零修法落点、零行为修改。** 本轮不重做静态调查，只按 §3 更正报告三处表述。

## §0 证据锚点（只读对照，不靠猜）

1. **REV28-1 静态调查已交回并验收，静态成果保留**：接收者类型 `BDNearbyHeaderView` 属性表原文、ImageCorner / BDAdAutoTrackExposure 两分类元数据原文、`bd_setFrame:` 编码与 selref 原文、递归可能性未排除、整链部分闭合。结果报告 `results/rev28-1-appchain.md`，TanTa commit `a414d01`。以上结论本轮不重查、不改写（§3 三处表述更正除外）。
2. **探针包 `074R28A1` 验收不可交付，2 fatal**（验收报告 `rev28-1-verification-summary.md`）：
   - F1：`setHeight:` 被装到 `UIView` 且不筛选。原任务书 §3.1 授权的是 `-[BDNearbyHeaderView setHeight:]`；ImageCorner 宿主类未证实，装通用类与停装 `bd_setFrame:` 的理由（通用类、影响面不可控）自相矛盾。
   - F2：`insideChain` 入口赋值后不清零，第一次 synchronize 之后恒为 1，同周期成组不可信。
3. **另有 medium**：P1-B 旧 14 个 hook 全保留，超出原任务书 §3.1 范围，且原报告 §11「只装两个」表述不实；原报告 §2.2 缺两桩 selref 原文；`owner_probe` 把预期写成实测；`bd_setFrame:` 编码「与 objc_meta 一致」应为「与 P1 §9 断言一致（objc_meta 实测 0 行）」。
4. **宿主二进制身份同原任务书 §0.8**：Blued 7.50.3，arm64 单架构，cryptid=0，UUID `5011EF41-3065-3A51-9104-C30C54190D58`，Mach-O 161,699,808 B，SHA-256 `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`，脱壳 IPA 在 Altare 沙箱 `/root/blued7503.ipa`（SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`）。动手前复核，任一项不符即停；二进制不推 TanTa、不拷出沙箱。
5. **冻结口径不变**：白块仍 277pt，目标只写 168pt（277−109）；生产公式 48/48 同对象同周期已闭合，不重采；递归可能性未排除，整链部分闭合；五条未确认边、H1 拆分、ivar offset 456/464 等按修正附录口径，本轮不触碰、不改写。

## §1 修正要求一：setHeight: 改装 BDNearbyHeaderView（修 F1）

1.1 安装前先运行时解析：用 `class_getMethodImplementation` 取 `BDNearbyHeaderView` 上 `setHeight:` 的实际 IMP，用 `method_getTypeEncoding`（对 `class_getInstanceMethod` 结果）取实际编码原文；编码与预期 `v@:d` 做结构比对（归一化偏移后比对，不得精确字符串比对、不得全局删数字），通过才装；不符拒绝安装并记录预期编码、实际编码、`sim_match=0` 与停止决定。
1.2 安装方式须只影响 `BDNearbyHeaderView` 及其子类：`setHeight:` 若只是继承来的（分类挂在父类），用 `class_addMethod` 在 `BDNearbyHeaderView` 本类加 replacement、orig 保存解析到的 IMP；若 `BDNearbyHeaderView` 本类已有自己的方法（以 `class_copyMethodList` 核实），只对本类那条 Method 做 `method_setImplementation` 并保存 orig。**严禁装 `UIView` 或任何通用类，严禁对继承来的 Method 对象做 `method_setImplementation`**（那会改父类/分类的方法表，影响面失控，正是 F1 的错法）。
1.3 replacement 只记录后原样调用 orig：记录 recv 地址、recv 类名、h、insideChain、seq（seq 规则见 §2）；入口日志首行先记（新 hook 首行先记入口日志的铁律）；参数不改、返回值与调用顺序不变、不改任何布局行为。
1.4 报告须写明：解析到的 IMP 地址（运行时地址，并给出 slide 归一化后的偏移以便与静态 IMP `0x10192cfac` 对照）、编码原文、预期编码与 `sim_match`、`installed=1/0`、采用的安装方式（class_addMethod 或本类 Method 替换）、影响面为何可控（只覆盖 BDNearbyHeaderView 及其子类实例）。缺任一项，验收不通过。

## §2 修正要求二：insideChain 改窗口内有效（修 F2）

2.1 `synchronizeTopHeaderWithHeight:` 的 SYNC enter 时置位 insideChain 并绑定本次 seq；SYNC exit 时清零。嵌套调用用深度计数，只有最外层 exit 才清零；insideChain 只对与 SYNC enter 同一线程的 `setHeight:` 有效。
2.2 窗口外的 `setHeight:` 记 `insideChain=0` 且不带 seq（seq 记 0 或省略，二选一并在报告写明）；窗口内的记 `insideChain=1` 并带所绑定的 SYNC seq。
2.3 成组判读规则同原任务书 §3.3 口径：`insideChain=1` 且 h 与该次 synchronize 传入高度相等才成组；异常样本（时序对不上、对象对不上、h 不等、窗口外样本）单列、不过滤、不得拼进链里。
2.4 报告须给出日志字段定义（SYNC / SETHEIGHT 每行字段含义）与成组判读规则原文，并说明清零逻辑在源码哪一处（文件与函数名），供验收核对 F2 已修。

## §3 修正要求三：synchronize 不变、bd_setFrame: 继续停装、报告三处更正

3.1 synchronize 安装保持不变：`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`，日志标记 `R28.SYNC`，安装前编码核对照旧（预期 `v24@0:8d16`，结构比对、`sim_match`、`installed=1/0` 逐条记录）。
3.2 `bd_setFrame:` 继续停装，理由照旧：owner 为通用类方向、影响面不可控，按原任务书 §3.1(a) 与 §6 第 6 条停止。日志中 `BDSETFRAME` 无行属预期，报告须明说这是停装的预期结果，不是漏采。
3.3 报告不得再把 `owner_probe` 预期写成实测结果：本轮若真跑了 owner 探测，附原始日志行；没跑就写未跑。不得出现「owner_probe 显示……」而无原始日志行支撑的表述。
3.4 报告文字修正三处，在修正轮结果报告中逐处更正并注明更正原报告哪一节：
   - 原报告 §2.2「闭合」：二选一并说明理由——降为部分闭合；或补两桩（`0x106622540`、`0x1064da6c0`）selref 原文（引用地址、selref 槽内容、selector 字符串原文）后维持闭合。
   - `owner_probe` 表述（原报告 §3.1）：按 §3.3 更正，注明原表述无运行时证据。
   - `bd_setFrame:` 编码一致性表述（原报告 §4 第 2 项、§5）：更正为「与 P1 §9 断言一致（objc_meta 实测 0 行）」，不得再写「与 objc_meta 一致」。

## §4 修正要求四：P1-B 旧探针本轮停用、安装清单如实

4.1 P1-B 旧探针 hook 本轮停用：`BHProbeRev27P1B` 安装入口只记 inactive 日志（参照 R26M 的 `#if 0` 处置，源码保留不删）；REV28 段的安装不得挂在被停用的 P1-B 安装路径末尾，须有独立安装入口，确保停用旧探针不连带停掉本轮两个 hook。
4.2 新 build 日志中旧 tag `074R27P1B` 行数为 0；boot 行与 inactive 行若含旧 tag 字样，须单独注明并计数，不得混报为 0。报告给出计数方法（按什么字符串数、数的是日志还是 dylib）。
4.3 报告如实列明本 build 全部 active hook 清单（探针 active 应只有 SYNC 与 SETHEIGHT 两处，`bd_setFrame:` 停装、P1-B 旧 14 个 inactive 逐条列明），与报告自查表一致；不许再写「只装两个」而实际更多。既有插件功能 hook（CHAT-FIX-A1..A5 等）与探针 hook 分开列，注明未改动。
4.4 冻结文件 `BHChatLiveFix.m` / `BHFlex.m` / `BHRemove*.m` / `BHSettings*` 相对基线 diff 为空，报告给出 diff 核对结果；新写/改动的探针源码无 `109` 字面量（既有 `[BHRemove] y109` 诊断串不在此列，报告如实披露 dylib 内计数与来源，不得隐瞒）。
4.5 聊天回归只引用唯一表（路径 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`，SHA-256 `bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`），不复制内容、不写「本轮未闪」、不写「聊天回归已完整覆盖」；A1/A2 零调用是覆盖缺口的口径保留。

## §5 构建与交付

5.1 构建：Altare 沙箱，命令固定为：

```
make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64
```

5.2 三件套归档 TanTa `bluedhush-exchange/builds/`（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist` 覆盖式不带版本号）；报告写明三件套大小、SHA-256、dylib 内新 tag `074R28A1F1` 出现次数、旧 tag（`074R27P1B`、`074R26M1`）出现次数。
5.3 结果文件 `results/rev28-1-fix1-probe.md` 执行完立即推 GitHub 不等审查，报告写明 TanTa 推送 commit；源码提交 Ai-TuTu 并写明分支与 commit，合并 main 前后 HEAD 都写明。
5.4 报告必须包含：§0 基线与二进制身份复核；§1 setHeight: 解析与安装证据（§1.4 全项）；§2 insideChain 窗口逻辑与字段定义；§3 三处表述更正（注明原报告节号）；§4 active hook 全清单与旧 tag 计数、冻结文件 diff 结果；§5 构建与三件套清单；§6 聊天回归唯一表引用；§7 真机清单（§7）；§8 自查表（与 §4 清单一致）。只写观测事实与证据缺口，禁止提出、比较、推荐修法落点。

## §6 停止条件（沿用原任务书 §6 六条，出现任一立即停止，不得自行改写任务范围）

1. 同一对象同一调用周期无法取得公式各输入项；
2. `p_totalHeight` 的运行时值无法与静态公式对应；
3. `bd_statusBar_H` 的实际分支与报告推断不一致；
4. 发现存在未纳入的额外输入项或其他生产路径；
5. 为取得证据必须修改宿主行为或改变方法返回值；
6. 需要扩大到通用 UIKit 方法、全局布局 hook 或其他无关业务页面；
7. **新增**：`setHeight:` 在 `BDNearbyHeaderView` 上解析不到 IMP 或编码不符 → 停装该 hook 并如实报告（写明解析结果与编码原文），不许改装其他类兜底。

停止后只报告已取得的证据和具体阻塞项，不得猜一个来源交差。

## §7 真机清单（沿用原报告 §9 九步，tag 与查找项更新）

探针只采集不修，白块仍 277 属正常；覆盖安装，不卸载 Blued、不卸载 FLEXTest，测完不要求重装 REV22（只闪退回滚时才提）。九步：

1. 覆盖安装三件套（`BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`）；
2. 打开 Blued，确认插件悬浮球出现；
3. 进「身边」页，等 3 秒；
4. 下拉刷新 2 次；
5. 点进同城页，等 3 秒；
6. 回到身边页，等 3 秒；
7. 在身边页左滑 3 次（每次滑完等 1 秒）；
8. 做一次身边 dump；
9. 导出完整日志发回。

日志查找项：boot 行 `build=074R28A1F1`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 recv 类名为 `BDNearbyHeaderView`；`insideChain` 字段（窗口内 1 带 seq、窗口外 0 不带 seq）；`BDSETFRAME` 无行属预期（停装）；旧 tag `074R27P1B` 行数为 0（boot/inactive 行除外须注明）。

## §8 铁律

- 只读定点：只采本任务书 §1–§3 的量，不改返回值、不改调用顺序、不改布局、不猜接收者、不猜宿主类。
- 同一方法只装一套 hook；新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；`BHLog` 格式/参数不匹配即致命。
- 同刻成组：同一对象、同一调用周期的数据才能拼成一条链；异常样本不过滤。
- 跨任务纪律：本 build 不得与 REV28-2/3/4 的 build 同时安装、同时运行；执行前确认当前运行的探针版本，确保同一宿主方法没有两套 hook；不得为共用采样批次叠加重复 hook。
- 证据等级分开写：静态已证实 ≠ 运行时已证实 ≠ 整链闭合；递归可能性未排除，整链维持部分闭合，不得因本轮探针修好就升级闭合判定。
- 本任务不授权修法、不授权修法落点、不授权超出 §1–§3 的探针；结果交父侧独立验收，0 fatal 才发 Arue 真机跑。
