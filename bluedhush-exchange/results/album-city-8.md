# 076ALBUMCITY8 结果：深挖对照先行（build 076ALBUMCITY8）

## §0 基线与铁律执行

| 项 | 值 |
|---|---|
| 任务书基线 | EXP7 后 HEAD（`8dc3134` build log）✓ 一致 |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561` |
| 铁律① | `installed=0` 不许交付 → 本轮所有钩子都改成 objc_meta 原文编码，并逐个核验 |
| 铁律② | 编码查 objc_meta 抄，不猜 Q/q → 见 §1 的 `v24@0:8q16` |

---

## §1 对照节：照片索引/翻页（本轮真因，已修）

### 真机日志（8feb874c）
`pif.setCurrentIndex sim_match=0 installed=0` —— EXP7 的索引钩**根本没装上**。

### objc_meta 原文（`tables/objc_meta-7.50.3.txt`）
```
46592:BDPhotoBrowserController collectionView:cellForItemAtIndexPath: @32@0:8@16@24
46655:BDPhotoBrowserController currentIndex q16@0:8
46656:BDPhotoBrowserController setCurrentIndex: v24@0:8q16      ← 关键
```

### 根因
| 项 | 值 |
|---|---|
| 宿主真实编码 | `v24@0:8q16` |
| 归一化（去数字/空格） | **`v@:q`** |
| EXP7 写的 expect | **`v@:Q`** ← `q`（signed long）写成 `Q`（unsigned long），永远不匹配 |

### 修法
- expect 改 `v@:q`，替换函数签名同步改 `long idx`，日志 `%ld`。
- 关联实据（EXP7 已查）：`didSelectItemAtIndexPath:` 索引传递正确（x2=row）；
  工厂 `photoBrowserWithDataArr:…index:…`（`@68@0:8@16q24@32q40B48@52@60`）的 index 在 **q40**，
  但调用点寄存器分配在 objdump 里失真，**不改寄存器**，仍在数据源层对齐（首个 cell 出现时 `scrollToItemAtIndexPath:`）。
- 日志：`setCurrentIndex idx=…`、`align want=… count=…`、`align skipped …`

---

## §2 对照节：水印合成点（本轮新证据，已改）

### 静态实据（本轮逐条反汇编）
| 查什么 | 结果 |
|---|---|
| `bd_imageWithWaterImage…` 的调用方（全 `__text` 扫 selref） | **只有 1 处：`0x10162c0b8`** |
| 该调用点所属函数 | 起始 `0x10162b57c`，落在 `_TtC5Blued21BDVirtualSnapShotView -layoutSubviews` 区间（闪照快照类） |
| `setWaterMarkText:` 的调用方 | **只有 1 处：`0x105655c50`（0x1056xxxx = 腾讯播放器 SDK 段）**，不在 Blued 业务代码里 |
| `waterMarkText` 在二进制里的字符串引用 | 共 4 处 |
| 照片保存路径 `BDPhotoBrowserBasicCell -p_savePhoto`（0x10040c768）反汇编 | `targetVC`（= `BDPhotoBrowserController`）→ **`-waterMarkText`** → `-bd_isValid` → 合成水印 → `UIImageWriteToSavedPhotosAlbum` |

### 结论（这就是"三闸门放开还带水印"的原因）
保存的图之所以带 `BLUED \| ID`，是因为**控制器上的 `waterMarkText` 本身就有值**，
`p_savePhoto` 会拿它去合成。三闸门只管"能不能保存"，管不到这一段。

### 修法（EXP8 新增）
钩 `BDPhotoBrowserController -waterMarkText`（编码按 objc_meta 原文 **`@16@0:8`**），
门控 `BHSwitch_save_no_watermark` 开时**恒返 nil** → `bd_isValid` 不成立 → 不合成水印。
日志：`watermark tag=… waterMarkText nil n=… orig=(has)/(nil)`
（三闸门保留不动，双保险。）

---

## §3 对照节：截图（锚点不变，核验编码）

| 项 | 值 |
|---|---|
| 锚点 | `BDSecurityView -secure_updateSecure:`（Arue 指定） |
| objc_meta / 实读编码 | `v20@0:8B16` → 归一化 `v@:B` |
| 关联 | `secure_addSubview:` `v24@0:8@16` → `v@:@`；`mHackView` `@16@0:8` |
| 本轮 | 编码未变、安装行不变，只同步 tag |

---

## §4 对照节：同城启动时机（本轮加早，未验证）

### 已有实据（EXP4 反汇编）
`BDNearbyBViewController -p_initData`（0x10001ec38）：
```
setLocalIndexTab:(副本) → 读 ABTest_SameCityMoveToDiscoveryExperiment → cbz 跳过
                        → p_removeSameCityFromLocalIndexTab   ← 宿主自己的调用点
