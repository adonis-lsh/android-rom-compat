# X10A 原厂检查更新实测
最新进展见 [原厂菜单实测](X10-MENU.md)。已完成两次菜单点按和检查验证，仍未取得新版 OTA。以下按实验先后记录。

## 已验证的入口

X10A 2.11.3 的 System 以只读方式加载，使用 Android 9 虚拟 Vendor、原版更新服务和[上一轮恢复的 IPC 配置](X10-BOOT-600.md)。虚拟机没有用户账号和真机出厂身份。全程不调用执行升级的 RomUpdateActivity。

* [配置和串口](logs/noir-avd-ethernet.txt) 中可见添加 android.hardware.ethernet、启动 EthernetService、sys.boot_completed=1。该轮从上次 oem 数据卷的副本启动，限时 680 秒。来宾的网络隔离使用 QEMU restrict=on。
* [停机副本](logs/noir-avd-ethernet-inspect.txt) 中最近任务 real_activity 指向 com.xiaomi.mico.romupdate/.CheckUpdateActivity。[与初始卷对照](logs/noir-avd-ethernet-delta.txt) 验证了原日志前缀 1941 字节完全一致，并且只从新增的 18463 字节提取固定标记。测试应用的广播和 startActivity 返回文件都有新修改时间。新增原厂日志记录 Network becomes available、onCreate、onResume、onPause，以及两次连接服务后 0 毫秒调度。共 3 轮检查、每轮 3 次 UnknownHostException，未收到更新响应。此处实际打开了原厂应用，通过 Android Intent 进入，没有触摸点击证据。
* [原厂设置审查](logs/x10-settings-audit.txt) 确认 MicoSettings 1.3.0 的 BigSettingUpdateRomFragment.onResume 发送 CHECK_UPDATE 广播。display/run.sh 可选择独立测试程序 SETTINGS_PROBE=1，打开原厂 BigSettingActivity。它只进入设置，不点击不明按钮。
* [云端对照](logs/x10-host-trust.txt) 对 api.miwifi.com 的根路径只发 HEAD。宿主默认信任库校验成功，根路径 HTTP 403。改用原始系统的 137 个根证书校验时 curl 返回 60，证书链中存在不受信任的自签名证书。这是云端链路的测试，没有对小米服务器本身的证书下结论。没有修改来宾证书或关闭验证。

## 复测

```bash
# 在原始未安装测试应用的实验数据卷上使用同一份已签名探针构建 oem 基线。
bash check-probe/settings-audit.sh
bash check-probe/trust.sh
# 只在未存在目标日志的工作目录运行。下面数字对应本次临时卷。
bash check-probe/ethernet.sh /dev/shm/resume-79515.ext4
python3 check-probe/delta.py /dev/shm/resume-{79515,82664}.ext4
```

**日志边界** 绝对路径编号随进程变化。使用串口中 Restart isolated lab from 和 Isolated AVD volume 两行确定对照。inspect 输出可包含上一次开机信息。delta 比较时间和日志前缀，在发生轮换时停止。日志不保存请求参数或设备标识。

## 隔离网络

