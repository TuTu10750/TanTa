# EXP49 三件套 base64 备份（2026-12-17）

连接器 snapshot 仅收 UTF-8、create_or_update_file content 为字符串不收 base64，
二进制无法原样推 builds/ 同名覆盖（snapshot 实测拒绝：BluedHush.deb is not UTF-8）。
故 deb/dylib 以 base64 文本备份于此，可字节级还原：
  base64 -d BluedHush.deb.b64 > BluedHush.deb
  base64 -d BluedHush.dylib.b64 > BluedHush.dylib

- BluedHush.deb 673844 B sha256 a096b170fc224d8981dc3bc1128754a3c280b6cd6c290cca3871bbbb42722b78
- BluedHush.dylib 722952 B sha256 e54b0889c053668a4ebfda209c3e70970fa83027307b2d1928200ffada53ebbe
  （符号文件 symbols/BluedHush.unstripped.dylib 与此同内容同 sha256，一份备份覆盖两处）
- BluedHush.plist 76 B sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
  （builds/BluedHush.plist 远端已同内容 blob 5a7ce141a79c7003651bd98f512bf69ac516e939）
- 代码 Ai-TuTu albumcity49，备份清单 projects/bluedhush/EXP49-BACKUP-MANIFEST.md
- 结果 results/album-city-49.md commit 28dc084eaf85e04c42e421b8ba4e3a6161623eb9
