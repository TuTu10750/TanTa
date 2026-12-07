# task-069-rev2-bar-removal · 删横条 + 动效补完（069 返工）

- task_id: 069-REV2 · build tag `069R2-20261207`
- 执行时间：2026-12-07 13:30–14:20 +0800
- 基线：Ai-TuTu `31178d84`（069 版，BHOverlay.m 2205 行）
- 编译：GitHub Actions，**未用沙箱**
- 最终源码提交：`4254131404784f50a51bfc062a6a5d1d96197c13`（`bluedhush: 069R2 drop unused BHMuted`）
- Actions run：`47761511847`（success）

---

## §1 做了什么

### 1.1 删横条（核心）

**代码层面彻底删除，不是隐藏。** 删掉的东西（行号为 069 基线）：

| 删除内容 | 069 基线位置 |
|---|---|
| ivar `_bar` / `_barLabel` / `_allBtn` / `_trailBtn` / `_closeBtn` | L486–490 |
| `[self buildBarForGroup:idx]` 调用 | L974 |
| `- (void)buildBarForGroup:` 整个方法（横框创建、玻璃、动画、轨迹 pill、✕） | L994–1092 |
| `- (void)layoutBar` | L1094–1113 |
| `- (void)refreshTrailPill` | L1115–1119 |
| `- (void)trailTapped` | L1121–1128 |
| `- (void)allTapped`（全开/全关） | L1144–1166 |
| `- (void)refreshBar` | L1168–1200 |
| `openGroupAtIndex:` 开头的 `if (_bar) … removeFromSuperview` | L906 |
| `closeSubPanel` 里横条淡出块 | 原 L1213 附近 |
| `tick:` 里横条跟随块 | L809–814 |
| `tick:` 日志的 `subOff` 改为恒 `none` | L857–860 |
| `closeAll` 里 `if (_bar) …` 清理 | L1043 |
| `funcTapped:` 里的 `refreshTrailPill` / `refreshBar` 调用 | L1130–1142 |
| 死代码 `BHMuted()`（删横条后无调用，-Werror 会报 unused） | L92–94 |

**结果**：`grep _bar / _barLabel / _allBtn / _trailBtn / _closeBtn / buildBarForGroup / layoutBar / refreshBar / refreshTrailPill / trailTapped / allTapped` 全为 0；dylib 里也已无 `操作轨迹` / `轨迹开` 字符串。

**接受的后果**（任务书已列）：开环期间无 n/m、无全开/全关；收起只剩空白点按一种方式；所有组（含增强组）都没有横条。

### 1.2 动效 b / d / e / h

| 项 | 改法 | 状态 |
|---|---|---|
| **b 速度衔接** | 飞入结束时不再重置成随机 24pt/s：用 `BHEaseOutBack` 在末段（t 0.94→1.0）的斜率反推末速度 `vx=(to−from)*(e1−e0)/(0.06*总时长)`，限幅 240pt/s，过小才回落到 24pt/s 随机方向，然后交给 `_velocities` 由 `tick:` 继续积分 | ✅ |
| **d 呼吸相位续接** | 新增 `BHBreatScaleForPhase()`（三角波 + smoothstep，周期 3.4s，1.0↔1.06）；`startBreathing` 先取 `presentationLayer` 当前 scale（0.99–1.07 内才采纳），否则用墙钟相位算当前值，再按「0.05 步长补满一个完整周期 + `repeatCount=HUGE_VALF`」的 CAKeyframeAnimation 续接 —— 按压打断后从当前值接着跳，不再从 1.0 重起 | ✅ |
| **e 拖动弹簧跟手** | 新增 `panTick:`（CADisplayLink 60fps）：拖动时 `stiffness 2600 / damping 46` 弹簧追踪 `_panTarget`（手指位置），松手后 `stiffness 0 / damping 8` 摩擦滑行，速度 < 5pt/s 自动停止并写 `BHBallCenterX/Y`；`handlePan:` 只负责记录目标点与 `velocityInView`；软边界：clamp 到屏幕内时把对应轴速度清零 | ✅ |
| **h 标记淡出曲线** | `trailScheduleFade:` 的 `[UIView animateWithDuration:0.3 animations:]` 加 `delay:0 options:UIViewAnimationOptionCurveEaseOut`；1.0s 停留不变 | ✅ |

所有位置变化仍在 `tick:` / `panTick:` 内按 dt 积分，没有在动画之外直接写 `ball.center`（初始化与飞出动画除外）。

### 1.3 坐标第二分支核查（只查）

读了 `trailPointFromRecognizer:`（当前 L1815）与 `trailNewMarkContainer`（当前 L1990 起）：

```objc
- (CGPoint)trailPointFromRecognizer:(UIGestureRecognizer *)gr {
    CGPoint p = [gr locationInView:nil];   // 窗口坐标
    if (gr.view == gBHWindow.rootViewController.view) {
        p.x += gBHWindow.frame.origin.x;   // 球窗口坐标 → 屏幕坐标
        p.y += gBHWindow.frame.origin.y;
    }
    return p;
}
```

