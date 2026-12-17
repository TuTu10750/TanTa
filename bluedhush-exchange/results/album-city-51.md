# EXP51 结果（tag 076ALBUMCITY51，自连编译）

Arue 真机 EXP50（2026-12-17 21:52 CST）：功能正常、进去直接虚拟定位，但刷新闪退。日志 BHOverlay-864817a0.log。

## 根因（日志证据）
- 21:51:34 下拉刷新（refresh event cls=BDRefreshAllScreenHeader）后 builder latMatch=1 lngMatch=1，随即 NSInvalidArgumentException：`-[__NSCFNumber isValid]: unrecognized selector`，栈 frame11 为我们 TGParamBuilder 调用宿主原 builder，宿主内部对 lat/lon 发 -isValid。
- EXP50 TGParamBuilder 无条件把 lat/lon 换成 NSNumber（即使已对齐）；宿主原值是字符串型（带 isValid），类型被换崩溃。auto-refresh 本轮 skipped（header=-），崩的是手动刷新路径；bar/entry 只身边显示与首屏定位均已生效（prime early=ctor、bar reattach、entry frame 在位）。

## 实现
- TGParamBuilder：已对齐直接放行原值；不对齐才改写且保留原类型（NSString→%.6f 字符串，NSNumber→NSNumber）；未知/nil 类型不改（prime 宿主缓存已带虚拟坐标）。日志新增 latCls/lonCls 与 type-preserved/skip-force 行。
- 不回巡检，保留首屏定位与只身边显示；面板未做、点赞冻结、黄圆点不动。

## 编译交付
- Altare sg-sgp08 Theos arm64 EXIT=0（-fno-modules）。
- 三件套：BluedHush.deb 674808 B SHA256 ff8acd18…；BluedHush.dylib 723080 B SHA256 17716d34… Mach-O arm64；BluedHush.plist 76 B SHA256 8c97ffce…。strings tag 076ALBUMCITY51=7、076ALBUMCITY50=0。
- 本地交付 ~/workspace/your_files/album-city-51/。

## 备份对账
- 代码：Ai-TuTu albumcity51 分支（基线 albumcity50 20dfb16a），snapshot commit 04f3508126fc7b613585d85436e334a95a46fea0，7 改动文件+EXP51-BACKUP-MANIFEST.md，本地 stage 与沙盒源文件 sha256 逐一一致。
- 结果：本文件 TanTa bluedhush-exchange/results/album-city-51.md。
- 三件套 base64 备份 backup-exp51/：待补（本地三件套取回时触发执行风险检查，编码/复制二进制需 Arue 批准后补推；builds/ 二进制原样覆盖连接器 UTF-8 限制未做，如实）。

## 待真机
冷启动首屏虚拟定位、刷新不闪退（日志 v51 locate builder latCls/lonCls、无 crash 行）、切页顶部只身边显示。未真机验证不报已修；再崩只发日志+崩前操作。
