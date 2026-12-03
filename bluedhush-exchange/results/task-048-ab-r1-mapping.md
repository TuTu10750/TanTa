# 048-AB-R1 映射设计（task_id=048 / task_revision=048-AB-R1；只读设计）

> 基准冻结：048-S 02 子面板清单 = results/048S-panel-architecture/02-subpanel-inventory.md，10244 字节，SHA-256 `e033a5364ec76535f45b4b89172bb729cdfb41b6144ec0cd374a6978473ebb22`（已核对一致，R1 期间不变）。
> 模型纠正采纳：配置型行(key 驱动) 与 UI 型行(独立 UI 行定义驱动) 分离；UI 型行可无 key（空值语义见三种状态）；不为凑表臆造原版行为，证据不足标「待证实」。

## 第0步 备份文件数更正（报告准确性修正，不重新备份）
- 原 048-AB 记录：备份解压 29 文件。
- 更正后实际：**普通文件 39**（`tar tzf proj-48AB.tar.gz | grep -v '/$' | wc -l` = 39）。
- 原因：原统计有误；核验依据：备份解压目录普通文件数 39；对应备份 proj-48AB.tar.gz，SHA-256 `e9afca343a3cbd36b2233ce605484525ecbbe869f6c084e91d0bba6fbeac37d6`（已核验）。
- 备份状态：已完成，不重新备份；本项仅报告更正，不改备份内容。

## 表A：主面板映射（九组入口）
| # | 原版入口(docs) | 原版副标题/计数 | 工程当前(048-AB) | 目标入口 | 导航目标 | 搜索过滤 | 证据 |
|---|---|---|---|---|---|---|---|
|1|净化中心|广告/界面/入口/网络拦截·35/36|__group__0(净化，计数实时)|NavigationRow→净化中心子面板|HushSubpanelController(净化)|组名/副标题+子面板项|docs 主面板表;02组1|
|2|聊天增强|消息/已读/发送/备份·13/16|__group__1(防撤回/闪照+界面/其他)|NavigationRow→聊天增强|HushSubpanel(防撤回/闪照,界面/其他)|同上|docs;02组2|
|3|隐私与特权|看别人的/解限制/标记名单·19/26|__group__2(隐私/反检测+解锁)|NavigationRow→隐私与特权|HushSubpanel(隐私/反检测,解锁)|同上|docs;02组3|
|4|定位与追踪|虚拟定位/追踪/地图·4/7|__group__3(定位/追踪)|NavigationRow→定位与追踪|HushSubpanel(定位/追踪)|同上|docs;02组4|
|5|自动化与筛选|批量访问/列表筛选/访客分析·5/5|__group__4(附近)|NavigationRow→自动化与筛选|HushSubpanel(附近)|同上|docs;02组5|
|6|视奸与访问|视奸名单/访问记录·4/4|__group__5(偷看/访客)|NavigationRow→视奸与访问|HushSubpanel(偷看/访客)|同上|docs;02组6|
|7|照片与相册|保存归档/Eric/迁移·5/5|__group__6(相册)|NavigationRow→照片与相册|HushSubpanel(相册)|同上|docs;02组7|
|8|入口与手势|悬浮球/底栏长按·1/3|__group__7(其他)|NavigationRow→入口与手势|HushSubpanel(其他)|同上|docs;02组8|
|9|风控与设备|设备指纹/检测绕过/诊断·6/7|__group__8(风险/检测)|NavigationRow→风控与设备|HushSubpanel(风险/检测)|同上|docs;02组9|
- 目标入口均为 NavigationRow（showSwitch:NO），导航目标=对应子面板（HushSubpanelController），与 048-S 03 一致。
- 搜索：工程现有 UISearchController 过滤 title/subtitle/key；主面板仅 9 组 → 搜索匹配组名/副标题（已实现）；搜索结果点击导航**未接**（表D 处理）。
- 组内容为「原 10 组近似并入 9 组」——**近似映射，逐项对齐见表B；未映射的工程行在表B 标原因。**## 表B：子面板内容映射（基准=冻结 048-S 02，逐项）
> 列：所属面板 | 原版内容(02/docs) | 工程当前对应 | 目标类型 | 目标标题 | 说明/附件 | 顺序 | 证据
> 「工程当前对应=无配置行」的项目为原版 UI 行、无业务 key → 独立 UI 行（见表C）。

### B-1 净化中心（02 组1，36 开关，分 4 段）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|净化中心|净化总开关|purify_master(已中文)|SwitchRow|净化总开关|说明“只开关本大类”|广告位1|02组1|
|净化中心|广告位其余9：开屏广告与启动图/动态流广告/身边列表广告/来访页广告/全局横幅/身边页悬浮层/地图找人引导弹窗/我的页广告/动画广告位|工程净化组对应 key(部分已中文/部分 TODO)|SwitchRow|同名/待补|—|2-10|02组1|
|净化中心|界面元素14：安全提示条/推广红点提示/模糊标签/会话列表通话入口/会话顶部卡片/敏感内容优化/隐藏呼唤界面/隐藏紫色卡片/欢迎奖励弹窗/详情页关注卡片/聊天大表情静止/移除大表情发送栏/敏感照片免提醒/擦肩而过提示|工程对应 key(部分已中文/部分 TODO)|SwitchRow|同名/待补|—|11-24|02组1|
|净化中心|入口与Tab7：直播/服务入口/隐藏发现Tab/隐藏直播Tab/隐藏直播内容/我的页整体净化/我的页VIP版块/设置页精简|工程对应 key(purify_live_entry等)|SwitchRow|同名/部分候选|—|25-31|02组1|
|净化中心|网络拦截5：拦截语音房请求/拦截直播请求/拦截呼叫请求/拦截事件上报/拦截广告SDK加载|工程对应 key|SwitchRow|同名|—|32-36|02组1|

