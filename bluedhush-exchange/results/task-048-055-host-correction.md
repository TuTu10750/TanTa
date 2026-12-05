# 任务 048-055-HOST-CORRECTION — §1.2 Mach-O 副本搜索补正（只读）

- task_id: 048 · task_revision: 055-HOST-CORRECTION · 类型：只读分析（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `8dfe2b81f0`（055-HOST-CORRECTION 任务书推送，2026-12-05T12:20:52Z = 20:20:52 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 未改写 055-HOST / 055-P0 / 055-P0-CORRECTION 或任何已有结果文件。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / LC_UUID `4C4C4458-…3DFD` / arm64 | **4/4 通过** |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 与 B3 基线一致 |
| 055-HOST 结果 | 内容 SHA-256 `fa20eee833b8294ff7b58217d620dffd444c762643e87a3c6279721ca2061722` | 核验一致（本轮只补 §1.2，不重做 §1.1/§2） |
| 工具链 | `llvm-objdump` + capstone + python | 未用 Theos 编译 |

## 1. §1.2 搜索补正（取消 ≥2 MB 门槛）

### 1.1 方法与覆盖

- 目录（与 055-HOST 相同的 10 个）：`/root`、`/tmp`、`/opt`、`/home`、`/srv`、`/usr/local`、`/var/lib`、`/var/tmp`、`/mnt`、`/data`。
- **无大小门槛**：遍历全部文件，仅按 magic 判定，不以文件名/大小作唯一条件。
- Magic 覆盖 8 种：32-bit `0xfeedface`/`0xcefaedfe`、64-bit `0xfeedfacf`/`0xcffaedfe`、FAT `0xcafebabe`/`0xbebafeca`、FAT64 `0xcafebabf`/`0xbfbafeca`。
- 重新收集全部 `Info.plist`（13 个），仍**无 Blued bundle**（全部属 Theos：Orion/CydiaSubstrate/Opener/模板）。
- **遍历失败 16 项（不静默跳过）**：15 项为 `/root/theos/vendor/templates/ios/*/theos` 的悬空符号链接（`Errno 2 No such file`）；1 项为 `/data` 目录不存在（`Errno 2`）。
- **覆盖限制**：未覆盖 `/proc`、`/sys`、`/dev` 与 iOS 设备侧；Altare 单机（sg-sgp03）无第二台可查 → **不称「全盘已排查」**。

### 1.2 候选清单（去重后 43 个 = 原有 3 + 新增 40）

- **原有 3 个**：`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`（原版插件）、`/tmp/imgc048/OriginalHush.dylib`（分析文件）、`/tmp/imgc048/Blued`（161.7 MB 宿主候选）；本轮重新扫描命中，**未重复计入新增**。
- **新增 40 个**：27 个项目构建产物（`.theos/obj/**`、`pkg2/pkg54/_` 内的 BluedHush.dylib 与 `.o`）、6 个 Theos vendor/SDK 静态库（`.a`，OBJECT）、`/tmp/imgc048/BluedHushRE.dylib`（193,792 B）、`/tmp/imgc048/ours.dylib`（439,792 B）、`/tmp/bhlc/.../builds/BluedHush.dylib`（439,792 B）、`/tmp/impl1_out/BluedHush.dylib`、`/tmp/impl2_out/BluedHush.dylib`、`/root/bluedhush-exchange/.../builds/BluedHush.dylib`、`baseline-53/BluedHush-53.dylib` 等。

