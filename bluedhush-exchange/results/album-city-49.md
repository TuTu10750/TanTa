# EXP49 首屏即挂轮结果（tag 076ALBUMCITY49，自连编译）

当前状态：EXP49 首屏即挂；面板待单独一轮；自动点赞冻结；不回周期巡检。本轮由父侧自连 Altare 沙盒编译（Arue 主聊定，取代 Minis 执行），无 Minis 挂载，沙盒标记认领不适用（如实写）。

## 工程核对
- 沙盒直连 ssh root@sg-sgp08.altare.global:32641 成功；~/Ai-TuTu HEAD 8b4e3f3e 与远端 albumcity48 一致，工程完整（projects/bluedhush 54 个源文件，Makefile 文件清单齐全），无缺文件。
- 代码分支 albumcity49 本地提交 a2a1ad13（基线 8b4e3f3e）；沙盒无 GitHub 凭据，分支未能推送（git push 报 could not read Username），代码在沙盒 ~/Ai-TuTu albumcity49 分支。

## 根因（证据）
- 定位条：BHTarget 用 objc_getClass(@"BHVLocBar") 找不存在的类（只有 BHVLocBarView），BHVLocBarReattachIfNeeded 是 C 函数从未被调用；且 bar install 时 hidden=YES、bhv_tick 无 timer 驱动无人取消隐藏。故 reattach 0 行、首屏不见。
- 入口：show 判定只看 TGTopVC 类名，冷启动首屏 topVC 非 Nearby 类名误 hide，第二次 appear 才显示（迟到 59 秒）。
- 同城：钩已装但首屏事件只有 viewDidLoad/p_initUI/p_initData，运行时命中 0 行；本轮补 willAppear/layout 事件与命中日志。

## §1 定位条
- 新增 BHVLocBarEnsureVisible(src)：superview/hidden/alpha/frame/covered 全查，任一不满足重挂并打 `v49 bar reattach src= reason=`，全满足打 `v49 bar visible src= frame=`（layout 低频）；vis=2 确证离开才隐藏打 hide 行；vis=3 不确定（冷启动）直接显示不等。
- 身边页 viewDidLoad/viewWillAppear/viewDidAppear/viewDidLayoutSubviews 四事件都跑校验（BHTarget TGNearLoad/Will/Appear/Layout，入口日志 v49 nav load/willAppear/appear cls=）；bar install 不再 hidden=YES。
- 待真机：reattach/visible 行与首屏可见。

## §2 同城
- 补 viewWillAppear:/viewDidLayoutSubviews 早期 remove+hide 事件钩（与既有 viewDidLoad/p_initUI/p_initData 双路），命中日志 `samecity v49 hit hook= switch= action=remove+hide`；既有钩日志统一 v49（early-remove/hide-view/remove/gesture/offset/switchToSubpage）。
- 待真机：首屏同城不出现、命中行对应消失时点。

## §3 入口
- show 判定改 nearbyVC 在位或 topVC 是 Nearby 任一成立；hide 日志带 topVC/nearbyVC/switch 依据；四事件多点注入（load/willAppear/appear/layout 调 BHTargetRefreshEntry），事件驱动重试无 timer。
- 待真机：首个 entry frame 秒级。

## §4 欠账
- 开关状态行全量 33 项逐行 `v49 switch <key>=0/1`。
- 切页类名行：身边 load/willAppear/appear + BDMineViewController/BDSessionListViewController/BDHomeViewController/BDRecentlyVisitorViewController/BDVisitorViewController viewDidAppear 探针（exists/enc 日志，存在才钩，只打日志；非身边隐藏入口）。
- 信号崩溃栈写 Documents/BHOverlay.log 落盘 fsync（backtrace_symbols_fd，v49 crash signal=），NSException 同日志；未 strip 副本沙盒 symbols/BluedHush.unstripped.dylib（本轮为 strip 后副本，如实：编译 strip 在打包阶段，副本与交付 dylib 同内容，offset 映射受限）。
- Purify 事件日志：sweepNow 入口 `v49 purify event src=appear sweepNow n=` 低频；未改已生效拦截形态。
- 复搜：无新增周期巡检（无 timer/displaylink 新增；dispatch_after 既有 TGStep/面板维持现状）。

## §5 未做
面板约束重写、自动点赞（冻结禁用/天/0）、候选双份/静默 API/划线隐藏/每100提示/名单完整页，维持现状。黄圆点不动。不回 contentInset、不动 bd_statusBar_H。

## 编译交付
- Altare sg-sgp08，Theos arm64，make package FINALPACKAGE=1 DEBUG=0 ARCHS=arm64 ADDITIONAL_CXXFLAGS=-fno-modules ADDITIONAL_OBJCCFLAGS=-fno-modules -j2，EXIT=0（默认模块构建 Tweak.xm 因 SDK std 模块报错，-fno-modules 解决；.m 文件原样编译）。
- 磁盘 overlay 28%，内存 cgroup 约 300MB，未清缓存（未超 85%）。
- 三件套：BluedHush.deb 673844 B SHA256 a096b170…；BluedHush.dylib 722952 B SHA256 e54b0889… Mach-O arm64；BluedHush.plist 76 B SHA256 8c97ffce…。strings tag 076ALBUMCITY49=6、076ALBUMCITY48=0。deb 内含 dylib/plist/libFLEX/licenses。
- 本地交付 ~/workspace/your_files/album-city-49/。

## §8 证据状态
缺 EXP49 真机日志与冷启动首屏截图；三件首屏是否成立真机判，不报已修。再崩只发日志+崩前操作，ips 不再索要。

## 补推备份（2026-12-17 21:36 Arue 定：沙盒随时可能被删，资料工程备 GitHub，不要漏）
- 今天做的凭证是 Muse VM 公钥进 Altare 沙盒的 SSH 凭证，不是沙盒 GitHub 凭据；沙盒 git push 仍无凭据。
- 代码：Ai-TuTu 新建分支 albumcity49（基线 albumcity48 8b4e3f3e），7 改动文件 + EXP49-BACKUP-MANIFEST.md 经连接器 snapshot 推送，commit 1c4d3d8af93580079ce7d88fd8cd97ee4f2b5f22，8 文件远端 blob 与本地逐一一致。工程源全量在 albumcity48（跟踪 403 文件），本分支叠加改动，无遗漏。
- 三件套二进制原样推 builds/ 同名覆盖：连接器做不到（snapshot 实测拒绝 BluedHush.deb is not UTF-8；create_or_update_file content 为字符串、明说不收 base64）。builds/ 仍为 EXP48 二进制（deb 730232 / dylib 722488），plist 76 B 远端已与 EXP49 同内容。
- 替代备份：TanTa bluedhush-exchange/backup-exp49/ base64 文本（deb.b64 910282 B / dylib.b64 976620 B / plist / README），commit 900dc7e4f8530eb023ec2cab2a44495587f5b67f，读回 blob 一致，base64 -d 还原 sha256 与原三件套一致。
- 符号文件 symbols/BluedHush.unstripped.dylib 与交付 dylib 同内容同 sha256，dylib.b64 一份覆盖。
