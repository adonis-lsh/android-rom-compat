# 旧 Android 用户空间与新 Vendor 的公开先例

GitHub 检索覆盖 phhusson/treble_experimentations、TrebleDroid 和全站公开项目。关键词包括 older GSI、newer vendor、libbinder_ndk.so、downgrade GSI、Android on Android。未找到 Android 9 System 原样接入 VNDK 33、FCM 7 且显示和音频通过测试的可复现案例。检索范围有限。

* [GsiBoot issue 2](https://github.com/Raed3300/gsiboot/issues/2) 的准备日志有 “binder_ndk compatibility (older GSI on a newer vendor)”。该报告中的 guest 在准备阶段失败，机型和系统也不同。只作问题定位参考，项目的安全机制处理不符合本项目要求，未执行。
* [Twoyi](https://github.com/twoyi/twoyi) 文档描述 Android 8.1 客体、Android 8.1 至 12 宿主。项目停更，内部 ROM 无法按该仓库从源码构建。
* [ReDroid](https://github.com/remote-android/redroid-doc) 提供 Android 9 镜像，支持 ARM64 和软件渲染。可用作 Linux 上的 Pie 对照，尚未确认晓星内核容器功能和 2 GB 内存余量。
* [Waydroid](https://github.com/waydroid/waydroid) 使用 Linux 宿主与定制 Android 镜像，参考容器架构。以上均未在本机部署。

## 与晓星 V39 的交叉检查

根据 logs/st03-vs-pie.txt 的 MISSING_BY_NAME 字段，45 个服务中 35 个存在同位数直接库名缺口，其中 32 个缺 libbinder_ndk.so（32 位 2 个、64 位 30 个），16 个只缺这一项。该统计不验证传递依赖、符号版本、命名空间或服务能否正常运行。

用 readelf --dyn-syms -W 读取 vendor/bin/hw/android.hardware.audio.service，确认其导入 ABinderProcess_setThreadPoolMaxThreadCount 和 ABinderProcess_startThreadPool，均要求 LIBBINDER_NDK 符号版本。简单复制同名库无法保证兼容。建议保留 13 端真实 HAL，先用隔离 Pie 客体测试虚拟显示、触摸和音频输出，再决定是否投入私有服务适配。
