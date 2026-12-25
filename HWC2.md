# Android 9 HWC2 客户端合成实验

本次实现的是可独立加载的实验 HAL，范围为单屏、两层协商、双缓冲、一次打开和关闭。只在 QEMU 运行。没有更新晓星或小米的镜像。

## 验证了什么

1. Pie 的 libhardware 通过 hw_get_module("hwcomposer") 从临时 Vendor 加载 hwcomposer.default.so，再打开 composer 设备。用 getFunction 查询 9 个入口。接口编号和调用约定参考 [AOSP android-9.0.0_r1](https://android.googlesource.com/platform/hardware/libhardware/+/android-9.0.0_r1/include/hardware/hwcomposer2.h)。测试驱动与 HAL 使用同一份手工声明的精简 LP64 头，因此仍需真正的系统客户端检验。
2. 测试驱动模拟两个请求 DEVICE 的逻辑层。validateDisplay 要求这两层改为 CLIENT，客户端读取建议并接受。检查错误显示和图层 ID、未验证就提交、未接受变更就提交等路径。处理过程没有调用真实 SurfaceFlinger。
3. 生产进程通过实验 Gralloc 分配两块缓冲区。CPU 把静态山景和移动的太阳、倒影绘制成一个不透明客户端目标。显示进程经 Unix 套接字取得 DMA-BUF 和输入栅栏。模块在 setClientTarget 时复制栅栏，调用方立即关闭自己的描述符。presentDisplay 经 V39 libdrm 原子提交整帧并返回输出栅栏。硬件未分别合成两个图层。
4. [色块试验](logs/hwc-bars.txt) 和 [山景试验](logs/hwc.txt) 各完成 122 次提交。山景试验中，显示进程循环前后文件描述符数均为 7，生产进程均为 9。第 2 次提交时延缓输入栅栏，确认 30 ms 内输出栅栏没有放行。QEMU 抓取的 [首帧](logs/hwc-test-1.png) 和 [阻塞期间](logs/hwc-test-held.png) 相同。独立 NumPy 实现还检查了 [放行后](logs/hwc-test-2.png) 和 [末帧](logs/hwc-test-122.png)。四个采样点各比较 1024000 个像素，未对其他帧做像素校验。
5. 首次山景校验发现 3 个像素不同，坐标 (74,917)、(292,917)、(46,1090)。C 端三角波在奇数周期的半周期处取值偏大。修正边界后按原标准复测通过。[原始 IPC 回归](logs/hwc-ipc-regression.txt) 继续检查 DRM 翻页事件。

## 限制与复现

使用已有 [IPC 实验环境](IPC.md)、Python Pillow 和 NumPy。依次在仓库根目录运行以下命令。

```sh
python3 kms/check-flip.py hwc-test
python3 kms/check-flip.py ipc
```

当前模块只适用于已知 800×1280、3200 字节行宽和受控的两槽句柄。未实现热插拔回调、VSync、完整显示配置、HIDL Composer 服务、跨进程 Mapper 或设备图层合成。Pie 对 V39 libdrm 的 RELR 标签警告仍在。不能把它直接刷入真机，也不能从该结果推断小米系统已启动。
