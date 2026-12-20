## EXP188 (2026-12-21) pending device
Base albumcity187 ad3451db (taskbook a7b71059); Ai-TuTu albumcity188 628e013c (Minis). Advance-reserve verdict + tag hide fix.
Verdict original advance-reserve not shift-after: badge declared=894 actual=891 locked=2292 vs pics_v2 300 keys 46 positive; declared>>fetched, reserve by prior declaration, fetch only fills strip. Disassembly chained fixups unresolved/r2 timeout reported missing; hooo log no per-row height/beginUpdates timing.
Fix: model declares album (album count>0 even urls=0) reserve 72pt on entry, fetch fills no mid-height change; SWHideEmojiPills swallowed <=4-char non-meaningful tags (body/other/1), now Chinese tags never hidden, emoji/symbol still hidden.
Trio: deb 921938 aea6b612, dylib 1360172 a9ae3302, plist 76 8c97ffce; delivery_check 188 PASS tag 076ALBUMCITY188. Local your_files/album-city-188/. backup-exp188 base64 pending Arue release (execution-risk notice).
Device verify: tags full row body/attr back no empty tail; declared rows reserve on entry no-pic compact no mid blank; album coverage log photowall urls/http pics load declared hits.

## EXP187 (2026-12-20) pending device
Base albumcity186 cf74eb23 (taskbook ae76ff38); Ai-TuTu albumcity187 ad3451db (Minis). Restore tags + album self-lock fix.
Root1 tag swallow: SWAnchorChip split info-line text on " / " and wrote back first segment, truncating body/role/number (host keeps whole row in one Label). 23:44 screenshots 18 rows only age/height/weight.
Root2 no album self-lock: 186 row height only when strip built, but strip needs reserved height to build; restored hasPics (cached pics +72 reserve).
Fix: inline mode no truncation/no append/no chip, host native ...kg/body/other full row; A/B off also host layout tags intact.
Trio: deb 921106 ca4c3343, dylib 1360180 3fd34c93, plist 76 8c97ffce; delivery_check 187 PASS tag 076ALBUMCITY187. Local your_files/album-city-187/. backup-exp187 base64 pending Arue release (execution-risk notice).
Device verify: body/attr/number tags back same row, album strip shows, no-pic compact.

## EXP186 (2026-12-20) pending device
Base albumcity185 (taskbook 72e18f55); Ai-TuTu albumcity186 cf74eb23 (Minis). Strip-ok row height + inline attr tag.
Measure (2 current 22:43 + 3 original 22:03/22:04 refs): current spacing 237-242px ~79-81pt even (185 misjudge-reserve mostly converged), one +34px real album row; tags off vertical +25px (~8pt) horizontal +125-142px (~42-47pt). Original same-line inline 42/ 174cm/ 80kg/body/ 0.5, dynamic separate pill.
Fix: row +72pt only when strip really built (g186StripOk), else 80pt no blank reserve, first build add+refresh once, log v186 strip-ok; attr inline into info-line text (...kg/other) switch default on, no floating chip, prepareForReuse restores text.
Trio: deb 921410 cd8b5660, dylib 1360172 f93673a4, plist 76 8c97ffce; delivery_check 186 PASS tag 076ALBUMCITY186. Local your_files/album-city-186/. backup-exp186 base64 pending Arue release (execution-risk notice).
Device verify: no-pic 80pt compact, album v186 strip-ok cellH~152, inline tags no floating pill, photowall urls>0 http=200 (-1202 zero).

## EXP185 (2026-12-20) pending device
Base albumcity184 (taskbook 337a6b60); Ai-TuTu albumcity185 5003c399 (Minis). Session-reuse + row72 + chip tight.
Four-layer (184 log): sniff hooked didRecv=84 didComplete=105 hit=6 AlbumSniff hit=0; background fetch all errCode=-1202 cert untrusted (sharedSession default ATS); pics_v2 load 26 pos/0 neg; strip y=92 cellH=80 outside cell invisible. Two breakpoints pinned.
Fix: capture host NSURLSession in dataTask hooks (g185Session), active photowall reuses it (host cert trust/config), log v185 session-reuse=1; row height uniform +72 only with pics (original ref: no-album ~80pt, album +72~78pt), badge row no extra height; chip anchored text-end same row tight (was container edge ~46pt off), empty tail tightened.
Measure: current base row 79-81pt, reserve +44/+45/+88 mixed = uneven spacing root; pill right off 46-51pt vertical +6/+8/+29. Original tags same row with / separators.
Trio: deb 921988 165e0071, dylib 1360164 f50432ab, plist 76 8c97ffce; delivery_check 185 PASS tag 076ALBUMCITY185. Local your_files/album-city-185/. backup-exp185 base64 pending Arue release (execution-risk notice on fetched trio).
Device verify: v185 session-reuse=1 + photowall done urls>0 http=200; album cellH~152 strip visible, no-album 80pt even; tags same row ~4pt, no empty tail.

## EXP184 (2026-12-20) pending device
Base albumcity183 591641ab; Ai-TuTu albumcity184 6affb7a2 (Minis). Album first-time + tag tighten.
Mechanism (Arue): original fetching is background visiting users one by one, then loading into nearby page; perfected background fetch leaves no visit record. Mainline confirmed running: SW171ProactiveVisible (1s timer + nearby entry) -> visible uids -> SWRefreshUid162 -> SW165PhotowallFetch (base+Authorization direct photowall, no wait-template); inflight<=4, budget 60/min, image gate<=4; hit persists cache + refreshes row; miss negative-cache skip; pics_v2 cold-start direct strip; sniff auxiliary only.
Honest gap: no 183 device log, four-layer counts unknown; 184 log decides layer (trigger/request/strip).
Tag tighten minimal experiment (switch default on): SW184TightenTrailing hides trailing divider/blank segment on age/height/weight row, next tag anchored same row tight. Original UI values not yet from disassembly (chained fixups); not claimed as original values.
No regression changes: delegate sniff P0, white-block final values, row height 80/+88/+64, dual-source default off, thumbnail-first, fullscreen swipe retained.
Trio: deb 920774 b9274503, dylib 1360148 2ea49ac3, plist 76 8c97ffce; delivery_check 184 PASS tag 076ALBUMCITY184. Local your_files/album-city-184/. backup-exp184 base64 pending Arue release (execution-risk notice on fetched trio).
Device verify: album strip first-time, tags same row tight no empty tail; return log v184 tag-tight hid=, AlbumPics record photos=, photowall done urls/http, v183 sniff hit/drop/pass.

## EXP183 (2026-12-20) pending device
Base albumcity182 cde566c4; Ai-TuTu albumcity183 591641ab (Minis). Emergency host-safety round.
182 device regression: misalignment, no album, many pages stuck loading, white block back. Root: 182 delegate sniff wrapper looked up orig by class-name key, miss (host delegate subclass/key mismatch) silently swallowed host URLSession callbacks -> data never landed -> stuck loading/white/refresh stall. Sole host-network-path change in 182.
Fix P0 zero-deletion: orig resolved via class chain (superclass fallback), always called first unchanged order/params/thread; bounded copy only photowall//users//ticktocks/users/ URLs, 2MB cap drop, image/binary bypass; didComplete only copy+dispatch_async private serial queue, JSON/census/persist off callback thread; @try guard; A/B switches BHSwitch_182_delegate_sniff (panel album group, default on) + BHSwitch_163_album_fetch independent; log v183 sniff hit/drop/pass every 20. White-block final values/bd_statusBar_H/header/contentInset untouched; row-height/pill/strip unchanged (Q4 values not extracted).
Trio deb 919360 sha256 cf5ddf15f16d7cdb47319c3d6eaa53423d16a448f428f6c44ecb2e7a53303ee4; dylib 1360132 sha256 80f157d424d4a33327e04bceba28f603cf6202469e2d644e49c794da25f3a825; plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. delivery_check 183 PASS re-verified main thread (trio fetched sandbox /tmp/out183, exact sha match Minis report, tag 076ALBUMCITY183).
Device: nearby refresh/home dynamics/chat list no stuck loading, white block gone; log v183 sniff hit>0; sniff switch off = host equals 181 (layer proof); album strip first-time (AlbumSniff hit feed_pics / photowall active).

## EXP182 (2026-12-20) pending device
Base albumcity181 858a0996; Ai-TuTu albumcity182 cde566c4 (Minis).
Deep-dive Q1/Q3: sniff only hooked completion-style dataTask, host responses use delegate didReceiveData/didCompleteWithError -> body never sniffed, AlbumSniff hit x0 in 181 log; original = passive sniff + active batch photowall fetch (pics_v2 t bursts), ours wait-template -> only visited profiles showed.
Fix A zero-deletion: delegate-layer body sniff (runtime scan hook didReceiveData/didCompleteWithError -> SWSniffData160), active batch fetch base+auth direct GET ticktocks/users/<uid>/photowall?page=1&size=20 no template wait, keep 181 persist/negative/load, Q2 desensitized field census log AlbumCensus62. B UI row-height/pill/strip unchanged (Q4 disassembly chained-fixups unsolved, no guessing).
Trio deb 920708 sha38ff55ab dylib 1360036 shaf367b9fd plist 76; delivery_check 182 PASS (re-verified main thread, trio fetched from sandbox /tmp/out182, exact sha match Minis report).
Device: cold start nearby; log v182 delegate-sniff hooked >=1, AlbumSniff hit feed_pics/album >0, photowall active(no template), AlbumCensus62; unvisited public-album users strip first-time; spacing/pill unchanged this round.

## EXP181 (2026-12-20) pending device
Base albumcity180 edff2938 (device log proved 180); Ai-TuTu albumcity181 858a0996 (Minis).
Root (compare table): original passive-sniffs host responses (photowall/timeline feed_pics, profile album pid/url/audit_status, feed_pics_width) -> hush_album_pics_v2 persist 300 cap + u=[] negative; ours wait-template no-fetch -> only visited profiles showed.
Fix A zero-deletion BHSpyWatch.m: sniff 3 response kinds, persist Documents/hush_album_pics_v2.json {f,t,u} 300 cap neg, load at launch, AlbumSniff hit logs. B UI (row height/pill anchor/strip size) unchanged, no original values yet.
Trio deb 917908 sha2340f3d5 dylib 1359804 sha9bb722a1 plist 76; delivery_check 181 PASS (re-verified main thread, trio fetched from sandbox build, exact sha match Minis report).
Device: cold start nearby, unvisited users with public album auto strip; AlbumSniff hit feed_pics vs screenshot.

