# EXP76
Visitor top VIP cards unlock (经常看你16人/互相看过56人 VIP badge may stay; tap should show full, no blur, no member gate) + bottom mask source cut (dump BDVisitBottomView frame(0,642,440,314) hidden=0; WKCompositingView 410x112 is chart, untouched).
Evidence: orig BDPrivilegeService +canGotoSecondLevelViewWithPid: B24@0:8q16 imp0x11c4a0 switch_local_vip->return1; +needToBuyPrivilege:sender: v32@0:8q16@24 buy-UI entry; orig BDVisitBottomView initWithFrame: imp0x13aed4 returns nil when enabled.
EXP76: canGotoSecondLevel -> YES when no_visitor_ad/privilege_all/local_svip; needToBuy intercepted no buy UI; BDVisitBottomView initWithFrame -> nil + layout/didMove hide backup. EXP73-75 mask/blur/chain kept, no periodic sweep.
Trio deb 788788 sha256 98e0bd40 / dylib 939888 sha256 0e9d1844 / plist 76, tag 076ALBUMCITY76=8, 75=0. Ai-TuTu albumcity76 479093db.
Awaiting device: tap 经常看你/互相看过 full list no blur no member popup; visitor bottom mask gone; home/chat/mine/koi/function/same-city/top no regression. Log v76 install/canGoto/needToBuy/BottomView lines.
