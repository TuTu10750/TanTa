# 076ALBUMCITY92 — bare 回包解析修复（模型对象非字典）+ 停止重试雪崩

- 基线 EXP91 `470cc89e`；分支 `albumcity92` 头 `4c8e328d83582f0900a0a8a9653d51c0a940b670`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 893,126 B `31bbf621…`；dylib 1,057,248 B `2e60ffcb…`；plist 76 B
- Tag 076ALBUMCITY92。

## EXP91 实机日志证据（只读）

插件沙盒最新：`/var/minis/mounts/55A21C0F-2E50-43A8-B967-18913264A20A/BHOverlay-20261218-220128.log`

- `probe bare ok uidLen=9 dist=-1.000`：bare 请求成功，但按 uid 没取到 distance → **解析器只认 NSDictionary，回包实际是模型对象/数组**
- `probe list ok uidLen=9 dist=9.530` 每次都 9.530 不变：`gUserDist` 是旧列表值，bare 请求不更新 UI cell，列表距离恒定
- 22:01:10–22:01:26 之间大量 `solve start`/`solve retry attempt=2`：重试递归没有令牌，多次解算并发雪崩（所以一直“未收敛/请重试”）

## EXP92 修复

1. `bh_track_uid_distance` 增加 **NSObject 模型分支**：对回包数组/对象用 KVC 读 `target_uid/uid/user_id`，匹配后读 `distance/dist`（不再只认字典）。
2. bare 成功首次打 `probe bare resp <类名/键/数组长度>`，下轮可直接看回包结构。
3. 解算加 **token 守卫**：每次 `bh_track_run` 递增 `gTrackToken`，旧回调/旧重试一律丢弃；重试只允许 1 次，杜绝并发雪崩。
4. 其余保持：不刷 UI（无网络报错源）、定位到此写虚拟位置+主页/列表刷新。

## 未验证/判据

- 装 EXP92 后看：
  1. `probe bare resp …` 打印的回包类型（数组还是对象、键名）。
  2. `probe bare ok dist=0.xxxx` 是否非 0 且随位置变化。
  3. `solve start` 每次点击只出现一组（不再一秒多条）。
  4. 首次是否直接收敛；定位到此主页距离是否变化。
- 若 dist 仍 -1：把 `probe bare resp` 那一行发我（类名/键名），我按真实字段名改，不猜。