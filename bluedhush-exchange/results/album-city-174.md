EXP174 (2026-12-20) pending device
Base albumcity173 916adb76; Ai-TuTu albumcity174 2c8c3679.
Crash log BHOverlay-d3a6d8db: 16:58:21 boot, log ends 16:58:25 mid list-load; inflight=8 saturated, header Authorization log 104 lines/4s, no exception, viewer 0 hits (viewer excluded), rowHeight/strip normal.
Layer: EXP173 strip loads server originals with no image concurrency cap (album inflight counts JSON fetches only); budget180+inflight8+dozens of original downloads/decodes at list load = jetsam/watchdog suspect. Full-decode fallback on thumbnail failure also removed for >2MB.
Fix features kept: image cap 4, same-url dedupe waiters, album inflight 8->4, header log throttle first 3, avatar no-swURL setter fix. Budget180/uniform +88/strip y116 h48/orig 336/paging 1600 kept.
Trio: deb 911706 sha256 b30431c30cb00b20b97dc5dc241dc4bd413ab1b524870fabf5a31cd47535e497; dylib 1343068 sha256 8655856897f99e9518fe939ba192361590e5baeb8caf173016329722bb8333a8; plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. delivery_check 174 pass.
