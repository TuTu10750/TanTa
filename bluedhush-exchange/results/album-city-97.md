# 076ALBUMCITY97 — 照抄原版探针：raw `GET /users?sort_by=nearby&lat&lon&limit=1`

- 基线 EXP96 `58400b31`；分支 `albumcity97` 头 `ed6378dd93a2cd89a69e08497eccefd3e80a70d0`
- 编译 EXIT=0；三件套 deb 893,252 B / dylib 1,057,816 B / plist 76 B
- Tag 076ALBUMCITY97。

## 原版字符串（OriginalHush.dylib，硬证据）

- `%@/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=1`（CFString 0x252e58，引用 0xbef54 / 0xc6060）
- `%@/users/%@/basic`（CFString 0x253ed8，引用 0xc93d4；探针函数 0xc926c）
- `%@/users/roam` + `DELETE`（退出漫游）
- 探针日志 CFString `[Track] probe(%.5f,%.5f) dist=%.4f km%s`（0x2540b8，引用 0xc7af0）

## 本轮照抄实现

1. 在 `BHTarget` 挂钩 `NSURLSession -dataTaskWithRequest:completionHandler:`，捕获宿主发往 `irisgw.cn` 的 `/users` 请求头（内存保存，日志 `v97 capture headers n=`）。
2. 探针首选 **原版 URL**：`https://social.irisgw.cn/users?sort_by=nearby&latitude=%.8f&longitude=%.8f&limit=1`，用捕获到的宿主头（Authorization/UA/Channel/__uid 等）原样发出；解析回包 distance，日志 `probe raw code= len= dist=`。
3. 没有捕获头时才回退 `getUserBasicWithUID` 等方法。
4. 保持 EXP95/96：成功自动落位 0 距离；失败还原原虚拟位置，不再漂。

## 判据

- `v97 capture headers n=…`：说明宿主头已捕获。
- `probe raw code=200 len=… dist=0.xxxx`：距离非 0 且随探针变。
- 收敛后 `solve auto-apply target`；失败 `solve restore origin`。

如果 `probe raw` code 非 200 或 dist 为 -1：发我该行（code/len），下一步按原版 `HushTrackHTTP` 的 header 更新方式（读取/写入 `hush_track_headers`）继续对齐。