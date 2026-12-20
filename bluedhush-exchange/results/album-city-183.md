# EXP183 result (2026-12-20) pending device
Base albumcity182 cde566c4; Ai-TuTu albumcity183 591641ab (Minis).
182 device: misalignment, no album, pages stuck loading, white block back. Root: delegate sniff wrapper orig lookup by class-name key missed (host delegate subclass) -> host URLSession callbacks swallowed -> stuck loading/white block.
Fix P0 zero-deletion: orig via class chain always called first; bounded copy target URLs only 2MB cap; parse/census/persist async serial queue off callback thread; @try guard; A/B sniff switch BHSwitch_182_delegate_sniff default on + album_fetch independent; log v183 sniff hit/drop/pass. White-block final values untouched; UI row-height/pill/strip unchanged (Q4 not extracted).
Trio deb 919360 sha256 cf5ddf15f16d7cdb47319c3d6eaa53423d16a448f428f6c44ecb2e7a53303ee4; dylib 1360132 sha256 80f157d424d4a33327e04bceba28f603cf6202469e2d644e49c794da25f3a825; plist 76 sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5.
delivery_check 183 PASS re-verified. TanTa backup pushed by main thread (Minis partial clone failed).
