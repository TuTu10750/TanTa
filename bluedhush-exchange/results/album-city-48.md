# 076ALBUMCITY48 — 事件驱动恢复：去广告/同城/定位条/白块，不回周期巡检

- 代码仓：`TuTu10750/Ai-TuTu` 分支 `albumcity48` 最新 **`8b4e3f3`**（基线 EXP47 `6b7edcc`）
- 编译：Altare `sg-sgp08.altare.global:32641` Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套：deb 730,232 B `3fc6052ba0aabe8e637e3cc4c9eb4c34f9813292dca8404d285a7a3bb8d77583`；dylib 722,488 B `26e4eef0bc93729e866aed74c83d920e7622d223ddf58897b2e946cc2dc36895`；plist 76 B `8c97ffce…`
- Tag：`076ALBUMCITY48`=4、`076ALBUMCITY47`=0。清理：**5164 → 5155 MB ≈ 28.0%**（本轮实测）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `7024594f8140cb69d7fde088a3e54b12d52757e1`
  - builds/BluedHush.dylib `dea7420d21313881ccc4c4369630d73d0797cd4c`
  - builds/BluedHush.plist `43fd16e8f37ff754f2c2416d94fc65b65b059158`
  - results/album-city-48.md 首次 `c68e4008…`（回填在其后）

## 两沙盒认领（按内容标记）

- `ls /var/minis/mounts/` 后逐个看内容：
  - `/var/minis/mounts/01E1E4D0-1E96-4186-BE4B-B6B3DE426162` → **我们插件沙盒**：108 个 `BHOverlay-*.log`、`BHFlexTest.log`、`BHCache/`、`120159476DB.sqlite`。
  - `/var/minis/mounts/334B9464-8ACC-48C9-B36C-A0E3976B3510` → **原版沙盒**：`Documents/hooo`、`hooo.1`、`hush_local_store_v1.json`、`hush_*`，无 BHOverlay 日志。
- 两挂载只读比对，未改/未删/未写；结果只写结构/键名/计数，不写原文。

## §1 去广告事件拦截（Purify 形态）

- **拆门控**：删除 `BHSwitch_sweep_ui` 对 sweepNow 与 walk 的门控，键定义/默认值全删；pack strings `BHSwitch_sweep_ui` = **0**，`v46 sweep disabled` 不再存在（本轮 v48 无任何 sweep 开关）。
- 事件形态：`sweepNow` 由身边页 `viewDidAppear`（TGNearAppear）调用一次清理（数据钩 setAdmsArray/setOriginUserAdsArray 已有）；不再周期巡检、不 walk 全树。
- **诚实标注**：完整 Purify「didAddSubview 时点拦截 + 每拦截打一行事件日志」未逐点重写，本轮恢复的是「事件触发清理一次」，广告是否完全不露头待真机日志。

## §2 同城拦截

- 既有钩（early remove / p_removeSameCityFromLocalIndexTab / refreshUI hide-view / switchToSubpage guard）保持；`BHSwitch_no_samecity_ad` 已纳入启动状态行（`v48 switches … BHSwitch_no_samecity_ad=0/1`）。
- **未加逐钩命中日志**（时间不足，如实标未完成），同城是否消失待真机。

## §3 虚拟定位入口/定位条

- 数据层不回退：latitude/longitude/saveLocation 钩、prime host、builder 只读探针保持。
- **新增 `BHVLocBarReattachIfNeeded()`**：身边页 `viewDidAppear` 事件调用，检查 `gBar.superview!=keyWindow || hidden` 即重挂并打 `v48 bar reattach src=appear superview=…`；在位不打。**没有加回任何 NSTimer**（pack strings `NSTimer timerWithTimeInterval`=0）。
- 入口可达性未单独改（面板保持现状）。

## §4 白块事件校验

