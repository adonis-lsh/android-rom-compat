# X10A 2.11.3 原厂检查更新页面启动实验

**结果：未进入更新页面，未取得新版本信息。** 最后一轮观察 540 秒，达到时限退出。串口没有记录 sys.boot_completed=1 或 virt_check 的启动。离屏方案无法提供可点击的画面。原厂 System 和 Vendor 散列及实验副本的 SELinux 策略已[核对](logs/x10-boot-integrity.txt)。

[启动事件统计](logs/x10-boot-events.txt) 中，最后一次运行未记录 netd、Zygote、SurfaceFlinger 退出，bootanim 收到信号 11。[退出记录](logs/x10-resume-exits.txt) 包括 Keymaster 99 次状态 1、vpud 93 次信号 11、音频 HAL 6 次信号 11。不能确认哪一项阻塞开机。退出后对临时盘副本恢复 ext4 日志再进行[离线检查](logs/x10-postcheck.txt)，更新程序目录只出现 cache 和 code_cache。崩溃记录为轮换文件，最后十份均为 vpud，无法证明此前没有其他异常。实验保留了 SELinux，未绕过硬件认证，未执行任何升级安装。

## 实验边界

目标是 Android 启动完成后打开原装 com.xiaomi.mico.romupdate/.CheckUpdateActivity。使用虚拟主板启动配置 [x10-check.rc](x10-check.rc)，在 sys.boot_completed=1 事件后，以普通 shell 用户请求已导出的 Activity。未调用执行更新入口。未提供设备身份、登录数据或原厂请求校验材料。此前的 [匿名 401](logs/ota-check.txt) 不计入原厂应用实验。

QEMU TCG，2 核，2 GiB，VirtIO 网络，空白临时数据盘。独立板级配置定义模拟器数据盘，并非 X10A 或晓星实机的存储配置。所有轮次均只读挂载小米 System。保留原厂 SELinux 强制执行策略。虚拟网络有链路不代表 Android 网络可用。没有实体面板或鼠标输入，离屏合成器只测试初始化和缓冲区提交，不输出可视帧。需要服务、Activity 和服务器响应分别确认各阶段。init 串口会限流，未出现的记录不能作为服务稳定运行的证明。

## 各轮结果

1. [Debian ARM64 5.10 原配对照](logs/x10-510-stock.txt) 加载 ashmem_linux，确认 /dev/ashmem 存在。原配 SurfaceFlinger 仍收到信号 11。
2. [内存显示](logs/x10-510-ram.txt) 用独立实验 Vendor 副本，接入 Android SDK Pie 的 gralloc.default.so、SwiftShader 和 [离屏 HWC](kms/headless.c)，不依赖 /dev/dri/card0。SurfaceFlinger 能发出启动 bootanim 的请求，动画本身收到信号 11。HWC 主机自测只覆盖显示回调、64 层和 CLIENT 合成协商。
3. [虚拟主板](logs/x10-510-board.txt) 与[检查入口配置](logs/x10-510-check.txt) 使用 Android init 挂载临时盘，加入网络模块。netd 退出状态 1，init 按服务定义重启 Zygote。内核报告 owner 匹配不支持 INPUT 以及 BPF 权限拒绝，具体退出原因未独立确认。e2fsck 访问临时盘受限，随后有成功挂载记录。
4. [Google Android 模拟器 4.4 内核](logs/x10-gold44.txt) 内置 ashmem、Binder 三设备、qtaguid 和 quota2。首次运行遇到 [VirtIO 盘号顺序差异](logs/x10-gold44-first.txt)，随后按设备大小校验。串口确认 netd、Zygote、SurfaceFlinger 和 bootanim 启动。厂商测试配置启动 logcat 被拒，未放宽权限。[动画堆栈](logs/x10-first-crash.txt) 指向 SwiftShader GLES1 getContext，[system_server 堆栈](logs/x10-system-server.txt) 显示系统已运行到 SystemServer.startBootstrapServices，随后在 DuraSpeedService.startDuraSpeedService 调用路径的 ART 解释器里收到 SIGSEGV。堆栈从虚拟机临时盘中提取，无法证明 DuraSpeed 是唯一原因。
5. [性能开关对照](logs/x10-gold44-lab.txt) 只在新的模拟器 Vendor 副本中将 persist.vendor.duraspeed.support 和 persist.vendor.duraspeed.app.on 从 1 调为 0。串口确认属性生效。临时数据盘写入了 [1280×800 显示状态](logs/x10-display-manager.xml)，[应用包缓存](logs/x10-package-state.txt)出现 70 条记录，包含 MicoRomUpdate、MicoLauncher 和 MicoSettings。原厂更新包已登记在 packages.xml 中。首次 310 秒运行仍未完成启动，未取得界面。临时盘中的 [系统时间](logs/x10-virtual-clock.txt) 从 1970 年开始，后续启动脚本加入宿主时间同步，并做了[独立验证](logs/x10-clock-test.txt)。
6. [已同步时钟的复测](logs/x10-resume.txt) 在上次数据盘副本上恢复文件系统日志后启动。[只读进度](logs/x10-resume-progress.txt) 来自运行中磁盘的目录统计，存在缓存和写入延迟。更新应用目录初始只有 cache 和 code_cache，两者均可能由包管理器创建，不能证明应用已运行。

## 复现

在先前 X10A 原件、SwiftShader 实验依赖和 Android SDK 样本已就绪的工作区中执行。每轮使用新的空白数据盘。脚本有超时限制，返回 124 只表示到达时限。

```sh
source ./env
bash kernel510.sh
SECONDS_LIMIT=110 bash vm-x10-510.sh x10a
bash ram-graphics.sh
SECONDS_LIMIT=180 bash vm-x10-510.sh ram
bash x10-virt-board.sh
SECONDS_LIMIT=210 bash vm-x10-510.sh board
LAB_IMAGE=updatecheck.img bash x10-virt-board.sh
SECONDS_LIMIT=205 bash vm-x10-510.sh check
bash vm-gold.sh 4.4
bash lab-performance.sh
KEEP_LAB=1 LIMIT=310 bash vm-gold.sh 4.4 lab
bash x10-package-state.sh
RESUME_LAB=1 LIMIT=540 bash vm-gold.sh 4.4 lab
cc -O2 -pthread kms/headless-test.c -o cache/x10a/test-sink
cache/x10a/test-sink
```

使用的内核来源是 Debian bullseye 的 linux-image-5.10.0-32-arm64 和 [Google 官方 qemu-kernel](https://android.googlesource.com/platform/prebuilts/qemu-kernel/+/refs/heads/android10-release/arm64/4.4/)。脚本校验下载散列。为控制磁盘占用，已移除可以重新生成的两份中间测试盘与已展开的 5.10 安装包。原件和本轮最新实验副本保留在 cache。

KEEP_LAB=1 仅在空的工作目录首次保留临时数据盘，若存在同名 boot-cache.ext4 会拒绝覆盖。RESUME_LAB=1 在复制的缓存上启动，保留独立的 resume-进程号.ext4。监测脚本接收本轮运行时的 cache/goldfish/data.随机后缀 路径。只读查看运行中的 ext4 目录可能出现不一致，最终应以停止后的复核为准。
