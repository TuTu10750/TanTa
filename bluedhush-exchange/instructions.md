# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 09:27 刷新）

## 给 Minis 的对接信息
- 本任务 EXP32 悄悄看修复，tag `076ALBUMCITY32`，基线 EXP31 真机包（Ai-TuTu main `6c36bd1`，BHSecret.m）。Arue 2026-12-17 09:26 真机反馈原话：「悄悄看未生效，悄悄看全部生效」，日志 BHOverlay-66d21400.log（09:24:30–09:25:12，5557 行）。以本任务书 + §0 日志证据为准。
- 项目：自研 BluedHush，代码仓 `TuTu10750/Ai-TuTu` `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` `bluedhush-exchange/`。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译：Ai-TuTu 改代码 → Altare 沙盒 Theos arm64（-j1/-j2，地址编译前查控制台现地址）→ 三件套推 TanTa builds/ 同名覆盖不带版本号。结果 `results/album-city-32.md` 执行完立即推、写明推送 commit；installed=0 不许交付。
- 红线：只动未生效的「悄悄查看」部分；「悄悄看全部」已真机生效不回归；虚拟定位 EXP30、水波纹冻结、白块 EXP12、隐私相册/角标/无水印/截图不黑/翻页全屏不回归；不重引入 contentInset/contentOffset；bd_statusBar_H 绝不碰。
- 参考：TanTa `bluedhush-exchange/reference/exp31-secret/` 两图照旧；对照库 J 节在 reference 精选包 future-features-comparison.md；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt`。

## 铁律
- 原版资料只作对照、融进我们结构重写，不照抄。先抓齐证据再动手，不乱猜；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 encoding。
- 删文件先问 Arue；密钥不存不回显；任务书只写 Arue 让写的内容。

---

# EXP32 悄悄查看修复：恢复原版 OR 耦合 + 已读旁路出口

Tag：076ALBUMCITY32。基线 EXP31。本轮只修「悄悄查看」未生效。

## §0 真机日志证据（BHOverlay-66d21400.log，逐行核过）
- L523–558 安装正常：`v31 secret install build=076ALBUMCITY31`，两开关默认 `read_receipt=0 secret_view_all=0`（L546），10 个 hook 全部 `ok=1`（含 GJIMEngine 已读出口 L554），探针全部 exists=1、encoding 与类表一致。
- L973–984 incoming 正常记录（开关开之前）。
- L1330–1361 开「悄悄看全部」：toggle 正确，global/view/traceless 全部 gate forced=1。L1365–1389 关全部，恢复 0。Arue 判「悄悄看全部生效」与此一致。
- L1405–1430 开「悄悄查看」单开：toggle 正确 `read_receipt=1 secret_view_all=0`，但 gate 只有 `is_view_secretly -> 1`（L1410）；`is_global_view_secretly` 仍 =0（L1407–1408）、traceless 系列仍 =0。Arue 判「悄悄看未生效」。
- **全日志 `read suppress`=0 次、`read pass`=0 次、`selfsend`=0 次、`visit suppress/pass`=0 次**：GJIMEngine `gji_sendReadedAck...` 出口在整个测试窗一次都没被调用（或调用未进 replacement 日志）。即 EXP31 的出口拦截路线在本轮真机上没有命中证据，不能靠它解释「全部生效」；全部生效只能来自特权位 gate（global+traceless 强制 1）。
- 结论（证据链）：宿主已读回执的实际判定不走我们钩的 GJIM 出口（或不只走它），而是看特权位；「悄悄查看」单开只强制了 is_view_secretly，宿主不认这个位，所以未生效；「悄悄看全部」强制了 global+traceless，宿主认，所以生效。开关 key、toggle、状态机本身无错（日志证明）。

## §1 原版对照（根因）
- 对照库 J 节 #11（future-features-comparison.md L26、L52）：原版重建接线形态是 **`switch_secret_view_all` 或 `switch_read_receipt` 任一开 → `is_global_view_secretly` 返回 1**（OR 耦合）。EXP31 结果文件自述改成了「拆分+超集」：global/traceless 仅由悄悄看全部驱动、is_view_secretly 由 read||all 驱动——**把原版 OR 耦合拆掉了，这就是未生效的根因**。Arue 2026-12-17 01:16 定「对照原版一模一样」，本轮恢复原版形态。
- is_view_secretly 语义仍未证实（J 节 #13 未接线），保留现有 read||all 驱动不动，不靠它生效。

## §2 修复（最小改动，只动未生效部分）
1. **恢复 OR 耦合**：`BDVIPPrivilegeConfigModel.is_global_view_secretly` 与 `UserSetting.is_global_view_secretly` 改为 `bh_secret_on()`（read_receipt || secret_view_all）驱动，任一开返回 1。traceless 系列（BDVIP/UserSetting/UserSettingModel/BDProfile）保持仅 secret_view_all 驱动不动——主页无痕是全部的职责，悄悄查看单开不许顺带无痕（除非真机证明 global 单独就带无痕，那是宿主语义，结果文件如实记录）。
2. **已读出口入口日志补齐**：`gji_sendReadedAck...` replacement 首行无条件打入口日志（开关关也打，含 sw 状态），下一轮真机能判定出口到底走不走。现有 suppress/pass 日志保留，tag 升 v32。
3. **旁路出口核查+同状态机抑制**：类表 objc_meta-7.50.3.txt 查 `BDChatMessageReceiptManager` 及一切含 Receipt/ReadedAck 的类与方法（EXP31 结果文件已自曝此旁路嫌疑）。存在的候选逐个：探 exists/encoding、装入口日志；确认是已读回执上报出口的，按同一状态机（开关开且该会话未主动发消息→丢弃；主动发后放行；新消息重新抑制）抑制。查无此类/方法就如实写「类表无此旁路」，不许编。同一方法只装一套钩子，encoding 核准再写 replacement。
4. 状态机、开关、面板、默认关、visit 抑制全部不动。日志前缀 v31→v32，build tag 076ALBUMCITY32，旧 tag 不残留。

## §3 验收（双账号，Arue 测，结果文件附清单）
1. 只开「悄悄查看」（全部关）：小号发消息→大号进会话看→小号无已读；大号主动发一条→已读恢复；小号再发、大号只看不回→仍无已读。日志须见 toggle read=1/all=0 + global gate forced + read 入口/suppress 或旁路 suppress 行。
2. 只开「悄悄查看」看小号主页：访客记录照常有（证明没顺带无痕；若无记录，如实记录宿主语义）。
3. 只开「悄悄看全部」：看会话无已读 + 看主页无访客记录（回归已生效项）。
4. 两开关全关：已读照常、访客照常（A/B 对照）。
5. 回归：虚拟定位 bar/面板/水波纹、白块、隐私相册照旧。

## §4 沙盒清理与交付
编译前清 .theos 缓存/旧产物，目标低于 18GiB 配额 80%，结果文件报清理前后数字；磁盘超 85% 先清再编。Altare 查控制台现地址。结果立即推、三件套同名覆盖、tag 核对（076ALBUMCITY32 在位、31 不残留）、类表旁路核查结论写进结果文件。
