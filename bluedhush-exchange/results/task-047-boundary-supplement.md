# task-047 有限范围只读边界补充：取回安装记录 + 闭合 orig slot 身份

## 〇、决定性答案（P0 已闭合，因果解释可提升）

**P0 orig slot 身份已闭合（已证实）**：0x4f388 = `_MSHookMessageEx` 安装调用，`x3 = 0x297498` 是 p_handlePushPackage: 的 orig 输出参数地址；replacement 从同一槽读取。**0x297498 = p_handlePushPackage: 原始 IMP 保存槽位（已证实）**。

**因此"包分发阶段跳过 orig"可提升为更可靠因果解释**：type=55 跳过 0x52a3c 的 `blr [0x297498]`（043 已证）+ 0x297498 已证实为原始 IMP 槽（本轮）→ **type=55 确实不调用 p_handlePushPackage: 原始实现 → 撤回包不进入原实现**。**但完整因果链仍部分证实**（后续 updateMessage/写库/集合路径 P1/P2 未闭合）。

## 一、P0：11-30 安装记录 + 0x4f388 重新追踪（五步重新分级）

### 本轮**重新反汇编** 0x4f388（安装函数 `_HushFlashTextConvertHistoryUI` 内）：

```
0x4f354: adrp x0,0x249000; add x0,#0xe38   ; 类名字符串
0x4f35c: bl _HushClassExists                ; 类存在检查（GJIMSessionService）
0x4f364: adrp x0,0x1d9000; add x0,#0x782    ; 类名
0x4f36c: bl 0x1d6dbc                        ; _objc_getClass / NSClassFromString → x0=类
0x4f370: adrp x8,0x275000; 0x4f374: ldr x1,[x8,#0x478]  ; x1 = selector (p_handlePushPackage:)
0x4f378: adr x2, 0x51228                     ; x2 = replacement IMP = 0x51228 ✓
0x4f380: adrp x3,0x297000; 0x4f384: add x3,x3,#0x498   ; x3 = 0x297498 (orig 输出参数地址) ✓
0x4f388: bl 0x1d6ee8                         ; _MSHookMessageEx（stub→GOT 0x2384b0）
```

**证据等级（本轮核验）**：
- 符号表 UND 确认 `_MSHookMessageEx`、`_objc_getClass`、`_NSClassFromString` 存在；0x1d6ee8 stub→GOT（0x2384b0）运行时装 MSHookMessageEx；参数布局 x0=类, x1=sel, x2=replacement, x3=&orig 符合 MSHookMessageEx 标准签名 → **0x4f388 是 MSHookMessageEx 安装调用（已证实）**。
- x2=0x51228 与 11-30 记录"替换 IMP 0x51228"**一致**（本轮反汇编直接确认，非仅凭表格）。

### 五步重新分级

