# 档案：BluedHush 逆向作业 — 新会话接手总纲（每次任务完成后更新）

> 这是本项目的唯一接手档案。**档案规则：每做完一次任务（结果回 + GPT 审查 + 下一任务书推上 GitHub），就把本文件第 1 节“当前状态”更新到最新，随同一推送上 GitHub。** 任何新会话、任何电脑端工具，只需一条指令——“读 TanTa 仓库 `bluedhush-exchange/HANDOFF.md`，按它接手”——就能无缝衔接，不需要旧会话的上下文。
>
> 你是接手执行的 agent。先按下面顺序读文件，读完向 Arue 复述“当前任务 + 阶段 + 三条铁规则”确认无误，再执行。不要凭旧会话的记忆猜，不要跳过这份档案直接动手。

## 1. 当前状态（最后更新：2026-12-10 23:27，R26M1 真机证据已验、GPT 第四轮裁决已出、REV27-P0 离线符号化在途；白块仍 277、109 未定位）
- **REV27-P0 离线符号化任务书已推 TanTa instructions.md（2026-12-10 23:27，tag `REV27-P0-OFFLINE-SYMBOLIZE`，task_revision `REV27-P0-REV1`）**：只做 P0——离线符号化 R26M1 的 32 个调用栈样本（H-PROD 25 行、H-APPLY 4 行、H-SWITCH-WRITE 相关 3 行，去重 37 帧），不编新探针、不编译、不产包、不真机。步骤：① 沙箱内定位并验 Blued 7.50.3 宿主 Mach-O（arm64、cryptid==0、UUID/SHA-256/大小）；② 先对偏移口径（读 `BHProbeRev26M.m` 打印格式串）；③ 逐帧映射（符号表 + ObjC 元数据 + IMP 范围 + 反汇编交叉确认，猜的不算）；④ 交付 `results/rev27-p0-symbol-map.md` + `results/rev27-p0-address-map.csv`（37 行，13 列），执行完立即推 GitHub。宿主二进制已定位：脱壳 IPA 在沙箱 `/root/blued7503.ipa`（247,569,909 B，SHA-256 `0f77a037…14d946`），Ai-TuTu `projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa` 是同一文件（Git LFS 存）；任务书要求从 IPA 里解出 Mach-O 再逐项验过，二进制本身绝不推上 TanTa（公开仓库）。本轮不需要 Arue 装包。
- **GPT 第四轮裁决（2026-12-10 23:15–23:17，会话 28，`gpt-debate-r26m1-device-verdict.md`）**：**不批准修法，允许进入定点补证。** 三点校正：符号化是 P0 但不是全部（翻出 selector 后还要证它真生产了 109、真写进身边页、只影响身边页）；H1 是“未判别、搁置”不是死（不再等无卡片对照，只靠调用链判）；`bd_setFrame:` 不能当修法落点（只是最终写入入口）。subtract-109 需两个 selector（生产 + 应用）+ 页面隔离 + 回归，目标 168pt（277−109），不是 176；三条停止条件全保留，新增一条（生产/应用路径无法分别确认、或只能改通用 UIView / UIScrollView 层则不批）。下轮命名 `REV27-SELECTOR-AND-DATAFLOW-CLOSURE`：P0 离线符号化（先做，不用 Arue 装包）→ P1 生产路径 → P2 应用路径 + 宿主/插件分离 → P3 refreshUI 写入点 → P4 启动 A/B/C 同对象采样 → P5 V2 约束仅生产链指向时追 → P6 tab[1] 试键 + CG-1c。TopFix 四边约束已闭合（23:15 补发截图后 GPT 确认），不再补采；count=3 vs 1 不构成矛盾，不用追。P0 堵点：本地无 Blued 7.50.3 宿主二进制（`objc_meta` 无 IMP 地址不能反查；`bluedhush-work/asm` 是老师 dylib 切片），已由 Arue 确认沙箱有。
- **REV26-MERGED-PROBE 真机证据已验（2026-12-10 23:02–23:05，`r26m1-device-analysis.md`）**：**109 仍未定位到代码来源，证据不够批修法。** 五项：CITY-GATE 门控成立（左滑 4 次进同城、4 次返回，tab[1] 身份未确认、CG-1c 快照未采到）；H-PROD 未定位（total−footer−top=109 在 10/10 行成立，但只有稳态 C 的 10 行，调用栈全是没名字的地址）；H-APPLY 写入口确认是 `bd_setFrame:`，但 BVC 侧具体方法未确认，且两次高度变化写入混进了我们自己的 `BHProbeAdsModel`；H-SWITCH-WRITE 写入时机在 refreshUI（0→101），内部具体方法未定位；H1 未判别（无无卡片态对照）。白块仍 277，0 闪退。Arue 2026-12-10 23:11 确认：插件开着卡片一直被杀成白块，自然无卡片态碰不到（H1 对照记碰不到）；TopFix 在 FLEX 里不会开；他都是直接覆盖安装，嫌换来换去麻烦——以后别让他反复换 REV22，只闪退回滚时提。23:15 他补发 TopFix 约束截图：4 条全是内层表贴 TopFix 四条边，无高度约束，与 REV26-PRE 一致。
- **REV26-MERGED-PROBE-REV1 沙箱侧已交付（2026-12-10 20:35）**：build `074R26M1`（只读探针，修法 0 行）。代码 Ai-TuTu 分支 `rev26m1` 提交 `38919f9` + fix `be12458`，main 合并 `ea06f49` → `c59f71f`；**实际构建基线是 main `1d031a9`，任务书写的 `7e111ecf` 经核验是它的祖先（两者之间只有 BUILD-LOG），boot 串按任务书仍写 base=7e111ecf**。三件套在 `builds/`：deb 617,322 B `93bf8401…`、dylib 380,832 B `bbfbeb8d…`、plist 76 B。结果 `results/task-rev26-merged-probe.md` + 7 个附件。静态已确认：`totalHeight` 无 setter、`switchTopHeight` 无 setter（写入只能 `_switchTopHeight` ivar 直写）、`bd_setFrame:` 存在、HeaderView 只有 `hitTest:`。CITY-GATE / H-PROD / H-APPLY / H-SWITCH-WRITE / H1 全部等真机，未写任何“已定位”。真机按 instructions.md §17 跑，测完重装干净 REV22。


