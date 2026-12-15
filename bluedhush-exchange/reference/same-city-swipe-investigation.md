# 同城页左滑调查：原版是不是直接禁了左滑？

- 日期：2026-12-10 18:47–19:00 CST
- 提问：Arue —— 我们现在藏了同城入口，点原位置切不过去，但身边页左滑仍能进同城页；原版是不是直接把身边页的左滑判定去除了？
- 方法：原工程资料优先（①原工程对照 → ②GitHub/公开网类似项目 → ③结论）。只读调查，未改源码、未推任务书。
- 新增证据（Arue 18:54 FLEX 截图）：`BDNearbyScrollView` 的 UIScrollView 标签页里，`delegate` = `<BDNearbyBViewController: 0x137cb4700>`，`_delegate` ivar 是同一个对象；另有 `is_scrollViewDelegate` = `<ISUIScrollViewVitalityController: 0x14b023980>`（IS* 前缀，苹果内部对象，不是分页 delegate）。

## 0. 先说清“原版”有两个

本报告里“原版”指两份不同的材料，结论相反，必须分开说：

| 材料 | 文件 | 同城左滑处理 |
|---|---|---|
| 老师原版 BluedHush 5.19.4（Hush） | `~/workspace/user/files/BluedHush_5.19.4_1031-0011.dylib`、`~/workspace/bluedhush-work/project/Modules/HushNearby.m`、`hooks_final.json`（619 条） | **什么都没做**（§1） |
| 第三方原版 BluedEnhancer 2.20.3 | `~/workspace/user/files/BluedEnhancer-2.20.3-arm64e.dylib`、`enh-extract/enh-hooks.json`（498 条 `_MSHookMessageEx`） | **做了，而且是手势 + 偏移双保险**（§2） |

Arue 印象里的“原版进不去同城页”对得上 Enhancer 的行为，对不上 Hush。

## 1. 原版证据 A：老师原版 Hush 5.19.4 —— 没有动过左滑

逐条都是“没找到”，不是没查：

1. `HushNearby.m` 全文 grep `sameCity|同城|switchToSubpage|gestureRecognizerShouldBegin|setContentOffset|scrollToTab|disableScroll|paging|contentSize`：**0 命中**。
2. `hooks_final.json`（619 条）grep `BDNearbyScrollView|switchToSubpage|SameCity|sameCity`：**0 命中**。`BDNearbyBViewController` 只有 2 条：`viewDidAppear:`、`viewDidLayoutSubviews`，无 scroll、无同城。
3. canonical dylib 原始字符串 grep：`switchToSubpage:` **0**、`_disableScroll` **0**、`p_removeSameCityFromLocalIndexTab` **0**（`gestureRecognizerShouldBegin:` 在 Enhancer dylib 里是 1，见 §2）。
4. 原版运行日志 `~/workspace/bluedhush-work/orig-log/hooo` + `hooo.1`（23,901 行）grep `gestureRecognizerShouldBegin|setContentOffset|switchToSubpage|scrollToTabAtIndex|_disableScroll`：**0 命中**。注意：日志只覆盖 2026-12-02 两段运行时窗口，0 命中只能说“无运行时佐证”，不能单独证无；但结合上面源码 + 注册表两层 0 命中，结论是实的。

## 2. 原版证据 B：Enhancer 2.20.3 —— 禁了左滑，双保险，条件门控

### 2.1 登记：hook 表里有三条直接对着分页器

`enh-extract/enh-hooks.json`（文件头注明来源 `BluedEnhancer-2.20.3-arm64e.dylib`）：

| 行 | 类 | 方法 | replacement | orig slot |
|---|---|---|---|---|
| L2135 | `BDNearbyScrollView` | `gestureRecognizerShouldBegin:` | `0x72164` | `0x173720` |
| L2147 | `BDNearbyScrollView` | `setContentOffset:` | `0x722a0` | `0x173728` |
| L2159 | `BDNearbyScrollView` | `setContentOffset:animated:` | `0x72384` | `0x173730` |

