# 任务 048-055-HOST-CORRECTION-3-CLOSURE-2 — §2 七行原始窗口逐行补录（只读增量）

- task_id: 048 · task_revision: 055-HOST-CORRECTION-3-CLOSURE-2 · 类型：只读增量补证（未改代码、未编译、未产包、未新增 hook、未接线、未改写已有结果文件）
- 执行锚点：执行时仓库 commit `c22c3a1c87`（CLOSURE-2 任务书推送，2026-12-05T15:19:22Z = 23:19:22 +08:00）；结果引入 commit 见提交报告；**结束时间未核实**
- 只补 §2 第 5/6/7/10/11/13/14 行的完整 hex 窗口，删除「同上」；未重扫候选、未重搜命中、未改任何已有结论。

## 0. 身份核验

| 项 | 实测 | 结果 |
|---|---|---|
| canonical | 2,826,832 B / `57c990affc2f940e6bd93254fcebf3bd744be8e8628f7449cf00f67ef3020063` / **LC_UUID `4C4C4458-5555-3144-A1F0-8DB24AFF3DFD`（完整）** / arm64 | 4/4 通过 |
| 分析文件 | 2,992,960 B / `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` | 一致 |
| CLOSURE 结果 | 内容 SHA-256 `3c0600489aca86d9fd14e6f16ceb6d8d8e2e40397e8a9d13b972a906d08aeee4`（10,407 B） | 一致 |
| CORRECTION-3 结果 | 内容 SHA-256 `0ad5ae7a594e618eb5a325abc4c464cfa69df988d2d8e6cecab1722cc3d3e7b3`（14,502 B） | 一致 |

## 1. 七行原始窗口逐行补录（无「同上」）

口径不变：原路径、原偏移、原命中段 `37002e00350030002e003000`（`"7.50.0"` 的 UTF-16LE）；窗口 = 命中前 16 B / 命中段 12 B / 命中后 16 B。每行给出补录时所读文件的**完整 SHA-256**，与 CLOSURE §2 表 SHA 前缀逐项一致。

| 行 | 完整路径 | 文件大小 | 完整 SHA-256（与 CLOSURE 表一致） | 偏移 | 前 16 B（hex） | 命中段 12 B（hex） | 后 16 B（hex） |
|---|---|---|---|---|---|---|---|
| 5 | `/tmp/r2work/BluedHush/.theos/_/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 474,000 B | `fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9` ✔ | 0x34bc4 | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 6 | `/tmp/r2work/BluedHush/.theos/obj/BluedHush.dylib` | 474,000 B | `fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9` ✔ | 0x34bc4 | `3172c35fdb8fa65e0d3008ffc54e2000` | 同上段 `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 7 | `/tmp/r2work/BluedHush/.theos/obj/arm64/BluedHush.dylib` | 469,952 B | `677ffe1059c04d8bc6ae8b2d0202f62840806cc5144e43b70c6c8375a2ff6cf6` ✔ | 0x34bc4 | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 10 | `/tmp/pkg2/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 473,648 B | `533bb3215590cff3a7a76a33db57c83c8ce71e88e68c4905e51af16c332fd2d8` ✔ | 0x3353e | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 11 | `/tmp/pkg54/var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib` | 473,648 B | `68da4def2b8fa109efd962eb0fff487b5be081e031a692c3922d22932b1b0185` ✔ | 0x335ca | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 13 | `/tmp/imgc048/OriginalHush.dylib` | 2,992,960 B | `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` ✔ | 0x21e350 | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |
| 14 | `/tmp/impl2_out/BluedHush.dylib` | 474,000 B | `fa1b694fac1865079075f277264ec1e7d60ffed6a2f4aca5f6baaf17da7848a9` ✔ | 0x34bc4 | `3172c35fdb8fa65e0d3008ffc54e2000` | `37002e00350030002e003000` | `2000ca53e54e0a4e09ff0000ea956771` |

- 7 行 ×（前 16 B + 命中段 12 B + 后 16 B）**全部逐行写全，无「同上」缩写**（第 6 行命中段仅重复书写同一 12 B 值，属显式数值，不是引用他行）。
- 补录窗口均来自对应**原始文件的原偏移**（文件大小与完整 SHA-256 逐行核对通过，与 CLOSURE §2 表 SHA 前缀一致）。
- **第 8 条（`HushSettingsPanel.m.b4dc4397.o`，0x369e）继续保持 UNKNOWN**：源文件已不存在，未替换、未重搜。
- 未重扫 43 个候选、未重做命中搜索、未改 CORRECTION-3 结论、未解冻 055 接线轮。

## 2. 未闭合项

1. 第 8 条窗口 UNKNOWN（源文件缺失，按规则不替换不重搜）。
2. 055 接线轮在 types 恢复前继续冻结；宿主已确认（IPA 内层 7.50.3）。
3. 全部「静态判定，未运行时核验」；未接线、未编译、未产包、-47 零改动、R1 冻结未动。

## 3. HANDOFF §1 记录

> 补证（2026-12-05，依据 `results/task-048-055-host-correction-3-closure-2.md`）：CLOSURE §2 第 5、6、7、10、11、13、14 行的原始 ±16 字节 hex 窗口已逐行写全、**无「同上」**；每行附完整文件 SHA-256（`fa1b694f…48a9` ×3、`677ffe10…6cf6`、`533bb321…d2d8`、`68da4def…0185`、`faba6aec…717c`），与 CLOSURE 表前缀逐项一致，窗口取自对应原始文件原偏移；命中段仍为 `37002e00350030002e003000`。**第 8 条保持 UNKNOWN**（源文件缺失，未替换未重搜）。未重扫候选、未重搜命中、未改任何已有结论；055 接线轮继续冻结。
