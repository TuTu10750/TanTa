# EXP54 结果（tag 076ALBUMCITY54，自连编译）

Arue 真机 EXP53：点赞成功提醒但主页动态实际没点上；手动点赞闪退。日志 BHOverlay-e644d3d9.log。

## 根因（日志证据）
- 自动与手动 probe 参数一致：type=0 circle=0 img=nil feed 为 NSString，参数形态无差异。
- 假成功：success 回调未核响应码、未回查 iliked 就计数+弹「自动点赞已生效」。
- 手动闪退：日志末行 probe success 后终止、无 crash 行；探针把栈 block 传给宿主异步回调，回调时悬空。

## 实现
- 探针 ok/bad block 改 copy 后传宿主，手动路径不悬空。
- success 先核响应码（code/status 非 200/0 不计数），再回查动态列表同 feed iliked==1 才计数+写冷却+弹提醒；回查未点上/失败如实标注「♥ 未确认」，不假报。
- tag 53→54。不回巡检，黄圆点不动。

## 三件套
Altare Theos arm64 EXIT=0，strings tag54=7 tag53=0。
- BluedHush.deb 678720 B SHA256 2bd96309…
- BluedHush.dylib 739640 B SHA256 9329918a… Mach-O arm64
- BluedHush.plist 76 B SHA256 8c97ffce…
本地 ~/workspace/your_files/album-city-54/。

## 待真机
开跑有动态：日志 v54 like resp/verify iliked=1 后才弹提醒；主页动态实际点上；手动点赞不闪。未真机不报已生效。