登记本身是 D 档（仅登记，不证明行为）。行为是下面反汇编证实的（本次新做，capstone 反汇编 Enhancer dylib，分析产物 `enh-extract/swipe-inv-funcs.json`）。

### 2.2 行为①：手势层——自家 pan 手势直接返 NO

`gestureRecognizerShouldBegin:` replacement `0x72164–0x722a0`：

- 入参手势先与 `self.panGestureRecognizer` 比较（`0x721b0` 调 `panGestureRecognizer`，`0x721c0 cmp`，不等则走 orig）。
- 是自家 pan 手势时，再算条件（§2.4）。条件成立：`mov w21, #0`（`0x7220c`），**跳过 orig，直接返回 NO**；条件不成立：调 orig slot `0x173720`（`0x72214–0x72228`），返回 orig 的结果。
- 注意：没有读方向/速度/位移——不区分左滑右滑，拦的是整个分页器的 pan 手势。但分页器只负责横向分页（纵向滚动在里面两张表各自的 pan 手势上），所以实际效果就是横向切页被禁。

### 2.3 行为②：偏移层——`contentOffset.x` 钳回 0

`setContentOffset:`（`0x722a0–0x72384`）与 `setContentOffset:animated:`（`0x72384–0x72470`）同一写法：

- 同样先算条件（§2.4）。条件成立：`tst w23, #1; movi v0.2d, #0; fcsel d9, d0, d9, ne`（`0x7230c–0x72314` / `0x723f4–0x723fc`）——把 CGPoint 的 x 分量（d9 = 低位 double = x）置 0，y 分量不动，然后调 orig slot（`0x173728` / `0x173730`）把改过的 offset 交给系统。
- 条件不成立：原样调 orig。
- 这就是为什么 Enhancer 要同时钩手势和偏移：**只禁手势拦不住程序化切页**（`p_pageScrollToIndex:isForce:`、`scrollToTabAtIndex:` 这类直接调 `setContentOffset:animated:` 的路径不走手势识别）；偏移钳制是第二道锁。反过来只钳偏移不禁手势，手指拖动时也会被实时钳住，但手势识别本身还在跑。两道锁互相兜底。

### 2.4 门控条件：不是无条件禁，是四重条件同时成立才禁

三条 hook 共用同一条件链（辅助函数 `0x9d72c` / `0x9765c` / `0x9d43c` / `0x9d540`，键名全部用 `enh-extract/enh-objc.json` 解出）：

1. `0x9d72c(scrollView)`：沿响应链向上找最近的 `BDNearbyBViewController`（类名字符串 `enh-objc.json` L21923，地址 `0x15c620`）。找不到 → 不禁。
2. `0x9765c(BVC, "newNavigationView")`：取该 VC 的 `newNavigationView`（L22871，`0x15e720`）。取不到 → 不禁。
3. `0x9d43c(navView)`：读导航视图的 `configModel`（L22167，`0x15cec0`）与 `tabLabelModels`（L22171，`0x15cee0`），要求 `tabLabelModels.count >= 2`，再把 `tabLabelModels[1]`（第 2 个 tab 模型，即同城 tab）交给 `0x9d540` 检查。
4. `0x9d540(navView, tabModel1)`：要求 NSUserDefaults 两个开关之一为真——`HeIsFlipModeEnabled`（L20131，`0x156ae0`）或 `HeIsNoRegionTabEnabled`（L20135，`0x156b00`；"NoRegionTab"即“不要地区 tab”）；再要求 BVC 能找到、`tabLabelModels.count >= 2`、`tabLabelModels[1]` 就是传入的那个模型；最后 `tabModel1` 的某属性取反后为真（该属性键在 `0x172ee8` 槽位，**键名未解出**，不影响主结论）。
5. 以上全成立，`gestureRecognizerShouldBegin:` 才返 NO、`setContentOffset:` 才把 x 钳 0；任一不成立，全部原样透传 orig。

