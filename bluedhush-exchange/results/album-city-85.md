# 076ALBUMCITY85 — 主页追踪按钮宿主层级修正

- 基线 EXP84 `6700a9a0`；分支 `albumcity85` 头 `fa6699f19ee0bde2b3ab581b7081e282c8694834`
- 编译：Altare `sg-sgp08.altare.global:32641` `make -j1 package DEBUG=0 MODULESFLAGS= ARCHS=arm64` → EXIT=0
- 三件套：deb 887,680 B `97805c8d…`；dylib 1,040,600 B `09a61847…`；plist 76 B `8c97ffce…`
- Tag 076ALBUMCITY85；清理：`/root` 5181→?（本轮构建后清理，实测见推送时数字）。

## 为什么截图里没有按钮 / 面板仍“只记偏好”

1. 截图时间早于 EXP84：EXP81–83 的追踪设置面板仍是“只记偏好”空壳文案；EXP84 已改为「已接入 / 去主页点追踪按钮」。你截图的是旧面板。
2. 主页按钮未出现的最可能原因：EXP82 的布局代码要求 `followBtn.superview == header`，但宿主实际 `followBtn` 常嵌在 header 的 `topView` 等子容器里（原版日志也显示关注按钮 parent 是独立 UIView）。严格判断导致永远 `home btn wait`，按钮不创建。
3. 本轮修正：
   - 新增 `bh_find_follow_button()`：KVC 取不到时递归查找标题含「关注」的 UIButton。
   - 按钮不再强挂 header，改为挂到 `follow.superview`（与关注按钮同级），坐标用同容器；superview 变化时自动重挂。
   - 日志新增 `home btn created mode=… host=…` / `home btn wait follow=…` 便于判断。

## 未完成/未验证

- 未真机验证按钮是否出现；如果仍无按钮，请发 BHOverlay 日志里 `BHTrack] home` 行（`home hook probe`、`home btn wait/created`），我按类名/层级继续修。
- 追踪解算引擎同 EXP83，未真机验证；fold 未实现；位置预计算/快速定位地图直取未做。