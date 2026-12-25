# Android 9 用户空间通过 V39 libdrm 在 QEMU 显示单帧

ARM64 原生程序用 Android 9 bionic 运行，动态链接晓星 V39 的原版 64 位 libdrm.so。使用 PHH v123 GSI 只读挂载并 chroot，内核来自 Debian ARM64 6.12.117，虚拟机配置 2 GiB、2 核、无网络。QEMU virtio-gpu-pci 负责显示。没有加载晓星内核模块，没有运行小米系统、SurfaceFlinger、HWC 或 Mali EGL。

[首次日志](logs/kms-first.txt) 显示 virtio-gpu-device 下未生成 /dev/dri/card0，打开失败 errno=2。设置现代 MMIO 传输后仍失败。切换 PCI 后出现 card0 和 renderD128。[成功日志](logs/kms-pci.txt) 和 [复验](logs/kms-repeat.txt) 保留了 Pie 链接器忽略三个 RELR 标签的警告，只能确认本次调用路径可运行。

程序查询 DRM_CAP_DUMB_BUFFER，选择 800×1280 模式，创建并映射 32 位像素缓冲区，CPU 写入色块与白色边框。调用 drmModeAddFB 和 drmModeSetCrtc 后，主机从 QEMU 显示端抓取 PPM，逐像素比对 RGB。每行 3200 字节，共 4096000 字节。两轮均通过 1024000 个像素的比较。[实际输出 PNG](logs/kms-frame.png)

[晓星驱动符号](logs/kms-sprd.txt) 来自 readelf -Ws 对 vendor_dlkm/lib/modules/sprd-drm.ko 的静态检查。存在 sprd_gem_dumb_create 和对 drm_gem_mmap 的引用。尚未确认真机是否开放缓冲区映射、DRM 主控权限、实际接线、格式或模式。实验使用传统 KMS，未覆盖原子提交、同步栅栏或多缓冲刷新。下一步应在同一虚拟环境验证双缓冲翻页及事件回调，再决定显示适配层设计。

在已备好仓库 env、cache/arm64、cache/raw、cache/tree、cache/st03 和 Pillow 的环境执行以下命令。仅在 QEMU 单连接器、单 CRTC 场景运行，程序会独占显示输出。

```sh
python3 kms/check.py
```

复验脚本在复制库后进行字节比对，生成 cache/kms.png。调试输出位于本地 Unix 监控套接字，测试结束后虚拟机关机。镜像和临时根文件系统不纳入 Git。
