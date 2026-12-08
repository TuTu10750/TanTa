# task-074-datasource-remove-ads-rev10 · 修 F1/F2/M1/M2/M3 + 11 组只读探测

- task_id: 074 REV10 · build tag `074R10-20261208`
- 执行时间：2026-12-08 10:18–10:35 +0800
- 基线：Ai-TuTu `ad09ae15`（074 REV9）
- 编译：**沙箱 sg-sgp04**，`make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64`
- 源码提交：`Tweak.xm` `43fa282e` → `BHRemoveSweep.m` `728b3a52` → `BHRemoveDelegatePatch.m` `f35e6774` → `BHOverlay.m` `779561bd`（最新 `779561bd`）

---

## §1 十二条逐条回应（代码位置为真实行号，已逐项 grep 核对）

### 1.1 ✅ F1 修好：运行时数据层接线整段删除

- **做法**：`Tweak.xm` 里 `074R9 data-layer wiring` 整段（原 L916–1021）**物理删除**，含 `BHDataLayerInstall`、5 个 `bh_*` replacement、5 个只被它使用的 `orig_*`。Logos 版 Hook 4/7 未动。
- **验收**：grep 六个符号全仓 **0 处**：`bh_insertBigMap` / `bh_setAdmsArray` / `bh_setOriginUserAdsArray` / `bh_constructWithModel` / `bh_insertNewUerList` / `BHDataLayerInstall`（dylib 内 `bh_insertBigMap`、`BHDataLayerInstall` 均 0 处）。
- **Logos 版门控 key（代码实测）**：Hook 4 门控 `BHKeyNoNearbyAd`（`no_nearby_ad`）、Hook 7 门控 `BHKeyNoNearbyListAd`（`no_nearby_list_ad`），两处 `BHSwitchEnabled` 检查都在（`Tweak.xm` L315–352 / L437–460 区间，`grep -c BHSwitchEnabled` = 31 处不变）。
- **回归口径**：只关 `no_nearby_ad` → 身边广告恢复；只关 `no_nearby_list_ad` → 列表广告恢复（真机待测）。

### 1.2 ✅ F2 修好：kick 两个调用点都加了双条件门

- **做法**：`BHRemoveSweep.m` 两处调用点各加 `BHSwitchEnabled(BHKeyNoDatingBanner) && BHChatHeaderContentEmpty()` 双条件：
  - `inspectSubtree:` 内 **L292**
  - `walk:` 内 **L348**
- 判据复用 REV9 的 `BHChatHeaderContentEmpty()`（`BHRemoveDelegatePatch.m:206`，本轮把它的 `static` 去掉以跨文件调用，声明加在 `BHRemoveSweep.m:23`）。
- 三分支：开关关 → 不调 kick；开关开+内容未清 → 不调 kick；开关开+内容全清 → 调 kick。
- **验收**：只关 `no_dating_banner` 重进页面 header 恢复（真机待测）；开关开+内容全清归零；开关开+内容未清不归零。

### 1.3 ⚠️ M1：P-B 探测已加，实现待存在性结果（本轮按任务书“先探后实现”）

- **P-B 探测（只读）**：`BHRemoveSweep.m:455` `BHProbeMineHeaderM2()`，安装后 9 秒跑一次，记 5 个方法存在性 + `+vipCardHeight` 返回值基线：
  - `+vipCardHeight`（类）/ `-vipCardHeight`（实例）/ `-updateVipCardHidden:` / `-updateVipCard` / `-layoutSubviews`
  - 日志格式 `[BHRemove] P-B: BDMineHeaderView3 exists` / `P-B: +vipCardHeight exists|absent` / `P-B: +vipCardHeight baseline=%.1f`
- **存在性三档**：**未探**（需真机日志回传）。任务书要求“存在则实现、不存在则写不做”，本轮**没有真机日志前不写实现**，避免又一轮假修。
- `BHSweepFixMineHeader`（`BHRemoveSweep.m:119`）保留不动（兜底校验 + 日志）。
- **未完成原因**：M-2 的 5 个方法在 7.50.3 是否存在只能靠真机日志确认；任务书 §1.3 明令“先探后实现”，本轮只做探测。

### 1.4 ⚠️ M2：P-C 探测已加，实现待 VC2/VC3 存在性结果

- **P-C 探测（只读）**：`BHRemoveSweep.m:491` `BHProbeMineVC()`，安装后 9.5 秒跑一次，记 `BDMineViewController2` / `BDMineViewController3` 的 `sizeForItem` / `numberOfItems` / `cellForItem` 三件套存在性。
- **存在性三档**：**未探**（需真机日志）。VC3 活着已由 REV8 日志证实，VC2 是否在用未证实。
- **reloadData 例外条款**：本轮**未写**任何 reloadData（dylib 内 `reloadData` 计数 **0**）。M-3 实现要等 P-C 结果确认走 VC2 还是 VC3 后再写，届时按任务书条件（异步 + 一次性标志 + 只在命中隐藏类后）落一处。
- **未完成原因**：同 §1.3，先探后实现；且任务书明令不许写“目标项返回 CGSizeZero”，实现必须按 F 轴“高度减缓存值”写，需要先拿到 VC2/VC3 实际存活情况。

