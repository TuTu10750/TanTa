# 任务 004 — UI 钩子全量签名核对 + 全量恢复

背景：数据层 42 个钩子已全对齐，真机 -23 版一切正常、无报错无闪退（2026-12-01 15:49 日志确认：distance / soulmate_enable / soulmate_stage2 被高频调用且不崩）。现在轮到 UI 钩子：76 条还注释着，之前全量版开屏卡死就是它们里有签名错。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 把 `Modules/HushAntiRecall.m` 里当前被注释掉的 UI 安装调用全列出来（类名 + 方法名，应为 76 条）。对每一条，去 `/root/bluedhush/objc_meta.txt` 里查该方法的 `types` 行（`grep -n -A2 "<方法名>" /root/bluedhush/objc_meta.txt`），把真实类型编码记下来。
2. 逐条对照对应的 orig 声明和 repl 声明：返回值、每个参数的类型必须和 types 行一致。特别注意：返回值是 id 还是 void、参数里有没有 int / BOOL / CGFloat / CGRect / CGSize / 枚举等非 id 类型、block 参数（@?）按 id 处理即可。
3. 把所有对不上的声明改对（orig 和 repl 都要改）。改完贴一张清单：方法名、types 行、原来声明错在哪、改成什么。如果某方法在 objc_meta.txt 里查不到 types 行，单独列出来写“查无此方法”，先不要动它。
4. 签名改完后，把 76 条 UI 安装调用的注释全部取消（恢复全量 118 条）。同时给 UI 钩子的 repl 也加上 [Call] 日志（和数据钩子一样，进函数第一行记一次方法名）。
5. 编包（全量版）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
6. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-full.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-full.tar').extractall('/tmp/bh-full', filter='data')"
ls -l /tmp/bh-full/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
7. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-004-ui-sigcheck.md` 并推到仓库，内容包括：
- UI 钩子签名清单：哪些对不上（方法名、types 行、原来错在哪、改成什么）；查无此方法的单独列出。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 当前没被注释掉的安装调用数（核对是不是 118 条）。
