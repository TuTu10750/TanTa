# 结果 · album-city-145（076ALBUMCITY145，2026-12-19）

## 结论
修复 EXP143 引入的回归：**列表全空白**。
- 根因：EXP143 `sf_fixEmpty` 对**所有**"空壳 BDSecurityView"一律隐藏，连身边/聊天列表/我的页面里**承载内容**的安全容器也被隐藏 → 列表空白。日志实锤：启动即 `hide empty security overlay` 风暴（n→1800+），与 restore 反复抖。
- 修：`sf_fixEmpty` 加 `sf_ownerVC`，**只对聊天会话页**（VC 类名含 `Chat`、不含 `List`/`Session`，如 PrivateChatViewController）隐藏空壳；其它页面不动（误藏则恢复）；每实例只隐藏一次，杜绝 toggle 风暴。

## 三件套
- deb    886,824 B  sha256 `b2dce94fd4e31ce50e7fe6133bbce987830799dbdad2f1844d5b0c1b21b1e0c5`
- dylib 1,259,768 B sha256 `4414322b2c0e1468380c192233cac4acc4261c598a3a3a2236209c4869b66f4e`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY145`

## 改动文件
- `BHScreenshotFix.m`：`sf_fixEmpty` 改为聊天页限定 + 只藏一次。
- `BHSpyWatch.m`：仅 SWTAG。

## 待真机
- 身边 / 聊天（会话列表）/ 我的 列表恢复正常，不再空白。
- 聊天页系统截图仍不空白。
- 私密相册/图片视频正常；旧功能无回归。
