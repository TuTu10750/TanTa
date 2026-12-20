# EXP188 album advance-reserve + tag hide fix (2026-12-21, pending device)
Base albumcity187 ad3451db, taskbook a7b71059. Ai-TuTu albumcity188 628e013c (Minis).
Verdict: original advance-reserve. badge declared 894/actual 891/locked 2292 vs pics_v2 300/46 positive. Disassembly missing (chained fixups), log no shift timing.
Fix: declared album count>0 reserve 72pt entry, fetch fills strip only; Chinese tags never hidden by emoji-pill hider.
Trio deb 921938 aea6b612065a, dylib 1360172 a9ae3302ac5c, plist 76 8c97ffce; delivery_check 188 PASS.
Verify tags full, spacing reserve/compact, coverage log.
