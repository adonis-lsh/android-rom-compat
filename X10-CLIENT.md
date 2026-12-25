# X10A 原厂更新客户端启动实验

## 当前结论

没有获得高于 2.11.3 的固件响应。匿名检查曾返回 [HTTP 401](logs/ota-check.txt)，本轮转到运行原厂系统。两次实验均未看到完成开机或原厂更新程序发出查询的证据。未改写系统或原厂 Vendor，未伪造设备信息，也未关闭 SELinux。

## 实验结果

* 对照 [6.12 启动](logs/x10-data.txt)，原内核没有启用 CONFIG_MEMCG_V1。Android 9 的 init 尝试挂载旧式 memory 控制组失败，lmkd 反复退出触发重启。换用 Debian 6.1.176 ARM64，加入 virtio PCI、网络模块和临时可写数据盘。初次缺少块设备的[错误](logs/x10-61-first.txt)在加入 PCI 模块后消失。
* [6.1 原版组合](logs/x10-61.txt) 的 memory 控制组可用，eth0 链路就绪。190 秒测试超时退出 124，未重现 lmkd 导致的重启。多项条件同时改变，不能把结果完全归因于单个内核选项。SurfaceFlinger 多次收到信号 11，Zygote 被反复重启。虚拟网卡出现不能证明 Android 网络服务或 TLS 已经可用。
* [独立图形实验](logs/x10-gpu.txt) 只在临时 Vendor 副本内替换 64 位 EGL、Gralloc、HWC 和 libdrm，使用先前 QEMU 实验的 SwiftShader 与软件 HAL。virtio_gpu 已建立 fb0。图形分配器与合成器访问 card0 时出现 SELinux 拒绝，SurfaceFlinger 仍被重启。155 秒超时退出 124。尚不能把所有服务退出归因于同一原因。[原件散列](logs/x10-original-sha.txt) 与 [OTA 清单校验日志](logs/x10-ota.txt) 一致。
* 原厂更新 APK 声明 CheckUpdateActivity 可由外部启动。x10-client.py 使用正常 ADB 打开该页面，只读取该应用可见的版本字符串。不会点击安装或获取设备序列号。若页面有缓存，展示的版本不能证明发出了新查询。云端 ADB 连接列表为空，[本次在连接检查处停止](logs/x10-client.txt)。脚本尚未在真实设备上验证。

## 复现

在已有项目缓存和工具的环境中，先运行 bash kernel61.sh，再运行 bash vm-x10-61.sh x10a。图形对照需要预先完成 kms 的 SwiftShader 实验，再运行 bash x10-graphics.sh 和 bash vm-x10-61.sh graphics。两种实验均使用 QEMU user 网络及临时数据盘。原始镜像保留在 cache/x10a，临时数据盘退出时清理。

本轮清除了 64 个已解压的工具安装包，共 1,421,220,557 字节。保留原厂固件、提取工具、模拟器与相关实验缓存。

## 候选包快速核验

[快速核验记录](logs/x10-sdk.txt) 来自 python3 ota-sdk.py 加已知小米 CDN 直链。该脚本按 HTTP Range 读取 OTA 清单、校验所需压缩块、解析 ext4 根目录和 build.prop。2.11.3 实测只读 1,302,859 字节，属性文件 SHA-256 与完整解包结果一致。限指定域名和命名、浅层 ext4 extent 及支持的全量替换操作，不支持增量包或 EROFS。不能代替官方签名和整包完整性核验。

此前的[公开目录排查](logs/x10-indexes.txt)记录 91 条候选索引、86 次成功读取、7 种不同内容，无 X10A 匹配。后续已按要求转回原厂客户端路线。
