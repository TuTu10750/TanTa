# 076ALBUMCITY105 — 闪退根因：捕获头字典不可变，setObject 崩溃

- 基线 EXP104 `e7998460`；分支 `albumcity105` 头 `9bcef318e3619d04517e1cb49c8b6a93516576ea`
- 编译 EXIT=0；deb 895,674 B / dylib 1,058,272 B / plist 76 B
- Tag 076ALBUMCITY105。

## 闪退根因（代码级，不是猜）

EXP103 新增的 `NSMutableURLRequest setAllHTTPHeaderFields:` 钩子里：

```objc
gHTTPHeaders = [h copy];      // NSDictionary（不可变）
```

而 `setValue:forHTTPHeaderField:` 钩子里：

```objc
[(NSMutableDictionary *)gHTTPHeaders setObject:v forKey:field];  // 对不可变字典发 setObject → 崩溃
```

宿主在 `setAllHTTPHeaderFields` 之后还会继续 `setValue`（日志 Hook 列表里两个钩子都在），所以一进网络流程就崩；崩得太早，没来得及生成 ips。

## EXP105 修复

- `setAllHTTPHeaderFields` 改为 `gHTTPHeaders = [h mutableCopy];`
- `setValue` 里再兜底：如果不是 NSMutableDictionary，先 `mutableCopy` 再写
- 其余 argo/fold 逻辑不变（EXP104 的安卓移植）

## 判据

- 不再闪退
- `route=argo`
- `argo base r0=… km`
- `argo iter=1 step=… rN=… rE=… r2=…`
- `argo done ok=1 residual<0.05`

若还崩：装后先只开「物理追踪」点一次，把 BHOverlay 最后 30 行发我（看最后一条日志停在哪一步）。