### B-2 聊天增强（02 组2，16开关+2数值+2历史转换+3备份=23行）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|聊天增强|消息处理9开关：消息防撤回/消息补拉/发送卡住自愈/去除截屏限制/关闭对话爱心/闪照转照片/闪文转普通消息/闪照免广告/显示具体时间|switch_anti_recall/msg_heal/stuck_send_heal/screenshot/chat_heart_off/flash_photo/flash_text/flash_ad_skip/msg_timestamp(均已中文)|SwitchRow|同名|说明按 docs|1-9|02组2|
|聊天增强|历史闪照转照片 / 历史闪文转普通消息|**无配置 key（UI 行）**|ActionRow|历史闪照转照片/…|按钮「转换」;导航=转换操作确认UI（不执行业务）|10-11|02组2;表C|
|聊天增强|悄悄查看 / 悄悄看全部|switch_read_receipt/secret_view_all(已中文)|SwitchRow|同名|—|12-13|02组2|
|聊天增强|发送增强5开关：快捷短语/自动选中最近照片/自动勾选闪照/后悔药/后悔药·自动撤回|switch_quick_phrase/auto_select_photo/auto_select_burn(候选)/regret_auto|SwitchRow|同名/候选保持原值|—|14-18|02组2|
|聊天增强|自动选图数量|**无独立配置 key（数值 UI 行）**|SelectorRow|自动选图数量|当前值「1张」;选择器容器=1/2/3 选项;不写持久化(本轮)|19|02组2;表C|
|聊天增强|已读后延迟秒数|regret_auto_read_delay(已填标题)|SelectorRow|已读后延迟秒数|当前值「设置」;选择器=秒数;不写持久化|20|02组2;表C|
|聊天增强|记录备份3操作：备份聊天记录/还原聊天记录/管理备份|**无配置 key（UI 行）**|ActionRow|备份聊天记录/还原/管理备份|按钮「备份/还原/查看」;仅入口，不执行业务|21-23|02组2;表C|### B-3 隐私与特权（02 组3）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|隐私与特权|资料透视10开关(显示对方属性/身边列表显示个性签名/伪装客户端版本/身边列表显示隐私相册/身边页默认距离/距离时间保密解锁/关注粉丝数解锁/聊天页资料行/聊天页相册+备注/相册数量标记)|对应 key;version_spoof↔spoof_lite **冲突保持原值**|SwitchRow|同名;冲突项冻结|—|1-10|02组3|
|隐私与特权|相册授权快捷菜单|switch_album_grant|SwitchRow|相册授权快捷菜单|—|11|02组3|
|隐私与特权|限制解放9开关(解锁隐私相册/去水印存图/本地VIP/拉黑访问解锁/真实认证/换照限制解锁/免交换直看/跳过License/解锁查看所有访客记录)+卡片样式(一屏一人)|对应 key;去水印存图↔watermark/image_save_menu 争用保持原值|SwitchRow|同名|—|12-21|02组3|
|隐私与特权|编辑默认评价词|**无配置 key（UI 行）**|ActionRow|编辑默认评价词|按钮「编辑」;弹编辑框(仅UI)|22|02组3;表C|
|隐私与特权|已激活|**无配置 key（信息行）**|InfoRow|已激活·到期…|信息「查看」;不可拨动|23|02组3;表C|
|隐私与特权|账号标记5开关(注销用户标记/风险用户标记/聊天状态标记/卡片资料情报/别想玩消失)|对应 key(部分);deleted_mark 候选|SwitchRow|同名/候选原值|—|24-28|02组3|
|隐私与特权|查看风险用户名单 / 查看已注销用户|**无配置 key（UI 行）**|ActionRow|查看风险/已注销名单|按钮「打开」;打开名单页(仅UI)|29-30|02组3;表C|

### B-4 定位与追踪（02 组4）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|定位与追踪|虚拟定位|switch_virtual_location|SelectorRow(开关+长按选址)|虚拟定位|点=开关;长按=选址面板容器(仅UI;功能依赖051)|1|02组4;03|
|定位与追踪|真实位置混淆|switch_real_location_mask(候选)|SwitchRow|真实位置混淆|候选原值|2|02组4|
|定位与追踪|追踪4开关(位置追踪/物理追踪/快速定位/fold精确坐标)|switch_track/physical_track/track_instant(候选)/fold_coord|SwitchRow|同名|—|3-6|02组4|
|定位与追踪|地图找人头像清晰|switch_map_avatar_clear|SwitchRow|地图找人头像清晰|—|7|02组4|
|定位与追踪|地图找人头像缓存清理|**无配置 key（UI 行）**|ActionRow|地图头像缓存清理|按钮「清理」;仅确认UI|8|02组4;表C|
|定位与追踪|已激活|**无配置 key（信息行）**|InfoRow|已激活·到期…|信息「查看」|9|02组4;表C|
|定位与追踪|选址面板内：位置模拟 / 海拔模拟|switch_location_sim/altitude_sim|SwitchRow(选址面板容器内)|位置模拟/海拔模拟|属选址面板容器(仅UI;功能依赖051)|选址1-2|02组4;03|

### B-5 自动化与筛选（02 组5）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|自动化与筛选|寻找目标|switch_auto_visit(候选)|SwitchRow(入口,点开始才批量)|寻找目标|候选原值;不含开始按钮则标待核|1|02组5|
|自动化与筛选|寻找目标设置/跳过名单管理/跳过显示方式|**无配置 key（UI 行）**|ActionRow|…设置/管理/切换|仅打开设置/管理页(UI)|2-4|02组5;表C|
|自动化与筛选|跳过名单|switch_skip_list|SwitchRow|跳过名单|—|5|02组5|
|自动化与筛选|翻牌子 / 在线列表按距离排序|switch_fanpai/online_distance_sort|SwitchRow|同名|—|6-7|02组5|
|自动化与筛选|筛选规则设置|**无配置 key（UI 行）**|ActionRow|筛选规则设置|打开规则页(UI)|8|02组5;表C|
|自动化与筛选|抓特务|switch_spy_detect|SwitchRow|抓特务|—|9|02组5|
|自动化与筛选|可疑名单|**无配置 key（UI 行）**|ActionRow|可疑名单|打开名单页(UI)|10|02组5;表C|

### B-6 视奸与访问（02 组6）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|视奸与访问|视奸模式 / 资料页头像长按|switch_stalk/avatar_long_press|SwitchRow|同名|—|1-2|02组6|
|视奸与访问|昵称颜色/视奸列表/导出视奸数据/导入视奸数据|**无配置 key（UI 行）**|ActionRow|…选择/打开/导出/导入|染色选择/名单页/导出导入(UI;不执行业务)|3-6|02组6;表C|
|视奸与访问|非会员也能删访问记录 / 看过划线|switch_visit_clear/viewed_strike|SwitchRow|同名|—|7-8|02组6|

