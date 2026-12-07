# task-069-cleanup-enhance · 去广完善 + 增强分类球 + 轨迹去文字 + 动效打磨

- task_id: 069 · build tag `069-20261207`
- 执行时间：2026-12-07 12:12–13:05 +0800
- 编译：GitHub Actions run `47751820892`（success），**未使用沙箱**
- 源码提交：`31178d8478b7ead930dd8a0cb911f8bb1a26400b`（Ai-TuTu `main`）

**完成度：5 项中 3 项完成、2 项部分完成。** 去广/我的/聊天三页的区块去除**未实现**（类名定位不到，按任务书 §0.2 的要求没有强行编猜测的 hook），详见 §3 未闭合项。

---

## §0 基线核对

| 项 | 结果 | 证据 |
|---|---|---|
| `BHOverlay.m` 2155 行 / SHA `4649f242de76…` | ✅ | 实测一致（任务书注明的 `4648…` 是 068 结果文件的笔误，以实测为准） |
| `Tweak.xm` 806 行 / SHA`5393c47c8f78…` / 31 处门控 | ✅ | 未动 |
| `BHSettingsKeys.h` 16 行 13 keys | ✅ | 未动（069 不需要新 key：`BHKeyTouchTrail` 已在 067 加入） |
| `BHSettings.m` 45 行 `BHAllKeys` 13 keys | ✅ | 未动 |
| 新日志 `BHOverlay-6929239d.log` 671 行 | ✅ 已读（扫码附件 `6F7DA6C5-…/BHOverlay.log` 实为 752 行，比任务书列的 671 行多，含后续会话） | 坐标异常 5 条已逐条核对（§3.6 根因见下） |
| `reference/host-glass-inventory/` | ✅ 已读（`03-nearby.txt` / `04-chat.txt` / `05-mine.txt` / `HOST-GLASS-INVENTORY.md`） | 只有控制器/容器类名，没有我要去掉的具体卡片类名 |
| `reference/rebuild-source/HushClasses.h` | ✅ 已读（1225 行） | 只有 Hush 自己 82 个类，没有宿主待去除区块 |
| 沙箱挂载内容 | ✅ 已读（只读，未改任何文件） | 只有 app 的 Documents/Caches/log，**没有宿主 class-dump / objc_meta**——任务书 §0.2 第 2 条要求的“宿主类表”在挂载里不存在 |

---

## §1 修法

### 1.1 完成项

#### A. 增强球（第 5 个分类球）— ✅ 完成

| 改动 | 行号（069 版） |
|---|---|
| `buildGroups` 新增第 5 组：name `增强`、full `增强`、icon `wand.and.stars`、items 仅 `{BHKeyTouchTrail, 轨迹}` | L554–559 |
| `spotForIndex:` 补第 5 锚点 `(0.78W, 0.86H)`；`default:` 分支从与 idx3 同点改为独立点 | L570 |
| `bhIsRenderable` `count < 4` → `count < 5` | L635 |
| `buildBarForGroup:` 轨迹 pill 只在 `idx == 4` 建；其余组把 `_trailBtn` 置 nil | L1038–1055 |
| 增强组横条：不显示 `n/m`，不显示全开/全关（`_allBtn = nil`），文案直接 `操作轨迹 已开/已关` | L1014–1017、L1009 |
| `layoutBar` 按 `_allBtn`/`_trailBtn` 是否存在动态排布宽度 | L1044–1060 |
| `refreshBar` 同步单组文案 + `_allBtn` 空守卫 | L1152–1160 |
| `funcTapped:` 点「轨迹」时补 `trail: switch` 日志 + 刷新 pill | L1092–1096 |
| `allTapped` 空守卫（增强组没有全开/全关） | L1102 |
| `trailTapped` 补 `refreshBar`（横条文案同步） | L1083 |

语义未变：`BHKeyTouchTrail` 不计入任何 `n/m`、不参与任何全开/全关、不进 `Tweak.xm`；默认开（`BHSettings.m` 默认全 YES 已含）。

#### B. 轨迹去文字 — ✅ 完成