OTA_TUNNEL=1 在数据卷副本的空 /misc/ethernet 目录写入 Android 9 [IpConfigStore v3](https://android.googlesource.com/platform/frameworks/base/+/android-9.0.0_r1/services/core/java/com/android/server/net/IpConfigStore.java) 格式的 DHCP 和显式代理配置。保留 restrict=on。QEMU guestfwd 只将来宾 10.0.2.100:8080 连接交给本地脚本。它只允许对 api.miwifi.com:443 的 CONNECT，再经已有云端代理连接同一目的地。不终止 TLS、不接受其他目标、不解析请求正文。没有为来宾增加根证书。

## 代理和显示初测

第一轮显式代理实验从 oem 副本启动。[看门狗线程](logs/noir-avd-tunnel-installer.txt) 卡在 markBootComplete，Zygote 重启后观察到开机完成。[本次增量](logs/noir-avd-tunnel-delta.txt) 有网络就绪、引擎空闲和检查调度，690 秒内没有进入检查处理函数。check-probe/replay.sh 从已成功打开原版更新页的 ethernet 副本重试。代理脚本单元检查用非许可目标返回 403，许可目标通过上游 CONNECT 得到 200。这一状态仅证明隧道连接可以建立，不等于收到 OTA 接口响应。

显示与输入独立于联网测试。仅在没有实名账号或用户内容的虚拟实验卷运行，禁止与 OTA_TUNNEL 同开触摸通道。display/run.sh 创建宿主私有目录和 Unix socket，运行时输出目录名。HWC 仅导出实验屏的客户合成缓冲区，扫描输出在后台完成，未从宿主读取客体内存。虚拟触摸设备只接受固定屏幕范围内的点按，输入通道为空时不产生触摸。只在明确看到目标页面、无需身份操作且不会启动安装时才能测试。

* panel 及 settings 轮误用单外设测试时的 /dev/vport0p1。完整板 Linux 实测实际为 /dev/vport4p1，故人工停止。settings4 轮收到 HWC online，没有收到帧，退出动画后未观察到开机完成，人工结束。
* touch 轮发现专用服务缺少执行自身程序的规则。按 SDK 同类 HAL 模板补上 init 对本程序文件的执行权限。保留 noatsecure 限制。input 轮收到 [Touch online](logs/noir-avd-input-devices.txt)，只确认 Linux 虚拟输入设备创建，无实际点击。两轮均已在观察到故障后主动停止。输入轮出现 [UI 线程阻塞](logs/noir-avd-input-stack.txt)。
* HWC 调用掩码按位为创建层 1、设置合成类型 2、校验 4、客户缓冲 8、提交 16、同步 32。52 对应校验、提交、同步，无法据此确认有图像。输出状态 0 代表尚未记录缓冲检查，1 为句柄不合要求，2 为同步等待超时，3 为 ashmem 大小不符或 ioctl 失败，4 为映射失败，5 为已能拷贝。只有宿主收到完整帧后才可以检查屏幕。

## 原厂客户端 HTTPS 实测

从已经进入过检查页的 ethernet 停机卷再开机，新增日志以[差分记录](logs/noir-avd-replay-delta.txt)为准。第一轮定时检查暴露出代理脚本的错误，guestfwd 将标准错误也送给客户端，三次报 ProtocolException。修改主机脚本将诊断输出分离后，新建连接取用更正的脚本，无需重启来宾。之后的更新页面进入 onResume、绑定服务并立即检查，进入 TLS 阶段，报 SSLHandshakeException、CertPathValidatorException 和 Trust anchor for certification path not found。原厂客户端没有拿到有效 HTTP 更新响应，更没有拿到 URL。不能推断设备已是最新版。

[独立传输测试](logs/x10-connect-test.txt) 用合并标准输出和标准错误的 socketpair 模拟同种调用，核实只允许原厂主机，HTTP CONNECT 状态正确。Python TLS 上下文预置一张证书，加载 137 张 X10A 根证书后仍拒绝云端证书链。另有只使用 X10A 证书的 curl 测试。Cloud 环境 HTTP 策略允许外连，但现有配置接口不提供单域名 TLS 透传选项。未关闭校验、未安装证书、未伪造账号或序列号。

## 横屏与输入

[640×400](logs/noir-avd-small-errors.txt) 与 800×1280 组都遇到 UI 线程等待渲染的看门狗。小屏还出现资源 0x7f070404 缺失。执行 bash display/audit-width.sh 检查原始 MiSystemUI 的 dimen/quick_settings_container_width_add，[实际资源表](logs/x10-ui-width.txt) 只有 w960dp 及 w1280dp。小屏对照在故障确认后人工结束。宽屏复测指令如下，使用未装测试应用的已停机 label 实验卷。

```bash
SETTINGS_PROBE=1 bash check-probe/build.sh
WIDE_PANEL=1 SETTINGS_PROBE=1 TOUCH_PANEL=1 LIMIT=1160 bash display/run.sh /dev/shm/resume-67662.ext4
```

最终 replay 停机差分新增 27306 字节，得到 4 次 onResume 和 4 次服务连接。首次定时检查的 3 次协议异常与随后 4 轮共 12 次证书验证失败单独统计。代理诊断记录中还有宿主机测试连接，不能用于统计应用调用次数。共享串口文本隐去临时实验网络自动生成的 netd 值。所有设备均为虚拟板。

[1280×800 宽屏实验](logs/noir-avd-wide-inspect.txt) 创建了虚拟触摸设备，未重现小屏的资源异常，仍然出现两次 android.ui 看门狗阻塞，主动停止。不能由此确认 BigSettingActivity 已显示。屏幕没有可读帧，未发送任何触摸事件。

在不启用触摸的另一个 1280×800 实验中使用 SHOW_BOOTANIM=1 让系统正常尝试播放原版开机动画。从已成功开机的 ethernet 卷副本启动，保留原有检查页面探针，不配置 OTA 出口。观察 370 秒，[开机动画崩溃](logs/noir-avd-frames-errors.txt) 栈指向 libGLESv1_CM_ss.so 的 es1::getContext()，随后[串口](logs/noir-avd-frames.txt)记录 sys.boot_completed=1。[新增事件](logs/noir-avd-frames-delta.txt) 只到网络可用和定时检查调度。[显示记录](logs/noir-avd-frames-devices.txt) 仍无客户合成缓冲区。动画故障和 UI 阻塞是否同源尚无实证。

**当前结论** 经 Android 显式 Intent 实际进入了原厂 CheckUpdateActivity 并触发检查。未完成设置菜单的实际点击。没有从服务器获得更新结果、候选全量包或新版 API 等级。解封网络还需要对 api.miwifi.com 可用且为原厂信任的 TLS 链路，后续仍可能需要原厂设备授权。本实验没有测试刷机、安装，也不能代表晓星硬件的启动情况。

实测画面及后续设置实验见 [X10-DISPLAY.md](X10-DISPLAY.md)。
