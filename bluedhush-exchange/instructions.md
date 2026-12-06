# 任务 ARCHIVE-SANDBOX-01 — 把沙盒里的重建工程源码封存到新仓库 Ai-TuTu 的项目参考文件夹（只读复制，不改源码、不编译、不产包）

- task_id: ARCHIVE · task_revision: ARCHIVE-SANDBOX-01 · 类型：只读复制 + 推送（不改源码、不编译、不产包、不做真机测试）
- 执行锚点：执行时仓库 commit（任务书推送 commit，见提交报告）；结果引入 commit 见提交报告；结束时间未核实
- 前置：旧逆向任务已暂停封存；新搭建任务在仓库 TuTu10750/Ai-TuTu、项目目录 projects/bluedhush/ 下进行。本轮只把沙盒里那份我们自己的重建工程源码复制封存到新仓库的参考文件夹，供以后调用；不是恢复旧逆向。
- 审查记录：本任务书为新搭建任务的第一条机械指令（只读复制），父侧直接下发，不经过 GPT 审查。

## 0. 基线（执行前逐项核对，任一项不符即停）

1. 沙盒工程路径 `/tmp/r2work/BluedHush` 存在、可读；若不可用，记录原因并停止本轮。
2. 新仓库 Ai-TuTu 可推送（`TuTu10750/Ai-TuTu`，分支 main）；若推送鉴权失败，记录错误原文并停止本轮，不得把文件推到其他仓库。
3. 绝对禁止复制的东西（见 §4）：原版 dylib、宿主 IPA、老师的 dylib/deb/zip（BluedEnhancer、FakeGPS、FakeTools、eric.deb、两份注入包 zip 及其解压出的 dylib）、任何真实激活码值。

## 1. 做

1. 清点 `/tmp/r2work/BluedHush/` 下的源码文本文件：`*.m`、`*.h`、`*.inc`、Makefile、control、`*.plist`、Tweak.x（含 Modules/ 子目录）。只复制这些文本文件；不要复制 `.theos/`、`packages/`、`rootless/`、任何 `.deb`、`.dylib`、`.o`、`.a` 构建产物。
2. 在新仓库 `projects/bluedhush/reference/rebuild-source/` 下按原目录结构存放复制的文件（保持相对路径与文件名不变）。
3. 在 `projects/bluedhush/reference/` 下新建 `README.md`，写明：本文件夹为旧逆向重建工程源码的封存副本（我们自己的代码，供新搭建参考调用）；原版二进制与老师材料绝不在此；封存时间；来源路径 `/tmp/r2work/BluedHush`。
4. 在 `projects/bluedhush/reference/` 下新建 `ARCHIVE-LOG.md`，记录：封存时间、复制的文件清单（相对路径 + 每文件 SHA-256 前 12 位）、来源 commit（本任务书推送 commit）、执行结果 commit。
5. 推送到 Ai-TuTu 的 main 分支（一次提交，提交信息 `bluedhush: archive rebuild source (reference only)`）。

## 2. 验收

1. 新仓库里 `projects/bluedhush/reference/rebuild-source/` 的文件清单与沙盒清点一致（文件名 + 数量一致，抽查 SHA 一致）。
2. `reference/README.md` 与 `reference/ARCHIVE-LOG.md` 已建，内容与本轮实际一致。
3. 未复制任何 §0.3 禁止的东西（逐项确认并写进结果）。
4. 未改沙盒源码、未编译、未产包、未碰 TanTa 仓库的 builds/。

## 3. 回（results/task-archive-sandbox-01.md，推到 TanTa 的 bluedhush-exchange/results/）

- §0 基线表（沙盒路径可用与否、新仓库推送是否成功）。
- §1 复制清单（相对路径 + SHA-256 前 12 位 + 字节数）。
- §2 验收逐项结论。
- §3 未闭合项（如有：缺失文件、推送失败原因）。
- 每个结论分已证实/未证实；不含任何激活码值。

## 4. 执行边界

- 只读复制；不改沙盒源码、不编译、不产包、不做真机测试。
- 原版 dylib（`/root/bluedhush/BluedHush_5.19.4_1031-0011.dylib`）、宿主 IPA、老师的 dylib/deb/zip 绝不复制、绝不推任何公开仓库。
- 不出现、不使用、不记录任何真实激活码值。
- 不碰 TanTa 的 builds/ 与 instructions.md 以外的文件；不碰 Ai-TuTu 里 `projects/livecontainer-autopip/` 与其他 AI 的项目文件夹。
- 推送失败即停并如实报告，不得换仓库、换分支、改文件名绕过。