## EXP180 (2026-12-20) pending device
Base albumcity179 d6f8d54b; Ai-TuTu albumcity180 724b4013.
Evidence log BHOverlay-3aa84efe: photowall done x42 ALL err=1 http=0 urls=0, both-sources-empty x37 (err misjudged negative), strip built n=1/3/4 only profile-sniff cache. Orig hooo.1 census: photowall feed_pics x29 + pics x21, ticktocks/users/<uid>/photowall?page=1&size=20 host success; pics_v2 300 entries f/u/t, badge 6370 keys. Root: EXP170 derived base from ANY /ticktocks/ host persisted forever; headers=BHTarget global accumulation (irisgw /users + every setValue, 14/20/2 varying).
Fix zero-deletion (BHSpyWatch.m +126 lines): capture host photowall request template (method/headers/body shape) in dataTask hooks, clone swapping only uid path, strip Host/Content-Length, persist template device-local (values never logged/pushed), no-template=wait no-fetch no-negative, err/http0/>=400 never negative + retry cap2 + errDomain/errCode log, first capture clears err negatives + retrigger visible. Chip anchor y>=38 (y34 nickname-row rejected, log y42 ok). Spacing signature-aware: strip Y=sigBottom+8 or 92 no-sig, row +88 sig/+64 no-sig, no-album original spacing. Kept dual default OFF, thumb-first, strip x87, avatar round, fullscreen paging, budget60 inflight4.
Trio deb 915092 6b4e1121 / dylib 1343380 d58fcf8b / plist 76 8c97ffce; delivery_check 180 pass.
Device: kill+reopen, visit any profile once if log wait-template (template capture), then nearby: log v180 template captured/loaded, photowall done http=200 urls>0 for album users, no both-empty on err, strip built for non-profile-visited users, chip on tag row not above, spacing sig/no-sig even, no crash. Not confirmed fixed until device.

## EXP179 (2026-12-20) pending device
Base albumcity178 82d29864; Ai-TuTu albumcity179 d6f8d54b.
Evidence log BHOverlay-293bb082 970 lines: trigger7 photowall4 queued3 completion-visible1 urls0 (queued uid, drain works) both-empty1 budget-defer0 persist pics23 empty0 blank8 collapse levels0x7/levels2 pillW275x1 chip y34+y42; SWLog sampling c>=120 every20 hides completions/refresh/strip. Orig census pics300 44-52 with pics/248-256 empty cap6 !Head: most no-strip = true no public album, not budget/queue/negative; no param change.
Fix zero-deletion: unsampled step logs (photowall http/err/queue, decide, refreshVisible, strip), thin divider siblings of blank seg hidden + separator-only labels + fullwidth sep, collapse pill-only <=260 no content-level sibling shift, chip deferred re-anchor after host layout, refresh strip x76->87. Kept spacing80/+88 budget60 inflight4 imggate4 dual-off.
Trio deb 912960 bb374a2b / dylib 1343156 6abaaf8f / plist 76 8c97ffce; delivery_check 179 pass.
Device: no crash, strip x87, no divider strips, chip on tag row, log v179 photowall done urls/http/err + refreshVisible + strip built counts.

# 档案：BluedHush 逆向作业 — 新会话接手总纲（每次任务完成后更新）

## EXP178 (2026-12-20) pending device
Base albumcity177 0798134c; Ai-TuTu albumcity178 82d29864.
Evidence: log BHOverlay-3a1bdfa9 tail 18:44:34 probe dump albumElem161 cls=BDOpenedPrivacyAlbum ivars=_dynamic=Dynamic, then setLock/setAccess — crash in privacy-source extraction chain. Orig: pics !Head form, badge locked key, orig log AlbumSniff photowall feed_pics; orig list album = photowall public + locked badge, no BDHomeAlbumManager privacy extraction evidence.
Fix zero-deletion: dual switch default OFF (registerDefaults + one-time migrate off, code kept panel A/B), list photowall+badge only (badge not dual-gated, photowall completion no privacy chain dual-off, host privacy resp untouched dual-off), extraction entry exception guards (visited/nodes400/depth6 verified present). EXP177 kept: thumb-first, strip x87, avatar round, spacing no-album80/album+88, budget60, inflight4, img gate4.
Trio deb 911714 1fc823a0 / dylib 1343132 a362931c / plist 76 8c97ffce; delivery_check 178 pass.
Device: nearby entry/scroll no crash, photowall strip out, locked badge shows, log v178 photowall-only dual=0; no album fetch161/privacy166 chain. Panel dual on = A/B retest only.

## EXP177 (2026-12-20) pending device
Base albumcity176 a496ea4a; Ai-TuTu albumcity177 0798134c.
Evidence: 176 log inflight2 queue starved + screenshot grey strip; original pics !Head thumb form; FLEX info x87; original ref round avatar/strip aligned.
Fix: thumb-first+orig upgrade, img gate4, album inflight4, strip x87, avatar round restore. Zero deletion.
Trio deb 911574 05eef819 / dylib 1343108 5580efa3 / plist 76 8c97ffce; delivery_check 177 pass.


## EXP176 (2026-12-20) throttle + log sampling, pending device
Ai-TuTu albumcity176 a496ea4a (base albumcity175 7ef3a482); results/album-city-176.md.
Throttle only zero-deletion spacing kept (no-album orig80, album +88): budget180->60/min, album inflight4->2, image gate4->2, refresh merge 0.5s + begin/endUpdates pre-validate, strip decode336->224, log sampling SWLog/setUser/fetch/M-5 etc.
Trio your_files/album-city-176: deb 910986 49b647f7, dylib 1343092 b6f07550, plist 76 8c97ffce; delivery_check 176 pass, tag 076ALBUMCITY176.
Device: no crash entry/scroll, spacing, strip, paging. Log v176 budget60 inflight2.

## EXP175 (2026-12-20) album-height-only + crash guards, pending device
Ai-TuTu albumcity175 7ef3a482 (base albumcity174 2c8c3679); results/album-city-175.md.
Dad: no-album original spacing, album rows only +88 (orig ref img). Crash log b8132bc8 ends fetch161 record; extraction shared-state race JSON-sniff vs main + per-uid refresh burst. Fix: height cache/locked only, extraction lock, refresh batch one begin/end, img jobs outside lock. 173/174 kept.
Trio your_files/album-city-175: deb 912096 bef55e91, dylib 1343092 eb38126e, plist 76 8c97ffce; delivery_check 175 pass, tag 076ALBUMCITY175.
Device: no-album compact, album strip under signature, no crash, paging. Log v175 album-height-only.

## EXP174 (2026-12-20) crash guard, pending device
Ai-TuTu albumcity174 2c8c3679 (base albumcity173 916adb76).
Log BHOverlay-d3a6d8db: boot->4s crash at nearby list load, inflight=8 saturated, header log flood 104/4s, no exception, no viewer log. Layer: 173 strip full-original image loads had no concurrency cap (album inflight counts JSON only) + inflight 8 = download/decode storm, jetsam/watchdog suspect.
Fix, features kept: image-load cap 4 + same-url dedupe + no big-original full-decode fallback + album inflight 8->4 + header log throttle. Budget180/uniform height/strip y116/orig quality/paging viewer kept.
Trio your_files/album-city-174: deb 911706 b30431c3, dylib 1343068 86558568, plist 76 8c97ffce; delivery_check 174 pass, tag 076ALBUMCITY174.
Device criteria: nearby entry/scroll no crash, album loads, strip clear no overlap, tap fullscreen swipe paging. Log v174 imgcap4.

## EXP173 (2026-12-20) uniform height + orig quality paging, pending device
Ai-TuTu albumcity173 916adb76; results/album-city-173.md. Dad 6 items log5e1769b2: uneven spacing (only cache rows +88), slow, strip/signature overlap y108, !Head lowest thumb, tap no swipe, crash. Fixes: flat +88 all rows, strip y116 h48, strip orig-url 336 decode, fullscreen original paging viewer, budget180 inflight8, persist debounce, image reuse guard. Trio deb910808 7274b650/dylib1343036 7d6084f7/plist76 delivery_check173 pass.

## EXP172 (2026-12-20) album speed+stability, pending device
Ai-TuTu albumcity172 65bdfcc9; results/album-city-172.md. Logb22b6b2e proactive works but slow+crash: queue=23 inflight=0 fetch=0 repeated, 30/min budget shared pw+pv+page0 (3req/user) exhausted ~5s, visible starved behind backlog full window, inflight2 serial dual. Fixes: budget90/min, inflight4, visible-first queue pull, drain reentry+pop cap, thumbnail decode+cache cap, inflight clamp. Trio deb911788 0a2dfa3b/dylib1326636 dddf15ed/plist76 delivery_check172 pass.

## EXP171 (2026-12-20) proactive album fetch + multilevel blank collapse, pending device
Ai-TuTu albumcity171 d3c3d6b2; results/album-city-171.md. Log3b0da50f: base=1 persisted but retrigger=0 fetch=0 (170 retrigger hangs off capture only; persisted base => capture never fires), decorate fetch silent-fail (Req162 marked pre-dispatch, exception swallowed, no retry/log), blank collapse x8 but pillW 107-286 (only highest ancestor shrank). Fixes: proactive visible-row scan on willAppear + 1s tick clearing stale marks, fetch trigger/skip/exception logs, headers snapshot+type guard, multi-level blank collapse + sibling shift. Trio deb911212/dylib1326040/plist76 delivery_check171 pass.

## EXP170 (2026-12-20) base-retrigger + first-frame height + blank collapse, pending device
Ai-TuTu albumcity170; results/album-city-170.md. Log5edd213a: base captured but photowall fetch=0 (pre-capture rows marked done, never retried; profile-visit sniff filled strips) -> capture/derive base retriggers visible, base derived from any /ticktocks/ host (orig hooo template), no profile visit. Thin strip first-frame -> cellForRow row map + deferred height. Blank segment placeholder -> collapse parent pill; signature empty segments cleaned. Crash dict-mutated -> persist copies. Trio deb907180/dylib1325992/plist76 delivery_check170 pass.

