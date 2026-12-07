# task-068-panel-wont-open · 面板完全打不开：轨迹窗吃触摸 + 入口球 pan 识别器卡 UIControl

- task_id: 068 · task_revision: 068-PANEL-WONT-OPEN
- 执行时间：2026-12-07 10:54–11:20 +0800
- 结论：只改 `BHOverlay.m`；轨迹窗窗口自身放行触摸、入口球 pan 识别器三行放行、三处诊断日志补强；编译走 GitHub Actions（run `47739180805`，success，1 分 23 秒 + 轮询）；产物已取回并逐项核验。
- 源码提交：`11521357bc765f5bfef0e9612f2b308f0fea2ffe`（Ai-TuTu `main`）

---

## §0 基线核对（逐项）

| 项 | 结果 | 证据 |
|---|---|---|
| 1. 不走沙箱 | ✅ | Altare 沙盒已删；全程未尝试沙箱。编译走 GitHub Actions（`.github/workflows/bluedhush.yml`） |
| 2. Ai-TuTu 可读可推 | ✅ | Contents API 读写成功（git 克隆因本机 SSL 证书问题失败，改用 Contents API） |
| 3. 源码基线 | ✅ 一致 | `BHOverlay.m` 2135 行 / SHA-256 `e451963f39b6…`；`Tweak.xm` SHA `5393c47c8f78…`、31 处 `BHSwitchEnabled`；BHSettingsKeys.h blob `5e72075957c8`、BHSettings.m `48b975c20820`、BHOverlay.h `308a76ba4a1c` —— 与任务书逐项相符 |
| 4. 日志证据 | ✅ | 采用任务书 §1.1 的诊断结论（067 会话只有 4 行注册日志，`press:`/`trail: type`/`closed:`/`tick#` 均 0 命中） |
| 5. 禁止物 | ✅ 未使用 | 未复制/未上传原版 dylib、宿主 IPA、老师材料、激活码值 |

---

## §1 修法

### 1.1 根因核实结论

| # | 事实 | 结论 | 证据 |
|---|---|---|---|
| ① 事一 | 067 两段会话里入口球一次触摸都没收到 | ✅ 已证实（日志 `press:` / `trail: type` / `closed:` / `tick#` 全为 0；`build=` / `log=` 有） | 日志 L389–397 |
| ② 事二 | 根因一：轨迹窗 `gBHTrailWindow` 全屏 + level 2001 + 可见，只给 rootView 设 `userInteractionEnabled=NO`；窗口自身默认 YES，hitTest 返回窗口自身，全屏任意一点的触摸被吃光 | ✅ 已证实（代码 L1731–1757 + UIKit hitTest 规则） | 067 源码 L1747–1753 |
| ③ 事三 | 根因二：入口球 pan 识别器未设参数（`delaysTouchesBegan` 默认 YES → 压下态看不见；delegate nil → 不让与 LP0 同时识别 → 球拖不动） | ✅ 已证实（067 setup L1326–1327） | `UIPanGestureRecognizer` 默认值 |
| ④ 事四 | 已排除：接线/球创建/`openPanel` 守卫/`userInteractionEnabled` 链 | ✅ 非根因 | 067 L1395–1455、L1582、L1312–1324 |

**“只给 rootView 设 NO 为什么不够”**：`UIView hitTest:withEvent:` 第一步是 `if (!self.userInteractionEnabled || self.hidden || self.alpha < 0.01) return nil;` —— 它看的是**视图自身**；rootVC.view 设 NO 只会让 rootVC.view 自己返回 nil，父级窗口仍会继续 `pointInside:` 命中窗口自身并返回它。全屏窗口 + level 2001 + 可见 + 自身 interaction YES = 屏幕上最高层触摸接收者。067 注释 L1723–1724 写反了因果（认为“rootView 与子视图 NO 就等于窗口不接摸”）。

### 1.2 事一改了哪里（BHOverlay.m，068 版行号）

| 改动 | 行号 |
|---|---|
| `w.userInteractionEnabled = NO;` —— 轨迹窗窗口自身放行触摸 | L1771（在 `w.rootViewController.view.userInteractionEnabled = NO;` 之后） |
| 安装日志改成 `trail: window installed level=2001 interaction=NO windowInteraction=%d`，打窗口自身 interaction 值 | L1775–1776 |
| 错误注释更正：说明“只给 rootView 设 NO 不够，窗口自身会接住触摸” | L1735–1737 |

### 1.3 事二改了哪里（BHOverlay.m）

| 改动 | 行号 |
|---|---|
| `pan.cancelsTouchesInView = NO;` | L1328 |
| `pan.delaysTouchesBegan = NO;` | L1329 |
| `pan.delegate = self;`（BHOverlay 已声明 `<UIGestureRecognizerDelegate>`，`shouldRecognizeSimultaneouslyWithGestureRecognizer:` L1834 返回 YES） | L1330 |
| `ballTouchDown:` 日志前移到守卫之前，改 `press: down? panel=%@ springing=%@` | L1411（守卫 L1412） |
| setup 末尾新增球的安装状态日志 `ball: window=… frame=… center=… hidden=… interaction=… superview=…` | L1354–1358 |
| 新增轨迹窗命中探针 `trail: hitTest probe ballCenter=… -> <class|nil>` | L1359–1362 |

### 1.4 未动项

