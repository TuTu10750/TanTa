# EXP166 dual-source album: public photowall + privacy merge, locked badge
Dad asked: privacy album too (165 photowall-only would miss opened privacy pics and misjudge locked as empty).
Evidence: orig badge census hush_album_locked_<uid> 2290 keys (924=1/1366=0), actual/declared ~890 counts, .hintAt; pics u<=6. Homepage badge finalized: single centered blue label under album row, raw islock!=0 only. Log dump: privacy elem BDOpenedPrivacyAlbum->_dynamic->_feed_pics arr1, extract depth cap4 missed urls.
Fix (165 base, guard edits +115/-17 BHSpyWatch.m, +10 BHCityAlbum.m, no feature deletion):
- photowall then privacy fetch chained; store merges dedupe cap6, refresh on merge change.
- negative cache only both sources truly empty and not locked; pre-166 single-source negatives cleared for dual recheck; fail/unparsed never negative.
- extract depth cap4->6 for opened-album nesting.
- locked badge in list: orig keys read/written (raw islock/picNums pre-rewrite from updatePrivateAlbum; opened pics locked=0), single centered under strip (+16 row) or in strip zone.
Trio: deb 903424 sha256 5f236ab1..., dylib 1309408 sha256 341097ca..., plist 76. delivery_check 166 PASS.
Device check: opened privacy pics merge into strip; locked user shows badge not blank; log v166 dual done / both sources empty / locked badge / privacy opened merged; no crash, no regression.
