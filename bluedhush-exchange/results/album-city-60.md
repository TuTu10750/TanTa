# EXP60 (076ALBUMCITY60) self-compile result
Root causes (EXP59 log BHOverlay-5cae090b.log):
1. Like display false-failure: iliked=1 8/8 host failure callback, iliked=0 8/8 resp200+verify success. Homepage still liked.
2. Visited cooldown reset: start skipOn=0 skipVal=24 skipUnit=0 sessionVisited=0; panel field tap toggled skip-visited off; session set in-memory only.
3. Same-city hangs: BHCityRemoveInstall delayed 1.5s in ctor, host already built page (p_initData/viewDidLoad hits=0, only layout remove n=1..20).
Fixes:
- Like failure callback -> re-fetch same attempt/page, iliked==1 = confirmed success (已赞再点一次), writes like cooldown; else failure/unconfirmed truthfully.
- Skip-visited: one-time default-on migration (original skip_recently=true), field/unit taps don't toggle, seed sessionVisited from persisted BHFindVisitedAuto within 分/时/天 window, record visit at dispatch, prune >30d.
- Same-city source: install in ctor immediately; subclass-only addChildViewController: blocks BDNearbyDynamicPageViewController joining; p_addChildViewControllers purge; localIndexTab same-city entries filtered before orig; AB forced + p_sameCityShow blocked retained. No periodic sweep.
Build: make package ARCHS=arm64 MODULESFLAGS= FINALPACKAGE=1 EXIT=0. Trio deb 686384 (021ed9c5) dylib 773128 (261b3242) plist 76 (8c97ffce), tag60=7 tag59=0.
Device checklist: cold start nearby no same-city/上海 tab flash; already-liked shows 已赞再点一次 not failure; restart task within cooldown does not revisit; manual like no crash; live/recommend cards absent.
