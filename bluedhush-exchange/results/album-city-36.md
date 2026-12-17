# 076ALBUMCITY36 — 探针补齐 + 原版对照轮（点赞冻结）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP35（`05e351e`），分支 `albumcity36` 最新 **`3065f78`**（`07792ae` 主体 + `3065f78` 计数器声明修正）
- 只改 `BHTarget.m` + 三个 build tag 字符串（BHSecret/BHVLocPanel/BHVLocBar → 076ALBUMCITY36）
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64 → EXIT=0
- 三件套（同名覆盖 `TanTa builds/`）：
  - `BluedHush.deb` 730,918 B，sha256 `ea94827b271873cd84725e3fbd4881c4b545c4c23e56c654514ee2ddd066f966`
  - `BluedHush.dylib` 722,448 B，sha256 `865113dc49af6f07d1967ff1ce742a26d9f02377fde7ded6d93d204be1f2fb20`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY36`=4、`076ALBUMCITY35`=0。
- 清理（本轮实测）：**5154 → 5146 MB ≈ 27.9%**（.theos/rootless 已清）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `adf322dc287f2086f88656fe33207ed6015f75d6`
  - builds/BluedHush.dylib `7217c30c07124a00944718a8875f01bdad2cbe1f`
  - builds/BluedHush.plist `f802cfd97648a5370a64c0b36ba07bc55f4eac01`
  - results/album-city-36.md 首次 `91af326437433207d3b446c49319799797fab5d4`（回填在其后）

---

## §0 失败证据 → 修复（每点标原版/类表出处）

| 失败点 | 证据出处 | 本轮处置 |
|---|---|---|
| EXP35 请求链从未装上：`probe ... class=1 exists=0` | 类表 `objc_meta-7.50.3.txt` L72869/L72870：`UserHTTPRequest` 两个 `ng_getUserData...` 是**实例方法**（无 `+`）；L72847 参数构造才是类方法 | 改为 `class_getInstanceMethod` 装两条实例钩：短版（enc `v84@0:8@16q24Q32@40i48@52@60@?68@?76`）+ 长版（enc `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108`）；类方法参数构造只加探针；日志 `v36 hook list request instance ok=1` / `... long ok=1` |
| 候选恒 0 | orig-log L7–L13（候选收集/静默 API page/start/sort_by/next_min_dist/next_skip_uid/宿主补页/响应 data/hasmore） | 命中计数 + 响应解析：`v36 request chain hit=N`、`v36 request long hit=N`、`v36 capture request response list=N`；`start` 日志带 `probeCounts list/long/near/setList/feed` 汇总表 |
| 面板卡片重叠（横卡压按钮、输入压副文案） | `exp33-target/panel-open.svg` 定型（八卡两列→横卡→按钮顺序、标签/副文分行） | 手算堆叠改固定顺序布局：H 320、卡高 46、行距 4、横卡 y=230 h34、按钮 y=274 h32（与横卡间隔 10）、输入 y15 h16、单位 y14、副文案 y32 h11（不与输入重叠）；日志 `v35 panel open frame={..}` 改 `v36` |
| 面板浅透、宿主文字透入 | 虚拟定位 `BHVLocPanel.m` L234–302：`SystemUltraThinMaterialLight` alpha 0.62 + 白渐变 0.30/0.10/0.20（定版实参） | 面板沿用该 blur+渐变；**定版无白 tint 0.45 这个参数**，本轮为白底可读加 white 0.45 对比层（取舍，不是定版参数）；卡关闭态白 0.82 + 深字；日志 `material=ultraThin+white0.45 tint=0.45 alpha=0.95 grad=0.30/0.10/0.20` |
| 特效看不到 | fail-2 截图 + EXP35 日志（有 fx 行但视觉无） | 保留 press 缩放、卡内 sweep α0.55、面板扇形 α0.45；本轮未改数值（上一轮已加强），真机可见性待验；有日志 `v36 press card` / `card sweep` / `fan go/back` |
| 自动点赞 | Arue 明确冻结 | 横卡保留、计数 0、不弹提醒、不改点赞代码 |
| 黄圆点 | Arue 13:24 明确 touch_trail 正常 | 未动 |

## §1 探针命中次数表（本轮代码已装，真机填数）

| 探针/钩 | 类表 encoding | 装钩日志 | 命中计数日志 | 本轮真机值 |
|---|---|---|---|---|
| `UserHTTPRequest +ng_getUserParametersBySorttype:offset:batchSize:excludeId:scrollType:source:condition:special:selectedLat:selectedLon:req_id:`（类方法） | `@96@0:8@16q24Q32@40i48@52@60B68@72@80@88`（L72847） | 仅探针 exists/enc | 未装（原版 L9 参数构造对照位，仅探针） | 待真机 |
| `UserHTTPRequest ng_getUserDataWithSortType:offset:batchSize:excludeId:scrollType:source:condition:success:failure:`（实例） | `v84@0:8@16q24Q32@40i48@52@60@?68@?76`（L72869） | `v36 hook list request instance ok=1` | `v36 request chain hit=N`（首命中+每 5 次） | 待真机 |
| `UserHTTPRequest ng_getUserDataWithSortType:style:offset:batchSize:excludeId:scrollType:source:condition:selectedLat:selectedLon:req_id:success:failure:`（实例） | `v116@0:8@16Q24q32Q40@48i56@60@68@76@84@92@?100@?108`（L72870） | `v36 hook list request long ok=1` | `v36 request long hit=N` | 待真机 |
| `BDNearbyDataAdapter setListArray:` | `v24@0:8@16` | 旧钩保留 | `v36 capture listArray hit=N count=` | 待真机（EXP34/35 为 0） |
| `URPNearbyFeedService handleUrl:params:otherInfo:sender:callback:` | `@56@0:8@16@24@32@40@?48`（L51434） | 旧钩保留 | `v36 template feed hit=N paramKeys=` | 待真机（EXP34/35 为 0） |
| `BDNearbyBViewController viewDidAppear:` | `v20@0:8B16` | 旧钩保留 | `v36 capture nearby hit=N` | EXP35 命中 1 |
| `UserHTTPRequest getUserInformationWithUID:success:failure:` | `v40@0:8@16@?24@?32` | 探针 | `v36 silent visit uid/ok/fail` | 待真机 |

> 结果文件必须报真机命中次数；本轮无真机日志，不下结论、不报功能生效。

## §2 功能状态（原版对照）

- 已接：真触发链定位到 `UserHTTPRequest` 实例列表请求（类表 L72869/L72870），入口日志+响应解析+候选数组；候选走 `getUserInformationWithUID` 静默访问。
- **未完成/未证实**：
  - 静默 API 分页重放（page/start/sort_by/next_min_dist/next_skip_uid）未实现；当前只捕获响应数组 + 宿主 footer 补页。
  - `getUserInformationWithUID` 是否在对方侧产生访客记录：**原版无此证据，只探针验证**（双账号：B 访客列表出现 A=访问成立）。
  - 跳过显示方式（划线/隐藏）、静默关每 100 人弹窗、名单独立列表页：原版有截图证据（orig-1/orig-2），本轮未实现，不冒充完成。
  - 影子人字段：类表 `UserBasic` 无 `is_shadow/is_stealth` → **原版无此证据，只探针验证**；当前仍读该键但标注未证实。

## §3 材质出处（虚拟定位定版）

- 出处：`Ai-TuTu projects/bluedhush/BHVLocPanel.m` L234–302（`bhv_makeGlass` fallback）：
  - `UIBlurEffectStyleSystemUltraThinMaterialLight` alpha **0.62**
  - 白渐变 **0.30 / 0.10 / 0.20**（45% 处 0.10）
  - 白边 0.85、圆角 26
- 定版无「白 tint 0.45」参数；本轮为白底可读性加的对比层为取舍项，已在日志标注 `white0.45`，下轮若定版另有参数以定版为准。
- 卡关闭态白 0.82 + 深字、开启态白 0.88 + 蓝字；文字零重叠按 §3 核（输入/单位/副文案分行）。

## §4 特效自检（数值）

| 特效 | 层级/数值 | 日志 |
|---|---|---|
| 点击反馈 | TGCell touchesBegan 缩放 0.95，0.20s 回弹，覆盖整卡 | `v36 press card` |
| 卡内高光 | 独立 CAGradientLayer 白 α0.55，0.45s 扫过，加在 cell.layer 顶层 | `v36 card sweep on=0/1` |
| 面板扇形 | 独立渐变层白 α0.45，1.9s，左上→右下/反向，加在 gPanel.layer 顶层（子视图之上） | `v36 fan go/back` |
| 展开/收起 | 0.55s spring / 0.38s | `v36 panel fx open/close` |

> 真机肉眼可见才算通过；只有日志=未实现（本轮待 Arue 验）。

## §5 验收（Arue）

1. 入口保持排序栏行居中（`v36 entry frame=… sort=…`）。
2. 面板：白底可读、宿主文字不透入、**零重叠**（横卡与按钮行间隔 10、输入与副文案分行）；黄圆点轨迹照常。
3. 特效：按卡/按钮有按下反馈、开卡高光、面板扇形 1.9s，减弱动态开仍可见。
4. 功能：刷一次身边列表→开始→看 `v36 request chain hit` / `request long hit` / `capture request response list=N`；命中后看 `silent visit ok/fail`；全 0 则按日志查安装/调用链，不猜。
5. 自动点赞：计数 0、不弹提醒。
6. 回归：白块、悄悄看、虚拟定位/水波纹、隐私相册照旧。