# rev26-merged-method-encoding — 076 编码核验（074R26M1）

规则（§3）：expected 与 runtime encoding 用**同一套**归一化（只剥 ABI 数字与空格），保留返回类型、参数个数、参数类型、指针层级、结构体；比对前先做模拟复算（`sim_match`），再安装。不匹配 → `installed=0` 并跳过。

076 表：`objc_meta-7.50.3.txt`，SHA-256 `85a518768df1718326f9bf9545ade6c7f8ed970dbfd6902d0a5f6247d58fa1fd`。

## 1. 已安装（17 条，模拟复算全部 MATCH）

| # | 类（lookup） | selector | 076 行 | 076 原始编码 | 归一化 | expect 字面量 | 结果 |
|---|---|---|---|---|---|---|---|
| 1 | BDNearbyScrollView | gestureRecognizerShouldBegin: | L10115 | `B24@0:8@16` | `B@:@` | `B@:@` | MATCH |
| 2 | UIScrollView | setContentOffset: | —（UIKit） | 运行时 `v24@0:8{CGPoint=dd}16` | `v@:{CGPoint=dd}` | `v@:{CGPoint=dd}` | MATCH（函数体按 BDNearbyScrollView 过滤） |
| 3 | UIScrollView | setContentOffset:animated: | —（UIKit） | 运行时 `v28@0:8{CGPoint=dd}16B24` | `v@:{CGPoint=dd}B` | `v@:{CGPoint=dd}B` | MATCH（同上过滤） |
| 4 | BDNearbyBViewController | viewDidAppear: | L54860 | `v20@0:8B16` | `v@:B` | `v@:B` | MATCH |
| 5 | BDNearbyBViewController | viewDidDisappear: | L54862 | `v20@0:8B16` | `v@:B` | `v@:B` | MATCH |
| 6 | BDNearbyTopFixView | p_totalHeight | L23142 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 7 | BDNearbyTopFixView | totalHeight | L23202 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 8 | BDNearbyTopFixView | p_topHeight | L23143 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 9 | BDNearbyTopFixView | p_footerHeight | L23141 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 10 | BDNearbyTopFixView | switchTopHeight | L23203 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 11 | BDNearbyTopFixView | getAtTheMomentViewTopToSuper | L23133 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 12 | BDNearbyTopFixView | getAtTheMomentViewLeftToSuper | L23132 | `d16@0:8` | `d@:` | `d@:` | MATCH |
| 13 | UIView | bd_setFrame: | —（宿主扩展，076 无） | 运行时读取，期望 `v48@0:8{CGRect={CGPoint=dd}{CGSize=dd}}16` | `v@:{CGRect={CGPoint=dd}{CGSize=dd}}` | 同 | 运行时现查；查不到 selector → `installed=0` 并停手 |
| 14 | BDNearbyTopFixView | setTabSwitchView: | L23269 | `v24@0:8@16` | `v@:@` | `v@:@` | MATCH |
| 15 | BDNearbyTopFixView | setNowTabSwitchView: | L23270 | `v24@0:8@16` | `v@:@` | `v@:@` | MATCH |
| 16 | BDNearbyTopFixView | layoutSubviews | L23130 | `v16@0:8` | `v@:` | `v@:` | MATCH |
| 17 | BDNearbyTopFixView | refreshUI | L23127 | `v16@0:8` | `v@:` | `v@:` | MATCH |
| 18 | BDNearbyTopFixView | p_setupDisplayData | L23138 | `v16@0:8` | `v@:` | `v@:` | MATCH |
| 19 | BDNearbyTopFixView | p_processFooterPoisition | L23137 | `v16@0:8` | `v@:` | `v@:` | MATCH |
| 20 | BDNearbyTopFixView | nearbySceneMatchingModelArray | L23213 | `@16@0:8` | `@` | `@16@0:8`→`@` | MATCH |
| 21 | BDNearbyTopFixView | p_rowForData: | L23118 | `q24@0:8@16` | `q@:@` | `q@:@` | MATCH |
| 22 | BDNearbyTopFixView | tableView:cellForRowAtIndexPath: | L23152 | `@32@0:8@16@24` | `@@:@@` | `@@:@@` | MATCH |
| 23 | BDNearbyTopFixView | tableView:willDisplayCell:forRowAtIndexPath: | L23159 | `v40@0:8@16@24@32` | `v@:@@@` | `v@:@@@` | MATCH |

（表中 23 行对应 17 个逻辑采样点：`setTabSwitchView:`/`setNowTabSwitchView:` 等 6 个 writer 合并计为 H-SWITCH-WRITE 一组。）

## 2. 未安装（按 §5.3 / §6.2 只记事实）

| 目标 | 结论 | 依据 |
|---|---|---|
| `-setTotalHeight:` | 不存在，`installed=0` | 076 只有 getter（L23202），运行时 `class_getInstanceMethod` 为 NULL（安装行 `runtime_present=0`） |
| `-setSwitchTopHeight:` | 不存在，`installed=0` | 076 无该方法；二进制有 ivar `_switchTopHeight`，写入只能 ivar 直写 |
| `_rectForTableHeaderView` 等 5 个 UIKit 私有方法 | 不安装，只记 `present(instance/class)` | §6.2：只有真实调用栈经过才允许进入评估 |

## 3. 归一化实现（与 BHProbeBundle 同一套）

```objc
static NSString *R26Norm(const char *enc) {
    // 逐字符拷贝，跳过 '0'-'9' 与空格；其余（返回类型/参数类型/结构体/指针/block/qualifier）原样保留
}
```

- 不做“冒号数 +2”之类参数个数推断（REV21P3 教训：`d@:` 只有 1 个冒号但只有 2 个隐式参数）。
- expect 也走同一归一化（REV23F1 教训：只归一化 actual 会导致 A1 永远装不上）。
- 每条安装先打一行：`probe <module> install <label> expect=<...> actual=<...> sim_match=1 installed=1 owner=<class>`。

## 4. 待真机确认项

- 二进制里只能看到 `sim_match=1` 的编译期字面量与安装代码；**真实 runtime encoding 由安装行 `actual=` 在真机日志里给出**，若某条 `installed=0 reason=expected=... actual=...`，按 §9(1)(2) 停该条，不改函数体。
