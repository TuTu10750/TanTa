## EXP178 (2026-12-20) pending device
Base albumcity177 0798134c; Ai-TuTu albumcity178 82d29864.
Evidence: log BHOverlay-3a1bdfa9 tail 18:44:34 probe dump albumElem161 cls=BDOpenedPrivacyAlbum ivars=_dynamic=Dynamic, then setLock/setAccess — crash in privacy-source extraction chain. Orig: pics !Head form, badge locked key, orig log AlbumSniff photowall feed_pics; orig list album = photowall public + locked badge, no BDHomeAlbumManager privacy extraction evidence.
Fix zero-deletion: dual switch default OFF (registerDefaults + one-time migrate off, code kept panel A/B), list photowall+badge only (badge not dual-gated, photowall completion no privacy chain dual-off, host privacy resp untouched dual-off), extraction entry exception guards (visited/nodes400/depth6 verified present). EXP177 kept: thumb-first, strip x87, avatar round, spacing no-album80/album+88, budget60, inflight4, img gate4.
Trio deb 911714 1fc823a0 / dylib 1343132 a362931c / plist 76 8c97ffce; delivery_check 178 pass.
Device: nearby entry/scroll no crash, photowall strip out, locked badge shows, log v178 photowall-only dual=0; no album fetch161/privacy166 chain. Panel dual on = A/B retest only.

