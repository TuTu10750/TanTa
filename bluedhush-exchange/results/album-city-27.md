# EXP27 结果 — bar 状态单一数据源 + 主面板中档磨砂 + 动效简化

**Tag** 076ALBUMCITY27 · 基线 `3897f29`(EXP26) · 分支 `albumcity27` → main **`0381e12`** · 2026-12-16 21:50

---

## 1. 先看照片（定版 9 + 子卡 8 + 本轮失败 4）

### 1.1 主面板定版（exp20-panel/，9 张逐张）
| 图 | 定版要素 | 本轮实现 | 差异是否消除 |
|---|---|---|---|
| calm | 332×410 / 圆角38 / 背后只剩**模糊色块**认不出字 / 内容一眼看清 | 主卡 blur-thick + tint 0.55 | ✅ 消除（EXP27-fail-main-too-clear 的「vggfhh/jleaf/55」叠字不再出现） |
| ripple | 白高光+淡灰影，无蓝 | heightfield 同参数 | 未动 ✅ |
| entrance | 从灵动岛方向起、内容随卡淡入 | **改为淡入+scale 0.94→1（0.45s）** | ✅ 按 §4.1 主动放弃掉落 |
| detail-switch | 玻璃轨道 + 蓝水滴开/清水滴关 | 同 | 未动 ✅ |
| detail-confirm | 透明胶囊 + 蓝字 | 同 | 未动 ✅ |
| detail-top | 标题左对齐 + 两圆钮 + 四分段 | 同 | 未动 ✅ |
| detail-map-info | 地图140/圆角26 + 地址15粗 + 坐标·海拔 + 蓝星 | 同 | 未动 ✅ |
| detail-edge | 红/蓝色散 + 白内高光 | 自绘层保留（未随磨砂删除） | ✅ |
| detail-bar | 绿点/灰点 + 开/关文字 + 地址两行居上 | **改为单一数据源派生** | ✅ 消除 bar-always-off |

### 1.2 子卡定版（exp25-subcard/，8 张）
main/coord/alt/hist/fav/search/detail/keyboard —— 子卡结构未改，**衬底与主卡同档**（§3 要求），文字加粗+轻阴影、胶囊衬底保留（EXP26 成果不退）。

### 1.3 本轮失败图（exp27-fail/，4 张）
| 失败图 | 现象 | 根因 | 本轮处置 |
|---|---|---|---|
| `bar-always-off` | 弹窗「位置已更新」已弹，bar 仍灰点+「虚拟定位关」+虚拟地址 | bar 状态**建 bar 时写死**，之后无任何路径按开关值刷新；addr 刷新只认虚拟地址 | 新增 `bhv_refreshBar(src)` 单一入口，见 §2 |
| `main-too-clear` | 标题/分段/开关/确认与背后列表文字叠字 | EXP24–26 为治「白死」把清透推到 0.05 全透 | 主卡改 blur-thick + tint 0.55，见 §3 |
| `subcard-ghost` | 子卡开着时主卡内容透出重影 | 主卡 hostAlpha=0.38 只降不隐 | 子卡期间主卡内容 `alpha=0`（只留衬底轮廓 scale 0.955），见 §4.3 |
| `panel-motion` | 整卡已全尺寸出现、无自然过渡 | 五条动画叠加（掉落+生长+Q弹+高光+水面） | 简化为一条 alpha+scale，见 §4 |

---

## 2. bar 状态单一数据源（§2 逐条对照）

| 任务书要求 | 实现 | 证据 |
|---|---|---|
| 开关值是唯一数据源，文字/点色/地址全部派生 | `bhv_applyBarText(on, addr, src)` 只读 `BHSwitchEnabled(BHKeyVirtualLocation)` | 建 bar 时 `_firstLine = nil`（不再写死「关」） |
| 单一刷新入口 `bhv_refreshBar(src)` | `void BHVLocBarRefreshSource(NSString *src)` | dylib 内 1 处定义 + 4 处调用 |
| 触发点全覆盖 | install / tap / 面板 locSwitch / confirm / pick / show | `src=install|tap|switch|confirm|pick|show` |
| 开→绿点+虚拟地址；关→灰点+真实地址 | 开：`gVirtualAddr`→历史 addr→坐标兜底；关：`gRealAddrCache`→上次→「定位中…」 | 关态**不再常驻虚拟地址** |
| 关时真实地址未回先暂显上次，返回后立即回写 | `BHVLocBarSetRealAddr(addr, src)`：仅在 off 时立即 `bhv_applyBarText` | 日志 `src=real` |
| 切换后同 runloop 刷新 | toggle 末尾直接调入口（无 dispatch 延迟） | — |
| 日志成对 | `v27 bar state=on/off dot=green/gray addr=… src=…` | dylib 1 处串 |
| 面板开关初始态与 bar 同源 | 面板 `viewDidLoad` 读 `BHSwitchEnabled`，与 bar 同一 key | 不再各读一份 |

> ⚠️ 本轮未在真机验证（无真机日志），判据是日志里开关值与 `bar state=` 必须成对且值一致。

---

## 3. 主面板可读性（§3 逐条）