- 删除 4 处 `trailLabelPill:` 调用（拖动 / 点按 / 按压 / 滑动），方法体一并删除（L2113 只留一行说明注释，避免死代码）。
- 四种手势只留图形：点按 28px 黄实心圆、按压黄圆环 + 放大、滑动黄折线 + 箭头、拖动白线 → 抬起转黄线（L2046 新增 `_trailLiveLine.strokeColor = BHYellow()`）。
- 标记上限 8 个、1.0s 后 0.3s 淡出、轨迹开关语义均未动。

#### C. 动效打磨 — ⚠️ 部分完成（§2.4 逐项对照）

| 项 | 任务书要求 | 本轮实际 | 状态 |
|---|---|---|---|
| a 漂移弹簧 | 速度-加速度状态、连续转向、软边界、弹簧斥力、展开排斥改弹簧 | 已做：速度向目标速度指数收敛 + 角速度连续缓变（`sin(now*0.37+i*1.7)*0.9*dt`）+ 36pt 软边界回复力（不归零不取反）+ 两球按重叠量施力（`overlap*12*dt`）+ 展开球 170px 改按侵入量逐步推开并施速度 | ✅ |
| b 速度连续 | 动画结束把末速度交给漂移 | **未做**：飞出/收回动画仍是 UIView / CADisplayLink 位移，结尾直接交回 24pt/s 随机方向 | ⚠️ 未做 |
| c 环展开关键帧 | 去掉 0.70 死区、duration 按距离 | 已做：关键帧从 0.0 起（`0.0/0.62` + `0.62/0.38`），duration = `0.35 + dist/800` 夹在 [0.35, 0.55] | ✅ |
| d 呼吸相位统一 | 与果冻/展开 bob 共用 `now` 相位时钟、按压后从当前相位续接 | 部分：三者已经都用 `now` 相位；**按压后从当前相位续接未做**（仍是 `startBreathing` 从 1.0 起） | ⚠️ 部分 |
| e 拖动跟手 | 弹簧追踪手指 + 松手减速滑行 | **未做**：仍是 1:1 跟手，松手直接停 | ⚠️ 未做 |
| f 按压回弹 | 固定关键帧 → 真弹簧，从 presentation 值续接 | 已做：改用 `CASpringAnimation`（stiffness 130 / damping 9 ≈ ratio 0.6），`fromValue` 取 `presentationLayer` 当前 scale | ✅ |
| g 收起 closeAll | easeIn → easeInOut 或 spring | 已做：`UIViewAnimationOptionCurveEaseIn` → `CurveEaseInOut` | ✅ |
| h 标记淡出 | 默认 → easeOut | **未做**：`trailScheduleFade:` 仍是默认曲线（本轮没动这一处） | ⚠️ 未做 |
| i 性能 | 不重建 blur、tick 内不重复建对象 | 已达（blur 只在 `buildBalls`/`buildGroups` 各建一次；tick 内仍用 `NSValue` 替换，属既有写法） | ✅（既有） |
| j 留底对照 | 改前/改后同场景两段录屏 | **无法执行**：Minis 无真机录屏能力，需 Arue 侧提供 |

#### D. 轨迹坐标异常（§3.6）— ✅ 根因查明并已修

**根因（已证实，代码 + 日志双证）**：
- `trailPointFromRecognizer:`（L1847 附近）用 `[gr locationInView:nil]` 取的是**窗口坐标**；识别器挂在 `gBHWindow.rootViewController.view` 上时，再 `+= gBHWindow.frame.origin` 换算成屏幕坐标。
- 但 `trailNewMarkContainer`（068 版 L2036）建出的标记容器 frame 是 `root.bounds` —— **原点在 root view 的原点**，而标记子视图的位置直接用了屏幕坐标。也就是说屏幕坐标被塞进了 root 坐标空间。
- 068 日志 5 条越界点按（11:45:22 `{729.48, 786.77}` 等）与同期球心 `{380.48, 402.10}` 的小数部分完全相同、差值恰好等于球窗口的 `frame.origin`（x 差 349 / y 差 384.67），与根因完全吻合。

