# 076ALBUMCITY112 — 图钉立正 + 「找到你了！」 + 末轮精修压 0.00

- 基线 EXP111 `a23b7849`；分支 `albumcity112` 头 `d19e243f2f440b76eb2e832cd1e473d180ef7e4e`
- 编译 EXIT=0；deb 901,794 B / dylib 1,074,864 B / plist 76 B
- Tag 076ALBUMCITY112。

## 1）图钉歪的

原因：`dot.transform = rotation(-45°)` + `maskedCorners` 只留三个角，视觉上是斜的。
改为 **正立水滴形**：CAShapeLayer = 34×34 圆 + 底部三角（9,26→25,26→17,38），白 3px 描边；不再旋转、不再 maskedCorners。

## 2）坐标下面加「找到你了！」

地图内：
- 坐标胶囊上移：`y = mapH - 70`
- 新标签：`找到你了！` 13pt 粗体白色，带阴影，`y = mapH - 40`，与坐标左对齐。

## 3）0.00 变 0.01

服务端 `distance` 是 10m 量化，argo 残余 0.01 就是 10m。
EXP112：
- 物理/位置/快速在收尾都加 **1–2 轮末轮精修**：步长 0.3r，目标残余 <0.004km（4m），日志 `argo fine2`
- 收敛判定收紧到 `<0.02`
- 定位后仍 `locate sync server target`，把服务端位置固定到解出坐标

能否显示 0.00 取决于服务端四舍五入；若仍 0.01，说明该账号的距离字段最小粒度就是 10m，只有 fold 精确坐标能到 0.00。

## 判据

- 图钉正立、坐标下出现「找到你了！」
- `argo fine2 step=… r2=…`，r2 尽量 <0.004
- 定位后刷新距离 0.00/0.01；日志 `locate sync server target`