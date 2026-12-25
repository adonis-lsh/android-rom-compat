#!/bin/bash
set -eu
source ./env
fs=cache/hal-root
if [ -f logs/hal-deps.sha256 ]; then check=1; fi
python3 hal/deps.py >cache/hal-deps.sha256
if [ "${check:-0}" = 1 ]; then cmp logs/hal-deps.sha256 cache/hal-deps.sha256; fi
mkdir -p "$fs"/{bin,dev,proc,sys,rom,lab}
cp cache/arm64/usr/bin/busybox "$fs/bin/"
cp hal/init "$fs/init"
chmod +x "$fs/init"
for m in virtio_blk crc16 crc32c_generic mbcache jbd2 ext4; do xzcat "$(find cache/arm64 -name "$m.ko.xz")" > "$fs/$m.ko"; done
for arch in 32 64; do
  cpu=armv7a; suffix=
  if [ "$arch" = 64 ]; then cpu=aarch64; suffix=64; fi
  clang-19 --target="$cpu-linux-android28" -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker$suffix -Lcache/tree/system/lib$suffix hal/probe.c -ldl -lc -o "$fs/lab/probe$arch"
  if [ "$arch" = 32 ]; then
    clang-19 --target="$cpu-linux-android28" -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker$suffix -Lcache/tree/system/lib$suffix hal/probe.c -Wl,--no-as-needed -lhidltransport -lhwbinder -ldl -lc -o "$fs/lab/hidl32"
  fi
done
for d in RMX3511 P682LPN; do
  mkdir -p "$fs/lab/$d"
  cp -r cache/donors/$d/vendor/lib* "$fs/lab/$d/"
  clang-19 --target=armv7a-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -Wl,--no-as-needed -Lcache/tree/system/lib -L"$fs/lab/old-$d/lib" -latci -lhidltransport -lhwbinder -o "$fs/lab/$d/lib/transport-group.so"
done
for lib in lib/{libatci,libtinycompress,libalsautils,libtinyxml} lib64/{libmemion,libdrm,libpowerhal_cli}; do
  install -D "cache/st03/vendor/$lib.so" "$fs/lab/ST03/$lib.so"
done
(cd "$fs" && find . | cpio -o -H newc) >cache/hal.cpio
timeout 70 qemu-system-aarch64 -M virt -accel tcg -cpu cortex-a76 -m 2048 -smp 2 -nographic -monitor none -nic none -nodefaults -serial stdio -no-reboot -kernel cache/arm64/boot/vmlinuz-* -initrd cache/hal.cpio -append "console=ttyAMA0 loglevel=4 panic=1" -drive file=cache/raw,format=raw,if=virtio,readonly=on
