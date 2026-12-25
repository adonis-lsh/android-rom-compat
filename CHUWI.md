# 晓星 V39 的驰为固件来源核验

[驰为论坛管理员第 2 楼](https://forum.chuwi.com/t/50465/2) 发布的 5840 Hi10 XPro 20240621 包与 V39 的 Vendor、ODM 存在直接内容关联。优先作为 Android 13 用户态硬件库的对照样本。不能据此判断移植方向、实物板型或整包可互刷。

## 证据

* 驰为 PAC 头标识 ums9230_6h10，包含 45 项。V39 Vendor 和 ODM 的增量号均为 20240516，编译时间分别为 2024-06-21 18:38:34 和 18:38:36 CST，与包名日期吻合。
* 读取 PAC 内 vbmeta_vendor.img 和 vbmeta_odm.img。两份 AVB 哈希树描述符均与 V39 对应镜像内嵌描述符逐字节相同。另以驰为描述符给出的盐值、块长和范围，独立重算 V39 Vendor 的 723193856 字节和 ODM 的 12791808 字节，两项 SHA-256 树根全部匹配。[完整散列与输出](logs/chuwi-compare.txt)
* 这个结果覆盖两个分区的受保护数据。未验证厂商签名信任链、ZIP 全包 CRC、尾部填充或整机镜像一致性。V39 写入的 T616 属于这套共用配置，仍无法据此识别晓星实机。驰为 2023 版官网标注 T606，见 [SOC.md](SOC.md)。
* 基础设备树比较顺序为驰为到 V39。spi-connector 和 sw-dispc 从 okay 变成 disabled，sound@0 从 disabled 变成 okay。另有电池、热区等节点差异。基础树还会被 DTBO 覆盖，实际启用状态未知。V39 样本的 vendor_boot 为网友补丁版。
* 驰为 boot-gki.img 提取到 5.15.123-android13-8-00042-g3c19baf38bc8-ab11190960，已从 [AOSP kernel/common](https://android.googlesource.com/kernel/common/+/3c19baf38bc8602907c85f76789032cbf415f8f9) 查询该提交并核对 Makefile 的 5.15.123。V39 vendor_dlkm 中 120 个模块的 vermagic 共同指向 5.15.123-android13-8-g1b795705b0a7-ab3411112。后一个短提交号在该 AOSP 仓库查询返回 NOT_FOUND。模块构建信息不能代替实机 uname，也未验证 GKI 模块兼容性。
* [GitHub 仓库和论坛检索](logs/chuwi-search.txt) 未找到可核实的 Hi10 XPro 专用完整 BSP、Pie ROM 或 Android 9 GSI 成功案例。AOSP 公共内核只覆盖其中一部分。继续保留 V39 内核、DTBO 和驱动套件。驰为同版 Vendor 已经匹配，重复移入无法解决 [Pie 缺库](P30.md)。

## 复现

使用 Python 3、beautifulsoup4、curl、dtc，沿用仓库 cache/st03 下的 V39 镜像、已提取模块和 board.py 输出。按顺序运行以下命令。

```sh
source ./env
python3 chuwi-search.py
python3 chuwi-files.py
python3 chuwi-pac.py
python3 chuwi-compare.py
```

[四个包的来源和目录元数据](logs/chuwi-files.txt) 包含 5840 的 20240621、20241203 和 6035 EEA 的 20240712、20241227。每包只取末尾 65536 字节解析 ZIP 目录。磁盘余量不足以落地 2.6 GB 整包，另对 20240621 使用 HTTP Range 读取开头 68157440 字节并流式解压到 ODM 验证元数据之后。未取完整 super、DTBO，未运行刷机程序。若下载地址过期，移走 cache/chuwi 的旧 HTML 后重新运行下载步骤。仓库仅收录脚本和核验记录。
