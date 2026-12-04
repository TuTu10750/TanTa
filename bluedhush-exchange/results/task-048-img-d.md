# 任务 048-IMG-D — switch_image_save_menu 窄范围只读补充：动态 key / 间接函数 / 运行时配置路径核查

- task_id: 048 · task_revision: 048-IMG-D · 类型：只读补充（read-only）
- 执行：2026-12-04 · 沙盒 sg-sgp03 · 未改代码 / 未编译 / 未新增 hook / 未改配置 / 未写运行文件 / 未触发保存 / 未做运行时测试
- 结论等级：DIRECT=直接观测 / CORROBORATED=旁证支持 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到（≠不存在）

---

## D1. 原版 dylib 版本、SHA-256 与搜索范围

### 核对结果（DIRECT）

| 项 | 值 |
|---|---|
| 文件 | `OriginalHush.dylib`（`livecontainer/Applications/com.danlan.xiaolan.app/Frameworks/`） |
| 大小 | 2,992,960 B |
| SHA-256 | `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c` |
| MD5 | `c0c2655a8f935a38c19f8c93131bc94f` |
| 版本标识 | 二进制内字符串 `5.19.4`、`@rpath/BluedHush.dylib` |
| 架构 | arm64，26 个 section，__TEXT,__text = `0x4000 + 0x1d2918` |
| 与 048-IMG-C 同一件 | **是**（SHA-256 与上轮记录一致） |

### 本轮静态搜索范围（明确列出）

- `__TEXT,__text` 全段线性扫描（ADR / ADRP+ADD / ADRP+LDR，含页寄存器跟踪）
- `__TEXT,__cstring`（C 字符串）、`__TEXT,__ustring`（UTF-16）
- 全部 segment 的 8 字节指针槽扫描（含 __DATA_CONST/__DATA/__cfstring/__objc_selrefs/__objc_classrefs）
- `__DATA_CONST,__cfstring` 对象表（对象 → cstring 解析）
- hook 表区 `0x238000–0x23c800`（24 字节/条，508 条）
- `MSHookMessageEx` 桩 `0x1d6ee8` 的 619 个调用点，及与保存资格相关的替换函数反汇编

### 未覆盖范围

- 运行时内存、dyld closure、Swift 运行时元数据（本轮不跑进程）
- 服务端下发/运行时拼接出来的字符串（`stringWithFormat:` 等）
- 其它历史版本（手头仅 v5.19.4 完整件、`BluedHushRE.dylib`、自建包）

---

## D2. 复核 `_HushKeyImageSaveMenu` 唯一引用确为默认值注册

### 事实（DIRECT）

1. key 的 cstring 全文件 1 处（`0x1d8ac7`）；CFString 对象唯一（`0x243fd8`）；导出全局 `_HushKeyImageSaveMenu` 位于 `0x2390b0`。
2. 全 `__text` 代码引用统计：
   - 对 cstring `0x1d8ac7`：**0 处**
   - 对 CFString `0x243fd8`：**1 处**（`0x18ddc`）
   - 对全局槽 `0x2390b0`：**0 处**
3. `0x18ddc` 上下文（DIRECT）：`adrp/add` 取 CFString → 存栈 → `[HushConfig shared]` → `mov w2,#0` → `numberWithBool:`（selref `0x2734d8`）→ 结果存栈；随后是下一个 key，模式相同。即 key → `@NO` 的一对。
4. **控制流归属（本轮新增，DIRECT）**：
   - 引用点所在函数起点 `0x18598`；其 block 字面量位于 `0x2394c0`（isa `0x802000000000001e`、flags `0x50000000`、**invoke = 0x18598**、descriptor `0x238a30`）。
   - 该 block 字面量被 5 处引用：`0x17040`（`HushConfig prewarmFlagCache`）、**`0x170d8`（`HushConfig registerDefaults`）**、`0x171bc`（`isEnabled:`）、`0x17bd4`（`snapshot`）、`0x17d90`（`resetToDefaults`）。
   - `HushConfig registerDefaults`（imp `0x1706c`）流程：取 `defaults` → 检查静态标志 `0x2967a0` → 未初始化时 `dispatch_once` 桩（`0x1d69a8`，参数 `&0x2967a0` + block `0x2394c0`）→ 结果字典存 `0x296798` → `[defaults registerDefaults:字典]`。
   - 结论：**唯一引用属于“默认值字典初始化 block”，由 `HushConfig registerDefaults` 经 dispatch_once 触发**（DIRECT）。

