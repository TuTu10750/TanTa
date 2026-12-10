# rev26-merged-h1-card — H1-CARD-101+8 证据与判定（074R26M1）

## 1. 假设

`109 = 隐藏的场景匹配卡片行 101 + 8pt 间距`。算术：P3 测过 `+cellHeight` 恒 101.0；稳态 `ret − sum` 恒 8.0；101 + 8 = 109；top=0 时 109 仍在（与 top 无关）。

## 2. 已有证据（上一轮 / 甲类，非本轮）

| 证据 | 来源 | 结论 |
|---|---|---|
| `+cellHeight` 恒 101.0 | REV21-P1 P-1a | 卡片行高度存在且稳定 |
| 场景匹配 cell 实例存在、`hidden=1`、frame 高 ≈ 0（1.19e-07） | REV26-PRE D1 | 数据在、只是藏起来；**hidden=1 ≠ 无卡片** |
| 3 个 `BDNearbySceneMatchingItemView` 127×89，x=15/148/281，y=6 | REV26-PRE D1 | 布局 6+89+6=101 |
| `ret − footer − top = 109` 在 46/46 行成立 | REV24 真机 | 109 是计算余项 |
| footer=67 恒定，67→111 时 ret 277→321 精确同步 | REV24 / REV23F1 | footer 是加项 |
| switchTop 两轮证伪（不是加项） | REV24 | 与 109 无关 |

## 3. 本轮采集（只读）

| 采样点 | 代码 | 用途 |
|---|---|---|
| 数据源 | `-nearbySceneMatchingModelArray` → count | 是否有场景匹配数据（不看 hidden） |
| 行映射 | `-p_rowForData:` → ret + dataCls + caller0/1 | 卡片数据在总高路径里的位置 |
| 行数 | P-1c `tableView:numberOfRowsInSection:` + caller0（本轮补） | 行数是否被计算路径读取 |
| cell 实例 | `tableView:cellForRowAtIndexPath:` → 只记 SceneMatching 类 | 实例/复用标识 |
| 展示 | `tableView:willDisplayCell:forRowAtIndexPath:` → hidden/frame/reuse | 实际布局高度与隐藏状态 |
| 行高路径 | P-1a `+cellHeight` 的 `callerMatch` | 101 是否被行高/总高路径读取 |
| 8pt 来源 | `p_totalHeight` 的 `ret-sum`（sum 已排除哨兵） | 8 是否恒为余项 |

## 4. 判定口径（§5.5）

- **H1 成立** = 调用链证实读取卡片行高度（`cellHeight callerMatch=1` 或 `p_rowForData`/`numberOfRows` 的 caller0 = `p_totalHeight`）**且**有卡片/无卡片两态的布局输入对照一致。
- **H1 死亡** = 无卡片态 109 仍在且调用链无 101 读取，或调用链证明是固定常量/间距组合。
- **H1 必要支持、未最终确认** = 只有数值变化、调用链未证实。
- **H1_CONTROL_STATE_UNAVAILABLE** = 真机找不到自然无卡片态（不硬造数据源，§7.5），此时不阻塞其它路径。

## 5. 本轮结论

**未判别（等真机）。** 本轮只完成采集装置：无设备，无 `callerMatch`、无 `count`、无两态对照。任何“109 = 101 + 8”的表述都仍是**算术关系**，不是代码来源（§5.8 明确：只有数值相加等于 109 不算找到生产路径）。

## 6. 无卡片态的处理

- 不修改数据源、不隐藏卡片、不构造空数据来制造对照（§7.5 明令）。
- 若真机账号自然没有场景匹配数据 → 按 §17.3 采一次 `totalHeight` + dump，记 top/footer/totalHeight/p_totalHeight/switchTop/header frame；
- 若进不到该状态 → 记 `H1_CONTROL_STATE_UNAVAILABLE`，不阻塞其它路径。
