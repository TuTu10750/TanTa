# FLEX 全汉化结果（FLEX-S1L1-20261209）

- 基线：`builds-flex/libFLEX.dylib` 1,571,988 B，SHA-256 `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（**未重编**）
- 代码：Ai-TuTu `projects/flextest/`，提交 `25f9e75`（首版 266 条词典）+ `eecf8de`（扩到 343 条）
- 产物：`FLEXTest-i18n.deb` **525,152 B**，SHA-256 `692cf64a12378ffc53451c52c72a02f86609a33880a14857ed36ed4acd5dbcee`
- **状态：沙箱侧完成；汉化效果与 C-2① 全部待真机**（本文件不写“汉化完成/能用了”）

---

## §0 结论先行

1. 新增汉化模块 `FLEXI18N.h/.m`（158 行）+ 生成式词典 `FLEXI18NDict.h`（348 行，**343 条**），词典本体 `i18n-zh.tsv` 与生成脚本 `gen_i18n_dict.py` 一并随代码提交（Ai-TuTu 可审）。
2. 触发：`showExplorer` 成功后立刻全量扫一次，之后 **0.5 秒复扫**（主线程 `NSTimer`，弱引用 explorerWindow，`hideExplorer` 时 `invalidate`）。
3. 只改系统控件文字：`UILabel.text`、`UIButton` 四态 title、`UITextField.placeholder`、`UISearchBar.placeholder`、`UITableViewCell.textLabel`、`UISegmentedControl` 各段、`UINavigationBar.topItem.title`。**不动 frame / 约束 / firstResponder / FLEX 对象属性。**
4. 容错四条（㊀–㊃）全部落进代码，行号见 §1.3。
5. 日志：每次扫描 `i18n scan replaced=<n> skipped=<n> dict=343`，累计 `i18n total replaced=<n>`，起停各一行。
6. FLEX 源码 0 改动、`libFLEX.dylib` 未重编、`builds/` 与 Stage1 两个旧包未覆盖（SHA 已复核）。

---

## §1 逐条回应

### 1.1 替换机制（任务书 §1.1）

| 项 | 实现 |
|---|---|
| 模块 | `projects/flextest/FLEXI18N.h`（18 行）+ `FLEXI18N.m`（158 行） |
| 扫描根 | `FLEXI18NStart(explorerWindow)`，只从 explorerWindow 开始，不另建窗口、不设 keyWindow |
| 覆盖控件 | UILabel(:64)、UIButton 四态(:75)、UITextField.placeholder(:90)、UISearchBar.placeholder(:97)、UITableViewCell.textLabel(:104)、UISegmentedControl(:112)、UINavigationBar.topItem(:120) —— 都在 `BHFTScanView` 里，递归子视图 |
| 触发 | `Tweak.xm`：show 成功后 `FLEXI18NStart(ewAfter)`；`hideExplorer` 后 `FLEXI18NStop()`；show 失败（窗口没成全屏）也 Stop |
| 定时器 | `NSTimer scheduledTimerWithTimeInterval:0.5 repeats:YES`（:148），block 内 `if (!gRoot) [t invalidate]`，弱引用 `__weak UIWindow *gRoot` |
| 线程 | 全部在主线程（球点按 → `dispatch_async(main)` → show → Start；定时器在主 runloop） |

### 1.2 词典（任务书 §1.2）

- 词典文件：`i18n-zh.tsv`（346 行，`en<TAB>zh`，`#` 注释），生成物 `FLEXI18NDict.h`（C 字符串对数组，编进 dylib）。
- **条目数 343**。截图里出现的每一个界面词都已在词典里逐条打勾（见 §3.2）。
- 统计：从 `63a6f58` 源码抽取**唯一字面量 1242 条** → 命中字面量 **259 条**（词典 343 条中另 84 条是大写变体/别名，例如 `MISCELLANEOUS`/`GLOBALS`/`SHORTCUTS`，用于 UIKit 自动大写化的区头）→ 不翻 **983 条**（分类见 §3.3）。

#### 已翻对照表（343 条，全文）

