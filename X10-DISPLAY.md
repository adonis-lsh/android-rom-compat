# X10A 可见界面与检查更新
最新进展见 [原厂菜单实测](X10-MENU.md)。已完成两次菜单点按和检查验证，仍未取得新版 OTA。以下按实验先后记录。

实验使用 2.11.3 的只读 System、独立的 Android 9 AVD Vendor 副本和 Goldfish 虚拟板。原厂小米应用没有修改。实验数据卷来自先前启动的 QEMU 实例，不能代表恢复出厂首次启动、实体 X10A 或 MS-ST03。没有对任何设备安装更新。

## 可复核的画面

![启动画面](logs/screens/miui-home-960.png)

![通过显式 Intent 打开的原厂检查页面](logs/screens/check-update.png)

[串口](logs/noir-avd-mid.txt)记录 sys.boot_completed=1，[任务记录](logs/noir-avd-mid-inspect.txt)有 CheckUpdateActivity。与上次 ethernet 卷逐字节比较，[新增应用事件](logs/noir-avd-mid-delta.txt)先记录后台检查，随后页面 onResume、绑定服务、立即检查。两轮各有三次 UnknownHostException，没有获得服务端版本信息。这个实验用 restrict=on 隔离，未开放代理。画面“未发现新版本”没有证明力，当前版本文字也为空。另一次[联网测试](logs/noir-avd-replay-delta.txt)已到 TLS 证书验证阶段。

## 显示实现

* display/linear.c 在实验 Vendor 提供 32/64 位 gralloc0。ashmem 句柄跨进程共享，映射按进程管理。拒绝受保护缓冲区和未支持格式。仅用于软件合成，不实现硬件 GPU 加速、视频保护或 YUV。主机 memfd 替代测试见 [12 轮结果](logs/linear-host.txt)。
* kms/headless.c 补记创建层与设置合成类型两个计数位。早期掩码 52 不能排除调用过这两个接口。本轮以宿主收到完整图像为准。
* display/evidence.py 读取截图，补回不透明 alpha，计算原始 RGBA 像素 SHA-256，在对应日志查找同一帧。与 PNG 文件哈希不同。见[逐帧核对](logs/display-evidence.txt)。宽屏 linear 组只看到启动画面，UI 看门狗阻塞后主动停止。mid 组第 67 帧为启动画面，第 71 帧为检查页面，画面稳定后主动停止。
* 旧数据卷上的崩溃和任务记录会保留。判断本次检查必须结合日志增量，不能单凭任务历史或先前的异常计数。

从已有实验卷复查，卷号仅指本机。必须使用已停止的测试卷，复现实验时换成本机路径。

```bash
LINEAR_PANEL=1 MID_PANEL=1 LIMIT=850 bash display/run.sh /dev/shm/resume-82664.ext4
python3 display/evidence.py logs/screens/check-update.png logs/noir-avd-mid-display.txt
```

dualgl 组与 linear 组从同一个旧卷 79515 开始。dualgl 改用 960×600 并加上 SWIFT32=1，收到虚拟触摸设备上线消息，但出现两次 [android.ui 看门狗阻塞](logs/noir-avd-dualgl-errors.txt)，主动停止，未点按。多项条件不同，不能将故障归因于某一个库。这两组使用更名前的设置探针。为减少与已存在的检查探针包名冲突，后续 SETTINGS_PROBE=1 生成独立的 lab.x10.settings，原厂 APK 不参与重签名。

## 从设置菜单进入

menu 组从 mid 测试卷 96983 重启。两次 android.ui 阻塞，手动停止。旧任务表中的 CheckUpdateActivity 来自上轮，本次没有新增应用事件。测试进行中修改了启动脚本，模拟器退出后外层 Bash 报 EOF，故不能视为脚本正常退出。修改后的脚本单独通过语法检查。
late 组从 82664 启动，LATE_TOUCH=1 把实验触摸服务启动推迟到 sys.boot_completed=1。出现 android.display 阻塞后手动停止，未收到触摸就绪。不同实验的数据卷及宿主负载不同，不能确定单一根因。

quad 组仅改 QEMU 处理器数，串口显示 NR_CPUS=4 但 nr_cpu_ids=2。原因是附带电池节点的设备树仍按双核生成。发现后立即停止，将 goldfish-power.sh 和 vm-gold.sh 的处理器数统一由 LAB_CPUS 设置。four 组实测内核输出 SMP: Total of 4 processors activated.

four 组从 82664 运行。开机和触摸就绪均成功，[新增标记](logs/noir-avd-four-delta.txt)表明启动设置的调用已经返回，但[崩溃栈](logs/noir-avd-four-errors.txt)出现 com.xiaomi.mico.settings 对空对象调用 BluetoothAdapter.getName()。没有点按，人工停止。
bt 组在同一基线上启用 BT_FRAMEWORK。实验板只声明经典蓝牙功能以启动框架 BluetoothManagerService，未接入蓝牙硬件、未指定地址或设备名。仅允许隔离实验，不能据此认为蓝牙驱动可用。

