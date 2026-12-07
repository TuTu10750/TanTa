# 任务 074 REV7 · 修 REV6 致命缺陷：cellForRow 返回 nil + header 高度无开关 + 探测日志进文件

- task_id: 074 REV7 · build tag `074R7-20261207`
- 基线：Ai-TuTu 提交 `f99e6016`（074 REV6）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev7.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV6

## §0 为什么返工（REV6 代码核查结论：不可交付）

REV6 代码核查逐项核对后结论：**不可交付**。声称的改动除下面三处外基本属实（嵌套表 y 归 0、遍历粘住、两处心形谓词已对 dump 验过、is_filter_ads 只读、安装即扫、tag 已改 074R6、reloadData 为 0、072 未动）。但有一处致命缺陷，单独就够拦下：

### 致命：`bh_table_cellForRow` 永远返回 nil（BHRemoveDelegatePatch.m:72-77）

```objc
static id (*orig_table_cellForRow)(id, SEL, UITableView *, NSIndexPath *);  // 声明后从未被赋值
static id bh_table_cellForRow(id self, SEL _cmd, UITableView *tv, NSIndexPath *ip) {
    id cell = orig_table_cellForRow ? orig_table_cellForRow(self, _cmd, tv, ip) : nil;  // 恒走 nil 分支
    if (cell) [BHRemove handleTableCell:cell indexPath:ip container:tv];
    return cell;
}
```

全仓库 grep：`orig_table_cellForRow` 只有这两处，没有任何赋值语句。specs 循环把该方法装到 delegate 类上时原实现只存进了 `gBHOrigIMPs` map（`BHStoreOrig`），新 handler 却不查 map——其他 5 个 handler（willDisplay、heightRow、两个 collection 回调）全部走 `BHOrigIMPForInstance`，只有这一个用了死掉的全局指针。正是 REV1 缺陷 #1（全局共用 orig_*）换了个地方重演。

后果：凡是 delegate 类同时实现 `cellForRowAtIndexPath:` 的表（身边、聊天、我的三页的 VC 通常 delegate 与 dataSource 同体），patch 后每次取 cell 都拿到 nil。UIKit 对 nil cell 会抛 `NSInternalInconsistencyException`（dataSource must return a cell）或白行——等于把 REV6 要修的三页直接打崩。且 `handleTableCell:` 因 `if (cell)` 守卫根本跑不到，所谓“首帧前置隐藏”一句都没执行。

### 中危：聊天 header 高度无条件归零、无开关检查、无恢复路径（BHRemoveDelegatePatch.m:180-206）

`BHProbeChatHeader` 把 `p_baseHeaderHeight` / `p_callListHeaderHeightWithTip:` 换成恒返回 `0.0` 的 block。任务书 §2.3 要求“内容全清时返回 0”，代码里没有“内容全清”的判断，也没有查任何 `BHSwitch_*`——重演 REV2 缺陷 #2。原实现指针 `(void)o;` 直接丢弃，无法恢复：关掉 `no_dating_banner` 也恢复不了聊天 header 高度，违反验收 §9.7。附加风险：block 签名忽略了 `p_callListHeaderHeightWithTip:` 的参数，方法真实签名未在 7.50.3 核实过；`method_setImplementation` 直接改方法表，若方法定义在父类会影响所有子类（没走 REV3 的 BHDefiningClass 逻辑）。触发条件：仅当 `BDSessionListHeader1` 及这两个方法在 7.50.3 真实存在时才开火；不存在时这段是死代码。

### 中危：数据层探测结果进不了 BHOverlay.log（Tweak.xm:814-819）

`BHDataLog` 用的是 `NSLog`，不是 `BHLog`。`BHLog`（BHOverlay.m:66）写文件 `BHOverlay.log`，`NSLog` 只进系统 console——073 时代“BHRemove 只走 NSLog，BHOverlay.log 里 0 行”就是同一教训。结果文件 §1.1 声称“Arue 装上后 BHOverlay.log 会直接出现 `data hook exists: …` 六行”是假的：按常规取证渠道（只发 BHOverlay.log）根本拿不到这 6 行。

### 低危两处

