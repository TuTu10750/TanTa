# 任务 048 — UI 收尾（第四轮 A：只读核对，不改代码/不编译/不产 -48）

> 依据 048 第四轮 A 补充（GPT 审查第三轮「需补做」）。本轮仅只读核对 + 文档标注；不填标题、不改 HushSettingsRows.inc、不编译、不产 -48、不推 builds、不启 049。P0 已闭合不重复备份；AntiRecall 零变更；-47 冻结。

## 历史（前几轮，保留）
- 第一轮：P0 备份完成（project-48.tar.gz，SHA e46c1f13…，已推 project-sync/）；P1 曾因无原版源受阻；P2 定义指标未实现。
- 第二轮：按 key 直译被否 → 回滚；后获原版源 docs/p1-panel-labels.md。
- 第三轮：交付完整 116 行映射表 `results/p1-key-mapping.md`（唯一 67 / 候选 19 / 未匹配 30），未填代码未编译。

## 4A-1 映射冲突裁决（switch_spoof_lite ↔ switch_version_spoof）
- 事实：新表 switch_version_spoof=唯一匹配「伪装客户端版本」（docs 隐私与特权·资料透视，说明“让服务器按新版下发完整资料”）；switch_spoof_lite=候选匹配，diff 已注“与 version_spoof 都涉伪装需核对”。docs 全 9 组中「伪装客户端版本」**仅 1 个开关**，无第二个伪装类开关。工程中两 key 均独立存在（HushSettingsRows.inc 第63、94 行，均 TODO）。
- 两种可能：①两 key 对应同一原版设置项（重复实现/别名）；②对应不同功能、当前 spoof_lite 候选匹配错误。**当前无日志/代码/文档证据可区分**（无原版 key↔标签的直接对应表）。
- **裁决：两项均标记「映射冲突待裁决」，暂从 67 个可填项中剔除**（剔除 version_spoof；spoof_lite 本为候选不在 67 内）。裁决依据：单一原版标签 vs 两个工程 key，缺证据区分重复/别名/不同功能，故不保留一个为唯一、另一个候选而不解释。
- 待裁决需 Arue/Muse 补充：两 key 是否宿主真实不同的 UserDefaults 项、是否同效。

## 4A-2 分类变更记录（switch_read_receipt）
- 实际状态核对：第二轮 `p1-key-label-mapping.md` 中 read_receipt=已填「悄悄查看」；第三轮 `p1-key-mapping.md` 中 read_receipt=**唯一匹配「悄悄查看」**（并非候选，注：round4A task 描述“第三轮改为候选”与实际文件不符，以实际文件为准记录）。
- 第二轮为何判唯一：key=read_receipt（已读回执）、原版「悄悄查看」说明“对方看不到已读（对全部会话生效）”，语义高度一致。
- 第三轮是否发现新证据/反例：无新反例；原版「悄悄查看」「悄悄看全部」为两个不同开关，而「悄悄看全部」已由 key switch_secret_view_all 唯一对应（说明“同悄悄查看+无痕访问”），故 read_receipt 唯一对应「悄悄查看」不冲突。
- 「悄悄查看」原版说明能否明确对应本 key：能——均为“已读回执不可见”控制，语义一致。
- **结论：read_receipt 维持唯一匹配「悄悄查看」**（理由如上，非因“已填过”而维持，非无据谨慎降级）。若降候选，候选范围应为「悄悄查看 / 悄悄看全部」二者，但因 secret_view_all 已占「悄悄看全部」，故唯一锁定「悄悄查看」。

## 4A-3 确认可填数量
- 唯一匹配 67 项，剔除 4A-1 冲突项 switch_version_spoof 后，**实际可填 66 项**（read_receipt 经 4A-2 维持唯一，仍计入）。
- 66 项清单：float_ball, switch_nearby_signature, switch_anti_recall, switch_msg_heal, switch_stuck_send_heal, switch_flash_photo, switch_flash_text, switch_auto_select_photo, switch_album_grant, switch_flash_ad_skip, switch_nearby_album, switch_nearby_default_distance, switch_card_intel, switch_online_distance_sort, switch_screenshot, switch_read_receipt, switch_secret_view_all, switch_msg_timestamp, switch_chat_heart_off, switch_risk_user_block, switch_map_avatar_clear, switch_blacklist_unlock, switch_fair_exchange, switch_exchange_unlock, switch_privacy_unlock, switch_risk_login_bypass, switch_album_count_badge_visible, switch_local_vip, switch_virtual_location, switch_altitude_sim, switch_location_sim, switch_track, switch_license_bypass, switch_quick_phrase, switch_regret_auto, regret_auto_read_delay, switch_physical_track, switch_fold_coord, switch_fanpai, switch_skip_list, switch_spy_detect, switch_chat_gallery_ball, switch_legacy_auto_import, switch_vanished, switch_stalk, switch_avatar_long_press, switch_visit_clear, switch_viewed_strike, switch_block_device_upload, switch_bypass_jailbreak, switch_device_fake, switch_device_empty, switch_device_intercept, switch_bugly_off, switch_visitor_unlock, purify_live_entry, purify_set_items, purify_mine_vip, purify_block_call, purify_block_voice, purify_ad_sdk_load, purify_passby_tip, switch_hide_discover_tab, switch_hide_live_tab, switch_block_live_request, switch_purify_mine_page。
- 注：19 候选、30 未匹配保持原值；spoof_lite(候选)、version_spoof(冲突) 均不填。