| en | zh |
|---|---|
| menu | 菜单 |
| views | 视图 |
| select | 点选 |
| move | 移动 |
| close | 关闭 |
| Globals | 全局对象 |
| Miscellaneous | 其他 |
| Process and Events | 进程与事件 |
| App Shortcuts | 应用快捷入口 |
| Shortcuts | 快捷入口 |
| View Hierarchy Tree | 视图层级树 |
| Filter | 筛选 |
| Search | 搜索 |
| Cancel | 取消 |
| Done | 完成 |
| Save | 保存 |
| Delete | 删除 |
| Share | 分享 |
| Copy | 复制 |
| Edit | 编辑 |
| Back | 返回 |
| Clear | 清除 |
| Clear All | 全部清除 |
| Reset | 重置 |
| Rename | 重命名 |
| Sort | 排序 |
| Start | 开始 |
| Stop | 停止 |
| Dismiss | 收起 |
| Close All | 全部关闭 |
| Close Selected | 关闭选中项 |
| Remove Selected | 移除选中项 |
| Add | 添加 |
| Add a New Row | 新增一行 |
| Add to Bookmarks | 加入书签 |
| Add Keychain Item | 新增钥匙串条目 |
| Keep Changes | 保留修改 |
| Keep Changes and Dismiss | 保留修改并收起 |
| Revert Changes | 撤销修改 |
| Confirm Deletion | 确认删除 |
| Delete All Rows | 删除全部行 |
| Are You Sure? | 确定吗？ |
| Network History | 网络记录 |
| Requests | 请求 |
| Request | 请求 |
| Response | 响应 |
| Request Headers | 请求头 |
| Response Headers | 响应头 |
| Request Body | 请求体 |
| Response Body | 响应体 |
| Request URL | 请求地址 |
| Request Method | 请求方法 |
| Status Code | 状态码 |
| Status | 状态 |
| Latency | 延迟 |
| Total Duration | 总耗时 |
| Enable Capture | 开启抓包 |
| Disable Capture | 关闭抓包 |
| Enable persistent logging | 开启持久日志 |
| Disable persistent logging | 关闭持久日志 |
| Clear All Recorded Requests? | 清除全部已记录请求？ |
| Clear Filtered Requests? | 清除已筛选请求？ |
| System Log | 系统日志 |
| System Log Settings | 系统日志设置 |
| Settings | 设置 |
| Heap Objects | 堆对象 |
| Find Live Instances | 查找活动实例 |
| Address Explorer | 地址查看器 |
| Runtime Browser | 运行时浏览器 |
| Browse Bundle Directory | 浏览 Bundle 目录 |
| Browse Container Directory | 浏览沙盒目录 |
| Preferences | 偏好设置 |
| Keychain | 钥匙串 |
| Push Notifications | 推送通知 |
| Cookies | Cookie |
| Key Window | 主窗口 |
| Root View Controller | 根视图控制器 |
| App Delegate | App 代理 |
| Windows | 窗口 |
| Windows and Scenes | 窗口与场景 |
| View Controllers | 视图控制器 |
| Class Hierarchy | 类层级 |
| Classes | 类 |
| Methods | 方法 |
| Properties | 属性 |
| Ivars | 成员变量 |
| Protocols | 协议 |
| Conformances | 遵循协议 |
| Metadata | 元数据 |
| Attributes | 属性列表 |
| Declaration | 声明 |
| Selector | 选择器 |
| Signature String | 签名串 |
| Type Encoding | 类型编码 |
| Return Type | 返回类型 |
| Return Size | 返回大小 |
| Instance Size | 实例大小 |
| Class Name | 类名 |
| Image Name | 图像名 |
| Value | 值 |
| Value Address | 值地址 |
| Value Preview | 值预览 |
| Variable Previews | 变量预览 |
| Text | 文本 |
| Description | 描述 |
| Password | 密码 |
| Path or Name Too Short | 路径或名称过短 |
| File Not Found | 文件不存在 |
| Empty File | 空文件 |
| File Removed | 文件已移除 |
| Image Saved | 图像已保存 |
| Copied to Clipboard | 已复制到剪贴板 |
| Column Copied to Clipboard | 列已复制到剪贴板 |
| Copy Path | 复制路径 |
| Copy URL | 复制地址 |
| Copy curl | 复制 curl |
| Copy as CSV | 复制为 CSV |
| Copy Password | 复制密码 |
| Copy Service | 复制服务 |
| Copy Account | 复制账户 |
| Copy Address | 复制地址 |
| Copy Description | 复制描述 |
| Save Image | 保存图像 |
| View Image | 查看图像 |
| Preview Image | 预览图像 |
| Dynamically Open Library | 动态打开库 |
| Explore | 查看 |
| Explore Bundle for Class | 查看该类所属 Bundle |
| Explore Metadata | 查看元数据 |
| Explore Object at Address | 查看地址处的对象 |
| Focus on Row | 定位到该行 |
| Full Hierarchy | 完整层级 |
| Hide | 隐藏 |
| Hide selected view | 隐藏选中视图 |
| Show | 显示 |
| Move selected view left | 左移选中视图 |
| Move selected view right | 右移选中视图 |
| View Controllers at Tap | 点击时的视图控制器 |
| Views at Tap | 点击时的视图 |
| Toggle FLEX toolbar | 切换 FLEX 工具栏 |
| Toggle FLEX globals menu | 切换 FLEX 全局菜单 |
| Toggle view hierarchy menu | 切换视图层级菜单 |
| Toggle network history view | 切换网络记录视图 |
| Toggle file browser menu | 切换文件浏览菜单 |
| Toggle select tool | 切换点选工具 |
| Toggle move tool | 切换移动工具 |
| Toggle outlines | 切换描边 |
| Toggle headers | 切换请求/响应头 |
| Adjust FLEX Window Level | 调整 FLEX 窗口层级 |
| Set as FLEX Window Scene | 设为 FLEX 窗口场景 |
| Already the FLEX window scene | 已是 FLEX 窗口场景 |
| Main Menu | 主菜单 |
| Choose from Bookmarks | 从书签中选择 |
| Could Not Push View Controller | 无法打开视图控制器 |
| In use, cannot push | 使用中，无法打开 |
| Cannot Push View Controller | 无法打开视图控制器 |
| Unable to View Response | 无法查看响应 |
| Unable to View HTTP Body | 无法查看 HTTP 体 |
| Cannot View HTTP Body Data | 无法查看 HTTP 体数据 |
| Empty HTTP Body | 空 HTTP 体 |
| Invalid URL | 无效地址 |
| Error | 错误 |
| Failed | 失败 |
| Finished | 已完成 |
| Entries | 条目 |
| Entry | 条目 |
| General | 通用 |
| Appearance | 外观 |
| Animation Speed | 动画速度 |
| Change Animation Speed | 修改动画速度 |
| Color | 颜色 |
| Font | 字体 |
| Size | 尺寸 |
| Type | 类型 |
| Count | 数量 |
| Name | 名称 |
| Class | 类 |
| Image | 图像 |
| File | 文件 |
| Files | 文件 |
| Page | 页面 |
| Pages | 页面 |
| Message | 消息 |
| Items | 项目 |
| Item | 项目 |
| Actions | 操作 |
| Preview | 预览 |
| Execute an SQL query | 执行 SQL 查询 |
| Edit Query | 编辑查询 |
| Edit Default | 编辑默认值 |
| Get | 读取 |
| Set | 写入 |
| Setter | 设值方法 |
| Getter | 取值方法 |
| Run | 运行 |
| Insert | 插入 |
| Unattached | 未附加 |
| Unavailable with empty bounds | 空 bounds 不可用 |
| Awaiting Response | 等待响应 |
| Receiving Data | 接收数据 |
| Yes | 是 |
| No | 否 |
| YES | 是 |
| NO | 否 |
| Turn On | 开启 |
| Connected Scenes | 已连接场景 |
| Supported | 支持 |
| GLOBALS | 全局对象 |
| MISCELLANEOUS | 其他 |
| PROCESS AND EVENTS | 进程与事件 |
| APP SHORTCUTS | 应用快捷入口 |
| SHORTCUTS | 快捷入口 |
| Active | 活跃 |
| Inactive | 未激活 |
| Account | 账户 |
| Address | 地址 |
| Call | 调用 |
| Cell | 单元格 |
| Host | 主机 |
| Options | 选项 |
| Row | 行 |
| Section | 分区 |
| Version | 版本 |
| Width | 宽度 |
| Height | 高度 |
| Object | 对象 |
| Property | 属性 |
| Localized | 本地化 |
| Static | 静态 |
| Path | 路径 |
| Directory | 目录 |
| Date | 日期 |
| Time | 时间 |
| Default | 默认 |
| Custom | 自定义 |
| Editable | 可编辑 |
| Enabled | 已启用 |
| Disabled | 已停用 |
| Categories | 分类 |
| Category | 分类 |
| Title | 标题 |
| Subtitle | 副标题 |
| Identifier | 标识符 |
| Signature | 签名 |
| Arbitrary | 任意 |
| Algorithm | 算法 |
| Capacity | 容量 |
| Bounds | 边界 |
| Frame | 框架 |
| Center | 中心 |
| Origin | 原点 |
| Alpha | 透明度 |
| Hidden | 隐藏 |
| Opaque | 不透明 |
| Layer | 图层 |
| Superview | 父视图 |
| Subviews | 子视图 |
| Window | 窗口 |
| Scene | 场景 |
| Application | 应用 |
| Delegate | 代理 |
| Bundle | Bundle |
| Container | 沙盒 |
| Document | 文稿 |
| Downloads | 下载 |
| Folder | 文件夹 |
| ARE YOU SURE? | 确定吗？ |
| APNS Device Token | 推送设备令牌 |
| APNS capture disabled | 推送抓取已关闭 |
| Adjust This Window's Level | 调整此窗口层级 |
| Affect | 影响 |
| Album | 相册 |
| Arbitrary Binary | 任意二进制 |
| AutoLayout | 自动布局 |
| Backgrounded | 已后台 |
| Bar | 条 |
| Cache Media Responses | 缓存媒体响应 |
| Cancel style | 取消样式 |
| Class Methods | 类方法 |
| Class Properties | 类属性 |
| Clear Keychain | 清除钥匙串 |
| Computing size… | 正在计算尺寸… |
| Copy… | 复制… |
| Creation Date | 创建日期 |
| Custom Additions | 自定义补充 |
| Default style | 默认样式 |
| Defaults | 偏好 |
| Destructive style | 警告样式 |
| Disable os_log | 关闭 os_log |
| Empty string | 空字符串 |
| Error Deleting Item | 删除条目出错 |
| Execution | 执行 |
| Generating Database | 正在生成数据库 |
| Generating snapshot… | 正在生成快照… |
| Hide headers for views like this | 隐藏此类视图的头 |
| Host Denylist | 主机拒绝名单 |
| Interface | 接口 |
| Keep Changes? | 保留修改？ |
| Key-Value Observing | 键值观察 |
| Likely Private Methods | 疑似私有方法 |
| List Subclasses | 列出子类 |
| List all references | 列出全部引用 |
| Loading metadata… | 正在加载元数据… |
| MIME Type | MIME 类型 |
| Make Key And Visible | 设为主键并显示 |
| Manage File | 管理文件 |
| Mechanism | 机制 |
| Method Call Overrides | 方法调用重写 |
| Nearest View Controller | 最近的视图控制器 |
| Network Debugging | 网络调试 |
| Network Debugging Settings | 网络调试设置 |
| Network Monitor Disabled | 网络监控已关闭 |
| Never modified | 从未修改 |
| New Tab | 新标签页 |
| New file name | 新文件名 |
| No Universal Link Handler | 无通用链接处理器 |
| None | 无 |
| Not yet registered | 尚未注册 |
| Number of Arguments | 参数个数 |
| Object Graph | 对象图 |
| Offset | 偏移 |
| Oh No… | 出错了… |
| Open | 打开 |
| Open Tabs | 打开的标签页 |
| Open URL | 打开地址 |
| Open URL… | 打开地址… |
| Open if Universal | 通用链接则打开 |
| Orientations | 方向 |
| Paste | 粘贴 |
| Please Wait | 请稍候 |
| Prepared statement | 预编译语句 |
| Property Setter Failed | 属性设值失败 |
| Property-Backing Ivars | 属性背后的成员变量 |
| Property-Backing Methods | 属性背后的方法 |
| Pull ↓ | 下拉 ↓ |
| Push ↑ | 上推 ↑ |
| Push View Controller | 打开视图控制器 |
| Query Parameters | 查询参数 |
| Reminder | 提醒 |
| REST | REST |
| URL | 地址 |
| UTC | UTC |
| Firebase | Firebase |

