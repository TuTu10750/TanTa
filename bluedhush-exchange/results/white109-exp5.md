# 白块 EXP5 结果：header 本体钉死 168 + 筛选钉 header 本体（build 074W109EXP5）

## §0 基线与身份

| 项 | 值 |
|---|---|
| 任务书基线 | Ai-TuTu main `129feb89151460dc34bb445a83b69cca383f2f01`（EXP4 合并后 build log） |
| 执行时 origin/main | `129feb89151460dc34bb445a83b69cca383f2f01` ✓ 一致，未停机 |
| 宿主 IPA SHA-256 | `0f77a03789eda57867826ee0de622027b79b71d62d1294f1029a68d27814d946` |
| 宿主 Mach-O SHA-256 | `fa5d65e27e599316f6a2a6f2e32d4c57cab890f987c26384549ce8fd67764561`（161,699,808 B） |
| 宿主版本 | Blued 7.50.3 / arm64 / cryptid=0 |

## §1 静态核实（§1.2 要求：先核 objc_meta 编码）

`__objc_classlist` 实读 `BDNearbyHeaderView`（class `0x108d25d28`，ro `0x1080873f0`）：

- **本类自有方法表只有 1 条**：`-[BDNearbyHeaderView hitTest:withEvent:] @40@0:8{CGPoint=dd}16@32`，IMP `0x100653274`。
- **本类没有自有 `setFrame:`** → 继承自 `UIView`。因此**不能用 `method_setImplementation`**（那会改掉全 App 的 UIView），必须 `class_addMethod` 只在本类加，orig 取 `class_getInstanceMethod` 解析到的 UIView IMP。
- 运行时安装前再核一次编码 `v@:{CGRect={CGPoint=dd}{CGSize=dd}}`（归一化比对），不符即 `installed=0 (STOP)`，不动任何方法。
- **作用面核实**：全二进制里 `BDNearbyHeaderView` 只出现 3 次，属性引用只有 1 条 `T@"BDNearbyHeaderView",&,N,V_emptyHeader`（`BDNearbyTopFixView` 的 `emptyHeader`）→ 该 header 类只在身边页用，钉 frame 不会波及别的页面。
- 静态 `class_t.superclass` 槽为 0（未绑定），父类由运行时 `class_getSuperclass` 打出。

## §2 改动清单（4 项，全部身边页内，不碰 bd_statusBar_H / 聊天 / 同城）

### 2.1 保留 p_totalHeight 277→168
`-p_totalHeight`（`d@:`）：`ret==277.0 → 168.0`，其余（176/321）透传；门控 `BHSwitch_no_nearby_ad`。

### 2.2 保留 synchronizeTopHeaderWithHeight: 恒钳 168
`BDNearbyMakeFriendsSubPageController`，`v@:d`；门控开 h 恒 168.0，关透传；前 20 次打 `sync hOrig/hPass`。

### 2.3 新增：BDNearbyHeaderView setFrame: 钉死 {0,0,宽,168}
- 门控开：`frame = {0, 0, 原宽(<=0.5 时取父视图宽), 168}`；门控关：**原样透传**。
- 前 20 次打 `header n= nearAd= orig= pass=`（原始 frame 全量留证）。
- setFrame 落地后再补一次筛选校验（防 layout 把筛选挤走）。
- 安装行打 `definedSelf= addMethod= installed= orig= super=`，super 运行时反查。

### 2.4 新增：筛选改钉 header 本体
- 递归找类名含 `TabSwitchView`/`TabSwitch` 的视图（覆盖 `_TtC5Blued21BDNearByTabSwitchView`）。
- 门控开：父不是 header 就 **reparent 到 header 本体**；`frame={15,132,425,27}`；`bringSubviewToFront`；**每次 refreshUI 校验，漂移即复位**。
- 门控关：不钉、不改，只记录一行 `pin … passthrough`。
- 打 `pin reparented= moved= frameBefore= frameAfter= winBefore= winAfter= header=`。

### 2.5 删树 dump
EXP4 的 `W3DumpTree / gW3DumpCount / tree begin/end` **整段删除**（dylib 内 `tree begin`=0、`W3DumpTree`=0）；保留 pin/sync/header 日志。

## §3 磁盘清理（§2 要求，配额口径）

沙箱 sg-sgp04（配额 18 GiB）：

| 时点 | /root 实占 | 占配额 |
|---|---|---|
| 清理前 | 5,245 MB | ≈ 28.4% |
| 清理后 | 5,080 MB | ≈ 27.6% |
| 腾出 | 165 MB | — |

清的是：`cleanw4/base22/Ai-TuTu` 三处 `.theos` 缓存（11 MB）+ `/root/ipa26` 旧解包临时（155 MB）。源码、工具链（/root/theos + iPhoneOS16.5.sdk）、分析基座（dump76/base22/cleanw4）全部保留。
说明：`df /` 显示 overlay 876G 98% 是**宿主整机盘**，不是沙箱配额，按记忆口径不作为判据；本轮以 `/root` 实占对照 18 GiB 配额，远低于 80%。