- **脱壳 IPA 已入库（2026-12-10 23:30）**：`Ai-TuTu/projects/bluedhush/assets/Blued-7.50.3-decrypted.ipa`（247,569,909 B，SHA-256 `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946`），用 **Git LFS** 存（GitHub 单文件 100MB 硬限，普通 blob 必被拒）。同目录 `README.md` 记来源与哈希。克隆仓库时若不想拉 248MB：`GIT_LFS_SKIP_SMUDGE=1 git clone …`，需要时再 `git lfs pull --include="projects/bluedhush/assets/*.ipa"`。沙箱本机副本 `/root/blued7503.ipa` 与它同一文件（哈希一致）。
- **干净回滚版 REV22**：三件套在 `~/workspace/your_files/` 根目录（deb 598,574 B、dylib 313,620 B、plist 76 B）。探针测完后应重装干净 REV22；再上一级回滚是 REV17。
- **REV23 已拒收（2026-12-10 12:10 独立验收：1 致命 1 中危 5 低危）**：永不交付、永不安装。致命原因：A1 的 expect 编码未归一化，A1 永远装不上。
- **REV23F1 聊天闪已真机证实修复（2026-12-10 12:48–12:50）**：实际压住的是 A4（p_baseHeaderHeight 234→0）+ A5（layoutSubviews 重藏 2 张卡）；A1/A2 各 0 调用，留覆盖缺口；白块仍 277。三件套在 `~/workspace/your_files/chat-flash-fix1-r23f1/`。
- **REV24 白块探针已独立验过并跑过真机（2026-12-10 14:00 验收：0 致命 0 中危 3 低危；真机 18:46）**：109 未定位；total−footer−top=109 在 46/46 行成立；12 候选全恒定；searchBarView 全程 nil 未测到；D1 sessionName 能区分会话（含小蓝情报局）；0 闪退；白块仍 277。三件套在 `~/workspace/your_files/white-109-hunt-r24/`。测完应重装干净 REV22——用户是否已重装未确认，不要写已重装。
- **同城左滑调查（2026-12-10 18:47–19:00）**：老师原版 Hush 5.19.4 对左滑什么都没做；Enhancer 2.20.3 用手势返 NO + contentOffset.x 钳 0 双保险禁了左滑（四重门控，页还在）；FLEX 已证实 BDNearbyScrollView delegate = BDNearbyBViewController。报告已推 TanTa `docs/same-city-swipe-investigation.md`（commit `d05501a5`）。
- **REV25 同城门控探针任务书已推 TanTa instructions.md（commit `c30a80f3`，tag `SAME-CITY-SWIPE-PROBE-20261210`，build tag `074R25-20261210`，base `a7102a2`，只探不修）**：但用户一张都没贴给 Minis，Minis 没跑。
- **REV26 白块调用链探针任务书已改到 REV1（93 行，SHA-256 `ecc7f468…`，tag `WHITE-109-CALLSTACK-PROBE-20261210-REV1`，build tag `074R26-20261210`），未推**：用户也没贴，Minis 没跑。
- **GitHub 调研（2026-12-10 19:00–19:15，8 个候选）**：Blued 专属为零，hook 计算型 header 高度 getter 无公开先例；最推荐 shenxiang11/NestedPaging（外层 plain 表 + tableHeaderView + 吸顶栏 + 横向分页，与身边页同构）；**109 假设 H1：109 = 隐藏场景匹配卡片行 101 + 8pt 间距**。
- **GPT 两轮裁决**：第一轮（19:06）需补证、暂不批准修法 hook，目标 168pt（277−109），不是 176；第二轮规划（19:21）修改后可执行，分甲类（FLEX 现抓）与乙类（等探针构建）。
- **甲类已全部完成（2026-12-10 19:16–19:54 CST，REV24 稳态快照）**：TopFix 自身 440×67（即 footer 67），4 条 Masonry 贴边约束、无 height 约束；HeaderView frame 440×277，唯一子视图 TopFix；外层表 C 项全部排除（sectionHeaderTopPadding 0、两个 estimated 高度 0、allowsHeaderViewsToFloat 记 UNAVAILABLE_IN_FLEX）；ScrollView frame 440×956、contentSize {880,956}、contentInset/adjusted 全 0、contentOffset {0,0}、safeAreaInsets {62,0,83,0}；BVC 为 BDNearbyBViewController、view.frame 440×956、additionalSafeAreaInsets 0、navigationBarHidden=1 且 frame (0,-106;440,44) hidden=YES、translucent=1；D1 场景匹配 cell 存在（hidden=1，frame 高≈0），内含 3 个 127×89 ItemView（x=15/148/281，y=6），布局 6+89+6=101 与 P3 的 +cellHeight 101 对上。GPT 第二层、第三层基本排除，109 只能在 totalHeight 生产链里。甲类已归档成 REV26-PRE/ 包 + MANIFEST（41 张截图，2026-12-10 19:57 完成；仅为稳态快照，不得冒充 A/B/C 时序证据）。
- **禁装版本**：REV19、REV18、REV16、REV14、REV12、REV10、REV9；REV21 已搁置作废。
- **当前待办（2026-12-10 23:27）**：REV27-P0 离线符号化在途（任务书已推 instructions.md，Minis 在沙箱内执行，不用 Arue 装包）；GPT 第三轮裁决已出（19:59，批准合并探针、不批修法），第四轮裁决已出（23:17，不批修法、允许定点补证）；REV25/REV26 原任务书均未执行，已并入 REV26-MERGED-PROBE（已交付、已跑真机、已验完）；**新 Minis 会话接手时先读本 §1，再读 instructions.md**。

