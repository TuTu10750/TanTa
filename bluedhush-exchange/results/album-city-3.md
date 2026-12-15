# 076ALBUMCITY3 结果：角标读原始锁 + 去水印 hook 装上（build 076ALBUMCITY3）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | 076ALBUMCITY2 合并后 HEAD（`9a0770f4` 之后） |
| 执行时 origin/main | `2ce8935`（build log，父 = `9a0770f4b8b4904f2c228976f8f37abcc7494795`）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 已成功项 | 同城去除（真机确认）、隐私相册解锁、白块 EXP12 —— 全部未动 |

---

## §1 角标判定修正（EXP2 的根因找到了）

### EXP2 为什么 locked=0
EXP2 的角标调的是 `privacy_photos_has_locked` **getter**，而那个 getter 已经被我们自己的 hook 改写过（EXP3 之前是恒 1，EXP2/EXP1 阶段是恒 0 链），所以读到的是"我们改后的值"，不是宿主原始锁状态 → `locked=0` 全程。

### 本轮做法
1. 在 `BHCityAlbum.m` 的 `updatePrivateAlbum…` hook 里，**在改写参数之前**先把宿主原始 `islock` 存起来：
   ```objc
   BHAlbumBadgeRecordRawLock(tail, islock, isAccessOpen, picNums);   // islock 是宿主原值
   if (gOrigAlbum) gOrigAlbum(..., 1, 0, picNums);                   // 之后才改写
   ```
2. 角标只看这个缓存（`BHAlbumBadgeRawLocked()` → `rawIslock > 0`），**不再调任何 getter**。
3. 显示逻辑不变：有锁 → 照片行下方蓝底「隐私相册 🔓」标签；无锁 → 隐藏；开关关 → 一律隐藏。
4. 日志：`badge tag=076ALBUMCITY3 n=… rawLock=<原始值> locked=0/1 album=<模型类名>`
   —— **rawLock 就是宿主给的原始 islock**，这次能直接看出宿主到底是 1 还是 0。

## §2 去水印 hook 装上（编码写错了）

### EXP2 为什么 installed=0
| 项 | 值 |
|---|---|
| 宿主真实签名（`__objc_data` 方法表实读） | `@48@0:8@16@24Q32d40` |
| 归一化（去掉数字/空格） | `@:@@Qd` |
| EXP2 写的 expect | `@@:@@Qd` ← **多了一个 `@`，永远不匹配** |

### 本轮做法
1. expect 改对：`@:@@Qd`。
2. `ABInstallClassMethod` 加了 **两行 probe 日志**：`classmethod=1/0 enc=… norm=… expectNorm=… sim=1/0`，以及找不到时退回 **实例方法** 再试一次（`instanceMethod=… sim=…`）。
   → 真机上 `install=?` 不再靠猜，日志直接告诉你宿主怎么声明的。
3. 装上后门控开 → 直接返回原图；每次调用打 `watermark tag=076ALBUMCITY3 n=… bypass text=… pos=… ratio=…`（**不限次数**，方便确认覆盖范围）。
4. 覆盖范围仍是 §EXP2 静态核实过的全部水印合成路径（`BDPhotoBrowserBasicCell p_savePhoto` / `BDVirtualSnapShotView layoutSubviews`，其余保存路径本身不合成水印）。

## §3 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,103 MB | ≈ 27.7% |
| 清理后 | 5,096 MB | ≈ 27.6% |

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 632,918 B | `bbd2431488590ac3e909700ed97cce5a8037d0cda088b1f3b74664cf71c159f3` |
| BluedHush.dylib | 416,460 B | `f00da5e3fc7b1239143c7d0737b3b4f0d4dcf07fd601c6237a0366478c805e04` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §5 tag / 代码点计数（dylib 内）

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY3` | 22 |
| `076ALBUMCITY2` | **0** |
| `074W109EXP12` | 10（白块日志原样） |
| `BHAlbumBadgeRecordRawLock` | 1（跨文件引用） |
| `rawLock=` | 1（角标日志） |
| `watermark tag=076ALBUMCITY3` | 1 |
| `probe %@` | 16（签名 probe 日志，ASCII 串） |
| `@:@@Qd` | 1（正确的 expect 归一化串） |
| `install %@ (instance)` | 1（类方法找不到时退回实例方法） |

## §6 编译踩坑

1. 中文日志/文案仍被 clang 存成 UTF-16，校验时必须同时搜 UTF-16LE（本轮 `隐私相册` 就是 UTF-16 1 处）。
2. 新增的跨文件函数 `BHAlbumBadgeRecordRawLock` 在 `BHCityAlbum.m` 里补了前向声明，否则 `-Werror=implicit-function-declaration`。

## §7 真机清单

1. 覆盖安装 `BluedHush.deb`
2. **角标**：进别人主页 → 照片行下方应有蓝底「隐私相册 🔓」；无锁主页不显示；关「隐私」球 → 消失
3. **去水印**：主页照片 / 动态 / 聊天 / 相册浏览器分别长按保存 → 存的图都没有 `BLUED | ID` 水印
4. 同城仍去除（入口没了、左滑进不去）
5. 白块、隐私相册解锁不回退
6. 导出 `Documents/BHOverlay.log`

**日志判读（这次不用猜）**

| 日志行 | 含义 / 下一步 |
|---|---|
| `probe save.watermark.strip classmethod=1 enc=@48@0:8@16@24Q32d40 norm=@:@@Qd expectNorm=@:@@Qd sim=1` | 签名匹配了，紧接着应该有 `install … installed=1` |
| `probe … classmethod=0 / instanceMethod=1 sim=1` + `install (instance)` | 宿主声明成实例方法，退回实例方法已装上 |
| `probe … classmethod=0 / instanceMethod=0` | **宿主根本没有这个方法** → 需要换水印合成点（下一轮换锚，别在原方法上耗） |
| `watermark tag=… n=… bypass` 有出现 | 拦截生效；n 随每次保存递增 |
| `badge … rawLock=1 locked=1` | 宿主原始就是有锁，角标应显示 |
| `badge … rawLock=0 locked=0` | **宿主原始就是无锁** → 说明这台机子/这个主页根本没开锁相册，角标不显示是对的；要验角标得找一个真开了隐私相册的账号 |

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `195c3d1`（分支 `albumcity3`） |
| Ai-TuTu main 合并 | `0b368c92b7ba656e0a70f5fd5382c270790477bf` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- 角标依赖 `updatePrivateAlbum` 被调用过；若某主页不走这个方法（比如缓存命中直接渲染），角标不会出现（日志里没有 `badge` 行）。
- 去水印仍只覆盖"走 `bd_imageWithWaterImage…`"的路径；probe 行显示 `classmethod=0 / instanceMethod=0` 就说明得换锚点。
- 门控关时全部透传；本轮第一轮。