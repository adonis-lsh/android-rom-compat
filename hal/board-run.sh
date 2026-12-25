#!/bin/bash
set -eu
source ./env
fs=cache/board-root
mkdir -p "$fs"/{bin,dev,proc,sys,rom,lab}
cp cache/arm64/usr/bin/busybox "$fs/bin/"
cp hal/board-init "$fs/init"
chmod +x "$fs/init"
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4; do xzcat "$(find cache/arm64 -name "$m.ko.xz")" > "$fs/$m.ko"; done
for arch in 32 64; do
  cpu=armv7a; suffix=
  if [ "$arch" = 64 ]; then cpu=aarch64; suffix=64; fi
  clang-19 -DCHECK_HMI --target="$cpu-linux-android28" -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker$suffix -Lcache/tree/system/lib$suffix hal/probe.c -ldl -lc -o "$fs/lab/probe$arch"
done
python3 hal/board-probes.py
if [ "${1:-}" = relr ]; then python3 hal/relr.py >cache/relr-files; fi
(cd "$fs" && find . | cpio -o -H newc) >cache/board.cpio
timeout 140 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -nographic -monitor none -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd cache/board.cpio -append "console=ttyAMA0 loglevel=4 panic=1" -drive file=cache/raw,format=raw,if=virtio,readonly=on
