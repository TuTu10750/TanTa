# 076ALBUMCITY44 — 一次性完整轮：符号定崩溃函数 / 候选定源探针 / 宿主定位启动写入

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP43（`dbc6a8c`），分支 `albumcity44` 最新 **`b92edf9`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64
  `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 734,290 B，sha256 `823238ad486061af7556727f33964dd74c8b9a1646d1daf14224f9f2640e72f7`
  - `BluedHush.dylib` 722,672 B，sha256 `85da269f88b9b5e93e2c12373d56bc15e39639b99d9e4c406b444615d17ef869`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY44`=4、`076ALBUMCITY43`=0。
- 清理（本轮实测）：**5159 → 5151 MB ≈ 28.0%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `7c53f2bf4affec33f4f850c6aafa3315fe21341d`
  - builds/BluedHush.dylib `4411d485fd21ff68c4574398e68aea06772e69fc`
  - builds/BluedHush.plist `22df99727d9b76e9d0ed5af1b5b7d891db342fc8`
  - results/album-city-44.md 首次 `38a52f1e2775ebc71fd2036144396740bfce7fcd`（回填在其后）

## 两挂载 ls 确认（只读比对，不改不删）

- 插件沙盒 `/var/minis/mounts/82775BB2-CF34-403A-B4A2-EF3F5D9E5F2D`（Documents）：**可读**。顶层含 `BHOverlay-*.log` 多份、`BHCache/`、`Blued-2026-12-01-005532.ips`（旧）等；全目录未找到 17:37:22 的第二次闪退 ips（只此一份 12-01 ips）。
- 原版沙盒 `/var/minis/mounts/334B9464-8ACC-48C9-B36C-A0E3976B3510`（Documents/Library）：**可读**。Documents 含 `hooo`、`hush_local_store_v1.json`、`hush_track_template_online.txt`、`hush_nearby_sig_cache_v1.json` 等；Library 含 `100938367_nearby_user_type_online.txt`（63 人）、`100938367_nearby_user_type_nearby.txt`（59 人）。
- 只读比对结论（脱敏，只写结构/计数）：`hush_nearby_sig_cache_v1.json` 为 uid→`{d,t}` 映射 714 条（距离/时间缓存）；两个 `nearby_user_type_*` 为宿主返回缓存（data 63 / 59，uid 交集 1，**不相等**）；`hooo` 当次候选行 `候选=3816+3816` 两数完全相等 → **两集合是同一次响应派生出的等量数组（列表/网格双份），不是这两个排序缓存**。据此 §2 探针定在 `BDNearbyDataAdapter listArray/gridArray`。
- 原版文件含 uid/昵称，只在本机挂载内比对，未复制、未推仓、结果不写原文。

## §1 崩溃函数级精确定位（已完成，证据明确）

- 手段：`make DEBUG=0 TARGET_STRIP=/bin/true` 生成**保留符号的 release dylib**（`llvm-nm -a -n` 9801 条），最近符号映射。
- 留存（沙盒内，不推仓）：`/root/Ai-TuTu/projects/bluedhush/symbols/BluedHush.unstripped.dylib`（1,128,064 B）。
- 映射结果（本轮 release 布局）：

| offset | 最近符号 | 符号起点 | delta | 所在函数（按下一符号边界） |
|---|---|---|---|---|
| 432476 (0x6995c) | `_TGPopProbe` | 432276 | +200 | **`TGPopProbe`**（432276–433008） |
| 432264 (0x69888) | `_TGInsertUser` | 431980 | +284 | **`TGInsertUser`**（431980–432276，靠近函数尾） |
| 431396 (0x69524) | `_TGSetUser` | 431164 | +232 | **`TGSetUser`**（431164–431980） |
| 431272 (0x694a8) | `_TGSetUser` | 431164 | +108 | **`TGSetUser`** |

- 结论（证据成立）：四次崩溃都落在 **BHTarget 的三个候选链函数**（setUser / insertUser / nav pop 探针），不是「只能到文件区」。`objc_retain` 无效地址 0x2 与这些函数里对宿主传入模型/VC 的强引用/类名打印一致。
- 本轮修复（标到函数）：
  - `TGSetUser`：入口先 `TGValidObj()`（指针 >0x10000 且 8 字节对齐），无效直接走原实现、**不 retain、不打印类名**，日志 `v44 setUser skip invalid ptr=…`（限 5 条）。
  - `TGInsertUser`：同样入口指针校验，无效不打印/不 retain，日志 `v44 insertUser skip invalid ptr=…`。
  - `TGPopProbe`：取 `topViewController` 前判空再 `NSStringFromClass`，不再对空/坏指针发消息。
- 延迟回调审计表（全量，结论/开关分离）：

