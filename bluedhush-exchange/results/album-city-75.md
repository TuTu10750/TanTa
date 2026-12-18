# EXP75
Visitor first-load fix (log BHOverlay-22822659.log: loadMoreVisitor why=scrollBottom visitor=0 during first load; chain visitor count=6 stall; visit chain 20/page OK; screenshot empty + refreshing).
Root: premature loadMore before first page poisoned page cursor; didAppear kick same; chain statics never reset.
EXP75: count<=0 skip loadMore, scroll requires contentSize>bounds, viewDidAppear no kick, chain reset on viewWillAppear, separate rounds, stall>=3 stop, chain log visitorPage/visitPage. Mask/blur/footer removal kept.
Trio deb 787604 / dylib 939808 / plist 76, tag 076ALBUMCITY75=8, 74=0. Ai-TuTu albumcity75 bd5bae58.
Awaiting device: visitor first load shows, chain loads all scrollable, no blur/mask/footer; home/chat/mine/koi/function no regression. Log v75 skipped/chain lines.
