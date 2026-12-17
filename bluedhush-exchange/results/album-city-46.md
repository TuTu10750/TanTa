# 076ALBUMCITY46 — 切页闪退：全安全态（sweep 总开关默认关）+ 稳健 topVC + adapter 判类

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP45（`c74f538`），分支 `albumcity46` 最新 **`211c576`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 735,150 B，sha256 `7543bf59e200996ff0c1a4a29d7958be335d8567ba31453e312ab552a59338ff`
  - `BluedHush.dylib` 722,712 B，sha256 `fd5c15e95c50800d1a7cca68bedf81eb9e02a454191e9b377310917cd510687b`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY46`=4、`076ALBUMCITY45`=0。
- 清理（本轮实测）：**5160 → 5152 MB ≈ 28.0%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `c889c2fdfcfff4712ff06ce5d4c7bb4ff19e99ce`
  - builds/BluedHush.dylib `28ef6d1b6e82a202dfba66d22860530083101240`
  - builds/BluedHush.plist `64f4ce9e1f05c01f7e7a9f89d731d2b4231bacbf`
  - results/album-city-46.md 首次 `7e48d8f42469998ec7648c49d66b410961b90aab`（回填在其后）

## 两挂载 ls 确认

- 插件 `/var/minis/mounts/82775BB2-CF34-403A-B4A2-EF3F5D9E5F2D`：**未挂载（路径不存在）**，如实报，未写入。
- 原版 `/var/minis/mounts/334B9464-8ACC-48C9-B36C-A0E3976B3510`：**可读**，只读比对，未复制/未推原文（结构/键名/计数结论沿用 EXP44/45，本轮未新增原文结论）。

## §1 切页闪退（按「离开身边即崩」重做）

| 项 | 本轮状态 | 证据 |
|---|---|---|
| 稳健 topVC 判定 | 新增 `BHR46TopVC()`：presented→tab.selected→nav.top→自定义容器取最后一个可见 child 循环；不命中日志 `[BHRemove] v46 top not-nearby cls=<类名>`（前 5+每 100） | 针对 EXP45「walk skip 0 行」根因：旧判定在自定义容器处停住 |
| walk/sweep 总开关 | **新增 `BHSwitch_sweep_ui` 默认 NO（安全态）**：`v46 sweep disabled by switch` / `v46 walk disabled by switch`；关时 sweep/walk 完全不跑 | 默认安全态优先；**代价：白块 sweep 默认停，广告可能露头，红线冲突已在结果标注，需 Arue 决定是否恢复开** |
| 入口 NSTimer | 每次 tick 先判 topVC，非身边直接隐藏入口并 return，不再做定位/重排 | `TGTick` 门控 |
| 面板 CADisplayLink | `BHSwitch_loc_panel_fx` 默认 NO（EXP45 已加，保留） | `v45/v46 panel fx disabled by switch` |
| 定位条 NSTimer | `BHSwitch_loc_bar_timer` 默认 YES，每次 tick 判开关 | `v46 bar timer disabled`（关时） |
| 面板 dispatch_after | 未独立开关（面板打开才触发），列审计表 | — |
| BHRemoveSweep dispatch_after | 随 `BHSwitch_sweep_ui` 默认关 | — |

- 全代码复搜：`dispatch_after`/`NSTimer`/`CADisplayLink` 命中集中在 BHTarget（TGStep/入口/TGCell sweep）、BHVLocBar timer、BHVLocPanel displaylink+2 处 dispatch_after、BHRemoveSweep 合并调度；本轮全部有门控或默认安全态（面板 dispatch_after 随面板）。
- **nav 探针**：tabselect 每次命中打 `v46 nav tabselect hit=N idx=… topBefore=…`；pop/dismiss 保留 `ourFrames/topBefore/ourFirst`。
- 二分矩阵：关 `BHSwitch_sweep_ui`（默认已关）仍崩→不是 sweep/walk；开回崩=定点；开 `BHSwitch_loc_panel_fx` 崩→面板 displaylink；全安全态仍崩→不在延迟回调表内（只查日志，不换方案）。
- **未真机验证**：默认安全态是否让切我的/消息页不崩，需要 §8 日志；不写已修。

## §3 候选定源

- `TGDumpAdapter` 增加接收者类判定：**只在类名含 `BDNearbyDataAdapter` 时取 `listArray/gridArray`**；setUser（cell）路径不再 KVC，`valueForUndefinedKey` 异常刷屏应归零（EXP45 30 次）。
- insert 钩仍在防护前打 `v46 adapter list/grid/equal`；setListArray 钩打 equal 行；取数异常打 `adapter count exception`。
- EXP45 真机一条 `list=62 grid=21 equal=0` → 未定源；本轮需多时刻计数（冷启动首批/刷新/补页）再判，不推理。

## §4 定位四时刻

- 保持 EXP44 `BHVLocPrimeHost`（install 写宿主缓存，`prime host write=1`）+ 只读 builder 探针；EXP45 顺序为 prime→首收集→首 builder，本轮未改时序，如实标未收口。

## §2 面板（仍未重写，明确欠账）

- 约束/栈布局整节、逐卡核字表、开/关态、扇形水波**本轮仍未做**（连续第三轮欠账，如实报，不冒充完成）。
- 冻结点赞卡禁用、单位天保持；面板 displaylink 默认关 → 水波默认不可见（安全态，不冒充特效完成）。
- 逐卡文案期望值：100000 / 1500 毫秒 / 跳过已访 24 时「该时段内已访 N人」/ 🚫「标记的人 · N人」/ 手动访「手动访问过 · N人」/ 静默「关则每100人弹窗」/ 影子「分身定位」/ 仅在线 30 分「内上线过才访问」/ 点赞 1 天「已点赞 0 · 冷却中 0」/ 取消·开始。

## §5 保持/回归

- 计数每开始 0、主页未退回、success 才计数、指针防护保留；hooksw actual 位序 `[list,long,setUser,insert,setList,feed,like,block]`。
- 只改 BHRemoveSweep/BHTarget/BHSettingsKeys/BHSettings + tag；悄悄看/虚拟定位面板/水波算法/隐私相册未改。
- **风险标注**：`BHSwitch_sweep_ui` 默认关会让白块/去广告 sweep 不跑（红线冲突），本轮为崩溃安全态取舍；如 Arue 要恢复白块需把开关打开（结果明说，不隐瞒）。

## §8 证据状态

1. **EXP46 真机日志**（冷启动身边刷新滚动→切我的页 10 秒→切消息页 10 秒→开始计数→来访/主页/聊天→回身边）：**仍缺**；开关状态行、nav 命中、skip 汇总、四时刻、adapter 计数都只能看它。
2. ips 已确认拿不到，不再索要；再崩只发日志+崩前操作一句话。

## 已知未完成

- 切页闪退：未真机验证；只做安全态与探针，不写已修。
- 面板整节连续第三轮未做（最大欠账）。
- 候选定源未取真机计数；定位四时刻未收口。
- 插件挂载本轮缺失。