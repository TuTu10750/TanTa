# DETAILED-PROGRESS-EXP143（076ALBUMCITY143，2026-12-19）

> 接手读：TanTa `bluedhush-exchange/HANDOFF.md` §1（EXP143）→ 本文档 → 源码 Ai-TuTu `albumcity143` 分支 `projects/bluedhush/`（基于 `albumcity142`）。

## 1. 问题
聊天页系统截图**空白**。用 FLEX 看视图层级发现聊天页 `PrivateChatViewController` 顶层有一个**全屏 `BDSecurityView`**（frame 0,0,440,956，secure 层，无子视图，盖在最上层）。系统截图时这块被渲染成空白/黑，把下面真正的聊天内容(BDMessageTableView，是其兄弟节点)全遮住。

## 2. 根因
`BDSecurityView` 是宿主的"安全层容器"。就算我们把 `secure_updateSecure:` 阻断、`mHackView` 恒 nil（原有 BHScreenshotFix 已做），这个**空壳 BDSecurityView 本身仍是 secure 层**，在截图里渲染为空白覆盖全屏。空的 secure 层没有内容却会遮住下面 => 截图空白。

## 3. 修法（BHScreenshotFix.m）
新增 `sf_fixEmpty`：
- 判定 `sf_isEmptyShell(v)`（无真实子视图=空壳）。
- 截图开关 `BHSwitch_screenshot_off`（BHAllKeys 默认 @YES）开时：空壳 → `hidden=YES; alpha=0`；用 associated flag 记录是我们隐藏的。
- 若之后该 view 变成**非空**（私密照片/视频的真实安全容器）→ 恢复 `hidden=NO; alpha=1`，不误伤。
- hook 点：`BDSecurityView -layoutSubviews`、`-didMoveToWindow`（宿主每次布局/入窗都重新判定），并在原有 `-secure_updateSecure:` 阻断分支里也调用。
- 只对 `BDSecurityView` 自身挂钩/加方法，不对 UIView 全局 method_setImplementation；`secure_addSubview:` 内容转发未吞（图片视频仍可点）。

## 4. 关键铁律（沿用）
- 写替换前核 type encoding；入口日志；原版 dylib 不推公开仓库。
- 只改 BDScreenshotFix（+SWTAG）；不动其他核心/定版段。

## 5. 产物
- tag `076ALBUMCITY143`；deb 885420 `5fc3ee5e…`、dylib 1259720 `c415084d…`、plist 76。
- 源码 Ai-TuTu `albumcity143`；结果 `results/album-city-143.md`；三件套 `builds/`。
- 编译：`export THEOS=/root/theos && make package MODULESFLAGS= ARCHS=arm64 DEBUG=0 FINALPACKAGE=1 -j2`。

## 6. 待真机
- 聊天页系统截图能看到聊天内容（不空白）。
- 私聊图片/视频仍可点（secure_addSubview 未回归）。
- 私密照片/视频相册安全容器正常（非空不隐藏）。
- 旧功能无回归。