```bash
SETTINGS_PROBE=1 bash check-probe/build.sh
BT_FRAMEWORK=1 LAB_CPUS=4 LATE_TOUCH=1 LINEAR_PANEL=1 MID_PANEL=1 TOUCH_PANEL=1 SETTINGS_PROBE=1 LIMIT=1050 bash display/run.sh /dev/shm/resume-82664.ext4
```

bt 实验确认开机并启动设置，本次没有在摘要看到对应的 getName 空指针，但 system_server 的界面线程阻塞。渲染线程的[一次抓栈](logs/noir-avd-bt-render.txt)显示 SkiaOpenGLPipeline、SwiftShader 和 LLVM，线程累计等待调度约 54.8 秒。这是采样时的累计等待，不能推断一次编译耗时。人工停止后，因工作区重连遗留同一实验卷的临时硬链接，第一次复用被脚本阻止。确认 QEMU 已停、文件无人占用且两个名字指向相同 inode 后移除临时链接，保留原卷。

legacy 实验在上面的命令额外指定 LEGACY_HWUI=1，使用 105719 卷。该参数向实验 Vendor 写入 debug.hwui.renderer=opengl 请求更换绘制路径，未独立确认运行时是否选用。第 47 帧实际显示了原厂设置菜单。检查截图与当前帧一致后，通过 /dev/uinput 发送 (125,297) 单击，收到抬起回执。与点击前比较没有新增检查事件。此轮出现 Zygote 信号 9，人工停止。不能以输入回执证明应用处理成功。

![原厂设置中的软件更新](logs/screens/settings.png)

onetap 与 legacy 使用相同卷和参数。并发运行 python3 display/select-update.py 加本次 Panel 目录，限定离线实验环境。脚本只在刚收到的屏幕与已人工检查的设置页逐像素一致时点一次，忽略左上角时钟。第 107 帧和[触摸请求](logs/noir-avd-onetap-tap.txt)处于宿主同一秒，[设备确认释放](logs/noir-avd-onetap-input.txt)。第 108 帧在 32 秒后收到。两图的 ImageChops.difference(...).getbbox() 为 (73,10,84,27)，只有时钟变化，帐号仍为选中状态。随后串口有 Zygote 信号 9，主动停止。[相对于 bt 卷的新增日志](logs/noir-avd-onetap-delta.txt)有启动设置的标记和后台定时任务，没有立即检查。错误摘要中两条 android.ui 阻塞有一条由 bt 卷继承。

* [操作前](logs/screens/before-touch.png) 与 [操作后](logs/screens/after-touch.png)
* 可以确认显式 Intent 进入检查页和检查服务实际执行。仍未验证菜单点按成功切换页面。下一轮需要确认 InputDispatcher 是否及时投递，以及 RenderThread 的调度等待。检查服务联网还有独立的 TLS 信任问题。

## 输入与渲染线程复查

display/traces.py 在实验数据卷的临时副本上回放日志，按文件名和内容哈希排除复用卷里的旧 ANR，仅导出有限线程的累计调度时间和栈标签。用法为 python3 display/traces.py 旧卷 新卷。上轮 [onetap 两次采样](logs/noir-avd-onetap-traces.txt) 中 android.ui 位于 nSetStopped，RenderThread 在 SwiftShader 的 LLVM 路径上，累计等待调度由约 18 秒升到约 50 秒。InputDispatcher 与 InputReader 采样时在等待事件，不能证明具体事件已经分发到应用。

lowram 组从 105719 卷采用 onetap 参数，只额外指定 LOW_RAM_BOARD=1，在虚拟板 Vendor 请求 ro.config.low_ram=true。未观测到 Zygote 信号 9，新采样中 android.ui 进入消息等待。画面实际出现 [MicoProvision 错误覆盖设置菜单](logs/screens/lowram-dialog.png)，原先的 32 位 EGL_NOT_INITIALIZED 仍出现在崩溃记录中。三次 (344,369) 只用于关闭系统崩溃提示，完整次数见 [输入](logs/noir-avd-lowram-input.txt)，tap 时间文件只记录了第二次。此轮有后台定时检查和三次 UnknownHostException。未点软件更新，回到 MIUI Home 标志后人工停止。

截图说明：lowram-error.png 的 RGB 转换无法还原匹配的 RGBA 哈希，不作为核验依据。lowram-media.png 的同一画面曾多次出现，脚本只列第一条匹配。后续启用新版 display/read.py 时同时记录 RGB 和 RGBA 哈希。display/test-capture.py 用非不透明样本和错误匹配样本做回归测试。

[再次比较信任库](logs/x10-host-retest.txt)仍然只有宿主 HEAD 完成握手。原厂证书库返回 curl 60，未改动系统信任库。
