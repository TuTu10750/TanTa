# 任务 048-R2 — 面板架构实施（九组 / 子面板 / 行类型 / 导航 / 默认值核对）

- task_id: 048 · task_revision: R2 · 类型：实施（Arue 2026-12-04 20:15 明确授权「直接推」）
- 执行：2026-12-04 20:20–20:35 · 沙盒 sg-sgp03 · 试包 **-53**
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到

---

## 0. 第 0 步强制备份（通过后才改代码）

| 项 | 结果 |
|---|---|
| Git HEAD | `fec1f9556b8d6b8aba614eeac983d6e169b9a834` |
| 工作区状态 | 干净（porcelain 0 行） |
| 远端一致性 | `origin/main` = `fec1f95…`（fetch 后一致） |
| 基线源码包 | `project-sync/proj-48AB.tar.gz`，SHA-256 `e9afca343a3cbd36b2233ce605484525ecbbe869f6c084e91d0bba6fbeac37d6` |
| 文件清单 | 39 个文件（`/tmp/r2_manifest.txt`） |
| 临时解压恢复验证 | 解压到 `/tmp/r2restore`，逐文件 SHA-256 与工作树 manifest `diff` 一致 → `RESTORE_OK`（2026-12-04 20:20:32） |

未通过项：无。备份通过后进入代码修改。

---

## 1. 实施内容（DIRECT：源码/构建产物核对）

### 1.1 主面板改为九组入口（NavigationRow）

`HushSettingsPanel.m` 重写：

- `HushGroupOrder()` 固定九组顺序：净化中心 / 聊天增强 / 隐私与特权 / 定位与追踪 / 自动化与筛选 / 视奸与访问 / 照片与相册 / 入口与手势 / 风控与设备。
- 每组副标题按 docs 主面板转录（如「广告 / 界面 / 入口 / 网络拦截」）。
- `buildModel` 为每组建一个 `HushModuleEntry`（sections = 该组的段，items = 展平行）。
- 主面板 `numberOfSections = 9`、`numberOfRows = 1/组`；cell 显示组名 + 副标题 + `已开 x/y`（由 `HushConfig isEnabled` 实时统计）+ DisclosureIndicator。
- `didSelectRow` → `openModule:` → push `HushModuleDetailController`（同一面板实例、同一导航栈，返回 pop 回主面板）。
- 搜索：索引仍覆盖全部行（title/subtitle/key/group），搜索结果点击跳对应组的子面板；未新增 hook。
- 保留激活门禁与互斥逻辑（`switchChanged:forKey:to:` 与子面板内共用同一实现路径）。

### 1.2 行表重建（九组，142 行）

`HushSettingsRows.inc` 由 `docs/p1-panel-labels.md`（原版截图逐项转录，P1 唯一标签来源）生成，字段：
`{ 组, 段, key, 标题, 说明, type, keybound }`。

| 统计 | 值 |
|---|---|
| 总行数 | 142（净化 36 / 隐私与特权 30 / 聊天增强 23 / 照片与相册 11 / 自动化与筛选 10 / 风控与设备 10 / 定位与追踪 9 / 视奸与访问 8 / 入口与手势 5） |
| 行类型 | SwitchRow 112 / ActionRow 26 / SelectorRow 2 / InfoRow 2 |
| 有 key 绑定 | 115 行（开关行 112 中 109 行有 key；3 行无 key，开关置灰并标「key 未确立（保留待核验）」） |
| 无 key 绑定 | 27 行（操作/信息/选择器行，按设计不需要 key） |

- 标题来源：`docs/p1-panel-labels.md` 面板转录文本；未按 key 翻译/臆造。
- 行类型来源：docs 的“状态”列（操作→ActionRow、信息→InfoRow、数值/选择→SelectorRow，其余 SwitchRow），与 048-S 02 的四列设计一致。
- 段标题：沿用 docs 的 `### 段名`，子面板按段分 section。

### 1.3 子面板控制器（原为全桩，本轮实现）

`HushSettingsModels.m` 的 `HushModuleDetailController` 22 个方法全部实现：

