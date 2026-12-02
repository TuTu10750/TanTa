# task-035 -47DIAG hook 安全性核对 + type=55 时序观测 + 真机测试控制补齐（只读诊断）

## 一、-47DIAG hook 安全性核对（逐项）

### 1.1 -47DIAG 是否只含预期 hook（二进制核对）
- 当前工程统计：`HushRepl_` 定义 242、`hookClass:@` 注册 **121**。对比基座 -46（119 钩子）：**121 = 119 + 2 新增**（`GJIMSessionService.deleteMessage:`、`GJIMMessageModel.setDeleteStatus:`，task-034 加）。第三个诊断点 `GJIMEngine.handleingGRPCPrivatePackage:` **是增强现有钩子**（该钩子 -46 已存在，只是原 `[Call]` 日志改为 type=55 时间线日志），**不新增 hook**。故 hook 数仍 121。
- **无其他功能代码**：本任务只改了 3 处 hook 的日志（handleingGRPCPrivatePackage 增强 + 2 个新增诊断 hook），**未加初始化/持久化写入/定时任务/其他功能**。改动类型均为「log + 原样调 orig」。

### 1.2 逐项核对（每项证据）

| 项 | 结论 | 证据 |
|---|---|---|
| Hook 安装类/方法/IMP/types 与 7.50.3 一致 | **已证实** | `GJIMSessionService.deleteMessage:` types `v24@0:8@16`；`GJIMMessageModel.setDeleteStatus:` types `v20@0:8C16`；`GJIMEngine.handleingGRPCPrivatePackage:` types `v24@0:8@16`（objc_meta 核对一致） |
| 每次 hook 只调一次 orig，无递归/重复 | **已证实** | 三个 replacement 体末尾各调用一次 `orig_xxx(self,_cmd,...)`，无循环调用 |
| 不覆盖现有 hook，不破坏替换链 | **已证实** | handleing 增强现有；deleteMessage/setDeleteStatus 为新方法，HushPatch sHookedSet 去重，不冲突现有 119 |
| 日志读取不修改对象状态 | **已证实** | 均用 `valueForKey:` KVC 只读；未 setValue/未改 ivar |
| 日志体量 | **已证实（已控量）** | type=55 hook **只对 messageType==55 打**（非 55 包不记）；deleteMessage/setDeleteStatus 在删除路径非高频。callStackSymbols 有成本 → 限短时受控测试 |
| Release 日志实际输出（DEBUG=0） | **已证实** | -48 诊断 deb（DEBUG=0）内 `type55到达`/`SessionService.deleteMessage`/`setDeleteStatus` 串均在（UTF-16LE 各 1）；HushLogger 不受 DEBUG 宏影响 |
| 异常处理不阻止 orig | **已证实** | 所有 KVC 用 `@try/@catch(__unused NSException*)` 包住，异常后仍继续执行 orig |

### 1.3 两个风险应对
1. **setDeleteStatus 是全局 setter，可能非撤回场景触发**：诊断期间保留所有调用记录，但 setDeleteStatus hook 每次只打一行（值+字段+栈）；**callStackSymbols 有成本 → 限短时受控测试、限定操作数量、记录开始/结束时间、测试后移除诊断包**。
2. **日志爆量/卡顿**：type=55 入口只对 55 打（其余静默）；删除路径非高频；限制测试时长与操作数。

## 二、第三个诊断点：type=55 时序观测（已增加）

- **实现**：增强现有 `HushRepl_GJIMEngine_handleingGRPCPrivatePackage_`——在调 orig **前**读 `messageType`，**仅当 messageType==55** 时打 `[Diag] type55到达 messageType=… from=… messageId=… sessionId=… 类=… 时间戳=…`，随后原样调 orig（**只读，不阻断，不承担拦截**）。
- **安全性**：同第一部分核对——KVC 只读、异常 catch、只调一次 orig、只对 55 记（控体量）。
- **更新版诊断包**：`bluedhush-exchange/builds/com.hush.bluedhush_5.19.4-47DIAG-v2_iphoneos-arm64.deb`
  - deb 102412 字节，SHA-256 `27ea711585bc20d30c83cde4aa8b0741644c266455cf17239f783a63d5aabfde`
  - dylib 439280 字节，plist 305 字节
  - 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-48_iphoneos-arm64.deb`
  - 三个诊断点均已编入（type55到达 / SessionService.deleteMessage / setDeleteStatus，UTF-16LE 各 1）。

## 三、真机测试方案控制补齐（四项 + 三操作 + 五问题 + 字段）

**三种操作（分别独立记录，不混测）**：
1. 接收方收到对方撤回；2. 发送方自己撤回；3. 用户主动删除单条普通消息。

**四项控制补齐**：
1. **每条操作用独立新消息**：不反复操作同一条、不把撤回和普通删除混在一个窗口。每条记录：发送方/接收方角色、操作前消息是否存在、msgId、localId、操作时间、操作后消息状态。
2. **普通删除明确为「用户主动删除单条消息」**（非清空会话/批量删除/清理），否则不代表普通单条删除。
3. **重复调用检查**：同一条消息是否多次进入 deleteMessage: / 多次 setDeleteStatus:？未来拦截需幂等（不重复处理/误恢复）。
4. **消息匹配失败记录**：messageArr 找不到对应 localId 时，记录：传入数组消息数、是否找到匹配、后续是否仍调 p_notifyDelegate:/setContent:/gji_updateMessage:（决定能否安全对单条消息选择性处理）。

**五项决定性问题**：①调用者（撤回时谁调 deleteMessage，看调用栈）②状态语义（撤回是否传 2、普通删除是否也传 2）③ID 映射（localId 能否稳定对应撤回通知 messageId）④删除类型（普通删除/撤回是否同方法）⑤调用时序（deleteMessage 相对 type=55 通知/sync 包的先后——**type=55 到达时间戳与 deleteMessage 入参时间戳可对齐**）。

**同时记录字段**：消息对象类名、localId、msgId、deleteStatus、调用线程、调用栈、操作前后 messageArr 对应消息是否存在、DB 更新前后 deleteState/content、type=55 的 messageType/from/messageId/sessionId/时间戳。

## 四、最终结论

- **-47DIAG-v2 已具备交付 Arue 短时真机诊断的条件**：三个只读诊断点（type=55 时序 + deleteMessage + setDeleteStatus）齐全，只打日志不阻断、无其他功能代码、hook 数 121（=119+2）、异常安全、Release 日志确认输出、日志体量已控。
- **强制约束**：仅限短时受控测试（限操作数、记起止时间、**测试后移除诊断包**）；callStackSymbols 不宜长挂。
- **本轮不交付 Arue、不安装测试版**；真机日志回填分析顺延 task-036（待 Arue 执行诊断包后）。
- **未验证标记**：type=55 与删除的时序、调用者、setDeleteStatus 语义、localId↔messageId 映射，**均为待真机验证**（不得在 task-036 前声称已回答）。
- **原版处理方式仍是缺口**：原版日志只证"会话删消息已挂钩"，未证其是阻止/选择性放行/改行为；需回查原版 dylib（沙盒无，未挂载）。
- **未完成保留**：task-032 快照/还原/其他推送路径调查仍未完成，不标已完成。
