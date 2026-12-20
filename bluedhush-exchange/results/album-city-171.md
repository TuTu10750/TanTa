# EXP171 (076ALBUMCITY171)
Base EXP170 albumcity170 7a52d2d4, Ai-TuTu albumcity171 d3c3d6b2. Zero feature deletion.
Log BHOverlay-3b0da50f diagnosis: photowall base=1 persisted at boot, retrigger=0, fetch=0, setUser x30, persist pics=16; only profile-visit sniff filled strip. (1) 170 retrigger hangs off base capture/derive only; persisted base => capture never fires. (2) decorate fetch silent-fail: Req162 marked before dispatch, exception swallowed, uid never retried, no log. (3) blank collapse shrank only highest ancestor, inner pill kept width (pillW 107-286).
Fixes: proactive visible-row scan on nearby willAppear + 1s tick (2s throttle, window-gated) clearing stale Req/Pw marks; fetch trigger/skip/exception logs; headers snapshot + type guard; multi-level blank collapse + sibling shift each level + background shrink.
Trio deb 911212 5f782a40 / dylib 1326040 ba6440df / plist 76 8c97ffce, delivery_check 171 pass.
Device criteria: enter nearby, albums load without profile visit (log v171 proactive fetch>0, photowall fetch>0); blank placeholder gone (blank collapse levels>=2, pillW small); no crash/regression.