| 类别 | 路径 | 大小 | SHA-256(前12) | filetype | ncmds | LC_UUID | 7.50 串 | classlist | 5 类命中 |
|---|---|---|---|---|---|---|---|---|---|
| 原有 | /root/bluedhush/BluedHush_5.19.4_1031-0011.dylib | 2826832 | 57c990affc2f | DYLIB | 38 | 4C4C4458-5555-3144-A1F0-8DB24AFF3DFD | 1 | 82 | 0/5 |
| 原有 | /tmp/imgc048/Blued | 161699808 | 47a49b325924 | DYLIB | 153 | 5011EF41-3065-3A51-9104-C30C54190D58 | 0 | 14839 | 5/5 |
| 原有 | /tmp/imgc048/OriginalHush.dylib | 2992960 | faba6aec4940 | DYLIB | 38 | 4C4C4458-5555-3144-A1F0-8DB24AFF3DFD | 1 | 82 | 0/5 |
| 新增 | /root/bluedhush-exchange/bluedhush-exchange/builds/BluedHush.dylib | 473648 | 68da4def2b8f | DYLIB | 37 | 4C4C44DF-5555-3144-A1EB-3D229D3B4E22 | 0 | 82 | 0/5 |
| 新增 | /root/bluedhush-exchange/bluedhush-exchange/project-sync/baseline-53/BluedHush-53.dylib | 473648 | 533bb3215590 | DYLIB | 37 | 4C4C44B1-5555-3144-A14A-4A46E93F2E78 | 0 | 82 | 0/5 |
| 新增 | /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/libc++experimental.a | 18648 | 4124e421b76e | OBJECT | 5 | - | 0 | 0 | 0/5 |
| 新增 | /root/theos/sdks/iPhoneOS16.5.sdk/usr/lib/swift/libswiftAuthenticationServicesSwiftSDKOverlay.a | 50496 | 4920df9ea8a5 | OBJECT | 42 | - | 0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/iphone/rootless/libroot.a | 25256 | 5e5cb29ac495 | OBJECT | 5 | - | 0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/iphone/rootless/libroot_oldabi.a | 25368 | d96926f4cbb7 | OBJECT | 5 | - | 0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/libroot.a | 26640 | a7a6a4bc78dd | OBJECT | 5 | - | 0 | 0 | 0/5 |
| 新增 | /root/theos/vendor/lib/libroot_oldabi.a | 26792 | 8127b51276e0 | OBJECT | 5 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/bhlc/bluedhush-exchange/builds/BluedHush.dylib | 439792 | a0b612f33703 | DYLIB | 37 | 4C4C448F-5555-3144-A10C-BC5824A3C545 | 0 | 83 | 0/5 |
| 新增 | /tmp/imgc048/BluedHushRE.dylib | 193792 | 08332a575f71 | DYLIB | 21 | 4C4C4440-5555-3144-A151-96E1FEED6609 | 0 | 0 | 0/5 |
| 新增 | /tmp/imgc048/ours.dylib | 439792 | a0b612f33703 | DYLIB | 37 | 4C4C448F-5555-3144-A10C-BC5824A3C545 | 0 | 83 | 0/5 |
| 新增 | /tmp/impl1_out/BluedHush.dylib | 473760 | 054db295f9e2 | DYLIB | 37 | 4C4C443E-5555-3144-A160-B2A80492D030 | 0 | 82 | 0/5 |
| 新增 | /tmp/impl2_out/BluedHush.dylib | 474000 | fa1b694fac18 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0 | 82 | 0/5 |
| 新增 | /tmp/pkg2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 473648 | 533bb3215590 | DYLIB | 37 | 4C4C44B1-5555-3144-A14A-4A46E93F2E78 | 0 | 82 | 0/5 |
| 新增 | /tmp/pkg54/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 473648 | 68da4def2b8f | DYLIB | 37 | 4C4C44DF-5555-3144-A1EB-3D229D3B4E22 | 0 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/_/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib | 474000 | fa1b694fac18 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib | 474000 | fa1b694fac18 | DYLIB | 37 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib | 469952 | 677ffe1059c0 | DYLIB | 36 | 4C4C44C3-5555-3144-A1C1-4C7D102602BB | 0 | 82 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushAntiRecallSnapshot.m.b4dc4397.o | 159096 | 9207c1938a06 | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushClasses.m.b4dc4397.o | 522824 | 0b5c35b4bef2 | OBJECT | 33 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushConfig.m.b4dc4397.o | 107856 | fc666f94540b | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushFloatBall.m.b4dc4397.o | 62072 | 222294d22858 | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushKeys.m.b4dc4397.o | 44032 | 7d9883f7b281 | OBJECT | 8 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushLicense.m.b4dc4397.o | 71280 | 6a9008b9e3ea | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushLogger.m.b4dc4397.o | 32872 | 951db200d43d | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushPatch.m.b4dc4397.o | 24312 | 379f469c709f | OBJECT | 10 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsModels.m.b4dc4397.o | 203232 | eddc2d81a53d | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/HushSettingsPanel.m.b4dc4397.o | 233472 | f53340a0f30e | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushAntiRecall.m.b4dc4397.o | 225784 | 7c42f4ba4a82 | OBJECT | 21 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushBackup.m.b4dc4397.o | 4024 | 5a557709adc1 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushGallery.m.b4dc4397.o | 7864 | c2aac10a9ff6 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushLocation.m.b4dc4397.o | 8904 | 00c44846fa47 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushNearby.m.b4dc4397.o | 12008 | f3bb353c4d87 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPrivacy.m.b4dc4397.o | 10832 | c90b3729a97b | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushPurify.m.b4dc4397.o | 76488 | a411c689a663 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushRisk.m.b4dc4397.o | 6496 | aff07e420335 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushSpy.m.b4dc4397.o | 6944 | 3c07eb358af3 | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushStalk.m.b4dc4397.o | 10288 | 5a5d4cb71a5f | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Modules/HushUnlock.m.b4dc4397.o | 7520 | 08583fbb070a | OBJECT | 9 | - | 0 | 0 | 0/5 |
| 新增 | /tmp/r2work/BluedHush/.theos/obj/arm64/Tweak.x.b4dc4397.o | 11104 | c5834efceed0 | OBJECT | 21 | - | 0 | 0 | 0/5 |