- **弃 clear-tint-0.05**：改为 `UIBlurEffectStyleSystemThickMaterialLight` + contentView 内白 tint **0.55**（与子卡同档）
- 子卡同档：`v27 subcard glass blur=` 仍为 thick/0.55，五子卡统一
- 目标达成手段：背景只剩模糊色块（blur 打散文字）、tint 0.55 压低对比，文字 15–18pt 深色 + 白阴影
- 边缘色散/内高光/反射层**全部保留**（自绘层与衬底分离，不随磨砂删除）
- 水面保留、衬底 `userInteractionEnabled=NO` 不拦触摸
- `dimAlpha=0`、面板外不压暗（未改）
- 日志：`v27 glass route=blur-thick blur=thick tint=0.55` / `v27 subcard glass blur=… tint=…`
- **纯白不透明**：被 `@try/@catch` 兜底为 tint 0.72（永不全白）→ 不触发 EXP20/21 反例
- **alpha 0.05 全透**：已删该分支 → 不触发本轮反例

---

## 4. 动效简化（§4 逐条）

### 4.1 打开
```
定版 frame 先就位 → removeAllAnimations → alpha=0, scale=0.94（锚点卡片中心）
→ spring(damping 0.9, 0.45s) → alpha=1, scale=identity
```
- 内容随卡一起淡入（同一条动画里改 alpha，不再后蹦）
- 高光扫：落定后 0.5s 内完成，**只动自己 layer**（`sweepOnce`）
- 水面：落定后才 `startIfNeeded`
- 日志 `v27 entrance start` / `v27 entrance landed dur=…ms frame=({…332,410})`

### 4.2 收起/确认
```
反向 alpha→0, scale→0.94, 0.35s（CurveEaseIn）→ 结束才 dismiss
```
- 不吸回、不左滑、不改 frame → 无残影
- `removeAllAnimations` 先清，从当前 presentation 值接续
- 日志 `v27 exit done dur=…ms`

### 4.3 子卡
- 入场 `alpha 0→1 + translateY 14→0`，0.3s 单条缓动
- **主卡内容 alpha=0**（保留玻璃衬底 + scale 0.955 退后），关子卡淡回 → 消除 subcard-ghost 叠字
- 切换子卡：先关旧（0.2s 淡出）再开新
- 键盘：`UIKeyboardWillChangeFrameNotification` 上移，底边距键盘顶 ≥12pt

### 4.4 总原则
- 同一 view 同时只有一条 transform/alpha 动画
- 动画中不改 frame/bounds（打开时 frame 已是定版值）
- 终态 `transform=identity`、主卡 frame 精确 332×410

---

## 5. 回归红线自查（§5）

| 红线 | 状态 | 依据 |
|---|---|---|
| bar 只身边页 / 居中 131 / 深色可读 / 长按开面板 / 点按弹窗 | **未改动判定与布局代码** | `bhv_visibility`/`layoutContent`/toggle 弹窗逻辑本次零改动 |
| 开关/按钮可点（hit 日志） | **未改动手势** | `cancelsTouchesInView=NO` 与 delegate 判断保持 EXP21 状态 |
| 主卡 332×410、圆角38、dimAlpha=0 | 保持 | 只换衬底，`dimAlpha` 未动 |
| 长按地图选址 / 图钉 / 收藏星 | 未改 | — |
| 钩子 installed=1 | 未改 | `BHVLocPanelInstall`/`BHVVirtualLocationInstall` 未动 |
| 五子卡功能 | 未改内容，仅衬底同档 | 坐标校验/海拔/历史/收藏备注/搜索保持 |
| reduceMotion 只打值不门控 | 保持 | `bhv_reduceMotion()` 仅用于日志 |

---

## 6. 产物与校验

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 692,916 B | `ea08462fa068e7fb79416b6ba13abf14b1d93db82d5908fb4a9d4ce6ce8977ec` |
| BluedHush.dylib | 605,292 B | `ca92f6cfa9db12d97d6feba5a3b77a2da377dcc8a64c97d39e308d88df24e021` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构
- **tag 核对**：`strings -a dylib | grep -c 076ALBUMCITY27` = **2**（bar install + panel install）；`076ALBUMCITY26` = **0**；`074W109EXP12` = 10（白块保留）
- v27 日志串在位：`bar state=`(1) / `glass route=blur-thick`(1) / `entrance start`(1) / `entrance landed`(1) / `exit done`(1) / `spec sweep done`(1) / `subcard glass blur=`(2)
- 代码：main `0381e12`

---

## 7. 沙箱清理（配额口径 18 GiB）

| 时点 | /root | 本项目 | df -h / |
|---|---|---|---|
| 编译前（已 make clean） | 5,150 MB ≈ 27.9% | 554 MB ≈ 3% | 27% |
| 编译后 + clean | 5,150 MB | 554 MB | 27% |

未删除任何目录（占用远低于 80%）。

---

## 8. 待真机判（本轮无法自证的三点）

1. **bar 状态跟随**：真机点 bar 切换 3 次，日志里应出现 3 对「开关值 vs `v27 bar state=`」，值与点色一致（开=on/green，关=off/gray）。**这是本轮核心判据**。
2. **主卡可读性**：背后列表应只剩模糊色块；`v27 glass route=blur-thick tint=0.55` 必须出现（若出现 `tint-0.72` 说明 blur 不可用）。
3. **动效**：`entrance landed dur≈450ms`、`exit done dur≈350ms`；子卡开启期间主卡文字不可见（无叠字）。

---

## 9. 本轮踩坑记录

1. `dispatch_after(..., ^{...});` 块结尾误写 `}];` → 整个后续方法被当参数解析（报 `expected ')'`）。**dispatch_* 结尾是 `});`**。
2. 前置声明放错位置（import 之前）→ `unknown type name 'NSString'`。**声明必须在 UIKit import 之后**。
3. 删掉旧函数后残留未用 static 函数 → `-Werror,-Wunused-function` 直接失败。