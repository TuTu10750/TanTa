# 追踪功能证据审计（EXP81 后续，未开工实现）

- 状态：**只做证据对照，不写功能代码、不编译、不改 EXP81 交付物**。
- 同步基线：EXP81 追踪面板空壳已交付（tag 076ALBUMCITY81，源码 `albumcity81` 头 `ec1dae94…`）。
- 证据来源：TanTa `reference/exp81-track-panel/`（README、track-open/on/closed、widget.html）、原版沙盒只读运行时（`hooo` 日志 17:32–17:35、`hush_local_store_v1.json`、`Library/Preferences/com.danlan.xiaolan.plist`）、EXP81 源码 `BHTrackPanelController`。
- 脱敏：不写 uid、昵称、精确坐标；只写结构/键名/计数/时序/类名/布尔。原版原文未推仓。

## 1. 面板与入口：证据充足

| 项 | 证据 | 结论 |
|---|---|---|
| 入口 | EXP81 源码 `BHOverlay.m` 定位组第二项「追踪›」，key `BHSwitch_track_panel` | 已实现（空壳入口） |
| 面板形态 | `track-open.svg`：300 宽、圆角 38、标题「追踪」+「未接入」徽标+✕、副文、四行开关；`track-on.svg`：fold 独立、toast；`track-closed.svg`：收起 | 充足，EXP81 已按此实现 |
| 材质/动效参数 | README + widget.html：玻璃渐变 .34/.16/.26、ultraThin .62、反射 .28→0→.14、红 1.6/蓝 3.2、白内高光 1.2；展开 .42s spring .88/.25、收起 .35s easeIn；高光 .5s；点按 3 环/开关 4 环；开关 56×33、knob .30s spring .66/.6、拉伸 1.36×；toast .22/1.3/.22 | 充足，EXP81 直接复用 `BHVLocPanel.m` 的 bhv_makeGlass / bhv_applyEdgeFringe / BHVWaterView / BHVGlassSwitch / BHVLocSweepOnce |
| 开关语义 | 三模式互斥；fold 独立默认关；只存本地偏好 | 充足（原版日志 `switch_track/switch_physical_track/switch_track_instant/switch_fold_coord` 与面板描述一致） |

## 2. 四模式行为：足够写“壳 + 触发 + 日志”，解算细节部分需探针

| 模式 | 原版 key | 触发 | 结果 | 证据等级 |
|---|---|---|---|---|
| 位置追踪 | `switch_track` | 进他人主页后台预计算，点“位置追踪”按钮看结果 | 半屏“对方位置”卡 | A（有日志/面板/卡片） |
| 物理追踪 | `switch_physical_track` | 点“物理追踪”按钮才解算；系统 alert「正在解算目标位置…」；可取消 | 约 6.8s、6 次探测、残余 0.01km、结果卡 | A（完整日志时序） |
| 快速定位 | `switch_track_instant` | 点“快速定位”按钮，静默管道，约 4–7s 后弹卡，可从卡开地图 | 约 7.4s、结果卡 | A（InstantTrack + 同一解算器日志） |
| fold 精确坐标（试验） | `switch_fold_coord` | 物理追踪优先走 fold：临时关注→读坐标→自动取消；命中即精确坐标，未命中回落距离解算 | 命中残余 0 / 未命中回落 | B（命中与未命中日志都有，但临时关注/取关的宿主方法未定位） |

补充证据（脱敏）：
- 探测阶段序列：`east → north-candidate → south-candidate → refine-east → refine-north → refine-south`，共 6 次，单次间隔约 1s，总耗时 6.8–7.4s。
- 成功判定：`参考公式解算完成 success=1 residual=0.0100 km`；至少一次 fold 命中时卡片 `residual=-1.000`（表示不适用残余）。
- 成功后动作：`同步服务端位置 … code=200`；退出漫游 `DELETE /users/roam` 两网关均 404（原版自身也未成功）；半屏卡 `detents=2`，含地图、坐标、`定位到此 / 空降地图 / 重新解算`；地图走宿主 `forwardToMapSearch:`，并净化「找人引导」「头像定位」弹窗。
- 互斥：原版 prefs 同时只一个模式 true；fold 独立 true/false 可切。

## 3. 实现级证据缺口（不猜，必须探针/补演示）