### B-7 照片与相册（02 组7）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|照片与相册|普通照片入库/展览馆入口/聊天页照片墙球|工程 key(chat_gallery_ball 已填;展览馆入口=chat_gallery 候选)|SwitchRow|同名/候选原值|—|1-3|02组7|
|照片与相册|归并末归属照片/导出相册/导入相册/管理相册备份|**无配置 key（UI 行）**|ActionRow|…执行/导出/导入/管理|仅打开相册管理页(UI)|4-7|02组7;表C|
|照片与相册|自动导入 Eric 大佬插件的闪照|switch_legacy_auto_import|SwitchRow|自动导入 Eric 闪照|—|8|02组7|
|照片与相册|导入/清理 Eric 闪照|**无配置 key（UI 行）**|ActionRow|导入/清理 Eric|仅入口(UI)|9-10|02组7;表C|
|照片与相册|发布时核对已选张数|**无配置 key（可能诊断开关）**|SwitchRow(待核实)|发布核对张数|待证实(是否配置键)|11|02组7|

### B-8 入口与手势（02 组8）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|入口与手势|悬浮球入口|float_ball(已填)|SwitchRow|悬浮球入口|—|1|02组8|
|入口与手势|悬浮球样式|ball_icon(候选)|ActionRow|悬浮球样式|选择器(样式);不写持久化|2|02组8;表C|
|入口与手势|长按底栏「身边」|longpress_nearby(候选)|SwitchRow|长按底栏身边|候选原值|3|02组8|
|入口与手势|长按动作|**无配置 key（UI 行）**|ActionRow|长按动作|选择器(菜单/模块/视奸)|4|02组8;表C|
|入口与手势|长按「我的」跳黑名单|对应 key(待核)|SwitchRow|长按我的跳黑名单|待核|5|02组8|

### B-9 风控与设备（02 组9）
| 面板 | 原版内容 | 工程对应 | 目标类型 | 标题 | 说明/附件 | 顺序 | 证据 |
|---|---|---|---|---|---|---|---|
|风控与设备|设备指纹4开关(伪装设备指纹/设备码返回空值/拦截设备指纹上传/拦截设备指纹上报出口)|switch_device_fake/empty/block_device_upload/device_intercept|SwitchRow|同名|—|1-4|02组9|
|风控与设备|越狱检测绕过 / 风险设备登录|switch_bypass_jailbreak/risk_login_bypass|SwitchRow|同名|—|5-6|02组9|
|风控与设备|设备检测|**无配置 key（UI 行）**|ActionRow|设备检测|按钮「检测」;弹设备检测面板容器(仅UI;不代表已执行)|7|02组9;表C|
|风控与设备|关闭崩溃上报|switch_bugly_off|SwitchRow|关闭崩溃上报|—|8|02组9|
|风控与设备|日志等级 / 查看运行日志|switch_debug_log(候选) / 无key|SelectorRow(日志等级)/ActionRow(查看日志)|日志等级/查看运行日志|等级选择;日志页(UI)|9-10|02组9;表C|## 表C：独立 UI 行定义（无业务 key 的 UI 行；19 字段；associated_key 三种状态：有key/原版无key/未查明）
> 说明：本表收录不依赖 136 配置行的 UI 型行；assoc=∅ 表示「原版 UI 行无配置 key」（明确空值语义，非遗漏）。

