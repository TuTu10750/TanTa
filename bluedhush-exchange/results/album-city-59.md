# EXP59 结果（tag 076ALBUMCITY59，自连编译）
Arue 真机 EXP58：真点上一次主页确认；大部分有动态没点成功；自动翻页要在痒了么文字处提醒“无新人-自动翻页”等（非全局弹窗）；确认翻页不重复；同城挂一段时间才消失（FLEX: BDNearbyBViewController 标题 BDNewNavigationTitleView 内上海按钮）。
根因：①like success=3 全 att0/page0；unconfirmed=17 多 att1/page1 抓到动态、响应200，回查却写死 uidStr+page0 得 found=0 iliked=-1——点上了被误报未确认。dynHint 全程 -1 无区分。②pagefill 状态只进日志，副文案无。③同城 remove n=1..15 反复摘仍挂；按钮在导航标题视图不在 VC.view 子树；宿主 p_initData 读 +[BDABTestManager ABTest_SameCityMoveToDiscoveryExperiment]，真才建页时 p_removeSameCityFromLocalIndexTab（类表 39893 行 B16@0:8，disasm 实证）。
实现：①回查用成功抓取同一 att 的 id 对象+page，日志 v59 like verify att/page；确认标准不变（响应200/0+同 feed iliked=1）。②痒了么副文案：无新人-自动翻页/自动翻页中/补到新人/第N次/等待新候选（带 done/limit），非弹窗。③AB 强制真（开关 no_samecity_ad 门控）让宿主建页自摘；隐藏扫描扩 navigationItem.titleView+navigationBar，BDNewNavigationTitleView 第二按钮隐藏兜底。不回巡检。
编译 make package ARCHS=arm64 MODULESFLAGS= FINALPACKAGE=1 -j2 EXIT=0。
三件套 deb 683302 sha256 39b8875b.. / dylib 756536 sha256 fca9326d.. / plist 76。tag59=7 tag58=0。
待真机：有动态大多点赞成功提醒且主页已赞、翻页时痒了么副文案显示无新人-自动翻页、同城首屏不挂且交友/虚拟定位条/痒了么正常、不重复、手点赞不闪。
