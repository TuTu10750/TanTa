# 任务书：同城页左滑门控探针（REV25）

Tag: `SAME-CITY-SWIPE-PROBE-20261210`
新 build tag: `074R25-20261210`
基线：Ai-TuTu main 当前 HEAD（Minis 分支时记录实际 HEAD；REV24 已合入 main，聊天闪修法 A1–A5 不动），base=`a7102a2`（REV22）不变
归档：三件套进 TanTa `bluedhush-exchange/builds/`（只叫 BluedHush，不带版本号）；结果文件 `bluedhush-exchange/results/task-same-city-swipe-probe.md` + `task-same-city-swipe-probe-build.log`，Minis 执行完立即推 GitHub

## §0 证据锚点（同城页左滑调查，只读对照，不靠猜）

1. **原版要分两个说，结论相反**（调查见 `same-city-swipe-investigation.md`，2026-12-10 18:47–19:00）：
   - 老师原版 Hush 5.19.4：源码（`HushNearby.m`）、注册表（`hooks_final.json` 619 条）、dylib 字符串、原版运行日志（23,901 行）四层对左滑/同城/手势/偏移全部 **0 命中**——它什么都没做。
   - 第三方原版 BluedEnhancer 2.20.3：做了，而且是**手势 + 偏移双保险**。Arue 印象里“原版进不去同城页”对得上 Enhancer，对不上 Hush。
2. **Enhancer 三条 hook**（`enh-extract/enh-hooks.json`，登记 D 档；行为是本次反汇编指令级验证，产物 `enh-extract/swipe-inv-funcs.json`）：
   - `BDNearbyScrollView gestureRecognizerShouldBegin:`（L2135，replacement `0x72164`）：入参手势先与自家 `panGestureRecognizer` 比较，是自家 pan 且门控成立时**跳过 orig、直接返 NO**；其余一律调 orig 透传。
   - `BDNearbyScrollView setContentOffset:`（L2147，replacement `0x722a0`）与 `setContentOffset:animated:`（L2159，replacement `0x72384`）：门控成立时把 CGPoint 的 **x 分量置 0、y 分量不动**，再调 orig；不成立原样透传。
   - 为什么要两道锁：只禁手势拦不住程序化切页（`p_pageScrollToIndex:isForce:`、`scrollToTabAtIndex:` 直接调 `setContentOffset:animated:`，不走手势识别）；只钳偏移不禁手势，手势识别本身还在跑。单抄一半会留口子。
3. **门控四重条件（§2.4，三条 hook 共用同一条件链，键名全部用 `enh-objc.json` 解出）**：
   - ① 沿响应链向上找到最近的 `BDNearbyBViewController`（L21923）；找不到 → 不禁。
   - ② 取该 VC 的 `newNavigationView`（L22871）；取不到 → 不禁。
   - ③ 读导航视图的 `configModel`（L22167）与 `tabLabelModels`（L22171），要求 `tabLabelModels.count >= 2`，再把 `tabLabelModels[1]`（第 2 个 tab 模型，即同城 tab）交给检查。
   - ④ NSUserDefaults 两个开关之一为真——`HeIsFlipModeEnabled`（L20131）或 `HeIsNoRegionTabEnabled`（L20135，“不要地区 tab”）；再要求 BVC 能找到、`tabLabelModels.count >= 2`、`tabLabelModels[1]` 就是传入的那个模型；最后 `tabModel1` 的某属性取反后为真（该属性键在 `0x172ee8` 槽位，**键名未解出**，不影响主结论）。
   - 以上全成立才禁；任一不成立，全部原样透传 orig。
