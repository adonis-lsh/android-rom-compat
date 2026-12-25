# UMS9230 Android 11 HAL 在 Pie 下的加载实验

**两款设备的完整音频和显示模块均未通过加载测试。** 已验证部分配套库可复用到符号解析阶段。并未执行硬件方法，不能推断驱动运行情况。

## 实验方法

QEMU system AArch64，Cortex-A76 TCG，2 核，2048 MiB，Debian ARM64 内核，无网卡，PHH v123 的 cache/raw 只读挂载。使用 initramfs 暂存独立库目录，chroot 到 Pie，使用其原生 linker/linker64 和 bionic。Clang 19、LLD 19 编译无启动文件的最小 ARMv7/ARM64 探针。每项独立进程，超时 5 秒。用 dlopen(RTLD_NOW) 加载，成功后查 dlsym，完整 HAL 查 HMI。动态加载可能运行构造函数。未调用模块入口、未发送指令。实验通过 LD_LIBRARY_PATH 选择依赖，未模拟完整 Android 服务、SELinux 域或真实链接命名空间。未修改 System、Vendor 镜像，未使用 X10A 原件或晓星实机。

两份样本为 RMX3511 和 P682LPN。音频为 lib/hw/audio.primary.ums9230.so，显示为 lib64/hw/hwcomposer.ums9230.so。两者均来自手机的 Android 11 固件。每种组合在两个样本的首个错误一致。

|组合|32 位音频首错|64 位显示首错|
|---|---|---|
|pie，仅 Pie 搜索路径|libtinycompress.so|libmemion.so|
|mixed，原供体辅助文件加晓星所选依赖|libbinder_ndk.so|libbinder_ndk.so|
|donor，改用供体 Vendor 库|libbinder_ndk.so|libbinder_ndk.so|
|extended，增加供体 System 的 Binder NDK、Power 和运行时辅助库|libaudiomiscctl.so 要求 sp_report_stack_pointer|hwcomposer 要求 sp_report_stack_pointer|
|utils，再优先使用供体 libutils.so|libutils 要求 SetTaskProfiles|hwcomposer 要求 GraphicBuffer::lock(unsigned int, void**, int*, int*)|

这里均为首个加载错误，不是完整缺口清单。Pie 的 libutils 没有导出 android::sp_report_stack_pointer()，两份供体的 libutils 导出该符号。显示端即使声明 Composer 2.1，底层 C++ 图形接口也与 Pie 有差异。晓星 libatci 和 libpowerhal_cli 均依赖 libbinder_ndk；供体版 libpowerhal_cli 仍依赖该库。音频链通过 libaudiomiscctl 加载它。

## 独立验证

* 4/4 对照通过。两个位数均能解析 liblog 的 __android_log_print 和 Pie 自带 audio.a2dp.default.so 的 HMI。
* 两台各 4/6 配套库通过。libtinycompress、libalsautils、libmemion、libdrm 可加载并定位指定导出函数。libpowerhal_cli 报 sp_report_stack_pointer，libatci 关联的 radio HIDL 库报 IBase::linkToDeath。
* 额外 4 项音频诊断。显式把 Pie libhidltransport、libhwbinder 链进探针仍报 linkToDeath。将 libatci 和两库放入同一共享对象依赖组，错误前进到 BnHwBase::checkSubclass。未用空实现代替缺失函数。
* 当前 20 项完整 HAL 加载均返回 2，失败点为 dlopen。建议优先单独验证 Pie 图形缓冲区布局、像素格式、同步栅栏与晓星内核接口。音频建议单测 PCM 路由和 DSP 所需配置。暂不建议把手机的整套 Vendor 写入晓星。

## 复现

复用仓库早期 QEMU、PHH Pie、V39 解包及 donors.py 样本。在仓库根目录安装或准备 clang-19、lld-19、cpio、curl、Python 3 及 vm.sh 依赖后执行以下命令。新增 38 个依赖按 Git 提交固定来源并核对散列。供体二进制不入库。

```sh
bash hal/run.sh > cache/serial
python3 hal/summarize.py cache/serial
```

[最终串口记录](logs/hal-test.txt) · [早期未补齐 radio 库时的记录](logs/hal-before.txt) · [附加依赖散列](logs/hal-deps.sha256) · [供体来源](DONORS.md)
