# 076ALBUMCITY31 — 悄悄看：对照原版实现（看会话不发已读直到主动发消息 + 看主页不留访问记录）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP30（`d3d6114`），分支 `albumcity31` → main 最新 **`6c36bd1`**（主体 `0acd2e7` + `6c36bd1` 日志文本 ASCII）
  - 新增 `BHSecret.h/.m`（悄悄看全部实现与探针）
  - `BHSettingsKeys.h` / `BHSettings.m`（两个 key、默认关）
  - `BHOverlay.m`（隐私与特权分组两个相邻开关 + 切换回调）
  - `Tweak.xm` / `Makefile`（安装与编译）
  - `BHVLocPanel.m` / `BHVLocBar.m`：仅 install 日志的 build tag 由 076ALBUMCITY30 改为 076ALBUMCITY31（虚拟定位代码路径/行为未动）
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`（编译前现连确认），Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 709,106 B，sha256 `72258856a2bfa1426136149ec91cdbb1810e326204f4b49548b7fd0020347f2c`
  - `BluedHush.dylib` 671,424 B，sha256 `76df5eb9220fe01ad208e85c1d71c1f579c45210387093e422508483563a4699`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对：`076ALBUMCITY31` = **3**（`secret install`、`panel install`、`bar installed`），`076ALBUMCITY30` = **0**。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `f8edb5f37bd4a987d37ab9bf45562301a0c91846`
  - builds/BluedHush.dylib `fed39602ee8200046fb7e00c1b3424322d88366a`
  - builds/BluedHush.plist `c8baced07c16065831116960c15c2f3854da01b5`
  - results/album-city-31.md 首次 `55b72ec9f59f3353d8d3b7b2c8a455a355ed1af7`（本行回填提交在其后，均为 main 同名覆盖）
- 沙盒清理（18 GiB 配额口径）：清理前 `/root` **5152 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5144 MB ≈ 27.9%**（腾 8 MB；`.theos` 0 项、`rootless` 0 项），远低于 80%。

---

## §0/§1 原版规格 vs 实现 vs 证据 对照表

| 项 | 原版规格（证据） | 本轮实现 | 证据/日志 |
|---|---|---|---|
| 两个开关、相邻、隐私与特权分组 | 原版验收图「隐私与特权」：`switch_blacklist_jump`、去除截屏限制、**悄悄查看**、**悄悄看全部**、`switch_spoof_lite` 相邻（A 级照片，§0 图 1） | 面板「特权」球的完整名改为 **「隐私与特权」**，新增两个相邻项「悄悄查看」「悄悄看全部」（顺序：SVIP/全开/悄悄查看/悄悄看全部）；单开关点击走通用开关逻辑 | 面板配置 `BHOverlay.m _groups` 特权组 items；切换日志 `v31 secret toggle key=read_receipt secret_view_all=...` |
| key 映射 | r1：悄悄查看=`switch_read_receipt`、悄悄看全部=`switch_secret_view_all`（E 级） | `BHKeyReadReceipt = BHSwitch_read_receipt`、`BHKeySecretViewAll = BHSwitch_secret_view_all`（前缀 `BHSwitch_` + 原版 key 名） | dylib strings 两 key 各 1 |
| 默认关 | 原版 defaults 登记两 key 默认 0（H 级，defaults_pairs 32/33） | `BHSettings.m` 单独 `registerDefaults @{read_receipt:@NO, secret_view_all:@NO}`，且不进 `BHAllKeys()` 的 @YES 批量默认 | 安装日志 `v31 secret switch state read_receipt=0 secret_view_all=0`（真机启动首行） |
| 看会话不发已读、直到主动发消息 | Arue 定义；原版 J 节：重建只接线特权位，#13 未接线（A/E 级） | **出口拦截路线**：`GJIMEngine +gji_sendReadedAckWithMessageId:sessionType:sessionId:messageType:from:completion:` 在开关开且该会话未主动发消息时丢弃上报；`GJIMEngine +gji_sendMessageWithContent:...` 记录主动发消息（恢复该会话已读）；`GJIMMessageModel -initWithPushPackage:` 收到新消息重新抑制。本地 `GJIMMessageService updateMessagesToReadedWithMessageId:` 不动，本地未读/红点照常清 | 日志 `v31 secret read suppress sessionHash=xxxx type=..`、`v31 secret selfsend sessionHash=xxxx type=..`、`v31 secret incoming from=xxxx to=xxxx`、`v31 secret read pass sessionHash=xxxx` |
| 看主页不留访问记录 | Arue 定义；J 节：`is_global_view_secretly`/`is_traceless_access` 登记位点（D 级），原版日志零痕迹（B 级） | **特权位 + 本地访问记录双保险**：开关开时强制 `BDVIPPrivilegeConfigModel is_global_view_secretly/is_traceless_access`、`UserSetting is_global_view_secretly/is_traceless_access`、`UserSettingModel is_traceless_access`、`BDProfile is_traceless_access` 返回 1；同时 `_TtC5Blued27BDCallGuideConditionManager recordHomePageVisitWithUid:` 在开启时跳过并不打本地记录 | 日志 `v31 secret gate ... -> 1 (forced)`、`v31 secret visit suppress uidHash=set`；关=`v31 secret visit pass ...`（透传对照） |
| 两开关关系 | 原版重建 #11 是「`secret_view_all` 或 `read_receipt` 任一开 → `is_global_view_secretly`=1」（OR 耦合，E/A 级，真机未验） | **拆分 + 超集**：`is_view_secretly`（会话悄悄看）由「悄悄查看 OR 悄悄看全部」驱动；`is_global_view_secretly`/traceless 系列仅由「悄悄看全部」驱动；已读回执抑制由「悄悄查看 OR 悄悄看全部」驱动（即悄悄看全部同时覆盖看会话）。未直接照抄 OR，也未强行拆断；待 Arue 双账号 A/B 真机确认后可一轮定稿 | 结果：分开两个开关、两个独立 key；`bh_secret_on()` = read||all（会话），`bh_secret_all()` = all（主页/无痕） |
| 探针与存在性 | 任务要求先探 `class_getInstanceMethod`+encoding+返回值（开关开/关各一行） | `BHSecretInstall` → `BHSecretProbeAll`：对 `BDVIPPrivilegeConfigModel.is_global_view_secretly/is_view_secretly/is_traceless_access`、`UserSetting.is_global_view_secretly/is_traceless_access`、`UserSettingModel.is_traceless_access`、`UserInformation.is_global_view_secretly`、`BDProfile.is_traceless_access` 逐个 log exists/enc/返回值；对 4 个出口方法 log exists/enc；切换任一开关再跑一遍探针 | 启动日志 `v31 secret probe ... exists=.. enc=..`、`v31 secret probe value ... = ..`；切换 `v31 secret toggle ...` 后再次探针（开关开/关各一组） |

### 7.50.3 类表实查（objc_meta-7.50.3.txt，已核）

| 类 | 方法 | encoding | 结论 |
|---|---|---|---|
| BDVIPPrivilegeConfigModel | is_global_view_secretly | `q16@0:8` | 存在（L45652） |
| BDVIPPrivilegeConfigModel | is_view_secretly | `q16@0:8` | 存在（L45654） |
| BDVIPPrivilegeConfigModel | is_traceless_access | `q16@0:8` | 存在（L45668） |
| UserSetting | is_global_view_secretly | `Q16@0:8` | 存在 |
| UserSetting | is_traceless_access | `i16@0:8` | 存在 |
| UserSettingModel | is_traceless_access | `i16@0:8` | 存在 |
| UserInformation | is_global_view_secretly | `I16@0:8` | 存在 |
| BDProfile | is_traceless_access | `i16@0:8` | 存在 |
| GJIMEngine | `+gji_sendReadedAckWithMessageId:sessionType:sessionId:messageType:from:completion:` | `v48@0:8Q16C24I28I32I36@?40` | 存在（imp_map 0x101c8cb?? 行，已由 mdcls 解析） |
| GJIMEngine | `+gji_sendMessageWithContent:messageType:sessionType:sessionId:fromUserAvatar:fromUserName:fromUID:msgExtra:completion:` | `v72@0:8@16C24C28I32@36@44I52@56@?64` | 存在 |
| GJIMMessageModel | `-initWithPushPackage:` | `@24@0:8@16` | 存在 |
| _TtC5Blued27BDCallGuideConditionManager | `-recordHomePageVisitWithUid:` | `v24@0:8@16` | 存在 |
| BDNewPrivacySettingViewController | `-changeGlobalPeep:` / `-changeTracelessVisit:` | `v20@0:8B16` | 存在（仅探针记录，不抢宿主 UI） |

> 说明：类表存在性已实核；运行时 `exists=1/enc=` 与返回值以真机启动日志 `v31 secret probe*` 为准（本轮无真机日志，未伪造实测值）。

---

## §3 看会话已读抑制状态机（写清）

会话状态按 sessionId 维护两个时间戳：`lastSelfSend(sid)`、`lastIncoming(sid)`；初始均 0。
触发点：
1. 进入/查看会话，宿主调用 `+gji_sendReadedAckWithMessageId:...sessionId:...` →
   `shouldSuppress = !(lastSelfSend > lastIncoming)`。
   - 初始 0>0 不成立 → **抑制**（丢弃上报，日志 `read suppress`）。
   - 本地 `updateMessagesToReadedWithMessageId:` 未被拦截 → 本地未读/角标照常清。
2. 本人主动发任意消息，宿主调用 `+gji_sendMessageWithContent:...sessionId:...` →
   `lastSelfSend=now`（日志 `selfsend`）。随后该会话已读回执放行（日志 `read pass`）。
3. 之后收到新消息，`GJIMMessageModel -initWithPushPackage:` 用 `fromId/toId` 标记 `lastIncoming=now` →
   再次满足 `lastIncoming > lastSelfSend` → **抑制重新生效**，直到本条会话再主动发消息。
4. 开关关：`bh_secret_on()`=NO，所有已读回执完全透传（A/B 对照，日志回到 pass/无 suppress 行）。
5. 切换开关：`BHSecretOnToggle` 清空两表并打印 `v31 secret toggle ...`、`v31 secret state reset`，从「抑制」重新开始。

## §6 双账号真机验收清单（Arue 照做，结果文件附）

1. 小号给大号发消息 → 大号开「悄悄查看」进会话看 → 小号侧**无已读提示**（大号日志 `v31 secret read suppress`）；
2. 大号在该会话**主动发一条** → 小号侧已读恢复（大号日志 `v31 secret selfsend`，随后 `read pass`）；
3. 小号再发一条、大号只看不回 → 小号侧**仍无已读**（大号日志 `v31 secret incoming` 后再次 `read suppress`）；
4. 大号开「悄悄看全部」看小号主页 → 小号访客列表**无大号记录**（大号日志 `v31 secret gate ... -> 1`、`v31 secret visit suppress`）；
5. **关两开关**重复 1/4 → 已读照常、访客照常记录（A/B 对照：日志无 suppress/visit suppress，回到 pass）；
6. 回归：虚拟定位 bar/面板、水波纹、白块、隐私相册照旧（本轮只改 build tag 字符串，未动虚拟定位路径）。

> 验收判据：只验己方日志不够，主页必须双账号看对方访客列表；若服务端按资料请求直接记访问，则需在真机抓包后再补上报出口（本轮已同时压 `is_traceless_access`/`is_global_view_secretly` 特权位与本地访问记录两处，若双账号仍出现记录，下一轮按抓包定位访客上报出口）。

## §7 日志清单（代码实查 + dylib strings）

- 安装/探针：`v31 secret install build=076ALBUMCITY31`、`v31 secret switch state read_receipt=0 secret_view_all=0`、`v31 secret probe <cls>.<sel> exists=.. enc=.. switches=read0/all0`、`v31 secret probe value ...`、`v31 secret probe-method ...`、`v31 secret hook <cls>.<sel> ok=1`（10 条）。
- 开关：`v31 secret toggle key=read_receipt|secret_view_all ...`、`v31 secret state reset (suppress=0|1)`。
- 会话：`v31 secret read suppress sessionHash=<4hex> type=<n> sw=<read><all>`、`v31 secret read pass sessionHash=<4hex> type=<n>`、`v31 secret selfsend sessionHash=<4hex> type=<n>`、`v31 secret incoming from=<4hex> to=<4hex>`。
- 主页：`v31 secret visit suppress uidHash=set|nil`、`v31 secret visit pass uidHash=set|nil`。
- 特权位：`v31 secret gate <cls>.<sel> -> 1 (forced)`（每个被强制位每种状态只打一次，避免刷屏）。

## 已知边界（如实）

- 本轮无真机日志/双账号实测（任务书 §1 已说明），安装探针/行为日志已就位；实际返回值/服务端访客是否消失以 Arue 双账号测试为准。
- 主页访问若由**服务端**在资料请求时直接记录，客户端压 `is_traceless_access`/`is_global_view_secretly` 不生效时需按抓包补上报出口（结果文件已写明后续路径）。
- 已读回执出口选择 `GJIMEngine +gji_sendReadedAck...`（消息库/反汇编存在、encoding 已核）；若宿主走 `BDChatMessageReceiptManager sendRestReceipts` 旁路，真机日志会出现「未抑制」行，下一轮补该出口（本轮不做无证据的多点乱钩）。
- 开关默认关与原版一致；我们面板其他开关默认开惯例不变。
- 虚拟定位、主面板/子卡、地球（已删）等 EXP28–30 功能未动；仅 build tag 字符串更新。
