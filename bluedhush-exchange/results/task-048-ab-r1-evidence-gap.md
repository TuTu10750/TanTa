# 048-AB-R1-EVIDENCE-GAP 增量证据报告（task_id=048 / task_revision=048-AB-R1-EVIDENCE-GAP；只读）
> 本轮不修改冻结基线 A/B/C/D（mapping.md 保持 47,971B / SHA `05fee3af…`），只产增量证据 + 建议更新清单。
> 基线核对：mapping 47,971B / `05fee3af55aaf2070b22279b227a4d033374db4128f25d1eff7b594073bca75e`（√）；冻结 02 10,244B / `e033a536…`（√）。

## 0) 原版分析对象身份与完整性（GPT 强制要求）
- 文件：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`
- 大小：2,826,832 字节
- SHA-256：`57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`
- 架构：Mach-O 64-bit arm64 dynamically linked shared library（DYLIB）
- 版本标识：5.19.4_1031-0011
- 定位方式：Mach-O 段表（LC_SEGMENT_64）解析 → 文件偏移/虚拟地址换算；字符串取 fileoff 直接定位。E1 反汇编/引用：见 §E1（本轮 xref 未闭合）。
- 单一来源声明：本报告所有原版证据均来自上述**同一文件同一 SHA**，未拼接其他版本/架构。

## E1 原版 UI 行 ↔ key 关联证据（静态）
- 方法：对 key 字符串（UTF-8）定位 fileoff→VA，再在 `__TEXT` 扫 adrp/add|ldr 到该 VA/其 CFString 对象的 xref。
- **结果：xref 未能建立**（对 `switch_anti_recall`/`switch_virtual_location`/`switch_regret_auto`/`switch_log_level` 均为 0；切换到 `__cfstring` 层扫描亦未能定位 cfstring 条目）。原因：原版 key 常量可能经非直接 adrp 路径（如 key 表/字典/索引间接、或 cfstring 段布局/段名与脚本假设不符），静态直接 xref 在当前沙盒工具链下**未能闭合**。
- 逐项结论（遵循“找不到即待证实，不推断”）：
  | 项 | 结论 | 缺失证据 | 对 R2 影响 |
  |---|---|---|---|
  | regret_auto ↔「后悔药·自动撤回」 | **待证实** | UI 行事件处理/配置读取对 switch_regret_auto 的直接引用链 | R2 不得绑定 regret_auto；该行仅装饰/待证实 |
  | longpress_nearby 双属（视奸 vs 入口与手势） | **待裁决** | 原版该行构造位置/所属父容器 | R2 禁自行取舍 |
  | B-7 chat_album 归属 | **待证实** | 原版该 UI 项所属组 | 见 §E2-B7 |
  | 去水印存图 vs watermark vs image_save_menu | **待证实** | 原版三项 UI 语义/是否重复 | R2 禁合并/删，保持三者分别待证实 |
- 说明：字符串存在（151 key 已提取）+顺序/命名相似仅作线索，**不构成运行时关联证明**（GPT 规则）。

## E2 原版 key ↔ UI 项目清单证据（决定性结论）
- 提取方法：正则扫原版 dylib 全文件 key 形态串（switch_/purify_/regret_/nearby_/longpress_/stalk_/ball_/qq_），得 **151 个 key 串**；覆盖=全文件字节，覆盖完整（对“存在”可正面判定）；对“不存在”仅在本次提取范围内言“未发现”。
- 与工程 136 key（HushSettingsRows.inc）比对：
  - **工程有、原版本次未见：仅 1 个 `float_ball`**（悬浮球主开关；可能原版用不同键名/运行时键，标未发现/待证实，**不判“原版不存在”**）。
  - **原版有、工程无（switch/purify）：仅 1 个 `switch_log_level`**（日志等级；工程用 switch_debug_log，二者原版均有）。
  - **其余 134 个工程 key 全部在原版 dylib 中找到** → **均为原版配置项（原版二进制正面证据）**。
- **决定性修正（推翻 CLOSE “原版无对应 key”结论）**：CLOSE 中列为“原版无对应→待证实”的 key（keep_alive/keep_alive_relaunch/force_push_group/push_takeover/past_entangle/watermark/chat_watermark/switch_lite/chat_button_style/debug_log/nearby_page_bg/msg_page_bg/nearby_chat/nearby_mark/nearby_mark_label_1~4/no_data_collect/rewrite_host/capture_ssl/anti_kick/scheduled_recall/exchange_peek/blacklist_jump/qq_home/auto_pick_photo/deleted_mark/flash_thumb 等）**在原版 dylib 中均存在** → 它们是**原版配置项**，只是**冻结 02（109 项）为不完整转录**（原版至少 135 配置项）。→ CLOSE 的“原版无对应 key/待证实”应改判为：**原版配置项存在（dylib 证），但其在 02 的 UI 位置未转录 → 待证实 UI 归属**（而非 key 不存在）。
- **结论：冻结 02 不是原版完整清单**（109<<135+）；“未匹配 30”绝大多数是“原版有 key、02 未列该 UI 项”，非“原版无 key”。

### E2 计数口径核正（B-1 “33”）
- 工程净化组行数 = **33**（当前工程 group 内 key 行数，**不是原版项目数**）。
- 原版 02 净化中心 = **36 项**（原版项目数，冻结 02）。
- 两数口径不同，不可互相替代；工程 136 key 分布见 CLOSE（净化33/其他4/界面16/附近18/防撤回13/隐私15/解锁11/风险1/定位10/相册11/偷看4）。
- 19 候选 / 30 未匹配口径：均属 `p1-key-mapping` 的 116 个工程 key（116=136−净化组已中文 20）；两者**互斥**（同一 key 不会同时是候选与未匹配）；**不含 float_ball/switch_log_level 这类“原版独有/工程未入表”项**；统一项目 ID = 工程 key 串。

### E2 “移动自某组”改写规则（GPT 要求）
- 当前工程 key 在某 group 只证明**当前工程位置**，不证明原版归属。“移动”需原版 UI 证据；**无证据者改写为「目标归属待证实，禁止移动」**（R2 不得按当前 group 自行移动）。

### E2-B7 chat_album
- 当前归属：工程「相册」组（switch_chat_album，已中文“聊天相册/聊天相册（展览馆入口）”? 以 inc 为准）。
- 原版目标归属：**待证实**（switch_chat_album 在原版 dylib 存在；但冻结 02 未明确其原版所在组）。
- 关联证据：key 原版存在（dylib 正面）√；原版 UI 位置 ✗（02 缺）。
- 未决原因：缺原版 UI 组归属证据。
- R2 允许：在当前相册组显示（现状）；R2 禁止：据此判定为原版归属、禁止据此移动或改写原版语义。

## E3 原版搜索入口证据
- 原版 dylib 搜索相关类引用：`UISearchController`(6)、`UISearchBar`(10)、`UISearchResultsUpdating`(1)、`searchBar`(13)、`filteredArrayUsingPredicate`(1)、`UISearchBarDelegate`（协议）；另有 `BDNearbyMapSearchController/BDNearbyMapSearchSignal`（**宿主身边地图搜索，非插件设置面板搜索**）。
- 结论：**原版 dylib 存在 UISearchController/UISearchBar 引用 → 原版具备搜索实现基础**；但**插件设置面板的搜索入口是否显示、显示条件、匹配范围、结果点击/返回行为** 静态未能定位（同 E1 xref 受阻）→ **待证实（须原版插件真机验证）**。
- 两维度区分（D-2 要求）：
  - 维度1 原版要求的搜索行为：dylib 有搜索类引用（存在性√）；具体入口/范围/点击/返回 → 待真机证实。
  - 维度2 当前工程是否具备基础：代码有 UISearchController+过滤逻辑（√存在）；实机层 -52 未见搜索框（✗未证实可用）。
  - **不得**因工程无搜索入口就把原版搜索语义标待证实；**不得**因原版有搜索类引用就把工程搜索验收判通过。

## 建议更新清单（供审查方裁决；本轮不改 A/B/C/D）
1. **CLOSE “原版无对应 key→待证实”项**：改判“原版配置项存在（dylib 证）+ 02 未转录 UI 位置 → 待证实 UI 归属”。
2. **冻结 02 标注为“部分转录（109 项 < 原版 135+ 配置项）”**，不宜再作原版完整清单。
3. **switch_log_level** 补入（工程缺）→ 表 C 日志等级 SelectorRow 关联 switch_log_level（非仅 debug_log）。
4. **float_ball** 标“原版本次未发现，待证实（可能键名异）”，不判不存在。
5. **“移动”结论**：无原版 UI 证据者改“目标归属待证实，禁止移动”。
6. **B-1 “33”** 明确为“工程净化组行数(key数)”，非原版项目数。
7. **E1 四项**（regret_auto/longpress_nearby/chat_album/去水印）保持待证实，附缺失证据与 R2 禁做。
8. **E3** 搜索：原版存在性√，行为待真机；工程入口实机未证实。

## 硬判定（执行口径）
- 本轮完成规定范围证据核对；**仍有影响 R2 的待证实项**：E1 四项（regret_auto 关联/longpress_nearby/chat_album/去水印）、候选19、未匹配30（现改判“原版有 key、02 未转录 UI 位置”）、02 不完整、搜索入口实机/范围。
- **→ R1 不得最终冻结、R2 不得启动。** 待证实项已记缺失证据与对 R2 禁做动作。
- 只读声明：未改代码/inc/控制器/hook、未增删 key、未编译/产包/推 builds；未修改 mapping 冻结基线；-47/-52 冻结；不启 049/051/C/E/R2。