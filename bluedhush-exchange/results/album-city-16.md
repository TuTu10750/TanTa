# results/album-city-16.md — 076ALBUMCITY16 虚拟定位面板形态重做

- 执行时间：2026-12-16 01:32–01:42（CST）
- 基线：Ai-TuTu main `93dcb89`；分支 `albumcity16`
- 代码：`albumcity16` → main 合并 `0350ef2`
- 沙箱：`sg-sgp04.altare.global:25062`

---

## 0. 三条真机差异 → 根因 → 修法

| # | 任务书原文 | 根因（真机截图确认） | 修法 |
|---|---|---|---|
| 1 | 身边页顶上只有灰条「虚拟定位开…」，**无两行地址** | 浮条宽 230、字号 11、高 34，第二行被 `TruncatingTail` 截掉；底色 18% 黑太重像灰条 | 宽改为 `W - 96 - 96`（右侧留出定位/筛选图标）、字号 10.5、高 36、底色改 `labelColor 6%`，两行完整显示 |
| 2 | **开关切换必须居中弹窗**，现在没弹（只看到顶部变化） | `BHVLocBarToggle` 里找顶层 VC 也只沿 `presentedViewController` 往下钻，**停在 tabbar 根** → `present` 出去的 Alert 不在可见层级 / 被吞 | 与 tick 同一套递归：`tabbar.selected → nav.top → presented`，≤12 跳 |
| 3 | 面板要**居中悬浮卡**（四周留边见底），元素不重叠 | EXP14/15 用的是 `UINavigationController` 包一个全屏 VC，内容从 `safeAreaInsets.top` 起算 → **压到系统导航栏底下**，截图里搜索框/四钮/标题全叠在一起 | 去掉 UINavigationController，改 `UIModalPresentationOverFullScreen` + 自绘卡片（圆角16）+ 自绘标题栏，所有元素在卡内垂直排布 |

---

## 1. 面板新结构（卡内布局）

```
遮罩（黑 35%）
└─ 卡片  frame = (10, safeTop+8, W-20, H-safeTop-safeBottom-22)，圆角16、阴影
   ├─ 标题栏 44      左「收藏」  中「选择位置」  右「取消」 + 底部 0.5px 分隔线
   ├─ 搜索框 42      placeholder「搜索地址或地点」
   ├─ 四钮胶囊 34    输入位置 | 输入海拔 | 历史记录 | 收藏夹（四等分，第一项浅蓝选中）
   ├─ MKMapView      高度 = 卡高 - 顶部 - 底部92 - 提示26（最小 180）
   │     └─ 信息卡（贴地图左上，卡内）：位置: lat, lng（16pt 粗）/ 海拔: 0.00 米 / 地址
   ├─ 提示文字 26    两行居中灰字
   └─ 底部区 92      位置模拟 [开关]      海拔模拟 [开关]
                     [ 确认位置 ] 44pt 圆角10
```

**为什么不再用 UINavigationController**：系统导航栏是半透明的，`view` 的原点从屏幕顶部算，
内容会跑到导航栏下面压字——这正是截图里「搜索框/四钮/标题叠一起」的原因。自绘标题栏后，
所有元素都相对卡片定位，互相不重叠。

---

## 2. 浮现方式

```objc
self.modalPresentationStyle = UIModalPresentationOverFullScreen;   // 底下页面可见
self.modalTransitionStyle   = UIModalTransitionStyleCrossDissolve; // 淡入
```

`BHVLocPanelShow()` 不再包 `UINavigationController`，直接 present 卡片 VC；顶层 VC 查找也换成递归版。

---

## 3. 开关弹窗（照截图逐字）

| 方向 | 弹窗内容 |
|---|---|
| 开 | 标题「位置已更新」/ 消息「已按新坐标重新生效，身边列表正在刷新」/ 按钮「好的」 |
| 关 | 标题「虚拟定位已关闭」/ 消息「是否自动刷新距离列表?」/ 按钮「取消」「自动刷新」 |

**顶部条只显示状态，不再代替弹窗**（任务书第 2 条明确要求）。

---

## 4. 校验

```
deb    665,078 B  sha256 884f6da25e335e92ecf99a34fc8c947cdb8c7d0d4382a56a28e8558f82591f97
dylib  536,744 B  sha256 e49c60599281f6959b2cc73e30f55a2fcb0bccff02099ba87a30651cbd06e6e7
plist       76 B  sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
架构：arm64 单架构
```

关键字符串：`panel shown (card mode)` 1 处、`选择位置` 1、`确认位置` 3、`位置模拟` 2、`海拔模拟` 1。

---

## 5. 真机验收（三条对应）

1. **身边页顶部**：标题右侧出现两行——「虚拟定位开」/「完整地址」（或「虚拟定位关」/ 真实地址），**两行都不截断**
2. **单击浮条**：屏幕**中间弹出**居中 Alert（开：「位置已更新…好的」；关：「虚拟定位已关闭 / 是否自动刷新距离列表? / 取消 · 自动刷新」），顶部条同时更新状态
3. **长按浮条 / 点悬浮球「虚拟」「虚拟」**：**居中悬浮卡**弹出，四周留边、底部见黑边；卡内从上到下：标题栏 → 搜索 → 四钮 → 地图 → 提示 → 两开关 → 确认按钮，**互不重叠**

---

## 6. 本轮踩的坑

1. **替换方法体时用 `s.index("- (void)viewDidLoad {")` 命中了第一个类**（`BHVLocListVC`），
   把列表页的 viewDidLoad 换成了面板布局 → 编译报一堆 `property 'search' not found on object of type 'BHVLocListVC'`。
   正确做法：先定位 `@implementation BHVLocPanelVC` 再 `index(..., panel_anchor)`。
2. `setRegion:...animated:NO)` 少写一个 `]`（`[self.map setRegion:...]`）→ 语法错。
3. patch 脚本重复执行会二次插入（长度从 23,836 涨到 28,159）——**改完必须核对关键串计数**。

---

## 7. 沙箱清理

| 时点 | `df -h /` |
|---|---|
| 开工（01:32） | `876G 769G 82G 91%` |
| 收尾（01:42） | `876G 769G 81G 91%` |

`df` 是宿主整机盘，不是 16 GiB 配额。`/root` 可清候选未删：`base22` 503M、`tanta` 386M、`cleanw4` 244M、`models` 182M。

---

## 8. 交付

TanTa `builds/`：deb `29d0c9dd…` / dylib `15c36482…` / plist `5a7ce141…`
代码 main `0350ef2`

---

## 9. 仍未闭合

1. 卡片**没有「点遮罩关闭」**手势（截图里未见，未加；需要的话一行代码）。
2. 列表页（坐标收藏夹 / 已保存的位置）仍是**全屏 modal**，不是卡内 push —— 截图里这两页是全屏的，保持现状。
3. 「自动刷新」按钮依然只发通知 + 日志（宿主按距离重排的锚点未查证）。
4. 浮条仍挂在 keyWindow（非页面内元素，不随转场动画）—— 因为 `BDNearbyBViewController -viewDidLoad` 已被 `BHCityRemove.m` hook。视觉位置已按截图贴到标题右侧。