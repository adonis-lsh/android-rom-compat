#!/bin/bash
set -eu
source ./env
export QEMU_MODULE_DIR=$PWD/cache/amd64/usr/lib/x86_64-linux-gnu/qemu
qemu-system-aarch64 --version |head -1
qemu-system-aarch64 -device help 2>&1 |grep -Ei 'virtio-gpu|goldfish|gfxstream|failed to open module'
grep -E 'CONFIG_GOLDFISH |CONFIG_DRM_VIRTIO_GPU' cache/arm64/boot/config*
for lib in libOpenglSystemCommon libOpenglCodecCommon; do
 echo "$lib"
 strings "cache/sf/extract/lib64/$lib.so" |grep -E 'opengles pipe|pipe:%s|/dev/.*(goldfish|qemu)'
done
for lib in cache/gfx/egl/*.so; do
 file "$lib"
 readelf -d "$lib" |awk '/NEEDED/{print $5}'|xargs
done
