# 同城分页真机分析：层级已钉死，之前藏错了目标

- 证据：BHViewDump-20261209-225209 / 225242 / 225256.txt、BHFlexTest-caef5259.log、BHOverlay-3f0022a6.log、4 张 FLEX 点选截图（均在 `~/workspace/user/files/`）
- 任务书：不写；修法：不开。只给定去除方案的依据。
- 结论先行：**同城页的可见内容根本不在 `BDDiscoverySubCollectionView` 里，而在它兄弟节点的 `UITableView` 里**。之前“藏 collectionView”藏错了目标，所以页还在、左滑照进。**同城页 = `BDNearbyScrollView` 横向分页的第 2 页**，数据源极可能是 `BDDiscoveryViewController`（表内方法全对得上）。推荐走数据层摘页（方案 A），但分页器 owner 与建页方法在表里找不到，必须先补一个 FLEX 只读探针再定 hook 点；过渡可用方案 C（钳制 + 掏空）。

---

## §1 三份 dump 定性：哪份在同城页上

| dump | 时间 | 当前页 | 判定依据 |
|---|---|---|---|
| 225209（1826 行） | 22:52:09 | **附近列表页（第 1 页）** | 导航容器内空 UIView 在 x=+440（L1724）；同城表几乎是空的，footer 在 y=157、无 banner（见 §4） |
| 225242（2384 行） | 22:52:42 | **同城页（第 2 页）** | 导航容器内空 UIView 在 x=-440（L2281）；同城表完整加载，footer 在 y=7937.6、有 banner |
| 225256（2384 行） | 22:52:56 | **同城页（第 2 页）** | 与 225242 **逐字节相同**（`cmp` 无差异），同一状态重复抓 |

当前页判定标记：导航栏容器（`UIView @0,0`，225209 L1722 / 225242 L2280）内有一个**无子视图的空 `UIView`**，它在第 1 页时位于 x=+440（225209 L1724），在第 2 页时位于 x=-440（225242 L2281）。导航栏本身（`BDNewNavigationView`，225209 L1725 / 225242 L2283，均为 ind=20、x=0）**不跟着滑**，所以“交友”标题两页都看得见——截图 1–3 同城页顶上仍是“交友”与此一致。

三份 dump 的导航栏标题：`BDNewNavigationTitleView @9,0`（交友）hidden=0；`@69,0`（深圳）hidden=1（我们插件藏的）。同城页没有独立的导航入口，切页只靠左滑。

---

## §2 同城页完整层级（225242 为准，行号为原文行号）

```
UITransitionView …（L3）
└─ … UILayoutContainerView / UINavigationTransitionView …
   └─ UIView @0,0（L11，tab 根视图）
      └─ BDNearbyScrollView @0,0（L19，横向分页滚动视图）
         └─ UIView @0,0（L20，分页内容容器）
            ├─ UIView @0,0（L21，第 1 页：附近列表）
            │   └─ UITableView（附近表）
            │       ├─ BDNearbyHeaderView @0,0（L1554，440×277，白块本体）
            │       └─ … 附近用户 cell（BDNearbyGridView 等）
            └─ UIView @440,0 hidden=0（L1678，第 2 页：同城页容器）
                ├─ UITableView @0,0 hidden=0（L1679，同城页主表）── 可见内容全在这里
                │   ├─ MJRefreshChinaHeader @0,42（L2192）
                │   ├─ UIView @0,0（L2197）
                │   │   └─ BDDynamicADTopView @0,0 hidden=0（L2198，三张卡片横幅）
                │   │       ├─ UIImageView @15,115 + UIButton @15,115（L2205/L2217，同城活动）
                │   │       ├─ UIImageView @225,115 + UIButton @225,115（L2199/L2219，附近群聊）
                │   │       ├─ UIImageView @330,115 + UIButton @330,115（L2202/L2221，主题）
                │   │       ├─ UIView @25,152.7（2 个 UILabel，卡片副文案）
                │   │       ├─ UILabel @25,125 / @235,125 / @230,190 / @340,127 / @340,154
                │   │       └─ BDMarqueeView @31,158.7（L2226，跑马灯）
                │   ├─ UIView @0,229（L2248）
                │   │   └─ BDNewPartSliderView @0,0 hidden=0（L2249，同城动态栏）
                │   │       ├─ UIImageView @15,9.7（L2250，108×35“同城动态”标题图）
                │   │       ├─ UIButton @320,0（综合下拉）
                │   │       └─ UILabel @382,18（“综合”）
                │   ├─ BDDynamicImageCell @0,283 hidden=0（L1848，动态行）
                │   ├─ BDDynamicImageCell @0,768.6 hidden=0（L1680，动态行）
                │   ├─ BDDynamicVideoCell @0,283 hidden=1（L2013，未展开的视频行）
                │   └─ MJRefreshChinaFooter @0,7937.6（L2188，表内容高约 7937.6）
                ├─ Blued.BDDiscoverySubCollectionView @0,0 hidden=1（L2261）── 藏错的目标
                │   ├─ MJRefreshChinaFooter @0,0 hidden=1（L2262）
                │   └─ MJRefreshChinaHeader @0,-67（L2266）
                └─ UIButton @380,813 hidden=0（L2275，蓝色 + 发布按钮）
```

