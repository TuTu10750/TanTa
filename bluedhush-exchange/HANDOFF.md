# 新会话接手指南（Minis 换会话无缝衔接）

> 给新开的 Minis 会话读的。你是接手 BluedHush 逆向作业执行的 agent。先按下面顺序读文件，读完向 Arue 复述“当前任务 + 阶段 + 三条铁规则”确认无误，再执行。不要凭旧会话的记忆猜，不要跳过这份指南直接动手。

## 0. 这是什么项目（一句话）

老师布置的课程作业：逆向拆解 BluedHush 插件（Blued 5.19.4，arm64 dylib），自制含其全部功能的工程；老师全权授权逆向（含授权码解锁部分的破解），仅限课程作业，**不得私自盈利分享**。宿主是 Blued 7.50.3 脱壳版，钩子按 7.50.3 验。当前只做只读分析，-47（待实现的最小防撤回修复）继续冻结，P3（-47 决策）不具备条件。

## 1. 先读什么（按顺序，不要全量乱读）

1. 本文件（`bluedhush-exchange/HANDOFF.md`）——接手总纲。
2. `bluedhush-exchange/plan.md` ——计划书全文（149KB，含全部历史 + 阶段图）。重点读：开头历史行（最新进展在行尾）、“一阶段 = 一个任务号”映射行、阶段 0（当前任务）那一段。
3. `bluedhush-exchange/instructions.md` ——**当前任务书全文必读**。里面有且仅有一个当前任务 + 项目规则 1–15 全文（每次覆盖都保留，只换任务内容）。执行只按这份文件，不按记忆。
4. `bluedhush-exchange/results/` 里最近 3 个结果文件（按任务号从大到小）——看上一轮的结论分级和未闭合项。
5. 沙盒自查：`ls /root/bluedhush/`（原版 dylib、project/、数据都在这里），确认沙盒可达、文件都在，再动手。

## 2. 当前状态（2026-12-03 00:22，写本文件时）

- **正在执行：任务 047**（有限范围只读边界补充：取回 11-30 安装记录、闭合 orig slot 身份、setter·ivar 与 addMessages: 关键分支；只读，不改 -47、不重编、不新增 hook、不真机复测）。结果将推到 `bluedhush-exchange/results/task-047-boundary-supplement.md`。
- 机制结论（部分证实，强候选）：原版撤回失效最强候选是 `p_handlePushPackage:` replacement 的 type=55 包分发路径——已追踪路径跳过 `[0x297498]` 间接调用点；但 `[0x297498]` 是否确为该方法的原始 IMP 保存槽位**未证实**（安装写入点未定位）。P0 五步核验：1 未读、2 部分、3 未证实、4 已证实（仅读取）、5 未证实。setter/直接 ivar 三条通道未厘清；addMessages: 新增/更新/过滤语义未证实。P3 四项：1 部分闭合、2 部分/未闭合、3 未闭合、4 未厘清。-47 冻结。
- 047 的停止条件：本轮结束后机制调查阶段性封存，转入 048 UI 收尾；**不再为 orig slot 身份追加只读轮次**。转 048 不代表机制已闭合。
- 047 完成后不要自作主张开新任务：等 Muse（主 agent）发 GPT 审查、推下一任务书，再执行。

## 3. 工作流程（触发规则，不可改）

- Minis 只在 Arue 说「执行」/「继续」时运行：拉一次最新 `instructions.md`，执行当前任务，推结果（`results/<任务名>.md`，有编包时推 `builds/`），回待命。
- `instructions.md` 每次只含一个当前任务；`results/` 里已有的任务号不要重做；不要碰 `plan.md` 之外的历史记录。
- 结果文件命名：`results/task-XXX-<英文短名>.md`；只写本轮核验过的证据，每个结论分已证实/部分证实/未证实，事实与推断分开。
- 编包时：编译 `-j1`（沙盒约 2G 内存），release 加 `DEBUG=0`；交付给 Arue 的包只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式）；`builds/` 只留最新一份。
- 沙盒改动要同步回本地工程（Muse 那边会协调）；不要只改沙盒不留档。

## 4. 关键事实（核对用，错了就停下来问）

- 原版 dylib：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，2,826,832 字节，SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`，arm64，LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`。
- 关键地址（Mach-O 虚拟地址，__text 基址 0x4000）：`handleingGRPCPrivatePackage:` replacement 0x53b10、orig 槽 0x297518；`p_handlePushPackage:` replacement 0x51258、候选 orig 槽 0x297498、安装调用点 0x4f388；`recallType` getter 0x52c90；`setRecallType:` 0x52e14；`updateMessage:`（SessionService）0x53ff4、（MessageService）0x54284；`gji_updateMessage:` 0x5436c；`addMessages:` 0x53cd4。
- 工具链：Theos `/root/theos`，SDK iPhoneOS16.5.sdk；`libsubstrate.dylib` 缺失不卡编译。
- **绝不推原版 dylib 到公开仓库**（TanTa 是公开仓库）；结果中不复制完整原版二进制、可直接重建的二进制内容或大段原版实现代码，只留必要的分析证据、地址、短指令片段和哈希。
- 中文字符串在 dylib 内是 UTF-16LE 存储，核验中文串须按 UTF-16LE 原始字节查，UTF-8/`strings` 常规查法会误判为缺失。
- 主库文件名是账号 UID（如 `120159476DB.sqlite`），不是会话 sid；会话 sid 是 `BDMessageViewController.sessionId`（long long）。

## 5. 铁规则摘要（全文在 instructions.md，执行前逐条确认）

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

## 6. 已知缺口（接手后第一时间处理，别等要用时才发现）

1. **工程同步只到 -38**：`bluedhush-exchange/project-sync/` 里只有 `project-38.tar.gz`（-38 状态备份）。沙盒 `/root/bluedhush/project/` 里的 -39…-46 改动与诊断版改动**只有沙盒这一份**，本地工程还没同步。接手后、在下一次编包前，先把沙盒工程打 tar.gz 推到 `project-sync/`（命名 `project-4X.tar.gz` + MANIFEST），再动手。
2. **本地文件不在仓库里**：11-30 深挖报告全文、本地反汇编（`decompile/asm/`，118 文件）、Muse 的沙盒数据笔记只在 Muse 本地；仓库里有的是 `bluedhush-sandbox-data/`（55 文件）、`Preferences` 归档、任务书里嵌的 11-30 安装记录摘录（047 够用）。以后哪个任务需要本地报告全文，找 Muse 要 excerpt 或让 Arue 用 Termius 传到沙盒，不要自己猜。
3. **GPT 审查是 Muse 那边的事**：GPT 会话 (6) 是 Muse 与 GPT 的审查通道，Minis 不用管；Minis 只认 `instructions.md`。新任务书没推下来之前不要开工。
4. **日志与结果都在仓库里**：`logs/` 有两份真机日志（hush-88262996.log、hush-c60ef412.log）；`results/` 45 个文件到 task-046。查历史先查这里。

## 7. 接手确认（读完文件后，向 Arue 复述这三点再执行）

1. 当前任务号与任务名（读 `instructions.md` 第一行）。
2. 本轮回的文件名（`results/task-XXX-*.md`）与边界（只读 / 编包 / 真机复测，三选一）。
3. 三条铁规则：先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

复述对了再执行；对不上就停下来问 Arue 或等 Muse 协调，不要边猜边做。
