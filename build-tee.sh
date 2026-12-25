#!/bin/bash
set -euo pipefail
source ./env
cd cache/tfa
export PATH="$PWD/out/usr/bin:$PWD/../amd64/usr/lib/llvm-19/bin:$PATH"
export LD_LIBRARY_PATH="$PWD/out/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"
op=$PWD/out/usr/lib/optee/vexpress-qemu_armv8a
make -C src -j4 BUILD_BASE=build64 PLAT=qemu QEMU_USE_GIC_DRIVER=QEMU_GICV3 SPD=opteed ARM_LINUX_KERNEL_AS_BL33=1 PRELOADED_BL33_BASE=0x44000000 CROSS_COMPILE=aarch64-linux-gnu- CC=clang LD=ld.lld AR=aarch64-linux-gnu-ar OC=aarch64-linux-gnu-objcopy OD=aarch64-linux-gnu-objdump BL32="$op/tee-header_v2.bin" BL32_EXTRA1="$op/tee-pager_v2.bin" BL32_EXTRA2="$op/tee-pageable_v2.bin" all fip
d=src/build64/qemu/release
cp "$d/bl1.bin" flash.bin
dd if="$d/fip.bin" of=flash.bin bs=4096 seek=64 conv=notrunc
