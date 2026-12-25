# Pie 双缓冲与独立 Gralloc 试验

沿用 [单帧实验](KMS.md) 的 ARM64 环境。只读 PHH v123 GSI，V39 libdrm.so 拷贝后逐字节核对。实验模块在 QEMU 临时 /vendor/lib64/hw 中加载，未写入任何固件。测试用到 Pie 的 libhardware 和动态链接器，未运行完整 Android。

## 操作与结果

- [早期试验](logs/flip-first.txt) 使用错误的导出标志 3，PRIME 导出失败。改用 Linux 的 O_CLOEXEC | O_RDWR 后两个缓冲区均成功导出。[第一次翻页记录](logs/flip.txt) 为未优化、同一描述符建立帧缓冲的早期版本。首次抓取也遇到文件未写完的问题，检测脚本已改为等待完整 PPM。
- [分离生产和显示](logs/flip-shared.txt) 使用两个独立打开的 DRM 文件描述符。生产方创建两块 4096000 字节缓冲区，显示端导入 DMA-BUF 后建立帧缓冲。每次等待 drmHandleEvent 返回匹配的序号令牌再复用缓冲区。编译器使用 -O2。两次定位测试后连续翻页 120 次。原有[单帧回归](logs/flip-regression.txt)通过。
- 按 AOSP [hardware.h](https://android.googlesource.com/platform/hardware/libhardware/+/android-9.0.0_r1/include/hardware/hardware.h) 和 [gralloc.h](https://android.googlesource.com/platform/hardware/libhardware/+/android-9.0.0_r1/include/hardware/gralloc.h) 的 LP64 布局编写独立实验模块。Pie hw_get_module 加载 HMI，打开 gpu0，验证 alloc、lock、unlock、free、close。覆盖非法格式、两槽耗尽、锁定期间释放、重复解锁和忙时关闭。
- [XB24](logs/gralloc-rgbx.txt) 创建帧缓冲失败，早期程序只记录 errno，不能据此确定具体原因。[AR24](logs/gralloc-ar24.txt) 创建成功但设置 CRTC 返回 EINVAL。改用 BGRA_8888 内存布局、忽略 alpha 的 [XR24 输出](logs/gralloc.txt)，测试图的 1024000 个像素全部匹配。仅适合已合成的不透明画面。
- [完整组合测试](logs/gralloc-flip.txt) 由 Gralloc 分配两块缓冲区，通过独立 DRM 描述符导入、翻页和回收。QEMU 抓取第 [1](logs/flip-1.png)、[2](logs/flip-2.png)、[122](logs/flip-122.png) 帧，在这些位置暂停 3 秒便于读取。只对三帧逐像素核对。FLIP 字段依序为令牌、帧缓冲 ID、DRM 序号、事件时间和来宾回调时间，后两项单位为微秒。

## 时序与边界

VirtIO GPU 的 drmWaitVBlank 返回 EOPNOTSUPP，所有翻页事件的 DRM 序号为零。内核未启用 VKMS。使用 CLOCK_MONOTONIC 定时器每 16666667 纳秒触发一次，合并到期次数单独记录。翻页事件只能证明完成通知，无法证明硬件 VSync、稳定 60 FPS 或无撕裂。[晓星驱动](logs/flip-sprd.txt) 有 vblank 相关符号，仍需实机确认。

Gralloc 仅支持实验中的 64 位单进程、两槽、800×1280、BGRA_8888、全屏 CPU 写入。不支持跨进程注册、同步栅栏和多图层合成。未实现 HWC2、未启动 SurfaceFlinger。后续优先验证带栅栏的交接与 Android 服务端 ABI。禁止直接把实验模块放进真机 Vendor。

## 复验

按 KMS.md 配置环境后在仓库根目录串行执行。每次启动独立 QEMU，使用同一个临时目录和监控套接字。

```sh
python3 kms/check.py
python3 kms/check-flip.py
python3 kms/check.py gralloc-test
python3 kms/check-flip.py gralloc-flip
```

本次组合测试的 120 次连续翻页覆盖 168 个软件定时周期，合并了 48 个周期。来宾回调间隔中位数 18.477 ms，最长 102.389 ms。这是虚拟机的一次观测，不能外推实机帧率。