- `initWithTitle:sections:footer:`；`viewDidLoad` 注册 cell、绑定 dataSource/delegate、监听激活变化。
- cell 分型渲染：SwitchRow → `HushSwitchCell`（开关状态取 `HushConfig isEnabled:`；无 key 则 disabled）；ActionRow/SelectorRow → Disclosure + 副标题；InfoRow → 灰色只读、不可选。
- 开关切换：激活门禁（`HushKeyNeedsActivation` + `HushLicense isActivated`）→ `setEnabled:forKey:` → 互斥组（`HushKeyHasExclusivePeer` / `HushExclusivePeerGroup`）→ 刷新；与主面板同源。
- 返回：`dismissViewControllerAnimated:completion:` 在导航栈内 pop，栈底才 dismiss。
- ActionRow/SelectorRow 点击：记录日志 + 弹「R2 占位：入口已接入，具体功能待后续任务实现」提示（**功能本体未实现，属已知边界**）。

`HushSettingsModels.h`：`HushSwitchItem` 增加 `rowType` / `keybound` 两个属性（工厂默认 `rowType=0, keybound=(key.length>0)`）。

### 1.4 入口兼容（代码层）

- 三个宿主入口均走 `+sharedPanel` 单例 → 同一面板实例；每次 `+open` 新建 `UINavigationController` 包同一 panel。
- 主面板 → 子面板用 `pushViewController:`，返回用 `popViewControllerAnimated:`；不重复 Present、不重建 panel。
- **真机入口栈/返回行为未验证（UNKNOWN）**，留待真机回归。

---

## 2. 默认值五层核对

生成 `results/r2-defaults-five-layer.csv`（136 行，逐 key）：

| 层 | 取数方法 | 结果 |
|---|---|---|
| 配置初始值 | `HushDefaults.inc`（136 项注册默认） | DIRECT（代码） |
| 首次安装默认 | 未取得独立“首次安装”快照；与初始值同源 | **UNKNOWN**（按任务要求不推断） |
| 当前值 | 宿主 `com.danlan.xiaolan.plist` 2026-12-03 快照（4224 键） | DIRECT（快照），键缺失标 `NOT_PRESENT` |
| UI 显示态 | 当前值优先、缺失回落注册默认（`isEnabled:` 语义）静态推导 | 静态推导（未真机截图核对） |
| 消费者读取态 | 常量映射（`HushKeys.m` 176 个常量）+ 模块文件引用计数 | 静态引用计数（非语义消费者，0 表示未被模块文件引用） |

- 「全部 key 默认关」不成立也不作为依据：`HushDefaults.inc` 中默认开的 3 项（float_ball / switch_stuck_send_heal / switch_version_spoof）如实保留。
- 样例：`switch_image_save_menu` 初始 0 / plist NOT_PRESENT / UI 显示 OFF / 模块引用 0；`switch_watermark` 初始 0 / plist True / UI ON / 模块引用 0（保存闸门在 hook 表替换函数内读，不在模块 .m 中，故计数 0，需按 048-IMG-D 结论理解）。
- 消费者读取态与 UI 显示态不一致的情况保留为记录项，不自动“修复”。

---

## 3. 构建与交付物（DIRECT）

| 项 | 值 |
|---|---|
| 构建 | Theos，`make package DEBUG=0 -j1`，arm64，iPhoneOS16.5.sdk |
| 试包编号 | **-53**（`5.19.4-53`；Theos 打包计数 `-53-3`） |
| deb | `builds/BluedHush.deb`，110,924 B，SHA-256 `4a70213af76324f95c91f3edeec242764051a5991476dedaf2afaacb8d10db80` |
| dylib | `builds/BluedHush.dylib`，473,648 B，SHA-256 `533bb3215590cff3a7a76a33db57c83c8ce71e88e68c4905e51af16c332fd2d8` |
| plist | `builds/BluedHush.plist`，305 B，SHA-256 `4f552146b46e4c47cf90fc0b573d96eec515ee3a353b040da9bae4be88eae968` |
| 签名 | `LC_CODE_SIGNATURE` 存在（ldid v2.1.5-procursus8 ad-hoc） |
| deb 内路径 | `var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.{dylib,plist}` |

