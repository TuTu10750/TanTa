# EXP186 strip-ok row height + inline attr tag (2026-12-20)

- Branch: Ai-TuTu albumcity186 cf74eb23 (Minis), base albumcity185 72e18f55 (taskbook) / 5003c399 EXP185
- Measure (2 current + 3 original refs): current row spacing 237-242px ~79-81pt even, one +34px real album row; tags still off vertical +25px (~8pt) horizontal +125-142px (~42-47pt). Original form is same-line inline: 42/ 174cm/ 80kg/body/ 0.5, dynamic count separate pill.
- Fix1: row height +72pt only for uids whose album strip really built (g186StripOk); no-pic/not-fetched/negative-cache/badge-only all original 80pt, no blank reserve; first strip build add+refresh once; log v186 strip-ok.
- Fix2: inline attr tag per original ref (switch default on): attr merged into info-line text (...kg/other), no floating right chip; prepareForReuse restores original text anti-mix.
- Trio: BluedHush.deb 921410B sha256 cd8b566000e66c774d1ee2aafeb5a7a96f89fb1da71dbcf45def9df3c82bfd94; BluedHush.dylib 1360172B sha256 f93673a4a20e188c2799dc8c84eedb86371591ccc27054e6b2842808aabd21c2; BluedHush.plist 76B sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
- delivery_check 186 PASS, tag 076ALBUMCITY186
- Not device-confirmed. Verify no-pic rows 80pt compact no blank, album rows v186 strip-ok cellH~152, info line inline no floating pill, photowall done urls>0 http=200 share (-1202 zero).
- backup-exp186 base64 trio pending Arue release (execution-risk notice on fetched trio, same as 183/184/185); local trio in your_files/album-city-186/