| 步 | 项 | 本轮结果 | 证据 |
|---|---|---|---|
| 1 | 读 11-30 安装记录 | **已读**（摘录 + 本轮反汇编核对一致：调用点 0x4f388 / 替换 0x51228 / 槽 0x297498） | 摘录 vs 0x4f388 反汇编 |
| 2 | 定位安装调用 | **已证实**：0x4f388 = MSHookMessageEx，目标 GJIMSessionService / p_handlePushPackage: | 0x4f354-4f388 |
| 3 | orig 输出指向 0x297498 | **已证实**：x3 = adrp 0x297000 + add #0x498 = 0x297498，作为 MSHookMessageEx 的 orig 输出参数 | 0x4f380-4f388 |
| 4 | replacement 读取该槽 | **已证实**（043）：0x52a3c adrp 0x297000 + ldr [x8,#0x498] | 0x52a3c |
| 5 | 读写同槽 + 对象语义 | **已证实**：安装写 x3=0x297498，replacement 读 [0x297000+0x498]=同一有效地址；MSHookMessageEx 的 orig 输出=hook 前原始 IMP（substrate 标准语义，非 replacement/trampoline；x2 才是 replacement 0x51228） | 0x4f380-4f388 vs 0x52a3c |

**地址一致性**：安装 adrp 0x297000 + add #0x498 → 0x297498；读取 adrp 0x297000 + ldr [x8,#0x498] → 0x297498。**同一有效槽位（已证实）**。

**保存对象语义**：区分四层——(1) MSHookMessageEx orig 输出参数 = x3；(2) 无 wrapper 中间保存（直接传 &0x297498）；(3) 最终写入全局槽 0x297498；(4) replacement 从 0x297498 取出。**该指针为 hook 前原始 IMP（已证实）**。

### 0x297498 三层
1. replacement 读取 0x297498 —— **已证实**（043）。
2. 0x297498 保存函数指针 —— **已证实**（MSHookMessageEx 写入）。
3. 该指针为 p_handlePushPackage: 原始 IMP —— **已证实**（安装 x0=该类、x1=该 sel、x2=该 replacement、x3=该槽，MSHookMessageEx 语义）。

## 二、P1：setter/ivar（未追，未证实）

- recallType getter（0x52c90）：已部分还原（anti 开且非0→返回0+日志）。
- **setRecallType: setter（替换 IMP 0x52e14，槽 0x2974b0，11-30 记录）**：本轮**未反汇编**（时间），**未证实**。三条通道未厘清。
- 039 的 0x101c86f7c 直写 deleteStatus 是**重建版宿主**证据，不等于原版（未混淆）。

## 三、P2：addMessages:（未追，未证实）

- addMessages（0x53cd4，槽 0x297528）：已见 orig 转发 + 0 strb（045），**type=55 相关分支未逐条追**，新增/更新/过滤语义未证。

## 四、反证方向

- 本轮**未发现**另一更新路径/另一撤回状态通道（P1/P2 未追到，非"已排除"）。
- 043 机制解释：**orig slot 身份缺口本轮闭合，解释被强化**（未推翻）。

## 五、证据等级汇总

| 结论 | 等级 |
|---|---|
| 0x4f388 = MSHookMessageEx 安装 p_handlePushPackage:（类/sel/replacement 0x51228） | **已证实** |
| x3 = 0x297498 是该 orig 输出参数地址 | **已证实** |
| 0x297498 = p_handlePushPackage: 原始 IMP 保存槽 | **已证实**（本轮闭合） |
| replacement 读 0x297498（043） | 已证实 |
| type=55 跳过 0x52a3c blr[0x297498]（043） | 部分证实（现可结合 orig 身份强化为"不调用原实现"） |
| type=55 不调用 p_handlePushPackage: 原实现 | **已证实**（本轮 + 043 合并） |
| 后续 updateMessage/写库/集合路径对撤回不触发 | 推断/未闭合（P1/P2 未追） |
| setter/ivar 三条通道 | 未证实 |
| addMessages 分支语义 | 未证实 |

## 六、因果解释是否提升

**可以提升（本轮结论有证据支持）**：最弱环节 orig slot 身份已闭合（0x4f388 MSHookMessageEx x3=0x297498）；type=55 跳过该 blr → **不调用 p_handlePushPackage: 原实现**（已证实合并）。但"后续状态/持久化不发生"仍未闭合（P1/P2 未追），故完整因果链仍**部分证实**。

**不能提升为"已完全确认"**：P1（setter/ivar）、P2（addMessages 集合语义）、persistence 路径未闭合。

## 七、P3 四项准入条件

1. **type=55 控制流 + orig IMP 关系**：**已闭合**（本轮闭合 orig slot 身份）。
2. **PushPackage → 消息模型状态路径**：**未闭合**（P1/P2 未追）。
3. **消息状态 → 数据库持久化**：**未闭合**。
4. **getter/setter 与直接 ivar**：**未厘清**。

→ **仍不具备 P3 决策条件**（第 1 项已闭合，但 2/3/4 未闭合）。

## 八、未知边界封存（按停止条件）

- **P0 已闭合，无需再追加**。
- **P1（setter/ivar）、P2（addMessages 分支）封存为未知边界**，不再为本轮追加只读轮次（GPT 停止条件）。
- **转 048 UI 收尾**：不代表 P0/P1/P2 全闭合，不代表原版撤回机制完整还原；UI 收尾只在已确认证据边界内处理，未证实机制不得写成 UI 功能确定性前提。

## 九、最终结论

- **P0 orig slot 身份已闭合（已证实）**：0x297498 = p_handlePushPackage: 原始 IMP 槽（MSHookMessageEx 安装，x3 指向）。
- **"包分发阶段跳过 orig"可提升为更可靠因果解释**（type=55 不调用原实现，已证实合并）；**完整因果链仍部分证实**（状态/持久化/集合路径未闭合）。
- P1/P2 未追，封存未知边界。
- **-47 继续冻结**；P3 仍不具备（仅第1项闭合）；保持 038/040-046 阶段性结论。

## 附录：GPT 审查后的结论措辞修正（2026-12-03 00:31，会话 (6)，审查结论「方案可执行」）

**修正 1——决定性结论收紧（只改措辞，不追加调查）**：须区分两个命题。命题 A（已证实）：type=55 分支跳过 0x52a3c–0x52a50 这一已确认 orig 调用点，因此该分支不通过此调用点执行原始实现。命题 B（尚不能无条件确认）：type=55 分支在整个 `p_handlePushPackage:` 执行过程中都不调用原始实现——043 已记录其他间接调用位置（如 0x51d6c），本轮摘要未说明是否逐一排除、是否可能间接调用同一个原始 IMP、是否存在通过其他 helper 进入原始实现的路径。最终决定性结论改为：**已证实：type=55 分支跳过 0x297498 所保存的 `p_handlePushPackage:` 原始 IMP 对应的间接调用点，因此该分支不通过此调用点执行原始实现。尚未完全确认：type=55 分支是否存在其他间接调用、helper 转发或替代路径进入原始实现。因此，“该 orig 调用点被跳过”已证实；“type=55 整条执行路径完全不调用原始实现”不作无条件结论。** 本文件 §〇、§六中“type=55 确实不调用原实现 / 不调用 `p_handlePushPackage:` 原始实现”的表述按此收紧理解。

**修正 2——P0 第 1 步改为“已读（限定范围）”**：本轮实际完成的是任务书提供的 11-30 报告 0x4f388 摘录行与本轮重新反汇编结果的核对（调用点、replacement IMP、orig 槽位三项一致），未另行取回 11-30 报告全文逐行复核 §6.2 的调用统计及 §3.2 的安装机制说明。本结论不代表对上述内容完成独立复核。第 2–5 步、三层闭合不受实质影响（核心证据来自本轮实际反汇编）。

**审计说明**：GPT 要求报告保留本轮实际核验过的指令地址、寄存器变化和引用位置，不能只留下结论——本文件已保留（§一 0x4f354–0x4f388 逐条反汇编、x3 数据流、地址计算），满足该要求；GPT 的审计限定是针对发去审查的结论性摘要，不是针对本文件。

**其余结论不变**：P0 五步全已证实（第 1 步按限定范围理解）；三层槽位身份闭合成立；P1/P2 封存为未知边界，不追加调查；P3 仍不具备决策条件；转 048 UI 收尾（须遵守 GPT 的五条证据边界，见任务 048）。047 按更正后的口径封存。