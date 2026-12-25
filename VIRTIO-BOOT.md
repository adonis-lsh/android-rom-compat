# X10A 2.11.3 虚拟板启动排障

本实验使用 X10A 原始 System、以 X10A Vendor 为基础制作的测试副本和 Android QEMU 4.4 内核。没有使用 MS-ST03 真机或其 Vendor。虚拟板仅用于诊断，不能拿去刷机。

## 复现

按 X10-QEMU-UPDATE.md 建立基础镜像和一次性 boot-cache.ext4 后，依次运行以下命令。每次运行使用独立的 /data 副本。超时退出码 124 是主机停止观察的标志。

```sh
source ./env
sha256sum -c logs/x10-original-sha.txt
bash lab-virtio.sh
RESUME_LAB=1 LIMIT=390 bash vm-gold.sh 4.4 virtio >logs/virtio-boot.txt 2>&1
python3 lab-task-report.py >cache/goldfish/tasks.log 2>&1
BOOTCHART=1 RESUME_LAB=1 LIMIT=275 bash vm-gold.sh 4.4 virtio >cache/goldfish/chart.log 2>&1
python3 lab-summary.py logs/x10-resume.txt logs/virtio-boot.txt cache/goldfish/tasks.log cache/goldfish/chart.log
```

运行中可将对应 data.* 和串口日志路径作为两个参数传入 check-boot-events.py。在线观察 ext4 会遗漏尚未提交的变更。退出后用 bash lab-disk-review.sh 加对应的 resume-进程号.ext4 路径，脚本仅对临时副本回放日志。Bootchart 的时间戳和 CPU 计数保留原单位。只归档选定的进程统计和符号栈。

## 修改范围

* 沿用离屏合成和前次 DuraSpeed 配置。测试副本不再启动缺少硬件的 VPU、电量计初始化和红外服务。
* 移除测试副本中两个 ABI 的 MT8168 primary 和 r_submix 音频模块，保留默认 primary 模块。只验证进程稳定性，未验证实际出声、录音或回环。
* 使用 debug.sf.nobootanimation 跳过 GLES1 启动动画。仍无实体显示和触控。
* 校验原版镜像散列和预编译 SELinux 策略一致性。保留 Keymaster、RPMB、认证和 SELinux 限制。

## 串口和停机复核

| 事件 | 前次 540 秒 | 本次 390 秒 |
|---|---:|---:|
| vpud 收到 SIGSEGV | 93 | 0，未启动 |
| 红外 HAL 失败退出 | 99 | 0，未启动 |
| fuelgauged 正常退出后反复重启 | 98 次退出 | 0，未启动 |
| 音频 HAL 收到 SIGSEGV | 6 | 0 |
| audioserver 退出 1 | 6 | 0 |
| bootanim | SIGSEGV | 退出 0 |
| Keymaster 退出 1 | 99 | 72 |
| rpmb_svc 退出 255 | 97 | 69 |

两轮时长不同，不能直接用总次数下降判定问题缓解。Keymaster 和 RPMB 均仍约每 5 秒重试。thermal_manager 和 nvram_daemon 仍分别失败一次。对比 logs/virtio-baseline.txt 和 logs/virtio-disk.txt，10 个 tombstone 的 SHA-256 逐个相同，mtk_traces.txt 为空。自动提取的旧 vpud 栈源自基础数据盘。/data/system 仍有 17 项，更新器数据目录已有的两项也没有数量变化。

原厂 rpmb_svc 含 /dev/block/mmcblk0rpmb 和 libtz_uree.so 字符串，后者引用 /dev/trustzone、/dev/tzmem。实验内核未启用 MMC 和 TEE，QEMU 仅挂载了 virtio 块设备。普通磁盘不能提供原厂安全存储。日志只能确认服务持续失败及接口差异，无法由此断定 Keymaster 的具体失败点或 system_server 的等待对象。应在具备原生可信执行环境的受支持硬件上复核。不能将此结果直接外推为晓星真机启动结论。

## 观测边界

原厂策略拒绝从 Vendor 启动 /system/bin/logcat。独立诊断运行通过串口请求两次 SysRq-t，未得到线程栈。原厂 /init.rc 明确将 /proc/sys/kernel/sysrq 置零，保持不变。Bootchart 仅记录进程采样，不含 Java 调用栈。

275 秒 Bootchart 运行采到同一 system_server PID 988 共 444 次，末 80 次仅增加 7 个 CPU tick。三轮均由主机定时结束，均未观察到 sys.boot_completed=1 或 virt_check 启动。未进入更新页面，未获取 OTA 响应。即使后续开机成功，仍需验证原厂策略是否允许 Vendor 启动 am。可在用户已授权调试的原生设备上通过 x10-client.py 和正常 ADB 复核。