- 工具链说明：新沙盒 `/root/theos/toolchain` 为空，本轮用系统 clang 18 + `ld64.lld-18`（经 wrapper 翻译 `-iphoneos_version_min`→`-platform_version`）搭最小工具链；`ldid` 由 Procursus 源码本地编译。工具链改动在沙盒，不进仓库。
- 源码归档：`project-sync/proj-R2.tar.gz`（SHA-256 `90a1b3d5e8800bcc651571e7a9dc475d15eab6bea3787898240aab96e4ce1e48`）+ `proj-R2-MANIFEST.txt`（39 文件）。

### 改动文件（SHA-256）

| 文件 | SHA-256 |
|---|---|
| HushSettingsPanel.m | `5efae428e17307e14f46f8d0beb6414b3ea1e5353f46eae4661f1646595ed53d` |
| HushSettingsModels.h | `1482ee311cb8d4d798ac74869a7803821259cb4220e84dad6929ba57d88c0456` |
| HushSettingsModels.m | `59e2dd4178283bbbf0bb710a26a54de2f36463ab2df96f4429346b80728e67cd` |
| HushSettingsRows.inc | `0ef7108b3044845118518bc11b0af2b6aeaac5da86c48db7cac8a8c052fe50ae` |
| control | `c2ea7450c8879f9465d13bda8f67682471137863ece3a2eef0d9cbc2f3af9814` |

AntiRecall 三文件零改动；HushKeys/HushConfig/HushPatch 等未改。

---

## 4. 验收对照（分层，未真机）

| 验收项 | 状态 | 说明 |
|---|---|---|
| 面板架构按设计实现 | **静态通过**（DIRECT 代码/产物） | 9 组入口 + 子面板 + 4 种行类型；视觉参数（图标/间距/颜色）未按原版逐像素复刻 |
| 入口兼容 | **UNKNOWN** | 代码层单例 + push/pop；未真机验证三入口栈与返回 |
| 标题正确且有原版证据 | **部分满足** | 标题取自 docs 原版转录（截图逐项）；**未与第 17 批 80 条 CFString 清单逐条比对**（该清单不在仓库文件中，无法复核）→ 该子项 UNKNOWN |
| 行类型与点击行为一致 | **静态通过 / 行为 UNKNOWN** | 类型按 docs 状态列落地；Action/Selector 点击为占位提示，功能未实现 |
| 默认值五层核对 | **部分满足** | 五层已逐 key 列表；首次安装默认 UNKNOWN、消费者语义未闭合 |
| 真机回归 | **未做** | 本轮无设备；需 Arue 真机验收 |

---

## 5. 已知边界 / 未实现（不得当作验收通过依据）

1. ActionRow/SelectorRow 的具体功能（备份/还原/管理、转换、设置页、数值选择器）**未实现**，点击只弹占位提示；这是 R2 之外的后续任务。
2. 3 个开关行无 key（聊天增强备份区）→ 开关置灰；不猜 key。
3. 27 行无 key（操作/信息/选择器）按设计不需要 key；不在 108+1 统计内。
4. 面板视觉（玻璃态/图标/行高/副标题样式）沿用工程现状，未按原版截图逐项复刻；048-S 01 的视觉参数本身标“未确认”。
5. 搜索：仅过滤 + 跳组；子面板内搜索、条目标定位未实现（048-S D-2 标待实现）。
6. 运行时开关行为（读值/持久化/消费者/生效）未验证；仅静态代码核对。
7. 未接入 P2 快速滚动（E，需单独授权）、051 定位、049 License、C 阶段功能接线；AntiRecall 未动。

---

## 6. 结论

- R2 的**结构实施**（九组主面板、子面板导航、行类型、行表重建、默认值五层表）已完成并产出 -53 试包（ad-hoc 签名）。
- **不能宣称 R2 实施验收通过**：标题 80/80 未复核、入口栈/点击行为未真机、Action 功能未实现、默认值两层次未闭合——均需真机回归或后续任务。
- 交付物已就位：`builds/BluedHush.deb / .dylib / .plist`（覆盖式，只留最新一份）。真机验收通过后即为成品包。