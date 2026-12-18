# 076ALBUMCITY83 — 追踪功能首次实现（对照证据，试验性）

- 基线：EXP82（`albumcity82` 0733f74f）；分支 `albumcity83` 最新 **`5070f0c`**
- 编译：Altare `sg-sgp08.altare.global:32641` Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa builds 同名覆盖）：
  - deb 887,566 B sha256 `ff0765ae178d46f555dd012945fb445f41b0299bd02f4018d7636e56a3cf0279`
  - dylib 1,040,600 B sha256 `7effafbd2ccfd626478784f9777c7ed8767e7eb854ce790810ac1a219d9e73e5`
  - plist 76 B sha256 `8c97ffce…`
- Tag：`076ALBUMCITY83`=1（dylib strings 实测）、`076ALBUMCITY82`=0。
- 清理：`/root` 5302→5211 MB（≈28%）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `71270bf64cb72cb7d3fce99236f9380c8475f855`
  - builds/BluedHush.dylib `7bd188d966460f95bf0838f05a02a78f1fed0a35`
  - builds/BluedHush.plist `d35171f7f61656251ff868f75ec4758b5782d567`
  - results/album-city-83.md 首次 `247e53d6e123e702ad30a4893acf6f572ab0493e`（回填在其后）

## 本轮实现（只动 BHVLocPanel.m，UI 壳保持 EXP82）

1. **主页按钮接真实流程**：`homeBtnTapped` 从 `BDHomePageHeaderView` 的 `userInfo` 读 uid 与宿主距离（`target_uid/uid`、`distance`），无 uid 则 toast 不发起。
2. **加载窗→真实解算**：`showLoadingForMode` 不再 1.6s 后直接摆结果，改为调用解算引擎；最短 1.6s 展示，完成后填结果；取消/关闭走 generation 令牌，迟到结果丢弃。
3. **距离探针**：`bh_track_probe` 每次把虚拟定位设为探针点（`BHVLocSetTarget` + `BHVLocPrimeHost` + 宿主 `startLocationWithCompletion:`），再调 `UserHTTPRequest -getUserInformationWithUID:success:failure:`，递归解析响应里的 `distance/dist`（2s 超时）。
4. **三圆解算 + 一次精修**：起点距离优先用宿主模型（与位置追踪证据一致），否则先探起点；东向偏移 `max(0.2,min(2, r0*0.8))`，探东/北/南 → 三圆求交 → 候选南北残差选择 → 目标点复探求残余；残余 >50m 再取 `min(0.25,r4*0.6)` 精修东向一次；总探针 ≤6。
5. **结果面板接数据**：状态胶囊显示「✓ 精确收敛 · 残余N米 · 探测N次」，坐标胶囊显示真实经纬度；失败显示「✕ 未收敛」。
6. **按钮**：
   - 定位到此：写入虚拟定位 + prime host + 触发宿主重新定位，toast「已定位到此」。
   - 空降地图：调用系统 Maps（`maps://?ll=…`），toast「已打开系统地图」；**未接宿主 `forwardToMapSearch:`**（诚实标注）。
   - 重新解算：按当前 mode/uid/起点距离重跑解算，完成后刷新状态/坐标并重演落钉。
7. 非授权、无 license gating；面板材质/动效/页面视觉未改。

## 对照证据与当前状态

| 模式 | 本轮状态 |
|---|---|
| 位置追踪 | 点主页按钮按需解算（**尚未做“进主页后台预计算/缓存”**，下一步补）；起点距离取宿主模型 |
| 物理追踪 | 点按钮解算，加载窗→结果卡；与证据的 5–6 探一致；folding 未接 |
| 快速定位 | 与物理共用解算器；**尚未做地图坐标直取（InstantTrack）**，也尚未完成后自动开地图 |
| fold 精确坐标（试验） | **未实现**；未做临时关注/读坐标/自动取消。按“试验功能”先留开关，不伪装成功 |
| 结果卡/落钉/推水 | 保留 EXP82 的 UI 与动效，数据已接真实坐标 |

## 未完成/未验证（不报已通）

- 未真机验证：距离探针是否随虚拟位置变化（关键；若 `probe ok dist` 不变或全 timeout，需换宿主距离读取路径）。
- 位置追踪后台预计算/缓存、快速定位地图直取与自动开图、fold 通道、宿主地图入口（forwardToMapSearch）未做。
- 解算公式为本轮首次实现，常量按证据比例估算，需真机对照残余收敛；失败只 toast 不重试。
- 结果卡地图仍是 EXP82 示意路网，未接真实地图。
- 未改 EXP77–82 已交付面板/来访/访客逻辑。

## 验收（Arue）

1. 追踪面板开一个模式 → 进他人主页应只出现该模式按钮。
2. 点按钮 → 加载窗停留到解算完成 → 结果卡显示残余/探测次数/坐标；`BHTrack] probe` 日志应有每次探针距离。
3. 定位到此 → 虚拟定位跳到目标；重新解算 → 再跑一轮；空降地图 → 打开系统地图。
4. 失败/取消不残留迟到结果；旧功能回归照旧。
