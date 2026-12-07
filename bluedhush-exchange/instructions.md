# 任务 073 · 去广三页（按真机 BHViewDump 真实类名）

- task_id: 073 · build tag `073-20261207`
- 基线：Ai-TuTu 提交 `830f5026`（072，BHOverlay.m 2306 行）
- 结果文件：TanTa `bluedhush-exchange/results/task-073-remove-ads-three-pages.md`
- 编译：沙箱（Altare 新沙盒 sg-sgp04，`-j1`，release `DEBUG=0`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/`

## §0 前情（必读：072 真机已过，取证成功）

072 真机测试通过：072 段日志（`build=072-20261207`，16:42:20 起）里 `watchdog: panel lost` 出现 **0 次**；三击 5 次出文件，日志里 `ball tap count=3` + `ball triple tap -> dump` + `dump: wrote …` 各出现 5 次。5 份 dump 已推 TanTa `bluedhush-exchange/dumps/`（提交 `4b3d374c`），**执行前先从仓库读这 5 份文件，不要凭记忆写类名**：

| 文件 | 页 | 行数 | 关键类 |
|---|---|---|---|
| BHViewDump-20261207-164221.txt | 身边 | 1859 | BDNearbySceneMatching*、BDNearbyTopFix*、BDMarqueeView |
| BHViewDump-20261207-164229.txt | 聊天 | 629 | BDSessionCallLive* |
| BHViewDump-20261207-164236.txt | 我的 | 365 | BDMineBanner*、BDMineVipCarouselCardView、BDMineService*、BDMineWallet* |
| BHViewDump-20261207-164241.txt | 身边（复测） | 1910 | 同 164221 |
| BHViewDump-20261207-164302.txt | 身边（复测） | 2012 | 同 164221 |

dump 格式只有类名 + frame + alpha + hidden + interaction，**没有文字、没有 VC 类名**。页身份靠特征类区分（BDNearby…=身边，BDSession…=聊天，BDMine…=我的）。按类名 + frame 位置定位目标，不要猜文字。

**本次执行前必须重读本任务书全文。** 动手前先通读 5 份 dump，把 §1 每个目标的类名、行号、父子结构、frame 对上，写进结果文件。

## §1 去广目标（全部挂在已有开关上，默认开，不许新增开关）

### 1.1 身边页（dump 164221 为主，164241/164302 复核）——开关 `no_dating_banner`

- **在线匹配 / 语音交友 / 社交测试三卡**：`BDNearbySceneMatchingTableViewCell`（164221 L1600）+ 3 个 `BDNearbySceneMatchingItemView`（L1603 x=15、L1613 x=148、L1623 x=281）。整行去掉。
- **等你聊天行**：TopFix 区域候选——`BDNearbyTopFixNowCell` ×4、`BDNearbyTopFixCallTableViewCell`、`BDNearbyTopFixAtTheMomentView_V2`、`BDNearbyTopFixView` / `BDNearbyTopFixNowView`。**先在 dump 里按父子结构与 frame 位置确认哪一个是“等你聊天”行**，确认了再去；确认不了就写清候选与疑点，不许猜。
- **深圳 city 入口**：开关 `no_nearby_ad`。dump 里未见明显类名——先在 dump 顶部区域找（TopFix 附近 / 导航栏下），找到了按 `no_nearby_ad` 去；**找不到就如实写“dump 里无此节点”，留待下轮，不许硬编码猜测**。

### 1.2 聊天页（dump 164229）——开关 `no_dating_banner`

- **开启呼唤 / 直播精选两卡**：`BDSessionCallLiveHeader`（L455）+ 2 个 `BDSessionCallLiveCardView`（L457 x=15、L472 x=223）+ `BDSessionCallLiveItemCell`（L488）。整块去掉。

### 1.3 我的页（dump 164236）

- **BLUED X 横幅**：开关 `no_dating_banner`。dump 里候选：`BDMineBannerCell`（L13，hidden=1）、`BDMineBannerTwoImageCollectionViewCell`（L18，hidden=1）。先按 frame/父视图确认哪一个是它，确认了再去；确认不了写清，不许猜。
- **呼唤 + 超级曝光**：开关 `no_dating_banner`。dump 里未见明确类名——在 dump 里按位置找（我的页头部服务区），找到了再去；找不到如实写，留待下轮。
- **剩余服务块**：开关 `no_dating_banner`（暂挂，见 069 REV1 §1.6）：`BDMineWalletActionView3` ×2 / `BDMineWalletCollectionCell3`（我的钱包）、`BDMineServiceTopItemView3` ×2 / `BDMineServiceCollectionCell3` / `BDMineServiceBannerItemView3`（L225）（更多服务）、`BDOtherServiceCollectionCell`（其他服务）、`BDMineHealthMarqueeItemView2` / `BDMenHealthCareCenterMarqueeItemView`（健康服务）、`BDLiveServiceInfoCardView3`（直播频道）。按 dump 里的实际结构逐个去。
- **创作有光横幅**：开关 `no_carousel`。`BDMineVipCarouselCardView`（L200，hidden=1，dump 里唯一的 Carousel）——先按 frame/父视图核对确认是它，再去。

### 1.4 保留项（不许动）

- 「66% 编辑资料」pill + 来访红点（+30）是个人头部的一部分，保留。
- `BDMarqueeView`（身边 L1505，hidden=1）与 `BDMineMarqueeView` ×3：只在确认是广告跑马灯时才动；不确定就留着并写清。

## §2  removal 手段（按优先级）

- **A（首选）**：BOOL getter / data-source 返回空，让宿主自己不建这块。先查 `objc_meta.txt` 里目标类的类型再写 replacement（hook 纪律）。
- **B**：view 隐藏 + 高度约束归 0 + 强制重排。**绝不只 hidden 不收高度**（会留白条）。
- 同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 时只查安装、不准改函数体；同一修法最多两轮。
- **找不到的类不许硬编码猜测**：dump 里没有、且 `objc_meta.txt` 里也对不上的目标，写进结果文件“未定位”并跳过，不要编一个类名上去。

## §3 验收

| 项 | 标准 |
|---|---|
| 3.1 身边 | 三卡行消失且无留白；等你聊天行按 §1.1 结论处理（去了或写清未定位） |
| 3.2 聊天 | 呼唤/直播精选整块消失且无留白 |
| 3.3 我的 | BLUED X 横幅、呼唤+超级曝光、服务块、创作有光横幅按 §1.3 结论处理（去了或写清未定位） |
| 3.4 开关 | 全部挂已有开关（`no_dating_banner` / `no_carousel` / `no_nearby_ad`），默认开；开关关掉时目标恢复出现（回归可验证） |
| 3.5 回归 | 面板、拖动 1:1、滑行、轨迹、三击 dump 均未破坏；新日志里无 `watchdog: panel lost`；保留项（编辑资料 pill、来访红点）还在 |
| 3.6 日志 | 新 build tag `073-20261207` 写入，需真机日志确认 |

## §4 交付

- 代码推 Ai-TuTu `projects/bluedhush/`（预期改 BHOverlay.m + 可能的新 hook 文件；Tweak.xm 的 12 组开关门禁不动）。
- 结果文件写 TanTa `bluedhush-exchange/results/task-073-remove-ads-three-pages.md`，逐项对照 §3 打勾，附：每个目标的 dump 行号 + 类名 + 采用的手段（A/B）+ 未定位清单（类名、找过的位置、为什么没定）。
- 构建走沙箱，不走 GitHub Actions；编好后三件套归档 TanTa `bluedhush-exchange/builds/`（覆盖 072 的）。
