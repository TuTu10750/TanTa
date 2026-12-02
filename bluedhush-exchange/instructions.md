# 任务 036 — -47DIAG-v2 与 -48 安装包身份核对 + 保留核对 + 真机测试协议补齐（只读，不编 -47）

## 背景：GPT 有条件批准 -47DIAG-v2，唯一交付阻塞项是安装包身份不一致

### 任务 035 结果（Minis 2026-12-02 19:5x 推回，results/task-035-diag-safety-and-timing.md）

- -47DIAG hook 安全性核对逐项通过；第三个诊断点 type=55 时序观测已增加；更新版诊断包 -47DIAG-v2 已编，结论是已具备交付 Arue 短时真机诊断的条件。
- 安全性核对：HushRepl_ 定义 242、hookClass:@ 注册 121（=119+2）；第三个诊断点是增强现有 hook，不新增 hook；无其他功能代码（只改 3 处 hook 的日志，未加初始化/持久化写入/定时任务/其他功能，改动均为“log + 原样调 orig”）；逐项核对均已证实（Hook 安装类/方法/IMP/types 与 7.50.3 一致；每次 hook 只调一次 orig；不覆盖现有 hook，不破坏替换链；日志读取不改对象状态；日志体量已控量；Release 日志实际输出 DEBUG=0；异常处理不阻止 orig）。
- 第三个诊断点：增强现有 HushRepl_GJIMEngine_handleingGRPCPrivatePackage_，调 orig 前读 messageType，仅当 messageType==55 时打 [Diag] type55到达（messageType/from/messageId/sessionId/类/时间戳），随后原样调 orig（只读，不阻断，不承担拦截）。
- 更新版诊断包 builds/com.hush.bluedhush_5.19.4-47DIAG-v2_iphoneos-arm64.deb（deb 102,412 字节 SHA 27ea7115…、dylib 439,280 字节 SHA 7b9115c1…、plist 305 字节 SHA 4f552146…；Muse 本地二进制核验通过：deb 内 dylib 与独立 dylib SHA 一致，有效 arm64 Mach-O，三个诊断点标记均 UTF-16LE 在列）。
- 真机测试方案控制补齐：三种操作分别独立记录；四项控制；五项决定性问题；同时记录字段清单已定。

### GPT 审查任务 035 结果（2026-12-02 19:58–20:01，会话 (3)）：技术路线基本通过，未给无条件「方案可执行」，唯一明确的交付阻塞项是安装包身份不一致

