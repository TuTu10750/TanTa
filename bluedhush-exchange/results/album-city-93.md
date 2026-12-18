# 076ALBUMCITY93 — 距离步长按真实距离缩放（2km 上限是失败根因）+ 三圆候选修正

- 基线 EXP92 `4c8e328d`；分支 `albumcity93` 头 `5c18fcf7eaa3cc6e27fe47bf0991a726a8b5d6d5`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 893,420 B `ee0d0539…`；dylib 1,057,256 B `0acc9f7e…`；plist 76 B
- Tag 076ALBUMCITY93。

## 实机日志证据（EXP91，只读）

`/var/minis/mounts/62312A43-964F-4BCF-9582-622A098DB887/BHOverlay-20261218-221444.log`

- `target set lat=30.801446 lng=121.703641` → 后面每 1–2 秒一次 `target set … lng=121.724618 / 121.745595`：只有经度在变，纬度不变（东向探针），说明探针确实在移动虚拟位置。
- `probe list ok uidLen=9 dist=17.760 → 19.130 → 20.600 → 22.150 → 23.770…`：**列表距离随虚拟位置变化**，证明列表模型是活数据，不是死缓存。
- `solve est lat=30.602099 lng=121.777060 a=1.000 h=22.127`：残余半径 20 公里级，但东向偏移只用了 1.0 km（代码 `dkm=MAX(0.2,MIN(2.0,r0*0.8))` 的 2km 上限）→ 三圆几乎共线，h 算出 22 km，必然不收敛。
- `probe bare ok dist=-1.000`：bare 回包仍未取到 uid 距离（模型解析问题，EXP92 已修但未装）。

## EXP93 修复

1. **探针步长按真实距离缩放**：`dkm = max(0.2, min(2000, r0*0.8))`，去掉 2 km 上限；精修步长 `d2 = max(0.05, min(500, r4*0.6))`。
2. **三圆候选修正**：不再用“纬度差”粗暴比较，改为对南北两个候选点分别算预测距离，与实测 `r_n/r_s` 求误差，取误差小者；日志 `cand pick N=… (e…) S=… (e…) -> lat`。
3. **探针顺序改为列表优先**：设虚拟位置 → 等 0.85s → 读列表模型距离（`probe list ok`）；拿不到才走 bare 请求（bare 解析 EXP92 已修），再回落 header/详情。
4. 保留 token 守卫（EXP92）：每次只解算一次，旧回调丢弃，重试 1 次。

## 未验证/判据

- 装 EXP93 后看：
  1. `probe list ok dist=` 是否稳定（应随探针小幅变化，不是恒定）。
  2. `cand pick` 的误差是否收敛到 <0.05 km；`solve success residual=` 是否出现。
  3. 首次不再长时间重试；点「定位到此」有坐标可用。
- 若仍不收敛：发我 `solve start` 之后 6 条 `probe list` 数值 + `cand pick` 一行，我按数值判断是步长还是公式，不再盲改。