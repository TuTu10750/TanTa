# EXP52 结果（tag 076ALBUMCITY52，自连编译）

Arue 真机 EXP51（2026-12-17 22:11 CST）：不闪不报错；未开始跑顶部残留上次目标；开始原创自动点赞，做好后再重装面板。22:16 补：分类球寻找改名「痒了？」。

## 证据链（宿主 7.50.3 二进制 objc 元数据 + 反汇编）
- `BDDynamicHttpRequest -markLikedForDynamicWithID:type:isFromCircle:img_id:success:failure:` 存在，编码 `v60@0:8@16Q24B32@36@?44@?52`；`BDDynamicCell -zanPressed:isDouble:` 存在。
- 动态列表：`BDDynamicHttpRequest -getMyDynamicListWithID:pageNumber:success:failure:` 编码 `v48@0:8@16Q24@?32@?40`；反汇编端点 `ticktocks/users/%@/timeline`，成功回调转 `DynamicModel`（data 数组）。
- 已赞判断：`Dynamic` 模型 `feed_id`(NSString)、`iliked`(int)、`type`(NSString)、`liked`(NSArray)。

## 实现
- 访问成功回调后才点赞（原探针在访问前打 unconfirmed）：冷却内不重复点并标注；拉动态列表，无动态跳过；有动态取首条 feed_id/iliked/type 调 markLiked；已赞仍再点一次；只有 success 回调才计数、写冷却时间、首次弹「自动点赞已生效」自动消失；failure/列表失败/异常如实标注点赞失败/未确认，不假报。
- 面板自动点赞卡解冻：可交互、输入+时/天切换、计数（已点赞为本进程确认数，冷却中按记录算）。面板重装本轮不做。
- 闲置进度残留：未运行（state=0）进度文案强制清空，入口只显示「痒了么？」。
- 分类球寻找改名「痒了？」（BHOverlay short）。
- 不回周期巡检，黄圆点不动。

## 编译交付
Altare Theos arm64 EXIT=0。deb 676708 B SHA256 ae5a674c…；dylib 739600 B SHA256 19d44a38… Mach-O arm64；plist 76 B。strings tag52=7、tag51=0。本地 ~/workspace/your_files/album-city-52/。

## 待真机
冷启动顶部无残留目标；分类球显示「痒了？」；开跑后日志 v52 like list/dynamic/success，首次成功弹「自动点赞已生效」；无动态/冷却/失败标注如实；面板卡可改时/天与数值。未真机验证不报已生效。
