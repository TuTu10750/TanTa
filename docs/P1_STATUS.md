# P1（无头进房）现状：已通到"请求发出"，卡在 netshield 上游

## 一、已打通的部分

| 环节 | 证据 |
|---|---|
| 命令通道（沙盒 `/cmd` → Termux → App 文件） | `[watch8] 进房指令: room …` |
| Probe 读到指令 | `[TANTA-PROBE] dispatch <uid> <stream>` |
| 端口获取 | `[TANTA-PROBE] base=http://127.0.0.1:39449`（由 watcher 从 `/appapi` 请求日志中提取） |
| uid/token | `uid=2014468 token_len=32`（watcher 从 shared_prefs 读取后注入） |
| 构造并发出请求 | `[TANTA-PROBE] executed enterRoomNew via FuelRequest` |
| 签名 | 由 `FuelRequest` 自己算（含 timestamp、HMAC，"concatenatedValues---" 打印可见） |

## 二、卡点

```
netshield: handshake with proxy server 47.242.224.42:443 timeout
netshield: connect proxy server 47.242.224.42:443 failed. Operation Canceled
```

- 请求确实进了 netshield（本地端口），但 **netshield 向上游建连超时**；
- 同一时刻 App 自己发的请求（12:23:35）能拿到 `code=0`，说明上游整体可用；
- 两次不同上游 IP（`8.210.237.207`、`47.242.224.42`）都超时 —— 不是单节点问题。

## 三、可能原因（待验证）

1. netshield 的上游会话与 **App 启动时建立的会话**绑定，外部线程发起的新会话不被调度；
2. 请求缺少某些 header（`X-App-Version`/`X-App-Source` 之外，netshield 可能还看 `User-Agent`/`TE`）；
3. netshield 对"非主线程"请求走的是另一套路由（死链）。

## 四、下一步选项

| 选项 | 成本 | 说明 |
|---|---|---|
| A. 补 header 重试 | 低 | 对齐 App 的完整 header 集合再发一次 |
| B. 在主线程 Handler 里执行 | 低 | 用 `Looper.getMainLooper()` post |
| C. 改 Probe 为"定时器 + 由 UI 触发" | 中 | 用 App 自己的点击事件带动调用 |
| D. 放弃 P1，保留手动点房 | 0 | 现有链路已可用 |

## 五、当前结论

**P1 不是签名/参数问题**，而是 netshield 的会话路由问题。
在拿到新证据前，**手动点房 + 自动转流 + Rex 列表**是可用形态。
