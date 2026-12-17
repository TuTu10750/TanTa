# 076ALBUMCITY37 — 原版对照深挖轮：候选来源换集 / 崩溃审计 / 探针 v2

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP36（`3065f78`），分支 `albumcity37` 最新 **`41a9478`**
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64 → EXIT=0
- 三件套（同名覆盖 `TanTa builds/`）：
  - `BluedHush.deb` 731,508 B，sha256 `342b79fe627bab49600b6394bd9e4406a1669dc72a6775a0e15b127497184710`
  - `BluedHush.dylib` 722,472 B，sha256 `ce5268da74e9e4c9f66d548f23e609737fb41829c7846800c8e3edc7a6d3681b`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY37`=4、`076ALBUMCITY36`=0。
- 清理（本轮实测）：**5154 → 5147 MB ≈ 27.9%**（.theos/rootless 已清）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `fe9e7024929890456eb3780fb8120e61d7a3d2ad`
  - builds/BluedHush.dylib `c0282dbf29bb09930863876428716a1298f8409e`
  - builds/BluedHush.plist `66a5f783228ae008a795b26a78806cd4e43fe091`
  - results/album-city-37.md 首次 `3a75c41e86e5d569e298498542eafb9eae91a4d5`（回填在其后）

## §1 原版证据链（先证据后探针）

| 原版证据（脱敏） | 结论 | 本轮落点 |
|---|---|---|
| hooo.bin 运行日志：`[FindTarget]` 3947 行；「用户详情请求」1822 次、「访问结束」1823 次；收集行 80 次，候选两数恒相等（264+264 等），单次最多 105 人、队列≤105 | 主候选来自宿主身边数据**两份等量集合**，访问=逐个用户详情请求；静默 API 当前 `data=0 hasmore=-1` 只是兜底 | 不再把 `UserHTTPRequest ng_getUserData...` 当主链（原版资料明确纠正）；新增 cell 赋值与适配器插入探针，寻找宿主集合真实入口 |
| 原版入口「注入 UIView（排序栏右侧，对齐安卓 sortTabBar）」 | 入口形态：排序栏行内 | 现有入口已锚排序栏（EXP34 起，日志 `entry frame/sort`），不回归 |
| `runtime_nt_find_target_config` 9 键实值（last_target_count=100000、visit_interval_ms=1500、silent_run=true、skip_time_value=1/unit=hour…） | 面板九项/八卡对应 | 当前键名自有但语义一致；结果标注对照；单位分/时/天为用户要求扩展 |
| `runtime_nt_auto_visit_times` 86383 条毫秒时间戳、`runtime_nt_visit_times` 661 条另一份；`runtime_skip_list` list of dict（internal_uid/avatar_url/nickname） | 自动访/手动访分开存；名单三键结构 | 我们键名 `BHFindVisitedAuto/BHFindVisitedManual` 分开存 ✓；名单存 uid/name（少 avatar_url，原版有证据，本轮未加，标注差异） |
| 原版资料未命名两份集合 | **原版资料未命名、类表未定位** | 不猜集合名；用探针找真实触发点 |

## §1 探针 v2（从证据推，命中次数真机填）

| 探针/钩 | 类表 encoding | 装钩日志 | 命中计数 | 原版证据出处 |
|---|---|---|---|---|
| `BDNearbyListTableViewCell setUser:` | `v24@0:8@16`（EXP36 probe exists=1） | `v37 hook setUser ok=1` | `v37 setUser hit=N modelCls=…`（首命中+每10） | 类表 L? `setUser:`；cell 赋值是候选数据载体（EXP36 已探） |
| `BDNearbyDataAdapter insertNewUerListWithModel:sortType:hasMore:` | `v36@0:8@16@24B32` | `v37 hook insertUser ok=1` | `v37 insertUser modelCls=… keyCount=` | 类表已知存在（任务书 §1 点名） |
| `BDNearbyDataAdapter setListArray:` | `v24@0:8@16` | 旧钩保留 | `v36/v37 capture listArray hit/count` | 旧零触发，仅死活证据 |
| `URPNearbyFeedService handleUrl:params:otherInfo:sender:callback:` | `@56@0:8@16@24@32@40@?48` | 旧钩保留 | `template feed hit=` | 旧零触发，仅死活证据 |
| `UserHTTPRequest ng_getUserData...`（实例短/长） | `v84`/`v116` | 旧钩保留 | `request chain hit=` / `long hit=` | EXP36 真机全零；原版资料说明非主链，保留作死活 |
| `UserHTTPRequest +ng_getUserParametersBySorttype:...` | `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88` | 仅探针（EXP36 未装） | — | 类表 L72847；本轮仍只探针（不猜返回结构） |
| `UserHTTPRequest getUserInformationWithUID:success:failure:` | `v40@0:8@16@?24@?32` | 旧探针，候选访问调用 | `v37 silent visit uid/ok/fail` | 原版「用户详情请求」方向一致，但**是否同一宿主方法原版无证据，只探针验证** |

- 收集路径：`setUser:` 命中即把 user 模型加入 `gUsers`（去重 uid，只读不写），候选优先 `gUsers` → `gListArray` → 表格 cell 旧路；`start` 日志带 `probeCounts … setUser=N users=M`。
- 高风险路径已避开：不在 cell 构建路径遍历 subviews、不读写 UIKit 集合、不在主线程外碰 UI。
- **命中次数本轮无真机值**，结果文件不填假数；真机看 `v37 setUser hit` 与 `probeCounts setUser/users`。

## §2 崩溃审计（钩子签名逐条核）

| 钩子 | 类表/探针 encoding | 我们的 replacement 参数 | 结论 |
|---|---|---|---|
| `BDNearbyListTableViewCell setUser:` | `v24@0:8@16` | (id,SEL,id) | 一致 |
| `BDNearbyDataAdapter setListArray:` | `v24@0:8@16` | (id,SEL,id) | 一致 |
| `BDNearbyDataAdapter insertNewUerListWithModel:sortType:hasMore:` | `v36@0:8@16@24B32` | (id,SEL,id,id,BOOL) | 一致 |
| `BDNearbyBViewController viewDidAppear:` | `v20@0:8B16` | (id,SEL,BOOL) | 一致 |
| `URPNearbyFeedService handleUrl:params:otherInfo:sender:callback:` | `@56@0:8@16@24@32@40@?48` | (id,SEL,id,id,id,id,id) | 一致（5 参数） |
| `UserHTTPRequest ng_getUserData...` 短 | `v84@0:8@16q24Q32@40i48@52@60@?68@?76` | (id,SEL,id,long long,unsigned long long,id,int,id,id,id,id) | 一致（7+2 block） |
| `UserHTTPRequest ng_getUserData...` 长 | `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108` | (id,SEL,id,ULL,LL,ULL,id,int,id,id,id,id,id,id,id) | 一致（13+2 block） |
| `BDHomePageBlockController onBlock:` | `v24@0:8@16` | (id,SEL,id) | 一致 |
| `BDDynamicHttpRequest markLikedForDynamicWithID:type:isFromCircle:img_id:success:failure:` | `v60@0:8@16Q24B32@36@?44@?52` | (id,SEL,id,ULL,BOOL,id,id,id) | 一致（冻结，未改） |

- 崩溃 ips 边界：`EXC_BAD_ACCESS / SIGKILL / KERN_PROTECTION_FAILURE`、termination `CODESIGNING`、Invalid Page；主线程；栈顶未知镜像、下两帧宿主主程序，**栈无我们 dylib 帧**；注入镜像（我们 + libsubstrate/libFLEX）当时在场；崩溃在上一进程启动后约 12 秒，下一次启动同批钩子装载未再崩。结论：**证据不足归因，不写「与我们无关」，不猜元凶**。
- 本轮可能的崩溃缓解（有证据的工程修正）：响应 success 回调可能来自非主线程，原实现直接改全局数组并调 UI（`TGStep`）；本轮把 `TGParseUsers` 包 `dispatch_async(main)`，避免后台线程碰 UI/共享状态。
- 逐组开关：探针/钩子按组安装，崩溃时可按组关停（本轮未新增用户可见开关，代码内分组日志 `hook ... ok=1` 可对应二分）。

## §3 功能状态（原版对照，未生效不报）

- 已接：`setUser:` 候选捕获（新链）→ `gUsers` 去重 → 跳过规则 → 逐个 `getUserInformationWithUID` 静默访问。
- **未证实/未完成**：
  - `setUser:` 真机命中次数未知；若仍 0，说明 cell 配置链也不是（下一轮按 `insertNewUerList` / 适配器方法继续二分，不猜）。
  - 两份等量集合名称：**原版资料未命名、类表未定位**，本轮不猜。
  - 静默 API 分页：原版自身 `data=0 hasmore=-1`，仅兜底；我们未实现分页重放（原版证据不足，本轮不做）。
  - 详情请求是否产生访客：**原版无此证据，只探针验证**（双账号 A/B）。
  - 跳过显示方式、每 100 人提示、名单完整页：原版有截图证据但本轮未实现，不冒充满分。
  - 影子字段：类表无 `is_shadow/is_stealth`，**原版无此证据，本轮不再用该字段**（当前 `shadow=0`，开关无效并如实标注）。

## §4 面板/特效（保持）

- 面板保持 EXP36：H 320、卡高 46、输入/单位/副文案分行、横卡与按钮间隔 10；材质沿用虚拟定位 `BHVLocPanel.m` ultraThin .62 + 渐变 .30/.10/.20 + white .45 对比层（定版无该 tint，取舍已注）。
- 特效：press 0.95 / card sweep α0.55 / fan α0.45 1.9s，日志 `v37 press card`、`card sweep`、`fan go/back`；真机可见性待验（硬项保留）。
- 黄圆点 touch_trail 未动；自动点赞冻结（计数 0、不弹）。

## §5 验收（Arue）

1. 不崩：冷启动→身边页→刷列表→开面板→开始/暂停/清除全程；崩了发新 ips，按组日志二分。
2. 功能：先刷身边列表→看 `v37 setUser hit=N` 与 `start probeCounts setUser/users`；命中则看 `silent visit`；全 0 则报断点，不报生效。
3. 面板/特效/入口保持；黄圆点正常。
4. 自动点赞冻结。
5. 回归：白块、悄悄看、虚拟定位/水波纹、隐私相册照旧。

## 文件

- 修改：`BHTarget.m`（setUser/insert 探针、gUsers 候选、线程安全 parse、v37/tag）
- Tag 字符串：`BHSecret.m`、`BHVLocPanel.m`、`BHVLocBar.m`
- 交换仓：`results/album-city-37.md` + 三件套同名覆盖。