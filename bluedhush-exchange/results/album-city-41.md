# 076ALBUMCITY41 — 主页/来访被返回：去掉静默访问自动 pop + 导航探针

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP40（`8004a18`），分支 `albumcity41` 最新 **`89d9e22`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 733,404 B，sha256 `faf1c4e739b9984041cc6e6399c5ae0cd832bbd428ac3d3856f2feda972dd962`
  - `BluedHush.dylib` 722,576 B，sha256 `58d1af1589faaa4594e574cc98ffc063dc80bdcc2c16d6b498e95b7205d7cb7f`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY41`=4、`076ALBUMCITY40`=0。
- 清理（本轮实测）：**5156 → 5148 MB ≈ 27.9%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `713740e610d090e5e6e78925d03a46a52a1d6510`
  - builds/BluedHush.dylib `ee2cf893f169119526bfc5ae71705756c2de451d`
  - builds/BluedHush.plist `66da6c8d98c524038370cd6b4105f541ab2d52dc`
  - results/album-city-41.md 首次 `c65110a2a9d5940102793ec93eab8a35c7c46ad4`（回填在其后）

## §1 主页/来访被返回（首因修复 + 探针）

### 代码审计结论

| 位置 | 动作 | 触发条件 | 判 topVC | 结论 |
|---|---|---|---|---|
| `BHTarget.m TGStep` 尾部 scheduled `TGPop()` | 静默访问后 1.5s 执行 `popViewController`/`dismissViewController` | 每次访问（**静默访问不打开页面**） | 否 | **已证根因级风险**：静默访问后无条件 pop 会弹掉用户正在看的主页/来访页；EXP41 日志「主页 1–7 秒后被返回」与访问间隔 1500ms 吻合 |
| `TGFooter` | 出发宿主 footer `beginRefreshing` | 候选耗尽 | 否 | 在主页/来访时也可能触发列表刷新；已加 `TGIsNearby` 门控 |
| `BHTargetRefreshEntry` | 入口显隐/挪位 | 0.5s 定时 | 是（仅身边显示） | 只改隐藏属性，不改导航 |
| `BHRemoveSweep` walk/purge | 改 header frame/高度、扫藏 | 每次 sweep/布局 | 否（历史注释已记「按页分流」） | 高频动作已证（日志 3849 条），是否触发导航返回**未证实**；本轮未改（白块红线），列 §8 待二分 |
| `BHVLocBar` topVC 轮询 | 只读转换日志 | 0.5s | 是 | 无导航调用 |

### 本轮修复

1. **静默访问不再自动 pop**：`TGStep` 尾部只在「我们真的通过 `didSelectRowAtIndexPath` 打开过页面」时 `TGPop()`（该回退路径已不用），否则打 `v41 no auto-pop silent visit`，**不碰导航栈**。这直接消除「用户看主页/来访时被访问流程弹回」的路径。
2. **列表刷新只在身边页**：`TGFooter` 增加 `TGIsNearby(TGTopVC())` 门控，非身边页跳过并打 `v41 footer skip not-nearby`；访问与计数照常（离开身边页不暂停访问）。
3. **导航探针（一次性、开关 `BHFindHookNav` 默认 ON）**：
   - `UINavigationController -popViewControllerAnimated:`（enc `@24@0:8B16`）
   - `UIViewController -dismissViewControllerAnimated:completion:`（enc `v32@0:8B16@?24`）
   - `UITabBarController -setSelectedIndex:`（enc `v24@0:8q16`）
   入口日志 `v41 nav pop hit=N our=0/1`（`our`=调用栈是否含 `BluedHush`）、`v41 nav dismiss hit=N`、`v41 nav tabselect hit=N`。安装日志 `v41 hook nav pop/dismiss/tabselect ok=1`。
   判读：若主页被返回时出现 `nav pop` 且 `our=0`，则是宿主自身 pop（非我们）；若 `our=1` 再按我们的栈定位。**本轮不给因果结论**，只给探针。

### 未证实

- start 之前主页也已返回 3 次（EXP41 日志 16:04:15–16:04:30），当时访问未启动；该段与本轮修复无关，仍需日志+二分确认（`BHRemoveSweep` 组为最大嫌疑但无证据）。
- 来访页被返回：我们的 `TGPop` 同样会弹掉它（已修），但 EXP41 日志无来访 topVC 记录，不能断言已根治。

## §2 启动定位（未修，保持证据）

- EXP41 日志首 builder 16:04:08 `latMatch=0`，16:04:10 起 =1（约 2 秒）；原版 0.78 秒即生效。本轮**未改** BHVLoc 宿主坐标层时序，只保留只读 builder 探针；启动定位仍可能先真实后虚拟，不假装修好。
- 队列顺序验证/切址清队列未做。

## §3 面板（保持，未补细节）

- 冻结点赞卡仍禁用交互、单位「天」（EXP40 已成立）。
- 逐卡核字/约束栈/开态细节本轮未做（多轮欠账，不冒充完成）；特效代码保留。

## §4 非回归

- 默认组与 EXP40 相同（setUser/nearby/like/block ON，list/insert/setList/feed OFF）；刷新不崩基线保持；success 计数/重启续上保持。
- 悄悄看/虚拟定位/白块/隐私相册等未改，仅 BHTarget + tag 字符串改动。

## §8 需要 Arue 补充的证据（逐项状态）

1. **EXP41 真机日志一份**（冷启动→刷新→开始→点主页停留 10 秒→来访停留 10 秒→回身边）：判导航探针/四时刻只能看日志。
   - **状态：仍缺**（本轮基于 EXP41 已给日志分析，新包需新日志验证）。
2. 若主页/来访仍被返回：录屏+同段日志（返回瞬间前后 5 秒）。
   - **状态：待验**（若新包仍复现则需）。
3. （上轮）开关/SIGABRT 二分：刷新不崩未复现，**暂不需要**。

## 已知未完成（不报全功能完成）

- 主页/来访「被返回」：已消除静默访问后的自动 pop 与异地 footer 刷新；start 前返回段未解释，探针已就位。
- 启动定位宿主层未修；面板细节未补；跳过显示方式/每100/名单完整页未做。
- 自动点赞冻结（禁用交互，单位天）。
- `BHRemoveSweep` 组未加开关（白块红线），需下一轮按 §8 日志决定是否加只读计数/开关。