- 三个 hook 安全性基本通过，保留两点：1）KVC 只读不完全等于无副作用——valueForKey: 通常是读取操作，但可能调用对象 getter；对于 type=55 入口，必须确认读取 messageType、from、messageId、sessionId 不会触发有副作用的 getter，也不会改变原始参数对象；如果这些字段是直接读取普通属性，风险较低；如果存在动态 getter 或代理对象，则需要额外核对；2）HushPatch sHookedSet 去重不能单独证明所有 hook 冲突都不存在——它能说明自身安装逻辑有去重，但还要确认同一 Class/Selector 是否存在其他替换来源；尤其是 GJIMEngine.handleingGRPCPrivatePackage:，既然它是现有 hook 的增强，必须确认没有破坏原来的调用链。这两点不构成否决，但应该在任务 036 中保留。
- type=55 第三个诊断点设计通过：三个观测点形成了完整的基础事件链（① type=55 到达 handleingGRPCPrivatePackage:；② 删除入口 deleteMessage:；③ 状态写入 setDeleteStatus:）；但要明确：这三个点记录的是三个事件，不代表它们必然存在因果关系（type=55 先到不代表它触发了 deleteMessage:；deleteMessage: 后到不代表它一定由这条 type=55 触发；时间接近不代表两者属于同一条消息）；必须用消息 ID、会话 ID、调用栈和角色共同关联，不能只根据时间顺序下结论；三个时间戳必须使用同一时钟口径，建议同时记录高精度时间或单调时钟时间，避免系统时间调整导致顺序判断错误。
- **-47DIAG-v2 交付：等待交付身份核对。**报告中存在一个需要先处理的具体问题：对外诊断包名称 com.hush.bluedhush_5.19.4-47DIAG-v2_iphoneos-arm64.deb，沙盒实际包路径 packages/com.hush.bluedhush_5.19.4-48_iphoneos-arm64.deb；诊断包叫 -47DIAG-v2，但沙盒实际包叫 -48；这可能只是文件命名问题，也可能意味着实际打包版本号已经变成 -48、builds 中的 -47DIAG-v2 与沙盒中的 -48 并非同一个包、打包过程中复制或覆盖了其他版本；不能靠推测排除。交付前必须只读核对：1）两个路径对应的 deb 是否 SHA-256 完全一致；2）deb 内部 DEBIAN/control 的 Package、Version、Architecture 是否正确；3）deb 内部 dylib 与报告中的 439,280 字节文件是否一致；4）plist 是否确实只有预期内容，且没有额外功能入口；5）最终交付给 Arue 的文件必须使用唯一、明确的版本名称。这不是要求重新编译，而是确认实际交付物身份，避免把错误版本安装到真机。
- **Muse 本地已核对的 builds/ 侧事实（2026-12-02 20:0x，供 Minis 交叉核对）**：builds/ 的 -47DIAG-v2 deb（SHA 27ea7115…）内部 DEBIAN/control 为 Package: com.hush.bluedhush、**Version: 5.19.4-48**、Architecture: iphoneos-arm64、Depends: mobilesubstrate, firmware (>= 15.0)、Section: Tweaks；即 builds/ 文件的内部版本号就是 5.19.4-48，与沙盒路径名 -48 一致，“-47DIAG-v2”只是 builds/ 文件名；plist 只有 Filter/Bundles=com.danlan.xiaolan，无额外功能入口；data 内只有 BluedHush.dylib + BluedHush.plist（rootless var/jb 布局）。**本任务仍须核对沙盒侧 -48 deb 的 SHA 是否与 builds/ 侧 27ea7115… 完全一致**——若一致，则两者是同一包，只差文件名；若不一致，报告两个文件各自的 SHA 与 control 内容，不得交付。
- 真机测试方案主体充分，建议再加四个验证点：1）type=55 重复到达（同一 messageId 是否可能收到多次 type=55；重复到达时删除方法是否也重复进入；未来实现必须考虑重复通知和幂等性）；2）type=55 到达但没有对应删除（收到 type=55 但没有进入 GJIMSessionService.deleteMessage:，记录为独立结果；可能说明宿主有另一条处理路径）；3）删除发生但没有对应 type=55（普通删除很可能属于这种情况，但还应观察是否存在其他同步或本地触发路径；不能把“没有 type=55”直接等同于“普通删除”）；4）同一消息的 ID 关联必须有独立证据（不能只依靠 localId 和 msgId 数值相似；必须找到同一消息对象或同一数据库记录，将两个字段可靠对应起来）。这些补充不会改变当前诊断包的功能，只会提高日志分析质量。
- 任务 036（原 GPT 命名）应当就是：分析 Phase B 真机日志，回填调用者、状态语义、ID 映射、删除类型和事件时序；但**本任务 036 是 GPT 要求的前置步骤**：先核对安装包身份，**核对一致后 GPT 支持将 -47DIAG-v2 交给 Arue 短时受控测试**，测试结束后移除诊断包，不要把诊断版当作正式功能版长期使用；真机日志回填分析顺延为任务 037（待 Arue 真机执行诊断包后）。

## 做（沙盒内完成；只读核对与测试协议补齐，不改 -46，不编 -47，不安装测试版）

### 一、安装包身份核对（只读，逐项给证据）

1. 沙盒 `/root/bluedhush/project/packages/com.hush.bluedhush_5.19.4-48_iphoneos-arm64.deb` 的 SHA-256 是否与 builds/ 的 -47DIAG-v2（27ea711585bc20d30c83cde4aa8b0741644c266455cf17239f783a63d5aabfde）完全一致；
2. 沙盒 -48 deb 内部 DEBIAN/control 的 Package、Version、Architecture 是否正确（与 Muse 本地核对的 builds/ 侧 control 交叉比对：Package: com.hush.bluedhush、Version: 5.19.4-48、Architecture: iphoneos-arm64）；
3. 沙盒 -48 deb 内部 dylib 是否与报告的 439,280 字节文件一致（SHA 比对）；
4. plist 是否确实只有预期内容（Filter/Bundles=com.danlan.xiaolan），且没有额外功能入口；
5. 给出最终交付命名结论：交付给 Arue 的文件使用唯一、明确的版本名称（按项目规矩交付时改名 BluedHush.deb/.dylib/.plist，覆盖式；并在交付说明中写明内部版本号 5.19.4-48、诊断包身份 -47DIAG-v2、SHA）。

### 二、保留核对（GPT 要求保留在任务 036 中）

1. KVC/getter 副作用：确认 type=55 入口读取 messageType、from、messageId、sessionId 不会触发有副作用的 getter，也不会改变原始参数对象（若为直接读取普通属性，给出证据；若存在动态 getter 或代理对象，额外核对并报告）；
2. 替换链：确认 GJIMEngine.handleingGRPCPrivatePackage: 的增强没有破坏原来的调用链，同一 Class/Selector 不存在其他替换来源（HushPatch sHookedSet 去重之外，给出独立证据）。

