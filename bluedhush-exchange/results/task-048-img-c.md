# 任务 048-IMG-C — 宿主照片菜单与保存链路只读调查

- task_id: 048 · task_revision: 048-IMG-C · 类型：只读静态调查
- 执行：2026-12-04（沙盒 sg-sgp03）· 未改代码 / 未编译 / 未新增 hook / 未改配置 / 未触发保存
- 对象：
  - 原版插件 `OriginalHush.dylib` v5.19.4（2,992,960 B，SHA256 `faba6aec494070fad3bd402de159842b93472da6e7f52fc6f4d9c443ca7d717c`），来源 `livecontainer/Applications/com.danlan.xiaolan.app/Frameworks/OriginalHush.dylib`
  - 宿主 `Blued`（脱壳 7.50.3，161,699,808 B，SHA256 `47a49b325924ac33f5cb81b2e51ce26648b3b7b5b46d915e5b7f21ef4e240f4a`）
  - 对比件：`BluedHushRE.dylib`（193,792 B，历史 RE 产物）、`builds/BluedHush.dylib`（-52 试包，自建工程）
- 方法：LLVM 18 `objdump/nm` + 自写 Mach-O/ObjC 解析（class_ro、relative method list、chained fixups 兼容）+ ADR/ADRP 交叉引用扫描 + BL/objc-stub 调用链追踪 + capstone 反汇编注解。二进制仅复制到沙盒 `/tmp/imgc048` 作分析副本，不写回仓库、不进 builds、不推送。

> 结论等级：DIRECT=直接观测 / CORROBORATED=旁证支持 / UNKNOWN=无法确认 / NOT_OBSERVED=明确范围内未观测到（≠不存在）。事实与推断分列，不互相替代。

---

## P0. 宿主菜单构造链

### 事实（DIRECT，除注明外）

1. `BDCustomMenuView` 是宿主 **Swift 类** `_TtC5Blued16BDCustomMenuView`，ObjC 导出方法包括：
   - `showMenuFrom:in:tableView:isText:` imp `0x101557cb4`
   - `hideMenu` imp `0x101557d70`
   - `menuItems` / `setMenuItems:` imp `0x1015563c0 / 0x101556470`
   - `selectItemHandler` / `setSelectItemHandler:` imp `0x101555e98 / 0x101555fdc`
   - `collectionView:didSelectItemAtIndexPath:` imp `0x101557330`（点击分发入口）
2. 聊天消息长按菜单的构造/展示链（静态调用关系，DIRECT）：
   - `BDMessageViewController longPressed:` imp `0x10036adb8`
   - `BDMessageViewController exchangePhotolongPressed:message:position:` imp `0x10036d78c`
   - → `BDLongPressMenuView showMenuAtRect:inView:tableView:withMessage:menuItems:parentViewController:completionHandle:` imp `0x10079d6ac`
   - → `BDCustomMenuView showMenuFrom:in:tableView:isText:`（objc stub `0x10669a500`，全二进制 4 处调用点：`0x10036d380`、`0x10036e228`、`0x10079d810`、`0x10079d840`）
3. `longPressed:` 内构造的标题键（CFSTR 逐项枚举，DIRECT）：`ChatMessage_content_copy`、`msg_copy_select_all`、`ChatMessage_content_report`、`chat_message_recall`、`Message_superrecall_title`、`ChatMessage_content_bubble`、`msg_voice_transform_to_text`、`msg_chat_quote_title`、`ChatMessage_content_original`、`ChatMessage_content_translate`、`Message_delete_message_title`、`message_group_top_up_menu_title` 等；**该函数内未出现“保存/保存到相册”类标题键（NOT_OBSERVED，限本函数 CFSTR 列表）**。
4. 照片浏览器的“保存”菜单是**另一条 UI 路径**（DIRECT）：
   `BDPhotoBrowserBasicCell handleLongpress:` `0x10040ac98` → `gjw_actionSheet:clickedButtonIndex:` `0x10040bb94` → `p_savePhoto` `0x10040c768`。
   该 actionSheet 由 cell 自身实现（非 `BDCustomMenuView`），其回调里 2 处调用 `p_savePhoto`（`0x10040bd70`、`0x10040be3c`）。
