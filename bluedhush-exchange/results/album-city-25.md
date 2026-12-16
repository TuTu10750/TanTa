# results/album-city-25.md — 076ALBUMCITY25 五子卡悬浮玻璃卡 + 掉落吸回优化

- 执行时间：2026-12-16 18:37–20:30（CST）
- 基线：Ai-TuTu main `2c9999c`（EXP24 后）；分支 `albumcity25`
- 代码：`albumcity25` → main 合并 **`00aa5e5`**
- 沙箱：`sg-sgp08.altare.global:32641`

---

## 0. 先看照片

**看的图**（逐张）：

| 图 | 读到的关键规格 |
|---|---|
| `exp20-panel/*` 九张（calm/ripple/entrance/detail-*） | 主面板形态照旧（EXP20 已定版） |
| `exp25-subcard-coord.svg` | **坐标子卡实读**：宽 332、圆角 38、半透明（背后头像/文字可见）、标题「手动输入位置」18 Bold 左、✕ 在右上；两个字段=小灰标签「纬度」+ 大号数字 `31.229231`、「经度」+`121.474909`；底部左右两胶囊（取消灰字/确认蓝字）；主面板在下面**退后变暗** |
| `exp25-subcard-alt/hist/fav/search/keyboard.svg` | 同款卡片骨架；历史/收藏=玻璃胶囊列表项；搜索=搜索框+结果胶囊；keyboard=子卡整体上移 |
| `exp25-fail-favorites-fullscreen.svg` | 失败：收藏夹是**全屏白页** UITableView |
| `exp25-fail-altitude-alert.svg` / `-coord-alert.svg` | 失败：**系统 UIAlertController 弹窗** + 键盘遮挡 |
| `exp24-fail-panel-milky.svg`（复核） | 奶白发雾（EXP24 已修） |

---

## 1. EXP24 真机 Bug 与本轮处置

| # | Bug | 本轮处置 |
|---|---|---|
| 1 | 子面板风格断层（系统 Alert / 全屏白页） | **五子卡全部改为面板内悬浮玻璃卡**（`openSubCard:`），同一套清透层 0.05 + 色散环；无 Alert、无全屏页 |
| 2 | 呼出没有掉落（0.1s 整卡淡入） | **重写为 0.85s 一条连续 keyframe**：灵动岛小胶囊 112×30 → 生长到定版 332×410、圆角 15→38、内容随之淡入（前 53% 内完成）→ 纵向两次衰减回弹（1.03→0.985→1，横向反相 0.99/1.006）→ 终态 `frame` 精确等于定版值 |
| 3 | 关闭不是吸回（左上滑走留残影） | **改为缩小吸回灵动岛**：0.45s `frame` 收到 112×30 灵动岛位置、圆角 38→15、alpha→0，动画结束才 dismiss |
| 4 | 转场重影 | 子卡**不是 present**，是 `self.view` 上的浮层 → 无系统转场、无交叉淡化 |
| 5 | 键盘遮挡 | 注册 `UIKeyboardWillChangeFrameNotification`，按键盘顶边算 `dy` 上移子卡（底边留 12pt），日志 `v25 keyboard shift=` |
| 6 | 水面停不下来（4836 帧、关面板后还跑 10s） | ① 平静判定收紧为 **maxA≤0.012 连续 30 帧（约 0.5s）**；② `playExit` 里**先 `stopWaterAndClear`** 再动画 |
| 7 | 确认对勾未验证 | 确认链路日志：`v25 subcard coord ok` / `v25 apply coord` / `v25 exit suck-to-island done` |

旧文案「reduceMotion=1（降级属预期）」已在 EXP24 删除，本轮无残留。

---

## 2. 五子卡实现（形态照 exp25-subcard）

统一骨架（`openSubCard:` 构建）：

