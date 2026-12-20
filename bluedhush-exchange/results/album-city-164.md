# EXP164 album missing-pics + flash
163 device: pics show, no crash; some profile-3-pics users missing in list, flash on appear.
Log BHOverlay-67c65844: persist loaded empty=28, fetch161 urls=0 x24 vs >0 x2, AlbumSniff161 hit 0, budget cap x3.
Orig persist census: empty t==f (fetch time), pics {t,u} no f.
Fix: budget/queue defer not drop (queue 16->128), nonempty-unparsed/fail not negative-persisted (true-empty only), loaded negative 1h expiry, sniff gate broaden (photos/album, dict album), no-animation row update.
Ai-TuTu albumcity164 87288d16. Trio deb 899352 sha256 476d3866, dylib 1292864 sha256 1776d35c, plist 76. delivery_check 164 PASS.
Pending device: missing users show after <=1min defer / next entry; no flash; no crash.