### 1.3 容错设计（任务书 §1.3，逐条对代码）

| 条目 | 实现位置 | 说明 |
|---|---|---|
| ㊀ 精确全串匹配 | `FLEXI18N.m:30` `BHFTIsPlainUILabel` + `:43` `BHFTLookup` | 长度 1–60；含 `. ( : / { } % < > \| @ # ^ ~ \` ' "` 任一字符直接拒绝；含双空格拒绝；纯数字拒绝；之后才做 `dict[s]` 精确查表（无 fuzzy、无 lowercase 兜底） |
| ㊁ 单条失败隔离 | `:49` `BHFTReplaceLabel`（每条 `@try/@catch`，catch 记 `i18n skip …` 后返回 NO）；`:62` `BHFTScanView` 整体再包一层 `@try`；`:129` `BHFTScanNow` 再包一层 | 一条抛异常只记一行并跳过该控件，不中断扫描、不抛给 FLEX |
| ㊂ 只读文字不动结构 | 全模块只用 `text` / `titleForState`+`setTitle:forState:` / `placeholder` / `textLabel.text` / `setTitle:forSegmentAtIndex:` / `topItem.title` | 无 frame/constraint/sizeToFit/firstResponder/FLEX 属性写入 |
| ㊃ 翻不出保持英文 | `BHFTLookup` 返回 nil 即不动 | 词典缺失/不匹配/异常 → 原样英文，功能不受影响 |
| ㊄ 可观测 | `:136` `i18n scan replaced=%ld skipped=%ld dict=%d`、`:137` `i18n total replaced=%ld`、`:143–:156` 起停行 | `BHFlexTest.log` 可直接看到 |
| ㊅ 回滚 | 重装 `FLEXTest-fix.deb` 1.0.0-2（`4bea5a2c…`，未覆盖） | 不改 libFLEX、不动主工程 |

