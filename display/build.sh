#!/bin/bash
set -eu
source ./env
clang-19 -DLAB_PANEL -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -Lcache/tree/system/lib64 kms/headless.c -lc -o cache/x10a/panel.so
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 display/touch.c -lc -o cache/x10a/lab-panel
