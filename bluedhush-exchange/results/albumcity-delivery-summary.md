# results/albumcity-delivery-summary.md — albumcity 系列（10 / 11 / 12）交付总览

- 时间跨度：2026-12-15 16:14 – 23:25（CST）
- 执行环境：Altare 沙箱 `sg-sgp04.altare.global:25062`
- 代码仓库：Ai-TuTu（main `bf504ca`）
- 交付仓库：TanTa `bluedhush-exchange/`

---

## 0. 一句话

私聊里的照片/视频能点了、能截图录屏了、闪视频跟闪照一样能转成普通视频永久看、收到的媒体会落在本地沙盒不再被服务器清掉。

---

## 1. 最终产物（builds/）

```
BluedHush.deb      646,362 B   sha256 fcec57e8059de170d1da47e47090bc367e77a665838aa212b22bb0b303049ec8
BluedHush.dylib    466,708 B   sha256 9bd5791ca3b14502917bd06fb5a909e14b9a0b8b2b6016b2627f318f315d27e4
BluedHush.plist         76 B   sha256 8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5
```

- 架构：arm64 单架构，rootless（`/var/jb`）
- Tag：`076ALBUMCITY12i`
- 挂载 App：`com.danlan.xiaolan` / `com.bluecity.blued`

### 安装

1. `.deb` 直接用 Filza / Sileo 安装（rootless）
2. 或手动把 `BluedHush.dylib` + `BluedHush.plist` 放进
   `/var/jb/Library/MobileSubstrate/DynamicLibraries/`
3. 重启 Blued

---

## 2. 本轮做了什么（按编号）

### 076ALBUMCITY10 — 底栏 / 照片滑动 / 全屏 / 同城

| 项 | 结论 |
|---|---|
| 底栏只留三个（身边/消息/我的） | 撤回 EXP9 的误改，已修 |
| 照片左右滑 | 查到宿主原版分页算法（页宽 = 屏宽 + 10），补 paging 保持 + 索引对齐 |
| 浏览器全屏露动态图 | 动态浏览器 `BDDynamicDetailPhotoView` 的装载逻辑已读通；"全屏"指哪个界面未定死，只做了容器还原 + 真实类名日志 |
| 同城常显 | **开放缺口**：原版 Hush 相关 0 命中，宿主 `p_removeSameCityFromLocalIndexTab` 是死代码 |

新增开关：`滑动`（`BHSwitch_photo_swipe_fix`）

### 076ALBUMCITY11 — 最高画质查证

**结论：收到的内容保存下来就是最高画质，插件不需要额外处理。**

- 照片：`BDPhotoBrowserPhotoCell setupPhotoData:` 与预加载都拼 `@"!original.png"`；
  降级链（480→640→720→1080）只在原图缺失时才用，是宿主自带兜底
- 照片保存：`p_savePhoto` 把屏幕上那张 original 直接写相册
- 视频：`BDDownLoadVideoFile startDownLoadVedioWithUrl:`（`0x10091df80`）拿原始 URL 直下，
  **不拼任何清晰度参数**；下完 `UISaveVideoAtPathToSavedPhotosAlbum` **原文件直存不转码**
- 实测 URL 形态：`https://burn-chatfiles.bldimg.cn/.../xxx.mp4`（纯 `.mp4`，无降级后缀）

新增开关：`画质`（`BHSwitch_hi_quality`，只在检测到降级图时才补拉原画）

### 076ALBUMCITY12 — 私聊四项（本阶段主线）

#### ① 私聊照片/视频点不了（两处根因，都已修）

**根因 A**：`-[BDSecurityView secure_addSubview:]`（`0x101a30890`）反汇编显示它是
**内容视图的唯一入口**（取 `mHackView`/`mWeakContent` 布局 → 判断入参是否等于 `mWeakContent`
→ 关遮挡层交互 → `addSubview:`）。EXP6 为了防截图把整条吞掉，内容视图从没进过视图树。

修法：只拦真正的遮挡层（`v == mHackView` 或类名含 Hack/Shield/Protect/Mask），其余转发。

**根因 B**：`BDSecurityView` 是个**全屏、无子视图、`userInteractionEnabled=1` 的空壳**，
盖在最上层，`hitTest` 只会返回它自己 → 吞掉下层所有点击。真机 dump 实证：

```
UIView
  ├─ UIView
  │    ├─ UIImageView
  │    └─ BDMessageTableView        ← 真正的聊天内容
  └─ BDSecurityView  frame=@0,0  hidden=0  interaction=1   ← 空壳
```

修法：`class_addMethod` 给 `BDSecurityView` 加 `hitTest:withEvent:` / `pointInside:withEvent:`，
空壳时返回 nil/NO（**只加在本类，绝不动 UIView**）。

**真机结果：照片/视频可以正常点击了。**

#### ② 私聊禁截图 / 禁录像

- 总闸：`is_prohibit_chat_screenshot`（`q16@0:8`，纯 ivar getter）
  - `BDMessageViewController` `0x10038533c`
  - `BDChatProtectionManager` `0x10077f2b0`
- 谁在读：`screenDidCapture:`（`0x10034bdd4`，录屏检测）与 `userDidTakeScreenshot:`（`0x10034bd9c`）
  都先读它 → 恒返 0，截图与录屏两条一起失效