| # | 位置 | 类型 | 捕获 | 释放风险 | 开关/处置 |
|---|---|---|---|---|---|
| 1 | BHTarget TGStep（0.5/1.8s/interval） | dispatch_after | 全局 | 低 | 寻找目标组 |
| 2 | BHTarget 入口 NSTimer 0.5s | NSTimer | 全局 gEntry | 低 | 寻找目标 UI |
| 3 | BHTarget TGCell sweep 0.5s | dispatch_after | layer 局部 | 低 | 面板组 |
| 4 | BHVLocBar NSTimer 0.5s | NSTimer | 全局 bar | **中** | `BHFindHookLocBar`（默认 ON，未改逻辑） |
| 5 | BHVLocPanel CADisplayLink target=self | DisplayLink | VC 自身 | **高** | 水波冻结，未改 |
| 6 | BHVLocPanel 0.27/0.32s dispatch_after | dispatch_after | VC/panel | 中 | 面板冻结，未改 |
| 7 | BHRemoveSweep 合并 sweep | dispatch_after | 全局 dirty | 低 | EXP42/43 双 topVC 门控 |

## §2 候选源定源（探针已装，真机填数）

- 新探针（只读，不改数据）：
  - `BDNearbyDataAdapter insertNewUerListWithModel:sortType:hasMore:`（enc `v36@0:8@16@24B32`，本轮默认开）→ `v44 adapter list=N grid=M`（读 `listArray`/`gridArray` 只取 count）。
  - `setListArray:` 钩上再打 `v44 adapter list=… grid=… equal=0/1`。
- 判据：原版 `候选=3816+3816` 完全相等 → 若我们 `list==grid` 且与周边可用人数同量级，即定源为同一响应的列表/网格双份数组；若不等则如实报未定，不再换第三个捕获点。
- 现行 `setUser` 链保留可用（定源前不回归）；字段表：`UserBasic.target_uid i16@0:8`、`distance d16@0:8`、`online_state i16@0:8`、`last_operate q16@0:8`（类表），影子字段类表无，停用。
- 九键-八卡对应：last_target_count↔上限、visit_interval_ms↔间隔、silent_run↔静默、skip_recently/time_value/unit↔跳过已访、skip_shadow↔影子、skip_manual_visited↔手动、visit_online_only↔仅在线（不变）。

## §3 宿主定位启动写入（本轮新增）

- 证据：类表 `BDLocationService p_saveLocationWithLot:lat:`（enc `v32@0:8@16@24`）+ 原版资料「宿主坐标层生效」；我们已有该钩（BHVirtualLocation）。
- 实现：新增 `BHVLocPrimeHost()`，在 BHTarget install 末尾（虚拟定位钩装好之后）若有 target，直接调宿主 `BDLocationService -p_saveLocationWithLot:lat:` 写入虚拟坐标（经我们自己的钩再落缓存），日志 `[BHVLoc] prime host write=1`。**未调用 startLocation/GPS**，不引入真实定位刷新；参数 builder 仍只读探针，不强制入参。
- 四时刻日志：`BHVLoc install` →（新）`prime host write=1` → `locate builder`（首条应 latMatch=1）→ `setUser`（首收集）。真机按此顺序判读。
- 未证实：首 builder 是否即 latMatch=1 需真机日志；若仍 0，说明首请求读的是别的坐标源，下一轮按日志换点（不猜）。

## §4 面板（未完成，如实）

- 约束/栈布局一次重写、逐卡核字表、开/关态细节、扇形水波**本轮未实现**；面板维持 EXP36–43 现状（278×320、卡高 46、输入/单位/副文案分行）；冻结点赞卡禁用、单位天保持。
- 原版无证据项（每100弹窗、划线隐藏、名单独立页）未做。

## §5 保持与非回归

- 计数每开始 0（EXP42 真机成立）、主页未退回、刷新不崩（安全组态）、success 才计数、hooksw safe 态保持；actual 位序 `[list,long,setUser,insert,setList,feed,like,block]`（本次 insert 默认改 ON 用于探针：actual 将显示 insert=1，安全组 list/setList/feed 仍 0）。
- 只改 BHTarget（指针防护/探针）、BHVirtualLocation（prime host）、tag 字符串；悄悄看/白块/虚拟定位面板/水波未改。

## §8 证据状态

1. **第二次闪退 ips（约 17:37:22，与 EXP43 日志同进程）**——两挂载已查：插件 Documents 只有 `Blued-2026-12-01-005532.ips`，无该次 ips；**仍缺**。
   但本轮已用保留符号 dylib 把四个 offset 精确定位到 `TGSetUser/TGInsertUser/TGPopProbe`，并加了指针防护，不依赖该 ips 先修。
2. **EXP44 真机日志**（冷启动刷新滚动→开始计数→我的/来访/主页/聊天各 10 秒）——**仍缺**；再崩请发同进程 ips + 崩前操作一句话。

## 已知未完成（不报全功能完成）

- 崩溃：函数级定位完成 + 指针防护落地，是否根治需真机刷新/滚动/我的页验证；不写「已修」。
- 候选定源：探针已装，真机计数未取。
- 启动定位：host 写入已加，首 builder latMatch=1 待真机。
- 面板：约束重写/逐卡核字/开态/扇形水波未做（本轮最大欠账）。
- 自动点赞冻结。