## 4A-4 P2 四项只读检查（禁止写代码/加 hook/编译/真机）
1. 列表滚动配置：工程 grep decelerationRate/contentOffset/estimatedRowHeight 等 **无滚动加速参数配置**；仅 HushClasses.h/m 有宿主 `scrollViewDidScroll:` 方法声明（宿主类，HushSpy 对 RecentlyVisitorViewController 挂钩），非聊天列表加速配置。
2. 目标控制器/delegate：存在 `BDMessageViewController`（聊天 VC，工程已 hook 其 keyboard/checkSendScreenshotTip 等方法）；聊天消息流 `BDChatMessageManager`；但**聊天列表滚动 delegate 未在工程 hook**；`HushSettingsPanel` 是设置面板自身 UITableView，与聊天列表无关。
3. 已存在手势入口：工程有 `HushTabLongPressSettings`、`onLongPress:`、`gestureRecognizerShouldBegin` 等，但均针对**底栏/悬浮球/地图长按**，**不涉及聊天列表滚动**。
4. 非 hook 参数与动画配置：grep `UIView animate/animationDuration/CATransaction` 无有效配置（工程极少动画代码）。
- **结论（可行性调查，非实现批准）**：当前授权范围内**未确认可行的“无新增 hook”滚动加速实现路径**；实现“单次手势跨越行数翻倍”需**新增 hook**（拦截聊天列表 UIScrollView 滚动偏移/deceleration 等），并进行真机调参与防丢行（数据序列）验证。**当前阶段不实施。**

## 4A-5 定时器任务源及 11:01 旧任务执行原因核对（只读记录）
- 任务源机制：定时 job 的 `--command` 每轮跑 `bh-loop-check.sh` 实时拉取仓库 `instructions.md` 与 `.last_task`，prompt 判断“instructions 任务号 > .last_task 才执行”。因此任务号取自**实时 instructions.md**，比较基准是 `.last_task`；**不同时校验 job 自身 prompt 是否过期**。
- 现状（minis-scheduled list）：当前仅 `bluedhush-adaptic`(4363B0CE) 活跃，loop(1800s×∞)，nextFire 03:52Z；其余为历史 immediate/done/cancelled 的 subagent 或旧 once/cron 任务（A8E5BF19/0BCC9799/4411E5BB/09BD18FC 等），无第二个活跃定时。
- 11:01 旧任务执行原因（据现有证据推断，无逐秒触发日志，标注为推断）：10:49 推送第三轮前，存在早前创建的定时 job（携带旧版 prompt/流程）；其每轮以“instructions(048) > .last_task(047)”判为执行，遂按旧 prompt 流程重复执行“第二轮任务”，表现为旧任务被重复执行——根因是**旧 job 未及时清除 + 判据用 .last_task 而非 job 内容版本 + job prompt 过期**，非排队丢失。**现该批旧 job 均已 done/cancelled，无活跃残留。**
- 当前执行器确认：现仅 bluedhush-adaptic（通用 prompt“按实时 instructions 执行最新任务”），未见重复触发或旧任务残留；本轮（手动）已确认只执行第四轮 A。
- 边界：11:01 具体触发源无独立审计日志，以上基于当前定时列表 + 已知操作推断，最终回滚/零净变更已正确，但**执行过程审计不能仅凭最终状态**，特此区分记录。

## 4A-6 旧映射表标记
- 已在 `results/p1-key-label-mapping.md` 顶部加注：「⚠️ 已被 results/p1-key-mapping.md 替代，不再作为当前映射依据…」，**保留原 5 列内容与历史状态不删**；后续标题填充只引用 p1-key-mapping.md。是否清理历史文件由 Arue 决定，本轮不删。

## 复核
- 本轮**无代码修改、无编译、无新 hook、无 -48、未推 builds、未启 049**。
- HushSettingsRows.inc 与 P0 备份一致（未填标题）；AntiRecall.m / Snapshot.m / Tweak.x 三文件零改动（-47 冻结）。
- 结论：4A 只读核对完成；4B（填标题+试包）待 4A 审查通过后再推，本轮不做。
