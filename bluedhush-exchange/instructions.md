# 任务 076 · 用 Arue 传的 7.50.3 包 dump 出整份类表

- task_id: 076 class-dump-7.50.3 · tag `076DUMP-20261208`
- 性质：只读 dump 任务，不改代码、不编译、不出三件套、不碰 Ai-TuTu、不碰 LiveContainer
- 结果文件：TanTa `bluedhush-exchange/results/task-076-class-dump.md`（执行完立即推 GitHub，不等审查）
- 表文件：TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（整份原样推，不截断、不改写）
- 前置：075 已闭合（表从来就没存在过，见 `results/task-075-objc-meta-dump.md`）；本任务是 075 三选一里的第 ② 条路。Arue 把 7.50.3 的 IPA 传进沙箱，路径 `/root/blued7503.ipa`。

## §0 背景

- Arue 2026-12-08 23:08 定：先拿到表再行动，不然一直在碰壁，而且接下来增加功能也需要用到它。
- 075 的教训：`objc_meta.txt` 在沙箱、记忆库、TanTa 三处都不存在，历轮“先核表”的铁律没有实物支撑；各轮实际靠真机运行时探测替代。本任务就是把这张表真正造出来。
- 沙箱里那份 `/root/blued.dylib`（2,826,832 B）没有 `__objc_methtype` 段，抽不出方法级编码——所以不要对它 dump，要对 IPA 里的宿主 Blued 二进制 dump。
- 注意：Arue 在主聊看到的 Class Dump 截图是别人的、版本是 7.50.4，只能当参考对照；本任务只 dump 7.50.3，不碰 7.50.4。

## §1 任务（按顺序做，做完逐条自验）

### 1.1 确认包在不在、版本对不对、解没解密

1. 确认 `/root/blued7503.ipa` 在不在；记大小（字节）、SHA-256。若不在，先找 `ls /root/*.ipa`，找到了写明实际路径，找不到写明“不在，找过哪几处”，不许凭空编一个路径。
2. 核版本：解包后读 `Payload/*.app/Info.plist` 的 `CFBundleShortVersionString`，必须是 `7.50.3`。不是 7.50.3 就停下来报实际版本，不许把别的版本当 7.50.3 dump。
3. 核解密：检查宿主二进制的 `LC_ENCRYPTION_INFO` / `LC_ENCRYPTION_INFO_64`，`cryptid` 必须是 0。`cryptid != 0` 说明是 App Store 加密包，**停下来报“包是加密的，无法 dump”，不许擅自尝试解密**（解密是另一个任务）。

### 1.2 选 dump 工具（Linux 沙箱，按顺序试，记下用的哪一个）

1. 先看沙箱里有没有现成的：`class-dump`、`jtool2`、`ipsw`、`llvm-objdump` / `llvm-readobj`。
2. 没有就装一个能用的（apt / pip / go install 均可），或用 Python（macholib 或自写 ObjC 元数据解析器）现写一个；工具名 + 版本 + 来源写进结果文件。
3. 哪个工具都跑不起来，就如实报“工具链缺口 + 试过哪几个”，不许编一份表出来。

### 1.3 dump 整份类表

1. 对 `Payload/*.app/` 里的宿主 Blued 二进制（arm64）做 class-dump，输出整份类表：全部类、全部方法、全部属性，**每行方法必须带类型编码**。
2. 表的格式说明写进结果文件：每行是什么结构（类名 / 方法名 / 类型编码 / 实例还是类方法，各占哪列）+ 贴 3 行原文样例（`BDSessionViewController` 的行优先）。
3. 覆盖统计（写进结果文件，数字以 grep 实测为准）：
   - 类总数、方法总数；
   - `BD*` 开头的宿主类有多少个；
   - 以下关键类在不在表里（逐个写在/不在）：`BDSessionViewController`、`BDNewNavigationView`、`BDMineHeaderView3`、`BDMineViewController2`、`BDMineViewController3`、`BDNearbyTopFixView`、`BDNearbyMakeFriendsSubPageController`、`BDSessionCallLiveHeader`、`BDVIPPrivilegeConfigModel`、`BDSessionCell`、`BDMineServiceCollectionCell3`。

### 1.4 查 REV18/REV19 急需的几个方法的类型编码原文

以下方法在表里逐个 grep，把**整行原文**写进结果文件（不许只写结论、不许转述）：

1. `BDSessionViewController` 的 `-setAllSessions:`——REV18 §1.5 要的编码，确认返回是 `v` 还是 `@`，把编码原文 + 判定写进结果文件。这是本任务最重要的一行。
2. `BDNearbyTopFixView` 的 `p_topHeight`（期望返回 `d` 或 `f`）。
3. `BDNearbyMakeFriendsSubPageController` 的 `synchronizeTopHeaderWithHeight:`。
4. `BDMineHeaderView3` 的 `vipCardHeight`（类方法与实例方法各一行）、`updateVipCardHidden:`、`updateVipCard`。
5. `BDSessionViewController` 的 `p_baseHeaderHeight`、`preferredHeight`、`p_sessionCallLiveHeaderIfNeeded`、`p_contentHeight`。
6. 哪个方法在表里没有，写“表里没有”，不许写“不存在”（表不全不等于方法不存在）。

### 1.5 整份表原样推到 TanTa

1. 把 dump 出的表原样推到 TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`，不改内容、不截断、不重排。
2. 若文件太大一次推不上去：先报大小，再分片推（`objc_meta-7.50.3-part1.txt` 这样编号），并在结果文件里写明分片方式与每片 SHA；**不许静默截断**。
3. 结果文件写明：表文件的 TanTa 路径、大小、SHA-256（与沙箱里 dump 出的文件一致）、行数。

### 1.6 写结果文件

`bluedhush-exchange/results/task-076-class-dump.md`，执行完立即推，不等审查。内容：

- §1.1 的包信息（路径/大小/SHA/版本号/cryptid）；
- §1.2 的工具名 + 版本 + 来源；
- §1.3 的全部统计数字 + 格式说明 + 3 行原文样例；
- §1.4 的 6 组编码原文（逐行贴原文）+ `setAllSessions:` 的 `v`/`@` 判定；
- §1.5 的推送位置 + SHA + 行数（分片则逐片列）；
- 没找到的写“没找到”+ 找过哪几处，不许写“不存在”冒充结论。

## §2 禁止

- 不许改沙箱里那份 IPA（只读，解包到工作目录做，`unzip` 目标目录另建，不许原地改写 IPA）。
- 不许对加密包尝试解密（cryptid != 0 就停下来报）。
- 不许碰 Ai-TuTu 代码、REV18 三件套、LiveContainer。
- 不许把 7.50.4 的表当成 7.50.3 的表推上来（版本写清楚）。
- 不许编造表、编码、统计数字；dump 不出就如实报缺口。