| ui_id | parent | original_item | original_class | original_loc | order | current_mapping | target_type | target_title | subtitle | accessory | interaction | nav_target | selector | assoc | search | evidence | confidence | unresolved |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|UIL-CH-01|聊天增强·消息处理|历史闪照转照片|按钮/操作|02组2消息处理尾|10|无(key∅)|ActionRow|历史闪照转照片|—|按钮「转换」|导航→转换确认UI|转换操作确认页(仅UI)|—|∅|参与(标题)|02组2|已证实(存在)|是否执行转换=待证实(不执行)|
|UIL-CH-02|聊天增强·消息处理|历史闪文转普通消息|按钮/操作|同上|11|无|ActionRow|历史闪文转普通消息|—|「转换」|导航→确认UI|转换确认页|—|∅|参与|02组2|已证实|执行=待证实|
|UIL-CH-03|聊天增强·发送增强|自动选图数量|数值行|02组2发送增强|19|无独立key(值)|SelectorRow|自动选图数量|当前「1张」|当前值|选择→选项|—|1/2/3选项|∅(值)|参与|02组2|已证实|是否持久化=待证实(R2不写)|
|UIL-CH-04|聊天增强·记录备份|备份聊天记录|按钮|02组2记录备份|21|无|ActionRow|备份聊天记录|—|「备份」|导航→备份确认UI|备份确认页|—|∅|参与|02组2|已证实|执行备份=禁止(留C)|
|UIL-CH-05|聊天增强·记录备份|还原聊天记录|按钮|同上|22|无|ActionRow|还原聊天记录|—|「还原」|导航→还原确认UI|还原确认页|—|∅|参与|02组2|已证实|执行=禁止|
|UIL-CH-06|聊天增强·记录备份|管理备份|按钮|同上|23|无|ActionRow|管理备份|—|「查看」|导航→备份列表(仅UI)|备份列表页|—|∅|参与|02组2|已证实|操作=仅UI|
|UIL-PR-01|隐私与特权·限制解放|编辑默认评价词|按钮|02组3|22|无|ActionRow|编辑默认评价词|—|「编辑」|弹编辑框(仅UI)|—|编辑框|∅|参与|02组3|已证实|保存=待证实|
|UIL-PR-02|隐私与特权·限制解放|已激活|信息行|02组3|23|无|InfoRow|已激活·到期1970…|到期/可更换激活码|信息「查看」|信息展示(不点击)|—|—|∅|参与|02组3|部分证实(文案)|真实到期来源=未证实|
|UIL-PR-03|隐私与特权·账号标记|查看风险用户名单|按钮|02组3|29|无|ActionRow|查看风险用户名单|—|「打开」|导航→名单页(仅UI)|风险名单页|—|∅|参与|02组3|已证实|名单数据=未证实|
|UIL-PR-04|隐私与特权·账号标记|查看已注销用户|按钮|同上|30|无|ActionRow|查看已注销用户|—|「打开」|导航→名单页|已注销名单页|—|∅|参与|02组3|已证实|数据=未证实|
|UIL-LO-01|定位与追踪·地图|地图找人头像缓存清理|按钮|02组4|8|无|ActionRow|地图头像缓存清理|—|「清理」|确认弹窗(仅UI)|—|—|∅|参与|02组4|已证实|执行清理=禁止|
|UIL-LO-02|定位与追踪·授权|已激活|信息行|02组4|9|无|InfoRow|已激活·到期1970…|—|信息「查看」|信息|—|—|∅|参与|02组4|部分证实|来源未证实|
|UIL-AU-01|自动化与筛选·批量访问|寻找目标设置|按钮|02组5|2|无|ActionRow|寻找目标设置|—|「设置」|导航→设置页(UI)|设置页|—|∅|参与|02组5|已证实|参数=未证实|
|UIL-AU-02|自动化·批量访问|跳过名单管理|按钮|同上|3|无|ActionRow|跳过名单管理|—|「管理」|导航→管理页|管理页|—|∅|参与|02组5|已证实|数据=未证实|
|UIL-AU-03|自动化·批量访问|跳过显示方式|按钮|同上|4|无|ActionRow|跳过显示方式|—|「切换」|切换(仅UI状态)|—|划线/隐藏|∅|参与|02组5|已证实|持久化=待证实|
|UIL-AU-04|自动化·列表筛选|筛选规则设置|按钮|02组5|8|无|ActionRow|筛选规则设置|—|「设置」|导航→规则页|规则页|—|∅|参与|02组5|已证实|规则=未证实|
|UIL-AU-05|自动化·访客分析|可疑名单|按钮|02组5|10|无|ActionRow|可疑名单|—|「查看」|导航→名单页|可疑名单页|—|∅|参与|02组5|已证实|数据=未证实|
|UIL-ST-01|视奸与访问·视奸|昵称颜色|按钮/选择|02组6|3|无|ActionRow|昵称颜色|—|「选择」|选择(颜色)|—|绿/蓝/黄|∅|参与|02组6|已证实|持久化=待证实|
|UIL-ST-02|视奸·视奸|视奸列表|按钮|02组6|4|无|ActionRow|视奸列表|—|「打开」|导航→名单页|视奸列表页|—|∅|参与|02组6|已证实|数据=未证实|
|UIL-ST-03|视奸·视奸|导出视奸数据|按钮|同上|5|无|ActionRow|导出视奸数据|—|「导出」|导航→导出确认|导出页|—|∅|参与|02组6|已证实|执行导出=禁止|
|UIL-ST-04|视奸·视奸|导入视奸数据|按钮|同上|6|无|ActionRow|导入视奸数据|—|「导入」|导航→导入选择|导入页|—|∅|参与|02组6|已证实|执行导入=禁止|
|UIL-PH-01|照片与相册·保存归档|归并末归属照片|按钮|02组7|4|无|ActionRow|归并末归属照片|—|「执行」|确认(仅UI)|—|—|∅|参与|02组7|已证实|执行归并=禁止|
|UIL-PH-02|照片与相册·保存归档|导出相册|按钮|同上|5|无|ActionRow|导出相册|—|「导出」|确认|—|—|∅|参与|02组7|已证实|执行=禁止|
|UIL-PH-03|照片与相册·保存归档|导入相册|按钮|同上|6|无|ActionRow|导入相册|—|「导入」|选择文件|—|—|∅|参与|02组7|已证实|执行=禁止|
|UIL-PH-04|照片与相册·保存归档|管理相册备份|按钮|同上|7|无|ActionRow|管理相册备份|—|「管理」|导航→管理页|相册管理页|—|∅|参与|02组7|已证实|数据=未证实|
|UIL-PH-05|照片与相册·Eric|导入/清理 Eric 闪照|按钮×2|02组7|9-10|无|ActionRow|导入/清理 Eric|—|「导入/清理」|确认|—|—|∅|参与|02组7|已证实|执行=禁止|
|UIL-EN-01|入口与手势|悬浮球样式|按钮/选择|02组8|2|无(ball_icon候选)|ActionRow|悬浮球样式|—|「选择」|选择(样式)|—|样式列表|∅/候选|参与|02组8|部分证实|样式集=未证实|
|UIL-EN-02|入口与手势|长按动作|按钮/选择|02组8|4|无|ActionRow|长按动作|—|「选择」|选择(菜单/模块/视奸)|—|3选项|∅|参与|02组8|已证实|语义=未证实|
|UIL-RK-01|风控与设备·检测|设备检测|按钮|02组9|7|无|ActionRow|设备检测|—|「检测」|导航→设备检测面板(仅UI)|设备检测面板容器|—|∅|参与|02组9;附录|已证实(行)|执行检测=禁止;不代表已执行|
|UIL-RK-02|风控与设备·诊断|日志等级|按钮/选择|02组9|9|switch_debug_log(候选)|SelectorRow|日志等级|当前「详细(V)」|当前值|选择(六档)|—|六档选项|候选|参与|02组9|部分证实|持久化=待证实|
|UIL-RK-03|风控与设备·诊断|查看运行日志|按钮|02组9|10|无|ActionRow|查看运行日志|—|「查看」|导航→日志页(仅UI)|日志查看页|—|∅|参与|02组9|已证实|日志内容=未证实|## 表D：导航与搜索映射
### D-1 主面板搜索（9 组入口）
| 搜索匹配对象 | 来源面板 | 目标面板 | 目标行 | 点击导航 | 返回 | 无效/重复处理 |
|---|---|---|---|---|---|---|
|组名（净化中心…风控与设备）|主面板|对应子面板|该组 __group__ 行|push HushSubpanelController|nav 返回→主面板|无重复（9组名唯一）|
|组副标题文本|主面板|对应子面板|该组入口行|同上|同上|同组多个匹配→去重按组一次性列|
### D-2 子面板内搜索（目标结构；当前未实现）
| 匹配对象 | 来源 | 目标 | 点击导航 | 返回 | 说明 |
|---|---|---|---|---|---|
|子面板项标题/说明/key|子面板（目标）|该项所在子面板|高亮/滚动到该行（或直接展示该行）|返回子面板|当前仅主面板搜索组；子面板项搜索=待实现（R2）|
|跨面板项（如“已激活”出现在隐私&定位两组）|子面板项|来源组子面板|跳到来源组子面板对应行|返回|**重复结果须标注来源组，不可合并**|
### D-3 搜索导航硬化（R2 必须）
- 搜索结果点击须落到真实目标（组→子面板；子面板项→对应子面板+对应行）；当前主面板搜索结果点击导航**未接**（048-AB 缺陷），R2 补。
- 无效目标（无对应行/跨组歧义）→ 不导航或列“未定位”并标来源，不得静默失败。
- 搜索过滤对象 = 组名/副标题（主面板）+ 子面板项标题（目标）；原版搜索范围未证实→先按已证实范围（组级+项级标题）实现，其余标待证实。