4. **FLEX 已证实 delegate 归属（Arue 18:54 截图）**：`BDNearbyScrollView` 的 UIScrollView 标签页里 `delegate` = `<BDNearbyBViewController: 0x137cb4700>`，`_delegate` ivar 是同一个对象；`is_scrollViewDelegate` 是 `<ISUIScrollViewVitalityController>`（苹果内部对象，不参与切页）。结合 18:45 截图：frame `(0,0,440,956)`，contentSize `{880,956}`，最近的视图控制器 `BDNearbyBViewController`，subviews 只有 1 个内容容器 UIView，IVARS 只有 `BOOL _disableScroll = 0`，METHODS 只有 `onIn:`。
5. **真 delegate（BVC）的 scroll 方法清单**（076 表 L54835–55226）：有 `scrollViewDidScroll:`（L54972）、`scrollViewDidEndDecelerating:`（L54973）；**没有** `scrollViewWillEndDragging:`——事后纠正路线（路线 3）做不了落点预钳制，只能事后弹回。宿主自带 `p_removeSameCityFromLocalIndexTab`（L54896）两个原版都没用过，行为未验证，本轮不探它。
6. **我们现状（Ai-TuTu main `1d031a9d`）**：只在视图层 sweep 藏深圳标题（`BHRemoveSweep.m`），`BDNearbyScrollView` / `gestureRecognizerShouldBegin` / `setContentOffset` / `_disableScroll` 全仓 0 命中。左滑仍能进同城页是**预期结果，不是 bug**：页容器（x=440）还在、contentSize 宽 880 还在、手势和偏移都没人拦。
7. **原工程只作排错对照，不直接照抄**：Enhancer 的手法（手势返 NO + x 钳 0、门控四重条件）只作对照参考；跟进修法必须融进我们自己的插件结构和运行时补丁机制，挂我们自己的 `BHSwitch`（不照搬 `HeIs*` 开关名），按我们自己的运行时补丁机制重写。REV10 直接照抄致栈溢出闪退是教训，本轮是探针、修法一行不许进。

## §1 本轮范围（只探不修，聊天闪修法不动）

### S — 左滑门控条件探针（只读探针，核心）

S-1. 探针落点（全部只读：只记日志，不改返回值、不改参数、不写 ivar；每个采样点缺失记 `-1.0` / `nil` 哨兵，**绝不把哨兵算进任何求和**）：
  - S-1a `BDNearbyScrollView gestureRecognizerShouldBegin:`：每次调用时采样——入参手势是不是自家 `panGestureRecognizer`（是/否）、门控 ①–③ 是否成立（见 S-2）、`_disableScroll` 读值；**返回值一律取 orig 的原值返回**，不许返 NO。
  - S-1b `BDNearbyScrollView setContentOffset:` 与 `setContentOffset:animated:`：每次调用时采样 `contentOffset.x` / `y`（左滑过程中的实际取值序列，**只记不钳**）；原样调 orig，参数一个字节不改。
  - S-1c 入身边页时（`BDNearbyBViewController viewDidAppear:` 或首次采样时）采一次门控链全貌：响应链能否找到 BVC、能否取到 `newNavigationView`、`tabLabelModels.count`、第 2 个 tab 模型的身份（见 S-3）。
S-2. 门控逐项判定（对应 §0 第 3 条，逐项记 0/1，写进结果文件）：
  - `bvc=1/0`：沿响应链找到 `BDNearbyBViewController`；
  - `nav=1/0`：取到该 VC 的 `newNavigationView`；
  - `tabs=N`：`tabLabelModels.count`（取不到记 `-1`）；
  - `tab1=1/0`：`tabLabelModels[1]` 存在且就是同城 tab（见 S-3）；
  - `gate=1/0`：①–③ 全成立（④ 的开关语义是 Enhancer 自家开关，本轮不复刻、不判定，只记我们这一侧 `BHSwitch_no_nearby_ad` 的开关状态作对照）。