## EXP169 (2026-12-20) base-capture delegate + pill container, pending device
Ai-TuTu albumcity169 19ef9359; results/album-city-169.md. Log44324432: no crash, zero pics, emoji pill shown, blank pill. photowall base=0 (capture hooks missed delegate-style dataTaskWithRequest:), persist pics=11 zero strip/rowHeight, emoji pill hidden inner 19x15 only. Fixes: capture on delegate entry points, cached-pics decorate deferred height recalc, pill hide whole container + blank-pill pass. delivery_check 169 PASS.

## EXP168 (2026-12-20) height-no-cellquery crash fix, pending device
Ai-TuTu albumcity168 b100ff06; results/album-city-168.md. Log22a963fd: dual done x2 then crash, no refresh/strip log. 167 heightForRow called cellForRowAtIndexPath during begin/endUpdates height recalc -> host setUser reentry. Removed cell query from height (row->uid map only), stale-row guard moved to refresh strip step, v168 step logs. Dual/badge/strip/height default ON, zero feature deletion. delivery_check 168 PASS.

## EXP167 (2026-12-20) album crash guard, pending device
Ai-TuTu albumcity167 94e607a2; results/album-city-167.md. Log930a3efe crash ~3s after fetch161 urls=4, no record/dual/badge logs: extraction guard (visited+budget+album-shaped ivars), main-serial extract, refresh coalesce/defer, base=0 Decide completion, dual A/B switch default ON, row-height orig rule (orig80, cache-cell hit only, cell uid verify). Dad 12:09 Panel/Purify log = original build, not ours.

## EXP166 (2026-12-20) dual-source album public+privacy merge locked badge, pending device
Ai-TuTu albumcity166 d48664d2; results/album-city-166.md. Photowall public + BDHomeAlbumManager privacy both fetch sequential, merge dedupe cap6, negative only both truly empty, locked badge single centered (orig hush_album_locked/actual keys). delivery_check 166 PASS.

## EXP165 (2026-12-20) album strip-y108 +88 photowall silent-fetch no-reloadRows, pending device
Ai-TuTu albumcity165 aef82034; results/album-city-165.md. Strip below signature (info bottom102.7), photowall public-album fetch (privacy fetch urls=0 15/16 wrong source), crash reloadRows->setUser removed. delivery_check 165 PASS.

## EXP164 (2026-12-20) album missing-pics + flash fix, pending device
Ai-TuTu albumcity164 87288d16; results/album-city-164.md. Budget/queue defer, true-empty-only negative persist, 1h negative expiry, sniff broaden, no-animation row update. delivery_check 164 PASS.

> 这是本项目的唯一接手档案。**档案规则：每做完一次任务（结果回 + GPT 审查 + 下一任务书推上 GitHub），就把本文件第 1 节“当前状态”更新到最新，随同一推送上 GitHub。** 任何新会话、任何电脑端工具，只需一条指令——“读 TanTa 仓库 `bluedhush-exchange/HANDOFF.md`，按它接手”——就能无缝衔接，不需要旧会话的上下文。
> **EXP163 待真机**：162 不出图进页几秒闪退（refreshVisible=0 循环已修，fetch 洪流+入库跨线程+行匹配0）。163：相册组三开关取图/相册条/行高默认开可A/B、fetch 30/min+队列16封顶、入库主线程、可见行uid兜底、持久化对齐原版 hush_album_pics_v2（300上限/空结果落盘）。结果 results/album-city-163.md。
>
> 你是接手执行的 agent。先按下面顺序读文件，读完向 Arue 复述“当前任务 + 阶段 + 三条铁规则”确认无误，再执行。不要凭旧会话的记忆猜，不要跳过这份档案直接动手。

> **详细进展文档（最新）**：`bluedhush-exchange/docs/DETAILED-PROGRESS-EXP138.md`（EXP133→EXP138：瞅你咋滴监控引擎/你瞅啥后台/浮窗进主页/位置格式、根因与代码锚点、已知限制）；旧版 `DETAILED-PROGRESS-EXP133.md`（双面板/虚拟定位同参）。源码 **Ai-TuTu `albumcity139` 分支**（EXP139 待真机，EXP138 已定版）。

## 1. 当前状态（最后更新：2026-12-20 **EXP163 列表相册A/B开关+限流+原版持久化待真机**；源码 Ai-TuTu `albumcity163`）

> **★定版 FINAL（EXP159，076ALBUMCITY159，Minis 2026-12-20）**：全功能 + 截图解除沿用 EXP12 良性版(图片可点)。聊天「系统截图白」=宿主 Blued 7.50.3 窗口/compositor 级，用户已确认**原版装 iPhone 也白**(之前原版能截是因装在 LiveContainer)。插件层(155/156/157/158)全套皆白→非插件可解，定版。builds/=159，结果 results/album-city-159.md，源码 albumcity159。

> **EXP160（2026-12-20，爸爸令以159为基础继续）**：基线 albumcity159 233f16ec，只加不删 BHSpyWatch.m +151/-0（Ai-TuTu albumcity160 60e1e9d7）。融合 EXP147 列表相册嗅探（personal_card_album/pics 入库+刷新可见行）+ 静默取数触发（既有 BDHomeAlbumManager 节流）+ 行高+64 改 class_addMethod 覆盖 table delegate 类（147 SWHookOwn 非自有方法没装上；继承 IMP 作 orig、父类不动）。聊天小字保留已确认 v5，v7 未确认未加。截图空白已结案不碰。delivery_check160 全过，deb 889000/dylib 1276224/plist 76，备份 backup-exp160/。待真机：相册出图不闪退、行高不重叠、日志 AlbumSniff hit/fetch urls/rowHeight+64/refreshVisible、小字 v5 不变、无回归。

> **EXP161（2026-12-20，EXP160真机三项未出）**：日志 BHOverlay-64189b12 定性 AlbumSniff零命中、album fetch urls=0（BDOpenedPrivacyAlbum未解析、model _listSuper_call_album=arr1空数组）、聊天页无资料命中、动态pill图片+数字还在。基线 albumcity160，只加不删 BHSpyWatch.m +271/-0（Ai-TuTu albumcity161 ce9afe70）。修：①相册 fetch161 全 ivar URL 提取 + JSON 层嗅探161（构造同步装钩防早期回包漏过）；②聊天卡 peer uid 解析+资料拉取，PrivateChatViewController appear/disappear 事件驱动（class_addMethod，父类不动）；③动态pill setUser 源头切断（爸爸明令），链在 decorate 钩之后、root 尺寸守卫防误伤信息行。截图线结案不碰。delivery_check161 全过，deb 893464/dylib 1292736/plist 76，备份 backup-exp161/。待真机：相册出图、聊天卡出、动态pill消失；日志 v161 AlbumSniff161 hit/fetch161 urls+http/chat card uidHash prof/dynamic pill hidden。

> **EXP162（2026-12-20，EXP161真机闪退）**：日志 BHOverlay-8142a3d4 11:03:56-11:04:00 四秒 refreshVisible=14/15 共6次、setUser 86次、fetch触发10次、fetch161 13次、strip 9次，循环=fetch回包→photos updated→刷新全部可见行→setUser重装饰→无图行再触发fetch→再刷新，自激至闪退。原版 hooo NearbyAlbum 仅5行：返回列表重配可见行9个、照片已更新刷新可见行0个（只刷匹配uid行，不在可见区刷0）、行高表更新→增量64请表格重算。基线 albumcity161 ce9afe70，最小守卫改 BHSpyWatch.m +111/-14（14改行全是守卫/调用参数，无功能删除，SWRefreshVisible160保留标unused）。修一比一原版：①SWRefreshUid162只刷匹配uid可见行、去掉1秒节拍全刷、store同urls早退；②fetch同uid只触发一次（含空结果负缓存gAlbumReq162），inflight满进队列完成时drain不再靠setUser重触发，开关重开清req/queue；③decorate strip/chip幂等（cleanup/prepareForReuse保留、uid+urls与uid+attr+锚点key复用、不匹配才删），cell复用不先删后加闪烁。截图线/聊天卡/动态pill未碰。delivery_check162全过，deb 895616/dylib 1292768/plist 76，备份 backup-exp162/，结果 results/album-city-162.md。待真机：身边列表不闪退不闪烁、相册strip出图、日志 v162 album loop-fix on + NearbyAlbum uidHash photos updated refreshVisible=0/1（不再14/15）、fetch同uid只触发一次、无回归。

> **EXP158 屏蔽截图告警/白遮罩（Minis 2026-12-20）**：从挂载沙盒扒到原版 `OriginalHush.dylib`（含 p_screenshotTip/Warning/checkSendScreenshotTip）；据此 hook BDMessageViewController 这些告警方法 no-op（+ EXP6 机制）。测截图不白=找到真元凶。builds/=158。

> **EXP157 复刻 EXP6 防截图机制（Minis 2026-12-20）**：按 `album-city-6.md` 原样：secure_updateSecure return + mHackView nil + secure_addSubview 全不转发 + is_prohibit=0。base 145。测截图：不白=机制有效(精修③放内容)；仍白=旧锚点失效需换锚。builds/=157。

> **EXP156 完全空壳（Minis 2026-12-20）**：155 仍白但含 3 个自安装构造函数(BHRemoveDelegateInstall/BHInstallREV12Targets/BHRegisterSwitchDefaults)未停；156 把这些也 return → 100% 裸测。装 156 截图白=环境/宿主(插件无解,用145)；不白=那3构造函数。builds/=156。

> **EXP155 空壳隔离（Minis 2026-12-20）**：`%ctor` 顶部 return，不装任何模块（插件在但零 hook）。装 155 截图：能截=某模块；仍白=dylib 注入/环境。builds/ 已更新 155。注：之前 deb cat 传回有截断，已改 base64 校验。

> **EXP153/154（Minis 2026-12-20）**：EXP153 真机 `hide realHack cls=UITextField frame={{0,0},{0,0}}` → hack view 是零尺寸哑 UITextField，非遮挡层；secureTextEntry 全 0，截图仍白。**EXP154=隔离测试**：BHScreenshotFix 完全被动(不 hook BDSecurityView)。装 154 截图：能截=BHScreenshotFix 元凶；仍白=非它。builds/ 已更新 154。

