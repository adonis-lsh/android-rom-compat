#!/bin/bash
set -eu
source ./env
args="security=selinux lsm=capability,selinux"
case ${1:-} in first) args="";; lab33|lab28) args="$args $1";; esac
mkdir -p cache/fs/{bin,dev,proc,sys,rom}
cp cache/arm64/usr/bin/busybox cache/fs/bin/
if [ "${1:-}" = first ]; then cp init.first cache/fs/init; else cp init cache/fs/; fi
chmod +x cache/fs/init
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4 binder_linux; do xzcat "$(find cache/arm64 -name "$m.ko.xz")" > cache/fs/$m.ko; done
(cd cache/fs && find . | cpio -o -H newc) >cache/cpio
timeout 40 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -nographic -monitor none -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd cache/cpio -append "console=ttyAMA0 loglevel=7 panic=1 $args" -drive file=cache/raw,format=raw,if=virtio,readonly=on
