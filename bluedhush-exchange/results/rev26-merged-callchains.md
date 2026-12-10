# rev26-merged-callchains — 调用栈采集方案与判读（074R26M1）

## 1. 采集方式

- 一律 `[NSThread callStackSymbols]`，取 frame 1..5（`bd_setFrame` 取 1..6），每条截断 110 字符并压空白。
- **限流**：同一站点 250ms 内只打一次调用栈（`R26AllowStack`），值行不受限（`setContentOffset` 另按 x 变化 ≥0.5 去重）。
- **过滤**：`bd_setFrame:` 只对 `BDNearbyHeaderView` 实例采集，非目标对象原样返回、不记栈（§6.1）；`willDisplayCell` 只记前 3 条 + SceneMatching 类；`cellForRow` 只记 SceneMatching 类。
- **自调用抑制**：探针内部读值会走同一批 getter，用 `gR26InProbe` 抑制嵌套日志，避免把“我方读值”误当成“宿主调用链”。

## 2. 每条链要回答的问题

| 站点 | 采集内容 | 回答的问题 |
|---|---|---|
| `p_totalHeight` stack | f1..f5 | 谁在算总高（`totalHeight`? BVC? 布局回调?），以及它处于哪条路径 |
| `p_topHeight` / `p_footerHeight` / `switchTopHeight` caller0/1 | 两帧 | 这三个输入**是否被 `p_totalHeight` 读取**（caller0 = `-[BDNearbyTopFixView p_totalHeight]` 即证明进入计算） |
| `totalHeight` stack | f1..f5 | 谁在读总高（BVC 应用侧 / 布局 / 其它） |
| `bd_setFrame` stack | f1..f6 | 谁把高度写到 `BDNearbyHeaderView.frame`（H-APPLY 的 BVC selector） |
| `p_rowForData` / `numberOfRows` caller0 | 两帧 | 卡片行高度/行数是否被总高计算路径读取（H1） |
| `cellHeight` callerMatch（P-1a） | P1 既有 | `+cellHeight`(101) 的调用者里是否有总高/行高路径 |

## 3. H-PROD / H-APPLY 分开写（§5.1 / §5.2）

- 生产链：`输入(top/footer/switchTop/卡片行) → p_totalHeight 计算 → totalHeight getter 返回`。
- 应用链：`totalHeight/p_totalHeight 读取 → BVC 具体 selector → BDNearbyHeaderView.frame 写入 → 最终 frame`。
- **两条链不得拼成一条**：H-PROD 的栈只证明“怎么算出来的”，H-APPLY 的栈只证明“谁把值写进 frame”。

## 4. 真机回填模板

### H-PROD

```
p_totalHeight stack f1=… f2=… f3=… f4=… f5=…
p_topHeight    caller0=… caller1=…
p_footerHeight caller0=… caller1=…
switchTopHeight caller0=… caller1=…
totalHeight    stack f1=… f2=… f3=…
```

结论（三选一，必须带栈证据）：

- [ ] 生产路径找到：109 常量 / 间距·约束·尺寸组合 / 卡片行 101 + 8pt —— 且栈证明进入 `totalHeight` 计算
- [ ] 生产路径未定位：三态栈完整但无任何 109 来源
- [ ] 因停止条件跳过：<哪一条>

### H-APPLY

```
bd_setFrame old=… new=… after=… caller0=… caller1=… caller2=…
bd_setFrame stack f1=… f2=… f3=… f4=… f5=… f6=…
```

结论：

- [ ] 应用方法已定位：`BDNearbyBViewController -<selector>`，076 行号 ___，编码 ___
- [ ] 应用方法未定位：栈里无 BVC 帧
- [ ] `bd_setFrame:` 运行时不存在（安装行 `installed=0`）→ 记该路径不可用

## 5. 已知限制（如实记录）

- `callStackSymbols` 在脱壳/重签环境下符号可能只到“Blued + 偏移”，此时按偏移 + 类名组合判断，并在结果里写明“符号未完全还原”。
- 我方探针若自身抛出未捕获的 ObjC 异常（宿主 getter 抛异常且被上层吞掉），`gR26InProbe` 可能停在 YES，导致后续 NEARBY-HEADER 日志静默；**不影响宿主行为**。真机若见日志突然中断，先查这一点，再按 §9(8) 停。
