# 通用 QEMU 的 Android 9 OpenGL ES 通路

## GitHub 源码核对

按报错原文、goldfish_pipe、pipe:opengles、libEGL_swiftshader.so arm64 搜索。下面为看过的对应源码与适用边界。

* [Google gfxstream 的客户端](https://github.com/google/gfxstream/blob/f2a035a1d2cbc05f77c235b4ea6654f0c2610ae5/guest/OpenglSystemCommon/QemuPipeStream.cpp) 调用 qemu_pipe_open("opengles")。其[服务端](https://github.com/google/gfxstream/blob/f2a035a1d2cbc05f77c235b4ea6654f0c2610ae5/host/virtio_gpu_pipe.cpp) 识别 pipe:opengles 并创建渲染通道。这是传输机制的参考，未验证新旧端协议兼容性。
* [aarch64-qemu 的 Goldfish 设备](https://github.com/aarch64-android-emulator/aarch64-qemu/blob/0582a5f95da065a431f83ab6a46ecde11410a3f1/hw/misc/goldfish_pipe.c) 与 [OpenglEsPipe 服务](https://github.com/aarch64-android-emulator/aarch64-qemu/blob/0582a5f95da065a431f83ab6a46ecde11410a3f1/android/android-emu/android/opengl/OpenglEsPipe.cpp) 展示了宿主如何注册服务并连接渲染器。[simee](https://github.com/auto-mobile-oss/simee/blob/7f365764585157dfab9fae3e52afd73083ccbc6a/crates/emu-vmm/src/pipe/opengles.rs) 有另一种实现。
* [RanchuWoA 构建脚本](https://github.com/fuqiuluo/RanchuWoA/blob/deb9ef4305777f27514c2360a2aa6a57e5e7efb8/gfx/build_swiftshader.sh) 指定 arm64-v8a、android-28 和仍有 GLES 前端的旧 SwiftShader。API 28 是编译目标，该项目运行的系统版本另计。此处未编译该项目。
* [AEmulator 的 n64-gl 资源](https://github.com/uxazu/AEmulator/tree/3b97ed585e484395c455aca7338d7ddcbf955d9f/app/src/main/assets/engines/n64-gl) 提供本轮实际使用的四个 ARM64 库。已校验 Git 文件对象 ID 并记录 [SHA-256](logs/gfx-swift.txt)，只在无网临时 QEMU 中执行。第三方预编译件未做源码重建或独立安全审计，未加入 Git 或刷机包。

[本机检查](logs/gfx-host.txt) 显示 QEMU 10.0.13 加载了普通 virtio-gpu，来宾内核 CONFIG_GOLDFISH 未开启。SDK 库中可见 /dev/qemu_pipe 和 /dev/goldfish_pipe。宿主设备枚举时三个无关模块缺少依赖。当前组合可以通过 DRM/KMS 显示帧，但不提供这套 SDK 所需的 opengles 服务。不能由此推断其他 QEMU 构建都不支持。

## 同一来宾切换图形库

保留 [上一阶段](SURFACEFLINGER.md) 的只读 PHH Pie GSI、V39 libdrm、独立 HWC 和实验 Gralloc。将 SwiftShader 放在另一份临时 Vendor 的 EGL 目录。测试程序经 Pie 系统的 libEGL 与 libGLESv2 申请 ES2 上下文，在 16×16 Pbuffer 依次清屏为品红和青色，读回两个缓冲区的全部像素。没有使用宿主机加速或实机 Mali。

| 观测 | [SDK 模拟器库](logs/gfx-control.txt) | [SwiftShader](logs/gfx-test1.txt) |
|---|---|---|
| 离屏测试 | opengles 管道连接失败，选择配置报 0x3001 | EGL 1.4，512 个 RGBA 值匹配 |
| SurfaceFlinger | SIGSEGV，退出码 139，查询未找到服务 | 渲染器为 Google SwiftShader，服务可查 |
| 安卓桌面 | 未验证 | 未验证 |

SwiftShader 运行期间仍有错误。系统申请 800×1280、format 1、usage 0x1a33。实验 Gralloc 只接受 format 5 和 usage 0x30。VSync 启用请求返回不支持。下一步需核对 RGBA_8888、跨进程 Mapper、同步及实际显示格式，再验证上屏。不能把离屏读回当成桌面截图。

## 复现

在仓库根目录沿用前一阶段的实验依赖和镜像。第三方库仅用于临时实验，默认配置仍选 SDK 模拟器库。

```sh
bash kms/sf-setup.sh
python3 kms/swift-fetch.py | diff - logs/gfx-swift.txt
python3 kms/verify-swift.py
bash kms/gfx-evidence.sh
SF_GL=emulation bash kms/run.sh sf >cache/gfx/emulation.log 2>&1
SF_GL=swift bash kms/run.sh sf >cache/gfx/swift.log 2>&1
python3 kms/check-sf.py cache/gfx/swift.log
```

[第二轮 SwiftShader 日志](logs/gfx-test2.txt) 中两次 service check 均找到 SurfaceFlinger。dumpsys 退出码 0，返回 Display 0 和 GLES 渲染器信息。首轮 12 秒和复验 24 秒的测试窗口结束时，timeout 发送 SIGTERM，退出码 143。未验证长期稳定性。