## 未证实清单（证据不足，标“待证实”，不臆造）
1. **key ↔ 原版标签直接对照表**：缺（docs 仅标签、工程仅 key、无原版 key dump/Preferences）→ 唯一匹配 66 为语义证据非直接对照；18 候选/30 未匹配保持待证。
2. **功能消费者全貌**：仅抽样确认 HushLocation replacement=NULL；其余 Module 是否实现/读 key 未逐项核实。
3. **布局视觉参数/交互细节**：行高/图标/间距/分隔线、点击呈现（Push/Present/弹层）、滚动位置保持——无截图数值/录屏证据。
4. **原版某行真实类型/交互**：若 02 未明确（如“寻找目标”是否含开始按钮、“发布核对张数”是否配置键）→ 表B/C 已标待证实，不猜。
5. **搜索范围/原版搜索行为**：原版是否搜子面板项、是否跨组，未证实。
6. **组内容近似**：表B 已按 02 逐项对齐；但工程 10 组→9 组仍为近似映射，个别工程行归属需 R2 复核（表B 未映射行已标原因）。

## R2 实施输入说明（R2 可照表直做，无需再猜）
- 行类型：按表B「目标类型」列渲染——SwitchRow 走 HushConfig；ActionRow 渲染右侧按钮/箭头，点击按「说明/附件」+ 表C 的 nav_target 打开对应 UI 容器（仅 UI，不执行业务）；SelectorRow 打开选择器容器（表C selector 列），不写持久化；InfoRow 只读不响应；SectionHeader 仅标题。
- 二级页/弹层容器（R2 新建，仅 UI 骨架）：设备检测面板、选址面板容器、名单页（风险/已注销/可疑/视奸）、相册管理页、备份/还原/转换确认页、日志页。**均不得执行真实业务/不得显示成功态。**
- 搜索导航：按表D-3 接主面板搜索结果→子面板跳转；子面板项搜索按 D-2 实现或标记待实现。
- associated_key：表C 中 ∅ 明确为“原版 UI 行无配置 key”，R2 不得为其臆造 key 或写入业务配置；候选项(ball_icon/debug_log/auto_visit…)保持原值不强制。
- 验收：R2 逐项核对九组入口/子面板内容/四类型/搜索导航/返回/136 配置项与冻结项未受影响（回归核对）。

## 结论
- 四张表齐全，逐项可追溯到冻结 048-S 02（SHA e033a536…）；无 key 的 UI 行有独立 19 字段定义（∅ 语义明确）；ActionRow 有 nav_target、SelectorRow 有 selector 容器、InfoRow/SectionHeader 规则明确；无法映射/证据不足逐项标原因/待证实。
- 未闭合项已在「未证实清单」列明；R2 可据表B/C/D 实施，无需重新分析原版或猜测（除已标待证实项需补证据）。
- 本轮只读：未改代码/inc/控制器/hook、未增删 key、未编包、未推 builds；-47 冻结；-52 未动；不启 049/051/C/E。---

# 048-AB-R1-SUPPLEMENT 补充节（-52 实机证据核对；以 R1 f90be1cb 为基础，只做增量）

## 第0步 备份文件数（已在 R1 更正，保留）
- 原 29 → 实际 39（依据：`tar tzf proj-48AB.tar.gz | grep -v '/$' | wc -l`=39；SHA `e9afca34…` 已核；已完成不重备）。

## 1) 十张截图 S01–S10 转录（实机事实，来源 Muse 2026-12-03 13:51–13:52 逐张转录）
> 标注：可滚动组仅列可见部分，不把可见行数当该组总数；看不清/裁切标待证实。

| 编号 | 组 | 实机可见 | 行数 | 状态 | 备注 |
|---|---|---|---|---|---|
|S01|主面板|9组入口：分组标题+单行(组名+方格图标)|9|—|**无副标题/无已开x/y/无chevron；未见搜索框；模态(关闭/完成)**|
|S02|净化中心|净化总开关…详情页关注卡片…直播/服务入口(底部部分可见)|约21(原版36)|全开|中文、图标各异；**最接近原版**|
|S03|聊天增强|switch_lite/switch_chat_button_style/消息防撤回/消息补拉/发送卡住自愈/闪照转照片/闪文转普通消息/自动选中最近照片/switch_auto_select_burn/switch_flash_thumb/闪照免广告/switch_deleted_mark/显示具体时间/switch_chat_watermark/关闭对话爱心/switch_watermark/switch_force_push_group/switch_push_takeover/switch_keep_alive/switch_keep_alive_relaunch/switch_past_entangle|约21(原版16)|全开|**大量英文key；混入界面/其他组(watermark/keep_alive/push等)**|
|S04|隐私与特权|switch_blacklist_jump/去除截屏限制/悄悄查看/悄悄看全部/switch_spoof_lite/拉黑访问解锁/免交换直看/换照限制解锁/switch_exchange_peek/解锁隐私相册/switch_follow_unlock/风险设备登录/本地VIP/switch_rewrite_host/switch_capture_ssl/switch_anti_kick/跳过License(关)/switch_version_spoof/拦截设备指纹上传/越狱检测绕过/伪装设备指纹|约21(原版26)|除跳过License关余开|**混入风控行(拦截指纹/越狱/伪装指纹/风险登录)**|
|S05|定位与追踪|地图缓存清理(开)/虚拟定位(关)/海拔模拟(开)/位置模拟(开)/位置追踪(关)/物理追踪(关)/switch_track_instant(关)/fold精确坐标(开)/switch_real_location_mask(开)/switch_auto_visit(开)|10(原版7)|混合|**混入 switch_auto_visit(应属自动化)**|
|S06|自动化与筛选|switch_nearby_page_bg/身边列表显示个性签名/switch_msg_page_bg/switch_nearby_chat/身边列表显示隐私相册/身边页默认「距离」/switch_nearby_mark/卡片资料情报/nearby_mark_label_1~4/switch_nearby_sort/在线列表按距离排序/翻牌子/跳过名单/stalk_name_color/longpress_nearby|约18(原版5)|全开|**附近组整组塞入；混签名/隐私相册/卡片情报/标记/长按**|
|S07|视奸与访问|抓特务(开)/视奸模式(开)/非会员也能删访问记录(开)/看过划线(开)|4(原版4)|全开|数量对；**抓特务应属自动化·访客分析，身份待核**|
|S08|照片与相册|相册授权快捷菜单/switch_chat_album_strip/switch_image_save_menu/switch_private_photo/相册数量标记/switch_chat_album/switch_chat_gallery/聊天页照片墙球/自动导入Eric闪照/资料页头像长按/switch_avatar_long_press_area|11(原版5)|全开|**混入 album_strip/watermark系/私密照片/聊天相册/头像长按**|
|S09|入口与手势|悬浮球入口/ball_icon/qq_home/switch_auto_pick_photo|4(原版3)|全开|**混入 qq_home/auto_pick_photo**|
|S10|风控与设备|**空白（仅分组标题，0 行）**|0(原版7)|—|**实施缺陷**|