二进制侧印证（Enhancer dylib 原始字符串计数）：`HeIsFlipModeEnabled` ×1、`HeIsNoRegionTabEnabled` ×1、`BDNearbyBViewController` ×2、`newNavigationView` ×2、`tabLabelModels` ×2、`configModel` ×2、`gestureRecognizerShouldBegin:` ×1、`setContentOffset:` ×1。

### 2.5 同一套组合拳的其余部分：入口层也动了，但切页方法本身不拦

`enh-hooks.json` 里与同城入口相关的其余登记（行为同样是本次反汇编核实的）：

| 行 | 类 | 方法 | 行为（反汇编） |
|---|---|---|---|
| L1919 | `BDNearbyMakeFriendsController` | `switchToSubpage:`（repl `0x70b58`） | **不拦**：先无条件调 orig（slot `0x173690`），再跑两个事后处理辅助函数（`0x90a68`、`0x1cdf0`/`0x1d074`）。切页照常发生。 |
| L1931 | `BDTabSwitchView` | `pointInside:withEvent:`（repl `0x70c24`） | 读关联对象 + `superview.isHidden` + `frame` + `CGRectContainsPoint`：藏掉的 tab 收不到触摸（点原位置切不过去的来源之一）。 |
| L1943 | `BDTabSwitchView` | `moveSelectedIndicatorTo:animation:`（repl `0x70d90`） | 登记在案；本次未深挖行为。 |
| L1955 | `BDTabSwitchView` | `layoutSubviews` | 登记在案；本次未深挖行为。 |
| L1967 | `BDTabSwitchView` | `collectionView:didSelectItemAtIndexPath:`（repl `0x70ed4`） | 写关联对象（`objc_setAssociatedObject`），登记选中态。 |
| L1979 | `BDTabSwitchView` | `scrollToTabAtIndex:`（repl `0x70fe8`） | **10 秒节流**：10 秒内重复切 tab 时把 index 强制改回 0 再 tail-call orig；超过 10 秒才放行。不是禁切，是限频。 |
| L2759–2761 | `BDNearbyMakeFriendsSubPageController` | `scrollViewDidScroll:`（repl `0x75bd8`） | 附近子页表的滚动回调，有登记；本次未深挖行为。 |
| L3097 | `BDHomeViewController` | `scrollViewDidScroll:`（repl `0x78748`） | 首页滚动回调，有登记；本次未深挖行为。 |

**没有**的登记（grep 0 命中）：`scrollViewWillEndDragging:`、`scrollViewDidEndDecelerating:` 全表无；`_disableScroll` 全表无、Enhancer dylib 全文 0 命中、Hush dylib 全文 0 命中、原版日志 0 命中。

### 2.6 宿主自带但原版没用的方法：`p_removeSameCityFromLocalIndexTab`

`tables/objc_meta-7.50.3.txt` L54896：`BDNearbyBViewController p_removeSameCityFromLocalIndexTab v16@0:8`——宿主自己就有“把同城从本地 index tab 里去掉”的方法。但两个原版 dylib 里对它的字符串引用都是 0，两个 hook 表里都没有登记。**原版没用它**，它的真实行为未验证（可能只摘导航 tab，不摘分页容器）。

## 3. FLEX 新证据：分页器 owner / delegate 已经闭合

Arue 18:54 截图（`BDNearbyScrollView` 详情页 → UIScrollView 标签页 → 搜 delegate）：

- `delegate` = `<BDNearbyBViewController: 0x137cb4700>`，`_delegate` ivar 是同一个对象。
- `is_scrollViewDelegate` = `<ISUIScrollViewVitalityController: 0x14b023980>`——IS* 前缀，苹果内部对象（滚动视图活力/可见性追踪类），不是分页 delegate，不参与切页归属。
- 结合 18:45 截图：`BDNearbyScrollView` frame `(0,0,440,956)`，`contentSize {880,956}`，`contentOffset {0,0}`，最近的视图控制器 `BDNearbyBViewController`，subviews 只有 1 个内容容器 UIView，IVARS 只有 `BOOL _disableScroll = 0`，METHODS 只有 `onIn:`。

