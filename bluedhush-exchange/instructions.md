# 任务 048-IMG-D — switch_image_save_menu 窄范围只读补充：动态 key / 间接函数 / 运行时配置路径核查

task_id: 048
task_revision: 048-IMG-D
task_scope: 只读（read-only）。本轮仅在 048-IMG-C 已定位的范围内做窄范围补充核查：确认原版 dylib 版本与搜索范围、确认 _HushKeyImageSaveMenu 唯一引用确为默认值注册、仅检查已定位的保存资格相关 hook 是否存在通过动态 key、间接函数或运行时配置读取该开关的路径。不改代码、不编译、不新增 hook、不改配置、不写文件、不触发保存、不做泛化运行时测试。注意：定时器按任务号比对可能漏检同号新 revision（.last_task 已为 task-048），本轮预计需 Arue 在 Minis 手动「执行」触发。

## 背景

- GPT 裁决 048-IMG-C（2026-12-04，会话 11）：阶段性通过。P0–P2 静态链结论成立，但 switch_image_save_menu 仍不得闭合。已证实：该 key 在原版 v5.19.4 仅 1 处字符串（0x1d8ac7），导出全局 _HushKeyImageSaveMenu，唯一引用点 0x18ddc（默认值表函数 0x18598），mov w2,#0 后调 numberWithBool: → 默认值 false；全 __text 无条件分支/读取点；508 条 hook 表无该 key。照片保存菜单为宿主 BDPhotoBrowserBasicCell actionSheet，插件 hook ban_save/隐私/水印标志位（保存资格判定），不替换 p_savePhoto 本体。
- GPT 裁决 048-IMG-D 任务书审查（2026-12-04，会话 11）：方案可执行。本轮只允许一个窄范围只读补充，不得扩大到全项目无边界扫描。若仍无消费者，停止，保留 OPEN/UNRESOLVED。
- 正式记录（沿用 048-IMG-C 口径）：binary_default_registration PRESENT_FALSE（DIRECT）；binary_consumer NONE_FOUND（DIRECT，限已检查范围）；menu_hook photo_save_menu_control UNKNOWN（倾向否证）；functional_relation UNKNOWN（倾向否证）；disposition OPEN/UNRESOLVED，not_closed true；prohibition：不标 OFF/废弃/未实现。

## 任务

### D1. 核对原版 dylib 版本、SHA-256 与搜索范围

- 确认当前分析的原版 dylib 文件版本、SHA-256、文件大小、版本/来源标识，与 048-IMG-C 使用的 OriginalHush.dylib 是否同一件。
- 明确记录本轮静态搜索的范围（__text、__cstring、__const、hook 表等），以及未覆盖的范围。

### D2. 确认 _HushKeyImageSaveMenu 唯一引用确为默认值注册

- 复核 0x18ddc 引用点的反汇编上下文，确认其仅为默认值表构造（key → numberWithBool: → 存栈），并确认该引用的实际用途及控制流归属。
- 相邻键模式一致只能作为结构旁证（支持该函数属于默认值注册表构造），不得把“相邻键模式一致”当成无消费者的证明。真正的消费者排查由 D3 和已明确的搜索范围承担。

### D3. 仅检查已定位的保存资格相关 hook

- 仅检查 048-IMG-C 已定位的保存资格相关 hook（BDPhotoBrowserBasicCell album_ban_save / feed_pic_ban_save / setAlbum_ban_save: / setFeed_pic_ban_save:，及 BDPhotoBrowserController 的 isChatProtection / isSecurity / privatePhoto / waterMarkText 等）。
- 仅沿已定位方法及其直接、可追溯的间接调用/配置读取路径检查，确认是否存在通过动态 key、间接函数或运行时配置读取该开关的路径。
- 对“动态 key”设定有限边界：只检查相关 hook 中可追溯的 key 构造、配置读取、间接调用链。若发现通用配置读取器，但无法证明它读取此 key，不得继续追查整个配置系统；记录“存在通用读取机制，未证实读取该 key”。
- 遇到无法界定的动态分发，记录 UNKNOWN，不得无限扩展。
- 不得扩大到全二进制无边界扫描；不得重扫 BDCustomMenuView 或 UIImageWriteToSavedPhotosAlbum。

### D4. 证据闭合与停止

- 若 D1–D3 均未发现消费者，停止，保留 OPEN/UNRESOLVED；明确写成“在 D1–D3 指定范围内未发现”，不得写成“全程序不存在”。
- 若发现任何消费者或条件分支，记录调用/引用链、关键地址、函数归属及证据类型后停止，不扩大扫描范围，不自行修改正式定性，提交证据供下一轮裁决。
- 不得把 NOT_OBSERVED 写成不存在；不得把配置共存写成因果关系。

## 停止规则（本轮必须遵守）

1. 若发现 key 的真实消费者及条件分支，记录后停止，不扩大扫描范围。
2. 若 D3 未发现动态 key / 间接函数 / 运行时配置路径，停止，保留 OPEN/UNRESOLVED。
3. 不做运行时测试，不触发保存，不拨动开关。

## 结论等级（每项结论必须标注，不得混用）

- DIRECT：直接观测。
- CORROBORATED：旁证支持。
- UNKNOWN：无法确认。
- NOT_OBSERVED：在明确检查范围内未观测到。
- 不得把 NOT_OBSERVED 写成不存在；不得把配置共存写成因果关系；不得把保存成功写成所有照片均可保存；不得把「没有找到」直接等同于「不存在」。

## 执行边界

只读补充。禁止修改代码、编译、新增 hook、修改配置、写入文件、触发保存或改变原版运行状态。不得将 switch_image_save_menu 标记为废弃、未实现或 OFF。本轮通过方案审查，但这不等于 048 R1 最终冻结批准，也不授予 R2 实施授权。

## 交付

新建 results/task-048-img-d.md：按 D1–D4 逐项写查到什么、没查到什么、什么仍不能证实；列出实际检查路径、方法签名、引用链、证据索引、未检查范围、阴性结果及其限制；每项结论按上节标注等级；末尾给出 switch_image_save_menu 的正式记录（沿用背景节口径，只更新有新证据的字段）与下一步建议。结果明确记录 task_id=048、task_revision=048-IMG-D。

## 补充说明（2026-12-03 18:26，Arue 纠正，仍适用）

- 聊天窗内的照片没有水印（原版与插件均无）。只有主页相册照片原版保存有水印、插件保存没有水印；本轮只为找寻保存照片的那个 key。本轮两次保存均为聊天照片，不涉及水印差异，不得据此得出水印相关结论；水印效应应在主页相册保存中观察，不属本轮范围。