## 2) 实机行 ↔ 冻结 02 身份对照（关键 + 错位）
> 原则：先定身份再定归属；不按行数删改。完整逐行见下表，未定位标待证实。

- **风控与设备空白根因（已证）**：048-AB `HushGroupMap` 写 `@"风险/检测"`（**typo**），而 inc 实际 group 名是 **`@"风险"`**（该组仅 1 行 switch_risk_user_block）；且风控 7 项实际分散在 `隐私/反检测`(6：device_fake/empty/block_device_upload/device_intercept/bypass_jailbreak/bugly_off)+`解锁`(1：risk_login_bypass)。→ 风控子面板按 group 过滤得 0 行 → 空白。**非原版无行，是映射错误**。
- **跨组错位（已证，按 key 实际 group）**：
  - 隐私与特权混入风控：block_device_upload / bypass_jailbreak / device_fake / device_empty / device_intercept（属风控·设备指纹/检测绕过）、risk_login_bypass（在校验组）→ 应在风控与设备。
  - 自动化与筛选混入「附近」整组：nearby_page_bg / nearby_signature / msg_page_bg / nearby_chat / nearby_album / nearby_default_distance / nearby_mark / card_intel / nearby_mark_label_1~4 / nearby_sort / stalk_name_color / longpress_nearby → 应按语义分属 隐私·资料透视/视奸·视奸/入口与手势 等，**附近 18 行被整体塞进自动化**。
  - 聊天增强混入「界面/其他」整组：switch_lite / chat_button_style / watermark / flash_thumb / deleted_mark / force_push_group / push_takeover / keep_alive* / past_entangle / msg_timestamp / chat_heart_off / quick_phrase → 部分属聊天增强、部分属其他(界面)。
  - 照片与相册混入「相册」组里非照片项：chat_album_strip / image_save_menu / watermark / private_photo / chat_album / chat_gallery / avatar_long_press* → 部分属聊天增强/隐私。
  - 定位混入 auto_visit → 属自动化。
  - 视奸混入抓特务(spy_detect) → 属自动化·访客分析。
  - 入口混入 qq_home / auto_pick_photo → 属其他。
- **结论**：048-AB 采用 **group 级（10 组→9 组）近似映射**，而原版 9 组按功能划分、工程 10 组按 key 前缀划分，**group 不重排无法对齐** → 大面积错位。R2 必须改**项级(key 级/UI 行级)映射**，不得沿用 group 级。

## 3) 主面板视觉差异（拆三项，原版证据为准，不臆造）
| 项 | 原版(048-S/docs) | -52 实机 | 差异/结论 |
|---|---|---|---|
|副标题|每组有副标题(广告/界面/…)|无副标题|**缺**；原版副标题文案来自 docs 主面板表|
|已开 x/y 计数|有「已开/总」计数|无计数|**缺**；计数语义/数据来源以原版证据为准(当前未证实算法，不臆造)|
|chevron|原版入口有右箭头(推断)|无 chevron|**缺/未证实**；原版是否有箭头未确证→标待证实|
- 修正：S01 实机为“分组标题+单行组名+方格图标”，与 048-AB 设计（组名+副标题+计数）不符；R2 需补副标题（docs 有）、计数（待原版证据）、chevron（待证实）。

## 4) 搜索入口差异（代码 vs 实机，须区分）
- 代码层：HushSettingsPanel 有 UISearchController + hushApplySearchQuery 过滤 + searching（048-AB 复用）。
- 实机层：-52 截图 **未见搜索框/搜索入口**，搜索入口可用性**未证实**。
- **记录为报告与实机冲突**：048-AB 报告称“复用搜索”，但实机无可见搜索入口 → 表D 必须反映**实际搜索入口缺失/未证实**，不得只写设计意图。搜索不能验收为已实现功能。

## 5) 表 C 语义校正（列级，不重析全部 31 行）
- **original_class**：应为“原版 UI 构造类型”——有 02/原版代码明确类名的填实际类；只明确 UI 语义无类名的填「未取得原版类名」并在 evidence/unresolved 记描述性分类；连语义不能定的标待证实；**禁止用当前工程类反推原版类**。原表 C 首版把“按钮/操作”等描述当 original_class → 修正为：original_class 填「未取得原版类名（UI 语义：按钮/操作/数值/信息）」，描述性分类归 evidence。
- **assoc ∅ 语义**：∅ 仅表示「原版 UI 行无配置 key」；「关联关系尚未查明」用 unresolved 显式标注，二者不得混同。原表 C 中 UIL-EN-01(ball_icon 候选)/UIL-RK-02(debug_log 候选) 应标「关联未查明(候选)」而非纯 ∅。

## 6) 「发送增强」第五项核对（最小范围，冻结 02）
- 冻结 02「发送增强」段：5 开关（快捷短语/自动选中最近照片/自动勾选闪照/后悔药/后悔药·自动撤回）+ 2 数值（自动选图数量/已读后延迟秒数）。
- 工程 key：quick_phrase(界面/其他) / auto_select_photo(防撤回) / auto_select_burn(防撤回) / regret_auto(防撤回) / regret_auto_read_delay(防撤回,数值)。
- **第五开关对应**：原版 5 开关中，工程可确认 4 个配置 key（quick_phrase/auto_select_photo/auto_select_burn/regret_auto）；「后悔药·自动撤回」与 regret_auto 关系、以及「自动选图数量」无独立 key → **自动选图数量=无 key 的独立 SelectorRow**（表 C UIL-CH-03 已列）；**不为凑数臆造 key**。是否原版仅 4 个配置 key+1 UI 行：按冻结 02 可证 5 开关+2 数值，工程缺“自动选图数量”key → 该值为 UI 型数值行，**结论成立**；若后续发现额外 key 再补。

## 7) 修订 A/B/C/D 建议（R2 输入，本轮不改表本体只给修订）
- 表A：主面板 9 组入口正确（实机9组在），但需补副标题/计数/chevron（原版证据）；搜索入口须标“实机缺失/未证实”。
- 表B：**必须从 group 级改为项级映射**（按 key 的语义归属，而非工程 group）；风控 7 项归风控与设备；附近 18 行按语义拆分；界面/相册等拆不要整体塞；英文 key 暴露的行需分别确认标题/key/显示值/原版文案，不机械翻译。
- 表C：按上列 original_class/assoc 校正；∅ 与“未查明”分离。
- 表D：**搜索结果映射补到可执行**——每条结果：匹配对象→所属子面板→点击进入面板→定位行→返回路径→缺失/重复/未定位处理（详见 D-3 硬化 + 本补充）。
- **反对者检查采纳**：禁止按行数删改；先身份、再原版归属、再当前错误映射位置、最后决定移动/补/删重复/独立 UI 行。净化中心虽最接近也需逐项核对（S02 21 行为可见部分，非36）。

