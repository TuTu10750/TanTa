# 任务 048-IMG-C — 宿主照片菜单与保存链路只读调查

task_id: 048
task_revision: 048-IMG-C
task_scope: 只读（read-only）。本轮仅静态分析与已有运行证据整理，追踪宿主照片菜单构造与保存调用链，核对 switch_image_save_menu 的真实关联。不改代码、不编译、不新增 hook、不改配置、不写文件、不触发新的保存操作。注意：定时器按任务号比对可能漏检同号新 revision（.last_task 已为 task-048），本轮预计需 Arue 在 Minis 手动「执行」触发。

## 背景

- GPT 裁决 048-IMG A/B 补做结果（2026-12-04，会话 (11)「Q1至Q6裁决」）：阶段性通过，switch_image_save_menu 仍为 UNKNOWN，不予闭合。已证实：该 key 在两个已检查运行配置快照中均为 NOT_PRESENT（结构性缺席，DIRECT；不是显式 OFF）；保存窗口 18:20:48–18:21:08 已检查的 App Documents、Library、tmp 目录无照片保存文件写入（限定范围）；插件 hook 宿主菜单类 BDCustomMenuView（CORROBORATED）；msg115 与 msg116 为两条独立图片消息（DIRECT）。未闭合：该 key 是否控制保存菜单（UNKNOWN）；照片保存菜单是否由该 hook 控制（UNKNOWN）；系统照片库是否保存成功（UNKNOWN）；是否证明原图无水印（UNKNOWN）。
- 战略调整（GPT 本轮最重要结论）：继续围绕 switch_image_save_menu 搜索日志、反复检查配置文件，边际价值已经很低。取证方向从「找开关」转向「追踪照片菜单及保存调用链」。批准调查方向，不等于批准修改 hook 或实现功能。
- 正式记录（switch_image_save_menu，GPT 裁决原文口径，本轮起为受控记录，不得擅改）：
  - config_presence: NOT_PRESENT，evidence: DIRECT，snapshots: 2
  - save_window: app_documents_library_tmp: NO_WRITE_OBSERVED；system_photo_library: UNKNOWN
  - menu_hook: host_menu_class_hooked: CORROBORATED；photo_save_menu_control: UNKNOWN
  - functional_relation: switch_controls_save_menu: UNKNOWN
  - disposition: OPEN，candidate_status: UNRESOLVED，not_closed: true
  - prohibition: do_not_mark_as_OFF；do_not_mark_as_DEPRECATED；do_not_mark_as_UNIMPLEMENTED
- 措辞修正（GPT 裁决）：「两次独立保存事件」修订为「两条独立图片消息事件，其中 msg116 存在接收瞬间自动归档行为；最终照片库保存结果及原图完整性未证实」。两条独立消息不自动等于两次独立的照片保存成功。
- 当前状态：108 项闭合 + 1 项冻结（switch_version_spoof）不变；R1 最终冻结未批准，R2 禁止启动；-47/-52 冻结；不启动 049。本轮不改变既有结论，不把本轮只读调查包装成 switch_image_save_menu 的最终因果验证。

## 任务

### P0. 确认宿主菜单构造链

- 定位 BDCustomMenuView 的初始化、菜单项构造及点击分发方法。
- 区分后悔药菜单与照片菜单：两者是否共用菜单类、工厂方法或事件分发入口。
- 记录方法签名、调用关系和已有 hook 位置。
- 决定性问题：插件 hook 的宿主菜单类是否真的参与照片保存菜单构造？

### P1. 追踪照片保存调用链

- 从照片菜单项的构造位置追踪到点击处理方法。
- 追踪最终保存调用及其目标存储接口。
- 区分宿主自身保存逻辑与插件介入逻辑。
- 检查是否存在原图、压缩图、水印图的不同数据路径。
- 决定性问题：插件是否改变了宿主原有的保存能力或保存数据路径？

### P2. 核对开关关联

- 在原版 dylib 中搜索 switch_image_save_menu 的完整引用。
- 检查是否存在配置读取、条件分支、默认值及消费者。
- 检查该 key 是否存在于历史版本、当前版本或仅存在于工程映射表。
- 如果没有消费者引用，记录完整搜索范围，不能直接判定废弃。
- 决定性问题：这个 key 是否曾经或仍然参与照片菜单逻辑？

### P3. 证据闭合

- 分别记录宿主菜单构造、插件介入、保存行为、原图完整性，四条证据链分别闭合，不能互相替代。
- 不允许用菜单存在推导保存成功。
- 不允许用保存成功推导原图无水印。
- 不允许用 key 不存在推导功能不存在。

## 停止规则（本轮必须遵守）

1. 如果静态分析找到了 key 的真实消费者及条件分支，先停止，不扩大扫描范围。
2. 如果照片菜单属于宿主原生功能，插件没有相关介入证据，则将 Arue 的原猜测降级为待证实，而不是直接认定正确。
3. 如果宿主保存路径涉及系统照片库，而现有沙盒无法观察最终结果，明确保留 UNKNOWN，不用 App 沙盒零写入代替最终保存验证。

## 结论等级（每项结论必须标注，不得混用）

- DIRECT：直接观测。
- CORROBORATED：旁证支持。
- UNKNOWN：无法确认。
- NOT_OBSERVED：在明确检查范围内未观测到。
- 不得把 NOT_OBSERVED 写成不存在；不得把配置共存写成因果关系；不得把保存成功写成所有照片均可保存；不得把「没有找到」直接等同于「不存在」。

## 执行边界

只读调查。禁止修改代码、编译、新增 hook、修改配置、写入文件、触发新的保存操作或改变原版运行状态。废弃判定需要完整的搜索范围、版本边界和引用链证据，本轮不批准将 switch_image_save_menu 标记为废弃或未实现。

## 交付

新建 results/task-048-img-c.md：按 P0–P3 逐项写查到什么、没查到什么、什么仍不能证实；列出实际检查路径、方法签名、调用关系、证据索引、未检查范围、阴性结果及其限制；每项结论按上节标注等级；末尾给出 switch_image_save_menu 的正式记录（沿用背景节口径，只更新有新证据的字段）与下一步建议。结果明确记录 task_id=048、task_revision=048-IMG-C。

## 补充说明（2026-12-03 18:26，Arue 纠正，仍适用）

- 聊天窗内的照片没有水印（原版与插件均无）。只有主页相册照片：原版保存有水印，插件保存没有水印。
- 因此聊天照片保存无水印差异不得据此得出与水印相关的任何结论；水印效应（如与该 key 有关）应在主页相册照片保存中观察，不属本轮范围。
- 本轮目标收敛：只为查明保存照片菜单与保存链路的归属（宿主原生 / 插件介入 / 该 key 是否参与）。不扩大为验证整套水印/原图机制。
