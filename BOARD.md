# 晓星 V39 硬件复用核对

先复用 Linux 通用接口和 Pie 已有前端。保留原内核及与其匹配的模块。老内核的 .ko 即使芯片同名，也不能由此推断能在 5.15 上加载。

## 板型证据

从 V39 压缩包只读提取 vendor_boot_a_EXT4补丁.img。基础 DTB 封装在 Android DT 表内，直接交给 dtc 报 incorrect magic，拆出单个 133343 字节 DTB 后 9 份 DTBO 均能分别合并。基础 model 为 1H10 SoC，各板型须结合 DTBO 和 ODM 区分。ODM 指向 CHUWI Hi10_XPro_Pad、ums9230_6h10。Vendor 声明 T616，与用户描述 T606 分歧，可能为共用软件配置。无法仅据此断言实机型号。

第 6 项 0x690000 为 6H10 Go，唯一含 GSL3670_FM961L6_CD634。常规 modules.load 中的 gsl3670_ts.ko 与节点别名吻合，另两种 Novatek 模块出现在校准和充电清单。合并成功、节点启用和模块列入清单均不能证明真机选择或外设在位。需读实际 /proc/device-tree、/proc/modules、输入事件能力和声卡列表确认。

| 硬件证据 | 建议与限制 |
|---|---|
| gpio-keys | 键码 114、115、116 与 Pie Generic.kl 和 V39 gpio-keys.kl 相符。另一个 583 在两表未匹配，Pie 582 才是 VOICE_ASSIST。先核实物理键用途。 |
| GSL3670 | 模块引用 input_register_device、input_set_abs_params、input_event。Pie EventHub 支持 evdev 多点输入。逻辑 800×1280，TP_MAX 720×1440，双轴反向。实测四角后再决定校准。 |
| JD9365DA FM961 候选面板、sharkl6 PWM | 本项列出四种面板，不能确定选中哪一个。init.md.rc 规定 /sys/class/backlight/sprd_backlight/brightness。Pie Lights 可对接板级亮度模块，量程读取 max_brightness。点亮背光不代表能合成画面。 |
| Mali、DPU、sprd-drm | gralloc.default 入口通过，含 fb 路径，不能代替实际 Mapper 4.0。Mapper 缺 libdmabufheap，Composer 缺 libbinder_ndk。 |
| SC2730、VBC、PDM、voice_wakeup | ODM audio_pcm.xml 的普通播放与录音为 sprdphone-sc2730，48 kHz 双声道，设备分别 3 和 2。保留 audio_route.xml、校准和 DSP。主音频缺 libbinder_ndk，USB 音频通过不说明内置扬声器或麦克风可用。 |
| SC2355 SIPC、Marlin | sprd_wlan_combo 与设备树吻合，init 有 nl80211。Wi-Fi 函数表入口和 ODM 蓝牙回调初检通过。需核对表大小、固件、电源时序、HCI 和实际收发。 |
| sensors.unisoc、sensorhub | 旧模块头通过，2.X 子 HAL 报 checkSubclass。具体传感器名单要等实机枚举。 |
| 摄像头 | 设备树中的多个 sensor 节点仅是候选。ODM 含 libcamsensor，加入后仍缺 libjsoncpp。Provider 同为 2.4 仍缺 mapper@3.0。 |
| 温度、振动、电源、定位 | 默认库能通过入口初检。Pie 有 thermal 和 vibrator 源码，应先核对 sysfs 节点。默认模块可能为空实现，未证明外设存在。 |
| SC2730 Type-C、SC27xx 电量计 | 对应内核模块在清单中，可考察 power_supply 和 USB 类节点。角色切换与健康服务仍需单测。 |

## 对照实验

用 PHH v123 的 Android 9 动态链接器，QEMU 2 GiB、无网络、只读 system。按 Pie 系统、VNDK-SP 28、VNDK 28、临时库目录的顺序搜索，从 V39 Vendor 和 ODM 收集补充库。31 个目标按位数分开统计，另有两个 Pie 自带 A2DP 对照均通过。不是系统服务启动或硬件测试。

原始 2/31 通过，14 个指针检查失败，13 个加载失败，2 个 Wi-Fi 探针段错误。Pie 支持实验性 RELR 标记，未识别新版标准标记。仅在 221 个临时 ELF 副本上转换三种动态表标记，逐文件核对其余字节未变。复测 18/31 通过，13 个加载失败。供体和晓星原始文件不变。这个结果只适用于本轮 V39 样本，与前轮 Android 11 供体的测试不可直接比较。

HMI 检查 id、methods 地址是否落在同一库。蓝牙检查三个回调地址。Wi-Fi 仅解析初始化函数符号。未调用硬件方法，未验证真实链接命名空间、权限、结构体大小及硬件操作。不要将实验库直接刷入。

## 复现和来源

先准备原有 QEMU、PHH、V39 解包环境和 clang-19、lld-19、dtc、fdtoverlay。将 vendor_boot 镜像置于 cache/st03/vendor_boot.img。先运行基线再运行临时副本实验。

```sh
source ./env
python3 board.py
bash hal/board-run.sh > logs/board-run.txt
bash hal/board-run.sh relr > logs/board-relr.txt
python3 hal/board-results.py
```

[板级记录](logs/board.txt) · [逐项对照](logs/board-results.txt) · [基线](logs/board-run.txt) · [复测](logs/board-relr.txt)

[Pie ELF 标记](https://android.googlesource.com/platform/bionic/+/android-9.0.0_r1/libc/include/elf.h#251) · [链接器](https://android.googlesource.com/platform/bionic/+/android-9.0.0_r1/linker/linker.cpp#3287) · [EventHub](https://android.googlesource.com/platform/frameworks/native/+/android-9.0.0_r1/services/inputflinger/EventHub.cpp#1240) · [Lights](https://android.googlesource.com/platform/hardware/interfaces/+/android-9.0.0_r1/light/2.0/default/Light.cpp#138) · [Pie 通用模块源码](https://android.googlesource.com/platform/hardware/libhardware/+/android-9.0.0_r1/modules/)