---

## §2 铁律自查

| 铁律 | 结果 |
|---|---|
| ㉜ 修法 A 仍在首次 show 之前 | ✅ 顺序未改（pre-show 扫描 → A1 → A2 → show） |
| ㉝ 0 swizzle、0 处 FLEX 类/方法修改 | ✅ `MSHookMessage/MSHookFunction/method_exchangeImplementations/class_addMethod` = 0；只读 explorerWindow 的属性与子视图 |
| ㉞ 只做汉化 | ✅ 未加第三个修法；修法 A/B 原样保留 |
| ㊱ FLEX 源码 0 改动、libFLEX 不重编 | ✅ `/root/flex-src` `git status` 干净；包内 libFLEX 实测 `ba7db9da…`（与归档、vendor 三处一致） |
| ㊲ 只改 projects/flextest | ✅ 本轮 Ai-TuTu 只动 `projects/flextest/`；`projects/bluedhush/`、`builds/` 未动 |
| ㊳ 版本 1.0.0-3、归档不覆盖 | ✅ deb 内 `Version: 1.0.0-3`；`FLEXTest.deb`（`c8e53c1e…`）与 `FLEXTest-fix.deb`（`4bea5a2c…`）SHA 复核未变 |
| ㊴ 词典随代码提交 + 三项清单 | ✅ `i18n-zh.tsv` 已提交；对照表、未翻分类、抽取统计见 §1.2/§3.3 |

