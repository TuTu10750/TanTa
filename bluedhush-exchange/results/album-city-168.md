# EXP168 album height-no-cellquery crash fix (2026-12-20)
Log BHOverlay-22a963fd 12:17:57: dual done x2, then log ends; zero refreshVisible/strip logs. Layer: refresh height recalc. EXP167 sw_rowHeight160 called cellForRowAtIndexPath inside begin/endUpdates -> host cellForRow/setUser reentry crash.
Fix: heightForRow row->uid map only, no cell query; stale-row uid guard at refresh strip step; v168 refresh-begin step log. Dual/badge/strip/height default ON. Zero feature deletion.
Trio: deb 904120B sha256 7e46e6823d6d07bd97925ce2980d4d23e020ce75c89dcac9ede53419006bf4c6; dylib 1309520B sha256 90223b44ecab33f5a05e4465dfcae7950594f0dc08305cf82fe431ff7f188e4d; plist 76B. delivery_check 168 PASS tag 076ALBUMCITY168. Ai-TuTu albumcity168 b100ff06.
Device check: nearby no crash, dual merge pics, locked badge; log v168 refresh begin / NearbyAlbum refreshVisible=1. If still crash, panel album group toggle dual/fetch/strip/height one by one.
