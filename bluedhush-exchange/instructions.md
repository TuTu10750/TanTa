# 任务书：REV28-1 探针小修正轮（REV28-1-FIX3）

Tag: `REV28-1-FIX3`；build tag `074R28A1F3`，boot 行必须为 `build=074R28A1F3`
基线：Ai-TuTu `projects/bluedhush/` **origin/main 实际 HEAD `30c1d2f568eb454190ac0e3ec751164e3f8158eb`**；执行前复核实际 HEAD，不符即停并报告，不得用别的基线硬编
归档：主报告 `bluedhush-exchange/results/rev28-1-fix3-probe.md`，执行完立即推 GitHub，不等审查；三件套归档 `bluedhush-exchange/builds/`（覆盖式命名 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号）
任务性质：**只修 FIX2 验收的新 medium 一处，其余全部不动；零修法、零修法落点、零行为修改。**

## §0 证据锚点

1. REV28-1-FIX2 验收**有条件可交付，0 fatal / 1 medium / 7 low**；FIX1 两条（M1 slide 真归一化、M2 active 清单 12 处口径）已真修。验收报告 `rev28-1-fix2-verification-summary.md`，本轮只取其中新 M1 一条，其余 7 low 不在本轮范围、不顺手改。
2. 新 M1：`P2F1MainImageSlide()` 把主镜像路径拷进函数内局部数组 `char mainPath[1024]`，再把 `pathOut` 指向该局部数组后返回（`BHProbeRev28F1.m` 第 44、53 行）；调用方在函数返回后、且又调用了 `P2F1NormIMP()` 之后，才用该指针打日志 `main_image=`。这是悬垂栈指针、未定义行为：`main_image=` 原文可能乱码或为 `(null)`，极端情况有崩溃风险。`slide_ok` 与 slide/归一化/`static_imp_match` 字段在函数内算好、不受影响，故不升 fatal；但安装路径上的内存安全问题必须发包前修。
3. 冻结口径不变：白块仍 277pt，目标只写 168pt（277−109）；生产公式 48/48 已闭合不重采；递归可能性未排除，整链部分闭合；五条未确认边、H1 拆分、ivar offset 456/464 按修正附录口径，本轮不触碰、不改写。宿主二进制身份同 FIX2 任务书 §0.4，动手前复核，不符即停；二进制不推 TanTa、不拷出沙箱。

## §1 修正：消除 `main_image` 悬垂栈指针（修新 M1，唯一改动）

1.1 `P2F1MainImageSlide()` 不得把 `pathOut`（或任何出参/返回值）指向函数内局部数组或局部变量后返回。改法三选一，报告写明用了哪种：①路径拷贝进 `static` 缓冲；②拷贝进调用方提供的缓冲（生命周期覆盖日志打印）；③在函数内直接完成日志行拼装。直接返回 `_dyld_get_image_name(0)` 原指针（dyld 持有）亦可，须在报告注明指针来源与生命周期依据。
1.2 日志字段不变：`main_image=` 字段名与位置不变，原文须为真实主镜像路径（与 `_dyld_get_image_name(0)` 返回一致）；同行其余字段（运行时 IMP、slide、`slide_ok`、归一化地址、`norm_ok`、`static_imp_match`）字段名与计算一律不动。
1.3 自查（报告必须贴出）：①grep 探针源码确认无「return 局部数组 / `&`局部变量 / 出参指向局部变量」模式，贴 grep 命令与结果；②改动 diff 原文（相对基线 `30c1d2f5…`，逐文件）；③确认 `BHLog` 格式串与参数仍逐项匹配。
1.4 只改路径指针的存储/传递方式；slide 取得方式、主镜像确认（路径含 `"Blued"`）、归一化计算、解析、编码比对、安装方式一律不动（见 §2）。

## §2 其余全部保持 FIX2 现状

