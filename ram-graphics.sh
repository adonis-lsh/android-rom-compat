#!/bin/bash
set -euo pipefail
source ./env
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -shared -fPIC -fno-stack-protector -Wl,-z,defs -Lcache/tree/system/lib64 kms/headless.c -lc -o cache/x10a/sink.so
sed -e 's/graphics.img/ramdisplay.img/g;s/"$lab\/hw\/hwcomposer.default.so"/"cache\/x10a\/sink.so"/g;s@"$lab/hw/gralloc.default.so"@"cache/sf/extract/lib64/hw/gralloc.default.so"@g;/install_lib cache\/st03/d' x10-graphics.sh |bash
