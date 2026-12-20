# EXP165 album strip overlap + only-first-pics + crash
164 device: strip overlays signature; only first user pics, others never load; crash.
Log BHOverlay-6d90e820 + FLEX: strip (76,84,356,56), infoView (87,41.7,353,61) bottom 102.7; rowHeight +64 fired rows 0/1/8 (height worked, +64 insufficient).
Fetch queue/drain/budget worked: 16 fetch161 inflight=2 sustained, no defer; 15/16 urls=0 = BDHomeAlbumManager privacy fetch wrong source for public album. Orig hooo silent fetch = ticktocks/users/N/photowall, feed_pics, dynamics discarded, empty=no public album.
Crash: last line entry setUser after AlbumPics record photos=7 (refresh reloadRows reentered host setUser).
Fix: row +88, strip anchored y=108 only cellH>=164; capture photowall base template from host request (persisted), silent fetch with captured headers, cap u=6, photowall-empty=true-empty; height begin/endUpdates + direct strip build, no reloadRows; store cap 6.
Ai-TuTu albumcity165 aef82034. Trio deb 901186 sha256 20cecddf, dylib 1309328 sha256 f320f5e6, plist 76. delivery_check 165 PASS.
Pending device: strip below signature; photowall urls>0 (base captured on first host photowall request e.g. profile visit, persisted after; log v165 photowall base=1/fetch/urls); no crash on new pics.
