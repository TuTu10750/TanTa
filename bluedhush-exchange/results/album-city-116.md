# 076ALBUMCITY116 — 头读取大小写不敏感 + 日志降噪（解决“取不到 token 卡重试”）

- 基线 EXP115 `6a191a8f`；分支 `albumcity116` 头 `d38e379ac339bcf94472fccdf6ecb55f42093aae`
- 编译 EXIT=0；deb 902,014 B / dylib 1,074,912 B / plist 76 B
- Tag 076ALBUMCITY116。

## 你日志里的两个异常

1. `v103 header Authorization len=566` **每秒数百条** → 日志把性能拖垮，解算自然慢到超时。
2. 之后完全没有 `fold raw add` / `route=argo`，只有 `probe list ok dist=4.840` 恒定 + 每 13 秒一次 `solve start`：
   - `bh_track_fold_raw` 第一行用 `hdrs[@"Authorization"]` 精确匹配；宿主实际键可能是 `authorization`/`Authorization` 不同大小写 → 取不到 → 静默 `cb(NO)`（连日志都没有）
   - 外层又不断重试

## EXP116 改动

1. 新增 `BHCapturedHeader(name)`：**大小写不敏感**取头，fold raw / argo 都改用它。
2. `v103 header` 日志降噪：前 3 条 + 每 300 条一次。
3. fold raw 无 token 时打 `fold raw no auth keys=N`，不再静默。
4. 其余（social 三端点、POST/GET、list 无参）保持。

## 判据

- 日志量正常（不再刷屏）
- `fold raw add code=200` → `fold raw list code=200 lat=…` → `del 200`
- 或 `route=argo` 正常运行
- 结果 0.00（fold）或 0.01（argo 下限）

若出现 `fold raw no auth keys=0`：说明捕获发生在宿主尚未发请求时，先进身边页下拉一次再点追踪。