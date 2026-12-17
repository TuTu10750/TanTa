# 076ALBUMCITY47 — 拆自创巡检（周期 sweep/walk/heightRow/timer 删除）+ 崩溃日志

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP46（`211c576`），分支 `albumcity47` 最新 **`6b7edcc`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套：`BluedHush.deb` 730,262 B `ac0842b60990a8c7cf9b595df440e9f90fbbc167dad106cc672effdd92b453e6`；`BluedHush.dylib` 722,432 B `cfc46006b90dae5c61cd5f336f9fa1ff16519e714cb2e51303d1aacc469fc61d`；`BluedHush.plist` 76 B `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY47`=4、`076ALBUMCITY46`=0。清理：**5161 → 5153 MB ≈ 28.0%**（本轮实测）。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `fa7c694c22f886676e4a5e654e668708e438bdfd`
  - builds/BluedHush.dylib `3bc0b7a4b90672c3b7849fbe6837a4485fc767af`
  - builds/BluedHush.plist `8f38788b5fb24d7c3f452d96992f1fb9c025baf5`
  - results/album-city-47.md 首次 `ca1bc8b7304a943c7889854a6d0a20dcf5eefd96`（回填在其后）

## 两沙盒认领（按内容标记，不靠旧名）

- 先 `ls /var/minis/mounts/`，再逐个看内容：
  - `/var/minis/mounts/A3F0BD52-B150-4F9B-83A7-0F133FF55C62` → **我们插件沙盒**：107 个 `BHOverlay-*.log`、`BHFlexTest.log`、`BHCache/`、`120159476DB.sqlite`。
  - `/var/minis/mounts/334B9464-8ACC-48C9-B36C-A0E3976B3510` → **原版沙盒**：`Documents/hooo`、`hooo.1`、`hush_local_store_v1.json`、`hush_*`，无 BHOverlay。
- 只读比对：未改/未删/未写临时文件、未复制原文；结果只写结构/键名/计数。旧路径 `82775BB2…` 本轮不存在，按标记认领成功。
- 原版 `hush_local_store_v1.json` 顶层 11 键，`runtime_nt_find_target_config` 9 键（last_target_count/visit_interval_ms/silent_run/skip_recently/skip_time_value/skip_time_unit/skip_shadow/skip_manual_visited/visit_online_only），与我们九键语义一致。

## §1 删/关清单

| 项 | 状态 | 证据 |
|---|---|---|
| heightRow 高频探针 | 装钩删除（`BHProbeInstallOne(topFix, heightForRow…)` 注释）；白块 delegate 合法保留 | 周期探针不再装 |
| walk purge | 删（walk 内 purgeResidual 整段移除） | strings `walk purge`=0 |
| sweep 周期 | 删：`BHRemoveSweep +install` 直接 return，不装 didAddSubview/通知/安装即跑；`sweepNow` 仅身边页 viewDidAppear 事件调用 | `v47 periodic sweep removed`；`BHSwitch_sweep_ui` 键仍在但机器已拆 |
| 入口 NSTimer | 删，改 didBecomeActive 通知刷新 | 无 timer 创建 |
| 定位条 NSTimer | 删，改前后台通知刷新 | strings `NSTimer timerWithTimeInterval`=0 |
| 面板 displaylink | 未常驻（面板打开才启动，默认关），本轮未改 | `BHSwitch_loc_panel_fx` 默认 NO |
| 多层 dispatch_after | TGStep 链仍在（访问节奏），**未拆** | 如实标 |
| 盲 nav 探针 | tabselect 钩安装删除 | 无 install 串 |
| 崩溃日志 | NSException 打 `v47 crash exception/frame`；SIGSEGV/SIGABRT/SIGBUS 写 `/tmp/bh_v47_crash.txt` 后恢复默认 | 包内 `v47 crash`/`v47 signal` |

## §2 事件驱动去广告/白块

- sweep 拆除后，白块只在身边页 viewDidAppear 跑一次 `sweepNow`；**事件化去广告未完整重写**（本轮到删周期为主）。白块定版链未改，真机是否回归待验。

## §3 照做清单（部分完成）

1. 候选源：**未改响应层双份**，仍 setUser + adapter 判类探针；原版 164/164 未达成。
2. 收集判定：现有跳过规则保留（访问段未拆）。
3. 访问：1500ms、success 才计数、每开始 0 保持。
4. 补页：footer 现有；静默 API 未实现。
5. 定位先行：prime host 保留；四时刻顺序未收口。
6. 配置：九键一致；skip_list 缺 avatar_url。
7. 切页零 UI：sweep/walk/timer 已停，入口/面板/白块仍 topVC 门控；真机未验。

## §4 符号化/日志

- 崩溃：NSException 栈 + 信号落盘 `/tmp/bh_v47_crash.txt`（async-safe write）。
- **未保留本轮未 strip dylib**；沙盒旧符号文件 `symbols/BluedHush.unstripped.dylib` 属 EXP44，不能映射本轮 offset（如实写）。
- 每开关启动状态行、切页类名行：**本轮未做**（欠）。

## §5 未做

- 面板约束重写/逐卡核字/水波：按任务书本轮不做，单独一轮。
- 自动点赞冻结（禁用/天/0）；黄圆点未动；划线/隐藏、每100提示、名单页未做。

## §6 非回归

- 悄悄看/虚拟定位/隐私相册/闪图未改；计数 1 起/主页未退回保持。
- **风险**：周期 sweep 拆除后白块/去广告可能露头，事件化未完整，如实报。

## §8 证据状态

1. EXP47 真机日志（切我的/消息各停 10 秒）：**仍缺**。
2. ips 不再索要；再崩看 `v47 crash` 栈行 / `/tmp/bh_v47_crash.txt` + 崩前操作。
3. 崩溃是否根治：**未验证，不报已修**。