关键点：

- **可见内容三段**：`BDDynamicADTopView`（卡片横幅，表内 y=0–229）→ `BDNewPartSliderView`（同城动态栏，y=229–283）→ `BDDynamicImageCell / BDDynamicVideoCell` 动态行（y=283 起）。
- **每张卡 = 背景 `UIImageView` + 同原点 `UIButton`**：同城活动 `@15,115`、附近群聊 `@225,115`、主题 `@330,115`。三张卡都在 `BDDynamicADTopView` 内。
- **`BDDiscoverySubCollectionView` 只是第 2 页容器里的一个兄弟节点**，hidden=1、内容为空（footer 在 y=0 且 hidden=1），与可见内容无父子关系。藏它对页面可见性零影响。
- 同城表的数据源极可能是 **`BDDiscoveryViewController`**：表内方法与同城表逐项对应——`tableView:numberOfRowsInSection:`（objc_meta L52761）、`tableView:cellForRowAtIndexPath:`、`tableView:heightForRowAtIndexPath:`、`p_updateAdvertisementBannerWithCompletion:`（刷 `BDDynamicADTopView` 横幅）、`loadDynamicIfNeed` / `p_fetchDynamicWithCompletion:`（拉动态列表）、`insertExtraDynamic`。但“数据源 = 该 VC”尚未经运行时验证（见 §7）。

---

## §3 FLEX 点选四目标：逐项对上 dump

FLEX 报告的 frame 是视图在其父视图坐标系下的 frame，与 dump 的 `@x,y` 原点逐项一致（dump 不含尺寸，尺寸来自 FLEX）：

| # | FLEX 点选 | dump 对应 | 是什么 |
|---|---|---|---|
| 1 | `UIImageView {(15, 9.66667), (108, 35)}` | 225242 L2250 `UIImageView @15.0,9.7`，父级 `BDNewPartSliderView`（L2249） | **同城动态栏的标题图**（108×35 的图片，不是文字 UILabel）。截图 1 橙框正好框住“同城动态”四字 |
| 2 | `UIButton {(15, 115), (200, 96)}` | 225242 L2217 `UIButton @15.0,115.0`，父级 `BDDynamicADTopView`（L2198） | **同城活动卡片按钮**（200×96）。截图 2 绿框 + 红框框住同城活动内白卡（绳艺娃娃 DIY / 12 月 13 日） |
| 3 | `UIButton {(225, 115), (95, 95.6667)}` | 225242 L2219 `UIButton @225.0,115.0`，父级 `BDDynamicADTopView` | **附近群聊卡片按钮**（95×95.67）。截图 3 框住附近群聊卡（深圳青旅休闲吧） |
| 4 | `BDNearbyHeaderView {(0, 0), (440, 277)}` | 225209 / 225242 L1554 `BDNearbyHeaderView @0.0,0.0`，第 1 页附近表内 | **附近列表页表头**（440×277）。截图 4 附近页，见 §6 |