## 8) 未证实清单（更新）
- 风控 7 项原版身份已由冻结 02 证实（设备指纹4/检测绕过2/诊断1），但**当前工程显示值为 0 行=映射缺陷**（非原版无项）。
- 主面板计数语义/数据来源、chevron 有无：未证实。
- 搜索入口实机可用性：未证实（代码有、实机无）。
- 状态差异只记录不改：跳过 License(P1=ON / -52=OFF)、虚拟定位(关)/海拔(开)/位置模拟(开)——原版默认值/当前保存值/当前显示值三者可能不同，均待证实，不修改。
- 组内容项级归属需 R2 逐 key 核对（本补充已定位错位，但逐项完整归属仍以表B项级修订为准）。

## 9) 复核
- 本轮只读：未改代码/inc/控制器/hook、未增删 key、未编译、未产包、未推 builds；只读核对 + 报告修订建议；-47/-52 冻结；不启 049/051/C/E。
- 结论：-52 实机证明 048-AB 的 group 级映射造成严重错位（风控空白/附近爆满/聊天增强混界面/隐私混风控等）；R2 须改项级映射并补副标题/计数/搜索/二级页；搜索结果导航须补可执行目标。---

# 048-AB-R1-CLOSE 闭合节（task_id=048 / task_revision=048-AB-R1-CLOSE；只读）
> 基线核对：results/task-048-ab-r1-mapping.md = 37062 字节，SHA-256 `a83947f89316cea726a1bd9e0851c7063d42bdb7870a44f90dc1da2e46923fc2`（与冻结基线一致 √）。本轮只闭合四项，不重做已完成证据调查。

## P0-1 B-2 第五项关联（regret_auto ↔「后悔药·自动撤回」）四行结论
1. **自动选图数量** = 独立 SelectorRow，无配置 key（表 C UIL-CH-03 承接，已闭合）。
2. **「后悔药·自动撤回」** = UI 行身份已记录（原版 UI 标题区实证：`…自动勾选闪照\0…\0后悔药\0…\0后悔药·自动撤回\0发相册照片后自动预约撤回（对方已读+N秒）\0已读后延迟秒数`，dylib 偏移 2221726/2221802）。
3. **regret_auto 与该行的关联 = 待证实**：dylib 中 `switch_regret_auto` 在 key 常量区偏移 1936492，与 UI 标题区（2221802）**不同区**；仅有间接证据（UI 行顺序：后悔药·自动撤回→已读后延迟秒数；工程 key `switch_regret_auto`+`regret_auto_read_delay` 成对命名），**缺「事件处理/配置读取直接引用 switch_regret_auto」的反汇编证据**。名称相似/成对命名不作为关联证据。
4. **是否允许 R2 直接绑定 regret_auto = 不允许**，等待直接引用证据。缺失证据：原版 UI 行构造代码对 switch_regret_auto 的引用 / 原版配置消费者与 UI 行关联；对 R2 影响：该行只能以“无 key UI 开关(装饰)”或“待证实”呈现，**禁止写入 switch_regret_auto**。

## P0-2 表 B 项级映射（group 级 → 项级：按目标原版 9 组列“应收 key 清单” + 当前 group + 处理结论）
> 依据：冻结 02（109 开关+操作/数值/信息）+ 工程 136 key→group（已导出）+ p1-key-mapping（唯一66/候选19/未匹配30/spoof2）。处理结论=保留/移动自X组/独立UI行(表C)/待证实。**R2 须按本表项级归属重组，不得按 group 级近似。**

### 组1 净化中心（应收）
- 保留（当前已在「净化」）：净化总开关/开屏广告…详情页关注卡片(20 已中文) + live_entry/set_items/mine_vip/block_call/block_voice/ad_sdk_load/passby_tip/hide_discover_tab/hide_live_tab/hide_live_entry/chat_emoji/match_emoji_bar/sensitive_alert = 33（全在净化组）。
- **移动自「界面/其他」**：switch_block_live_request（拦截直播请求→净化·网络拦截）。
- 待证实：purify_chat_emoji/purify_match_emoji_bar/purify_sensitive_alert（02 界面元素有“聊天大表情静止/移除大表情发送栏/敏感照片免提醒”，候选未定，见未证实）。

### 组2 聊天增强（应收：消息/已读/发送/备份/界面相关）
- 保留/移动：anti_recall/msg_heal/stuck_send_heal/flash_photo/flash_text/auto_select_photo/auto_select_burn/flash_ad_skip（防撤回组）；screenshot/read_receipt/secret_view_all（**移动自隐私/反检测**）；msg_timestamp/chat_heart_off/quick_phrase（**移动自界面/其他**）；regret_auto/read_delay（防撤回，regret_auto 关联待证实）；chat_album_strip（**移动自相册**）。
- 独立 UI 行（表C）：历史闪照转照片/历史闪文转普通消息/自动选图数量/记录备份×3。
- 待证实/原版无对应（02 无此原版项，UTF 英文 key）：switch_lite/chat_button_style/chat_watermark/watermark/force_push_group/push_takeover/keep_alive/keep_alive_relaunch/past_entangle/deleted_mark/flash_thumb/scheduled_recall → **原版 02 无对应项**，标待证实（是否原版有未转录项/工程自加），不臆造归属。

### 组3 隐私与特权（应收：资料透视/我的隐私/限制解放/账号标记）
- 保留/移动：version_spoof（隐私✓）；nearby_signature/nearby_album/nearby_default_distance/card_intel（**移动自附近**→资料透视）；album_grant/album_count_badge_visible/image_save_menu/watermark·去水印（**移动自相册/界面**，去水印存图与 watermark/image_save_menu 争用待证实）；blacklist_unlock/fair_exchange/exchange_unlock/privacy_unlock/local_vip/license_bypass/visitor_unlock/follow_unlock(移动自解锁) + risk_login_bypass（**移动自解锁→风控·检测绕过，不属隐私**）；vanished（移动自界面→账号标记）；risk_user_block（风险✓）。
- 独立 UI 行：编辑默认评价词/已激活/查看风险名单/查看已注销名单/卡片样式一屏一人。
- 待证实：spoof_lite↔version_spoof 冲突冻结；exchange_peek（与 fair_exchange 重叠）；blacklist_jump（与 blacklist_unlock 争用）；deleted_mark（注销用户标记? 候选）；image_save_menu/watermark 归属。