> **EXP153 探针（Minis 2026-12-20）**：EXP152 真机显示 `realHack=UITextField`、`secureTextEntry` 已 NO 但截图仍白；本版试隐藏真 hack view（UITextField 遮挡层）`hidden/alpha`。builds/ 已更新为 153。若屏幕变白=隐藏到内容，需回退。

### 🔴 最新（EXP152，2026-12-20）— 聊天页系统截图空白：找到真机制并修
- **EXP152**（076ALBUMCITY152，源码 Ai-TuTu `albumcity152`，基于 albumcity150 探针线）：证据=原版插件 `BluedHush_unlocked.dylib` 含字符串 `isSecureTextEntry`/`setSecureTextEntry:`/`BDSecurityView`/`mHackView` → **原版靠 secureTextEntry 关掉安全文本框**解除截图。我们旧实现错在：`mHackView` getter 恒返 nil（蒙眼）从没拿到真 hack view；窗口 sweep 只认 UITextField 且 secureTF_off=0。修=`object_getIvar` 直读 `BDSecurityView` 的 `_mHackView/_mWeakContent/_mRootLayer` 及所有对象 ivar，递归对 `isSecureTextEntry==YES` 的对象 `setSecureTextEntry:NO`；hook `setup/secure_updateSecure:/layoutSubviews`。日志 `tag=076ALBUMCITY152 realHack=… secureTextEntry OFF`。三件套 deb 887304 sha `a9e3282e…`、dylib 1259856 sha `da66fe69…`、plist 76；`builds/` 已更新。待真机：截图有内容、无回归。详见 `results/album-city-152.md`。

## 1. 当前状态（最后更新：2026-12-19 **EXP144「截图」功能球已放进消息分类（待真机）**；源码 Ai-TuTu `albumcity144` 254b48d7，基于 `albumcity143`）

> **交付说明（Minis，2026-12-19 23:0x 稳定版）**：回滚 EXP143 `sf_fixEmpty`（隐藏空壳 BDSecurityView）——它导致 身边/聊天/我的 全空白 + 聊天页白块。此稳定版移除该函数（源码=上游 `albumcity145` ffd3740a），列表与聊天恢复正常；聊天页「系统截图仍空白」属宿主安全层采集限制，需深度逆向另解。`builds/` 已更新：deb 884400 sha `621898a2…`、dylib 1259648 sha `eb7d5cab…`、plist 76。

### 🔴 最新最重要（EXP147，2026-12-19）— 从 EXP144 基线重做，只加不删
- **EXP147**（076ALBUMCITY147，源码 Ai-TuTu `albumcity147` c40d3b0f，基线 EXP144 `254b48d7`）：只融合新增、禁止移除，diff 对账 BHSpyWatch.m +135/-0、MANIFEST-exp147.md 新增，零删除；BHScreenshotFix.m 原样不动不在 diff。
- 新增列表相册原版嗅探：回包 personal_card_album/pics 入库、刷新可见行、行高+64、签名下 6 张 56 高条。
- 新增聊天资料小字 v7：昵称块下方左侧三行紫字，点开方形居中浮窗（旧 v5 代码保留，新增调整段覆盖位置/形状）。
- 三件套 deb 887186 sha 3839b9db…、dylib 1259768 sha 81a6029b…、plist 76；delivery_check147 全过。待真机：相册出图不闪退、聊天小字位置、方形居中浮窗、旧功能无回归。

### 🔴 最新最重要（EXP144，2026-12-19）— 「截图」功能球放进消息分类
- **EXP144**（076ALBUMCITY144，源码 Ai-TuTu `albumcity144` 254b48d7，基于 albumcity143；只改 `BHOverlay.m`，另 `BHSpyWatch.m` 仅 SWTAG 143→144）：把「截图」功能球从「相册」分类**移到「消息」分类**。消息组 items 追加 `{key:BHKeyScreenshotOff, short:截图}`，相册组删除该重复项。开关=`BHSwitch_screenshot_off`（解除截图保护 + EXP143 聊天页空壳 BDSecurityView 遮罩修复，默认开）。三件套 deb 884202 sha `2d31ea32…`、dylib 1259672 sha `7a0d8ddc…`、plist 76；tag `076ALBUMCITY144`。待真机：消息分类球出现「截图」功能球可切换、相册球不再重复、旧功能无回归。详见 `results/album-city-144.md`、`docs/DETAILED-PROGRESS-EXP144.md`。

### 🔴 最新最重要（EXP143，2026-12-19）— 聊天页截图空白修复
- **EXP143**（076ALBUMCITY143，源码 Ai-TuTu `albumcity143` 2b989929，基于 `albumcity142`；只改 `BHScreenshotFix.m`，另 `BHSpyWatch.m` 仅 SWTAG 142→143）：修**聊天页系统截图空白**。FLEX 视图层级实锤=聊天页有个**全屏空壳 `BDSecurityView`**（secure 层、无子视图、frame 0,0,440,956 盖在最上层），截图时被渲染成空白遮住聊天。新增 `sf_fixEmpty`：hook `BDSecurityView layoutSubviews / didMoveToWindow / secure_updateSecure:`，截图开关(`BHSwitch_screenshot_off`，BHAllKeys 默认 @YES)开时若空壳则 `hidden=YES;alpha=0`；若之后有真实内容(私密照片/视频容器)则恢复，不误伤。三件套 deb 885420 sha `5fc3ee5e…`、dylib 1259720 sha `c415084d…`、plist 76；tag `076ALBUMCITY143`(143=3/142=0)。待真机：聊天页截图有内容、私聊图片视频仍可点、私密相册正常。详见 `results/album-city-143.md`、`docs/DETAILED-PROGRESS-EXP143.md`。
- 注：EXP140-142 为「身边相册」系列（albumcity140/141/142），本轮 143 已建在其上；EXP139 见下条。

### 🔴 最新（EXP139，2026-12-19 待真机）
- **EXP139**（076ALBUMCITY139）：列表相册闪退修（日志3b434f53：fetch ok NSArray descLen=260 但 urls=0→page1/page0重试风暴、日志中途截断；修安全URL提取/相对URL/非空未解析标空不重试/inflight2/decorate跳扫描）+ 聊天资料小字v5（昵称旁三行紫字无卡、点开浮窗头像+三行+媒体库、右侧悬浮球避让、属性开关门控）。三件套 deb 884838 sha `47db368e…`、dylib 1259648 sha `a0d101b9…`、plist 76；delivery_check 139 全过。截图空白未碰（爸爸另行处理）。待真机：相册开身边页不闪退且出图/日志 album unparsed elemCls、小字位置、浮窗媒体。

### 🔴 最新最重要（EXP138，2026-12-19 定版）
- **EXP138**（076ALBUMCITY138，源码 Ai-TuTu `albumcity138`，只改 `BHSpyWatch.m`）：**新增「瞅你咋滴」监控引擎 + 「你瞅啥」后台累计 + 历史浮窗（可进主页） + 位置变化记录**。三件套 deb 880942 sha `6cbc78df…`、dylib 1243176 sha `4eb348a8…`、plist 76；tag `076ALBUMCITY138`。详见 `docs/DETAILED-PROGRESS-EXP138.md`、结果 `results/album-city-138.md`。
  - **监控**：长按头像加入名单(NSUserDefaults `BHWatchList127`)；开关 `BHSwitch_stalk`(默认关，关=暂停留名单)；周期=面板「访问间隔」；记 5 类事件→`Documents/BHStalkData.plist`：改名 / 注销(名字含「已注销」→次数+1) / 封禁(含「已封禁」→永久) / 位置(资料 `_location`+`_ip_location` 归一成「位置:17.92km 上海」) / 上下线(online_state 翻转)。在线·改名·位置看到即记，位置对不可见用户按周期拉资料。
  - **你瞅啥后台**：每 30s 调 `UserHTTPRequest +sharedInstance -getMyVisitorsByPage:success:failure:` 拉 page0/1，按 `visitors_time` 去重；**不点进来访页也累计**。点用户→访问时间浮窗。
  - **浮窗进主页**：浮窗标题「名字 ›」→ `BDHomeViewController +homeViewControllerWithUserId:userInfo:` 进该用户主页；进主页自动收面板，回身边页恢复。
  - **三条关键根因（勿回退）**：①进主页闪退=header 全 ivar `valueForKey` 扫到坏指针 SIGSEGV，改只扫 `@` 对象 ivar(`object_getIvar`)+@try；②位置不记=资料返回 `UserInformation` **无经纬度**，只有 `_location/_ip_location`；③位置乱=混了身边距离与资料两源，现统一资料单源。
  - **已知限制**：位置只能到 距离/城市串 粒度（资料无坐标）；后台访客仅 page0/1。

### 最新进展（EXP134→137，2026-12-19 过程轮，均已并入 EXP138）
- EXP134 首版监控引擎；EXP135 你瞅啥访问浮窗＋修主页闪退(header ivar)＋面板 badge 动态；EXP136 去「（占位）」＋后台访客 API＋实时记录＋位置兜底（发现资料无经纬度）；EXP137 浮窗进主页路由(BDHomeViewController)＋位置 `_location/_ip` 兜底＋后台 page0/1。均真机迭代，最终由 EXP138 定版。

### 最新进展（EXP133，2026-12-19）
- **EXP133**（076ALBUMCITY133，源码备份 Ai-TuTu albumcity133 `8e746ca6`，沙盒提交 `532cee3f`，delivery_check 全过，只动 BHSpyWatch.m）：修身边页表情动态 pill 还在。爸爸 17:01 截图实锤标签行体型后是图片型表情 pill（黄脸图、无文字标签），EXP131 只藏文字 emoji 标签故漏。改 SWHideEmojiPills 扫 cell 子树：只认标签行带（y22-70、h12-32、x>=70、右缘排除 Hi 钮），候选=小 UIImageView（<=36 有图）或 emoji/附件-only 标签，上溯 pill 容器（w<=96、h<=34、不越标签行容器），容器内无有意义文字（数字/字母/汉字）才藏——信息 pill、属性 chip、动态数 pill 不误伤，签名行（y>70）与昵称徽标（y<22）排除。复用先恢复标记 pill 再按当前内容判定，prepareForReuse 恢复，layoutSubviews 宿主布局后再藏；日志 `emoji pill hidden cls= frame= img=`。待真机：表情 pill 消失、属性/动态数/签名标签不误伤、滚动复用不串、旧功能无回归。