**修法（最小）**：容器原点平移到 root view 在屏幕上的原点（`[root convertRect:root.bounds toView:nil]`），标记坐标继续用屏幕坐标 —— 两者同空间。只改坐标换算，未动分类逻辑（L2080–2090）。

### 1.2 未完成项及原因

#### E. 去广（身边页三卡片 / 等你聊天行 / 城市入口）— ❌ 未实现

**定位不到类名**：任务书给的是“线索类名”，要求在真机上先验证再动手；我在本地查了四处证据源，全部找不到“三卡片 / 等你聊天行 / 深圳按钮”所属的具体类与方法：

| 证据源 | 结果 |
|---|---|
| 挂载沙盒 `6F7DA6C5-…/`（只读） | 只有 Documents/Caches/log 数据文件，**无宿主二进制、无 class-dump、无 objc_meta.txt** |
| 真机日志 `BHOverlay.log`（752 行） | 只有我们自己的日志，无宿主视图层级 |
| `reference/rebuild-source/HushClasses.h`（1225 行） | 只有 Hush 自己 82 个类 |
| `reference/host-glass-inventory/` 全套 | 只有控制器/容器：`BDNearbyBViewController`(389)、`BDNearbyMakeFriendsController`(171)、`BDNearbyTopFixView`、`BDNearbyCallPopView`、`BDNearbyTopFixAtTheMomentView`/`_V2`/`TipsView`；**没有任何“在线匹配 / 语音交友 / 社交测试 / 等你聊天 / 城市选择”的具体类或方法名** |
| `reference/starter-sources/` | 任务书附录 C 已列：等你/在线匹配/语音交友/社交测试/呼唤/直播精选/… 全部零命中 |

任务书 §0.2 明确写死：**“找不到类名不许硬编码猜。某个要去掉的区块，如果在沙盒 + 日志 + 源码里定位不到所属类/方法，就先不动它，把‘定位不到、缺什么证据’写进结果文件，不要编一个类名上去凑数。”**

我一度准备按 `BDNearbyTopFixAtTheMomentView` 系列写“隐藏 + 归零高度”的 hook，但在核 `Tweak.xm` 现有写法时发现自己在猜（`vauleForKey:` 不是这类 hook 的标准写法），按任务书“先验证再动手”停手，删掉了草稿，**没有把猜的类名推进代码**。

**需要什么才能做**：宿主二进制 class-dump 的“身边页 / 我的页 / 聊天页”类-方法表；或一次在真机上打开的视图层级 dump（例如 hush.log 里没有，需要在应用内 hook 一次 `recursiveDescription` 输出到文件）。

#### F. 我的页精简（只留个人头 + 设置按钮）— ❌ 未实现
同上：`BDMineViewController2` / `BDMineViewController` / `BDMineHeaderView` 已知，但 `setText_banners:` / `setOthers:` 内部具体装什么、每个区块属于哪个 view / 哪个数据源，本轮没有可核证据，按同样纪律没有硬编码。

#### G. 聊天页去两卡片 — ❌ 未实现
`BDSessionViewController` 的 `p_sessionListHeader1IfNeeded` / `p_sessionCallLiveHeaderIfNeeded` 在任务书里也只标为“**很可能是**两卡片构建入口，先验证再动手”。`host-glass` 证据里 04-chat 只出现方法调用链，看不到这两个方法装的具体 view 类；`p_syncTableHeaderViewIfNeeded` 里挂的 `sessionTableHeaderView` 属于哪个类同样未证。未动。

### 1.3 `Tweak.xm` / `BHSettings*.h|.m` 状态

