# 任务书：REV28-1 探针小修正轮（REV28-1-FIX2）

Tag: `REV28-1-FIX2`；build tag `074R28A1F2`，boot 行必须为 `build=074R28A1F2`
基线：Ai-TuTu `projects/bluedhush/` **origin/main 实际 HEAD `bf505962bcc806f89c84baf1f04edc8db610a52a`**；执行前复核实际 HEAD，不符即停并报告，不得用别的基线硬编
归档：主报告 `bluedhush-exchange/results/rev28-1-fix2-probe.md`，执行完立即推 GitHub，不等审查；三件套归档 `bluedhush-exchange/builds/`（覆盖式命名 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`，不带版本号）
任务性质：**只修验收报告的两个 medium，不动其他任何东西；零修法、零修法落点、零行为修改。**

## §0 证据锚点

1. REV28-1-FIX1 验收**有条件可交付，0 fatal / 2 medium / 7 low**；上轮 2 fatal（setHeight: 装通用类、insideChain 不清零）已真修。验收报告 `rev28-1-fix1-verification-summary.md`，本轮只取其中 M1/M2 两条，其余 low 不在本轮范围、不顺手改。
2. M1：`P2F1SlideOf` 现算 `imp − 0x100000000`，不是 slide 归一化；`static_imp_match` 拿运行时地址直等静态 `0x10192cfac`，ASLR 下永假。真机跑完也证明不了解析到的 IMP 就是 ImageCorner 那条，FIX1 任务书 §1.4 对照项落空。
3. M2：报告 §4.1 披露了 `BHProbeP1Install()` / `BHProbeBundleInstall()` 仍 active，但标题与 §8 自查表仍写「探针 active 只有 SYNC + SETHEIGHT 两处」，且计数写 P1 6 处 / Bundle 7 处，源码实为各 5 处。两组均为既有行为、与 SYNC/SETHEIGHT 无同方法重叠，故不升 fatal，但口径必须更正。
4. 冻结口径不变：白块仍 277pt，目标只写 168pt（277−109）；生产公式 48/48 已闭合不重采；递归可能性未排除，整链部分闭合；五条未确认边、H1 拆分、ivar offset 456/464 按修正附录口径，本轮不触碰、不改写。宿主二进制身份同 FIX1 任务书 §0.4，动手前复核，不符即停；二进制不推 TanTa、不拷出沙箱。

## §1 修正一：slide 换算改正确归一化（修 M1）

1.1 运行时 IMP 减去 Blued 主二进制 slide 得到静态地址，再与 `0x10192cfac` 比对。slide 用 `_dyld_get_image_vmaddr_slide` 对主镜像取得（或等价可靠方式，报告写明用了哪种、如何确认是主镜像）；禁止再用 `imp − 0x100000000` 冒充归一化。
1.2 日志同一行（或紧邻行）同时打：运行时 IMP、slide、归一化地址（`imp − slide`）、`static_imp_match` 结果（归一化地址与 `0x10192cfac` 是否相等）。字段名在报告中逐项定义。
1.3 报告 §1.4 对应字段按新口径写：运行时 IMP、slide、归一化地址、与静态 `0x10192cfac` 的比对结果；并注明 FIX1 报告该字段作废原因（旧换算非归一化、`static_imp_match` 永假，旧值不得再引用为对照证据）。
1.4 只改换算与日志字段；解析、编码比对、安装方式一律不动（见 §3）。slide 取不到或主镜像确认不了时，`static_imp_match` 记为不可确认并如实报告，不得用旧算法兜底、不得猜。

## §2 修正二：active hook 清单如实列全（修 M2）

2.1 报告 active hook 清单如实列全，逐项列方法名，计数以源码实际为准并注明核对方式（文件 + 安装调用处）。预期口径（与源码不符以源码为准并报告差异）：`BHProbeP1Install` 5 处（`+cellHeight`、`heightForRow`、`numberOfRows`、`p_shouldShowRecommendModule`、`setNearbySceneMatchingModelArray:`）；`BHProbeBundleInstall` 5 处（`heightForHeader`、`heightForFooter`、`initWithCoder:` 过滤、`beginRefreshing`、`cellForRow`）；外加本轮 SYNC、SETHEIGHT 两处。既有插件功能 hook（CHAT-FIX-A1..A5 等）分开列，注明未改动。
2.2 删掉一切「探针 active 只有两处」类表述（含 §4.1 标题式说法与自查表）；自查表与清单逐项一致，计数对得上。
2.3 报告明说：P1/Bundle 两组是既有行为（本轮未新增、未扩大、源码未改动，diff 为空须核对），与 SYNC/SETHEIGHT 无同方法重叠；`initWithCoder:` 是在定义类方法表上替换、靠类名过滤记录，属既有通用面 hook，披露时点名。
2.4 本轮只改报告口径，不停用、不改动 P1/Bundle 两模块源码。

## §3 其余全部保持 FIX1 现状

3.1 `setHeight:` 装 `BDNearbyHeaderView` 方式不变：运行时解析 IMP 与编码、结构比对 `v@:d`、不符停装不兜底；`definesSelf=0` 走 `class_addMethod` 且 orig 保存解析到的 IMP，`definesSelf=1` 只换本类 Method；严禁装 `UIView` 或任何通用类，严禁对继承 Method 做 `method_setImplementation`；replacement 只记录后原样调 orig。
3.2 insideChain 窗口逻辑不变：SYNC enter 置位绑 seq（最外层）、exit 深度减到 0 才清零、pthread TLS 同线程有效；窗口外 `insideChain=0` 且 `seq=0`；成组判读规则同 FIX1 §2.3，异常样本单列不过滤。
3.3 synchronize 安装不变（`-[BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:]`，标记 `R28.SYNC`，编码核对照旧）；`bd_setFrame:` 继续停装，`BDSETFRAME` 无行属预期，报告明说不是漏采；`owner_probe` 未跑就写未跑，不得把预期写成实测。
3.4 P1-B 继续停用（`#if 0` 包实现体、入口只记 inactive、源码保留，独立入口不连带本轮两 hook）；新日志旧 tag `074R27P1B` 行数为 0，boot/inactive 行含旧 tag 字样须单独注明计数。
3.5 冻结文件 `BHChatLiveFix.m` / `BHFlex.m` / `BHRemove*.m` / `BHSettings*`（含头文件）相对基线 diff 为空，报告给出核对结果；新写/改动的探针源码无 `109` 字面量（既有 `[BHRemove] y109` 诊断串如实披露 dylib 内计数与来源）。
3.6 聊天回归只引用唯一表（路径 `~/workspace/goals/bluedhush/hidden_files/chat-regression-coverage-table.md`，SHA-256 `bdea0583fee5212cd658800e9b800fdcb29729ec188d5a1d38fd7b4e059d5fc1`），不复制内容、不写「本轮未闪」、不写「聊天回归已完整覆盖」；A1/A2 零调用是覆盖缺口的口径保留。