### D2 限定说明

- 相邻 key 模式一致只作结构旁证（支持该函数是默认值表构造），**不作为“无消费者”的证明**；消费者排查由 D3 与搜索范围承担。
- 默认值 = false 是 DIRECT；这不等于“功能关闭”，只说明注册域默认返回 NO。

---

## D3. 已定位保存资格 hook 的动态 key / 间接函数 / 配置读取路径

### 3.1 hook 安装现场（DIRECT）

安装器函数 `0x115598`（`MSHookMessageEx` 桩 `0x1d6ee8`），相关条目与替换函数：

| 类 | selector | 替换函数 | orig 槽 |
|---|---|---|---|
| BDPhotoBrowserBasicCell | `album_ban_save` | `0x11bb08` | `0x2989a8` |
| BDPhotoBrowserBasicCell | `feed_pic_ban_save` | `0x11bb9c` | `0x2989b0` |
| BDPhotoBrowserBasicCell | `setAlbum_ban_save:` | `0x11bc30` | `0x2989b8` |
| BDPhotoBrowserBasicCell | `setFeed_pic_ban_save:` | `0x11bcc0` | `0x2989c0` |
| BDPhotoBrowserController | `isSecurity` | `0x11b580` | `0x29898_` 区 |
| BDPhotoBrowserController | `setIsSecurity:` | `0x11b66c` | 同上 |
| BDPhotoBrowserController | `isChatProtection` | `0x11b750` | 同上 |
| BDPhotoBrowserController | `setIsChatProtection:` | `0x11b83c` | 同上 |
| BDPhotoBrowserPrivacyAlbumCell | `setupPhotoData:` | `0x11b920` | — |
| BDGlobalConfig | `is_open_pic_ban_save` | `0x11bd50` | — |

### 3.2 替换函数读取的 key（本轮关键新增，DIRECT）

替换函数统一走 `[HushConfig shared]` + `isEnabled:`（selref `0x279a00` / `0x279a08`），key 参数从固定全局槽加载：

| 全局槽 | 指向 CFString | 解析出的 key | 代码引用数 |
|---|---|---|---|
| `0x2390b0` | `0x243fd8` | **switch_image_save_menu** | **0** |
| `0x2390b8` | `0x243ff8` | `switch_private_photo` | 49 |
| `0x2390c8` | `0x244038` | `switch_watermark` | 12 |

- `album_ban_save` / `feed_pic_ban_save` getter（`0x11bb08` / `0x11bb9c`）：`isEnabled:*(0x2390c8)`（= `switch_watermark`）；为真 → `return 0`（保存禁令=NO，放行）；为假 → 尾调 orig（`br x3`，orig 槽 `0x2989a8/0x2989b0`）。DIRECT。
- `setAlbum_ban_save:` / `setFeed_pic_ban_save:`（`0x11bc30` / `0x11bcc0`）：同样读 `switch_watermark`；为真 → 强制写入 0；为假 → 尾调 orig。DIRECT。
- `BDPhotoBrowserController isSecurity/isChatProtection`（`0x11b580/0x11b750`）及 setter：同时读取 `0x2390b8`（`switch_private_photo`）与 `0x2390c8`（`switch_watermark`）做组合判断。DIRECT（读取槽位）。
- `BDPhotoBrowserPrivacyAlbumCell setupPhotoData:`（`0x11b920`）：读 `switch_private_photo`（`0x2390b8`）。DIRECT。
- `BDGlobalConfig is_open_pic_ban_save`（`0x11bd50`）：读 `switch_watermark`（`0x2390c8`），为真时调用 `FUNC_38744`。DIRECT。