5. 插件侧对宿主菜单类有明确介入（CORROBORATED）：
   - 原版 dylib 内含 `Blued.BDCustomMenuView`、`_TtC5Blued16BDCustomMenuView`、`BDCustomMenuView`、`reloadData`、`menuItems`、`title`、`setTitle:`、`layoutIfNeeded`、`hideMenu` 等字符串；
   - 运行日志 2026-12-03 03:12:13 / 03:20:13：`[Chat][后悔药] 菜单 hook 装载：reloadData=✓ layout=✓ hideMenu=✓（Blued.BDCustomMenuView）`（历史运行证据，本轮未重跑）。
   - 在插件 508 条 C 级 hook 表（见 P1）中**没有** `BDCustomMenuView` 条目（NOT_OBSERVED，限该表范围）→ Swift 类 hook 走独立注册路径。

### P0 决定性问题回答

- **`BDCustomMenuView` 参与的是聊天消息长按菜单（宿主构建、插件追加“后悔药”项），不是照片浏览器的保存 action sheet。**
- 插件 hook 的宿主菜单类**不参与** `BDPhotoBrowserBasicCell` 的保存 action sheet 构造（DIRECT：两条路径类/方法完全不同）。
- 聊天图片长按菜单是否含“保存”项：**UNKNOWN**（`longPressed:` 文本菜单键列表无保存项；图片类型是否走同一函数/另一入口未逐项证实）。

---

## P1. 照片保存调用链

### 事实（DIRECT，除注明外）

1. `UIImageWriteToSavedPhotosAlbum` 在宿主二进制中：导入符号存在（`llvm-nm -u`：`_UIImageWriteToSavedPhotosAlbum`），objc/`__stubs` 桩 `0x10641a47c`；全 `__text` 共 **15 处调用点**（照片 12、视频 3），逐一带类归属：
   - `BDWebViewController` `0x1002c1fbc`（网页长按保存）
   - `BDPhotoBrowserBasicCell p_savePhoto` 内 2 个 block：`0x10040c9f0`、`0x10040cc0c`（block 起点 `0x10040c9b4` / `0x10040cb0c`）
   - `BDPartnerDynamicImageSharePreviewController p_saveImageToAlbum` `0x1009cb974`
   - `BDPersonBgChangeView` `0x100b83e54`、`0x100b84034`
   - `BDVirtualSnapShotView layoutSubviews` `0x10162c190/0x10162c1d4`
   - `BDPersonPopView` `0x103b977c4`、`QRCodeViewController actionSheet:clickedButtonAtIndex:` `0x103bf02ec`、`YellowVipViewController configureBottom` `0x103c141c4/0x103c14290`
   - 视频：`BDDownLoadVideoFile video:didFinishSavingWithError:contextInfo:` `0x10091e410`、`BDLiveZegoReplyManager` `0x1030914a8`
2. 照片保存完成回调 selector `image:didFinishSavingWithError:contextInfo:` 存在于 `BDPhotoBrowserBasicCell` imp `0x10040ec7c`（与 `UIImageWriteToSavedPhotosAlbum` 的 C 回调签名一致）。
3. 宿主保存闸门：`BDPhotoBrowserBasicCell` 属性 `album_ban_save`、`feed_pic_ban_save`（及 setter）。这是宿主/服务端“禁止保存”标志位。
4. **插件介入点在权限闸门，不在保存调用本体**（DIRECT 静态）：
   - 原版插件 hook 表（0x238000–0x23c800，24 字节/条，共 **508 条**）含 4 条：
     `BDPhotoBrowserBasicCell album_ban_save`、`feed_pic_ban_save`、`setAlbum_ban_save:`、`setFeed_pic_ban_save:`
   - 同表含 8 条 `BDPhotoBrowserController`：`isChatProtection`、`isSecurity`、`privatePhoto`、`privatePhotoOn`、`setIsChatProtection:`、`setIsSecurity:`、`setPrivatePhoto:`、`setPrivatePhotoOn:`，以及 **`waterMarkText` / `setWaterMarkText:`**。
   - 插件字符串中**没有** `p_savePhoto`（0 次）→ 未替换保存函数本体。
5. 插件自有相册（HushGal）另有一条保存链：`__ustring` 内含 `保存到相册`、`删除`、`闪照`、`主页`、`相册`、`展览馆`，对应 `HushGalController hushGalAttachCellMenu` / `hushGalMediaMenuForPath`，并使用 `PHPhotoLibrary`（导入符号 `_OBJC_CLASS_$_PHPhotoLibrary` 存在）。这条链与宿主聊天/浏览器的保存菜单**不是同一条**。

