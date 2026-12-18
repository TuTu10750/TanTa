# EXP65 结果
Arue反馈：启动图还在、高光全屏扫、字体太粗、面板无液态反射感。
根因：面板 clipsToBounds=NO（阴影）且高光层无遮罩；等待Logo日志已抑制，残留为其他窗口层。
修法：clip container 裁剪涟漪/高光；字重降 Medium/Regular；UIGlassEffect+反射带+rim；BHLaunchSweep 事件清扫。
三件套 deb 690850 2f8a1dab / dylib 790192 ebb890ee / plist 76 8c97ffce，tag65=7 tag64=0。待真机。
