# 076ALBUMCITY95 — 按原版 URL/方法改探针（nearby 列表 & 地图推荐）+ 解算后自动落位、失败还原原位

- 基线 EXP94 `833c3eb3`；分支 `albumcity95` 头 `9af80b6243e6093b5b957f196a158347b5c60843`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 893,460 B `55f54ff7…`；dylib 1,057,328 B `5e033649…`；plist 76 B
- Tag 076ALBUMCITY95。

## 原版二进制字符串（直接抄作业，不是推理）

`OriginalHush.dylib`（只读拷贝分析）里明确有：

```
%@/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=1
%@/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=100&start=0
%@/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=300&start=0
%@/users/%@/basic
```

对应 `UserHTTPRequest` 类表里的方法：

```
- ng_getUserRecommendDataWithSelectedLat:selectedLon:success:failure:
- getUsersByMapWithOffset:batchSize:lon:lat:action:condition:success:failure:
```

说明原版探针用的是**带 lat/lon 的 nearby 地图/推荐列表**（不是详情接口、不是刷主页），距离由服务端按探针坐标计算。

## EXP95 改动

1. 探针优先调用 `ng_getUserRecommendDataWithSelectedLat:selectedLon:`（等价 `/users?sort_by=nearby&lat&lon&limit=...`）；不可用则 `getUsersByMapWithOffset:batchSize:lon:lat:action:condition:`（batchSize 100）。
2. 响应里按 uid 找 distance（字典/模型对象都支持），日志 `probe map resp <类名/键>` / `probe map ok dist=`。
3. **解算成功后自动落位**：直接把解出的坐标写进虚拟定位并刷新（`solve auto-apply target … (0 distance)`），达到 0 距离。
4. **解算失败自动还原**：回到解算开始时的虚拟位置（`solve restore origin …`），不再“一直飘在最后一个探针点”。
5. 保留距离步长缩放、三圆候选修正、token 守卫。

## 判据

- `probe map resp …`：返回结构类型/键。
- `probe map ok dist=0.xxxx`：随探针变化，目标在几公里内应快速收敛。
- 成功：`solve auto-apply target` + 主页距离变 0；失败：`solve restore origin`，虚拟位置回原位。
- 若 `probe map unavailable`：把该行发我（rec/map 0/1），我按原版 URL 直接走 `HushTrackHTTP` 等价请求。