### P1 决定性问题回答

- **插件改变的是宿主的“能否保存”判定（ban_save / 隐私/保护标志被 hook），不是宿主保存调用与数据路径本身**（DIRECT：hook 表条目；替换体返回值行为本轮未逐行反编译，UNKNOWN）。
- 最终写照片库的动作仍是宿主 `p_savePhoto → UIImageWriteToSavedPhotosAlbum`（DIRECT 静态）。
- 聊天图片保存的实际落地函数：未在聊天类中发现直接 `UIImageWriteToSavedPhotosAlbum` 调用（NOT_OBSERVED）→ 可能经照片浏览器或其它模块，**UNKNOWN**。
- 原图/压缩/水印数据路径的区分：本轮未取得字节级证据（UNKNOWN）；仅记录插件对 `waterMarkText` 有 hook 条目（DIRECT 存在，效果 UNKNOWN）。

---

## P2. 开关关联（switch_image_save_menu）

### 事实（DIRECT，除注明外）

1. **key 存在于原版 dylib**：全文件字符串 `switch_image_save_menu` 仅 1 处（文件偏移 `0x1d8ac7`），并作为 **导出全局符号** `_HushKeyImageSaveMenu` 存在于 `__DATA_CONST,__const` `0x2390b0`。
2. **有默认值注册**：该全局指向唯一 CFString 对象 `0x243fd8`；全 `__text` 线性扫描（ADR / ADRP+ADD / ADRP+LDR，含页寄存器跟踪）对 cstring、CFString、全局槽的引用统计为：
   - cstring `0x1d8ac7`：**0 处**
   - CFString `0x243fd8`：**1 处**——`0x18ddc`（函数起点 `0x18598`）
   - 全局符号槽 `0x2390b0`：**0 处**
3. 该唯一引用点上下文（反汇编）：连续 `key(CFString) → [account defaults numberWithBool:] → 存栈` 的成对序列；`switch_image_save_menu` 处 `mov w2, #0` 后调 `numberWithBool:`（selref `0x2734d8`）→ **默认值 = false**。同函数内相邻键（`switch_private_photo`、`switch_album_count_badge_visible`、`switch_watermark`、`switch_local_vip`…）同一模式，属于“默认值表”构造（块函数，block 字面量 `0x2394d8` invoke=`0x18598`）。
4. **无功能消费者**：全二进制未发现该 key 的条件分支/读取点；508 条 hook 表中也无该 key（NOT_OBSERVED）。即：v5.19.4 插件里该 key 只进入默认值注册，不参与任何菜单/保存判定。
5. 版本边界：
   - 原版 v5.19.4：字符串 1 处 + 全局符号 + 默认值表 1 条（DIRECT）。
   - `BluedHushRE.dylib`（193,792 B 历史 RE 件）：**0 次**（DIRECT）。
   - 自建 `builds/BluedHush.dylib`：字符串 1 处，代码引用 3 处（`HushConfig init` / `registerDefaults` / `resetToDefaults`，`0x4d3c/0x68f0/0x86e8`）——工程侧把它当普通配置键（DIRECT）。
   - 更早的原版完整 dylib 不在手头 → 历史版本对比仅限上述三件（UNKNOWN 之外推）。
6. 与运行配置的关系（推断，CORROBORATED）：`registerDefaults:` 写入的是**注册域**，不落盘到 `com.danlan.xiaolan.plist`；因此“plist 两时点 NOT_PRESENT”与“二进制内有默认 false”并不矛盾。**不能再用“键不存在”推导“功能不存在/未实现”。**

### P2 决定性问题回答

- 该 key **曾经/现在参与的是默认值注册**，不是照片菜单或保存逻辑（DIRECT：唯一引用点）。
- Arue 原猜测（该 key 控制保存照片菜单）**降级为待证实，且现有静态证据倾向否证**：无消费者、无分支、无 hook 表条目；但只读、单版本，不能绝对证伪（可能由外部/服务端或后续版本使用）。
- 按任务禁令：**不标 OFF / 不标废弃 / 不标未实现**。

---

## P3. 证据闭合（四链分列）