### 最新进展（EXP132，2026-12-19）
- **EXP132**（076ALBUMCITY132，源码备份 Ai-TuTu albumcity132 `9012c48b`，沙盒提交 `630b8943`，delivery_check 全过，只动 BHSpyWatch.m）：修 EXP131 真机两问题，日志 f01e51ee 证据 switch state attr=1 album=0 spy=0 stalk=0（相册开关仍关、fetch 零命中，非拉取失败）、身边 longpress menu show 后 state=3 紧跟 BDHomePageHeaderView layout（松手穿透 cell 选中进主页）、主页 header layout 命中但无 home attach 日志。①误触根因：手势 cancelsTouchesInView=NO+同时识别，松手宿主 cell 收到 touch-ended 选中；改 cancelsTouchesInView=YES、delaysTouchesEnded=YES、同时识别仅限 pan，菜单显示期间冻结宿主 table allowsSelection+userInteraction（点项/点外 backdrop/超时关闭恢复），全屏透明 backdrop 接点外关闭。②主页没菜单：头像门控 UIImageView w>=56 且 frame.x<60 从未匹配 + attach 日志共享计数被 cell 吃掉；改选 header 内最大图片承载视图（UIImageView/UIButton w,h>=40、header y<220），header zone+头像 superview zone+头像本身三处挂手势，attach 日志按 src 分计数，无头像打候选数诊断日志。待真机：身边长按松手不进主页、菜单点项/点外正常、主页长按头像出菜单（日志 longpress attached src=home/homeAvatar、suppress table selection）、相册分类球开开关后出图、旧功能无回归。

### 最新进展（EXP131，2026-12-19）
- **EXP131**（076ALBUMCITY131，源码备份 Ai-TuTu albumcity131 `ab3ef847`，沙盒提交 `6ca62eaf`，delivery_check 全过，只动 BHSpyWatch.m）：修 EXP130 真机四问题，日志 e5dffd4c 证据 switch state attr=1 album=0 spy=0 stalk=0、长按零日志、相册 fetch 零命中。①面板开关移到标题右侧，删下面重复名称开关行，卡高 -42。②身边页标签行 emoji 表情 pill 隐藏（复用恢复）。③长按头像没菜单：原手势只挂头像 UIImageView 被宿主吞且无日志；改挂 cell contentView+主页 header、头像区 zone 门控、同时识别 delegate、attach/handler 入口日志，主页 uid 经 profile 缓存或 header/VC ivar 扫描。④相册开关日志为关（未开）；开开关清空缓存+reload 身边 VC 即时拉取，fetch page1 空重试 page0（objc_meta enc v44 i16）。待真机：标题开关、表情标签没、长按菜单出（日志 longpress attached/entry）、相册开后出图（日志 album fetch/urls）、旧功能无回归。

### 最新进展（EXP130，2026-12-19）
- **EXP130**（076ALBUMCITY130，源码备份 Ai-TuTu albumcity130 `6a718e14`，沙盒提交 `6f0bd9c8`，delivery_check 全过；动 BHSpyWatch.m + BHVLocPanel.h/.m 仅新增导出）：修 EXP129 真机三问题。①面板逐项同参虚拟定位定版：卡宽 332（钳 W-32）、圆角 38、玻璃/色散/水面/高光同源函数、渐变层 bhvTintGrad/bhvReflect 跟随 bounds（此前固定 332×410 不缩放是质感不对主因）、标题 18 Bold+白字阴影、关闭圆钮 34、seg 胶囊、确认键样式、玻璃开关 54×32（新导出 BHVLocMakeGlassSwitch/BHVLocApplyTextShadow）、展开弹簧 0.42/damping0.88/vel0.25 scale0.94 落地扫高光、收起 0.35 easeIn、按压 0.10/0.20、点卡水波 3 环/开关 4 环；卡高放舒展（空名单单卡约 286、双卡居中一屏内）。②属性标签飞：日志 chipX=104 锚到昵称行；改 contentView+layoutIfNeeded 后锚定+锚点合理性校验（拒绝昵称行）、prepareForReuse/layoutSubviews 本类方法钩（非本类不钩防误伤全 cell）清除与每 layout 重锚、动态 pill 复用恢复。③相册日志 album fetch 零命中（开关状态未记），install 日志打四开关状态；并发满改排队重试不丢用户。待真机：面板质感动效贴虚拟定位、高度舒展、属性标签不飞、相册开关开后出图（日志 [BHSpy] v130 switch state/album fetch）、旧功能无回归。

### 最新进展（EXP129，2026-12-19）
- **EXP129**（076ALBUMCITY129，源码备份 Ai-TuTu albumcity129 `df0993b6`，沙盒提交 `a123f65e`，delivery_check 全过，只动 BHSpyWatch.m）：修 EXP128 真机五问题。①入口根因：日志 willAppear 从未命中、TopVC 门控失败，图标安装 4 秒后才建（滑动/点击才出现）；改按钮挂身边 VC 自身 view（willAppear/layout 同步，定时器仅兜底），日志打 src。②双面板整体垂直居中、高度再压紧凑（空名单单卡约 166）。③属性 `_role` 负值 -1/-2 映射「其他」不裸显。④属性开启时隐藏「X条动态」标签（盖住属性段），关时恢复。⑤身边相册：模型 dump 无照片 URL（_photos_count=0），原 strip y>60 条件行高约 80 永不成立；改宿主 `+[BDHomeAlbumManager fecthAllPhotosWithPage:userId:success:failure:]`（objc_meta 证据）逐可见用户节流拉取（3 并发、正负缓存），签名下缩略图条+点大图，无相册保持原样；日志 [BHSpy] v129 album fetch/urls。待真机：入口进页即在、面板居中紧凑、无 -1、动态标签消失、相册条出图、旧功能无回归。

### 最新进展（EXP128，2026-12-19）
- **EXP128**（076ALBUMCITY128，源码备份 Ai-TuTu albumcity128 `b71fc428`，delivery_check 全过）：修 EXP127 真机四问题，只动 BHSpyWatch.m。①面板高度自适应（空名单紧凑、名单上限 3 行滚动、两卡一屏内离底栏），原固定 252×2 撑高。②材质改虚拟定位同构（透明卡+玻璃子视图 frame=bounds 自适应+色散边+水面置顶、遮罩全透明），原把玻璃视图当卡片本体+黑遮罩 0.18 致奶白看不清。③属性字段定口径：日志 dump 实锤 SearchUsersData `_role`=str1，原值形扫描误命中 `_adm_type_source=0`；改只取 `_role/role`，自家小标签贴体型标签后，宿主标签不改宽不截断；开关切换即时 reload 列表。④警察入口改 BDNearbyBViewController willAppear/layout 同步常驻，原只靠 0.6s 定时器+topVC 判断致滑动才出现。日志标记 [BHSpy] v128。待真机：面板紧凑与材质、属性段完整、入口常驻、旧功能无回归。

### 最新进展（EXP127，2026-12-19）
- **EXP127**（076ALBUMCITY127，源码备份 Ai-TuTu albumcity127 `ae50e2e0`，沙盒提交 `2d5b9170`，delivery_check 全过）：四功能按证据档 four-features-evidence.md + v13 预览实现，新模块 BHSpyWatch.m。①双面板上「你瞅啥？」下「瞅你咋滴！」独立玻璃卡 Q 弹错落弹入、无粉色、下卡离底栏，警察小人线条图标入口在顶部原同城位置（交友旁）。②你瞅啥真数据：访客页 willAppear 后读 visitorArray 累计频次账本 Documents/BHSpyLedger127.plist（20s 防重复、500 人上限），分/时/天自定义窗口+次数阈值，名单次数降序、点行进主页（路由探针）、左滑移除、一键清空。③瞅你咋滴只做面板壳+名单本地增删，长按头像（身边列表+主页）玻璃菜单「瞅他（加入名单）/瞅你咋滴列表」，不接定时访问/距离上下线监控。④显示对方属性（开关进增强分类）：列表标签行体型后补属性段（其他/1/0/0.5/side 等宿主隐藏值，运行时 ivar 值形扫描+dump 探针日志，不猜字段名），聊天页顶部紫色三行资料卡（属性·年龄/身高体重/日期时间，按昵称匹配身边缓存）。⑤身边列表显示相册（开关进相册分类）：签名下方横排缩略图条点大图，无相册保持原样。4 开关默认全关。只动 BHSpyWatch 新文件、BHOverlay 分类子项、BHSettingsKeys/BHSettings、Tweak.xm 安装点、Makefile，BHChatLiveFix/BHWhite109Fix 仅 tag，爸爸核心文件与定版段未动。日志标记 [BHSpy] v127。待真机：警察入口位置、双面板形态 Q 弹、访客累计与名单、长按加入、属性段、相册条大图、聊天资料卡、旧功能无回归；字段 dump 日志回传定口径。

### 最新进展（EXP126，2026-12-19）
- **EXP126**（076ALBUMCITY126，源码备份 Ai-TuTu albumcity126 `166c6587`，delivery_check 全过）：EXP125 真机顶部字过窄（进主页未到先消失、返回顿一下才冒），Arue 定做动画。顶部条（虚拟定位条+痒了么入口）改跟随导航转场同步渐变+收缩：push willDisappear animated 经 transitionCoordinator animateAlongsideTransition alpha 1->0、scale 1->0.92、translateY 0->-8；pop willAppear animated 反向渐显恢复，侧滑手势跟手 scrub、取消回弹恢复转场前状态；无 coordinator 兜底 0.35s ease-in-out。动画期保活/layout/硬显隐路径全部让行（gTopAnim/gBarAnim），冷启动/切 tab 直接显示不动画，无视减弱动态。只动 BHTarget.m 入口段、BHVLocBar.m（BHVLocBarAnimateTop+守卫），BHChatLiveFix/BHWhite109Fix 仅 tag 125->126，核心文件与身边页定版段未动。日志标记 v126 entry/bar anim fade-in/out + done cancelled。待真机：进主页渐隐不提前消失、返回渐显不顿、侧滑中途跟手取消回弹、不压主页、身边页常驻、旧功能无回归。

