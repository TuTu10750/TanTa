# task-025 -42 真机：token 缓存失效诊断（H1/H2/H3）+ 最小修复编 -43

## 一、H1/H2/H3 逐项核查（附证据与结论）

### H2：键类型/键值不一致 —— **静态排除**
- 写侧（`HushSnapCacheToken`）：`[sidObj longLongValue]` → `[NSString stringWithFormat:@"%lld", v]`。
- 读侧（`HushSnapGetTokenForSid`）：直接用传入的 `sid`（快照 sid 字符串）做 `objectForKey:`。
- 快照 sid 来源：`HushSnapSetCurrentSid` 存 `[chatVC.sessionId]` → `longLongValue` → `%lld`（与写侧同一格式化路径）。
- 结论：两侧都 `longLongValue→%lld→NSString`，键类型都是 NSString、值都是十进制数字串。**H2 静态排除。**（-43 进一步统一成单一函数 `HushSnapSidKey`，杜绝将来两侧各自实现漂移。）

### H3：缓存表实例/生命周期不一致 —— **静态排除**
- `sTokenBySid` 是**全局唯一 static 实例**（声明 56 行），只在 `HushInstallAntiRecallSnapshot`（602 行）初始化一次 `strongToWeakObjectsMapTable`。
- 复检主体「初始化本轮共享状态」块只重建 `sPendingSids`、`sToRestore`，**不碰 `sTokenBySid`**（grep 确认 sTokenBySid 仅出现在声明/读写/初始化处，复检主体无重建/清空）。
- 无其他代码路径删除/清空该映射（grep 只有 setObject 覆盖，无 removeObject/removeAll）。
- 写入 sid（token.sessionId）与复检 sid（快照 chatVC.sessionId）都是同一会话的 sessionId，格式化一致。
- 结论：**单实例、无重建、无清空、无其他清理路径 → H3 静态排除。**

### H1：弱引用失效 —— **静态无法证实（判定留给日志 + 真机）**
- 缓存是 `strongToWeakObjectsMapTable`（sid 强键、token 弱值）。
- 真机证据：宿主 50 秒内调 4 次 `p_messageWithToken:msgId:`，每次传不同 ptr（0x148d3a1e0、0x147985020、0x148fa81a0），class=GJIMSessionToken——宿主**每次现造 token、用完即丢**。
- 若宿主在调用返回后释放 token，弱引用在复检读取时变 nil → 读取未命中 → 跳过。这与「写入先于读取仍跳过」的现象吻合。
- **但不同指针不能证明对象已释放**（可能只是不同实例都活着）。H1 静态无法证实，**判定交给 -43 的诊断日志（读取结果日志会打「值nil=是/否」）**。

## 二、改了什么（-43，只做第二步 GPT 已批准的两项，不改强引用）

1. **统一键生成函数** `HushSnapSidKey(id)`：`longLongValue→%lld→NSString`，非法/零值返回 nil。写侧 `HushSnapCacheToken` 与读侧都走它。
2. **诊断日志链五处**（缺一不可）：
   - 写入前：`token写入前 ptr=… class=… sessionId原始类型=… 原始值=…`
   - 写入后：`token写入后 map=… 条数=… 键=… (existing=…)`
   - 读取时：`token读取时 map=… 查询键=… 键类型=…`
   - 读取结果：`token读取结果 命中=… 值nil=… token指针=… token类=… map条数=…`
   - 查询完成：`查询完成 sid=… 查询成功=N/M条 查询异常=… 比对=… 发现撤回=…`
3. **跳过日志改真实状态**：删除「宿主未用该会话查过库」（未经证实），改为「原因=缓存读取未命中或弱引用值为nil（详见上方 token读取结果 日志）」。

**未改强引用**：按 GPT「先用诊断日志确认 H1，确认后再改强引用」+ instructions 第3/9条（H1 静态无法证实 → 只带第二步改动编 -43，不改强引用）。真机日志决定下轮是否改强引用或走后备路线。