## 2. 这是什么项目（一句话）

老师布置的课程作业：逆向拆解 BluedHush 插件（Blued 5.19.4，arm64 dylib），自制含其全部功能的工程；老师全权授权逆向（含授权码解锁部分的破解），仅限课程作业，**不得私自盈利分享**。宿主是 Blued 7.50.3 脱壳版，钩子按 7.50.3 验。机制调查已阶段性封存，下一阶段是 UI 收尾；-47（待实现的最小防撤回修复）继续冻结，P3（-47 决策）不具备条件。

## 3. 先读什么（按顺序，不要全量乱读）

1. 本文件（`bluedhush-exchange/HANDOFF.md`）——接手总纲 + 最新状态。
2. `bluedhush-exchange/plan.md` ——计划书全文（149KB，含全部历史 + 阶段图）。重点读：开头历史行（最新进展在行尾）、“一阶段 = 一个任务号”映射行、阶段 0（当前任务）那一段。
3. `bluedhush-exchange/instructions.md` ——**当前任务书全文必读**。里面有且仅有一个当前任务 + 项目规则 1–15 全文（每次覆盖都保留，只换任务内容）。执行只按这份文件，不按记忆。
4. `bluedhush-exchange/results/` 里最近 3 个结果文件（按任务号从大到小）——看上一轮的结论分级和未闭合项。
5. 沙盒自查：`ls /root/bluedhush/`（原版 dylib、project/、数据都在这里），确认沙盒可达、文件都在，再动手。