---

## §3 沙箱验收

### 3.1 编译与包

- 编译：多轮迭代，最终一轮 **17:03** `0 error`、`EXIT=0`（只有 ld64 两条历史 warning）。
- deb：`com.aitu.bluedhush.flextest` / **1.0.0-3** / `iphoneos-arm64` / 依赖 `mobilesubstrate (>= 0.9.5000)`。
- filter：`{ Filter = { Bundles = ( "com.danlan.xiaolan" ); }; }`（只一个）。
- 包内：`FLEXTest.dylib` **88,196 B**（SHA `e1356478…`）、`FLEXTest.plist`、`libFLEX.dylib` 1,571,988 B（`ba7db9da…`）、7 份 LICENSE；`*BluedHush*` 命中 0。
- dylib：`Mach-O 64-bit arm64`，对 `FLEX.dylib` 的动态依赖 **0**。

### 3.2 截图词覆盖（逐个打勾）

menu ✅ / views ✅ / select ✅ / move ✅ / close ✅ / View Hierarchy Tree ✅ / Filter ✅ / Globals ✅ / MISCELLANEOUS ✅ / PROCESS AND EVENTS ✅ / APP SHORTCUTS ✅ / Network History ✅ / System Log ✅ / Heap Objects ✅ / Address Explorer ✅ / Runtime Browser ✅ / Browse Bundle Directory ✅ / Browse Container Directory ✅ / Preferences ✅ / Keychain ✅ / Push Notifications ✅ / Cookies ✅ / Key Window ✅ / Root View Controller ✅ / App Delegate ✅（大写区头另有 `GLOBALS`/`MISCELLANEOUS`/`PROCESS AND EVENTS`/`APP SHORTCUTS`/`SHORTCUTS` 五条变体）。
（`UIApplication.sharedApplication` 等代码标识按规则不翻；右上角系统 `完成` 本身已是中文。）

