# task-022 -39 真机闪退：批量查库 token 传错（退回原版逐条查询）

## 一、四项核查结果（逐项附证据）

### 核查1：两个方法的真实 types（objc_meta.txt 原文）
- `p_getAllMessagesWithToken:complete:` → `types 0x1072b02f8 v32@0:8@16@?24` = `void(id self, SEL, id arg0, block arg1)`
- `p_messageWithToken:msgId:` → `types 0x1072b2fa5 @32@0:8@16Q24` = `id(id self, SEL, id token, unsigned long long msgId)`
- 两者第一个参数都是 `@`（id 对象），types 层面不区分 NSString vs 会话对象。

### 核查2：宿主批量方法反汇编（imp 0x101c69978）+ 崩溃偏移定位
- 主函数体是**异步封装**：retain arg0(x2=token)、arg1(x3=block)，构造 block 派发（`bl 0x106507760`），主函数体本身不对 arg0 发 sessionId。
- 真正处理在 block invoke `0x101c69a2c`。崩溃栈 `0x1c69a78` 正落在 block invoke 内：
  - `0x101c69a60: ldr x0,[x22,#0x20]`（读 block 捕获的 token=arg0）
  - `0x101c69a74: bl 0x1065e4120`（objc_msgSend，selector=sessionId）
  - `0x101c69a78: mov x20,x0` ← **崩溃点，对 token 发 sessionId**
- 崩溃报告铁证：`-[NSTaggedPointerString sessionId]: unrecognized selector`。我们传的是 NSString sid → 被当会话对象发 sessionId → SIGABRT。
- **结论：批量方法 arg0 必须是响应 sessionId 的会话对象，不是 NSString sid。-38/-39 传字符串是崩溃根因。**

### 核查2 补充：逐条查询 `p_messageWithToken:msgId:`（imp 0x101c6f920）同样对 token 发 sessionId
- block invoke `0x101c6fa74`：`0x101c6fab4: [x19,#0x20](token); bl 0x1065e4120`（sessionId）、`0x101c6fac0: [x19,#0x20]; bl 0x1065e4400`。
- **两个查库方法的 token 参数都必须是会话对象（响应 sessionId），不是字符串。**

### 核查3/4：原版 dylib 反汇编 —— 无法完成（证据边界）
- 沙盒内**没有原版 dylib**（只有我们自己的 builds）。原版 dylib 在用户手机/别处，无法反汇编。
- 但 instructions 已给出旁证：原版 `p_getAllMessagesWithToken` 出现 0 次（原版不用批量方法），只引用 `p_messageWithToken:msgId:`（逐条），`sessionId` 出现 20 次。
- 宿主两方法语义已反汇编证实：token = 会话对象。这已足够判定批量方法契约（arg0 会话对象）我们无法满足。

## 二、选了哪条修法、为什么

**退回原版逐条查询 `p_messageWithToken:msgId:` + 缓存宿主真实 token 对象。**

理由：
1. 批量方法 arg0 必须是会话对象，复检只有 sid 字符串，**契约无法满足 → 不能保留批量方法**（instructions 第5条：契约证实不了不保留）。
2. 原版用的就是逐条 `p_messageWithToken:msgId:`（旁证：原版批量方法 0 次引用）。
3. **token 对象来源**：宿主调 `p_messageWithToken:msgId:` 时传进来的 token 就是会话对象（反汇编证实响应 sessionId）。在钩子里 `HushSnapCacheToken(token)` 读它的 `sessionId`（KVC），建 `sid → token` 映射（NSMapTable strongToWeak，token 释放自动移除防悬空）。复检按快照 sid 取对应 token，逐条查库。
4. **为什么不会崩**：只对宿主真实传过的 token 查库，token 类型必然是会话对象；某 sid 没有对应 token（宿主没用该会话查过库）就跳过记日志，绝不传字符串。

**「缓存 token 对象」的证据**（instructions 第5条要求的两边吻合）：
- 宿主方法实现侧证据（有）：`p_messageWithToken:msgId:` 的 token 参数在 block 内被发 `sessionId`（反汇编 0x101c6fa74 证实），即 token 是会话对象。
- 真实类型：运行时用 `NSStringFromClass([token class])` 记录（日志 `已缓存会话token sid=… class=…`）。
- 来源：宿主调用 `p_messageWithToken:msgId:` 时传入的 token 实参。
- 生命周期：NSMapTable 弱引用，token 释放自动移除。
- 语义：token 的 sessionId 即该会话标识，作为映射 key。
- 证据边界：原版 dylib 缺失，无法反汇编原版调用点做第三重印证；但宿主方法语义 + 运行时类记录 + 弱引用防悬空已足以保证「不崩」（比批量方法安全——批量方法连正确对象都给不出）。

## 三、线程安全

- token 映射 `sTokenBySid`：NSMapTable strongToWeak（key sid 强、value token 弱），读写过 `sSnapLock`。
- 逐条查库（`p_messageWithToken:msgId:` 内部有 dispatch_semaphore_wait 同步阻塞）放**专用队列 `sDbQueue`** 串行执行，不阻塞主线程、不阻塞复检队列（sRecheckQueue）。
- 复检队列只做快操作（拷快照、分组、dispatch 到 sDbQueue），4 秒超时兜底照旧。
- 还原写库也在 sDbQueue，与查库串行，不互锁。

## 四、编包结果

- deb：`com.hush.bluedhush_5.19.4-40+debug_iphoneos-arm64.deb`（144604 字节）
- dylib：`BluedHush.dylib` **861456 字节**
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-40+debug_iphoneos-arm64.deb`
- 验证：dylib 里 `p_getAllMessagesWithToken` 出现 **0 次**（批量方法彻底移除）；`p_messageWithToken:msgId:` 2 次（逐条查询）。
- GitHub builds 已更新（只留 -40，旧的 -39 已删）。

## 五、钩子安装数

- 119 条未注释安装调用：**119**
- 快照独立安装：**0**
- token 缓存点：1（在已钩住的 `p_messageWithToken:msgId:` replacement 内，未新增安装）
- -39 的实例缓存、sDbQueue、4 秒完成行、017 面板、018 sid 未动；启动 sid 缺口不修。

## 六、下次真机测试判据（任何一步不满足就停，把日志 + .ips 发回）

1. 进聊天**不闪退**；日志出现 `[Snap] 已缓存活DB实例`。
2. 复检不再持续「无db实例 跳过」；层①②③通过；`[Snap] 层③发起逐条查库 sid=… token=<类名> ptr=…`（token 是会话对象类名，不是 __NSCFString/NSTaggedPointerString）；`逐条查库完成 比对>0`；`[Snap] 比对` 多行。
3. 让人真撤回一条**新的**消息 → 下次复检 `发现撤回>0` → 消息被还原（`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`）。
4. 重点观察：`已缓存会话token` 的 class 是否会话对象；三个缓存点 ptr 是否一致；弱引用释放后有无反复 nil。