S-3. 第 2 个 tab 模型的身份确认：对 `tabLabelModels[1]` 依次试 `title` / `label` / `name` / `tabTitle`（`valueForKeyPath` 安全取，nil 即跳过），记第一个非空的字符串值；结果文件附试过的键清单与各键命中情况。若全部键都取不到，如实写“tab[1] 身份未确认 + 试过的键”，不许编造。
S-4. `_disableScroll` 只读变化：S-1a / S-1b 每次采样都记读值；身边页静止、左滑进行中、切到同城页后三段各取一段读值对照。**不许写 1、不许试写**，只读。
S-5. `contentOffset.x` 取值序列：S-1b 每次调用记一行；结果文件附左滑一次的完整 x 序列（从 0 到切页目标值，含中间值），并统计静止值、最大值、切页后稳定值。
S-6. 编码核对先于安装：S-1a / S-1b 的三个方法先核对 076 表编码（`BDNearbyScrollView` 类块 L10111–10116 起），再归一化比对安装；安装行逐条记 `installed=1/0` 与 enc，安装前附模拟复算 MATCH。**不许再出现 REV23 的 A1 式错误**：expect 必须归一化后比对。
S-7. 判定口径（写进结果文件）：门控 ①–③ 逐项写成立/不成立；若全成立，写“路线 1 门控在我侧成立，可进修法”；若任一不成立，逐项写哪一项不成立、取不到的原因（nil / count 不足 / 身份未确认），并写“路线 1 门控不成立，需改门控或换路线”；不许硬判成立。

### L — 顺手项

L-1. 结果文件 diff 行数必须与实测一致（REV23F1 验收 L-1 教训：行数统计有误）；每一条“已改/已修”附 diff 行号或二进制证据。
L-2. 探针代码与修法代码分离：本版只含探针文件与 tag 行；任何手势返 NO、x 钳 0、`_disableScroll` 写 1 的代码一行不许进本版，grep 命中即验收失败。

## §2 铁律

- 只探不修：不许改手势返回值、不许钳 contentOffset、不许写 `_disableScroll`、不许动 A1–A5 聊天闪修法、不许动 `+cellHeight`、不许合入 REV21 修法 `2b48400`、不许回滚、不许删文件。
- 同一方法只装一套钩子；写 replacement 前先核对编码（076 表 + 运行时复核 + 模拟复算）。
- 结果文件必须写明：TanTa 推送 commit、Ai-TuTu 提交（含分支与合并 commit）、实际基线 HEAD、每条安装确认、S-7 的逐项判定、S-3 的键命中清单、S-5 的 x 序列。
- **不许再写没发生的改动**：结果文件里每一条“已改/已修/已探”都必须有 diff 行号或日志行对应；验收会逐条核对。

## §3 沙箱验收（Minis 自验，写进结果文件）

1. 构建 EXIT=0，0 error；三件套大小与 SHA-256 全列；dylib 为 arm64 单架构。
2. 二进制字串：`074R25-20261210` 出现、`074R24-20261210` 为 0、`base=a7102a2` 出现；`BHProbeBundle` ≥20；六个页面球标签与 `BHSwitch_flex_debug` 在；`BHSwitch_no_scene_match` 为 0；A1–A5 安装标签在；`probe S1 gate` 与 `probe S1 offset` 各 1；**`gestureRecognizerShouldBegin` 的 replacement 里无 `mov w21, #0` 式返 NO 代码、无 x 钳 0 代码（grep 0 命中）**。
3. diff 范围：相对基线 HEAD 只动 S 涉及的探针文件与 tag 行；`BHFlex.m`、`BHSettings*`、面板文件、`BHRemove*.m`（除探针文件外）、`BHChatLiveFix.m` diff 为空。
4. 启动头字串为 `probe log boot build=074R25-20261210 base=a7102a2 injected=1`。

## §4 真机复测脚本（Arue 执行，Minis 不写代码）

1. 从当前 REV24 覆盖装，不卸 FLEXTest。装好先导日志，首行必须是 `probe log boot build=074R25-20261210 base=a7102a2 injected=1`，不是就停；安装块里 A1–A5 全是 installed=1，S-1a / S-1b 的 3 个探针也须 installed=1。
2. 身边：进身边页，等 3 秒；**从身边页向左滑 3 次**（每次滑完等 2 秒，看是否进了同城页——进了也别慌，本轮只探不修，滑回去继续），身边 dump×2。
3. 导出从启动开始的完整日志（不要 8 秒就导），重点是 `probe S1 gate` 与 `probe S1 offset` 行。
4. 测完重装干净 REV22；闪退回滚 REV22，REV22 有问题再回 REV17；禁装 REV19/18/16/14/12/10/9。
