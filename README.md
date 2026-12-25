# Android ROM 通用兼容层 · X10A → MS-ST03

## 研究结论

[小米 X10A 固件核验与型号证据](X10A.md)

[晓星 V39 镜像实测](ST03.md) 已确认 Android 13 Vendor、VNDK 33、目标 FCM 7、平台策略 33.0。与所测 Android 9 GSI 存在多项不匹配，不建议直接刷入。以下早期记录中的取件状态以此更新为准。

目前只验证了 Android 9 对照镜像的部分进程、Binder 查询和第一阶段 init。**没有证据证明 X10A 能在 MS-ST03 上启动。** 优先验证策略、服务管理和显示通路。暂不建议刷机。此仓库是实验工具与研究记录，尚无可部署的兼容层。

### 目标材料缺口

访问了[小米下载页](https://www.mi.com/service/mirom/)，返回的 HTML 未命中 X10A 或家庭屏。百度和 DuckDuckGo 返回验证页，Google 返回跳转提示，Bing 本次无结果。GitHub README、问题检索找到[型号记录](https://github.com/idootop/mi-gpt/issues/92)，以及其他音箱的 OTA 工具，未找到可核实型号、来源和完整性的官方包。没有使用需账号、设备令牌的接口。详见 logs/search、catalog、refs 和 refs2，首次 GitHub issues 查询 422 后加 is:issue 重试。搜索范围有限，不能推断官方包不存在。

没有 X10A 原件，不能给出其散列、解包结果、Android 版本、ABI、VNDK、分区、私有接口或启动结论。Android 9 是用户提供的目标信息。早期实验未接入 USB 设备或晓星固件，T606、2 GB、Android 13 和 GSI 支持等均按用户描述。未读取实机、刷写、修改 APK、关闭安全机制或测试账号。

下一轮需要 X10A 官方完整 OTA 或原厂 system 及配套 boot、vendor、product（如有），以及 MS-ST03 原厂固件或授权 ADB 采集。先核对官方来源、签名和 OTA 元数据，区分完整包与增量包，保存原件散列。对双方提取的分区做 VINTF 双向核对并用对应版本 checkvintf 验证，包含 ODM、product、system_ext 片段和内核配置。不得仅凭系统版本推定 vendor target-level、VNDK 或 ABI。collect.sh 只读采集指定属性、分区链接、服务、策略版本和 VINTF，需在已授权单设备主机执行，尚未真机测试。分享前检查输出，不需要账号、令牌或 userdata。

## 实际样本和执行记录

[PHH v123 ARM64 AB vanilla nosu](https://github.com/phhusson/treble_experimentations/releases/tag/v123) 是社区 GSI，userdebug/test-keys。下载 451315244 字节，xz 解压后用 simg2img 转为 2 GiB ext4，并以 debugfs 读取。logs/images 内为本次 SHA-256，散列用于复现，未验证发布者签名。

| 文件 | SHA-256 |
|---|---|
| pie.xz | e36456ef5fa2c13501ef6a60df890b06cebbd046434006534bf8827cbe423fcb |
| pie 稀疏镜像 | 2003d41b8caa184f9653297ac86119f4c873b72545be99ca78943ce19e0c6449 |
| raw 实验前后相同 | 5aa753b6f573238964b76d4cf1994c46a48632c9c81784f2c390855db9d56d2b |

logs/root 可见根目录 init、system 和 vendor 挂载点，属于 system-as-root 单镜像，无法据此推断真机槽位或 super 布局。提取副本因普通用户权限无法恢复属主，仅供静态分析。虚拟机直接只读挂载 raw。

logs/inventory 显示 SDK 28，Android 9，arm64-v8a、armeabi-v7a、armeabi，有 VNDK 和 VNDK-SP 26、27、28 目录。未确定运行时 Vendor 选择。解析到 13 个 framework manifest HAL 条目、46 条 system/etc/init 服务声明、145 个 system/bin 顶层非符号链接 ELF。32 位 audioserver 直接依赖 libaudioflinger、libaudiopolicyservice 和 libhwbinder，64 位 SurfaceFlinger 依赖 allocator@2.0、configstore 和 libhidltransport，app_process64 需要 libandroid_runtime、libbinder。直接 DT_NEEDED 在相应顶层库目录均找到同名路径。未验证符号版本、传递依赖、dlopen、命名空间和服务是否可用。不能据 ARM64 CPU 推定 32 位服务能运行。

### 隔离启动

Debian 13 x86_64 无 KVM。QEMU 10.0.13 不识别 cortex-a75（logs/cpu-error），改用 virt、TCG、双核 Cortex-A76、2048 MiB、Debian ARM64 6.12.117、无网卡、只读 virtio 块设备。没有模拟展锐 GPU、音频、触屏、TEE 或真实启动链。BusyBox initramfs 先在 chroot 探测，再 switch_root 执行镜像原有 /init 为 PID 1。预检与 Android 正常启动生命周期不同。

| 日志 | 条件 | 实测终点 |
|---|---|---|
| logs/vm | 默认内核安全模块配置 | 找不到 /sys/fs/selinux/null，请求 recovery |
| logs/selinux | 内核启用 SELinux | 第一阶段跳过缺失的设备树 fstab，缺 /vendor/etc/selinux/plat_sepolicy_vers.txt，策略加载失败 |
| logs/lab28 | 临时 tmpfs 仅提供版本文本 28.0 | 内核 policyvers=33，secilc 只接受 15–31，退出 1 |
| logs/lab33 | 同样仅提供版本文本 33.0 | 同一编译器报错，重启至 recovery |

后两组没有完整 Vendor 策略。平台映射版本与内核二进制策略格式是两个变量。[Pie init 源码](https://android.googlesource.com/platform/system/core/+/android-9.0.0_r1/init/selinux.cpp) 读取 security_policyvers() 作为编译目标，另用 Vendor 版本选 mapping 文件，见 logs/aosp-init。实测与该路径相符。不能把失败归因于文本 33.0，也不能认定晓星内核返回同值。样本只有 26.0、27.0、28.0 映射，仍需核对完整策略及预编译策略匹配条件。

toybox uname -m 输出 aarch64，linker 和 linker64 输出帮助，均退出 0。Binder 未加载时 servicemanager 退出 255。加载 binder_linux 并创建三类节点后，限时探测退出 143（由测试终止）。另起管理进程后 service list 返回 0，显示 Found 0 services。hwservicemanager 报属性协议回退后被限时终止。未证明 HAL 注册、Zygote、system_server、桌面或硬件工作。QEMU 退出码不能代替开机成功判定。

## 接口风险和独立适配方案

按 [VINTF 匹配规则](https://source.android.com/docs/core/architecture/vintf/match-rules)，设备清单与框架矩阵、框架清单与设备矩阵都要匹配。对照 GSI 最高编号为 FCM 3。若晓星声明 target-level 7，该样本没有对应矩阵。下表来自 AOSP android-9.0.0_r1 FCM 3 与 android-13.0.0_r1 FCM 7（原始链接和散列在 logs/refs2）。两列都是框架要求，不能当成两台设备提供的接口。optional 表示矩阵该条目可选。

| 接口 | FCM 3 | FCM 7 | 验证重点 |
|---|---|---|---|
| audio | HIDL 4.0 必需 | HIDL 6.0 或 7.0–7.1 必需 | 配置、流、录放、路由和时钟 |
| graphics.composer | HIDL 2.1–2.2 必需 | HIDL 2.1–2.4、AIDL composer3 v1 各可选 | 实例、缓冲区、同步栅栏、受保护内容 |
| health | HIDL 2.0 必需 | AIDL v1 必需 | 回调、单位、死亡通知 |
| camera.provider | HIDL 2.4 可选 | HIDL 2.4–2.7、AIDL v1 各可选 | 实例名、元数据和权限 |

[PHH Pie](https://github.com/phhusson/device_phh_treble/blob/android-9.0/base.mk) 与 [TrebleDroid 13](https://github.com/TrebleDroid/device_phh_treble/blob/android-13.0/base.mk) 都集成 overlay、vndk-detect、vndk.rc。可复用探测和设备差异配置思路。其构建会向系统安装文件，直接照搬会改变原镜像。[VNDK](https://source.android.com/docs/core/architecture/vndk) 涉及 Vendor 进程可见的库及链接命名空间，旧框架无法保证提供新版 Vendor 所需运行时。不能只复制同名 so。若宿主依赖 APEX、linkerconfig 或特定服务启动顺序，应把这些依赖留在 Android 13 一侧。

[UniXNU](https://github.com/UniXNU/UniXNU) 将共享构建、OS 配置、UEFI 加载器、内核补丁和驱动组件分开。这里借鉴职责划分，保留晓星启动链和内核。建议独立仓库分三部分实施。

1. 宿主保持原厂 Vendor、HAL、服务及其策略。用签名可接受的独立启动组件挂载只读 System，开机前后复核散列。先确认内核命名空间、独立 Binder 域及 SELinux 策略能否合规承载第二套用户空间。挂载命名空间本身不能隔离 Binder 管理器或全局 SELinux 策略。
2. 为 Pie 提供隔离的属性、数据目录及服务发现。只在清单和运行观测确认差异后实现独立进程代理。先试 health，再做图形和音频。验证调用者身份、权限、FD 所有权、死亡通知及延迟，避免两边同时直接控制同一 HAL。保持 AVB 和 SELinux enforcing。若原厂信任链不允许独立组件或缺少隔离能力，记录阻塞，不伪造认证或设备身份。
3. X10A 配置单独列出私有 Binder、JNI、系统签名权限和设备服务。账号与硬件证明须使用官方支持路径。2 GB 内存下测量双框架 PSS、LMKD、冷启动及音视频峰值。若双框架不可驻留，先验证最小宿主依赖集合能否工作，再决定是否继续。

### 粗估工作量

以两套完整固件、可调试真机、合法部署路径和熟悉 AOSP 的工程师为前提，单位为人周。按首台设备可交互原型估算，未经排期验证。

| 工作 | 人周 | 验收依据 |
|---|---:|---|
| 固件清点与双向接口核验 | 1–2 | 双方可追溯清单、差异和散列 |
| 启动、策略和 Binder 隔离 | 3–6 | enforcing 下两侧服务无冲突，Zygote 可启动 |
| 链接环境及框架服务 | 3–6 | system_server 稳定，核心服务可查询 |
| 图形与输入 | 4–8 | 首帧、触控、休眠恢复 |
| 音频、网络及设备服务 | 4–10 | 实际录放、联网和关键交互 |
| 内存与回归 | 2–4 | 2 GB 下多轮冷启动和持续运行 |
| 合计 | 17–36 | 不含量产、摄像头完整适配或第二机型泛化 |

若私有服务要求原厂专属密钥或硬件，投入更多工时也未必可达目标。第一轮建议只投入清点和启动验证，达到验收条件后再投入多媒体。

## 复现

在全新 Debian 13 amd64 目录、普通用户、约 10 GB 可用空间，准备 Python 3.11+、curl、dpkg-deb、binutils、xz 和常用 shell 工具。Debian 滚动更新可能改变依赖版本，原版本及散列在 logs/packages。fetch.py 对照 HTTPS 获取的 Packages 索引核验 deb，未独立验证索引签名。原始固件与工具不入 Git。

```bash
bash setup.sh
bash vm.sh first >cache/first.log 2>&1
bash vm.sh >cache/selinux.log 2>&1
bash vm.sh lab28 >cache/lab28.log 2>&1
bash vm.sh lab33 >cache/lab33.log 2>&1
python3 verify.py
```

依次运行，避免争用同一个 initramfs。verify.py 检查仓库所存实测日志及存在时的 raw 散列，新日志在 cache 中，需另行比较。静态扫描可用 python3 inspect_rom.py 解包后的system目录。公开检索脚本 search.py 需 beautifulsoup4，catalog.py 和 refs.py 使用标准库及 curl。不要以 root 处理来源未知的镜像。

## MS-ST03 1223 版补充核验

已通过夸克提取码读取目录。下载及预览要求登录，见 logs/ms-st03-share.txt。网友包文件名不足以证明该包包含 Vendor，也不能说明当前机器使用哪个版本。

已授权 ADB 的终端可执行以下命令（Windows 使用 cmd，Linux/macOS 使用 shell）。

```sh
adb shell sh < vendor-probe.sh > ms-st03.txt
```

脚本只读取硬件和兼容性相关配置，已做 sh 语法检查，未做真机运行。返回空项或权限错误时保留原文。ro.vendor.build.version.sdk 表示 Vendor 构建 SDK，ro.vndk.version 表示运行环境中选定的 VNDK，manifest target-level 表示设备面向的 FCM。三个数值分开核实。优先对照 /vendor/build.prop，防止第三方系统属性覆盖影响判断。

本仓库 PHH Pie 对照样本只有 legacy、1、2、3 的矩阵和 26.0、27.0、28.0 的策略映射。更高的设备 target-level 或未覆盖的策略需求均需先解决，再评估启动。低于或等于 3 也无法仅凭版本保证启动。应复核实际 HAL 实例、内核位数兼容、文件系统、分区容量和验证启动要求。未获得真机或镜像证据前不推荐直接刷入。

[晓星 ST03 实际取件和设备树分析](ST03.md) 更新了前期固件获取状态。

[Android 11 音频和显示 HAL 在 Android 9 的动态加载实测](HAL-PIE.md)

[设备树、硬件复用和 V39 原生库加载对照](BOARD.md)

[芯片时间线、旧版固件和 Pie 加载结果](ROM-HUNT.md)
