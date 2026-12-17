# EXP63 076ALBUMCITY63
Root cause panel: ultraThin + white0.12 + white text/off-card white0.09 on white host (screenshot/log material=ultraThin+white0.12).
Fix: thickLight + white0.42 tint + panel0.55, dark title/off-card/cancel text.
Root cause top delay: ctor bar skipped no-window; nav load/willAppear 03:05:13, appear topVC=- 03:05:14, bar installed only in 1.5s delayed block, entry/bar shown 03:05:22 layout/sortbar. keyWindow/rootVC nil at first lifecycle, strict TGTopVC/bhv_visibility hid top.
Fix: nearby VC view.window authoritative synchronous show at load/willAppear/appear, scene-aware main window, BHVLocBarShowInWindow, window-key/scene-active events, no periodic inspection.
Trio deb 688720 ec407420456a16eadcca7b3caf32897c42a4f56a223fad3c63dfd5f0e7a799bb / dylib 773744 20cb8544e43e4d1c0a8f3d3b28ba9f4f0e2369b9c1f387d730bc39b19534f0fd / plist 76 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5. Tag63=7 tag62=0 Mach-O arm64.
