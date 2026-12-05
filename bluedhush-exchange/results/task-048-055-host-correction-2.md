# 任务 048-055-HOST-CORRECTION-2 — 候选清单勾稽与遍历失败路径补正（只读）

- task_id: 048 · task_revision: 055-HOST-CORRECTION-2 · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `637048d582`（055-HOST-CORRECTION-2 任务书推送，2026-12-05T12:45:36Z = 20:45:36 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 055-HOST-CORRECTION / 055-HOST / 055-P0 / 055-P0-CORRECTION 或任何已有结果文件。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-…3DFD` / arm64 | 4/4 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| 055-HOST-CORRECTION 结果 | 内容 SHA-256 `bbc2175f8b3119590c38c885fe879388af60359505c4060dc47a7ea5d12ecd4e` | 核验一致 |
| 工具链 | `llvm-objdump` + capstone + python | 未用 Theos；未改 HushLicense/配置/构建产物 |

## 1. 候选清单勾稽（独立重数）

### 1.1 重数方法与结果

- 目录：`/root`、`/tmp`、`/opt`、`/home`、`/srv`、`/usr/local`、`/var/lib`、`/var/tmp`、`/mnt`、`/data`；**无大小门槛**。
- Magic（8 种）：`feedface`/`cefaedfe`（32）、`feedfacf`/`cffaedfe`（64）、`cafebabe`/`bebafeca`（FAT）、`cafebabf`/`bfbafeca`（FAT64）。
- 去重口径：按规范化唯一文件路径去重（同一路径不重复计；不做符号链接跟随）。
- **实测：原始命中 43，去重后 43，无重复路径；遍历失败 1 项（`/data` 不存在）；悬空符号链接 15 条（另列于 §2）。**
- 分类：**原有 3 + 新增 40**；新增 40 = `.o` **22** + `.a` **6** + `.dylib` **12**。

### 1.2 43/42 差异裁决（只依据路径与完整 SHA）

- 独立重数 **43**，与 055-HOST-CORRECTION 的 43 一致；与 GPT 事后审查的 42 **不一致**。
- 第 40 个新增候选（GPT 上一轮 21 个 `.o` 清单遗漏的那一行）：

| 项 | 值 |
|---|---|
| 完整路径 | `/tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o` |
| 大小 | 76,488 B |
| **完整 SHA-256** | `a411c689a663905c3880e79814fc9599a32504e0e5866268cb3a4a8e58c0d47f` |
| filetype / ncmds | OBJECT / 9 |
| 此前未被计入的具体原因 | 该文件在构建产物排序中位于 `HushPrivacy.m.…o` 之后、`HushRisk.m.…o` 之前，GPT 上一轮逐行清单在相邻处漏列此一行（本轮实测路径与完整 SHA 存在、且与表中任何其他行路径不重复）。 |

- 结论：**以原始扫描 + 唯一路径 + 完整 SHA 为证，候选总数 = 43（3 原有 + 40 新增）**；不预设任一方的数字为误计，差异仅此一行。

### 1.3 候选全表（逐行，完整 SHA-256）

| 类别 | 路径 | 大小 | 完整 SHA-256 | filetype | ncmds | LC_UUID | 7.50 UTF-8/UTF-16 | classlist | 5类 |
|---|---|---|---|---|---|---|---|---|---|
| 原有 | /root/bluedhush/BluedHush_5.19.4_1031-0011.dylib | 2826832 | 57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063 | DYLIB | 38 | 4C4C4458-5555-3144-A1F0-8DB24AFF3DFD | 1/2 | 82 | 0/5 |
| 原有 | /tmp/imgc048/Blued | 161699808 | 47a49b325924ac33f5cb81b2e51ce26648b3b7b5b46d915e5b7f21ef4e240f4a | DYLIB | 153 | 5011EF41-3065-3A51-9104-C30C54190D58 | 0/0 | 14839 | 5/5 |
| 原有 | /tmp/imgc048/OriginalHush.dylib | 2992960 | faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c | DYLIB | 38 | 4C4C4458-5555-3144-A1F0-8DB24AFF3DFD | 1/2 | 82 | 0/5 |
| 新增 | /root/bluedhush-exchange/bluedhush-exchange/builds/BluedHush.dylib | 473648 | 68da4def2b8fa109efd962eb0fff487b5be081e031a692c3922d22932b1b0185 | DYLIB | 37 | 4C4C44DF-5555-3144-A1EB-3D229D3B4E22 | 0/1 | 82 | 0/5 |
| 新增 | /root/bluedhush-exchange/bluedhush-exchange/project-sync/baseline-53/BluedHush-53.dylib | 473648 | 533bb3215590cff3a7a76a33db57c83c8ce71e88e68c4905e51af16c332fd2d8 | DYLIB | 37 | 4C4C44B1-5555-3144-A14A-4A46E93F2E78 | 0/1 | 82 | 0/5 |
| 新增 | /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/libc++experimental.a | 18648 | 4124e421b76ecf918cf7347c3aef61f5ecfb8a8ee6d93f710ec2457e103c9c8e | OBJECT | 5 | - | 0/0 | 0 | 0/5 |
| 新增 | /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/swift/libswiftAuthenticationServicesSwiftSDKOverlay.a | 50496 | 4920df9ea8a5355b99f356356f3fd78d6ff87e8f57ab2003a9cb6fc1ba9715f6 | OBJECT | 42 | - | 0/0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/iphone/rootless/libroot.a | 25256 | 5e5cb29ac4953ece4b0d25ad237fc085ccf5111e2a47e6f34f96dd936ae9d887 | OBJECT | 5 | - | 0/0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/iphone/rootless/libroot_oldabi.a | 25368 | d96926f4cbb7522bfa08ae80c40d072b7e73ca3c195f197a5a0b91a04a033c25 | OBJECT | 5 | - | 0/0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/libroot.a | 26640 | a7a6a4bc78ddc5ff4665d625b2ef5ae40431b5db453d18b5c47774f109682ff3 | OBJECT | 5 | - | 0/0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/libroot_oldabi.a | 26792 | 8127b51276e045970d848dc59dc2f8bc419f3c3c4b4212009adc5516dbd8eb61 | OBJECT | 5 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/bhlc/bluedhush-exchange/builds/BluedHush.dylib | 439792 | a0b612f337039f698229013655e89b95aa0758d3053955a7cdd32e3e863d022e | DYLIB | 37 | 4C4C448F-5555-3144-A10C-BC5824A3C545 | 0/0 | 83 | 0/5 |
| 新增 | /tmp/imgc048/BluedHushRE.dylib | 193792 | 08332a575f71f3868b67ddb3c5192e37ac0a07eb7acb0208c2d53fb0a91a5c16 | DYLIB | 21 | 4C4C4440-5555-3144-A151-96E1FEED6609 | 0/0 | 0 | 0/5 |
| 新增 | /tmp/imgc048/ours.dylib | 439792 | a0b612f337039f698229013655e89b95aa0758d3053955a7cdd32e3e863d022e | DYLIB | 37 | 4C4C448F-5555-3144-A10C-BC5824A3C545 | 0/0 | 83 | 0/5 |
| 新增 | /tmp/impl1_out/BluedHush.dylib | 473760 | 054db295f9e2f4e594e26d4a08a682b8e7ff7aa11152ac8c07e0a72e25fc92ad | DYLIB | 37 | 4C4C443E-5555-3144-A160-B2A80492D030 | 0/1 | 82 | 0/5 |
| 新增 | /tmp/impl2_out/BluedHush.dylib | 474000 | fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0/1 | 82 | 0/5 |
| 新增 | /tmp/pkg2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 473648 | 533bb3215590cff3a7a76a33db57c83c8ce71e88e68c4905e51af16c332fd2d8 | DYLIB | 37 | 4C4C44B1-5555-3144-A14A-4A46E93F2E78 | 0/1 | 82 | 0/5 |
| 新增 | /tmp/pkg54/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 473648 | 68da4def2b8fa109efd962eb0fff487b5be081e031a692c3922d22932b1b0185 | DYLIB | 37 | 4C4C44DF-5555-3144-A1EB-3D229D3B4E22 | 0/1 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/_/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 474000 | fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0/1 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib | 474000 | fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0/1 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib | 469952 | 677ffe1059c04d8bc6ae8b2d0202f62840806cc5144e43b70c6c8375a2ff6cf6 | DYLIB | 36 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0/1 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushAntiRecallSnapshot.m.b4dc4397.o | 159096 | 9207c1938a0657ce0fde0b51f2ae4a74623a507889d8e3ffe0a15c1a8a8920bb | OBJECT | 21 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushClasses.m.b4dc4397.o | 522824 | 0b5c35b4bef2fbbbf2496860170104f0afa2abf7e58d5c8748dcab7093436928 | OBJECT | 33 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushConfig.m.b4dc4397.o | 107856 | fc666f94540b6279538c0c860ce3c35e42845b1c601ffc6d543f478ae5652f99 | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushFloatBall.m.b4dc4397.o | 62072 | 222294d22858cae39200c8d79a57141f7831ad3454f8f8ed0603c870192078e3 | OBJECT | 21 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushKeys.m.b4dc4397.o | 44032 | 7d9883f7b2812d0585e8f4155368c2ef9a364ed2ba6aaa6a8ab870e5481fd091 | OBJECT | 8 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushLicense.m.b4dc4397.o | 71280 | 6a9008b9e3eaa97289f944cd496a13577bf6f5113993c3d362e5ecafa3983050 | OBJECT | 21 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushLogger.m.b4dc4397.o | 32872 | 951db200d43d722d5ccd36daba2a60d21f3d4c896145f2eb18784a4b1e7d4d92 | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushPatch.m.b4dc4397.o | 24312 | 379f469c709fa49bac20ddcfce02cfb8201a35ebd1816cd36f3c7c50744dead7 | OBJECT | 10 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsModels.m.b4dc4397.o | 203232 | eddc2d81a53de0904eac02d6030ab99b4bfe6ef7ab59de4cb9de2fb586b43435 | OBJECT | 21 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsPanel.m.b4dc4397.o | 233472 | f53340a0f30e749482f0540325df593d5438dc9cef3a9f9970fc91deeb85c640 | OBJECT | 21 | - | 0/1 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushAntiRecall.m.b4dc4397.o | 225784 | 7c42f4ba4a829cdc4f13355d5e13b822f07c898e3525de8d6b81bc74e18c27b4 | OBJECT | 21 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushBackup.m.b4dc4397.o | 4024 | 5a557709adc109bec8e6860c2a535972755469adbbc2a7ab30a3dbdf96e3ef3a | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushGallery.m.b4dc4397.o | 7864 | c2aac10a9ff67b86838f523c4eee7e426894c09f08a0be6e007395318cfc621f | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushLocation.m.b4dc4397.o | 8904 | 00c44846fa471faa8124e9552f4d127a0da7f461215a7f55406c82e22742ef2c | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushNearby.m.b4dc4397.o | 12008 | f3bb353c4d874c73d3bbb0b9cc9b5779de5116c5e0315d9686c27a8634296080 | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPrivacy.m.b4dc4397.o | 10832 | c90b3729a97b6c4398169dd8534facb7bd73f9629a936fb7de3d874b339dbf04 | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o | 76488 | a411c689a663905c3880e79814fc9599a32504e0e5866268cb3a4a8e58c0d47f | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushRisk.m.b4dc4397.o | 6496 | aff07e42033584d6e858e61720d396dc608563d380ede994c4a51e602ce9b22b | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushSpy.m.b4dc4397.o | 6944 | 3c07eb358af30dd59736c98b7d62659472ee1f54110b31d817347f71d444318d | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushStalk.m.b4dc4397.o | 10288 | 5a5d4cb71a5f6d04f5db5703a062079031b62e567a642bbdfd20b3608e7cbfde | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushUnlock.m.b4dc4397.o | 7520 | 08583fbb070a62200e659cd2574f4b733097b20a4d9e8f67fd2a9a387b2aa081 | OBJECT | 9 | - | 0/0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Tweak.x.b4dc4397.o | 11104 | c5834efceed02c600e13c88426a67bd82c71bb836eac6ff476479d3e75e31585 | OBJECT | 21 | - | 0/0 | 0 | 0/5 |

### 1.4 三项统计重核（按最终 43 集合逐行，UTF-8 与 UTF-16LE 分开）

- **7.50 串（UTF-8）**：仅 2 个文件命中各 1 次 —— canonical `57c990af…`、分析文件 `faba6aec…`；**其余 41 个全 0**。
- **7.50 串（UTF-16LE）**：12 个文件各命中 1 次（canonical 与分析文件各 2 次），均为字节级巧合，**不能作为版本标识**；其余 31 个为 0。（**勘误**：055-HOST-CORRECTION 只报了 UTF-8 结果、未区分编码，本轮按两种编码分开记录。）
- **classlist**：14 个文件有 `__objc_classlist`（12 个插件构建 + canonical + 分析文件，均为 **82 或 83** 个类、5 类命中 **0**）；仅 `/tmp/imgc048/Blued` 为 **14,839** 个类、5 类命中 **5/5**；其余 28 个为 0（OBJECT/静态库无类表）。
- 结论：除 `/tmp/imgc048/Blued` 外，无一具备 Blued 宿主身份特征；新增 40 个均不符合。

## 2. 遍历失败路径（逐条）

| # | 路径 | 失败原因 |
|---|---|---|
| 1 | `/root/theos/vendor/templates/ios/application_modern/theos` | 悬空符号链接，Errno 2（No such file） |
| 2 | `/root/theos/vendor/templates/ios/application_swift_modern/theos` | 同上 |
| 3 | `/root/theos/vendor/templates/ios/application_swiftui/theos` | 同上 |
| 4 | `/root/theos/vendor/templates/ios/control_center_module-11up/theos` | 同上 |
| 5 | `/root/theos/vendor/templates/ios/framework/theos` | 同上 |
| 6 | `/root/theos/vendor/templates/ios/library/theos` | 同上 |
| 7 | `/root/theos/vendor/templates/ios/null/theos` | 同上 |
| 8 | `/root/theos/vendor/templates/ios/preference_bundle/theos` | 同上 |
| 9 | `/root/theos/vendor/templates/ios/preference_bundle_swift/theos` | 同上 |
| 10 | `/root/theos/vendor/templates/ios/theme/theos` | 同上 |
| 11 | `/root/theos/vendor/templates/ios/tool/theos` | 同上 |
| 12 | `/root/theos/vendor/templates/ios/tool_swift/theos` | 同上 |
| 13 | `/root/theos/vendor/templates/ios/tweak/theos` | 同上 |
| 14 | `/root/theos/vendor/templates/ios/tweak_swift/theos` | 同上 |
| 15 | `/root/theos/vendor/templates/ios/tweak_with_simple_preferences/theos` | 同上 |
| 16 | `/data` | 目录不存在，Errno 2（单独一行） |

- 覆盖限制：未覆盖 `/proc`、`/sys`、`/dev` 与 iOS 设备侧；Altare 单机（sg-sgp03）无第二台可查；**不称「全盘已排查」**。

## 3. 宿主身份结论（带时间边界）

**截至本轮实际扫描时点，在规定搜索范围内，未发现已完成身份确认的 7.50.3 宿主。**

- 本轮为 Mach-O 扫描；`/root/bluedhush/` 于 2026-12-05 20:27 上传的 **`Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`（247,569,909 B）** 首 4 字节为 `504b0304`（ZIP 容器），**不命中任何 Mach-O magic**，故**不进入 Mach-O 候选清单**（不因文件名含 7.50.3 就认定宿主）；其内部 executable 的独立核验属 **055-HOST-UPLOAD-VERIFY**。
- 055-HOST §1.1/§2/§4 维持不重做；**055 接线轮继续冻结（types 15/15 UNKNOWN）**。

## 4. 未闭合项

1. 宿主身份仍未确认；上传 IPA 的内部 executable 待 UPLOAD-VERIFY。
2. 055 接线轮冻结维持。
3. 覆盖限制见 §2。
4. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 5. HANDOFF §1 记录

> 补正（2026-12-05，依据 `results/task-048-055-host-correction-2.md`）：独立重数（8 种 magic、10 目录、无门槛、唯一路径去重）**43**（原有 3 + 新增 40 = 22 `.o` + 6 `.a` + 12 `.dylib`），与 055-HOST-CORRECTION 一致、与 GPT 42 差 1 行；该行为 `/tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o`（76,488 B / 完整 SHA `a411c689…c0d47f` / OBJECT / ncmds 9），原因系其位于 HushPrivacy 与 HushRisk 之间被漏列。三项统计按最终集重重核：7.50（UTF-8）仅 canonical 与分析文件各 1；UTF-16LE 12 个文件各 1（均巧合，055-HOST-CORRECTION 未区分编码，本轮勘误）；classlist 仅 `/tmp/imgc048/Blued` 14,839（5 类 5/5），其余 28 个为 0。15 条悬空 `theos` 符号链接逐条列出 + `/data` 不存在。**结论（带时间边界）：截至本轮扫描时点与规定范围，未发现已完成身份确认的 7.50.3 宿主**；20:27 上传的 247,569,909 B IPA 为 ZIP 容器（`504b0304`），不进 Mach-O 清单，内部 executable 留 UPLOAD-VERIFY。055 接线轮继续冻结。
