# 076ALBUMCITY34 — 「痒了么？」修复轮（换路：入口锚排序栏 / 深色面板 / 捕获链路 / 静默访问）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP33（`3a47f5e`），分支 `albumcity34` 最新 **`6205ee2`**（`8f4c646` 主体 + `6205ee2` ARC/未用变量修正）
- 只改 `BHTarget.m` + 三个 build tag 字符串（BHSecret / BHVLocPanel / BHVLocBar → 076ALBUMCITY34）；其它模块未动。
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 728,378 B，sha256 `bfdf731ac9cdc563acb55cf8a9b147ad8e04c3d81603100527ab024538ab3550`
  - `BluedHush.dylib` 705,992 B，sha256 `3c576928009a02071f3a483ef7a575ee416a08fd5b229fa9873ae99782e62083`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY34` = 4，`076ALBUMCITY33` = 0。
- 清理（18 GiB 口径）：`/root` **5153 → 5145 MB ≈ 27.9%**（`.theos` 0、`rootless` 0）。

---

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `a2893d6f7e92c4831ea17cfb16902b6c2b470a26`
  - builds/BluedHush.dylib `deb7f5729861919d7400a69356493176c262e0b1`
  - builds/BluedHush.plist `ecd9db49d968dc6768933963effe89e0409166d8`
  - results/album-city-34.md 首次 `7c050091c370cc6c8e768cdbf2b5f47667398f4e`（本行回填提交在其后）

## §0 失败证据 → 换路修复

| 失败点（EXP33 真机） | 根因 | EXP34 换路 |
|---|---|---|
| 入口在右上角压筛选图标，不在排序栏 | keyWindow 绝对坐标 `W-110, top+4` | `TGFindSortBar` 递归找文本为「距离」/「在线」的控件容器，取其 frame 转 window；入口 `x=W/2-48, y=sort.midY-16`（同一行居中区域，钳制不压筛选键），打 `v34 entry frame={...} sort={...}`；只在身边页+开关开显示，日志 `entry hide reason` |
| 面板几乎全透明、白字压白列表看不清 | ultraThin 浅色 0.62 + 白渐变，白底对比度不足 | 深色玻璃：`SystemThinMaterialDark` blur alpha 0.92 + 黑底 0.62 + 深色渐变（白 0.12/0.03/0.08）；标题白字；卡关闭态深底白字、开启态白底蓝字；日志 `v34 panel open frame=... material=dark tint=0.62 alpha=0.92` |
| 动效全无日志 | 扇形水波未实现、展开/收起无日志 | 开=0.55s spring；面板内加扇形渐变层 1.9s 左上→右下（`v34 panel fx open`、`v34 fan go`）；关=0.38s（`v34 panel fx close`、`v34 fan back`）；卡内高光扫过打 `v34 card sweep on=0/1`；reduceMotion 不门控 |
| 列表 rows 恒 0、捕获钩没装 | 只递归找 UITableView，没装列表/请求钩 | 新增真装钩并入口日志：`BDNearbyBViewController -viewDidAppear:`（`v34 capture nearby viewDidAppear`）、`BDNearbyDataAdapter -setListArray:`（`v34 capture listArray count=`，捕获用户数组）、`URPNearbyFeedService -handleUrl:params:otherInfo:sender:callback:`（`v34 template captured paramKeys=`，只打参数名）；引擎优先用捕获数组，无表也能出候选 |
| 逐个跳主页（EXP33 路子） | didSelectRow 真开主页 | 捕获数组路径改用**静默访问**：`UserHTTPRequest -getUserInformationWithUID:success:failure:`（类表存在；`v34 silent visit uid=…` / `ok` / `fail` / `unavailable`），不再逐个跳主页；无数组时才退回旧表路径 |

## §4 捕获/静默链路证据点（真机日志应出现）

- `v34 hook nearby appear ok=1`、`v34 hook listArray ok=1`、`v34 hook feed template ok=1`
- `v34 probe BDNearbyDataAdapter.setListArray exists=1 enc=…`、`v34 probe URPNearbyFeedService.handleUrl:… exists=1 enc=…`、`v34 probe UserHTTPRequest.getUserInformationWithUID:success:failure: exists=1 enc=…`
- `v34 capture listArray count=N`
- `v34 template captured paramKeys=…`（只打键名，不打 uid/URL）
- `v34 start limit=… rows=… list=N tpl=1`
- `v34 silent visit uid=…` → `ok|fail`
- 失败时进度小字/日志标明：`等待身边列表捕获` / `模板已捕获，列表为空` / `silent visit unavailable`（不再只有「未捕获身边列表」）

## §5 已知未完成（如实，不报全功能完成）

- **静默 API 分页重放未做**：已捕获模板参数名，但没有用捕获的 sort/condition 回放分页请求；当前每个候选通过 `getUserInformationWithUID` 做静默访问，候选来源为宿主 `setListArray:` 捕获的当前筛选列表（首批）。候选耗尽时仍靠宿主补页触发列表更新，未做 `page/start/sort_by/next_min_dist/next_skip_uid` 主动翻页。
- **自动点赞**：仍只到探针（`BDDynamicHttpRequest markLikedForDynamicWithID:…` 钩装、入口/成功/失败日志），未拿到动态 ID → 每人 `v34 like unconfirmed`，不计数、不弹生效；本轮**未**验证手动点赞探针命中（需 Arue 手动点一次看 `like probe entry`）。
- **跳过显示方式**（划线/隐藏）未做；**静默关每 100 人弹窗**未做；跳过名单管理仍是 ActionSheet（最多列 8 行 + 导入/导出/清空），未做独立列表页完整形态。
- **影子人字段**：`is_shadow/is_stealth` 仍是未证实字段（类表无对应 UserBasic 属性），开关开着时只对能取到的字段生效；结果文件标记未证实，不拿它冒充已实现。
- 面板底色已按 §2 换深色，尺寸/八卡/横卡/按钮保持 EXP33 定型；扇形水波用单层渐变近似，未做 EXP28 同款 heightfield 水波（不影响主面板 EXP28 波纹冻结）。

## §7 验收（Arue）

1. 入口：身边页排序栏「距离/在线」同一行居中，不压筛选键；离开身边页隐藏（看 `v34 entry frame` / `entry hide`）。
2. 面板：白列表上深色可读，八卡+横卡+按钮不重叠（看 `panel open frame/material`）。
3. 动效：展开/收起弹性、卡内 sweep、面板扇形高光 1.9s（日志 `panel fx open/close`、`fan go/back`、`card sweep`），减弱动态开仍可见。
4. 功能：先打开一次身边页（捕获列表/模板）→ 开关「寻找目标」→ 开始 → 看 `capture listArray count`、`start list=N`、`silent visit ok`；候选耗尽看宿主补页日志；失败看 `v34 capture missing` / `等待身边列表捕获`。
5. 自动点赞：手动点赞一次，检查 `v34 like probe entry/success` 是否命中；未命中先查安装链（本轮钩子已装）。
6. 回归：白块、悄悄看两开关、虚拟定位/水波纹、隐私相册/角标/无水印照旧（本轮只改 BHTarget 与 tag 字符串）。

## 文件

- 修改：`projects/bluedhush/BHTarget.m`（入口/面板/动效/捕获/静默访问换路）
- Tag 字符串：`BHSecret.m`、`BHVLocPanel.m`、`BHVLocBar.m`（仅 build tag）
- 交换仓：`results/album-city-34.md` + 三件套同名覆盖。