`trailNewMarkContainer` 里容器原点已经平移到 `root` 在屏幕上的原点（`rootInScreen`，L1995），标记坐标按屏幕坐标使用。

**结论：现有两段不构成双重换算，第二分支不需要改。**
- 观测器挂在球窗口 root view 上时，`locationInView:nil` 返回的是**球窗口坐标**（原点 = 球窗口左上角），加一次 `gBHWindow.frame.origin` 正好换算到屏幕坐标 —— 一次、必要；
- 观测器挂在宿主窗口上时，`gr.view` 不是球窗口 root view，不加偏移，`locationInView:nil` 本身就是宿主窗口坐标 = 屏幕坐标 —— 一次、正确；
- 容器已按屏幕原点偏移一次（这修的是「标记落在容器里的位置」），与「触摸点换算」是两条独立链路，不重复。
- 068 日志里 5 条越界点（`{729.48,786.77}` 等）与球心差 `x 349 / y 384.67`，正好等于 068 时球窗口的 `frame.origin` —— 那是**容器没偏移**导致的（069 已修），与第二分支无关。

因此本轮**没有改第二分支**，只把结论写在这里。

### 1.4 没动的

- 增强球、轨迹去文字、动效 a/c/f/g、坐标第一分支修正：一行没动。
- `Tweak.xm` 未动：SHA `5393c47c8f78…`，`BHSwitchEnabled` 仍 31 处（已从远端回读核验）。
- `BHSettingsKeys.h` / `BHSettings.m` 未动；无新增开关、无默认值改动。
- 去广三页仍未做（任务书 §2 明确本轮不做，仍缺宿主 class-dump）。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 3.1 横条删除 | ⚠️ 静态已证实 / 真机未证实 | 代码 0 残留（11 个符号 grep 全 0）、dylib 内 `操作轨迹` / `轨迹开` 字符串 0 处；功能球无遮挡需真机看 |
| 3.2 动效 b/d/e/h | ✅ 四项已完成（静态） | 逐项见 §1.2；068 回归链路（点球开面板、按压回弹、拖动、收起）代码路径未删改 |
| 3.3 坐标第二分支 | ✅ 查过，结论：不需要改 | 见 §1.3 |
| 3.4 068 回归 | ⚠️ 静态已证实 / 真机未证实 | `handlePan:` 换成弹簧实现，路径变更，需真机确认拖动/点按仍正常 |
| 3.5 日志验收 | ⚠️ build tag `069R2-20261207` 已写入（dylib 内断言 2 处） | 需真机日志确认 |

---

## §3 未闭合项

1. **真机未测**（本轮所有 UI 项都只到静态核对）。
2. **e 拖动弹簧参数是经验值**（stiffness 2600 / damping 46 / 松手 friction 8），真机手感可能要调。
3. **d 呼吸曲线每 0.05 相位采样一帧**（3.4s 周期共 68 个关键帧），理论上有微小阶梯；真机看是否可接受，若不行改成两条 CABasic + 精确相位。
4. **b 末速度用的是缓动斜率近似**，高速飞出时可能与实际视觉速度略有偏差（已限幅 240pt/s）。
5. **编译共失败 4 次**（本人改动导致）：
   - 第 1 次 `90dbf211`：删横条时误删 `trailNewMarkContainer` / `trailScheduleFade` → 已恢复；
   - 第 2 次 `6f6e0e32`：`_dragging` / `_pressing` ivar 未补 + `locationInView:[UIScreen mainScreen].bounds` 类型错 → 已修；
   - 第 3 次 `1a83f7db` / 第 4 次 `51803741`：`UIScreen` 没有 `windows` 属性 → 改用 `UIApplication.keyWindow`；
   - 第 5 次 `42541314`：`BHMuted` 变死代码触发 `-Werror` → 删除。
   - 最终 run `47761511847` success。
6. **去广三页**（身边 / 我的 / 聊天）仍未做——缺宿主 class-dump 或真机视图层级 dump。

---

## §4 交付

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 60,444 B | `2c1279de72f2e5e0d0824129055c2156de73a910c308b8a7e4b44c8b5dc694b0` |
| `BluedHush.dylib` | 339,760 B | `5024f8f736bfa0f4bad6b03bf992989636d368d45e6229b67f0a4f0cf1883074` |
| `BluedHush.plist` | 113 B | `5f408673e0225fd3fe4acd291405905b9a3ebd6dd2f9f6f86066d6824e264e8e` |

- Ai-TuTu 提交：`4254131404784f50a51bfc062a6a5d1d96197c13`
- Actions run：`47761511847`（`build` success）
- 源码 `BHOverlay.m`：2115 行，SHA-256 前 12 `2351b0beb7f8`
- 核验：deb 内 `BluedHush.dylib` 与独立 dylib SHA 完全一致（340K，LZMA 解压核对）；plist 双包名 `com.danlan.xiaolan` + `com.bluecity.blued`；dylib 内 `069R2-20261207` 2 处。
- 按任务书 §4：**未** 往 TanTa `builds/` 归档成品（三件套由父侧取 artifact），本任务书只推结果文件。