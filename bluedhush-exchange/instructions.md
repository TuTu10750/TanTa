# 任务 075 · 把沙箱里的 7.50.3 类表整份拉出来（objc_meta.txt）

- task_id: 075 objc-meta-dump · tag `075DUMP-20261208`
- 性质：只读抽取任务，不改代码、不编译、不出三件套、不碰 Ai-TuTu、不碰 LiveContainer
- 结果文件：TanTa `bluedhush-exchange/results/task-075-objc-meta-dump.md`（执行完立即推 GitHub，不等审查）
- 表文件：TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`（整份原样推，不截断、不改写）

## §0 背景

- 7.50.3 宿主的类/方法表在 Altare 沙箱里，`/root/blued/objc_meta.txt`（REV 任务书铁律写的是“写 replacement 前先核 objc_meta.txt”，Minis 写 hook 前就是去那边查存在性与类型编码）。
- 本地工作区没有这份表的副本，只有散件：原版插件自己的 82 个 Hush 类（`classes.json`，带类型编码，但那是插件自己的类）、Enhancer 抽取表、REV 里 P-A~P-K 的零散探测结果。
- 本轮要把整份表拉出来存到 TanTa，父侧归档到本地，以后查方法不用每次都去沙箱翻；顺便把 REV18 一直没确认的 `-setAllSessions:` 类型编码从表里查出来（REV18 §1.5 的另一条路：表里有编码就不用等完整设备日志）。
- 注意：Arue 2026-12-08 22:47 在主聊看到的 Class Dump 截图是别人的、版本是 7.50.4，那份只能当参考对照；本任务只拉 7.50.3 的表，不 dump 7.50.4。

## §1 任务（按顺序做，做完逐条自验）

### 1.1 先核对表在不在、多大、覆盖多少

1. 确认 `/root/blued/objc_meta.txt` 在不在；记大小（字节）、行数、SHA-256。
2. 若不在，先找：`find /root/blued -iname '*objc*'`，再翻 Minis 记忆（`minis-memory` 仓库）与之前 REV 的探测脚本，看表是什么时候、用什么命令生成的、在哪；找到了写明路径，找不到写明“不在，找过哪几处”，不许凭空编一个路径。
3. 覆盖统计（写进结果文件，数字以 grep 实测为准）：
   - 类总数、方法总数；
   - `BD*` 开头的宿主类有多少个；
   - 以下关键类在不在表里（逐个写在/不在）：`BDSessionViewController`、`BDNewNavigationView`、`BDMineHeaderView3`、`BDMineViewController2`、`BDMineViewController3`、`BDNearbyTopFixView`、`BDNearbyMakeFriendsSubPageController`、`BDSessionCallLiveHeader`、`BDVIPPrivilegeConfigModel`、`BDSessionCell`、`BDMineServiceCollectionCell3`。
4. 表的格式说明：每行是什么结构（类名 / 方法名 / 类型编码 / 实例还是类方法，各占哪列），写一段格式说明 + 贴 3 行原文样例（`BDSessionViewController` 的行优先）。格式不明就如实写“格式未完全确认”，不许猜。

### 1.2 查 REV18/REV19 急需的几个方法的类型编码原文

以下方法在表里逐个 grep，把**整行原文**写进结果文件（不许只写结论、不许转述）：

1. `BDSessionViewController` 的 `-setAllSessions:`——REV18 §1.5 要的编码，确认返回是 `v` 还是 `@`，把编码原文 + 判定写进结果文件。这是本任务最重要的一行。
2. `BDNearbyTopFixView` 的 `p_topHeight`（期望返回 `d` 或 `f`）。
3. `BDNearbyMakeFriendsSubPageController` 的 `synchronizeTopHeaderWithHeight:`。
4. `BDMineHeaderView3` 的 `vipCardHeight`（类方法与实例方法各一行）、`updateVipCardHidden:`、`updateVipCard`。
5. `BDSessionViewController` 的 `p_baseHeaderHeight`、`preferredHeight`、`p_sessionCallLiveHeaderIfNeeded`、`p_contentHeight`。
6. 哪个方法在表里没有，写“表里没有”，不许写“不存在”（表不全不等于方法不存在）。

### 1.3 整份表原样推到 TanTa

1. 把 `/root/blued/objc_meta.txt` 原样推到 TanTa `bluedhush-exchange/tables/objc_meta-7.50.3.txt`，不改内容、不截断、不重排。
2. 若文件太大一次推不上去：先报大小，再分片推（`objc_meta-7.50.3-part1.txt` 这样编号），并在结果文件里写明分片方式与每片 SHA；**不许静默截断**。
3. 结果文件写明：表文件的 TanTa 路径、大小、SHA-256（与沙箱原文件一致）、行数。

### 1.4 写结果文件

`bluedhush-exchange/results/task-075-objc-meta-dump.md`，执行完立即推，不等审查。内容：

- §1.1 的全部统计数字（大小/行数/SHA/类总数/方法总数/BD* 类数/关键类逐个在不在）+ 格式说明 + 3 行原文样例；
- §1.2 的 6 组编码原文（逐行贴原文）+ `setAllSessions:` 的 `v`/`@` 判定；
- §1.3 的推送位置 + SHA + 行数（分片则逐片列）；
- 没找到的写“没找到”+ 找过哪几处，不许写“不存在”冒充结论。

## §2 禁止

- 不许改沙箱里那份表（只读，grep、wc、sha256sum、cp 出来推，不许原地改写）。
- 不许重新 dump 二进制（本任务是把已有的表拉出来，不是从头再 dump 一份；表要是不在，写明不在，不许擅自对 7.50.3 二进制跑 class-dump——那是另一个任务）。
- 不许碰 Ai-TuTu 代码、REV18 三件套、instructions.md 里的 REV18 任务书（本任务执行完，instructions.md 仍是 REV18 任务书，下轮 REV19 任务书由父侧推）。
- 不许碰 LiveContainer。
- 不许把 7.50.4 的表当成 7.50.3 的表推上来（版本写清楚）。
