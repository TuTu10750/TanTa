# BluedHush reference 资料索引（给 Minis）

> 2026-12-15 整理。Arue 当晚要求把现有整理的资料推上 TanTa，让 Minis 能直接读，不再靠任务书转述。
> 本目录是**对照参考**，不是现行任务。现行任务永远以 `bluedhush-exchange/instructions.md` 为准；本目录与任务书冲突时，以任务书和最新真机结果为准。

## 已在仓库里的（2026-12-15 22:02 CST 推送，远端已核对）

| 路径 | 大小 | 是什么 |
|---|---|---|
| `bluedhush-exchange/reference/future-features-comparison.md` | 146,694 B | 未来功能对照库汇编（2026-12-08）：悄悄看 / 定位 / 视奸 / 液态玻璃等各轴的原版、Enhancer、fkj 对照，含证据等级 A–E |
| `bluedhush-exchange/reference/hooks_final.json` | 168,572 B | 原版 BluedHush 钩子注册表（619 条登记位点） |

远端核对：TanTa `bluedhush-exchange/reference/` 两文件大小与本地一致，ref `8fcfa30be8d8ce2f12b6110ac9e62757c2733bda`。

## 读之前先知道的三件事（防用错）

1. **对照库是 2026-12-08 的快照，里面有过期说法。** 例如它写「本地没有 7.50.3 类表」——那是当时；类表后来已在 TanTa `bluedhush-exchange/tables/`。文件头写的「不推仓库、不通知用户」是当时的立规，已被 Arue 2026-12-15 的推送指令取代。
2. **注册表里的 imp 地址是原版 dylib 的地址，不是我们自己构建的地址。** 不要拿它去对 baseline-53 之类我们自己的 dylib 文件大小/偏移——2026-12-15 上午隐私相册、下午截图两轮都栽在这上面。原版 dylib 本体不在仓库里，也不会推。
3. **原版做法只作排错对照，不直接照抄。** 原版能做到、布局也对的方法可以拿过来用，但必须融进我们自己的插件结构、按运行时补丁机制重写（REV10 照抄致栈溢出闪退是底线教训）。任务书 §0 证据锚点照旧要写，本目录不能替代它。

## 待 Arue 拍板再推的精选包（本地已备清单，未推送）

以下都是已整理好的文本资料，合计 12 个文件、488,495 B，推上后 Minis 查对照不用再等任务书带证据：

- `enhancer-key-materials.md`（110,928 B）— Enhancer 关键材料
- `rev9-vs-original-comparison.md`（36,706 B）— REV9 与原版对照
- `rev9-deep-dive.md`（63,785 B）、`rev9-deep-dive-2.md`（64,338 B）、`rev9-deep-dive-2-F-enhancer-disasm.md`（37,375 B）— 深挖两轮
- `fkj-12-mapping-2026-12-08.md`（11,809 B）— 老师起步源码 12 组映射（映射文档，不是源码本体）
- `same-city-page-analysis.md`（17,357 B）、`same-city-swipe-investigation.md`（20,262 B）— 同城页分析
- `chat-regression-coverage-table.md`（11,978 B）— 聊天闪烁回归覆盖表
- `hushkeys.json`（24,084 B）、`manifest.json`（72,183 B）、`defaults_pairs.json`（17,690 B）— 原版开关/清单/默认值整理表

## 明确不推的

- 原版 BluedHush dylib、老师起步源码本体、单功能 dylib 等二进制（常设规矩，不进任何仓库）。
- 原版运行日志 `orig-log/hooo` + `hooo.1`（共约 3.3 MB）：含大量 uid 等标识，要推必须先脱敏，默认不推；需要某段证据时由任务书摘录。
- `future-features-J/K/L/M.md`：是上面对照库汇编的四个分节原文，内容重复，不重复推。
- hidden_files 里几百份任务书草稿、GPT 辩论、验收记录：是过程档案不是对照资料，全推只会让 Minis 找不到东西；现行状态看 instructions.md 和最新结果文件。
- decompile/ 反编译产物（约 1.2 GB）：不推。
