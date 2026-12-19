# 076ALBUMCITY109 — 位置追踪近 1 分钟：fold 失败递归死循环；改 fold-first 一次后 argo

- 基线 EXP108 `7f27ec1d`；分支 `albumcity109` 头 `377d3ef1a1bc74c718b198b8083dd79c64673388`
- 编译 EXIT=0；deb 901,510 B / dylib 1,074,856 B / plist 76 B
- Tag 076ALBUMCITY109。

## 位置追踪 1 分钟没解的根因（日志实证）

`BHOverlay_4.log` 10:50:42–10:50:49：
```
solve start mode=0 uidLen=8 startDist=-1.00   ← 每 0.1s 一条，几十条
```
fold 未捕获 token 时，fold miss 回调无条件再调 `bh_track_run`，新 run 又先走 fold、又 miss、又递归 → 死循环，直到 token 抓到才转 argo。

## 速度差异（日志实证）

- 快速定位：`argo base 2.11km` → iter1 2.11 → iter2 1.2 → 第二次 run iter1 1.2 → iter2 0.01，共 2 次 run、8 秒
- 物理追踪同样 8–9 秒（3 轮 + 精修）
- 位置追踪被递归拖到 1 分钟

## EXP109 改动

1. **gNoFold 一次性标志**：fold miss 后置 YES，再进入只走 argo/距离探测，不再重入 fold。
2. **fold-raw 优先**：有 token 时先发原版 `/users/private/add_fold_chat → fold_list?is_info=1 → del_fold_chat`；命中即精确坐标（0.00，秒级）；miss 才 argo。
3. 每次 UI 开始解算重置 gNoFold，避免跨会话残留。

## 判据

- 位置/快速：不再出现连续 `solve start mode=0`；fold 命中则秒出，miss 则 argo 4–6 秒
- 物理：fold 命中直接 0.00；miss 则 argo 8–11 秒
- 定位后 `locate sync server target`，距离 0.00

如果 fold 命中：日志 `fold hit exact`，这是原版 0.00 的路径；如果仍是 argo，0.01 是服务端 10m 量化下限，要 0.00 只能靠 fold。