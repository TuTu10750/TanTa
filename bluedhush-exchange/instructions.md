# 任务 007 — 悬浮球还是不出，inject 加日志定位

背景：-26 版（window 校验 + 等 key window + 置顶 + 图标兜底）真机还是没有悬浮球，设置里也没有插件入口。-26 日志（hush-3c8b39f6.log）118/118 装上、707 次调用，钩子是生效的，但日志里关于悬浮球一个字都没有——inject 全程不写日志，根本看不出来它跑没跑、在哪一步停的。再猜就是浪费轮次，这次先加日志定位。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 给 `HushFloatBall` 的 `inject` 全程加日志（用现成的日志宏，和 `[Hush]` / `[AntiRecall]` 同一格式），每一步都要写：
   - 进 inject 时写一行：`[FloatBall] inject called, sBall=%p`。
   - `if (sBall) return` 那里写：`[FloatBall] already added, skip`。
   - `isEnabled:@"float_ball"` 那里先把返回值存下来再判断，写：`[FloatBall] float_ball enabled=%d`（0 还是 1）。如果返回 0，把 `HushConfig` 读默认值的逻辑也贴进结果——默认开是假定，万一配置初始化失败导致返回 NO，inject 就直接回去了。
   - 选 window 时写：`[FloatBall] keyWindow=%p hidden=%d w=%f`，fallback 选到哪个写哪个，`windows` 数组一共几个 window 也写出来。
   - 没找到可用 window、注册观察者时写：`[FloatBall] no valid window, observing keyWindow`。
   - 球加上去时写：`[FloatBall] ball added to window=%p frame=%@ zPosition=%f`。
   - `UIWindowDidBecomeKeyNotification` / `UIApplicationDidBecomeActiveNotification` 观察者触发时写：`[FloatBall] keyWindow notification fired, retry inject`。
2. 给 Tweak.x 的 `%ctor` 里调 inject 的地方加一行：`[FloatBall] ctor calling inject`，确认 %ctor 真调了它。
3. 另外查一个事：原插件除了悬浮球，设置页里有没有插件入口（比如在 Blued 设置页里加一行进面板）？如果有，是哪个类的方法、我们的工程里有没有这个钩子；如果没有，写明“原插件只有悬浮球入口，没有设置入口”。
4. 编全量版（118 条钩子不动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-floatball3.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-floatball3.tar').extractall('/tmp/bh-floatball3', filter='data')"
ls -l /tmp/bh-floatball3/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-007-floatball-log.md` 并推到仓库，内容包括：
- 加了哪些日志行（贴关键代码）。
- 设置入口的调查结果（有还是没有，是哪个类的方法，工程里有没有这个钩子）。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（核对是不是 118 条）。
