# X10A 解除 QEMU 出站限制的实测

仅本轮显式设置 LAB_NAT=1，QEMU 用户态 NAT 使用 restrict=off，未加 guestfwd 或 hostfwd。云平台原有网络策略及 Android 的证书验证均未修改。使用合成实验卷的临时副本及只读 System。没有连接真机、刷写固件或触发安装。未指定此开关时 SDK 实验板仍沿用隔离默认值。

| 测试 | 结果 |
|---|---|
| [相同 Goldfish 4.4 内核和 VirtIO 的无盘 DNS 对照](logs/x10-dns-pair.txt) | restrict=on 时四项查询均超时。off 时 api.miwifi.com 的 A 查询返回两条 IPv4 地址，AAAA 返回 NXDOMAIN。CDN 的 A 与 AAAA 在这次对照中均返回 NXDOMAIN。 |
| [无盘 ARM64 OpenSSL 测试](logs/x10-nat-https.txt) | 加载 X10A 的 137 个根证书，使用域名验证与 SNI，目标 api.miwifi.com:443。DNS 返回两个 IPv4，连接均收到 Connection refused，errno=111，未进入 TLS。此为独立 ARM Linux 对照。 |
| [X10A 启动串口](logs/noir-avd-nat.txt) | 在 Android 接管前的组合查询也获得 API 的 IPv4 和 CDN 的 IPv6 地址，但同时存在 NXDOMAIN。不能据此推断所有 DNS 查询恢复，也不能直接将预启动解析结果当成 Android 的 DNS 报告。 |
| [原厂更新程序本轮新增事件](logs/noir-avd-nat-delta.txt) | 两次服务启动都记录网络可用。CheckUpdateActivity 恢复并连接服务后立即检查，序号 0、1、2 均为 ConnectException 和 null http response。没有新增 UnknownHostException、TLS 握手异常或版本结果。 |
| [之前经过显式代理的实验](logs/noir-avd-replay-delta.txt) | TLS 证书链不受信任。该路径与本次 NAT 实验不同。 |

Android 开机期间出现一次 /dev 卸载忙，init 继续运行。首次 sys.boot_completed=1 后 Zygote 收到信号 9，第二次开机完成后通过实验程序的显式 Intent 打开原厂检查页面，本轮没有再次触摸菜单。采集三次失败后手动停止。停机副本里有一条无法解压的 ANR 记录，诊断脚本标记并跳过，应用增量来自单独的更新日志。没有证据确定拒绝由云网络、中间节点还是远端产生。不能从中推断小米服务器状态或是否有新版本。

## 复现

需要现有实验工程的内核、工具、镜像和停机测试卷。下列卷号只对应本机。不应使用日常设备数据。

```bash
bash check-probe/dns-pair.sh
bash check-probe/nat-https.sh
LAB_NAT=1 LOW_RAM_BOARD=1 LAB_CPUS=4 LEGACY_HWUI=1 AVD_ETHERNET=1 X10_OTA_POLICY=1 AVD_ENGINE=1 LIMIT=770 bash check-probe/run.sh /dev/shm/resume-82664.ext4
```

启动时将串口重定向至新文件。停机后用 check-probe/report.sh 和 check-probe/delta.py 对比基线。联网时不应将此测试用于有真实更新资格的设备，原厂更新服务含自动更新路径。[上轮实际点按](X10-MENU.md)与本轮是不同实验。
