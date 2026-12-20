# EXP167 album crash guard (base EXP166)
Log BHOverlay-930a3efe: nearby crash ~3s, photowall base=0, fetch161 urls=4 then log ends; zero AlbumPics record/dual done/locked badge/strip logs. Crash layer = fetch extraction/merge-refresh, not badge. Suspect EXP166 extract depth4->6 all-ivar walk.
Fix: visited set + node budget 400 + album-shaped ivar filter (keeps _dynamic->_feed_pics), main-serial extraction, refresh coalesce/defer 0.15s, base=0 MarkPw non-empty Decide completion, dual A/B BHSwitch_167_album_dual default ON panel album group.
Orig alignment (dad-confirmed orig log 12:09:41, Panel/Purify/FindTarget = original build not BHOverlay): row height orig 80, add only cache-cell判定 hit; verify visible cell uid == row uid before +88. AlbumSniff photowall feed_pics retained.
Orig data census desensitized: pics 300 (44 with pics/256 empty), badge 6366 keys, gallery/local_store format unchanged, not pushed.
Trio: deb 904166 sha256 3a569981ae35adb24000b4795aed68b2147878919c2bb47eccf53e1d3cc02c44; dylib 1309496 sha256 74e1c21876b06ebfa8009b5095ced4007fc43f6f9f9c89a2331981a6d3041f23; plist 76 sha256 8c97ffce. delivery_check 167 PASS.
Device: nearby no crash, dual merge pics, locked badge; if crash kill 双源 then 取图/相册条/行高 one by one. Log v167 dual=1 / dual done / locked badge.
