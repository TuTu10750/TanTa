# task-021 -38 复测：复检「无db实例」修复（改拿活实例）

## 一、objc_meta.txt 核查结果

- **`sharedInstance` 不存在**：GJIMDBService 方法表（objc_meta.txt 743600–743720 段）共 39 个方法，逐条列出，**没有 `sharedInstance`**，也没有 `defaultInstance`/`standardInstance`/`instance` 之类任何单例入口。
- 结论：-38 的 `[GJIMDBService sharedInstance]` 必然返回 nil（类根本没这个方法），这就是 58 次里 56 次「无db实例 跳过」的根因。宿主数据库服务不是单例，是宿主自建实例。

## 二、缓存实例由哪个宿主方法提供

在**已钩住的 GJIMDBService 实例方法**里缓存 `self`（self 就是活的数据库服务实例）。三个缓存点：

| 宿主方法 | types（objc_meta.txt 核对） | 说明 |
|---|---|---|
| `p_messageWithToken:msgId:` | `@32@0:8@16Q24` → `id(id self,SEL,id token,unsigned long long msgId)` | **主缓存点**：当前消息库查询，self 必对应当前消息数据库 |
| `p_insertForMessages:` | `v24@0:8@16` → `void(id self,SEL,id)` | 补充缓存点 |
| `p_deleteMessageForSession:msgId:msgLocalId:` | `v36@0:8@16Q24I32` | 补充缓存点（撤回删线时也缓存） |

- **运行时类证据**：`HushSnapSetDbInstance` 里用 `NSStringFromClass([db class])` 校验类名必须含 `GJIMDBService`，不符直接忽略（防误缓存别的对象）。缓存成功时打 `[Snap] 已缓存活DB实例 class=… ptr=…`。
- **多实例确认**：`p_messageWithToken:msgId:` 是**当前消息数据库**的查询方法，宿主调它时 self 就是当前消息库服务，所以缓存它拿到的必然是当前消息数据库对应的实例。三个缓存点都指向同一类实例。

## 三、缓存线程安全设计

- **单写者**：只在钩子回调（`HushSnapSetDbInstance`）里更新；复检只读（`HushSnapGetDbInstance`）。
- **同一把锁**：读写都过已有的 `sSnapLock`（NSLock）。
- **防悬空**：`sDbInstance` 声明为 `__weak id`，实例释放后自动变 nil，复检读到 nil 即「缓存未命中」跳过，不会拿到悬空指针。
- **防读到未初始化**：`sSnapLock` 在 `HushInstallAntiRecallSnapshot` 里先于定时器创建，`HushSnapSetDbInstance`/`Get` 都先判 `sSnapLock` 非空。
- **防多实例竞争覆盖**：后到的实例覆盖前者，但都是同类当前消息库实例，覆盖无害；类型校验挡掉非 GJIMDBService 对象。

## 四、日志判定闭环（五层，各打各的，不合并）

- 层①实例存在：`[Snap] 层①实例存在=是/否`（否时打 `无db实例(缓存未命中) 跳过`）
- 层②类型正确：`[Snap] 层②类型=类名(正确/错误) ptr=…`
- 层③查询成功：`[Snap] 层③查询成功=是/否 返回类型=…`
- 层④批量返回合理：`[Snap] 回调返回 库中消息=N条 比对=N条 发现撤回=N条`
- 层⑤比对有效：逐条 `[Snap] 比对 sid=… msgId=… 状态=…`
- 还原写库：`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功/失败`（与「实例非 nil」「查询成功」三态分开）

## 五、编包结果

- deb：`com.hush.bluedhush_5.19.4-39+debug_iphoneos-arm64.deb`（144234 字节）
- dylib：`BluedHush.dylib` **860848 字节**（-38 是 860480，+368 为实例缓存与五层日志）
- 沙盒路径：`/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-39+debug_iphoneos-arm64.deb`
- GitHub builds 已更新（只留 -39 这组：deb + dylib + plist，旧的 -38 已删）

## 六、钩子安装数核对

- 119 条未注释安装调用：`HushRepl_` 计数/2 = **119**（全在装）
- 快照独立安装：**0**
- 新增缓存点：3（均在已钩住的 GJIMDBService replacement 内，未新增安装）
- -38 的异步批量查库、sDbQueue、4 秒完成行**未动**；017 面板、018 sid **未动**。

## 七、下次真机测试判据（分两级，不混）

### 链路恢复级（先验这个）
1. 进聊天后日志出现 `[Snap] 已缓存活DB实例 class=…GJIMDBService…`（实例拿到）。
2. 复检出现 `层①实例存在=是`、`层②类型=…(正确)`。
3. `层③查询成功=是`，`回调返回 库中消息>0条`。
4. `[Snap] 比对` 出现多行、`比对>0`。

### 最终功能级（链路恢复后再验）
5. 让人**真撤回一条消息**（必须是新的真实撤回事件）。
6. 下次复检 `发现撤回>0`。
7. 消息被还原：`[AntiRecall] 已还原` + `[Snap] 还原写库 结果=成功`。

任何一步不满足就停，把日志发回。

## 八、已知遗留（本次不修）

- 启动时 sid 还没缓存导致前 4 条没存入——已知缺口，先记下，本次不修。
