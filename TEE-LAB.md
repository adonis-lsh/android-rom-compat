# X10A 虚拟板硬件接口复测

本次实装 QEMU 11.1.4、TF-A 2.12.1、OP-TEE 4.5、GICv3、SDHCI 和临时 eMMC。普通区 512 MiB，RPMB 区 4 MiB。虚拟板启动后，ARM64 Linux 6.12 与 5.10 都能识别 RPMB 字符设备、读取普通 MMC 扇区、通过 TEE_IOC_VERSION 查询 OP-TEE 并通过 TEE_IOC_SHM_ALLOC 分配 4096 字节共享内存。探针运行于切换 Android 根目录之前。

## 兼容边界

| 层次 | 已验证 | 仍缺少 |
|---|---|---|
| RPMB | Linux 注册 /dev/mmcblk0rpmb 字符设备 | 小米 rpmb_svc 引用 /dev/block/mmcblk0rpmb。未验证 Android 中的路径映射、协议或认证读写 |
| TEE | /dev/tee0 和 /dev/teepriv0 可见，普通客户端接口实测通过 | 联发科 libtz_uree 依赖 /dev/trustzone 和 /dev/tzmem，尚缺对应驱动和可信应用 |
| 晓星 MS-ST03 | 原厂设备树和 Vendor 声明展锐 Trusty、KeyMint 2.0 及 /dev/trusty-ipc-dev0 | 未进行晓星真机验证。不能将 OP-TEE 当作厂商可信环境 |
| Android | X10A 原始 System 只读挂载，加载实验 Vendor 中保留的原厂 SELinux 策略 | 未观察到开机完成或更新入口启动 |

OP-TEE 的实验构建明确提示可能不安全。仅使用空白虚拟介质与隔离数据副本，没有写入 RPMB 密钥、导入设备身份、修改原厂认证或降低 SELinux 策略。不能用于生产、刷机或登录真实账号。

## 实验记录

* QEMU 10 拒绝在该板上直接插入 eMMC，改用 Debian 的 QEMU 11 后实现原生枚举。启动初期的 SD 对照见 tee-612.txt 和 tee-android.txt。
* GICv2 配置下 OP-TEE 初始化异常，固件和虚拟板统一切换至 GICv3。5.10 曾将禁用的安全 RAM 作为普通内存分配，触发外部访问异常，见 tee-510-abort.txt。仅在 5.10 的设备树删除该节点的普通 memory 类型，保留安全属性和隔离。
* 最初加载地址 0x40200000 与 6.12 较大镜像的共享内存预留区发生重叠，见 tee-linux-final.txt。固件入口与加载器改为 0x44000000 后，tee-linux-relocated.txt 中警告消失。正常关机后 TF-A 输出 GPIO power off 提示。
* QEMU 11 运行 X10A 175 秒，串口观察到 Keymaster 退出 19 次、rpmb_svc 退出 17 次、netd 退出 5 次。此轮探针只查版本。Android init 在 netd 失败后重启 Zygote。日志存在限流，次数仅代表已记录事件。
* 网络模块对照中，第一次 libcrc32c 及依赖模块加载失败，提前结束。把网络模块放在 CRC 驱动之后加载，39 个模块的加载列表执行完毕，IPv4 的 nat、mangle、raw、filter 表已显示。netd 仍失败。5.10 的内核配置缺少 Android 4.4 实验内核中的 qtaguid 和 quota2，具体退出原因还需框架日志确认。
* 启动成功需看到系统完成事件。无证据证明仅补齐 TEE 或 RPMB 就能消除所有阻塞。下一步应使用与原厂 ABI 匹配的内核和板级服务，在设备原生可信环境上验证厂商接口。

## 复现

使用本项目已提取的 ARM64 6.12、5.10 内核及模块、BusyBox、Clang 19、LLD、dtc 和 VIRTIO-BOOT.md 中的测试盘。下载依赖的散列记录本次使用的字节。命令串行执行，Android 测试限时结束时返回 124。不要在同一模式并发运行。

```bash
bash tee-fetch.sh
bash build-tee.sh
bash tee-compare.sh
bash vm-tee.sh linux
LIMIT=67 bash vm-tee.sh android
NETWORK_MODULES=1 LIMIT=145 bash vm-tee.sh android
python3 tee-results.py logs/tee-linux-relocated.txt logs/tee-android-relocated.txt logs/tee-net-fixed.txt
```

[设备与原厂配置](logs/tee-compare.txt) · [结果摘要](logs/tee-results.txt) · [Linux 日志](logs/tee-linux-relocated.txt) · [Android 日志](logs/tee-android-relocated.txt)