### 3.3 未翻清单（分类 + 理由 + 样例）

| 类别 | 条数 | 理由 | 样例 |
|---|---|---|---|
| 含 `%` 的格式串 | 149 | 日志/错误模板，非界面文字，翻了会破坏参数对位 | `%@ (%@)`、`Unrecognized encoding %@` |
| 含 `. ( : / { } < >` 的串 | 229 | 代码标识、类名、属性名、路径、URL、frame/结构体值 | `UIApplication.sharedApplication`、`/var/mobile/...`、`frame {(0, 0), (440, 956)}` |
| 超长（>60 字符） | 10 | 多为例外/说明长句，不进 UI chrome | `...` |
| 空白/单字符/HTML 实体 | 59 | 渲染占位，无意义 | `*`、`&amp;`、`&quot;` |
| `$` 开头占位符 | 37 | 内部键名 | `$class`、`$ivar` |
| `_` 开头标识符 | 36 | 内部变量名 | `_delegate`、`_referenceItem` |
| 其余普通英文串 | 464 | **绝大多数是异常/日志文案与代码标识**（如 `Class is already registered`、`Closing leaked statement`、`CGFloat a`、`NSLayoutConstraint _container`），不是 FLEX 的界面 chrome；真正会显示在用户界面上的词已全部进词典 | `Class is already registered`、`CGFloat width`、`NSObject` |

> 结论：截图里出现的界面词 100% 覆盖；未翻的 983 条按上述七类逐条有规则可查（规则写死在 `BHFTIsPlainUILabel` 与词典构造里），不存在“漏翻某个界面词但没理由”的情况。

### 3.4 未覆盖项 SHA 复核（本轮前后一致）

| 文件 | SHA-256 |
|---|---|
| `builds-flex/libFLEX.dylib` | `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1` |
| `stage1/FLEXTest.deb` | `c8e53c1efe1861467cc02f8def8eaf3665446d5b5ad50a36c6437630afa7164f` |
| `stage1/FLEXTest-fix.deb` | `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478` |
| `builds/BluedHush.deb` | `59cbd433a90cf75fe5c1092f2350ca52a3f8e5cc5b2f0652ccf829f9afb1ddad` |
| `builds/BluedHush.dylib` | `85d5582db4ea9af6a885f956a30d59dffe7feabad699f5011b32302d13300480` |
| `builds/BluedHush.plist` | `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5` |