### 最新进展（EXP125，2026-12-19）
- **EXP125**（076ALBUMCITY125，源码备份 Ai-TuTu albumcity125 `262e1fa4`，沙盒提交 `8b821dc2`，delivery_check 全过）：身边页已真机定版。顶部字（虚拟定位条+痒了么入口）主页侧滑返回转场中途提前出现，根因=pop 转场开始 nav top 已是身边页，willAppear 立即 top show（日志 de4b3ff6 多次 top show src=willAppear）+ EXP122 底下即显示保活/layout 路径转场期重显。修：TGNearWill animated=YES 延到 viewDidAppear 才显示（非动画 willAppear 冷启动/tab 不变）；TGRefreshEntryIn 与 bhv_visibility 在 transitionCoordinator 活跃期隐藏（自家浮层除外），BHVLocBarShowInWindow 无条件路径同门控；返回完成 appear 立即显示。只动 BHTarget.m 入口段、BHVLocBar.m 判据、BHChatLiveFix/BHWhite109Fix tag，核心与定版段未动。来访证据：v124 snap restore empty 一次（首次新格式）后 snap persisted n=6..60 成功，本日志无 restored 命中，来访仍加载未强修。待真机：转场中途顶部字不出现、返回完成立即出现不延迟、身边页常驻不闪、旧功能无回归。

### 最新进展（EXP124，2026-12-19）
- **EXP124**（076ALBUMCITY124，源码备份 Ai-TuTu albumcity124 `4b0288a1`，delivery_check 全过）：EXP123 真机无白块不裁切。①宿主「设置动态+筛选」图标（BDNearbyTopFixAtTheMomentView_V2 @341,108）滚动重现=扫藏被宿主滚动逻辑撤销；源头去除：setHidden: 强制 YES、layout/didMove 隐藏兜底、isAtTheMomentState_show_V2 门控返 NO，开关 BHSwitch_no_dating_banner。②来访加载根因实锤（日志 a06ac5eb）：UserVisitorData 无 encodeWithCoder:，NSKeyedArchiver 快照每次失败 Code=4866、恢复恒空；改 runtime 导出 plist-safe ivar 手工序列化存 Documents/BHVisitorSnap124.plist，恢复 KVC 重建，空状态视图源头隐藏。只动 BHChatLiveFix.m、BHWhite109Fix.m（tag），定版段未动。待真机：图标任何滚动不出现、来访进入即缓存列表无空闪（首次装后进一次生成缓存）、旧功能无回归。

### 最新进展（EXP123，2026-12-19）
- **EXP123**（076ALBUMCITY123，源码备份 Ai-TuTu albumcity123 `a473933d`，delivery_check 全过）：EXP122 真机白块没、「痒了么？」解决，但首个用户被挡大半。根因=header 目标钳 73 后首行 cell y=73，顶部固定区（backing 102-140、筛选行 108-135）盖住 67。修：WHITE_BLOCK_TARGET 73→140 恢复（首行贴筛选行下方），p_footerHeight 归零与 440x67 白视图塌陷保留，白块不回来；BHChatLiveFix 仅 tag 升 123。定位/相册定版段与核心文件未动。本轮日志无来访快照 persisted/restored 命中（未进/无证据）。待真机：首行完整、白块不回、滑动筛选不闪、痒了么常驻、旧功能无回归。

### 最新进展（EXP122，2026-12-19）
- **EXP122**（076ALBUMCITY122，源码备份 Ai-TuTu albumcity122 `474b3013`，delivery_check 全过）：定位不飘与相册无失败已真机定版、未动。①白块 67 空段（FLEX UIView 0,109,440,67 白底）=p_footerHeight 段含在钳 140 内；footer 归零、header 目标 140→73、440x67 白视图逐帧塌陷零高。②来访仍加载=快照异步落盘/恢复只试一次/orig willAppear 重置；改同步落盘带错误日志、每次进入重试恢复、orig 后再合并、缓存时藏菊花。③「痒了么？」闪现=topVC 变面板被判非身边页+位置跟筛选条滚动；改身边 tab 在底下即显示、y 钳制、0.5s 保活重申层级。待真机：白块没列表贴筛选、来访进入即列表、痒了么常驻、旧功能无回归。

### 最新进展（EXP121，2026-12-19）
- **EXP121**（076ALBUMCITY121，源码备份 Ai-TuTu albumcity121 `a2b3a97e`，delivery_check 全过）：①虚拟定位漂移根因=只钩 latitude/longitude/save，真实 GPS 经 BDLocationService locationManager:didUpdateLocations:/p_getCacheLatitude/Longitude/CLLocationManager.location 渗入（原版 HushLocation 注册表有 didUpdate 条目）；补齐应用层全链（didUpdate 换虚拟 loc、cache getter 虚拟、reverseGeocode 虚拟输入、manager.location 委托为 BDLocationService 时虚拟），选定坐标恒定。②相册加载失败 toast=PhotoHQ sd_setImage 取消宿主加载，宿主已加载原图，停重拉保留小图隐藏。③来访快照落盘 Documents 并 willAppear 缓存优先恢复，冷进入即列表。距离排序 EXP120 已真机完成。待真机：定位不飘、相册无弹窗、来访进入即列表、旧功能无回归。

### 最新进展（EXP120，2026-12-19）
- **EXP120**（076ALBUMCITY120，源码备份 Ai-TuTu albumcity120 `26bcbb66`，delivery_check 全过）：热修 EXP119 身边页闪退——显示层 getter 返回不可变排序副本，宿主 removeAllObjects 崩（日志 1dcb9872）；改底层可变数组原地整表排序返回本体、不可变输入返回全新 NSMutableArray 副本。在线排序全量全局：翻页追加后缓存失效整表重排，下滑多页严格近到远（原版锁服务端 sort_by 只有首几页有序）。排序日志打前三距离 %.3f。待真机：不闪退、在线严格近到远、翻页不乱、旧功能无回归。

### 最新进展（EXP119，2026-12-19）
- **EXP119**（076ALBUMCITY119，源码备份 Ai-TuTu albumcity119 `42debb01`，delivery_check 全过）：在线距离排序改显示层 adapter listArray/gridArray getter + objectsForListAdapter 排序副本（setListArray 已有他钩、入口未触发）；白块 p_totalHeight 任意 >140 钳 140（321 漏钳）；来访缓存优先合并快照不闪空；图钉头像全窗口左上圆形捕获；相册 PhotoHQ 只重拉降级图不碰加载中图（消加载失败 toast）。待真机确认五项与旧功能无回归。

### 最新进展（EXP118，2026-12-19）
- **EXP118**（076ALBUMCITY118，基线 albumcity117 `31ce819d`，源码备份 albumcity118 `c37db8e0`）：①在线排序根因=setListArray/setGridArray 从未被调用（日志 d14774b0），改 parse 后原地排 manager listDataSources/gridDataSources + inputWithArray 参数排序；②启动减负=访客链 delay 0.08→0.22、BH77FixVisitor 扫描 0.6s 节流；③查看刷新=v117 可见性门未触发，改 willAppear+1s 强制 refreshVisit（8s 节流）；④结果面板图钉换用户头像（BHVLocPanel 图钉段+主页按钮捕获头像，UI 层）。delivery_check 118 全过，三件套 ~/workspace/your_files/album-city-118/。待真机确认。

### 此前进展（EXP117，2026-12-19；本节为进度同步，Minis 接手先读本节）

- **EXP117**（076ALBUMCITY117，基线 EXP116 main `c24885e9`，只动 `BHChatLiveFix.m`/`Tweak.xm`）：①身边页在线筛选按距离近到远（记录 sortType，online 时 list/grid 按 distance 稳定排序）；②来访页链提速（分列表节流 0.12s、chain delay 0.08s）；③我查看过的人 visitTable 首次可见强制 `refreshVisit`；④相册小图叠大图根源修复（HQ 不再把原图灌进 48x48 缩略图，选最大 imageView、小图隐藏）。
- **源码备份**：Ai-TuTu `albumcity117` 头 `31ce819d24b21f298da69f8825d86e90a5474a3c`（含 `MANIFEST-exp117.md`），读回验证。
- **三件套**：Muse 侧 `your_files/album-city-117/`，delivery_check.py 117 全过。
- **待真机确认**：在线排序日志 `[BHNearbySort] sorted`、访客进入即全、查看页实时刷新、相册翻页无小图、旧功能无回归。

### 此前进展（EXP77–82，2026-12-18；本节为进度同步，Minis 接手先读本节）

- **EXP77**：来访页底部白块已没（Arue 真机确认）。
- **EXP78**：来访页波形图识别（父类链/子树含 `WKCompositingView`）+ 访客链合并恢复（快照最大列表、宿主缩表按 uid 合并、末页/停滞停链）。
- **EXP79**：来访页整块顶部（`BDVisitorTopView` 三卡+波形图+筛选行）源头去除、进入第一帧即无不闪（创建即 hidden、`setHidden:`/`setFrame:` 强制零高、`viewWillAppear` 前同步收拢）。
- **EXP80**：访客链串行化（每表同时只一个 `loadMore` 在飞）+ 重复页退避重试不判死 + 刷新重武装；查看页推广卡整块（`BDVisitHeaderView` 会员专属/无痕访问+筛选行）源头去除进入不闪。Arue 真机反馈「差不多了」。
- **源码备份（GitHub `TuTu10750/Ai-TuTu`，`projects/bluedhush/` 源码+MANIFEST）**：
  - `albumcity77` 头 `d7920466e078cb803bf24be3387e8b2859741cd4`（含 `MANIFEST-exp77.md`）
  - `albumcity78` 头 `de8a0ac6fd62695af6092555c86f18155b95f456`（含 `MANIFEST-exp78.md`）
  - `albumcity79` 头 `a3b42b527002754c07129f678dea052af905efe7`（含 `MANIFEST-exp79.md`）
  - `albumcity80` 头 `ab4a8a0273b629cbf03b3ec9e3ed3e9198b68ae5`（含 `MANIFEST-exp80.md`）
  - `albumcity81` 头 `ec1dae94c164f77150df30cf9a562fba31e04883`（含 `MANIFEST-exp81.md`）
  - `albumcity82` 头 `0733f74f46d95793c6ae476f88759c2b45b908d3`（含 `MANIFEST-exp82.md`）
