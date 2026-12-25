# UMS9230 旧 Vendor 样本

GitHub 代码检索将 ro.board.platform=ums9230 与 ro.vendor.build.version.sdk=28、29、30、31 分别组合。28、29 未找到可核实样本，索引不完整。未找到能编译出完整 Android 9 Vendor 的板级源码包。相同平台代号不保证芯片、内核、面板或 DSP 相同。

|固件拆包|Android / VNDK / FCM|音频 / Composer / Mapper|
|---|---|---|
|[realme RMX3511](https://github.com/Dumpyard-Sarthak/realme_re549c_dump5679/tree/c7db4068ffa7b30d1bdff01ccee90c4496c0ee8f/vendor)|11 / 30 / 5|6.0 / 2.1 / 4.0|
|[itel P682LPN](https://github.com/RadGoodNow/okbuddygsi-dumps-itel-P682LPN/tree/6f7f23711f32f94ca508fb6f12f94cb357ef67b9/vendor)|11 / 30 / 5|6.0 / 2.1 / 4.0|
|[itel S665L](https://github.com/kAzusaa47dmp/itel_itel-s665l_dump/tree/524a6754680b8e8e42a89bdad6b5059bcb23a79d/vendor)|12 / 31 / 6|7.0 / 2.1 / 4.0|
|晓星 V39|13 / 33 / 7|7.1 / 2.4 / 4.0|

另见 logs/ums9230-props.txt 中 Nokia G11、G21 和三星 SM-A035F 的 Vendor 属性快照，均有 SDK 30。仅据属性无法判断整套 HAL。三星 A035FXXS5CWK1 的系统包目录标为 13，Vendor 仍标 11。公开内核参考 [A035F](https://github.com/HelloDefender12/android_kernel_tree_samsung_A035F/blob/master/Makefile) 4.14.199 和 [RMX3511](https://github.com/rifsxd/android_kernel_realme_RMX3511/blob/dev/Makefile) 5.4.256，均为仓库版本，未与拆包配对。

执行 python3 donors.py 获取选定的配置和 ELF，需 curl、file、readelf 和已提取的本地 V39、PHH Pie 目录。固定提交、散列和静态检查见 logs/donors.txt。Android 11 的 VNDK 取自 default.prop。HAL 表仅比较主 manifest。

两份 Android 11 样本中，32 位 audio.primary.ums9230.so 和 64 位 hwcomposer.ums9230.so 均导出 HMI。对照 Pie system、晓星 vendor 和 odm 同位数目录，音频缺四个直接库名，显示缺 vendor.sprd.hardware.enhance@1.0.so。取回这五个文件后，libaudiodump.so 还引用 libalsa_utils.so。两仓库均已取回第六项。上述六项的直接依赖按名称均可找到。没有验证符号版本、链接命名空间、所有传递依赖或内核接口。未执行、刷入或重新分发这些二进制。

建议优先对比 Android 11 Composer 2.1 与 Pie 的图形缓冲区接口。图形分配器和 Mapper 均为 4.0，Pie 为 2.x，仍需验证缓冲区布局和同步。音频优先保留本机路由和校准。不能据此承诺直接启动。