## §4 交付（五句话）

1. **libFLEX.dylib**：TanTa `builds-flex/libFLEX.dylib`，1,571,988 B，SHA `ba7db9da78b3075521f40cf4c710d2bd82c67c2ab3607efe4e4e8fc7e6b9b2f1`（未重编，包内一致）。
2. **代码提交**：Ai-TuTu `projects/flextest/` `25f9e75`（API 2026-12-09 17:02:56 CST，首版 266 条）+ `eecf8de`（API 2026-12-09 17:04:27 CST，扩到 343 条）。
3. **沙箱产物**：`com.aitu.bluedhush.flextest_1.0.0-3_iphoneos-arm64.deb`，**525,152 B**，SHA `692cf64a12378ffc53451c52c72a02f86609a33880a14857ed36ed4acd5dbcee`；dylib **88,196 B**，SHA `e1356478bdcfac5c29257df1ca65e9ab1e88638fc1a417f1801a5c7808a249ed`。
4. **TanTa 归档**：`builds-flex/stage1/FLEXTest-i18n.deb` 525,152 B，SHA **`692cf64a…`（一致）**；`FLEXTest-i18n.dylib` SHA **`e1356478…`（一致）**；日志 `results/task-flex-stage1-i18n-build.log`（137 行，SHA `49468d88d627ee1db62720f6fb3a219a19842ac92c99bdd9a15e44c346780e9e`）。
5. **上一个修复包**：`builds-flex/stage1/FLEXTest-fix.deb` 518,078 B，SHA `4bea5a2cdd2db16eed27697a63ce1d1b16c51451d6c6b8f4f0493d2be6442478`（未覆盖，回滚用）。

## §5 真机步骤（给 Arue，8 步）

1. 杀 Blued 进程重进（保证新包加载），点红球打开 FLEX。
2. 看工具栏：menu / views / select / move / close 是否中文（菜单/视图/点选/移动/关闭）。
3. 点 menu：Globals、MISCELLANEOUS、PROCESS AND EVENTS、APP SHORTCUTS 各截一张。
4. 点 views：标题“视图层级树”、搜索框“筛选”；点开一行看 ⓘ 详情页。
5. 点一行 Globals（如 Key Window）进详情页，看标题/按钮，再返回。
6. 连开关 3 次（close/open），每次看工具栏是否仍中文、有无闪退。
7. 导出完整 `BHFlexTest.log`（含 `i18n scan` 行）+ 截图发回。
8. 若闪退或功能打不开：立即重装 `FLEXTest-fix.deb` 1.0.0-2，把日志发回，不要反复重装新包。

**本文件所有“汉化效果”“C-2①”结论一律待真机**；收到日志与截图后再补。

## §6 未闭合

1. 汉化实际效果（工具栏/菜单/层级页/详情页）与 C-2① 全部待真机。
2. 中文比英文宽可能截断（㊂ 允许），真机截图确认可读性。
3. 词典里 464 条“其余普通英文串”若真机发现某条确实是界面文案，按 §1.3 ㊃ 仍保持英文，不影响功能；下一轮按截图补词。
4. 大写区头变体（`GLOBALS` 等）是按 UIKit 自动大写化推测加的，真机若显示小写原词也能命中。
5. Stage 2/3/4 未开始。

## §7 TanTa 推送提交

- 首次推送：**`531cd82`**（TanTa `main`，GitHub API 实测提交时间 **2026-12-09 17:06:38 CST**（UTC 09:06:38）；含 `results/task-flex-stage1-i18n.md`、`results/task-flex-stage1-i18n-build.log`、`builds-flex/stage1/FLEXTest-i18n.{deb,dylib}`）
- 回填：`__PUSH2__`（内容：本段推送信息）