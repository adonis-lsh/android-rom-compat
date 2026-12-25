#!/bin/bash
set -eu
source ./env
source display/geometry.sh
clang-19 -DPANEL_W=$w -DPANEL_H=$h -DLAB_PANEL -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -Lcache/tree/system/lib64 kms/headless.c -lc -o cache/x10a/panel.so
clang-19 -DPANEL_W=$w -DPANEL_H=$h -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 display/touch.c -lc -o cache/x10a/lab-panel
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -Lcache/tree/system/lib64 display/linear.c -lcutils -lc -o cache/x10a/linear.so
if [[ ${SWIFT32:-0} = 1 ]];then
 clang-19 -O2 --target=armv7a-linux-androideabi28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -Lcache/tree/system/lib display/linear.c -lcutils -lc -o cache/x10a/linear32.so
fi
