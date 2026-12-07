# 任务 074 REV8 · 修 REV7 假修：header 的 orig 没存 + 我的页诊断只跑一次 + 旧 tag 文案

- task_id: 074 REV8 · build tag `074R8-20261207`
- 基线：Ai-TuTu 提交 `7ff9f18f`（074 REV7）
- 结果文件：TanTa `bluedhush-exchange/results/task-074-datasource-remove-ads-rev8.md`
- 编译：沙箱（Altare sg-sgp04，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`），不走 GitHub Actions；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV7

## §0 为什么返工（REV7 代码核查结论：不可交付）

REV7 代码核查：REV6 的致命 nil-cell 确实修好了（`orig_table_cellForRow` 全仓库 0 处，handler 走 `BHOrigIMPForInstance`，未实现时跳过不补），§1.3 探测改走 BHLog、§1.4 我的页真诊断的代码也在，禁令全过。但 REV7 的头号修法 §1.2 是**假修**：

### 中危偏高：聊天 header 的 orig 从未保存，开关与内容判定全是死代码（BHRemoveDelegatePatch.m:243–267）

`BHProbeChatHeader` 里 `IMP cur = method_getImplementation(m)` 取到原实现后，只拿它做 `cur == specs[i].imp` 去重，**没有 `BHStoreOrig(defCls, sel, cur)`**。`BHStoreOrig` 在该文件只出现在 L58（定义）、L153（addMissing 存 NULL）、L167（BHPatchClass），探 header 的函数里 0 次。于是：

- `bh_chatHeaderHeight` / `bh_chatHeaderHeightWithTip` 里的 `BHOrigIMPForInstance(self, _cmd)` 恒返回 NULL；
- 开关关掉时走 `return o ? orig(...) : 0.0` → **0.0**，header 恢复不了——验收 §3.2/§9.7（关 `no_dating_banner` 即恢复）过不了；
- 开关开着、内容没清时也走同一分支 → **0.0**，宿主 header 里哪怕有非广告内容也被压掉；
- `BHChatHeaderContentEmpty()` 的遍历结果变得无关紧要——所有路径都返回 0.0。

即 REV6 缺陷 #2（无条件归零、无开关、无恢复）换了件衣服原样保留，只是把恒 0 block 换成了带死代码的函数。触发条件：仅当 `BDSessionListHeader1` 及这两个方法在 7.50.3 真实存在时才开火；不存在时整段是死代码、无影响。

### 中危：我的页诊断只在启动后 7 秒跑一次，基本等不到用户切页（Tweak.xm:828–859）

诊断本身是真的，但它嵌在 `%ctor` 的 1.0 秒 `dispatch_after` 里再套一个 6.0 秒 `dispatch_after`——**只在 dylib 加载后约 7 秒执行一次**。App 启动落在身边页，7 秒时用户几乎不可能已经切到我的页，大概率只记一行 `mine probe: no mine collection found`，然后永远不再跑。注释写“等用户真的切到我的页”是假的——定时器不会等用户。

### 低危：三处安装日志行还写着 074R6

- `BHRemove.m:101`：`installed (074R6: per-row switch mask + dirty purge + non-consuming scroll)`
- `BHRemoveSweep.m:111`：`sweep installed (074R6: didAddSubview throttled 0.5s + activate + install-now)`
- `BHRemoveDelegatePatch.m:284`：`delegate patch installed (074R6)`

只有 `kBHBuildTag` 改成了 074R7。纯日志文案，不影响功能，但这是连续第三轮出现旧 tag 文案（REV5 留 074R3、REV7 留 074R6），下次查日志会误判版本。

### 低危：`p_updateHeaderHeight` 从探测里悄悄掉了

REV6 还逐条记它 exists/absent，REV7 的 specs 只有 `p_baseHeaderHeight` 与 `p_callListHeaderHeightWithTip:`，它既不探测也不记日志。REV6 时它本来也没被 patch，只是少了一条存在性信息。

## §1 修法（必须逐条做，做完逐条自验）

- 1.1 头号修法（一行）：在 `BHProbeChatHeader` 里算出 `defCls` 后、替换实现之前加一行 `BHStoreOrig(defCls, sel, cur);`，与 `BHPatchClass` 的 L167 同款。修完后自验：`BHStoreOrig` 在 `BHProbeChatHeader` 函数体内出现；`BHOrigIMPForInstance` 在两个高度 handler 里能查到 orig（写明代码行）；开关关掉时 handler 走 orig 分支（不是 0.0），开关开着且内容未清时也走 orig 分支，只有“开关开着 + 内容全清”才返回 0.0。结果里逐条写清这三条分支分别走哪。
- 1.2 我的页诊断触发时机：改成在我的页进页时触发（例如 hook 我的页 VC 的 `viewDidAppear:`，或在 sweep 首次看到 `BDMine*` collection 时跑一次），或至少每 N 秒重试直到命中一次。另：判定要求 collection 的 subviews 里已有 `BDMine*` cell，cell 未加载时也会漏判——放宽判定（容器类名或祖先链含 `BDMine*` 即可，不要求已有 cell 子视图）。结果里写明触发方式与判定放宽了什么。
- 1.3 三处旧文案统一改成 074R8，或改成读 `kBHBuildTag`（二选一，写明走的哪条）。修完后全仓库 grep `074R6` 应为 0 处（`kBHBuildTag` 的历史值除外——若还有别处写死旧 tag，一并改掉并列出）。
- 1.4 `p_updateHeaderHeight`：要么加回探测日志（exists/absent 各记一行），要么在结果里写明“本轮不再探测”（二选一，写明走的哪条）。

## §2 保留 REV7 已做对的部分

致命 nil-cell 已修（handler 走 `BHOrigIMPForInstance`、未实现跳过不补）、探测改走 BHLog、我的页真诊断代码、嵌套表 y 归 0、遍历无条件重藏、两处心形谓词（位置+父链双限定）、is_filter_ads 只读、安装即扫、tag 改成 074R8、reloadData 为 0、072 不动。REV7 未闭合项继续留着（数据层只探测、3 个空 plain cell 未归零、我的页尾空白未归零、estimatedHeight 未补、SuperCall 未验证、同城活动等 dump），本轮不许为赶进度硬上，只修 §1 的四条。

## §3 验收

- 3.1 代码自验：`BHStoreOrig` 在 `BHProbeChatHeader` 内出现；`BHOrigIMPForInstance` 在两个高度 handler 里能查到 orig；三条分支（开关关 / 开关开+内容未清 / 开关开+内容全清）分别走 orig / orig / 0.0（写明代码行）。
- 3.2 聊天 header：开关全开且内容全清时高度归零；只关 `no_dating_banner` 重进页面（不重启 App）聊天 header 高度恢复；开关开着但内容未清时 header 高度正常（不压掉非广告内容）。
- 3.3 我的页诊断：切到我的页后 `BHOverlay.log` 里出现 `mine probe: collection=…` 行（不是 `no mine collection found`）；启动 7 秒内未切页时也不只记一行就停。
- 3.4 全仓库 grep `074R6` 为 0 处（历史 tag 值除外并列出）；`p_updateHeaderHeight` 有探测日志或结果里写明不再探测。
- 3.5 其余验收同 REV7 §3（身边白块≈0、聊天卡 5 秒后自身 hidden=1、VIP 卡任何一帧不出现、深圳任何一帧不出现、两处心形没了、滑 10 次不白屏、三页切 5 次不闪、面板/拖动/轨迹/三击正常、无 watchdog）。
- 3.6 build tag `074R8-20261207`；日志里 `[BHRemove] removed` 覆盖全部目标类。

## §4 交付

- Ai-TuTu 提交号、各文件行数与 SHA-256 前 12、Tweak.xm 变化说明、Makefile 变化。
- 三件套大小与 SHA-256；BUILD-LOG 成功行（写明构建时间与提交时间的先后关系）。**必须给出三件套大小与 SHA-256**；三件套归档 TanTa `bluedhush-exchange/builds/` 覆盖 REV7。
- 写清：§1.1–1.4 每条修没修、怎么修的、代码行；未闭合项清单（如实写；同城活动子视图写明等 dump；SuperCall 写明出现与否）。
