# 076ALBUMCITY45 — 延迟回调开关全量（安全态）+ adapter 探针前移 + walk skip 日志

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP44（`b92edf9`），分支 `albumcity45` 最新 **`c74f538`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 734,834 B，sha256 `218ea9421b36aef85d4201a8b4d495d1a889f083b02e0f4e37cdb41933b3744b`
  - `BluedHush.dylib` 722,688 B，sha256 `0d019d692f0e9b81a63a28b15203bd46cde4886c7d398691a43705a69174d5eb`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY45`=4、`076ALBUMCITY44`=0。
- 清理（本轮实测）：**5159 → 5151 MB ≈ 28.0%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `1b72da41549f54921904042b15648bb6b2042952`
  - builds/BluedHush.dylib `0f6aa392d4468c0fa9c5c4936a672c9d23db5006`
  - builds/BluedHush.plist `2b1d11733be8439ba1d810651d8ed103692a3281`
  - results/album-city-45.md 首次 `bf051b5e1cededeba1a586cb89383a4138748ef9`（回填在其后）

## 两挂载 ls 确认（只看不写）

- 插件沙盒 `/var/minis/mounts/82775BB2-CF34-403A-B4A2-EF3F5D9E5F2D`：**本轮检查时未挂载（路径不存在）**，如实报，未做任何写入。
- 原版沙盒 `/var/minis/mounts/334B9464-8ACC-48C9-B36C-A0E3976B3510`：**可读**（Documents/Library 均在），只用只读方式查看结构/计数，未复制、未推原文。

## §1 延迟回调独立开关（本轮补）

| # | 位置 | 开关键（包内 strings 已核） | 默认 | 行为 |
|---|---|---|---|---|
| 1 | BHTarget TGStep dispatch_after | `BHFindHookSetUser` 组（随寻找目标） | ON | 现有 |
| 2 | BHTarget 入口 NSTimer 0.5s | 随寻找目标入口 | ON | 现有 |
| 3 | TGCell sweep dispatch_after | 面板组 | ON | 只 remove 自身 layer |
| 4 | BHVLocBar NSTimer 0.5s（中风险） | **`BHSwitch_loc_bar_timer`** | **ON**（默认保持功能） | 每次 tick 先判开关，关时 `v45 bar timer disabled`（限 3 条） |
| 5 | BHVLocPanel CADisplayLink（高风险） | **`BHSwitch_loc_panel_fx`** | **OFF（安全态）** | `startIfNeeded` 入口判开关，关时 `v45 panel fx disabled by switch`（限 3 条），不创建 displaylink；打开面板不再跑水波 |
| 6 | BHVLocPanel dispatch_after 0.27/0.32s | 随面板 | ON | 面板打开才触发 |
| 7 | BHRemoveSweep 合并 sweep | 随白块 | ON | EXP42/43 双门控 |

- 默认安全态：**高风险 displaylink 默认关**；中风险 bar timer 默认开但每次判开关（可一键关）/面板关即停；其余保持现行。
- 二分矩阵（Arue 真机逐个关）：见下表，仅给判读法，不要求全部试。

| 关掉的开关 | 预期判读 |
|---|---|
| `BHSwitch_loc_panel_fx`（默认已关） | 点我的页仍崩 → 不是面板 displaylink |
| `BHSwitch_loc_bar_timer` 设 NO | 仍崩 → 不是 bar timer；不崩=定位条 timer 定点 |
| 寻找目标整组（`BHFindHookSetUser`+入口） | 仍崩 → 与寻找目标无关（日志已指向全局） |
| 白块/sweep（现有组） | 仍崩 → 不是 sweep/walk |
| 全关仍崩 | 崩溃不在延迟回调表内，下一步只查日志/函数（不换方案试错） |

### 离开身边 UI 全停（证据形态修正）

- 旧问题：EXP44 日志 `walk skip` 0 行、`walk purge` 105 行。本轮 `walk:` 非身边分支改为**汇总计数日志** `[BHRemove] v45 walk skip not-nearby n=N`（前 5 条 + 每 50 条），`sweepNow` 同样 `v45 sweep skip not-nearby n=N`。
- 预期：非身边时段 `walk purge` 应为 0，`walk skip` 汇总在。**本轮未真机验证**，不报通过。

### nav 探针命中行

- `tabselect` 改为**每次命中都打**：`v45 nav tabselect hit=N idx=… topBefore=…`（之前首次/每 5 次导致无记录）。
- pop/dismiss 保留 `ourFrames/topBefore/ourFirst`。

## §2 面板（未完成整节重写，如实）

- 约束/栈布局、逐卡核字表、开/关态细节、扇形水波**本轮未做**（时间不足）；面板保持 EXP36–44 现状；材质出处仍为 `BHVLocPanel.m` ultraThin .62 + 渐变 .30/.10/.20 + white .45 取舍。
- 冻结点赞卡禁用、单位天保持；displaylink 默认关（安全态）意味着水波默认不可见，需开 `BHSwitch_loc_panel_fx` 才跑。
- 逐卡文案清单（供下轮核字）：人数上限 100000 / 间隔毫秒 1500 / 跳过已访 24 时「该时段内已访 N人」/ 🚫「标记的人 · N人」/ 手动访「手动访问过 · N人」/ 静默「关则每100人弹窗」/ 影子「分身定位」/ 仅在线 30 分「内上线过才访问」/ 点赞横卡 1 天「已点赞 0 · 冷却中 0」/ 取消·开始。

## §3 候选定源（探针前移）

- `TGDumpAdapter(self)` 现在在 `TGSetUser`/`TGInsertUser` **指针防护之前**执行：即使入参为 0 也打 `v45 adapter list=N grid=M equal=0/1`；取 count 失败打 `v45 adapter count exception=…`，不再静默 0 行。
- 判据不变：`list==grid` 且量级对 = 同响应双份定源；不等如实报未定+计数对照表。
- 字段表：`UserBasic.target_uid i16@0:8`、`distance d16@0:8`、`online_state i16@0:8`、`last_operate q16@0:8`；影子字段无类表证据，停用。

## §4 定位四时刻（未新增改动）

- 保持 EXP44 `BHVLocPrimeHost`（install 时写宿主缓存，日志 `prime host write=1`）与只读 builder 探针；四时刻顺序：`BHVLoc install → prime host write → 首 builder(latMatch) → 首 setUser`。EXP44 日志 prime 后 11 秒才有 builder、收集先于 builder，本轮未改时序，如实标未收口。

## §5 保持

- 计数每开始 0、主页未退回、刷新不崩、success 才计数、指针防护（setUser/insert skip invalid）保留。
- actual 位序 `[list,long,setUser,insert,setList,feed,like,block]`；本轮 insert 探针默认 ON → actual 预期 `00110011`（与 EXP44 日志一致）。
- 只改 BHTarget/BHRemoveSweep/BHVLocPanel/BHVLocBar/BHSettingsKeys/BHSettings + tag；悄悄看/白块/水波算法/虚拟定位面板未改。

## §8 证据状态

1. **EXP45 真机日志**（冷启动刷新滚动→开始→我的/来访/主页/聊天各 10 秒→回身边）：**仍缺**；验收矩阵、`walk skip`/`adapter equal`/`nav tabselect` 四时刻都只能看它。
2. 崩溃 ips：Arue 已确认拿不到，不再索要；再崩只需日志+崩前一句话（任务书 §8）。

## 已知未完成（不报全功能完成）

- 我的页闪退：只补开关与日志/探针，**未真机验证**；默认安全态未过矩阵，不写已修。
- 面板整节重写未做（最大欠账）。
- 候选定源：探针已前移，真机计数未取；定位四时刻未收口。
- 插件挂载本轮缺失，沙盒对照仅原版侧可做；未复制原文。