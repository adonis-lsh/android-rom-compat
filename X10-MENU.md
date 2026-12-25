# 实测 X10A 的“软件更新”和“重新检查”

本次用小米 2.11.3 原版 System、原版设置和更新应用，Android 9 虚拟板及独立实验 Vendor。使用已启动过的模拟器数据卷，未在 MS-ST03 上刷机。未安装更新，未登录账号，未提供设备身份。没有获取最新固件。

![正在检查更新](logs/screens/later-checking.png)

![重新检查](logs/screens/later-recheck.png)

## 怎么验证

在仓库根目录执行 python3 display/verify-menu.py，依赖 Pillow，无需 ROM 或网络。它核对[串口](logs/noir-avd-later.txt)、[任务](logs/noir-avd-later-inspect.txt)、[点按时间](logs/noir-avd-later-tap.txt)、[抬起回执](logs/noir-avd-later-input.txt)、[帧像素哈希](logs/noir-avd-later-display.txt)和三份事件记录。见[运行结果](logs/menu-verification.txt)。

1. sys.boot_completed=1。独立实验程序收到开机广播后，用 AlarmManager.setExact 和一次性不可修改的 PendingIntent 预约 210 秒后启动原厂 BigSettingActivity。此次串口未见 Zygote 信号 9。
2. 媒体进程和 MicoProvision 的崩溃弹窗仍重复出现。人工核对画面后共七次点“关闭应用”。未禁用组件，未改数据库。自动点击脚本因已有触摸记录而退出，下面两次操作都是核对截图与当前帧字节一致后手动向虚拟触摸设备发送坐标。
3. 第 73 帧为[设置菜单](logs/screens/later-settings.png)。在 (125,297) 点“软件更新”，第 75 帧显示正在检查，第 76 帧显示重新检查。点 (449,504)，第 77 帧再次显示正在检查，第 78 帧回到重新检查。
4. [点按之前](logs/noir-avd-later-before.txt)有一轮后台定时检查。[点按之后](logs/noir-avd-later-first.txt)比前一次多一次零延迟检查。两次均在运行中复制虚拟数据卷取得，属临时观察。[停机后的增量](logs/noir-avd-later-delta.txt)完整保留前述事件并追加第二次零延迟检查。两轮手动操作分别新增三次 UnknownHostException。模拟器使用 restrict=on，未配置网络出口。未返回有效更新信息，不能据此判断是否有新版本。确认记录后人工停止。

## 复现实验配置

```bash
SETTINGS_PROBE=1 DEFER_SETTINGS=1 bash check-probe/build.sh
LOW_RAM_BOARD=1 DEFER_SETTINGS=1 SWIFT32=1 LEGACY_HWUI=1 BT_FRAMEWORK=1 LAB_CPUS=4 LATE_TOUCH=1 LINEAR_PANEL=1 MID_PANEL=1 TOUCH_PANEL=1 SETTINGS_PROBE=1 LIMIT=1050 bash display/run.sh /dev/shm/resume-105719.ext4
```

卷号只适用于本次实验。需另备相同的已停机实验卷、ROM 和依赖，Git 不含这些二进制。与 lowram 相比还更换了 32 位 EGL 库，无法把成功归因于单一参数。模拟器时间与日志时间均不能作为固件日期。

## 联网仍受限

另一次[原厂客户端联网实验](logs/noir-avd-replay-delta.txt)在证书验证阶段失败。[原始信任库复查](logs/x10-host-retest.txt)也未通过云端链路。宿主机[匿名查询](logs/ota-check-retest.txt)得到 HTTP 401 和空正文，未取得版本或链接。这是三种分开的测试。不能推断原厂设备的请求也会返回 401。没有向客户端添加 CA、改变证书校验或伪造身份。后续需要允许原厂客户端正常验证的网络环境，服务端也可能要求合法设备授权。

本机已有的 2.11.3 包 SHA-256 为 a610f8fc7b2d5eaa265456cd9ea86acdae8db6f52e136eb6bc0930aca30b70f2，已验证 Android 9 / API 28。没有新版全量包可用于版本或哈希验证。
