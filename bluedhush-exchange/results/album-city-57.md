# EXP57 结果（tag 076ALBUMCITY57，自连编译）
Arue 真机 EXP56：直播卡提示、不闪手点赞不闪、动态识别误报无动态、重复访问同几人。
根因：①直播卡为身边列表插入行（911人看直播），无拦截。②动态 88 次全 no-dynamic respCls=DynamicModel，收集只认猜测键+纯数字 feed_id，包装层未展开。③候选仅 users=18，footer 对空表操作 refreshed rows=0 后 gRow=0 循环同批。
实现：①handleTableCell 文案看直播事件拦截 markTarget NearbyAd。②TGCollectDynamics 递归全部属性、非数字 feed_id 可认、no-dynamic 打 props。③本轮 gRunVisited 去重、真表 footer fill（滚底+mj_footer）、无新候选等待 TGAddUser 唤醒。不回巡检。
三件套 deb 681442 sha256 58394411.. / dylib 739888 sha256 d4460250.. / plist 76。tag57=7 tag56=0。待真机：直播卡不出现、有动态点最新一条、不重复访问自动翻页。
