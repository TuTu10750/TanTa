# EXP185 session-reuse + row72 + chip tight (2026-12-20)

- Branch: Ai-TuTu albumcity185 5003c399 (Minis), base albumcity184 337a6b60 (taskbook) / 6affb7a2 EXP184
- Four-layer accounting (184 log): sniff hooked didRecv=84 didComplete=105 hit=6 AlbumSniff hit=0; background fetch all errCode=-1202 (cert untrusted, sharedSession); pics_v2 load 26 pos/0 neg; strip y=92 in cellH=80 (outside cell, invisible)
- Fix1: reuse host NSURLSession captured in dataTask hooks (g185Session) for active photowall, inherits host cert trust; log v185 session-reuse=1
- Fix2: row height uniform +72 only when pics (original ref measure no-album ~80pt, album +72~78pt); privacy badge row no longer撑高
- Fix3: chip anchored to text end same row tight (was container right edge, ~46pt off), empty tail still tightened
- Trio: BluedHush.deb 921988B sha256 165e0071c0588e7dd0fd714dcc73b3a806f5901decb016dbcc9ed34ff787b006; BluedHush.dylib 1360164B sha256 f50432ab8a7f95ef5b8334a1a12c28be29d87894db35728cd93fb207a4d35f0c; BluedHush.plist 76B sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
- delivery_check 185 PASS, tag 076ALBUMCITY185
- Not device-confirmed. Verify v185 session-reuse=1, photowall done urls>0 http=200 (-1202 gone), album cellH~152 strip visible, no-album 80pt even spacing, tags same row ~4pt no empty tail.
- backup-exp185 base64 trio pending Arue release (execution-risk notice); local trio in your_files/album-city-185/