**小文件（<2 MB）身份核验（逐个，列已含关键值）**：

- **7.50 串命中**：仅 canonical（1）与 OriginalHush（1）命中；**其余 41 个全部 0 命中**（含 161.7 MB 宿主）。
- **classlist 类数**：仅 `/tmp/imgc048/Blued` 为 **14,839**（5 类全命中）；canonical/OriginalHush 为 82（插件自身类，5 类命中 **0**）；其余 40 个新增候选为 0（OBJECT 或插件构建，无 Blued 类表）。
- **5 个抽查类命中**：仅 `/tmp/imgc048/Blued` 为 **5/5**；其余全部 **0/5**。
- 结论：**新增 40 个候选无一具备 Blued 宿主身份特征**（无 7.50 串、无 Blued classlist、5 类 0 命中），**不因新发现小文件自动认定为 Blued 宿主**。

### 1.3 更新后的宿主身份结论

- 候选总数（去重）：**43**（原有 3 + 新增 40，无重复计入）。
- **结论维持：沙盒内未找到已确认的 7.50.3 宿主**（本轮搜索已取消 ≥2 MB 门槛；全沙盒唯一大于 90 MB 的 Mach-O 仍是 `/tmp/imgc048/Blued` 161,699,808 B，其无版本值、无 7.50 串、非既定 247,569,909 B）。
- 055-HOST §1.1 逐项实测、§2 15 条 types 全 UNKNOWN、§4 固定措辞 **全部维持，不重做、不重抄**。

## 2. 未闭合项

1. 宿主身份仍未恢复（无 7.50.3 版本值、无 247,569,909 B 文件）。
2. 055 接线轮继续冻结（types 15/15 UNKNOWN）。
3. 覆盖限制：`/proc`、`/sys`、`/dev`、iOS 设备侧未覆盖；`/data` 不存在；15 个悬空 `theos` 链接无法进入。
4. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 3. HANDOFF §1 记录

> 补正（2026-12-05，依据 `results/task-048-055-host-correction.md`）：§1.2 搜索已**取消 ≥2 MB 门槛**，按 8 种 Mach-O magic 重扫原 10 个目录，遍历失败 16 项已逐条记录（15 个悬空 `theos` 符号链接 + `/data` 不存在）。**候选总数去重后 43（原有 3 + 新增 40）**；新增 40 个全部为项目构建产物（`.o`/BluedHush.dylib）、Theos vendor/SDK 静态库、`BluedHushRE.dylib` 等，**7.50 串 0 命中、classlist 0、5 类 0/5** → 无一具备 Blued 宿主身份特征，未自动认定。**宿主身份结论维持：沙盒内未找到已确认的 7.50.3 宿主**（搜索已无大小门槛；唯一 >90 MB Mach-O 仍是 161,699,808 B 的 `/tmp/imgc048/Blued`，无版本值、非既定 247,569,909 B）。055-HOST §1.1/§2/§4 维持不重做；055 接线轮继续冻结。
