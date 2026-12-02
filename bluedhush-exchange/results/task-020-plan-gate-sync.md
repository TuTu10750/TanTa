# task-020 阶段 0：-38 源码同步（门禁）

## 一、同步包仓库路径

- 源码包：`bluedhush-exchange/project-sync/project-38.tar.gz`（74811 字节）
- 文件清单：`bluedhush-exchange/project-sync/project-38-MANIFEST.txt`
- tar.gz SHA-256：`a344a249c0cc060bdba7164cb679744e8b620514428a6ff799dc1e9806865668`
- tar.gz 内含顶层目录 `BluedHush/`，共 **39 个文件**。

## 二、文件清单汇总

- **文件数：39**
- **总字节数：393428**
- 每文件字节数 + SHA-256 见 `project-38-MANIFEST.txt`（格式：`<字节> <sha256> <相对路径>`）。

清单包含：Tweak.x、Makefile、control、BluedHush.plist、全部 Hush*.h/.m/.inc，以及 Modules/ 下 12 个模块（HushAntiRecall.m + Gallery/Location/Stalk/Spy/Nearby/Purify/Unlock/Privacy/Backup/Risk）。

已排除（非源码）：`.theos/`、`packages/`、`*.deb`、`*.dylib`、`*.o`、所有 `*.before-task*` / `*.full` 历史备份、`task*.py` 辅助脚本。

## 三、-38 关键点核对（逐项在源码里）

| 关键点 | 状态 | 证据 |
|---|---|---|
| 异步批量查库 `p_getAllMessagesWithToken:complete:` | 在 | HushAntiRecallSnapshot.m 出现 2 次（selector + methodForSelector） |
| 专用写库队列 `sDbQueue` | 在 | HushAntiRecallSnapshot.m 出现 5 次（声明/创建/还原 dispatch_async） |
| `dispatch_after(4s)` 完成行 + 超时跳过 | 在 | `4 * NSEC_PER_SEC` + `复检超时跳过` 均在 |
| 017 面板修复（悬浮球隐藏） | 在 | HushSettingsPanel.m 3 处 + HushFloatBall.m 8 处相关逻辑 |
| 018 sid 修复（sessionId） | 在 | HushAntiRecall.m 多处取 `sessionId`（receipt / HushSnapKV） |
| 119 钩子未动 | 在 | Modules/HushAntiRecall.m 110429 字节，钩子表完整 |

## 四、结论

**已待命，等 Arue 复测 -38 结果。** 本任务只打包同步，未改任何源码、未编包、未动钩子。复测结果回来后由 Muse 写任务 021（阶段 1）。
