# RELAY_ARCHITECTURE —— 探他转流链路（2026-11-30）

## 一、一张图

```
┌─────────────── Andarium Android VM ───────────────┐
│ 探他 App（改包，带 TANTA-RESP 探针）                │
│   进房 → 服务端下发 RTMP pull（auth_key 60s）       │
│        ↓ logcat                                     │
│ Termux: watch3.sh                                   │
│   ├─ 每 4s 扫 logcat 里的 rtmp://                   │
│   ├─ POST /pull?s=<liveuid>  →  沙盒                │
│   └─ 每 4s GET /cmd（可选，未启用点按）             │
└─────────────────────────────────────────────────────┘
                     ↓ HTTPS
┌──────────────────── Altare 沙盒（新加坡）──────────┐
│ relay.py  :8000                                     │
│   GET  /rooms.json   → 在播房间（30s 内有切片）      │
│   GET  /rooms.txt    → 同上，纯文本兜底              │
│   POST /pull?s=slot  → 起 hls2.sh（ffmpeg）         │
│   POST /upload       → 收文件                       │
│   GET/POST /cmd      → 指令队列（点按/切换）         │
│ ffmpeg ×N（上限 4）→ /var/www/hls/<slot>/live.m3u8  │
│ cloudflared quick tunnel → 公网 HTTPS               │
└─────────────────────────────────────────────────────┘
                     ↓
        Rex 模块（GitHub: rex/tanta-v1.3.js）
        loadList → /rooms.json；loadResource → 该 slot 的 m3u8
```

## 二、关键实测结论

| 结论 | 证据 |
|---|---|
| `pull` 由 `Live.enterRoomNew` 下发 | TANTA-RESP 明文 `"pull": "rtmp://pull.rovwtn.cn/live/…auth_key=…"` |
| HLS/FLV 不可用 | 同一 key 请求 `.m3u8`/`.flv` 一律 403（key 按路径签名） |
| **auth_key 只在建连时校验** | ffmpeg 起播后 key 过期仍连续播放 1 分钟以上 |
| **不绑来源 IP** | 沙盒（新加坡）用手机侧 key 成功拉流 |
| 只能靠免费时段取流 | 20:00–01:00 锁内 `enterRoomNew` 返回 40018，无 pull |

## 三、并发与回收

- 中继上限 `MAX_SLOTS = 4`，第 5 路进入时杀掉最旧目录与其 ffmpeg；
- `cleanup.sh` 每 30 秒巡检，超过 4 个目录按 mtime 清理；
- 每路约 1.2MB / 4 秒 ≈ 1MB/s，4 路 ≈ 4MB/s，磁盘约 14GB/小时（可随时停）。

## 四、已知限制

1. 列表只包含"已经被点过、正在转"的房间 —— 未实现主动进房；
2. 隧道地址随 cloudflared 重启变化；
3. 房间标题/封面/在线数尚未接入（数据在 `getClassLiveCursor` 明文里，待 P3）；
4. `pm`/`am`/`input`/`wm` 在 Magisk 域全部 `Failed transaction`，只有 `sendevent`、`screencap`（受 FLAG_SECURE 限制）可用。

## 五、下一步

- **P1**：改包加无头调用（`Le32;->s(liveuid, stream, cb)`，public static），实现"点哪间播哪间"；
- **P2**：命名隧道/ngrok 固定域名 + 看门狗；
- **P3**：房间元数据（标题/封面/在线数）；
- **P4**：全量房间列表（依赖 P1）。