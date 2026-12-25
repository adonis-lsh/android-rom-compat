# 从 Linux 接口构建 Pie Vendor 的先例

结论：值得验证输入、音频和基础显示。不能据此推定原厂内核已经具备全部接口。以下外部运行结果均为项目方记录。本次未在晓星启动其他项目。

## 直接相关的实现

* [台电 P30 硬件状态](https://github.com/xb-557/p30-mainline/blob/1374e7fc5e90056000dacb11056d57eab6f0714e0d635b3f1dd3f57f4aade64e/docs/status.md) 与 [板级 DTS](https://github.com/xb-557/p30-linux-build/blob/6bc4174363742645cd328e263d85584759c88254af28af97a981eedcb706f5d1/arch/arm64/boot/dts/sprd/ums9230-teclast-p30.dts) 对应 T606、GSL3670、SC2730 和 800×1280。作者报告显示、触摸、扬声器、麦克风和回环。使用改造的 7.1-rc1 主线内核、Panfrost 和 Linux 用户空间，面板不同。不能把其驱动直接装在晓星 5.15。两板 PWM 均为通道 2、周期 40000 ns，但触摸方向、坐标上限不同。
* [P30 UCM2](https://github.com/xb-557/p30-mainline/blob/1374e7fc5e90056000dacb11056d57eab6f0714e0d635b3f1dd3f57f4aade64e/device/root/usr/share/alsa/ucm2/conf.d/P30/HiFi.conf) 播放 0、录音 1。V39 ODM 普通播放 3、录音 2，另列四项 Sipa Audio Scene。不要直接套用 P30 配置，也不能仅凭 XML 确认实际功放数量。
* [POCO F4 音频 HAL](https://github.com/olzhas0986/munch-6.18/blob/0a313cb75eda7af518f3a11e15ca78bd4e342286/hal/audio/audio_hw.c#L256) 通过 TinyALSA 访问 mixer 和 PCM。[作者记录](https://github.com/olzhas0986/munch-6.18/blob/0a313cb75eda7af518f3a11e15ca78bd4e342286/docs/HANDOFF.md#L9) 用户验证扬声器。目标为高通和新内核，保留 DSP 固件依赖，仅参考音频代码。
* [KonstaKANG 树莓派 3](https://konstakang.com/devices/rpi3/LineageOS16.0/) 记录 Android 9 的 minigbm、drm_hwcomposer、Mesa 和 libdrm，触摸屏使用软件渲染。其内核、安全配置和 GPU 均不同。
* [AOSP Android 9 drm_hwcomposer](https://android.googlesource.com/platform/external/drm_hwcomposer/+/android-9.0.0_r1/drmresources.cpp#47) 默认打开 /dev/dri/card0，要求 universal planes 和 atomic。V39 模块导入 DRM 核心符号并不证明运行时满足全部要求。先只读核实实际连接器、模式、平面、格式、缓冲区导入条件；屏幕扫描输出与 Mali 硬件渲染分开验收。

## 本地验证

运行 python3 linux-interface-check.py，见 logs/linux-interface-check.txt。交叉检查 V39 的 sprd-drm、snd-soc-sprd-card 和 gsl3670_ts 模块导入符号及 ODM 音频路由。候选设备树和实际板型疑点见 BOARD.md。若不改变原厂内核，先验证 evdev 与 ALSA，再做单帧显示。只有确认真实接口后再决定哪些 Pie HAL 可以共用。未找到 X10A 原版 System 与 MS-ST03 原厂 5.15 组合的整机先例。
