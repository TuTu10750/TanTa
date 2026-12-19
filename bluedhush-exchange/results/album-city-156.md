# 结果 · album-city-156（076ALBUMCITY156，2026-12-20）完全空壳

## 背景
EXP155（Tweak 两 ctor return）截图仍白，但日志显示 `BHRemove` 等仍在跑——因为项目里还有 **3 个 `__attribute__((constructor))` 自安装**（`BHRemoveDelegateInstall` / `BHInstallREV12Targets` / `BHRegisterSwitchDefaults`），不受 Tweak ctor return 影响。所以 155 并非 100% 裸。

## EXP156
把这 3 个自安装构造函数也直接 `return`（叠加 Tweak 两 ctor return）→ **零 hook / 零窗口 / 零 defaults**，等于"卸载插件"级裸测。

## 三件套
- deb    871,360 B  sha256 `39cca464b32ed9ff7dd92d2b49888837135549dd98c7ec2c8040ba9acaf0c509`（base64 传输校验，ar 正常）
- dylib 1,209,584 B sha256 `72f852d1e0783fd81ef364a61a830d9837daf19a7e5c808261fccc121c3145fa`
- plist      76 B   sha256 `8c97ffce1adcec7c29106f5b4bcea8bbb633a6202b4eb52bef54217f727dd1b5`
- tag `076ALBUMCITY156`

## 判读（终局）
- 装 156 截图 **仍白** → **环境/宿主（dylib 注入或 Blued 本身）**，插件无解 → 用稳定 145。
- 装 156 截图 **能截** → 是那 3 个自安装构造函数（或某模块），我定位修。