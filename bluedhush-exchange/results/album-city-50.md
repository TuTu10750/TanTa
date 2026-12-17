# EXP50 结果（tag 076ALBUMCITY50，自连编译）

Arue 真机 EXP49（2026-12-17 21:40 CST）：都有、功能生效；进去需手动刷新才定位到虚拟位置；顶部文字（虚拟定位开/地址/痒了么）原本只身边页，现在所有页面都有（来访/聊天/我的）。

## 根因（日志 BHOverlay-364d4c64.log，1916 行）
- 首请求不对齐：prime host 21:37:48，但首个 locate builder 21:38:02 才出现（手动刷新时，refresh event 同秒），latMatch=1；此前 setUser/adapter 已用缓存/真实位置渲染。安装在 %ctor 后 dispatch_after 1.5s，宿主首请求早于钩/prime。
- 顶部全页面：切页时 Nearby willAppear 先 hide（topVC=Session/Mine），紧接着 Nearby viewDidAppear/layout 在转场中误触发 TGFirstScreen 无条件 re-show，离开后无 hide 事件。截图来访/聊天/我的均有定位条+痒了么。

## 实现
1. 冷启动首请求即虚拟坐标：%ctor 立即 BHVirtualLocationInstall+BHVLocPrimeHost（不等 1.5s）；install/prime 幂等守卫，prime 判开关。param builder 开关开+已设点时强制 lat/lon 入参为虚拟值并打 v50 builder forced 行，gBuilderAligned 标记。首个 Nearby appear 若 builder 未对齐，自动 mj_header beginRefreshing 一次（v50 auto-refresh once），不需手动刷新。
2. 顶部只身边页：bar EnsureVisible 严格 vis==1 才显示，vis!=1（其他/不确定/转场）hide；bar 初始 hidden。entry show 严格 TGIsNearby(topVC)。TGFirstScreen 非身边 top 直接 hide。新增 Nearby viewWillDisappear/viewDidDisappear hide（own method 优先，无 own 时 UIViewController willDisappear fallback 且仅 Nearby 自身触发）、其他页（Mine/Session/Home/Visitor 等）own viewWillAppear hide、pageAppear hide。事件驱动，不回周期巡检。
3. 面板未做，自动点赞冻结，黄圆点不动。tag 字符串 076ALBUMCITY49 残留清零（CityRemove/Secret/VLocPanel）。

## 编译交付
Altare sg-sgp08，THEOS=~/theos，make package FINALPACKAGE=1 DEBUG=0 ARCHS=arm64 -fno-modules -j2，EXIT=0。磁盘 28%。
- BluedHush.deb 675676 B sha256 9dd0c3a6e8b857ad4dbf58216948ad771f7e7a738e97c2cd47c80f640065e14e，Debian package
- BluedHush.dylib 723072 B sha256 9beb4647f781a84637105db82412a16930e80fee755853e712acb4276a089dd8，Mach-O arm64，strings tag50=7 tag49=0
- BluedHush.plist 76 B sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
本地 ~/workspace/your_files/album-city-50/

## 备份对账
- 代码：Ai-TuTu albumcity50 分支（基线 albumcity49 1c4d3d8a），snapshot commit 20dfb16a24062b6965643e11ac603313c62d0668，7 改动文件+EXP50-BACKUP-MANIFEST.md。沙盒本地 commit 8132dd82。
- 三件套：TanTa bluedhush-exchange/backup-exp50/ base64 备份+plist+README，还原 sha256 一致。连接器 snapshot 仅 UTF-8，builds/ 二进制原样覆盖未做（如实）。
- 结果：本文件 TanTa bluedhush-exchange/results/album-city-50.md。

## 缺项/待真机
冷启动首屏是否免手动刷新即虚拟位置、切来访/聊天/我的顶部文字是否消失、回身边是否恢复，真机判，不报已修。日志看 v50 prime/builder forced/auto-refresh、bar/entry hide、nav willDisappear/willAppear。面板约束、候选双份、静默 API 未做。
