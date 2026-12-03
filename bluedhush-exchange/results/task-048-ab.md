# 048-AB 面板架构实施记录（task_id=048 / task_revision=048-AB / build=-52）

## 第0步 备份与 SHA（完成）
- 工程非 git（沙盒文件）。完整备份 `proj-48AB.tar.gz`：80586 字节，SHA-256 `e9afca343a3cbd36b2233ce605484525ecbbe869f6c084e91d0bba6fbeac37d6`；已推 `bluedhush-exchange/project-sync/proj-48AB.tar.gz`，推送后重算 SHA 一致；解压验证 29 文件、关键文件（HushSettingsPanel.m / Modules/HushAntiRecall.m）在。
- 关键文件 SHA（改前）：HushSettingsRows.inc `9b689dc19e2f558ac3e1b746db13f525ac1f7067aaff9f682f1dac40fe5efb6b`；HushAntiRecall.m `05b0b583…`；HushAntiRecallSnapshot.m `54a877a0…`；Tweak.x `a07f4205…`；-51 dylib `fd97266a…`。
- 恢复命令：`tar xzf /root/bluedhush-exchange/bluedhush-exchange/project-sync/proj-48AB.tar.gz -C <目标目录>`（解出 BluedHush/）；恢复后核对 HushSettingsRows.inc SHA 应回 `9b689dc1…`。
- **改动白名单**：仅 `HushSettingsPanel.m`（含新增子面板类）。实施未越界。

## A 主面板 9 组入口（已实现）
- `buildModel` 改为 9 组（顺序与 048-S 一致）：净化中心/聊天增强/隐私与特权/定位与追踪/自动化与筛选/视奸与访问/照片与相册/入口与手势/风控与设备；每组 item = `__group__<idx>` NavigationRow，标题=组名、副标题=「原副标题 · 已开 x/y」（计数实时算）。
- 组内容映射：原 10 组近似并入 9 组（净化→净化中心；防撤回/闪照+界面/其他→聊天增强；隐私/反检测+解锁→隐私与特权；定位/追踪→定位与追踪；附近→自动化与筛选；偷看/访客→视奸与访问；相册→照片与相册；其他→入口与手势；风险/检测→风控与设备）。**注：组内容为近似映射，非逐项与原版对齐（待逐项核对，048-S 06 已知项）。**
- 搜索框：工程已有完整实现（UISearchController + `hushApplySearchQuery` 过滤 + `searching`），复用；主面板搜索过滤 9 组入口（title/subtitle/key）。**已具备输入+过滤行为（复用现有，非新造）。** 搜索结果点击导航暂未处理（标未证实/待定）。
- 布局视觉参数：沿用工程现有风格（行高/图标/间距），无截图证据参数未定死（048-S 未确认项）。

## B 子面板 / 行类型 / 导航（骨架实现）
- 新增 `HushSubpanelController`（UITableViewController，同文件）：initWithTitle:groups:；viewDidLoad 按 groups 过滤 kHushRows 建 items；cellForRow=HushSwitchCell(showSwitch:YES, on=HushConfig)，onToggle→switchChanged（复用 HushConfig 读写 + 激活门禁 + 互斥，**未新增业务消费者**）；didSelectRow 仅打日志（不执行业务、不显示成功态）。
- 导航：主面板 didSelectRow 命中 `__group__`→若在 navController 则 push，否则 present 包 UINavigationController；返回按钮+系统手势由 nav 提供。
- **行类型**：本轮子面板所有行仍以 **SwitchRow** 渲染（保留原工程结构）。ActionRow/SelectorRow/InfoRow **未区分实现**——因工程配置键(switch_*)基本对应开关语义，原版操作/数值/信息行多为无 key 的 UI 行(名单/检测/选址/日志等)，缺「key↔行类型」充分证据，按铁规则"无证据不猜、保留原结构或标记待实现" **标记为待实现**，未静默猜测。

## 约束遵守
- 约束1 数据不变：**HushSettingsRows.inc SHA 未变（9b689dc1…）**；136 行 (group,key)/顺序/66 标题全不变；UI 分组用 buildModel 内独立映射 `gHushGroupMap`，未改 inc。
- 约束2 无虚假业务：子面板点击仅日志，不执行备份/还原/转换/定位；开关只读写 HushConfig。
- 约束3 入口复用：底栏长按/悬浮球/宿主深链仍 present 同一 HushSettingsPanel（主面板），未各自建栈（未改其调用）。
- 约束4 UI 状态不混业务：gHushGroupMap 为 static 文件级 UI 映射，非 HushConfig 业务键；未新增业务配置 key。
- 不改 AntiRecall/-47：**三文件零 diff（已证）**；未实现 P2/051/049；不接功能消费者。

## diff 审计
- 仅 `HushSettingsPanel.m` 变化（275→374 行）；HushSettingsRows.inc/AntiRecall.m/Snapshot.m/Tweak.x 与改前 SHA/备份一致（零 diff）。

## 试包（-52，仅静态检查 + 真机验收候选，未通过 Arue 真机前非验收版）
- deb：`com.hush.bluedhush_5.19.4-52_iphoneos-arm64.deb` 105900 字节，SHA-256 `530e90c9243fe4ec48ca5f2edc63d83f2e4c92408233253a641911ffc3783eb4`。
- dylib 439792 字节 SHA `a0b612f337039f698229013655e89b95aa0758d3053955a7cdd32e3e863d022e`；plist 305。已推 builds/（只留此试包）。
- 编入验证：HushSubpanelController、__group__、9 组名（净化中心/聊天增强/风控与设备…）、消息防撤回 均在 dylib。

## 未完成 / 待核（诚实）
1. **行类型区分未实现**：ActionRow/SelectorRow/InfoRow 仍渲染为开关（待独立 key/行类型映射+证据）。
2. **二级页/弹层容器未搭**：名单页、设备检测面板、选址面板容器、相册管理、备份/还原/转换操作页——本轮未建（B 的二级部分待后续）。
3. 组内容为近似映射，未逐项对齐原版 9 组（048-S 06 未证实项）。
4. 搜索：复用现有、过滤 9 组；搜索结果导航未接；原版搜索范围未证实。
5. 真机回归（九组进出/二级页/返回/入口兼容）待 Arue 验收。
6. 048 结案五项未全达（本轮仅第1项部分+第3项部分）。