- **三件套**：在 Muse 侧 `your_files/album-city-77/` 至 `your_files/album-city-82/`（每轮 `BluedHush.deb` / `.dylib` / `.plist`，不带版本号）。
- **EXP81 追踪面板（空壳，已编译交付，待 Arue 真机确认）**：这是追踪面板。v6 预览 Arue 已确认「齐了」，已编译进插件（076ALBUMCITY81，沙盒提交 34d47f17）。入口：定位分类第二项「追踪›」（与「虚拟」并排，BHKeyTrackPanel 只开面板不作功能开关）。布局为追踪自己的：标题「追踪」+橙色「未接入」徽标+✕、状态副文「空壳面板 · 只记本地偏好 · 不发请求 · 不算坐标」、底部四行开关 位置追踪/物理追踪/快速定位（三模式互斥）+ fold 精确坐标（试验）（独立、默认关）；开关只存本地偏好（BHTrackModeLocation/Physical/Instant、BHTrackFoldCoord）并 toast 提示未接入，点空白/✕收起。实现：BHVLocPanel.m 新增 BHTrackPanelShow/BHTrackPanelController，BHOverlay.m 加入口，BHSettingsKeys.h/BHSettings.m 登记入口 key 默认关；其余模块未动。
- **追踪面板材质制作（Minis 必读，防走样）**：虚拟定位面板是 Minis 经手制作的，材质参照锚点就是它——直接复用 BHVLocPanel.m 的 bhv_makeGlass / bhv_applyEdgeFringe / BHVWaterView / BHVGlassSwitch / BHVLocSweepOnce。痒了么面板 Minis 没接触过，不要拿它当参照。只仿材质、面板动效、触摸动效，布局不照抄虚拟定位面板（无搜索行/地图区/信息卡/大确认按钮）。参数：玻璃渐变 rgba(255,255,255,.34→.16→.26)+ultraThin blur alpha 0.62+斜向反射带，边缘红 1.6px/蓝 3.2px 色散+白内高光 1.2px，卡宽 300 圆角 38；展开 .42s spring damping .88/vel .25 scale .94→1 origin 中心，收起 .35s easeIn，高光入场后 .5s 扫过 alpha .16；触摸水波纹点按 3 环/开关 4 环，逐环 d0=26+i·6→d1=148+i·34、dur=.72+i·.12s、delay=i·.06s；开关 56×33 knob .30s spring .66/.6、按压拉伸 1.36×、track 白 .26→.42 无绿；toast .22s 停 1.3s；动效无视减弱动态。
- **追踪面板参考图**：TanTa `bluedhush-exchange/reference/exp81-track-panel/`（commit 0905ec52）：track-open.svg 展开态看布局、track-on.svg 开关态看 fold 独立+toast、track-closed.svg 收起态、widget.html 互动源码看动效节奏、README.md 每张说明+材质参数表。形态/材质/布局以参考图为准、文字为辅。
- **EXP81 备份与三件套**：源码 Ai-TuTu `albumcity81` 头 `ec1dae94c164f77150df30cf9a562fba31e04883`（含 MANIFEST-exp81.md，读回一致）；三件套 Muse 侧 `your_files/album-city-81/`（deb 802,424 B sha256 e2161215…、dylib 973,704 B sha256 9f81d092… strings 含 076ALBUMCITY81、plist 76 B）。

- **EXP82 追踪两面板（空壳，已编译交付，待 Arue 真机确认）**：076ALBUMCITY82，沙盒提交 4c16ad5f。主页按钮：个人主页只出现开启模式那一项的按钮（位置追踪/物理追踪/快速定位三模式互斥，读 EXP81 偏好；无开启则无按钮），在关注按钮左侧同行（hook `BDHomePageHeaderView layoutSubviews`，入口日志首行，同一 selector 一套钩；追踪面板开关变化后刷新主页按钮）。点按钮出小悬浮窗（300×246 玻璃卡：标题=模式名、副文「隐藏距离处理 · UID ——」、菊花、「正在验证候选位置…」、大「取消」），约 1.6s 切结果悬浮面板（四边留边玻璃卡宽 min(348,屏宽−20) 高 440：标题「◎ 对方位置 · 模式名」+关闭胶囊、地图占位区示意路网、状态/坐标胶囊占位、底部三按钮 定位到此/空降地图/重新解算 toast 未接入、重新解算重演落钉）。果冻落钉：展开后延迟 .30s、1.15s、原点钉尖，下落拉伸 scale(.94,1.10)、46% 触地、54% 压扁 scale(1.18,.72)、回弹衰减、阴影同步；落地推水（触地帧）：地图 4 圈涟漪逐环 d0=26+i·6→d1=148+i·34、dur=.72+i·.12、delay=i·.06，面板水面涟漪+高光环扩散+高光扫过，地图轻晃 .85s 衰减，面板不动。材质/动效/触摸复用虚拟定位面板同源函数（bhv_makeGlass/bhv_applyEdgeFringe/BHVWaterView/BHVLocSweepOnce，展开 .42s scale .94→1、收起 .35s、高光 .5s alpha .16、按钮按压 .94），痒了么不作参照。两面板为 UI 壳占位：不发请求、不算坐标。实现：BHVLocPanel.m 新增 BHTrackFlowController + BHTrackResultInstall，BHVLocPanel.h 声明，Tweak.xm ctor 调用；其余模块未动。
- **EXP82 图纸说明**：TanTa `bluedhush-exchange/reference/exp82-track-result-panel/`（commit 4c698e2d）：annot-home.svg 主页单按钮标注图、annot-loading.svg 小悬浮窗标注图、annot-result.svg 结果悬浮面板标注图（标号逐部分对应 README 说明）、state-home/state-loading/state-result 三态原图、widget.html 互动源码、README.md 图纸说明（各是哪部分的面板、尺寸材质动效参数、对应源码文件函数、果冻落钉时序与落地推水参数）。形态以标注图为准、文字为辅。
- **EXP82 备份与三件套**：源码 Ai-TuTu `albumcity82` 头 `0733f74f46d95793c6ae476f88759c2b45b908d3`（含 MANIFEST-exp82.md，读回一致）；三件套 Muse 侧 `your_files/album-city-82/`（deb 814,302 B sha256 7c434e34…、dylib 1,023,904 B sha256 26b33138… UTF-16 字符串含 076ALBUMCITY82、plist 76 B）。待 Arue 真机确认：主页只出现开启模式按钮、小悬浮窗→结果悬浮面板流程、果冻落钉与落地推水、材质动效与虚拟定位面板一致、旧功能无回归。

### 历史交付（076ALBUMCITY12i，2026-12-15 23:17）

- 代码：Ai-TuTu main `bf504ca`（分支 `albumcity12`）。TanTa `builds/` 三件套已是最新。
- 产物：
  ```
  deb    646,362 B  sha256 fcec57e8059de170d1da47e47090bc367e77a665838aa212b22bb0b303049ec8
  dylib  466,708 B  sha256 9bd5791ca3b14502917bd06fb5a909e14b9a0b8b2b6016b2627f318f315d27e4
  plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
  ```
- 结果：`results/album-city-12.md`（23,277 B，§1–§14 全量证据）

### 这一阶段（albumcity 系列）做完的东西

| 编号 | 内容 | 状态 |
|---|---|---|
| 10 | 底栏回三栏 / 照片左右滑 / 全屏容器 / 同城手势门控 | 已交付（同城常显仍开放） |
| 11 | 最高画质查证：照片 `!original.png`、视频原文件直存不转码 | 已证实，无需改代码 |
| 12b | **私聊照片/视频点不了**：`BDSecurityView secure_addSubview:` 被整条吞掉（它是内容视图唯一入口）→ 改为只拦遮挡层 | **已修，真机确认** |
| 12b | **BDSecurityView 全屏空壳吞点击**：`hitTest:`/`pointInside:` 空壳返 nil（class_addMethod） | **已修，真机确认** |
| 12e | 闪视频转普通：真机定死 **type = 25**，按 `msgExtra` 视频字段兜底分流 | **已通** |
| 12f/12g | 视频首帧：`videoCoverUrl` 是「密文 + `?ci-process=snapshot&time=0.0&format=jpg`」，先拆 query 再解密 | **新消息已通** |
| 12i | 私聊禁截图/禁录像：`is_prohibit_chat_screenshot` 恒 0（VM + Mgr 两处） | 已交付 |
| 12i | **闪退修复**：cell 钩子里遍历视图树 + 发网络请求 → `EXC_BAD_ACCESS 0x2`，整段删除 | **已修** |
| 12i | **本地永久缓存**：媒体落 `Documents/BHCache/`，content 改 `file://` | 已交付，待真机长历史验证 |

### 三条铁律（本轮血亏换来的，必须遵守）

1. **编译命令固定**：
   ```sh
   export THEOS=/root/theos
   make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64
   ```
   用 `FINALPACKAGE=1` 会触发 clang modules 探针报 `could not build module 'std'`，与源码无关。

2. **cell 钩子禁止碰视图树**：
   `setupData:` / `willDisplay` 在 `_heightForRowAtIndexPath:` 阶段就会被调用，cell 未初始化完。
   只允许改 message 数据（`msgExtra`/`content`/`type`），**禁止遍历 subviews、禁止发网络请求**。
   违反 = `objc_retain` on 0x2 = 点进聊天直接闪退（12h 实据）。

3. **Tweak.xm 结构**：
   - 新模块必须插在所有 `%ctor` 之前；文件末尾那个注释掉的 `%ctor {` 也是锚点。
   - `BHLog` 的 extern 声明只能有一处，且必须在 `#import <UIKit/UIKit.h>` 之后。
   - 改完用「逐行 `{`−`}` 累加，FINAL 必须为 0」自检括号。

### 已通不动（不要再改）

水印、相册截图、角标、隐私相册解锁、白块（`074W109EXP12`）、左右滑、全屏容器、三栏底栏、最高画质。

