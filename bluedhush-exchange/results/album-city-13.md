# results/album-city-13.md — 076ALBUMCITY13 虚拟定位（应用层）

- 执行时间：2026-12-15 23:28–23:45（CST）
- 基线：Ai-TuTu main `bf504ca`；分支 `albumcity13`
- 代码：`albumcity13` → main 合并 `7a45188`
- Tag：`076ALBUMCITY13`（dylib 内 3 处）
- 沙箱：`sg-sgp04.altare.global:25062`

---

## 0. 结论速览

| 项 | 结论 |
|---|---|
| 原版有没有这个功能 | **没有实际实现**：`HushLocation.m` 25 条 hook 全部 `replacement = NULL`（文件原话「替换函数待实现，安装时只登记不 hook」） |
| 原版怎么定层的 | 对照库 §K 裁决点 3：保持**应用层**，不采纳 FakeGPS 的系统层欺骗 |
| 本轮做法 | 只 hook Blued 自己的 `BDLocationService`（latitude / longitude / p_saveLocationWithLot:lat:），**完全不碰 CLLocation / CLLocationManager / MKUserLocation** |
| 独立功能球 | 面板新增「定位」球，开关「虚拟」默认开 |
| 设点方式 | 点「虚拟」→ 弹框输入纬度/经度（含「清除」） |

---

## 1. 证据锚点（先证据，后施工）

### 1.1 对照库：`reference/future-features-comparison.md` §K. 定位（FakeGPS / 定位欺骗）

| 小节 | 关键内容 |
|---|---|
| §K.1.2 | FakeGPS 7 个位点：3 条 `CLLocation`（coordinate / altitude / verticalAccuracy）+ 1 条 `CLLocationManager.startUpdatingLocation` + 1 条 `UIViewController.viewDidLoad` + 2 条 `class_addMethod`。坐标存 `NSUserDefaults` 的 `latitude` / `longitude` |
| §K.1.3 | 欺骗生效两条路：① 读侧改 `CLLocation.coordinate` ② 推侧在 `startUpdatingLocation` 里造 `CLLocation` 投给 delegate |
| §K.2.1 | FakeGPS 的地图 UI 是系统 `MKMapView` 全屏页（`MapViewController`），入口是**全局双击手势** |
| §K.2.4 | 原版 `HushClasses.h` 有 `HushLocationPickerController`（≈ MapViewController）、`HushLocationHistoryController`、`HushVLocPlainLocation`、`HushLocGestureTarget` —— **全是头文件声明 + `.m` TODO stub** |
| §K.3.1 | **原版 `HushLocation.m` 25 条 hook 全部 `replacement = NULL`**（只登记不 hook） |
| §K 开头「已有定论」 | 裁决点 3（GPT 2026-12-05 02:39）：BluedHush 051 保持**应用层**，不采纳 FakeGPS / Enhancer 的系统层欺骗；四条禁止：不因 key 相同就复制系统层 hook / 不改变定位 API 的全局返回 / 不把 WeChat 等例外条件带入 / 不纳入 FakeGPS 的 verticalAccuracy hook |

**→ 结论：原版 BluedHush 的「定位」是空壳，没有可抄的行为实现。只能按裁决点 3 自己走应用层。**

### 1.2 原版注册表：`reference/hooks_final.json`（619 条）func 754580 = HushLocation 模块

其中与宿主 7.50.3 对应、且属**应用层**的条目：

```json
{ "site": 754752, "class": "BDLocationService", "sel": "p_saveLocationWithLot:lat:", "imp": 756372, "orig": 2719104 }
{ "site": 754784, "class": "BDLocationService", "sel": "locationManager:didUpdateLocations:", "imp": 757296, "orig": 2719112 }
{ "site": 754816, "class": "BDLocationService", "sel": "p_reverseGeocodeLocation:", "imp": 757744, "orig": 2719120 }
{ "site": 754856, "class": "BDLocationService", "sel": "latitude",  "imp": 758284, "orig": 2719128 }
{ "site": 754888, "class": "BDLocationService", "sel": "longitude", "imp": 758452, "orig": 2719136 }
```

同批还有 `CLLocation` / `CLLocationManager` / `MKUserLocation` / `BDShadowPrivilegeController` 的条目 —— **这些属于 FakeGPS 式系统层，本轮按裁决点 3 全部不采纳**。

### 1.3 宿主 7.50.3 实测（`python3 /tmp/mdcls.py Blued BDLocationService`）

