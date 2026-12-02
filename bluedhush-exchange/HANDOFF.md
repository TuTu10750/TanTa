# 档案：BluedHush 逆向作业 — 新会话接手总纲（每次任务完成后更新）

> 这是本项目的唯一接手档案。**档案规则：每做完一次任务（结果回 + GPT 审查 + 下一任务书推上 GitHub），就把本文件第 1 节“当前状态”更新到最新，随同一推送上 GitHub。** 任何新会话、任何电脑端工具，只需一条指令——“读 TanTa 仓库 `bluedhush-exchange/HANDOFF.md`，按它接手”——就能无缝衔接，不需要旧会话的上下文。
>
> 你是接手执行的 agent。先按下面顺序读文件，读完向 Arue 复述“当前任务 + 阶段 + 三条铁规则”确认无误，再执行。不要凭旧会话的记忆猜，不要跳过这份档案直接动手。

## 1. 当前状态（最后更新：2026-12-03 00:3x，任务 048 已推；待 Arue 说「执行」）

- **当前任务书**：任务 048（UI 收尾：面板中文标签；快滚行数翻倍；编 -48）已推 GitHub，待 Arue 在 Minis 说「执行」。**在 Minis 执行前不要开工。**
- **最新结论（047 已封存，按 GPT 审查收紧口径）**：P0 orig slot 身份闭合——0x4f388 = `_MSHookMessageEx` 安装调用，x3 = 0x297498 是 `p_handlePushPackage:` 的 orig 输出参数地址；**0x297498 = `p_handlePushPackage:` 原始 IMP 保存槽位**。决定性结论收紧为：命题 A 已证实（type=55 跳过 0x52a3c–0x52a50 这一已确认 orig 调用点 → 不通过此调用点执行原始实现）；命题 B 不作无条件结论（type=55 全路径都不调用原始实现，尚不能确认；043 已记录其他间接调用位置如 0x51d6c，未逐一排除）。P0 第 1 步标注“已读（限定范围）”。
- **证据状态**：P0 五步全已证实（第 1 步按限定范围理解）；三层全部闭合；P1 setter/ivar 未证实（封存为未知边界）；P2 addMessages: 分支语义未证实（封存为未知边界）；P3 四项：1 已闭合、2 未闭合、3 未闭合、4 未厘清 → **仍不具备 P3 决策条件**；-47 继续冻结。
- **下一步**：048 执行（Minis）→ 结果推 `results/task-048-ui-wrap-up.md`，-48 编包推 `builds/`。048 是独立 UI 交付：只改面板标签与快滚行数，不改 AntiRecall、不新增 hook、不复测撤回机制；P0 先备份沙盒工程（8 步 + tar.gz 自身 SHA-256 + 禁止覆盖旧备份）；变更隔离审计须用 diff 证明 AntiRecall 零变更。
- **任务链最新**：`results/` 45 个文件，最新 `task-047-boundary-supplement.md`（已按 GPT 审查收紧措辞，附录含修正）；`builds/` 最新 -47DIAG-v2（deb 102,412 字节）。

### 档案更新记录（最近 3 次）

- 2026-12-03 00:3x：任务 048 已推（GPT 审查「方案可执行」）——UI 收尾：面板中文标签 + 快滚行数翻倍；-47 继续冻结；048 是独立 UI 交付。
- 2026-12-03 00:26：任务 047 结果已回——P0 orig slot 身份闭合，“包分发阶段跳过 orig”升级为已证实（后按 GPT 审查收紧为命题 A 已证实、命题 B 不作无条件结论）；P1/P2 封存未知；转 048 UI 收尾。
- 2026-12-03 00:22：本档案创建（Minis 会话上下文快满，Arue 要求做无缝对接准备）。

## 2. 这是什么项目（一句话）

老师布置的课程作业：逆向拆解 BluedHush 插件（Blued 5.19.4，arm64 dylib），自制含其全部功能的工程；老师全权授权逆向（含授权码解锁部分的破解），仅限课程作业，**不得私自盈利分享**。宿主是 Blued 7.50.3 脱壳版，钩子按 7.50.3 验。机制调查已阶段性封存，下一阶段是 UI 收尾；-47（待实现的最小防撤回修复）继续冻结，P3（-47 决策）不具备条件。

## 3. 先读什么（按顺序，不要全量乱读）

1. 本文件（`bluedhush-exchange/HANDOFF.md`）——接手总纲 + 最新状态。
2. `bluedhush-exchange/plan.md` ——计划书全文（149KB，含全部历史 + 阶段图）。重点读：开头历史行（最新进展在行尾）、“一阶段 = 一个任务号”映射行、阶段 0（当前任务）那一段。
3. `bluedhush-exchange/instructions.md` ——**当前任务书全文必读**。里面有且仅有一个当前任务 + 项目规则 1–15 全文（每次覆盖都保留，只换任务内容）。执行只按这份文件，不按记忆。
4. `bluedhush-exchange/results/` 里最近 3 个结果文件（按任务号从大到小）——看上一轮的结论分级和未闭合项。
5. 沙盒自查：`ls /root/bluedhush/`（原版 dylib、project/、数据都在这里），确认沙盒可达、文件都在，再动手。

## 4. 工作流程（触发规则，不可改）

- Minis 只在 Arue 说「执行」/「继续」时运行：拉一次最新 `instructions.md`，执行当前任务，推结果（`results/<任务名>.md`，有编包时推 `builds/`），回待命。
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

1. **工程同步只到 -38**：`bluedhush-exchange/project-sync/` 里只有 `project-38.tar.gz`（-38 状态备份）。沙盒 `/root/bluedhush/project/` 里的 -39…-46 改动与诊断版改动**只有沙盒这一份**，本地工程还没同步。接手后、在下一次编包前，先把沙盒工程打 tar.gz 推到 `project-sync/`（命名 `project-4X.tar.gz` + MANIFEST），再动手。
2. **本地文件不在仓库里**：11-30 深挖报告全文、本地反汇编（`decompile/asm/`，118 文件）、Muse 的沙盒数据笔记只在 Muse 本地；仓库里有的是 `bluedhush-sandbox-data/`（55 文件）、`Preferences` 归档、任务书里嵌的 11-30 安装记录摘录（047 够用）。以后哪个任务需要本地报告全文，找 Muse 要 excerpt 或让 Arue 用 Termius 传到沙盒，不要自己猜。
3. **GPT 审查是 Muse 那边的事**：GPT 会话 (6) 是 Muse 与 GPT 的审查通道，Minis 不用管；Minis 只认 `instructions.md`。新任务书没推下来之前不要开工。
4. **日志与结果都在仓库里**：`logs/` 有两份真机日志（hush-88262996.log、hush-c60ef412.log）；`results/` 45 个文件，最新 task-047。查历史先查这里。

## 8. 接手确认（读完文件后，向 Arue 复述这三点再执行）

1. 当前任务号与任务名（读 `instructions.md` 第一行）。
2. 本轮回的文件名（`results/task-XXX-*.md`）与边界（只读 / 编包 / 真机复测，三选一）。
3. 三条铁规则：先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

复述对了再执行；对不上就停下来问 Arue 或等 Muse 协调，不要边猜边做。
