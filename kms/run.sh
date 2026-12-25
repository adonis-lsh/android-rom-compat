#!/bin/bash
set -eu
source ./env
testname=${1:-frame}
export SF_GL=${SF_GL:-emulation}
case "$SF_GL" in emulation|swift) ;; *) exit 2;; esac
case "$testname" in frame|flip|gralloc-test|gralloc-flip|ipc|hwc-test|sf) ;; *) exit 2;; esac
export QEMU_MODULE_DIR=$PWD/cache/amd64/usr/lib/x86_64-linux-gnu/qemu
fs=cache/kms-root
if [ "$testname" = sf ]; then fs=cache/sf-$SF_GL-root; fi
mkdir -p "$fs"/{bin,dev,proc,sys,rom,lab}
cp cache/arm64/usr/bin/busybox "$fs/bin/"
cp kms/init "$fs/init"
chmod +x "$fs/init"
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 drm drm_kms_helper drm_shmem_helper virtio_dma_buf virtio-gpu; do xzcat "$(find cache/arm64 -name "$m.ko.xz")" > "$fs/$m.ko"; done
cp cache/st03/vendor/lib64/libdrm.so "$fs/lab/"
cmp cache/st03/vendor/lib64/libdrm.so "$fs/lab/libdrm.so"
sha256sum "$fs/lab/libdrm.so"
extra=()
kernel_args=""
monitor=unix:cache/kms.sock,server=on,wait=off
if [ "$testname" = ipc ] || [ "$testname" = hwc-test ]; then xzcat "$(find cache/arm64 -name vgem.ko.xz)" > "$fs/vgem.ko"; else rm -f "$fs/vgem.ko"; fi
if [ "$testname" != frame ] && [ "$testname" != flip ]; then
 mkdir -p "$fs/lab/lib64/hw"
 clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -L"$fs/lab" -Lcache/tree/system/lib64 kms/gralloc.c -ldrm -lc -o "$fs/lab/lib64/hw/gralloc.default.so"
 if [ "$testname" = hwc-test ] || [ "$testname" = sf ]; then
  clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -L"$fs/lab" -Lcache/tree/system/lib64 kms/hwc.c -ldrm -lc -o "$fs/lab/lib64/hw/hwcomposer.default.so"
 fi
 extra=(-lhardware -lsync)
fi
if [ "$testname" = sf ]; then
 source kms/sf-files.sh
 kernel_args="security=selinux"
 monitor=none
 clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 kms/log-sink.c -lc -o "$fs/lab/log-sink"
 clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 kms/ready.c -lc -o "$fs/lab/ready"
 cache/sf/trie > "$fs/lab/property_info"
 cp kms/sf-init "$fs/init"
 chmod +x "$fs/init"
 xzcat "$(find cache/arm64 -name binder_linux.ko.xz)" >"$fs/binder_linux.ko"
 testname=hwc-test
fi
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -L"$fs/lab" -Lcache/tree/system/lib64 kms/"$testname".c -ldrm -lc "${extra[@]}" -o "$fs/lab/frame"
(cd "$fs" && find . | cpio -o -H newc) >"$fs.cpio"
exec timeout 90 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -display none -monitor "$monitor" -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd "$fs.cpio" -append "console=ttyAMA0 loglevel=4 panic=1 $kernel_args" -device virtio-gpu-pci,xres=800,yres=1280 -drive file=cache/raw,format=raw,if=virtio,readonly=on
