# 面向 Pie 的固定接口和独立硬件服务

目标是只支持一组 Pie 前端和一组晓星 V39 后端。没有找到 Android 9 原版 System 直接驱动 VNDK 33 设备的通用转换器。以下基于源码和项目作者记录，未在晓星运行第三方项目。

## 可借鉴的实现

* [Xperia 10 IV 案例](https://github.com/smatkovi/sfos-waydroid-hybris#how-gpu-mode-works) 作者记录 Android 15 Vendor、Sailfish OS、LineageOS 20 Waydroid 客体。独立 Binder 设备、HALIUM Vendor 和宿主图形栈组合。其 [核心库清单](https://github.com/smatkovi/sfos-waydroid-hybris/blob/main/container-core-libs.txt) 将 libutils、libui、libhidlbase 等留给客体，但仍需处理 libc++。客体能使用 Mapper 4.0。Pie 的 Mapper 2.x 和展锐 Mali 环境不能直接复用该图形路径。
* [LineageOS 音频构建](https://github.com/LineageOS/android_hardware_interfaces/blob/lineage-20.0/audio/core/all-versions/default/Android.bp) 从共享实现按宏生成 2.0、4.0、5.0、6.0、7.0 和 7.1。属于编译期复用。只需面向 Pie 时可以选择固定 4.0 前端。
* [Waydroid 音频](https://github.com/waydroid/android_hardware_waydroid/blob/a575cfcc12ab79a122844218f2c6df5bd208cca0/audio/audio_hw.c#L173) 用 ALSA pulse 输入输出，[设备构建](https://github.com/waydroid/android_device_waydroid_waydroid/blob/2234f4b75220be7065546a2a23f9a4091b8c77d4/device.mk) 单独选择 audio.primary、hwcomposer 和 gralloc。适合参考音频流边界。晓星没有被验证具有 PulseAudio 宿主。
* [Pie 音频默认实现](https://android.googlesource.com/platform/hardware/interfaces/+/android-9.0.0_r1/audio/core/all-versions/default/include/core/all-versions/default/DevicesFactory.impl.h#84) 使用 hw_get_module_by_class 和 audio_hw_device_open。[Pie HwcLoader](https://android.googlesource.com/platform/hardware/interfaces/+/android-9.0.0_r1/graphics/composer/2.1/utils/passthrough/include/composer-passthrough/2.1/HwcLoader.h#62) 使用 hw_get_module 并在需要时适配旧设备。这种适配有方向限制。

## 本地证据和下一步

python3 hal/module_info.py 读取 ELF 动态符号 HMI 所在 PT_LOAD 的前八字节。见 logs/hal-modules.txt。两个 Android 11 样本和晓星原版模块的头字段在各自类别内相同。晓星音频实现导入 hw_get_module_by_class，Composer 服务导入 hw_get_module。头字段无法说明 open 返回的设备函数表、数据布局和二进制依赖兼容。先前完整 HAL 的加载记录见 HAL-PIE.md。

建议使用独立 Vendor 目录内的 Pie 兼容模块，保留两端各自的动态库、服务和 SELinux 约束。统一传输协议只承载必要数据。音频先验证单向 PCM 环形缓冲、协商采样率和断流恢复。显示先验证 CPU 缓冲和同步，再研究跨进程图形缓冲区。不要直接跨进程传 C++ 对象和指针。真实音频路由、麦克风阵列、硬件显示和 2 GB 内存开销仍需实测。是否能只运行最小硬件服务集合也待验证。