## 三、编包结果（-43）

- deb：`com.hush.bluedhush_5.19.4-43+debug_iphoneos-arm64.deb`（144958 字节）
- dylib：`BluedHush.dylib` **861248 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-43+debug_iphoneos-arm64.deb`
- 验证：五处诊断日志串全编入；旧「宿主未用该会话查过库」= 0（已删）；`p_getAllMessagesWithToken` = 0。
- GitHub builds 已更新（只留 -43，旧的 -42 已删）。

## 四、钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- 冻结项未动：-39 实例缓存、sDbQueue、完成计数（HushSnapMarkSidDone）、4 秒完成行、017、018；未新增安装；启动 sid 缺口不修。

## 五、后备路线调查（只查不改）

| 路线 | 具体方法/属性 | types | 可行性 |
|---|---|---|---|
| 1. ChatVC 活对象 | `BDMessageViewController.currentSessionModel` | 属性 `T@"GJIMChatSessionModel"`，getter `@16@0:8` | **最贴近当前聊天**。但它是 GJIMChatSessionModel，而 token 参数真实类是 GJIMSessionToken（有 sessionId 方法），两者类不同；需确认 GJIMChatSessionModel→GJIMSessionToken 的转换路径 |
| 2. GJIMSessionService 会话表 | `fetchSessions:` / `fetchSessions_ChatKit:` 等 | 会话表方法 | 可拿会话列表，但需从列表定位当前会话的 GJIMSessionToken |
| 3. byToken 方法族 | `GJIMSessionService setXxx:byToken:` / `...token:` 系列 | 大量 byToken/token setter | 说明「token」是会话标识，但都是操作类方法，非直接取活 token 对象 |

- **token 参数真实类型确认**：`GJIMSessionToken`（有 `sessionId`/`setSessionId:`/`_sessionId`），响应 sessionId——与 `p_messageWithToken:msgId:` 反汇编（对 token 发 sessionId）一致。
- **最可行路线**：路线 1（ChatVC 的 currentSessionModel 是当前会话活对象）。但需进一步确认 GJIMChatSessionModel 如何产出/关联 GJIMSessionToken（GJIMSessionToken 方法表里出现 `GJIMChatSessionModel`，可能可互转）。**绝不自行构造 GJIMSessionToken**，必须取宿主实际持有、DB 服务能识别的对象。

## 六、最终结论

**-43 放行真机复测（诊断版）。** H2/H3 静态排除，H1 待 -43 诊断日志确认。本轮不改强引用，真机日志（尤其「token读取结果 值nil=是/否」和 map 指针写读是否一致）决定下一步：若确认 H1（写入有 token、读取同一 map 时值 nil）→ 下轮改强引用+清理机制；若 map 指针不一致或键不同 → 修 H2/H3；若都正常但仍查不到 → 走后备路线（ChatVC currentSessionModel）。

## 七、下次真机测试判据（三级，任何一级不满足就停，把日志 + .ips 发回）

- **第一级 token 缓存恢复**：能看到 `token写入前/写入后`；复检 `token读取时` 的 map 指针与写入的 map 指针**一致**；`token读取结果 命中=是、值nil=否、token类=GJIMSessionToken`；token 的 sessionId 与当前 sid 一致。
- **第二级数据库查询恢复**：`层③发起逐条查库` 出现；`查询完成 查询成功>0`；返回消息数>0 或有明确空结果原因；不卡主线程/复检队列。
- **第三级快照比对恢复**：`比对` 记录>0；能识别快照有、库中消失的消息；还原写库成功。
- **最终功能级**：现发、现撤一条新消息 → 下次复检 `发现撤回>0` → `[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`。（比对>0 不等于防撤回通过；查询返回空不一定等于 token 失效。）
- 重点观察：五处诊断日志是否齐全；map 指针写读是否一致；弱引用值读取时是否 nil；三个缓存点 ptr 是否一致。