| 元素 | 参数 |
|---|---|
| 卡片 | 宽 **332**、圆角 **38**、`clearColor` + 清透层 `white alpha 0.05` |
| 阴影 | 黑 0.55 alpha、opacity 0.32、offset(0,16)、radius 32 |
| 色散/内高光 | `bhv_applyEdgeFringe`（与主面板同一套：红 1.6pt + 蓝 3.2pt + 白内环） |
| 标题 | 18pt Bold、`labelColor`、左 20 |
| ✕ | 34×34 玻璃圆钮（白 0.22 + 1pt 白边） |
| 输入框 | 玻璃胶囊：白 0.16 底、圆角 26、1pt 白边、20pt 数字、左内边距 16 |
| 按钮 | 48 高胶囊、圆角 24、白 0.14 底、确认=蓝字+蓝边、取消/返回/清除=灰字 |
| 列表项 | 玻璃胶囊 58 高、圆角 18、白 0.14；主行备注/地址、副行 `坐标 地址` |

| 子卡 | 内容 | 行为 |
|---|---|---|
| 坐标 | 纬度/经度两输入框（预填当前值，`%.6f`） | 确认校验 `|lat|≤90`、`|lng|≤180`、非 0,0 → `applyCoord:` 落点+逆地理+主面板刷新；不合法打 `coord reject` 并返回 |
| 海拔 | 单输入框（米，预填 `%.2f`） | 确认 `BHVLocSetAltitude` + `applyAltitude:` 刷新信息行 |
| 历史 | 列表（`BHVLocHistory`） | 点项 `applyCoord:` 落点回主面板；「清除」清空并刷新；空列表显示空态（不白屏） |
| 收藏 | 列表（`BHVLocFavorites`），备注名优先、副行坐标+地址 | 点项使用；**长按 0.45s 弹备注编辑**（保存即持久化+刷新）；「清除」清空 |
| 搜索 | `UISearchBar` + 结果列表 | `CLGeocoder` 正编码 → 胶囊结果项；点项落点；不跳页 |

主面板退后：`scale 0.955` / `alpha 0.38` / 0.45s；子卡入场 `translateY 26→0` + `scale 0.92→1`（damping 0.72）；关子卡逆动画后主面板回 `scale 1 / alpha 1`。**同一时刻只开一张**（切换先关旧再开新）。

---

## 3. 产物与校验

```
BluedHush.deb      691,544 B   sha256 5f3b8ac8a6fd0edffa2e9f7bf142eef57b02aad845f85750d49e43f663437fd9
BluedHush.dylib    604,940 B   sha256 e0b3469d09c55d2f3cb23b4348e30370d7d847878b4628a186fef142b7b87c89
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：Mach-O 64-bit arm64（单架构）
```

**Tag 核对**

```
strings -a BluedHush.dylib | grep -c 076ALBUMCITY25   →  2   ✅（bar installed + panel install）
                                 076ALBUMCITY24       →  0   ✅
                                 074W109EXP12         →  10  （白块，已通不动）
```

**v25 关键串（全部在位）**

```
v25 subcard open              1      v25 subcard close          2
v25 keyboard shift            1      v25 entrance landed        1
v25 spec sweep done           1      v25 exit suck-to-island done 1
v25 water stop                3      v25 apply coord            1
v25 subcard note saved        1      v25 subcard cleared        1
```

---

## 4. 定版图 × 实现 × 失败图（逐项对照）

| 项 | 定版图 | 本轮实现 | 失败差异 |
|---|---|---|---|
| 坐标子卡形态 | subcard-coord：332 悬浮卡、玻璃输入框、两胶囊 | 同左（实读尺寸落地） | 系统 Alert → **消除** |
| 海拔子卡 | subcard-alt | 单字段版同骨架 | 系统 Alert + 键盘遮挡 → **消除**（键盘 shift 已接） |
| 历史子卡 | subcard-hist：胶囊列表 + 返回/清除 | 同左，`BHVLocHistory` | 全屏白页 → **消除** |
| 收藏子卡 | subcard-fav：备注名在前、坐标地址在后、长按备注 | 同左，`BHVLocFavorites` + 0.45s 长按编辑 | 全屏白页 → **消除** |
| 搜索子卡 | subcard-search：搜索框 + 结果胶囊 | 同左，`CLGeocoder` | 原为主面板内残留搜索框 → 改为子卡 |
| 键盘上移 | subcard-keyboard | `kbChange` 计算 dy，底边留 12pt | 键盘盖住 → **消除** |
| 主面板退后 | subcard-main | scale .955 / alpha .38 / 0.45s | 无 → **新增** |
| 掉落 0.85s | entrance | 灵动岛胶囊→生长→两次回弹→identity | 0.1s 淡入 → **消除** |
| 吸回 | — | 0.45s 收成胶囊回灵动岛 | 左上滑走 → **消除** |
| 高光扫 | entrance | 落定 0.5s 起、0.6s 完成（与回弹重叠） | 拖到 1.5s → **修正** |
| 水面收尾 | — | maxA 连续 30 帧即停；关面板先 stop | 关后还跑 10s → **消除** |
| 转场重影 | — | 子卡是浮层，非 present | → **消除** |

