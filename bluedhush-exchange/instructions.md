# 任务 006 — 悬浮球还是不出，查真正原因

背景：-25 版（dispatch_after 3 秒重试）真机还是没有悬浮球，设置里也没有插件入口。但注意：-24 的 hush.log 已证明 118/118 钩子装上、3879 次调用，钩子是生效的；防撤回那些功能本来就是隐形的（只阻止撤回/截屏检测，不改界面），App 用着正常不等于没 hook。真正的问题只有一个：悬浮球出不来。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 先把 `HushFloatBall` 的 `inject` 方法全文贴出来，再把所有调它的地方（Tweak.x 的 %ctor 和 dispatch_after 那两处）贴出来。逐行看：除了“没 key window”之外，还有哪些提前返回的条件？球加到哪个 window 上？球的 frame 是多少、用的什么图片资源？
2. 重点查三个可能：
   a. **授权门**：日志里有 `[License] 未激活，受限功能保持关闭`。查 HushFloatBall 或面板入口是不是被授权状态门控了（没激活就不显示球）。如果是，贴出门控那几行代码，说明要激活才显示、还是面板本身就是输激活码的入口。
   b. **window 不对**：inject 是不是把球加到了一个不可见的 window 上（比如加到了 keyWindow 之外的 window，或者加完被主 window 盖住了）。查它取的是哪个 window。
   c. **图片资源缺失**：球用的图片是不是 dylib 里自带的资源、编包时有没有打进去（检查 `BluedHush.bundle` 或图片文件在不在包里）。
3. 根据查到的真正原因修：如果是授权门，就先把门临时放开（只为让面板能打开输码）；如果是 window 不对，改成加到 keyWindow 并置顶；如果是图片缺失，把图片补进包里。不要只加重试。
4. 编全量版（118 条钩子不动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-floatball2.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-floatball2.tar').extractall('/tmp/bh-floatball2', filter='data')"
ls -l /tmp/bh-floatball2/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-006-floatball2.md` 并推到仓库，内容包括：
- inject 全文关键行、所有调用点原文。
- 真正原因是哪一个（授权门 / window 不对 / 图片缺失 / 其他），贴出判定依据的代码行。
- 改了什么（贴改动的那几行代码）。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（核对是不是 118 条）。