## §4 构建与三件套（Altare sg-sgp04，EXIT=0 / 0 error）

构建命令：`make -j2 DEBUG=0 PACKAGE_VERSION=1.0.0-1 ARCHS=arm64 MODULESFLAGS=` + `make package …`

| 文件 | 大小 | SHA-256 |
|---|---|---|
| BluedHush.deb | 624,448 B | `93acdf6b6074f84c967c757757614f610360b6384fa00c2f73bb00a3b99c2d54` |
| BluedHush.dylib | 399,048 B | `11100abd7121fe761bb648066feaddfc018d6dc9afb85ea7833345c0459f86f5` |
| BluedHush.plist | 76 B | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

- 架构：arm64 单架构（Mach-O cpu=0x0100000C）
- plist filter：`com.danlan.xiaolan` / `com.bluecity.blued`
- deb：`com.aitu.bluedhush` / `1.0.0-1` / `iphoneos-arm64` / Installed-Size 412
- deb 内嵌 dylib/plist 与单发文件 SHA 一致（解包实测）

## §5 tag 计数（dylib 内，逐字节）

| 字面量 | 次数 | 说明 |
|---|---|---|
| `074W109EXP5` | 10 | 本轮 tag（含 BHOverlay 启动 tag） |
| `074W109EXP4` | 0 | 旧 tag 清零 |
| `074W109EXP3` / `EXP2` / `EXP1` | 0 / 0 / 0 | 旧 tag 清零 |
| `074R28-4` / `074R27P1B` / `074R26M1` | 0 / 0 / 0 | 旧探针 tag 清零 |
| `BHSwitch_white109_fix` | 0 | 无独立实验开关（仅 `BHSwitch_no_nearby_ad`） |
| `header tag=074W109EXP5` / `pin tag=074W109EXP5` | 1 / 3 | 日志点在位 |
| `tree begin` / `W3DumpTree` | 0 / 0 | 树 dump 已删 |

## §6 编译踩坑（如实）

1. `CGRect orig = r;` 只用于日志未参与计算 → `-Werror,-Wunused-variable`，删掉后过。
2. 沙箱 `dpkg-deb -x` 报 `tar: var/jb: Cannot mkdir`（环境怪癖，非包问题）；改用 `ar x` + `tar -xf data.tar.lzma` 解包成功。
3. iSH 本地用 `ssh cat > file` 拉二进制被截断（399,048 → 360,448 B）；改 **base64 管道**传输，SHA 与沙箱一致。

## §7 真机清单（大白话点名 UI）

1. 覆盖安装 `BluedHush.deb`（不卸 Blued、不卸 FLEXTest）
2. 进**身边页**等 3 秒 → 白块应彻底没有，「距离/在线」筛选行在初始位置（窗口 y≈132）
3. **上下刷动列表多次**（重点，EXP4 就死在这）→ 筛选行纹丝不动、白块不出现、列表不跳
4. **下拉刷新两次** → 同上
5. **换页返回**：同城→回身边、聊天→回身边、我的→回身边 → 筛选仍在 y≈132，白块不出现
6. **去广开关 A/B**：悬浮球→「去广」→「身边」关掉 → 恢复宿主行为（白块回来、筛选随宿主走）；再打开 → 白块消失 + 筛选钉死
7. 导出 `Documents/BHOverlay.log` 回传
8. 闪退/布局崩 → 回滚 REV22

日志重点：
- `install header.setFrame … actual=v@:{CGRect={CGPoint=dd}{CGSize=dd}} sim_match=1 definedSelf=0 addMethod=1 installed=1 … super=UIView`
- `header n=… orig={0,?,w,h} pass={0.0,0.0,w,168.0}`（门控开）
- `pin row=…TabSwitchView reparented=? moved=? frameAfter={15.0,132.0,425.0,27.0} header={0.0,0.0,w,168.0}`
- `sync hOrig=… hPass=168.0`

## §8 推送（全哈希）

| 项 | 值 |
|---|---|
| 修法代码提交 | `d14056d509ca99aa0c1464835591569f40caaeef`（分支 `w109exp5`） |
| Ai-TuTu main 合并 | `1b2b15c660219016368cb60bab9a9c29d905f1f4` |
| TanTa 推送 commit | 见本次 TanTa commit（三件套 + 本文件） |

## §9 已知限制

- `{15,132,425,27}` 按任务书固定值；不同机型/字号宽度可能需按屏宽换算。
- 门控关不做还原（靠宿主 refreshUI 重建），与 EXP2–EXP4 一致。
- setFrame 恒钉 y=0 会压掉宿主任何「header 随滚动上移/隐藏」动画；这正是 Arue 要的形态，但换页转场若依赖 header 位移，可能出现瞬时不自然（以真机为准）。
- 本轮为第一轮；两轮不过即停报告。
