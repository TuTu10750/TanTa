# 任务 005 — 悬浮球入口修复

背景：-24 全量版真机 118/118 稳定、不闪退，但屏幕上没有悬浮球，插件面板打不开，设置里也没有插件入口。原因已知：`[HushFloatBall inject]` 只在 `%ctor` 里调了一次（Tweak.x 约 49 行），那时还没有 key window，inject 直接提前返回，之后没人再调它，球永远出不来。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 先看两处代码并把关键行贴进结果：
   - Tweak.x 里 `%ctor` 调用 `[HushFloatBall inject]` 的那几行。
   - `HushFloatBall` 的 `inject` 实现（它在什么条件下提前返回、球加到哪个 window 上）。
2. 修法：在 Tweak.x 的 `%ctor` 里，`[HushFloatBall inject];` 那行后面加一个 3 秒后重试：
```
dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(3 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{ [HushFloatBall inject]; });
```
   如果 inject 里有“已添加过就不再加”的保护，确认重试不会重复加球；如果没有，自己加一个（只加一次）。
3. 如果 inject 的提前返回条件不只是“没 key window”（比如还依赖别的初始化），把那个条件也写进结果，并按实际情况改到能等 window 出来再加。
4. 编全量版（118 条钩子不动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-floatball.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-floatball.tar').extractall('/tmp/bh-floatball', filter='data')"
ls -l /tmp/bh-floatball/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-005-floatball.md` 并推到仓库，内容包括：
- Tweak.x 里 inject 调用那几行原文、HushFloatBall inject 的关键逻辑（提前返回条件、球加到哪个 window）。
- 改了什么（贴改动的那几行代码）。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（核对是不是 118 条）。