| 链 | 结论 | 等级 | 依据 |
|---|---|---|---|
| 1 宿主菜单构造 | 聊天长按=`BDLongPressMenuView→BDCustomMenuView`；照片保存=`BDPhotoBrowserBasicCell` actionSheet | DIRECT（类/方法身份）；图片项集合 UNKNOWN | P0-1/2/4 |
| 2 插件介入 | 菜单类 hook（后悔药）CORROBORATED；保存权限 hook（ban_save/隐私/水印属性）DIRECT 静态存在，运行效果 UNKNOWN | CORROBORATED / DIRECT(存在性) | P0-5、P1-4、运行日志 |
| 3 保存行为 | 宿主 `p_savePhoto → UIImageWriteToSavedPhotosAlbum` 静态成立；照片库最终文件/成功与否 UNKNOWN | DIRECT（静态）/ UNKNOWN（运行） | P1-1/2 |
| 4 原图完整性 | 未取得文件级证据；聊天照片本就无水印（Arue 口径）不构成本命题证据 | UNKNOWN | 照片库不可达 |

四链未互相替代：菜单存在 ≠ 保存成功；保存成功（未观测）≠ 原图无水印；key 不在 plist ≠ 功能不存在。

### 停止规则执行

1. 已找到 key 的真实消费者（默认值表）即停止扩大扫描，未继续深挖 Swift hook 注册路径。
2. 照片保存菜单属宿主原生 actionSheet；插件介入证据仅到“保存权限标志 hook”，**未发现插件构造/接管该菜单** → Arue 原猜测降级为待证实（倾向否证），未直接认定正确。
3. 系统照片库不可达，最终保存结果保留 **UNKNOWN**，未用 App 沙盒零写入代替。

---

## switch_image_save_menu 正式记录（沿用 048-IMG 口径，仅更新有新证据字段）

- config_presence: **NOT_PRESENT**（宿主 plist 两时点；DIRECT，snapshots: 2）——**不变**
- binary_default_registration: **PRESENT_FALSE**（OriginalHush v5.19.4，`numberWithBool:0`，唯一引用点 `0x18ddc`；DIRECT）——**本轮新增字段**
- binary_consumer: **NONE_FOUND**（全 `__text` 无分支/读取；hook 表无条目；DIRECT 限静态范围）
- save_window: app_documents_library_tmp: NO_WRITE_OBSERVED；system_photo_library: UNKNOWN ——不变
- menu_hook: host_menu_class_hooked: CORROBORATED（BDCustomMenuView，聊天菜单）；photo_save_menu_control: **UNKNOWN（倾向否证：照片保存菜单为 BDPhotoBrowserBasicCell actionSheet）**
- functional_relation: switch_controls_save_menu: **UNKNOWN**（无消费者，倾向否证）
- disposition: OPEN，candidate_status: UNRESOLVED，not_closed: true ——不变
- prohibition: do_not_mark_as_OFF / do_not_mark_as_DEPRECATED / do_not_mark_as_UNIMPLEMENTED ——不变

---

## 未检查范围与阴性结果限制

- 未做运行时验证：未 attach、未新增 hook、未拨动任何开关、未触发保存。
- `BDCustomMenuView` 为 Swift 类，Swift 侧 hook 注册路径未逐行还原（NOT_OBSERVED，不等于不存在）。
- 图片消息长按菜单的完整 item 集合（是否含“保存”）未逐项证实。
- 插件 hook 替换体（ban_save / waterMarkText 返回值）未反编译，运行效果 UNKNOWN。
- 系统照片库 / DCIM 仍不可达；原图 SHA/EXIF 无法取得。
- 原版仅 v5.19.4 一份完整 dylib，历史版本结论只覆盖 `BluedHushRE.dylib` 与自建包。
- 静态扫描为“全 `__text` 线性 + 全段指针槽”范围；不排除运行时动态构造字符串（`stringWithFormat`/服务端下发）产生的 key 使用。

## 下一步建议（不属本轮执行）

1. 若需因果验证，只能在**新任务授权**下做运行时只读观测：对 `BDPhotoBrowserBasicCell album_ban_save` getter 与 `p_savePhoto` 入口加日志（不改返回值），观察保存动作是否经过该闸门；本轮不实施。
2. 把 `switch_image_save_menu` 从“功能待证实”改述为“**默认值注册键（false），v5.19.4 无消费者**”，保留 OPEN/UNRESOLVED，不标废弃。
3. 108+1 统计、R1/R2、-47/-52 冻结状态不变；本轮无构建、无产物。