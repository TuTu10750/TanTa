# 076ALBUMCITY40 — 回滚式修复：恢复 EXP38 基线 + 删除 EXP39 门控/强制坐标

- 代码仓：`TuTu10750/Ai-TuTu`，基线 EXP38（`f50b975`），分支 `albumcity40` 最新 **`8004a18`**
- 编译：Altare `sg-sgp08.altare.global:32641`，Theos arm64 `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → **EXIT=0**
- 三件套（TanTa `builds/` 同名覆盖）：
  - `BluedHush.deb` 732,822 B，sha256 `25f418b286f8f845daa3f7c013bb72167014a2db353fda7a70d9c2b31a5f4b8d`
  - `BluedHush.dylib` 722,528 B，sha256 `fbb24af84c03160f03a72a305df5b2f9fc322d6c03a4c89115b8f041445a9440`
  - `BluedHush.plist` 76 B，sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- Tag：`076ALBUMCITY40`=4、`076ALBUMCITY39`=0。
- 清理（本轮实测）：**5156 → 5148 MB ≈ 27.9%**。

- 推送 commit（TanTa main）：
  - builds/BluedHush.deb `1d30412a11609466f27451197df47405d19357ec`
  - builds/BluedHush.dylib `26408e0887d65033001da4272d74dc42ad6ed3fb`
  - builds/BluedHush.plist `21b749f32e89024fdab30f7159a2e87071ca2983`
  - results/album-city-40.md 首次 `e77d8a241e9e122b999b7d3848c3c662b8c72ba7`（回填在其后）

## §1 回滚基线 + 逐项二分状态

| EXP39 新增项 | 处置 | 开关/证据 |
|---|---|---|
| A 参数构造强制坐标（改 selectedLat/SelectedLon） | **删除强制逻辑**，只保留 EXP38 的 builder 探针（只打 latMatch/lngMatch/hasTarget，不改入参） | `gLatAligned`/`forced=` 字符串已从 dylib 清零；builder 探针开关 `BHFindHookLocate` 默认 ON；**入口命中为 0 时不启用任何强制** |
| B 候选门控（prealign skip/clear） | **整段删除**，候选直接入队；不再有 `queue skip prealign` / `queue clear prealign` | 上一轮日志已证饿死 46 候选；本轮 dylib 无该字符串 |
| C 主页/来访探针+组开关 | 回滚到 EXP38 基线文件：主页/来访探针不在（EXP38 无）；`hooksw` 改为实际值对照 | 新日志 `v40 hooksw setUser=… list=… insert=… setList=… feed=… nearby=… like=… block=… actual=<8 个 orig 是否非空>`，解决 EXP39「开关 0 仍装钩」矛盾：以 actual 位为准 |

- 默认态等价 EXP38：list/insert/setList/feed 默认 OFF（刷新路径关），setUser/nearby/like/block ON；`setUser` 收集、success 才计数、重启续上（EXP38 基线行为）。
- `isValid` SIGABRT：EXP39 强制坐标代码已删除（本轮 dylib 无 `gLatAligned/forced`），NSNumber 当 `isValid` 对象的可能来源随之移除；但**ips 栈 offset 无法映射到具体函数（无符号），不写「已修复」**，真机刷新十次为验证点，崩了按 hooksw actual 位二分。

## §2 启动定位（未修复，只保留证据）

- 原版时序（15:18:09 让宿主按虚拟坐标重新定位并刷新；冷启动状态行 0.78s 生效）说明原版是**宿主坐标层**生效；本轮未动虚拟定位注入时序，只保留 EXP38 builder 探针（默认 ON，只读）。
- 真机 EXP39 日志 builder 零命中；本轮未新增宿主层触发代码，**启动仍可能真实定位**，不假装已修；需要按 §8 取日志/录屏继续定位。
- 队列顺序验证：EXP38 基线无由近到远排序，日志 `visit … done=n` 与收集顺序对应，可核对；本轮未新增排序。

## §4 面板

- 冻结自动点赞卡：`userInteractionEnabled=NO`、输入/单位禁用、单位强制「天」，日志 `v40 like card frozen=1 unit=day interaction=disabled`；计数 0、不弹。
- 其余面板保持 EXP36–38 布局（278×320、卡高 46、输入/单位/副文案分行、横卡与按钮间隔 10）；**逐卡核字/约束栈/开态细节仍未做**，不冒充完成。黄圆点未动。
- 特效代码保留（press/sweep/fan），日志在；真机可见性待验。

## §5 非回归

- 白块/悄悄看/虚拟定位面板/隐私相册/闪图等未改；只改 BHTarget（回滚到 EXP38 基线 + 冻结卡 + hooksw 实际值）+ build tag 字符串。
- 刷新不崩：默认组等价 EXP38；真机十次刷新为验证点。

## §8 需要 Arue 补充的证据（原样保留，逐项状态）

1. **EXP40 默认态主页录屏+同段日志**：点任意用户主页停留 3 秒短录屏，并导出同段 BHOverlay 日志（冷启动→刷新→开始→暂停→点主页→来访）。为什么——home load 探针 0 命中原因未判、主页/来访异常缺我们侧对照；怎么取——覆盖安装后照此操作发录屏+日志。
   - **状态：仍缺**（本轮未提供，主页/来访未修）。
2. **开关/SIGABRT 二分日志+ips**：逐项打开二分开关各刷新十次的日志；若再闪退发新 ips + 崩前操作一句话（刷新第几次/刚开哪项/是否运行中）。为什么——开关反转与 SIGABRT 与哪项新增相关只能二分判；怎么取——按结果文件说明逐项开，日志/ips 照旧发。
   - **状态：仍缺**（本轮无新日志/ips）。

以上之外暂不需要；候选两集合宿主命名 Arue 给不了，靠类表/探针我们侧定位。

## 已知未完成/未证实（不报全功能完成）

- 启动即定位未修（宿主坐标层未动）；builder 零命中链路未查清。
- 主页/来访：回滚后无探针、无修复；等 §8 录屏+日志。
- 面板逐卡核字、约束栈布局、开/关细节、跳过显示方式/每100/名单完整页未做。
- 自动点赞冻结（禁用交互，单位天）。
- 由近到远已按原版证据撤销，改为队列顺序日志验证；未实现日志序号对应表。 
- 崩溃根因未定位（isValid 栈无符号），只做了移除 EXP39 强制坐标以消除可能来源。