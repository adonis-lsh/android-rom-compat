# Pie 跨进程显示与显式同步

在 [双缓冲实验](FLIP.md) 的基础上，使用两个独立进程和 Linux 原子显示接口。运行环境为 QEMU ARM64、Debian 6.12、virtio-gpu、只读 PHH Pie GSI、V39 原版 libdrm 和实验 Gralloc。未向原始镜像写入数据。

## 验证步骤

1. 创建 Unix SOCK_SEQPACKET 套接字，先 fork，再分别打开 DRM 设备。生产进程经 Pie hw_get_module 加载实验 Gralloc，分配两块 BGRA_8888 缓冲区。通过 SCM_RIGHTS 发送两个 DMA-BUF。显示进程导入后以不透明格式显示，每块 800×1280，行宽 3200 字节。
2. 每次更新前，生产进程使用独立的 [VGEM](https://github.com/torvalds/linux/blob/v6.12/include/uapi/drm/vgem_drm.h) 对象生成可控的写入栅栏，导出 sync_file。该对象只用作测试信号源，像素来自 Gralloc。没有使用真实 Mali GPU。
3. 显示进程查询当前主平面，以 FB_ID、IN_FENCE_FD 和 CRTC 的 OUT_FENCE_PTR 发出非阻塞原子提交。将返回的输出栅栏传回生产进程。生产进程确认它仍未触发，完成 CPU 写入、解锁后才发信号。双方用 Android 9 libsync 验证状态。生产进程在前一块缓冲区释放后才能复用它。显示端另外检查翻页事件的令牌和次序。
4. 第 2 次提交时故意延后约 3 秒。此时输出必须维持第 1 帧，输入和输出栅栏必须保持未触发。复验另用 sync_wait 等待 30 ms，要求返回超时。之后放行并核对第 2 帧。最后停用虚拟 CRTC、释放两块缓冲区并检查子进程退出状态。

## 复现

沿用 [KMS 环境](KMS.md)，额外需要 vgem.ko.xz、内核 CONFIG_SYNC_FILE 和 Pie 的 libsync.so。在仓库根目录执行以下命令。

```sh
python3 kms/check-flip.py ipc
```

[首轮日志](logs/ipc.txt) 和 [复验日志](logs/ipc-repeat.txt) 记录了各次提交。宿主抓取第 1 帧、阻塞期间、第 2 帧和第 122 帧，每个采样点校验 1024000 个 RGB 像素。其余帧检查栅栏、缓冲区交替与回调顺序。日志中的 FLIP 第 3 列数字是 DRM 序号，虚拟显卡始终返回零。来宾回调间隔不能代表面板刷新率。

## 适用范围

[晓星 sprd-drm.ko 符号记录](logs/ipc-sprd.txt) 包含 PRIME 导入、DMA 栅栏等待及原子提交相关引用。实机是否公开所需属性、实际显示时序和访问权限仍待核实。Pie 链接器仍警告忽略部分 RELR 标签。实验采用受控的父子进程协议，显示端直接导入 DMA-BUF，未实现 Android Binder、跨进程 Gralloc Mapper、HWC2 或 SurfaceFlinger。实验程序会独占并停用虚拟显示设备，仅在上述隔离环境运行。

两轮各验证 122 次原子翻页。复验的生产进程打开文件描述符数从 9 到 9，显示进程从 5 到 5，计数范围为循环前后，不能排除其他类型的泄漏。[首帧](logs/ipc-1.png) 与 [阻塞中](logs/ipc-held.png) 的 PNG 逐字节一致。[放行后](logs/ipc-2.png) 和 [末帧](logs/ipc-122.png) 与上一轮同编号测试图一致。