- 定版链未改（p_totalHeight 277→140 / header 透明 / 筛选钉位 / 白 backing）；校验触发改为身边页 viewDidAppear 事件跑 `sweepNow` 一次，不常驻 displaylink、不被任何 sweep 开关门控。
- 未回 contentInset/contentOffset、未动 bd_statusBar_H。

## §5 符号化与高度探针

- **heightRow 真删**：探针函数、装钩、日志全删；pack strings `heightRow` = **0**（白块合法 `bh_table_heightRow` 委托逻辑保留，但其日志行已删）。
- **崩溃栈落 BHOverlay**：NSException handler 打 `v48 crash exception/frame`（写 BHOverlay 日志）；SIGSEGV/SIGABRT/SIGBUS 写 `/tmp/bh_v48_crash.txt` 后恢复默认并重抛（不在信号上下文调 ObjC）。
- **未 strip 符号留存**：`/root/Ai-TuTu/projects/bluedhush/symbols/BluedHush.unstripped.dylib`（1,122,872 B，沙盒内，不推仓）。
- offset 映射（本轮布局，`llvm-nm -a -n` 取 ≤offset 最近导出符号）：432476/432264/431396/431272 最近符号均为 `___TGStep_block_invoke`（427508），delta +3.7–5.0KB，落在 **BHTarget.m 静态函数区**；本轮静态函数已 strip（仅 110 条导出），无法更精确到函数，如实写手段与限制。
- **每开关启动状态行**：新增 `v48 switches BHSwitch_no_samecity_ad=… BHSwitch_no_visitor_ad=… BHSwitch_read_receipt=… BHSwitch_secret_view_all=… BHSwitch_find_target=…`（子集，未做全量 19 开关，如实标未完成）。
- **切页类名行**：仅身边页 `v48 nav appear Nearby`；我的/消息/来访/主页/聊天 viewDidAppear 类名行**未做**（欠）。
- 三开关名残留核查：`BHSwitch_sweep_ui`=0、`BHSwitch_loc_bar_timer`=0、`BHSwitch_loc_panel_fx`=0 ✅。

### 全代码复搜表（本轮）

| 类型 | 位置 | 触发 | 事件驱动 |
|---|---|---|---|
| dispatch_after | BHTarget TGStep 链 | 访问节奏 | 半（链） |
| dispatch_after | TGCell sweep / 面板 0.27·0.32s | 点击/面板动画 | 事件 |
| NSTimer | 无（入口/定位条已删） | — | — |
| CADisplayLink | BHVLocPanel 水面（面板打开才起，默认关） | 面板 | 事件 |
| 通知 | 入口/定位条前后台 | 前后台 | 事件 |
| sweep/walk | BHRemoveSweep `sweepNow` 仅 nearby appear 调用；walk purge 已删 | 事件 | 是 |

## §6 未做（明确）

- 面板约束重写/逐卡核字/水波：单独一轮，本轮未动。
- 自动点赞冻结（禁用/天/0）；黄圆点未动。
- 候选响应层双份/静默 API/划线隐藏/每100提示/名单页：维持 EXP47 现状不回退。
- 同城逐钩命中日志、全量开关状态行（19 项）、四页切页类名行、完整 Purify 逐点拦截：未完成，如实列。

## §7 非回归

- 不闪退/无回退（EXP47 已真机确认，本轮未改回退相关），计数 1 起、主页来访不被返回逻辑未变；悄悄看/隐私相册/无水印/角标/黄圆点未改。

## §9 证据状态

1. **EXP48 真机日志仍缺**（冷启动身边→切我的/消息→回身边看定位条/同城/广告→开始计数→来访/主页/聊天）。
2. 本轮恢复三件事（广告不露、同城不出、定位条在）与白块校验是否成立：**未真机验证，不报已修**。
3. 崩溃：EXP47 已不闪退；本轮保留符号 + BHOverlay 崩溃栈，若再崩只发日志+崩前操作，不需 ips。