1. **距离读取 API**：原版探测日志 `sync=bare approxR=…` 与 `PreTrack 宿主快照 dist=…` 说明距离来自宿主快照/详情；具体类/方法/encoding（哪个模型字段、何时刷新）未定位。
2. **参考公式常量**：已知 6 探针布局与收敛阈值，但探测半径、方位角、精修步长/系数未在日志打印；需一次带坐标的原始日志或二进制字符串核对，不能凭空写死。
3. **fold 关系操作**：面板描述“临时关注→读坐标→自动取消”；原版日志只有 fold 命中/未命中，没有关注/取关的类与方法记录；需 class 表定位 + 真机探针（关注状态前后布尔）。
4. **地图入口与卡片布局**：`forwardToMapSearch:` 已见日志；具体参数、目标覆盖层（“定位到此”药丸）与卡片尺寸/间距无精确值；可先按截图做，但 1:1 需补测量。
5. **失败语义**：`residual=-1.000`、`主通道 code=404/旁路 401` 的判定与用户提示文案未完整覆盖（只有日志一行）。
6. **授权**：原版面板有「已激活」授权区（`HeIsTrackActivated` 等键）；我们的插件是否需要 license gating 未定。

## 4. 结论：证据是否充足

- **面板制作：充足**（EXP81 已交付，材质/布局/动效/开关语义都有原版对照）。
- **功能实现：不足以“一次 1:1 写完”**。四模式的触发、时序、结果卡、互斥、日志形态证据够写骨架和状态机；但距离读取 API、公式常量、fold 关系操作、地图参数还是 B/C 级，直接写就是猜。
- 建议：先按已知证据实现“状态机 + 面板四开关互斥 + 主页按钮注入 + 结果卡骨架 + 日志”，解算器用探针驱动（把距离读取/公式常量做成运行时探针，命中后再收敛），fold 关系操作在未定位前只保留开关与探针，不伪装成功。

## 5. 下一步（未开始）

- 分支建议：`albumcity82`，从 `albumcity81` 起。
- 只改：`BHVLocPanel.m`（BHTrackPanelController 从空壳接真实状态）、`BHOverlay.m`（入口已存在）、新增追踪引擎文件（不碰 EXP77–81 来访页/访客链）。
- 验收对照：四模式互斥、主页按钮、6 探针日志、残余阈值、结果卡三按钮、地图入口、fold 命中/回落、所有日志格式与原版同形。
- 缺口证据优先补：①一次带探测坐标的完整原版日志段；②fold 命中时临时关注/取关的日志或录屏；③距离读取 API 的类表定位（可由我们侧探针完成，不需 Arue）。

---

本文件为证据审计，不是实现交付；未产生新三件套、未改 EXP81 artifact。

## 6. 2026-12-18 18:44 补证（第二段演示，仅对照）

- 监控：原版沙盒只读，`hooo` 增量 + 原版 Preferences 开关变化 + `hush_*` 文件变化；未复制原文、未推日志正文。
- 抓到的模式：
  - **物理追踪 + fold 命中**：按钮点击后约 1.3s 直接 fold 命中，`residual=-1.000`（不适用残余），随后半屏「对方位置」卡；无距离探测。
  - **物理追踪 + fold 未命中**：回落距离解算，5 次探测（east→north→south→refine-east→refine-north），总耗时约 6.8s，`residual=0.0100 km`，出结果卡。
  - **快速定位**：两次运行；均先「地图坐标直取未命中 → 回落距离解算」，各 2 次探测解决，耗时 4.4s / 4.7s，`residual=0.0000`，出结果卡；候选点距离较近（约 0.3km 量级）时探测次数明显减少。
  - **开关变化**：演示中 `switch_track_instant` 由 OFF→ON、`switch_physical_track` 由 ON→OFF（互斥实证）；末尾原版状态回到 physical=True / instant=False / track=False / fold=True。
- 仍未抓到：
  1. **位置追踪（switch_track）独立模式**：演示未开该开关，未出现「进主页后台预计算→点按钮看结果」的独立日志段（快速定位内部的“位置追踪参考公式”不算该模式入口）。
  2. **fold 临时关注/取关状态**：只抓到 fold 命中/未命中日志，没有关注状态前后证据；fold 属试验功能，按尽力实现，不强求。
- 结论更新：
  - 物理追踪（fold 命中/未命中）与快速定位：日志/时序/结果卡证据由 B 升到 **A-**（剩余仅是公式常量/距离读取 API，需我们侧探针）。
  - 位置追踪模式：仍 **B**，缺独立演示；实现时可与物理/快速共用解算器，但入口/预计算流程需探针。
  - fold：**B**，可选尽力实现。

（本段为证据补充，未改代码、未产生三件套。）
