# 076ALBUMCITY33 — 「痒了么？」寻找目标整套 + 自动点赞（探针）

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP32（`230d15c`），分支 `albumcity33` 最新 **`3a47f5e`**
  - 新增 `BHTarget.h/.m`（入口 / 面板 / 自动访问 / 跳过名单 / 自动点赞探针）
  - `BHSettingsKeys.h`（`BHSwitch_find_target`）、`BHSettings.m`（默认关）、`BHOverlay.m`（新增分类球「筛选」）、`Tweak.xm`、`Makefile`
- 编译：Altare 沙盒 `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套（同名覆盖 `TanTa bluedhush-exchange/builds/`）：
  - `BluedHush.deb` 725,734 B，sha256 `d19f2abc51a87f8686aeaeee3aeb24fe591cd13a2f37b8a1e9a3e4f09ca37415`
  - `BluedHush.dylib` 705,816 B，sha256 `13438db04a88e8f3f03e5ac643273f9c9b25d6be5464988f76d655dd583a4713`（Mach-O arm64）
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag 核对：`076ALBUMCITY33` = **4**（BHTarget install、panel install、bar installed、BHSecret install），`076ALBUMCITY32` = **0**。
- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `176351d2cc913858262c115b1d5ab0d9f07cd9b3`
  - builds/BluedHush.dylib `67679c1f2029020fc99568b4f0c12c9eeee57275`
  - builds/BluedHush.plist `63b3272e1757955fd0fbd343b11bb81e54bf3352`
  - results/album-city-33.md 首次 `12127e979f89c0985ff96727b049696909d54684`（本行回填提交在其后）
- 沙盒清理（18 GiB 口径）：清理前 `/root` **5153 MB ≈ 27.9%** → `make clean` + 删旧 deb 后 **5145 MB ≈ 27.9%**（腾 8 MB；`.theos` 0 项、`rootless` 0 项）。

---

## §0 附图对照（Panel）

| 图 | 实现 | 结论 |
|---|---|---|
| `panel-open.svg` 278×约334 玻璃卡、标题「痒了么？」、八卡两列 + 自动点赞横卡 + 取消/开始 | `BHTargetPanelShow`：278×334 圆角26 玻璃卡（ultraThin 0.62 + 白渐变 0.30/0.10/0.20）；标题 15 Heavy；8 卡 grid 118×42 gap14/7；宽卡 36；按钮 34 胶囊不重叠；开卡白底蓝字、关卡半透 | 尺寸/结构/文案照 HTML 数值实现；卡片开关高光扫过已做；开/关扇形水波仅做卡内 sweep，面板扇形水波未完全按 1.9s 推拉（见已知缺口） |
| `panel-run.svg` 入口「好痒啊！」+ 进度小字 | 入口 `TGEntry` 96×32，右上次行小字；运行 `好痒啊！`，暂停 `好痒啊！(暂停)`，停止 `痒了么？`；进度格式 `访问 昵称 成功-XX.XX km（n/上限）` | 入口状态机实现；进度文案照 §1；自动点赞未确认时追加「· 未确认」 |
| 原版入口位置（图8） | 入口装在 keyWindow，`W-110, safeTop+4`，仅身边页 + 开关开时显示 | 与「距离/在线」同一顶部区域右侧 |
| 分类球「筛选」 | `BHOverlay._groups` 新增 name/full「筛选」icon slider，item「寻找目标」→ `BHSwitch_find_target` 默认关 | 开关只显示入口，不自动访问（照原版语义） |

## §1/§2/§3 功能实现与证据

| 功能 | 实现 | 日志/证据 |
|---|---|---|
| 入口状态机 | 点入口：停止→开面板；运行→暂停；暂停→继续。长按→清除任务回「痒了么？」。开关关/离开身边页隐藏 | `v33 entry pause/resume/cleared`，`v33 start limit= rows=` |
| 访问目标列表 | 取当前身边页 `UITableView`（`TGFindTable` 递归），按行用 `dataSource cellForRowAtIndexPath:` 取真实 cell → KVC `user/userModel/model/basic` 读 `target_uid/uid`、`distance`、`online_state`、`last_operate`；由近到远按列表当前排序访问（宿主筛选后列表） | `v33 table rows=`、`v33 visit <uidHash> name= dist= done=`
| 自动翻页 | 候选行耗尽 → `mj_footer beginRefreshing`（宿主补页），1.8s 后重读行数继续；**静默 API 分页兜底未实现**（未抓到请求模板，不假装成功） | `v33 footer refresh rows=`、`v33 refreshed rows=` |
| 跳过规则 | 已访（分/时/天窗口，实时人数）、🚫 名单、手动访（字典实时人数）、影子人（`is_shadow/is_stealth` 字段）、仅在线（`online_state=0` 且 `last_operate` 超时段） | `v33 skip rule=block/visited/manual/shadow/offline` |
| 跳过名单 | 主页 🚫：hook `BDHomePageBlockController -onBlock:` 读取当前 uid 加名单；管理：长按「跳过 🚫」卡片 → ActionSheet（总数、逐行移除、导入 `ID,昵称`、导出到剪贴板、清空） | `v33 block entry uid=…`、`v33 skip add hash= total=`、`v33 skip removed/cleared` |
| 静默运行 | 保存开关值；**每 100 人提示弹窗未实现**（已知缺口） | 面板保存日志 |
| 自动点赞（探针） | 类表/运行时探针确认 `BDDynamicHttpRequest -markLikedForDynamicWithID:type:isFromCircle:img_id:success:failure:` 存在（encoding `v60@0:8@16Q24B32@36@?44@?52`），已挂入口/成功/失败日志钩；`BDDynamicCell -zanPressed:isDouble:` 存在；**动态 ID 无法从访问流程稳定取得** → 每人只打 `like unconfirmed reason=no-dynamic-id`，不弹「已生效」、不计数成功 | `v33 probe BDDynamicHttpRequest.markLiked… exists=1`、`v33 like probe entry/success/failure`、`v33 like unconfirmed`、`v33 like cooldown` |

### 自动点赞探针结论（如实）

- 已探到：点赞请求出口存在且 encoding 已核（`BDDynamicHttpRequest markLiked…`），手动点赞时钩子会打 `like probe entry/success/failure` 验证确认语义；动态 cell 点赞按钮 `BDDynamicCell zanPressed:isDouble:` 存在。
- 未打通：访问流程里没有可靠的「目标用户动态 ID」来源（profile 动态列表模型需再逆向），本轮不假调用、不伪造成功。面板「已点赞」保持 0，进度小字标「未确认」，首次成功提醒不弹。
- 下一轮定向探针只需补：访问主页后读取动态列表模型 `feedId/dynamicId` → 调 `markLiked…` → 以 success 回执/回查确认后才计数与弹「自动点赞已生效」。

## §4 跳过名单（已实现部分）

- 存储 `BHFindSkipList`（uid/name），与自动访问跳过同源；主页 🚫 钩子写入。
- 管理 ActionSheet 支持：总数、移除前 8 行、导入（一行 `ID,昵称`）、导出（写 UIPasteboard）、清空、关闭。
- 显示方式（划线/隐藏）未实现（原版图 1 菜单）；本轮只做名单与跳过，结果如实标注。

## §6 原版文案对照

- 入口/标题已改为我们的「痒了么？/好痒啊！」（未照抄原版「你痒了么？/寻找目标」）。
- 面板卡片名称/单位/副文案按 `exp33-panel.html` 数值：人数上限、间隔毫秒、跳过已访（分/时/天）、跳过 🚫、跳过手动访、静默运行、跳过影子人、仅在线（分/时/天）、自动点赞（时/天，已点赞/冷却中）。

## §7 验收清单（Arue 测）

1. 筛选联动：App 筛年龄 40+ → 「筛选」球开「寻找目标」→ 入口出现 → 点开面板「开始」→ 只访问当前列表的人、由近到远；进度格式 `访问 X 成功-YY.YY km（n/上限）`；行耗尽自动触发宿主 footer 刷新继续（`v33 footer refresh`）。
2. 入口状态机：痒了么？→开始→好痒啊！；运行中点=暂停；长按=清除回痒了么？；再点开面板。
3. 跳过已访：改分/时/天或数字，底部人数实时变；已访的人被跳过（`skip rule=visited`）。手动访人数实时、开关开时跳过。
4. 🚫：主页点 🚫 → 名单 +1（`skip add`）；长按「跳过 🚫」卡片管理：移除/导入/导出/清空；名单内永不自动访问。
5. 仅在线/影子人开关按字段判断，日志有 `skip rule=offline/shadow`；静默开关保存但本轮无每100人弹窗（如实）。
6. 面板对照 `panel-open.svg`：278×334、8 卡两列、宽卡、按钮不重叠；开卡高光扫过；开/关整面板扇形水波未完全实现（见缺口）。
7. 自动点赞：探针存在、动态 ID 未打通 → 全部「未确认」，不弹生效、不计数；需下一轮补动态 ID 探针。
8. 回归：白块、悄悄看两开关、虚拟定位/水波纹、隐私相册/角标/无水印照旧（本轮未改这些模块）。

## 已知缺口（如实报告）

- 静默 API 分页兜底未实现：当前只用宿主 footer 补页；未抓到列表请求模板，不假装静默 API。
- 自动点赞只到「请求出口探针」，动态 ID 获取未打通，未产生成功计数/提醒。
- 跳过显示方式（划线/隐藏）未做；静默运行每 100 人提示未做；面板整卡 1.9s 扇形水波/高光推拉简化为卡内高光扫过。
- 自动访问使用 UI 层 `didSelectRowAtIndexPath` 打开主页（真实访问），依赖宿主列表 cell 模型 KVC 字段；如字段名不符日志会显示 `no candidate`，下一轮按真机日志补字段。

## 文件清单

- 新增：`projects/bluedhush/BHTarget.h`、`BHTarget.m`
- 修改：`BHSettingsKeys.h`、`BHSettings.m`、`BHOverlay.m`、`Tweak.xm`、`Makefile`、`BHSecret.m`（仅 build tag 字符串）、`BHVLocPanel.m`/`BHVLocBar.m`（仅 build tag 字符串）
- 交换仓：`results/album-city-33.md`、`builds/BluedHush.deb/.dylib/.plist` 同名覆盖。