FLEX 点选本身无日志留存（`BHFlexTest-caef5259.log` 15:12:20–22:53:20 内无 select 记录，尾部只有 22:53:19–20 的 i18n replaced=28 行）；四次点选的唯一证据就是截图工具栏下方的类名 + frame 文字。

---

## §4 分页机制与“只藏 collectionView 为什么没用”

**切页机制**：`BDNearbyScrollView`（`UIScrollView` 子类，objc_meta L10111–10116）横向分页，内容容器（L20）内两页固定位于 x=0（附近）与 x=440（同城），`contentSize` 宽 2 页；当前页由 `contentOffset.x` 决定（0 / 440）。导航栏不跟滑。没有用到 `UIPageViewController`（表内唯一的 `*PageViewController` 是 `BDVipPayPageViewController`，与此处无关）。

**为什么只藏 `BDDiscoverySubCollectionView` 位置没收回**，三条各自独立、都成立：

1. **藏错了视图**：可见内容在兄弟节点 `UITableView` 里（§2），collectionView 藏不藏页面都照常显示。
2. **分页容器没动**：`UIView @440,0`（L1678）hidden=0，仍在分页序列里；`BDNearbyScrollView` 的 `contentSize` 仍是 2 页宽，左滑照样进第 2 页。
3. **内容是懒加载的**：225209（附近页当前）同城表几乎是空的——footer 在 y=157、无 `BDDynamicADTopView`、slider 在 y=103；225242（切到同城页后）才完整加载——footer 到 y=7937.6、banner 出现、slider 移到 y=229。数据在切页出现时才拉（`loadIfNeed` / `loadDynamicIfNeed` / `p_fetchDynamicWithCompletion:`）。所以“藏 collectionView”连“页没加载时藏住”都做不到，一切页数据就全出来了。

073/074 的教训在此重演：视图层只藏、位置没收回，白块/入口留存。

---

## §5 去除方案选项

### 方案 A（推荐方向）：数据层摘掉该页

- **做法**：让分页器只有 1 页——第 2 页容器不建，或 `contentSize` 宽只剩 440。页不存在，左滑无处可去，位置彻底收回。
- **hook 点（待定，未闭合）**：表内**找不到**分页器 owner 与建页方法——没有 `BDNearbyViewController` 类；`BDNearbyScrollView` 本身只有 5 个方法（`dealloc` / `awakeFromNib` / `hitTest:withEvent:` / `gestureRecognizerShouldBegin:` / `onIn:`，L10112–10116），无建页、`setContentSize:`、`setPagingEnabled:`；`BDDiscoveryViewController` 倒是有分页相关方法（`scrollViewWillEndDragging:withVelocity:targetContentOffset:` L52745、`scrollViewDidEndDecelerating:` L52741、`scrollStop`、`didScrollToIndex:`），但它是数据源兼分页 delegate 还是仅同城表 VC，表里无法区分。
- **风险**：hook 点未定就动手，等于再猜一次；建页若走 xib（`BDNearbyScrollView` / `BDDynamicADTopView` / `BDNewPartSliderView` 都有 `awakeFromNib`），方法级 hook 可能根本拦不住。
- **对附近页的影响**：理论上零——第 1 页不动；但若分页器与附近表共用 delegate，误伤会连附近滑动一起断，需隔离验证。
- **验证**：dump 里 `BDNearbyScrollView` 内容容器只剩 1 个子页、左滑 5 次不进页、附近列表上下滑与下拉刷新正常、旋转/重进 5 次不复发。
- **前置**：必须先做 §7 的 FLEX 只读探针，钉死 owner VC 与建页方法再动手。

