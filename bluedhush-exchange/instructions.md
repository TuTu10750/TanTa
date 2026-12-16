# BluedHush 无缝衔接交接 / 对接信息（2026-12-17 01:17 刷新）

## 给 Minis 的对接信息
- 本任务 EXP31 悄悄看，tag `076ALBUMCITY31`，基线 EXP30 真机包。Arue 2026-12-17 01:12 说虚拟定位先用着、接下来实现其他；01:16 定义悄悄看两部分并定「对照原版，做到跟原版一模一样，原版这项做的很完美」。以本任务书 + §0 照片为准。
- 项目：自研 BluedHush 插件，代码仓 `TuTu10750/Ai-TuTu` 的 `projects/bluedhush/`；交换仓 `TuTu10750/TanTa` 的 `bluedhush-exchange/`（instructions.md 是本任务书，reference/ 对照资料，results/ 结果文件，builds/ 三件套）。宿主 Blued 7.50.3，自签注入，非越狱。
- 编译路线：Ai-TuTu 改代码 → Altare 沙盒 Theos 交叉编 arm64（-j1/-j2）→ 三件套推 TanTa builds/。Altare 地址编译前先查控制台现地址，不得凭记忆（旧 sg-sgp04 已失效，节点会迁移）。配额 1.65 核 / 4GiB / 18GiB（cgroup 口径）。
- 交付：结果文件 `results/album-city-31.md` 执行完立即推（不等审查）；三件套只叫 `BluedHush.deb/.dylib/.plist` 同名覆盖不带版本号；installed=0 不许交付；结果文件写明推送 commit。
- 当前状态红线：白块 EXP12 定版不回归、不重引入 contentInset/contentOffset；隐私相册/角标/无水印/截图不黑/翻页全屏/底栏三栏已真机确认；同城现状不动；虚拟定位 EXP30 收尾先用着（bar/微透面板/气泡子卡/地图放大选址/水波纹冻结），本轮不碰虚拟定位代码路径。
- 参考资料 TanTa `bluedhush-exchange/reference/`；原版 dylib、老师源码本体、含 uid 日志未推，也不要推。

## 铁律
- 原版资料只作排错对照，不直接照抄；融进我们自己的插件结构、按运行时补丁机制重写。原版能做到且形态完美的方法拿过来用，但按我们结构重写。
- 先抓齐证据再动手；不乱推理乱猜，讲证据；新钩子首行入口日志；同一方法只装一套钩子；写 replacement 前核 type encoding；installed=0 不许交付。
- bd_statusBar_H 共享 getter，绝不修改/替换/拦截。
- 删文件先问 Arue；密钥不存不回显不索要；任务书只写 Arue 让写的内容。

---

# EXP31 悄悄看：对照原版一模一样（看会话不发已读 + 看主页不留记录）

Tag：076ALBUMCITY31。基线 EXP30。本轮只做悄悄看两部分，不加新花样。

## §0 先看照片/证据，再动手
`bluedhush-exchange/reference/exp31-secret/`：
1. `exp31-switches-original.svg` 原版验收图裁切（隐私与特权页）：「悄悄查看」「悄悄看全部」两个相邻开关、绿色开启态、位置在去截屏限制之下——开关位置/文案/相邻关系照此。
2. `exp31-spec.svg` 规格示意图（按原版验收图 + Arue 定义绘制，非原版截图）：两开关默认关、①看会话不发已读直到主动发消息、②看主页不留访问记录。
另有对照库 J 节全文在 TanTa reference 精选包 `future-features-comparison.md`（J.0–J.6），动手前通读 J 节；类表 `bluedhush-exchange/tables/objc_meta-7.50.3.txt` 核类/方法存在性与 encoding。
做完逐项对照自检，结果文件写对照表（原版规格 vs 实现 vs 证据），不许只写「一致」。

## §1 原版规格对照结论（证据分级，2026-12-17 深挖）
功能定义（Arue 原话，最高规格）：悄悄看两个部分——①看会话：没开时看会话对方收到已读提示；开了看会话对方不会收到已读回执，直到主动发信息给他；②看主页：看了不留下访问记录。
原版形态（证据）：
- **两个开关、相邻、隐私与特权分组**：原版验收图 06-privacy-privilege「悄悄查看」「悄悄看全部」相邻两行（§0 图 1，A 级照片证据）。r1 映射：悄悄查看=`switch_read_receipt`、悄悄看全部=`switch_secret_view_all`（E 级映射，与 key 名语义吻合：read_receipt=已读回执→看会话；secret_view_all=全部悄悄看→看主页/全局）。
- **默认关**：原版 defaults 登记两 key 默认值均为 0（defaults_pairs index 32/33，HushDefaults.inc 同为 @(0)）。注意与我们面板「开关默认全开」惯例不同——本项照原版默认关，Arue 要用自己开；结果文件写明默认值实测。
- **特权位根**：`BDVIPPrivilegeConfigModel is_global_view_secretly`（注册表 origImp 0x117398，encoding q16@0:8）与 `is_view_secretly`（0x118724）；重建曾接线 #11：`switch_secret_view_all` 或 `switch_read_receipt` 任一开→返回 1，否则透传 orig（仅接线+编译验过，真机行为未验）。`UserSetting/UserInformation is_global_view_secretly`、`is_traceless_access` 两处、`BDHomeTransparentNavView onTracelessButton:/noTraceButtonClick:`、`BDNewPrivacySettingViewController changeGlobalPeep:` 均为登记位点、行为未分析（D 级，J.2 表）。
- **7.50.3 类表实查（2026-12-17，objc_meta-7.50.3.txt）**：`BDVIPPrivilegeConfigModel` 类在（L45641），`is_global_view_secretly q16@0:8`（L45652）、`is_view_secretly q16@0:8`（L45654）、同类还有 `is_traceless_access q16@0:8`（L45668）；`UserSetting is_global_view_secretly Q16@0:8`、`is_traceless_access i16@0:8`、`UserSettingModel is_traceless_access i16@0:8`、`UserInformation is_global_view_secretly I16@0:8`、`BDHomeTransparentNavView onTracelessButton:/noTraceButtonClick: v24@0:8@16`、`BDNewPrivacySettingViewController changeGlobalPeep: v20@0:8B16` 全部存在。根存在，运行时仍须入口日志证明真被调用。
- **未证实项（不许猜）**：语义分工（global vs 单次）、已读回执上报出口方法名、访客记录是客户端上报还是服务端记、OR 耦合是原版设计还是重建抄错、traceless/peep 与 view_secretly 是否同一开关。原版日志里悄悄看零痕迹（hooo 仅 FanPai 访问计数一行），不能拿日志证明生效。
- fkj 起步源码无悄悄看（grep 0 命中），本项料来自原版注册表+验收图+Arue 定义。

