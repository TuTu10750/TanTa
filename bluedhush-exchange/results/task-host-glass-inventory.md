# task-host-glass-inventory · 宿主 Blued 7.50.3 主界面液态玻璃化只读清点

- 时间：2026-12-06
- 范围：只读拆解宿主 IPA，清点主界面 7 个面，产出玻璃化清单
- 约束：未改宿主、未写宿主代码、未编译、未做真机测试

## 做了什么

1. 重新解包 `Blued X-上小蓝遇见有趣的人_7.50.3_decrypted.ipa`，取 `Payload/Blued.app/Blued`（161,699,808 字节）。
2. 自写 Mach-O 只读解析：`__objc_classlist` / `__objc_data` / `__objc_selrefs` / `__objc_classrefs` / `__objc_stubs` / `LC_DYLD_INFO_ONLY` bind。
3. capstone 反汇编 2,001 个 UI 相关类、44,169 个方法（ObjC 元数据全量 14,839 个类），解析 `adrp+ldr` 选择器槽、`bl` 选择器 stub、类引用 bind、字符串引用。
4. 按面归档：底栏、导航栏、身边列表、聊天列表+消息页、我的、弹窗/菜单/Sheet、悬浮按钮。
5. 扫描 nib 类名（783 个 nib）与全 App 玻璃符号使用点。

## 核心结论

- 主界面 **0 处** 使用 `UIGlassEffect`；唯一使用点是 Lynx 的 `LynxUIBlurView`（`glassStyle` / `createEffectForCurrentMode` / `createGlassContainerEffect`）。
- 七个面都能垫 `UIVisualEffectView + UIGlassEffect`（iOS 26+），但成本不同：
  - 低：弹窗/Sheet、底栏、悬浮、纯色导航
  - 中：聊天列表、消息页、我的
  - 中-高：身边列表（卡片不透明，需先透明化）
- 主要障碍不是“能不能加”，而是“卡片/表/cell 不透明，玻璃会被盖住”。
- 宿主已有一套磨砂导航实现 `BDNavigationBarBaseView`（`UIVisualEffectView` + `UIBlurEffect`），但只用于登录/设置类，不在主 Tab；主 Tab 导航是纯色 `Color_B`。

## 报告位置

已推送到 Ai-TuTu：

- 仓库：`TuTu10750/Ai-TuTu`
- 路径：`projects/bluedhush/reference/host-glass-inventory/`
- 主报告：`HOST-GLASS-INVENTORY.md`
- 提交：`622664f`（`bluedhush: host glass inventory (read-only, Blued 7.50.3)`）

支撑文件（同目录）：

- `class-inventory.csv`（39 个关键类）
- `class-family-inventory.txt`（386 个相关类族）
- `selectors-glass-blur.txt`（420 行选择器摘录）
- `evidence/01-tabbar.txt` … `08-lynx-glass.txt`（逐方法调用链）
- `README.md`

## 未闭合项

1. 主题色（`ColorMid01` / `Color_B` / `Color_C` / `Color_HomePageList` 等）具体值未取，需运行时或主题表。
2. `BDNearbyBViewController.isClearBackgroundColor` 的调用方/用途未找到。
3. `BDSessionBackgroundManager` 是否作用于主会话列表未证实（消息页 `sessionBackgroundView` 已确认可换图）。
4. 2,001 个 UI 相关类之外的 12,838 个类未做 `UIGlassEffect` 全量交叉引用。
5. 未做真机/模拟器渲染验证；玻璃叠加后的对比度、性能、滚动掉帧未测。
6. `BluedTabBar` item 图标资源名未逐个列出。

## 未上传

- 宿主 IPA、可执行文件、原版插件 dylib、老师材料、任何激活码/密钥值，均未上传。
- 未触碰 `projects/livecontainer-autopip/` 及其他人的项目文件夹。
