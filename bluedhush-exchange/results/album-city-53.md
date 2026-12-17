# EXP53 结果（tag 076ALBUMCITY53，自连编译）

Arue 真机 EXP52（2026-12-17 22:25 CST）：提示点赞异常未生效，无动态跳过正常。日志 BHOverlay-60cddc75.log。

## 异常根因（日志证据）
- 有动态两次（uid 尾 0935/cc2c）：`v52 like dynamic feed=80e0/80e2 iliked=0 type=0 dynCls=Dynamic` 后立即 `v52 like exception=-[NSTaggedPointerString longValue]: unrecognized selector`；无动态四次正常跳过。
- 抛异常的是我们自己的探针钩 `TGLikeEntry`（拦截 markLikedForDynamicWithID:…）：对 NSString 型 feed_id 调 `[did longValue]`，NSString 无此方法，还没进宿主原方法就抛，被 TGLike 的 @catch 标「未确认（点赞异常）」。不是宿主参数问题；type=0、img_id=nil、isFromCircle=NO 本轮尚未真正送达宿主验证。

## 实现
- 探针钩改 `TGFeedHash` 安全转换（NSNumber 取值、NSString 取 hash 脱敏），探针日志全包 @try，永不阻断宿主调用；日志升级 `v53 like probe entry feed= didCls= type= circle= imgCls= img=`，手动点赞与自动点赞参数可对照。
- `v53 like dynamic` 增 feedCls 证据行。其余点赞逻辑不变：只有 success 回调才计数/写冷却/首次弹「自动点赞已生效」，失败如实标注不假报。
- tag 52→53。不回周期巡检，黄圆点不动，面板重装未做（排自动点赞生效后）。

## 编译交付
Altare Theos arm64 EXIT=0（-fno-modules）。deb 677412 B SHA256 6b34e454…；dylib 739600 B SHA256 59ad611b… Mach-O arm64；plist 76 B SHA256 8c97ffce…。strings tag53=7、tag52=0。本地 ~/workspace/your_files/album-city-53/。

## 备份
代码 Ai-TuTu albumcity53 分支；结果 TanTa results/album-city-53.md；三件套 base64 TanTa backup-exp53/（连接器仅 UTF-8，builds/ 二进制原样覆盖未做）。

## 待真机
开跑有动态时日志 v53 like probe entry/success、无 exception 行，首次成功弹「自动点赞已生效」；无动态跳过保持；手动点一次赞看 probe 参数对照。未真机验证不报已生效。
