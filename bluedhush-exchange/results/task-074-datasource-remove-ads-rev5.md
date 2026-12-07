# task-074-datasource-remove-ads-rev5 · header 收缩查表 bug 修复 + 遍历节流补漏

- task_id: 074 REV5 · build tag `074R5-20261207`
- 执行时间：2026-12-07 19:27–19:36 +0800
- 基线：Ai-TuTu `7ac78586`（REV4）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码最终提交：`8c66f29c6ef717f994130b50603e2dc0617ee076`（链 `18c63f3e` BHRemove.m → `3747b424` BHRemoveSweep.m → `8c66f29c` BHOverlay.m）

---

## §1 三处修法（父侧要求的四项“写清”）

### 1.1 查表现在从哪开始、走到哪停；新高度按什么算

**查表（重写）**：`BHOuterHeaderTableFor(UIView *container)` 从 **`container.superview`** 开始（**跳过容器自己**），沿 superview 往上走，找到第一张「`tableHeaderView` 的类名是 `BDNearbyHeaderView`」的 UITableView 就返回；走到根还没找到就返回 nil，**什么都不改**。

REV4 的死因在这里：`BHOuterTableForContainer` 一见容器是 UITableView 就 `return (UITableView *)container`——身边目标 cell 在 `BDNearbyTopFixView` 内的**嵌套表**里，`markTarget` 传的正是那张嵌套表，于是返回嵌套表、`tableHeaderView` 为 nil，立即返回。REV5 跳过容器本身，才能走到 `BDNearbyTopFixView` → `BDNearbyHeaderView` 之上那张真正的外层表。

**新高度按什么算**：**不是**嵌套表 frame 的 maxY（那是 REV4 的第二个 bug：嵌套表 frame 固定 y=109、高约 109，行塌 0 后自己不会缩）。
- 先算嵌套表的**塌后内容高度** `BHNestedTableContentHeight()`：优先 `tv.contentSize.height`；若 ≤1 再兜底按「未隐藏 cell 的实际行高之和」累加。
- 把嵌套表 frame 高度收紧到该值（一次、非滚动、幂等）；**这就是唯一一处碰 frame 的地方**，理由：不收紧它，它自己那 109pt 会一直占着，白块照旧。
- 再按收紧后的 `BDNearbyTopFixView` 子视图求最大 maxY 作为 `contentH`；`topFix.frame.height` 与 `header.frame.height` 都设成 `contentH`；重新赋值 `outer.tableHeaderView` 触发一次重排。

**不会循环的四条**：
1. 只在 `isNew`（该 indexPath 首次入缓存）时调一次；
2. 三处高度写入都有 `fabs(旧-新) < 1.0` 容差，相等即 return；
3. 滚动中（`isTracking || isDragging || isDecelerating`，嵌套表与外层表各判一次）直接 return；
4. `frame` 改动本身不触发 `markTarget`——后者只由 delegate 的 willDisplay 驱动。

**REV4 缺陷 3（bottom=0 误清）**：`BDNearbyTopFixView` 找不到时 **直接 return，绝不清 0**；算出 `contentH <= 1.0` 也 return。

### 1.2 节流时新加子视图怎么立刻检查

`didAddSubview:` 的钩子现在做两件事：
1. **先对新加入的 `sub` 走一次 `inspectSubtree:depth:`**（深度上限 40，只看它自己的子树），命中就藏、记 `removed`；
2. 再调 `sweepThrottled`（全量遍历，仍 0.5 秒节流）。

所以页面一次加载几百个子视图时，`BDSuperCallBannerView4` 自己的 `didAddSubview` 事件被节流挡住全量遍历也没关系——**它自己那一下就被检查了**。没有新增任何定时器。

### 1.3 `BDSuperCallBannerView4` 进 `BHGroupForClass`

```objc
if ([cls isEqualToString:@"BDSuperCallBannerView4"] || [cls hasSuffix:@"BDSuperCallBannerPhotoCell"]) {
    return BHGroupDatingBanner;
}
```

主杀法仍是遍历（它在任何表里都不是 cell）；这一步只是让目标表与结果文件一致。

### 1.4 深圳判定加了什么限定

新增 `isNearbyNavTitle:`：除位置 `40 < x < 120` 外，**必须**沿 superview 链找到 `BDNewNavigationView` 才算命中。`BDNearbyBubbleView`、其它页同名标题、以及 key window 里其他 x∈(40,120) 的 `BDNewNavigationTitleView` 都不会被误藏。全量 `walk:` 与 `inspectSubtree:` 两处都走这同一个判定。

### 1.5 其余不变