## 4. 工作流程（触发规则，不可改）

- Minis 已改为定时执行自动拉任务（Arue 2026-12-03 00:40 开启）：每轮拉一次最新 `instructions.md`，执行当前任务，推结果（`results/<任务名>.md`，有编包时推 `builds/`），回待命；Arue 睡觉期间也正常执行，除真机测试外。睡觉期间他无法点审批，已授权 Muse 自行审批通过已授权的循环常规操作（推任务书/计划书/结果文件、发 GPT 审查、watch 开关），不扩展到钱、删文件、分享等新动作。
- `instructions.md` 每次只含一个当前任务；`results/` 里已有的任务号不要重做；不要碰 `plan.md` 之外的历史记录。
- 结果文件命名：`results/task-XXX-<英文短名>.md`；只写本轮核验过的证据，每个结论分已证实/部分证实/未证实，事实与推断分开。
- 编包时：编译 `-j1`（沙盒约 2G 内存），release 加 `DEBUG=0`；交付给 Arue 的包只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式）；`builds/` 只留最新一份。
- 沙盒改动要同步回本地工程（Muse 那边会协调）；不要只改沙盒不留档。
- **档案更新是每轮收尾的一部分**：结果回 + GPT 审查通过 + 下一任务书推送时，同步更新本文件第 1 节（当前状态 + 档案更新记录，最新 3 次），随同一推送上 GitHub。不要只推任务书不更新档案。

## 5. 关键事实（核对用，错了就停下来问）

- 原版 dylib：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，2,826,832 字节，SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`，arm64，LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`。
- 关键地址（Mach-O 虚拟地址，__text 基址 0x4000）：`handleingGRPCPrivatePackage:` replacement 0x53b10、orig 槽 0x297518；`p_handlePushPackage:` replacement 0x51258、**orig 槽 0x297498（已证实为原始 IMP 保存槽，047 闭合）**、安装调用点 0x4f388（`_MSHookMessageEx`，x3 = 0x297498）；`recallType` getter 0x52c90；`setRecallType:` 0x52e14；`updateMessage:`（SessionService）0x53ff4、（MessageService）0x54284；`gji_updateMessage:` 0x5436c；`addMessages:` 0x53cd4。
- 工具链：Theos `/root/theos`，SDK iPhoneOS16.5.sdk；`libsubstrate.dylib` 缺失不卡编译。
- **绝不推原版 dylib 到公开仓库**（TanTa 是公开仓库）；结果中不复制完整原版二进制、可直接重建的二进制内容或大段原版实现代码，只留必要的分析证据、地址、短指令片段和哈希。
- 中文字符串在 dylib 内是 UTF-16LE 存储，核验中文串须按 UTF-16LE 原始字节查，UTF-8/`strings` 常规查法会误判为缺失。
- 主库文件名是账号 UID（如 `120159476DB.sqlite`），不是会话 sid；会话 sid 是 `BDMessageViewController.sessionId`（long long）。