**结论：FLEX B1 的 delegate 归属已证实，就是 `BDNearbyBViewController`。** 这同时闭合了 `same-city-page-analysis.md` §7 的第 1 项（分页器 owner VC）和第 2 项（`BDDiscoveryViewController` 不是分页 delegate——它的 `scrollViewWillEndDragging:`（objc_meta L52745）只服务它自己的同城表；分页器的 delegate 是 BVC）。

### 3.1 真 delegate（BVC）的 scroll 方法全 inventory

`tables/objc_meta-7.50.3.txt` L54835–55226（BVC 类块，391 行）里与滚动相关的全部方法：

| 行 | 方法 | 备注 |
|---|---|---|
| L54883 | `p_navigationScrollToIndex:` | 程序化切导航 tab |
| L54884 | `p_pageScrollToIndex:isForce:` | 程序化切页（带 force） |
| L54972 | `scrollViewDidScroll:` | delegate 回调，有 |
| L54973 | `scrollViewDidEndDecelerating:` | delegate 回调，有 |
| L54997–54998 | `subViewControllerUpstairScroll:offsetY:` / `subViewControllerUpstairScrollDidResetNav:` | 子页上滑联动导航 |
| L55052–55055 | `scrollViewTopConstraint` / `scrollContainerWidth`（+ setter） | 容器宽属性 |
| L55073–55074 | `scrollView` / `setScrollView:` | 持有分页器的属性 |

**没有**：`scrollViewWillEndDragging:withVelocity:targetContentOffset:`、`scrollViewWillBeginDragging:`、`scrollViewDidEndScrollingAnimation:`——全块 grep 0 命中。所以：

- 之前 `same-city-page-analysis.md` §5 方案 C 设想的“在 `scrollViewWillEndDragging:` 里改 `targetContentOffset->x = 0`”落点是错类的——真 delegate 根本没实现这个方法，落点预钳制走不通；只能在 `scrollViewDidScroll:` / `scrollViewDidEndDecelerating:` 做事后纠正。
- Enhancer 在 BVC 上只钩了 4 条（`enh-hooks.json` L2171 viewWillAppear: / L2183 viewDidAppear: / L2195 viewDidLayoutSubviews / L2207 didClickNavigationItem:atIndex:），**没有动过 BVC 的任何一个 scroll delegate 方法**。它的分页锁全在 `BDNearbyScrollView` 本身的三条 hook 上。

## 4. 我们现状（Ai-TuTu main `1d031a9d`，2026-12-10 读）

- 藏同城入口的方式只有一种：**视图层 sweep 藏深圳标题**。`projects/bluedhush/BHRemoveSweep.m`：`BHSweepGatingKey` 把 `BDNewNavigationTitleView` 映射到 `no_nearby_ad`（L568）；`isNearbyNavTitle:` 要求 `frame.origin.x ∈ (40,120)` 且祖先链里有 `BDNewNavigationView`（L676–684，REV5 1.4）；命中且开关开时 `sub.hidden = YES`（L784–806）。REV15 §1.6 只探测数据层标题 setter（`setTitleArray:` / `setTitles:` / `p_setTitles:` / `updateTitles:` / `setNavTitles:`，L1150–1166），明确写着“不是去除”。
- 全仓 grep（`Tweak.xm` 919 行、`BHOverlay.m` 2476 行、`BHRemove.m` 403 行、`BHRemoveSweep.m` 1319 行、`BHRemoveDelegatePatch.m` 899 行）：`BDNearbyScrollView`、`gestureRecognizerShouldBegin`、`setContentOffset`、`contentOffset`（除 BHRemoveSweep 附近表 y 向复核外）、`_disableScroll` **全部 0 命中**。我们没有碰过分页器的手势和偏移。
- 所以左滑仍能进同城页是**预期结果，不是 bug**：页容器（x=440）还在、`contentSize` 宽 880 还在、手势和偏移都没人拦。入口藏了只解决“点进去”，没解决“滑进去”。

## 5. 结论

**Arue 的猜测，对 Enhancer 而言是，对 Hush 而言否；“直接去除”这个说法本身也不准确。**

