# X10A 原厂系统更新流程

## 已确认的范围

从 X10A 2.11.3 的原版 System 提取 /system/priv-app/MicoRomUpdate/MicoRomUpdate.apk，包名 com.xiaomi.mico.romupdate，应用版本 1.1。用 JADX 1.5.1 静态检查普通检查、升级回调和全量回退分支。下列行号对应本次反编译输出。[属性和清单](logs/x10-update.txt)与[复核结果](logs/updater-audit.txt)可交叉检查。未启动更新服务、查询小米灰度服务器或安装更新。

## 从检查到安装

1. CheckUpdateActivity 44–49、193–210 行显示，页面绑定服务并注册监听器。有已缓存的新版本时可直接展示，未缓存时调用 checkUpdate。服务在启动或开机完成后约 3 分钟安排检查，处理检查后约 4 小时再安排一次。定时器不保证实际联网时间。
2. RomUpdateService 497–602 行要求服务空闲、网络已连接。普通路径使用机型、当前固件版本、发布通道、设备序列号和区域等信息。Utils 读取 Build.MODEL、ro.mi.sw_ver、ro.mi.sw_channel。样本为 X10A、2.11.3、stable。检查包含请求校验。未见普通检查界面要求先登录小米账号，服务端实际验证、灰度范围及模拟器资格未知。
3. CheckResponse 区分 currentInfo 和 upgradeInfo。前者提供当前版本说明，后者提供 toVersion、link、description、size、otherParam 等。客户端缓存返回结果，非空目标版本用于通知界面。没有升级信息不能证明全网无新版。检查流程未见常规用户全量包选择项。
4. CheckUpdateActivity 121 行进入 RomUpdateActivity，后者 56 行调用 performUpdate。RomUpdateService 632–667、790–822 行检查空闲状态、非空版本和地址、非零大小及非空元数据数组。解析 FILE_HASH、FILE_SIZE、METADATA_HASH、METADATA_SIZE 后将 URL、偏移 0、大小和元数据交给 Android UpdateEngine。数组非空不保证各项正确。成功回调安排重启。若目的仅是研究包，应停在检查结果页。
5. 静默更新另有设备本地时间 01:00 至 05:00（不含 05:00）和前台状态限制，包括指定桌面、锁屏、屏保或更新应用，条件不符时可延后两小时重试。此限制不适用于普通手动检查。

## 全量包条件

常规响应可给出升级地址，需分析对应 payload 确认全量或增量。RomUpdateService 942–950、998–1078 行显示，更新引擎完成回调返回 20 时，客户端进入 FULL_UPDATE 路径，附加包类型再次查询。如果服务器返回 upgradeInfo，客户端更新缓存并再次安排安装，并非仅下载到用户目录。

[AOSP Android 9 错误码表](https://android.googlesource.com/platform/system/update_engine/+/android-9.0.0_r1/common/error_code.h) 将 20 定义为 kDownloadStateInitializationError，文件哈希不匹配为 10。未核实厂商修改。该分支不能推导出所有错误都能取回全量包，也无法证明任一设备一定能取得最新版本。

## 公开包与复现

[小米 CDN 2.11.3](https://cdn.cnbj1.fds.api.mi-img.com/xiaoqiang/rom/x10a/payload_2.11.3_0a62c.bin) 的前 200001 字节经匿名 HTTPS 重新读取，与本地整包前缀一致。CrAU v2 元数据大小 101475 字节（含文件头，不计元数据签名）。9 个分区均无旧分区信息，仅含 REPLACE、REPLACE_BZ、REPLACE_XZ。此前已[解出并核验全部分区](X10-OTA.md)，系统为 Android 9 SDK 28。匿名可读性只对这条链接和本次测试成立。未独立验证厂商签名。

复查 GitHub 仓库 README（X10A、家庭屏、固件、小爱音箱 OTA）和此前两份[历史目录](X10A.md)，未核实更新的 X10A 公开包。已知直链本身也未在此前的 GitHub 代码检索命中，不能据此认定 2.11.3 最新。判定 Android 13 需要新包的 ro.build.version.sdk=33 等版本证据。

在项目根目录执行 source ./env、python3 x10-ota.py、python3 updater-audit.py。需 Java 17 或以上、Python 3.11、debugfs、curl、unzip。脚本只访问公开分发文件，反编译材料留在本地缓存。未收集设备标识或账号信息。

## 后续直接请求结果

已执行 `python3 ota-check.py`，对固件内声明的灰度升级查询地址进行了单次只读 GET。[请求记录](logs/ota-check.txt) 中的型号为 x10a，版本 2.11.3，通道 stable，区域 zh_CN。云端没有连接可正常运行原厂更新客户端的 X10A。本次匿名请求未附加设备序列号和原厂校验信息。

收到 HTTP 401，响应体 0 字节，无升级信息或链接。仅确认该请求未获授权，无法据此确定具体缺失字段、最新版本或 Android 版本。本次未请求安装。旧版 2.11.3 的 CDN 文件可以匿名下载，与查询最新版本的授权要求需分开看。

后续复查公开索引也未取得可核实的新包。Common Crawl 查询返回 503/504，Wayback 查询超时，公开搜索未命中已知包的完整文件名。因此不能从公开索引推断更新历史。
