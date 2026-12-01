# 任务 003 — 数据层全量签名核对 + 恢复调用日志

背景：任务 001 的数据层版（-22+debug，42 个钩子）真机测试：打开正常进首页，身边人可滑动，但点其他分页马上卡死几秒后闪退。日志只确认 42/118 安装成功，没有调用记录（这版没开 [Call] 日志）。UI 钩子全注释着，崩的只能是数据钩子——42 个里还有没核对过的签名错。

## 做

在沙盒 1 的 `/root/bluedhush/project` 里：

1. 把 `Modules/HushAntiRecall.m` 里当前没被注释掉的 42 条安装调用全列出来（类名 + 方法名）。对每一条，去 `/root/bluedhush/objc_meta.txt` 里查该方法的 `types` 行（`grep -n -A2 "<方法名>" /root/bluedhush/objc_meta.txt`），把真实类型编码记下来。
2. 逐条对照 `Modules/HushAntiRecall.m` 里对应的 orig 声明和 repl 声明：返回值、每个参数的类型必须和 types 行一致。特别注意非 id 参数（int、unsigned long long、unsigned int、BOOL 等）和返回值是 id 还是 void 的地方。之前已修过的 6 个不用重修，但要复核一遍在不在 42 条里、修得对不对。
3. 把所有对不上的声明改对（orig 和 repl 都要改）。改完贴一张清单：方法名、types 行、原来声明错在哪、改成什么。
4. 恢复 [Call] 日志：给 42 个数据钩子的 repl 里加回调用日志（进函数第一行记一次方法名，进原函数前、返回后不用多记），日志写进 hush.log。只加数据钩子，UI 钩子保持注释。
5. 编包（数据层版，UI 安装调用保持注释）：
```
export THEOS=/root/theos && export PATH=/root/theos/toolchain/linux/iphone/bin:$PATH && make package -j1
```
6. 解出最新那个 deb：
```
NEWDEB=$(ls -t packages/*.deb | head -1) && echo "$NEWDEB"
dpkg-deb --fsys-tarfile "$NEWDEB" > /tmp/bh-data-sigcheck.tar
python3 -c "import tarfile; tarfile.open('/tmp/bh-data-sigcheck.tar').extractall('/tmp/bh-data-sigcheck', filter='data')"
ls -l /tmp/bh-data-sigcheck/var/jb/Library/MobileSubstrate/DynamicLibraries/
```
7. 把新编的 `.deb` 和解出来的 `BluedHush.dylib`、`BluedHush.plist` 提交到 `bluedhush-exchange/builds/` 推上来（只留最新一个，旧的删掉）。

## 回

把结果写进 `bluedhush-exchange/results/task-003-data-sigcheck.md` 并推到仓库，内容包括：
- 42 条里哪些签名的 types 行和声明对不上（方法名、types 行、原来错在哪、改成什么）；如果全对上，写“42 条全对，无新增修正”。
- [Call] 日志恢复了没有。
- 编包成功还是失败；失败贴最后 20 行报错。
- 成功的话：deb 文件名、dylib 字节数、dylib 和 plist 在沙盒上的完整路径；builds/ 里推上去的文件名。
- 当前没被注释掉的安装调用数（核对是不是 42 条）。
