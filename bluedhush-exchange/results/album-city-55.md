# EXP55 结果（tag 076ALBUMCITY55，自连编译）

Arue 真机 EXP54：打开后没开启功能，手动点赞直接闪退。日志 BHOverlay-95155581.log（916 行）。

## 根因（日志证据）
- 末两行 23:06:22 v54 like probe entry（type=0 circle=0 img=nil feed 为 NSTaggedPointerString）、23:06:23 v54 like probe success 后日志终止，无 crash/exception 行。功能未开启也闪，唯一干预手动路径的是点赞探针钩。
- 探针审查：TGLikeEntry 包装 ok/bad block（EXP54 已 copy）再调原方法；success 日志后调用宿主原 success block 时进程终止。copy 未根治，包装层本身是嫌疑。
- 最稳路子：拆掉点赞探针钩。自动点赞直调宿主 markLiked 方法、不需要钩；手动路径零干预。

## 实现
- 删除 TGLikeEntry/origLike/TGFeedHash 与安装点，hooksw like=0 actual like 位=0；启动日志 v55 like probe hook removed manual-path untouched。
- 自动点赞保留：响应码核验 + 回查同 feed iliked==1 才计数/写冷却/弹「自动点赞已生效」，未确认如实标注，不假报。日志 v54 like 改 v55 like。
- tag 54→55 全量。不回巡检，黄圆点不动，面板未做。

## 三件套
Altare Theos arm64 EXIT=0，strings tag55=7 tag54=0，like probe entry 字符串 0。
- BluedHush.deb 677950 B SHA256 796540e5…
- BluedHush.dylib 739624 B SHA256 2515d5b6… Mach-O arm64
- BluedHush.plist 76 B SHA256 8c97ffce…
本地 ~/workspace/your_files/album-city-55/。

## 备份
代码 Ai-TuTu albumcity55 分支；结果 TanTa results/album-city-55.md；三件套 base64 TanTa backup-exp55/。builds/ 二进制原样覆盖仍受连接器 UTF-8 限制未做。

## 待真机
功能未开启手动点赞不闪；开跑有动态 v55 like resp/verify iliked=1 后才弹提醒、主页实际点上。未真机不报已生效。
