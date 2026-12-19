# 076ALBUMCITY106 — 闪退根因 2：边枚举捕获头边写请求头导致可变字典枚举中修改

- 基线 EXP105 `9bcef318`；分支 `albumcity106` 头 `6de869b8e7d2c337c9a25efddf9ee1fcadcc9c8d`
- 编译 EXIT=0；deb 895,550 B / dylib 1,058,272 B / plist 76 B
- Tag 076ALBUMCITY106。

## 日志定位

`BHOverlay_1.log` 最后一行：
```
[BHTarget] v103 headers all n=2
```
之后立刻闪退，没有下一行。

调用链：
- `bh_argo_get` / fold raw 构造请求时
  `[hdrs enumerateKeysAndObjectsUsingBlock:^(...){ [r setValue:v forHTTPHeaderField:k]; }]`
- `hdrs` 就是 `gHTTPHeaders`（我们捕获头的可变字典）
- `setValue:` 被我们的钩子拦截 → 对 `gHTTPHeaders` 执行 `setObject:` → **枚举中修改同一字典** → 崩溃

## EXP106 修复

1. 遍历前先 `NSDictionary *hc = [hdrs copy];`，对副本枚举，写请求头只改 request，不再改捕获字典。
2. 两个头钩子改成 **void 返回**，与 `setValue:forHTTPHeaderField:` / `setAllHTTPHeaderFields:` 的真实签名一致（之前返回 id 属未定义行为）。
3. argo/fold 逻辑不变。

## 判据

- 启动不再在 `v103 headers all` 后崩
- `route=argo`
- `argo base r0=… km`
- `argo iter=… r2=…`
- `argo done ok=1 residual<0.05`

若仍崩：发我最后 20 行日志，按最后一行继续。