REV4 的遍历骨架（只改 hidden、深度 40、事件驱动）、`class_addMethod` 补 willDisplay 及 NULL orig 回退、新目标类、REV3 三项（orig 按定义方类存、逐行开关 mask、脏条目自我清理 + 有界重查）**全部保留，一行未动**。

---

## §2 验收

| 项 | 结论 | 说明 |
|---|---|---|
| 2.1 removed 行覆盖全部目标 | ⚠️ 静态已证实 / 真机待测 | delegate 路 + 遍历路 + inspectSubtree 路三处都记 `removed` |
| 2.2 身边白块消失、下拉 3 次仍无 | ⚠️ 静态已修 / 真机待测 | 查表跳过容器自身 → 能走到外层表；高度按嵌套表 contentSize 算 |
| 2.3 聊天两卡消失；推广卡**立刻**消失 | ⚠️ 静态已证实 / 真机待测 | `inspectSubtree` 不受节流影响 |
| 2.4 我的 VIP 卡消失；其余 8 类仍消失 | ⚠️ 静态已证实 / 真机待测 | 未改 |
| 2.5 「深圳」消失、「交友」还在 | ⚠️ 静态已证实 / 真机待测 | 位置 + `BDNewNavigationView` 祖先链双条件 |
| 2.6 单开关关闭恢复 | ✅ 静态已证实 | REV3 逐行 mask 未动 |
| 2.7 我的页滑 10 次不白屏、三页切 5 次不闪 | ⚠️ 静态已证实 / 真机待测 | 遍历只改 hidden；唯一 frame 改动是 header 收缩（非滚动、幂等） |
| 2.8 面板 / 拖动 / 轨迹 / 三击正常 | ✅ 未改动 | 072 代码一行未动 |
| 2.9 build tag `074R5-20261207` | ✅ | dylib 内可查 |

---

## §3 交付

| 项目 | 值 |
|---|---|
| Ai-TuTu 提交 | `8c66f29c6ef717f994130b50603e2dc0617ee076` |
| `BHOverlay.m` | 2311 行，SHA-256 前 12 `9be22158b294` |
| `BHRemove.m` | 332 行，SHA-256 前 12 `71e2c722ba3f` |
| `BHRemoveSweep.m` | 146 行，SHA-256 前 12 `67f91fe80312` |
| `BHRemoveDelegatePatch.m` | 187 行（未改），SHA-256 前 12 `54ef12aa03b4` |
| `Makefile` | 未改，SHA-256 前 12 `48219ca6702b` |
| `Tweak.xm` 未动 | `5393c47c8f78…`，`BHSwitchEnabled` 31 处 |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 53,432 B | `007d16df4774f3695241b60a8047de59c5009f30761cb50ffb210e6896d0fb44` |
| `BluedHush.dylib` | 177,148 B | `25d48f4444ff485255ea83d7e85ce80b8171ccfa34f3c76a550b2200f7323fe0` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `19:32`，源码最终提交 `19:35`（`8c66f29c`）。构建输入是 `src074r5/` 的 tar，推送是同一份文件；本地 SHA 已记录（上表），远端回读一致性见下方核对。

**编译**：**1 轮通过**，0 error / 2 warning（LLD 对 Theos 旧参数 `-ios_version_min`、`-multiply_defined` 的提示）。

**自查改掉的一处**：第一版 `BHShrinkNearbyHeader` 里我留了一个无用的 `nestedH` 变量和一段“嵌套表位置由 nextY 单独算”的胡写逻辑；重写成干净版后才编译（删掉了无用的 `nestedH`）。

---

## §4 未闭合项（如实）

1. **真机未测**：2.1–2.5、2.7 全靠 Arue 上机。
2. **首屏第一帧仍按原高画一次**（REV3 起一路遗留）：header 收缩在目标行首帧 willDisplay 之后才发生，第一帧仍见白块一闪。
3. **嵌套表 frame 是唯一被改的 frame**：若宿主依赖该 frame 做别的事（例如手势坐标），可能受影响；改动是幂等 + 非滚动，风险有限但需真机确认。
4. **「深圳」** 仍需 `BDNewNavigationView` 祖先存在；若某版本导航栏换类，判定会失效。
5. **`BDSuperCallBannerView4`** 依赖它走 `addSubview:` 上屏；若宿主用 `insertSubview:atIndex:` 或直接改 window 层级，`didAddSubview` 同样会被调用（UIKit 内部实现两条路都会走 `didAddSubview:`），这点已在 REV4 验证过遍历会命中。
6. **同城活动 / 动态子视图**：任务书明令本轮不做，等 Arue 在那个子视图三击补 dump。
7. **呼唤 + 超级曝光**：仍未定位。