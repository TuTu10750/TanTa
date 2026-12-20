EXP175 (2026-12-20) pending device
Base albumcity174 2c8c3679; Ai-TuTu albumcity175 7ef3a482.
Dad correction: no-album rows original compact spacing, album rows only reserve strip space (orig ref img: compact no-album, square thumbs under signature). EXP173 uniform +88 superseded.
Crash log BHOverlay-b8132bc8: 17:17:57 boot, ends 17:18:02 at fetch161 AlbumPics record photos=5, no refresh/exception. Layer: extraction shared state g167Seen/g167Nodes mutated concurrently by JSON-sniff (network thread) and fetch161 (main); per-uid refresh begin/end burst.
Fix: rowHeight +88 only cache-pics/locked rows; extraction serialized; refresh coalesced one begin/end per batch; image jobs outside lock. 173/174 features kept (strip y116 h48 square, orig quality, paging, imgcap4, budget180).
Trio: deb 912096 sha256 bef55e9177c49f40c2db48367dfa884ac6d7cee31322b879d02fad442c634509; dylib 1343092 sha256 eb38126e27b8f3ce6db96854c9b327ab8c439c1f47a3ca540cfca551c935de0c; plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. delivery_check 175 pass.
