## EXP172 (2026-12-20) album speed+stability, pending device
Ai-TuTu albumcity172 65bdfcc9; results/album-city-172.md. Logb22b6b2e proactive works but slow+crash: queue=23 inflight=0 fetch=0 repeated, 30/min budget shared pw+pv+page0 (3req/user) exhausted ~5s, visible starved behind backlog full window, inflight2 serial dual. Fixes: budget90/min, inflight4, visible-first queue pull, drain reentry+pop cap, thumbnail decode+cache cap, inflight clamp. Trio deb911788 0a2dfa3b/dylib1326636 dddf15ed/plist76 delivery_check172 pass.

