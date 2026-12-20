EXP176 (2026-12-20) pending device
Base albumcity175 7ef3a482; Ai-TuTu albumcity176 a496ea4a.
Throttle only, zero feature deletion, spacing rule kept (no-album original height 80, album rows +88).
Changes: fetch budget 180->60/min; album inflight 4->2; image-load gate 4->2; refresh merge window 0.25->0.5s + validate table on-screen/sections/rows before begin/endUpdates (stale batch skipped); strip decode 336->224; log sampling (SWLog first120 then 1/20, setUser first5, album fetch first20 then 1/20, M-2/M-3/M-4/M-5/M-6 entry first5 then 1/100).
Trio: deb 910986 sha256 49b647f72b41d7b96af95cb60e9b28920af806bb0ef3b95cb0d9e183868d0707; dylib 1343092 sha256 b6f075507ce5a686a556de55651fa980f1f75d3b51903d8ccf7ed909974ca4c3; plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. delivery_check 176 pass, tag 076ALBUMCITY176.
Device criteria: nearby entry/scroll no crash, no-album compact spacing, album strip under signature, paging; log v176 budget60 inflight2, refresh batch, M-5 sampled not flooding.
