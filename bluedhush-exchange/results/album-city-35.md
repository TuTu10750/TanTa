# 076ALBUMCITY35 — 原版对照轮（点赞冻结）：面板虚拟定位材质 / 文字零重叠 / 特效可见

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP34（`6205ee2`），分支 `albumcity35` 最新 **`05e351e`**（`8f4c646` 面板/特效 + `05e351e` 真实列表请求链钩）
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64 → EXIT=0
- 三件套（同名覆盖 `TanTa builds/`）：
  - `BluedHush.deb` 730,256 B，sha256 `0d800b7bc15a477e94814879110427dbfdd36e26a8c6cddd33a9bac024f01fca`
  - `BluedHush.dylib` 722,432 B，sha256 `0e14d1800dd2b80987e8c15875c8f29f997654e1d48b43f60f76ea5c6e250da3`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY35`=4、`076ALBUMCITY34`=0。
- 清理（本轮实测，18 GiB 口径）：**5154 → 5146 MB ≈ 27.9%**（`.theos`/`rootless` 已清）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `416a783ead0ab1a3b41b8c240e219769495313b0`
  - builds/BluedHush.dylib `4997a03d315145f858724b86712c53c4c27c0eb6`
  - builds/BluedHush.plist `1807e8cac45460795201c3944e6616b595437d77`
  - results/album-city-35.md 首次 `9655f853ae5cd8764f33ea59af1cf22d322aab33`（本行回填提交在其后）

## §0 失败图 → 本轮处置

| 失败点 | 处置 |
|---|---|
| 黄色圆点 | 是点击轨迹特效（touch_trail），**未动**，不当缺陷修 |
| 面板深灰实底太深 | 改虚拟定位同款：`SystemUltraThinMaterialLight` alpha **0.62** + 白渐变 **0.30/0.10/0.20** + 白边 0.85；日志 `v35 panel open frame={..} material=ultraThin tint=0.20 alpha=0.62 grad=0.30/0.10/0.20` |
| 文字错位（24时压副文案等） | 面板高 334→**300**；卡高 42→**46**；输入框 y=15 h16、单位 y=14、副文案 y=31（不再重叠）；自动点赞横卡 34 高，field x58 y8、unit x86 y7、副文案 x140 y9；标题/八卡/横卡/按钮不重叠 |
| 点击效果没有 | `TGCell` 增加 touchesBegan/Ended 缩放 0.95→11 回弹，日志 `v35 press card begin`；肉眼可见按下态 |
| 高光扫过看不到 | 卡内 sweep 改为独立 CAGradientLayer（白 α0.55）覆盖整卡，0.45s 扫过，日志 `v35 card sweep on=0/1`；整面板扇形渐变 α0.45、1.9s 左上→右下，关反向，日志 `v35 fan go/back` |
| 自动点赞 | **冻结**：面板横卡保留，计数 0，不弹提醒，不接新逻辑 |

## §1 功能：换真实请求链（对照原版形态）

- EXP34 的 `BDNearbyDataAdapter.setListArray:` / `URPNearbyFeedService.handleUrl:...` 真机入口日志为 0 → 本轮不再依赖它们作为唯一链路。
- 新增真实请求钩（类表核实：`UserHTTPRequest` 类方法 `+ng_getUserDataWithSortType:offset:batchSize:excludeId:scrollType:source:condition:success:failure:` encoding `v84@0:8@16q24Q32@40i48@52@60@?68@?76`）：
  - 入口日志 `v35 request chain entry sort= offset= batch= scroll= condCls=`（真机证明这条链是否跑）
  - 捕获模板：`gTplSort/gTplSource/gTplCondition/gTplExclude`，`v35 template captured`（保留 EXP34 钩）
  - 包装 success：`v35 capture request response list=N`（解析 data/list/users/result/items 数组）
  - 候选来自该响应数组；候选耗尽仍触发宿主 footer 补页（下次请求会再进钩）。
- 静默访问：每个候选 `UserHTTPRequest -getUserInformationWithUID:success:failure:`（类表 encoding `v40@0:8@16@?24@?32`），日志 `v35 silent visit uid/ok/fail/unavailable`；不再逐个跳主页。
- **未证实**：`getUserInformationWithUID` 是否在对方侧产生访客记录（原版日志无直接行）→ 结果标注未证实，双账号验证法：A 开寻找目标访问 B，B 看访客列表是否出现 A；不出现才算静默访问成立。

## 字段核实表（objc_meta-7.50.3）

| 字段 | 类/方法 | encoding | 结论 |
|---|---|---|---|
| uid | `UserBasic.target_uid` | `i16@0:8` | 类表存在（名字即目标 uid），按 int 读取 |
| 距离 | `UserBasic.distance` | `d16@0:8` | 存在 |
| 在线 | `UserBasic.online_state` | `i16@0:8` | 存在 |
| 最后上线 | `UserBasic.last_operate` | `q16@0:8` | 存在 |
| 影子人 | 无 `is_shadow/is_stealth` 属性 | — | **未证实**；本轮仍带日志读取但标注未证实，不作为已实现交付 |

## 已知未完成（如实，不报全功能完成）

- 真实请求链钩已装，但**未真机验证触发**；若真机仍无 `v35 request chain entry`，说明列表请求走别的类（下一步按本日志换锚，不再猜 setListArray）。
- 静默 API **分页重放**（page/start/sort_by/next_min_dist/next_skip_uid）未实现：当前只捕获首批响应数组 + 宿主 footer 补页；`sort_by=online` 参数未主动注入。
- 跳过显示方式（划线/隐藏）、静默关每 100 人弹窗、名单独立完整列表页仍未做（与 EXP34 相同，未冒充完成）。
- 自动点赞冻结：面板计数 0、不弹提醒；`BDDynamicHttpRequest` 探针仍保留但本轮不验、不改。
- 特效为代码层可见性增强（独立高亮层、α 值、时长、按压缩放），需 Arue 真机确认肉眼可见；日志有 `v35 fan go/card sweep/press card` 但真机看不到仍按未实现报。

## 验收（Arue）

1. 入口仍在排序栏同行居中（`v35 entry frame=… sort=…`），不压筛选/虚拟定位条。
2. 面板浅玻璃可读、文字零重叠（跳过已访/仅在线/自动点赞三处输入与副文案分开）、高约 295–300。
3. 点卡/按钮有按下反馈；开卡高光扫过；面板扇形高光 1.9s 左上→右下、关反向；减弱动态开仍可见（日志 `v35 press card`、`card sweep`、`fan go/back`）。
4. 功能：先刷一次身边列表 → 开始 → 看 `v35 request chain entry` 与 `capture request response list=N`；有候选则 `silent visit ok/fail`；无候选日志明确卡在请求链/解析/字段。
5. 自动点赞：只显示 0，不弹提醒。
6. 回归：白块、悄悄看、虚拟定位/水波纹、隐私相册照旧（仅 BHTarget 与 tag 字符串改动）。