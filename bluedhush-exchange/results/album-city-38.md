# 076ALBUMCITY38 — 闪退根治 + 定位对齐探针 + 访问可验证 + 面板保持

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP37（`41a9478`），分支 `albumcity38` 最新 **`f50b975`**
- 三件套（`TanTa builds/` 同名覆盖）：
  - `BluedHush.deb` 732,674 B，sha256 `80b2843033750d82763ddc6cde7e6218f1dd6035f77493940191f026cde6ef2c`
  - `BluedHush.dylib` 722,512 B，sha256 `e301656609624af4efff19233f78166f7e3ee80cbe22ea729e4c3514cf1c9019`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY38`=4、`076ALBUMCITY37`=0。
- 清理（本轮实测）：**5155 → 5147 MB ≈ 27.9%**（.theos/rootless 已清）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `ba5ae78a84e2afb653323b0e16fb326438db6551`
  - builds/BluedHush.dylib `dba10b3e583c6d480084a493b8ff684d23c2e584`
  - builds/BluedHush.plist `52c6eb3c3921b518ed5721135b4f05e2f6d96043`
  - results/album-city-38.md 首次 `981e2e90157d124686f1f3271b9e8b9b99e8851b`（回填在其后）

## §1 闪退：逐组开关 + 签名审计（证据来自 EXP37 日志/ips）

### 逐组开关表（本轮新增，默认态见下）

| 组 | 键名 | 默认 | 依据 |
|---|---|---|---|
| setUser 候选捕获 | `BHFindHookSetUser` | **ON** | EXP37 日志 `setUser hit=21 modelCls=SearchUsersData`，候选 12 人来源；只读模型、加去重 |
| nearby 生命周期 | `BHFindHookNearby` | ON | 日志 `capture nearby hit=1`，低风险 |
| list request 实例短/长 | `BHFindHookList` | **OFF（本轮改默认关）** | EXP37 日志 14:15:59 刷新触发 `request long hit=1`，2 秒后进程崩溃（ips-2 同栈形）；开关关闭即不再挂长版/短版钩子，刷新路径排除该组干扰 |
| insertNewUerList | `BHFindHookInsert` | **OFF** | 日志 `insertUser keyCount=0` 无有效数据，风险收益不成立，先关 |
| setListArray | `BHFindHookSetList` | **OFF** | EXP34/35/36/37 连续四轮零触发，保留代码但默认不挂 |
| feed template handleUrl | `BHFindHookFeed` | **OFF** | 连续多轮零触发，默认不挂 |
| 定位参数构造探针 | `BHFindHookLocate` | ON | §2 本轮需要证据，见下 |

- 安装日志 `v38 hooksw setUser=… list=0 insert=0 setList=0 feed=0 nearby=1` 可逐组对账；每个钩子 `hook … ok=1` 仍逐条打。
- 说明：这不是「猜元凶」，而是把刷新时唯一新触发的长版请求组隔离出来做二分；若不崩，下一轮再逐组打开定位真链。

### 签名审计表（类表 encoding vs replacement）

| 方法 | 类表 encoding | replacement | 结论 |
|---|---|---|---|
| `BDNearbyListTableViewCell setUser:` | `v24@0:8@16` | (id,SEL,id) | 一致，默认 ON |
| `BDNearbyBViewController viewDidAppear:` | `v20@0:8B16` | (id,SEL,BOOL) | 一致，默认 ON |
| `UserHTTPRequest ng_getUserData...` 短 | `v84@0:8@16q24Q32@40i48@52@60@?68@?76` | (id,SEL,id,LL,ULL,id,int,id,id,id,id) | 一致，默认 OFF（可开） |
| `UserHTTPRequest ng_getUserData...` 长 | `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108` | (id,SEL,id,ULL,LL,ULL,id,int,id,id,id,id,id,id,id) | 一致，默认 OFF（可开） |
| `BDNearbyDataAdapter insertNewUerList...` | `v36@0:8@16@24B32` | (id,SEL,id,id,BOOL) | 一致，默认 OFF |
| `BDNearbyDataAdapter setListArray:` | `v24@0:8@16` | (id,SEL,id) | 一致，默认 OFF |
| `URPNearbyFeedService handleUrl:...` | `@56@0:8@16@24@32@40@?48` | 5 参数 | 一致，默认 OFF |
| `UserHTTPRequest +ng_getUserParametersBySorttype:...selectedLat:selectedLon:req_id:` | `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88` | 11 参数 + 返回值 | 一致，默认 ON（仅探针/日志） |
| block 包装 | success 回调统一 `dispatch_async(main)` 解析/更新，后台不碰 UI | — | 线程安全修正（本轮） |

### 崩溃边界（如实）

- ips-1/ips-2 均为 `EXC_BAD_ACCESS/SIGKILL / KERN_PROTECTION_FAILURE / CODESIGNING Invalid Page`，主线程，栈无我们 dylib 帧，注入镜像在场；ips-2 对应日志进程：14:15:59 刷新触发长版请求 → 14:16:00 第 7 次 visit → 14:16:01 崩。
- 本轮处置：关掉刷新路径上的长版/短版请求钩 + insert/setList/feed 组（默认 OFF），保留已证有效的 setUser 组；成功/失败回调全部回主线程。**不写「与我们无关」，不猜元凶**；真机刷新十次不崩为验收点，若再崩按 `hooksw` 逐组二分。

## §2 定位对齐（探针已装，修复未完成）

- 已装 `UserHTTPRequest +ng_getUserParametersBySorttype:...selectedLat:selectedLon:req_id:` 钩，日志 `v38 locate builder offset=… latMatch=0/1 lngMatch=0/1 hasTarget=…`（与 BHVLoc target 比较，只打布尔），返回字典只打 `latKey/lngKey` 与键数，`v38 locate params …`。
- 列表加载链路证据：EXP37 日志宿主城市「深圳」、虚拟定位条上海、候选距离个位数 km（与上海/深圳均需比对）；**原版资料未命名候选收集与虚拟定位坐标关系 → 原版无此证据，只探针验证**。
- 本轮未改列表加载/筛选入参（无证据判定注入点）；若 `latMatch=0`，进度小字应标「定位未对齐」——本轮尚未接该提示（待真机结论），不假装已在虚拟位置访问。

## §3 访问可验证（success 才计数，续上已访）

- 改进：发起时只打 `v38 visit request`，**只有 success 回调**回主线程后 `gDone++`、记录已访、进度小字「成功」；failure 打 `v38 visit failure`，进度标失败；不再发起即 +1。
- 启动时 `gDone = BHFindVisitedAuto.count`，重启续上已访人数/跳过已访计数（依据原版 `runtime_nt_auto_visit_times` 持久化形态）。
- 发起/成功/失败三数：日志 `visit request` / `visit success` / `visit failure` 可对账；真机数值本轮无。
- 访客页被退回：**本轮未改**；EXP37 日志只有 `p_reloadVistorList: absent` 探针与 `no_visitor_ad on=1`，**证据不足归因，不猜**；未改悄悄看逻辑（红线保持）。
- 字段核实：uid/distance/online_state/last_operate 有类表；影子字段无证据停用（shadow=0，开关无效标注）。
- 双账号法：A 访问 B，B 访客列表出现 A=成立；否则详情请求不算访问，如实报。

## §4 面板（保持，不主动大改）

- 维持 EXP36/37 的 278×320、卡高 46、输入/单位/副文案分行、横卡与按钮间隔 10；材质 `BHVLocPanel.m` 定版 ultraThin .62 + 渐变 .30/.10/.20 + white .45 对比层（定版无该 tint，取舍注明）。
- 开/关态细节：卡开态白底蓝字、关态白 0.82 深字；点按即时切换并持久化（现有 `TGSI`）。
- 特效：press 0.95、card sweep α0.55、fan α0.45/1.9s，日志 `v38 press card/card sweep/fan go/back`；真机可见性硬项保留。
- 缺字错位：本轮未新增布局改动（上一轮已修），真机核字结果待验；黄圆点未动。

## 已知未完成/未证实（不报全功能完成）

- 闪退：长版请求组已默认关闭，是否根治需真机刷新十次验证；若仍崩按组二分。
- 定位对齐：只装了参数构造探针，未改列表加载坐标；`latMatch=0` 时未接「定位未对齐」暂停逻辑（待真机）。
- 访客页退回：未定位、未改。
- 跳过显示方式/每100提示/名单完整页：未实现。
- 自动点赞冻结（计数 0、不弹）。

## 验收（Arue）

1. 冷启动→身边页下拉刷新 ×10、运行中刷新 ×10、暂停/清除后刷新：不崩；崩了发 ips 按 `hooksw` 关组。
2. 看 `v38 locate builder latMatch/lngMatch` 判断定位是否对齐；未对齐本轮只报结论。
3. 访问：`visit request` / `visit success` / `visit failure` 三数对账；重启 done 续上；访客页能正常打开（本轮未改，若仍退回按证据再查）。
4. 面板/特效/黄圆点保持；自动点赞冻结。
5. 回归：白块、悄悄看、虚拟定位/水波纹、隐私相册照旧。