### 方案 B：藏容器 + 把分页宽度收回

- **做法**：藏第 2 页容器 `UIView @440,0`（L1678）并把 `BDNearbyScrollView.contentSize.width` 置为 440（只剩 1 页）。
- **hook 点**：容器是裸 `UIView`、无类名，只能以“`BDNearbyScrollView` 的子视图中 `frame.origin.x == 440`”定位，脆弱；`contentSize` 是 UIKit `UIScrollView` 的属性，表内无宿主方法可 hook，只能在布局后直接改值或 hook `UIScrollView setContentSize:` 再按实例过滤——后者是全局 hook，风险高。
- **风险**：宿主随时可能重算 `contentSize`（`scrollViewDidScroll:` / `scrollStop` / 旋转 / 下拉刷新 / 切页回弹），一重算页就回来；导航容器内那个 ±440 空 UIView（L1724/L2281）若不同步，导航状态可能错乱。
- **对附近页的影响**：小——只动外层 scroll view 的 contentSize，不动附近表本身；但 `contentSize` 被重算后可能出现“划一下闪出空白页再弹回”。
- **验证**：同 A，另加下拉刷新 5 次 + 旋转 1 次后复查 `contentSize` 仍为 440。

### 方案 C（过渡）：钳制切页 + 掏空同城表内容

- **做法**：`BDDiscoveryViewController scrollViewWillEndDragging:withVelocity:targetContentOffset:`（L52745，签名含 `N^{CGPoint}` inout 指针，须透传改写 `targetContentOffset->x = 0`）把落点钳回第 1 页；同时 `tableView:numberOfRowsInSection:`（L52761）返 0 掏空动态行、`p_updateAdvertisementBannerWithCompletion:` 不执行（横幅不出）。
- **hook 点**：全部在表内存在。注意 `scrollViewWillEndDragging:` 是 `UIScrollViewDelegate` 通用回调，同城表自己滑动时也会触发，**必须先判 `scrollView` 是不是 `BDNearbyScrollView`** 再钳制，否则会把同城表上下滑也锁死。
- **风险**：页还在层级里（FLEX/dump 仍能看见），是“进不去的空页”不是“页没了”；delegate 身份未 100% 证实（`BDDiscoveryViewController` 的 scroll 方法也可能只服务它自己的表）；横幅 `setData:isLong:`（`BDDynamicADTopView`，L57238）若另有调用方，横幅仍可能冒出来。
- **对附近页的影响**：中——钳制逻辑若过滤不严，会干扰附近表的滚动回调；须隔离验证。
- **验证**：左滑 5 次均弹回附近页；同城表行数 0、横幅不出现；附近表上下滑、下拉刷新、点选 cell 均正常。

### 方案 D（最弱，不推荐）：拦手势

- **做法**：`BDNearbyScrollView gestureRecognizerShouldBegin:`（L10115）对左滑直接返 NO，禁掉分页手势。
- **风险**：只拦入口不除页，FLEX/dump 里页还在；手势识别是嵌套滚动协调的一部分，返 NO 可能连带影响附近表的横向手势；换个入口（例如以后导航加了同城按钮）就绕过。
- **验证**：左滑不进页即可，但这只是“门锁了”，不是“房拆了”。

**推荐**：A 为目标，**先探针后动手**（§7）；若 Arue 要先看到效果，C 可作过渡，但须写明“页还在、只是进不去”，不能当作 A 的完成态。B 的 `contentSize` 会被宿主重算，D 只是锁门，两者都不作首选。

---

## §6 第四张截图顶部淡黄色空区是什么

