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

## 进一步定位出站路径

[原始更新器日志差分](logs/noir-avd-nat-delta.txt)已补充保留三次 ConnectException 的公开域名、解析结果和目的端口。均为 api.miwifi.com/47.237.132.140:443。此次更新器没有记录底层 errno。

独立复现实验用相同的 ARM64 Linux、OpenSSL 和域名，仅改变出站路径和测试进程的信任库。所有测试保留证书校验。Linux 是无盘临时环境，没有挂载 Android 分区。使用平台 CA 的测试仅对根路径发 HEAD，没有代替原厂更新器请求固件。

1. [普通 QEMU NAT](logs/x10-arm-nat-control.txt) 连接两条解析地址均失败。[宿主 QEMU 的系统调用](logs/x10-qemu-connect.txt)显示非阻塞 connect 的 EINPROGRESS 后，关联套接字收到 ECONNREFUSED。这把故障定位到宿主对外 TCP 连接路径，发生在 TLS 和 HTTP 之前，无法由此判断具体是谁拒绝了连接。
2. [显式使用托管代理](logs/x10-arm-proxy-control.txt)时同一 ARM 客户端使用 X10A 的 137 个根证书报验证错误 19。一次性 Linux 对照组使用环境自带信任库时 TLS 1.3 校验通过，HEAD / 返回 403。未向 Android 添加任何证书。
3. [宿主观测](logs/x10-route.txt)显示 CONNECT 200，客户端看到的 api.miwifi.com 站点证书由 OpenAI 签发。环境报告 HTTP 策略为 unrestricted 且生效，启动快照中 TCP 域名和 IP 范围条目均为零。HTTP 代理授权不保证裸 TCP 可达。没有平台逐连接拒绝日志，不把空列表或 errno 单独当作拒绝来源的证明。
4. 原厂更新应用 targetSdk 29，Manifest 没有单独声明 networkSecurityConfig，HttpClient.java 使用 Android SSLCertificateSocketFactory.getDefault。此处依赖的是系统 HTTPS 信任库，与验证 OTA 文件签名的 update-payload-key.pub.pem 分工不同。当前证据不支持认定小米服务器拒绝了合法设备的更新请求。

复核命令为 bash check-probe/route-report.sh 与 PROXY_CONTROL=1 bash check-probe/nat-https.sh。保留原版信任库的下一步需要环境提供经批准的 api.miwifi.com TLS 透传，或使用能正常验证服务器证书的网络。即使传输成功，升级资格仍由服务端判断。

### GitHub 同类案例

* [openai/codex #68626](https://github.com/openai/codex/issues/68626) 记录同一云环境中 Python 与 Chromium 对代理签发链的校验结果不同。
* [mitmproxy #2054](https://github.com/mitmproxy/mitmproxy/issues/2054) 记录 Android 应用与浏览器对同一代理链的不同结果。
* [mitmproxy #8083](https://github.com/mitmproxy/mitmproxy/issues/8083) 讨论云端移动设备测试中的 TLS 透传需求。以上均为问题报告，不能替代本机测量，也不能证明此环境已提供透传。
