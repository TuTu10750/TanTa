# 结果 · album-city-153（076ALBUMCITY153，2026-12-20）

## 结论
EXP152 真机日志：`realHack=UITextField`（真正的 hack view 是个 UITextField）、`secureTextEntry` 已是 NO（不是安全框）但**截图仍白**。→ 本版试**把真 hack view（UITextField 遮挡层）隐藏**（`hidden=YES;alpha=0`）；聊天内容在其 `weakContent`（UIView）里，理论上不受影响。

## 三件套
- deb    886,874 B  sha256 `d30243a5b3eda01e00747b9a13d7e9069f5ed9d77c3a3847fd92dbaf7a74b987`
- dylib 1,276,240 B sha256 `7d4e4ad986b215ce3f4203076c9ba3efe6b4ccb6c424c99dd6b21de119012865`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY153`

## 改动
- `BHScreenshotFix.m`：`sf152_scan` 里对 `realHack`(UIView) 设 `hidden=YES; alpha=0`（仅隐藏 hack 遮挡层，不动 weakContent）。
- `BHSpyWatch.m`：SWTAG→153。

## 待真机（探针）
- 聊天页系统截图不空白 → 成。
- **若整页变白/内容消失 → 说明 hack view 就是内容，需立即回退**（回退只删那几行隐藏逻辑）。
- 回传 `tag=076ALBUMCITY153 hide realHack …` 确认命中。