```

### EXP7 真机仍闪 → 推论
入口视图在 `p_initData` **之前**就建好了（`p_initData` 只改模型数组，已经在屏上的 tab 不会消失）。

### 本轮修法（三重时机，全部 objc_meta 原文编码）
| 钩点 | 编码 | 时机 |
|---|---|---|
| `BDNearbyBViewController -viewDidLoad` | `v@:` | **最早**（视图加载前） |
| `BDNearbyBViewController -p_initUI` | `v@:` | 建 UI 时 |
| `BDNearbyBViewController -p_initData` | `v@:` | 原有的（保留） |

三处都在 orig 之后调一次 `p_removeSameCityFromLocalIndexTab`。
日志：`early-remove@viewDidLoad` / `early-remove@p_initUI` / `initData early-remove`。

**未验证**：静态无法确定 tab 视图到底在哪一步挂上；真机日志出现 `early-remove@viewDidLoad n=1` 且**仍闪**，
才说明 tab 视图比 viewDidLoad 更早（在 init/awakeFromNib 里），下一轮再往前挪。

---

## §5 角标（EXP7 已去底色，本轮不变）

`backgroundColor = clearColor` + 蓝字 + 「隐私相册 🔓」；位置与判定不变。

---

## §6 磁盘清理

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,107 MB | ≈ 27.7% |
| 清理后 | 5,101 MB | ≈ 27.6% |

## §7 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 634,760 B | `fbbccbdb4766c599a2476aefb2b9323fd26aa40a25c6d974bea9229126c78258` |
| BluedHush.dylib | 433,172 B | `8f4d320cec7978db9e48c8fc7ee9681c0f9327fe6fae311ca4e7861df74886ad` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

arm64 单（cpu=0x0100000C）；deb `com.aitu.bluedhush` 1.0.0-1 iphoneos-arm64；内嵌与单发 SHA 一致。

## §8 tag / 代码点计数

| 字面量 | 次数 |
|---|---|
| `076ALBUMCITY8` | 36 |
| `076ALBUMCITY7` / `076ALBUMCITY6` | 0 / 0 |
| `074W109EXP12` | 10（白块原样） |
| **`v@:q`** | 1（正确的 setCurrentIndex 编码） |
| `v@:Q` | **0**（错误的已删净） |
| `save.waterMarkText(nil)` | 1 |
| `early-remove@` | 1 |

## §9 真机清单 + 判据

1. 覆盖安装
2. **索引**：点第 3 张 → 应显示第 3 张，可左右翻
   - 判据：`install pif.setCurrentIndex expected=v@:q actual=… sim_match=1 installed=1`
   - 若仍 `sim_match=0`，日志里的 actual 就是宿主真实编码，照它改
3. **水印**：保存 → 无 `BLUED | ID`
   - 判据：`install save.waterMarkText(nil) … installed=1` + `watermark … waterMarkText nil n=… orig=(has)`
   - 若 `orig=(nil)` 说明宿主本来就没给水印文字 → 水印另有来源，看 §2 表再排查
4. **同城**：冷启动不闪
   - 判据：`early-remove@viewDidLoad n=1`；**仍闪** = 时机还要更早
5. **截图**：不黑屏，`updateSecure blocked n=…` 有计数
6. 导出 `BHOverlay.log`

## §10 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `8d49f1b`（分支 `albumcity8`） |
| Ai-TuTu main 合并 | `a51f058a46e6cd6400e2deb48934fb90760532a9` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §11 逐项状态

| 项 | 本轮 |
|---|---|
| ① 索引/翻页 | **编码修正 `v@:q`**（EXP7 装不上），数据源对齐逻辑保留 |
| ② 水印 | **新增 `waterMarkText` 恒 nil**（找到真因：保存读控制器上的水印文字），三闸门保留 |
| ③ 角标 | EXP7 已去底色，不变 |
| ④ 同城启动 | **新增 viewDidLoad / p_initUI 两个更早时机**，未验证 |
| ⑤ 截图 | 编码 `v@:B` 已核，不变 |