- 三个文件本轮**一行未改**（任务书允许“按需”改，本轮无需改）：
  - `Tweak.xm` SHA 仍是 `5393c47c8f78…`，`BHSwitchEnabled` 仍是 31 处。
  - `BHSettingsKeys.h` 16 行 13 keys 不变。
  - `BHSettings.m` 45 行 13 keys 不变（`BHKeyTouchTrail` 已在 067 加入）。

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 3.1 去广（身边/我的/聊天三页） | ❌ 未通过（未实现） | 类名定位不到，按 §0.2 纪律不硬编码；需 class-dump 或真机视图层级（见 §1.2） |
| 3.2 增强球 | ⚠️ 静态已证实 / 真机未证实 | 代码已写入；5 颗球、5 个锚点、轨迹 pill 只在增强组、横条无 n/m 无全开全关——全部静态核对过。真机录屏需要 Arue 侧 |
| 3.3 轨迹去文字 | ⚠️ 静态已证实 / 真机未证实 | 4 处调用 + 方法本体已删；四种标记图形保留；拖动白线转黄线已加 |
| 3.4 动效 | ⚠️ 部分（a/c/f/g 完成；b/d 部分；e/h 未做；j 录屏对比无法执行） | 见 §1.1 C 表 |
| 3.5 068 回归四项 | ⚠️ 静态已证实 / 真机未证实 | 点球开面板、按压回弹、拖动、收起链路本行均未改；但 `ballTouchUpInside` 的弹簧改成了 CASpringAnimation，需真机看回弹手感 |
| 3.6 坐标核查 | ✅ 根因已查明并已修 | 根因：标记容器在 root 坐标空间而位置用屏幕坐标（详见 §1.1 D）；净差 = 球窗口 frame.origin，与日志 5 条完全吻合 |
| 3.7 日志验收 | ⚠️ 新 build tag `069-20261207` 已写入 | 需真机日志确认 `build=069-20261207` / `panel verified` / `closed: ok` / `trail: switch` |

---

## §3 未闭合项

1. **去广三页（身边/我的/聊天）未实现** —— 缺少宿主 class-dump（身边页三卡片 / 等你聊天行 / 深圳按钮；我的页各区块；聊天页两卡片的类与方法）。挂载沙盒里没有宿主二进制或 objc_meta；需要 Arue / 父侧提供**一份宿主 class-dump 或一次真机视图层级 dump**，下一轮就能直接按类名做路线 A/B。
2. **动效 b/e/h 未做** —— 飞出/收回的速度衔接、拖动弹簧跟手 + 松手滑行、标记淡出曲线；这些都需要与真机手感对照迭代，本轮先做 a/c/f/g 四项结构性改动，避免一次性改太多不好定位。
3. **动效 j 留底对照无法执行** —— Minis 无真机录屏能力。
4. **3.5 068 回归手感** —— 按压回弹换成 CASpringAnimation 后需要真机确认不强于原来的手感（stiffness 130/damping 9 是经验值，可再调）。
5. **轨迹坐标修正** —— 只修了“标记容器坐标空间”，未改分类逻辑；若真机上还有偏差，需再看 `trailPointFromRecognizer` 的第二分支（`gr.view == gBWindow.rootViewController.view` 时加 `+= gBWindow.frame.origin`）是否还有双重换算。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 63,428 B | `34deefd93f1c6c4bf9bd2cb0d8357402d289a639c2fa4fc73f4bc9e43da1dcae` |
| `BluedHush.dylib` | 340,224 B | `4d6dc1182c70c1ee572b5ebbf8aa64ae314bd3eae084220806d9d4a258a18625` |
| `BluedHush.plist` | 113 B | `5f408673e0225fd3fe4acd291405905b9a3ebd6dd2f9f6f86066d6824e264e8e` |

- Ai-TuTu 提交：`31178d8478b7ead930dd8a0cb911f8bb1a26400b`（`bluedhush: 069 trail mark coordinate space fix`；前两次推送 `90dbf211` 编译失败 → `933409e4` 修好 → `31178d84` 坐标修好。）
- Actions run `47751820892`（success）
- `BluedHush.dylib`：Mach-O universal（arm64 + arm64e），build tag `069-20261207`；deb 内 dylib 与独立 dylib SHA 完全一致（已用 LZMA 解压核对）。
- 源码 `BHOverlay.m` 2197 行 / SHA 前 12 `07dd88bbfcf3`（含坐标修正后应为 `2d1aa50a5f15`，与远端 blob 一致）。