### 1.5 ✅ M3 修好：第三处 `BDPagView @382,2.5` 探头改触发 + 读 PAG 资源名

- **做法**：`BHRemoveSweep.m:241` 的探测从“安装后 8 秒一次性”改为**每 2 秒重试、命中即停**（最多 30 次），命中时读 PAG 资源名（`PAGView` 子视图的 `filePath` / `pagFile` KVC），日志 `probe BDPagView@382,2.5: super=… super2=… hidden=… size=… res=…`。
- **判定**：**未定**（需真机日志 `res=` 值）。dump 234110 L343 已证它在 `NewKeyBoard` 的 `HPGrowingTextView` 内、`hidden=0`，视频输入框右端 0 个粉色像素——倾向“不是爱心”，但资源名要真机确认后才下结论，本轮不写“已处理”。
- 未改隐藏逻辑（没查清不藏）。

### 1.6 ⚠️ P-A 探测已加（只采数据，不写过滤）

- `BHRemoveSweep.m:517` `BHProbeAll()` 里：`BDSessionViewController setAllSessions:` / `p_insertRecommendUserModelsIfNeeded`（复数）/ `p_insertRecommendUserModelIfNeeded`（单数）三个方法存在性探测。
- **没有写 M-1 过滤器**（谓词未证实，任务书明令）。
- 存在性三档：**未探**（需真机日志）。

### 1.7 ⚠️ P-D 探测已加

- `BDNearbyTopFixView p_shouldDisplayCallModule` / `p_shouldShowCallModule` 存在性探测（`BHProbeAll` 内）。
- 未强制返 NO（先探后实现）。存在性：**未探**。

### 1.8 ⚠️ P-E 探测已加

- `BDSessionListHeader1 preferredHeight`（类）/ `preferredHeightForCallSection:liveSection:items:`（类）/ `p_contentHeight` / `p_baseHeaderHeight` / `BDSessionViewController p_sessionCallLiveHeaderIfNeeded` 五个存在性探测。
- 未试 `preferredHeight` 返 0（先探后实现）。存在性：**未探**。

### 1.9 ⚠️ P-F 探测已加

- `BDSuperCallBannerView4 showNsnofyView` 与 `_TtC5Blued22BDSuperCallBannerView3 showNsnofyView` 存在性探测。
- 存在性：**未探**；banner 全程未出现 → **未验证**。

### 1.10 ⚠️ P-G 探测已加（顺序：执行器先于取值器）

- `BDNearbyMakeFriendsSubPageController synchronizeTopHeaderWithHeight:` 先探，`BDNearbyTopFixView p_topHeight` 后探。
- 存在性：**未探**；探不到就维持 REV9 §1.1 sweep 校验方案，未编第三种方法。

### 1.11 ⚠️ P-H：KVC 字段试探未实现（本轮只探方法存在性，未做模型 KVC）

- 本轮 `BHProbeAll` 里未对列表项模型做 `is_ads/adms_type/adms_mark/aid` KVC 试探——因为要先拿到列表项模型类名（依赖 P-A/P-K 结果）。
- 状态：**未探**。结果文件不写“已处理”。

### 1.12 ⚠️ P-I/P-J/P-K 探测已加

- **P-I soulmate**：`GJIMSessionService setSoulmate_enable:…`、`UserBasic soulmate_enable/stage1/stage2`、`BDPrivateChatSetingController heartSwitchClick:/viewDidAppear:`、`BDChatHeartSoulmateCell layoutSubviews` 存在性探测（只探不实现）。
- **P-J 其余 10 组 fkj 方法**：10 个代表方法存在性探测（`BDChatMessageManager handleReceiveMessage:` 等）。
- **P-K**：只记一行 `probe P-K: M-007/M-008 landing candidates`，未做实际落地探路（需先有 P-A/P-H 结果才有落点）。
- 存在性：全部**未探**。

---

## §2 保留 REV9 已做对的部分

