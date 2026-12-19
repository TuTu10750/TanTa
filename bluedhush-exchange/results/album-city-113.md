# 076ALBUMCITY113 — 「找到你了！」移到图钉指针处

- 基线 EXP112 `d19e243f`；分支 `albumcity113` 头 `f0ef7d030a365957272df9186746b0a20e50f03a`
- 编译 EXIT=0；deb 901,760 B / dylib 1,074,864 B / plist 76 B
- Tag 076ALBUMCITY113。

## UI 修正

- 原来「找到你了！」在地图左下、坐标下方 → 删除
- 图钉自带文字 `目标位置` → 改为 `找到你了！`，宽度 80、居中，落在**钉尖正下方**（pinBody y=38，x=-10..70 居中）
- 图钉本体保持 EXP112 的正立水滴（圆+底三角，白 3px 描边）

## 精度现状（日志）

`BHOverlay_7.log`：
```
argo base 9.30 km
iter1 r2=0.04
iter2 r2=-1 (候选失败)
fine r2=0.01
done ok=1 residual=0.01 probes=10
locate sync server target
```
fine2 没跑（条件 `mode != 1` 把物理排除了）。服务端 `distance` 目前返回 0.01 为最小非零值（10m）。要真正 0.00 需要 fold 精确坐标或服务端 0.00 粒度。

## 下一步（未做）

- 允许物理也跑 fine2，尝试把 0.01 压到 0.00（但可能受服务端量化限制）
- fold 端点继续试 method/host（POST/PUT/DELETE × argo/social），当前 add 404、list 400；只有 fold 成功才能稳定 0.00

## 判据

- 图钉下显示「找到你了！」（与钉尖同位）
- 坐标胶囊仍在左下
- argo 结果 0.01（若服务端最小粒度）；fold 成功则 0.00