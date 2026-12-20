# EXP160 (076ALBUMCITY160)
Baseline EXP159 FINAL albumcity159 233f16ec, additions only zero deletions (BHSpyWatch.m +151/-0, Ai-TuTu albumcity160 60e1e9d7).
Added list-album original sniff (personal_card_album/pics record + refresh visible), silent-fetch trigger (existing BDHomeAlbumManager, throttled inflight2), rowHeight +64 via class_addMethod on table delegate class (EXP147 SWHookOwn skipped not-own-method; inherited IMP as orig, superclass untouched).
Evidence: orig log AlbumSniff pics photowall; NearbyAlbum silent-fetch/refresh/rowHeight+64. No evidence: persistence, lock-field.
Chat small text confirmed v5 retained; v7 unconfirmed not added. Screenshot-blank closed host-level, untouched.
Trio deb 889000 sha256 fab8441b6931ef64396f25947debf9469e46390322c58274e7f3c3a5aecb7527 / dylib 1276224 sha256 b5628ffefce097b6308c4f1309576616d4a242c14f33ec12d0abf45f745909a6 / plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. delivery_check 160 pass.
Awaiting device: nearby album strip images no crash, row +64 no overlap, log AlbumSniff hit/album fetch urls/rowHeight +64/refreshVisible, chat v5 unchanged, no regression.