## 6. 铁规则摘要（全文在 instructions.md，执行前逐条确认）

1. 写替换函数前先核 `objc_meta.txt` 的 types 行，禁默认 `void(id,SEL,id)` 模板；读字段用 KVC 直取，禁 performSelector。
2. 同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 时只查安装、不改函数体。
3. 复检/查库不许同步阻塞主线程；还原写库走专用串行队列。
4. 同一修法最多两轮，两轮不行换思路；真机测试两轮毫无进展就从第一性原理找最本质原因。
5. 开关值读写宿主 NSUserDefaults 的 `switch_*` 键（82 个），不用自建 suite、不用 HushKey 键名。
6. 验收以原版沙盒数据/日志为对照，缺对照的先补证据再动手，不猜。
7. 推成品前假设所有的结果：凡是从未在日志/数据中观测到的假设，必须先用只读手段验证，绝不能直接当作前提编包。
8. 每次真机测试必须有明显进展（带决定性判别点），不许只测“看功能好没好”。
9. 对接 GPT 不是无条件听从：方案发 GPT 审，有分歧要讨论到双方满意再推（这一步是 Muse 做的，Minis 只执行已推的任务书）。
10. 最终目标高于一切方法选择：复刻出跟老师基本一模一样的插件；复刻完成后再完善；不猜，要抄，抄要抄对、抄的能用。

## 7. 已知缺口（接手后第一时间处理，别等要用时才发现）

1. **工程同步**：`bluedhush-exchange/project-sync/` 里已有 `project-38.tar.gz`（-38 状态）和 `project-48.tar.gz`（048 P0 备份，39 文件，409,882 字节，SHA-256 e46c1f13…a86d）。沙盒 `/root/bluedhush/project/` 里的 -39…-46 改动与诊断版改动在 048 之前**只有沙盒这一份**，本地工程还没同步——048 的 P0 备份已把沙盒当前工程状态归档，接手后、在下一次编包前先确认该备份在，再动手。
2. **本地文件不在仓库里**：11-30 深挖报告全文、本地反汇编（`decompile/asm/`，118 文件）、Muse 的沙盒数据笔记只在 Muse 本地；仓库里有的是 `bluedhush-sandbox-data/`（55 文件）、`Preferences` 归档、任务书里嵌的 11-30 安装记录摘录（047 够用）。以后哪个任务需要本地报告全文，找 Muse 要 excerpt 或让 Arue 用 Termius 传到沙盒，不要自己猜。
3. **GPT 审查是 Muse 那边的事**：GPT 会话 (6) 是 Muse 与 GPT 的审查通道，Minis 不用管；Minis 只认 `instructions.md`。新任务书没推下来之前不要开工。
4. **日志与结果都在仓库里**：`logs/` 有两份真机日志（hush-88262996.log、hush-c60ef412.log）；`results/` 46 个文件，最新 task-048（第一轮，048 未完成，后续轮次会原位更新该文件）。查历史先查这里。

## 8. 接手确认（读完文件后，向 Arue 复述这三点再执行）

1. 当前任务号与任务名（读 `instructions.md` 第一行）。
2. 本轮回的文件名（`results/task-XXX-*.md`）与边界（只读 / 编包 / 真机复测，三选一）。
3. 三条铁规则：先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

复述对了再执行；对不上就停下来问 Arue 或等 Muse 协调，不要边猜边做。
