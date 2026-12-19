# 结果 · album-city-153/154（076ALBUMCITY153 / 154，2026-12-20）

## EXP153 真机结果（关键）
`tag=076ALBUMCITY153 hide realHack cls=UITextField frame={{0, 0}, {0, 0}}` → 真正的 hack view 是**零尺寸(0,0,0,0)的 UITextField**（一个哑对象），隐藏它没用；截图仍白（245）。`secureTextEntry OFF` 依旧 0 条。→ mHackView 不是全屏遮挡层，也不是安全文本框。

## EXP154（隔离测试）
`BHScreenshotFixInstall` 顶部直接 `return`，**完全不 hook BDSecurityView**（等同"插件不碰截图"）。用来判定：截图白到底是我们 BHScreenshotFix 干的，还是宿主/其它。

## 三件套（154）
- deb    883,622 B  sha256 `1687a62fda731562f686fc3b863fc8f5b6d8b0fdd57a141355b438ae7961adaf`
- dylib 1,259,512 B sha256 `5181cb04573ffc5e634768c612ac70463a110cb89a4d00065e2050ff22bc39e0`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY154`

## 待真机（决定性）
- 装 154 截图：**能截 → BHScreenshotFix 是元凶**（那"截图"功能在本环境是反效果，正式版保持全被动即可，问题根除）；
- **仍白 → 不是 BHScreenshotFix**（是我们其它模块或宿主），继续查。