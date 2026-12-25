# Android ROM 通用兼容层 · 小米 X10A 与晓星 MS-ST03

> 适配晓星触屏音响为小米智慧屏 rom

研究目标是保留晓星的内核、驱动和 Vendor，通过独立兼容层运行小米智能家庭屏 10 的原版 Android 用户空间。实验保留原版 System 和 APK，不修改账号认证或固件签名校验。

**目前能在 Android 9 虚拟板上打开原厂软件更新界面。尚未在晓星真机上启动，也没有取得更新服务器返回的新版本。** 本仓库提供研究代码与证据，不含可刷写的移植包。

## 已验证的边界

| 样本或组合 | 实测 | 原始记录 |
| --- | --- | --- |
| 晓星 MS-ST03 网友分享的 V39 包 | Vendor Android 13，SDK 和 VNDK 均为 33，平台标记 ums9230。包内标记与机主提供的芯片型号有出入，需真机核对 | [底层](ST03.md) · [型号](SOC.md) |
| 小米 X10A 2.11.3 | Android 9，API 28，九个镜像通过清单哈希校验。两层签名由包内系统公钥验证 | [固件及哈希](X10-OTA.md) |
| 小米 System + V39 Vendor | QEMU 在 SELinux 策略加载阶段失败。没有证据支持直接刷 Android 9 GSI | [组合测试](X10-OTA.md) · [HAL 加载](HAL-PIE.md) |
| 小米 System + 实验 Vendor | 已启动过的数据卷报告开机完成。关闭多次崩溃弹窗后，点按“软件更新”和“重新检查”均有记录 | [操作证据](X10-MENU.md) |
| 联网检查 | 放开虚拟机出站后，独立对照能解析域名但 TCP 连接被拒。代理路径有证书信任问题。未确认最新版本或 Android 版本 | [网络对照](X10-NAT.md) · [TLS 记录](X10-TLS-REQUEST.md) |

![小米原厂界面正在检查更新](logs/screens/later-checking.png)

## 离线复核

在 Linux 仓库根目录用已安装 Pillow 的 Python 3 执行以下命令。第一项交叉核对日志、触摸回执和截图，第二项用合成像素测试采集链路。两项均无需下载 ROM，也不会启动虚拟机或访问更新服务器。

```sh
python3 display/verify-menu.py
python3 display/test-capture.py
```

## 代码与资料

- [研究索引](INDEX.md)按问题收录各阶段报告。早期记录中的进度只适用于当时的实验组合。
- [设备采集](vendor-probe.sh)、[镜像分析](inspect_rom.py)、[OTA 解析](payload_io.py)与[签名验证](verify-x10a.py)用于核对样本。
- [hal](hal/)、[kms](kms/) 和 [display](display/) 包含接口、图形及画面采集实验。[check-probe](check-probe/) 包含虚拟板上的辅助程序。
- [lab-avd.sh](lab-avd.sh) 和 [lab-virtio.sh](lab-virtio.sh) 对应不同实验板。[logs](logs/) 保存阶段日志、哈希和截图。

完整启动依赖独立准备的内核、SDK、工具链、镜像与数据卷。先阅读对应报告及 [setup.sh](setup.sh) 和 [env](env) 的路径约定。仅克隆仓库无法重建原来的运行现场。原始固件见 [X10A 下载来源及摘要](X10-OTA.md)，第三方固件、缓存、账号会话、登录截图和临时授权材料不随仓库分发。发布历史已过滤早期搜索日志中的会话参数。

下一步应在允许官方域名直连且保留证书验证的网络中复测原厂客户端。硬件适配需先核对真机板号、分区及 VINTF，再对照 V39 的策略与服务依赖。
