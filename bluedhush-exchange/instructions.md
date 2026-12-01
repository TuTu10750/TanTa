# 任务 008 — float_ball 读出来是关的，修配置默认值

背景：-27 版日志（hush-95ca09ee.log）终于抓到真凶了：
```
[FloatBall] ctor calling inject
[FloatBall] inject called, sBall=0x0
[FloatBall] float_ball enabled=0
```
inject 调了 3 次（%ctor、3 秒重试、通知重试），sBall 一直是空，但 `isEnabled:@"float_ball"` 每次都返回 0，inject 直接回去了，球当然出不来。所谓“默认开”在真机上根本没生效。

更严重的是：如果配置系统所有默认值都读不出来，那 136 个开关可能全是关的——用户说的“功能都未实现”就是真的。防撤回那些钩子装上了也在被调，但行为很可能都被开关门控着，全关着等于没实现。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 找到 `HushConfig` 的 `isEnabled:` 实现和 `HushDefaults.inc`（或默认值注册的地方），把关键代码贴进结果。回答：默认值是怎么注册的（NSUserDefaults registerDefaults？写死字典？读 plist？），为什么 `float_ball` 会返回 0——是默认值没注册上，还是注册了但被别的什么覆盖了，还是读的键名不对。
2. 修：让所有 136 个开关在真机上读出它们在深挖报告里记录的默认值（float_ball 开，switch_stuck_send_heal 开，switch_version_spoof 开，其余关）。修法不限（注册默认值、启动时补写缺失键、isEnabled 里对未设置过的键回默认值都行），但要保证：用户从没改过的开关，读出来就是文档里的默认值。
3. 顺便核对：防撤回那 18 组真实行为（防撤回 5、闪照抢救 4、截屏保护 7、后悔 2）是不是也被开关门控着——如果是，贴出它们读的开关名，确认这次修完它们会按默认状态工作（防撤回那 5 个开关默认是关的，这没错，面板出来以后用户自己开；但要确认门控逻辑本身是通的，不是全读 0）。
4. 编全量版（118 条钩子不动）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
5. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-config.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-config.tar').extractall('/tmp/bh-config', filter='data')"
ls -l /tmp/bh-config/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
6. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-008-config-defaults.md` 并推到仓库，内容包括：
- HushConfig isEnabled 实现和默认值注册的关键代码。
- float_ball 返回 0 的真正原因。
- 改了什么（贴改动的那几行代码）。
- 18 组真实行为的开关门控核对结果（开关名、默认状态、门控逻辑通不通）。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 未注释安装调用数（核对是不是 118 条）。
