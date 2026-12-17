# EXP61 result
顶部文字进入即显示：BHTargetInstall+BHVLocBarInstall 从 ctor 1.5 秒延迟提前到 ctor 立即安装（幂等），DidBecomeActive 与 ctor-async 一次性 ensure 入口+定位条，无周期巡检。
根因日志：01:59:02 启动，首个 entry/bar 01:59:06 src=layout，首屏 appear 被延迟钩子错过，需点击/滑动触发 layout 才显示。
三件套 deb 685738 / dylib 773152 / plist 76，tag61=7 tag60=0。base64 备份 backup-exp61/，还原 SHA256 一致（见 manifest）。
面板完善本轮只做互动预览（exp61-panel-preview.html/png），未改面板代码，待 Arue 体验确认。
builds/ 二进制原样覆盖仍受连接器 UTF-8 限制。
