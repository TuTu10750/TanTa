# EXP58 结果（tag 076ALBUMCITY58，自连编译）
Arue 真机 EXP57：有动态识别无动态、重复访问同几人；追加去掉身边页推荐用户横条（想要聊天…此刻在线等你say hi+横滑头像）。
根因：①动态 23/24 次 data 空数组（props=data:__NSArrayM(0)），且唯一成功回查 iliked=1 被 liked=-999 哨兵误杀报未确认；请求对象 alloc/init 未用宿主 sharedInstance（类表 BDDynamicHttpRequest +sharedInstance）。②候选仅 users=26（显示过的 cell），adapter list=66/grid=22 未合并；gRow 游标+重启清零导致重复。③推荐横条无拦截。
实现：①sharedInstance 请求，uidStr/NSNumber × page0/1 四策略重试到有动态，dynHint 日志；回查 iliked=1+响应200 即确认。②insert 钩捕获 adapter 合并 listArray+gridArray，扫描选首个未访，gSessionVisited 跨重启去重（长按清除清），pagefill 有界重试 8 次。③BHRemove 表/集合 cell 文案拦截推荐横条。不回巡检。
编译 make package ARCHS=arm64 MODULESFLAGS= FINALPACKAGE=1。
三件套 deb 681590 sha256 6afbb00a.. / dylib 740088 sha256 3969f0bf.. / plist 76。tag58=7 tag57=0。
备份 Ai-TuTu albumcity58 da9087b3，TanTa backup-exp58 base64 还原 SHA 一致。builds/ 二进制原样覆盖仍受连接器 UTF-8 限制。
待真机：有动态真点最新一条且提醒后主页已赞、不重复访问自动翻页、推荐横条不出现、直播卡不出现、手点赞不闪。
