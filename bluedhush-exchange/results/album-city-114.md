# 076ALBUMCITY114 — fold 解码：add 已 200，del 是 POST，list 不能带 target_uid

- 基线 EXP113 `f0ef7d03`；分支 `albumcity114` 头 `9021d53c3dd35fdd5561e8e09e91e541cb0630b5`
- 编译 EXIT=0；deb 901,640 B / dylib 1,074,856 B / plist 76 B
- Tag 076ALBUMCITY114。

## 日志进展（BHOverlay_8.log）

```
fold raw add code=200      ← add 已成功（argo host + POST + {"target_uid"}）
fold raw list code=400 len=2519 lat=-999
fold raw del code=404
```
add 成功后 list/del 仍失败，所以拿不到精确坐标。

## 原版方法串实证

从 OriginalHush.dylib 读 CFString：
- `0x245778` = **POST**（del_fold_chat 用的方法）
- `0x2544d8` = DELETE（那是 /users/roam 的）
- `0x24b838` = GET（basic）

即 **del_fold_chat 是 POST，不是 DELETE**；我们用了 DELETE → 404。
list 400 是因为我们额外加了 `target_uid` 参数；原版格式串就是 `fold_list?is_info=1`，不带其它参数。

## EXP114 改动

- `fold_list`：`https://argo.blued.cn/users/private/fold_list?is_info=1`（去掉 target_uid）
- `del_fold_chat`：方法 `POST`（同 body `{"target_uid"}`）
- add 仍 POST（已 200）

## 判据

- `fold raw add code=200`
- `fold raw list code=200`，`lat/lng` 不再是 -999
- `fold raw del code=200`
- 结果卡残余 0.00，定位后刷新 0.00

若 list 仍非 200：发我 code/len，下一步按原版 list 的 host/headers 再对（add 已证明 argo+token 可用）。