```
-[BDLocationService latitude]                     @16@0:8      imp=0x10199cf50   ← 返回 NSString，不是 double
-[BDLocationService longitude]                    @16@0:8      imp=0x10199cf40
-[BDLocationService p_saveLocationWithLot:lat:]   v32@0:8@16@24 imp=0x10199bb50
-[BDLocationService p_getCacheLatitude]           @16@0:8      imp=0x10199bcc8
-[BDLocationService p_getCacheLongitude]          @16@0:8      imp=0x10199bc48
-[BDLocationService locationManager:didUpdateLocations:] v32@0:8@16@24 imp=0x10199cbb8
```

`p_saveLocationWithLot:lat:` 反汇编（`/tmp/resolve_calls.py 0x10199bb50 0x10199bc48`）：

```
date → timeIntervalSince1970 → setOldLocationTime:
standardUserDefaults → setObject:forKey:   ×2
standardUserDefaults → synchronize
```

**→ 它就是宿主把当前定位写进 `NSUserDefaults` 的那个落点**，参数顺序 `(lot = 经度, lat = 纬度)`。
这三处（两个 getter + 一个 save）就是应用层能改的最小闭环。

---

## 2. 本轮实现

### 2.1 模块 `BHVirtualLocation.m`

| hook | 编码（抄 objc_meta 原文） | 行为 |
|---|---|---|
| `-latitude` | `@16@0:8` → `@:` | 门控满足时返回虚拟纬度字符串 |
| `-longitude` | `@16@0:8` → `@:` | 门控满足时返回虚拟经度字符串 |
| `-p_saveLocationWithLot:lat:` | `v32@0:8@16@24` → `v@:@@` | 门控满足时把入参换成虚拟值再走 orig → 宿主自己的缓存与后续上报都拿到假坐标 |

**门控**（两条同时满足才生效）：

1. 开关 `BHSwitch_virtual_location` 开着
2. **已设点**：坐标存在、`|lat| ≤ 90`、`|lng| ≤ 180`、且不是 `0,0`

第 2 条很重要：没设点时不生效，避免把定位改成 `0,0`（大西洋）导致附近页空白。

**坐标存储**：`NSUserDefaults` 的 `BHVLocLat` / `BHVLocLng`（用我们自己的 key，不和宿主冲突）。

**不碰的东西**（按裁决点 3 的禁止项，逐条核对）：

- ❌ 不 hook `CLLocation` / `CLLocationManager` / `MKUserLocation`
- ❌ 不 hook `CLLocation.verticalAccuracy`
- ❌ 不做进程名例外（WeChat 那套）
- ❌ 不改任何系统 API 的全局返回

**日志**：

```
[BHVLoc] install vloc.latitude expected=@: actual=@16@0:8 sim_match=1 installed=1 orig=0x…
[BHVLoc] install vloc.longitude … installed=1
[BHVLoc] install vloc.saveLocation … installed=1
[BHVLoc] target set lat=31.230400 lng=121.473700
[BHVLoc] lat=31.230400 lng=121.473700 n=1
```

### 2.2 面板入口（独立功能球）

`BHOverlay.m` 新增一个分类球 **「定位」**（icon `location.fill`），里面一项 **「虚拟」**：

- 关 → 开：先置开关，然后弹 `UIAlertController`「虚拟定位设点」，两个输入框（纬度 / 经度，预填当前值）
- 三个按钮：**取消 / 清除 / 确定**
- 确定时校验：`|lat| ≤ 90`、`|lng| ≤ 180`、不能是 `0,0`；不合法弹「坐标无效」并拒绝
- 「清除」→ 清掉已设坐标（开关仍开着，但门控不满足 → 回到真定位）

默认值：开关**默认开**（任务书要求），但没设点前不生效。

---

## 3. 校验

```
deb    649,404 B  sha256 d28d79abd817049d69710434b440167fce5c73159c0f2c9239a19e3fa650766b
dylib  483,772 B  sha256 9f3c76c0c72120b8ecf5ba06d456c8a468541d197211ba32fefcd2b9f05a7785
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：arm64 单架构
```

符号与文案（`strings -a` / UTF-16LE 直查）：

```
BHVLoc                        17
vloc.latitude                  1
vloc.longitude                 1
vloc.saveLocation              1
BHSwitch_virtual_location      1
"虚拟定位"（UTF-16LE）          2
"定位"                         3
"虚拟"                         3
"虚拟定位设点"（UTF-16LE）       1
"未设点"                        1
076ALBUMCITY13（tag）           3
```

安装行（真机首屏必查）：

```
[BHVLoc] install vloc.latitude … installed=1
[BHVLoc] install vloc.longitude … installed=1
[BHVLoc] install vloc.saveLocation … installed=1
[BHVLoc] install end tag=076ALBUMCITY13
```

