# task-036 -47DIAG-v2 与 -48 安装包身份核对 + 保留核对 + 真机测试协议补齐（只读）

## 一、安装包身份核对（只读，逐项证据）

| # | 核对项 | 结果 | 证据 |
|---|---|---|---|
| 1 | 沙盒 -48 deb SHA vs builds -47DIAG-v2 SHA | **完全一致** | 两者均 = `27ea711585bc20d30c83cde4aa8b0741644c266455cf17239f783a63d5aabfde`。**同一文件，仅文件名不同**（builds 里叫 -47DIAG-v2，沙盒叫 -48） |
| 2 | 内部 DEBIAN/control | **正确** | Package: com.hush.bluedhush；Version: **5.19.4-48**；Architecture: iphoneos-arm64；Depends: mobilesubstrate, firmware (>= 15.0)。与 Muse 本地核对的 builds/ 侧 control **完全一致** |
| 3 | 内部 dylib 大小 + SHA | **一致** | 439280 字节；SHA `7b9115c1f9ddb5594b60e6abfa2bb68fca611f556bdaff2185647704fa0ec54a`（与报告 439,280 字节文件一致） |
| 4 | plist 内容 | **只有预期内容** | 仅 `Filter/Bundles = com.danlan.xiaolan`，**无额外功能入口** |
| 5 | data 布局 | **rootless 正确** | deb 内只有 `var/jb/Library/MobileSubstrate/DynamicLibraries/BluedHush.dylib + BluedHush.plist` |

**命名澄清（回答 GPT 阻塞项）**：`-47DIAG-v2` 只是 **builds/ 文件名**；deb 内部版本号本来就是 **5.19.4-48**（与沙盒路径名 -48 一致）。**沙盒 -48 deb 与 builds -47DIAG-v2 deb 是同一个包（SHA 完全一致），不是两个不同版本，不存在复制/覆盖错误。** 阻塞项排除。

**最终交付命名结论**：交付 Arue 时按项目规矩用**唯一明确名称** `BluedHush.deb` / `BluedHush.dylib` / `BluedHush.plist`（覆盖式）；交付说明写明：**内部版本 5.19.4-48、诊断包身份 -47DIAG-v2、deb SHA-256 `27ea711585bc20d30c83cde4aa8b0741644c266455cf17239f783a63d5aabfde`**。

## 二、保留核对（GPT 要求）

1. **KVC/getter 副作用**：`messageType`/`from`/`messageId`/`sessionId` 在 objc_meta 里均为**普通 @property**（attributes 形如 `TI,N,V_messageType`、`TQ,N,V_messageId`、`T@"NSString",C,N,V_sessionId`、`T@"NSNumber",&,N,V_from`），**不是动态 getter 或代理对象**。诊断里用 `valueForKey:` 读这些普通存储属性，走标准 getter 返回值、不改对象状态、不改原始参数对象。**已证实（普通属性，风险低）**。诊断代码还对 messageType 用 `respondsToSelector:integerValue` 兼容 NSNumber/NSString，避免类型误判。
2. **替换链完整性**：`hookClass:@"GJIMEngine" selector:@selector(handleingGRPCPrivatePackage:)` 在当前工程**只有 1 处注册**（Modules/HushAntiRecall.m）；grep 其他 Modules/*.m 和顶层 *.m **无其他 hook 该方法**。→ 同 Class/Selector **无其他替换来源**，增强未破坏原调用链（replacement 仍原样调 orig）。**已证实**。

## 三、真机测试协议（补齐后完整版）

### 三种操作（分别独立记录，不混测）
1. 接收方收到对方撤回；2. 发送方自己撤回（自撤放行，预期不删）；3. 用户主动删除单条普通消息。

### 四项控制（task-035 已定）
1. 每条独立新消息（不反复操作同一条、不混测撤回与普通删除）；每条记：角色、操作前是否存在、msgId、localId、操作时间、操作后状态。
2. 普通删除明确为「用户主动删除单条」，非清空会话/批量/清理。
3. 重复调用检查：同一条是否多次进入 deleteMessage:/多次 setDeleteStatus:。
4. 匹配失败记录：messageArr 找不到 localId 时，记数组条数、是否找到、后续是否仍调 p_notifyDelegate:/setContent:/gji_updateMessage:。

### 四个新增验证点（GPT task-036 追加）
1. **type=55 重复到达**：同一 messageId 是否多次收到 type=55；重复到达时删除方法是否也重复进入（幂等性）。
2. **type=55 到达但无对应删除**：收到 type=55 但没有进入 `GJIMSessionService.deleteMessage:`，记为独立结果（可能说明宿主有另一条处理路径）。
3. **删除发生但无对应 type=55**：普通删除可能属此类，但也要观察是否有其他同步/本地触发路径；**不能把"无 type=55"直接等同"普通删除"**。
4. **同一消息 ID 关联须独立证据**：不能只靠 localId/msgId 数值相似；须找到同一消息对象或同一 DB 记录，可靠对应两个字段。

### 时钟口径
三个时间戳（type=55 / deleteMessage / setDeleteStatus）**使用同一时钟口径**：同时记录高精度/单调时钟时间（如 `[[NSProcessInfo processInfo] systemUptime]`，不受系统时间调整影响），避免顺序误判。（注：当前诊断包日志用 `timeIntervalSince1970`；分析时若需严格顺序可补 systemUptime——本轮不改诊断包，协议里标注。）

### 逐消息事件表模板（供 task-037 日志分析）
| 操作# | 发送方/接收方 | messageId | localId | type=55时间 | deleteMessage时间 | setDeleteStatus值 | 调用栈 | 操作后状态 | 证据等级 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 接收方 | | | | | | | | 已证实/部分证实/未证实 |

**强调**：三个观测点只记录三个**事件**，**不代表必然因果关系**——type=55 先到不代表它触发 deleteMessage；deleteMessage 后到不代表由该 type=55 触发；时间接近不代表同一条消息。**必须用 messageId + 会话 ID + 调用栈 + 角色共同关联，不能只凭时间顺序下结论。**

## 四、最终结论

- **安装包身份核对全部通过**：沙盒 -48 与 builds -47DIAG-v2 SHA 完全一致（同一包，仅文件名不同），control/Version 5.19.4-48/Architecture/dylib SHA/plist 均正确。**GPT 唯一交付阻塞项已排除。**
- **保留核对通过**：KVC 读普通属性无副作用；替换链唯一、未破坏。
- **真机测试协议已补齐**（三操作 + 四控制 + 四新增验证点 + 同一时钟口径 + 逐消息事件表模板）。
- **-47DIAG-v2 已具备交付 Arue 短时真机诊断的条件**（内部版本 5.19.4-48、SHA 27ea7115…）。交付用 `BluedHush.deb/.dylib/.plist`，交付说明写明版本与 SHA。
- **约束**：仅短时受控测试，测完移除诊断包，不作正式功能版长期用。
- **本轮不交付 Arue、不安装**；真机日志回填分析顺延 **task-037**（待 Arue 执行后）。
- **未完成保留**：task-032 快照/还原/其他推送路径调查未完成；原版 hook 具体行为仍是独立缺口（沙盒无原版 dylib）；**不得把"找到删除落点"写成"已复现原版防撤回机制"**。
