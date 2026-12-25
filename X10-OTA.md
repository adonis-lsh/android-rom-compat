# X10A 2.11.3 全量 OTA 与晓星 V39 对照实验

用户提供的[小米 CDN 链接](https://cdn.cnbj1.fds.api.mi-img.com/xiaoqiang/rom/x10a/payload_2.11.3_0a62c.bin)已实际下载，目标样本确认。2.11.3 来自文件名，系统内部增量构建号为 114。已用原始系统内置公钥核对两层签名。没有包外独立信任锚，不能据此认定澎湃 OS 品牌或最新版本。

## 完整性及身份

整包 812814159 字节，MD5 与 CDN 返回的 e38b275dc327d01a38613bb60e80a62c 一致。SHA-256 为 `a610f8fc7b2d5eaa265456cd9ea86acdae8db6f52e136eb6bc0930aca30b70f2`。CrAU v2 只含全量替换操作，无旧分区依赖。boot、dtbo、system、vendor、vbmeta、logo、lk、tee、preloader 共九个镜像均通过清单 SHA-256 校验。详见[日志](logs/x10-ota.txt)。

System 和 Vendor 指纹一致，型号 X10A、设备 mico_x10a，Android 9 SDK 28，MT8168，支持 arm64-v8a 和 armeabi-v7a，Treble 开启。System 3 GiB，Vendor 512 MiB。System 有 VNDK 28 目录，兼容矩阵最高为 3，策略映射最高为 28.0。Vendor 目标 FCM 3、策略 28.0。包含 MicoLauncher、MicoSettings、MicoAccount、MicoCameraMonitor 等。

## 只读 QEMU 对照

使用相同的 ARM64 Debian 6.12 内核、Cortex-A76 模拟 CPU、2 GiB 内存、无网络、只读双盘。实验 initramfs 预挂载 system 与 vendor，先运行 toybox 及 Binder 查询，再切换到原始 Android init。两组 toybox 与 service list 均返回 0，查询时服务数为零。未接入真实 T606、设备树、独立可写 userdata 或完整 ODM，不能等同实机启动。

* [X10A 原配 Vendor](logs/x10-qemu-x10a.txt) 成功加载预编译策略，进入第二阶段 init，尝试启动 Zygote。出现 /data 只读、服务重启和 zygote_secondary 收到信号 6。50 秒超时结束，退出码 124。
* [晓星 V39 Vendor](logs/x10-qemu-st03.txt) 已挂载 EROFS，平台 ums9230。init 未找到可用预编译策略，编译时提示 Policy version must be between 15 and 31，secilc 返回 1，策略加载失败后 PID 1 退出，内核 panic。这里的二进制策略格式版本与平台映射版本 33.0 含义不同，不能由报错推定实机内核必然同样失败。

[静态检查](logs/x10-static.txt) 显示 V39 目标 FCM 7，策略 33.0。按相同位数在晓星 Vendor、ODM 和小米 System 库目录递归查找，45 个 HAL 可执行文件中 35 个缺少至少一个直接依赖文件名。例如音频缺 libbinder_ndk.so，相机缺 mapper 3.0 和 4.0。未覆盖 APEX、运行时命名空间或符号版本，匹配文件名也不能证明可加载。

结论是采用该包作为原版上层研究基准。不能把整包刷入晓星，也尚不建议单刷 System。下一步应在独立环境中验证平台策略映射和匹配 V39 的运行库，保留 SELinux 强制执行和硬件安全机制。

## 复现

在已准备好项目工具和晓星 V39 样本的目录内运行以下命令。镜像保留在本地缓存，未纳入 Git。

```sh
source ./env
python3 x10-ota.py
python3 x10-static.py
bash vm-x10.sh st03
bash vm-x10.sh x10a
```

## 编译日期与更新入口复测

[属性与清单](logs/x10-update.txt) 确认 System、Vendor 构建时间戳都是 1673276320，北京时间 2023 年 1 月 9 日 22:58:40。Vendor 的 ro.mi.sw_ver 确认 2.11.3。系统安全补丁日期为 2021-09-05。读取清单可用 pyaxmlparser 0.3.31 运行 x10-update.py。MicoRomUpdate 包含 CheckUpdateActivity 与 RomUpdateService，没有普通桌面启动入口。

上节历史双盘实验使用提交 fd04204 的脚本。该实验的启动前 root Binder 探针干扰了原厂 servicemanager 注册，日志有 bad uid 1000 != 0，不能把它归因于原厂系统。更新的 vm-x10.sh x10a 去掉探针，挂载临时可写 ext4 数据盘，仍保留 SELinux、只读 System 和 Vendor。[本次日志](logs/x10-data.txt) 未再出现该 UID 报错。SurfaceFlinger 收到信号 11，硬件合成服务收到信号 6。lmkd 多次退出触发 init 重启到 bootloader，退出原因尚未定位。无图形输出或网络，未执行 OTA 查询。上述现象仅限 QEMU。

GitHub 代码和 Issues 检索 xiaoqiang/rom/x10a/ 及型号与 2.11.3 的组合没有查到更新包，连已知地址也未被检索到，无法据此判断最新版本。需用更新包的 System 属性或可信发布资料确认 SDK 33。

## 原版载荷签名复核

[脚本](verify-x10a.py)用 debugfs 只读提取原始 2.11.3 System 中的 update-payload-key.pub.pem 和 otacerts.zip 内的 releasekey.x509.pem，核对两者公钥的 DER SPKI 摘要。OpenSSL 标准验证接口分别核验 CrAU v2 的元数据签名和载荷签名，再检查整包 SHA-256、清单操作类型和旧分区依赖。未执行更新引擎。

```bash
source ./env
python3 verify-x10a.py cache/x10a/payload.bin
bash check-probe/test-baseline.sh
```

[签名日志](logs/x10-signature.txt)显示两次验证均通过。[回归测试](logs/x10-signature-test.txt)重新核对 System 和 Vendor，验证完整文件成功，截断副本被拒绝。[官方 CDN 的 HEAD 复查](logs/x10-cdn-recheck.txt)仍为 812814159 字节，Last-Modified 是 2023-03-31。对象修改时间不代表编译或推送时间。

适用范围为与基线相同公钥、相同单签名编码的 CrAU v2 原始 bin。其他格式或换钥需要单独核对，不可仅因本工具无法验证就判定文件有问题。这里的信任材料来自同一基线，不能独立证明发行方、机型适用性或当前可升级版本。候选包还需从原厂更新结果确认型号、版本及包类型，并对其 System 的 build.prop 做独立检查。

## 最新全量包取得条件

[原厂程序记录](logs/updater-audit.txt)显示普通检查采用响应的 upgradeInfo，取得链接、版本、大小及元数据。检查按钮本身没有保证全量的含义。另有更新引擎报告错误码 20 后请求全量的分支，成功后会发送执行更新的消息。实验没有触发该路径，也没有安装或刷写。目前可复核的[两次手动检查](X10-MENU.md)只确认客户端执行了检查。未获得服务器返回的新版信息。

## 本地更新缓存和备用来源

在 cache/x10a/decoded/sources/com/xiaomi/mico/romupdate 的反编译结果中，Constants.java 第 10 行定义 https://api.miwifi.com/rs/grayupgrade/v2/ 。RomUpdateService.java 第 533 和 1025 行均使用这个常量与型号拼接请求地址。这个包的 Java 源码中没有找到其他公开的 ROM 检查 URL 字面量。不能排除服务端动态分配链接。

RomUpdatePreferences.java 第 33 行使用默认 SharedPreferences。运行 `source ./env && python3 check-probe/cache-report.py`，从三个停机实验卷各自的临时副本中读取默认配置。脚本只报告四个发行字段是否存在或为空，不输出字段值。原始实验卷不随 Git 分发。

[结果](logs/x10-release-cache.txt)显示 ethernet、replay、later 三份 XML 都能解析，均无 NewVersionName、NewVersionUrl、PayloadSize、PayloadMetaData。三个卷共享部分启动历史，仅代表各次停机时的状态。无法从这些缓存恢复候选版本或下载地址，不能据此判断小米是否发布过新版本。
