# Pie 原生 Composer 服务和 SurfaceFlinger 首次联调

**服务已注册，SurfaceFlinger 未启动成功。** [最终串口日志](logs/sf-services.txt) 中 lshal 列出 Composer 2.1、Allocator 2.0 和 ConfigStore 1.0/1.1。SurfaceFlinger 读取配置，进入 RenderEngine 初始化。EGL_emulation 需要宿主 OpenGL ES 管道，当前 QEMU virt 与 virtio-gpu 未提供它。eglInitialize 失败后在 GLExtensions::initWithEGLStrings 路径收到 SIGSEGV，退出码 139，service check 未找到 SurfaceFlinger。尚无系统桌面、开机动画或实机点屏结果。

## 分步验证

| 实验 | 实际观察 |
|---|---|
| [基线](logs/sf-baseline.txt) 和 [限时 strace](logs/sf-trace.txt) | 只运行 Binder 管理器时缺少属性服务。hwservicemanager.ready 发布失败，限时内没有注册 SurfaceFlinger。 |
| [属性就绪](logs/sf-ready.txt) | 使用 AOSP Pie 的序列化器构建最小属性索引，隔离环境只接受 hwservicemanager 实际发布的就绪属性。通过 getprop 读回 true。没有 GLES 实现，SurfaceFlinger 退出 134。 |
| [旧模块](logs/sf-missing-function.txt) | SDK 原生 Composer 工厂报缺少 3 号函数 CREATE_VIRTUAL_DISPLAY，返回空指针。 |
| [扩充模块](logs/sf-factory.txt) | 工厂返回有效接口。HIDL 服务查询仍报 FAILED_TRANSACTION。 |
| [启用 SELinux 的内核](logs/sf-registered.txt) | QEMU 以 security=selinux 启动，Composer 注册成功。此时缺少 ConfigStore，SurfaceFlinger 等待服务。该实验没有完整 Android init 和厂商策略环境。 |
| [配置服务依赖](logs/sf-config-missing.txt) 与 [并发启动](logs/sf-order.txt) | 补入 SDK 的 libhwminijail.so 和配套 seccomp 配置后 ConfigStore 可运行。Allocator 先启动时，Composer 设置 CRTC 返回 errno 13。 |
| [按序启动](logs/sf-services.txt) | 优先启动 Composer 并轮询 lshal，然后启动 ConfigStore 和 Allocator。三者均可查。SDK 清单只声明 ConfigStore 1.0，查询 1.1 仍有清单警告。最终卡在 EGL。 |
| [独立显示回归](logs/sf-hwc.txt) | 另一次启动绕开完整系统服务，用 HAL 测试驱动检查 42 个入口、一次热插拔连接回调、122 次显示提交及栅栏和四次像素比对。此结果只覆盖测试驱动。 |

## 实验边界

从 [Google SDK 元数据](https://dl.google.com/android/repository/sys-img/android/sys-img2-1.xml) 定位 ARM64 API 28 r02，通过 Range 仅读取 ZIP 目录和 vendor.img 数据，验证该条目 CRC，解析 GPT 并提取 ext4。[镜像记录](logs/sf-sdk.txt) 不能代替全包校验。AOSP 参考代码的 URL 和 SHA-256 见 [来源](logs/pie-sources.txt)。

PHH v123 的 Android 9 System 和 V39 libdrm 保持原样。临时 Vendor 使用 SDK 的 manifest、原生服务、适配库和实验 HAL。仅在 QEMU 进程实验中设置库搜索路径。Pie 链接器仍忽略部分 V39 RELR 标签。新增日志接收器和属性监听器仅用于无网络的临时来宾，不能用作设备系统服务。

[Pie HwcHal.h](https://android.googlesource.com/platform/hardware/interfaces/+/android-9.0.0_r1/graphics/composer/2.1/utils/passthrough/include/composer-passthrough/2.1/HwcHal.h) 检查 43 个函数，其中 SIDEBAND_STREAM 仅在声明相应能力时要求。返回 42 个函数地址不代表功能完整。实验模块仅有单屏、两个客户端图层、固定尺寸 BGRA 和双槽。虚拟屏、硬件 VSync、RGBA 等不支持。部分图层参数由客户端合成，未实现通用 Mapper 注册和多进程 Android BufferQueue。服务注册不证明 HIDL 分配或合成请求已正常完成。

## 复现

沿用 [IPC](IPC.md) 和 [HWC2](HWC2.md) 的 cache、Debian ARM64 内核与工具链。额外需要宿主 g++、debugfs、curl。以下命令在仓库根目录执行。QEMU 正常关机的退出码与来宾 SurfaceFlinger 的状态分开记录。

```sh
bash kms/sf-setup.sh
bash kms/run.sh sf > cache/sf-current.txt 2>&1
python3 kms/check-sf.py cache/sf-current.txt
python3 kms/check-flip.py hwc-test
```

下一步先独立验证可在 ARM64 Android 9 运行的软件 EGL/GLES 驱动，包含 eglInitialize、建立上下文、离屏绘制和读回。再处理相应的图形格式、Mapper 和 VSync，最后重新运行原生 SurfaceFlinger。