- **是**：Enhancer 2.20.3 确实把身边页的左滑禁掉了——手势层 `gestureRecognizerShouldBegin:` 对自家 pan 手势返 NO（§2.2），偏移层 `setContentOffset:` / `:animated:` 把 x 钳回 0（§2.3），两道锁互相兜底；入口层 `BDTabSwitchView pointInside:` 让藏掉的 tab 收不到触摸、`scrollToTabAtIndex:` 做 10 秒限频。`switchToSubpage:` 本身不拦（先调 orig 再做事后处理）。
- **但不是“直接”无条件去除**：禁令是四重条件门控（§2.4）——响应链找到 `BDNearbyBViewController`、拿到 `newNavigationView`、`tabLabelModels` 不少于 2 页且第 2 个 tab 模型过检查、且 `HeIsFlipModeEnabled` 或 `HeIsNoRegionTabEnabled` 两个自家开关之一开着。任一不成立就全部透传 orig，左滑照常。
- **页本身没动**：Enhancer 没有删页、没有改 `contentSize`、没有调宿主自带的 `p_removeSameCityFromLocalIndexTab`、没有碰 `_disableScroll`。页还在层级里，只是进不去——按 `same-city-page-analysis.md` 的话说，是“门锁了”，不是“房拆了”。
- **老师原版 Hush 5.19.4 没有做这件事**：源码、注册表、字符串、运行日志四层都是 0 命中。如果 Arue 记忆里的“原版进不去同城”指的是老师原版，那份记忆对不上材料；对得上的是 Enhancer 的行为。
- **证据等级**：登记 = D 档（仅登记）；反汇编行为 = 本次指令级验证（§2.2–2.4 的地址与指令都已列出，可复核）；运行时佐证 = 原版日志里 0 命中（无）；FLEX delegate 归属 = 真机证实（Arue 18:54 截图）。

## 6. 跟进路线（按推荐度排，只给路线，不写代码）

### 路线 1（最推荐）：融 Enhancer 的双保险，挂我们自己的开关

- 做法：hook `BDNearbyScrollView gestureRecognizerShouldBegin:`（只判“是不是自家 pan 手势”，是且门控成立才返 NO，其余一律透传 orig）+ `setContentOffset:` / `setContentOffset:animated:`（只把 x 分量钳 0，y 分量与 animated 原样透传）。门控挂我们自己的 `BHSwitch`（复用 `no_nearby_ad` 或新 key，不照搬 Enhancer 的 `HeIs*` 开关名）。不碰 `_disableScroll`。
- 为什么排第一：原版已验证过的组合（手势 + 偏移双锁），且 BVC 归属已闭合（§3），门控条件里的 BVC/导航/tab 模型三项在我们这一侧都能取到；只动分页器本身，不动附近表，隔离性最好。
- 前置：先出探针确认门控条件在我们这一侧成立（BVC 响应链、导航 tab 模型页数、开关语义），再动手；按“先探后钩”的规矩，不直接上修法。
- 风险：与 Enhancer 一样，页还在层级里（FLEX/dump 仍能看见），是“进不去的页”不是“页没了”；若 Arue 要的是“页没了”，看路线 2。

### 路线 2：数据层摘页（方案 A 升级版，owner 已闭合）

- 做法：让分页器只剩 1 页——优先探针验证宿主自带 `BDNearbyBViewController p_removeSameCityFromLocalIndexTab`（objc_meta L54896）是否真把同城 tab 从模型摘掉；备选验证 `p_addChildViewControllers`（L54877）是否建页、`scrollContainerWidth`（L55054）是否定宽。验证通过再动手摘页。
- 为什么排第二：这是最干净的“页没了”，左滑自然无处可去，且 owner 已闭合、探针目标明确（之前方案 A 卡住的“owner 未知”已经不存在了）。
- 风险：`p_removeSameCityFromLocalIndexTab` 的行为完全未验证——可能只摘导航 tab 不摘分页容器（两个原版都没用过它，无对照）；建页若走 xib（`BDNearbyScrollView` 有 `awakeFromNib`），方法级 hook 可能拦不住。

