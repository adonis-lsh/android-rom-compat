# 展锐芯片年代、旧固件和 Pie 加载验证

[Android 9 正式发布](https://android-developers.googleblog.com/2018/08/introducing-android-9-pie.html) 为 2018-08-06。下表按资料能支持的精度记录，芯片、整机公布和固件编译日期分别判断。未获得展锐原始发布公告，芯片时间为二手资料。机型仅指列出的芯片版本。

|芯片|时间线及机型|
|---|---|
|[T606](https://nanoreview.net/en/soc/unisoc-t606)|2021 年 9 月。[Moto E20](https://www.gsmarena.com/motorola_moto_e20-11072.php) 2021-09-15 公布、[三星 A03](https://www.gsmarena.com/samsung_galaxy_a03-11244.php) 2021-11-26、[Nokia G21](https://www.gsmarena.com/nokia_g21-11356.php) 2022-02-14，首发系统均为 11。|
|[T616](https://nanoreview.net/en/soc/unisoc-tiger-t616)|2021 年。NanoReview 列 1 月，[芯片表](https://en.wikipedia.org/wiki/List_of_UNISOC_processors) 列第三季度，不确定具体日期。[C35](https://www.realme.com/in/realme-c35/specs) 于 [2022-02-10 公布](https://www.gsmarena.com/realme_c35-11353.php)，另有 [Pad mini](https://www.realme.com/global/realme-pad-mini/specs)。|
|T612|芯片表列 2022 年一季度。[C30](https://www.realme.com/in/realme-c30/specs)、[C31](https://www.realme.com/in/realme-c31/specs)。|
|[T610](https://nanoreview.net/en/soc/unisoc-tiger-t610)、[T618](https://nanoreview.net/en/soc/unisoc-tiger-t618)|2019 年。分别参考 [C21Y](https://www.realme.com/in/realme-c21-y/specs)、台电 M40 和 [Tab A8 2021](https://www.gsmarena.com/samsung_galaxy_tab_a8_10_5_(2021)-11265.php)。UMS512 系与 UMS9230 系的 GPU 和板级资源有差别。|

V39 Vendor 的 ro.soc.model=T616，ODM 为 CHUWI Hi10_XPro_Pad。用户实机描述 T606，尚未确定实际硅片。因此本次按平台及外设接口双重筛选。GitHub 以 ro.board.platform=ums9230 配合 ro.vendor.build.version.sdk=28 或 29 未命中可核实的原生 Vendor。公开目录检索也未找到该组合。不能据此证明不存在。

## 取样与复测

运行 python3 rom_hunt.py，按固定提交或构建分支从 GitHub 和 Android Dumps 获取 12 个构建的 72 个文件。包含 Vendor 属性、策略版本、设备清单、音频配置、32 位主音频和 64 位 Composer。并非完整刷机包。社区拆包未认证厂商签名。详见 [逐文件 URL 和散列](logs/rom-fetch.txt) 和 [实际版本和 PCM 对照](logs/rom-compare.txt)。

* [A1 Alpha P963F01D](https://github.com/Hadenix/zte_p963f01d_dump) 为 SC9863A。指纹 Android 9、首发 API 28、策略 28.0、FCM 3。音频 4.0、Composer 2.1、Mapper 2.0，audio_hw.xml 设备名 sc8830-audio。供 Pie 对照。
* [台电 M40](https://dumps.tadiphone.dev/dumps/teclast/m40_eea/tree/) 和 [UMS512 三个构建](https://dumps.tadiphone.dev/dumps/sprd/ums512_1h10/refs/) 均为 SDK 29，SC2730 普通播放 3、录音 2 与 V39 对应，播放 format=3 与 V39 的 0 不同。38414/52215 编译于 2020 年，09411 编译于 2022 年。同名声卡不能保证混音控制、DSP 固件或线路一致。
* [三星 A03](https://dumps.tadiphone.dev/dumps/samsung/a03/refs/)、[G11](https://dumps.tadiphone.dev/dumps/nokia/sct_sprout/refs/)、[G21](https://dumps.tadiphone.dev/dumps/nokia/scp_sprout/refs/) 均取得 SDK 30 构建。与 RMX3511 等 UMS9230 样本一样，音频普通设备号为 5/4，不能直接套 V39。

运行 bash hal/legacy-run.sh 复用原有 Pie 实验室。每个目标单独 chroot 进程，隔离于 QEMU，无网络，只读 Pie 分区。先找 Pie 的系统与 VNDK 28，再从对应固件补 Vendor 依赖。仅检查 dlopen、HMI、id 和 methods 地址归属。[依赖获取记录](logs/legacy-fetch.txt) 包含 G11 Vendor 路径的 404，未补入更高版本 System 库。[串口记录](logs/legacy-run.txt) 中两个 Pie 对照均成功。A1 两项成功，M40 和 09411 音频均缺 getOrCreateCachedBinder、显示缺 GraphicBuffer::lock，G11 两项均缺 libbinder_ndk.so。未调用硬件方法或刷机。

## 源码选择

1. [展锐 Whale 音频](https://github.com/zhangye/vendor_sprd_modules_audio/blob/059714f9f094efb6cd0bbfb5e1454b04abc77925/whale/audio_hw.h#L248) 明列 sprdphonesc2730 的 VBC、codec 和 DMA 路径。audio_control.h 读取 vendor 或 system 下的 audio_pcm.xml，晓星音频 ELF 字符串指向 /odm/etc/audio_pcm.xml 和 /odm/etc/audio_route.xml。需先验证 XML 解析、FE_device 和真实混音路由；未验证源码能编译成适用的 Pie HAL。
2. [UMS512 设备树](https://github.com/iscle/android_kernel_unisoc_ums512/blob/9d88b309b1eaf38f7bdf910f094af530d3178fe7/arch/arm64/boot/dts/sprd/sprd-sound-fe-be.dtsi#L45) 和 [UniXNU 的 Moto E32 文档](https://github.com/UniXNU/UniXNU/blob/ccd2dc1b4e25d518e007812f39ce375164c8cebe/docs/devices/hawaii.md#L455) 都提到 sprd,vbc-v4-codec-sc2730，V39 用 unisoc 前缀。后者是项目设备记录，不能当作 Android 9 启动证明。
3. [展锐 HWC2](https://github.com/zhangye/vendor_sprd_modules_hwcomposer/blob/1c123049cf763ad81316761cf06e08ed9b10a3cd/v2.x/Android.mk#L158) 有 DRM 构建路径。[讯飞 C10](https://github.com/Evarentha/android_vendor_iflytek_istudy_c10/tree/61dda4f57bd85d0f135d9848bde3828d982448be) 提供 Android 9 与 5.15.178 的兼容头和 HWC、GSP、DPU 源码，目标为 ROC1，并非 UMS9230。仅作接口移植参考，各文件许可须单独核对。未确认可直接使用的 Pie Mali-G57 用户态驱动。