- 原版对照：Hush 日志有调用但**没有 replacement 登记** → 本项属自研

新增开关：`聊截`（`BHSwitch_chat_screenshot_off`）

#### ③ 闪视频转普通视频（已通）

- 真机定死 **闪视频推送 type = 25**（闪照 24、撤回 55）
- 判定不靠数字：`msgExtra` 出现 `video_width`/`video_height`/`videoCoverUrl`，或 `content` 含 `burn_chatfiles`
- 解密后按 URL 内容分流：视频 → `messageType=5`，图片 → `2`
- 原版无此功能（开关只有 `flash_photo`/`flash_text`/`flash_thumb`/`flash_ad_skip`）→ 自研

#### ④ 视频首帧（新消息已通）

- `videoCoverUrl` = `RUVM…(密文)?ci-process=snapshot&time=0.0&format=jpg`
- **密文后面挂着腾讯云 CI 参数**，整串解密会失败 → 先按 `?` 拆 body/query，只解 body，再拼回
- 保留原 `msgExtra` 全部字段（不覆盖），否则 cover 直接丢

#### ⑤ 闪退修复

`.ips` 实据：`EXC_BAD_ACCESS KERN_INVALID_ADDRESS 0x2`，`pc=objc_retain`，
栈为 `objc_retain ← BluedHush.dylib+42408 ← _createPreparedCellForGlobalRow ← _heightForRowAtIndexPath`。

原因：`setupData` 在**算行高阶段**就会被调用（cell 还没初始化完），
在钩子里遍历视图树 + 发网络请求 → 撞上非法指针。**整段删除**。

**铁律沉淀**：cell 钩子只允许改 message 数据，禁止遍历 subviews / 发请求 / 碰 frame。

#### ⑥ 本地永久缓存（新功能）

- 推送到达时把媒体异步下载到 `Documents/BHCache/<msgId>.png|.mp4`
- 下载成功后 `updateMessage:` 把消息 `content` 改成 `file://` 沙盒路径
- 服务器 TTL 清理、App 清缓存都不影响；**卸载 App 才会丢**
- 保护：单文件 > 40MB 跳过；只处理媒体域名/扩展名；下载成功且文件存在才改 content

新增开关：`缓存`（`BHSwitch_local_cache`）

---

## 3. 开关一览（悬浮球 → 水晶球面板）

| 面板球 | 项 | key | 默认 |
|---|---|---|---|
| 相册 | 保存 | `BHSwitch_album_save` | 开 |
| 相册 | 隐私 | `BHSwitch_privacy_album` | 开 |
| 相册 | 水印 | `BHSwitch_save_no_watermark` | 开 |
| 相册 | 截图 | `BHSwitch_screenshot_off` | 开 |
| 相册 | 索引 | `BHSwitch_photo_index_fix` | 开 |
| 相册 | 滑动 | `BHSwitch_photo_swipe_fix` | 开 |
| 相册 | 画质 | `BHSwitch_hi_quality` | 开 |
| 相册 | 聊截 | `BHSwitch_chat_screenshot_off` | 开 |
| 相册 | 缓存 | `BHSwitch_local_cache` | 开 |
| 同城 | 同城 | `BHSwitch_no_samecity_ad` | 开 |

---

## 4. 日志怎么读（`Documents/BHOverlay.log`）

| 关键字 | 含义 |
|---|---|
| `install … installed=1` | 钩子装上；`installed=0` 会直接给 `actual=` 真实编码 |
| `hitTest passthrough (empty shell)` | 空壳放行生效（点不了已修） |
| `chat-prohibit=0 (VM) orig=` | 私聊禁截图已解，`orig=` 是宿主原值 |
| `snap-probe(default) inType=25 … -> Video(5)` | 闪视频识别并转换 |
| `snap-cover ok body= query= -> https://…` | 首帧 URL 解密成功 |
| `[BHMediaCache] saved` / `pointed` | 本地缓存落盘并改消息指向 |

---

## 5. 已知边界（不粉饰）

1. **同城常显**：原版无实现，宿主相关方法是死代码，本轮只做手势门控，**常显未做**。
2. **旧视频首帧**：cover 虽解密成功，但 `burn-chatfiles` 是一次性文件，服务端已清 → 画面空，代码无解。
   **不要再用 cell 钩子重试**（那正是闪退原因）。
3. **历史媒体**：本地缓存只对装上 12i 之后新收到的生效，已被清掉的老消息救不回。
4. **卸载 App** 会丢缓存（沙盒内）。
5. 面板「缓存」关掉后，新消息恢复为纯网络地址（长历史仍会失效）。

---

## 6. 交付文件清单（TanTa `bluedhush-exchange/`）

```
builds/BluedHush.deb                     646,362 B
builds/BluedHush.dylib                   466,708 B
builds/BluedHush.plist                        76 B
results/album-city-10.md                  18,562 B
results/album-city-11.md                  13,350 B
results/album-city-12.md                  23,277 B   ← §1–§14 全量证据
results/albumcity-delivery-summary.md     本文件
HANDOFF.md                                接手总纲（已更新到 12i）
```

代码：Ai-TuTu main `bf504ca`（分支 `albumcity12`）