### 3.3 通用读取器与“动态 key”边界

- `HushConfig isEnabled:`（imp `0x170e0`）是**通用读取器**：内部走 `objectForKeyedSubscript:`（selref `0x273490`）与 `flagCache`，key 由调用方传入（DIRECT）。
- 本轮只沿已定位替换函数追踪，**没有任何调用方把 `switch_image_save_menu`（槽 `0x2390b0`）传给它**；该槽代码引用数为 0（DIRECT，限本轮范围）。
- 按任务边界：存在通用读取机制，但**未证实读取该 key**；未继续追查整个配置系统。
- 动态分发（运行时拼接 key、服务端下发）无法静态界定 → 记 UNKNOWN，不扩展。

### D3 结论

- 在已定位的保存资格 hook 中，放行/禁止保存的判定键是 **`switch_watermark`**（辅以 `switch_private_photo`），**不是 `switch_image_save_menu`**（DIRECT）。
- 本轮未发现该 key 的动态 key / 间接函数 / 运行时配置读取路径（NOT_OBSERVED，限 D3 指定范围）。
- 旁证（文档，不属代码证据）：原版面板「限制解放」组的「去水印存图」行说明为“保存时去水印、解除保存限制”，与代码里 `switch_watermark` 闸门一致（CORROBORATED）。

---

## D4. 证据闭合与停止

- D1–D3 均未发现 `switch_image_save_menu` 的消费者或条件分支 → **停止**，保留 OPEN / UNRESOLVED。
- 严格措辞：**“在 D1–D3 指定范围内未发现”**，不写成“全程序不存在”。
- 停止规则执行：未做运行时测试、未触发保存、未拨动开关、未扩大扫描范围（未重扫 BDCustomMenuView / UIImageWriteToSavedPhotosAlbum）。

---

## switch_image_save_menu 正式记录（只在有新证据处更新）

- config_presence: **NOT_PRESENT**（宿主 plist 两时点，DIRECT，snapshots: 2）——不变
- binary_default_registration: **PRESENT_FALSE**（唯一引用 `0x18ddc`，所属 block `0x2394c0` invoke `0x18598`，由 `HushConfig registerDefaults` 经 dispatch_once 调用；DIRECT）——控制流归属本轮补齐
- binary_consumer: **NONE_FOUND**（D1–D3 指定范围；DIRECT 限范围）
- save_gate_key: **switch_watermark**（`0x2390c8`，12 处引用；辅以 switch_private_photo）——**本轮新增**
- image_save_menu_in_save_gate: **0 refs**（`0x2390b0` 代码引用数 0）——**本轮新增**
- menu_hook: photo_save_menu_control UNKNOWN（倾向否证）——不变
- functional_relation: switch_controls_save_menu UNKNOWN（倾向否证）——不变
- disposition: OPEN / UNRESOLVED / not_closed true ——不变
- prohibition: 不标 OFF / 废弃 / 未实现 ——不变

## 下一步建议

1. 该 key 在 v5.19.4 的静态事实已收敛：**默认值注册键（false），无任何功能/hook 消费者**；除默认值表外无引用。建议不再为它开支新的静态轮次。
2. 若日后拿到更早/更晚的原版完整 dylib，可按同一方法复核“是否曾有消费者”，以确定它是历史遗留还是未来预留；在此之前保留 UNRESOLVED。
3. 保存行为若要因果验证，目标应是 `switch_watermark` 闸门（面板「去水印存图」），不是 `switch_image_save_menu`；该验证需另立任务并获运行时授权，本轮不做。