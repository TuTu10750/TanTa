# 076ALBUMCITY32 — 悄悄查看修复：恢复原版 OR 耦合 + 已读回执旁路出口

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP31（`6c36bd1`），分支 `albumcity32` 最新 **`230d15c`**
  - `f30dc05` 主体（OR 耦合 + 已读入口日志 + 回执旁路）
  - `230d15c` 修正（回执队列/直发按会话状态抑制，不再依赖 ack 位）
  - 仅改 `BHSecret.m` + 两个虚拟定位文件的 build tag 字符串（`076ALBUMCITY31`→`32`）；其它模块/虚拟定位/水波纹/白块未动。
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`（编译前现连确认），Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 709,570 B，sha256 `34a13df3af431bfdf2ef54b9021dad5c64ddef99ad879a28c9d491adbb1a2b17`
  - `BluedHush.dylib` 671,464 B，sha256 `1ec6c4c0a465da0fcb4b173d257e15c8c0a55bb733d567097815433b06c44910`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对：`076ALBUMCITY32` = **3**（secret install、panel install、bar installed），`076ALBUMCITY31` = **0**。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `105e6fd82143f0a85e074b2d1f6e0fe6f7d03d81`
  - builds/BluedHush.dylib `0a067ad6bbbc651b92ed6347d6516525e7f6cb30`
  - builds/BluedHush.plist `c045d525ad0b52b05c3066e3ffe522ff49d1a45b`
  - results/album-city-32.md 首次 `3e1ccfb3cc6e6ca2a7cc744217c53e82f6b11bcb`（本行回填提交在其后，均为 main 同名覆盖）
- 沙盒清理（18 GiB 口径）：清理前 `/root` **5151 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5144 MB ≈ 27.9%**（腾 7 MB；`.theos` 0 项、`rootless` 0 项），远低于 80%。

---

## §0/§1 真机日志证据 → 根因 → 修复

| 证据（BHOverlay-66d21400.log） | EXP31 实际 | 根因 | EXP32 修复 |
|---|---|---|---|
| L1405–1430 单开悄悄查看：toggle `read_receipt=1 secret_view_all=0`，gate 只有 `is_view_secretly -> 1`，`is_global_view_secretly=0`、traceless=0 | 宿主认 global / traceless，不认 view_secretly 单开 | EXP31 把原版 **OR 耦合拆掉**（global/traceless 只由 secret_view_all 驱动） | `BDVIPPrivilegeConfigModel.is_global_view_secretly` 与 `UserSetting.is_global_view_secretly` 改回 `bh_secret_on()` = **read_receipt OR secret_view_all** 驱动 |
| L1330–1361 开悄悄看全部：gate global/view/traceless 全 forced=1，Arue 判生效 | 全部路径成立 | 原版形态：任一开→global=1 | 保留；悄悄看全部仍驱动 global/traceless |
| 全日志 `read suppress/pass`、`selfsend` = 0 次 | GJIMEngine `gji_sendReadedAck...` 未被调用（或未进 replacement） | 宿主已读回执实际判定/出口不在该 GJIM 出口，或旁路队列 | (a) `gji_sendReadedAck...` 补**无条件入口日志**（开关关也打）；(b) 核查并挂 `BDChatMessageReceiptManager` / `GJIMReceiptManager` / `GJIMEngine -sendReceipt...` 旁路，同状态机抑制 |
| L523–558 安装/探针 | 10 hooks 全 ok、探针 exists=1/enc 一致 | 安装无问题 | 安装扩到 15 hooks（新增 5 条回执出口） |
| traceless 日志：全部开时全 forced=1，单开 read 时 0 | 与任务书一致（无痕是全部职责） | — | `traceless` 系列（BDVIP/UserSetting/UserSettingModel/BDProfile）保持**仅 secret_view_all** 驱动，单开悄悄查看不强制无痕 |

### 改前/改后映射（代码级）

| getter | EXP31（未生效） | EXP32（恢复原版 OR） |
|---|---|---|
| `BDVIPPrivilegeConfigModel.is_global_view_secretly` | 仅 secret_view_all | **read_receipt \|\| secret_view_all** |
| `UserSetting.is_global_view_secretly` | 仅 secret_view_all | **read_receipt \|\| secret_view_all** |
| `BDVIPPrivilegeConfigModel.is_view_secretly` | read \|\| all（保留） | read \|\| all（未改） |
| `BDVIPPrivilegeConfigModel.is_traceless_access` | all | all（未改） |
| `UserSetting.is_traceless_access` | all | all（未改） |
| `UserSettingModel.is_traceless_access` | all | all（未改） |
| `BDProfile.is_traceless_access` | all | all（未改） |

## §2 已读回执出口核查（类表 + 反汇编）

类表 `objc_meta-7.50.3.txt` 实查（全部存在）：

| 类 | 方法 | encoding | 本轮处置 |
|---|---|---|---|
| GJIMEngine | `+gji_sendReadedAckWithMessageId:sessionType:sessionId:messageType:from:completion:` | `v48@0:8Q16C24I28I32I36@?40` | 保留原钩；**补无条件入口日志** `v32 secret readack entry`；抑制/pass 保留 |
| BDChatMessageReceiptManager | `-addMessageReceiptWithSessionType:messageType:sessionId:messageId:from:receivedAck:type:` | `v52@0:8C16I20I24Q28I36B40Q44` | **新增钩**：入口日志 `receiptq entry cls=BD`；开关开且该会话抑制 → 不入队（`receiptq suppress`） |
| BDChatMessageReceiptManager | `-sendRestReceipts` | `v16@0:8` | **新增钩**：入口日志 `sendrest entry cls=BD`（只观测，不改队列） |
| GJIMReceiptManager | `-addMessageReceiptWithSessionType:sessionId:messageId:messageType:from:receivedAck:` | `v44@0:8C16I20Q24I32I36B40` | **新增钩**：入口日志 `receiptq entry cls=GJ` + 同状态机抑制 |
| GJIMReceiptManager | `-sendRestReceipts` | `v16@0:8` | **新增钩**：入口日志 `sendrest entry cls=GJ` |
| GJIMEngine | `-sendReceiptWithSessionType:sessionId:messageId:messageType:from:receivedAck:` | `v44@0:8C16I20Q24I32I36B40` | **新增钩**：入口日志 `sendReceipt entry` + 同状态机抑制（直发出口） |
| PrivateChatReceipt | `-readWithRequest:handler:` | `v32@0:8@16@?24` | 类表确认存在（gRPC read RPC），**未装钩**：request 内会话/消息需反序列化，且上层队列/直发已抑制；探针日志 `probe-method ... exists=1` 记录 |

- 抑制条件：`开关开 && shouldSuppress(sessionId)`，**ack 位无关**（`ack` 仅记日志）。理由：主动发消息后状态机已放行该会话，自己的送达/已读 ACK 不会被拦；抑制态下所有该会话回执（队列+直发）一律丢弃，避免任何方向/标志差异导致泄出。
- 同一方法只装一套钩子（EXP31 的 `gji_sendReadedAck` 原钩保留，仅加日志；新增 5 条均为首次安装）。

## §3 状态机（未改，仍按原语义）

`lastSelfSend(sid)` / `lastIncoming(sid)`，初始 0 → `shouldSuppress = !(lastSelfSend > lastIncoming)`：
1. 进会话/看消息 → 回执出口（GJIM 直发 / BD 队列 / GJ 队列 / GJIM sendReceipt）按状态丢弃，日志 suppress；
2. 本人主动发消息（`GJIMEngine +gji_sendMessageWithContent...`）→ `lastSelfSend=now`，该会话放行；
3. 收到新消息（`GJIMMessageModel -initWithPushPackage:` 以 fromId/toId 标记）→ `lastIncoming=now`，重新抑制；
4. 开关关/切换 → 完全透传/重置状态（`BHSecretOnToggle` 清表 + 探针日志）。

## §5 双账号真机验收（Arue）

1. **只开悄悄查看**（全部关）：小号发 → 大号进会话看 → 小号侧无已读；日志应有 `toggle read=1/all=0`、`is_global_view_secretly -> 1 (forced)`、`readack entry` 或 `receiptq/sendReceipt entry + suppress`。
2. 大号在该会话主动发一条 → 小号侧已读恢复（`selfsend`，随后 `read pass`/无 suppress）。
3. 小号再发、大号只看不回 → 小号侧仍无已读（`incoming` 后再次 suppress）。
4. 只开悄悄查看看小号主页 → 访客记录照常有（证明没顺带无痕；若宿主因 global=1 自带无痕，按任务书如实记录该宿主语义）。
5. 只开悄悄看全部 → 看会话无已读 + 看主页无访客记录（回归 EXP31 已生效项）。
6. 两开关全关 → 已读照常、访客照常（A/B 对照）。
7. 回归：虚拟定位 bar/面板/水波纹、白块 277→140、隐私相册/角标/无水印/截图不黑/翻页全屏照旧。

## §7 日志清单（dylib 实查在位）

- 安装/探针：`v32 secret install build=076ALBUMCITY32`、`v32 secret switch state ...`、`v32 secret probe ...`、`v32 secret probe-method ...`（新增 BDChatMessageReceiptManager/GJIMReceiptManager/GJIMEngine sendReceipt/PrivateChatReceipt read）、`v32 secret hook ... ok=1`（15 条）、`v32 secret install done hooks=15`。
- 会话：`v32 secret readack entry sessionHash=.. type=.. sw=..`、`v32 secret read suppress/pass`、`v32 secret selfsend`、`v32 secret incoming`。
- 旁路：`v32 secret receiptq entry cls=BD|GJ sessionHash=.. ack=..`、`v32 secret receiptq suppress cls=BD|GJ`、`v32 secret sendrest entry cls=BD|GJ`、`v32 secret sendReceipt entry/suppress sessionHash=.. ack=..`。
- 主页/特权位：`v32 secret gate ... -> 1 (forced)`、`v32 secret visit suppress/pass`、`v32 secret toggle/state reset`。

## 回归保证

- 悄悄看全部：traceless 系列仍仅 `secret_view_all` 驱动，行为未改；global 在 read 单开时也变 1（原版 OR），属本轮目标。
- 虚拟定位 EXP30、水波纹冻结、白块 EXP12、隐私相册/角标/无水印/截图不黑/翻页全屏：代码零改动；仅 BHSecret 与两个 build tag 字符串。
- 未新增任何宿主 UI 注入；未改 `bd_statusBar_H`；未重引入 contentInset/contentOffset。