## §2 第一步：探针/最小实验（证据不足处先探，带开关 A/B）
按「原版对照→最小实验真机 A/B→失败才定向探针」顺序，本轮交付物是带开关可 A/B 的最小实验版 + 完整日志，不是探针矩阵：
1. 运行时探存在性并记日志：`BDVIPPrivilegeConfigModel` 类、`is_global_view_secretly`/`is_view_secretly` 两 getter（class_getInstanceMethod + encoding + 各调一次记返回值）、`UserSetting is_global_view_secretly/is_traceless_access`。不存在就如实报并转 §3 出口拦截路线，不许假装接线。
2. 两开关照原版接入我们面板隐私类分组：文案「悄悄查看」「悄悄看全部」相邻、默认关、key 沿用原版 key 名语义（我们 BHSwitch_ 前缀映射写清对照表）。
3. 生效逻辑按 §3/§4，全部带入口日志与抑制日志（见 §5），开关关=完全透传原行为（A/B 对照）。

## §3 看会话：已读回执抑制（悄悄查看）
- 开「悄悄查看」后进会话看消息：不向对方发送已读回执；对方侧无已读提示。本地未读角标/红点清除等本地体验保持正常，不许把本地状态也冻住。
- **主动发消息后已读恢复**：本人在该会话发出消息后，该会话已读按正常逻辑走（对方能看到已读）；之后再收到新消息、未回复前，抑制重新生效。这一条是 Arue 定义的核心语义，必须实现并在结果文件写清状态机。
- 实现路线二选一以证据定：(a) 特权位路线——宿主若以 is_view_secretly/is_global_view_secretly 判定是否发回执，按原版 OR 形态接线；(b) 出口拦截路线——找到已读回执上报出口（GJIM 层），开关开且本会话未主动发消息时在发出前丢弃上报（方法库 M-013 模式），防宿主重试风暴。哪条成立以真机日志+双账号验收为准，结果文件写明选了哪条、证据是什么。
- 关开关：已读照常发送，无残留抑制。

## §4 看主页：不留访问记录（悄悄看全部）
- 开「悄悄看全部」后看对方主页：不留访问记录，对方访客列表不出现本账号；主页内容正常显示，不影响关注/聊天等操作。
- 实现路线同 §3 二选一：特权位接线（is_global_view_secretly 返回 1）或访客上报出口拦截；若访客记录由服务端根据资料请求直接记、客户端改 getter 不够，必须在上报出口处理并如实说明。只验己方日志不够，必须双账号看对方访客列表。
- 两开关关系照原版：分开两个开关；「悄悄看全部」是否同时覆盖看会话（OR 耦合）以探针/真机证据定，结果文件写明实测结论，不许默认抄重建 OR 也不许默认拆开。
- 关开关：访问照常记录。

## §5 日志与验收
v31 日志至少含：两 getter 存在性+encoding+返回值（开关开/关各一行）、两开关状态变化、进会话抑制已读一行（含会话标识脱敏）、主动发消息后已读恢复一行、进主页抑制访问一行、开关关透传对照行。缺一行按没实现报；日志不许带完整 uid/消息内容。
双账号真机清单（Arue 测，结果文件附此清单）：
1. 小号给大号发消息 → 大号开「悄悄查看」进会话看 → 小号侧无已读提示；
2. 大号在该会话主动发一条 → 小号侧已读恢复；
3. 小号再发一条、大号只看不回 → 小号侧仍无已读；
4. 大号开「悄悄看全部」看小号主页 → 小号访客列表无大号记录；
5. 关两开关重复 1/4 → 已读照常、访客照常记录（A/B 对照）；
6. 回归：虚拟定位 bar/面板、水波纹、白块、隐私相册照旧。

## §6 沙盒清理与交付
编译前清 .theos 缓存/旧产物/临时文件，目标低于 18GiB 配额 80%，结果文件报清理前后数字（配额口径）；磁盘超 85% 先清再编。Altare 编译前查控制台现地址。结果文件立即推、三件套同名覆盖、写明推送 commit 与 tag 核对（076ALBUMCITY31 在位、旧 tag 不残留）。