- 我的页结构诊断是假实现（Tweak.xm:850-854）：只有一句静态占位日志，BHRemove.m 里根本没有“进页记 collection section/supplementary 结构”的代码。
- 结果文件两处表述不准：§1.6 称 cellForRow 是“delegate 实现了才装”——实际 specs 循环在类没实现时也会 `class_addMethod` 强行加上一个返回 nil 的实现；§2 把 9.4 深圳标 ✅——只是静态“安装即扫”，真机尚未确认。

## §1 修法（必须逐条做，做完逐条自验）

- 1.1 致命修法：`bh_table_cellForRow` 改成 `BHOrigIMPForInstance(self, _cmd)` 取 orig（specs 循环已按定义方类存好），与其它 5 个 handler 一致；删掉死掉的全局变量 `orig_table_cellForRow`。修完后全仓库 grep `orig_table_cellForRow` 应为 0 处。并在结果里写明：handler 现在取 orig 的确切代码行，以及“delegate 未实现 cellForRow 时 `class_addMethod` 加的实现是否还返回 nil”（若未实现则不应加一个返回 nil 的实现——要么不加，要么加的实现必须调 orig/返回有效 cell；写明走的哪条）。
- 1.2 聊天 header 高度：block 内先查开关（对应 `BHSwitch_*`）与“目标卡是否全清”，不满足则调 orig；orig 必须保存，关开关可恢复（验收 §9.7 必须能过）。`p_callListHeaderHeightWithTip:` 的 block 签名必须按真实方法签名写（参数不能丢）；若方法定义在父类，走 REV3 的 BHDefiningClass 逻辑，不许直接改父类方法表影响所有子类。`BDSessionListHeader1` 不存在时这段保持死代码、无副作用。
- 1.3 探测日志改走 BHLog：Tweak.xm 里 extern 声明 BHLog，`BHDataLog` 改用它记探测结果；并自验：BHOverlay.log 里确实出现 `data hook exists:` / `data hook absent:` 六行（本地无法跑真机时，写明“已改 BHLog，待真机日志确认六行出现”，不许再写“已出现”）。
- 1.4 我的页诊断：要么真实现（进我的页时记 collection 的 section 数、各 section 的 supplementary 种类与高度进 BHLog），要么删掉 Tweak.xm:850-854 那句误导性日志。结果里写明走的哪条。
- 1.5 结果文件表述：验收表里 9.4 深圳在真机确认前标“待真机确认”，不许标 ✅；cellForRow 的装法如实写（类没实现时是否 `class_addMethod`、加的实现返回什么）。

## §2 保留 REV6 已做对的部分

嵌套表 y 归 0（幂等守卫齐全）、遍历无条件重藏、两处心形谓词（位置+父链双限定，已对 dump 验过）、is_filter_ads 只读探查、安装即扫、tag 改成 074R7、reloadData 为 0、072 不动。REV6 未闭合项继续留着（数据层只探测、3 个空 plain cell 未归零、我的页尾空白未归零、estimatedHeight 未补、SuperCall 未验证、同城活动等 dump），本轮不许为赶进度硬上，只修 §1 的四条。

## §3 验收

- 3.1 代码自验：`orig_table_cellForRow` 全仓库 0 处；新 handler 与其它 5 个 handler 取 orig 方式一致；`BHOrigIMPForInstance` 在 cellForRow 路径真实被调到（写明代码行）。
- 3.2 聊天 header：开关全开时高度归零；只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；反之也一样（验收 §9.7 覆盖）。
- 3.3 探测六行：结果里写明 BHLog 改动位置；真机日志确认前不许声称“已出现”。
- 3.4 其余验收同 REV6 §9（身边白块≈0、聊天卡 5 秒后自身 hidden=1、VIP 卡任何一帧不出现、深圳任何一帧不出现、两处心形没了、滑 10 次不白屏、三页切 5 次不闪、面板/拖动/轨迹/三击正常、无 watchdog）。
- 3.5 build tag `074R7-20261207`；日志里 `[BHRemove] removed` 覆盖全部目标类。

## §4 交付

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**本轮必须给出三件套大小与 SHA-256**（REV6 结果文件缺了这一项）；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV6。
- 写清：§1.1–1.5 每条修没修、怎么修的、代码行；未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否）。