2.1 slide 归一化不变：`_dyld_get_image_vmaddr_slide(0)` 取主镜像 slide，`norm_addr = imp − slide`，与静态 `0x10192cfac` 比对得 `static_imp_match`；主镜像确认不了记 `norm_ok=0`、无旧算法兜底、不猜；FIX1 旧字段作废注明保留。
2.2 active 清单口径不变：12 处 = P1 5 + Bundle 5 + SYNC/SETHEIGHT 2，逐项方法名同 FIX2 报告 §2.1；无「探针 active 只有两处」表述；P1/Bundle 两模块源码未改动（diff 为空须核对）；`initWithCoder:` 通用面点名披露保留；既有功能 hook（CHAT-FIX-A1..A5 等）分开列、注明未改动。
2.3 `setHeight:` 装 `BDNearbyHeaderView` 方式不变：运行时解析 IMP 与编码、结构比对 `v@:d`、不符停装不兜底；`definesSelf=0` 走 `class_addMethod` 且 orig 保存解析到的 IMP，`definesSelf=1` 只换本类 Method；严禁装 `UIView` 或任何通用类，严禁对继承 Method 做 `method_setImplementation`；replacement 只记录后原样调 orig。
2.4 insideChain 窗口不变：SYNC enter 置位绑 seq（最外层）、exit 深度减到 0 才清零、pthread TLS 同线程有效；窗口外 `insideChain=0` 且 `seq=0`；异常样本单列不过滤。synchronize 安装不变（`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`，标记 `R28.SYNC`）。
2.5 `bd_setFrame:` 继续停装，`BDSETFRAME` 无行属预期，报告明说不是漏采；`owner_probe` 未跑就写未跑。P1-B 继续停用（`#if 0` 包实现体、入口只记 inactive、源码保留）；新日志旧 tag `074R27P1B` 行数为 0，boot/inactive 行含旧 tag 字样须单独注明计数。
2.6 冻结文件 `BHChatLiveFix.m/.h` / `BHFlex.m/.h` / `BHRemove*.m/.h` / `BHSettings*.m/.h` / `BHSettingsKeys.h` 相对基线 diff 为空，报告给出核对结果；新写/改动的探针源码无 `109` 字面量（既有 `[BHRemove] y109` 诊断串如实披露 dylib 内计数与来源）。
2.7 聊天回归只引用唯一表（路径 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`，SHA-256 `bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`），不复制内容、不写「本轮未闪」、不写「聊天回归已完整覆盖」；A1/A2 零调用是覆盖缺口的口径保留。

## §3 构建与交付

3.1 构建：Altare 沙箱，命令固定为 `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64`（沙箱约束需加参数时在报告披露，不得隐瞒）。
3.2 三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖式不带版本号；报告写明三件套大小、SHA-256、dylib 内新 tag `074R28A1F3` 出现次数、旧 tag（`074R27P1B`、`074R26M1`、`074R28A1`、`074R28A1F1`、`074R28A1F2`）出现次数与来源。
3.3 结果文件 `results/rev28-1-fix3-probe.md` 执行完立即推 GitHub 不等审查，报告写明 TanTa 推送 commit；源码提交 Ai-TuTu 并写明分支与 commit，合并 main 前后 HEAD 都写明。
3.4 报告必须包含：基线与二进制身份复核；§1 改法说明 + grep 自查 + diff 原文；§2 保持项核对（active 12 处清单、冻结 diff、旧 tag 计数）；构建与三件套清单；聊天回归唯一表引用；真机清单（§5）；自查表。只写观测事实与证据缺口，禁止提出、比较、推荐修法落点。

## §4 停止条件（沿用 FIX1 任务书 §6 七条，出现任一立即停止，不得自行改写任务范围）
1. 同一对象同一调用周期无法取得公式各输入项；
2. `p_totalHeight` 的运行时值无法与静态公式对应；
3. `bd_statusBar_H` 的实际分支与报告推断不一致；
4. 发现存在未纳入的额外输入项或其他生产路径；
5. 为取得证据必须修改宿主行为或改变方法返回值；
6. 需要扩大到通用 UIKit 方法、全局布局 hook 或其他无关业务页面；
7. `setHeight:` 在 `BDNearbyHeaderView` 上解析不到 IMP 或编码不符 → 停装该 hook 并如实报告（写明解析结果与编码原文），不许改装其他类兜底。
停止后只报告已取得的证据和具体阻塞项，不得猜一个来源交差。

## §5 真机清单（沿用九步，tag 与查找项更新）

探针只采集不修，白块仍 277 属正常；覆盖安装，不卸载 Blued、不卸载 FLEXTest，测完不要求重装 REV22（只闪退回滚时才提）。九步：1. 覆盖安装三件套；2. 打开 Blued，确认插件悬浮球出现；3. 进「身边」页，等 3 秒；4. 下拉刷新 2 次；5. 点进同城页，等 3 秒；6. 回到身边页，等 3 秒；7. 在身边页左滑 3 次（每次滑完等 1 秒）；8. 做一次身边 dump；9. 导出完整日志发回。
日志查找项：boot 行 `build=074R28A1F3`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 recv 类名为 `BDNearbyHeaderView`；安装行运行时 IMP、slide、归一化地址与 `static_imp_match` 结果行；`main_image=` 原文须为真实主镜像路径（非乱码、非 `(null)`）；`insideChain` 字段（窗口内 1 带 seq、窗口外 0 且 seq=0）；`BDSETFRAME` 无行属预期（停装）；旧 tag `074R27P1B` 行数为 0（boot/inactive 行除外须注明）。

## §6 铁律

- 只读定点：只改 §1 路径指针存储/传递，不改返回值、不改调用顺序、不改布局、不猜接收者、不猜宿主类。
- 同一方法只装一套 hook；新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；`BHLog` 格式/参数不匹配即致命。
- 跨任务纪律：本 build 不得与 REV28-2/3/4 的 build 同时安装、同时运行；执行前确认当前运行的探针版本，确保同一宿主方法没有两套 hook；不得为共用采样批次叠加重复 hook。
- 证据等级分开写：静态已证实 ≠ 运行时已证实 ≠ 整链闭合；递归可能性未排除，整链维持部分闭合，不得因本轮修正就升级闭合判定。
- 本任务不授权修法、不授权修法落点、不授权超出 §1 的改动；结果交父侧独立验收，0 fatal 才发 Arue 真机跑。