- **不是 FLEX 选中高亮**：图 1–3 的 FLEX 点选只画**描边**（橙/绿/红框），框内无填充；图 4 顶部是一片**实填的淡黄色**，与描边完全不同画法。
- **是 `BDNearbyHeaderView` 自身的底色**：黄色区几何位置与 header 帧完全重合——屏宽 440，纵向从导航栏底（约 103pt）起、高 277pt，正好是 FLEX 选中的 `BDNearbyHeaderView {(0, 0), (440, 277)}` 在屏上的位置。我们插件藏掉了 header 里面的内容子视图（卡片行等），但 header 视图本身还在、底色还在，于是 277pt 的淡黄底空在那里。
- **白块在这三份 dump 里仍是 277，未变**：`BHOverlay-3f0022a6.log` 22:52:34–38 六次 `headerH=277.0 state=safe(277) nested.y=0.0 contentSize={440, 67.0}`（L1724–1725、L1737–1739、L1751–1753）；`BDNearbyHeaderView @0,0`（两份 dump L1554）。所谓“白块”实为淡黄底，颜色以截图为准、dump 不记录 `backgroundColor`。
- 残留不确定：FLEX 选中描边的具体实现未在沙箱核对（本机无 `/root/flex-src`），但“描边 vs 实填”的区分直接来自四张截图本身的画法对比，结论不依赖源码。

---

## §7 修法前还缺的证据

1. **分页器 owner VC 与建页方法（方案 A 的关键）**：`BDNearbyScrollView` 的 `delegate` 是谁、父 VC 是哪一个类、第二页容器由哪个方法创建并加入。取法：FLEX 里点选 `BDNearbyScrollView` 后看对象详情（delegate 属性、所属 VC）；或 FLEX Globals / 视图层级树里找持有该 scroll view 的 VC 类名。表内无 `BDNearbyViewController`，不要猜。
2. **`BDDiscoveryViewController` 的双重身份验证**：它既是同城表数据源，又是分页 delegate 吗？取法：FLEX 对象检查里核对 `BDNearbyScrollView.delegate` 的类；或运行时看 `scrollViewWillEndDragging:` 被调时 `scrollView` 参数是不是 `BDNearbyScrollView`。
3. **建页是否走 xib**：`BDNearbyScrollView` / `BDDynamicADTopView` / `BDNewPartSliderView` 都有 `awakeFromNib`，若页由 xib 拼出，方法级 hook 拦不住建页，方案 A 要换手段。
4. **同城表 `tableView:numberOfRowsInSection:` 返 0 的副作用（方案 C 用）**：空表时 `BDDynamicADTopView` 是否还由 `p_updateAdvertisementBannerWithCompletion:` 刷出来、空页切入时有无闪白，需真机看一次。
5. **内容区尺寸口径**：dump 不含视图尺寸（只有原点），横幅高 229、卡片 200×96 / 95×95.67 均来自 FLEX 点选；若修法要改 frame，需以 FLEX 实测尺寸为准，不要用 dump 反推。

---

## 附：同城页类名清单

| 角色 | 类名 | 位置 / 备注 |
|---|---|---|
| 横向分页器 | `BDNearbyScrollView` | L19；内容容器两页 x=0 / x=440 |
| 第 2 页容器 | `UIView`（裸类） | L1678，`@440,0` hidden=0 |
| 同城主表 | `UITableView` | L1679；内容高 7937.6（加载后）/ 157（未加载） |
| 三卡横幅 | `BDDynamicADTopView` | L2198；卡片按钮 @15,115 / @225,115 / @330,115 |
| 同城动态栏 | `BDNewPartSliderView` | L2249；标题图 `UIImageView @15,9.7`（108×35） |
| 动态行 | `BDDynamicImageCell` / `BDDynamicVideoCell` | L1848 / L1680 / L2013 |
| 疑似数据源 VC | `BDDiscoveryViewController` | 表内方法全对得上，待运行时验证 |
| 藏错的目标 | `Blued.BDDiscoverySubCollectionView` | L2261，hidden=1、空内容，与可见内容无关 |
| 附近表头（白块） | `BDNearbyHeaderView` | L1554，440×277，淡黄底 |
