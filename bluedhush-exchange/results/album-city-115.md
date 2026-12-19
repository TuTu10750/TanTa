# 076ALBUMCITY115 — fold 三端点全部改回 social.irisgw.cn（原版反汇编证实）

- 基线 EXP114 `9021d53c`；分支 `albumcity115` 头 `6a191a8f1f8a4d91cb280438cf4d00dbe52f770a`
- 编译 EXIT=0；deb 901,642 B / dylib 1,074,856 B / plist 76 B
- Tag 076ALBUMCITY115。

## 反汇编证据（OriginalHush.dylib）

```
0xc2ad0 https://social.irisgw.cn   0xc2adc /users/private/fold_list?is_info=1   0xc2afc GET
0xc2f9c https://social.irisgw.cn   0xc2fa8 /users/private/add_fold_chat          0xc2fc8 POST
0xc3098 https://social.irisgw.cn   0xc30a0 /users/private/del_fold_chat          0xc30bc POST
```

三个端点全在 **social.irisgw.cn**，add/del 都是 **POST**，list 是 GET 且只带 `is_info=1`。
（之前用 argo host 所以 404/400；EXP113 偶发 200 是负载节点差异。）

## 精度事实

`BHOverlay_10.log`：
```
argo iter=3 r2=0.0100
argo fine step=0.004 r2=0.0100   ← 4 米偏移仍报 0.01 km
```
服务端 distance 最小非零值 = 0.01 km（10 米量化）。**argo 不可能出 0.00；只有 fold 精确坐标可以。**

## EXP115 改动

- add_fold_chat → `https://social.irisgw.cn/...` POST
- fold_list?is_info=1 → `https://social.irisgw.cn/...` GET（无额外参数）
- del_fold_chat → `https://social.irisgw.cn/...` POST
- 用捕获的宿主头（含 Authorization/__uid/x-bcsign 等）

## 判据

- `fold raw add code=200`
- `fold raw list code=200 lat=… lng=…`（非 -999）
- `fold raw del code=200`
- 结果卡 0.00，定位后 0.00

若 list 仍 400：发我 len；下一步按原版对 list 的 header（Referer/Cookie）核对。