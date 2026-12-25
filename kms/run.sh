#!/bin/bash
set -eu
source ./env
export QEMU_MODULE_DIR=$PWD/cache/amd64/usr/lib/x86_64-linux-gnu/qemu
fs=cache/kms-root
mkdir -p "$fs"/{bin,dev,proc,sys,rom,lab}
cp cache/arm64/usr/bin/busybox "$fs/bin/"
cp kms/init "$fs/init"
chmod +x "$fs/init"
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 drm drm_kms_helper drm_shmem_helper virtio_dma_buf virtio-gpu; do xzcat "$(find cache/arm64 -name "$m.ko.xz")" > "$fs/$m.ko"; done
cp cache/st03/vendor/lib64/libdrm.so "$fs/lab/"
cmp cache/st03/vendor/lib64/libdrm.so "$fs/lab/libdrm.so"
sha256sum "$fs/lab/libdrm.so"
clang-19 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -L"$fs/lab" -Lcache/tree/system/lib64 kms/frame.c -ldrm -lc -o "$fs/lab/frame"
(cd "$fs" && find . | cpio -o -H newc) >cache/kms.cpio
exec timeout 90 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -display none -monitor unix:cache/kms.sock,server=on,wait=off -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd cache/kms.cpio -append "console=ttyAMA0 loglevel=4 panic=1" -device virtio-gpu-pci,xres=800,yres=1280 -drive file=cache/raw,format=raw,if=virtio,readonly=on