### 组4 定位与追踪（应收）
- 保留（定位/追踪组）：virtual_location/altitude_sim/location_sim/track/physical_track/track_instant/fold_coord/real_location_mask/map_avatar_clear（9）。
- **移动自定位/追踪**：switch_auto_visit → 自动化·批量访问（不属定位）。
- 独立 UI 行：地图缓存清理/已激活/选址面板容器(位置模拟/海拔模拟在容器内)。
- 待证实：track_instant(候选)/real_location_mask(候选)。

### 组5 自动化与筛选（应收：批量访问/列表筛选/访客分析）
- 移动：fanpai/online_distance_sort/skip_list/**nearby_sort**（移动自附近→列表筛选）；spy_detect（**移动自偷看/访客**→访客分析）；auto_visit（移动自定位→批量访问）。
- 独立 UI 行：寻找目标设置/跳过名单管理/跳过显示方式/筛选规则设置/可疑名单。
- **原版无对应（02 无）**：nearby_page_bg/msg_page_bg/nearby_chat/nearby_mark/mark_label1-4（附近组内无原版项）→ 待证实，**不删**（反对者检查：勿按行数删）。

### 组6 视奸与访问（应收）
- 保留（偷看/访客）：stalk/visit_clear/viewed_strike；**移动自相册**：avatar_long_press（资料页头像长按→视奸）；**移动自附近**：stalk_name_color/longpress_nearby（视奸·昵称颜色/入口长按）。
- 独立 UI 行：视奸列表/导出/导入视奸数据/昵称颜色(选择)。

### 组7 照片与相册（应收）
- 保留（相册）：chat_gallery/chat_gallery_ball/legacy_auto_import/private_photo/avatar_long_press_area；**移动自相册组内非照片项**：chat_album→聊天增强? / chat_album_strip 已移聊天增强。
- 独立 UI 行：归并/导出/导入/管理相册备份/导入清理 Eric。
- 待证实：chat_album/chat_gallery 归属（展览馆入口?）。

### 组8 入口与手势（应收）
- 保留（其他）：float_ball/ball_icon；**移动自附近**：longpress_nearby（已列视奸? 需裁决：长按底栏身边=入口与手势 or 视奸）；**qq_home/auto_pick_photo 原版无对应**→待证实。
- 独立 UI 行：悬浮球样式/长按动作。
- 冲突：longpress_nearby 在视奸/入口间需裁决→标待证实。

### 组9 风控与设备（应收：设备指纹/检测绕过/诊断）
- **移动自隐私/反检测**：block_device_upload/bypass_jailbreak/device_fake/device_empty/device_intercept/bugly_off（6）；**移动自解锁**：risk_login_bypass（1）。
- 独立 UI 行：设备检测/日志等级(候选 debug_log)/查看运行日志。
- 待证实：no_data_collect/rewrite_host/capture_ssl/anti_kick（02 无对应）→待证实。

### 原版无对应 key 汇总（工程有、冻结 02 无明确原版项；待证实，勿臆造、勿删）
switch_lite/chat_button_style/chat_watermark/watermark/force_push_group/push_takeover/keep_alive/keep_alive_relaunch/past_entangle/deleted_mark/flash_thumb/scheduled_recall/qq_home/auto_pick_photo/nearby_page_bg/msg_page_bg/nearby_chat/nearby_mark/mark_label1-4/rewrite_host/capture_ssl/anti_kick/no_data_collect/blacklist_jump/exchange_peek/private_photo? 等 → **均标待证实（原版是否有未转录项/工程自加）**。

## P0-3 表 D 可执行导航（搜索设计 → 可执行）
- **两事实并列（不得只写设计意图）**：代码层 HushSettingsPanel 有 UISearchController+hushApplySearchQuery 过滤（存在）；实机层 -52 未见搜索框、入口可用性**未证实** → 搜索**不能验收为已实现**。
- 可执行路径（若入口启用）：
  | 匹配项 | 来源 | 目标面板 | 目标行 | 点击 | 返回 |
  |---|---|---|---|---|---|
  |组名(9组)|主面板|对应子面板|该组入口|push 子面板|nav 返回主面板|
  |子面板项标题(若支持)|子面板|该项所属子面板|该行|跳/高亮该行|返回子面板|
- 异常：①同名重复（如“已激活”隐私&定位；“拦截设备指纹上传”等）→ **标注来源组，不合并，点击各自来源组**；②目标行不存在→**禁止导航**，标“未定位”；③目标未定位→不跳转；④搜索入口未显示→相关搜索验收项判**未通过/待证实**。
- 搜索范围：**由原版证据决定**；原版搜索范围未证实→R2 只实现已证实范围（列表内过滤），**禁止擅自扩为跨面板全局搜索导航**；“实现了过滤”≠“实现了全局搜索导航”。
- 未证实：原版搜索范围/是否跨面板/是否搜子面板项 → 标待证实，R2 只做已证实范围。

## P1 表间一致性终审
- 核对 A/B/C/D：身份/行类型/关联 key/搜索目标。
- 一致项：组入口(A)→子面板(B)→独立UI行(C)→搜索目标(D组级)链条一致（9组）；风控根因在 A/B 两处一致（group 名 typo）。
- **不一致/孤立（须修正或标待证实）**：①longpress_nearby 在“视奸/入口”双属→待裁决；②去水印存图 vs watermark vs image_save_menu 争用→待证实；③表C UIL-CH-03(自动选图数量)有定义但表B 归属=聊天增强发送增强（已对）；④表D 子面板项搜索目标依赖“子面板搜索”未实现→D-2 标待实现/待证实；⑤regret_auto 关联待证实（表B/C 已标）；⑥“原版无对应 key”未进任何原版组→孤立但不删，标待证实。
- **终审结论（硬标准判定）**：**未达到“实施者只看冻结 A/B/C/D 表及证据引用即可逐项实施”的硬标准。** 原因：仍有影响 R2 的待证实项——①regret_auto↔后悔药·自动撤回关联（缺直接引用）；②19 候选归属；③30 未匹配+多组“原版无对应 key”身份；④去水印/超话 等争用；⑤搜索入口实机可用性/搜索范围；⑥longpress_nearby 双属裁决。→ **R1 不得最终冻结通过；R2 不得启动。** 上列待证实项须先补证据（原版 UI 行构造代码引用、原版 key dump、实机搜索入口验证等）。

## 复核
- 只读：未改代码/inc/控制器/hook、未增删 key、未编译、未产包、未推 builds；-47/-52 冻结；不启 049/051/C/E/R2。
- 基线 SHA 核验一致；未重做已完成证据调查。