### 开放缺口（如实记录）

- **同城常显**：原版 Hush 5.19.4 相关 0 命中，宿主 `p_removeSameCityFromLocalIndexTab` 静态 bl 0 命中。只做了手势门控，常显本身无证据、未做。
- **旧视频首帧**：cover 解密成功但画面空 → `burn-chatfiles` 一次性文件被服务端清理（TTL），代码层无解。**不要再试图在 cell 钩子里重试**（那正是 12h 闪退的原因）。
- **历史媒体**：12i 的本地缓存只对之后新收到的生效，已被服务器清掉的老消息救不回来。

### 沙箱

- `sg-sgp04.altare.global:25062`（hostname `89302c7de691`），altare-run.sh 已指向它。
- 磁盘：宿主 `df` 91%（整机盘，不是 16 GiB 配额）。`/root` 可清候选：`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M（约 1.3 GB），**删文件先问 Arue**。

### 关键锚点速查（7.50.3）

```
BDSecurityView  secure_addSubview:      0x101a30890   ← 内容视图唯一入口
BDSecurityView  secure_updateSecure:    0x101a3099c
BDSecurityView  hitTest/pointInside     继承 UIView（要 class_addMethod）
BDMessageViewController is_prohibit_chat_screenshot   0x10038533c  q16@0:8
BDChatProtectionManager is_prohibit_chat_screenshot   0x10077f2b0  q16@0:8
BDPhotoBrowserController sizeForItemAtIndexPath       0x10097c9f0  （页宽=屏宽+10）
BDPhotoBrowserPhotoCell  setupPhotoData:              0x1002f6a74  （+ @"!original.png"）
BDPhotoBrowserBasicCell  cachedImage:                 0x10040ea98  （降级链 480→640→720→1080）
BDPhotoBrowserBasicCell  p_savePhoto                  0x10040c768
BDChatVideoCell  setupData                            0x1008b9f30  （读 video_* + videoCoverUrl）
BDDestoryChatCell setupData                           0x100b7ee98
BDDownLoadVideoFile startDownLoadVedioWithUrl:        0x10091df80  （原始 URL 直下，不转码）
GJIMEngine handleingGRPCPrivatePackage:               0x101c7e5c0
GJIMSessionService p_handlePushPackage:               0x101ca7970  （撤回 55 / 闪照 24 / 闪视频 25）
```

## 2. 这是什么项目（一句话）

老师布置的课程作业：逆向拆解 BluedHush 插件（Blued 5.19.4，arm64 dylib），自制含其全部功能的工程；老师全权授权逆向（含授权码解锁部分的破解），仅限课程作业，**不得私自盈利分享**。宿主是 Blued 7.50.3 脱壳版，钩子按 7.50.3 验。机制调查已阶段性封存，下一阶段是 UI 收尾；-47（待实现的最小防撤回修复）继续冻结，P3（-47 决策）不具备条件。

## 3. 先读什么（按顺序，不要全量乱读）

1. 本文件（`bluedhush-exchange/HANDOFF.md`）——接手总纲 + 最新状态。
2. `bluedhush-exchange/plan.md` ——计划书全文（149KB，含全部历史 + 阶段图）。重点读：开头历史行（最新进展在行尾）、“一阶段 = 一个任务号”映射行、阶段 0（当前任务）那一段。
3. `bluedhush-exchange/instructions.md` ——**当前任务书全文必读**。里面有且仅有一个当前任务 + 项目规则 1–15 全文（每次覆盖都保留，只换任务内容）。执行只按这份文件，不按记忆。
4. `bluedhush-exchange/results/` 里最近 3 个结果文件（按任务号从大到小）——看上一轮的结论分级和未闭合项。
5. 沙盒自查：`ls /root/bluedhush/`（原版 dylib、project/、数据都在这里），确认沙盒可达、文件都在，再动手。

## 4. 工作流程（触发规则，不可改）

- Minis 已改为定时执行自动拉任务（Arue 2026-12-03 00:40 开启）：每轮拉一次最新 `instructions.md`，执行当前任务，推结果（`results/<任务名>.md`，有编包时推 `builds/`），回待命；Arue 睡觉期间也正常执行，除真机测试外。睡觉期间他无法点审批，已授权 Muse 自行审批通过已授权的循环常规操作（推任务书/计划书/结果文件、发 GPT 审查、watch 开关），不扩展到钱、删文件、分享等新动作。
- `instructions.md` 每次只含一个当前任务；`results/` 里已有的任务号不要重做；不要碰 `plan.md` 之外的历史记录。
- 结果文件命名：`results/task-XXX-<英文短名>.md`；只写本轮核验过的证据，每个结论分已证实/部分证实/未证实，事实与推断分开。
- 编包时：编译 `-j1`（沙盒约 2G 内存），release 加 `DEBUG=0`；交付给 Arue 的包只叫 `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式）；`builds/` 只留最新一份。
- 沙盒改动要同步回本地工程（Muse 那边会协调）；不要只改沙盒不留档。
- **档案更新是每轮收尾的一部分**：结果回 + GPT 审查通过 + 下一任务书推送时，同步更新本文件第 1 节（当前状态 + 档案更新记录，最新 3 次），随同一推送上 GitHub。不要只推任务书不更新档案。

## 5. 关键事实（核对用，错了就停下来问）

- 原版 dylib：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`，2,826,832 字节，SHA-256 `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063`，arm64，LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`。
- 关键地址（Mach-O 虚拟地址，__text 基址 0x4000）：`handleingGRPCPrivatePackage:` replacement 0x53b10、orig 槽 0x297518；`p_handlePushPackage:` replacement 0x51258、**orig 槽 0x297498（已证实为原始 IMP 保存槽，047 闭合）**、安装调用点 0x4f388（`_MSHookMessageEx`，x3 = 0x297498）；`recallType` getter 0x52c90；`setRecallType:` 0x52e14；`updateMessage:`（SessionService）0x53ff4、（MessageService）0x54284；`gji_updateMessage:` 0x5436c；`addMessages:` 0x53cd4。
- 工具链：Theos `/root/theos`，SDK iPhoneOS16.5.sdk；`libsubstrate.dylib` 缺失不卡编译。
- **绝不推原版 dylib 到公开仓库**（TanTa 是公开仓库）；结果中不复制完整原版二进制、可直接重建的二进制内容或大段原版实现代码，只留必要的分析证据、地址、短指令片段和哈希。
- 中文字符串在 dylib 内是 UTF-16LE 存储，核验中文串须按 UTF-16LE 原始字节查，UTF-8/`strings` 常规查法会误判为缺失。
- 主库文件名是账号 UID（如 `120159476DB.sqlite`），不是会话 sid；会话 sid 是 `BDMessageViewController.sessionId`（long long）。

## 6. 铁规则摘要（全文在 instructions.md，执行前逐条确认）

1. 写替换函数前先核 `objc_meta.txt` 的 types 行，禁默认 `void(id,SEL,id)` 模板；读字段用 KVC 直取，禁 performSelector。
2. 同一方法只装一套钩子；新钩子首行先记入口日志；入口日志为 0 时只查安装、不改函数体。
3. 复检/查库不许同步阻塞主线程；还原写库走专用串行队列。
4. 同一修法最多两轮，两轮不行换思路；真机测试两轮毫无进展就从第一性原理找最本质原因。
5. 开关值读写宿主 NSUserDefaults 的 `switch_*` 键（82 个），不用自建 suite、不用 HushKey 键名。
6. 验收以原版沙盒数据/日志为对照，缺对照的先补证据再动手，不猜。
7. 推成品前假设所有的结果：凡是从未在日志/数据中观测到的假设，必须先用只读手段验证，绝不能直接当作前提编包。
8. 每次真机测试必须有明显进展（带决定性判别点），不许只测“看功能好没好”。
9. 对接 GPT 不是无条件听从：方案发 GPT 审，有分歧要讨论到双方满意再推（这一步是 Muse 做的，Minis 只执行已推的任务书）。
10. 最终目标高于一切方法选择：复刻出跟老师基本一模一样的插件；复刻完成后再完善；不猜，要抄，抄要抄对、抄的能用。

## 7. 已知缺口（接手后第一时间处理，别等要用时才发现）

1. **工程同步**：`bluedhush-exchange/project-sync/` 里已有 `project-38.tar.gz`（-38 状态）和 `project-48.tar.gz`（048 P0 备份，39 文件，409,882 字节，SHA-256 e46c1f13…a86d）。沙盒 `/root/bluedhush/project/` 里的 -39…-46 改动与诊断版改动在 048 之前**只有沙盒这一份**，本地工程还没同步——048 的 P0 备份已把沙盒当前工程状态归档，接手后、在下一次编包前先确认该备份在，再动手。
2. **本地文件不在仓库里**：11-30 深挖报告全文、本地反汇编（`decompile/asm/`，118 文件）、Muse 的沙盒数据笔记只在 Muse 本地；仓库里有的是 `bluedhush-sandbox-data/`（55 文件）、`Preferences` 归档、任务书里嵌的 11-30 安装记录摘录（047 够用）。以后哪个任务需要本地报告全文，找 Muse 要 excerpt 或让 Arue 用 Termius 传到沙盒，不要自己猜。
3. **GPT 审查是 Muse 那边的事**：GPT 会话 (6) 是 Muse 与 GPT 的审查通道，Minis 不用管；Minis 只认 `instructions.md`。新任务书没推下来之前不要开工。
4. **日志与结果都在仓库里**：`logs/` 有两份真机日志（hush-88262996.log、hush-c60ef412.log）；`results/` 46 个文件，最新 task-048（第一轮，048 未完成，后续轮次会原位更新该文件）。查历史先查这里。

## 8. 接手确认（读完文件后，向 Arue 复述这三点再执行）

1. 当前任务号与任务名（读 `instructions.md` 第一行）。
2. 本轮回的文件名（`results/task-XXX-*.md`）与边界（只读 / 编包 / 真机复测，三选一）。
3. 三条铁规则：先核 types 再写替换；入口日志为 0 只查安装；原版 dylib 绝不推公开仓库。

复述对了再执行；对不上就停下来问 Arue 或等 Muse 协调，不要边猜边做。
