# 076ALBUMCITY39 — 启动即定位 + 候选来源可判 + 主页/来访探针 + 冻结卡禁用

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP38（`f50b975`），分支 `albumcity39` 最新 **`438c37a`**
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 732,992 B，sha256 `74c88b319975f282913cfdce470b60415608fe63e53df916d331f67c0860a6db`
  - `BluedHush.dylib` 722,544 B，sha256 `5e22b03300a4b13efb90d6408f5f047aa274721f2243822dc5a98a94ed668ad0`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY39`=4、`076ALBUMCITY38`=0。
- 清理（本轮实测）：**5155 → 5147 MB ≈ 27.9%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `8553f03f52143be947d2d767818ed48ecea63426`
  - builds/BluedHush.dylib `1f58dd304ec430692d6f7609268b5f38bffaebb2`
  - builds/BluedHush.plist `b1964f1b544a887ade35b3dddeeddacc0d0d1528`
  - results/album-city-39.md 首次 `d8a86f4275c14d27bd4262aecc52b48f58f4b51c`（回填在其后）

## §1 虚拟定位启动即生效（对照日志 L3505/L4324 时间线）

| 证据（EXP38 日志） | 本轮修复 |
|---|---|
| install 14:44:58 三钩已装 hasTarget=1；首参数构造 14:45:25 `latMatch=0 lngMatch=0`；14:45:32 才 =1；期间 setUser 已收集候选（L777 起） | 在参数构造层强制使用虚拟 target：`UserHTTPRequest +ng_getUserParametersBySorttype:...selectedLat:selectedLon:req_id:`（类表 L72847，enc `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`）replacement 在调用原实现前，若 `虚拟定位开 && hasTarget` 则 `latUse=@(targetLat)`、`lonUse=@(targetLon)`（只改坐标入参，不改筛选），日志 `v39 locate builder … latMatch=1 lngMatch=1 forced=1` |

- 时序四时刻（本轮日志应可直接核对）：`BHVLoc install`（已有）→ 首 `v39 locate builder`（应强制 forced=1/latMatch=1）→ `v39 setUser hit`（对齐后才收集）→ `v39 queue clear/skip prealign`（未对齐时丢弃/清空）。
- 未对齐不收集：`setUser` 命中时若 `gLatAligned=0` 不进队列，日志 `v39 queue skip prealign`；`start` 时若未对齐清空 `gUsers`，日志 `v39 queue clear prealign users=`。
- 关闭虚拟定位：不强制坐标，`gLatAligned=0`，按真实定位（同原版未命名时序，标注「原版无此证据，只验证」）。

## §2 候选来源可判

- 候选只在 `latMatch=1` 后进入 `gUsers`；`start` 日志 `probeCounts … setUser=N users=M` + 对齐状态可从 `locate builder forced/latMatch` 判读。
- 中途切定位/关虚拟定位：`gLatAligned` 变 0 后新候选被 skip；已入队旧候选未自动清（尚无定位开关事件钩），本轮未做「中途切址清队列」，标注未完成。
- 字段核实（沿用 EXP37/38 类表）：`UserBasic.target_uid` `i16@0:8`、`distance` `d16@0:8`、`online_state` `i16@0:8`、`last_operate` `q16@0:8`；影子字段类表无，保持停用。
- 配置九键对应表（原版 `runtime_nt_find_target_config`）：last_target_count↔人数上限、visit_interval_ms↔间隔、silent_run↔静默、skip_recently/skip_time_value/unit↔跳过已访、skip_shadow↔影子、skip_manual_visited↔手动、visit_online_only↔仅在线；本轮未改键名。

## §3 主页进不去 / 来访看不到（探针已装，未修）

- 新增生命周期探针（带开关 `BHFindHookProbeLife` 默认 ON）：
  - `RecentlyVisitorViewController viewDidAppear:`（类表存在；日志 `v39 hook visitor appear ok=1`，命中 `v39 visitor appear hit=N`）
  - `BDHomePagePersonDataViewController viewDidLoad`（`v39 hook home load ok=1`，命中 `v39 home vc load hit=N`）
  - `p_reloadVistorList:` 类表/探针 absent（EXP37 L410），不按它写实现。
- **本轮无修复**：主页/来访异常的成因需要新 ips/日志对照；未改悄悄看逻辑（OR 耦合/traceless 保持），未改 no_visitor_ad 钩。若真机仍异常，按 `visitor appear`/`home load` 命中与 `hooksw` 组二分定位，不猜。

## §4 面板：冻结卡禁用 + 其余保持

- 自动点赞冻结卡：`gLike.userInteractionEnabled=NO`、输入/单位 `enabled=NO`，强制单位「天」，日志 `v39 like card frozen=1 unit=day interaction=disabled`；计数 0、不弹。
- 其余面板保持 EXP36–38 布局（278×320、卡高 46、输入/单位/副文案分行）；**逐卡核字表/开态细节/约束栈布局本轮未做**（任务要求但时间不足，未冒充完成）；材质沿用 `BHVLocPanel.m` ultraThin .62 + 渐变 .30/.10/.20 + white .45 取舍。
- 特效：press/sweep/fan 代码在，日志 `v39 press card/card sweep/fan go/back`；本轮未改数值，真机可见性待验。黄圆点未动。

## §5 刷新不崩保持 + 逐组开关

| 组 | 键名 | 默认 |
|---|---|---|
| setUser | `BHFindHookSetUser` | ON（且需 `BHFindHookNearby` ON） |
| nearby | `BHFindHookNearby` | ON |
| like 探针 | `BHFindHookLike` | ON（冻结逻辑未改） |
| block | `BHFindHookBlock` | ON |
| list request 短/长 | `BHFindHookList` | OFF |
| insertUser | `BHFindHookInsert` | OFF |
| setListArray | `BHFindHookSetList` | OFF |
| feed template | `BHFindHookFeed` | OFF |
| 定位参数构造 | `BHFindHookLocate` | ON |
| 生命周期探针 | `BHFindHookProbeLife` | ON |

- 安装日志 `v39 hooksw setUser=… list=0 insert=0 setList=0 feed=0 nearby=… like=… block=…`（若字段拼接仍缺项，以实际日志为准，结果文件不编）。
- 刷新不崩保持 EXP38 关组隔离；逐组打开找元凶的验证法：先开 list 短版→刷十次→再开长版，崩即该组，发 ips 对照。

## §6 未完成/未证实（不报全功能完成）

- 启动定位：强制坐标已做，但真机首 builder 是否 forced=1/latMatch=1、列表距离是否随虚拟位置变，待日志；未接「定位未就绪」进度提示。
- 候选来源：未做中途切址清队列；未做候选来源元数据字段。
- 主页/来访：仅探针，无修复证据。
- 面板：逐卡核字、约束布局、开/关细节、跳过显示方式/每100/名单完整页未做。
- 自动点赞冻结已禁用交互。
- 原版无证据项：静默 API 分页、候选两份集合命名、详情请求产生访客，均未实现/只探针。

## 验收（Arue）

1. 冷启动虚拟定位开→看 `v39 locate builder forced=1 latMatch=1` 是否首请求即出现；列表距离是否上海量级；`queue skip prealign` 是否在未对齐时出现。
2. 访问进度/日志来源可判；关闭虚拟定位按真实。
3. 主页/来访异常时看 `visitor appear`/`home load` 命中，配合 `hooksw` 组二分。
4. 自动点赞卡点不动、单位天；面板保持。
5. 刷新十次不崩；回归白块/悄悄看/虚拟定位/隐私相册。