# EXP169
Log BHOverlay-44324432: no crash, zero pics, emoji pill shown, blank pill.
Diagnosis: photowall base=0, persist pics=11 zero strip/rowHeight/refresh, fetch161 urls=0 x8, dual done x0, emoji pill hidden inner 19x15 img=1.
Fixes: delegate-style base capture, cached-pics height recalc, pill container hide + blank-pill pass. Zero feature deletion.
Trio deb 904326 7fc875bc / dylib 1325936 c6a499f8 / plist 76 8c97ffce. delivery_check 169 PASS. Ai-TuTu albumcity169 19ef9359.
Device: enter a profile once (base capture), list pics show, emoji/blank pill gone, no crash.
