# EXP74
Visitor full load (log BHOverlay-374fe531.log: only 6 shown, empty below; v73 p_needToBuyVip installed=0 expected B@: actual v16@0:8).
Orig disasm switch_visitor_unlock: p_needToBuyVip void intercept -> loadMoreVisitor, scroll bottom -> loadMoreVisitor/loadMoreVisit, p_processWithNewVisitors:/Visits: chain.
EXP74: void intercept + chain until visitorArray/visitArray count stalls (cap 120) + scroll-bottom + viewDidAppear kick; mask/blur/footer removal kept.
Trio deb 788036 / dylib 939800 / plist 76, tag 076ALBUMCITY74=8, 73=0. Awaiting device: visitor list loads all (229) scrollable, no blur/mask/footer; home/chat/mine/koi/function no regression. Log v74 chain count lines.