Logos 版 Hook 4/7（带开关）保留；`BHStoreOrig(defCls, sel, cur)` 在 `BHProbeChatHeader`（`BHRemoveDelegatePatch.m:326`，另有 L169 的 BHPatchClass 同款）三分支保留；`p_updateHeaderHeight` 探测保留；REV6 nil-cell 修法未 revert；遍历无条件重藏保留；两处心形谓词保留；`is_filter_ads` 只读探测**保留（只读）**——本轮不再声称“不再探测”（REV9 那句话是错的，本轮如实写：保留，只读，安装时记 `probe is_filter_ads: absent`）；安装即扫保留；REV9 §1.1 sweep 校验（`BHSweepFixNearbyHeader` `BHRemoveSweep.m:52`）、§1.2 空 cell 归零（`BHRemove.m:313`）、§1.4 同步藏、§1.7 首帧藏（`BHRemoveSweep.m:287` 日志行）保留；REV9 §1.3 高度方法三分支不动，只给 kick 加门。

---

## §3 铁律遵守

- 无 `performBatchUpdates`；无 `reloadData`（dylib 内 0 处）；未猜类名（所有探测类名均出自任务书/REV8 日志/fkj 原文）；未藏所有 BDPagView；未动 072 与面板；未碰 LiveContainer；同一方法只一套钩子（F1 删掉了重复那套）；每个新探测首行记日志；旧 tag `074R9` 全仓 0 处（`kBHBuildTag` 已改 `074R10-20261208`，Tweak 注释已改）；未写 M-1 过滤器；未写“CGSizeZero”；未编 §1.1 第三个方法。

---

## §4 验收（代码自验；真机待测）

| 项 | 结论 |
|---|---|
| 4.1 身边 y=0 / 白带 / 空 cell / 深圳 | ⚠️ 代码在（REV9 已做，本轮未动），真机待测 |
| 4.2 聊天首行 110pt / 卡片 hidden / 无闪现 | ⚠️ kick 已加门，真机待测 |
| 4.3 我的页 header 247–252pt / 服务 cell 占位消失 / mine 诊断 | ⚠️ **M1/M2 只做了探测**，实现待 P-B/P-C 结果；mine 诊断 REV9 已修 |
| 4.4 爱心首帧 / 两处 hidden=1 / 第三处写明 | ⚠️ 首帧藏 REV9 已做；第三处探测已改，资源名待真机 |
| 4.5 数据层 5 exists + `is_filter_ads` absent | ⚠️ 真机待测（Logos 版保留） |
| 4.6 回归 | ⚠️ 真机待测 |
| 4.7 tag `074R10-20261208` / `074R9`=0 / reloadData 0 | ✅ dylib 内 tag 1 处、`074R9` 0 处、`reloadData` 0 处 |

**编译 1 轮通过**（0 error / 2 warning，LLD 对 Theos 旧参数）。

---

## §5 交付

| 项目 | 值 |
|---|---|
| 提交 | `43fa282e` / `728b3a52` / `f35e6774` / `779561bd`（最新） |
| `BHOverlay.m` | 2314 行，`4cbb650d4fb9` |
| `BHRemove.m` | 352 行（未动），`583f8fd148d6` |
| `BHRemoveSweep.m` | 586 行，`81158db028ff` |
| `BHRemoveDelegatePatch.m` | 352 行，`e5659f67056d` |
| `Tweak.xm` | 912 行，`f65c279ec7bb`（删运行时接线 −112 行，注释 tag 改 074R10） |
| `BHRemove.h` | 33 行（未动），`6c739f6ad921` |
| `Makefile` | 未变，`48219ca6702b` |
| `Tweak.xm` 原有门控 | `BHSwitchEnabled` 仍 **31 处** |

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `BluedHush.deb` | 63,832 B | `b6069e0420c2b5b29e216aba1200c44c8205a09bac3eed41522b07858d37bad5` |
| `BluedHush.dylib` | 211,348 B | `43f8ec6fc42a9cfe79ad2848f215a1641dbc5d0e20c1afe2d607732c992318dd` |
| `BluedHush.plist` | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

**构建与提交先后**：沙箱构建完成 `10:24`，源码推送完成 `10:28`。构建输入是 `src074r10/` 的 tar，推送是同一份文件；本地与远端 SHA 已逐项核对（上表）。

---

## §6 未闭合项（如实）

1. **M1/M2 只做了探测，未实现**：任务书 §1.3/§1.4 明令“先探后实现”，P-B/P-C 的存在性结果要真机日志回传后才能写实现。这是本轮**最大的未完成项**，不谎报为已修。
2. **P-A/P-D/P-E/P-F/P-G/P-H/P-I/P-J/P-K 全部只做了存在性探测**，结果待真机日志。
3. **第三处 `BDPagView @382,2.5` 资源名待真机**（探头已改对触发时机）。
4. **SuperCall 未验证**（全程未出现）。
5. **同城活动 / 同城动态**：无 dump，未做。
6. **`estimatedHeightForRowAtIndexPath:` 未补**。
7. **M-007/M-008 落地（P-K）**：未做实际探路，留 REV11。
8. **soulmate 状态层**：只探不实现。
9. **M-1 过滤器**：只采数据，谓词确认后再写。