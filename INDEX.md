# 研究索引

[返回项目概览](README.md) · [查看实验日志](logs/)

## 硬件、Vendor 与候选固件

- [晓星 MS-ST03 1223 包的底层检查](ST03.md)
- [MS-ST03 芯片标注核查](SOC.md)
- [晓星 V39 硬件复用核对](BOARD.md)
- [晓星 V39 的驰为固件来源核验](CHUWI.md)
- [台电 P30 与晓星 MS-ST03 V39 的接口对照](P30.md)
- [UMS9230 旧 Vendor 样本](DONORS.md)
- [展锐芯片年代、旧固件和 Pie 加载验证](ROM-HUNT.md)

## 兼容方案与图形实验

- [Android ROM 通用兼容层 · X10A → MS-ST03](EARLY-RESEARCH.md)
- [旧 Android 用户空间与新 Vendor 的公开先例](github-compat.md)
- [从 Linux 接口构建 Pie Vendor 的先例](LINUX-CASES.md)
- [面向 Pie 的固定接口和独立硬件服务](HAL-BRIDGE.md)
- [UMS9230 Android 11 HAL 在 Pie 下的加载实验](HAL-PIE.md)
- [Android 9 用户空间通过 V39 libdrm 在 QEMU 显示单帧](KMS.md)
- [Pie 双缓冲与独立 Gralloc 试验](FLIP.md)
- [Android 9 HWC2 客户端合成实验](HWC2.md)
- [Pie 跨进程显示与显式同步](IPC.md)
- [Pie 原生 Composer 服务和 SurfaceFlinger 首次联调](SURFACEFLINGER.md)
- [通用 QEMU 的 Android 9 OpenGL ES 通路](GFX-GITHUB.md)

## 小米固件与原厂更新流程

- [智能家庭屏 10 固件核验](X10A.md)
- [X10A 2.11.3 全量 OTA 与晓星 V39 对照实验](X10-OTA.md)
- [X10A 原厂系统更新流程](UPDATER.md)

## 虚拟板启动与界面

- [X10A 2.11.3 原厂检查更新页面启动实验](X10-QEMU-UPDATE.md)
- [X10A 原厂更新客户端启动实验](X10-CLIENT.md)
- [X10A 2.11.3 虚拟板启动排障](VIRTIO-BOOT.md)
- [X10A 虚拟板硬件接口复测](TEE-LAB.md)
- [X10A 2.11.3 开机与更新实验](X10-BOOT-600.md)
- [X10A 原厂检查更新实测](X10-CHECK.md)
- [X10A 可见界面与检查更新](X10-DISPLAY.md)
- [实测 X10A 的“软件更新”和“重新检查”](X10-MENU.md)

## 更新服务器与网络条件

- [X10A 解除 QEMU 出站限制的实测](X10-NAT.md)
- [X10A 实验环境的 TLS 透传申请](X10-TLS-REQUEST.md)