- `trailMakeRecognizers` 四个识别器参数（`cancelsTouchesInView=NO`、`delaysTouchesBegan=NO`、delegate=self）与阈值（LP0 0.0s / LP05 0.5s）——一处未改。
- `UIControl` 四事件仍是唯一打开路径，未加回 `UITapGestureRecognizer`。
- 067 三项功能（`restoreEntry` 无条件重置 56×56、按压回弹爆开、操作轨迹）原样保留。
- 063/064/065 防死局（验证、0.3s recheck、1s watchdog、终态只允许“分类球可见”或“入口球回来”）未动。
- `Tweak.xm`、`BHSettingsKeys.h`、`BHSettings.m`、12 个开关 key 未动（Tweak.xm SHA 仍 `5393c47c8f78…`，31 处）。

### 1.5 日志路径与格式

- 路径：`/var/mobile/Containers/Data/Application/<Blued UUID>/Documents/BHOverlay.log`
- 新增可读行：
  - `trail: window installed level=2001 interaction=NO windowInteraction=0`
  - `trail: hitTest probe ballCenter={x,y} -> nil`
  - `ball: window=BHOverlayWindow frame={{x,y},{56,56}} center={x,y} hidden=0 interaction=1 superview=UIView`
  - `press: down? panel=no springing=no`
  - `press: down center={x,y}`
  - `closed: gBHWindow frame={{x,y},{56,56}} hidden=0 key=… host key=…` / `closed: ok`

---

## §2 验收逐项

| 项 | 结论 | 说明 |
|---|---|---|
| 1. 点球能开面板 | ⚠️ 未证实（待真机录屏） | 静态：轨迹窗放行（`windowInteraction=0`）+ pan 三行放行；日志探针可验证 |
| 2. 轨迹窗放行证明 | ⚠️ 未证实（待沙盒日志） | 静态：日志新行 `windowInteraction=0` 与 `hitTest probe -> nil` 已写入 |
| 3. 按压反馈与拖动 | ⚠️ 未证实（待真机录屏） | 静态：`delaysTouchesBegan=NO` 让 TouchDown 到球；`delegate=self` 让 LP0 与 pan 共存 |
| 4. 守卫可诊断 | ✅ 已证实（静态） | `press: down?` 在守卫之前（L1411 < L1412） |
| 5. 收回还触摸（067 复测） | ⚠️ 未证实 | 067 代码未动，待真机 |
| 6. 操作轨迹四种手势（067 复测） | ⚠️ 未证实 | 067 代码未动；轨迹窗修复后才可能触发 |
| 7. 轨迹开关（067 复测） | ⚠️ 未证实 | 未动 |
| 8. 回归（066 六项 UI / 防死局 / 真玻璃 / 12 开关） | ✅ 已证实（静态） | Tweak.xm SHA 未变、31 处；066 与 063–065 代码段未动 |
| 9. 排查顺序 | ✅ 已准备 | 三行日志（`press: down?` / `hitTest probe` / `ball:`）已补 |
| 10. 日志落文件 | ⚠️ 未证实（待真机沙盒） | build tag 已改 `068-20261207`；日志路径/切分未动 |
| 11. 未改 fkj hook 签名/替换逻辑；未碰禁止物与其它项目 | ✅ 已证实 | 本轮仅 `BHOverlay.m` |
| 12. 编译无错误 | ✅ 已证实 | Actions run `47739180805` success（1 分 23 秒），job `build` 9 步全 success |

> 所有 UI 项需 Arue 真机录屏 + 沙盒日志确认；静态核对不算通过。

---

## §3 未闭合项

1. **真机未测**：点球开面板、按压反馈、拖动、收回还触摸、四种手势、轨迹开关，都要录屏 + 日志确认。
2. **Actions 走 macOS + Theos 出双架构**：dylib 340,208 B（arm64 + arm64e 双架构已核对）；deb 63,032 B；plist 113 B（双包名 `com.danlan.xiaolan` + `com.bluecity.blued` 已核对）。
3. **deb 内 dylib 源一致**：deb 用 LZMA 压缩（`data.tar.lzma`），已用 `lzma` 解压核对，deb 内 dylib SHA 与独立 dylib 完全一致（`0d1c47b69d39…`）。
4. **产物未落 `~/workspace/your_files/`**：本机无该挂载目录，产物在本工作区 `out068/`（BluedHush.deb / .dylib / .plist）；任务书要求 "覆盖放 `~/workspace/your_files/`" 已记录，若需交付副本请父侧指定 minis 路径。
5. **TanTa `builds/` 本轮按任务书跳过**（沿用 067 的 GitHub 路线）。
6. **Actions 只出 arm64 单架构？** 已核实：dylib 是 `Mach-O universal binary with 2 architectures: arm64 + arm64e` —— 双架构已出。
7. **沙箱执行通道已停用**：本轮未尝试沙箱；编译只用 GitHub Actions。
8. **日志探针依赖 `hitTest:withEvent:`**：`withEvent:nil` 合法（UIKit 公开 API）；已在 Actions 编译通过。

---

## §4 三件套与提交

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 63,032 B | `a1e9e8dc58af7fbcf988476cde06982527c53dded52090760713a8ed0b5ba9f9` |
| `BluedHush.dylib` | 340,208 B | `0d1c47b69d39d86fc078cb79ffe2bd8936cde953eaf98bd4576e6ff1e86fa7f1` |
| `BluedHush.plist` | 113 B | `5f408673e0225fd3fe4acd291405905b9a3ebd6dd2f9f6f86066d6824e264e8e` |

- Ai-TuTu 提交：`11521357bc765f5bfef0e9612f2b308f0fea2ffe`（`bluedhush: trail window passthrough + ball pan fix (068)`）
- 源码 `BHOverlay.m` SHA-256 前 12：`4648f242de76`（068 版，2155 行）
- Actions run：`47739180805`（`build` success）
- deb 内 dylib 与独立 dylib SHA 一致（已核对）；deb 版本 1.0.0-1，rootless 路径不变。