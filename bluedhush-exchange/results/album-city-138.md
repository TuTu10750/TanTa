# 结果 · album-city-138（076ALBUMCITY138，2026-12-19 定版）

## 结论
EXP138 定版。在 EXP133 基础上只改 `BHSpyWatch.m`，新增「瞅你咋滴」监控引擎、「你瞅啥」后台累计、历史浮窗（可进主页）、位置变化记录；修复进主页闪退、位置不记/乱、浮窗over面板。

## 三件套
- deb    880,942 B  sha256 `6cbc78df10d0deca5b13b493ded91af6a2017452aba9ca305a7b10c83d382cdc`
- dylib 1,243,176 B sha256 `4eb348a810e762c8febb369655d620e62126358505d5f57ac91c06f44f5fe7a1`
- plist       76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY138`（strings 命中 1，137 命中 0）

## 已验证（真机日志对照）
- 监控引擎跑：`[BHSpy] v13x stalk cycle start n=… gap=…`，`stalk uidHash=… nm=… ev=… pos=… src=…`。
- 位置根因实锤：资料返回 `UserInformation`，无 latitude/longitude；有 `_location`(距离串/地名)、`_ip_location`。
- 后台访客：`spy ingest src=bg +N` 持续累积，不点进来访页也涨。
- 面板：badge 动态「监控中/未开启」，无「（占位）」。

## 边界/待观察
- 位置粒度=资料 `_location`（距离串 km 或地名）+ IP 位置；同城微调可能分不出（资料无坐标，属宿主限制）。
- 后台访客拉 page0+page1；更久历史需进来访页全量。

## 改动文件
- `BHSpyWatch.m`（唯一功能改动）。其余核心/定版文件未动。
