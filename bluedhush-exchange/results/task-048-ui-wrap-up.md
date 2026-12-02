# task-048 UI 收尾（进行中：P0 完成；P1 证据边界；P2 待实现）

> 本文件为定时轮次推进记录。048 未完成，`.last_task` 保持 task-047，后续轮次继续。

## 一、P0 工程备份（硬性门槛 1）—— **已完成**

- **目录结构/规模**：`/root/bluedhush/project` 源码 44 文件（不含 .theos/packages/备份），工程目录 15M（含构建产物）。
- **干净源码包**：`project-48.tar.gz`（排除 .theos/packages/{*.deb,*.dylib,*.o}/*.before-task*/*.full）
  - 文件数 **39**，总字节 **409882**
  - **SHA-256：`e46c1f131cf339477ddcd7f468c8e97d1c3846a03f1633cfc54367f32da8a86d`**
- **MANIFEST**：`project-48-MANIFEST.txt`（每文件 字节数 + SHA-256）
- **已推 project-sync**：`bluedhush-exchange/project-sync/project-48.tar.gz` + `project-48-MANIFEST.txt`，**未覆盖旧 -38**（-38 与 -48 并存），commit `d901efa..b9d42e8`。
- **完整性/解压验证**：tar.gz 生成后 `tar xzf` 解压成功，核对 `BluedHush/HushAntiRecallSnapshot.m`、`BluedHush/Tweak.x`、`Modules/HushAntiRecall.m` 等关键文件存在。
- 备注：归档 SHA 与内容 MANIFEST 分两处记录（区分"生成成功"与"内容可验证"）。

## 二、P1 面板中文标签 —— **证据边界（原版标签源不可得）**

**现状**（`HushSettingsRows.inc`，136 行）：
- **净化组前 20 行已中文**（title/subtitle 中文，已解析=1，有对照基础）。
- **其余 116 行 title = key 名（英文，如 `float_ball`/`switch_anti_recall`），已解析=0，TODO 补标题**。

**原版标签源核实（关键边界）**：
- **原版 dylib 无面板标签表**：全量搜中文串仅 36 个（UTF-8），均为**日志字符串**（"地图头像解锁状态"/"呼叫拦截出口"/"回前台"等），**不是面板标签**。
- **原版沙盒无 Preferences**：`blued原版插件/Library/Preferences` 不存在；Documents 无对应标签 plist/json。
- **结论：原版面板中文标签清单不可得**（dylib 无标签表 + 沙盒无 Preferences）。**任务要求"以原版沙盒 Preferences 数据和原版面板为准"——该对照源当前无法取得。**

**处理（按"缺对照先补证据、不猜"规则）**：
- **未瞎编 116 行标签**（无原版对照的猜测违反规则 8/13）。
- **P1 标"原版标签不可得，原版对照未完成"**。
- 可选的继续路径（待 Arue/GPT 定）：①Arue 提供原版面板截图或原版 Preferences plist（含标签），据此补；②或明确授权"按 key 语义 + 净化组风格补中文，标注非原版对照"（产能型补全，验收降级为"面板全中文可读"，非"与原版逐项一致"）。

## 三、P2 快滚行数翻倍 —— **现状：工程无快滚实现（从零）**

- 全工程 grep：**无任何滚动加速/快滚实现**（`scroll` 仅出现在 HushClasses.m 宿主类定义、HushSpy/HushPurify 的无关处；无 UIScrollView 加速 hook、无快滚开关）。
- **P2 是从零实现**，需新增滚动加速 hook（例：UIScrollView `setContentOffset:`/`decelerationRate` 或 scrollViewWillBeginDragging 里放大位移）——**属 UI 改动，不触 AntiRecall**。

**指标定义（硬性门槛 2，先定指标再动手）**：
- **"翻倍" = 快速滚动时，单次相同手势所跨越的有效消息行数达到原版 2 倍**。
- **同屏可见行数独立记录**（布局/字体适配对照，不与快滚倍率混算）。
- 五项指标（原版 vs -48）：同屏可见行数 / 单次快速滚动跨越行数 / 连续加载后累计行数 / 顶部底部边界 / 漏行·重复·错序。
- 数据序列检查：首屏到末屏连续性、快滚跳过、连续加载重复插入、复用错位、边界漏项、排序变化。
- **原版五项指标数据需真机实测（Arue）**，本轮无原版数据，指标仅定义。

## 四、变更隔离审计（硬性门槛 3）—— 本轮**未改任何代码**

- 本轮**只做备份 + 只读探查**，**未修改 `/root/bluedhush/project` 任何源码**（P1 未瞎编、P2 未实现）。
- **AntiRecall 代码零变更**（本轮无 diff）。
- 后续实际改 UI 前，将再次 `git diff`/文件差异留证。

## 五、编包 —— **本轮不编 -48**（未达条件）

- P1（原版标签对照未完成）、P2（快滚未实现）均未到可编包状态。
- 不编 -48，避免把未完成/未验证的 UI 改动打进去；不提前删 builds/ 上一份（-47DIAG-v2 保留）。

## 六、验收三项（本轮回答）

1. **UI 逻辑和展示是否符合要求？** **未完成**（P1 原版标签不可得、P2 未实现）。
2. **UI 使用的数据来源是否有证据支持？** P1 标签来自 `HushSettingsRows.inc` 静态表（无原版对照）；P2 指标来自任务定义。
3. **这些数据是否依赖尚未证实的状态通道？** **不依赖**——P1 是纯显示文案（不读撤回状态）、P2 是纯滚动行为（不读撤回状态）。（若后续 UI 用到撤回状态需另标。）

## 七、结论与下一步

- **P0 已完成**（备份验证通过，可动工程）。
- **P1 卡在原版标签源不可得**——需 Arue 提供原版面板截图/Preferences，或授权按语义补（非原版对照）。
- **P2 需从零实现**快滚 hook（UI，不触 AntiRecall），原版五项指标需真机实测。
- **-48 未编**；`.last_task` 保持 047，定时轮次继续推进。
- **-47 撤回机制继续冻结**；本轮未触及任何撤回逻辑。

**（待定时轮次继续：Arue 回标签源/授权 → P1 补全；P2 实现快滚 hook → 审计 → 编 -48 → 真机 UI 验收。）**