任一条 `installed=0` → 该项不交付，`actual=` 会直接给出宿主真实编码。

---

## 4. 覆盖范围与边界（如实写明）

### 4.1 能做到的

- 宿主内部任何走 `BDLocationService.latitude/longitude` 的逻辑 → 拿到虚拟坐标
- 宿主把定位落缓存（`p_saveLocationWithLot:lat:`）→ 写入虚拟坐标
- 「附近」页刷新、按坐标发起的请求，只要走这两个 getter 就会用假坐标

### 4.2 做不到 / 未验证的

1. **直接读 `CLLocationManager` 或 `CLLocation` 的代码不会受影响** —— 这是按裁决点 3 有意不做的（不改系统层）。若真机上发现某处仍显示真位置，说明那条链路绕过了 `BDLocationService`，需要单独补锚点，**不能靠 hook 系统类硬来**。
2. **`locationManager:didUpdateLocations:` 本轮未 hook**。原版注册表有这一条，但把真实 `CLLocation` 替换成假的会牵扯 cell/地图刷新，风险高于收益；先看 getter+save 这个最小闭环真机能到什么程度，不够再补。
3. **地图选点 UI 未做**。原版 `HushLocationPickerController` 只有头文件（无实现），FakeGPS 的 `MapViewController` 是 700+ 行自绘页；本轮用「弹框输入经纬度」这个最轻的形态，功能等效、风险最低。
4. 设点后需要**触发一次定位刷新**（例如切到附近页下拉刷新）才会立即生效；宿主下次调用 `p_saveLocationWithLot:lat:` 或读 getter 时自动套用。

---

## 5. 四步验收（真机）

1. 悬浮球 → 「定位」球 → 点「虚拟」→ 输入 `31.2304 / 121.4737` → 确定
2. 日志出现 `[BHVLoc] target set lat=31.230400 lng=121.473700`，随后刷附近页出现 `[BHVLoc] lat=… lng=… n=…`
3. 附近页应显示按上海位置的人（不再是本地）
4. 再点一次「虚拟」关掉 → 刷新附近页 → 应回到真实位置

---

## 6. 铁律自查

- [x] 先查 `reference/` 对照库（§K 定位整节）+ 原版注册表（`hooks_final.json` func 754580）再施工
- [x] 锚点写进代码注释（§1.1/§1.2/§1.3 三段证据）
- [x] 原版空壳这件事如实写明（25 条 replacement 全 NULL），没有假装"照原版实现"
- [x] 遵守裁决点 3 的四条禁止：不碰系统层 / 不改全局 API / 不搬例外条件 / 不加 verticalAccuracy
- [x] 独立功能球 + 开关默认开（任务书要求）
- [x] `installed=0` 不交付，判据在 §3
- [x] 已通功能一行没动（水印/截图/角标/白块/滑动/画质/缓存）
- [x] 结果立即推

---

## 7. 沙箱清理

| 时点 | `df -h /` |
|---|---|
| 开工（23:28） | `876G 769G 82G 91%` |
| 收尾（23:45） | `876G 769G 81G 91%` |

`df` 是宿主整机盘，不是 16 GiB 配额（2026-12-14 已确认）。

`/root` 可清候选（**一个都没删，等 Arue 点头**）：`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M，合计约 1.3 GB。

---

## 8. 交付路径

```
/root/Ai-TuTu/projects/bluedhush/rootless/com.aitu.bluedhush_1.0.0-1_iphoneos-arm64.deb
/root/Ai-TuTu/projects/bluedhush/.theos/obj/BluedHush.dylib
/root/Ai-TuTu/projects/bluedhush/BluedHush.plist
```

TanTa 已推：`builds/BluedHush.{deb,dylib,plist}`（deb `42dd0af0…`、dylib `3ec8adba…`）

---

## 9. 本轮踩的编译坑（记下来）

1. **`.m` 模块导出给 `.mm` 用，必须 `extern "C"`**：
   `Tweak.xm` 编成 Objective-C++，调用 `BHVirtualLocationInstall()` 时期望 C++ mangled 名
   （`__Z24BHVirtualLocationInstallv`），而 `.m` 里定义的是 C 符号 → `undefined symbol`。
   修法：头文件里 `#ifdef __cplusplus extern "C" { ... } #endif`。

2. **`@available(iOS 13.0, *)` 在本工具链下会引入 `___isPlatformVersionAtLeast` 未定义符号**。
   改用 `[UIApplication sharedApplication].windows` 遍历找 keyWindow，绕开可用性宏。

3. `BHPanel` 没有通用的 `topMostVC`，自绘面板要自己写一个
   （`vlocTopVC`：keyWindow 根 + 一路 `presentedViewController`）。