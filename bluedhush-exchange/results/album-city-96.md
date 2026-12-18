# 076ALBUMCITY96 — 反汇编证实探针走 `/users/<uid>/basic`，改用宿主 getUserBasicWithUID 同源接口

- 基线 EXP95 `9af80b62`；分支 `albumcity96` 头 `58400b315fcc75904a2fe491c71c226bae2f1e06`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 891,580 B `c6bce1fa…`；dylib 1,040,944 B `e3c774c8…`；plist 76 B
- Tag 076ALBUMCITY96。

## 反汇编证据（OriginalHush.dylib，只读，非推理）

字符串表与 CFString 交叉引用：

- `%@/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=1` → CFString 0x252e58，代码引用 0xbef54 / 0xc6060
- `%@/users/%@/basic` → CFString 0x253ed8，代码引用 0xc93d4
- `[Track] probe(%.5f,%.5f) dist=%.4f km%s` → CFString 0x2540b8，引用 0xc7af0（探针日志处）
- 探针函数在 0xc7784 / 0xc7c00 调用 0xc926c（构造 `/users/<uid>/basic` 并 `HushTrackHTTP`）
- 0xc926c 入口参数：x0=上下文对象，x1=uid；无 lat/lon 参数 → 距离由**服务端按当前（虚拟）位置**计算，不是客户端传入坐标

结论：原版每次探测 = GET `/users/<uid>/basic`（带宿主鉴权头），读回包里 distance；不是主页刷新，也不是 nearby 列表。

## EXP95 已修的两点保持

- 解算成功：`solve auto-apply target` 自动写入虚拟定位（0 距离）。
- 解算失败：`solve restore origin` 还原初始虚拟位置，不再停在探针点“一直飘”。

## EXP96 改动

1. 探针优先调用宿主 `UserHTTPRequest -getUserBasicWithUID:from:success:failure:`（等价 `/users/<uid>/basic?from=nearby`），不可用再 `-getUserBasicWithUID:success:failure:`。
2. 日志 `probe basic resp <类名/键>`、`probe basic ok dist=`；失败回落到其余路径。
3. 保留 token 守卫、步长缩放、三圆候选、自动落位/还原。

## 判据

- `probe basic resp …` 显示回包结构；`probe basic ok dist=0.xxxx` 随探针变化。
- 收敛后 `solve auto-apply target`，主页距离变 0；失败 `solve restore origin`。
- 若 `probe basic unavailable` 或 dist 全 0：发我 `probe basic resp` 一行（类名/键），我按真实字段继续；下一步可用原版 `/users/<uid>/basic` 原样请求（宿主同源接口已尽量对齐）。