### 三、真机测试协议补齐

1. 四个新增验证点：type=55 重复到达；type=55 到达但没有对应删除；删除发生但没有对应 type=55；同一消息的 ID 关联必须有独立证据（同一消息对象或同一数据库记录）。
2. 三个时间戳使用同一时钟口径：同时记录高精度时间或单调时钟时间，避免系统时间调整导致顺序判断错误。
3. 逐消息事件表模板（供任务 037 日志分析用）：操作编号、发送方/接收方、messageId、localId、type=55 时间、deleteMessage 时间、setDeleteStatus 值、调用栈、操作后状态、证据等级（已证实/部分证实/未证实）。
4. 强调：三个观测点只记录三个事件，不代表必然因果关系；必须用消息 ID、会话 ID、调用栈和角色共同关联，不能只根据时间顺序下结论。

## 回（results/task-036-diag-identity-and-protocol.md）

- 第一部分：安装包身份核对逐项结论（沙盒 -48 SHA vs builds/ -47DIAG-v2 SHA、control 交叉比对、dylib 一致性、plist 内容、最终交付命名结论）；**若两边 SHA 不一致，报告两个文件各自的 SHA 与 control 内容，不得交付。**
- 第二部分：保留核对结论（KVC/getter 副作用、替换链完整性）。
- 第三部分：补齐后的真机测试协议（三种操作 + 四项控制 + 四个新增验证点 + 同一时钟口径 + 逐消息事件表模板）。
- 最终结论：-47DIAG-v2 是否已具备交付 Arue 短时真机诊断的条件；若否，还缺哪项。
- **注意**：本轮不交付 Arue、不安装测试版；真机日志回填分析顺延为任务 037（待 Arue 真机执行诊断包后）。

## 执行边界

- 只读核对与测试协议补齐；不改 -46，不编 -47，不安装测试版；**-47 实现计划已冻结（GPT 明确要求）。**
- 不因候选方法名称而认定职责；不把方法存在、hook 安装记录或单条日志当作完整调用链证据。
- 每条结论区分：已证实、部分证实、未证实、已排除。
- 任务 032 尚未完成的快照、还原和其他推送路径调查继续保留为未完成事项，不得标成已完成。
- 任务 036 不应把“新版本找到了删除落点”写成“已经复现原版防撤回机制”；原版 hook 的具体行为仍然是独立缺口。

## 项目规则（逐条确认，见任务 020 及计划书铁规则 1–14）

1. 写替换函数前先核 `objc_meta.txt` 的 types 行，禁止默认 `void(id,SEL,id)` 模板；读字段用 KVC 直取，禁止 performSelector。
2. 同一方法只装一套钩子；快照抓取合并进已有替换函数，不独立安装。
3. 新钩子首行先记入口日志；入口日志为 0 时只查安装、不改函数体。
4. 复检/查库不许同步阻塞主线程；还原写库走专用串行队列。
5. 同一修法最多两轮，两轮不行换思路；真机测试两轮毫无进展就从第一性原理找最本质原因，不要在原路子上继续补。
6. 开关值读写宿主 NSUserDefaults 的 `switch_*` 键（82 个），不用自建 suite、不用 HushKey 键名。
7. 编译 -j1（沙盒 2G 内存）；release 打包加 `DEBUG=0`；沙盒改动同步回本地工程。
8. 验收以原版沙盒数据/日志为对照，缺对照的先补证据再动手，不猜。
9. 不要只看改动的直接效果，继续推演二阶、三阶影响（其他模块、用户行为、系统复杂度、长期维护成本）。
10. 跨领域思考：其他领域有没有类似方案，全面比较找最优解。
11. 先假设当前最合理的方案是错的，站最强反对者角度找反例与边界情况再评估。
12. 每次覆盖 `instructions.md` 时必须保留本节规则，只替换当前阶段的任务内容。
13. 推成品前假设所有的结果：编包交付前，列出本次修法依赖的全部假设与每种可能的结果，对照已有证据逐条核对；凡是从未在日志/数据中观测到的假设，必须先用只读手段验证，绝不能直接当作前提编包。没有证据的假设不许进成品。（Arue，2026-12-02：-46 教训。）
14. 每次真机测试必须有明显进展：测试设计必须带一个决定性的判别点（能明确区分“机制对”与“机制错”的观测），测完必须能回答一个此前未知的问题；不许只测“看功能好没好”。两轮测试零进展就换思路（规则 5、9），并先从原版沙盒对照里找答案。（Arue，2026-12-02。）