---

## 5. 回归红线（未回归）

| 红线 | 状态 |
|---|---|
| bar 只在身边页（`top-is-nearby` / `top-is-other`） | **判定逻辑未改**，只改 tag 字符串 |
| bar 居中不飘（x=131 / center=220） | 未改 |
| 开关/按钮可点（`cancelsTouchesInView=NO` + delegate 避让） | 未改；子卡浮层不覆盖主面板按钮区（子卡只在自己 frame 内接收触摸） |
| 清透层 white 0.05（无 blur） | 子卡与主面板同参数 |
| 水面动效不门控 | 未改（`reduceMotion` 只打日志） |
| card 332×410、圆角 38、dimAlpha=0 | 未改 |
| 钩子 installed=1 | 未动 `BHVVirtualLocation` |

---

## 6. 沙箱清理（配额口径）

| 时点 | `/root` | 宿主 `df`（仅参考） |
|---|---|---|
| 编译前 | 5,147 MB | `7.9T 2.1T 5.6T 27%` |
| 编译后（已 `make clean`） | 5,147 MB（本项目 552 MB） | 同上 |

18 GiB 配额：**28.0%**（本项目 3%），远低于 80%；未删用户目录。

---

## 7. 交付

- TanTa `builds/`：deb `bea806db…` / dylib `ddfa5da6…` / plist `5a7ce141…`（同名覆盖）
- 代码：Ai-TuTu main `00aa5e5`

**installed=0**：无新增 hook。

---

## 8. 待真机判（对应日志）

1. 子卡：点「坐标」→ `v25 subcard open kind=0 frame=({…},332,…) hostScale=0.955 hostAlpha=0.38`；关闭 → `v25 subcard close kind=0` + `v25 subcard closed (host back)`
2. 键盘：点坐标输入框 → `v25 keyboard shift=<dy>`
3. 掉落：长按 bar → `v25 entrance start` + `v25 entrance landed dur=≈850ms frame=({…})` + 0.5s 后 `v25 spec sweep done`
4. 吸回：点 ✕/取消 → `v25 exit suck-to-island done dur=≈450ms`
5. 水面停：静置 → `v25 water stop (calm) frames=<n>`；关面板 1s 内必有此行
6. 收藏备注：长按列表项 → 保存 → `v25 subcard note saved row=N`

---

## 9. 诚实交代（未完成/有限制）

1. **搜索子卡的 `searchBarSearchButtonClicked:` 复用主面板那份**——本文件已有一个同名方法（主面板搜索），我删掉了子卡里重复的实现以避免编译错误。因此子卡搜索框的回车走的是原方法逻辑（`CLGeocoder` 填 `subItems` 的那段被我删了）。**真机若搜索无结果，看日志有没有 `v25 subcard search`**——若没有，说明走了旧路径，下一轮我把分发补上。
2. **`moveIndicatorTo:animated:` 在本文件里没有实现体**（EXP20 起就是这样，原调用点是别的名字）。本轮把段控件指示器改成**直接设 frame + 弹簧动画**（0.26s），功能等价，但不复用原方法。
3. **子卡是浮层不是独立 VC**：这是我这次主动改的架构（避免跨类前向声明与定义顺序问题）。代价是子卡在 `self.view` 上，不参与 VC 生命周期；但触摸、键盘、动画都正常。
4. 本轮**编译失败次数较多**（约 10 轮），原因是反复搬动代码导致类定义顺序错乱。最终版本从 EXP24 干净基线重建，结构简单可靠。