### 路线 3：真 delegate 事后纠正（能用，但体感最差）

- 做法：利用已闭合的真 delegate `BDNearbyBViewController` 的 `scrollViewDidScroll:`（L54972）/ `scrollViewDidEndDecelerating:`（L54973），发现 `contentOffset.x > 0` 就弹回 0。
- 为什么排第三：BVC 没有 `scrollViewWillEndDragging:`，做不了落点预钳制，只能事后纠正，会有“闪进同城又弹回”的体感；且 Enhancer 没走这条路，无对照；还要小心别误伤附近表的纵向滚动回调（须先判 `scrollView` 是不是 `BDNearbyScrollView`）。
- 附：`_disableScroll` ivar（FLEX 显示 `BOOL _disableScroll = 0`）可作探针项——读它在切页时的变化、试写 1 看是否禁滑。但两个原版都没用过它，语义未验证，只宜探针、不宜首版直接用。

### 不推荐：只抄手势 NO 单点

- Enhancer 之所以补偏移钳制，就是因为只禁手势拦不住程序化切页（`p_pageScrollToIndex:isForce:`、`scrollToTabAtIndex:` 直接调 `setContentOffset:animated:`，不走手势识别）和惯性回弹。单抄一半会留口子；要抄就手势 + 偏移一起抄（路线 1）。

## 附：本次调查用到的证据清单

| 证据 | 位置 | 结论 |
|---|---|---|
| Enhancer hook 登记 | `enh-extract/enh-hooks.json` L1919 / L1931–1979 / L2135–2207 / L2759–2761 / L3097 | 三条分页器 hook + 入口层 6 条 + 2 条 scroll 回调 |
| Enhancer 反汇编 | `BluedEnhancer-2.20.3-arm64e.dylib`（1,578,096 B），分析产物 `enh-extract/swipe-inv-funcs.json`（本次新做） | 手势 NO + x 钳 0 + 四重门控，指令级 |
| 键名解码 | `enh-extract/enh-objc.json` L20131 / L20135 / L21923 / L22167 / L22171 / L22871 | `HeIsFlipModeEnabled` / `HeIsNoRegionTabEnabled` / `BDNearbyBViewController` / `configModel` / `tabLabelModels` / `newNavigationView` |
| Hush 源码 | `~/workspace/bluedhush-work/project/Modules/HushNearby.m` | 同城/左滑 0 命中 |
| Hush 注册表 | `~/workspace/bluedhush-work/hooks_final.json`（619 条） | ScrollView/同城 0 命中；BVC 仅 2 条生命周期 |
| 宿主方法表 | `tables/objc_meta-7.50.3.txt` L10111–10116（ScrollView 5 方法）、L54835–55226（BVC 391 行）、L54896（`p_removeSameCityFromLocalIndexTab`） | BVC 有 `scrollViewDidScroll:` / `scrollViewDidEndDecelerating:`，无 `scrollViewWillEndDragging:` |
| 原版运行日志 | `~/workspace/bluedhush-work/orig-log/hooo` + `hooo.1`（23,901 行） | 相关方法名 0 命中 |
| 同城页旧分析 | `same-city-page-analysis.md` §4–§5、§7 | 页 = 分页器第 2 页；方案 C 落点错类（本次纠正）；§7 第 1、2 项已由 FLEX 闭合 |
| FLEX 真机 | Arue 18:45 截图（ScrollView 详情）+ 18:54 截图（UIScrollView 标签页 delegate） | delegate = BVC（已闭合）；`_disableScroll = 0`；`contentSize {880,956}` |
| 我们现状 | Ai-TuTu main `1d031a9d`：`BHRemoveSweep.m` L568 / L676–684 / L784–806 / L1150–1166；`Tweak.xm`、`BHOverlay.m`、`BHRemove.m`、`BHRemoveDelegatePatch.m` | 只藏深圳标题 view；分页器 0 钩子 |
| 公开网 | GitHub code search `BDNearbyScrollView` 0 结果；web 搜索无 Blued 相关结果 | 无公开对照 |