## §4 构建与交付

4.1 构建：Altare 沙箱，命令固定为 `make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64`（沙箱约束需加参数时在报告披露，不得隐瞒）。
4.2 三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖式不带版本号；报告写明三件套大小、SHA-256、dylib 内新 tag `074R28A1F2` 出现次数、旧 tag（`074R27P1B`、`074R26M1`、`074R28A1`、`074R28A1F1`）出现次数与来源。
4.3 结果文件 `results/rev28-1-fix2-probe.md` 执行完立即推 GitHub 不等审查，报告写明 TanTa 推送 commit；源码提交 Ai-TuTu 并写明分支与 commit，合并 main 前后 HEAD 都写明。
4.4 报告必须包含：基线与二进制身份复核；§1 新归一化字段与 FIX1 字段作废说明；§2 active 全清单与自查表；§3 保持项核对（冻结 diff、旧 tag 计数）；构建与三件套清单；聊天回归唯一表引用；真机清单（§6）；自查表。只写观测事实与证据缺口，禁止提出、比较、推荐修法落点。

## §5 停止条件（沿用 FIX1 任务书 §6 七条，出现任一立即停止，不得自行改写任务范围）

1. 同一对象同一调用周期无法取得公式各输入项；
2. `p_totalHeight` 的运行时值无法与静态公式对应；
3. `bd_statusBar_H` 的实际分支与报告推断不一致；
4. 发现存在未纳入的额外输入项或其他生产路径；
5. 为取得证据必须修改宿主行为或改变方法返回值；
6. 需要扩大到通用 UIKit 方法、全局布局 hook 或其他无关业务页面；
7. `setHeight:` 在 `BDNearbyHeaderView` 上解析不到 IMP 或编码不符 → 停装该 hook 并如实报告（写明解析结果与编码原文），不许改装其他类兜底。

停止后只报告已取得的证据和具体阻塞项，不得猜一个来源交差。

## §6 真机清单（沿用九步，tag 与查找项更新）

探针只采集不修，白块仍 277 属正常；覆盖安装，不卸载 Blued、不卸载 FLEXTest，测完不要求重装 REV22（只闪退回滚时才提）。九步：1. 覆盖安装三件套；2. 打开 Blued，确认插件悬浮球出现；3. 进「身边」页，等 3 秒；4. 下拉刷新 2 次；5. 点进同城页，等 3 秒；6. 回到身边页，等 3 秒；7. 在身边页左滑 3 次（每次滑完等 1 秒）；8. 做一次身边 dump；9. 导出完整日志发回。

日志查找项：boot 行 `build=074R28A1F2`；`R28.SYNC` 行；`R28.SETHEIGHT` 行且 recv 类名为 `BDNearbyHeaderView`；安装行运行时 IMP、slide、归一化地址与 `static_imp_match` 结果行；`insideChain` 字段（窗口内 1 带 seq、窗口外 0 且 seq=0）；`BDSETFRAME` 无行属预期（停装）；旧 tag `074R27P1B` 行数为 0（boot/inactive 行除外须注明）。

## §7 铁律

- 只读定点：只改 §1 换算与 §2 报告口径，不改返回值、不改调用顺序、不改布局、不猜接收者、不猜宿主类。
- 同一方法只装一套 hook；新 hook 首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；`BHLog` 格式/参数不匹配即致命。
- 跨任务纪律：本 build 不得与 REV28-2/3/4 的 build 同时安装、同时运行；执行前确认当前运行的探针版本，确保同一宿主方法没有两套 hook；不得为共用采样批次叠加重复 hook。
- 证据等级分开写：静态已证实 ≠ 运行时已证实 ≠ 整链闭合；递归可能性未排除，整链维持部分闭合，不得因本轮修正就升级闭合判定。
- 本任务不授权修法、不授权修法落点、不授权超出 §1–§2 的改动；结果交父侧独立验收，0 fatal 才发 Arue 真机跑。
